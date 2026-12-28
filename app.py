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

        /* Airy blue-tinted light canvas */
        .stApp {
            background: linear-gradient(160deg, #EEF2FF 0%, #F8FAFC 45%, #F0FDF4 100%);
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
            padding-bottom: 1.15rem;
            margin-bottom: 1.6rem;
            border-bottom: 1px solid #DBEAFE;
        }
        .fg-brand {
            display: flex;
            align-items: center;
            gap: 0.7rem;
        }
        .fg-logo {
            width: 34px;
            height: 34px;
            border-radius: 9px;
            background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%);
            color: #FFFFFF;
            font-weight: 700;
            font-size: 0.82rem;
            display: flex;
            align-items: center;
            justify-content: center;
            letter-spacing: 0.03em;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.25);
        }
        .fg-brand-name {
            font-size: 1.08rem;
            font-weight: 700;
            color: #0F172A;
            letter-spacing: -0.015em;
        }
        .fg-model-pill {
            font-size: 0.74rem;
            font-weight: 600;
            color: #3730A3;
            background: #EEF2FF;
            border: 1px solid #C7D2FE;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
        }

        /* Hero text */
        .fg-hero-title {
            font-size: 1.95rem;
            font-weight: 800;
            background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 55%, #4F46E5 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.025em;
            line-height: 1.2;
            margin-bottom: 0.45rem;
        }
        .fg-hero-sub {
            font-size: 0.96rem;
            color: #475569;
            line-height: 1.55;
            margin-bottom: 1.5rem;
        }

        /* Section label */
        .fg-section-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #1D4ED8;
            margin-bottom: 0.45rem;
        }

        /* Text area */
        .stTextArea textarea {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1.5px solid #BFDBFE !important;
            border-radius: 12px !important;
            font-size: 0.94rem !important;
            line-height: 1.6 !important;
            padding: 1rem 1.15rem !important;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.06) !important;
        }
        .stTextArea textarea:focus {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.14) !important;
        }

        /* Buttons */
        .stButton > button {
            background-color: #FFFFFF !important;
            color: #1E3A8A !important;
            border: 1px solid #BFDBFE !important;
            border-radius: 9px !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            padding: 0.5rem 0.95rem !important;
            white-space: nowrap !important;
            box-shadow: 0 1px 3px rgba(37, 99, 235, 0.06);
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            background-color: #EFF6FF !important;
            border-color: #3B82F6 !important;
            color: #1D4ED8 !important;
            transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            font-weight: 600 !important;
            padding: 0.7rem 1.25rem !important;
            font-size: 0.94rem !important;
            box-shadow: 0 6px 16px rgba(37, 99, 235, 0.28) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #1D4ED8 0%, #4338CA 100%) !important;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.35) !important;
        }

        /* Result Card */
        .fg-result {
            margin-top: 1.5rem;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.45rem 1.55rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
        }
        .fg-result-fake {
            border-top: 4px solid #DC2626;
            background: linear-gradient(180deg, #FEF2F2 0%, #FFFFFF 38%);
        }
        .fg-result-gen {
            border-top: 4px solid #059669;
            background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 38%);
        }

        .fg-result-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.35rem;
        }
        .fg-verdict-fake { font-size: 1.25rem; font-weight: 700; color: #991B1B; letter-spacing: -0.015em; }
        .fg-verdict-gen  { font-size: 1.25rem; font-weight: 700; color: #065F46; letter-spacing: -0.015em; }

        .fg-badge {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
        }
        .fg-badge-fake { background: #FEE2E2; color: #B91C1C; border: 1px solid #FCA5A5; }
        .fg-badge-gen  { background: #D1FAE5; color: #047857; border: 1px solid #6EE7B7; }

        .fg-desc {
            font-size: 0.91rem;
            color: #475569;
            margin-bottom: 1.1rem;
            line-height: 1.5;
        }

        /* Risk meter bar */
        .fg-bar-wrap { margin-bottom: 1.2rem; }
        .fg-bar-labels {
            display: flex;
            justify-content: space-between;
            font-size: 0.76rem;
            color: #475569;
            margin-bottom: 0.35rem;
            font-weight: 600;
        }
        .fg-bar-track {
            width: 100%;
            height: 10px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
        }
        .fg-bar-fill-fake {
            height: 100%;
            background: linear-gradient(90deg, #F59E0B 0%, #EF4444 60%, #B91C1C 100%);
            border-radius: 999px;
        }
        .fg-bar-fill-gen {
            height: 100%;
            background: linear-gradient(90deg, #34D399 0%, #10B981 60%, #059669 100%);
            border-radius: 999px;
        }

        /* Tinted Metrics tiles */
        .fg-metrics {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.85rem;
            padding-top: 0.25rem;
        }
        .fg-metric-tile {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.75rem 0.9rem;
        }
        .fg-metric-label {
            font-size: 0.71rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.2rem;
            font-weight: 600;
        }
        .fg-metric-val {
            font-size: 1.08rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }

        .fg-note {
            margin-top: 0.95rem;
            padding: 0.8rem 1rem;
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 10px;
            font-size: 0.8rem;
            color: #1E40AF;
            line-height: 1.5;
        }

        /* Colorful benchmark strip */
        .fg-stats-strip {
            margin-top: 2.25rem;
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.9rem;
        }
        .fg-stat-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1rem;
            text-align: center;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }
        .fg-stat-blue   { border-top: 3px solid #2563EB; }
        .fg-stat-indigo { border-top: 3px solid #4F46E5; }
        .fg-stat-green  { border-top: 3px solid #059669; }

        .fg-stat-num {
            font-size: 1.15rem;
            font-weight: 800;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }
        .fg-stat-blue .fg-stat-num   { color: #1D4ED8; }
        .fg-stat-indigo .fg-stat-num { color: #4338CA; }
        .fg-stat-green .fg-stat-num  { color: #047857; }

        .fg-stat-lbl {
            font-size: 0.74rem;
            color: #64748B;
            margin-top: 0.15rem;
            font-weight: 500;
        }
        .fg-footer {
            margin-top: 1.35rem;
            text-align: center;
            font-size: 0.76rem;
            color: #64748B;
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
        <div class="fg-model-pill">Exp_10 · LinearSVC (EMSCAD + Synthetic)</div>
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
            verdict_cls = "fg-verdict-fake"
            badge_cls = "fg-badge fg-badge-fake"
            badge_txt = "High Risk"
            verdict = "Potentially Fraudulent"
            desc = "This posting shares linguistic or advance-fee patterns strongly associated with recruitment scams."
            bar_cls = "fg-bar-fill-fake"
        else:
            card_cls = "fg-result fg-result-gen"
            verdict_cls = "fg-verdict-gen"
            badge_cls = "fg-badge fg-badge-gen"
            badge_txt = "Low Risk"
            verdict = "Likely Genuine"
            desc = "This posting aligns with standard professional and institutional recruitment language."
            bar_cls = "fg-bar-fill-gen"

        st.markdown(
            f"""
            <div class="{card_cls}">
                <div class="fg-result-top">
                    <div class="{verdict_cls}">{verdict}</div>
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
                    <div class="fg-metric-tile">
                        <div class="fg-metric-label">Risk Index</div>
                        <div class="fg-metric-val">{risk_pct:.1f}%</div>
                    </div>
                    <div class="fg-metric-tile">
                        <div class="fg-metric-label">Decision Margin</div>
                        <div class="fg-metric-val">{score:+.4f}</div>
                    </div>
                    <div class="fg-metric-tile">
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

# Colorful benchmark cards
st.markdown(
    """
    <div class="fg-stats-strip">
        <div class="fg-stat-card fg-stat-blue">
            <div class="fg-stat-num">0.8571</div>
            <div class="fg-stat-lbl">PK Pilot F1-Score</div>
        </div>
        <div class="fg-stat-card fg-stat-indigo">
            <div class="fg-stat-num">0.8437</div>
            <div class="fg-stat-lbl">EMSCAD Test PR-AUC</div>
        </div>
        <div class="fg-stat-card fg-stat-green">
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
