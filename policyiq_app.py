import streamlit as st
import streamlit.components.v1 as components
import google.generativeai as genai
import json
import pandas as pd
import re
import io

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PolicyIQ | Payer Intelligence AI",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Global Styles (deep blue theme) ──────────────────────────────────────────
st.markdown("""
<style>
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0C1A3A 0%, #1E3A8A 100%);
}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] *,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] label {
    color: #BFDBFE !important;
}
section[data-testid="stSidebar"] h3 {
    color: #93C5FD !important;
    font-size: 0.78em !important;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    font-weight: 800;
    margin-top: 0.15rem !important;
    margin-bottom: 0.1rem !important;
}
section[data-testid="stSidebar"] hr { border-color: #1D4ED8 !important; margin: 0.2rem 0 !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: 0.25rem !important; }
section[data-testid="stSidebar"] .element-container { margin-bottom: 0.05rem !important; }
section[data-testid="stSidebar"] .stButton > button {
    padding: 0.2rem 0.4rem !important;
    font-size: 0.72em !important;
    margin-top: 0 !important;
}
section[data-testid="stSidebar"] .stExpander {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid #1D4ED8 !important;
    border-radius: 6px !important;
    margin-bottom: 3px !important;
}
section[data-testid="stSidebar"] .stExpander details summary p {
    color: #93C5FD !important;
    font-size: 0.83em !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] > div:first-child { padding-top: 0.25rem !important; padding-bottom: 0.25rem !important; }
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] {
    display: none !important;
    pointer-events: none !important;
}
section[data-testid="stSidebar"] {
    transform: translateX(0px) !important;
    min-width: 21rem !important;
    width: 21rem !important;
    visibility: visible !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
    box-shadow: none !important;
    height: 2.5rem !important;
    min-height: 2.5rem !important;
}
div[data-testid="stToolbar"] { display: none !important; }
.block-container { padding-top: 0.75rem !important; }
[data-testid="block-container"] { padding-top: 0.75rem !important; }
.stButton > button {
    background: #1E40AF !important;
    color: white !important;
    border: none !important;
    font-weight: 700 !important;
    padding: 0.6rem 2.5rem !important;
    border-radius: 7px !important;
    width: 100%;
}
.stButton > button:hover { background: #1D3A9E !important; }
.stButton > button:disabled { background: #aaa !important; }
.rule-card {
    background: white;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 7px 0;
    box-shadow: 0 2px 6px rgba(0,0,0,0.07);
    border-left: 5px solid #1E40AF;
}
.rule-card-excl { border-left-color: #DC2626; background: #FFF5F5; }
.rule-card-freq { border-left-color: #D97706; background: #FFFBEF; }
.rule-card-auth { border-left-color: #7C3AED; background: #F5F3FF; }
.risk-card-low { background: #F0FFF4; border-left: 5px solid #059669; padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 7px 0; }
.risk-card-med { background: #FFFBEB; border-left: 5px solid #D97706; padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 7px 0; }
.risk-card-hi { background: #FFF5F5; border-left: 5px solid #DC2626; padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 7px 0; }
.risk-card-crit { background: #3B0A0A; border-left: 5px solid #7B0000; padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 7px 0; }
.info-box { background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 12px 16px; font-size: 0.85em; margin: 8px 0; }
.suggest-box { background: #F0FFF4; border: 1px solid #6EE7B7; border-radius: 6px; padding: 10px 14px; font-size: 0.84em; margin: 6px 0; }
</style>
""", unsafe_allow_html=True)

# ── Sample Data ───────────────────────────────────────────────────────────────
MODE1_SAMPLES = {
    "Case 1: Cardiac Stress Testing Policy (Complex, Multiple Conditions)": """Cardiac Stress Testing and Nuclear Imaging Coverage Policy
Policy ID: MED-CARD-0042 | Effective: January 1, 2024

Standard exercise stress testing (CPT 93015) is covered for members presenting with new onset chest pain, documented exertional dyspnea, or syncope, when the member is physically capable of exercising to target heart rate. Resting ECG must be performed and documented within 30 days of the request date.

Nuclear myocardial perfusion imaging (CPT 78452) is covered only when: (1) standard exercise stress test is medically contraindicated with written documentation of the specific contraindication; (2) member has known CAD with recent change in symptoms; or (3) member is post-revascularization (CABG or PCI) with new or recurrent symptoms. Nuclear imaging is not covered for routine screening in asymptomatic members.

Stress echocardiography (CPT 93351) requires documented clinical indication beyond routine screening.

Frequency limit: One stress test of any type per 12-month period unless documentation supports a significant change in clinical condition. Prior authorization is required for all nuclear imaging procedures. Out-of-network nuclear imaging requires prior authorization regardless of clinical indication.""",

    "Case 2: Continuous Glucose Monitoring (DME / HCPCS Policy)": """Continuous Glucose Monitoring (CGM) Coverage Policy
Policy ID: DME-DIAB-0019 | Category: Durable Medical Equipment

Real-time CGM systems (HCPCS E2101) and CGM receivers (HCPCS E2102) are covered for members with Type 1 diabetes (ICD-10 E10.x) or insulin-treated Type 2 diabetes (ICD-10 E11.x) who meet ALL of the following criteria:
(1) Member is on intensive insulin therapy requiring 3 or more injections per day or using an insulin pump (ICD-10 Z96.41).
(2) Member performs and documents self-monitoring blood glucose 4 or more times daily.
(3) Treating physician submits a written order with attestation of medical necessity.
(4) Member has completed a certified diabetes self-management education program (DSMES) within the preceding 12 months, documented by the program provider.

CGM is NOT covered for: members on non-insulin diabetes medications only; members with Type 2 diabetes not on insulin; or members whose A1c is below 6.5% without documented hypoglycemic episodes.

Insulin pump therapy (HCPCS E0784) requires additional documentation: current A1c greater than 7.5% despite optimal management with multiple daily injections, with blood glucose logs covering a minimum of 3 months.

All CGM supplies require a new prescription every 12 months. Claims without a current prescription on file will be denied as not medically necessary.""",

    "Case 3: Mental Health — Outpatient Psychotherapy Coverage": """Outpatient Mental Health and Substance Use Disorder Coverage Policy
Policy ID: BH-OPT-0031 | MHPAEA Compliant

Individual psychotherapy sessions (CPT 90832, 90834, 90837) are covered when: (1) A DSM-5 diagnosis is documented with specific ICD-10 code; (2) A treatment plan is on file with measurable goals, frequency, and expected duration; (3) Progress notes for each session document the specific intervention used, time spent, and member response; (4) Treating provider holds a license appropriate to the diagnosis and treatment modality.

Session length coding: CPT 90832 = 16-37 minutes, CPT 90834 = 38-52 minutes, CPT 90837 = 53+ minutes. Claims coded for 90837 (53+ minutes) require documentation of total face-to-face time in the progress note. Time not documented defaults to 90834 on audit.

Intensive Outpatient Program (IOP, CPT H0015) requires: documented clinical necessity for structured programming beyond standard outpatient, minimum 3 hours per day 3 days per week, and weekly treatment team review documented in the chart.

Telehealth services are covered at parity with in-person services when provided via a HIPAA-compliant platform. The platform name must be documented in the session note. Phone-only sessions without video are not covered except during declared public health emergencies."""
}

MODE2_SAMPLES = {
    "Case 1: Headache Visit — Significant Overcoding": {
        "note": """Patient: Angela M., 34F
Visit: First presentation, outpatient office.
CC: Headache for 2 days, rated 5/10 in severity. Reports increased stress at work and poor sleep this week.
Vitals: BP 118/76 mmHg, HR 72 bpm. Temperature normal.
Neurological exam: Grossly intact. No focal deficits. Cranial nerves II-XII intact.
No visual changes, no nausea, no vomiting, no photophobia, no phonophobia.
No prior headache history documented. Family history noncontributory.
Assessment: Tension-type headache, likely stress-related.
Plan: Ibuprofen 400mg TID PRN for 5 days. Sleep hygiene counseling provided. No imaging indicated at this time. Return if symptoms worsen or persist beyond 1 week.""",
        "codes": "G43.909, G89.29, 99215, 70553"
    },
    "Case 2: ESRD Quarterly Follow-up — Mostly Well-Documented": {
        "note": """Patient: Harold T., 68M
Visit: Quarterly nephrology follow-up. ESRD on hemodialysis x 5 years.
Vitals: BP 142/88 mmHg, HR 74 bpm. Weight 84.2 kg (dry weight 83.8 kg).
Labs reviewed: Hemoglobin 9.8 g/dL (on EPO 4000 units 3x/week), Kt/V 1.4 (adequate dialysis), Phosphorus 5.1 mg/dL (elevated), Potassium 4.8 mEq/L (high normal).
Current medications: EPO, sevelamer, amlodipine 10mg QD, lisinopril 20mg QD.
Assessment: ESRD on HD, adequately dialyzed. Mild fluid retention (0.4 kg over dry weight). Anemia of CKD, stable on current EPO dose. Phosphorus mildly elevated, compliance with phosphate binder discussed.
Plan: Continue current dialysis regimen. EPO dose unchanged. Reinforce phosphate binder compliance. Repeat labs in 3 months. Follow up in 3 months.""",
        "codes": "N18.6, Z99.2, E87.70, E83.39, 99214"
    },
    "Case 3: Telehealth Psych Session — Documentation Gaps": {
        "note": """Patient: Derek W., 29M
Visit: Follow-up psychotherapy session via video call.
Diagnosis: Anxiety NOS.
Session content: Patient reported ongoing anxiety at work. Discussed coping strategies. CBT techniques reviewed. Patient engaged and receptive.
Plan: Continue weekly sessions. Refill Lexapro 10mg requested, sent to pharmacy.""",
        "codes": "F41.9, 90837, 99214, F32.9"
    }
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_model(key: str, model_id: str = "gemini-2.5-flash-lite"):
    genai.configure(api_key=key)
    return genai.GenerativeModel(model_id)

@st.cache_data(ttl=300, show_spinner=False)
def fetch_available_models(key: str):
    SKIP = ["embedding","imagen","tts","aqa","veo","lyria","code-gecko",
            "nano-banana","live","translate","clip","audio-dialog","native-audio"]
    try:
        genai.configure(api_key=key)
        result = []
        for m in genai.list_models():
            if "generateContent" not in m.supported_generation_methods:
                continue
            if any(kw in m.name.lower() for kw in SKIP):
                continue
            result.append((m.name.replace("models/",""), m.display_name))
        return sorted(result, key=lambda x: x[1])
    except Exception:
        return []

def parse_json(text: str):
    cleaned = re.sub(r"```(?:json)?","",text).strip().rstrip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"[\[{].*[\]}]", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise

def extract_text_from_upload(uploaded_file):
    """Extract text from PDF, DOCX, TXT, or image. Returns (text, method) or (None, error_message)."""
    name = uploaded_file.name.lower()
    data = uploaded_file.read()
    try:
        if name.endswith(".txt"):
            return data.decode("utf-8", errors="ignore"), "text file"

        elif name.endswith(".docx"):
            import docx
            doc = docx.Document(io.BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
            return (text, "docx") if text else (None, "No readable text found in this DOCX file.")

        elif name.endswith(".pdf"):
            import pdfplumber
            text_parts = []
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text_parts.append(t)
            text = "\n".join(text_parts).strip()
            if text:
                return text, "PDF text layer"
            # No text layer found — attempt OCR on scanned PDF
            try:
                from pdf2image import convert_from_bytes
                import pytesseract
                images = convert_from_bytes(data)
                ocr_text = [pytesseract.image_to_string(img) for img in images]
                text = "\n".join(ocr_text).strip()
                if text:
                    return text, "PDF via OCR (scanned document)"
                return None, "No text could be extracted from this PDF, even with OCR."
            except Exception as ocr_err:
                return None, (
                    "This PDF has no text layer (likely scanned) and OCR is unavailable on this machine. "
                    "Install Tesseract OCR and poppler to enable scanned-document support, or paste the text manually. "
                    f"({str(ocr_err)[:100]})"
                )

        elif name.endswith((".png", ".jpg", ".jpeg")):
            try:
                import pytesseract
                from PIL import Image
                img = Image.open(io.BytesIO(data))
                text = pytesseract.image_to_string(img).strip()
                return (text, "image via OCR") if text else (None, "No text detected in this image.")
            except Exception as ocr_err:
                return None, (
                    "OCR is unavailable on this machine. Install Tesseract OCR to read text from images, "
                    f"or paste the text manually. ({str(ocr_err)[:100]})"
                )

        else:
            return None, "Unsupported file type. Use PDF, DOCX, TXT, PNG, or JPG."

    except Exception as e:
        return None, f"Could not read this file: {str(e)}"

def rule_type_style(rt: str):
    rt_lower = rt.lower()
    if "exclusion" in rt_lower:
        return "rule-card rule-card-excl", "#DC2626", "Exclusion"
    elif "frequency" in rt_lower or "limit" in rt_lower:
        return "rule-card rule-card-freq", "#D97706", "Frequency Limit"
    elif "prior auth" in rt_lower or "authorization" in rt_lower:
        return "rule-card rule-card-auth", "#7C3AED", "Prior Auth Required"
    else:
        return "rule-card", "#1E40AF", "Required Condition"

def risk_badge(level: str):
    colors = {"Low":("#059669","#F0FFF4"),"Medium":("#D97706","#FFFBEB"),
              "High":("#DC2626","#FFF5F5"),"Critical":("#7B0000","#FFF0F0")}
    c, bg = colors.get(level, ("#888","#F5F5F5"))
    return f'<span style="background:{bg};color:{c};padding:2px 9px;border-radius:10px;font-size:0.72em;font-weight:700;border:1px solid {c}30">{level}</span>'

def denial_badge(level: str):
    return risk_badge(level)

def score_bar(score: int):
    pct = score * 10
    color = "#059669" if score <= 3 else "#D97706" if score <= 6 else "#DC2626"
    return f"""<div style="display:flex;align-items:center;gap:8px;margin-top:4px">
        <div style="flex:1;background:#eee;border-radius:4px;height:7px">
            <div style="width:{pct}%;background:{color};height:7px;border-radius:4px"></div>
        </div>
        <span style="font-size:0.85em;font-weight:700;color:{color};min-width:24px">{score}/10</span>
    </div>"""

def risk_card_class(level: str):
    return {"Low":"risk-card-low","Medium":"risk-card-med","High":"risk-card-hi","Critical":"risk-card-crit"}.get(level,"risk-card-med")

# ── Session State ─────────────────────────────────────────────────────────────
for _k, _v in {"m1_result": None, "m2_result": None}.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ── Force sidebar open ────────────────────────────────────────────────────────
components.html("""
<script>
function tryExpand() {
    try {
        var d = window.parent.document;
        var btn = d.querySelector('[data-testid="collapsedControl"] button');
        if (btn) { btn.click(); return true; }
        return false;
    } catch(e) { return false; }
}
if (!tryExpand()) {
    setTimeout(tryExpand, 300);
    setTimeout(tryExpand, 800);
}
</script>
""", height=0, scrolling=False)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:5px 0 3px 0;'>
        <span style='font-size:1.55em;font-weight:900;color:#BFDBFE;letter-spacing:3px;'>POLICY</span><span
              style='font-size:1.55em;font-weight:900;color:#60A5FA;'>IQ</span>
        <div style='font-size:0.6em;margin-top:2px;letter-spacing:1.5px;text-transform:uppercase;color:#6B9AE8;'>
            Payer Policy Intelligence AI
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    api_key = st.text_input("Gemini API Key", type="password",
                            placeholder="AIza...", help="Free key at aistudio.google.com")

    selected_model_id = "gemini-2.5-flash-lite"
    if api_key:
        with st.spinner("Loading models..."):
            models_list = fetch_available_models(api_key)
        if models_list:
            model_display_to_id = {disp: mid for mid, disp in models_list}
            preferred = ["Gemini 3 Flash Preview","Gemini 3.1 Flash Lite","Gemini 2.5 Flash Lite","Gemini 3 Flash","Gemini 2.5 Flash"]
            default_display = next((p for p in preferred if p in model_display_to_id),
                                   list(model_display_to_id.keys())[0])
            default_idx = list(model_display_to_id.keys()).index(default_display)
            st.markdown("### Model")
            selected_display = st.selectbox("select_model", options=list(model_display_to_id.keys()),
                                            index=default_idx, label_visibility="collapsed")
            selected_model_id = model_display_to_id[selected_display]
            st.markdown(f'<div style="font-size:0.68em;color:#4B7AC8;margin-top:-4px;font-family:monospace">{selected_model_id}</div>',
                        unsafe_allow_html=True)
            if st.button("Refresh Models"):
                st.cache_data.clear()
                st.rerun()
        else:
            st.warning("Could not load models. Check your API key.")

    st.markdown("---")
    st.markdown("### Analysis Mode")
    mode = st.radio("mode_select",
                    options=["Mode 1: Policy Decoder","Mode 2: Claim Denial Risk Scorer"],
                    label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### Product Roadmap")
    st.markdown('<div style="font-size:0.74em;margin-bottom:10px;color:#6B9AE8;">Full-scale capabilities beyond this POC. Ask in the interview.</div>',
                unsafe_allow_html=True)

    with st.expander("🔒 Prior Auth Checklist Builder"):
        st.markdown("""
        <div style='font-size:0.78em;line-height:1.65;color:#BFDBFE;'>
        <b style='color:#93C5FD;'>What it does:</b> Enter any procedure code and a payer name,
        get the exact prior authorization documentation checklist required for approval — specific
        clinical criteria, required attachments, and typical review timeline for that payer.<br><br>
        <b style='color:#93C5FD;'>What it needs:</b> A payer-specific prior auth requirements database
        and a retrieval layer mapping CPT codes to each payer's current auth criteria.<br><br>
        <b style='color:#93C5FD;'>Why not here:</b> Requires live payer policy data feeds and a
        structured database not available in a stateless POC.
        </div>""", unsafe_allow_html=True)

    with st.expander("🔒 Authorization Denial Pattern Analyzer"):
        st.markdown("""
        <div style='font-size:0.78em;line-height:1.65;color:#BFDBFE;'>
        <b style='color:#93C5FD;'>What it does:</b> Paste denial letters from multiple payers
        for the same procedure. The system extracts the common clinical language patterns across
        all denials, identifies exactly what each payer is requiring, and generates a single
        universal documentation template that satisfies all of them simultaneously.<br><br>
        <b style='color:#93C5FD;'>What it needs:</b> Multi-document ingestion, cross-denial
        pattern extraction, and a template generation layer trained on payer denial language.<br><br>
        <b style='color:#93C5FD;'>Why not here:</b> Requires multi-document reasoning across
        variable-length denial letters — feasible with RAG but out of scope for a two-day POC.
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div style="font-size:0.66em;text-align:center;color:#4B7AC8;">POC prototype only. Not for clinical or legal use.</div>',
                unsafe_allow_html=True)

# ── Page Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding-bottom:14px;border-bottom:3px solid #1E40AF;margin-bottom:22px;'>
    <h1 style='color:#0C1A3A;margin:0 0 2px 0;font-size:2.2em;letter-spacing:1px;'>PolicyIQ</h1>
    <p style='color:#1E40AF;margin:0;font-size:0.97em;font-weight:500;'>
        Payer Policy Intelligence, Powered by AI
    </p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# MODE 1: Policy Decoder
# ══════════════════════════════════════════════════════════════════════════════
if "Mode 1" in mode:
    st.subheader("Payer Policy Decoder")
    st.markdown(
        "Paste any payer medical policy document. PolicyIQ extracts every coverage condition, "
        "documentation requirement, exclusion, and frequency limit as a structured checklist "
        "a coder can verify against before submitting a claim."
    )

    case1_choice = st.selectbox(
        "Load a sample policy or paste your own below",
        options=["-- Paste your own policy --"] + list(MODE1_SAMPLES.keys()),
        key="m1_case_sel"
    )

    m1_upload = st.file_uploader(
        "Or upload the policy document (PDF, DOCX, TXT, PNG, JPG)",
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
        key="m1_upload",
        help="Scanned PDFs and images are read via OCR automatically if no text layer is found."
    )

    policy_val = MODE1_SAMPLES.get(case1_choice, "") if case1_choice != "-- Paste your own policy --" else ""
    m1_upload_suffix = "nofile"
    if m1_upload is not None:
        extracted, method_or_err = extract_text_from_upload(m1_upload)
        if extracted:
            st.success(f"Extracted text from {m1_upload.name} via {method_or_err}.")
            policy_val = extracted
            m1_upload_suffix = m1_upload.name
        else:
            st.error(method_or_err)

    policy_text = st.text_area("Payer Policy Document", value=policy_val, height=220,
                               placeholder="Paste any payer coverage policy, LCD, or NCD document here.",
                               key=f"m1_note_{case1_choice}_{m1_upload_suffix}")

    col_run, col_clr = st.columns([4,1])
    run1 = col_run.button("Decode Policy", disabled=not bool(api_key), use_container_width=True)
    if col_clr.button("Clear", key="m1_clear", use_container_width=True):
        st.session_state.m1_result = None
        st.rerun()
    if not api_key:
        st.info("Enter your Gemini API key in the sidebar to run the analysis.")

    if run1 and api_key:
        with st.spinner("Extracting coverage rules and documentation requirements..."):
            try:
                model = get_model(api_key, selected_model_id)
                prompt = f"""You are a healthcare payer policy analyst. Extract and structure every coverage rule from the payer policy document below.

Return ONLY a valid JSON object, no markdown fences:
{{
  "policy_summary": "one sentence: what this policy covers and for whom",
  "policy_id": "policy ID if mentioned, else null",
  "effective_date": "if mentioned, else null",
  "affected_codes": ["all CPT codes", "ICD-10 codes", "HCPCS codes mentioned in policy"],
  "coverage_rules": [
    {{
      "rule_id": "R1",
      "plain_english": "the condition in plain English a coder or physician can act on",
      "documentation_required": "exactly what must be in the chart or record to satisfy this rule",
      "code_affected": "specific CPT/ICD-10/HCPCS code, or 'All covered services'",
      "rule_type": "Required Condition|Exclusion|Frequency Limit|Prior Auth Required|Documentation Required",
      "denial_risk_if_missing": "High|Medium|Low"
    }}
  ],
  "exclusions": ["list each explicit exclusion as a plain English statement"],
  "frequency_limits": ["list each time-based restriction as a plain English statement"],
  "prior_auth_required_for": ["procedures or services requiring prior authorization"],
  "billing_alert": "one critical billing note, or null if none",
  "pre_submission_checklist": [
    {{
      "item": "a single literal yes/no checkable action a coder performs before submitting, phrased as a checklist line (e.g. 'Resting ECG performed and documented within 30 days of request')",
      "applies_to_code": "the specific code this checklist item gates, or 'All claims under this policy'",
      "critical": true or false
    }}
  ]
}}

For pre_submission_checklist: derive 4-8 concrete checklist items directly from the coverage_rules and frequency_limits above. Each item must be a single literal action a coder can check off, not a restatement of the rule category. Mark critical=true for any item tied to a High denial_risk_if_missing or any Prior Auth Required rule.

Policy Document:
\"\"\"
{policy_text}
\"\"\"

Return only the JSON object."""

                resp = model.generate_content(prompt)
                st.session_state.m1_result = parse_json(resp.text)

            except json.JSONDecodeError:
                st.error("Could not parse model response. Please try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    if st.session_state.get("m1_result"):
        data = st.session_state.m1_result

        # Summary banner
        st.markdown(f"""
        <div style='background:#EFF6FF;border:1.5px solid #1E40AF;border-radius:8px;padding:14px 18px;margin-bottom:18px;'>
            <div style='display:flex;justify-content:space-between;align-items:center;'>
                <strong style='color:#1E3A8A;font-size:1.05em;'>
                    {data.get("policy_summary","")}
                </strong>
                {"<span style='font-size:0.8em;color:#6B9AE8;'>Policy ID: " + data.get("policy_id","") + "</span>" if data.get("policy_id") else ""}
            </div>
            {"<div style='color:#555;font-size:0.85em;margin-top:4px;'>Effective: " + data.get("effective_date","") + "</div>" if data.get("effective_date") else ""}
        </div>
        """, unsafe_allow_html=True)

        # Affected codes
        codes = data.get("affected_codes", [])
        if codes:
            st.markdown("**Codes Covered by This Policy:**")
            codes_html = " ".join([
                f'<span style="background:#EFF6FF;color:#1E40AF;padding:3px 10px;border-radius:4px;font-size:0.82em;font-weight:600;margin:2px;display:inline-block;border:1px solid #BFDBFE">{c}</span>'
                for c in codes
            ])
            st.markdown(codes_html, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        # Rules
        rules = data.get("coverage_rules", [])
        if rules:
            st.markdown(f"#### Coverage Rules ({len(rules)} extracted)")
            left, right = st.columns(2)
            for i, rule in enumerate(rules):
                css_class, color, label = rule_type_style(rule.get("rule_type",""))
                denial = rule.get("denial_risk_if_missing","")
                html = f"""
                <div class='{css_class}'>
                    <div style='display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px;'>
                        <span style='font-size:0.75em;font-weight:700;color:{color};background:{color}15;padding:2px 8px;border-radius:4px'>{rule.get("rule_id","")} — {label}</span>
                        <div style='display:flex;gap:4px;align-items:center;'>
                            <span style='font-size:0.7em;color:#888;'>Denial risk if missing:</span>
                            {denial_badge(denial)}
                        </div>
                    </div>
                    <div style='font-size:0.93em;font-weight:600;color:#1a1a1a;margin-bottom:5px;'>{rule.get("plain_english","")}</div>
                    <div style='font-size:0.82em;color:#555;margin-bottom:4px;'><strong>Documentation required:</strong> {rule.get("documentation_required","")}</div>
                    <div style='font-size:0.78em;color:#888;'>Applies to: <strong>{rule.get("code_affected","")}</strong></div>
                </div>"""
                if i % 2 == 0:
                    left.markdown(html, unsafe_allow_html=True)
                else:
                    right.markdown(html, unsafe_allow_html=True)

        # Exclusions, frequency limits, prior auth
        excl = data.get("exclusions", [])
        freq = data.get("frequency_limits", [])
        auth = data.get("prior_auth_required_for", [])
        alert = data.get("billing_alert")

        col_a, col_b = st.columns(2)
        if excl:
            with col_a:
                st.markdown("#### Explicit Exclusions")
                for e in excl:
                    st.markdown(f"""<div style='background:#FFF5F5;border-left:4px solid #DC2626;padding:8px 12px;border-radius:0 6px 6px 0;margin:5px 0;font-size:0.88em;color:#7B1A1A;'>🚫 {e}</div>""",
                                unsafe_allow_html=True)
        if freq:
            with col_b:
                st.markdown("#### Frequency Limits")
                for f in freq:
                    st.markdown(f"""<div style='background:#FFFBEB;border-left:4px solid #D97706;padding:8px 12px;border-radius:0 6px 6px 0;margin:5px 0;font-size:0.88em;color:#78350F;'>⏱ {f}</div>""",
                                unsafe_allow_html=True)
        if auth:
            st.markdown("#### Prior Authorization Required For")
            auth_html = " ".join([f'<span style="background:#F5F3FF;color:#5B21B6;padding:4px 12px;border-radius:5px;font-size:0.83em;font-weight:600;margin:2px;display:inline-block;border:1px solid #C4B5FD">🔐 {a}</span>' for a in auth])
            st.markdown(auth_html, unsafe_allow_html=True)

        if alert:
            st.markdown("---")
            st.warning(f"**Billing Alert:** {alert}")

        # Pre-Submission Compliance Checklist
        checklist = data.get("pre_submission_checklist", [])
        if checklist:
            st.markdown("---")
            st.markdown("#### Pre-Submission Compliance Checklist")
            st.markdown(
                "<small style='color:#888;'>Run through this before submitting any claim under this policy. "
                "Items marked critical have High denial risk or require prior authorization.</small>",
                unsafe_allow_html=True
            )
            critical_items = [c for c in checklist if c.get("critical")]
            standard_items = [c for c in checklist if not c.get("critical")]

            for item in critical_items + standard_items:
                is_crit = item.get("critical", False)
                border_c = "#DC2626" if is_crit else "#1E40AF"
                bg_c = "#FFF5F5" if is_crit else "#F8FAFF"
                tag = '<span style="background:#DC2626;color:white;padding:1px 7px;border-radius:4px;font-size:0.68em;font-weight:700;margin-left:8px;">CRITICAL</span>' if is_crit else ""
                st.markdown(f"""
                <div style="background:{bg_c};border:1px solid {border_c}30;border-left:4px solid {border_c};
                            border-radius:0 6px 6px 0;padding:9px 14px;margin:6px 0;display:flex;align-items:flex-start;gap:10px;">
                    <span style="font-size:1.1em;color:{border_c};line-height:1;">☐</span>
                    <div>
                        <div style="font-size:0.9em;color:#1a1a1a;">{item.get("item","")}{tag}</div>
                        <div style="font-size:0.76em;color:#888;margin-top:2px;">Applies to: {item.get("applies_to_code","")}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            crit_count = len(critical_items)
            if crit_count:
                st.markdown(f"""
                <div style="margin-top:10px;background:#FFF5F5;border:1px solid #DC2626;border-radius:6px;padding:8px 14px;font-size:0.85em;color:#7B1A1A;">
                    {crit_count} critical item{'s' if crit_count != 1 else ''} on this checklist. Missing any of these makes denial highly likely.
                </div>
                """, unsafe_allow_html=True)

        st.success(f"Policy decoded. {len(rules)} coverage rules extracted. Review all rules before claim submission.")

# ══════════════════════════════════════════════════════════════════════════════
# MODE 2: Claim Denial Risk Scorer
# ══════════════════════════════════════════════════════════════════════════════
elif "Mode 2" in mode:
    st.subheader("Claim Denial Risk Scorer")
    st.markdown(
        "Paste a clinical note and the codes you plan to submit on the claim. "
        "PolicyIQ scores each code on denial risk before submission, identifies documentation gaps, "
        "and suggests specific language the physician can add to reduce denial likelihood."
    )

    case2_choice = st.selectbox(
        "Load a sample or enter your own below",
        options=["-- Enter your own --"] + list(MODE2_SAMPLES.keys()),
        key="m2_case_sel"
    )

    if case2_choice != "-- Enter your own --":
        default_note2 = MODE2_SAMPLES[case2_choice]["note"]
        default_codes2 = MODE2_SAMPLES[case2_choice]["codes"]
    else:
        default_note2 = ""
        default_codes2 = ""

    col_note, col_codes = st.columns([3, 2])
    with col_note:
        note2_upload = st.file_uploader(
            "Or upload the clinical note (PDF, DOCX, TXT, PNG, JPG)",
            type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
            key="m2_note_upload"
        )
        note2_upload_suffix = "nofile"
        if note2_upload is not None:
            extracted, method_or_err = extract_text_from_upload(note2_upload)
            if extracted:
                st.success(f"Extracted via {method_or_err}.")
                default_note2 = extracted
                note2_upload_suffix = note2_upload.name
            else:
                st.error(method_or_err)

        note2 = st.text_area("Clinical Note", value=default_note2, height=220,
                             placeholder="Paste the clinical note for the visit being billed.",
                             key=f"m2_note_{case2_choice}_{note2_upload_suffix}")
    with col_codes:
        codes_upload = st.file_uploader(
            "Or upload the claim document (PDF, DOCX, TXT, PNG, JPG)",
            type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
            key="m2_codes_upload"
        )
        codes_upload_suffix = "nofile"
        if codes_upload is not None:
            extracted, method_or_err = extract_text_from_upload(codes_upload)
            if extracted:
                st.success(f"Extracted via {method_or_err}.")
                default_codes2 = extracted
                codes_upload_suffix = codes_upload.name
            else:
                st.error(method_or_err)

        codes_raw = st.text_area("Proposed Claim Codes",
                                 value=default_codes2, height=100,
                                 placeholder="E11.9, 99213, 93000\n\nComma-separated ICD-10 and CPT codes.",
                                 key=f"m2_codes_{case2_choice}_{codes_upload_suffix}")
        st.markdown("""
        <div class='info-box'>
            <strong>Pre-submission scoring</strong><br><br>
            Each code is scored 1-10 on denial likelihood based on how well the clinical note supports it.
            Gaps are identified <em>before</em> the claim is submitted — when a physician addendum can still fix them.
        </div>""", unsafe_allow_html=True)

    col_run2, col_clr2 = st.columns([4,1])
    run2 = col_run2.button("Score Denial Risk", disabled=not bool(api_key), use_container_width=True)
    if col_clr2.button("Clear", key="m2_clear", use_container_width=True):
        st.session_state.m2_result = None
        st.rerun()
    if not api_key:
        st.info("Enter your Gemini API key in the sidebar to run the scoring.")

    if run2 and api_key:
        with st.spinner("Scoring each code against clinical documentation..."):
            try:
                model = get_model(api_key, selected_model_id)
                codes = [c.strip() for c in codes_raw.split(",") if c.strip()]

                prompt = f"""You are a clinical billing specialist and denial prevention expert. Score each proposed claim code on denial risk based on how well the clinical note supports it.

Scoring scale 1-10:
1-3 = Low denial risk (well documented in the note)
4-6 = Medium denial risk (partially documented, some gaps)
7-9 = High denial risk (significant documentation gaps)
10 = Critical (virtually no note support, near-certain denial)

Return ONLY a valid JSON object, no markdown:
{{
  "overall_risk": "Low|Medium|High|Critical",
  "overall_risk_reason": "one sentence summary",
  "overall_score": integer 1-10,
  "codes": [
    {{
      "code": "string",
      "code_type": "ICD-10|CPT|HCPCS",
      "description": "standard clinical description for this code",
      "denial_risk_score": integer 1-10,
      "risk_level": "Low|Medium|High|Critical",
      "reason": "why this score — one sentence citing the note specifically",
      "documentation_gap": "what is missing or weak in the note that increases denial risk, or null",
      "suggested_addition": "specific language the physician could add to the note to reduce denial risk, or null if well documented"
    }}
  ],
  "pre_submission_action": "specific recommended action before submitting this claim"
}}

Clinical Note:
\"\"\"
{note2}
\"\"\"

Proposed Codes: {', '.join(codes)}

Return only the JSON object."""

                resp = model.generate_content(prompt)
                data = parse_json(resp.text)
                st.session_state.m2_result = data

            except json.JSONDecodeError:
                st.error("Could not parse model response. Please try again.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    if st.session_state.get("m2_result"):
        data = st.session_state.m2_result
        results = data.get("codes", [])
        overall = data.get("overall_risk","")
        overall_score = data.get("overall_score", 0)
        overall_reason = data.get("overall_risk_reason","")

        risk_colors = {"Low":"#059669","Medium":"#D97706","High":"#DC2626","Critical":"#7B0000"}
        rc = risk_colors.get(overall,"#888")

        # Overall risk banner
        st.markdown(f"""
        <div style='background:{rc}15;border:2px solid {rc};border-radius:8px;padding:14px 18px;margin-bottom:18px;'>
            <div style='display:flex;justify-content:space-between;align-items:center;'>
                <strong style='color:{rc};font-size:1.1em;'>Overall Claim Risk: {overall}</strong>
                <span style='background:{rc};color:white;padding:4px 14px;border-radius:10px;font-size:0.82em;font-weight:700;'>Score {overall_score}/10</span>
            </div>
            <div style='color:#444;font-size:0.9em;margin-top:6px;'>{overall_reason}</div>
        </div>
        """, unsafe_allow_html=True)

        # Metrics
        high_risk = [r for r in results if r.get("risk_level") in ["High","Critical"]]
        low_risk = [r for r in results if r.get("risk_level") == "Low"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Codes Reviewed", len(results))
        m2.metric("Low Risk", len(low_risk))
        m3.metric("High/Critical", len(high_risk))
        m4.metric("Pre-Sub Score", f"{overall_score}/10")

        st.markdown("---")

        if high_risk:
            st.error(f"{len(high_risk)} code(s) at High or Critical denial risk. Physician addendum recommended before submission.")

        # Code cards — high risk first
        st.markdown("#### Code-by-Code Analysis")
        for item in sorted(results, key=lambda x: -x.get("denial_risk_score", 0)):
            lvl = item.get("risk_level","Medium")
            css = risk_card_class(lvl)
            score = item.get("denial_risk_score", 0)
            gap = item.get("documentation_gap")
            sugg = item.get("suggested_addition")
            code_type = item.get("code_type","")
            type_c = "#1E40AF" if code_type == "ICD-10" else "#059669" if code_type == "CPT" else "#7C3AED"

            gap_html = f'<div style="margin-top:8px;background:#FFF3CD;border-radius:5px;padding:7px 10px;font-size:0.84em;color:#78350F;"><strong>Gap:</strong> {gap}</div>' if gap else ""
            sugg_html = f'<div style="margin-top:6px;background:#F0FFF4;border-radius:5px;padding:7px 10px;font-size:0.84em;color:#1A5E35;"><strong>Suggested addition:</strong> <em>"{sugg}"</em></div>' if sugg else ""

            st.markdown(
                f"<div class='{css}'>"
                f"<div style='display:flex;justify-content:space-between;align-items:flex-start;'>"
                f"<div>"
                f"<span style='background:{type_c};color:white;padding:1px 7px;border-radius:4px;font-size:0.73em;font-weight:700;'>{code_type}</span>"
                f"&nbsp;<strong style='font-size:1.02em;'>{item.get('code','')} — {item.get('description','')}</strong>"
                f"</div>"
                f"{risk_badge(lvl)}"
                f"</div>"
                f"{score_bar(score)}"
                f"<div style='color:#555;font-size:0.9em;margin-top:8px;'>{item.get('reason','')}</div>"
                f"{gap_html}{sugg_html}"
                f"</div>",
                unsafe_allow_html=True
            )

        if data.get("pre_submission_action"):
            st.markdown("---")
            action = data["pre_submission_action"]
            if overall in ["High","Critical"]:
                st.error(f"**Recommended Action:** {action}")
            elif overall == "Medium":
                st.warning(f"**Recommended Action:** {action}")
            else:
                st.success(f"**Recommended Action:** {action}")
