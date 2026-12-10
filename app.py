"""Sehatyar HMS × MedGemma 1.5 Clinical Copilot Demo Server."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from clinical_adapter import (
    ClinicalModelPort,
    MedGemmaHttpAdapter,
    MedGemmaUnavailableError,
    clear_runtime_endpoint,
    create_clinical_model,
    save_runtime_endpoint,
)
from dummy_data import HOSPITAL_CONTEXT, get_modules_metadata

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Sehatyar HMS × MedGemma Clinical Copilot Demo",
    version="2.0.0",
)


@app.middleware("http")
async def disable_static_browser_cache(request: Request, call_next: Any) -> Any:
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

clinical_model: ClinicalModelPort = create_clinical_model()
AUDIT_LOG: list[dict[str, Any]] = []


@app.exception_handler(MedGemmaUnavailableError)
async def medgemma_unavailable_handler(request: Request, exc: MedGemmaUnavailableError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})


class ClinicalRequest(BaseModel):
    hospital_code: str = Field(default=HOSPITAL_CONTEXT["hospital_code"])
    staff_user_id: str = Field(default=HOSPITAL_CONTEXT["staff_user_id"])
    staff_user: str = Field(default=HOSPITAL_CONTEXT["staff_user"])
    role: str = Field(default=HOSPITAL_CONTEXT["role"])
    patient_mr_no: str = Field(default="MR-111-04821")
    payload: dict[str, Any] = Field(default_factory=dict)


class SignOffRequest(BaseModel):
    audit_event_id: str
    staff_user: str = Field(default=HOSPITAL_CONTEXT["staff_user"])
    decision: str = Field(default="approved")
    edited_summary: str = Field(default="")


class ConnectEndpointRequest(BaseModel):
    endpoint_url: str
    model_name: str = Field(default="google/medgemma-2-E4B-it")
    api_key: str = Field(default="")


class FollowUpRequest(BaseModel):
    hospital_code: str = Field(default=HOSPITAL_CONTEXT["hospital_code"])
    staff_user_id: str = Field(default=HOSPITAL_CONTEXT["staff_user_id"])
    staff_user: str = Field(default=HOSPITAL_CONTEXT["staff_user"])
    role: str = Field(default=HOSPITAL_CONTEXT["role"])
    patient_mr_no: str = Field(default="MR-111-04821")
    patient_summary: str
    prior_assessment: str = Field(default="")
    question: str


def _append_audit(req: ClinicalRequest, module: str, action: str, summary: str) -> str:
    event_id = f"aud_{uuid.uuid4().hex[:8]}"
    AUDIT_LOG.insert(
        0,
        {
            "audit_event_id": event_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hospital_code": req.hospital_code,
            "hospital_name": HOSPITAL_CONTEXT["hospital_name"],
            "staff_user_id": req.staff_user_id,
            "staff_user": req.staff_user,
            "role": req.role,
            "module": module,
            "action": action,
            "patient_mr_no": req.patient_mr_no,
            "model": clinical_model.model_name,
            "inference_mode": clinical_model.inference_mode,
            "summary": summary,
            "signed_off": False,
            "signed_by": None,
            "signed_at": None,
            "decision": None,
            "edited_summary": None,
        },
    )
    return event_id


MAX_UPLOAD_BYTES = 15 * 1024 * 1024
IMAGE_EXT_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
DOC_EXT_MIME = {
    **IMAGE_EXT_MIME,
    ".pdf": "application/pdf",
    ".txt": "text/plain",
}


def _validate_upload(file: UploadFile, content: bytes, allow_pdf: bool = True, allow_text: bool = True) -> tuple[str, str]:
    """Validate uploaded medical image/PDF/text strictly in memory."""
    filename = Path(file.filename or "uploaded_file").name
    ext = Path(filename).suffix.lower()

    if ext == ".dcm":
        raise HTTPException(
            status_code=400,
            detail=(
                "Raw DICOM (.dcm) files require server-side Orthanc/pydicom PNG rendering. "
                "Please export as PNG, JPEG, WEBP, or PDF to scan in this demo."
            ),
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds the 15 MB demo limit.")

    allowed = dict(IMAGE_EXT_MIME)
    if allow_pdf:
        allowed[".pdf"] = "application/pdf"
    if allow_text:
        allowed[".txt"] = "text/plain"

    content_type = (file.content_type or "").split(";")[0].strip().lower()
    if ext in allowed:
        mime_type = allowed[ext]
    elif content_type in allowed.values():
        mime_type = content_type
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext or content_type}'. Allowed formats: PNG, JPEG, WEBP, PDF{', TXT' if allow_text else ''}.",
        )

    return filename, mime_type


def _envelope(audit_event_id: str, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "audit_event_id": audit_event_id,
        "hospital_code": HOSPITAL_CONTEXT["hospital_code"],
        "model": clinical_model.model_name,
        "inference_mode": clinical_model.inference_mode,
        "clinician_verification_required": True,
        "disclaimer": (
            "Clinical Decision Support Only (AI Draft) — "
            "Verify against patient chart and sign off before saving to HMS."
        ),
        "data": data,
    }


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/demo/modules")
async def demo_modules() -> dict[str, Any]:
    return {
        "hospital": HOSPITAL_CONTEXT,
        "vision_ready": bool(getattr(clinical_model, "vision_ready", False)),
        "endpoint_url": getattr(clinical_model, "endpoint_url", ""),
        "modules": get_modules_metadata(
            inference_mode=clinical_model.inference_mode,
            model_name=clinical_model.model_name,
        ),
    }


@app.post("/api/demo/connect-endpoint")
async def connect_endpoint(req: ConnectEndpointRequest) -> dict[str, Any]:
    global clinical_model
    base_url = req.endpoint_url.strip().rstrip("/")
    if not (base_url.startswith("http://") or base_url.startswith("https://")):
        raise HTTPException(
            status_code=400,
            detail="Endpoint URL must start with http:// or https:// (for example, https://xxxx.trycloudflare.com).",
        )

    headers: dict[str, str] = {}
    if req.api_key.strip():
        headers["Authorization"] = f"Bearer {req.api_key.strip()}"

    health_data: dict[str, Any] = {}
    reachable = False
    last_err = ""
    async with httpx.AsyncClient(timeout=8.0) as client:
        for probe_path in ("/health", "/v1/models"):
            try:
                resp = await client.get(f"{base_url}{probe_path}", headers=headers)
                if 200 <= resp.status_code < 300:
                    reachable = True
                    try:
                        health_data = resp.json()
                    except Exception:
                        health_data = {"status": "ok", "probe": probe_path}
                    break
                last_err = f"{probe_path} returned HTTP {resp.status_code}"
            except Exception as exc:
                last_err = str(exc)

    if not reachable:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Could not reach live MedGemma endpoint at {base_url} ({last_err}). "
                "Verify Colab Step 4 tunnel cell is running and the URL is copied completely."
            ),
        )

    chosen_model = req.model_name.strip() or "google/medgemma-2-E4B-it"
    save_runtime_endpoint(base_url, chosen_model, req.api_key.strip())
    clinical_model = MedGemmaHttpAdapter(
        endpoint_url=base_url,
        model_name=chosen_model,
        api_key=req.api_key.strip(),
    )
    return {
        "connected": True,
        "endpoint_url": base_url,
        "model": clinical_model.model_name,
        "inference_mode": clinical_model.inference_mode,
        "vision_ready": True,
        "health": health_data,
    }


@app.post("/api/demo/disconnect-endpoint")
async def disconnect_endpoint() -> dict[str, Any]:
    global clinical_model
    clear_runtime_endpoint()
    clinical_model = create_clinical_model()
    return {
        "connected": False,
        "endpoint_url": getattr(clinical_model, "endpoint_url", ""),
        "model": clinical_model.model_name,
        "inference_mode": clinical_model.inference_mode,
        "vision_ready": bool(getattr(clinical_model, "vision_ready", False)),
    }


@app.post("/api/ai/clinical/doctor-consult")
async def doctor_consult(
    patient_name: str = Form("Muhammad Tariq"),
    age: str = Form("58"),
    gender: str = Form("Male"),
    patient_mr_no: str = Form("MR-111-04821"),
    bp: str = Form("156/94 mmHg"),
    hr: str = Form("96 bpm"),
    spo2: str = Form("97% RA"),
    temp: str = Form("98.4 F"),
    weight_kg: str = Form("84"),
    chief_complaint: str = Form(...),
    history: str = Form(""),
    allergies: str = Form(""),
    current_meds: str = Form(""),
    physical_exam: str = Form(""),
    lab_notes: str = Form(""),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
    file: UploadFile | None = File(None),
) -> dict[str, Any]:
    file_bytes: bytes | None = None
    mime_type: str | None = None
    filename: str | None = None
    if file is not None and (file.filename or "").strip():
        content = await file.read()
        filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=True)
        file_bytes = content

    patient_data = {
        "patient_name": patient_name,
        "age": age,
        "gender": gender,
        "patient_mr_no": patient_mr_no,
        "bp": bp,
        "hr": hr,
        "spo2": spo2,
        "temp": temp,
        "weight_kg": weight_kg,
        "chief_complaint": chief_complaint,
        "history": history,
        "allergies": allergies,
        "current_meds": current_meds,
        "physical_exam": physical_exam,
        "lab_notes": lab_notes,
    }
    data = await clinical_model.doctor_consult(
        patient_data=patient_data,
        file_bytes=file_bytes,
        mime_type=mime_type,
        filename=filename,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    doc_tag = f" + {filename}" if filename else ""
    audit_id = _append_audit(
        audit_req,
        module="Doctor Consult (/opd)",
        action="medgemma_doctor_consult",
        summary=f"Consult for {patient_name}{doc_tag} · Risk={data.get('triage_risk')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/doctor-followup")
async def doctor_followup(req: FollowUpRequest) -> dict[str, Any]:
    data = await clinical_model.doctor_followup(
        patient_summary=req.patient_summary,
        prior_assessment=req.prior_assessment,
        question=req.question,
    )
    audit_req = ClinicalRequest(
        hospital_code=req.hospital_code,
        staff_user_id=req.staff_user_id,
        staff_user=req.staff_user,
        role=req.role,
        patient_mr_no=req.patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Doctor Consult (/opd)",
        action="medgemma_doctor_followup",
        summary=f"Follow-up Q: {req.question[:90]}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/opd-brief")
async def opd_brief(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.opd_brief(payload)
    audit_id = _append_audit(
        req,
        module="OPD (/opd)",
        action="ai_opd_brief_generated",
        summary=f"Risk={data.get('risk_level')} pre-consult brief for {data.get('patient_name', req.patient_mr_no)}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/soap-draft")
async def soap_draft(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.soap_draft(payload)
    audit_id = _append_audit(
        req,
        module="OPD (/opd)",
        action="ai_soap_draft_generated",
        summary=f"Structured SOAP draft ({len(data.get('icd10_candidates', []))} ICD-10 candidates)",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/radiology-draft")
async def radiology_draft(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.radiology_draft(payload)
    audit_id = _append_audit(
        req,
        module="Radiology (/radiology)",
        action="ai_radiology_draft_generated",
        summary=f"{data.get('study_name')} · Criticality={data.get('criticality')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/lab-extract")
async def lab_extract(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.lab_extract(payload)
    audit_id = _append_audit(
        req,
        module="Laboratory (/lab)",
        action="ai_lab_extract_generated",
        summary=f"{data.get('panel_name')} · {len(data.get('extracted_tests', []))} tests extracted",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/rx-safety-check")
async def rx_safety_check(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.rx_safety_check(payload)
    audit_id = _append_audit(
        req,
        module="Pharmacy (/pharmacy)",
        action="ai_rx_safety_checked",
        summary=f"Rx {data.get('rx_id')} · Status={data.get('overall_status')} ({data.get('alert_count')} alerts)",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/intake-dictate")
async def intake_dictate(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.intake_dictate(payload)
    audit_id = _append_audit(
        req,
        module="Registration (/patients/new)",
        action="ai_intake_dictation_structured",
        summary=f"Dept={data.get('suggested_department')} ({data.get('suggested_priority')})",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/radiology-upload")
async def radiology_upload(
    file: UploadFile = File(...),
    modality: str = Form("X-ray"),
    patient_mr_no: str = Form("MR-111-04821"),
    clinical_indication: str = Form(""),
    localize_anatomy: bool = Form(True),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    content = await file.read()
    filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=False)
    data = await clinical_model.scan_radiology_document(
        file_bytes=content,
        mime_type=mime_type,
        filename=filename,
        modality=modality,
        clinical_indication=clinical_indication,
        patient_mr_no=patient_mr_no,
        localize_anatomy=localize_anatomy,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Radiology (/radiology)",
        action="ai_radiology_document_scanned",
        summary=f"Scanned '{filename}' ({modality}) · Criticality={data.get('criticality')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/radiology-volume")
async def radiology_volume(
    files: list[UploadFile] = File(...),
    modality: str = Form("CT Scan"),
    anatomy_region: str = Form("Abdomen / Chest / Brain"),
    clinical_indication: str = Form(""),
    patient_mr_no: str = Form("MR-111-04821"),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    if len(files) < 2 or len(files) > 6:
        raise HTTPException(
            status_code=400,
            detail="Please upload between 2 and 6 contiguous image slices (PNG/JPG/WEBP) for multi-slice CT/MRI analysis.",
        )
    slices: list[tuple[bytes, str, str]] = []
    for f in files:
        content = await f.read()
        fname, mtype = _validate_upload(f, content, allow_pdf=False, allow_text=False)
        slices.append((content, mtype, fname))

    data = await clinical_model.scan_radiology_volume(
        slices=slices,
        modality=modality,
        anatomy_region=anatomy_region,
        clinical_indication=clinical_indication,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Radiology (/radiology)",
        action="medgemma_multislice_volume_scan",
        summary=f"Analyzed {len(slices)} {modality} slices ({anatomy_region}) · Criticality={data.get('criticality')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/radiology-compare")
async def radiology_compare(
    prior_file: UploadFile = File(...),
    current_file: UploadFile = File(...),
    clinical_indication: str = Form(""),
    interval_notes: str = Form(""),
    patient_mr_no: str = Form("MR-111-04821"),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    prior_bytes = await prior_file.read()
    prior_name, prior_mime = _validate_upload(prior_file, prior_bytes, allow_pdf=False, allow_text=False)
    current_bytes = await current_file.read()
    current_name, current_mime = _validate_upload(current_file, current_bytes, allow_pdf=False, allow_text=False)

    data = await clinical_model.compare_radiology_documents(
        prior_bytes=prior_bytes,
        prior_mime=prior_mime,
        prior_name=prior_name,
        current_bytes=current_bytes,
        current_mime=current_mime,
        current_name=current_name,
        clinical_indication=clinical_indication,
        interval_notes=interval_notes,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Radiology (/radiology)",
        action="medgemma_longitudinal_cxr_compare",
        summary=f"Compared '{prior_name}' vs '{current_name}' · Status={data.get('progression_status')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/specialty-vision-scan")
async def specialty_vision_scan(
    file: UploadFile = File(...),
    specialty: str = Form("dermatology"),
    clinical_notes: str = Form(""),
    patient_mr_no: str = Form("MR-111-04821"),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    spec = specialty.strip().lower()
    if spec not in ("dermatology", "ophthalmology"):
        raise HTTPException(status_code=400, detail="Specialty must be 'dermatology' or 'ophthalmology'.")

    content = await file.read()
    filename, mime_type = _validate_upload(file, content, allow_pdf=False, allow_text=False)
    data = await clinical_model.scan_specialty_vision(
        file_bytes=content,
        mime_type=mime_type,
        filename=filename,
        specialty=spec,
        clinical_notes=clinical_notes,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Derm & Eye Clinic (/specialty-vision)",
        action=f"medgemma_{spec}_scan",
        summary=f"Scanned '{filename}' ({spec}) · Urgency={data.get('urgency')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/dental-scan")
async def dental_scan(
    image_type: str = Form("opg"),
    chief_complaint: str = Form(""),
    patient_allergies: str = Form(""),
    clinical_notes: str = Form(""),
    patient_mr_no: str = Form("MR-111-04821"),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
    file: UploadFile | None = File(None),
) -> dict[str, Any]:
    itype = image_type.strip().lower()
    if itype not in ("opg", "periapical", "intraoral", "text_consult"):
        raise HTTPException(
            status_code=400,
            detail="image_type must be 'opg', 'periapical', 'intraoral', or 'text_consult'.",
        )
    file_bytes: bytes | None = None
    mime_type: str | None = None
    filename: str | None = None
    if file is not None and (file.filename or "").strip():
        content = await file.read()
        filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=False)
        file_bytes = content

    data = await clinical_model.scan_dental_image(
        file_bytes=file_bytes,
        mime_type=mime_type,
        filename=filename,
        image_type=itype,
        chief_complaint=chief_complaint,
        patient_allergies=patient_allergies,
        clinical_notes=clinical_notes,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Dental Clinic (/dental)",
        action=f"medgemma_dental_{itype}_scan",
        summary=f"Dental ({itype}) '{filename or 'chart'}' · Urgency={data.get('urgency')} · Model={data.get('routed_model')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/lab-upload")
async def lab_upload(
    file: UploadFile = File(...),
    patient_mr_no: str = Form("MR-111-04821"),
    clinical_context: str = Form(""),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    content = await file.read()
    filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=True)
    data = await clinical_model.scan_lab_document(
        file_bytes=content,
        mime_type=mime_type,
        filename=filename,
        clinical_context=clinical_context,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="Laboratory (/lab)",
        action="ai_lab_document_scanned",
        summary=f"Scanned lab doc '{filename}' · {len(data.get('extracted_tests', []))} tests extracted",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/opd-document-scan")
async def opd_document_scan(
    file: UploadFile = File(...),
    document_type: str = Form("Auto-Detect"),
    patient_mr_no: str = Form("MR-111-04821"),
    clinical_context: str = Form(""),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
) -> dict[str, Any]:
    content = await file.read()
    filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=True)
    data = await clinical_model.scan_opd_document(
        file_bytes=content,
        mime_type=mime_type,
        filename=filename,
        document_type=document_type,
        clinical_context=clinical_context,
        patient_mr_no=patient_mr_no,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    audit_id = _append_audit(
        audit_req,
        module="OPD (/opd)",
        action="ai_opd_external_document_scanned",
        summary=f"Scanned OPD doc '{filename}' ({data.get('document_type')}) · Risk={data.get('risk_level')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/ops/claims-audit")
async def ops_claims_audit(
    claim_id: str = Form("CLM-111-881"),
    patient_mr_no: str = Form("MR-111-04821"),
    patient_name: str = Form("Muhammad Tariq (58M)"),
    panel_type: str = Form("Sehat Card Plus (KP SSP)"),
    panel_cap_pkr: float = Form(120000),
    clinical_summary: str = Form(""),
    line_items_json: str = Form("[]"),
    attached_docs: str = Form(""),
    staff_user: str = Form(HOSPITAL_CONTEXT["staff_user"]),
    hospital_code: str = Form(HOSPITAL_CONTEXT["hospital_code"]),
    file: UploadFile | None = File(None),
) -> dict[str, Any]:
    try:
        line_items = json.loads(line_items_json or "[]")
        if not isinstance(line_items, list):
            line_items = []
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid line_items_json: {exc}") from exc

    docs_list = [d.strip() for d in attached_docs.replace("\n", ",").split(",") if d.strip()]
    file_bytes: bytes | None = None
    mime_type: str | None = None
    filename: str | None = None
    if file is not None and (file.filename or "").strip():
        content = await file.read()
        filename, mime_type = _validate_upload(file, content, allow_pdf=True, allow_text=True)
        file_bytes = content

    payload = {
        "claim_id": claim_id,
        "patient_mr_no": patient_mr_no,
        "patient_name": patient_name,
        "panel_type": panel_type,
        "panel_cap_pkr": panel_cap_pkr,
        "clinical_summary": clinical_summary,
        "line_items": line_items,
        "attached_docs": docs_list,
    }
    data = await clinical_model.audit_claim_billing(
        payload=payload,
        file_bytes=file_bytes,
        mime_type=mime_type,
        filename=filename,
    )
    audit_req = ClinicalRequest(
        hospital_code=hospital_code,
        staff_user=staff_user,
        patient_mr_no=patient_mr_no,
    )
    fin = data.get("financial_summary") or {}
    audit_id = _append_audit(
        audit_req,
        module="Panels & Billing (/insurance · /billing)",
        action="medgemma_ops_claims_audit",
        summary=(
            f"Claim {claim_id} ({panel_type}) · Gross PKR {fin.get('gross_total_pkr', 0):,} · "
            f"Status={data.get('claim_status')}"
        ),
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/ops/beds-ot")
async def ops_beds_ot(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.optimize_beds_ot(payload)
    audit_id = _append_audit(
        req,
        module="IPD Beds & OT (/ipd · /ot)",
        action="medgemma_ops_beds_ot_plan",
        summary=f"Bed/OT Plan ({data.get('urgency')}) -> {data.get('recommended_ward')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/ops/supply-plan")
async def ops_supply_plan(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.plan_supply_blood_biomed(payload)
    po_total = (data.get("po_summary") or {}).get("draft_po_total_pkr", 0)
    audit_id = _append_audit(
        req,
        module="Supply, Blood Bank & BioMed (/purchasing · /bloodbank)",
        action="medgemma_ops_supply_po_draft",
        summary=f"Draft PO PKR {po_total:,} · Priority={data.get('priority_level')}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/ops/hr-roster")
async def ops_hr_roster(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.audit_hr_roster_payroll(payload)
    audit_id = _append_audit(
        req,
        module="HR, Roster & Payroll (/hr · /roster · /payroll)",
        action="medgemma_ops_hr_roster_audit",
        summary=(
            f"Status={data.get('compliance_status')} · HardBlocks={len(data.get('hard_blocks') or [])} · "
            f"PayrollVar PKR {data.get('payroll_variance_pkr', 0):,}"
        ),
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/ops/coo-bi")
async def ops_coo_bi(req: ClinicalRequest) -> dict[str, Any]:
    payload = {"patient_mr_no": req.patient_mr_no, **req.payload}
    data = await clinical_model.query_coo_bi(payload)
    audit_id = _append_audit(
        req,
        module="AI COO, BI & PHC Quality (/reports/builder · /quality)",
        action="medgemma_ops_coo_bi_query",
        summary=f"COO/PHC Query: {str(data.get('query') or '')[:80]}",
    )
    return _envelope(audit_id, data)


@app.post("/api/ai/clinical/sign-off")
async def sign_off(req: SignOffRequest) -> dict[str, Any]:
    for entry in AUDIT_LOG:
        if entry["audit_event_id"] == req.audit_event_id:
            entry["signed_off"] = True
            entry["signed_by"] = req.staff_user
            entry["signed_at"] = datetime.now(timezone.utc).isoformat()
            entry["decision"] = req.decision
            entry["edited_summary"] = req.edited_summary or None
            return {
                "audit_event_id": req.audit_event_id,
                "signed_off": True,
                "signed_by": entry["signed_by"],
                "signed_at": entry["signed_at"],
                "decision": entry["decision"],
            }
    raise HTTPException(status_code=404, detail="Audit event not found")


@app.get("/api/demo/audit")
async def get_audit() -> dict[str, Any]:
    return {
        "hospital_code": HOSPITAL_CONTEXT["hospital_code"],
        "hospital_name": HOSPITAL_CONTEXT["hospital_name"],
        "total": len(AUDIT_LOG),
        "events": AUDIT_LOG,
    }
