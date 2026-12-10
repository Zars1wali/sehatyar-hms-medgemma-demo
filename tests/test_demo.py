"""API & clinical safety tests for Sehatyar HMS × MedGemma 1.5 Demo."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["DEMO_FORCE_SIMULATOR"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

DEMO_ROOT = Path(__file__).resolve().parent.parent
if str(DEMO_ROOT) not in sys.path:
    sys.path.insert(0, str(DEMO_ROOT))

import app as demo_app  # noqa: E402

client = TestClient(demo_app.app)

# Minimal valid 1x1 PNG header bytes
MINIMAL_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
    b"\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82"
)


def setup_function() -> None:
    demo_app.AUDIT_LOG.clear()


def test_index_and_screenshots_served() -> None:
    res = client.get("/")
    assert res.status_code == 200
    assert "Sehatyar HMS" in res.text

    for fname in (
        "hms_opd_doctor.png",
        "hms_radiology.png",
        "hms_lab.png",
        "hms_pharmacy.png",
        "hms_patients_new.png",
    ):
        img_res = client.get(f"/static/hms_screenshots/{fname}")
        assert img_res.status_code == 200
        assert img_res.headers["content-type"].startswith("image/png")
        assert len(img_res.content) > 100_000


def test_modules_metadata() -> None:
    res = client.get("/api/demo/modules")
    assert res.status_code == 200
    data = res.json()
    assert data["hospital"]["hospital_code"] == "111"
    assert "vision_ready" in data
    ids = [m["id"] for m in data["modules"]]
    assert ids == [
        "opd",
        "radiology",
        "lab",
        "pharmacy",
        "registration",
        "specialty",
        "dental",
        "claims",
        "beds_ot",
        "supply",
        "hr_roster",
        "coo_bi",
    ]


def test_opd_brief_and_soap_draft_and_sign_off() -> None:
    brief_res = client.post(
        "/api/ai/clinical/opd-brief",
        json={"patient_mr_no": "MR-111-04821", "payload": {}},
    )
    assert brief_res.status_code == 200
    brief = brief_res.json()
    assert brief["clinician_verification_required"] is True
    assert brief["audit_event_id"].startswith("aud_")
    assert brief["data"]["risk_level"] == "HIGH"
    assert len(brief["data"]["brief_bullets"]) == 3

    soap_res = client.post(
        "/api/ai/clinical/soap-draft",
        json={"patient_mr_no": "MR-111-04821", "payload": {"dictation_text": "58 saal seene mein dard"}},
    )
    assert soap_res.status_code == 200
    soap = soap_res.json()
    assert soap["clinician_verification_required"] is True
    assert set(soap["data"]["soap"].keys()) == {"subjective", "objective", "assessment", "plan"}

    sign_res = client.post(
        "/api/ai/clinical/sign-off",
        json={
            "audit_event_id": soap["audit_event_id"],
            "staff_user": "Dr.Zohaib",
            "decision": "approved",
            "edited_summary": "Verified for ACS workup",
        },
    )
    assert sign_res.status_code == 200
    assert sign_res.json()["signed_off"] is True

    audit_res = client.get("/api/demo/audit")
    assert audit_res.status_code == 200
    events = audit_res.json()["events"]
    matched = [e for e in events if e["audit_event_id"] == soap["audit_event_id"]]
    assert len(matched) == 1
    assert matched[0]["signed_off"] is True
    assert matched[0]["signed_by"] == "Dr.Zohaib"


def test_radiology_flags_critical_stroke() -> None:
    res = client.post(
        "/api/ai/clinical/radiology-draft",
        json={"patient_mr_no": "MR-111-04792", "payload": {"order_id": "RAD-111-904"}},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["criticality"] == "CRITICAL"
    assert "MCA" in body["data"]["impression"]


def test_lab_extract_flags_critical_troponin_and_egfr() -> None:
    res = client.post(
        "/api/ai/clinical/lab-extract",
        json={"patient_mr_no": "MR-111-04821", "payload": {"order_id": "LAB-111-512"}},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    tests_by_name = {t["name"]: t for t in body["data"]["extracted_tests"]}
    assert tests_by_name["Troponin I (Quantitative)"]["flag"] == "CRITICAL HIGH"
    assert tests_by_name["HbA1c"]["flag"] == "HIGH"
    assert tests_by_name["eGFR (CKD-EPI)"]["flag"] == "LOW"


def test_pharmacy_safety_check_high_risk_and_safe() -> None:
    high_res = client.post(
        "/api/ai/clinical/rx-safety-check",
        json={"patient_mr_no": "MR-111-04821", "payload": {"rx_id": "RX-111-772"}},
    )
    assert high_res.status_code == 200
    high = high_res.json()
    assert high["clinician_verification_required"] is True
    assert high["data"]["overall_status"] == "HIGH_RISK"
    severities = {a["severity"] for a in high["data"]["alerts"]}
    assert {"CONTRAINDICATED", "MAJOR", "RENAL"}.issubset(severities)

    safe_res = client.post(
        "/api/ai/clinical/rx-safety-check",
        json={"patient_mr_no": "MR-111-04840", "payload": {"rx_id": "RX-111-779"}},
    )
    assert safe_res.status_code == 200
    safe = safe_res.json()
    assert safe["data"]["overall_status"] == "SAFE"
    assert safe["data"]["alerts"] == []


def test_registration_bilingual_intake() -> None:
    res = client.post(
        "/api/ai/clinical/intake-dictate",
        json={
            "patient_mr_no": "NEW-PATIENT",
            "payload": {
                "spoken_text": "Patient seene mein dard ke saath aaya hai, Penicillin se allergy hai."
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["suggested_department"] == "Cardiology"
    assert body["data"]["suggested_priority"] == "Urgent"
    assert any("Penicillin" in a for a in body["data"]["detected_allergies"])
    assert len(body["data"]["urdu_note"]) > 10


def test_radiology_upload_across_modalities() -> None:
    for modality in ("X-ray", "CT Scan", "MRI"):
        res = client.post(
            "/api/ai/clinical/radiology-upload",
            files={"file": (f"sample_{modality.lower()}.png", MINIMAL_PNG, "image/png")},
            data={
                "modality": modality,
                "patient_mr_no": "MR-111-04821",
                "clinical_indication": "Exertional chest pain",
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["clinician_verification_required"] is True
        assert body["data"]["modality"] == modality
        assert len(body["data"]["findings"]) >= 1
        assert body["data"]["impression"]

    audit_res = client.get("/api/demo/audit")
    assert len(audit_res.json()["events"]) == 3


def test_lab_upload_text_slip_extraction_and_audit() -> None:
    slip_bytes = b"Troponin I: 0.24 ng/mL\neGFR: 34 mL/min\nHbA1c: 8.5 %\n"
    res = client.post(
        "/api/ai/clinical/lab-upload",
        files={"file": ("cardiac_panel.txt", slip_bytes, "text/plain")},
        data={"patient_mr_no": "MR-111-04821", "clinical_context": "Chest tightness"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    tests = {t["name"]: t for t in body["data"]["extracted_tests"]}
    assert tests["Troponin I"]["flag"] == "CRITICAL HIGH"
    assert tests["eGFR"]["flag"] == "LOW"
    assert len(body["data"]["critical_alerts"]) >= 2

    audit_events = client.get("/api/demo/audit").json()["events"]
    assert audit_events[0]["audit_event_id"] == body["audit_event_id"]


def test_opd_document_scan_and_sign_off() -> None:
    sample_pdf = b"%PDF-1.4\n1 0 obj <<>> endobj\ntrailer <<>>\n%%EOF"
    res = client.post(
        "/api/ai/clinical/opd-document-scan",
        files={"file": ("outside_report.pdf", sample_pdf, "application/pdf")},
        data={
            "document_type": "Lab Report",
            "patient_mr_no": "MR-111-04821",
            "clinical_context": "Pre-OPD review",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["clinical_takeaway_for_dr"]

    sign_res = client.post(
        "/api/ai/clinical/sign-off",
        json={"audit_event_id": body["audit_event_id"], "staff_user": "Dr.Zohaib"},
    )
    assert sign_res.status_code == 200
    assert sign_res.json()["signed_off"] is True


def test_upload_validation_rejects_dcm_empty_and_unsupported() -> None:
    dcm_res = client.post(
        "/api/ai/clinical/radiology-upload",
        files={"file": ("chest.dcm", b"DICM_BYTES", "application/dicom")},
        data={"modality": "X-ray"},
    )
    assert dcm_res.status_code == 400
    assert "DICOM" in dcm_res.json()["detail"]

    empty_res = client.post(
        "/api/ai/clinical/lab-upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert empty_res.status_code == 400

    exe_res = client.post(
        "/api/ai/clinical/opd-document-scan",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert exe_res.status_code == 400


def test_connect_endpoint_rejects_invalid_scheme() -> None:
    res = client.post(
        "/api/demo/connect-endpoint",
        json={"endpoint_url": "ftp://invalid-host.local", "model_name": "google/medgemma-1.5-4b-it"},
    )
    assert res.status_code == 400
    assert "http://" in res.json()["detail"]


def test_connect_and_disconnect_live_endpoint_with_mock(monkeypatch, tmp_path) -> None:
    import json as py_json
    import clinical_adapter as ca

    monkeypatch.setattr(ca, "RUNTIME_STATE_PATH", tmp_path / ".medgemma_runtime.json")

    class _FakeResp:
        status_code = 200

        def json(self):
            return {"status": "ok", "model": "google/medgemma-1.5-4b-it", "gpu": "Tesla T4"}

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, headers=None):
            return _FakeResp()

    monkeypatch.setattr(demo_app.httpx, "AsyncClient", _FakeAsyncClient)

    conn_res = client.post(
        "/api/demo/connect-endpoint",
        json={
            "endpoint_url": "https://mock-t4-medgemma.trycloudflare.com/",
            "model_name": "google/medgemma-1.5-4b-it",
        },
    )
    assert conn_res.status_code == 200
    conn_body = conn_res.json()
    assert conn_body["connected"] is True
    assert conn_body["inference_mode"] == "medgemma_live_endpoint"
    assert conn_body["endpoint_url"] == "https://mock-t4-medgemma.trycloudflare.com"

    mods_res = client.get("/api/demo/modules")
    assert mods_res.status_code == 200
    assert mods_res.json()["endpoint_url"] == "https://mock-t4-medgemma.trycloudflare.com"
    assert mods_res.json()["modules"][0]["inference_mode"] == "medgemma_live_endpoint"

    disc_res = client.post("/api/demo/disconnect-endpoint")
    assert disc_res.status_code == 200
    disc_body = disc_res.json()
    assert disc_body["connected"] is False
    assert disc_body["inference_mode"] == "medgemma_1.5_demo_simulation"
    assert disc_body["endpoint_url"] == ""
    assert py_json.dumps(disc_body)


def test_colab_notebook_valid_nbformat() -> None:
    import json as py_json

    nb_path = DEMO_ROOT / "colab" / "sehatyar_medgemma_1_5_colab_t4.ipynb"
    assert nb_path.exists()
    nb = py_json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    joined = py_json.dumps(nb)
    assert "google/medgemma-2-E4B-it" in joined
    assert "dentalgemma" not in joined.lower()
    assert "naazimsnh02" not in joined.lower()
    assert "AUTO_SWAP_MODE" not in joined
    assert "AutoModelForMultimodalLM" in joined
    assert "enable_thinking=False" in joined
    assert "cloudflared" in joined
    assert "torch.float16" in joined
    assert "<unused94>" in joined


def test_zero_gemini_references_in_backend() -> None:
    for fname in ("clinical_adapter.py", "app.py", ".env.example", "hospital_rag.py", "dummy_data.py"):
        content = (DEMO_ROOT / fname).read_text(encoding="utf-8").lower()
        assert "gemini" not in content, f"Found unexpected gemini reference in {fname}"
        assert "google.genai" not in content, f"Found unexpected google.genai import in {fname}"


def test_doctor_consult_text_and_attachment_plus_followup() -> None:
    res = client.post(
        "/api/ai/clinical/doctor-consult",
        data={
            "patient_name": "Muhammad Tariq",
            "age": "58",
            "gender": "Male",
            "patient_mr_no": "MR-111-04821",
            "bp": "156/94 mmHg",
            "hr": "96 bpm",
            "chief_complaint": "Exertional chest pain x3 days",
            "allergies": "Penicillin anaphylaxis",
            "current_meds": "Warfarin 5mg OD, Diclofenac 50mg BD, Augmentin 625mg TDS",
            "lab_notes": "Troponin I 0.18, eGFR 38",
        },
        files={"file": ("cxr_tariq.png", MINIMAL_PNG, "image/png")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["triage_risk"] == "HIGH"
    assert len(body["data"]["differential_diagnoses"]) >= 1
    assert any("CONTRAINDICATED" in a or "Penicillin" in a for a in body["data"]["medication_allergy_alerts"])
    assert "cxr_tariq.png" in (body["data"]["attached_document_findings"] or "")

    fu_res = client.post(
        "/api/ai/clinical/doctor-followup",
        json={
            "patient_mr_no": "MR-111-04821",
            "patient_summary": "58M chest pain, Warfarin, Penicillin allergy",
            "prior_assessment": "ACS rule-out",
            "question": "What safe analgesic alternative should we use instead of Diclofenac?",
        },
    )
    assert fu_res.status_code == 200
    fu_body = fu_res.json()
    assert fu_body["data"]["answer"]

    sign_res = client.post(
        "/api/ai/clinical/sign-off",
        json={"audit_event_id": body["audit_event_id"], "staff_user": "Dr.Zohaib"},
    )
    assert sign_res.status_code == 200
    assert sign_res.json()["signed_off"] is True

    events = client.get("/api/demo/audit").json()["events"]
    assert len(events) == 2


def test_radiology_upload_bounding_boxes() -> None:
    res = client.post(
        "/api/ai/clinical/radiology-upload",
        files={"file": ("cxr_pa.png", MINIMAL_PNG, "image/png")},
        data={"modality": "X-ray", "localize_anatomy": "true", "patient_mr_no": "MR-111-04821"},
    )
    assert res.status_code == 200
    boxes = res.json()["data"]["bounding_boxes"]
    assert len(boxes) >= 1
    for b in boxes:
        assert len(b["box_2d"]) == 4
        assert all(0 <= c <= 1000 for c in b["box_2d"])


def test_radiology_longitudinal_compare() -> None:
    res = client.post(
        "/api/ai/clinical/radiology-compare",
        files={
            "prior_file": ("cxr_prior.png", MINIMAL_PNG, "image/png"),
            "current_file": ("cxr_current.png", MINIMAL_PNG, "image/png"),
        },
        data={"clinical_indication": "Check congestion", "interval_notes": "Day 5", "patient_mr_no": "MR-111-04821"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["progression_status"] in ("IMPROVED", "STABLE", "WORSENED", "NEW_FINDING")
    assert len(body["data"]["interval_changes"]) >= 1
    assert len(client.get("/api/demo/audit").json()["events"]) == 1


def test_specialty_vision_dermatology_and_ophthalmology() -> None:
    derm_res = client.post(
        "/api/ai/clinical/specialty-vision-scan",
        files={"file": ("lesion.png", MINIMAL_PNG, "image/png")},
        data={"specialty": "dermatology", "clinical_notes": "Forearm scaly plaque"},
    )
    assert derm_res.status_code == 200
    derm = derm_res.json()["data"]
    assert derm["specialty"] == "dermatology"
    assert derm["morphology_description"]
    assert len(derm["differential_diagnoses"]) >= 1

    eye_res = client.post(
        "/api/ai/clinical/specialty-vision-scan",
        files={"file": ("fundus.png", MINIMAL_PNG, "image/png")},
        data={"specialty": "ophthalmology", "clinical_notes": "T2DM screening"},
    )
    assert eye_res.status_code == 200
    eye = eye_res.json()["data"]
    assert eye["specialty"] == "ophthalmology"
    assert eye["dr_grade"]
    assert len(eye["fundus_findings"]) >= 1

    bad_res = client.post(
        "/api/ai/clinical/specialty-vision-scan",
        files={"file": ("other.png", MINIMAL_PNG, "image/png")},
        data={"specialty": "orthopedics"},
    )
    assert bad_res.status_code == 400


def test_truncated_medgemma_json_recovers_clean_doctor_cards() -> None:
    import clinical_adapter as ca

    truncated = (
        '```json\n{ "triage_risk": "MODERATE", '
        '"red_flags": [ "Troponin I: 0.18 ng/mL (CRITICAL HIGH, Ref <0.04)" ], '
        '"differential_diagnoses": [ '
        '{ "condition": "Acute Coronary Syndrome (ACS)", "likelihood": "High", "reasoning": "Exertional chest tightness + elevated Troponin." }, '
        '{ "condition": "Heart Failure", "likelihood": "Moderate", "reasoning": "Bilateral basal crackles and ankle edema." }, '
        '{ "condition": "Pulmonary Embolism", "likelihood": "Consider", "reasoning": "Dyspnea and AF risk factor." } ], '
        '"recommended_workup": [ "Cardiac Enzymes (Troponin T/I)", "ECG", "Chest X-Ray" ], '
        '"treatment_plan": [ "Initiate Aspirin 81mg daily", '
        '"Consider anticoagulation (e.g., Warfarin or DOAC) for potential PE", '
        '"Consider anticoagulation (e.g., Warfarin or DOAC) for potential ACS", '
        '"Consider anticoagulation (e.g., Warfarin or DOAC) for potential PE", '
        '"Consider anticoagulation (e.g., Warfarin or DOAC) for potential'
    )
    parsed = ca._extract_json_block(truncated)
    assert parsed is not None
    assert parsed["triage_risk"] == "MODERATE"
    assert [d["condition"] for d in parsed["differential_diagnoses"]] == [
        "Acute Coronary Syndrome (ACS)",
        "Heart Failure",
        "Pulmonary Embolism",
    ]
    assert len(parsed["recommended_workup"]) == 3
    deduped_plan = ca._dedupe_str_list(parsed["treatment_plan"])
    assert len(deduped_plan) == 3


def test_medgemma_http_omits_system_role_to_prevent_thought_leak(monkeypatch) -> None:
    import asyncio
    import clinical_adapter as ca

    captured_bodies = []

    class _FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": '{"triage_risk":"HIGH"}'}}]}

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured_bodies.append(json)
            return _FakeResp()

    monkeypatch.setattr(ca.httpx, "AsyncClient", _FakeAsyncClient)
    adapter = ca.MedGemmaHttpAdapter(endpoint_url="https://mock.trycloudflare.com")
    parsed, _ = asyncio.run(adapter._ask_model("Evaluate patient"))
    assert parsed == {"triage_risk": "HIGH"}
    assert len(captured_bodies) == 1
    roles = [m["role"] for m in captured_bodies[0]["messages"]]
    assert roles == ["user"]
    assert "system" not in roles


def test_medgemma_thought_prose_parsed_into_structured_cards() -> None:
    import clinical_adapter as ca

    screenshot_prose = (
        "thought The user wants me to act as MedGemma 1.5 4B and evaluate a patient chart. "
        "**Analysis:** 1. **Triage Risk:** The patient presents with acute neurological deficits suggestive of a stroke. "
        "Given the acute neurological deficit and NIHSS of 11, the risk is likely MODERATE. "
        "2. **Red Flags:** * Sudden onset focal neurological deficits (weakness, slurred speech, facial droop). "
        "3. **Differential Diagnoses:** * **Ischemic Stroke:** Most likely given the sudden onset of focal neurological deficits and hypertension. "
        "* **Hemorrhagic Stroke:** Less likely without imaging, but needs urgent CT exclusion. "
        "* **Transient Ischemic Attack (TIA):** Possible, but symptoms persisting 2.5 hours suggest completed stroke. "
        "* **Other:** Hypoglycemia ("
    )
    parsed = ca._parse_clinical_prose_into_consult(screenshot_prose)
    assert parsed is not None
    assert parsed["triage_risk"] == "MODERATE"
    assert len(parsed["red_flags"]) == 1
    assert [d["condition"] for d in parsed["differential_diagnoses"]] == [
        "Ischemic Stroke",
        "Hemorrhagic Stroke",
        "Transient Ischemic Attack (TIA)",
    ]
    assert parsed["differential_diagnoses"][0]["likelihood"] == "High"
    assert all("thought" not in str(d).lower() for d in parsed["differential_diagnoses"])

    compact_prose = (
        "1) **Triage Risk:** HIGH\n"
        "2) **Red Flags:** Acute focal neurological deficit\n"
        "3) **Top 3 Differential Diagnoses:** Ischemic stroke, Hemorrhagic stroke (ICH), Transient Ischemic Attack (TIA)\n"
        "4) **Urgent Workup:** CT head (non-contrast), ECG, CBC\n"
        "5) **Initial Management:** IV access, obtain stat CT head"
    )
    parsed2 = ca._parse_clinical_prose_into_consult(compact_prose)
    assert parsed2 is not None
    assert parsed2["triage_risk"] == "HIGH"
    assert [d["condition"] for d in parsed2["differential_diagnoses"]] == [
        "Ischemic stroke",
        "Hemorrhagic stroke (ICH)",
        "Transient Ischemic Attack (TIA)",
    ]
    assert len(parsed2["recommended_workup"]) >= 1
    assert len(parsed2["treatment_plan"]) >= 1


def test_registration_thought_prose_parsed_cleanly() -> None:
    import clinical_adapter as ca

    screenshot3_prose = (
        "thought The user wants me to convert a patient intake note from Roman Urdu/Urdu/English "
        "into a structured bilingual HMS note and suggest a department and priority. I need to return "
        "a clean intake object. 1. **Identify the key information:** * Patient Name: Muhammad Tariq "
        "* Allergies: Penicillin injection * Request: Cardiology OPD token urgent "
        "2. **Structure the English Note:** * **Patient Name:** Muhammad Tariq * **Age:** 58 years "
        "* **Presenting Complaint:** Chest pain and shortness of breath for the past 3 days. "
        "* **Allergies:** Severe allergy to Penicillin injection, resulting in shock/fainting. "
        "3. **Structure the Urdu Note:** * **Patient Name:** محمد طارق * **Age:** 58 سال "
        "* **Presenting Complaint:** گزشتہ 3 دنوں سے سینے میں درد اور سانس پھول رہی ہے۔"
    )
    res = ca._parse_intake_prose(
        screenshot3_prose,
        spoken_text="Patient Muhammad Tariq seene mein dard, Penicillin se allergy, Cardiology OPD token urgent",
    )
    assert "thought" not in res["english_note"].lower()
    assert "thought" not in res["urdu_note"].lower()
    assert "Muhammad Tariq" in res["english_note"]
    assert "محمد طارق" in res["urdu_note"]
    assert res["suggested_department"] == "Cardiology"
    assert res["suggested_priority"] == "Urgent"
    assert any("Penicillin" in a for a in res["detected_allergies"])


def test_all_module_prose_parsers_strip_thought_and_structure() -> None:
    import clinical_adapter as ca

    brief_raw = (
        "thought The user wants a brief. 1) **Risk Level:** HIGH\n"
        "2) **Key Chart Highlights:**\n* 58M chest tightness\n* Troponin 0.18\n* eGFR 38\n"
        "3) **Red Flags:**\n* Elevated Troponin\n4) **Suggested Workup:**\n* Stat ECG\n* Serial Troponin"
    )
    brief = ca._parse_opd_brief_prose(brief_raw, {"patient_mr_no": "MR-1", "patient_name": "Tariq"})
    assert brief["risk_level"] == "HIGH"
    assert len(brief["brief_bullets"]) == 3
    assert "thought" not in str(brief).lower()

    soap_raw = (
        "thought Analyze consultation.\n"
        "1) **Subjective:** Exertional chest pain x3 days.\n"
        "2) **Objective:** BP 156/94, HR 96, SpO2 97%.\n"
        "3) **Assessment:** Suspected NSTEMI / unstable angina.\n"
        "4) **Plan:**\n* Repeat ECG\n* Serial Troponin\n"
        "5) **ICD-10 Candidates:** I21.4, I20.0"
    )
    soap = ca._parse_soap_prose(soap_raw, {"patient_mr_no": "MR-1"})
    assert "Exertional chest pain" in soap["soap"]["subjective"]
    assert len(soap["soap"]["plan"]) == 2
    assert "I21.4" in soap["icd10_candidates"]
    assert "thought" not in str(soap).lower()

    rad_raw = (
        "thought Look at CXR.\n"
        "1) **Criticality:** URGENT\n"
        "2) **Key Findings:**\n* Cardiomegaly CTR 0.56\n* Mild basal congestion\n"
        "3) **Impression:** Early pulmonary venous congestion.\n"
        "4) **Recommended Follow-Up:** Perform Echocardiogram.\n"
        "5) **Clinical Correlation Questions:**\n* Any orthopnea?\n"
        "6) **Anatomical Bounding Boxes:**\nCardiac Silhouette [ABNORMAL]: [420, 340, 760, 670] - Enlarged heart shadow"
    )
    rad = ca._parse_radiology_prose(rad_raw)
    assert rad["criticality"] == "URGENT"
    assert len(rad["findings"]) == 2
    assert len(rad["bounding_boxes"]) == 1
    assert "thought" not in str(rad).lower()

    cmp_raw = (
        "thought Compare images.\n"
        "1) **Progression Status:** WORSENED\n"
        "2) **Prior Scan Summary:** Mild LLL opacity\n"
        "3) **Current Scan Summary:** Dense left-sided consolidation\n"
        "4) **Interval Changes:**\n* Increased left lower lobe opacity\n"
        "5) **Clinical Impression:** Worsening pneumonia.\n"
        "6) **Recommended Action:** Escalate IV antibiotics."
    )
    cmp_res = ca._parse_longitudinal_prose(cmp_raw)
    assert cmp_res["progression_status"] == "WORSENED"
    assert len(cmp_res["interval_changes"]) == 1
    assert "thought" not in str(cmp_res).lower()

    lab_raw = (
        "thought Read lab.\n"
        "1) **Panel Name:** Cardiac & Renal Panel\n"
        "2) **Extracted Tests:**\nTroponin I | 0.18 | ng/mL | < 0.04 | CRITICAL HIGH\n"
        "eGFR | 38 | mL/min | >= 60 | LOW\n"
        "3) **Critical Alerts:**\n* Troponin I markedly elevated\n"
        "4) **Clinical Summary:** Myocardial injury with Stage 3b CKD."
    )
    lab_res = ca._parse_lab_prose(lab_raw)
    assert lab_res["panel_name"] == "Cardiac & Renal Panel"
    assert len(lab_res["extracted_tests"]) == 2
    assert "thought" not in str(lab_res).lower()

    rx_note, rx_bullets = ca._parse_rx_note_prose(
        "thought Check DDI.\n1) **Immediate Safety Risk:** High GI bleed risk with Diclofenac + Warfarin.\n"
        "2) **Safe Alternative Regimen:** Use Acetaminophen PRN and Azithromycin.\n"
        "3) **Monitoring Advice:** Monitor INR and renal function."
    )
    assert len(rx_bullets) == 3
    assert "thought" not in rx_note.lower()

    fu = ca._parse_followup_prose(
        "thought Clinical answer.\n1) **Direct Answer:** Azithromycin is safe in Penicillin anaphylaxis.\n"
        "2) **Key Clinical Points:**\n* Zero cross-reactivity\n* No renal dose change needed\n"
        "3) **Guideline Reference:** CPG Community-Acquired Infection Guidance"
    )
    assert "Azithromycin" in fu["answer"]
    assert len(fu["key_points"]) == 2
    assert "CPG" in fu["guideline_reference"]

    eye = ca._parse_ophthalmology_prose(
        "thought Fundus.\n1) **DR Grade:** Moderate NPDR\n2) **Urgency:** OPHTHALMOLOGY_REFERRAL\n"
        "3) **Retinal Findings:**\n* Microaneurysms present\n4) **Clinical Impression:** Moderate NPDR\n"
        "5) **Recommended Follow-Up:** Dilated exam in 4 weeks\n6) **Patient Advice:** Optimize HbA1c."
    )
    assert eye["dr_grade"] == "Moderate NPDR"
    assert eye["urgency"] == "OPHTHALMOLOGY_REFERRAL"

    derm = ca._parse_dermatology_prose(
        "thought Derm.\n1) **Urgency:** ROUTINE\n2) **Morphology Description:** Erythematous scaly plaque.\n"
        "3) **Top 3 Differential Diagnoses:**\n* Eczema: Subacute pruritic plaque\n"
        "4) **Red Flags:**\n* None\n5) **Recommended Management:**\n* KOH prep\n6) **Patient Advice:** Avoid OTC steroids."
    )
    assert derm["urgency"] == "ROUTINE"
    assert derm["differential_diagnoses"][0]["condition"] == "Eczema"

    opd_doc = ca._parse_opd_doc_prose(
        "thought Doc.\n1) **Document Type:** Discharge Summary\n2) **Risk Level:** HIGH\n"
        "3) **Key Findings:**\n* Prior LAD stenting\n4) **Abnormal Values:**\n* eGFR 38\n"
        "5) **Clinical Takeaway:** Avoid nephrotoxic NSAIDs.\n6) **Suggested Next Steps:**\n* Check renal panel",
        default_type="Auto-Detect",
    )
    assert opd_doc["document_type"] == "Discharge Summary"
    assert opd_doc["risk_level"] == "HIGH"


def test_radiology_multislice_volume_upload() -> None:
    res = client.post(
        "/api/ai/clinical/radiology-volume",
        files=[
            ("files", ("slice_01.png", MINIMAL_PNG, "image/png")),
            ("files", ("slice_02.png", MINIMAL_PNG, "image/png")),
            ("files", ("slice_03.png", MINIMAL_PNG, "image/png")),
        ],
        data={
            "modality": "CT Scan",
            "anatomy_region": "Abdomen / Liver",
            "clinical_indication": "Evaluate liver mass",
            "patient_mr_no": "MR-111-04821",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["clinician_verification_required"] is True
    assert body["data"]["slice_count"] == 3
    assert len(body["data"]["findings"]) >= 1
    assert body["data"]["impression"]

    audit_events = client.get("/api/demo/audit").json()["events"]
    assert audit_events[0]["action"] == "medgemma_multislice_volume_scan"

    bad_res = client.post(
        "/api/ai/clinical/radiology-volume",
        files=[("files", ("slice_only_one.png", MINIMAL_PNG, "image/png"))],
        data={"modality": "CT Scan"},
    )
    assert bad_res.status_code == 400


def test_clinician_evaluation_flagged_decision() -> None:
    brief = client.post("/api/ai/clinical/opd-brief", json={"patient_mr_no": "MR-111-04821", "payload": {}}).json()
    flag_res = client.post(
        "/api/ai/clinical/sign-off",
        json={
            "audit_event_id": brief["audit_event_id"],
            "staff_user": "Dr.Zohaib",
            "decision": "flagged",
            "edited_summary": "Discrepancy noted against bedside exam.",
        },
    )
    assert flag_res.status_code == 200
    assert flag_res.json()["decision"] == "flagged"
    ev = client.get("/api/demo/audit").json()["events"][0]
    assert ev["decision"] == "flagged"
    assert ev["signed_off"] is True


def test_bold_numbered_live_medgemma_outputs_parse_cleanly() -> None:
    import clinical_adapter as ca

    live_rad = (
        "**Preliminary Radiology Report**\n\n"
        "**1) Criticality:** ROUTINE\n\n"
        "**2) Key Findings:**\n"
        "*   Cardiothoracic ratio 0.56\n"
        "*   Mild left ventricular contour prominence\n"
        "*   Mild bilateral perihilar and basal interstitial prominence\n"
        "*   Blunted costophrenic angles\n"
        "*   No pneumothorax or focal lobar consolidation\n\n"
        "**3) Impression:**\n"
        "*   Mild cardiomegaly with possible early signs of pulmonary venous congestion.\n\n"
        "**4) Recommended Follow-Up:**\n"
        "*   Clinical correlation recommended."
    )
    rad = ca._parse_radiology_prose(live_rad)
    assert rad["criticality"] == "ROUTINE"
    assert len(rad["findings"]) == 5
    assert "Mild cardiomegaly" in rad["impression"]
    assert "Preliminary Radiology Report" not in rad["impression"]
    assert "Clinical correlation" in rad["recommended_followup"]

    live_consult = (
        "**1) Triage Risk:** Low-moderate risk for acute coronary syndrome (ACS) given exertional symptoms and risk factors.\n"
        "**2) Red Flags:** No immediate red flags identified based on current presentation.\n"
        "**3) Top 3 Differential Diagnoses:**\n"
        "    *   **Condition:** Stable Angina/Ischemic Heart Disease (IHD): Exertional chest tightness is classic.\n"
        "    *   **Condition:** Heart Failure (HF): Exertional dyspnea and basal crackles suggest possible fluid overload.\n"
        "    *   **Condition:** Pulmonary Embolism (PE): Exertional dyspnea can be a symptom.\n"
        "**4) Guideline-Based Workup:**\n"
        "    *   **Action:** Obtain ECG.\n"
        "    *   **Action:** Consider Troponin I.\n"
        "**5) Clinical Guideline Management:**\n"
        "    *   **Action:** Start anti-ischemic therapy and hold NSAIDs."
    )
    consult = ca._parse_clinical_prose_into_consult(live_consult)
    assert consult is not None
    assert len(consult["differential_diagnoses"]) == 3
    assert consult["differential_diagnoses"][0]["condition"].startswith("Stable Angina")
    assert consult["recommended_workup"][0] == "Obtain ECG."
    assert consult["treatment_plan"][0] == "Start anti-ischemic therapy and hold NSAIDs."

    thinking_rx = (
        "Here's a thinking process to arrive at the clinical pharmacology review:\n\n"
        "1. **Understand the Goal:** Provide concise review.\n\n"
        "**1) Immediate Safety Risk:** High GI bleeding risk from Diclofenac + Warfarin.\n"
        "**2) Safe Alternative Regimen:** Use Acetaminophen PRN and Azithromycin.\n"
        "**3) Monitoring Advice:** Monitor INR closely."
    )
    note, bullets = ca._parse_rx_note_prose(thinking_rx)
    assert "thinking process" not in note.lower()
    assert len(bullets) == 3


def test_dental_clinic_scan_and_model_routing(monkeypatch) -> None:
    import asyncio
    import clinical_adapter as ca

    res = client.post(
        "/api/ai/clinical/dental-scan",
        files={"file": ("lr6_opg.png", MINIMAL_PNG, "image/png")},
        data={
            "image_type": "opg",
            "chief_complaint": "Throbbing LR6 molar pain x4 days",
            "patient_allergies": "Penicillin (anaphylaxis)",
            "clinical_notes": "Evaluate caries and periapical bone.",
            "patient_mr_no": "MR-111-04821",
        },
    )
    assert res.status_code == 200
    body = res.json()
    d = body["data"]
    assert d["specialty"] == "dental"
    assert d["routed_model"] == "google/medgemma-2-E4B-it"
    assert len(d["dental_findings"]) >= 1
    assert len(d["differential_diagnoses"]) >= 1
    assert any("Penicillin" in a or "CONTRAINDICATED" in a for a in d["allergy_alerts"])

    audit_events = client.get("/api/demo/audit").json()["events"]
    assert audit_events[0]["action"] == "medgemma_dental_opg_scan"

    bad = client.post("/api/ai/clinical/dental-scan", data={"image_type": "orthodontics"})
    assert bad.status_code == 400

    # Verify MedGemmaHttpAdapter routes both dental and doctor_consult to MedGemma 2 E4B
    captured_models: list[str] = []

    class _FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": (
                                "<|channel>thought\nInspecting OPG...\n<channel|>"
                                "1) **Urgency:** URGENT\n"
                                "2) **Affected Regions / Teeth:** #46 (LR6)\n"
                                "3) **Key Dental Findings:** Deep distal caries with periapical radiolucency.\n"
                                "4) **Differential Diagnoses:** Periapical abscess: Radiolucency at apex.\n"
                                "5) **Recommended Dental Management:** Endodontic evaluation and Clindamycin if needed.\n"
                                "6) **Patient Advice:** Avoid biting hard food on right side."
                            )
                        }
                    }
                ]
            }

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured_models.append(json["model"])
            return _FakeResp()

    monkeypatch.setattr(ca.httpx, "AsyncClient", _FakeAsyncClient)
    adapter = ca.MedGemmaHttpAdapter(endpoint_url="https://mock.trycloudflare.com", model_name="google/medgemma-2-E4B-it")
    dent_out = asyncio.run(
        adapter.scan_dental_image(
            file_bytes=MINIMAL_PNG,
            mime_type="image/png",
            filename="opg.png",
            image_type="opg",
            chief_complaint="Molar pain",
            patient_allergies="Penicillin",
            clinical_notes="",
            patient_mr_no="MR-111-04821",
        )
    )
    assert dent_out["routed_model"] == "google/medgemma-2-E4B-it"
    assert dent_out["urgency"] == "URGENT"
    assert "thought" not in str(dent_out).lower()

    asyncio.run(adapter.doctor_consult(patient_data={"patient_name": "Test", "chief_complaint": "Chest pain"}))
    assert captured_models == ["google/medgemma-2-E4B-it", "google/medgemma-2-E4B-it"]


def test_hospital_rag_retrieval() -> None:
    import hospital_rag as hr

    sehat = hr.retrieve_hospital_rag("Sehat Card Plus Troponin ECG pre-auth", category="claims", top_k=2)
    assert len(sehat) >= 1
    assert sehat[0]["doc_id"] == "sehat-card-plus-kp"

    beds = hr.retrieve_hospital_rag("ICU step-down 132 beds OT safety checklist", category="beds_ot", top_k=2)
    assert any(d["doc_id"] == "ipd-icu-bed-policy" for d in beds)

    phc = hr.retrieve_hospital_rag("PHC quality MLC register Break-the-Glass", top_k=3)
    assert any(d["doc_id"] == "phc-quality-mlc-manual" for d in phc)


def test_ops_claims_audit_and_upload_signoff() -> None:
    import json as py_json

    line_items = [
        {"item": "CCU Bed", "qty": 2, "unit_pkr": 18000},
        {"item": "Cardiac Labs", "qty": 1, "unit_pkr": 10000},
    ]
    res = client.post(
        "/api/ai/ops/claims-audit",
        files={"file": ("discharge_slip.png", MINIMAL_PNG, "image/png")},
        data={
            "claim_id": "CLM-111-881",
            "patient_mr_no": "MR-111-04821",
            "patient_name": "Muhammad Tariq (58M)",
            "panel_type": "Sehat Card Plus (KP SSP)",
            "panel_cap_pkr": "40000",
            "clinical_summary": "NSTEMI elevated Troponin I admitted to CCU",
            "line_items_json": py_json.dumps(line_items),
            "attached_docs": "Verified CNIC Copy",
        },
    )
    assert res.status_code == 200
    body = res.json()
    d = body["data"]
    assert d["ops_module"] == "claims"
    assert d["financial_summary"]["gross_total_pkr"] == 46000
    assert d["financial_summary"]["panel_covered_pkr"] == 40000
    assert d["financial_summary"]["patient_copay_pkr"] == 6000
    assert d["claim_status"] == "MISSING_DOCS"
    assert len(d["rag_sources"]) >= 1
    assert len(d["simulated_tool_calls"]) >= 1

    sign_res = client.post(
        "/api/ai/clinical/sign-off",
        json={"audit_event_id": body["audit_event_id"], "staff_user": "Dr.Zohaib", "decision": "approved"},
    )
    assert sign_res.status_code == 200
    assert sign_res.json()["signed_off"] is True


def test_ops_beds_ot_supply_hr_and_coo_bi() -> None:
    beds = client.post(
        "/api/ai/ops/beds-ot",
        json={"patient_mr_no": "MR-111-04792", "payload": {"request_text": "ICU full 10/10 stroke patient needs ICU"}},
    )
    assert beds.status_code == 200
    bd = beds.json()["data"]
    assert bd["ops_module"] == "beds_ot"
    assert bd["urgency"] in ("URGENT", "CRITICAL")
    assert len(bd["rag_sources"]) >= 1

    sup = client.post("/api/ai/ops/supply-plan", json={"patient_mr_no": "OPS-SUPPLY-111", "payload": {}})
    assert sup.status_code == 200
    sd = sup.json()["data"]
    assert sd["ops_module"] == "supply"
    # Deterministic PO total: 100*920 + 1000*38 + 120*210 + 80*1150 = 92000 + 38000 + 25200 + 92000 = 247200
    assert sd["po_summary"]["draft_po_total_pkr"] == 247200

    hr = client.post("/api/ai/ops/hr-roster", json={"patient_mr_no": "OPS-HR-111", "payload": {}})
    assert hr.status_code == 200
    hd = hr.json()["data"]
    assert hd["ops_module"] == "hr_roster"
    assert hd["compliance_status"] == "HARD_BLOCK_AND_HOLD"
    assert any("Shazia" in b for b in hd["hard_blocks"])
    assert hd["payroll_variance_pkr"] == 30500

    coo = client.post(
        "/api/ai/ops/coo-bi",
        json={"patient_mr_no": "OPS-COO-111", "payload": {"query_text": "Aaj OPD revenue aur PHC audit dikhao"}},
    )
    assert coo.status_code == 200
    cd = coo.json()["data"]
    assert cd["ops_module"] == "coo_bi"
    assert cd["kpis"]["opd_revenue_pkr"] == 284500
    assert len(cd["rag_sources"]) >= 1


def test_ops_live_medgemma_adapter_routing_and_thought_stripping(monkeypatch) -> None:
    import asyncio
    import clinical_adapter as ca

    captured_models: list[str] = []

    class _FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": (
                                "<|channel>thought\nChecking PHC & Revenue Builder datasets...\n<channel|>"
                                "1) **Executive Answer:** Today's OPD revenue is PKR 284,500 across 215 tokens.\n"
                                "2) **Urdu Summary:** Aaj ki total OPD collection Rs 284,500 rahi.\n"
                                "3) **Bottlenecks:** Cardiology OPD 38 min wait due to single ECG desk.\n"
                                "4) **PHC Compliance Actions:** Complete 4 MLC logs and review Break-the-Glass event.\n"
                                "5) **Prioritized Actions:** Add second ECG tech and clear Sehat Card ECG docs."
                            )
                        }
                    }
                ]
            }

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured_models.append(json["model"])
            return _FakeResp()

    monkeypatch.setattr(ca.httpx, "AsyncClient", _FakeAsyncClient)
    adapter = ca.MedGemmaHttpAdapter(endpoint_url="https://mock.trycloudflare.com", model_name="google/medgemma-2-E4B-it")
    out = asyncio.run(adapter.query_coo_bi({"query_text": "OPD collection & bottlenecks"}))
    assert captured_models == ["google/medgemma-2-E4B-it"]
    assert "PKR 284,500" in out["executive_answer"]
    assert "thought" not in str(out).lower()
    assert len(out["prioritized_actions"]) >= 1










