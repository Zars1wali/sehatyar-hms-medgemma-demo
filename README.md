# Sehatyar HMS × MedGemma 2 (E4B) — Clinical & Hospital Management Copilot Demo

Interactive demonstration of **Google MedGemma 2 (`google/medgemma-2-E4B-it`)** integrated across **Sehatyar HMS** clinical and non-clinical hospital management workflows (modeled on **TALHA HOSPITAL · Code 111**).

## Modules Included

### Clinical AI Modules
1. **Doctor Consult (`/opd`)** — Chart auto-extract, red flags, differential diagnoses, CPG workup/plan, medication safety, and interactive follow-up Q&A.
2. **Radiology (`/radiology`)** — X-ray / CT / MRI preliminary read, anatomical bounding-box localization, multi-slice volume review (2–6 slices), and prior-vs-current CXR comparison.
3. **Laboratory (`/lab`)** — Scanned lab slip OCR extraction & automatic critical Troponin / HbA1c / eGFR flagging.
4. **Derm & Eye Clinic (`/specialty-vision`)** — Dermatology lesion assessment & retinal fundus diabetic retinopathy screening.
5. **Dental Clinic (`/dental`)** — OPG, periapical X-ray, and intraoral photo evaluation with allergy-safe antibiotic alerts.
6. **Pharmacy (`/pharmacy`)** — Deterministic allergy, drug-drug interaction (DDI), and renal dosing guardrails + MedGemma pharmacology notes.
7. **Registration (`/patients/new`)** — Bilingual Roman Urdu / Urdu + English intake structuring and OPD department triage.

### Hospital Management AI Modules (MedGemma 2 + Hospital RAG + Deterministic Guardrails)
8. **Panels & Billing (`/insurance · /billing`)** — KP Sehat Card Plus & Zakat / Baitul Maal claim pre-audit, ICD-10 coding, missing doc detection, and exact PKR calculations.
9. **IPD Beds & OT (`/ipd · /ot`)** — 132-bed ward matrix & 6-room OT conflict/step-down planner with WHO Surgical Safety checks.
10. **Supply, Blood Bank & BioMed (`/purchasing · /bloodbank`)** — 172-item formulary low-stock Draft PO math, 8×5 Blood Bank expiry/TTI triage, and BioMed PM escalations.
11. **HR, Roster & Payroll (`/hr · /roster · /payroll`)** — Hard PMDC/PNC license blocks on critical shifts and payroll overtime/advance variance holds.
12. **AI COO & BI (`/reports/builder · /quality`)** — Bilingual Roman Urdu / English executive KPI & PHC/MLC quality copilot over 9 Report Builder datasets.

## Quickstart

### 1. Run Locally
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8001
```
Open `http://127.0.0.1:8001` in your browser.

### 2. Connect Live MedGemma 2 (Free Google Colab T4)
1. Upload `colab/sehatyar_medgemma_1_5_colab_t4.ipynb` to Google Colab and select **T4 GPU**.
2. Accept the license for `google/medgemma-2-E4B-it` on Hugging Face and run all cells.
3. Copy the printed `https://....trycloudflare.com` URL and click **Connect MedGemma** in the demo sidebar.

### 3. Run Tests
```bash
pytest tests/test_demo.py -v
```
