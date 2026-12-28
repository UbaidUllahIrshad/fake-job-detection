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

# Minimal, mature dark theme — hides sidebar, removes default Streamlit chrome
st.markdown(
    """
    <style>
        /* Hide sidebar & toggle completely */
        [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
        #MainMenu, footer, header { visibility: hidden; }

        /* Page canvas */
        .stApp {
            background-color: #09090B;
            color: #E4E4E7;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
        }
        .block-container {
            max-width: 760px;
            padding-top: 3.5rem;
            padding-bottom: 3rem;
        }

        /* Header */
        .fg-title {
            font-size: 1.65rem;
            font-weight: 600;
            letter-spacing: -0.02em;
            color: #FAFAFA;
            margin-bottom: 0.25rem;
        }
        .fg-subtitle {
            font-size: 0.92rem;
            color: #A1A1AA;
            margin-bottom: 1.75rem;
            line-height: 1.5;
        }

        /* Input area */
        .stTextArea textarea {
            background-color: #111113 !important;
            color: #F4F4F5 !important;
            border: 1px solid #27272A !important;
            border-radius: 8px !important;
            font-size: 0.93rem !important;
            line-height: 1.55 !important;
            padding: 0.9rem !important;
        }
        .stTextArea textarea:focus {
            border-color: #52525B !important;
            box-shadow: none !important;
        }

        /* Buttons */
        .stButton > button {
            background-color: #18181B !important;
            color: #E4E4E7 !important;
            border: 1px solid #27272A !important;
            border-radius: 6px !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
            padding: 0.45rem 0.9rem !important;
            transition: border-color 0.15s ease;
        }
        .stButton > button:hover {
            border-color: #52525B !important;
            background-color: #202024 !important;
        }
        .stButton > button[kind="primary"] {
            background-color: #FAFAFA !important;
            color: #09090B !important;
            border: 1px solid #FAFAFA !important;
            font-weight: 600 !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #E4E4E7 !important;
            border-color: #E4E4E7 !important;
        }

        /* Result card */
        .fg-card {
            margin-top: 1.5rem;
            padding: 1.25rem 1.4rem;
            border-radius: 8px;
            background-color: #111113;
            border: 1px solid #27272A;
        }
        .fg-card-fake { border-left: 3px solid #EF4444; }
        .fg-card-gen  { border-left: 3px solid #10B981; }

        .fg-verdict-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.4rem;
        }
        .fg-verdict {
            font-size: 1.15rem;
            font-weight: 600;
            color: #FAFAFA;
        }
        .fg-badge {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            padding: 0.2rem 0.55rem;
            border-radius: 4px;
        }
        .fg-badge-fake { background: rgba(239,68,68,0.12); color: #FCA5A5; border: 1px solid rgba(239,68,68,0.25); }
        .fg-badge-gen  { background: rgba(16,185,129,0.12); color: #6EE7B7; border: 1px solid rgba(16,185,129,0.25); }

        .fg-desc {
            font-size: 0.88rem;
            color: #A1A1AA;
            margin-bottom: 1rem;
        }

        /* Metrics strip */
        .fg-metrics {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.75rem;
            border-top: 1px solid #27272A;
            padding-top: 0.9rem;
        }
        .fg-metric-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #71717A;
            margin-bottom: 0.15rem;
        }
        .fg-metric-val {
            font-size: 0.98rem;
            font-weight: 600;
            color: #F4F4F5;
            font-variant-numeric: tabular-nums;
        }

        /* Footer & disclaimer */
        .fg-disclaimer {
            margin-top: 1rem;
            font-size: 0.78rem;
            color: #71717A;
            line-height: 1.5;
        }
        .fg-footer {
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid #1E1E22;
            font-size: 0.76rem;
            color: #52525B;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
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

# Session state for sample buttons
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

# Header
st.markdown('<div class="fg-title">FraudGuard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="fg-subtitle">'
    'Automated screening for potentially fraudulent job advertisements. '
    'Paste an English-language posting below to inspect its risk score.'
    '</div>',
    unsafe_allow_html=True,
)

# Sample actions
c1, c2, c3, _ = st.columns([1.4, 1.3, 0.8, 2.5])
with c1:
    if st.button("Load genuine sample", use_container_width=True):
        st.session_state.job_text = SAMPLE_GENUINE
with c2:
    if st.button("Load scam sample", use_container_width=True):
        st.session_state.job_text = SAMPLE_SCAM
with c3:
    if st.button("Clear", use_container_width=True):
        st.session_state.job_text = ""

# Text input
text_input = st.text_area(
    "Job advertisement text",
    value=st.session_state.job_text,
    height=190,
    placeholder="Paste the job title, description, requirements, and application instructions...",
    label_visibility="collapsed",
)
st.session_state.job_text = text_input

analyze = st.button("Analyze posting", type="primary", use_container_width=True)

if analyze:
    cleaned = clean_text(text_input)
    if not cleaned:
        st.warning("Paste a job advertisement before running the analysis.")
    else:
        score = float(model.decision_function([cleaned])[0])
        is_fake = score >= 0.0
        risk_pct = margin_to_pct(score)
        token_count = len(cleaned.split())

        if is_fake:
            card_cls = "fg-card fg-card-fake"
            badge_cls = "fg-badge fg-badge-fake"
            badge_txt = "High Risk"
            verdict = "Potentially Fraudulent"
            desc = "The text matches linguistic or payment-request patterns associated with recruitment scams."
        else:
            card_cls = "fg-card fg-card-gen"
            badge_cls = "fg-badge fg-badge-gen"
            badge_txt = "Low Risk"
            verdict = "Likely Genuine"
            desc = "The posting aligns with standard professional recruitment language."

        st.markdown(
            f"""
            <div class="{card_cls}">
                <div class="fg-verdict-row">
                    <div class="fg-verdict">{verdict}</div>
                    <span class="{badge_cls}">{badge_txt}</span>
                </div>
                <div class="fg-desc">{desc}</div>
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
            <div class="fg-disclaimer">
                Note: This output is a statistical screening indicator, not definitive proof of fraud or legitimacy.
                Always verify employers through official portals and never send advance fees.
            </div>
            """,
            unsafe_allow_html=True,
        )

# Minimal footer reflecting the live Exp_10 model
st.markdown(
    """
    <div class="fg-footer">
        <span>Model: LinearSVC + Word/Char TF-IDF (EMSCAD + Synthetic)</span>
        <span>PK Pilot F1: 0.8571 &nbsp;|&nbsp; EMSCAD PR-AUC: 0.8437</span>
    </div>
    """,
    unsafe_allow_html=True,
)
