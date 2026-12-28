import os
import re
import math
import joblib
import streamlit as st

st.set_page_config(
    page_title="FraudGuard — Job Posting Verification",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Hide sidebar & default Streamlit chrome */
        [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
        #MainMenu, footer, header { visibility: hidden; }

        /* Layered light canvas */
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
        }
        .block-container {
            max-width: 820px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* Top bar */
        .fg-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 1.25rem;
            margin-bottom: 1.75rem;
            border-bottom: 1px solid #E2E8F0;
        }
        .fg-brand {
            display: flex;
            align-items: center;
            gap: 0.65rem;
        }
        .fg-logo {
            width: 30px;
            height: 30px;
            border-radius: 7px;
            background: #0F172A;
            color: #FFFFFF;
            font-weight: 700;
            font-size: 0.78rem;
            display: flex;
            align-items: center;
            justify-content: center;
            letter-spacing: 0.03em;
        }
        .fg-brand-name {
            font-size: 1.02rem;
            font-weight: 650;
            color: #0F172A;
            letter-spacing: -0.015em;
        }
        .fg-model-pill {
            font-size: 0.73rem;
            font-weight: 500;
            color: #475569;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
        }

        /* Hero text */
        .fg-hero-title {
            font-size: 1.85rem;
            font-weight: 700;
            color: #0F172A;
            letter-spacing: -0.025em;
            line-height: 1.2;
            margin-bottom: 0.45rem;
        }
        .fg-hero-sub {
            font-size: 0.96rem;
            color: #64748B;
            line-height: 1.55;
            margin-bottom: 1.5rem;
        }

        /* Elevated composer card wrapper */
        .fg-section-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.5rem;
        }

        /* Text area */
        .stTextArea textarea {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
            font-size: 0.94rem !important;
            line-height: 1.6 !important;
            padding: 1rem 1.1rem !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
        }
        .stTextArea textarea:focus {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
        }

        /* Buttons */
        .stButton > button {
            background-color: #FFFFFF !important;
            color: #334155 !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 8px !important;
            font-size: 0.84rem !important;
            font-weight: 500 !important;
            padding: 0.48rem 0.95rem !important;
            white-space: nowrap !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            background-color: #F1F5F9 !important;
            border-color: #94A3B8 !important;
            color: #0F172A !important;
        }
        .stButton > button[kind="primary"] {
            background-color: #0F172A !important;
            color: #FFFFFF !important;
            border: 1px solid #0F172A !important;
            font-weight: 600 !important;
            padding: 0.65rem 1.2rem !important;
            font-size: 0.92rem !important;
            box-shadow: 0 2px 4px rgba(15, 23, 42, 0.12);
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #1E293B !important;
            border-color: #1E293B !important;
        }

        /* Result Card */
        .fg-result {
            margin-top: 1.5rem;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .fg-result-fake { border-top: 3px solid #DC2626; }
        .fg-result-gen  { border-top: 3px solid #059669; }

        .fg-result-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.35rem;
        }
        .fg-verdict {
            font-size: 1.2rem;
            font-weight: 700;
            color: #0F172A;
            letter-spacing: -0.015em;
        }
        .fg-badge {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            padding: 0.28rem 0.7rem;
            border-radius: 999px;
        }
        .fg-badge-fake { background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; }
        .fg-badge-gen  { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }

        .fg-desc {
            font-size: 0.9rem;
            color: #475569;
            margin-bottom: 1.1rem;
            line-height: 1.5;
        }

        /* Risk meter bar */
        .fg-bar-wrap {
            margin-bottom: 1.15rem;
        }
        .fg-bar-labels {
            display: flex;
            justify-content: space-between;
            font-size: 0.74rem;
            color: #64748B;
            margin-bottom: 0.35rem;
            font-weight: 500;
        }
        .fg-bar-track {
            width: 100%;
            height: 8px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
        }
        .fg-bar-fill-fake {
            height: 100%;
            background: linear-gradient(90deg, #F59E0B, #DC2626);
            border-radius: 999px;
        }
        .fg-bar-fill-gen {
            height: 100%;
            background: linear-gradient(90deg, #10B981, #059669);
            border-radius: 999px;
        }

        /* Metrics row */
        .fg-metrics {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #F1F5F9;
        }
        .fg-metric-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.2rem;
            font-weight: 500;
        }
        .fg-metric-val {
            font-size: 1.05rem;
            font-weight: 650;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }

        .fg-note {
            margin-top: 0.9rem;
            padding: 0.75rem 0.95rem;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            font-size: 0.79rem;
            color: #64748B;
            line-height: 1.5;
        }

        /* Benchmark footer strip */
        .fg-stats-strip {
            margin-top: 2.25rem;
            padding: 1rem 1.25rem;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            text-align: center;
        }
        .fg-stat-num {
            font-size: 1rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }
        .fg-stat-lbl {
            font-size: 0.73rem;
            color: #64748B;
            margin-top: 0.1rem;
        }
        .fg-footer {
            margin-top: 1.25rem;
            text-align: center;
            font-size: 0.76rem;
            color: #94A3B8;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_model():
    return joblib.load(os.path.join("models", "best_model_pipeline.joblib"))


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def margin_to_pct(margin: float) -> float:
    return round(100.0 / (1.0 + math.exp(-2.0 * margin)), 1)


model = load_model()

if "job_text" not in st.session_state:
    st.session_state.job_text = ""

SAMPLE_GENUINE = (
    "Systems Limited is hiring a Senior Software Engineer in Lahore. "
    "Bachelor's degree in Computer Science or Software Engineering from an HEC recognized university. "
    "3+ years of hands-on experience in .NET Core, C#, REST APIs, and SQL Server. "
    "Competitive salary, medical insurance, provident fund, and annual bonus. "
    "Apply via our official careers portal."
)

SAMPLE_SCAM = (
    "Urgent hiring notification. Earn PKR 3,000 to PKR 15,000 daily by working 30 minutes "
    "liking YouTube videos. Immediately transfer PKR 1,500 via JazzCash or Easypaisa "
    "to a personal mobile account number for ID card processing before your slot expires."
)

# Top nav bar
st.markdown(
    """
    <div class="fg-nav">
        <div class="fg-brand">
            <div class="fg-logo">FG</div>
            <div class="fg-brand-name">FraudGuard</div>
        </div>
        <div class="fg-model-pill">Model: Exp_10 · LinearSVC (EMSCAD + Synthetic)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Hero
st.markdown('<div class="fg-hero-title">Verify a job advertisement</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="fg-hero-sub">'
    'Cross-domain NLP screening for English-language job postings across international '
    'and Pakistani recruitment formats.'
    '</div>',
    unsafe_allow_html=True,
)

# Action buttons (widened so zero text truncates)
c1, c2, c3, _ = st.columns([2.0, 1.8, 0.9, 1.3])
with c1:
    if st.button("Load genuine sample", use_container_width=True):
        st.session_state.job_text = SAMPLE_GENUINE
with c2:
    if st.button("Load scam sample", use_container_width=True):
        st.session_state.job_text = SAMPLE_SCAM
with c3:
    if st.button("Clear", use_container_width=True):
        st.session_state.job_text = ""

st.markdown('<div style="height: 0.35rem;"></div>', unsafe_allow_html=True)
st.markdown('<div class="fg-section-label">Job Posting Text</div>', unsafe_allow_html=True)

text_input = st.text_area(
    "Job Posting Text",
    value=st.session_state.job_text,
    height=195,
    placeholder="Paste the job title, description, requirements, salary details, and application instructions...",
    label_visibility="collapsed",
)
st.session_state.job_text = text_input

if st.button("Analyze posting", type="primary", use_container_width=True):
    cleaned = clean_text(text_input)
    if not cleaned:
        st.warning("Paste a job advertisement before running the analysis.")
    else:
        score = float(model.decision_function([cleaned])[0])
        is_fake = score >= 0.0
        risk_pct = margin_to_pct(score)
        token_count = len(cleaned.split())

        if is_fake:
            card_cls = "fg-result fg-result-fake"
            badge_cls = "fg-badge fg-badge-fake"
            badge_txt = "High Risk"
            verdict = "Potentially Fraudulent"
            desc = "This posting shares linguistic or advance-fee patterns strongly associated with recruitment scams."
            bar_cls = "fg-bar-fill-fake"
        else:
            card_cls = "fg-result fg-result-gen"
            badge_cls = "fg-badge fg-badge-gen"
            badge_txt = "Low Risk"
            verdict = "Likely Genuine"
            desc = "This posting aligns with standard professional and institutional recruitment language."
            bar_cls = "fg-bar-fill-gen"

        st.markdown(
            f"""
            <div class="{card_cls}">
                <div class="fg-result-top">
                    <div class="fg-verdict">{verdict}</div>
                    <span class="{badge_cls}">{badge_txt}</span>
                </div>
                <div class="fg-desc">{desc}</div>
                <div class="fg-bar-wrap">
                    <div class="fg-bar-labels">
                        <span>Estimated Fraud Risk</span>
                        <span>{risk_pct:.1f}%</span>
                    </div>
                    <div class="fg-bar-track">
                        <div class="{bar_cls}" style="width: {max(risk_pct, 2)}%;"></div>
                    </div>
                </div>
                <div class="fg-metrics">
                    <div>
                        <div class="fg-metric-label">Risk Index</div>
                        <div class="fg-metric-val">{risk_pct:.1f}%</div>
                    </div>
                    <div>
                        <div class="fg-metric-label">Decision Margin</div>
                        <div class="fg-metric-val">{score:+.4f}</div>
                    </div>
                    <div>
                        <div class="fg-metric-label">Tokens Analyzed</div>
                        <div class="fg-metric-val">{token_count}</div>
                    </div>
                </div>
            </div>
            <div class="fg-note">
                <strong>Disclaimer:</strong> This output is a statistical screening indicator, not definitive proof of fraud or legitimacy.
                Always verify employers through official portals and never pay upfront registration or processing fees.
            </div>
            """,
            unsafe_allow_html=True,
        )

# Clean benchmark strip
st.markdown(
    """
    <div class="fg-stats-strip">
        <div>
            <div class="fg-stat-num">0.8571</div>
            <div class="fg-stat-lbl">PK Pilot F1-Score</div>
        </div>
        <div>
            <div class="fg-stat-num">0.8437</div>
            <div class="fg-stat-lbl">EMSCAD Test PR-AUC</div>
        </div>
        <div>
            <div class="fg-stat-num">0 / 8</div>
            <div class="fg-stat-lbl">False Positives (PK Set)</div>
        </div>
    </div>
    <div class="fg-footer">
        FraudGuard · BSCS Project, National University of Modern Languages (NUML), Lahore
    </div>
    """,
    unsafe_allow_html=True,
)
