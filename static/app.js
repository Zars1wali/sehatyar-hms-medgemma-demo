const DOCTOR_PRESETS = {
  blank: {
    label: "+ New Blank Patient",
    token: "NEW",
    patient_name: "",
    age: "",
    gender: "Male",
    patient_mr_no: "MR-111-NEW",
    bp: "",
    hr: "",
    spo2: "",
    temp: "",
    weight_kg: "",
    chief_complaint: "",
    history: "",
    allergies: "",
    current_meds: "",
    physical_exam: "",
    lab_notes: "",
  },
  cardiac: {
    label: "CRD-014 · Muhammad Tariq",
    token: "CRD-014",
    patient_name: "Muhammad Tariq",
    age: "58",
    gender: "Male",
    patient_mr_no: "MR-111-04821",
    bp: "156/94 mmHg",
    hr: "96 bpm",
    spo2: "97% RA",
    temp: "98.4 F",
    weight_kg: "84",
    chief_complaint: "Exertional retrosternal chest tightness and mild dyspnea x3 days (chalne par seene mein jakran aur saans phoolna).",
    history: "Hypertension x8 years, Type 2 Diabetes Mellitus x6 years, paroxysmal atrial fibrillation; prior ECG 2w ago showed nonspecific anterior ST-T flattening.",
    allergies: "Penicillin (severe anaphylaxis in 2022)",
    current_meds: "Warfarin 5mg OD, Metformin 1000mg BD, Lisinopril 10mg OD, Diclofenac Sodium 50mg BD PRN",
    physical_exam: "Alert, mildly anxious. Mild bilateral basal inspiratory crackles; S1/S2 regular, no S3/murmur; trace ankle edema.",
    lab_notes: "Troponin I: 0.18 ng/mL (CRITICAL HIGH, Ref <0.04) | HbA1c: 8.9% | Creatinine: 1.9 mg/dL | eGFR: 38 mL/min",
  },
  amina: {
    label: "CRD-015 · Amina Khatoon",
    token: "CRD-015",
    patient_name: "Amina Khatoon",
    age: "47",
    gender: "Female",
    patient_mr_no: "MR-111-04829",
    bp: "128/80 mmHg",
    hr: "108 bpm",
    spo2: "98% RA",
    temp: "98.1 F",
    weight_kg: "66",
    chief_complaint: "Intermittent palpitations, fatigue, and mild exertional dyspnea x2 weeks.",
    history: "Primary hypothyroidism on Levothyroxine 50mcg OD; no known coronary artery disease.",
    allergies: "NKDA",
    current_meds: "Levothyroxine 50mcg OD",
    physical_exam: "Alert, sinus tachycardia HR 108 regular, no murmurs, chest clear bilaterally.",
    lab_notes: "TSH: 9.4 mIU/L (HIGH, Ref 0.4-4.2) | Hb: 11.6 g/dL",
  },
  kamran: {
    label: "CRD-016 · Kamran Siddiqui",
    token: "CRD-016",
    patient_name: "Kamran Siddiqui",
    age: "62",
    gender: "Male",
    patient_mr_no: "MR-111-04834",
    bp: "138/86 mmHg",
    hr: "74 bpm",
    spo2: "96% RA",
    temp: "98.2 F",
    weight_kg: "79",
    chief_complaint: "Post-PCI follow-up (LAD stent 8 months ago) with bilateral ankle swelling x10 days.",
    history: "Ischemic Heart Disease (DES to proximal LAD 8m ago), LVEF 45% on discharge Echo.",
    allergies: "Sulfa drugs (mild rash)",
    current_meds: "Aspirin 75mg OD, Clopidogrel 75mg OD, Rosuvastatin 20mg HS, Bisoprolol 2.5mg OD",
    physical_exam: "Chest clear bilaterally, mild bilateral pitting pedal edema, JVP not elevated.",
    lab_notes: "LDL: 72 mg/dL | Creatinine: 1.1 mg/dL (NORMAL)",
  },
  peds_fever: {
    label: "PED-021 · Hamza Ali",
    token: "PED-021",
    patient_name: "Hamza Ali",
    age: "6",
    gender: "Male",
    patient_mr_no: "MR-111-04855",
    bp: "96/62 mmHg",
    hr: "118 bpm",
    spo2: "96% RA",
    temp: "102.4 F",
    weight_kg: "20",
    chief_complaint: "High-grade fever (102 F) and productive cough since last night, reduced oral intake.",
    history: "No prior hospitalizations; vaccinations up to date.",
    allergies: "NKDA",
    current_meds: "None",
    physical_exam: "Febrile child, mild tachypnea, right lower zone scattered crepitations, tonsils erythematous without exudate.",
    lab_notes: "WBC: 14.8 x10^9/L, CRP: 42 mg/L",
  },
  stroke: {
    label: "STR-009 · Salma Bibi",
    token: "STR-009",
    patient_name: "Salma Bibi",
    age: "64",
    gender: "Female",
    patient_mr_no: "MR-111-04792",
    bp: "184/102 mmHg",
    hr: "88 bpm",
    spo2: "95% RA",
    temp: "98.2 F",
    weight_kg: "70",
    chief_complaint: "Sudden-onset left-sided arm/leg weakness and slurred speech starting 2.5 hours ago.",
    history: "Longstanding hypertension (poor compliance), dyslipidemia.",
    allergies: "Sulfa drugs (rash)",
    current_meds: "Amlodipine 5mg OD (irregular)",
    physical_exam: "Dysarthria, left facial droop, left upper/lower extremity power 2/5, NIHSS ~11.",
    lab_notes: "Random Blood Glucose: 142 mg/dL, INR: 1.0, Platelets: 245 x10^9/L",
  },
};

const state = {
  modules: [],
  hospital: null,
  visionReady: false,
  endpointUrl: "",
  activeTab: "opd",
  viewMode: "workspace", // Default: Doctor Clinical Workbench
  doctorChart: { ...DOCTOR_PRESETS.cardiac },
  followUpThread: [],
  followUpQuestion: "",
  followUpLoading: false,
  selectedCaseByTab: {
    opd: "MR-111-04821",
    radiology: "RAD-111-901",
    lab: "LAB-111-512",
    specialty: "SPEC-DERM-01",
    dental: "DENT-OPG-01",
    pharmacy: "RX-111-772",
    registration: "cardiac_allergy_ur_en",
    claims: "CLM-111-881",
    beds_ot: "OPS-BED-01",
    supply: "SUP-PO-01",
    hr_roster: "HR-ROS-01",
    coo_bi: "COO-Q-01",
  },
  opsClaims: {
    claimId: "CLM-111-881",
    patientMrNo: "MR-111-04821",
    patientName: "Muhammad Tariq (58M)",
    panelType: "Sehat Card Plus (KP SSP)",
    panelCapPkr: 120000,
    clinicalSummary: "",
    attachedDocsText: "",
    lineItems: [],
    file: null,
    isImage: false,
    previewUrl: null,
    name: "",
    sizeKb: 0,
    loading: false,
    error: "",
  },
  opsBedsOt: { requestText: "", scenarioType: "IPD Critical Bed Placement", patientMrNo: "MR-111-04821" },
  opsSupply: { requestText: "", patientMrNo: "OPS-SUPPLY-111" },
  opsHrRoster: { requestText: "", patientMrNo: "OPS-HR-111" },
  opsCooBi: { queryText: "", patientMrNo: "OPS-COO-111" },
  inputsByTab: {
    opdDictation: "",
    labOcr: "",
    pharmacyExtraDrug: "",
    registrationText: "",
  },
  uploadsByTab: {
    radiology: {
      file: null,
      previewUrl: null,
      isImage: false,
      name: "",
      sizeKb: 0,
      modality: "X-ray",
      indication: "",
      subMode: "single", // "single" | "compare"
      localizeAnatomy: true,
      loading: false,
      error: "",
    },
    lab: { file: null, previewUrl: null, isImage: false, name: "", sizeKb: 0, context: "", loading: false, error: "" },
    opd: { file: null, previewUrl: null, isImage: false, name: "", sizeKb: 0, docType: "Auto-Detect", context: "", loading: false, error: "" },
  },
  radiologyCompare: {
    priorFile: null,
    priorUrl: null,
    priorName: "",
    currentFile: null,
    currentUrl: null,
    currentName: "",
    indication: "Compare pulmonary congestion / infiltrate interval change",
    intervalNotes: "Prior scan 5 days ago vs today follow-up",
    loading: false,
    error: "",
  },
  radiologyVolume: {
    files: [],
    previews: [],
    modality: "CT Scan",
    anatomyRegion: "Abdomen / Liver",
    indication: "Evaluate contiguous slices for focal mass or acute pathology",
    loading: false,
    error: "",
  },
  specialtyVision: {
    specialty: "dermatology",
    clinicalNotes: "",
    file: null,
    previewUrl: null,
    name: "",
    sizeKb: 0,
    loading: false,
    error: "",
  },
  dentalClinic: {
    imageType: "opg",
    chiefComplaint: "Severe throbbing pain in lower right molar x4 days, worse on biting, mild cheek tenderness.",
    allergies: "Penicillin (severe rash/anaphylaxis risk)",
    clinicalNotes: "Deep occlusal caries suspected on LR6; check periapical bone, impaction, and safe antibiotic options.",
    file: null,
    previewUrl: null,
    isImage: false,
    name: "",
    sizeKb: 0,
    loading: false,
    error: "",
  },
  loadingByTab: {},
  errorByTab: {},
  lastResultByTab: {},
  auditEvents: [],
};

function esc(val) {
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function badgeClass(flag) {
  const f = String(flag || "").toLowerCase();
  if (f.includes("critical") || f.includes("contraindicated") || f.includes("high_risk") || f === "high") return "badge-critical";
  if (f.includes("major") || f.includes("renal") || f.includes("urgent") || f.includes("caution") || f === "moderate") return "badge-major";
  if (f.includes("low") || f.includes("consider")) return "badge-low";
  return "badge-safe";
}

function getModule(tabId) {
  return state.modules.find((m) => m.id === tabId);
}

function getSelectedCase(tabId) {
  const mod = getModule(tabId);
  if (!mod || !mod.cases.length) return null;
  const selId = state.selectedCaseByTab[tabId];
  return (
    mod.cases.find((c) => (c.patient_mr_no || c.order_id || c.rx_id || c.id) === selId) ||
    mod.cases[0]
  );
}

async function fetchJson(url, options) {
  const res = await fetch(url, options);
  const text = await res.text();
  let parsed = null;
  try {
    parsed = text ? JSON.parse(text) : null;
  } catch {
    parsed = null;
  }
  if (!res.ok) {
    throw new Error(parsed?.detail || `HTTP ${res.status}`);
  }
  return parsed;
}

async function refreshAudit() {
  try {
    const data = await fetchJson("/api/demo/audit");
    state.auditEvents = data.events || [];
    const badge = document.getElementById("auditBadge");
    if (badge) badge.textContent = String(state.auditEvents.length);
  } catch (err) {
    console.error("Failed to fetch audit log:", err);
  }
}

function syncOpsStateFromCase(tabId, sel) {
  if (!sel) return;
  if (tabId === "claims") {
    state.opsClaims.claimId = sel.claim_id || "CLM-111-881";
    state.opsClaims.patientMrNo = sel.patient_mr_no || "MR-111-04821";
    state.opsClaims.patientName = sel.patient_name || "Patient";
    state.opsClaims.panelType = sel.panel_type || "Sehat Card Plus (KP SSP)";
    state.opsClaims.panelCapPkr = sel.panel_cap_pkr ?? 120000;
    state.opsClaims.clinicalSummary = sel.clinical_summary || "";
    state.opsClaims.attachedDocsText = (sel.attached_docs || []).join(", ");
    state.opsClaims.lineItems = Array.isArray(sel.line_items) ? sel.line_items : [];
  } else if (tabId === "beds_ot") {
    state.opsBedsOt.requestText = sel.request_text || "";
    state.opsBedsOt.scenarioType = sel.scenario_type || "IPD & OT Optimization";
    state.opsBedsOt.patientMrNo = sel.patient_mr_no || "MR-111-04821";
  } else if (tabId === "supply") {
    state.opsSupply.requestText = sel.request_text || "";
    state.opsSupply.patientMrNo = sel.patient_mr_no || "OPS-SUPPLY-111";
  } else if (tabId === "hr_roster") {
    state.opsHrRoster.requestText = sel.request_text || "";
    state.opsHrRoster.patientMrNo = sel.patient_mr_no || "OPS-HR-111";
  } else if (tabId === "coo_bi") {
    state.opsCooBi.queryText = sel.query_text || "";
    state.opsCooBi.patientMrNo = sel.patient_mr_no || "OPS-COO-111";
  }
}

async function loadInitial() {
  const data = await fetchJson("/api/demo/modules");
  state.modules = data.modules || [];
  state.hospital = data.hospital;
  state.visionReady = Boolean(data.vision_ready);
  state.endpointUrl = data.endpoint_url || "";

  const chip = document.getElementById("modelChip");
  const openConnectBtn = document.getElementById("openConnectBtn");
  if (state.modules.length) {
    const modName = state.modules[0].model;
    const mode = state.modules[0].inference_mode;
    document.getElementById("modelNameLabel").textContent =
      mode === "medgemma_live_endpoint" ? `LIVE: ${modName}` : modName;
    if (mode === "medgemma_live_endpoint") {
      document.getElementById("inferenceModeLabel").textContent = "Live GPU Endpoint · Active";
      chip?.classList.add("live-medgemma");
      if (openConnectBtn) openConnectBtn.textContent = "🟢 Connected: MedGemma GPU";
    } else if (mode === "medgemma_1.5_demo_simulation") {
      document.getElementById("inferenceModeLabel").textContent = "Test Simulator Mode (No GPU)";
      chip?.classList.remove("live-medgemma");
      if (openConnectBtn) openConnectBtn.textContent = "🔗 Connect MedGemma";
    } else {
      document.getElementById("inferenceModeLabel").textContent = "Not Connected — Click Connect";
      chip?.classList.remove("live-medgemma");
      if (openConnectBtn) openConnectBtn.textContent = "🔗 Connect MedGemma";
    }
  }

  const opdCase = getSelectedCase("opd");
  if (opdCase && !state.inputsByTab.opdDictation) state.inputsByTab.opdDictation = opdCase.sample_dictation || "";
  const labCase = getSelectedCase("lab");
  if (labCase && !state.inputsByTab.labOcr) state.inputsByTab.labOcr = labCase.raw_ocr_text || "";
  const regCase = getSelectedCase("registration");
  if (regCase && !state.inputsByTab.registrationText) state.inputsByTab.registrationText = regCase.spoken_text || "";

  if (!state.opsClaims.clinicalSummary) syncOpsStateFromCase("claims", getSelectedCase("claims"));
  if (!state.opsBedsOt.requestText) syncOpsStateFromCase("beds_ot", getSelectedCase("beds_ot"));
  if (!state.opsSupply.requestText) syncOpsStateFromCase("supply", getSelectedCase("supply"));
  if (!state.opsHrRoster.requestText) syncOpsStateFromCase("hr_roster", getSelectedCase("hr_roster"));
  if (!state.opsCooBi.queryText) syncOpsStateFromCase("coo_bi", getSelectedCase("coo_bi"));

  await refreshAudit();
  render();
}

function setUploadedFile(tabId, file) {
  const up = state.uploadsByTab[tabId];
  if (!up) return;
  if (up.previewUrl) {
    URL.revokeObjectURL(up.previewUrl);
    up.previewUrl = null;
  }
  up.error = "";
  if (!file) {
    up.file = null;
    up.isImage = false;
    up.name = "";
    up.sizeKb = 0;
    render();
    return;
  }
  const isImage = (file.type || "").startsWith("image/") || /\.(png|jpe?g|webp)$/i.test(file.name);
  up.file = file;
  up.isImage = isImage;
  up.name = file.name;
  up.sizeKb = Math.round((file.size / 1024) * 10) / 10;
  if (isImage) {
    up.previewUrl = URL.createObjectURL(file);
  }
  render();
}

function renderUploadDropzoneBlock(tabId, labelText, acceptStr, hintText) {
  const up = state.uploadsByTab[tabId];
  if (!up) return "";
  const previewHtml = up.file
    ? `
      <div class="upload-preview-row">
        ${
          up.isImage && up.previewUrl
            ? `<img class="upload-thumb" src="${esc(up.previewUrl)}" alt="Uploaded scan preview" />`
            : `<div class="upload-doc-chip">${esc((up.name.split(".").pop() || "DOC").toUpperCase())}</div>`
        }
        <div class="upload-file-meta">
          <div class="upload-file-name">${esc(up.name)}</div>
          <div class="upload-file-size">${esc(up.sizeKb)} KB · Ready to send to MedGemma 1.5</div>
        </div>
        <button class="btn-secondary" id="clearUploadBtn" type="button">✕ Clear</button>
      </div>
    `
    : "";
  const errorHtml = up.error ? `<div class="upload-error">${esc(up.error)}</div>` : "";
  return `
    <div style="margin-bottom:8px;">
      <label class="form-label">${esc(labelText)}</label>
      <input type="file" id="realDocFileInput" accept="${esc(acceptStr)}" style="display:none;" />
      <div class="upload-dropzone" id="uploadDropzone">
        <div class="upload-dropzone-main">📁 Click to choose file or drag &amp; drop here</div>
        <div class="upload-dropzone-sub">${esc(hintText)}</div>
      </div>
      ${previewHtml}
      ${errorHtml}
    </div>
  `;
}

function renderUploadSection(tabId) {
  const up = state.uploadsByTab[tabId];
  if (!up) return "";

  if (tabId === "radiology") {
    const cmp = state.radiologyCompare;
    const vol = state.radiologyVolume;
    const subMode = up.subMode || "single";
    const switcherHtml = `
      <div class="subtab-bar">
        <button class="subtab-btn ${subMode === "single" ? "active" : ""}" id="radSubSingleBtn" type="button">🎯 Single + BBox</button>
        <button class="subtab-btn ${subMode === "volume" ? "active" : ""}" id="radSubVolumeBtn" type="button">🧊 Multi-Slice CT/MRI</button>
        <button class="subtab-btn ${subMode === "compare" ? "active" : ""}" id="radSubCompareBtn" type="button">⚖️ Prior vs Current</button>
      </div>
    `;

    if (subMode === "volume") {
      const filmstripHtml = vol.previews.length
        ? `<div class="slice-filmstrip">${vol.previews
            .map(
              (p, idx) => `
              <div class="slice-thumb-card">
                <img src="${esc(p.url)}" alt="Slice ${idx + 1}" />
                <div class="slice-thumb-label">Slice ${idx + 1}: ${esc(p.name)}</div>
              </div>`
            )
            .join("")}</div>`
        : "";
      return `
        <div class="upload-card">
          <div class="upload-card-title">
            <span>Multi-Slice CT / MRI Volume Analysis (MedGemma 1.5)</span>
            <span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "3D/Multi-Slice Active" : "Connect MedGemma"}</span>
          </div>
          ${switcherHtml}
          <div class="upload-grid-2">
            <div>
              <label class="form-label">Volume Modality</label>
              <select id="volModalitySelect">
                ${["CT Scan", "MRI"].map((m) => `<option value="${esc(m)}" ${vol.modality === m ? "selected" : ""}>${esc(m)}</option>`).join("")}
              </select>
            </div>
            <div>
              <label class="form-label">Anatomy Region</label>
              <input type="text" id="volAnatomyInput" value="${esc(vol.anatomyRegion)}" placeholder="e.g. Abdomen / Liver or Brain" />
            </div>
          </div>
          <div class="form-row" style="margin-bottom:8px;">
            <label class="form-label">Clinical Indication</label>
            <input type="text" id="volIndicationInput" value="${esc(vol.indication)}" placeholder="e.g. Evaluate liver mass or acute infarct" />
          </div>
          <input type="file" id="volumeSlicesInput" accept=".png,.jpg,.jpeg,.webp" multiple style="display:none;" />
          <div class="upload-dropzone" id="volumeDropzone">
            <div class="upload-dropzone-main">🧊 Click to choose 2–6 contiguous CT/MRI slices (Ctrl/Shift select)</div>
            <div class="upload-dropzone-sub">${vol.files.length ? `${vol.files.length} slice(s) staged for analysis` : "PNG, JPG, or WEBP (2 to 6 slices)"}</div>
          </div>
          ${filmstripHtml}
          ${vol.error ? `<div class="upload-error">${esc(vol.error)}</div>` : ""}
          <button class="btn-accent" id="analyzeVolumeBtn" type="button" style="width:100%;" ${vol.loading ? "disabled" : ""}>
            ${vol.loading ? "⏳ MedGemma 1.5 Analyzing Volume Slices..." : "🧊 Analyze Volume with MedGemma 1.5"}
          </button>
        </div>
      `;
    }

    if (subMode === "compare") {
      return `
        <div class="upload-card">
          <div class="upload-card-title">
            <span>Longitudinal X-Ray Comparison (MS-CXR-T)</span>
            <span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "MedGemma 1.5 Active" : "Connect MedGemma"}</span>
          </div>
          ${switcherHtml}
          <div class="compare-grid">
            <div class="compare-slot">
              <div style="font-size:12px;font-weight:700;color:var(--plum-950);">1. Prior Scan (Baseline)</div>
              <input type="file" id="priorCompareFileInput" accept=".png,.jpg,.jpeg,.webp" style="display:none;" />
              <button class="btn-secondary" id="pickPriorCompareBtn" type="button" style="margin-top:6px;">📁 Choose Prior</button>
              ${cmp.priorUrl ? `<img src="${esc(cmp.priorUrl)}" alt="Prior scan" /><div class="upload-file-size">${esc(cmp.priorName)}</div>` : `<div class="upload-dropzone-sub" style="margin-top:6px;">PNG/JPG/WEBP</div>`}
            </div>
            <div class="compare-slot">
              <div style="font-size:12px;font-weight:700;color:var(--plum-950);">2. Current Scan (Follow-Up)</div>
              <input type="file" id="currentCompareFileInput" accept=".png,.jpg,.jpeg,.webp" style="display:none;" />
              <button class="btn-secondary" id="pickCurrentCompareBtn" type="button" style="margin-top:6px;">📁 Choose Current</button>
              ${cmp.currentUrl ? `<img src="${esc(cmp.currentUrl)}" alt="Current scan" /><div class="upload-file-size">${esc(cmp.currentName)}</div>` : `<div class="upload-dropzone-sub" style="margin-top:6px;">PNG/JPG/WEBP</div>`}
            </div>
          </div>
          <div class="upload-grid-2">
            <div>
              <label class="form-label">Clinical Indication</label>
              <input type="text" id="cmpIndicationInput" value="${esc(cmp.indication)}" />
            </div>
            <div>
              <label class="form-label">Interval Notes</label>
              <input type="text" id="cmpIntervalInput" value="${esc(cmp.intervalNotes)}" />
            </div>
          </div>
          ${cmp.error ? `<div class="upload-error">${esc(cmp.error)}</div>` : ""}
          <button class="btn-accent" id="compareScansBtn" type="button" style="width:100%;" ${cmp.loading ? "disabled" : ""}>
            ${cmp.loading ? "⏳ MedGemma 1.5 Comparing Both Scans..." : "⚖️ Compare Prior vs Current with MedGemma"}
          </button>
        </div>
      `;
    }

    return `
      <div class="upload-card">
        <div class="upload-card-title">
          <span>Upload Real Scan (X-Ray / CT / MRI / PDF)</span>
          <span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "MedGemma 1.5 Active" : "Connect MedGemma"}</span>
        </div>
        ${switcherHtml}
        <div class="upload-grid-2">
          <div>
            <label class="form-label">Scan Modality</label>
            <select id="uploadModalitySelect">
              ${["X-ray", "CT Scan", "MRI", "Ultrasound", "ECG"]
                .map((m) => `<option value="${esc(m)}" ${up.modality === m ? "selected" : ""}>${esc(m)}</option>`)
                .join("")}
            </select>
          </div>
          <div>
            <label class="form-label">Clinical Indication</label>
            <input type="text" id="uploadIndicationInput" value="${esc(up.indication)}" placeholder="e.g. Chest pain, dyspnea" />
          </div>
        </div>
        <label class="checkbox-row">
          <input type="checkbox" id="localizeAnatomyCheckbox" ${up.localizeAnatomy ? "checked" : ""} />
          <span>🎯 Localize Anatomy &amp; Findings (MedGemma Bounding Boxes)</span>
        </label>
        ${renderUploadDropzoneBlock("radiology", "Medical Image or PDF", ".png,.jpg,.jpeg,.webp,.pdf", "PNG, JPG, WEBP, or PDF (max 15 MB)")}
        <button class="btn-accent" id="scanUploadedBtn" type="button" style="width:100%;" ${up.loading ? "disabled" : ""}>
          ${up.loading ? "⏳ MedGemma 1.5 Scanning Study..." : "🔬 Scan Uploaded Image with MedGemma"}
        </button>
      </div>
    `;
  }

  if (tabId === "lab") {
    return `
      <div class="upload-card">
        <div class="upload-card-title">
          <span>Upload Real Lab Report (PDF / Image / TXT)</span>
          <span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "MedGemma 1.5 Active" : "Connect MedGemma"}</span>
        </div>
        <div class="form-row" style="margin-bottom:8px;">
          <label class="form-label">Clinical Context / Panel Focus</label>
          <input type="text" id="uploadContextInput" value="${esc(up.context)}" placeholder="e.g. Check Troponin, HbA1c, eGFR / renal panel" />
        </div>
        ${renderUploadDropzoneBlock("lab", "Scanned Lab Sheet / PDF", ".pdf,.png,.jpg,.jpeg,.webp,.txt", "PDF, PNG, JPG, WEBP, or TXT (max 15 MB)")}
        <button class="btn-accent" id="scanUploadedBtn" type="button" style="width:100%;" ${up.loading ? "disabled" : ""}>
          ${up.loading ? "⏳ MedGemma 1.5 Extracting Lab Values..." : "🧪 Scan & Extract Lab Report"}
        </button>
      </div>
    `;
  }

  return "";
}

function renderScreenshotPane(mod) {
  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Live Sehatyar HMS Module: ${esc(mod.title)}</h2>
          <p class="card-subtitle">Target Route: <code>${esc(mod.route)}</code> · Role: ${esc(mod.role)}</p>
        </div>
        <button class="btn-secondary" id="openZoomBtn">Expand Screenshot</button>
      </div>
      <div class="browser-frame">
        <div class="browser-bar">
          <span>● ● ●</span>
          <span class="browser-url">https://sehatyar-hms.vercel.app${esc(mod.route)}</span>
          <span>TALHA HOSPITAL (111)</span>
        </div>
        <div class="screenshot-stage">
          <img src="${esc(mod.screenshot)}" alt="Sehatyar HMS ${esc(mod.title)} Screenshot" />
          <button
            class="hotspot-pin"
            id="hotspotTriggerBtn"
            style="top: ${esc(mod.hotspot.top)}; left: ${esc(mod.hotspot.left)};"
            title="Click to inspect with MedGemma 1.5"
          >
            ✨ ${esc(mod.hotspot.label)}
          </button>
        </div>
      </div>
      <p class="card-subtitle" style="margin-top: 10px;">
        <strong>Integration Point:</strong> ${esc(mod.summary)} Switch to <strong>Doctor Clinical Workbench</strong> above to enter a patient chart and run live MedGemma 1.5 diagnosis &amp; treatment planning.
      </p>
    </div>
  `;
}

function renderDoctorWorkbenchLeftPane() {
  const dc = state.doctorChart;
  const presetBtns = Object.entries(DOCTOR_PRESETS)
    .map(([key, p]) => `<button class="chip-btn" type="button" data-preset="${esc(key)}">${esc(p.label)}</button>`)
    .join("");

  const isLoading = Boolean(state.loadingByTab.opd);

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Sehatyar HMS Doctor Dashboard · Live MedGemma CPG Consultation</h2>
          <p class="card-subtitle">Select a patient from Dr.Zohaib's OPD queue or enter any chart below — MedGemma 1.5 extracts dashboard context for guideline diagnosis &amp; treatment.</p>
        </div>
      </div>

      <div class="extract-banner">
        <div class="extract-banner-meta">
          <strong>📥 HMS Dashboard Context Synced:</strong>
          <code>${esc(dc.patient_mr_no || "MR-111-NEW")}</code> · Token <code>${esc(dc.token || "OPD")}</code> · <strong>${esc(dc.patient_name || "New Patient")}</strong>
        </div>
        <button class="btn-primary" id="autoExtractConsultBtn" type="button" style="padding:7px 12px;font-size:12px;" ${isLoading ? "disabled" : ""}>
          ${isLoading ? "⏳ Extracting & Analyzing..." : "⚡ Auto-Extract Chart & Run MedGemma Consult"}
        </button>
      </div>

      <label class="form-label">Sehatyar HMS OPD Queue (Quick Load Patient into Doctor Dashboard)</label>
      <div class="preset-strip" id="doctorPresetStrip">${presetBtns}</div>

      <div class="chart-grid-3">
        <div>
          <label class="form-label">Patient Name</label>
          <input type="text" id="dcPatientName" value="${esc(dc.patient_name)}" placeholder="Full name" />
        </div>
        <div>
          <label class="form-label">Age</label>
          <input type="text" id="dcAge" value="${esc(dc.age)}" placeholder="e.g. 58" />
        </div>
        <div>
          <label class="form-label">Sex</label>
          <select id="dcGender">
            ${["Male", "Female", "Other"].map((g) => `<option value="${g}" ${dc.gender === g ? "selected" : ""}>${g}</option>`).join("")}
          </select>
        </div>
      </div>

      <div class="vitals-grid">
        <div>
          <label class="form-label">BP</label>
          <input type="text" id="dcBp" value="${esc(dc.bp)}" placeholder="120/80" />
        </div>
        <div>
          <label class="form-label">HR</label>
          <input type="text" id="dcHr" value="${esc(dc.hr)}" placeholder="78 bpm" />
        </div>
        <div>
          <label class="form-label">SpO2</label>
          <input type="text" id="dcSpo2" value="${esc(dc.spo2)}" placeholder="98% RA" />
        </div>
        <div>
          <label class="form-label">Temp</label>
          <input type="text" id="dcTemp" value="${esc(dc.temp)}" placeholder="98.6 F" />
        </div>
        <div>
          <label class="form-label">Weight (kg)</label>
          <input type="text" id="dcWeight" value="${esc(dc.weight_kg)}" placeholder="72" />
        </div>
      </div>

      <div class="form-row">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
          <label class="form-label" style="margin:0;">Chief Complaint &amp; HPI (English or Roman Urdu)</label>
          <button class="btn-secondary" id="dcMicBtn" type="button" style="padding:3px 9px;font-size:11.5px;">🎙️ Dictate Complaint</button>
        </div>
        <textarea id="dcComplaint" rows="2" placeholder="Describe patient's presenting symptoms, onset, severity...">${esc(dc.chief_complaint)}</textarea>
      </div>

      <div class="chart-grid-2">
        <div>
          <label class="form-label">Past Medical History</label>
          <textarea id="dcHistory" rows="2" placeholder="HTN, T2DM, IHD, asthma, surgeries...">${esc(dc.history)}</textarea>
        </div>
        <div>
          <label class="form-label" style="color:var(--red-700);">Known Drug Allergies</label>
          <textarea id="dcAllergies" class="allergy-input" rows="2" placeholder="e.g. Penicillin anaphylaxis, NKDA...">${esc(dc.allergies)}</textarea>
        </div>
      </div>

      <div class="chart-grid-2">
        <div>
          <label class="form-label">Current &amp; Planned Medications</label>
          <textarea id="dcMeds" rows="2" placeholder="List current chronic meds and drugs you plan to prescribe...">${esc(dc.current_meds)}</textarea>
        </div>
        <div>
          <label class="form-label">Physical Examination Findings</label>
          <textarea id="dcExam" rows="2" placeholder="Chest auscultation, heart sounds, neuro exam...">${esc(dc.physical_exam)}</textarea>
        </div>
      </div>

      <div class="form-row">
        <label class="form-label">Available Lab Notes / Vitals Context (Optional)</label>
        <input type="text" id="dcLabNotes" value="${esc(dc.lab_notes)}" placeholder="e.g. Troponin I 0.18 ng/mL, HbA1c 8.9%, eGFR 38 mL/min" />
      </div>

      <div class="upload-card" style="margin-bottom:12px;">
        <div class="upload-card-title">
          <span>📎 Attach Patient's X-Ray, CT, MRI or Lab Report (Optional)</span>
          <span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "Multimodal Active" : "Requires MedGemma"}</span>
        </div>
        ${renderUploadDropzoneBlock("opd", "Attach Scan or Lab PDF for Integrated Diagnosis", ".png,.jpg,.jpeg,.webp,.pdf,.txt", "PNG, JPG, WEBP, PDF, or TXT (max 15 MB)")}
      </div>

      <div class="btn-row" style="margin-bottom:0;">
        <button class="btn-primary" id="runDoctorConsultBtn" type="button" style="flex:1;" ${isLoading ? "disabled" : ""}>
          ${isLoading ? "⏳ MedGemma 1.5 4B Analyzing Patient..." : "🧠 Ask MedGemma: Full Diagnosis & Treatment Plan"}
        </button>
        <button class="btn-accent" id="runSoapFromChartBtn" type="button" ${isLoading ? "disabled" : ""}>
          📝 Draft Structured SOAP Note
        </button>
      </div>
    </div>
  `;
}

function renderRadiologySchematic(study) {
  if (study.modality === "CT") {
    return `
      <svg viewBox="0 0 260 150" width="100%" style="max-height:170px;background:#0f172a;border-radius:10px;margin-bottom:10px;">
        <ellipse cx="130" cy="75" rx="58" ry="64" fill="#1e293b" stroke="#94a3b8" stroke-width="5"/>
        <path d="M130 14 L130 136" stroke="#475569" stroke-width="2" stroke-dasharray="4 3"/>
        <ellipse cx="156" cy="68" rx="22" ry="30" fill="rgba(239,68,68,0.25)" stroke="#f87171" stroke-width="1.5" stroke-dasharray="3 2"/>
        <text x="140" y="71" fill="#fecaca" font-size="9" font-family="sans-serif">R-MCA hypodensity</text>
        <text x="12" y="20" fill="#cbd5e1" font-size="10" font-family="monospace">CT BRAIN PLAIN · STAT</text>
      </svg>
    `;
  }
  return `
    <svg viewBox="0 0 260 150" width="100%" style="max-height:170px;background:#0f172a;border-radius:10px;margin-bottom:10px;">
      <path d="M90 22 Q60 55 58 122 Q95 128 115 112 L115 28 Z" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
      <path d="M170 22 Q200 55 202 122 Q165 128 145 112 L145 28 Z" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
      <ellipse cx="136" cy="96" rx="26" ry="30" fill="#334155" stroke="#f59e0b" stroke-width="1.5"/>
      <text x="108" y="138" fill="#fde68a" font-size="9" font-family="sans-serif">CTR ~0.56 · Mild congestion</text>
      <text x="12" y="20" fill="#cbd5e1" font-size="10" font-family="monospace">CXR PA VIEW · URGENT</text>
    </svg>
  `;
}

function renderSpecialtyWorkspaceLeftPane() {
  const sv = state.specialtyVision;
  const isEye = sv.specialty === "ophthalmology";
  const previewBlock = sv.previewUrl
    ? `
      <div class="upload-preview-row" style="margin-bottom:10px;">
        <img class="upload-thumb" src="${esc(sv.previewUrl)}" alt="Specialty clinical photo" style="width:88px;height:88px;" />
        <div class="upload-file-meta">
          <div class="upload-file-name">${esc(sv.name)}</div>
          <div class="upload-file-size">${esc(sv.sizeKb)} KB · Ready for MedGemma 1.5 Visual Assessment</div>
        </div>
        <button class="btn-secondary" id="clearSpecialtyFileBtn" type="button">✕ Clear</button>
      </div>
    `
    : "";

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Multi-Specialty Visual Clinic · Dermatology &amp; Ophthalmology</h2>
          <p class="card-subtitle">MedGemma 1.5 4B Benchmarks: 73.5% Derm · 76.8% EyePACS Fundus Screening</p>
        </div>
      </div>

      <div class="subtab-bar">
        <button class="subtab-btn ${!isEye ? "active" : ""}" id="specDermBtn" type="button">🩹 Dermatology (Skin Lesion)</button>
        <button class="subtab-btn ${isEye ? "active" : ""}" id="specEyeBtn" type="button">👁️ Ophthalmology (Retinal Fundus / DR)</button>
      </div>

      <div class="form-row">
        <label class="form-label">${isEye ? "Retinal / Diabetes History (Optional)" : "Lesion Site, Duration &amp; Symptoms"}</label>
        <textarea id="specNotesInput" rows="3" placeholder="${
          isEye
            ? "e.g. 58y T2DM x8 years, HbA1c 8.9%, blurred vision right eye..."
            : "e.g. Right forearm itchy erythematous scaly plaque x3 weeks, no fever..."
        }">${esc(sv.clinicalNotes)}</textarea>
      </div>

      <input type="file" id="specFileInput" accept=".png,.jpg,.jpeg,.webp" style="display:none;" />
      <div class="upload-dropzone" id="specDropzone">
        <div class="upload-dropzone-main">📁 Click to upload ${isEye ? "Retinal Fundus Photograph" : "Skin Lesion Photo"} or drag &amp; drop</div>
        <div class="upload-dropzone-sub">PNG, JPG, or WEBP clinical photograph (max 15 MB)</div>
      </div>
      ${previewBlock}
      ${sv.error ? `<div class="upload-error">${esc(sv.error)}</div>` : ""}

      <button class="btn-primary" id="runSpecialtyBtn" type="button" style="width:100%;" ${sv.loading ? "disabled" : ""}>
        ${sv.loading ? "⏳ MedGemma 1.5 4B Analyzing Clinical Photo..." : `🔬 Analyze ${isEye ? "Fundus Image" : "Skin Lesion"} with MedGemma 1.5 4B`}
      </button>
    </div>
  `;
}

function renderBboxStage(imageUrl, boxes) {
  if (!imageUrl || !boxes || !boxes.length) return "";
  const rectsHtml = boxes
    .map((b) => {
      const [ymin, xmin, ymax, xmax] = b.box_2d;
      const top = (ymin / 10).toFixed(2);
      const left = (xmin / 10).toFixed(2);
      const height = ((ymax - ymin) / 10).toFixed(2);
      const width = ((xmax - xmin) / 10).toFixed(2);
      const abn = b.status === "ABNORMAL" ? "abnormal" : "";
      return `
        <div class="bbox-rect ${abn}" style="top:${top}%;left:${left}%;width:${width}%;height:${height}%;">
          <span class="bbox-label">${esc(b.label)}</span>
        </div>
      `;
    })
    .join("");
  return `
    <div class="bbox-stage">
      <img src="${esc(imageUrl)}" alt="Localized Radiology Scan" />
      ${rectsHtml}
    </div>
  `;
}

function renderDentalWorkspaceLeftPane() {
  const dc = state.dentalClinic;
  const previewBlock = dc.file
    ? `
      <div class="upload-preview-row" style="margin-bottom:10px;">
        ${
          dc.isImage && dc.previewUrl
            ? `<img class="upload-thumb" src="${esc(dc.previewUrl)}" alt="Dental radiograph or photo" style="width:88px;height:88px;" />`
            : `<div class="upload-doc-chip">DENT</div>`
        }
        <div class="upload-file-meta">
          <div class="upload-file-name">${esc(dc.name)}</div>
          <div class="upload-file-size">${esc(dc.sizeKb)} KB · Routes to <code>google/medgemma-2-E4B-it</code></div>
        </div>
        <button class="btn-secondary" id="clearDentalFileBtn" type="button">✕ Clear</button>
      </div>
    `
    : "";

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Dental Clinic · MedGemma 2 OPG &amp; Intraoral Diagnosis</h2>
          <p class="card-subtitle">Evaluates dental radiographs (OPG / Periapical) &amp; oral complaints directly on <code>google/medgemma-2-E4B-it</code> (zero extra disk/VRAM overhead on Colab T4).</p>
        </div>
      </div>

      <div class="preset-strip" id="dentalPresetStrip">
        <button class="chip-btn" type="button" data-dental-preset="opg_molar">OPG: Molar Pain + Penicillin Allergy</button>
        <button class="chip-btn" type="button" data-dental-preset="intraoral_crown">Intraoral: Broken Crown / Swelling</button>
        <button class="chip-btn" type="button" data-dental-preset="blank">Clear Case</button>
      </div>

      <div class="subtab-bar">
        <button class="subtab-btn ${dc.imageType === "opg" ? "active" : ""}" id="dentTypeOpgBtn" type="button">🦷 Panoramic X-Ray (OPG)</button>
        <button class="subtab-btn ${dc.imageType === "periapical" ? "active" : ""}" id="dentTypePaBtn" type="button">🩻 Periapical / Bitewing</button>
        <button class="subtab-btn ${dc.imageType === "intraoral" ? "active" : ""}" id="dentTypeOralBtn" type="button">📸 Intraoral Photo</button>
      </div>

      <div class="form-row">
        <label class="form-label">Dental Chief Complaint &amp; Tooth Symptoms</label>
        <textarea id="dentalComplaintInput" rows="2" placeholder="e.g. Throbbing pain LR6 x4 days, swelling, pain on percussion...">${esc(dc.chiefComplaint)}</textarea>
      </div>

      <div class="chart-grid-2">
        <div>
          <label class="form-label" style="color:var(--red-700);">Known Drug Allergies</label>
          <textarea id="dentalAllergiesInput" class="allergy-input" rows="2" placeholder="e.g. Penicillin allergy, NKDA...">${esc(dc.allergies)}</textarea>
        </div>
        <div>
          <label class="form-label">Dentist Clinical Notes (Optional)</label>
          <textarea id="dentalNotesInput" rows="2" placeholder="e.g. Check caries depth, periapical radiolucency, third molar impaction...">${esc(dc.clinicalNotes)}</textarea>
        </div>
      </div>

      <input type="file" id="dentalFileInput" accept=".png,.jpg,.jpeg,.webp,.pdf" style="display:none;" />
      <div class="upload-dropzone" id="dentalDropzone">
        <div class="upload-dropzone-main">🦷 Click to upload OPG / Periapical X-Ray / Intraoral Photo (Optional)</div>
        <div class="upload-dropzone-sub">PNG, JPG, WEBP, or PDF (works with image OR clinical text alone)</div>
      </div>
      ${previewBlock}
      ${dc.error ? `<div class="upload-error">${esc(dc.error)}</div>` : ""}

      <button class="btn-primary" id="runDentalBtn" type="button" style="width:100%;" ${dc.loading ? "disabled" : ""}>
        ${dc.loading ? "⏳ MedGemma 2 Analyzing Dental Case..." : "🦷 Analyze Dental Case with MedGemma 2"}
      </button>
    </div>
  `;
}

function renderClaimsWorkspaceLeftPane(mod) {
  const c = state.opsClaims;
  const presets = mod.cases
    .map(
      (item) =>
        `<button class="chip-btn ${c.claimId === item.claim_id ? "active-chip" : ""}" type="button" data-ops-case="claims" data-case-id="${esc(item.claim_id)}">${esc(item.claim_id)} · ${esc(item.panel_type)}</button>`
    )
    .join("");
  const rows = (c.lineItems || [])
    .map(
      (row) => `
      <tr>
        <td>${esc(row.item)}</td>
        <td>${esc(row.qty)}</td>
        <td>PKR ${esc(Number(row.unit_pkr || 0).toLocaleString())}</td>
        <td><strong>PKR ${esc((Number(row.qty || 1) * Number(row.unit_pkr || 0)).toLocaleString())}</strong></td>
      </tr>`
    )
    .join("");
  const previewBlock = c.file
    ? `<div class="upload-preview-row" style="margin-bottom:8px;">
        ${c.isImage && c.previewUrl ? `<img class="upload-thumb" src="${esc(c.previewUrl)}" alt="Claim doc" />` : `<div class="upload-doc-chip">DOC</div>`}
        <div class="upload-file-meta">
          <div class="upload-file-name">${esc(c.name)}</div>
          <div class="upload-file-size">${esc(c.sizeKb)} KB · Attach to Claim Audit</div>
        </div>
        <button class="btn-secondary" id="clearClaimsFileBtn" type="button">✕ Clear</button>
      </div>`
    : "";

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Panels, Sehat Card Plus &amp; Billing Desk (<code>/insurance · /billing</code>)</h2>
          <p class="card-subtitle">MedGemma 2 + KP Sehat Card / Zakat Tariff RAG pre-audits ICD-10 &amp; mandatory docs while keeping PKR arithmetic 100% deterministic.</p>
        </div>
      </div>
      <div class="preset-strip">${presets}</div>
      <div class="chart-grid-2">
        <div>
          <label class="form-label">Panel / Fund Type</label>
          <input type="text" id="claimsPanelInput" value="${esc(c.panelType)}" />
        </div>
        <div>
          <label class="form-label">Package Ceiling Cap (PKR)</label>
          <input type="number" id="claimsCapInput" value="${esc(c.panelCapPkr)}" />
        </div>
      </div>
      <div class="form-row">
        <label class="form-label">Clinical Discharge / Admission Summary (${esc(c.patientName)} · ${esc(c.patientMrNo)})</label>
        <textarea id="claimsSummaryInput" rows="3">${esc(c.clinicalSummary)}</textarea>
      </div>
      <div class="form-row">
        <label class="form-label">Attached Documents in Claim Folder (comma-separated)</label>
        <input type="text" id="claimsDocsInput" value="${esc(c.attachedDocsText)}" placeholder="Verified CNIC Copy, Signed Discharge Summary, Pre-Auth Ref..." />
      </div>
      <table class="data-table" style="margin-bottom:10px;">
        <thead><tr><th>Billable HMS Item</th><th>Qty</th><th>Unit Rate</th><th>Line Total</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
      <input type="file" id="claimsFileInput" accept=".png,.jpg,.jpeg,.webp,.pdf,.txt" style="display:none;" />
      <div class="upload-dropzone" id="claimsDropzone">
        <div class="upload-dropzone-main">📄 Optional: Attach Discharge Slip, Pre-Auth PDF, or ECG Proof</div>
        <div class="upload-dropzone-sub">PNG, JPG, WEBP, PDF, or TXT (scanned alongside deterministic claim rules)</div>
      </div>
      ${previewBlock}
      ${c.error ? `<div class="upload-error">${esc(c.error)}</div>` : ""}
      <button class="btn-primary" id="runClaimsBtn" type="button" style="width:100%;" ${state.loadingByTab.claims ? "disabled" : ""}>
        ${state.loadingByTab.claims ? "⏳ Auditing Claim & RAG Tariffs with MedGemma 2..." : "💳 Audit Claim & Auto-Code with MedGemma 2"}
      </button>
    </div>
  `;
}

function renderBedsOtWorkspaceLeftPane(mod) {
  const snap = mod.snapshot || {};
  const wardsHtml = (snap.wards || [])
    .map((w) => {
      const pct = Math.round((w.occupied / Math.max(1, w.total)) * 100);
      const cls = pct >= 95 ? "full" : pct >= 85 ? "high" : "";
      return `
        <div class="ward-card">
          <div class="ward-card-top"><span>${esc(w.name)}</span><span>${esc(w.occupied)}/${esc(w.total)}</span></div>
          <div style="font-size:11px;color:var(--text-muted);">${esc(w.acuity)} · ${esc(w.available_beds)} free · ${esc(w.stepdown_ready)} step-down ready</div>
          <div class="util-track"><div class="util-fill ${cls}" style="width:${pct}%"></div></div>
        </div>
      `;
    })
    .join("");
  const otRows = (snap.ot_rooms || [])
    .map(
      (r) => `
      <tr>
        <td><strong>${esc(r.room)}</strong></td>
        <td><span class="badge ${badgeClass(r.status.includes("Available") ? "LOW" : r.status.includes("Turnover") ? "URGENT" : "MODERATE")}">${esc(r.status)}</span></td>
        <td>${esc(r.current_case)}</td>
        <td>${esc(r.surgeon)}</td>
      </tr>`
    )
    .join("");
  const presets = mod.cases
    .map((c) => `<button class="chip-btn" type="button" data-ops-case="beds_ot" data-case-id="${esc(c.id)}">${esc(c.label)}</button>`)
    .join("");

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">IPD 132-Bed Matrix &amp; 6-Room OT Board (<code>/ipd · /ot</code>)</h2>
          <p class="card-subtitle">Acuity-matched ward allocation, step-down bed unlocking, emergency OT slotting &amp; WHO Surgical Safety checks.</p>
        </div>
      </div>
      <div class="ward-grid">${wardsHtml}</div>
      <table class="data-table" style="margin-bottom:10px;">
        <thead><tr><th>OT Theatre</th><th>Status</th><th>Active / Next Slot</th><th>Surgeon</th></tr></thead>
        <tbody>${otRows}</tbody>
      </table>
      <div class="preset-strip">${presets}</div>
      <div class="form-row">
        <label class="form-label">Incoming Admission / OT Conflict Prompt</label>
        <textarea id="bedsOtInput" rows="3">${esc(state.opsBedsOt.requestText)}</textarea>
      </div>
      <button class="btn-primary" id="runBedsOtBtn" type="button" style="width:100%;" ${state.loadingByTab.beds_ot ? "disabled" : ""}>
        ${state.loadingByTab.beds_ot ? "⏳ Optimizing 132-Bed & 6-OT Schedule..." : "🛏️ Optimize Bed & OT Allocation with MedGemma 2"}
      </button>
    </div>
  `;
}

function renderSupplyWorkspaceLeftPane(mod) {
  const snap = mod.snapshot || {};
  const itemsRows = (snap.low_stock_items || [])
    .map(
      (it) => `
      <tr>
        <td><strong>${esc(it.name)}</strong><br/><small style="color:var(--text-muted);">${esc(it.sku)} · ${esc(it.vendor)}</small></td>
        <td><span class="badge badge-critical">${esc(it.current_stock)} / ${esc(it.reorder_level)}</span></td>
        <td>${esc(it.suggested_order_qty)} @ PKR ${esc(it.unit_pkr)}</td>
        <td><strong>PKR ${esc((it.suggested_order_qty * it.unit_pkr).toLocaleString())}</strong></td>
      </tr>`
    )
    .join("");
  const presets = mod.cases
    .map((c) => `<button class="chip-btn" type="button" data-ops-case="supply" data-case-id="${esc(c.id)}">${esc(c.label)}</button>`)
    .join("");

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Pharmacy Purchasing (172 Items), Blood Bank &amp; BioMed (<code>/purchasing · /bloodbank</code>)</h2>
          <p class="card-subtitle">Automated Draft PO math, clinical drug substitutions, 8×5 blood component expiry triage &amp; BioMed PM escalation.</p>
        </div>
      </div>
      <table class="data-table" style="margin-bottom:10px;">
        <thead><tr><th>Low-Stock Formulary Item</th><th>Stock / Min</th><th>Order Qty</th><th>PO Line Total</th></tr></thead>
        <tbody>${itemsRows}</tbody>
      </table>
      <div class="erp-guard-box">
        <strong>🩸 8×5 Blood Bank &amp; 🔧 BioMed Live Alerts:</strong>
        <ul class="output-list" style="margin-top:4px;">
          ${(snap.blood_bank_alerts || []).map((a) => `<li>${esc(a)}</li>`).join("")}
          ${(snap.biomed_alerts || []).map((a) => `<li>${esc(a)}</li>`).join("")}
        </ul>
      </div>
      <div class="preset-strip">${presets}</div>
      <div class="form-row">
        <label class="form-label">Procurement / Blood / BioMed Operations Request</label>
        <textarea id="supplyInput" rows="3">${esc(state.opsSupply.requestText)}</textarea>
      </div>
      <button class="btn-primary" id="runSupplyBtn" type="button" style="width:100%;" ${state.loadingByTab.supply ? "disabled" : ""}>
        ${state.loadingByTab.supply ? "⏳ Generating Draft PO & Supply Plan..." : "📦 Draft PO & Supply Plan with MedGemma 2"}
      </button>
    </div>
  `;
}

function renderHrRosterWorkspaceLeftPane(mod) {
  const snap = mod.snapshot || {};
  const staffRows = (snap.staff_records || [])
    .map((s) => {
      const st = String(s.license_status || "");
      const cls = st.includes("EXPIRED") ? "CRITICAL" : st.includes("EXPIRING") ? "URGENT" : "SAFE";
      return `
        <tr>
          <td><strong>${esc(s.name)}</strong><br/><small style="color:var(--text-muted);">${esc(s.role)}</small></td>
          <td><code>${esc(s.license)}</code></td>
          <td><span class="badge ${badgeClass(cls)}">${esc(s.license_status)}</span></td>
          <td>${esc(s.shift_request)}</td>
        </tr>`;
    })
    .join("");
  const payList = (snap.payroll_anomalies || [])
    .filter((p) => Number(p.variance_pkr || 0) > 0)
    .map((p) => `<li><strong>${esc(p.staff)}</strong>: ${esc(p.issue)} — <strong>Hold PKR ${esc(Number(p.variance_pkr).toLocaleString())}</strong></li>`)
    .join("");
  const presets = mod.cases
    .map((c) => `<button class="chip-btn" type="button" data-ops-case="hr_roster" data-case-id="${esc(c.id)}">${esc(c.label)}</button>`)
    .join("");

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">HR Compliance, 13-Role Duty Roster &amp; Payroll Pre-Audit (<code>/hr · /roster · /payroll</code>)</h2>
          <p class="card-subtitle">Hard-blocks expired PMDC/PNC credentials from ICU/OT/ER shifts and flags payroll variances prior to disbursement.</p>
        </div>
      </div>
      <table class="data-table" style="margin-bottom:10px;">
        <thead><tr><th>Staff &amp; Role</th><th>Registration</th><th>Compliance Gate</th><th>Shift Request</th></tr></thead>
        <tbody>${staffRows}</tbody>
      </table>
      <div class="erp-guard-box">
        <strong>💰 Payroll Pre-Audit Exceptions (<code>prepare → approve → pay</code>):</strong>
        <ul class="output-list" style="margin-top:4px;">${payList}</ul>
      </div>
      <div class="preset-strip">${presets}</div>
      <div class="form-row">
        <label class="form-label">Roster / Payroll Governance Request</label>
        <textarea id="hrRosterInput" rows="3">${esc(state.opsHrRoster.requestText)}</textarea>
      </div>
      <button class="btn-primary" id="runHrRosterBtn" type="button" style="width:100%;" ${state.loadingByTab.hr_roster ? "disabled" : ""}>
        ${state.loadingByTab.hr_roster ? "⏳ Auditing Licenses & Roster..." : "👥 Generate Safe Roster & Payroll Audit with MedGemma 2"}
      </button>
    </div>
  `;
}

function renderCooBiWorkspaceLeftPane(mod) {
  const snap = mod.snapshot || {};
  const k = snap.kpis || {};
  const deptRows = (snap.department_wait_stats || [])
    .map(
      (d) => `
      <tr>
        <td><strong>${esc(d.dept)}</strong></td>
        <td>${esc(d.tokens)}</td>
        <td><span class="badge ${badgeClass(d.avg_wait_min >= 30 ? "CRITICAL" : d.avg_wait_min >= 22 ? "URGENT" : "SAFE")}">${esc(d.avg_wait_min)} min</span></td>
        <td>PKR ${esc(Number(d.revenue_pkr || 0).toLocaleString())}</td>
      </tr>`
    )
    .join("");
  const presets = mod.cases
    .map((c) => `<button class="chip-btn" type="button" data-ops-case="coo_bi" data-case-id="${esc(c.id)}">${esc(c.label)}</button>`)
    .join("");

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">AI COO, Report Builder &amp; PHC Quality Copilot (<code>/reports/builder · /quality</code>)</h2>
          <p class="card-subtitle">Natural-language Urdu/English operational BI over 9 Report Builder datasets + KP Healthcare Commission &amp; MLC audits.</p>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi-tile"><div class="kpi-label">OPD Revenue Today</div><div class="kpi-value">PKR ${esc(Number(k.opd_revenue_pkr || 0).toLocaleString())}</div><div class="kpi-sub">${esc(k.revenue_breakdown || "")}</div></div>
        <div class="kpi-tile"><div class="kpi-label">IPD Bed Occupancy</div><div class="kpi-value">${esc(k.ipd_occupancy || "-")}</div><div class="kpi-sub">Avg OPD Wait: ${esc(k.avg_opd_wait_min || "-")} min</div></div>
        <div class="kpi-tile"><div class="kpi-label">Pending Panel Claims</div><div class="kpi-value">PKR ${esc(Number(k.pending_claims_pkr || 0).toLocaleString())}</div><div class="kpi-sub">Sehat Card + Zakat</div></div>
        <div class="kpi-tile"><div class="kpi-label">PHC / MLC Readiness</div><div class="kpi-value">${esc(k.phc_readiness_pct || 0)}%</div><div class="kpi-sub">${esc(k.active_mlc_cases || 0)} MLC · ${esc(k.break_the_glass_events_24h || 0)} BTG</div></div>
      </div>
      <table class="data-table" style="margin-bottom:10px;">
        <thead><tr><th>OPD Department</th><th>Tokens</th><th>Avg Wait</th><th>Revenue</th></tr></thead>
        <tbody>${deptRows}</tbody>
      </table>
      <div class="preset-strip">${presets}</div>
      <div class="form-row">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
          <label class="form-label" style="margin:0;">Ask Hospital COO Copilot (English or Roman Urdu)</label>
          <button class="btn-secondary" id="cooMicBtn" type="button" style="padding:3px 9px;font-size:11.5px;">🎙️ Dictate Query</button>
        </div>
        <textarea id="cooQueryInput" rows="3">${esc(state.opsCooBi.queryText)}</textarea>
      </div>
      <button class="btn-primary" id="runCooBiBtn" type="button" style="width:100%;" ${state.loadingByTab.coo_bi ? "disabled" : ""}>
        ${state.loadingByTab.coo_bi ? "⏳ Querying 9 HMS Datasets & RAG..." : "📊 Ask AI COO (MedGemma 2 + RAG)"}
      </button>
    </div>
  `;
}

function renderDummyWorkspacePane(mod) {
  if (mod.id === "opd") {
    return renderDoctorWorkbenchLeftPane();
  }
  if (mod.id === "specialty") {
    return renderSpecialtyWorkspaceLeftPane();
  }
  if (mod.id === "dental") {
    return renderDentalWorkspaceLeftPane();
  }
  if (mod.id === "claims") {
    return renderClaimsWorkspaceLeftPane(mod);
  }
  if (mod.id === "beds_ot") {
    return renderBedsOtWorkspaceLeftPane(mod);
  }
  if (mod.id === "supply") {
    return renderSupplyWorkspaceLeftPane(mod);
  }
  if (mod.id === "hr_roster") {
    return renderHrRosterWorkspaceLeftPane(mod);
  }
  if (mod.id === "coo_bi") {
    return renderCooBiWorkspaceLeftPane(mod);
  }

  const sel = getSelectedCase(mod.id);
  const up = state.uploadsByTab[mod.id];
  const caseCards = mod.cases
    .map((c) => {
      const id = c.patient_mr_no || c.order_id || c.rx_id || c.id;
      const isSelected = (sel?.patient_mr_no || sel?.order_id || sel?.rx_id || sel?.id) === id;
      const title = c.name || c.study_name || c.panel_name || c.patient_name || c.label;
      const sub =
        c.chief_complaint ||
        c.clinical_indication ||
        (c.prescribed_drugs ? `${c.prescribed_drugs.length} prescribed items · eGFR ${c.egfr_ml_min}` : "") ||
        c.spoken_text ||
        "";
      return `
        <div class="case-item ${isSelected ? "selected" : ""}" data-case-id="${esc(id)}">
          <div class="case-item-top">
            <span>${esc(title)}</span>
            <span class="badge ${badgeClass(c.criticality || c.priority || c.status || "routine")}">${esc(id)}</span>
          </div>
          <div class="case-meta">${esc(sub)}</div>
        </div>
      `;
    })
    .join("");

  let detailHtml = "";
  if (mod.id === "radiology" && sel) {
    const radRes = state.lastResultByTab.radiology?.data;
    const boxes = radRes?.bounding_boxes || [];
    const previewBlock =
      up?.file && up.isImage && up.previewUrl && boxes.length
        ? renderBboxStage(up.previewUrl, boxes)
        : up?.file && up.isImage && up.previewUrl
        ? `<img src="${esc(up.previewUrl)}" alt="Uploaded scan preview" style="width:100%;max-height:240px;object-fit:contain;background:#0f172a;border-radius:10px;margin-bottom:10px;" />`
        : renderRadiologySchematic(sel);
    detailHtml = `
      <div style="margin-top:12px;">
        ${previewBlock}
        <div class="output-panel">
          <h4><span>Study Context · ${esc(sel.order_id)}</span><span class="badge ${badgeClass(sel.criticality)}">${esc(sel.priority)}</span></h4>
          <div style="font-size:12.5px;"><strong>Indication:</strong> ${esc(sel.clinical_indication)}<br/><strong>Image Summary:</strong> ${esc(sel.image_summary)}</div>
        </div>
      </div>
    `;
  } else if (mod.id === "lab" && sel) {
    detailHtml = `
      <div style="margin-top:12px;">
        <label class="form-label">Scanned External Lab Slip OCR Text (Editable)</label>
        <textarea id="labOcrInput" class="ocr-box" style="width:100%;min-height:135px;border:none;">${esc(state.inputsByTab.labOcr || sel.raw_ocr_text)}</textarea>
      </div>
    `;
  } else if (mod.id === "pharmacy" && sel) {
    detailHtml = `
      <div class="output-panel" style="margin-top:12px;">
        <h4><span>Pending Prescription · ${esc(sel.rx_id)}</span><span>eGFR ${esc(sel.egfr_ml_min)} mL/min</span></h4>
        <div style="font-size:12.5px;margin-bottom:8px;">
          <strong>Chart Allergies:</strong> <span class="badge badge-critical">${esc(sel.patient_allergies.join("; "))}</span><br/>
          <strong>Active Chronic Meds:</strong> ${esc(sel.active_meds.join(", ") || "None")}
        </div>
        <ul class="output-list">
          ${sel.prescribed_drugs.map((d) => `<li><strong>${esc(d)}</strong></li>`).join("")}
        </ul>
        <div class="form-row" style="margin-top:10px;margin-bottom:0;">
          <label class="form-label">Add Optional Test Drug to Check (e.g. Ibuprofen 400mg BD)</label>
          <input type="text" id="pharmacyExtraInput" value="${esc(state.inputsByTab.pharmacyExtraDrug)}" placeholder="Type drug name to test live allergy/DDI guard..." />
        </div>
      </div>
    `;
  } else if (mod.id === "registration" && sel) {
    detailHtml = `
      <div style="margin-top:12px;">
        <div class="btn-row" style="margin-bottom:8px;">
          <button class="btn-secondary" id="micDictateBtn">🎙️ Dictate (Browser Mic · Urdu / English)</button>
        </div>
        <label class="form-label">Spoken / Mixed Roman Urdu + English Intake Transcript</label>
        <textarea id="registrationInput" rows="4">${esc(state.inputsByTab.registrationText || sel.spoken_text)}</textarea>
      </div>
    `;
  }

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">HMS Clinical Workbench · ${esc(mod.title)}</h2>
          <p class="card-subtitle">TALHA HOSPITAL (Code 111) · Powered by MedGemma 1.5 4B</p>
        </div>
      </div>
      <div class="case-list" id="workspaceCaseList">${caseCards}</div>
      ${detailHtml}
    </div>
  `;
}

function renderFollowUpSection() {
  const threadHtml = state.followUpThread
    .map((turn) => {
      const pts = (turn.key_points || []).length
        ? `<ul class="output-list">${turn.key_points.map((p) => `<li>${esc(p)}</li>`).join("")}</ul>`
        : "";
      const refPill = turn.guideline_reference
        ? `<div class="guideline-pill">📚 Guideline Basis: ${esc(turn.guideline_reference)}</div>`
        : "";
      return `
        <div class="chat-bubble dr"><strong>Dr.Zohaib:</strong> ${esc(turn.question)}</div>
        <div class="chat-bubble ai"><strong>MedGemma 1.5 CPG Copilot:</strong> ${esc(turn.answer)}${pts}${refPill}</div>
      `;
    })
    .join("");

  return `
    <div class="output-panel" style="margin-top:12px;">
      <h4><span>💬 AskCPG Clinical Follow-Up Q&amp;A</span><span class="badge badge-routine">Interactive Guideline Q&amp;A</span></h4>
      <div class="preset-strip" style="margin-bottom:8px;">
        <button class="chip-btn followup-chip" type="button" data-q="What is the first-line clinical practice guideline therapy and target dosing for this patient?">CPG first-line therapy?</button>
        <button class="chip-btn followup-chip" type="button" data-q="What is the safest antibiotic or analgesic alternative given these allergies and kidney function?">Safe drug alternative?</button>
        <button class="chip-btn followup-chip" type="button" data-q="What are the CCU/IPD admission vs safe OPD discharge criteria here?">Admission criteria?</button>
        <button class="chip-btn followup-chip" type="button" data-q="Explain the diagnosis and treatment plan in simple Roman Urdu for the patient family.">Explain in simple Urdu</button>
      </div>
      ${threadHtml ? `<div class="chat-thread">${threadHtml}</div>` : ""}
      <div style="display:flex;gap:8px;">
        <input type="text" id="followUpInput" value="${esc(state.followUpQuestion)}" placeholder="Ask MedGemma about CPG dosing, differentials, or red flags..." />
        <button class="btn-primary" id="sendFollowUpBtn" type="button" ${state.followUpLoading ? "disabled" : ""}>
          ${state.followUpLoading ? "⏳" : "Ask"}
        </button>
      </div>
    </div>
  `;
}

function renderCopilotResult(mod, envelope) {
  const errMsg = state.errorByTab[mod.id];
  const isLoading = Boolean(state.loadingByTab[mod.id]);

  const loadingBanner = isLoading
    ? `<div class="loading-box">⏳ Running live MedGemma 1.5 4B inference on your patient data... Please wait.</div>`
    : "";
  const errBanner = errMsg ? `<div class="upload-error">${esc(errMsg)}</div>` : "";

  const modelLabel = mod.model || "MedGemma 2 (E4B)";
  if (!envelope) {
    return `
      ${loadingBanner}
      ${errBanner}
      <div class="output-panel">
        <h4><span>Ready · ${esc(modelLabel)}</span><span class="badge ${state.visionReady ? "badge-safe" : "badge-urgent"}">${state.visionReady ? "Live Endpoint" : "Connect GPU"}</span></h4>
        <p style="font-size:12.5px;color:var(--text-muted);margin:0;">
          ${
            mod.id === "opd"
              ? "Fill or edit the patient chart on the left (and optionally attach an X-Ray, CT, MRI, or Lab PDF), then click <strong>Ask MedGemma: Full Diagnosis & Treatment Plan</strong>."
              : mod.id === "dental"
              ? "Upload an OPG / Periapical X-Ray / Intraoral photo or enter dental symptoms on the left, then click <strong>🦷 Analyze Dental Case with MedGemma 2</strong>."
              : "Upload a real scan/report above or run the selected hospital case on live MedGemma."
          }
        </p>
      </div>
    `;
  }

  const d = envelope.data || {};
  const engineBadge = d.scan_engine ? `<div class="engine-pill">Engine: ${esc(d.scan_engine)}</div>` : "";
  const renderOpsGrounding = (item) => {
    const tools = (item.simulated_tool_calls || []).length
      ? `<div class="tool-strip">${item.simulated_tool_calls.map((t) => `<span class="tool-pill">🔧 ${esc(t)}</span>`).join("")}</div>`
      : "";
    const rags = (item.rag_sources || []).length
      ? `<div class="rag-box">
          <div style="font-size:11.5px;font-weight:700;color:var(--purple-700);">📚 Grounded in Sehatyar HMS RAG Policies</div>
          ${item.rag_sources.map((r) => `<div class="rag-item"><strong>${esc(r.title)}</strong> <span style="color:var(--text-muted);">(${esc(r.source_ref)})</span></div>`).join("")}
        </div>`
      : "";
    return `${tools}${rags}`;
  };
  let bodyHtml = "";

  if (d.ops_module === "claims") {
    const fin = d.financial_summary || {};
    bodyHtml = `
      <div class="output-panel">
        <h4><span>💳 Claims &amp; Billing Pre-Audit · ${esc(d.claim_id)}</span><span class="badge ${badgeClass(d.claim_status === "READY_TO_SUBMIT" ? "SAFE" : "CRITICAL")}">${esc(d.claim_status)}</span></h4>
        ${engineBadge}
        ${renderOpsGrounding(d)}
        <div class="erp-guard-box">
          <strong>Deterministic PKR Ledger Check (${esc(d.panel_type)}):</strong><br/>
          Gross Bill: <strong>PKR ${esc(Number(fin.gross_total_pkr || 0).toLocaleString())}</strong> ·
          Panel Cap: PKR ${esc(Number(fin.panel_cap_pkr || 0).toLocaleString())} ·
          Covered: <strong>PKR ${esc(Number(fin.panel_covered_pkr || 0).toLocaleString())}</strong> ·
          Patient Co-Pay: <strong>PKR ${esc(Number(fin.patient_copay_pkr || 0).toLocaleString())}</strong>
        </div>
        <p style="font-size:12px;margin:0 0 6px;"><strong>ICD-10 Candidates:</strong> ${(d.icd10_codes || []).map((c) => `<span class="badge badge-low" style="margin-right:4px;">${esc(c)}</span>`).join("")}</p>
        <p style="font-size:12px;margin:6px 0 2px;"><strong>Rejection Risks / Missing Docs:</strong></p>
        <ul class="output-list">${(d.rejection_risks || []).map((r) => `<li><strong>${esc(r)}</strong></li>`).join("")}</ul>
        ${(d.revenue_recovery || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Revenue Recovery Check:</strong></p><ul class="output-list">${d.revenue_recovery.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        <p style="font-size:12px;margin:8px 0 2px;"><strong>Recommended Billing Actions:</strong></p>
        <ul class="output-list">${(d.recommended_actions || []).map((a) => `<li>${esc(a)}</li>`).join("")}</ul>
      </div>
    `;
  } else if (d.ops_module === "beds_ot") {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>🛏️ IPD Bed &amp; OT Plan</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.urgency)}</span></h4>
        ${engineBadge}
        ${renderOpsGrounding(d)}
        <div class="erp-guard-box"><strong>Recommended Target Assignment:</strong> ${esc(d.recommended_ward)}</div>
        <p style="font-size:12px;margin:6px 0 2px;"><strong>Bed Allocation &amp; Step-Down Plan:</strong></p>
        <ul class="output-list">${(d.bed_allocation_plan || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
        ${(d.ot_schedule_plan || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>6-Room OT Schedule Coordination:</strong></p><ul class="output-list">${d.ot_schedule_plan.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.who_safety_checks || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>WHO Surgical Safety Pre-Audit:</strong></p><ul class="output-list">${d.who_safety_checks.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
      </div>
    `;
  } else if (d.ops_module === "supply") {
    const po = d.po_summary || {};
    bodyHtml = `
      <div class="output-panel">
        <h4><span>📦 Supply, Blood Bank &amp; BioMed Plan</span><span class="badge ${badgeClass(d.priority_level)}">${esc(d.priority_level)}</span></h4>
        ${engineBadge}
        ${renderOpsGrounding(d)}
        <div class="erp-guard-box">
          <strong>Deterministic Draft PO Summary (${esc((po.po_line_items || []).length)} low-stock items):</strong>
          Total Draft PO Value = <strong>PKR ${esc(Number(po.draft_po_total_pkr || 0).toLocaleString())}</strong>
        </div>
        ${(d.therapeutic_substitutions || []).length ? `<p style="font-size:12px;margin:6px 0 2px;"><strong>Therapeutic Substitutions:</strong></p><ul class="output-list">${d.therapeutic_substitutions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.blood_bank_actions || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>🩸 Blood Bank 8×5 Actions:</strong></p><ul class="output-list">${d.blood_bank_actions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.biomed_actions || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>🔧 BioMed Maintenance Escalation:</strong></p><ul class="output-list">${d.biomed_actions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        <p style="font-size:12px;margin:8px 0 2px;"><strong>Recommended Procurement Actions:</strong></p>
        <ul class="output-list">${(d.recommended_actions || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
      </div>
    `;
  } else if (d.ops_module === "hr_roster") {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>👥 HR License Gate, Roster &amp; Payroll Pre-Audit</span><span class="badge ${badgeClass(d.compliance_status === "COMPLIANT" ? "SAFE" : "CRITICAL")}">${esc(d.compliance_status)}</span></h4>
        ${engineBadge}
        ${renderOpsGrounding(d)}
        <div class="erp-guard-box">
          <strong>Deterministic Compliance Gate:</strong>
          ${(d.hard_blocks || []).length ? `<ul class="output-list" style="margin-top:4px;color:var(--red-700);">${d.hard_blocks.map((b) => `<li><strong>${esc(b)}</strong></li>`).join("")}</ul>` : "<span>0 expired license blocks</span>"}
          <div style="margin-top:4px;">Flagged Payroll Variance Hold: <strong>PKR ${esc(Number(d.payroll_variance_pkr || 0).toLocaleString())}</strong></div>
        </div>
        <p style="font-size:12px;margin:6px 0 2px;"><strong>Proposed Safe Roster Adjustments:</strong></p>
        <ul class="output-list">${(d.proposed_roster_changes || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
        ${(d.payroll_audit_notes || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Payroll Audit Holds:</strong></p><ul class="output-list">${d.payroll_audit_notes.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.hr_notices || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>HR Renewal Notices:</strong></p><ul class="output-list">${d.hr_notices.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
      </div>
    `;
  } else if (d.ops_module === "coo_bi") {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>📊 AI COO &amp; PHC Executive Brief</span><span class="badge badge-low">9 Datasets + 22-Ch Manual RAG</span></h4>
        ${engineBadge}
        ${renderOpsGrounding(d)}
        <div class="note-box">${esc(d.executive_answer)}</div>
        ${d.urdu_summary ? `<strong style="font-size:12px;display:block;margin-bottom:4px;">Executive Summary (Roman Urdu / اردو):</strong><div class="urdu-box">${esc(d.urdu_summary)}</div>` : ""}
        ${(d.bottlenecks || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Operational Bottlenecks:</strong></p><ul class="output-list">${d.bottlenecks.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.phc_compliance_actions || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>PHC Quality &amp; MLC / Break-the-Glass Audit:</strong></p><ul class="output-list">${d.phc_compliance_actions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(d.prioritized_actions || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Prioritized 48h Actions:</strong></p><ul class="output-list">${d.prioritized_actions.map((x) => `<li><strong>${esc(x)}</strong></li>`).join("")}</ul>` : ""}
      </div>
    `;
  } else if (d.specialty === "dental") {
    const dentDiffs = (d.differential_diagnoses || [])
      .map(
        (dx) => `
        <div class="dx-card">
          <div class="dx-card-top"><strong>${esc(dx.condition)}</strong><span class="badge ${badgeClass(dx.likelihood)}">${esc(dx.likelihood)}</span></div>
          <div>${esc(dx.reasoning)}</div>
        </div>`
      )
      .join("");
    const regionChips = (d.affected_regions || []).length
      ? `<div style="margin:6px 0 8px;">${d.affected_regions.map((r) => `<span class="badge badge-low" style="margin-right:4px;margin-bottom:4px;">🦷 ${esc(r)}</span>`).join("")}</div>`
      : "";
    const allergyAlerts = (d.allergy_alerts || []).length
      ? `<div class="alert-card contraindicated" style="margin-top:8px;"><strong>⚠️ Dental Allergy &amp; Antibiotic Guard</strong><ul class="output-list" style="margin-top:4px;">${d.allergy_alerts.map((a) => `<li><strong>${esc(a)}</strong></li>`).join("")}</ul></div>`
      : "";

    bodyHtml = `
      <div class="output-panel">
        <h4><span>🦷 MedGemma 2 Dental Diagnostic Assessment</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.urgency)}</span></h4>
        ${engineBadge}
        <div style="font-size:11.5px;color:var(--purple-700);margin-bottom:6px;">
          <strong>Model:</strong> <code>${esc(d.routed_model || "google/medgemma-2-E4B-it")}</code> · Study: ${esc(d.image_type?.toUpperCase())} (${esc(d.filename)})
        </div>
        ${regionChips}
        <strong style="font-size:12px;">Key Dental Findings:</strong>
        <ul class="output-list">${(d.dental_findings || []).map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        ${dentDiffs ? `<p style="font-size:12px;margin:8px 0 4px;"><strong>Dental Differential Diagnoses:</strong></p>${dentDiffs}` : ""}
        ${allergyAlerts}
        ${(d.recommended_management || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Recommended Dental Management:</strong></p><ul class="output-list">${d.recommended_management.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>` : ""}
        ${d.patient_advice_en ? `<p style="font-size:12.5px;margin:8px 0 0;"><strong>Patient Advice:</strong> ${esc(d.patient_advice_en)}</p>` : ""}
      </div>
    `;
  } else if (d.specialty === "ophthalmology") {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>👁️ Ophthalmology Fundus Screening</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.dr_grade)}</span></h4>
        ${engineBadge}
        <div style="margin-bottom:6px;"><span class="badge ${badgeClass(d.urgency)}">Action: ${esc(d.urgency)}</span></div>
        <strong style="font-size:12px;">Retinal Findings (${esc(d.filename)}):</strong>
        <ul class="output-list">${(d.fundus_findings || []).map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        <p style="font-size:12.5px;margin-top:8px;"><strong>Clinical Impression:</strong> ${esc(d.clinical_impression)}</p>
        <p style="font-size:12px;color:var(--text-muted);"><strong>Follow-up:</strong> ${esc(d.recommended_followup)}</p>
        ${d.patient_advice_en ? `<p style="font-size:12.5px;"><strong>Patient Advice:</strong> ${esc(d.patient_advice_en)}</p>` : ""}
        ${d.patient_advice_urdu ? `<div class="urdu-box">${esc(d.patient_advice_urdu)}</div>` : ""}
      </div>
    `;
  } else if (d.specialty === "dermatology") {
    const dermDiffs = (d.differential_diagnoses || [])
      .map(
        (dx) => `
        <div class="dx-card">
          <div class="dx-card-top"><strong>${esc(dx.condition)}</strong><span class="badge ${badgeClass(dx.likelihood)}">${esc(dx.likelihood)}</span></div>
          <div>${esc(dx.reasoning)}</div>
        </div>`
      )
      .join("");
    bodyHtml = `
      <div class="output-panel">
        <h4><span>🩹 Dermatology Visual Assessment</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.urgency)}</span></h4>
        ${engineBadge}
        <p style="font-size:12.5px;margin-top:0;"><strong>Morphology (${esc(d.filename)}):</strong> ${esc(d.morphology_description)}</p>
        ${dermDiffs}
        ${(d.red_flags || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Red Flags:</strong></p><ul class="output-list">${d.red_flags.map((r) => `<li><strong>${esc(r)}</strong></li>`).join("")}</ul>` : ""}
        ${(d.recommended_management || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Management Plan:</strong></p><ul class="output-list">${d.recommended_management.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>` : ""}
        ${d.patient_advice_en ? `<p style="font-size:12.5px;margin-top:8px;"><strong>Patient Advice:</strong> ${esc(d.patient_advice_en)}</p>` : ""}
        ${d.patient_advice_urdu ? `<div class="urdu-box">${esc(d.patient_advice_urdu)}</div>` : ""}
      </div>
    `;
  } else if (d.differential_diagnoses !== undefined) {
    const dxCards = (d.differential_diagnoses || [])
      .map(
        (dx) => `
        <div class="dx-card">
          <div class="dx-card-top">
            <strong>${esc(dx.condition)}</strong>
            <span class="badge ${badgeClass(dx.likelihood)}">${esc(dx.likelihood)}</span>
          </div>
          <div>${esc(dx.reasoning)}</div>
        </div>`
      )
      .join("");

    const medAlerts = (d.medication_allergy_alerts || []).length
      ? `<div class="output-panel">
          <h4><span>⚠️ Medication &amp; Allergy Safety Check</span></h4>
          <ul class="output-list">${d.medication_allergy_alerts.map((a) => `<li><strong>${esc(a)}</strong></li>`).join("")}</ul>
        </div>`
      : "";

    const attachedBlock = d.attached_document_findings
      ? `<div class="output-panel">
          <h4><span>📎 Attached Scan / Report Findings</span></h4>
          <div style="font-size:12.5px;">${esc(d.attached_document_findings)}</div>
        </div>`
      : "";

    const counselingBlock =
      d.patient_counseling_en || d.patient_counseling_urdu
        ? `<div class="output-panel">
            <h4><span>🗣️ Patient Counseling (EN + اردو)</span></h4>
            ${d.patient_counseling_en ? `<p style="font-size:12.5px;margin-top:0;">${esc(d.patient_counseling_en)}</p>` : ""}
            ${d.patient_counseling_urdu ? `<div class="urdu-box">${esc(d.patient_counseling_urdu)}</div>` : ""}
          </div>`
        : "";

    const ctx = d.extracted_chart_context || {
      patient_label: d.patient_name || "",
      vitals_summary: `BP ${state.doctorChart.bp || "-"} | HR ${state.doctorChart.hr || "-"} | SpO2 ${state.doctorChart.spo2 || "-"}`,
      allergies: state.doctorChart.allergies || "NKDA",
      key_labs: state.doctorChart.lab_notes || "None entered",
    };
    const extractedStrip = `
      <div class="chart-extract-strip">
        <div class="chart-extract-title">📥 Extracted from Sehatyar HMS Doctor Dashboard</div>
        <div class="chart-extract-chips">
          <span class="extract-chip"><strong>Patient:</strong> ${esc(ctx.patient_label)}</span>
          <span class="extract-chip"><strong>Vitals:</strong> ${esc(ctx.vitals_summary)}</span>
          <span class="extract-chip ${ctx.allergies && ctx.allergies.toUpperCase() !== "NKDA" ? "allergy" : ""}"><strong>Allergies:</strong> ${esc(ctx.allergies)}</span>
          ${ctx.key_labs && ctx.key_labs !== "Pending" ? `<span class="extract-chip"><strong>Labs:</strong> ${esc(ctx.key_labs)}</span>` : ""}
        </div>
      </div>
    `;

    bodyHtml = `
      ${engineBadge}
      ${extractedStrip}
      <div class="output-panel">
        <h4><span>Triage Assessment · ${esc(d.patient_name || "")}</span><span class="badge ${badgeClass(d.triage_risk)}">Risk: ${esc(d.triage_risk)}</span></h4>
        <ul class="output-list">${(d.red_flags || []).map((r) => `<li><strong>${esc(r)}</strong></li>`).join("")}</ul>
      </div>
      <div class="output-panel">
        <h4><span>Ranked Differential Diagnoses</span></h4>
        ${dxCards || `<div class="note-box">${esc(d.raw_medgemma_text || "")}</div>`}
      </div>
      ${attachedBlock}
      ${
        (d.recommended_workup || []).length
          ? `<div class="output-panel"><h4><span>Guideline-Based Diagnostic Workup</span></h4><ul class="output-list">${d.recommended_workup.map((w) => `<li>${esc(w)}</li>`).join("")}</ul></div>`
          : ""
      }
      ${
        (d.treatment_plan || []).length
          ? `<div class="output-panel"><h4><span>Clinical Practice Guideline (CPG) Management Plan</span></h4><ul class="output-list">${d.treatment_plan.map((t) => `<li>${esc(t)}</li>`).join("")}</ul></div>`
          : ""
      }
      ${medAlerts}
      ${counselingBlock}
      ${renderFollowUpSection()}
    `;
  } else if (d.brief_bullets) {
    bodyHtml = `
      ${engineBadge}
      <div class="output-panel">
        <h4><span>Pre-Consult Longitudinal Brief</span><span class="badge ${badgeClass(d.risk_level)}">Risk: ${esc(d.risk_level)}</span></h4>
        <ul class="output-list">${d.brief_bullets.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
      </div>
      <div class="output-panel">
        <h4><span>Active Red Flags</span></h4>
        <ul class="output-list">${(d.red_flags || []).map((r) => `<li><strong>${esc(r)}</strong></li>`).join("")}</ul>
      </div>
      <div class="output-panel">
        <h4><span>Suggested Workup</span></h4>
        <ul class="output-list">${(d.suggested_workup || []).map((w) => `<li>${esc(w)}</li>`).join("")}</ul>
      </div>
    `;
  } else if (d.clinical_takeaway_for_dr !== undefined) {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>External OPD Document Scan · ${esc(d.document_type)}</span><span class="badge ${badgeClass(d.risk_level)}">Risk: ${esc(d.risk_level)}</span></h4>
        ${engineBadge}
        <p style="font-size:12.5px;margin-top:0;"><strong>Takeaway for Dr.Zohaib:</strong> ${esc(d.clinical_takeaway_for_dr)}</p>
        <strong style="font-size:12px;">Key Findings (${esc(d.filename || "")}):</strong>
        <ul class="output-list">${(d.key_findings || []).map((k) => `<li>${esc(k)}</li>`).join("")}</ul>
        ${
          (d.abnormal_values || []).length
            ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Abnormal Values:</strong></p><ul class="output-list">${d.abnormal_values.map((v) => `<li><strong>${esc(v)}</strong></li>`).join("")}</ul>`
            : ""
        }
      </div>
    `;
  } else if (d.soap) {
    bodyHtml = `
      ${engineBadge}
      <div class="output-panel">
        <h4><span>Structured SOAP Draft</span><span class="badge badge-moderate">Editable Draft</span></h4>
        <div style="font-size:12.5px;line-height:1.55;">
          <p><strong>S:</strong> ${esc(d.soap.subjective)}</p>
          <p><strong>O:</strong> ${esc(d.soap.objective)}</p>
          <p><strong>A:</strong> ${esc(d.soap.assessment)}</p>
          <p><strong>P:</strong></p>
          <ul class="output-list">${(d.soap.plan || []).map((p) => `<li>${esc(p)}</li>`).join("")}</ul>
          <p style="margin-top:8px;"><strong>ICD-10 Candidates:</strong> ${(d.icd10_candidates || []).map((c) => `<span class="badge badge-low" style="margin-right:4px;">${esc(c)}</span>`).join("")}</p>
        </div>
      </div>
    `;
  } else if (d.progression_status !== undefined) {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>Longitudinal Scan Comparison</span><span class="badge ${badgeClass(d.progression_status === "WORSENED" || d.progression_status === "NEW_FINDING" ? "CRITICAL" : d.progression_status === "IMPROVED" ? "SAFE" : "ROUTINE")}">${esc(d.progression_status)}</span></h4>
        ${engineBadge}
        <p style="font-size:12.5px;margin-top:0;"><strong>Prior (${esc(d.prior_filename)}):</strong> ${esc(d.prior_summary)}</p>
        <p style="font-size:12.5px;"><strong>Current (${esc(d.current_filename)}):</strong> ${esc(d.current_summary)}</p>
        <strong style="font-size:12px;">Interval Changes:</strong>
        <ul class="output-list">${(d.interval_changes || []).map((c) => `<li>${esc(c)}</li>`).join("")}</ul>
        <p style="font-size:12.5px;margin-top:8px;"><strong>Impression:</strong> ${esc(d.clinical_impression)}</p>
        <p style="font-size:12px;color:var(--text-muted);margin:0;"><strong>Recommended Action:</strong> ${esc(d.recommended_action)}</p>
      </div>
    `;
  } else if (d.specialty === "ophthalmology") {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>👁️ Ophthalmology Fundus Screening</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.dr_grade)}</span></h4>
        ${engineBadge}
        <div style="margin-bottom:6px;"><span class="badge ${badgeClass(d.urgency)}">Action: ${esc(d.urgency)}</span></div>
        <strong style="font-size:12px;">Retinal Findings (${esc(d.filename)}):</strong>
        <ul class="output-list">${(d.fundus_findings || []).map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        <p style="font-size:12.5px;margin-top:8px;"><strong>Clinical Impression:</strong> ${esc(d.clinical_impression)}</p>
        <p style="font-size:12px;color:var(--text-muted);"><strong>Follow-up:</strong> ${esc(d.recommended_followup)}</p>
        ${d.patient_advice_en ? `<p style="font-size:12.5px;"><strong>Patient Advice:</strong> ${esc(d.patient_advice_en)}</p>` : ""}
        ${d.patient_advice_urdu ? `<div class="urdu-box">${esc(d.patient_advice_urdu)}</div>` : ""}
      </div>
    `;
  } else if (d.specialty === "dermatology") {
    const dermDiffs = (d.differential_diagnoses || [])
      .map(
        (dx) => `
        <div class="dx-card">
          <div class="dx-card-top"><strong>${esc(dx.condition)}</strong><span class="badge ${badgeClass(dx.likelihood)}">${esc(dx.likelihood)}</span></div>
          <div>${esc(dx.reasoning)}</div>
        </div>`
      )
      .join("");
    bodyHtml = `
      <div class="output-panel">
        <h4><span>🩹 Dermatology Visual Assessment</span><span class="badge ${badgeClass(d.urgency)}">${esc(d.urgency)}</span></h4>
        ${engineBadge}
        <p style="font-size:12.5px;margin-top:0;"><strong>Morphology (${esc(d.filename)}):</strong> ${esc(d.morphology_description)}</p>
        ${dermDiffs}
        ${(d.red_flags || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Red Flags:</strong></p><ul class="output-list">${d.red_flags.map((r) => `<li><strong>${esc(r)}</strong></li>`).join("")}</ul>` : ""}
        ${(d.recommended_management || []).length ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Management Plan:</strong></p><ul class="output-list">${d.recommended_management.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>` : ""}
        ${d.patient_advice_en ? `<p style="font-size:12.5px;margin-top:8px;"><strong>Patient Advice:</strong> ${esc(d.patient_advice_en)}</p>` : ""}
        ${d.patient_advice_urdu ? `<div class="urdu-box">${esc(d.patient_advice_urdu)}</div>` : ""}
      </div>
    `;
  } else if (d.findings) {
    const up = state.uploadsByTab.radiology;
    const bboxHtml =
      (d.bounding_boxes || []).length && up?.previewUrl
        ? renderBboxStage(up.previewUrl, d.bounding_boxes)
        : "";
    const bboxLegend = (d.bounding_boxes || []).length
      ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>🎯 Localized Anatomical Regions:</strong></p>
         <ul class="output-list">${d.bounding_boxes.map((b) => `<li><span class="badge ${badgeClass(b.status)}">${esc(b.status)}</span> <strong>${esc(b.label)}</strong> (${esc(b.box_2d.join(", "))}) — ${esc(b.note)}</li>`).join("")}</ul>`
      : "";
    const volBadge = d.slice_count
      ? `<div style="margin-bottom:6px;"><span class="badge badge-low">🧊 Multi-Slice Volume: ${esc(d.slice_count)} Slices · ${esc(d.modality || "")} (${esc(d.anatomy_region || "")})</span></div>`
      : "";
    const corrBlock = (d.doctor_questions_to_correlate || []).length
      ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>🩺 Questions to Correlate Clinically:</strong></p><ul class="output-list">${d.doctor_questions_to_correlate.map((q) => `<li>${esc(q)}</li>`).join("")}</ul>`
      : "";
    bodyHtml = `
      <div class="output-panel">
        <h4><span>${esc(d.study_name)} · AI Preliminary Read</span><span class="badge ${badgeClass(d.criticality)}">${esc(d.criticality)}</span></h4>
        ${engineBadge}
        ${volBadge}
        ${bboxHtml}
        <ul class="output-list">${d.findings.map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        ${bboxLegend}
        <p style="font-size:12.5px;margin-top:8px;"><strong>Impression:</strong> ${esc(d.impression)}</p>
        <p style="font-size:12px;color:var(--text-muted);margin:0;"><strong>Follow-up:</strong> ${esc(d.recommended_followup)}</p>
        ${corrBlock}
      </div>
    `;
  } else if (d.extracted_tests) {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>${esc(d.panel_name || "Extracted Lab Results")}</span><span class="badge ${badgeClass(d.critical_alerts?.length ? "CRITICAL" : "NORMAL")}">${esc(d.extracted_tests.length)} Analytes</span></h4>
        ${engineBadge}
        ${
          d.extracted_tests.length
            ? `<table class="data-table">
                <thead><tr><th>Test</th><th>Value</th><th>Ref</th><th>Flag</th></tr></thead>
                <tbody>
                  ${d.extracted_tests
                    .map(
                      (t) => `
                    <tr>
                      <td>${esc(t.name)}</td>
                      <td><strong>${esc(t.value)}</strong> ${esc(t.unit)}</td>
                      <td>${esc(t.ref_range)}</td>
                      <td><span class="badge ${badgeClass(t.flag)}">${esc(t.flag)}</span></td>
                    </tr>`
                    )
                    .join("")}
                </tbody>
              </table>`
            : ""
        }
        ${
          (d.critical_alerts || []).length
            ? `<ul class="output-list" style="margin-top:8px;">${d.critical_alerts.map((a) => `<li><strong>${esc(a)}</strong></li>`).join("")}</ul>`
            : ""
        }
        ${d.clinical_summary ? `<p style="font-size:12.5px;margin:8px 0 0;"><strong>Clinical Summary:</strong> ${esc(d.clinical_summary)}</p>` : ""}
        ${
          (d.followup_actions || []).length
            ? `<p style="font-size:12px;margin:8px 0 2px;"><strong>Recommended Follow-Up:</strong></p><ul class="output-list">${d.followup_actions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`
            : ""
        }
      </div>
    `;
  } else if (d.alerts !== undefined) {
    const alertsHtml = d.alerts.length
      ? d.alerts
          .map(
            (a) => `
          <div class="alert-card ${esc(a.severity).toLowerCase()}">
            <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
              <strong>${esc(a.drug)}</strong>
              <span class="badge ${badgeClass(a.severity)}">${esc(a.severity)}</span>
            </div>
            <div>${esc(a.reason)}</div>
            <div style="margin-top:4px;color:#065f46;"><strong>Suggested Alternative:</strong> ${esc(a.suggested_alternative)}</div>
          </div>`
          )
          .join("")
      : `<div class="badge badge-safe">No Allergy, DDI, or Renal Dose Contraindications Detected</div>`;

    const pharmBullets = (d.pharmacology_bullets || []).length
      ? `<ul class="output-list" style="margin-top:6px;">${d.pharmacology_bullets.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>`
      : d.medgemma_clinical_note
      ? `<p style="font-size:12.5px;margin:8px 0 0;"><strong>MedGemma Pharmacology Note:</strong> ${esc(d.medgemma_clinical_note)}</p>`
      : "";

    bodyHtml = `
      <div class="output-panel">
        <h4><span>Pharmacy Clinical Safety Check</span><span class="badge ${badgeClass(d.overall_status)}">${esc(d.overall_status)}</span></h4>
        ${engineBadge}
        ${alertsHtml}
        ${pharmBullets}
      </div>
    `;
  } else if (d.english_note !== undefined) {
    bodyHtml = `
      <div class="output-panel">
        <h4><span>Structured Bilingual Intake</span><span class="badge ${badgeClass(d.suggested_priority)}">${esc(d.suggested_department)} · ${esc(d.suggested_priority)}</span></h4>
        ${engineBadge}
        <p style="font-size:12px;margin:0 0 6px;">
          <strong>Detected Allergies:</strong> ${(d.detected_allergies || []).map((a) => `<span class="badge ${a.toLowerCase().includes("penicillin") || a.toLowerCase().includes("sulfa") ? "badge-critical" : "badge-safe"}" style="margin-right:4px;">${esc(a)}</span>`).join("")}
        </p>
        <strong style="font-size:12px;">English Clinical Intake Note:</strong>
        <div class="note-box">${esc(d.english_note)}</div>
        <strong style="font-size:12px;display:block;margin-bottom:4px;">Urdu Clinical Note (اردو):</strong>
        <div class="urdu-box">${esc(d.urdu_note)}</div>
      </div>
    `;
  }

  const isMgmt = mod.group === "management";
  const signed = envelope._signed_off;
  const chosenDecision = envelope._decision || "approved";
  const signLabel = signed
    ? chosenDecision === "flagged"
      ? "⚑ Held / Flagged by Admin (Not Posted)"
      : chosenDecision === "modified"
      ? "✎ Modified & Approved to Sehatyar HMS"
      : isMgmt
      ? "✅ Draft Approved & Logged to HMS Audit"
      : "✅ Agreed & Signed Off by Dr.Zohaib"
    : isMgmt
    ? "✓ Approve Draft & Log to HMS Audit"
    : "✓ Submit Clinician Evaluation (Dr.Zohaib)";

  return `
    ${loadingBanner}
    ${errBanner}
    ${bodyHtml}
    <div class="eval-card">
      <div class="eval-title">
        <span>${isMgmt ? "🛡️ Draft Approval Gate (Admin / MS · RBAC Logged)" : "🩺 AI Response Evaluation by Dr.Zohaib"}</span>
        <code>${esc(envelope.audit_event_id)}</code>
      </div>
      <div class="eval-choices">
        <button type="button" class="eval-pill ${chosenDecision === "approved" ? "active-approved" : ""}" data-eval-decision="approved" ${signed ? "disabled" : ""}>✅ ${isMgmt ? "Approve & Post Draft" : "Agree & Sign Off"}</button>
        <button type="button" class="eval-pill ${chosenDecision === "modified" ? "active-modified" : ""}" data-eval-decision="modified" ${signed ? "disabled" : ""}>✎ ${isMgmt ? "Modify & Approve" : "Agree with Modification"}</button>
        <button type="button" class="eval-pill ${chosenDecision === "flagged" ? "active-flagged" : ""}" data-eval-decision="flagged" ${signed ? "disabled" : ""}>⚑ ${isMgmt ? "Hold / Flag" : "Flag Discrepancy"}</button>
      </div>
      <div class="form-row" style="margin-bottom:8px;">
        <textarea id="signOffNoteInput" rows="2" placeholder="${isMgmt ? "Optional Admin/Finance/MS override comment before committing to HMS..." : "Optional clinician commentary or chart edit before saving to Sehatyar HMS..."}" ${signed ? "disabled" : ""}>${esc(envelope._edited_summary || "")}</textarea>
      </div>
      <button class="btn-signoff" id="signOffBtn" ${signed ? "disabled" : ""}>${signLabel}</button>
    </div>
  `;
}

function renderCopilotPanel(mod) {
  const isMgmt = mod.group === "management";
  const sel = getSelectedCase(mod.id);
  const optionsHtml = mod.cases
    .map((c) => {
      const id = c.claim_id || c.patient_mr_no || c.order_id || c.rx_id || c.id;
      const label = c.name ? `${id} · ${c.name} (${c.age}${c.gender?.[0] || ""})` : `${id} · ${c.study_name || c.panel_name || c.patient_name || c.label}`;
      const selectedAttr = (sel?.claim_id || sel?.patient_mr_no || sel?.order_id || sel?.rx_id || sel?.id) === id ? "selected" : "";
      return `<option value="${esc(id)}" ${selectedAttr}>${esc(label)}</option>`;
    })
    .join("");

  let controlsHtml = "";
  let uploadHtml = "";
  const isBusy = Boolean(state.loadingByTab[mod.id]);

  if (mod.id === "opd" && state.viewMode === "overlay") {
    controlsHtml = `
      <div class="form-row">
        <label class="form-label">Active Hospital Case</label>
        <select id="copilotCaseSelect">${optionsHtml}</select>
      </div>
      <div class="form-row">
        <label class="form-label">Doctor Roman Urdu / English Voice Dictation</label>
        <textarea id="opdDictationInput" rows="3">${esc(state.inputsByTab.opdDictation || sel?.sample_dictation || "")}</textarea>
      </div>
      <div class="btn-row">
        <button class="btn-primary" id="runPrimaryBtn" ${isBusy ? "disabled" : ""}>✨ Generate Pre-Consult Brief</button>
        <button class="btn-accent" id="runSecondaryBtn" ${isBusy ? "disabled" : ""}>🎙️ Dictate → Structure SOAP</button>
      </div>
    `;
  } else if (mod.id === "radiology") {
    uploadHtml = renderUploadSection("radiology");
    controlsHtml = `
      <div class="form-row">
        <label class="form-label">Active Hospital Case</label>
        <select id="copilotCaseSelect">${optionsHtml}</select>
      </div>
      <div class="btn-row">
        <button class="btn-primary" id="runPrimaryBtn" ${isBusy ? "disabled" : ""}>✨ Run Worklist Study with MedGemma (${esc(sel?.order_id || "")})</button>
      </div>
    `;
  } else if (mod.id === "lab") {
    uploadHtml = renderUploadSection("lab");
    controlsHtml = `
      <div class="form-row">
        <label class="form-label">Active Hospital Case</label>
        <select id="copilotCaseSelect">${optionsHtml}</select>
      </div>
      <div class="btn-row">
        <button class="btn-primary" id="runPrimaryBtn" ${isBusy ? "disabled" : ""}>✨ Run Lab Panel with MedGemma (${esc(sel?.order_id || "")})</button>
      </div>
    `;
  } else if (mod.id === "pharmacy" || mod.id === "registration") {
    controlsHtml = `
      <div class="form-row">
        <label class="form-label">Active Hospital Case</label>
        <select id="copilotCaseSelect">${optionsHtml}</select>
      </div>
      <div class="btn-row">
        <button class="btn-primary" id="runPrimaryBtn" ${isBusy ? "disabled" : ""}>
          ${mod.id === "pharmacy" ? "✨ Run MedGemma Allergy & DDI Check" : "✨ Structure Urdu / English Intake with MedGemma"}
        </button>
      </div>
    `;
  }

  const copilotHeading = isMgmt ? "MedGemma 2 Hospital Ops Copilot" : "MedGemma 2 Clinical Copilot";
  const bannerHtml = isMgmt
    ? `<strong>Draft — Manager / Admin Approval Required.</strong> MedGemma 2 + Hospital RAG proposes actions from <code>${esc(mod.model)}</code>; deterministic PKR/RBAC rules enforce ledger &amp; license gates.`
    : `<strong>AI Draft — Clinician Verification Required.</strong> All outputs come from <code>${esc(mod.model)}</code>; verify before saving to chart.`;
  return `
    <div class="card copilot-card">
      <div class="card-header">
        <div>
          <h3 class="card-title">${esc(copilotHeading)}</h3>
          <p class="card-subtitle">${esc(mod.model)} · ${isMgmt ? "Agentic RAG + Tool Calling" : "Live Decision Support"}</p>
        </div>
      </div>
      <div class="safety-banner">
        ${bannerHtml}
      </div>
      ${uploadHtml}
      ${controlsHtml}
      ${renderCopilotResult(mod, state.lastResultByTab[mod.id])}
    </div>
  `;
}

function renderAuditView() {
  const rows = state.auditEvents
    .map(
      (ev) => `
      <tr>
        <td><code>${esc(ev.audit_event_id)}</code></td>
        <td>${esc(new Date(ev.timestamp).toLocaleTimeString())}</td>
        <td>${esc(ev.staff_user)}<br/><small style="color:var(--text-muted);">${esc(ev.role)}</small></td>
        <td>${esc(ev.module)}</td>
        <td><code>${esc(ev.patient_mr_no)}</code></td>
        <td>${esc(ev.summary)}</td>
        <td>
          ${
            ev.signed_off
              ? ev.decision === "flagged"
                ? `<span class="badge badge-critical">Discrepancy Flagged (${esc(ev.signed_by)})</span>`
                : ev.decision === "modified"
                ? `<span class="badge badge-moderate">Modified (${esc(ev.signed_by)})</span>`
                : `<span class="badge badge-signed">Approved (${esc(ev.signed_by)})</span>`
              : `<span class="badge badge-urgent">Pending Sign-Off</span>`
          }
        </td>
      </tr>`
    )
    .join("");

  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">HMS Clinical AI Audit Trail (<code>/admin?tab=audit</code>)</h2>
          <p class="card-subtitle">Immutable log for TALHA HOSPITAL (Hospital Code 111) · Every MedGemma consultation, uploaded scan, and sign-off is tracked.</p>
        </div>
        <button class="btn-secondary" id="refreshAuditBtn">Refresh Log</button>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Event ID</th>
            <th>Time</th>
            <th>Staff User</th>
            <th>Module</th>
            <th>Patient MR</th>
            <th>Action Summary</th>
            <th>Clinician Gate</th>
          </tr>
        </thead>
        <tbody>
          ${
            rows ||
            `<tr><td colspan="7" style="text-align:center;color:var(--text-muted);padding:24px;">No MedGemma events yet — run a consultation or scan a document to watch live audit entries appear here.</td></tr>`
          }
        </tbody>
      </table>
    </div>
  `;
}

function render() {
  document.querySelectorAll(".nav-pill").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === state.activeTab);
  });

  document.querySelectorAll("#viewToggleGroup .toggle-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.mode === state.viewMode);
  });

  const body = document.getElementById("workspaceBody");
  const routePill = document.getElementById("activeRoutePill");
  const toggleGroup = document.getElementById("viewToggleGroup");

  if (state.activeTab === "audit") {
    routePill.textContent = "/admin?tab=audit";
    toggleGroup.style.display = "none";
    body.innerHTML = renderAuditView();
    bindEvents();
    return;
  }

  const mod = getModule(state.activeTab);
  if (!mod) return;
  const isMgmt = mod.group === "management";
  toggleGroup.style.display = isMgmt ? "none" : "inline-flex";
  routePill.textContent = mod.route;

  const leftPane = !isMgmt && state.viewMode === "overlay" ? renderScreenshotPane(mod) : renderDummyWorkspacePane(mod);
  const rightPane = renderCopilotPanel(mod);
  body.innerHTML = `<div class="split-grid">${leftPane}${rightPane}</div>`;
  bindEvents();
}

function syncDoctorChartFromInputs() {
  const map = {
    dcPatientName: "patient_name",
    dcAge: "age",
    dcGender: "gender",
    dcBp: "bp",
    dcHr: "hr",
    dcSpo2: "spo2",
    dcTemp: "temp",
    dcWeight: "weight_kg",
    dcComplaint: "chief_complaint",
    dcHistory: "history",
    dcAllergies: "allergies",
    dcMeds: "current_meds",
    dcExam: "physical_exam",
    dcLabNotes: "lab_notes",
  };
  for (const [elId, key] of Object.entries(map)) {
    const el = document.getElementById(elId);
    if (el) state.doctorChart[key] = el.value;
  }
}

async function runDoctorConsult() {
  syncDoctorChartFromInputs();
  const dc = state.doctorChart;
  if (!dc.chief_complaint.trim()) {
    state.errorByTab.opd = "Please enter the patient's Chief Complaint / symptoms before asking MedGemma.";
    render();
    return;
  }

  state.errorByTab.opd = "";
  state.loadingByTab.opd = true;
  render();

  try {
    const fd = new FormData();
    fd.append("patient_name", dc.patient_name || "Patient");
    fd.append("age", dc.age || "Unknown");
    fd.append("gender", dc.gender || "Male");
    fd.append("patient_mr_no", dc.patient_mr_no || "MR-111-NEW");
    fd.append("bp", dc.bp || "Not recorded");
    fd.append("hr", dc.hr || "Not recorded");
    fd.append("spo2", dc.spo2 || "Not recorded");
    fd.append("temp", dc.temp || "Not recorded");
    fd.append("weight_kg", dc.weight_kg || "Not recorded");
    fd.append("chief_complaint", dc.chief_complaint);
    fd.append("history", dc.history);
    fd.append("allergies", dc.allergies);
    fd.append("current_meds", dc.current_meds);
    fd.append("physical_exam", dc.physical_exam);
    fd.append("lab_notes", dc.lab_notes);
    const up = state.uploadsByTab.opd;
    if (up?.file) fd.append("file", up.file);

    const envelope = await fetchJson("/api/ai/clinical/doctor-consult", { method: "POST", body: fd });
    state.lastResultByTab.opd = envelope;
    state.followUpThread = [];
    await refreshAudit();
  } catch (err) {
    state.errorByTab.opd = err?.message || "MedGemma consult failed.";
  } finally {
    state.loadingByTab.opd = false;
    render();
  }
}

async function runSoapFromChart() {
  syncDoctorChartFromInputs();
  const dc = state.doctorChart;
  state.errorByTab.opd = "";
  state.loadingByTab.opd = true;
  render();
  try {
    const dictation = `${dc.patient_name} (${dc.age}y ${dc.gender}): ${dc.chief_complaint}. PMH: ${dc.history}. Exam: ${dc.physical_exam}. Plan/Meds: ${dc.current_meds}. Labs: ${dc.lab_notes}`;
    const envelope = await fetchJson("/api/ai/clinical/soap-draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        patient_mr_no: dc.patient_mr_no || "MR-111-NEW",
        payload: {
          dictation_text: dictation,
          vitals: { bp: dc.bp, hr: dc.hr, spo2: dc.spo2, temp: dc.temp },
          allergies: dc.allergies,
        },
      }),
    });
    state.lastResultByTab.opd = envelope;
    await refreshAudit();
  } catch (err) {
    state.errorByTab.opd = err?.message || "SOAP draft failed.";
  } finally {
    state.loadingByTab.opd = false;
    render();
  }
}

async function sendFollowUp(questionOverride) {
  const inputEl = document.getElementById("followUpInput");
  const question = (questionOverride || inputEl?.value || state.followUpQuestion || "").trim();
  if (!question) return;

  const dc = state.doctorChart;
  const prior = state.lastResultByTab.opd?.data;
  const patientSummary = `${dc.patient_name} (${dc.age}y ${dc.gender}), BP ${dc.bp}, HR ${dc.hr}, Complaint: ${dc.chief_complaint}, Allergies: ${dc.allergies}, Meds: ${dc.current_meds}, Labs: ${dc.lab_notes}`;
  const priorAssessment = prior ? JSON.stringify(prior).slice(0, 1600) : "";

  state.followUpQuestion = "";
  state.followUpLoading = true;
  state.errorByTab.opd = "";
  render();

  try {
    const envelope = await fetchJson("/api/ai/clinical/doctor-followup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        patient_mr_no: dc.patient_mr_no || "MR-111-NEW",
        patient_summary: patientSummary,
        prior_assessment: priorAssessment,
        question,
      }),
    });
    state.followUpThread.push({
      question,
      answer: envelope.data.answer,
      key_points: envelope.data.key_points || [],
    });
    await refreshAudit();
  } catch (err) {
    state.errorByTab.opd = err?.message || "Follow-up query failed.";
  } finally {
    state.followUpLoading = false;
    render();
  }
}

function onSelectCase(tabId, newId) {
  state.selectedCaseByTab[tabId] = newId;
  const sel = getSelectedCase(tabId);
  if (tabId === "opd" && sel) state.inputsByTab.opdDictation = sel.sample_dictation || "";
  if (tabId === "lab" && sel) state.inputsByTab.labOcr = sel.raw_ocr_text || "";
  if (tabId === "registration" && sel) state.inputsByTab.registrationText = sel.spoken_text || "";
  delete state.lastResultByTab[tabId];
  state.errorByTab[tabId] = "";
  render();
}

function setSpecialtyFile(file) {
  const sv = state.specialtyVision;
  if (sv.previewUrl) {
    URL.revokeObjectURL(sv.previewUrl);
    sv.previewUrl = null;
  }
  sv.error = "";
  if (!file) {
    sv.file = null;
    sv.name = "";
    sv.sizeKb = 0;
    render();
    return;
  }
  sv.file = file;
  sv.name = file.name;
  sv.sizeKb = Math.round((file.size / 1024) * 10) / 10;
  sv.previewUrl = URL.createObjectURL(file);
  render();
}

async function runSpecialtyVision() {
  const sv = state.specialtyVision;
  if (!sv.file) {
    sv.error = "Please upload a clinical skin lesion or retinal fundus image first.";
    render();
    return;
  }
  sv.error = "";
  sv.loading = true;
  state.errorByTab.specialty = "";
  render();

  try {
    const fd = new FormData();
    fd.append("file", sv.file);
    fd.append("specialty", sv.specialty);
    fd.append("clinical_notes", sv.clinicalNotes || "");
    fd.append("patient_mr_no", "MR-111-04821");

    const envelope = await fetchJson("/api/ai/clinical/specialty-vision-scan", { method: "POST", body: fd });
    state.lastResultByTab.specialty = envelope;
    await refreshAudit();
  } catch (err) {
    sv.error = err?.message || "Specialty image analysis failed.";
  } finally {
    sv.loading = false;
    render();
  }
}

function setDentalFile(file) {
  const dc = state.dentalClinic;
  if (dc.previewUrl) {
    URL.revokeObjectURL(dc.previewUrl);
    dc.previewUrl = null;
  }
  dc.error = "";
  if (!file) {
    dc.file = null;
    dc.isImage = false;
    dc.name = "";
    dc.sizeKb = 0;
    render();
    return;
  }
  const isImage = (file.type || "").startsWith("image/") || /\.(png|jpe?g|webp)$/i.test(file.name);
  dc.file = file;
  dc.isImage = isImage;
  dc.name = file.name;
  dc.sizeKb = Math.round((file.size / 1024) * 10) / 10;
  if (isImage) {
    dc.previewUrl = URL.createObjectURL(file);
  }
  render();
}

async function runDentalScan() {
  const dc = state.dentalClinic;
  if (!dc.file && !dc.chiefComplaint.trim()) {
    dc.error = "Please upload a dental X-ray/photo or enter a dental chief complaint.";
    render();
    return;
  }
  dc.error = "";
  dc.loading = true;
  state.errorByTab.dental = "";
  render();

  try {
    const fd = new FormData();
    if (dc.file) fd.append("file", dc.file);
    fd.append("image_type", dc.file ? dc.imageType : "text_consult");
    fd.append("chief_complaint", dc.chiefComplaint || "");
    fd.append("patient_allergies", dc.allergies || "");
    fd.append("clinical_notes", dc.clinicalNotes || "");
    fd.append("patient_mr_no", "MR-111-04821");

    const envelope = await fetchJson("/api/ai/clinical/dental-scan", { method: "POST", body: fd });
    state.lastResultByTab.dental = envelope;
    await refreshAudit();
  } catch (err) {
    dc.error = err?.message || "MedGemma 2 dental analysis failed.";
  } finally {
    dc.loading = false;
    render();
  }
}

async function runRadiologyVolume() {
  const vol = state.radiologyVolume;
  if (!vol.files || vol.files.length < 2 || vol.files.length > 6) {
    vol.error = "Please select between 2 and 6 contiguous image slices (PNG/JPG/WEBP).";
    render();
    return;
  }
  vol.error = "";
  vol.loading = true;
  state.errorByTab.radiology = "";
  render();

  try {
    const fd = new FormData();
    vol.files.forEach((f) => fd.append("files", f));
    fd.append("modality", vol.modality || "CT Scan");
    fd.append("anatomy_region", vol.anatomyRegion || "Abdomen / Liver");
    fd.append("clinical_indication", vol.indication || "");
    fd.append("patient_mr_no", getSelectedCase("radiology")?.patient_mr_no || "MR-111-04821");

    const envelope = await fetchJson("/api/ai/clinical/radiology-volume", { method: "POST", body: fd });
    state.lastResultByTab.radiology = envelope;
    await refreshAudit();
  } catch (err) {
    vol.error = err?.message || "Multi-slice volume analysis failed.";
  } finally {
    vol.loading = false;
    render();
  }
}

async function runLongitudinalCompare() {
  const cmp = state.radiologyCompare;
  if (!cmp.priorFile || !cmp.currentFile) {
    cmp.error = "Please choose BOTH a Prior baseline scan and a Current follow-up scan.";
    render();
    return;
  }
  cmp.error = "";
  cmp.loading = true;
  state.errorByTab.radiology = "";
  render();

  try {
    const fd = new FormData();
    fd.append("prior_file", cmp.priorFile);
    fd.append("current_file", cmp.currentFile);
    fd.append("clinical_indication", cmp.indication || "");
    fd.append("interval_notes", cmp.intervalNotes || "");
    fd.append("patient_mr_no", getSelectedCase("radiology")?.patient_mr_no || "MR-111-04821");

    const envelope = await fetchJson("/api/ai/clinical/radiology-compare", { method: "POST", body: fd });
    state.lastResultByTab.radiology = envelope;
    await refreshAudit();
  } catch (err) {
    cmp.error = err?.message || "Longitudinal comparison failed.";
  } finally {
    cmp.loading = false;
    render();
  }
}

async function uploadAndScan(tabId) {
  const up = state.uploadsByTab[tabId];
  const sel = getSelectedCase(tabId);
  if (!up) return;

  if (!up.file) {
    up.error = "Please select or drop a medical image (PNG/JPG/WEBP), PDF, or TXT file first.";
    render();
    return;
  }

  up.error = "";
  up.loading = true;
  state.errorByTab[tabId] = "";
  render();

  try {
    const formData = new FormData();
    formData.append("file", up.file);
    formData.append("patient_mr_no", sel?.patient_mr_no || "MR-111-04821");

    let endpoint = "";
    if (tabId === "radiology") {
      endpoint = "/api/ai/clinical/radiology-upload";
      formData.append("modality", up.modality || "X-ray");
      formData.append("clinical_indication", up.indication || "");
      formData.append("localize_anatomy", up.localizeAnatomy ? "true" : "false");
    } else if (tabId === "lab") {
      endpoint = "/api/ai/clinical/lab-upload";
      formData.append("clinical_context", up.context || "");
    } else if (tabId === "opd") {
      endpoint = "/api/ai/clinical/opd-document-scan";
      formData.append("document_type", up.docType || "Auto-Detect");
      formData.append("clinical_context", up.context || "");
    }

    const envelope = await fetchJson(endpoint, { method: "POST", body: formData });
    state.lastResultByTab[tabId] = envelope;
    await refreshAudit();
  } catch (err) {
    up.error = err?.message || "Upload scan failed.";
  } finally {
    up.loading = false;
    render();
  }
}

function setClaimsFile(file) {
  const c = state.opsClaims;
  if (c.previewUrl) {
    URL.revokeObjectURL(c.previewUrl);
    c.previewUrl = null;
  }
  c.error = "";
  if (!file) {
    c.file = null;
    c.isImage = false;
    c.name = "";
    c.sizeKb = 0;
    render();
    return;
  }
  c.file = file;
  c.isImage = (file.type || "").startsWith("image/") || /\.(png|jpe?g|webp)$/i.test(file.name);
  c.name = file.name;
  c.sizeKb = Math.round((file.size / 1024) * 10) / 10;
  if (c.isImage) c.previewUrl = URL.createObjectURL(file);
  render();
}

async function runOpsClaimsAudit() {
  const c = state.opsClaims;
  c.error = "";
  state.errorByTab.claims = "";
  state.loadingByTab.claims = true;
  render();
  try {
    const fd = new FormData();
    fd.append("claim_id", c.claimId || "CLM-111-881");
    fd.append("patient_mr_no", c.patientMrNo || "MR-111-04821");
    fd.append("patient_name", c.patientName || "Patient");
    fd.append("panel_type", c.panelType || "Sehat Card Plus (KP SSP)");
    fd.append("panel_cap_pkr", String(c.panelCapPkr || 120000));
    fd.append("clinical_summary", c.clinicalSummary || "");
    fd.append("line_items_json", JSON.stringify(c.lineItems || []));
    fd.append("attached_docs", c.attachedDocsText || "");
    if (c.file) fd.append("file", c.file);
    const envelope = await fetchJson("/api/ai/ops/claims-audit", { method: "POST", body: fd });
    state.lastResultByTab.claims = envelope;
    await refreshAudit();
  } catch (err) {
    state.errorByTab.claims = err?.message || "Claims audit failed.";
  } finally {
    state.loadingByTab.claims = false;
    render();
  }
}

async function runOpsPostTab(tabId, endpoint, patientMrNo, payload) {
  state.errorByTab[tabId] = "";
  state.loadingByTab[tabId] = true;
  render();
  try {
    const envelope = await fetchJson(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ patient_mr_no: patientMrNo, payload }),
    });
    state.lastResultByTab[tabId] = envelope;
    await refreshAudit();
  } catch (err) {
    state.errorByTab[tabId] = err?.message || "MedGemma ops request failed.";
  } finally {
    state.loadingByTab[tabId] = false;
    render();
  }
}

async function runCopilot(kind) {
  const mod = getModule(state.activeTab);
  const sel = getSelectedCase(state.activeTab);
  if (!mod || !sel) return;

  let endpoint = "";
  let mrNo = sel.patient_mr_no || "MR-111-04821";
  let payload = {};

  if (mod.id === "opd" && kind === "primary") {
    endpoint = "/api/ai/clinical/opd-brief";
    payload = { vitals: sel.vitals, chief_complaint: sel.chief_complaint, history: sel.history, allergies: sel.allergies, recent_labs: sel.recent_labs };
  } else if (mod.id === "opd" && kind === "secondary") {
    endpoint = "/api/ai/clinical/soap-draft";
    const box = document.getElementById("opdDictationInput");
    if (box) state.inputsByTab.opdDictation = box.value;
    payload = { dictation_text: state.inputsByTab.opdDictation, vitals: sel.vitals, allergies: sel.allergies };
  } else if (mod.id === "radiology") {
    endpoint = "/api/ai/clinical/radiology-draft";
    payload = { order_id: sel.order_id, modality: sel.modality, study_name: sel.study_name, clinical_indication: sel.clinical_indication };
  } else if (mod.id === "lab") {
    endpoint = "/api/ai/clinical/lab-extract";
    const ocrEl = document.getElementById("labOcrInput");
    if (ocrEl) state.inputsByTab.labOcr = ocrEl.value;
    payload = { order_id: sel.order_id, raw_ocr_text: state.inputsByTab.labOcr || sel.raw_ocr_text, panel_name: sel.panel_name };
  } else if (mod.id === "pharmacy") {
    endpoint = "/api/ai/clinical/rx-safety-check";
    const extraEl = document.getElementById("pharmacyExtraInput");
    if (extraEl) state.inputsByTab.pharmacyExtraDrug = extraEl.value.trim();
    const drugs = [...sel.prescribed_drugs];
    if (state.inputsByTab.pharmacyExtraDrug) drugs.push(state.inputsByTab.pharmacyExtraDrug);
    payload = { rx_id: sel.rx_id, prescribed_drugs: drugs, patient_allergies: sel.patient_allergies, active_meds: sel.active_meds, egfr_ml_min: sel.egfr_ml_min };
  } else if (mod.id === "registration") {
    endpoint = "/api/ai/clinical/intake-dictate";
    mrNo = "NEW-PATIENT";
    const regEl = document.getElementById("registrationInput");
    if (regEl) state.inputsByTab.registrationText = regEl.value;
    payload = { spoken_text: state.inputsByTab.registrationText || sel.spoken_text };
  }

  state.errorByTab[mod.id] = "";
  state.loadingByTab[mod.id] = true;
  render();

  try {
    const envelope = await fetchJson(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ patient_mr_no: mrNo, payload }),
    });
    state.lastResultByTab[mod.id] = envelope;
    await refreshAudit();
  } catch (err) {
    state.errorByTab[mod.id] = err?.message || "MedGemma request failed.";
  } finally {
    state.loadingByTab[mod.id] = false;
    render();
  }
}

async function handleSignOff() {
  const envelope = state.lastResultByTab[state.activeTab];
  if (!envelope) return;
  const note = document.getElementById("signOffNoteInput")?.value || "";
  let decision = envelope._decision || "approved";
  if (decision === "approved" && note.trim()) {
    decision = "modified";
  }
  await fetchJson("/api/ai/clinical/sign-off", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      audit_event_id: envelope.audit_event_id,
      staff_user: "Dr.Zohaib",
      decision,
      edited_summary: note.trim(),
    }),
  });
  envelope._signed_off = true;
  envelope._decision = decision;
  envelope._edited_summary = note.trim();
  await refreshAudit();
  render();
}

function startBrowserMic(targetInputId, onUpdate) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    alert("Browser Web Speech API unavailable here — please type directly.");
    return;
  }
  const rec = new SR();
  rec.lang = "en-PK";
  rec.interimResults = false;
  rec.onresult = (event) => {
    const transcript = event.results?.[0]?.[0]?.transcript || "";
    const el = document.getElementById(targetInputId);
    if (el && transcript) {
      el.value = (el.value ? el.value + " " : "") + transcript;
      onUpdate(el.value);
    }
  };
  rec.start();
}

function bindEvents() {
  // Doctor workbench preset chips & inputs
  document.querySelectorAll("#doctorPresetStrip .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const preset = DOCTOR_PRESETS[btn.dataset.preset];
      if (!preset) return;
      state.doctorChart = { ...preset };
      delete state.lastResultByTab.opd;
      state.followUpThread = [];
      state.errorByTab.opd = "";
      render();
    });
  });

  ["dcPatientName", "dcAge", "dcGender", "dcBp", "dcHr", "dcSpo2", "dcTemp", "dcWeight", "dcComplaint", "dcHistory", "dcAllergies", "dcMeds", "dcExam", "dcLabNotes"].forEach((id) => {
    document.getElementById(id)?.addEventListener("input", syncDoctorChartFromInputs);
    document.getElementById(id)?.addEventListener("change", syncDoctorChartFromInputs);
  });

  document.getElementById("dcMicBtn")?.addEventListener("click", () => {
    startBrowserMic("dcComplaint", (val) => {
      state.doctorChart.chief_complaint = val;
    });
  });
  document.getElementById("autoExtractConsultBtn")?.addEventListener("click", runDoctorConsult);
  document.getElementById("runDoctorConsultBtn")?.addEventListener("click", runDoctorConsult);
  document.getElementById("runSoapFromChartBtn")?.addEventListener("click", runSoapFromChart);

  document.querySelectorAll(".eval-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      const env = state.lastResultByTab[state.activeTab];
      if (!env || env._signed_off) return;
      env._decision = btn.dataset.evalDecision || "approved";
      render();
    });
  });

  // Follow-up chat bindings
  document.getElementById("followUpInput")?.addEventListener("input", (e) => {
    state.followUpQuestion = e.target.value;
  });
  document.getElementById("followUpInput")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      sendFollowUp();
    }
  });
  document.getElementById("sendFollowUpBtn")?.addEventListener("click", () => sendFollowUp());
  document.querySelectorAll(".followup-chip").forEach((btn) => {
    btn.addEventListener("click", () => sendFollowUp(btn.dataset.q));
  });

  // Case selector & standard module inputs
  document.getElementById("copilotCaseSelect")?.addEventListener("change", (e) => {
    onSelectCase(state.activeTab, e.target.value);
  });
  document.querySelectorAll("#workspaceCaseList .case-item").forEach((el) => {
    el.addEventListener("click", () => onSelectCase(state.activeTab, el.dataset.caseId));
  });

  document.getElementById("opdDictationInput")?.addEventListener("input", (e) => {
    state.inputsByTab.opdDictation = e.target.value;
  });
  document.getElementById("labOcrInput")?.addEventListener("input", (e) => {
    state.inputsByTab.labOcr = e.target.value;
  });
  document.getElementById("pharmacyExtraInput")?.addEventListener("input", (e) => {
    state.inputsByTab.pharmacyExtraDrug = e.target.value;
  });
  document.getElementById("registrationInput")?.addEventListener("input", (e) => {
    state.inputsByTab.registrationText = e.target.value;
  });

  // Upload events
  const fileInput = document.getElementById("realDocFileInput");
  const dropzone = document.getElementById("uploadDropzone");
  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("drag-over");
    });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("drag-over"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("drag-over");
      const file = e.dataTransfer?.files?.[0];
      if (file) setUploadedFile(state.activeTab, file);
    });
    fileInput.addEventListener("change", (e) => {
      const file = e.target.files?.[0];
      if (file) setUploadedFile(state.activeTab, file);
    });
  }

  document.getElementById("clearUploadBtn")?.addEventListener("click", () => setUploadedFile(state.activeTab, null));
  document.getElementById("scanUploadedBtn")?.addEventListener("click", () => uploadAndScan(state.activeTab));

  // Radiology sub-mode, multi-slice CT/MRI, bounding-box & longitudinal compare handlers
  document.getElementById("radSubSingleBtn")?.addEventListener("click", () => {
    state.uploadsByTab.radiology.subMode = "single";
    render();
  });
  document.getElementById("radSubVolumeBtn")?.addEventListener("click", () => {
    state.uploadsByTab.radiology.subMode = "volume";
    render();
  });
  document.getElementById("radSubCompareBtn")?.addEventListener("click", () => {
    state.uploadsByTab.radiology.subMode = "compare";
    render();
  });
  document.getElementById("volModalitySelect")?.addEventListener("change", (e) => {
    state.radiologyVolume.modality = e.target.value;
  });
  document.getElementById("volAnatomyInput")?.addEventListener("input", (e) => {
    state.radiologyVolume.anatomyRegion = e.target.value;
  });
  document.getElementById("volIndicationInput")?.addEventListener("input", (e) => {
    state.radiologyVolume.indication = e.target.value;
  });
  const volDrop = document.getElementById("volumeDropzone");
  const volInput = document.getElementById("volumeSlicesInput");
  if (volDrop && volInput) {
    volDrop.addEventListener("click", () => volInput.click());
    volInput.addEventListener("change", (e) => {
      const chosen = Array.from(e.target.files || []).slice(0, 6);
      const vol = state.radiologyVolume;
      vol.previews.forEach((p) => URL.revokeObjectURL(p.url));
      vol.files = chosen;
      vol.previews = chosen.map((f) => ({ name: f.name, url: URL.createObjectURL(f) }));
      vol.error = "";
      render();
    });
  }
  document.getElementById("analyzeVolumeBtn")?.addEventListener("click", runRadiologyVolume);
  document.getElementById("localizeAnatomyCheckbox")?.addEventListener("change", (e) => {
    state.uploadsByTab.radiology.localizeAnatomy = Boolean(e.target.checked);
  });

  document.getElementById("pickPriorCompareBtn")?.addEventListener("click", () => {
    document.getElementById("priorCompareFileInput")?.click();
  });
  document.getElementById("pickCurrentCompareBtn")?.addEventListener("click", () => {
    document.getElementById("currentCompareFileInput")?.click();
  });
  document.getElementById("priorCompareFileInput")?.addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const cmp = state.radiologyCompare;
    if (cmp.priorUrl) URL.revokeObjectURL(cmp.priorUrl);
    cmp.priorFile = f;
    cmp.priorName = f.name;
    cmp.priorUrl = URL.createObjectURL(f);
    cmp.error = "";
    render();
  });
  document.getElementById("currentCompareFileInput")?.addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const cmp = state.radiologyCompare;
    if (cmp.currentUrl) URL.revokeObjectURL(cmp.currentUrl);
    cmp.currentFile = f;
    cmp.currentName = f.name;
    cmp.currentUrl = URL.createObjectURL(f);
    cmp.error = "";
    render();
  });
  document.getElementById("cmpIndicationInput")?.addEventListener("input", (e) => {
    state.radiologyCompare.indication = e.target.value;
  });
  document.getElementById("cmpIntervalInput")?.addEventListener("input", (e) => {
    state.radiologyCompare.intervalNotes = e.target.value;
  });
  document.getElementById("compareScansBtn")?.addEventListener("click", runLongitudinalCompare);

  // Derm & Eye Clinic handlers
  document.getElementById("specDermBtn")?.addEventListener("click", () => {
    state.specialtyVision.specialty = "dermatology";
    delete state.lastResultByTab.specialty;
    state.specialtyVision.error = "";
    render();
  });
  document.getElementById("specEyeBtn")?.addEventListener("click", () => {
    state.specialtyVision.specialty = "ophthalmology";
    delete state.lastResultByTab.specialty;
    state.specialtyVision.error = "";
    render();
  });
  document.getElementById("specNotesInput")?.addEventListener("input", (e) => {
    state.specialtyVision.clinicalNotes = e.target.value;
  });
  const specInput = document.getElementById("specFileInput");
  const specDrop = document.getElementById("specDropzone");
  if (specDrop && specInput) {
    specDrop.addEventListener("click", () => specInput.click());
    specDrop.addEventListener("dragover", (e) => {
      e.preventDefault();
      specDrop.classList.add("drag-over");
    });
    specDrop.addEventListener("dragleave", () => specDrop.classList.remove("drag-over"));
    specDrop.addEventListener("drop", (e) => {
      e.preventDefault();
      specDrop.classList.remove("drag-over");
      const f = e.dataTransfer?.files?.[0];
      if (f) setSpecialtyFile(f);
    });
    specInput.addEventListener("change", (e) => {
      const f = e.target.files?.[0];
      if (f) setSpecialtyFile(f);
    });
  }
  document.getElementById("clearSpecialtyFileBtn")?.addEventListener("click", () => setSpecialtyFile(null));
  document.getElementById("runSpecialtyBtn")?.addEventListener("click", runSpecialtyVision);

  // Dental Clinic handlers
  document.querySelectorAll("#dentalPresetStrip .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.dataset.dentalPreset;
      const dc = state.dentalClinic;
      if (p === "opg_molar") {
        dc.imageType = "opg";
        dc.chiefComplaint = "Severe throbbing pain in lower right molar x4 days, worse on biting, mild cheek tenderness.";
        dc.allergies = "Penicillin (severe rash/anaphylaxis risk)";
        dc.clinicalNotes = "Deep occlusal caries suspected on LR6; check periapical bone, impaction, and safe antibiotic options.";
      } else if (p === "intraoral_crown") {
        dc.imageType = "intraoral";
        dc.chiefComplaint = "Fractured premolar crown with localized gum swelling and bleeding on brushing.";
        dc.allergies = "NKDA";
        dc.clinicalNotes = "Assess restorability, gingival inflammation, and localized abscess risk.";
      } else {
        dc.chiefComplaint = "";
        dc.allergies = "";
        dc.clinicalNotes = "";
      }
      delete state.lastResultByTab.dental;
      dc.error = "";
      render();
    });
  });
  document.getElementById("dentTypeOpgBtn")?.addEventListener("click", () => {
    state.dentalClinic.imageType = "opg";
    render();
  });
  document.getElementById("dentTypePaBtn")?.addEventListener("click", () => {
    state.dentalClinic.imageType = "periapical";
    render();
  });
  document.getElementById("dentTypeOralBtn")?.addEventListener("click", () => {
    state.dentalClinic.imageType = "intraoral";
    render();
  });
  document.getElementById("dentalComplaintInput")?.addEventListener("input", (e) => {
    state.dentalClinic.chiefComplaint = e.target.value;
  });
  document.getElementById("dentalAllergiesInput")?.addEventListener("input", (e) => {
    state.dentalClinic.allergies = e.target.value;
  });
  document.getElementById("dentalNotesInput")?.addEventListener("input", (e) => {
    state.dentalClinic.clinicalNotes = e.target.value;
  });
  const dentInput = document.getElementById("dentalFileInput");
  const dentDrop = document.getElementById("dentalDropzone");
  if (dentDrop && dentInput) {
    dentDrop.addEventListener("click", () => dentInput.click());
    dentDrop.addEventListener("dragover", (e) => {
      e.preventDefault();
      dentDrop.classList.add("drag-over");
    });
    dentDrop.addEventListener("dragleave", () => dentDrop.classList.remove("drag-over"));
    dentDrop.addEventListener("drop", (e) => {
      e.preventDefault();
      dentDrop.classList.remove("drag-over");
      const f = e.dataTransfer?.files?.[0];
      if (f) setDentalFile(f);
    });
    dentInput.addEventListener("change", (e) => {
      const f = e.target.files?.[0];
      if (f) setDentalFile(f);
    });
  }
  document.getElementById("clearDentalFileBtn")?.addEventListener("click", () => setDentalFile(null));
  document.getElementById("runDentalBtn")?.addEventListener("click", runDentalScan);

  // Management / Ops module handlers
  document.querySelectorAll("[data-ops-case]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tabId = btn.dataset.opsCase;
      const cid = btn.dataset.caseId;
      const mod = getModule(tabId);
      const found = mod?.cases?.find((x) => (x.claim_id || x.id) === cid);
      if (found) {
        state.selectedCaseByTab[tabId] = cid;
        syncOpsStateFromCase(tabId, found);
        delete state.lastResultByTab[tabId];
        state.errorByTab[tabId] = "";
        render();
      }
    });
  });

  document.getElementById("claimsPanelInput")?.addEventListener("input", (e) => { state.opsClaims.panelType = e.target.value; });
  document.getElementById("claimsCapInput")?.addEventListener("input", (e) => { state.opsClaims.panelCapPkr = Number(e.target.value || 0); });
  document.getElementById("claimsSummaryInput")?.addEventListener("input", (e) => { state.opsClaims.clinicalSummary = e.target.value; });
  document.getElementById("claimsDocsInput")?.addEventListener("input", (e) => { state.opsClaims.attachedDocsText = e.target.value; });
  const claimsDrop = document.getElementById("claimsDropzone");
  const claimsInput = document.getElementById("claimsFileInput");
  if (claimsDrop && claimsInput) {
    claimsDrop.addEventListener("click", () => claimsInput.click());
    claimsInput.addEventListener("change", (e) => {
      const f = e.target.files?.[0];
      if (f) setClaimsFile(f);
    });
  }
  document.getElementById("clearClaimsFileBtn")?.addEventListener("click", () => setClaimsFile(null));
  document.getElementById("runClaimsBtn")?.addEventListener("click", runOpsClaimsAudit);

  document.getElementById("bedsOtInput")?.addEventListener("input", (e) => { state.opsBedsOt.requestText = e.target.value; });
  document.getElementById("runBedsOtBtn")?.addEventListener("click", () =>
    runOpsPostTab("beds_ot", "/api/ai/ops/beds-ot", state.opsBedsOt.patientMrNo, {
      scenario_type: state.opsBedsOt.scenarioType,
      request_text: state.opsBedsOt.requestText,
    })
  );

  document.getElementById("supplyInput")?.addEventListener("input", (e) => { state.opsSupply.requestText = e.target.value; });
  document.getElementById("runSupplyBtn")?.addEventListener("click", () =>
    runOpsPostTab("supply", "/api/ai/ops/supply-plan", state.opsSupply.patientMrNo, {
      request_text: state.opsSupply.requestText,
    })
  );

  document.getElementById("hrRosterInput")?.addEventListener("input", (e) => { state.opsHrRoster.requestText = e.target.value; });
  document.getElementById("runHrRosterBtn")?.addEventListener("click", () =>
    runOpsPostTab("hr_roster", "/api/ai/ops/hr-roster", state.opsHrRoster.patientMrNo, {
      request_text: state.opsHrRoster.requestText,
    })
  );

  document.getElementById("cooQueryInput")?.addEventListener("input", (e) => { state.opsCooBi.queryText = e.target.value; });
  document.getElementById("cooMicBtn")?.addEventListener("click", () => {
    startBrowserMic("cooQueryInput", (val) => {
      state.opsCooBi.queryText = val;
    });
  });
  document.getElementById("runCooBiBtn")?.addEventListener("click", () =>
    runOpsPostTab("coo_bi", "/api/ai/ops/coo-bi", state.opsCooBi.patientMrNo, {
      query_text: state.opsCooBi.queryText,
    })
  );

  document.getElementById("uploadModalitySelect")?.addEventListener("change", (e) => {
    if (state.uploadsByTab[state.activeTab]) state.uploadsByTab[state.activeTab].modality = e.target.value;
  });
  document.getElementById("uploadIndicationInput")?.addEventListener("input", (e) => {
    if (state.uploadsByTab[state.activeTab]) state.uploadsByTab[state.activeTab].indication = e.target.value;
  });
  document.getElementById("uploadContextInput")?.addEventListener("input", (e) => {
    if (state.uploadsByTab[state.activeTab]) state.uploadsByTab[state.activeTab].context = e.target.value;
  });

  document.getElementById("runPrimaryBtn")?.addEventListener("click", () => runCopilot("primary"));
  document.getElementById("hotspotTriggerBtn")?.addEventListener("click", () => {
    state.viewMode = "workspace";
    render();
  });
  document.getElementById("runSecondaryBtn")?.addEventListener("click", () => runCopilot("secondary"));
  document.getElementById("signOffBtn")?.addEventListener("click", handleSignOff);
  document.getElementById("micDictateBtn")?.addEventListener("click", () => {
    startBrowserMic("registrationInput", (val) => {
      state.inputsByTab.registrationText = val;
    });
  });
  document.getElementById("refreshAuditBtn")?.addEventListener("click", async () => {
    await refreshAudit();
    render();
  });

  document.getElementById("openZoomBtn")?.addEventListener("click", () => {
    const mod = getModule(state.activeTab);
    if (!mod) return;
    document.getElementById("zoomTitle").textContent = `Sehatyar HMS — ${mod.title} (${mod.route})`;
    document.getElementById("zoomImg").src = mod.screenshot;
    document.getElementById("zoomModal").classList.remove("hidden");
  });
}

document.querySelectorAll(".nav-pill").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.activeTab = btn.dataset.tab;
    render();
  });
});

document.querySelectorAll("#viewToggleGroup .toggle-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.viewMode = btn.dataset.mode;
    render();
  });
});

document.getElementById("closeZoomBtn").addEventListener("click", () => {
  document.getElementById("zoomModal").classList.add("hidden");
});

document.getElementById("zoomModal").addEventListener("click", (e) => {
  if (e.target.id === "zoomModal") {
    document.getElementById("zoomModal").classList.add("hidden");
  }
});

// Connect Live MedGemma Modal handlers
function setConnectStatus(html) {
  const box = document.getElementById("connectStatusBox");
  if (box) box.innerHTML = html;
}

document.getElementById("openConnectBtn")?.addEventListener("click", () => {
  const urlInput = document.getElementById("connectEndpointInput");
  if (urlInput && state.endpointUrl) urlInput.value = state.endpointUrl;
  setConnectStatus(
    state.endpointUrl
      ? `<div class="connect-status-ok">Currently connected to <strong>${esc(state.endpointUrl)}</strong></div>`
      : ""
  );
  document.getElementById("connectModal").classList.remove("hidden");
});

document.getElementById("closeConnectBtn")?.addEventListener("click", () => {
  document.getElementById("connectModal").classList.add("hidden");
});

document.getElementById("connectModal")?.addEventListener("click", (e) => {
  if (e.target.id === "connectModal") {
    document.getElementById("connectModal").classList.add("hidden");
  }
});

document.getElementById("connectSubmitBtn")?.addEventListener("click", async () => {
  const btn = document.getElementById("connectSubmitBtn");
  const endpoint_url = document.getElementById("connectEndpointInput")?.value.trim() || "";
  const model_name = document.getElementById("connectModelInput")?.value.trim() || "google/medgemma-2-E4B-it";
  const api_key = document.getElementById("connectApiKeyInput")?.value.trim() || "";

  if (!endpoint_url) {
    setConnectStatus(`<div class="upload-error">Please enter your Colab trycloudflare.com or local Ollama/vLLM URL.</div>`);
    return;
  }

  btn.disabled = true;
  btn.textContent = "Verifying Endpoint...";
  setConnectStatus("");
  try {
    const res = await fetchJson("/api/demo/connect-endpoint", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ endpoint_url, model_name, api_key }),
    });
    const gpuInfo = res.health?.gpu ? ` · GPU: ${esc(res.health.gpu)}` : "";
    setConnectStatus(`<div class="connect-status-ok">Connected to real MedGemma endpoint (${esc(res.model)}${gpuInfo}).</div>`);
    await loadInitial();
  } catch (err) {
    setConnectStatus(`<div class="upload-error">${esc(err?.message || "Connection failed")}</div>`);
  } finally {
    btn.disabled = false;
    btn.textContent = "Connect & Verify";
  }
});

document.getElementById("disconnectSubmitBtn")?.addEventListener("click", async () => {
  try {
    await fetchJson("/api/demo/disconnect-endpoint", { method: "POST" });
    const urlInput = document.getElementById("connectEndpointInput");
    if (urlInput) urlInput.value = "";
    setConnectStatus(`<div class="connect-status-ok">Disconnected live MedGemma endpoint.</div>`);
    await loadInitial();
  } catch (err) {
    setConnectStatus(`<div class="upload-error">${esc(err?.message || "Disconnect failed")}</div>`);
  }
});

loadInitial();
