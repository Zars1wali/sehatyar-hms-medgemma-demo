"""MedGemma-only ClinicalModelPort with live HTTP adapter, persisted endpoint state, and test simulator."""

from __future__ import annotations

import base64
import json
import os
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import httpx
from dotenv import dotenv_values

from dummy_data import (
    BEDS_OT_DATA,
    CLAIMS_CASES,
    COO_BI_DATA,
    HR_ROSTER_DATA,
    LAB_ORDERS,
    OPD_CASES,
    PHARMACY_PRESCRIPTIONS,
    RADIOLOGY_STUDIES,
    SUPPLY_DATA,
)
from hospital_rag import retrieve_hospital_rag

PENICILLIN_CLASS = ("augmentin", "amoxicillin", "ampicillin", "penicillin", "co-amoxiclav", "tazocin", "piperacillin")
NSAID_CLASS = ("diclofenac", "ibuprofen", "naproxen", "aspirin", "ketorolac", "piroxicam", "mefenamic")

BASE_DIR = Path(__file__).resolve().parent
DEMO_ENV_PATH = BASE_DIR / ".env"
RUNTIME_STATE_PATH = BASE_DIR / ".medgemma_runtime.json"
DEFAULT_MEDGEMMA_MODEL = "google/medgemma-2-E4B-it"


class MedGemmaUnavailableError(RuntimeError):
    """Raised when no live MedGemma endpoint is connected or inference fails."""


def _strip_thinking_tags(text: str) -> str:
    """Remove MedGemma 1.5/2 internal thinking traces (<unused94>...<unused95>, <|channel>thought...<channel|>) and special tokens."""
    if not text:
        return ""
    cleaned = re.sub(r"<\|channel>thought.*?<channel\|>", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"<unused94>.*?<unused95>", "", cleaned, flags=re.DOTALL)
    for tok in ("<end_of_turn>", "<turn|>", "<|turn>", "<eos>", "<bos>", "<pad>", "<unused94>", "<unused95>", "<|channel>", "<channel|>"):
        cleaned = cleaned.replace(tok, "")
    cleaned = cleaned.strip()
    if cleaned.lower().startswith("thought") and "{" in cleaned:
        cleaned = cleaned[cleaned.find("{") :]
    return cleaned.strip()


def _dedupe_str_list(items: Any, max_items: int = 12) -> list[str]:
    """Preserve order while removing empty or repeated bullets (e.g. greedy decode loops)."""
    if not isinstance(items, (list, tuple)):
        return []
    seen: set[str] = set()
    clean: list[str] = []
    for item in items:
        s = str(item or "").strip()
        if not s:
            continue
        key = re.sub(r"\s+", " ", s.lower())
        if key in seen or any(prev.startswith(key) for prev in seen):
            continue
        seen.add(key)
        clean.append(s)
        if len(clean) >= max_items:
            break
    return clean


def _strip_code_fences(text: str) -> str:
    cleaned = _strip_thinking_tags(text)
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _repair_truncated_json(text: str) -> dict[str, Any] | None:
    """Recover a valid dict from JSON truncated at max_new_tokens."""
    start = text.find("{")
    if start < 0:
        return None
    sub = text[start:]

    stack: list[str] = []
    in_str = False
    escape = False
    comma_snapshots: list[tuple[int, list[str]]] = []

    for idx, ch in enumerate(sub):
        if escape:
            escape = False
            continue
        if in_str:
            if ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "{[":
            stack.append(ch)
        elif ch == "}":
            if stack and stack[-1] == "{":
                stack.pop()
        elif ch == "]":
            if stack and stack[-1] == "[":
                stack.pop()
        elif ch == "," and stack:
            comma_snapshots.append((idx, list(stack)))

    def _closers(st: list[str]) -> str:
        return "".join("}" if c == "{" else "]" for c in reversed(st))

    # If truncated mid-string inside an array, slice back to last complete comma item first
    if in_str and stack and stack[-1] == "[" and comma_snapshots:
        for comma_idx, st in reversed(comma_snapshots):
            try:
                parsed = json.loads(sub[:comma_idx] + _closers(st))
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                continue

    # Try direct closure at end
    candidate = sub
    if escape:
        candidate = candidate[:-1]
    if in_str:
        candidate += '"'
    candidate = re.sub(r"[,:\s]+$", "", candidate)
    try:
        parsed = json.loads(candidate + _closers(stack))
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    # Fall back to slicing back to the last complete comma-separated entry
    for comma_idx, st in reversed(comma_snapshots):
        try:
            parsed = json.loads(sub[:comma_idx] + _closers(st))
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            continue
    return None


def _strip_thought_preamble(text: str) -> str:
    """Strip MedGemma internal thought scratchpads before structured clinical headings."""
    if not text:
        return ""
    cleaned = _strip_thinking_tags(text)
    cleaned = re.sub(r"^```(?:json|markdown|text)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    low = cleaned.lower()
    has_thought = (
        low.startswith("thought")
        or "the user wants me to" in low[:260]
        or "i need to return" in low[:260]
        or "thinking process" in low[:300]
        or "deconstruct the dictation" in low[:350]
        or "**analysis:**" in low[:900]
    )
    if has_thought:
        # Prefer slicing after the last explicit answer marker if present
        markers = list(
            re.finditer(
                r"\*\*(?:Final Answer|Output|Response|Analysis):\*\*\s*",
                cleaned,
                flags=re.IGNORECASE,
            )
        )
        if markers:
            cleaned = cleaned[markers[-1].end() :].strip()
        else:
            # Otherwise jump to the first real clinical output section header
            clinical_start = re.search(
                r"(?:^|\n|\s)(?:\*\*|##\s*)?(?:\d+[.)]\s*)?(?:\*\*|##\s*)?"
                r"(?:Structure\s+the\s+English\s+Note|Suggested\s+Department|English\s+Clinical\s+Note|"
                r"Triage\s+Risk|Risk\s+Level|Key\s+Chart\s+Highlights|Red\s+Flags|"
                r"Subjective|Criticality|Key\s+Findings|Progression\s+Status|"
                r"Panel\s+Name|Extracted\s+Tests|Critical\s+Alerts|"
                r"Direct\s+Answer|Immediate\s+Safety\s+Risk|DR\s+Grade|Urgency|"
                r"Morphology\s+Description|Document\s+Type|"
                r"Claim\s+Status|ICD-10|Rejection\s+Risks|Recommended\s+Ward|OT\s+Schedule|"
                r"Supply\s+Priority|Therapeutic\s+Substitutions|Compliance\s+Status|"
                r"Proposed\s+Roster|Executive\s+Answer|Prioritized\s+Actions)"
                r"(?:\*\*|:|\))",
                cleaned,
                flags=re.IGNORECASE,
            )
            if clinical_start:
                cleaned = cleaned[clinical_start.start() :].strip()

    cleaned = re.sub(r"^thought\b[\s:]*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(
        r"^(?:Here(?:'s| is) a thinking process[^\n:]*:\s*|The user wants me to[^\n.]*[.\n]\s*|I need to[^\n.]*[.\n]\s*|Let(?:'s| me) (?:convert|analyze|evaluate|provide)[^\n.]*[.\n]\s*)",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned.strip()


def _humanize_fallback_text(text: str) -> str:
    """Ensure doctors never see raw markdown JSON fences or internal thought preambles."""
    return _strip_thought_preamble(_strip_code_fences(text))


def _split_clean_bullets(sec_text: str, max_items: int = 8) -> list[str]:
    """Split numbered or bulleted section body into clean concise clinical strings."""
    if not sec_text:
        return []
    raw_items = re.split(r"(?:\n\s*(?:[\*\-•]|\d+[.)])\s*|\s+\*\s+)", sec_text)
    cleaned_items: list[str] = []
    for it in raw_items:
        s = it.replace("**", "").strip()
        s = re.sub(r"^(?:[-•*]|\d+[.)])\s*", "", s).strip()
        s = re.sub(r"^(?:Action|Step|Condition|Diagnosis)\s*:\s*", "", s, flags=re.IGNORECASE).strip()
        if not s or len(s) < 3 or s.endswith("("):
            continue
        cleaned_items.append(s)
    return _dedupe_str_list(cleaned_items, max_items=max_items)


def _extract_numbered_sections(cleaned: str, aliases: dict[str, tuple[str, ...]]) -> dict[str, str]:
    """Extract normalized section bodies from Markdown / numbered MedGemma responses."""
    flat_names: list[str] = []
    lookup: dict[str, str] = {}
    for canonical, patterns in aliases.items():
        for pat in patterns:
            flat_names.append(pat)
            lookup[re.sub(r"\s+", " ", pat.lower()).strip()] = canonical

    alt = "|".join(re.escape(n).replace(r"\ ", r"\s+") for n in sorted(flat_names, key=len, reverse=True))
    header_re = re.compile(
        rf"(?:(?:^|\n)\s*(?:\*\*|##\s*)?(?:\d+[.)]\s*)?(?:\*\*|##\s*)?|(?:\*\*|##\s+)(?:\d+[.)]\s*)?|\d+[.)]\s*(?:\*\*|##\s*)?)({alt})(?:\*\*|\s*:|\))+",
        flags=re.IGNORECASE,
    )
    matches = list(header_re.finditer(cleaned))
    if not matches:
        return {}

    sections: dict[str, str] = {}
    for idx, m in enumerate(matches):
        key_norm = re.sub(r"\s+", " ", m.group(1).lower()).strip()
        canonical = lookup.get(key_norm)
        if not canonical:
            for k, can in lookup.items():
                if k in key_norm:
                    canonical = can
                    break
        if not canonical:
            continue
        body_start = m.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
        body = cleaned[body_start:body_end].strip()
        if body and canonical not in sections:
            sections[canonical] = body
    return sections


def _parse_clinical_prose_into_consult(raw_text: str) -> dict[str, Any] | None:
    """Parse MedGemma Markdown/numbered prose sections into structured doctor cards when JSON is omitted."""
    cleaned = _humanize_fallback_text(raw_text)
    if not cleaned:
        return None

    header_re = re.compile(
        r"(?:(?:^|\n)\s*(?:\*\*|##\s*)?(?:\d+[.)]\s*)?(?:\*\*|##\s*)?|(?:\*\*|##\s+)(?:\d+[.)]\s*)?|\d+[.)]\s*(?:\*\*|##\s*)?)(Triage\s+Risk|TRIAGE_RISK|Identify\s+Red\s+Flags|Red\s+Flags|RED_FLAGS|Top\s+\d+\s+Differential\s+Diagnos(?:es|is)|Differential\s+Diagnos(?:es|is)|DIFFERENTIALS|Guideline-Based\s+Workup|Urgent\s+Workup|Recommended\s+Workup|Workup|WORKUP|Clinical\s+Guideline\s+Management|Initial\s+Management|Treatment\s+Plan|Treatment|TREATMENT|Attached\s+Scan\s+Findings|Patient\s+Counseling)(?:\*\*|:|\))+",
        flags=re.IGNORECASE,
    )
    matches = list(header_re.finditer(cleaned))
    if not matches:
        return None

    sections: dict[str, str] = {}
    for idx, m in enumerate(matches):
        raw_name = m.group(1).lower()
        body_start = m.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
        body = cleaned[body_start:body_end].strip()
        if "triage" in raw_name:
            sections["triage"] = body
        elif "red" in raw_name:
            sections["red_flags"] = body
        elif "differential" in raw_name:
            sections["differentials"] = body
        elif "workup" in raw_name:
            sections["workup"] = body
        elif "treatment" in raw_name or "management" in raw_name:
            sections["treatment"] = body
        elif "attached" in raw_name:
            sections["attached"] = body
        elif "counsel" in raw_name:
            sections["counseling"] = body

    triage_text = sections.get("triage", "")
    triage_risk = "MODERATE"
    for level in ("CRITICAL", "HIGH", "MODERATE", "ROUTINE"):
        if re.search(rf"\b{level}\b", triage_text, flags=re.IGNORECASE):
            triage_risk = level
            break

    red_flags = _split_clean_bullets(sections.get("red_flags", ""), max_items=5)
    workup = _split_clean_bullets(sections.get("workup", ""), max_items=6)
    treatment = _split_clean_bullets(sections.get("treatment", ""), max_items=6)

    diffs: list[dict[str, str]] = []
    diff_text = sections.get("differentials", "")
    if diff_text:
        diff_chunks = re.split(r"(?:\n\s*[\*\-•]\s*|\s+\*\s+)", diff_text)
        seen_dx: set[str] = set()
        for chunk in diff_chunks:
            item = chunk.strip()
            if not item or len(item) < 5:
                continue
            item_clean = item.replace("**", "").strip(" :-•*")
            item_clean = re.sub(r"^(?:Condition|Diagnosis)\s*:\s*", "", item_clean, flags=re.IGNORECASE).strip()
            m_colon = re.match(r"^([^:]{3,75}?)\s*:\s*(.+)$", item_clean, flags=re.DOTALL)
            if not m_colon:
                continue
            cond = m_colon.group(1).strip()
            explicit_lik = ""
            m_lik = re.search(r"\s*\((High|Moderate|Low|Consider|Likely|Possible)\)\s*$", cond, flags=re.IGNORECASE)
            if m_lik:
                explicit_lik = m_lik.group(1).strip()
                cond = cond[: m_lik.start()].strip()
            reason = re.sub(r"\s+", " ", m_colon.group(2)).strip()
            if cond.lower() in ("other", "note", "summary") and len(reason) < 25:
                continue
            low_r = f"{explicit_lik} {reason}".lower()
            if "most likely" in low_r or "high" in low_r:
                likelihood = "High"
            elif "moderate" in low_r or "possible" in low_r:
                likelihood = "Moderate"
            else:
                likelihood = explicit_lik or "Consider"
            ckey = cond.lower()
            if ckey in seen_dx or not reason:
                continue
            seen_dx.add(ckey)
            diffs.append({"condition": cond, "likelihood": likelihood, "reasoning": reason})

        if not diffs:
            compact_items = re.split(r"[,;\n]+", diff_text.replace("**", ""))
            for idx_c, raw_c in enumerate(compact_items):
                cond_c = re.sub(r"^\d+[.)]\s*", "", raw_c).strip(" .:-•*")
                if len(cond_c) < 3:
                    continue
                ckey = cond_c.lower()
                if ckey in seen_dx:
                    continue
                seen_dx.add(ckey)
                diffs.append(
                    {
                        "condition": cond_c,
                        "likelihood": "High" if idx_c == 0 else ("Moderate" if idx_c == 1 else "Consider"),
                        "reasoning": "Prioritized by MedGemma 1.5 4B from entered vitals, HPI, and exam.",
                    }
                )

    if not (diffs or (red_flags and (workup or treatment))):
        return None

    return {
        "triage_risk": triage_risk,
        "red_flags": red_flags,
        "differential_diagnoses": diffs,
        "recommended_workup": workup,
        "treatment_plan": treatment,
        "medication_allergy_alerts": [],
        "attached_document_findings": _humanize_fallback_text(sections.get("attached", "")) or None,
        "patient_counseling_en": _humanize_fallback_text(sections.get("counseling", "")),
        "patient_counseling_urdu": "",
    }


def _parse_intake_prose(raw_text: str, spoken_text: str = "") -> dict[str, Any]:
    """Parse Bilingual Registration / MedASR prose (including internal thought patterns) into clean HMS fields."""
    raw_clean = _strip_code_fences(raw_text)
    sections = _extract_numbered_sections(
        raw_clean,
        {
            "department": ("Suggested Department", "Department"),
            "priority": ("Suggested Priority", "Priority", "Triage Priority"),
            "allergies": ("Detected Allergies", "Allergies"),
            "english": ("English Clinical Note", "Structure the English Note", "English Note"),
            "urdu": ("Urdu Note", "Structure the Urdu Note", "Urdu Clinical Note"),
        },
    )

    eng = _humanize_fallback_text(sections.get("english", ""))
    urdu = _humanize_fallback_text(sections.get("urdu", ""))

    # Clean bullet markers if formatted as `* **Patient Name:** ...`
    def _clean_note_block(txt: str) -> str:
        if not txt:
            return ""
        txt = txt.replace("**", "")
        txt = re.sub(r"(?:\s+\*\s+)", "\n• ", txt)
        txt = re.sub(r"^\s*[\*\-•]\s*", "• ", txt, flags=re.MULTILINE)
        return re.sub(r"\n{3,}", "\n\n", txt).strip()

    eng = _clean_note_block(eng)
    urdu = _clean_note_block(urdu)

    # Trim Urdu text bleed from end of English note if sections weren't cleanly bounded
    if eng and not urdu:
        m_urdu = re.search(r"([\u0600-\u06FF].+)", eng, flags=re.DOTALL)
        if m_urdu:
            urdu = _clean_note_block(m_urdu.group(1))
            eng = _clean_note_block(eng[: m_urdu.start()])

    if not eng:
        fallback = _humanize_fallback_text(raw_clean)
        m_urdu = re.search(r"([\u0600-\u06FF].+)", fallback, flags=re.DOTALL)
        if m_urdu and not urdu:
            urdu = _clean_note_block(m_urdu.group(1))
            fallback = fallback[: m_urdu.start()].strip()
        eng = _clean_note_block(fallback)

    # Department & priority detection (model text first, spoken text fallback)
    dept_blob = (sections.get("department", "") + " " + eng + " " + spoken_text).lower()
    if any(k in dept_blob for k in ("cardiology", "chest pain", "seene mein", "cardiac", "angina")):
        dept = "Cardiology"
    elif any(k in dept_blob for k in ("paediatrics", "pediatrics", "peds", "bacha", "child")):
        dept = "Paediatrics"
    elif any(k in dept_blob for k in ("emergency", "stroke", "unconscious", "anaphylaxis")):
        dept = "Emergency"
    else:
        dept = "General Medicine"

    prio_blob = (sections.get("priority", "") + " " + eng + " " + spoken_text).lower()
    if any(k in prio_blob for k in ("emergency", "stat", "critical")):
        priority = "Emergency"
    elif any(k in prio_blob for k in ("urgent", "high", "chest pain", "seene")):
        priority = "Urgent"
    else:
        priority = "Routine"

    allergies = _split_clean_bullets(sections.get("allergies", ""), max_items=5)
    allergy_blob = (sections.get("allergies", "") + " " + eng + " " + spoken_text).lower()
    if not allergies:
        if "penicillin" in allergy_blob:
            allergies.append("Penicillin (Severe hypersensitivity / anaphylaxis risk)")
        elif "sulfa" in allergy_blob:
            allergies.append("Sulfonamide drugs")
        elif "nkda" in allergy_blob or "koi dawai se allergy maloom nahi" in allergy_blob:
            allergies.append("NKDA")

    if not urdu:
        urdu = "مریض کی ابتدائی تفصیلات اردو اور انگریزی میں درج کر دی گئی ہیں۔ براہ کرم ڈاکٹر کے معائنے سے پہلے الرجی کی تصدیق کریں۔"

    return {
        "english_note": eng or f"Structured intake summary from: {spoken_text}",
        "urdu_note": urdu,
        "detected_allergies": allergies or ["Verify Allergies"],
        "suggested_department": dept,
        "suggested_priority": priority,
    }


def _parse_opd_brief_prose(raw_text: str, payload: dict[str, Any]) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "risk": ("Risk Level", "Triage Risk"),
            "highlights": ("Key Chart Highlights", "Chart Highlights", "Brief Bullets", "Clinical Brief"),
            "red_flags": ("Red Flags", "Active Red Flags"),
            "workup": ("Suggested Workup", "Recommended Workup", "Workup"),
        },
    )
    risk = "MODERATE"
    for lvl in ("CRITICAL", "HIGH", "MODERATE", "ROUTINE"):
        if re.search(rf"\b{lvl}\b", sections.get("risk", cleaned[:250]), flags=re.IGNORECASE):
            risk = lvl
            break
    bullets = _split_clean_bullets(sections.get("highlights", cleaned), max_items=4)
    return {
        "patient_mr_no": payload.get("patient_mr_no", ""),
        "patient_name": payload.get("patient_name", "Patient"),
        "risk_level": risk,
        "brief_bullets": bullets or [cleaned],
        "red_flags": _split_clean_bullets(sections.get("red_flags", ""), max_items=5),
        "suggested_workup": _split_clean_bullets(sections.get("workup", ""), max_items=6),
    }


def _parse_soap_prose(raw_text: str, payload: dict[str, Any]) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "subjective": ("Subjective", "S"),
            "objective": ("Objective", "O"),
            "assessment": ("Assessment", "A"),
            "plan": ("Plan", "P"),
            "icd10": ("ICD-10 Candidates", "ICD-10 Codes", "ICD-10", "ICD10"),
        },
    )
    subj = (sections.get("subjective") or payload.get("dictation_text") or "").replace("**", "").strip()
    obj = (sections.get("objective") or f"Vitals: {json.dumps(payload.get('vitals', {}))}").replace("**", "").strip()
    assess = (sections.get("assessment") or cleaned).replace("**", "").strip()
    plan = _split_clean_bullets(sections.get("plan", ""), max_items=7)
    icd_raw = sections.get("icd10", "")
    icd_list = _split_clean_bullets(icd_raw, max_items=5)
    if len(icd_list) == 1 and ("," in icd_list[0] or ";" in icd_list[0]):
        icd_list = _dedupe_str_list([c.strip(" .") for c in re.split(r"[,;]+", icd_list[0]) if c.strip()], max_items=5)
    if not icd_list:
        codes = re.findall(r"\b[A-TV-Z]\d{2}(?:\.\d{1,2})?\b", cleaned)
        icd_list = _dedupe_str_list(codes, max_items=5)
    return {
        "patient_mr_no": payload.get("patient_mr_no", ""),
        "normalized_transcript": (payload.get("dictation_text") or subj)[:600],
        "soap": {
            "subjective": subj,
            "objective": obj,
            "assessment": assess,
            "plan": plan,
        },
        "icd10_candidates": icd_list,
    }


def _parse_radiology_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "criticality": ("Criticality", "Priority", "Urgency"),
            "findings": ("Key Findings", "Findings", "Radiological Findings"),
            "impression": ("Impression", "Clinical Impression", "Summary"),
            "followup": ("Recommended Follow-Up", "Recommended Followup", "Follow-Up", "Followup"),
            "questions": ("Clinical Correlation Questions", "Correlation Questions"),
            "boxes": ("Anatomical Bounding Boxes", "Bounding Boxes"),
        },
    )
    crit = "URGENT"
    for lvl in ("CRITICAL", "URGENT", "ROUTINE"):
        if re.search(rf"\b{lvl}\b", sections.get("criticality", cleaned[:250]), flags=re.IGNORECASE):
            crit = lvl
            break
    findings = _split_clean_bullets(sections.get("findings", cleaned), max_items=8)
    impression = (sections.get("impression") or (findings[0] if findings else cleaned)).replace("**", "").strip()
    followup = (sections.get("followup") or "Correlate with patient clinical presentation.").replace("**", "").strip()
    questions = _split_clean_bullets(sections.get("questions", ""), max_items=5)

    boxes: list[dict[str, Any]] = []
    box_text = sections.get("boxes", "")
    if box_text:
        for line in box_text.splitlines():
            m = re.search(
                r"([A-Za-z0-9\s/().-]+?)\s*(?:\[(ABNORMAL|NORMAL)\])?\s*:\s*\[(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\]\s*(?:[-—:]\s*(.+))?$",
                line.replace("**", "").strip(" *•-"),
                flags=re.IGNORECASE,
            )
            if m:
                boxes.append(
                    {
                        "label": m.group(1).strip(),
                        "status": (m.group(2) or "NORMAL").upper(),
                        "box_2d": [float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6))],
                        "note": (m.group(7) or "").strip(),
                    }
                )
    return {
        "criticality": crit,
        "findings": findings or [cleaned],
        "impression": impression,
        "recommended_followup": followup,
        "doctor_questions_to_correlate": questions,
        "bounding_boxes": boxes,
    }


def _parse_longitudinal_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "status": ("Progression Status", "Comparison Status", "Interval Status"),
            "prior": ("Prior Scan Summary", "Prior Summary"),
            "current": ("Current Scan Summary", "Current Summary"),
            "changes": ("Interval Changes", "Comparison Findings"),
            "impression": ("Clinical Impression", "Impression"),
            "action": ("Recommended Action", "Recommended Follow-Up", "Follow-Up"),
        },
    )
    status = "STABLE"
    status_blob = sections.get("status", cleaned[:250]).upper()
    for st in ("WORSENED", "NEW_FINDING", "IMPROVED", "STABLE"):
        if st in status_blob or (st == "NEW_FINDING" and "NEW FINDING" in status_blob):
            status = st
            break
    changes = _split_clean_bullets(sections.get("changes", cleaned), max_items=8)
    return {
        "progression_status": status,
        "prior_summary": (sections.get("prior") or "").replace("**", "").strip(),
        "current_summary": (sections.get("current") or "").replace("**", "").strip(),
        "interval_changes": changes or [cleaned],
        "clinical_impression": (sections.get("impression") or cleaned).replace("**", "").strip(),
        "recommended_action": (sections.get("action") or "Correlate interval findings clinically.").replace("**", "").strip(),
    }


def _parse_lab_prose(raw_text: str, fallback_ocr_text: str = "") -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "panel": ("Panel Name", "Lab Panel"),
            "tests": ("Extracted Tests", "Lab Values", "Analytes"),
            "alerts": ("Critical Alerts", "Abnormal Alerts", "Alerts"),
            "summary": ("Clinical Summary", "Interpretation", "Summary"),
            "followup": ("Recommended Follow-Up", "Recommended Followup", "Next Steps"),
        },
    )
    extracted, rule_alerts = _parse_lab_ocr_text(sections.get("tests", "") + "\n" + fallback_ocr_text)
    model_alerts = _split_clean_bullets(sections.get("alerts", ""), max_items=6)
    combined_alerts = _dedupe_str_list(rule_alerts + model_alerts, max_items=8)
    return {
        "panel_name": (sections.get("panel") or "Extracted Lab Panel").replace("**", "").strip(),
        "extracted_tests": extracted,
        "critical_alerts": combined_alerts,
        "clinical_summary": (sections.get("summary") or cleaned).replace("**", "").strip(),
        "followup_actions": _split_clean_bullets(sections.get("followup", ""), max_items=5),
    }


def _parse_rx_note_prose(raw_text: str) -> tuple[str, list[str]]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "risk": ("Immediate Safety Risk", "Safety Risk"),
            "alt": ("Safe Alternative Regimen", "Alternatives"),
            "monitor": ("Monitoring Advice", "Clinical Monitoring"),
        },
    )
    bullets = []
    for key, label in (("risk", "Safety Risk"), ("alt", "Safe Alternatives"), ("monitor", "Monitoring")):
        if sections.get(key):
            bullets.append(f"{label}: {sections[key].replace('**', '').strip()}")
    note = " ".join(bullets) if bullets else cleaned
    return note, _dedupe_str_list(bullets, max_items=4)


def _parse_followup_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "answer": ("Direct Answer", "Answer", "Clinical Answer"),
            "points": ("Key Clinical Points", "Key Points", "Recommendations"),
            "guideline": ("Guideline Reference", "CPG Reference", "Evidence Basis"),
        },
    )
    ans = (sections.get("answer") or cleaned).replace("**", "").strip()
    pts = _split_clean_bullets(sections.get("points", ""), max_items=5)
    ref = (sections.get("guideline") or "").replace("**", "").strip()
    return {"answer": ans, "key_points": pts, "guideline_reference": ref}


def _parse_ophthalmology_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "grade": ("DR Grade", "Retinopathy Grade"),
            "urgency": ("Urgency", "Referral Urgency"),
            "findings": ("Retinal Findings", "Fundus Findings", "Findings"),
            "impression": ("Clinical Impression", "Impression"),
            "followup": ("Recommended Follow-Up", "Recommended Followup"),
            "advice": ("Patient Advice", "Counseling"),
        },
    )
    urg = "OPHTHALMOLOGY_REFERRAL"
    urg_blob = sections.get("urgency", cleaned[:250]).upper()
    for u in ("URGENT_RETINA", "OPHTHALMOLOGY_REFERRAL", "ROUTINE_ANNUAL"):
        if u in urg_blob or u.replace("_", " ") in urg_blob:
            urg = u
            break
    return {
        "dr_grade": (sections.get("grade") or "Clinician Review").replace("**", "").strip(),
        "urgency": urg,
        "fundus_findings": _split_clean_bullets(sections.get("findings", cleaned), max_items=8) or [cleaned],
        "clinical_impression": (sections.get("impression") or cleaned).replace("**", "").strip(),
        "recommended_followup": (sections.get("followup") or "Confirm with dilated slit-lamp exam.").replace("**", "").strip(),
        "patient_advice_en": (sections.get("advice") or "").replace("**", "").strip(),
    }


def _parse_dermatology_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "urgency": ("Urgency", "Triage Risk"),
            "morph": ("Morphology Description", "Morphology"),
            "diffs": ("Differential Diagnoses", "Top 3 Differential Diagnoses", "Differentials"),
            "red_flags": ("Red Flags",),
            "mgmt": ("Recommended Management", "Management Plan", "Management"),
            "advice": ("Patient Advice",),
        },
    )
    urg = "ROUTINE"
    for u in ("SUSPICIOUS_LESION", "URGENT", "ROUTINE"):
        if u in sections.get("urgency", cleaned[:250]).upper().replace(" ", "_"):
            urg = u
            break
    morph = (sections.get("morph") or cleaned).replace("**", "").strip()
    diffs: list[dict[str, str]] = []
    for item in _split_clean_bullets(sections.get("diffs", ""), max_items=4):
        m = re.match(r"^([^:]{3,75}?)\s*:\s*(.+)$", item)
        if m:
            diffs.append({"condition": m.group(1).strip(), "likelihood": "Consider", "reasoning": m.group(2).strip()})
        else:
            diffs.append({"condition": item, "likelihood": "Consider", "reasoning": "Correlate clinically."})
    return {
        "urgency": urg,
        "morphology_description": morph,
        "differential_diagnoses": diffs or [{"condition": "Dermatology Visual Assessment", "likelihood": "Clinician Review", "reasoning": morph}],
        "red_flags": _split_clean_bullets(sections.get("red_flags", ""), max_items=5),
        "recommended_management": _split_clean_bullets(sections.get("mgmt", ""), max_items=6),
        "patient_advice_en": (sections.get("advice") or "").replace("**", "").strip(),
    }


def _parse_opd_doc_prose(raw_text: str, default_type: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "doc_type": ("Document Type", "Detected Document Type"),
            "risk": ("Risk Level", "Urgency"),
            "findings": ("Key Findings", "Findings"),
            "abnormal": ("Abnormal Values", "Critical Values"),
            "takeaway": ("Clinical Takeaway", "Takeaway for Doctor", "Takeaway"),
            "next_steps": ("Suggested Next Steps", "Next Steps"),
        },
    )
    risk = "MODERATE"
    for r in ("HIGH", "MODERATE", "ROUTINE"):
        if re.search(rf"\b{r}\b", sections.get("risk", cleaned[:250]), flags=re.IGNORECASE):
            risk = r
            break
    return {
        "document_type": (sections.get("doc_type") or default_type).replace("**", "").strip(),
        "risk_level": risk,
        "key_findings": _split_clean_bullets(sections.get("findings", cleaned), max_items=8) or [cleaned],
        "abnormal_values": _split_clean_bullets(sections.get("abnormal", ""), max_items=8),
        "clinical_takeaway_for_dr": (sections.get("takeaway") or cleaned).replace("**", "").strip(),
        "suggested_next_steps": _split_clean_bullets(sections.get("next_steps", ""), max_items=6),
    }


def _parse_dental_prose(raw_text: str, image_type: str = "opg") -> dict[str, Any]:
    """Parse MedGemma dental radiograph / intraoral prose into structured clinical sections."""
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "urgency": ("Urgency", "Triage Risk", "Priority"),
            "regions": ("Affected Regions / Teeth", "Affected Regions", "Anatomical Regions", "Teeth"),
            "findings": ("Key Dental Findings", "Dental Findings", "Findings"),
            "diffs": ("Differential Diagnoses", "Top 3 Differential Diagnoses", "Diagnoses"),
            "mgmt": ("Recommended Dental Management", "Recommended Management", "Treatment Plan", "Management"),
            "advice": ("Patient Advice", "Counseling"),
        },
    )
    urgency = "ROUTINE"
    for u in ("EMERGENCY_DENTAL", "URGENT", "ROUTINE"):
        if u in sections.get("urgency", cleaned[:250]).upper().replace(" ", "_"):
            urgency = u
            break

    regions = _split_clean_bullets(sections.get("regions", ""), max_items=8)
    findings = _split_clean_bullets(sections.get("findings", cleaned), max_items=8) or [cleaned]
    diffs: list[dict[str, str]] = []
    for item in _split_clean_bullets(sections.get("diffs", ""), max_items=4):
        m = re.match(r"^([^:]{3,75}?)\s*:\s*(.+)$", item)
        if m:
            diffs.append({"condition": m.group(1).strip(), "likelihood": "Consider", "reasoning": m.group(2).strip()})
        else:
            diffs.append({"condition": item, "likelihood": "Consider", "reasoning": "Correlate clinically with dental exam."})

    return {
        "image_type": image_type,
        "urgency": urgency,
        "affected_regions": regions,
        "dental_findings": findings,
        "differential_diagnoses": diffs or [{"condition": f"MedGemma Dental Assessment ({image_type.upper()})", "likelihood": "Clinician Review", "reasoning": findings[0]}],
        "recommended_management": _split_clean_bullets(sections.get("mgmt", ""), max_items=6),
        "patient_advice_en": (sections.get("advice") or "").replace("**", "").strip(),
    }


def evaluate_claim_rules(
    line_items: list[dict[str, Any]],
    panel_type: str,
    panel_cap_pkr: int | float,
    attached_docs: list[str],
) -> dict[str, Any]:
    """Deterministic financial and mandatory-document gate for Sehat Card Plus, Zakat & billing."""
    gross_total = 0
    normalized_items: list[dict[str, Any]] = []
    for row in line_items or []:
        qty = max(1, int(float(row.get("qty") or 1)))
        unit = max(0, int(float(row.get("unit_pkr") or 0)))
        line_total = qty * unit
        gross_total += line_total
        normalized_items.append(
            {
                "item": str(row.get("item") or "Hospital Service"),
                "qty": qty,
                "unit_pkr": unit,
                "line_total_pkr": line_total,
            }
        )

    cap = max(0, int(float(panel_cap_pkr or 0)))
    covered = min(gross_total, cap) if cap > 0 else gross_total
    copay = max(0, gross_total - covered)

    docs_blob = " ".join(str(d) for d in (attached_docs or [])).lower()
    low_panel = (panel_type or "").lower()
    missing: list[str] = []

    if "cnic" not in docs_blob and "b-form" not in docs_blob:
        missing.append("Verified Patient CNIC / NADRA B-Form")
    if "sehat" in low_panel or "govt" in low_panel or "ssp" in low_panel:
        if "pre-auth" not in docs_blob and "preauth" not in docs_blob and "ref" not in docs_blob:
            missing.append("Sehat Card / Panel Pre-Authorization Reference Code (within 48h)")
        if "ecg" not in docs_blob and "ct" not in docs_blob and "operative" not in docs_blob:
            missing.append("Signed Diagnostic Proof (12-Lead ECG / CT Brain / Operative Notes)")
        if "discharge" not in docs_blob:
            missing.append("Signed Discharge Summary with Primary ICD-10 Code")
    elif "zakat" in low_panel or "baitul" in low_panel:
        if "mustahiq" not in docs_blob and "welfare" not in docs_blob:
            missing.append("Mustahiq Zakat / Baitul Maal Verification Slip")
        if "ms" not in docs_blob and "countersign" not in docs_blob:
            missing.append("Medical Superintendent (MS) Countersignature")

    if missing:
        status = "MISSING_DOCS"
    elif copay > 0:
        status = "EXCEEDS_CAP"
    else:
        status = "READY_TO_SUBMIT"

    return {
        "gross_total_pkr": gross_total,
        "panel_cap_pkr": cap,
        "panel_covered_pkr": covered,
        "patient_copay_pkr": copay,
        "line_items": normalized_items,
        "missing_mandatory_docs": missing,
        "deterministic_status": status,
    }


def evaluate_supply_po_rules(
    low_stock_items: list[dict[str, Any]],
    blood_alerts: list[str],
    biomed_alerts: list[str],
) -> dict[str, Any]:
    """Deterministic PKR calculation for Draft POs plus hard Blood Bank & BioMed critical counts."""
    po_lines: list[dict[str, Any]] = []
    po_total = 0
    for item in low_stock_items or []:
        qty = max(0, int(float(item.get("suggested_order_qty") or 0)))
        unit = max(0, int(float(item.get("unit_pkr") or 0)))
        line_total = qty * unit
        po_total += line_total
        po_lines.append(
            {
                "sku": str(item.get("sku") or "SKU"),
                "name": str(item.get("name") or "Formulary Item"),
                "current_stock": int(float(item.get("current_stock") or 0)),
                "reorder_level": int(float(item.get("reorder_level") or 0)),
                "suggested_order_qty": qty,
                "unit_pkr": unit,
                "line_total_pkr": line_total,
                "vendor": str(item.get("vendor") or "Approved Vendor"),
            }
        )
    critical_count = len(po_lines) + len(blood_alerts or []) + len(biomed_alerts or [])
    return {
        "draft_po_total_pkr": po_total,
        "po_line_items": po_lines,
        "critical_count": critical_count,
    }


def evaluate_hr_compliance_rules(
    staff_records: list[dict[str, Any]],
    payroll_anomalies: list[dict[str, Any]],
) -> dict[str, Any]:
    """Deterministic PMDC/PNC hard-block roster gate and payroll variance aggregator."""
    hard_blocked: list[str] = []
    expiring_soon: list[str] = []
    for st in staff_records or []:
        lic_status = str(st.get("license_status") or "").upper()
        label = f"{st.get('name')} ({st.get('role')} · {st.get('license')} — {st.get('license_status')})"
        if "EXPIRED" in lic_status:
            hard_blocked.append(f"BLOCKED FROM ICU/CCU/OT/ER: {label}")
        elif "EXPIRING" in lic_status:
            expiring_soon.append(f"RENEWAL DUE <30D: {label}")

    variance_total = sum(max(0, int(float(a.get("variance_pkr") or 0))) for a in (payroll_anomalies or []))
    if hard_blocked or variance_total > 0:
        status = "HARD_BLOCK_AND_HOLD" if hard_blocked else "PAYROLL_HOLD"
    elif expiring_soon:
        status = "RENEWAL_WARNING"
    else:
        status = "COMPLIANT"

    return {
        "hard_blocked_staff": hard_blocked,
        "expiring_soon_staff": expiring_soon,
        "total_payroll_variance_pkr": variance_total,
        "compliance_status": status,
    }


def _parse_claims_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "status": ("Claim Status", "Status", "Pre-Audit Status"),
            "icd10": ("ICD-10 Candidates", "ICD-10", "Diagnosis & Procedure Codes", "ICD-10 & Package Coding"),
            "risks": ("Rejection Risks", "Denial Risks", "Audit Flags", "Missing Documentation"),
            "recovery": ("Revenue Recovery", "Leakage Check", "Billing Optimization"),
            "actions": ("Recommended Actions", "Next Steps", "Billing Action Plan"),
        },
    )
    icd_raw = sections.get("icd10") or ""
    icd_list = _split_clean_bullets(icd_raw, max_items=6)
    if not icd_list and icd_raw:
        icd_list = _dedupe_str_list([x.strip() for x in icd_raw.split(",") if x.strip()], max_items=6)
    return {
        "claim_status_note": (sections.get("status") or "PRE-AUDIT REVIEW REQUIRED").replace("**", "").strip(),
        "icd10_codes": icd_list or ["Review clinical summary for primary ICD-10 confirmation"],
        "rejection_risks": _split_clean_bullets(sections.get("risks") or "", max_items=6),
        "revenue_recovery": _split_clean_bullets(sections.get("recovery") or "", max_items=5),
        "recommended_actions": _split_clean_bullets(sections.get("actions") or cleaned, max_items=6) or [cleaned],
    }


def _parse_beds_ot_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "urgency": ("Urgency", "Priority", "Triage Priority"),
            "ward": ("Recommended Ward", "Recommended Ward / Bed", "Target Ward"),
            "bed_plan": ("Bed Allocation Plan", "Step-Down & Bed Plan", "Bed Plan"),
            "ot_plan": ("OT Schedule Plan", "OT Schedule", "OT Conflict Resolution"),
            "discharge": ("Step-Down / Discharge Candidates", "Step-Down Candidates", "Discharge Candidates"),
            "who": ("WHO Safety Checks", "WHO Surgical Safety Checklist", "Safety Checklist"),
        },
    )
    urgency = "URGENT"
    for u in ("CRITICAL", "EMERGENCY", "URGENT", "ROUTINE"):
        if re.search(rf"\b{u}\b", sections.get("urgency", cleaned[:250]), flags=re.IGNORECASE):
            urgency = u
            break
    return {
        "urgency": urgency,
        "recommended_ward": (sections.get("ward") or "Confirm CCU / ICU / HDU placement").replace("**", "").strip(),
        "bed_allocation_plan": _split_clean_bullets(sections.get("bed_plan") or cleaned, max_items=6) or [cleaned],
        "ot_schedule_plan": _split_clean_bullets(sections.get("ot_plan") or "", max_items=5),
        "discharge_candidates": _split_clean_bullets(sections.get("discharge") or "", max_items=5),
        "who_safety_checks": _split_clean_bullets(sections.get("who") or "", max_items=5),
    }


def _parse_supply_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "priority": ("Supply Priority", "Priority Level", "Priority"),
            "subs": ("Therapeutic Substitutions", "Clinical Substitutions", "Formulary Alternatives"),
            "blood": ("Blood Bank Actions", "Blood Bank Escalation", "Blood Bank"),
            "biomed": ("BioMed Actions", "Biomedical Actions", "Equipment Maintenance"),
            "actions": ("Recommended Actions", "Procurement Actions", "Purchase Order Plan"),
        },
    )
    prio = "HIGH"
    for p in ("CRITICAL", "HIGH", "MODERATE", "ROUTINE"):
        if re.search(rf"\b{p}\b", sections.get("priority", cleaned[:250]), flags=re.IGNORECASE):
            prio = p
            break
    return {
        "priority_level": prio,
        "therapeutic_substitutions": _split_clean_bullets(sections.get("subs") or "", max_items=5),
        "blood_bank_actions": _split_clean_bullets(sections.get("blood") or "", max_items=5),
        "biomed_actions": _split_clean_bullets(sections.get("biomed") or "", max_items=5),
        "recommended_actions": _split_clean_bullets(sections.get("actions") or cleaned, max_items=6) or [cleaned],
    }


def _parse_hr_roster_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "status": ("Compliance Status", "Roster Status", "Audit Status"),
            "roster": ("Proposed Roster Changes", "Proposed Roster", "Safe Duty Roster"),
            "payroll": ("Payroll Audit Notes", "Payroll Pre-Audit", "Payroll Flags"),
            "notices": ("HR Notices", "Renewal Notices", "Recommended Actions"),
        },
    )
    return {
        "compliance_summary": (sections.get("status") or "Review PMDC/PNC gate & payroll variances").replace("**", "").strip(),
        "proposed_roster_changes": _split_clean_bullets(sections.get("roster") or cleaned, max_items=6) or [cleaned],
        "payroll_audit_notes": _split_clean_bullets(sections.get("payroll") or "", max_items=5),
        "hr_notices": _split_clean_bullets(sections.get("notices") or "", max_items=5),
    }


def _parse_coo_bi_prose(raw_text: str) -> dict[str, Any]:
    cleaned = _humanize_fallback_text(raw_text)
    sections = _extract_numbered_sections(
        cleaned,
        {
            "answer": ("Executive Answer", "Direct Answer", "Summary"),
            "urdu": ("Urdu Summary", "Roman Urdu Summary", "Executive Urdu Summary"),
            "bottlenecks": ("Bottlenecks", "Operational Bottlenecks", "Root Causes"),
            "phc": ("PHC Compliance Actions", "PHC Quality & MLC", "Compliance & Quality"),
            "actions": ("Prioritized Actions", "Recommended Actions", "48-Hour Action Plan"),
        },
    )
    return {
        "executive_answer": (sections.get("answer") or cleaned).replace("**", "").strip(),
        "urdu_summary": (sections.get("urdu") or "").replace("**", "").strip(),
        "bottlenecks": _split_clean_bullets(sections.get("bottlenecks") or "", max_items=5),
        "phc_compliance_actions": _split_clean_bullets(sections.get("phc") or "", max_items=5),
        "prioritized_actions": _split_clean_bullets(sections.get("actions") or "", max_items=6),
    }


def _extract_json_block(text: str) -> dict[str, Any] | None:
    """Parse first JSON object from cleaned MedGemma output, repairing truncated JSON if needed."""
    cleaned = _strip_code_fences(text)
    if not cleaned:
        return None
    m = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if m:
        try:
            parsed = json.loads(m.group(0))
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass
    return _repair_truncated_json(cleaned)


def save_runtime_endpoint(endpoint_url: str, model_name: str, api_key: str = "") -> None:
    """Persist live MedGemma endpoint connection metadata across local restarts."""
    payload = {
        "endpoint_url": endpoint_url.strip().rstrip("/"),
        "model_name": model_name.strip() or DEFAULT_MEDGEMMA_MODEL,
        "api_key": api_key.strip(),
    }
    RUNTIME_STATE_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def clear_runtime_endpoint() -> None:
    """Clear persisted live MedGemma endpoint state."""
    if RUNTIME_STATE_PATH.exists():
        RUNTIME_STATE_PATH.unlink()


def load_runtime_endpoint() -> dict[str, str]:
    """Load persisted live MedGemma endpoint if present and simulator mode is not forced."""
    if os.getenv("DEMO_FORCE_SIMULATOR") == "1" or not RUNTIME_STATE_PATH.exists():
        return {}
    try:
        data = json.loads(RUNTIME_STATE_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("endpoint_url"):
            return {
                "endpoint_url": str(data["endpoint_url"]).strip().rstrip("/"),
                "model_name": str(data.get("model_name") or DEFAULT_MEDGEMMA_MODEL).strip(),
                "api_key": str(data.get("api_key") or "").strip(),
            }
    except Exception:
        pass
    return {}


def _load_runtime_config() -> dict[str, str]:
    """Resolve MedGemma-only configuration from env, local .env, and persisted runtime JSON."""
    cfg: dict[str, str] = {}
    if DEMO_ENV_PATH.exists():
        for k, v in dotenv_values(DEMO_ENV_PATH).items():
            if v and k.startswith("MEDGEMMA_"):
                cfg[k] = v.strip()

    for key in ("MEDGEMMA_ENDPOINT_URL", "MEDGEMMA_MODEL", "MEDGEMMA_API_KEY", "DEMO_FORCE_SIMULATOR"):
        env_val = os.getenv(key)
        if env_val is not None and env_val.strip() != "":
            cfg[key] = env_val.strip()

    if not cfg.get("MEDGEMMA_ENDPOINT_URL") and cfg.get("DEMO_FORCE_SIMULATOR") != "1":
        persisted = load_runtime_endpoint()
        if persisted.get("endpoint_url"):
            cfg["MEDGEMMA_ENDPOINT_URL"] = persisted["endpoint_url"]
            cfg["MEDGEMMA_MODEL"] = persisted.get("model_name") or cfg.get("MEDGEMMA_MODEL", "google/medgemma-1.5-4b-it")
            cfg["MEDGEMMA_API_KEY"] = persisted.get("api_key", "")

    cfg.setdefault("MEDGEMMA_MODEL", DEFAULT_MEDGEMMA_MODEL)
    return cfg


def _parse_lab_ocr_text(raw_text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Parse structured lab analyte lines ('Name: Value Unit' or 'Name | Value | Unit | Ref | Flag') and flag abnormals."""
    extracted: list[dict[str, str]] = []
    alerts: list[str] = []
    seen_names: set[str] = set()

    def _classify_analyte(name: str, val_str: str, unit: str, explicit_ref: str = "", explicit_flag: str = "") -> tuple[str, str]:
        lname = name.lower()
        ref = explicit_ref or "Verify against lab slip"
        flag = explicit_flag.upper() if explicit_flag else "NORMAL"
        try:
            fval = float(val_str)
        except ValueError:
            return ref, flag

        if "troponin" in lname:
            ref = explicit_ref or "< 0.04"
            if fval >= 0.04:
                flag = "CRITICAL HIGH"
                alerts.append(f"CRITICAL: {name} = {val_str} {unit} exceeds cardiac injury threshold (< 0.04).")
        elif "egfr" in lname:
            ref = explicit_ref or ">= 60"
            if fval < 60:
                flag = "LOW"
                alerts.append(f"RENAL: {name} = {val_str} {unit} indicates impaired kidney function (< 60).")
        elif "creatinine" in lname:
            ref = explicit_ref or "0.7 - 1.3"
            if fval > 1.3:
                flag = "HIGH"
                alerts.append(f"RENAL: {name} = {val_str} {unit} is elevated (> 1.3).")
        elif "hba1c" in lname:
            ref = explicit_ref or "4.0 - 5.6"
            if fval >= 6.5:
                flag = "HIGH"
                alerts.append(f"GLYCEMIC: {name} = {val_str} {unit} indicates uncontrolled diabetes (>= 6.5%).")
        elif "hemoglobin" in lname or lname == "hb":
            ref = explicit_ref or "12.0 - 16.5"
            if fval < 10.0:
                flag = "CRITICAL LOW" if fval < 7.5 else "LOW"
                alerts.append(f"HEMATOLOGY: {name} = {val_str} {unit} indicates anemia.")
            elif fval < 12.0:
                flag = "BORDERLINE LOW"
        elif "mcv" in lname:
            ref = explicit_ref or "80 - 100"
            if fval < 80:
                flag = "LOW"
            elif fval > 100:
                flag = "HIGH"
        elif "ferritin" in lname:
            ref = explicit_ref or "15 - 150"
            if fval < 15:
                flag = "LOW"
                alerts.append(f"HEMATOLOGY: {name} = {val_str} {unit} indicates depleted iron stores.")
            elif fval > 300:
                flag = "HIGH"
        elif "wbc" in lname:
            ref = explicit_ref or "4.0 - 11.0"
            if fval > 11.0:
                flag = "HIGH"
            elif fval < 4.0:
                flag = "LOW"
        elif "platelet" in lname or lname == "plt":
            ref = explicit_ref or "150 - 450"
            if fval < 150:
                flag = "LOW"
            elif fval > 450:
                flag = "HIGH"
        elif "ldl" in lname:
            ref = explicit_ref or "< 100"
            if fval >= 100:
                flag = "HIGH"
        elif "tsh" in lname:
            ref = explicit_ref or "0.4 - 4.2"
            if fval > 4.2:
                flag = "HIGH"
            elif fval < 0.4:
                flag = "LOW"
        elif "glucose" in lname or "rbs" in lname or "fbs" in lname:
            ref = explicit_ref or "70 - 140"
            if fval >= 200:
                flag = "HIGH"
        elif "inr" in lname:
            ref = explicit_ref or "0.8 - 1.2"
            if fval > 3.5:
                flag = "CRITICAL HIGH"
                alerts.append(f"COAGULATION: {name} = {val_str} is supratherapeutic (> 3.5).")
            elif fval > 1.3:
                flag = "HIGH"
        elif "crp" in lname:
            ref = explicit_ref or "< 10"
            if fval >= 10:
                flag = "HIGH"
        elif "potassium" in lname or lname in ("k", "k+"):
            ref = explicit_ref or "3.5 - 5.0"
            if fval >= 6.0 or fval < 2.8:
                flag = "CRITICAL HIGH" if fval >= 6.0 else "CRITICAL LOW"
                alerts.append(f"ELECTROLYTE CRITICAL: {name} = {val_str} {unit}.")
            elif fval > 5.0:
                flag = "HIGH"
            elif fval < 3.5:
                flag = "LOW"
        elif "sodium" in lname or lname in ("na", "na+"):
            ref = explicit_ref or "135 - 145"
            if fval < 125 or fval > 155:
                flag = "CRITICAL LOW" if fval < 125 else "CRITICAL HIGH"
                alerts.append(f"ELECTROLYTE CRITICAL: {name} = {val_str} {unit}.")
            elif fval < 135:
                flag = "LOW"
            elif fval > 145:
                flag = "HIGH"
        elif lname in ("alt", "ast", "sgpt", "sgot") or "bilirubin" in lname:
            ref = explicit_ref or "< 40"
            if fval > 40:
                flag = "HIGH"
        return ref, flag

    for raw_line in raw_text.splitlines():
        line = raw_line.replace("**", "").strip(" -•*")
        if not line:
            continue
        if "|" in line and not line.lower().startswith(("test", "---")):
            cols = [c.strip() for c in line.split("|") if c.strip()]
            if len(cols) >= 2 and re.search(r"[0-9]", cols[1]):
                name = cols[0]
                m_val = re.match(r"([0-9]+(?:\.[0-9]+)?)\s*(.*)", cols[1])
                if m_val:
                    val = m_val.group(1)
                    unit = cols[2] if len(cols) >= 3 and cols[2] != "-" else m_val.group(2).strip()
                    exp_ref = cols[3] if len(cols) >= 4 else ""
                    exp_flag = cols[4] if len(cols) >= 5 else ""
                    key = name.lower()
                    if key not in seen_names:
                        seen_names.add(key)
                        ref, flag = _classify_analyte(name, val, unit, exp_ref, exp_flag)
                        extracted.append({"name": name, "value": val, "unit": unit, "ref_range": ref, "flag": flag})
                continue

        m = re.match(r"^\s*([A-Za-z0-9\-\s/().+]+?)\s*[:=]\s*([0-9]+(?:\.[0-9]+)?)\s*([A-Za-z0-9/%^.\-]+)?", line)
        if not m:
            continue
        name, val, unit = m.group(1).strip(), m.group(2).strip(), (m.group(3) or "").strip()
        if name.lower() in ("age", "patient", "ref", "date", "time", "mr", "phone"):
            continue
        m_ref = re.search(r"\[Ref:\s*([^\]]+)\]", line, flags=re.IGNORECASE)
        exp_ref = m_ref.group(1).strip() if m_ref else ""
        key = name.lower()
        if key in seen_names:
            continue
        seen_names.add(key)
        ref, flag = _classify_analyte(name, val, unit, exp_ref)
        extracted.append({"name": name, "value": val, "unit": unit, "ref_range": ref, "flag": flag})
    return extracted, _dedupe_str_list(alerts, max_items=8)


def evaluate_rx_safety_rules(
    prescribed_drugs: list[str],
    patient_allergies: list[str],
    active_meds: list[str],
    egfr_ml_min: float | None,
) -> dict[str, Any]:
    """Deterministic clinical safety rule engine for allergy, DDI, and renal dosing checks."""
    alerts: list[dict[str, str]] = []
    allergy_blob = " ".join(patient_allergies).lower()
    active_blob = " ".join(active_meds).lower()
    prescribed_lower = [d.lower() for d in prescribed_drugs]

    if "penicillin" in allergy_blob or "amoxicillin" in allergy_blob:
        for orig, low in zip(prescribed_drugs, prescribed_lower):
            if any(tok in low for tok in PENICILLIN_CLASS):
                alerts.append(
                    {
                        "severity": "CONTRAINDICATED",
                        "drug": orig,
                        "reason": (
                            f"Patient chart documents Penicillin hypersensitivity ({'; '.join(patient_allergies)}). "
                            f"Beta-lactam agent '{orig}' poses severe anaphylaxis risk."
                        ),
                        "suggested_alternative": "Azithromycin 500mg OD or Doxycycline 100mg BD (confirm with physician).",
                    }
                )

    if "sulfa" in allergy_blob or "sulfonamide" in allergy_blob:
        for orig, low in zip(prescribed_drugs, prescribed_lower):
            if any(tok in low for tok in ("cotrimoxazole", "septran", "bactrim", "sulfamethoxazole")):
                alerts.append(
                    {
                        "severity": "CONTRAINDICATED",
                        "drug": orig,
                        "reason": "Documented sulfonamide hypersensitivity in patient allergies.",
                        "suggested_alternative": "Non-sulfonamide alternative per culture/guideline.",
                    }
                )

    has_warfarin = "warfarin" in active_blob or any("warfarin" in x for x in prescribed_lower)
    if has_warfarin:
        for orig, low in zip(prescribed_drugs, prescribed_lower):
            if any(tok in low for tok in NSAID_CLASS):
                alerts.append(
                    {
                        "severity": "MAJOR",
                        "drug": f"{orig} + Warfarin",
                        "reason": "Concurrent systemic NSAID with Warfarin markedly increases GI mucosal bleeding and INR volatility.",
                        "suggested_alternative": "Acetaminophen (Paracetamol) 500mg-1g PRN (respect hepatic limits) & evaluate etiology.",
                    }
                )

    if egfr_ml_min is not None and egfr_ml_min < 45:
        for orig, low in zip(prescribed_drugs, prescribed_lower):
            if "metformin" in low:
                if egfr_ml_min < 30:
                    alerts.append(
                        {
                            "severity": "CONTRAINDICATED",
                            "drug": orig,
                            "reason": f"eGFR is {egfr_ml_min} mL/min (<30 mL/min). Metformin is contraindicated due to lactic acidosis risk.",
                            "suggested_alternative": "Hold Metformin; transition to renal-safe SGLT2i/DPP-4i or basal insulin.",
                        }
                    )
                else:
                    alerts.append(
                        {
                            "severity": "RENAL",
                            "drug": orig,
                            "reason": f"eGFR is {egfr_ml_min} mL/min (Stage 3b CKD). Reduce Metformin dose <= 1000mg/day.",
                            "suggested_alternative": "Reduce Metformin total daily dose <= 1000mg/day or hold if acute ischemia.",
                        }
                    )

    if any(a["severity"] in ("CONTRAINDICATED", "MAJOR") for a in alerts):
        overall_status = "HIGH_RISK"
    elif alerts:
        overall_status = "CAUTION"
    else:
        overall_status = "SAFE"

    return {
        "overall_status": overall_status,
        "alert_count": len(alerts),
        "alerts": alerts,
        "checked_against": {
            "allergies": patient_allergies,
            "active_meds": active_meds,
            "egfr_ml_min": egfr_ml_min,
        },
    }


def _extract_egfr_from_text(lab_notes: str) -> float | None:
    m = re.search(r"egfr[^0-9]{0,12}([0-9]+(?:\.[0-9]+)?)", lab_notes or "", flags=re.IGNORECASE)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    return None


class ClinicalModelPort(ABC):
    """Port for MedGemma clinical consultation, multimodal scanning, and decision support."""

    model_name: str
    inference_mode: str
    vision_ready: bool = False
    endpoint_url: str = ""

    @abstractmethod
    async def doctor_consult(
        self,
        patient_data: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
        extra_files: list[tuple[bytes, str, str]] | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def doctor_followup(self, patient_summary: str, prior_assessment: str, question: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def opd_brief(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def soap_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def radiology_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def lab_extract(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def rx_safety_check(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def intake_dictate(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_radiology_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        modality: str,
        clinical_indication: str,
        patient_mr_no: str,
        localize_anatomy: bool = False,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_radiology_volume(
        self,
        slices: list[tuple[bytes, str, str]],
        modality: str,
        anatomy_region: str,
        clinical_indication: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def compare_radiology_documents(
        self,
        prior_bytes: bytes,
        prior_mime: str,
        prior_name: str,
        current_bytes: bytes,
        current_mime: str,
        current_name: str,
        clinical_indication: str,
        interval_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_specialty_vision(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        specialty: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_lab_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_opd_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        document_type: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def scan_dental_image(
        self,
        file_bytes: bytes | None,
        mime_type: str | None,
        filename: str | None,
        image_type: str,
        chief_complaint: str,
        patient_allergies: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def audit_claim_billing(
        self,
        payload: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def optimize_beds_ot(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def plan_supply_blood_biomed(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def audit_hr_roster_payroll(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def query_coo_bi(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


class UnconfiguredMedGemmaAdapter(ClinicalModelPort):
    """Strict state when no live MedGemma endpoint is connected."""

    def __init__(self, model_name: str = DEFAULT_MEDGEMMA_MODEL) -> None:
        self.model_name = model_name
        self.inference_mode = "medgemma_not_connected"
        self.vision_ready = False
        self.endpoint_url = ""

    def _raise_missing(self) -> None:
        raise MedGemmaUnavailableError(
            "No live MedGemma 1.5 endpoint is connected. Click '🔗 Connect MedGemma' in the bottom-left sidebar and paste your Colab URL."
        )

    async def doctor_consult(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def doctor_followup(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def opd_brief(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def soap_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def radiology_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def lab_extract(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def rx_safety_check(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def intake_dictate(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_radiology_document(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_radiology_volume(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def compare_radiology_documents(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_specialty_vision(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_lab_document(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_opd_document(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def scan_dental_image(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def audit_claim_billing(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def optimize_beds_ot(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def plan_supply_blood_biomed(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def audit_hr_roster_payroll(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}

    async def query_coo_bi(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._raise_missing()
        return {}


class MedGemmaHttpAdapter(ClinicalModelPort):
    """Live OpenAI-compatible MedGemma 2 HTTP adapter."""

    def __init__(self, endpoint_url: str, model_name: str = DEFAULT_MEDGEMMA_MODEL, api_key: str = "") -> None:
        self.endpoint_url = endpoint_url.rstrip("/")
        self.model_name = model_name
        self.api_key = api_key
        self.inference_mode = "medgemma_live_endpoint"
        self.vision_ready = True
        self._engine_label = f"Live MedGemma ({self.model_name})"

    async def _ask_model(
        self,
        user_content: Any,
        max_tokens: int = 900,
        model_override: str | None = None,
    ) -> tuple[dict[str, Any] | None, str]:
        url = self.endpoint_url if self.endpoint_url.endswith("/chat/completions") else f"{self.endpoint_url}/v1/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        target_model = model_override or self.model_name
        body = {
            "model": target_model,
            "temperature": 0.1,
            "repetition_penalty": 1.15,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "user", "content": user_content},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=180.0) as client:
                resp = await client.post(url, headers=headers, json=body)
                resp.raise_for_status()
                raw_content = resp.json()["choices"][0]["message"]["content"]
                clean_text = _strip_thinking_tags(raw_content)
                return _extract_json_block(clean_text), clean_text
        except httpx.TimeoutException as exc:
            raise MedGemmaUnavailableError(
                f"Live MedGemma endpoint timed out after 180s ({self.endpoint_url}). "
                "If Colab T4 is still running on bfloat16, update Cell 4 to bnb_4bit_compute_dtype=torch.float16."
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise MedGemmaUnavailableError(
                f"Live MedGemma endpoint returned HTTP {exc.response.status_code}: {exc.response.text[:200]}"
            ) from exc
        except Exception as exc:
            raise MedGemmaUnavailableError(f"Could not reach live MedGemma endpoint ({self.endpoint_url}): {exc}") from exc

    def _build_multimodal_content(
        self,
        file_bytes: bytes | None,
        mime_type: str | None,
        prompt: str,
        extra_files: list[tuple[bytes, str, str]] | None = None,
    ) -> Any:
        blocks: list[dict[str, Any]] = []
        full_prompt = prompt
        attachments: list[tuple[bytes, str]] = []
        if file_bytes and mime_type:
            attachments.append((file_bytes, mime_type))
        if extra_files:
            for b, m, _ in extra_files:
                if b and m:
                    attachments.append((b, m))

        for raw_bytes, mtype in attachments:
            if mtype.startswith("image/"):
                b64 = base64.b64encode(raw_bytes).decode("ascii")
                blocks.append({"type": "image_url", "image_url": {"url": f"data:{mtype};base64,{b64}"}})
            elif mtype == "application/pdf":
                b64 = base64.b64encode(raw_bytes).decode("ascii")
                blocks.append({"type": "file_url", "file_url": {"url": f"data:application/pdf;base64,{b64}"}})
            elif mtype == "text/plain":
                decoded = raw_bytes.decode("utf-8", errors="replace")[:20000]
                full_prompt = f"{full_prompt}\n\n<clinical_document>\n{decoded}\n</clinical_document>"

        if blocks:
            return [{"type": "text", "text": full_prompt}, *blocks]
        return full_prompt

    @staticmethod
    def _build_extracted_chart_context(patient_data: dict[str, Any]) -> dict[str, str]:
        gender_str = str(patient_data.get("gender") or "")
        gender_short = gender_str[0].upper() if gender_str else ""
        return {
            "source": "Sehatyar HMS Doctor Dashboard",
            "patient_label": f"{patient_data.get('patient_name', 'Patient')} ({patient_data.get('age', '?')}{gender_short} · {patient_data.get('patient_mr_no', 'MR-111')})",
            "vitals_summary": f"BP {patient_data.get('bp', '-')} | HR {patient_data.get('hr', '-')} | SpO2 {patient_data.get('spo2', '-')} | Temp {patient_data.get('temp', '-')}",
            "allergies": str(patient_data.get("allergies") or "NKDA"),
            "active_meds": str(patient_data.get("current_meds") or "None listed"),
            "key_labs": str(patient_data.get("lab_notes") or "Pending"),
        }

    async def doctor_consult(
        self,
        patient_data: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
        extra_files: list[tuple[bytes, str, str]] | None = None,
    ) -> dict[str, Any]:
        allergies_list = [a.strip() for a in re.split(r"[,\n;]+", str(patient_data.get("allergies", ""))) if a.strip()]
        meds_list = [m.strip() for m in re.split(r"[,\n;]+", str(patient_data.get("current_meds", ""))) if m.strip()]
        egfr = _extract_egfr_from_text(str(patient_data.get("lab_notes", "")))
        rule_safety = evaluate_rx_safety_rules(meds_list, allergies_list, meds_list, egfr)
        chart_ctx = self._build_extracted_chart_context(patient_data)

        gender_str = str(patient_data.get("gender") or "")
        gender_short = gender_str[0].upper() if gender_str else ""
        parts = [
            f"HMS Patient Chart: {patient_data.get('patient_name', 'Patient')} {patient_data.get('age', '')}{gender_short}",
            f"BP {patient_data.get('bp', '')}",
            f"HR {patient_data.get('hr', '')}",
            f"SpO2 {patient_data.get('spo2', '')}",
            f"Complaint: {patient_data.get('chief_complaint', '')}",
        ]
        if patient_data.get("history"):
            parts.append(f"PMH: {patient_data['history']}")
        if patient_data.get("allergies"):
            parts.append(f"Allergies: {patient_data['allergies']}")
        if patient_data.get("current_meds"):
            parts.append(f"Meds: {patient_data['current_meds']}")
        if patient_data.get("physical_exam"):
            parts.append(f"Exam: {patient_data['physical_exam']}")
        if patient_data.get("lab_notes"):
            parts.append(f"Labs: {patient_data['lab_notes']}")
        attached_names = [n for n in ([filename] + [ef[2] for ef in (extra_files or [])]) if n]
        if attached_names:
            parts.append(f"Attached files: {', '.join(attached_names)}")

        sec6 = ", 6) Attached Scan Findings" if attached_names else ""
        prompt = (
            ", ".join(parts)
            + ".\nGive a concise clinical assessment (1 short line per bullet) with these 5 numbered sections: "
            f"1) Triage Risk, 2) Red Flags, 3) Top 3 Differential Diagnoses, 4) Urgent Workup, 5) Initial Management{sec6}."
        )

        content = self._build_multimodal_content(file_bytes, mime_type, prompt, extra_files=extra_files)
        parsed, raw_text = await self._ask_model(content, max_tokens=720)

        if not parsed:
            parsed = _parse_clinical_prose_into_consult(raw_text)

        rule_alert_strings = [
            f"[{a['severity']}] {a['drug']}: {a['reason']} -> Alt: {a['suggested_alternative']}"
            for a in rule_safety["alerts"]
        ]

        if parsed:
            model_alerts = _dedupe_str_list(parsed.get("medication_allergy_alerts"), max_items=8)
            combined_alerts = _dedupe_str_list(rule_alert_strings + model_alerts, max_items=10)
            seen_dx: set[str] = set()
            clean_diffs: list[dict[str, Any]] = []
            for dx in (parsed.get("differential_diagnoses") or []):
                if not isinstance(dx, dict) or not dx.get("condition") or not str(dx.get("reasoning") or "").strip():
                    continue
                ckey = str(dx["condition"]).strip().lower()
                if ckey in seen_dx:
                    continue
                seen_dx.add(ckey)
                clean_diffs.append(dx)
            return {
                "patient_mr_no": patient_data.get("patient_mr_no", "MR-111-04821"),
                "patient_name": patient_data.get("patient_name", "Patient"),
                "extracted_chart_context": chart_ctx,
                "triage_risk": str(parsed.get("triage_risk") or ("HIGH" if rule_alert_strings else "MODERATE")).upper(),
                "red_flags": _dedupe_str_list(parsed.get("red_flags"), max_items=6) or (rule_alert_strings[:2] if rule_alert_strings else []),
                "differential_diagnoses": clean_diffs,
                "recommended_workup": _dedupe_str_list(parsed.get("recommended_workup"), max_items=8),
                "treatment_plan": _dedupe_str_list(parsed.get("treatment_plan"), max_items=8),
                "medication_allergy_alerts": combined_alerts,
                "attached_document_findings": parsed.get("attached_document_findings") or (f"Reviewed {', '.join(attached_names)}" if attached_names else None),
                "patient_counseling_en": str(parsed.get("patient_counseling_en") or ""),
                "patient_counseling_urdu": str(parsed.get("patient_counseling_urdu") or ""),
                "raw_medgemma_text": raw_text,
                "scan_engine": self._engine_label,
            }

        clean_prose = _humanize_fallback_text(raw_text)
        return {
            "patient_mr_no": patient_data.get("patient_mr_no", "MR-111-04821"),
            "patient_name": patient_data.get("patient_name", "Patient"),
            "extracted_chart_context": chart_ctx,
            "triage_risk": "HIGH" if rule_alert_strings else "MODERATE",
            "red_flags": rule_alert_strings,
            "differential_diagnoses": [
                {
                    "condition": "MedGemma Clinical Assessment (Prose Response)",
                    "likelihood": "Clinician Review",
                    "reasoning": clean_prose,
                }
            ],
            "recommended_workup": [],
            "treatment_plan": [],
            "medication_allergy_alerts": rule_alert_strings,
            "attached_document_findings": f"Analyzed {', '.join(attached_names)}" if attached_names else None,
            "patient_counseling_en": "",
            "patient_counseling_urdu": "",
            "raw_medgemma_text": clean_prose,
            "scan_engine": self._engine_label,
        }

    async def doctor_followup(self, patient_summary: str, prior_assessment: str, question: str) -> dict[str, Any]:
        prompt = (
            f"Patient Summary: {patient_summary[:1400]}\n"
            f"Prior Assessment: {prior_assessment[:1200]}\n"
            f"Doctor Question: {question}\n"
            "Answer concisely with these 3 numbered sections: "
            "1) Direct Answer, 2) Key Clinical Points (max 4 short bullets), 3) Guideline Reference."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=550)
        if parsed and parsed.get("answer"):
            return {
                "question": question,
                "answer": str(parsed["answer"]),
                "key_points": _dedupe_str_list(parsed.get("key_points"), max_items=5),
                "guideline_reference": str(parsed.get("guideline_reference") or ""),
                "raw_medgemma_text": raw_text,
                "scan_engine": self._engine_label,
            }
        prose = _parse_followup_prose(raw_text)
        return {
            "question": question,
            "answer": prose["answer"],
            "key_points": prose["key_points"],
            "guideline_reference": prose["guideline_reference"],
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def opd_brief(self, payload: dict[str, Any]) -> dict[str, Any]:
        vitals = payload.get("vitals") or {}
        vitals_str = f"BP {vitals.get('bp', '-')}, HR {vitals.get('hr', '-')}, SpO2 {vitals.get('spo2', '-')}" if isinstance(vitals, dict) else str(vitals)
        allergies = payload.get("allergies") or "None recorded"
        allergy_str = ", ".join(allergies) if isinstance(allergies, list) else str(allergies)
        history = payload.get("history") or ""
        history_str = ", ".join(history) if isinstance(history, list) else str(history)
        prompt = (
            f"OPD Chart: Complaint={payload.get('chief_complaint', '')}. Vitals={vitals_str}. "
            f"History={history_str}. Allergies={allergy_str}. Labs={payload.get('recent_labs', '')}.\n"
            "Summarize concisely directly (no preamble) with 4 numbered sections: "
            "1) Risk Level (ROUTINE/MODERATE/HIGH), 2) Key Chart Highlights (3 short bullets), 3) Red Flags, 4) Suggested Workup."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=520)
        if parsed and parsed.get("brief_bullets"):
            parsed.setdefault("patient_mr_no", payload.get("patient_mr_no", ""))
            parsed["scan_engine"] = self._engine_label
            return parsed
        res = _parse_opd_brief_prose(raw_text, payload)
        res["raw_medgemma_text"] = _humanize_fallback_text(raw_text)
        res["scan_engine"] = self._engine_label
        return res

    async def soap_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        dictation = str(payload.get("dictation_text") or "")
        vitals = payload.get("vitals") or {}
        vitals_str = f"BP {vitals.get('bp', '-')}, HR {vitals.get('hr', '-')}, SpO2 {vitals.get('spo2', '-')}" if isinstance(vitals, dict) else str(vitals)
        allergies_str = str(payload.get("allergies") or "None recorded")
        prompt = (
            f"Clinical note: {dictation}. Vitals: {vitals_str}. Allergies: {allergies_str}.\n"
            "Write a concise SOAP note directly (no preamble) with these 5 numbered sections: "
            "1) Subjective, 2) Objective, 3) Assessment, 4) Plan, 5) ICD-10 Codes."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=560)
        if parsed and isinstance(parsed.get("soap"), dict):
            parsed.setdefault("patient_mr_no", payload.get("patient_mr_no", ""))
            parsed["scan_engine"] = self._engine_label
            return parsed
        res = _parse_soap_prose(raw_text, payload)
        res["raw_medgemma_text"] = _humanize_fallback_text(raw_text)
        res["scan_engine"] = self._engine_label
        return res

    async def radiology_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = payload.get("order_id", "RAD-111-901")
        study = RADIOLOGY_STUDIES.get(order_id) or {}
        merged = {**study, **payload}
        prompt = (
            f"Radiology Study: {merged.get('study_name', 'Study')} ({merged.get('modality', 'X-ray')}), "
            f"Indication: {merged.get('clinical_indication', '')}, "
            f"Image Notes: {merged.get('image_summary', '')}.\n"
            "Draft a concise preliminary radiology report with these 4 numbered sections: "
            "1) Criticality (CRITICAL/URGENT/ROUTINE), 2) Key Findings (short bullets), 3) Impression, 4) Recommended Follow-Up."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=550)
        if parsed and parsed.get("findings"):
            parsed.update({
                "order_id": order_id,
                "patient_mr_no": payload.get("patient_mr_no") or study.get("patient_mr_no", ""),
                "modality": payload.get("modality") or study.get("modality", "X-ray"),
                "scan_engine": self._engine_label,
            })
            return parsed
        prose = _parse_radiology_prose(raw_text)
        return {
            "order_id": order_id,
            "patient_mr_no": payload.get("patient_mr_no") or study.get("patient_mr_no", ""),
            "modality": payload.get("modality") or study.get("modality", "X-ray"),
            "study_name": payload.get("study_name", study.get("study_name", "Radiology Study")),
            "criticality": prose["criticality"],
            "findings": prose["findings"],
            "impression": prose["impression"],
            "recommended_followup": prose["recommended_followup"],
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def lab_extract(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = payload.get("order_id", "LAB-111-512")
        preset = LAB_ORDERS.get(order_id) or {}
        raw_ocr = str(payload.get("raw_ocr_text") or preset.get("raw_ocr_text") or "")
        extracted, rule_alerts = _parse_lab_ocr_text(raw_ocr)
        prompt = (
            f"Lab Panel: {payload.get('panel_name') or preset.get('panel_name', 'Lab Panel')}\n"
            f"Lab Slip Text:\n{raw_ocr or json.dumps(payload)}\n\n"
            "Interpret these lab results concisely with these 3 numbered sections: "
            "1) Critical Alerts (short bullets), 2) Clinical Summary (2 concise sentences), 3) Recommended Follow-Up (short bullets)."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=550)
        if parsed and parsed.get("clinical_summary"):
            return {
                "order_id": order_id,
                "patient_mr_no": payload.get("patient_mr_no") or preset.get("patient_mr_no", ""),
                "panel_name": parsed.get("panel_name") or payload.get("panel_name") or preset.get("panel_name", "Lab Panel"),
                "extracted_tests": parsed.get("extracted_tests") or extracted,
                "critical_alerts": _dedupe_str_list(rule_alerts + list(parsed.get("critical_alerts") or []), max_items=8),
                "clinical_summary": str(parsed.get("clinical_summary") or ""),
                "followup_actions": _dedupe_str_list(parsed.get("followup_actions"), max_items=5),
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        prose = _parse_lab_prose(raw_text, fallback_ocr_text=raw_ocr)
        return {
            "order_id": order_id,
            "patient_mr_no": payload.get("patient_mr_no") or preset.get("patient_mr_no", ""),
            "panel_name": payload.get("panel_name") or preset.get("panel_name") or prose["panel_name"],
            "extracted_tests": prose["extracted_tests"] or extracted,
            "critical_alerts": _dedupe_str_list(rule_alerts + prose["critical_alerts"], max_items=8),
            "clinical_summary": prose["clinical_summary"],
            "followup_actions": prose["followup_actions"],
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def rx_safety_check(self, payload: dict[str, Any]) -> dict[str, Any]:
        rx_id = payload.get("rx_id", "RX-111-772")
        preset = PHARMACY_PRESCRIPTIONS.get(rx_id) or next(iter(PHARMACY_PRESCRIPTIONS.values()))
        prescribed = payload.get("prescribed_drugs") or preset["prescribed_drugs"]
        allergies = payload.get("patient_allergies") if payload.get("patient_allergies") is not None else preset["patient_allergies"]
        active = payload.get("active_meds") if payload.get("active_meds") is not None else preset["active_meds"]
        egfr = payload.get("egfr_ml_min") if payload.get("egfr_ml_min") is not None else preset["egfr_ml_min"]

        rule_result = evaluate_rx_safety_rules(prescribed, allergies, active, egfr)
        flags_plain = "; ".join(f"{a['severity']} {a['drug']}" for a in rule_result["alerts"]) or "None"
        prompt = (
            f"Prescribed drugs: {', '.join(prescribed)}. "
            f"Allergies: {', '.join(allergies) or 'None'}. "
            f"Active meds: {', '.join(active) or 'None'}. "
            f"eGFR: {egfr} mL/min. Detected flags: {flags_plain}.\n"
            "Write a concise pharmacology action note directly (no preamble) with these 3 numbered sections: "
            "1) Immediate Safety Risk, 2) Safe Alternative Regimen, 3) Monitoring Advice."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=420)
        note, bullets = _parse_rx_note_prose(raw_text)
        if parsed and parsed.get("medgemma_clinical_note"):
            note = str(parsed["medgemma_clinical_note"])
        rule_result["rx_id"] = rx_id
        rule_result["patient_mr_no"] = payload.get("patient_mr_no") or preset["patient_mr_no"]
        rule_result["prescribed_drugs"] = prescribed
        rule_result["medgemma_clinical_note"] = note
        rule_result["pharmacology_bullets"] = bullets
        rule_result["scan_engine"] = self._engine_label
        return rule_result

    async def intake_dictate(self, payload: dict[str, Any]) -> dict[str, Any]:
        spoken = str(payload.get("spoken_text", ""))
        prompt = (
            f"Patient intake transcript (Urdu/Roman Urdu/English): {spoken}\n"
            "Structure this hospital intake concisely with these 5 numbered sections: "
            "1) Suggested Department (Cardiology / Paediatrics / General Medicine / Emergency), "
            "2) Suggested Priority (Routine / Urgent / Emergency), "
            "3) Detected Allergies, "
            "4) English Clinical Note, "
            "5) Urdu Note (concise Urdu script)."
        )
        parsed, raw_text = await self._ask_model(prompt, max_tokens=550)
        if parsed and parsed.get("english_note"):
            parsed["scan_engine"] = self._engine_label
            return parsed
        res = _parse_intake_prose(raw_text, spoken_text=spoken)
        res["raw_medgemma_text"] = _humanize_fallback_text(raw_text)
        res["scan_engine"] = self._engine_label
        return res

    @staticmethod
    def _sanitize_boxes(raw_boxes: Any) -> list[dict[str, Any]]:
        if not isinstance(raw_boxes, list):
            return []
        clean: list[dict[str, Any]] = []
        for item in raw_boxes:
            if not isinstance(item, dict):
                continue
            coords = item.get("box_2d")
            if not isinstance(coords, (list, tuple)) or len(coords) != 4:
                continue
            try:
                nums = [max(0.0, min(1000.0, float(v))) for v in coords]
            except (TypeError, ValueError):
                continue
            ymin, xmin, ymax, xmax = nums
            if ymin >= ymax or xmin >= xmax:
                continue
            status = str(item.get("status") or "NORMAL").upper()
            if status not in ("ABNORMAL", "NORMAL"):
                status = "ABNORMAL" if "abnormal" in status.lower() else "NORMAL"
            clean.append(
                {
                    "label": str(item.get("label") or "Anatomical Region")[:80],
                    "box_2d": [round(ymin, 1), round(xmin, 1), round(ymax, 1), round(xmax, 1)],
                    "status": status,
                    "note": str(item.get("note") or "")[:200],
                }
            )
        return clean

    async def scan_radiology_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        modality: str,
        clinical_indication: str,
        patient_mr_no: str,
        localize_anatomy: bool = False,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        loc_clause = (
            ", 6) Anatomical Bounding Boxes (one per line: Label [ABNORMAL|NORMAL]: [ymin, xmin, ymax, xmax] - short note using 0-1000 coordinates)"
            if localize_anatomy
            else ""
        )
        prompt = (
            f"Analyze uploaded {modality} medical scan ({filename}). Indication: {clinical_indication or 'Not provided'}.\n"
            "Describe ONLY visible findings concisely using these numbered sections: "
            f"1) Criticality (CRITICAL/URGENT/ROUTINE), 2) Key Findings, 3) Impression, 4) Recommended Follow-Up, 5) Clinical Correlation Questions{loc_clause}."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        parsed, raw_text = await self._ask_model(content, max_tokens=720)
        if parsed and parsed.get("findings"):
            return {
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                "modality": modality,
                "study_name": parsed.get("study_name") or f"{modality}: {filename}",
                "criticality": str(parsed.get("criticality") or "ROUTINE").upper(),
                "findings": _dedupe_str_list(parsed.get("findings"), max_items=8),
                "impression": str(parsed.get("impression") or "Radiologist review required."),
                "recommended_followup": str(parsed.get("recommended_followup") or "Correlate clinically."),
                "doctor_questions_to_correlate": _dedupe_str_list(parsed.get("doctor_questions_to_correlate"), max_items=5),
                "bounding_boxes": self._sanitize_boxes(parsed.get("bounding_boxes")) if localize_anatomy else [],
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        prose = _parse_radiology_prose(raw_text)
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "modality": modality,
            "study_name": f"{modality}: {filename}",
            "criticality": prose["criticality"],
            "findings": prose["findings"],
            "impression": prose["impression"],
            "recommended_followup": prose["recommended_followup"],
            "doctor_questions_to_correlate": prose["doctor_questions_to_correlate"],
            "bounding_boxes": self._sanitize_boxes(prose["bounding_boxes"]) if localize_anatomy else [],
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def scan_radiology_volume(
        self,
        slices: list[tuple[bytes, str, str]],
        modality: str,
        anatomy_region: str,
        clinical_indication: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        filenames = [name for _, _, name in slices]
        prompt = (
            f"You are analyzing a contiguous block of {len(slices)} {modality} slices from the {anatomy_region or 'target anatomy'}. "
            f"Clinical indication: {clinical_indication or 'Evaluate for focal lesion or acute pathology'}. "
            "Based ONLY on the visual evidence in these slices, respond concisely with these 5 numbered sections: "
            "1) Criticality (CRITICAL/URGENT/ROUTINE), 2) Key Findings, 3) Impression, 4) Recommended Follow-Up, 5) Clinical Correlation Questions."
        )
        content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
        for raw_bytes, mtype, _ in slices:
            b64 = base64.b64encode(raw_bytes).decode("ascii")
            content.append({"type": "image_url", "image_url": {"url": f"data:{mtype};base64,{b64}"}})

        parsed, raw_text = await self._ask_model(content, max_tokens=720)
        prose = _parse_radiology_prose(raw_text) if not (parsed and parsed.get("findings")) else {}
        return {
            "patient_mr_no": patient_mr_no,
            "modality": modality,
            "anatomy_region": anatomy_region or "Diagnostic Region",
            "slice_count": len(slices),
            "filenames": filenames,
            "study_name": f"{modality} Multi-Slice Volume ({len(slices)} slices · {anatomy_region or 'Series'})",
            "criticality": str((parsed or {}).get("criticality") or prose.get("criticality") or "URGENT").upper(),
            "findings": _dedupe_str_list((parsed or {}).get("findings") or prose.get("findings"), max_items=8),
            "impression": str((parsed or {}).get("impression") or prose.get("impression") or ""),
            "recommended_followup": str((parsed or {}).get("recommended_followup") or prose.get("recommended_followup") or "Correlate clinically."),
            "doctor_questions_to_correlate": _dedupe_str_list((parsed or {}).get("doctor_questions_to_correlate") or prose.get("doctor_questions_to_correlate"), max_items=5),
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def compare_radiology_documents(
        self,
        prior_bytes: bytes,
        prior_mime: str,
        prior_name: str,
        current_bytes: bytes,
        current_mime: str,
        current_name: str,
        clinical_indication: str,
        interval_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        prior_b64 = base64.b64encode(prior_bytes).decode("ascii")
        curr_b64 = base64.b64encode(current_bytes).decode("ascii")
        prompt = (
            "Compare Image 1 (PRIOR baseline scan) against Image 2 (CURRENT follow-up scan) for interval change. "
            f"Indication: {clinical_indication or 'Follow-up comparison'}. Interval: {interval_notes or 'Not provided'}.\n"
            "Respond concisely with these 6 numbered sections: "
            "1) Progression Status (IMPROVED/STABLE/WORSENED/NEW_FINDING), 2) Prior Scan Summary, 3) Current Scan Summary, 4) Interval Changes, 5) Clinical Impression, 6) Recommended Action."
        )
        content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{prior_mime};base64,{prior_b64}"}},
            {"type": "image_url", "image_url": {"url": f"data:{current_mime};base64,{curr_b64}"}},
        ]
        parsed, raw_text = await self._ask_model(content, max_tokens=700)
        if parsed and (parsed.get("interval_changes") or parsed.get("clinical_impression")):
            return {
                "patient_mr_no": patient_mr_no,
                "prior_filename": prior_name,
                "current_filename": current_name,
                "progression_status": str(parsed.get("progression_status") or "STABLE").upper(),
                "prior_summary": str(parsed.get("prior_summary") or ""),
                "current_summary": str(parsed.get("current_summary") or ""),
                "interval_changes": _dedupe_str_list(parsed.get("interval_changes"), max_items=8),
                "clinical_impression": str(parsed.get("clinical_impression") or "Radiologist review required."),
                "recommended_action": str(parsed.get("recommended_action") or "Correlate clinically."),
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        prose = _parse_longitudinal_prose(raw_text)
        return {
            "patient_mr_no": patient_mr_no,
            "prior_filename": prior_name,
            "current_filename": current_name,
            **prose,
            "prior_summary": prose["prior_summary"] or f"Baseline image: {prior_name}",
            "current_summary": prose["current_summary"] or f"Follow-up image: {current_name}",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def scan_specialty_vision(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        specialty: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        if specialty == "ophthalmology":
            prompt = (
                f"Evaluate this retinal fundus image ({filename}) for diabetic retinopathy and optic/macular findings. "
                f"Notes: {clinical_notes or 'Diabetic eye screening'}.\n"
                "Respond concisely with these 6 numbered sections: "
                "1) DR Grade (No DR/Mild NPDR/Moderate NPDR/Severe NPDR/Proliferative DR), 2) Urgency (ROUTINE_ANNUAL/OPHTHALMOLOGY_REFERRAL/URGENT_RETINA), 3) Retinal Findings, 4) Clinical Impression, 5) Recommended Follow-Up, 6) Patient Advice."
            )
            content = self._build_multimodal_content(file_bytes, mime_type, prompt)
            parsed, raw_text = await self._ask_model(content, max_tokens=680)
            if parsed and (parsed.get("dr_grade") or parsed.get("fundus_findings")):
                return {
                    "specialty": "ophthalmology",
                    "patient_mr_no": patient_mr_no,
                    "filename": filename,
                    "file_size_kb": size_kb,
                    "dr_grade": str(parsed.get("dr_grade") or "Unable to Grade"),
                    "urgency": str(parsed.get("urgency") or "OPHTHALMOLOGY_REFERRAL").upper(),
                    "fundus_findings": _dedupe_str_list(parsed.get("fundus_findings"), max_items=8),
                    "clinical_impression": str(parsed.get("clinical_impression") or ""),
                    "recommended_followup": str(parsed.get("recommended_followup") or "Confirm with dilated slit-lamp exam."),
                    "patient_advice_en": str(parsed.get("patient_advice_en") or ""),
                    "patient_advice_urdu": str(parsed.get("patient_advice_urdu") or ""),
                    "raw_medgemma_text": _humanize_fallback_text(raw_text),
                    "scan_engine": self._engine_label,
                }
            prose = _parse_ophthalmology_prose(raw_text)
            return {
                "specialty": "ophthalmology",
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                **prose,
                "patient_advice_urdu": "",
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }

        prompt = (
            f"Evaluate this dermatology skin lesion image ({filename}). Notes: {clinical_notes or 'Dermatology lesion evaluation'}.\n"
            "Respond concisely with these 6 numbered sections: "
            "1) Urgency (ROUTINE/URGENT/SUSPICIOUS_LESION), 2) Morphology Description, 3) Top 3 Differential Diagnoses (Condition: reasoning), 4) Red Flags, 5) Recommended Management, 6) Patient Advice."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        parsed, raw_text = await self._ask_model(content, max_tokens=680)
        if parsed and (parsed.get("differential_diagnoses") or parsed.get("morphology_description")):
            return {
                "specialty": "dermatology",
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                "urgency": str(parsed.get("urgency") or "ROUTINE").upper(),
                "morphology_description": str(parsed.get("morphology_description") or ""),
                "differential_diagnoses": list(parsed.get("differential_diagnoses") or []),
                "red_flags": _dedupe_str_list(parsed.get("red_flags"), max_items=6),
                "recommended_management": _dedupe_str_list(parsed.get("recommended_management"), max_items=6),
                "patient_advice_en": str(parsed.get("patient_advice_en") or ""),
                "patient_advice_urdu": str(parsed.get("patient_advice_urdu") or ""),
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        prose = _parse_dermatology_prose(raw_text)
        return {
            "specialty": "dermatology",
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            **prose,
            "patient_advice_urdu": "",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def scan_lab_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        prompt = (
            f"Extract and interpret all laboratory values from uploaded file ({filename}). Context: {clinical_context or 'Clinical review'}.\n"
            "Respond concisely with these 4 numbered sections: "
            "1) Panel Name, 2) Extracted Tests (one line per test: Test Name | Value | Unit | Ref Range | NORMAL/HIGH/LOW/CRITICAL), 3) Critical Alerts, 4) Clinical Summary."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        parsed, raw_text = await self._ask_model(content, max_tokens=700)
        if parsed and "extracted_tests" in parsed:
            return {
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                "panel_name": parsed.get("panel_name") or f"Lab Report: {filename}",
                "extracted_tests": list(parsed.get("extracted_tests") or []),
                "critical_alerts": list(parsed.get("critical_alerts") or []),
                "clinical_summary": str(parsed.get("clinical_summary") or "Verify against original lab report."),
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        txt_fallback = file_bytes.decode("utf-8", errors="replace") if mime_type == "text/plain" else ""
        prose = _parse_lab_prose(raw_text, fallback_ocr_text=txt_fallback)
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "panel_name": prose["panel_name"] or f"Lab Report: {filename}",
            "extracted_tests": prose["extracted_tests"],
            "critical_alerts": prose["critical_alerts"],
            "clinical_summary": prose["clinical_summary"],
            "followup_actions": prose["followup_actions"],
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def scan_opd_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        document_type: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        prompt = (
            f"Summarize uploaded OPD document ({filename}, type: {document_type}) for Dr.Zohaib. Context: {clinical_context or 'OPD consult'}.\n"
            "Respond concisely with these 6 numbered sections: "
            "1) Document Type, 2) Risk Level (ROUTINE/MODERATE/HIGH), 3) Key Findings, 4) Abnormal Values, 5) Clinical Takeaway, 6) Suggested Next Steps."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        parsed, raw_text = await self._ask_model(content, max_tokens=680)
        if parsed and parsed.get("key_findings"):
            return {
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                "document_type": parsed.get("detected_document_type") or document_type,
                "risk_level": str(parsed.get("risk_level") or "ROUTINE").upper(),
                "key_findings": list(parsed.get("key_findings") or []),
                "abnormal_values": list(parsed.get("abnormal_values") or []),
                "clinical_takeaway_for_dr": str(parsed.get("clinical_takeaway_for_dr") or "Clinician verification required."),
                "suggested_next_steps": list(parsed.get("suggested_next_steps") or []),
                "raw_medgemma_text": _humanize_fallback_text(raw_text),
                "scan_engine": self._engine_label,
            }
        prose = _parse_opd_doc_prose(raw_text, default_type=document_type)
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            **prose,
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    @staticmethod
    def _dental_allergy_alerts(patient_allergies: str) -> list[str]:
        low = (patient_allergies or "").lower()
        alerts: list[str] = []
        if "penicillin" in low or "amoxicillin" in low:
            alerts.append(
                "[CONTRAINDICATED] Amoxicillin / Augmentin avoided due to documented Penicillin hypersensitivity -> Safe Alt: Clindamycin 300mg TDS or Azithromycin 500mg OD (verify with dentist)."
            )
        if "sulfa" in low or "sulfonamide" in low:
            alerts.append("[CONTRAINDICATED] Avoid sulfonamide agents due to documented sulfa allergy.")
        return alerts

    async def scan_dental_image(
        self,
        file_bytes: bytes | None,
        mime_type: str | None,
        filename: str | None,
        image_type: str,
        chief_complaint: str,
        patient_allergies: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1) if file_bytes else 0.0
        type_labels = {
            "opg": "Panoramic Dental X-Ray (OPG)",
            "periapical": "Periapical / Bitewing Dental Radiograph",
            "intraoral": "Intraoral Clinical Photograph",
            "text_consult": "Dental Clinical Consultation",
        }
        study_label = type_labels.get(image_type, "Dental Diagnostic Evaluation")
        prompt = (
            f"Evaluate this {study_label}{f' ({filename})' if filename else ''} for dental clinical decision support.\n"
            f"Chief Complaint: {chief_complaint or 'Dental pain / screening'}. "
            f"Allergies: {patient_allergies or 'NKDA'}. "
            f"Notes: {clinical_notes or 'None'}.\n"
            "Respond concisely with these 6 numbered sections: "
            "1) Urgency (ROUTINE/URGENT/EMERGENCY_DENTAL), "
            "2) Affected Regions / Teeth, "
            "3) Key Dental Findings, "
            "4) Differential Diagnoses, "
            "5) Recommended Dental Management, "
            "6) Patient Advice."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        parsed, raw_text = await self._ask_model(content, max_tokens=680)
        prose = _parse_dental_prose(raw_text, image_type=image_type) if not parsed else parsed
        return {
            "specialty": "dental",
            "patient_mr_no": patient_mr_no,
            "image_type": image_type,
            "filename": filename or "Clinical Chart Only",
            "file_size_kb": size_kb,
            "urgency": str(prose.get("urgency") or "ROUTINE").upper(),
            "affected_regions": _dedupe_str_list(prose.get("affected_regions"), max_items=8),
            "dental_findings": _dedupe_str_list(prose.get("dental_findings"), max_items=8) or [_humanize_fallback_text(raw_text)],
            "differential_diagnoses": list(prose.get("differential_diagnoses") or []),
            "allergy_alerts": self._dental_allergy_alerts(patient_allergies),
            "recommended_management": _dedupe_str_list(prose.get("recommended_management"), max_items=6),
            "patient_advice_en": str(prose.get("patient_advice_en") or ""),
            "routed_model": self.model_name,
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    @staticmethod
    def _format_rag_context(rag_docs: list[dict[str, Any]]) -> str:
        return "\n".join(f"- [{d['source_ref']}] {d['snippet']}" for d in rag_docs)

    async def audit_claim_billing(
        self,
        payload: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
    ) -> dict[str, Any]:
        line_items = payload.get("line_items") or []
        panel_type = str(payload.get("panel_type") or "Sehat Card Plus (KP SSP)")
        panel_cap = float(payload.get("panel_cap_pkr") or 120000)
        attached_docs = list(payload.get("attached_docs") or [])
        if filename:
            attached_docs.append(f"Uploaded Supporting Doc: {filename}")
        fin = evaluate_claim_rules(line_items, panel_type, panel_cap, attached_docs)

        rag_query = f"{panel_type} {payload.get('clinical_summary', '')} {' '.join(attached_docs)}"
        rag_docs = retrieve_hospital_rag(rag_query, category="claims", top_k=2)
        items_text = "; ".join(
            f"{it['item']} x{it['qty']} = PKR {it['line_total_pkr']:,}" for it in fin["line_items"]
        )
        prompt = (
            f"TALHA HOSPITAL Panels & Billing Pre-Audit ({payload.get('claim_id', 'CLM-111')}).\n"
            f"Patient: {payload.get('patient_name', 'Patient')} ({payload.get('patient_mr_no', '')}). Panel: {panel_type} (Cap PKR {fin['panel_cap_pkr']:,}).\n"
            f"Clinical Summary: {payload.get('clinical_summary', '')}\n"
            f"Bill Items (Gross PKR {fin['gross_total_pkr']:,}, Panel Covers PKR {fin['panel_covered_pkr']:,}, Co-pay PKR {fin['patient_copay_pkr']:,}): {items_text}\n"
            f"Attached Docs: {', '.join(attached_docs) or 'None'}. Deterministic Missing Docs: {', '.join(fin['missing_mandatory_docs']) or 'None'}.\n"
            f"Hospital SOP Context:\n{self._format_rag_context(rag_docs)}\n\n"
            "Respond concisely with these 5 numbered sections: "
            "1) Claim Status, 2) ICD-10 Candidates, 3) Rejection Risks, 4) Revenue Recovery, 5) Recommended Actions."
        )
        content = self._build_multimodal_content(file_bytes, mime_type, prompt)
        _, raw_text = await self._ask_model(content, max_tokens=680)
        parsed = _parse_claims_prose(raw_text)
        return {
            "ops_module": "claims",
            "claim_id": str(payload.get("claim_id") or "CLM-111-881"),
            "patient_mr_no": str(payload.get("patient_mr_no") or "MR-111-04821"),
            "patient_name": str(payload.get("patient_name") or "Patient"),
            "panel_type": panel_type,
            "attached_docs": attached_docs,
            "financial_summary": fin,
            "claim_status": fin["deterministic_status"],
            "claim_status_note": parsed["claim_status_note"],
            "icd10_codes": parsed["icd10_codes"],
            "rejection_risks": _dedupe_str_list(fin["missing_mandatory_docs"] + parsed["rejection_risks"], max_items=7),
            "revenue_recovery": parsed["revenue_recovery"],
            "recommended_actions": parsed["recommended_actions"],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_claim_ledger()",
                "retrieve_sehat_card_tariff_rag()",
                "validate_mandatory_preauth_docs()",
                "stage_claim_batch_draft()",
            ],
            "approval_draft_label": "Draft Claim Batch Ready for Billing & MS Sign-Off",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def optimize_beds_ot(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or BEDS_OT_DATA["cases"][0]["request_text"])
        rag_docs = retrieve_hospital_rag(req_text, category="beds_ot", top_k=2)
        ward_summary = "; ".join(
            f"{w['name']}: {w['occupied']}/{w['total']} ({w['available_beds']} free, {w['stepdown_ready']} stepdown-ready)"
            for w in BEDS_OT_DATA["wards"]
        )
        ot_summary = "; ".join(f"{r['room']}: {r['status']} ({r['current_case']})" for r in BEDS_OT_DATA["ot_rooms"])
        prompt = (
            f"TALHA HOSPITAL 132-Bed IPD & 6-Room OT Coordinator.\n"
            f"Request: {req_text}\n"
            f"Current Ward Status: {ward_summary}\n"
            f"Current 6-Room OT Board: {ot_summary}\n"
            f"Hospital Policy Context:\n{self._format_rag_context(rag_docs)}\n\n"
            "Respond concisely with these 6 numbered sections: "
            "1) Urgency (ROUTINE/URGENT/CRITICAL), 2) Recommended Ward, 3) Bed Allocation Plan, "
            "4) OT Schedule Plan, 5) Step-Down / Discharge Candidates, 6) WHO Safety Checks."
        )
        _, raw_text = await self._ask_model(prompt, max_tokens=680)
        parsed = _parse_beds_ot_prose(raw_text)
        return {
            "ops_module": "beds_ot",
            "patient_mr_no": str(payload.get("patient_mr_no") or "MR-111-04821"),
            "scenario_type": str(payload.get("scenario_type") or "IPD & OT Optimization"),
            **parsed,
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_132_bed_ward_matrix()",
                "get_6_room_ot_schedule()",
                "retrieve_ipd_ot_sop_rag()",
                "propose_bed_and_ot_draft()",
            ],
            "approval_draft_label": "Draft Bed Transfer & OT Slot Ready for Nursing Supervisor / OT Coordinator Approval",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def plan_supply_blood_biomed(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or SUPPLY_DATA["cases"][0]["request_text"])
        low_items = payload.get("low_stock_items") or SUPPLY_DATA["low_stock_items"]
        blood_alerts = payload.get("blood_bank_alerts") or SUPPLY_DATA["blood_bank_alerts"]
        biomed_alerts = payload.get("biomed_alerts") or SUPPLY_DATA["biomed_alerts"]
        po_rules = evaluate_supply_po_rules(low_items, blood_alerts, biomed_alerts)
        rag_docs = retrieve_hospital_rag(req_text, category="supply", top_k=2)

        items_text = "; ".join(
            f"{it['name']} (Stock {it['current_stock']}/{it['reorder_level']}, Order {it['suggested_order_qty']} @ PKR {it['unit_pkr']})"
            for it in po_rules["po_line_items"]
        )
        prompt = (
            f"TALHA HOSPITAL Pharmacy Procurement (172-Item Formulary), 8x5 Blood Bank & BioMed Operations.\n"
            f"Operations Prompt: {req_text}\n"
            f"Low Stock Items (Deterministic Draft PO Total PKR {po_rules['draft_po_total_pkr']:,}): {items_text}\n"
            f"Blood Bank Alerts: {'; '.join(blood_alerts)}\n"
            f"BioMed Alerts: {'; '.join(biomed_alerts)}\n"
            f"Hospital SOP Context:\n{self._format_rag_context(rag_docs)}\n\n"
            "Respond concisely with these 5 numbered sections: "
            "1) Supply Priority (ROUTINE/HIGH/CRITICAL), 2) Therapeutic Substitutions, 3) Blood Bank Actions, "
            "4) BioMed Actions, 5) Recommended Actions."
        )
        _, raw_text = await self._ask_model(prompt, max_tokens=680)
        parsed = _parse_supply_prose(raw_text)
        return {
            "ops_module": "supply",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-SUPPLY-111"),
            "po_summary": po_rules,
            **parsed,
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_formulary_reorder_alerts()",
                "get_bloodbank_8x5_expiry()",
                "get_biomed_pm_overdue()",
                "draft_purchase_order_pkr()",
            ],
            "approval_draft_label": "Draft Purchase Order & BioMed Work Order Ready for MS / Purchasing Approval",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def audit_hr_roster_payroll(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or HR_ROSTER_DATA["cases"][0]["request_text"])
        staff_records = payload.get("staff_records") or HR_ROSTER_DATA["staff_records"]
        payroll_anomalies = payload.get("payroll_anomalies") or HR_ROSTER_DATA["payroll_anomalies"]
        hr_rules = evaluate_hr_compliance_rules(staff_records, payroll_anomalies)
        rag_docs = retrieve_hospital_rag(req_text, category="hr_roster", top_k=2)

        staff_blob = "; ".join(f"{s['name']} ({s['role']}, {s['license_status']}, Req: {s['shift_request']})" for s in staff_records)
        pay_blob = "; ".join(f"{p['staff']}: {p['issue']} (PKR {p['variance_pkr']:,})" for p in payroll_anomalies)
        prompt = (
            f"TALHA HOSPITAL HR, 13-Role Duty Roster & Payroll Pre-Audit.\n"
            f"Request: {req_text}\n"
            f"Staff Credentials: {staff_blob}\n"
            f"Payroll Exceptions (Total Variance PKR {hr_rules['total_payroll_variance_pkr']:,}): {pay_blob}\n"
            f"Deterministic Hard Blocks: {'; '.join(hr_rules['hard_blocked_staff']) or 'None'}\n"
            f"Hospital SOP Context:\n{self._format_rag_context(rag_docs)}\n\n"
            "Respond concisely with these 4 numbered sections: "
            "1) Compliance Status, 2) Proposed Roster Changes, 3) Payroll Audit Notes, 4) HR Notices."
        )
        _, raw_text = await self._ask_model(prompt, max_tokens=680)
        parsed = _parse_hr_roster_prose(raw_text)
        return {
            "ops_module": "hr_roster",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-HR-111"),
            "compliance_status": hr_rules["compliance_status"],
            "compliance_summary": parsed["compliance_summary"],
            "hard_blocks": hr_rules["hard_blocked_staff"],
            "expiring_licenses": hr_rules["expiring_soon_staff"],
            "payroll_variance_pkr": hr_rules["total_payroll_variance_pkr"],
            "proposed_roster_changes": parsed["proposed_roster_changes"],
            "payroll_audit_notes": parsed["payroll_audit_notes"],
            "hr_notices": parsed["hr_notices"],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_pmdc_pnc_license_registry()",
                "get_weekly_duty_roster()",
                "audit_payroll_prepare_batch()",
                "stage_roster_and_hold_draft()",
            ],
            "approval_draft_label": "Draft Compliant Roster & Payroll Hold Ready for HR / MS Approval",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }

    async def query_coo_bi(self, payload: dict[str, Any]) -> dict[str, Any]:
        query = str(payload.get("query_text") or COO_BI_DATA["cases"][0]["query_text"]).strip()
        rag_docs = retrieve_hospital_rag(query, category=None, top_k=3)
        kpis = COO_BI_DATA["kpis"]
        dept_blob = "; ".join(
            f"{d['dept']}: {d['tokens']} tokens, avg wait {d['avg_wait_min']}m, PKR {d['revenue_pkr']:,} ({d['note']})"
            for d in COO_BI_DATA["department_wait_stats"]
        )
        prompt = (
            f"TALHA HOSPITAL Executive COO & KP Healthcare Commission (PHC) Quality Copilot.\n"
            f"Admin / CEO Query: {query}\n"
            f"Live HMS Snapshot: OPD Revenue PKR {kpis['opd_revenue_pkr']:,} ({kpis['revenue_breakdown']}); "
            f"IPD Occupancy {kpis['ipd_occupancy']}; Avg OPD Wait {kpis['avg_opd_wait_min']}m; "
            f"Pending Claims PKR {kpis['pending_claims_pkr']:,}; PHC Readiness {kpis['phc_readiness_pct']}%; "
            f"Active MLC Cases {kpis['active_mlc_cases']}; 24h Break-the-Glass Events {kpis['break_the_glass_events_24h']}.\n"
            f"Department Stats: {dept_blob}\n"
            f"Hospital RAG Policies:\n{self._format_rag_context(rag_docs)}\n\n"
            "Respond concisely with these 5 numbered sections: "
            "1) Executive Answer, 2) Urdu Summary (simple Roman Urdu or Urdu script), 3) Bottlenecks, "
            "4) PHC Compliance Actions, 5) Prioritized Actions."
        )
        _, raw_text = await self._ask_model(prompt, max_tokens=680)
        parsed = _parse_coo_bi_prose(raw_text)
        return {
            "ops_module": "coo_bi",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-COO-111"),
            "query": query,
            **parsed,
            "kpis": kpis,
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "query_report_builder_9_datasets()",
                "get_billing_rail_split_today()",
                "get_phc_mlc_breakglass_audit()",
                "retrieve_22ch_manual_rag()",
            ],
            "approval_draft_label": "Executive Action Brief Ready for CEO / MS Sign-Off",
            "raw_medgemma_text": _humanize_fallback_text(raw_text),
            "scan_engine": self._engine_label,
        }


class MedGemmaDemoSimulator(ClinicalModelPort):
    """Offline deterministic MedGemma 1.5/2 test simulator used strictly when DEMO_FORCE_SIMULATOR=1."""

    def __init__(self, model_name: str = DEFAULT_MEDGEMMA_MODEL) -> None:
        self.model_name = model_name
        self.inference_mode = "medgemma_1.5_demo_simulation"
        self.vision_ready = False
        self.endpoint_url = ""

    async def doctor_consult(
        self,
        patient_data: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
        extra_files: list[tuple[bytes, str, str]] | None = None,
    ) -> dict[str, Any]:
        allergies_list = [a.strip() for a in re.split(r"[,\n;]+", str(patient_data.get("allergies", ""))) if a.strip()]
        meds_list = [m.strip() for m in re.split(r"[,\n;]+", str(patient_data.get("current_meds", ""))) if m.strip()]
        egfr = _extract_egfr_from_text(str(patient_data.get("lab_notes", "")))
        rule_safety = evaluate_rx_safety_rules(meds_list, allergies_list, meds_list, egfr)
        chart_ctx = MedGemmaHttpAdapter._build_extracted_chart_context(patient_data)

        complaint = str(patient_data.get("chief_complaint") or "General medical evaluation")
        low = (complaint + " " + str(patient_data.get("lab_notes", ""))).lower()

        red_flags = [
            f"[{a['severity']}] {a['drug']}: {a['reason']}" for a in rule_safety["alerts"]
        ]
        if "troponin" in low or "chest" in low or "seene" in low:
            red_flags.insert(0, "Rule out Acute Coronary Syndrome (NSTEMI / unstable angina) urgently.")
            diffs = [
                {"condition": "Acute Coronary Syndrome (Unstable Angina / NSTEMI)", "likelihood": "High", "reasoning": f"Exertional chest presentation with {patient_data.get('bp', 'elevated BP')} and cardiac risk profile."},
                {"condition": "Hypertensive Heart Disease / Demand Ischemia", "likelihood": "Moderate", "reasoning": "Elevated BP + LV afterload stress."},
            ]
            workup = ["Immediate 12-lead ECG", "Serial Troponin I at 0h & 3h", "Chest X-Ray PA & Transthoracic Echo"]
            plan = [
                "Urgent ECG monitoring and cardiology review before patient leaves OPD.",
                "Verify anti-ischemic regimen and strict allergy/renal safety before dispensing.",
            ]
            triage = "HIGH"
        elif "bukhar" in low or "fever" in low:
            diffs = [
                {"condition": "Acute Viral / Bacterial Respiratory Tract Infection", "likelihood": "High", "reasoning": f"Acute febrile illness: {complaint}"},
            ]
            workup = ["CBC + CRP", "Chest examination & hydration assessment"]
            plan = ["Antipyretic therapy (weight-adjusted Paracetamol)", "Monitor oral intake and fever red flags"]
            triage = "MODERATE"
        else:
            diffs = [
                {"condition": f"Clinical evaluation for {complaint[:80]}", "likelihood": "Moderate", "reasoning": "Synthesized from entered vitals, HPI, and exam."},
            ]
            workup = ["Targeted baseline CBC, BMP, and symptom-directed imaging"]
            plan = ["Complete focused physical exam and verify allergies/medications."]
            triage = "HIGH" if red_flags else "ROUTINE"

        attached_names = [n for n in ([filename] + [ef[2] for ef in (extra_files or [])]) if n]
        return {
            "patient_mr_no": patient_data.get("patient_mr_no", "MR-111-04821"),
            "patient_name": patient_data.get("patient_name", "Patient"),
            "extracted_chart_context": chart_ctx,
            "triage_risk": triage,
            "red_flags": red_flags or ["No immediate critical flags from entered fields."],
            "differential_diagnoses": diffs,
            "recommended_workup": workup,
            "treatment_plan": plan,
            "medication_allergy_alerts": [
                f"[{a['severity']}] {a['drug']}: {a['reason']} -> Alt: {a['suggested_alternative']}"
                for a in rule_safety["alerts"]
            ],
            "attached_document_findings": (
                f"Attached scan/report '{', '.join(attached_names)}' incorporated."
                if attached_names
                else None
            ),
            "patient_counseling_en": "Please complete urgent investigations as advised and report immediately if symptoms worsen.",
            "patient_counseling_urdu": "براہ کرم تجویز کردہ ٹیسٹ فوری کروائیں اور طبیعت خراب ہونے کی صورت میں فوراً ڈاکٹر سے رجوع کریں۔",
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def doctor_followup(self, patient_summary: str, prior_assessment: str, question: str) -> dict[str, Any]:
        return {
            "question": question,
            "answer": f"Simulated MedGemma follow-up response for Dr.Zohaib regarding: {question}",
            "key_points": [
                "Correlate recommendations with current patient hemodynamics and kidney function.",
                "Verify drug allergies prior to finalizing prescription.",
            ],
            "guideline_reference": "CPG Cardiology & Renal Safety Alignment",
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def opd_brief(self, payload: dict[str, Any]) -> dict[str, Any]:
        mr = payload.get("patient_mr_no", "")
        case = OPD_CASES.get(mr) or next(iter(OPD_CASES.values()))
        return {
            "patient_mr_no": case["patient_mr_no"],
            "patient_name": case["name"],
            "risk_level": "HIGH" if mr == "MR-111-04821" else "MODERATE",
            "brief_bullets": [
                f"Presentation: {case['age']}y {case['gender']} ({case['token']}) — {case['chief_complaint']}.",
                f"Vitals: BP {case['vitals']['bp']}, HR {case['vitals']['hr']}, SpO2 {case['vitals']['spo2']}.",
                f"Allergies: {', '.join(case['allergies'])}",
            ],
            "red_flags": ["Penicillin anaphylaxis in intake note."] if mr == "MR-111-04821" else [],
            "suggested_workup": ["12-lead ECG", "Targeted cardiac/metabolic labs"],
        }

    async def soap_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        mr = payload.get("patient_mr_no", "MR-111-04821")
        case = OPD_CASES.get(mr) or next(iter(OPD_CASES.values()))
        raw = (payload.get("dictation_text") or case["sample_dictation"]).strip()
        return {
            "patient_mr_no": case["patient_mr_no"],
            "normalized_transcript": raw,
            "soap": {
                "subjective": raw,
                "objective": f"Vitals: {json.dumps(payload.get('vitals') or case['vitals'])}",
                "assessment": "Simulated clinical assessment for Cardiology OPD verification.",
                "plan": ["1. Order confirmatory workup", "2. Verify allergy-safe medications"],
            },
            "icd10_candidates": ["I20.9 (Angina pectoris, unspecified)"],
        }

    async def radiology_draft(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = payload.get("order_id", "RAD-111-901")
        study = RADIOLOGY_STUDIES.get(order_id) or next(iter(RADIOLOGY_STUDIES.values()))
        return {
            "order_id": study["order_id"],
            "patient_mr_no": study["patient_mr_no"],
            "modality": study["modality"],
            "study_name": study["study_name"],
            "criticality": study["criticality"],
            "findings": study["findings"],
            "impression": study["impression"],
            "recommended_followup": study["recommended_followup"],
        }

    async def lab_extract(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = payload.get("order_id", "LAB-111-512")
        lab = LAB_ORDERS.get(order_id) or next(iter(LAB_ORDERS.values()))
        return {
            "order_id": lab["order_id"],
            "patient_mr_no": lab["patient_mr_no"],
            "panel_name": lab["panel_name"],
            "extracted_tests": lab["extracted_tests"],
            "critical_alerts": lab["critical_alerts"],
            "clinical_summary": lab["clinical_summary"],
            "followup_actions": ["Notify ordering clinician of critical values immediately.", "Verify against original lab report."],
        }

    async def rx_safety_check(self, payload: dict[str, Any]) -> dict[str, Any]:
        rx_id = payload.get("rx_id", "RX-111-772")
        preset = PHARMACY_PRESCRIPTIONS.get(rx_id) or next(iter(PHARMACY_PRESCRIPTIONS.values()))
        prescribed = payload.get("prescribed_drugs") or preset["prescribed_drugs"]
        allergies = payload.get("patient_allergies") if payload.get("patient_allergies") is not None else preset["patient_allergies"]
        active = payload.get("active_meds") if payload.get("active_meds") is not None else preset["active_meds"]
        egfr = payload.get("egfr_ml_min") if payload.get("egfr_ml_min") is not None else preset["egfr_ml_min"]
        res = evaluate_rx_safety_rules(prescribed, allergies, active, egfr)
        res["rx_id"] = rx_id
        res["patient_mr_no"] = payload.get("patient_mr_no") or preset["patient_mr_no"]
        res["prescribed_drugs"] = prescribed
        res["medgemma_clinical_note"] = "Simulated pharmacology review."
        res["pharmacology_bullets"] = [
            f"Safety Risk: {res['alert_count']} rule flag(s) detected across prescribed medications.",
            "Safe Alternatives: Substitute contraindicated or interacting drugs before dispensing.",
        ]
        return res

    async def intake_dictate(self, payload: dict[str, Any]) -> dict[str, Any]:
        spoken = (payload.get("spoken_text") or "").strip()
        low = spoken.lower()
        allergies = ["Penicillin (Severe / Anaphylaxis — highlight in red)"] if "penicillin" in low else ["NKDA"]
        dept = "Cardiology" if any(k in low for k in ("seene", "chest", "cardio")) else "General Medicine"
        priority = "Urgent" if dept == "Cardiology" else "Routine"
        return {
            "english_note": f"Structured Intake Summary: {spoken}",
            "urdu_note": "مریض کی ابتدائی تفصیلات اردو اور انگریزی میں درج کر دی گئی ہیں۔",
            "detected_allergies": allergies,
            "suggested_department": dept,
            "suggested_priority": priority,
        }

    async def scan_radiology_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        modality: str,
        clinical_indication: str,
        patient_mr_no: str,
        localize_anatomy: bool = False,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        boxes = (
            [
                {
                    "label": "Cardiac Silhouette",
                    "box_2d": [430.0, 340.0, 760.0, 670.0],
                    "status": "ABNORMAL",
                    "note": "Cardiothoracic ratio mildly prominent (~0.56).",
                },
                {
                    "label": "Right Lower Lung Zone",
                    "box_2d": [560.0, 180.0, 820.0, 440.0],
                    "status": "NORMAL",
                    "note": "No focal lobar consolidation or pneumothorax.",
                },
            ]
            if localize_anatomy
            else []
        )
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "modality": modality,
            "study_name": f"Uploaded {modality}: {filename}",
            "criticality": "ROUTINE",
            "findings": [f"Simulated MedGemma check of '{filename}' ({mime_type}, {size_kb} KB)."],
            "impression": f"Simulated preliminary impression for {modality} study.",
            "recommended_followup": "Correlate visually before signing report.",
            "doctor_questions_to_correlate": ["Correlate with clinical symptoms."],
            "bounding_boxes": boxes,
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def scan_radiology_volume(
        self,
        slices: list[tuple[bytes, str, str]],
        modality: str,
        anatomy_region: str,
        clinical_indication: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        filenames = [name for _, _, name in slices]
        return {
            "patient_mr_no": patient_mr_no,
            "modality": modality,
            "anatomy_region": anatomy_region or "Abdomen / Chest",
            "slice_count": len(slices),
            "filenames": filenames,
            "study_name": f"{modality} Multi-Slice Volume ({len(slices)} slices · {anatomy_region or 'Series'})",
            "criticality": "URGENT",
            "findings": [
                f"Contiguous analysis across {len(slices)} {modality} slices ({anatomy_region or 'target region'}): No gross acute displacement detected in simulator.",
                "Parenchymal architecture evaluated slice-by-slice for focal attenuation or mass effect.",
            ],
            "impression": f"Simulated multi-slice {modality} volume impression across {len(slices)} slices; radiologist PACS sign-off required.",
            "recommended_followup": "Correlate multi-slice volume findings with full DICOM stack and clinical labs.",
            "doctor_questions_to_correlate": ["Are prior cross-sectional studies or tumor markers available?"],
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def compare_radiology_documents(
        self,
        prior_bytes: bytes,
        prior_mime: str,
        prior_name: str,
        current_bytes: bytes,
        current_mime: str,
        current_name: str,
        clinical_indication: str,
        interval_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        return {
            "patient_mr_no": patient_mr_no,
            "prior_filename": prior_name,
            "current_filename": current_name,
            "progression_status": "IMPROVED",
            "prior_summary": f"Baseline scan '{prior_name}': Mild basal vascular prominence.",
            "current_summary": f"Follow-up scan '{current_name}': Reduced perihilar interstitial markings.",
            "interval_changes": [
                "Interval improvement in basal pulmonary venous congestion compared to prior baseline.",
                "Heart size remains mildly prominent; no new pleural effusion.",
            ],
            "clinical_impression": "Simulated longitudinal comparison shows interval improvement; Radiologist sign-off required.",
            "recommended_action": "Continue diuretic/cardiology regimen and clinical correlation.",
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def scan_specialty_vision(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        specialty: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        if specialty == "ophthalmology":
            return {
                "specialty": "ophthalmology",
                "patient_mr_no": patient_mr_no,
                "filename": filename,
                "file_size_kb": size_kb,
                "dr_grade": "Moderate NPDR",
                "urgency": "OPHTHALMOLOGY_REFERRAL",
                "fundus_findings": [
                    f"Retinal fundus '{filename}' ({size_kb} KB): Scattered microaneurysms and hard exudates noted.",
                    "Optic disc margins appear sharp without neovascularization of the disc.",
                ],
                "clinical_impression": "Simulated diabetic retinopathy grading: Moderate NPDR — refer for Ophthalmology confirmation.",
                "recommended_followup": "Ophthalmology clinic review within 4-6 weeks + optimize HbA1c & BP.",
                "patient_advice_en": "Please schedule a dilated Ophthalmology checkup and keep blood sugar and blood pressure controlled.",
                "patient_advice_urdu": "براہ کرم آنکھوں کے ماہر ڈاکٹر سے تفصیلی معائنہ کروائیں اور شوگر و بلڈ پریشر کنٹرول میں رکھیں۔",
                "scan_engine": "MedGemma 1.5 Local Test Simulator",
            }
        return {
            "specialty": "dermatology",
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "urgency": "ROUTINE",
            "morphology_description": f"Skin image '{filename}' ({size_kb} KB): Well-demarcated erythematous scaly plaque.",
            "differential_diagnoses": [
                {"condition": "Nummular Eczema / Contact Dermatitis", "likelihood": "High", "reasoning": "Subacute erythematous scaly plaque appearance."},
                {"condition": "Tinea Corporis (Superficial Dermatophytosis)", "likelihood": "Moderate", "reasoning": "Check active annular border / KOH prep."},
            ],
            "red_flags": ["Evaluate with dermoscopy if irregular border or bleeding develops."],
            "recommended_management": ["Consider KOH microscopy prior to topical steroid use."],
            "patient_advice_en": "Avoid self-medicating with mixed steroid creams until clinician verifies diagnosis.",
            "patient_advice_urdu": "ڈاکٹر کے معائنے سے پہلے اسٹیرائڈ کریم خود سے استعمال نہ کریں۔",
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def scan_lab_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        if mime_type == "text/plain":
            extracted, alerts = _parse_lab_ocr_text(file_bytes.decode("utf-8", errors="replace"))
        else:
            extracted, alerts = ([{"name": "Uploaded Document", "value": f"{size_kb} KB", "unit": mime_type, "ref_range": "-", "flag": "REVIEW"}], [])
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "panel_name": f"Uploaded Lab: {filename}",
            "extracted_tests": extracted,
            "critical_alerts": alerts,
            "clinical_summary": f"Simulated lab extraction from '{filename}'.",
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def scan_opd_document(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        document_type: str,
        clinical_context: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1)
        return {
            "patient_mr_no": patient_mr_no,
            "filename": filename,
            "file_size_kb": size_kb,
            "document_type": document_type,
            "risk_level": "ROUTINE",
            "key_findings": [f"Simulated OPD document scan for '{filename}' ({size_kb} KB)."],
            "abnormal_values": [],
            "clinical_takeaway_for_dr": f"Simulated clinical summary for '{filename}'.",
            "suggested_next_steps": ["Verify source document manually."],
            "scan_engine": "MedGemma 1.5 Local Test Simulator",
        }

    async def scan_dental_image(
        self,
        file_bytes: bytes | None,
        mime_type: str | None,
        filename: str | None,
        image_type: str,
        chief_complaint: str,
        patient_allergies: str,
        clinical_notes: str,
        patient_mr_no: str,
    ) -> dict[str, Any]:
        size_kb = round(len(file_bytes) / 1024.0, 1) if file_bytes else 0.0
        return {
            "specialty": "dental",
            "patient_mr_no": patient_mr_no,
            "image_type": image_type,
            "filename": filename or "Clinical Chart Only",
            "file_size_kb": size_kb,
            "urgency": "URGENT",
            "affected_regions": ["Right mandibular molar region (#46 / LR6)", "Periapical alveolar bone"],
            "dental_findings": [
                f"MedGemma 2 ({image_type.upper()}) check: Deep occlusal radiolucency approaching pulp chamber with localized periodontal widening.",
                "Adjacent mandibular dentition shows no gross crown fracture.",
            ],
            "differential_diagnoses": [
                {"condition": "Symptomatic Irreversible Pulpitis / Apical Periodontitis", "likelihood": "High", "reasoning": chief_complaint or "Localized deep carious lesion with periapical widening."},
                {"condition": "Localized Periapical Abscess", "likelihood": "Moderate", "reasoning": "Correlate with percussion tenderness and vitality testing."},
            ],
            "allergy_alerts": MedGemmaHttpAdapter._dental_allergy_alerts(patient_allergies),
            "recommended_management": [
                "Perform cold vitality & percussion test to confirm pulpal status.",
                "Plan endodontic therapy (RCT) or extraction depending on restorability.",
                "Prescribe allergy-safe analgesia/antibiotic only if systemic spread or cellulitis present.",
            ],
            "patient_advice_en": "Avoid chewing on the affected side and follow up urgently if facial swelling or fever develops.",
            "routed_model": self.model_name,
            "scan_engine": f"MedGemma 2 Local Test Simulator ({self.model_name})",
        }

    async def audit_claim_billing(
        self,
        payload: dict[str, Any],
        file_bytes: bytes | None = None,
        mime_type: str | None = None,
        filename: str | None = None,
    ) -> dict[str, Any]:
        line_items = payload.get("line_items") or CLAIMS_CASES["CLM-111-881"]["line_items"]
        panel_type = str(payload.get("panel_type") or "Sehat Card Plus (KP SSP)")
        panel_cap = float(payload.get("panel_cap_pkr") or 120000)
        attached_docs = list(payload.get("attached_docs") or [])
        if filename:
            attached_docs.append(f"Uploaded Supporting Doc: {filename}")
        fin = evaluate_claim_rules(line_items, panel_type, panel_cap, attached_docs)
        rag_docs = retrieve_hospital_rag(f"{panel_type} {payload.get('clinical_summary', '')}", category="claims", top_k=2)

        low_sum = str(payload.get("clinical_summary") or "").lower()
        if "stroke" in low_sum or "mca" in low_sum:
            icd10 = ["I63.50 (Cerebral infarction, MCA territory)", "I10 (Essential hypertension)"]
        elif "anemia" in low_sum or "lscs" in low_sum or "c-section" in low_sum:
            icd10 = ["O82 (Delivery by emergency caesarean section)", "D50.9 (Iron deficiency anemia, unspecified)"]
        else:
            icd10 = ["I21.4 (Non-ST elevation myocardial infarction / NSTEMI)", "N18.3 (Stage 3b CKD)", "E11.65 (T2DM hyperglycemia)"]

        return {
            "ops_module": "claims",
            "claim_id": str(payload.get("claim_id") or "CLM-111-881"),
            "patient_mr_no": str(payload.get("patient_mr_no") or "MR-111-04821"),
            "patient_name": str(payload.get("patient_name") or "Muhammad Tariq (58M)"),
            "panel_type": panel_type,
            "attached_docs": attached_docs,
            "financial_summary": fin,
            "claim_status": fin["deterministic_status"],
            "claim_status_note": f"Deterministic PKR Check: {fin['deterministic_status']} — Panel covers PKR {fin['panel_covered_pkr']:,}; Co-pay PKR {fin['patient_copay_pkr']:,}.",
            "icd10_codes": icd10,
            "rejection_risks": fin["missing_mandatory_docs"] or ["No mandatory panel documentation gaps detected."],
            "revenue_recovery": [
                "Verify CCU telemetry & serial Troponin-I consumable bundle matches KP SSP package tariff.",
                "Ensure non-panel self-pay co-pay posts through Cashier Cash/Easypaisa/JazzCash shift reconciliation.",
            ],
            "recommended_actions": [
                *(f"Upload / Attach: {m}" for m in fin["missing_mandatory_docs"]),
                "Submit validated Draft Claim Batch for Billing Supervisor & MS approval.",
            ],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_claim_ledger()",
                "retrieve_sehat_card_tariff_rag()",
                "validate_mandatory_preauth_docs()",
                "stage_claim_batch_draft()",
            ],
            "approval_draft_label": "Draft Claim Batch Ready for Billing & MS Sign-Off",
            "scan_engine": "MedGemma 2 + Hospital RAG Local Simulator",
        }

    async def optimize_beds_ot(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or BEDS_OT_DATA["cases"][0]["request_text"])
        rag_docs = retrieve_hospital_rag(req_text, category="beds_ot", top_k=2)
        low = req_text.lower()
        if "appendic" in low or "ot-" in low or "hernia" in low:
            urgency = "CRITICAL"
            rec_ward = "OT-4 (Ortho Sterile Available Now) + Surgical Ward Post-Op"
            bed_plan = [
                "Assign immediate Surgical Ward post-op bed (4 beds currently free out of 30).",
                "Bypass OT-2 turnover wait by routing Emergency Appendicitis straight to sterile available OT-4.",
            ]
            ot_plan = [
                "Slot Emergency Category-1 Appendicitis into OT-4 immediately (Dr. Tariq + On-call Anesthesia).",
                "Keep OT-2 Elective Hernia at 15:00 undisturbed unless second trauma case arrives.",
            ]
        elif "stroke" in low or "icu" in low:
            urgency = "CRITICAL"
            rec_ward = "ICU-07 (After Step-Down Transfer to HDU)"
            bed_plan = [
                "ICU is 10/10 full: initiate step-down of ventilator-free post-op COPD patient on ICU-07 to HDU (3/12 free).",
                "Sanitize ICU-07 (<15 min) and transfer Salma Bibi (acute MCA stroke) from ER immediately.",
            ]
            ot_plan = ["No immediate surgical OT theatre required unless neurosurgical decompression needed."]
        else:
            urgency = "URGENT"
            rec_ward = "CCU (Cardiac Telemetry — Bed CCU-12 Immediate)"
            bed_plan = [
                "Assign last open CCU telemetry bed (CCU-12) immediately for NSTEMI / Troponin 0.18 patient.",
                "Pre-stage 2 stable post-48h angina patients in CCU for HDU step-down (3 beds free) to restore CCU safety buffer.",
            ]
            ot_plan = ["No immediate OT slot needed; place Cardiology on standby if refractory ischemia develops."]

        return {
            "ops_module": "beds_ot",
            "patient_mr_no": str(payload.get("patient_mr_no") or "MR-111-04821"),
            "scenario_type": str(payload.get("scenario_type") or "IPD & OT Optimization"),
            "urgency": urgency,
            "recommended_ward": rec_ward,
            "bed_allocation_plan": bed_plan,
            "ot_schedule_plan": ot_plan,
            "discharge_candidates": [
                "HDU has 3 vacant beds ready to absorb stable step-down patients from CCU/ICU.",
                "Surgical & Medical Wards combined have 7 open beds + 9 discharge-ready reviews.",
            ],
            "who_safety_checks": [
                "Verify signed Consent (/consent) & Anesthesia clearance prior to incision.",
                "Complete WHO Surgical Safety Sign-In/Time-Out & confirm Blood Bank match if EBL > 500 mL.",
            ],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_132_bed_ward_matrix()",
                "get_6_room_ot_schedule()",
                "retrieve_ipd_ot_sop_rag()",
                "propose_bed_and_ot_draft()",
            ],
            "approval_draft_label": "Draft Bed Transfer & OT Slot Ready for Nursing Supervisor / OT Coordinator Approval",
            "scan_engine": "MedGemma 2 + Hospital RAG Local Simulator",
        }

    async def plan_supply_blood_biomed(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or SUPPLY_DATA["cases"][0]["request_text"])
        low_items = payload.get("low_stock_items") or SUPPLY_DATA["low_stock_items"]
        blood_alerts = payload.get("blood_bank_alerts") or SUPPLY_DATA["blood_bank_alerts"]
        biomed_alerts = payload.get("biomed_alerts") or SUPPLY_DATA["biomed_alerts"]
        po_rules = evaluate_supply_po_rules(low_items, blood_alerts, biomed_alerts)
        rag_docs = retrieve_hospital_rag(req_text, category="supply", top_k=2)

        return {
            "ops_module": "supply",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-SUPPLY-111"),
            "priority_level": "CRITICAL",
            "po_summary": po_rules,
            "therapeutic_substitutions": [
                "If Enoxaparin 40mg vendor ETA > 24h, verify Heparin 5000 IU / Fondaparinux protocol with Cardiology + Chief Pharmacist.",
                "Protect Azithromycin 500mg reserve stock specifically for Penicillin-allergic patients (e.g. MR-111-04821).",
            ],
            "blood_bank_actions": list(blood_alerts),
            "biomed_actions": list(biomed_alerts),
            "recommended_actions": [
                f"Approve deterministic Draft PO across {len(po_rules['po_line_items'])} critical items totaling PKR {po_rules['draft_po_total_pkr']:,}.",
                "Issue FIFO cross-match order on 48h B+ Platelets and trigger O-negative donor call.",
                "Lock ICU Ventilator #3 pending Biomedical oxygen-cell calibration certificate.",
            ],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_formulary_reorder_alerts()",
                "get_bloodbank_8x5_expiry()",
                "get_biomed_pm_overdue()",
                "draft_purchase_order_pkr()",
            ],
            "approval_draft_label": "Draft Purchase Order & BioMed Work Order Ready for MS / Purchasing Approval",
            "scan_engine": "MedGemma 2 + Hospital RAG Local Simulator",
        }

    async def audit_hr_roster_payroll(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_text = str(payload.get("request_text") or HR_ROSTER_DATA["cases"][0]["request_text"])
        staff_records = payload.get("staff_records") or HR_ROSTER_DATA["staff_records"]
        payroll_anomalies = payload.get("payroll_anomalies") or HR_ROSTER_DATA["payroll_anomalies"]
        hr_rules = evaluate_hr_compliance_rules(staff_records, payroll_anomalies)
        rag_docs = retrieve_hospital_rag(req_text, category="hr_roster", top_k=2)

        return {
            "ops_module": "hr_roster",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-HR-111"),
            "compliance_status": hr_rules["compliance_status"],
            "compliance_summary": f"Enforced {len(hr_rules['hard_blocked_staff'])} hard license block(s) & flagged PKR {hr_rules['total_payroll_variance_pkr']:,} payroll variance.",
            "hard_blocks": hr_rules["hard_blocked_staff"],
            "expiring_licenses": hr_rules["expiring_soon_staff"],
            "payroll_variance_pkr": hr_rules["total_payroll_variance_pkr"],
            "proposed_roster_changes": [
                "Reassign Charge Nurse Shazia (Expired PNC-19882-A) off ICU Night Shift to supervised non-clinical orientation until renewal slip uploaded.",
                "Assign Staff Nurse Sanaullah (Valid PNC-24091-K) to ICU/CCU Night Cover + pair with Dr. Zohaib Cardiology On-Call.",
            ],
            "payroll_audit_notes": [
                f"{a['staff']}: {a['issue']} — Hold PKR {a['variance_pkr']:,}"
                for a in payroll_anomalies
                if int(a.get("variance_pkr") or 0) > 0
            ],
            "hr_notices": [
                "Auto-send 12-day PMDC renewal alert to Dr. Ayesha Khan (PMDC-51208-KP).",
                "Hold November payroll transition ('prepare -> approve -> pay') for 2 flagged staff variances.",
            ],
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "get_pmdc_pnc_license_registry()",
                "get_weekly_duty_roster()",
                "audit_payroll_prepare_batch()",
                "stage_roster_and_hold_draft()",
            ],
            "approval_draft_label": "Draft Compliant Roster & Payroll Hold Ready for HR / MS Approval",
            "scan_engine": "MedGemma 2 + Hospital RAG Local Simulator",
        }

    async def query_coo_bi(self, payload: dict[str, Any]) -> dict[str, Any]:
        query = str(payload.get("query_text") or COO_BI_DATA["cases"][0]["query_text"]).strip()
        rag_docs = retrieve_hospital_rag(query, category=None, top_k=3)
        kpis = COO_BI_DATA["kpis"]
        return {
            "ops_module": "coo_bi",
            "patient_mr_no": str(payload.get("patient_mr_no") or "OPS-COO-111"),
            "query": query,
            "executive_answer": (
                f"Today's OPD collection at TALHA HOSPITAL is PKR {kpis['opd_revenue_pkr']:,} ({kpis['revenue_breakdown']}). "
                f"Cardiology OPD (38 min avg wait, 48 tokens) and General Medicine (29 min wait, 92 tokens) drive today's queue delay, "
                f"while PKR {kpis['pending_claims_pkr']:,} remains pending in Sehat Card/Zakat claims and PHC inspection readiness stands at {kpis['phc_readiness_pct']}%."
            ),
            "urdu_summary": (
                "Aaj Talha Hospital ki total OPD collection Rs 284,500 rahi (Cash Rs 148,000 aur Easypaisa/JazzCash Rs 86,500). "
                "Sab se zyada wait time Cardiology OPD (38 min) mein raha, aur ICU beds full hone ki wajah se HDU step-down aur Sehat Card docs complete karna zaroori hai."
            ),
            "bottlenecks": [
                "Cardiology OPD (38 min avg wait): ECG + high-acuity chest pain reviews backing up token flow.",
                "Critical Bed Compression (ICU 10/10, CCU 11/12) + PKR 1.42M claims awaiting pre-auth/ECG attachments.",
            ],
            "phc_compliance_actions": [
                f"Audit {kpis['active_mlc_cases']} active MLC medico-legal entries and review the 1 Break-the-Glass event in /admin?tab=audit.",
                "Resolve ICU Ventilator #3 overdue PM (+6d) and expired PNC nurse roster block to lift PHC score from 91% -> 98%.",
            ],
            "prioritized_actions": [
                "Assign second ECG tech + fast-track Troponin triage in Cardiology OPD to drop wait <= 20 min.",
                "Clear pending Sehat Card Plus missing ECG/Pre-Auth attachments (PKR 1.42M recovery).",
                "Execute ICU-07 -> HDU step-down and enforce PMDC/PNC roster gate before night shift.",
            ],
            "kpis": kpis,
            "rag_sources": rag_docs,
            "simulated_tool_calls": [
                "query_report_builder_9_datasets()",
                "get_billing_rail_split_today()",
                "get_phc_mlc_breakglass_audit()",
                "retrieve_22ch_manual_rag()",
            ],
            "approval_draft_label": "Executive Action Brief Ready for CEO / MS Sign-Off",
            "scan_engine": "MedGemma 2 + Hospital RAG Local Simulator",
        }


def create_clinical_model() -> ClinicalModelPort:
    cfg = _load_runtime_config()
    model_name = cfg.get("MEDGEMMA_MODEL", DEFAULT_MEDGEMMA_MODEL)
    if cfg.get("DEMO_FORCE_SIMULATOR") == "1":
        return MedGemmaDemoSimulator(model_name=model_name)
    endpoint = cfg.get("MEDGEMMA_ENDPOINT_URL", "")
    if endpoint:
        return MedGemmaHttpAdapter(
            endpoint_url=endpoint,
            model_name=model_name,
            api_key=cfg.get("MEDGEMMA_API_KEY", ""),
        )
    return UnconfiguredMedGemmaAdapter(model_name=model_name)
