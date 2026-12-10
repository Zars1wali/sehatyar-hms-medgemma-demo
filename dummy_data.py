"""Dummy Pakistani hospital clinical data for TALHA HOSPITAL (code 111)."""

from __future__ import annotations

HOSPITAL_CONTEXT = {
    "hospital_name": "TALHA HOSPITAL",
    "hospital_code": "111",
    "city": "Battagram, KPK",
    "staff_user_id": "usr_dr_zohaib",
    "staff_user": "Dr.Zohaib",
    "role": "Doctor / Consultant",
    "department": "Cardiology",
}

OPD_CASES = {
    "MR-111-04821": {
        "patient_mr_no": "MR-111-04821",
        "token": "CRD-014",
        "name": "Muhammad Tariq",
        "age": 58,
        "gender": "Male",
        "status": "In consultation",
        "wait_minutes": 18,
        "chief_complaint": "Exertional retrosternal chest tightness and mild dyspnea x3 days",
        "vitals": {
            "bp": "156/94 mmHg",
            "hr": "96 bpm",
            "spo2": "97% RA",
            "temp": "98.4 F",
            "weight_kg": 84,
        },
        "history": [
            "Hypertension x8 years (suboptimal control)",
            "Type 2 Diabetes Mellitus x6 years",
            "Prior ECG (2 weeks ago): nonspecific anterior ST-T flattening",
            "Atrial fibrillation (paroxysmal)",
        ],
        "allergies": ["Penicillin (severe anaphylaxis documented in 2022 intake note)"],
        "active_meds": ["Warfarin 5mg OD", "Metformin 1000mg BD", "Lisinopril 10mg OD"],
        "recent_labs": {
            "troponin_i": "0.18 ng/mL (CRITICAL HIGH, ref <0.04)",
            "hba1c": "8.9% (HIGH, ref <6.5%)",
            "creatinine": "1.9 mg/dL (HIGH, ref 0.7-1.3)",
            "egfr": "38 mL/min/1.73m2 (LOW)",
        },
        "sample_dictation": (
            "Patient Muhammad Tariq, 58 saal, teen din se chalne par seene mein jakran aur "
            "thodi saans phoolne ki shikayat hai. BP 156/94 hai, Troponin 0.18 mild elevated aaya hai "
            "aur Creatinine 1.9 par eGFR 38 hai. Serial ECG repeat karna hai, ACS protocol aur "
            "renal-safe cardiology review plan karein, Penicillin allergy highlight rakhein."
        ),
    },
    "MR-111-04829": {
        "patient_mr_no": "MR-111-04829",
        "token": "CRD-015",
        "name": "Amina Khatoon",
        "age": 47,
        "gender": "Female",
        "status": "Triaged",
        "wait_minutes": 12,
        "chief_complaint": "Intermittent palpitations, fatigue, and mild exertional dyspnea x2 weeks",
        "vitals": {
            "bp": "128/80 mmHg",
            "hr": "108 bpm",
            "spo2": "98% RA",
            "temp": "98.1 F",
            "weight_kg": 66,
        },
        "history": [
            "Primary hypothyroidism on Levothyroxine 50mcg OD",
            "No known coronary artery disease",
        ],
        "allergies": ["No known drug allergies (NKDA)"],
        "active_meds": ["Levothyroxine 50mcg OD"],
        "recent_labs": {
            "tsh": "9.4 mIU/L (HIGH, ref 0.4-4.2)",
            "hb": "11.6 g/dL (Mild borderline low)",
        },
        "sample_dictation": (
            "Amina Khatoon 47F complains of palpitations and tiredness for 2 weeks. HR 108 regular, "
            "TSH 9.4 elevated suggesting under-replaced hypothyroidism. Order 12-lead ECG, 24h Holter "
            "if ectopics persist, and consider Levothyroxine dose titration after review."
        ),
    },
    "MR-111-04834": {
        "patient_mr_no": "MR-111-04834",
        "token": "CRD-016",
        "name": "Kamran Siddiqui",
        "age": 62,
        "gender": "Male",
        "status": "Waiting",
        "wait_minutes": 27,
        "chief_complaint": "Post-PCI follow-up (LAD stent 8 months ago) with bilateral ankle swelling",
        "vitals": {
            "bp": "138/86 mmHg",
            "hr": "74 bpm",
            "spo2": "96% RA",
            "temp": "98.2 F",
            "weight_kg": 79,
        },
        "history": [
            "Ischemic Heart Disease — DES to proximal LAD (8 months ago)",
            "Preserved/borderline LVEF 45% on discharge Echo",
        ],
        "allergies": ["Sulfa drugs (mild rash)"],
        "active_meds": [
            "Aspirin 75mg OD",
            "Clopidogrel 75mg OD",
            "Rosuvastatin 20mg HS",
            "Bisoprolol 2.5mg OD",
        ],
        "recent_labs": {
            "ldl": "72 mg/dL (At goal)",
            "creatinine": "1.1 mg/dL (NORMAL)",
        },
        "sample_dictation": (
            "Kamran Siddiqui 62M post-LAD stent follow-up, complains of bilateral pedal edema x10 days. "
            "BP 138/86, chest clear. Check repeat Echocardiogram for LVEF/RVSP, continue DAPT up to 12 months, "
            "and assess low-dose Furosemide only if volume overload confirmed."
        ),
    },
}

RADIOLOGY_STUDIES = {
    "RAD-111-901": {
        "order_id": "RAD-111-901",
        "patient_mr_no": "MR-111-04821",
        "patient_name": "Muhammad Tariq (58M)",
        "modality": "X-ray",
        "study_name": "Chest X-Ray (PA View)",
        "priority": "Urgent",
        "clinical_indication": "Exertional chest tightness, elevated Troponin I (0.18), HTN",
        "image_summary": (
            "PA chest radiograph demonstrates cardiothoracic ratio 0.56 with mild left ventricular contour prominence, "
            "mild bilateral perihilar and basal interstitial prominence suggestive of early pulmonary venous congestion, "
            "blunted costophrenic angles absent, no pneumothorax or focal lobar consolidation."
        ),
        "criticality": "URGENT",
        "findings": [
            "Cardiomegaly: Cardiothoracic ratio ~0.56 with mild LV configuration prominence.",
            "Lungs & Hilum: Mild bilateral perihilar vascular prominence and basal interstitial markings; no focal lobar consolidation.",
            "Pleura & Mediastinum: Costophrenic angles clear; no pleural effusion or pneumothorax; aortic knuckle mildly unfolded.",
        ],
        "impression": (
            "Mild cardiomegaly with early pulmonary venous congestion / interstitial prominence. "
            "Correlate immediately with Troponin I trend, serial ECGs, and Cardiology clinical exam."
        ),
        "recommended_followup": "Repeat CXR if dyspnea worsens; urgent Transthoracic Echocardiogram recommended.",
    },
    "RAD-111-904": {
        "order_id": "RAD-111-904",
        "patient_mr_no": "MR-111-04792",
        "patient_name": "Salma Bibi (64F)",
        "modality": "CT",
        "study_name": "CT Brain (Plain / Non-Contrast)",
        "priority": "STAT",
        "clinical_indication": "Sudden left-sided weakness and slurred speech onset 2.5 hours ago",
        "image_summary": (
            "Non-contrast CT head reveals subtle loss of gray-white differentiation in the right insular cortex "
            "and right lentiform nucleus (early MCA ischemic signs), hyperdense right M1 MCA sign present, "
            "no acute intracranial hemorrhage, no midline shift."
        ),
        "criticality": "CRITICAL",
        "findings": [
            "Parenchyma: Early loss of right insular ribbon and subtle right MCA territory hypodensity.",
            "Vessels: Hyperdense right M1 middle cerebral artery segment.",
            "Hemorrhage / Mass Effect: No acute parenchymal hematoma, subarachnoid blood, or midline shift.",
        ],
        "impression": (
            "CRITICAL ALERT: Early acute right MCA territory ischemic infarct with hyperdense M1 sign; "
            "no intracranial hemorrhage detected. Immediate Stroke / Neurology / Thrombolysis window evaluation advised."
        ),
        "recommended_followup": "Stat notification to ordering ER/Cardiology physician + CTA head/neck per stroke protocol.",
    },
}

LAB_ORDERS = {
    "LAB-111-512": {
        "order_id": "LAB-111-512",
        "patient_mr_no": "MR-111-04821",
        "patient_name": "Muhammad Tariq (58M)",
        "panel_name": "Cardiac & Renal Metabolic Panel (Scanned External Slip + HMS)",
        "status": "Awaiting verification",
        "raw_ocr_text": (
            "AL-SHIFA DIAGNOSTIC LAB - BATAGRAM\n"
            "Patient: Muhammad Tariq | Age/Sex: 58/M\n"
            "Troponin-I (Quantitative): 0.18 ng/mL   [Ref: < 0.04]\n"
            "HbA1c (HPLC):              8.9 %        [Ref: 4.0 - 5.6]\n"
            "Serum Creatinine:          1.9 mg/dL    [Ref: 0.7 - 1.3]\n"
            "Calculated eGFR:           38 mL/min    [Ref: >= 60]\n"
            "LDL Cholesterol:           148 mg/dL    [Ref: < 100]\n"
            "Hemoglobin (Hb):           12.8 g/dL    [Ref: 13.0 - 17.0]"
        ),
        "extracted_tests": [
            {"name": "Troponin I (Quantitative)", "value": "0.18", "unit": "ng/mL", "ref_range": "< 0.04", "flag": "CRITICAL HIGH"},
            {"name": "HbA1c", "value": "8.9", "unit": "%", "ref_range": "4.0 - 5.6", "flag": "HIGH"},
            {"name": "Serum Creatinine", "value": "1.9", "unit": "mg/dL", "ref_range": "0.7 - 1.3", "flag": "HIGH"},
            {"name": "eGFR (CKD-EPI)", "value": "38", "unit": "mL/min/1.73m2", "ref_range": ">= 60", "flag": "LOW"},
            {"name": "LDL Cholesterol", "value": "148", "unit": "mg/dL", "ref_range": "< 100", "flag": "HIGH"},
            {"name": "Hemoglobin", "value": "12.8", "unit": "g/dL", "ref_range": "13.0 - 17.0", "flag": "BORDERLINE LOW"},
        ],
        "critical_alerts": [
            "CRITICAL: Troponin I 0.18 ng/mL (>4x upper limit) — escalate immediately to Cardiology (Dr.Zohaib).",
            "RENAL SAFETY: eGFR 38 mL/min (Stage 3b CKD) — triggers Metformin dose review and NSAID avoidance.",
        ],
        "clinical_summary": (
            "Elevated Troponin I with concomitant Stage 3b renal impairment (eGFR 38) and poorly controlled diabetes "
            "(HbA1c 8.9%). Immediate Cardiology review and Pharmacy renal-dose check recommended before OPD discharge."
        ),
    },
    "LAB-111-519": {
        "order_id": "LAB-111-519",
        "patient_mr_no": "MR-111-04810",
        "patient_name": "Zainab Bibi (34F)",
        "panel_name": "Complete Blood Count & Iron Studies",
        "status": "Awaiting verification",
        "raw_ocr_text": (
            "TALHA HOSPITAL LAB WORKSHEET\n"
            "Patient: Zainab Bibi | Age/Sex: 34/F\n"
            "Hemoglobin:     8.2 g/dL   [Ref: 12.0 - 15.5]\n"
            "MCV:            68 fL      [Ref: 80 - 100]\n"
            "Serum Ferritin: 6 ng/mL    [Ref: 15 - 150]\n"
            "WBC Count:      7.4 x10^9  [Ref: 4.0 - 11.0]\n"
            "Platelets:      312 x10^9  [Ref: 150 - 450]"
        ),
        "extracted_tests": [
            {"name": "Hemoglobin", "value": "8.2", "unit": "g/dL", "ref_range": "12.0 - 15.5", "flag": "LOW"},
            {"name": "MCV", "value": "68", "unit": "fL", "ref_range": "80 - 100", "flag": "LOW"},
            {"name": "Serum Ferritin", "value": "6", "unit": "ng/mL", "ref_range": "15 - 150", "flag": "LOW"},
            {"name": "WBC Count", "value": "7.4", "unit": "x10^9/L", "ref_range": "4.0 - 11.0", "flag": "NORMAL"},
            {"name": "Platelets", "value": "312", "unit": "x10^9/L", "ref_range": "150 - 450", "flag": "NORMAL"},
        ],
        "critical_alerts": [
            "Microcytic hypochromic anemia pattern (Hb 8.2 g/dL, MCV 68 fL, Ferritin 6 ng/mL).",
        ],
        "clinical_summary": (
            "Consistent with moderate iron-deficiency anemia. Recommend clinician review for oral/IV iron replacement "
            "and gynecologic/GI source evaluation."
        ),
    },
}

PHARMACY_PRESCRIPTIONS = {
    "RX-111-772": {
        "rx_id": "RX-111-772",
        "queue_type": "OPD",
        "patient_mr_no": "MR-111-04821",
        "patient_name": "Muhammad Tariq (58M)",
        "prescribing_doctor": "Dr.Zohaib (Cardiology)",
        "patient_allergies": ["Penicillin (severe anaphylaxis documented in 2022 intake note)"],
        "active_meds": ["Warfarin 5mg OD", "Lisinopril 10mg OD"],
        "egfr_ml_min": 38,
        "prescribed_drugs": [
            "Augmentin 625mg TDS x5 days",
            "Diclofenac Sodium 50mg BD PRN chest/body pain",
            "Metformin 1000mg BD",
            "Atorvastatin 20mg HS",
        ],
    },
    "RX-111-779": {
        "rx_id": "RX-111-779",
        "queue_type": "OPD",
        "patient_mr_no": "MR-111-04840",
        "patient_name": "Bilal Ahmed (41M)",
        "prescribing_doctor": "Dr.Zohaib (Cardiology)",
        "patient_allergies": ["NKDA"],
        "active_meds": [],
        "egfr_ml_min": 88,
        "prescribed_drugs": [
            "Amlodipine 5mg OD",
            "Atorvastatin 10mg HS",
        ],
    },
}

REGISTRATION_PRESETS = {
    "cardiac_allergy_ur_en": {
        "id": "cardiac_allergy_ur_en",
        "label": "Cardiology Intake (Urdu/Roman Urdu + Allergy)",
        "spoken_text": (
            "Patient Muhammad Tariq umar 58 saal, teen din se chalne par seene mein dard aur saans phool raha hai. "
            "High blood pressure aur sugar pehle se hai. Patient ko Penicillin injection se shadeed allergy aur behoshi hui thi. "
            "Cardiology OPD token urgent chahiye."
        ),
    },
    "pediatric_fever_ur_en": {
        "id": "pediatric_fever_ur_en",
        "label": "Pediatric Fever Intake (Urdu/English)",
        "spoken_text": (
            "Bacha Hamza umar 6 saal, kal raat se 102 tez bukhar aur khansi hai, khaana peena kam kar diya hai. "
            "Koi dawai se allergy maloom nahi. Paeds OPD routine consultation book kar dein."
        ),
    },
}

CLAIMS_CASES = {
    "CLM-111-881": {
        "claim_id": "CLM-111-881",
        "patient_mr_no": "MR-111-04821",
        "patient_name": "Muhammad Tariq (58M)",
        "panel_type": "Sehat Card Plus (KP SSP)",
        "panel_cap_pkr": 120000,
        "payment_mode": "Panel + Cashier Co-Pay (Easypaisa / Cash)",
        "clinical_summary": (
            "58M admitted via Cardiology OPD/ER for exertional retrosternal chest pain x3 days; "
            "Troponin I elevated at 0.18 ng/mL (NSTEMI rule-in), HTN, T2DM (HbA1c 8.9%), Stage 3b CKD (eGFR 38). "
            "Managed in CCU telemetry for 48 hours with serial ECGs, Echo, and anticoagulation."
        ),
        "line_items": [
            {"item": "CCU Telemetry Bed & Nursing (2 days)", "qty": 2, "unit_pkr": 18000},
            {"item": "Cardiology Consultant Rounds & ACS Protocol", "qty": 2, "unit_pkr": 4500},
            {"item": "Serial Troponin I + Cardiac/Renal Lab Panel", "qty": 1, "unit_pkr": 9800},
            {"item": "Transthoracic Echocardiogram + Portable CXR", "qty": 1, "unit_pkr": 7500},
            {"item": "Consumables, IV Cannulation & Cardiac Meds (excl. Penicillin)", "qty": 1, "unit_pkr": 14200},
        ],
        "attached_docs": ["Verified CNIC Copy", "Troponin I Lab Report", "Signed Discharge Summary"],
        "status": "Pre-Audit Draft",
    },
    "CLM-111-889": {
        "claim_id": "CLM-111-889",
        "patient_mr_no": "MR-111-04810",
        "patient_name": "Zainab Bibi (34F)",
        "panel_type": "Zakat / Baitul Maal Welfare",
        "panel_cap_pkr": 85000,
        "payment_mode": "Zakat Fund + Cashier Reconciliation (JazzCash)",
        "clinical_summary": (
            "34F emergency Obstetric / Gynae admission with severe microcytic anemia (Hb 8.2 g/dL, Ferritin 6) "
            "undergoing urgent C-Section in OT-3 with 2 PRBC cross-match and post-op HDU monitoring."
        ),
        "line_items": [
            {"item": "Emergency LSCS Surgery & OT-3 Theatre Charge", "qty": 1, "unit_pkr": 42000},
            {"item": "Spinal Anesthesia & Surgeon Fee", "qty": 1, "unit_pkr": 18500},
            {"item": "2 Units Cross-Matched PRBC + CBC/Ferritin Panel", "qty": 1, "unit_pkr": 12400},
            {"item": "Post-Op Gynae Ward + IV Iron Sucrose (3 days)", "qty": 3, "unit_pkr": 6500},
        ],
        "attached_docs": ["Verified CNIC Copy", "CBC & Ferritin Lab Report"],
        "status": "Missing MS Countersign",
    },
    "CLM-111-894": {
        "claim_id": "CLM-111-894",
        "patient_mr_no": "MR-111-04792",
        "patient_name": "Salma Bibi (64F)",
        "panel_type": "Govt Entitlement / Sehat Card Stroke",
        "panel_cap_pkr": 150000,
        "payment_mode": "Govt Panel Direct Settlement",
        "clinical_summary": (
            "64F presented to ER within 2.5h of acute left hemiparesis (NIHSS ~11); plain CT Brain confirmed "
            "early right MCA territory infarct with hyperdense M1 sign. Admitted to ICU neuro-monitoring."
        ),
        "line_items": [
            {"item": "ICU Critical Care Bed & Neuro Monitoring (3 days)", "qty": 3, "unit_pkr": 26000},
            {"item": "STAT Plain CT Brain + Radiologist Review", "qty": 1, "unit_pkr": 11500},
            {"item": "Neurology / Medicine ICU Consultations", "qty": 3, "unit_pkr": 4500},
            {"item": "ICU IV Infusion, Coagulation & Stroke Consumables", "qty": 1, "unit_pkr": 28500},
        ],
        "attached_docs": [
            "Verified CNIC Copy",
            "Pre-Auth Ref SSP-111-7741",
            "CT Brain Film & Radiology Report",
            "Signed Discharge Summary",
        ],
        "status": "Ready for Verification",
    },
}

BEDS_OT_DATA = {
    "total_beds": 132,
    "wards": [
        {"name": "CCU (Cardiac)", "occupied": 11, "total": 12, "acuity": "Critical Telemetry", "available_beds": 1, "stepdown_ready": 2},
        {"name": "ICU (General)", "occupied": 10, "total": 10, "acuity": "Ventilator / Critical", "available_beds": 0, "stepdown_ready": 1},
        {"name": "HDU (Step-Down)", "occupied": 9, "total": 12, "acuity": "High Dependency", "available_beds": 3, "stepdown_ready": 2},
        {"name": "NICU", "occupied": 8, "total": 10, "acuity": "Neonatal Critical", "available_beds": 2, "stepdown_ready": 1},
        {"name": "Surgical Wards (M/F)", "occupied": 26, "total": 30, "acuity": "Post-Op IPD", "available_beds": 4, "stepdown_ready": 5},
        {"name": "Medical Wards (M/F)", "occupied": 27, "total": 30, "acuity": "General IPD", "available_beds": 3, "stepdown_ready": 4},
        {"name": "Gynae & Labour Room", "occupied": 14, "total": 16, "acuity": "Maternity / Post-Op", "available_beds": 2, "stepdown_ready": 2},
        {"name": "Paeds & Private Rooms", "occupied": 11, "total": 12, "acuity": "Paeds / Private", "available_beds": 1, "stepdown_ready": 2},
    ],
    "ot_rooms": [
        {"room": "OT-1 (General / Trauma)", "status": "In Surgery", "current_case": "Lap Cholecystectomy (Est. 20m left)", "surgeon": "Dr. Usman"},
        {"room": "OT-2 (Emergency)", "status": "Turnover (15m)", "current_case": "Clearing post-debridement; Next: Elective Hernia at 15:00", "surgeon": "Dr. Tariq"},
        {"room": "OT-3 (Gynae / Obs)", "status": "Active LSCS", "current_case": "Emergency C-Section (Zainab Bibi MR-111-04810)", "surgeon": "Dr. Ayesha"},
        {"room": "OT-4 (Ortho)", "status": "Available", "current_case": "Ready after sterile check", "surgeon": "Dr. Bilal"},
        {"room": "OT-5 (ENT / Eye)", "status": "Booked 16:00", "current_case": "Elective Phaco Cataract", "surgeon": "Dr. Sana"},
        {"room": "OT-6 (Minor / Day Care)", "status": "Available", "current_case": "Ready for minor procedures", "surgeon": "On-Call MO"},
    ],
    "cases": [
        {
            "id": "OPS-BED-01",
            "patient_mr_no": "MR-111-04821",
            "label": "CCU Admission: Muhammad Tariq (NSTEMI, Trop 0.18)",
            "scenario_type": "IPD Critical Bed Placement",
            "request_text": (
                "Admit MR-111-04821 Muhammad Tariq (58M, Troponin I 0.18, BP 156/94, Stage 3b CKD) from Cardiology OPD. "
                "CCU is 11/12 (only 1 bed left, 2 stable post-48h angina patients ready for HDU step-down). "
                "Recommend safe bed assignment and step-down buffer plan."
            ),
        },
        {
            "id": "OPS-OT-02",
            "patient_mr_no": "MR-111-04902",
            "label": "OT Conflict: Emergency Acute Appendicitis vs Elective Hernia",
            "scenario_type": "6-Room OT Scheduling Conflict",
            "request_text": (
                "ER reports 24M acute perforated appendicitis (Category 1 Emergency, WBC 18.2) needing immediate OT. "
                "OT-2 is finishing turnover in 15m before Elective Hernia (15:00); OT-4 is sterile available. "
                "Reschedule 6-room OT board and verify WHO Surgical Safety Checklist."
            ),
        },
        {
            "id": "OPS-ICU-03",
            "patient_mr_no": "MR-111-04792",
            "label": "ICU Full (10/10): Acute MCA Stroke Salma Bibi Admission",
            "scenario_type": "ICU Zero-Vacancy Step-Down Triage",
            "request_text": (
                "ICU is at 10/10 capacity (100%). Patient Salma Bibi (64F, acute right MCA stroke, NIHSS 11) needs "
                "ICU bed within 20 minutes. One post-op stable COPD patient on Bed ICU-07 is off ventilator x18h "
                "and cleared for HDU (3 beds free). Generate step-down transfer + ICU bed unlock plan."
            ),
        },
    ],
}

SUPPLY_DATA = {
    "formulary_total": 172,
    "low_stock_items": [
        {
            "sku": "MED-014",
            "name": "Enoxaparin 40mg Pre-filled Syringe",
            "current_stock": 12,
            "reorder_level": 60,
            "suggested_order_qty": 100,
            "unit_pkr": 920,
            "vendor": "Getz Pharma Distributor KP",
            "clinical_class": "Cardiac Anticoagulant (ACS/DVT)",
        },
        {
            "sku": "MED-042",
            "name": "Clopidogrel 75mg + Aspirin 75mg Tabs",
            "current_stock": 140,
            "reorder_level": 500,
            "suggested_order_qty": 1000,
            "unit_pkr": 38,
            "vendor": "Hilton Pharma Direct",
            "clinical_class": "Dual Antiplatelet (Cardiology OPD/CCU)",
        },
        {
            "sku": "MED-089",
            "name": "Azithromycin 500mg IV / Oral (Penicillin-Safe Alt)",
            "current_stock": 18,
            "reorder_level": 80,
            "suggested_order_qty": 120,
            "unit_pkr": 210,
            "vendor": "Sami Pharmaceuticals",
            "clinical_class": "Macrolide Antibiotic (Beta-Lactam Allergy Safe)",
        },
        {
            "sku": "CON-118",
            "name": "Troponin-I Quantitative STAT Cartridges",
            "current_stock": 9,
            "reorder_level": 40,
            "suggested_order_qty": 80,
            "unit_pkr": 1150,
            "vendor": "Abbott Diagnostics KP",
            "clinical_class": "ER/Lab Cardiac Biomarker Reagent",
        },
    ],
    "blood_bank_alerts": [
        "CRITICAL LOW: O-Negative PRBC down to 2 compatible units (min buffer = 5 units).",
        "EXPIRY WARNING (<48h): 3 units B-Positive Platelets expiring within 48 hours — prioritize FIFO issue.",
        "TTI QUARANTINE LOCK: 1 Whole Blood donor unit held pending confirmatory HCV ELISA (locked from issue).",
    ],
    "biomed_alerts": [
        "OVERDUE PM (+6 days): ICU Ventilator #3 (Drager Evita) oxygen cell calibration overdue — avoid primary critical patient assignment until BioMed sign-off.",
        "BATTERY ALERT: ER Crash-Cart Defibrillator #2 battery capacity 62% — schedule replacement within 24h.",
    ],
    "cases": [
        {
            "id": "SUP-PO-01",
            "patient_mr_no": "OPS-SUPPLY-111",
            "label": "Low-Stock Cardiac/Lab Formulary + Draft PO",
            "request_text": (
                "Audit 172-item formulary low-stock alerts (Enoxaparin 40mg, Clopidogrel+Aspirin, Azithromycin 500mg, "
                "Troponin-I cartridges). Calculate deterministic Draft PO total, flag Penicillin-safe antibiotic impact, "
                "and suggest therapeutic substitutions if vendor lead time > 48h."
            ),
        },
        {
            "id": "SUP-BLD-02",
            "patient_mr_no": "OPS-BLOOD-111",
            "label": "Blood Bank O- Shortage & 48h Platelet Expiry",
            "request_text": (
                "Blood Bank 8x5 matrix reports O-Negative PRBC at 2 units while OT-3 maternity LSCS is active, "
                "plus 3 units B+ Platelets expiring in 48h and 1 TTI quarantine hold. Generate blood triage & donor mobilization plan."
            ),
        },
        {
            "id": "SUP-BIO-03",
            "patient_mr_no": "OPS-BIOMED-111",
            "label": "BioMed Overdue ICU Ventilator #3 Maintenance Risk",
            "request_text": (
                "ICU Ventilator #3 is 6 days overdue for preventive maintenance and ER Defibrillator #2 battery is at 62%. "
                "Assess patient safety risk vs current 10/10 ICU load and schedule Biomedical backup clearance."
            ),
        },
    ],
}

HR_ROSTER_DATA = {
    "staff_roles_count": 13,
    "staff_records": [
        {"staff_id": "STF-101", "name": "Dr. Zohaib", "role": "Consultant Cardiologist", "dept": "Cardiology / CCU", "license": "PMDC-44109-KP", "license_status": "VALID (Exp 2028-06)", "shift_request": "Day / On-Call CCU"},
        {"staff_id": "STF-108", "name": "Dr. Ayesha Khan", "role": "Consultant Gynae", "dept": "Gynae / OT-3", "license": "PMDC-51208-KP", "license_status": "EXPIRING_SOON (12 days)", "shift_request": "Morning + OT-3 Call"},
        {"staff_id": "STF-204", "name": "Charge Nurse Shazia", "role": "ICU / CCU Nurse", "dept": "ICU", "license": "PNC-19882-A", "license_status": "EXPIRED (14 days ago)", "shift_request": "Requested ICU Night Shift"},
        {"staff_id": "STF-211", "name": "Staff Nurse Sanaullah", "role": "ICU / HDU Nurse", "dept": "HDU", "license": "PNC-24091-K", "license_status": "VALID (Exp 2027-11)", "shift_request": "Available Night Cover"},
        {"staff_id": "STF-305", "name": "Nadeem Akram", "role": "OT Coordinator", "dept": "Operation Theatre", "license": "SMF-OT-882", "license_status": "VALID (Exp 2027-04)", "shift_request": "OT-1 / OT-2 Morning"},
        {"staff_id": "STF-402", "name": "Tariq Mahmood", "role": "Cashier / Billing Clerk", "dept": "Billing Desk", "license": "N/A (Finance RBAC)", "shift_request": "Cash/Easypaisa Shift B"},
    ],
    "payroll_anomalies": [
        {"staff": "Charge Nurse Shazia", "role": "ICU Nurse", "issue": "32h Unapproved Double-Overtime Entry (no supervisor biometric sign-off)", "variance_pkr": 18500},
        {"staff": "Ward Boy Kamran", "role": "Support / Ward", "issue": "Duplicate Salary Advance deduction missing from Nov batch", "variance_pkr": 12000},
        {"staff": "Lab Tech Bilal", "role": "Lab Tech", "issue": "STAT Night Call Allowance verified against LIS logs", "variance_pkr": 0},
    ],
    "cases": [
        {
            "id": "HR-ROS-01",
            "patient_mr_no": "OPS-HR-111",
            "label": "ICU/CCU Night Roster + Expired PNC Block",
            "request_text": (
                "Generate next week's ICU/CCU night duty roster across nursing & on-call doctors. "
                "Verify PMDC/PNC license validity before assigning critical beds (Charge Nurse Shazia has PNC expired 14 days ago; "
                "Staff Nurse Sanaullah is PNC-valid for Night cover)."
            ),
        },
        {
            "id": "HR-PAY-02",
            "patient_mr_no": "OPS-PAY-111",
            "label": "Payroll Pre-Audit (Overtime & Advance Variance)",
            "request_text": (
                "Run pre-approval payroll audit on November batch before Finance switches from 'prepare' to 'approve -> pay'. "
                "Flag unverified overtime (PKR 18,500) and unlinked salary advance (PKR 12,000) for MS/HR hold."
            ),
        },
        {
            "id": "HR-LIC-03",
            "patient_mr_no": "OPS-LIC-111",
            "label": "Hospital-Wide PMDC / PNC License Compliance Sweep",
            "request_text": (
                "Audit all clinical staff licenses across 13 HMS roles, enforce hard blocks on expired PNC/PMDC credentials, "
                "and draft renewal warning notices for licenses expiring within 30 days (Dr. Ayesha PMDC in 12 days)."
            ),
        },
    ],
}

COO_BI_DATA = {
    "kpis": {
        "opd_revenue_pkr": 284500,
        "revenue_breakdown": "Cash Rs 148,000 | Easypaisa/JazzCash Rs 86,500 | Card/Bank Rs 50,000",
        "ipd_occupancy": "116 / 132 beds (87.9%)",
        "avg_opd_wait_min": 24,
        "pending_claims_pkr": 1420000,
        "phc_readiness_pct": 91,
        "active_mlc_cases": 4,
        "break_the_glass_events_24h": 1,
    },
    "department_wait_stats": [
        {"dept": "Cardiology OPD", "tokens": 48, "avg_wait_min": 38, "revenue_pkr": 74000, "note": "Dr.Zohaib high load + ECG wait"},
        {"dept": "General Medicine OPD", "tokens": 92, "avg_wait_min": 29, "revenue_pkr": 68500, "note": "Viral fever seasonal surge"},
        {"dept": "Gynae & Obstetrics", "tokens": 41, "avg_wait_min": 22, "revenue_pkr": 58000, "note": "2 emergency LSCS shifted consultant"},
        {"dept": "Dental & ENT", "tokens": 34, "avg_wait_min": 14, "revenue_pkr": 42000, "note": "Normal flow"},
    ],
    "report_datasets": [
        "1. OPD Visits & Token Wait-Times",
        "2. IPD Admissions, 132-Bed Turnover & Discharges",
        "3. ER Triage & MLC Medico-Legal Register",
        "4. Laboratory TAT & Critical Alerts",
        "5. Radiology Study Volume & Critical Reads",
        "6. Pharmacy Dispensing & 172-Item Stock",
        "7. Billing Ledger (Cash/Card/Easypaisa/JazzCash)",
        "8. Sehat Card Plus, Corporate & Zakat Claims",
        "9. HR Attendance, Payroll & Break-the-Glass Audit",
    ],
    "cases": [
        {
            "id": "COO-Q-01",
            "patient_mr_no": "OPS-COO-111",
            "label": "Roman Urdu: Aaj OPD collection aur wait-time bottleneck?",
            "query_text": (
                "Aaj TALHA HOSPITAL mein kitni OPD collection hui (Cash vs Easypaisa/JazzCash) "
                "aur kis department mein sab se zyada patient wait time bottleneck raha?"
            ),
        },
        {
            "id": "COO-Q-02",
            "patient_mr_no": "OPS-COO-111",
            "label": "PHC Quality, MLC Register & Break-the-Glass Audit",
            "query_text": (
                "Audit our current KP Healthcare Commission (PHC) readiness (91%), 4 active MLC medico-legal cases, "
                "and 12-hour Break-the-Glass emergency chart accesses. List top corrective actions before inspection."
            ),
        },
        {
            "id": "COO-Q-03",
            "patient_mr_no": "OPS-COO-111",
            "label": "Revenue Leakage & PKR 1.42M Pending Claims Recovery",
            "query_text": (
                "Analyze why PKR 1,420,000 in Sehat Card Plus / Zakat / Govt claims are pending, identify top missing-document "
                "leakages, and prioritize 48-hour recovery actions for Finance & Billing."
            ),
        },
        {
            "id": "COO-Q-04",
            "patient_mr_no": "OPS-COO-111",
            "label": "Morning Medical Superintendent (MS) Executive Huddle Brief",
            "query_text": (
                "Generate today's 60-second MS & CEO Huddle Summary combining ICU/CCU bed tightness, O-negative blood alert, "
                "overtime payroll variance, and Cardiology OPD wait-time action."
            ),
        },
    ],
}


def get_modules_metadata(inference_mode: str, model_name: str) -> list[dict]:
    """Return UI configuration for all Clinical & Non-Clinical Sehatyar HMS integration modules."""
    return [
        {
            "id": "opd",
            "group": "clinical",
            "title": "OPD Consultation",
            "route": "/opd",
            "role": "Doctor / Consultant (Dr.Zohaib · Cardiology)",
            "screenshot": "/static/hms_screenshots/hms_opd_doctor.png",
            "hotspot": {"top": "34%", "left": "66%", "label": "MedGemma OPD Brief & Voice SOAP Drawer"},
            "summary": "Pre-consult 3-bullet longitudinal chart brief + bilingual Roman Urdu/English dictation to structured SOAP note.",
            "cases": list(OPD_CASES.values()),
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "radiology",
            "group": "clinical",
            "title": "Radiology Worklist",
            "route": "/radiology",
            "role": "Radiographer / Radiologist / Doctor",
            "screenshot": "/static/hms_screenshots/hms_radiology.png",
            "hotspot": {"top": "42%", "left": "58%", "label": "AI Draft Findings & Criticality Escalation"},
            "summary": "Multimodal Chest X-Ray & CT Brain preliminary findings, structured impression, and stat critical alert detection.",
            "cases": list(RADIOLOGY_STUDIES.values()),
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "lab",
            "group": "clinical",
            "title": "Laboratory Worklist",
            "route": "/lab",
            "role": "Lab Tech / Pathologist / Doctor",
            "screenshot": "/static/hms_screenshots/hms_lab.png",
            "hotspot": {"top": "45%", "left": "61%", "label": "Scanned Lab Slip OCR & Abnormal Flagging"},
            "summary": "Extract external/scanned lab slips into normalized HMS rows with automatic Troponin & renal eGFR flagging.",
            "cases": list(LAB_ORDERS.values()),
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "pharmacy",
            "group": "clinical",
            "title": "Pharmacy Dispensing",
            "route": "/pharmacy",
            "role": "Pharmacist / Doctor",
            "screenshot": "/static/hms_screenshots/hms_pharmacy.png",
            "hotspot": {"top": "47%", "left": "63%", "label": "Allergy, DDI & Renal Dose Second-Check"},
            "summary": "Pre-dispense safety check parsing free-text allergy notes, Warfarin/NSAID interactions, and Metformin eGFR thresholds.",
            "cases": list(PHARMACY_PRESCRIPTIONS.values()),
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "registration",
            "group": "clinical",
            "title": "Patient Registration",
            "route": "/patients/new",
            "role": "Front Desk / Intake Nurse",
            "screenshot": "/static/hms_screenshots/hms_patients_new.png",
            "hotspot": {"top": "27%", "left": "56%", "label": "Upgraded Urdu/English MedASR Intake Structuring"},
            "summary": "Transforms spoken Urdu/Roman Urdu/English complaints into dual-language registration notes, allergy chips, and OPD routing.",
            "cases": list(REGISTRATION_PRESETS.values()),
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "specialty",
            "group": "clinical",
            "title": "Derm & Eye Clinic",
            "route": "/specialty-vision",
            "role": "Dermatologist / Ophthalmologist / Medical Officer",
            "screenshot": "/static/hms_screenshots/hms_opd_doctor.png",
            "hotspot": {"top": "38%", "left": "64%", "label": "MedGemma 2 Skin Lesion & Retinal Fundus Screening"},
            "summary": "MedGemma visual clinical decision support for skin lesions and EyePACS diabetic retinopathy grading.",
            "cases": [
                {
                    "id": "SPEC-DERM-01",
                    "patient_mr_no": "MR-111-04821",
                    "label": "Dermatology Skin Lesion Evaluation",
                    "specialty": "dermatology",
                    "clinical_indication": "Pruritic erythematous plaque on forearm x3 weeks",
                },
                {
                    "id": "SPEC-EYE-01",
                    "patient_mr_no": "MR-111-04821",
                    "label": "Ophthalmology Retinal Fundus DR Screening",
                    "specialty": "ophthalmology",
                    "clinical_indication": "Type 2 Diabetes (HbA1c 8.9%) annual retinal screening",
                },
            ],
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "dental",
            "group": "clinical",
            "title": "Dental Clinic",
            "route": "/dental",
            "role": "Dentist / Oral Surgeon / Medical Officer",
            "screenshot": "/static/hms_screenshots/hms_opd_doctor.png",
            "hotspot": {"top": "38%", "left": "64%", "label": "MedGemma 2 OPG & Intraoral Screening"},
            "summary": "Runs dental X-rays (OPG / Periapical) and intraoral photos directly on google/medgemma-2-E4B-it (no extra model download on Colab T4).",
            "cases": [
                {
                    "id": "DENT-OPG-01",
                    "patient_mr_no": "MR-111-04821",
                    "label": "OPG: Mandibular Molar Pain + Penicillin Allergy",
                    "image_type": "opg",
                    "clinical_indication": "Throbbing pain lower right molar x4 days, pain on biting, mild cheek swelling",
                },
                {
                    "id": "DENT-ORAL-01",
                    "patient_mr_no": "MR-111-04834",
                    "label": "Intraoral: Broken Crown / Periapical Swelling",
                    "image_type": "intraoral",
                    "clinical_indication": "Fractured premolar cusp with localized gingival erythema",
                },
            ],
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "claims",
            "group": "management",
            "title": "Panels, Sehat Card & Billing",
            "route": "/insurance · /billing",
            "role": "Billing Cashier / Panel Coordinator / Finance",
            "summary": "MedGemma 2 + RAG over KP Sehat Card Plus & Zakat tariffs: auto-codes ICD-10, catches missing pre-auth docs, and keeps PKR math 100% deterministic.",
            "cases": list(CLAIMS_CASES.values()),
            "snapshot": {"payment_rails": ["Cash", "Card", "Easypaisa / JazzCash", "Bank", "Sehat Card Plus", "Zakat"]},
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "beds_ot",
            "group": "management",
            "title": "IPD Beds & OT Scheduling",
            "route": "/ipd · /ot",
            "role": "Bed Manager / OT Coordinator / Nursing Supervisor",
            "summary": "Acuity-matched allocation across the 132-bed / 14-ward matrix + 6-room OT priority & WHO Surgical Safety pre-audit.",
            "cases": BEDS_OT_DATA["cases"],
            "snapshot": {
                "total_beds": BEDS_OT_DATA["total_beds"],
                "wards": BEDS_OT_DATA["wards"],
                "ot_rooms": BEDS_OT_DATA["ot_rooms"],
            },
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "supply",
            "group": "management",
            "title": "Supply, Blood Bank & BioMed",
            "route": "/purchasing · /bloodbank · /equipment",
            "role": "Purchasing Officer / Blood Bank Tech / BioMed Engineer",
            "summary": "Formulary stockout Draft POs (172 items), therapeutic substitutions, 8×5 Blood Bank expiry/TTI alerts, and overdue ventilator PM checks.",
            "cases": SUPPLY_DATA["cases"],
            "snapshot": {
                "formulary_total": SUPPLY_DATA["formulary_total"],
                "low_stock_items": SUPPLY_DATA["low_stock_items"],
                "blood_bank_alerts": SUPPLY_DATA["blood_bank_alerts"],
                "biomed_alerts": SUPPLY_DATA["biomed_alerts"],
            },
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "hr_roster",
            "group": "management",
            "title": "HR, Duty Roster & Payroll",
            "route": "/hr · /roster · /payroll",
            "role": "HR Manager / Payroll Officer / Medical Superintendent",
            "summary": "Enforces hard PMDC/PNC license blocks on ICU/OT duty rosters and pre-audits overtime/advance variances prior to payroll approval.",
            "cases": HR_ROSTER_DATA["cases"],
            "snapshot": {
                "staff_roles_count": HR_ROSTER_DATA["staff_roles_count"],
                "staff_records": HR_ROSTER_DATA["staff_records"],
                "payroll_anomalies": HR_ROSTER_DATA["payroll_anomalies"],
            },
            "inference_mode": inference_mode,
            "model": model_name,
        },
        {
            "id": "coo_bi",
            "group": "management",
            "title": "AI COO, BI & PHC Quality",
            "route": "/reports/builder · /quality",
            "role": "Hospital Admin / Medical Superintendent / CEO",
            "summary": "Bilingual Urdu/English executive copilot grounded via RAG across 9 Report Builder datasets, PHC standards, MLC register, and 12h Break-the-Glass audits.",
            "cases": COO_BI_DATA["cases"],
            "snapshot": {
                "kpis": COO_BI_DATA["kpis"],
                "department_wait_stats": COO_BI_DATA["department_wait_stats"],
                "report_datasets": COO_BI_DATA["report_datasets"],
            },
            "inference_mode": inference_mode,
            "model": model_name,
        },
    ]
