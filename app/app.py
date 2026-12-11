import json
import math
import os
import sys
import time
import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from preprocess import clean_text

st.set_page_config(
    page_title="FraudGuard | Recruitment Threat Screener",
    page_icon=":material/verified_user:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM GLASSMORPHIC & ANIMATED SAAS STYLING ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(59, 130, 246, 0.14), transparent 35%),
                    radial-gradient(circle at 85% 10%, rgba(16, 185, 129, 0.10), transparent 35%),
                    linear-gradient(180deg, #090D16 0%, #0F172A 100%);
    }

    header[data-testid="stHeader"] {
        background: rgba(9, 13, 22, 0.6);
        backdrop-filter: blur(10px);
    }

    @keyframes fadeSlideDown {
        from { opacity: 0; transform: translateY(-14px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 18px rgba(59, 130, 246, 0.25); }
        50% { box-shadow: 0 0 32px rgba(59, 130, 246, 0.50); }
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(16px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .hero-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.92));
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-radius: 16px;
        padding: 1.75rem 2rem;
        margin-bottom: 1.5rem;
        animation: fadeSlideDown 0.6s ease-out, pulseGlow 4s infinite ease-in-out;
        backdrop-filter: blur(12px);
    }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(90deg, #2563EB, #06B6D4);
        color: #FFFFFF;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.3rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.6rem;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #F8FAFC 0%, #93C5FD 50%, #34D399 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.4rem 0;
        line-height: 1.2;
    }
    .hero-sub {
        color: #94A3B8;
        font-size: 0.98rem;
        margin: 0;
    }

    .verdict-fake {
        background: linear-gradient(135deg, rgba(220, 38, 38, 0.22), rgba(127, 29, 29, 0.35));
        border: 1px solid rgba(248, 113, 113, 0.55);
        border-left: 6px solid #EF4444;
        border-radius: 14px;
        padding: 1.3rem 1.6rem;
        animation: fadeInUp 0.45s ease-out;
        box-shadow: 0 10px 28px rgba(239, 68, 68, 0.18);
    }
    .verdict-genuine {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.20), rgba(6, 78, 59, 0.35));
        border: 1px solid rgba(52, 211, 153, 0.55);
        border-left: 6px solid #10B981;
        border-radius: 14px;
        padding: 1.3rem 1.6rem;
        animation: fadeInUp 0.45s ease-out;
        box-shadow: 0 10px 28px rgba(16, 185, 129, 0.18);
    }
    .verdict-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0 0 0.25rem 0;
        color: #F8FAFC;
    }
    .verdict-desc {
        margin: 0;
        color: #CBD5E1;
        font-size: 0.92rem;
    }

    .kpi-card {
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        transition: transform 0.2s ease, border-color 0.2s ease;
        animation: fadeInUp 0.55s ease-out;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(59, 130, 246, 0.55);
    }
    .kpi-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F8FAFC;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #2563EB 0%, #0EA5E9 100%);
        border: none;
        color: white;
        font-weight: 600;
        padding: 0.65rem 1.2rem;
        border-radius: 10px;
        transition: all 0.25s ease;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.35);
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(14, 165, 233, 0.50);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_artifacts():
    pipeline = joblib.load("models/best_model_pipeline.joblib")
    with open("models/best_model_info.json", "r", encoding="utf-8") as f:
        info = json.load(f)
    return pipeline, info


def decision_to_risk_pct(score: float) -> float:
    return round(100.0 / (1.0 + math.exp(-2.0 * score)), 1)


def build_risk_gauge(risk_pct: float, is_fake: bool):
    bar_color = "#EF4444" if is_fake else "#10B981"
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_pct,
            number={"suffix": "%", "font": {"size": 34, "color": "#F8FAFC"}},
            title={"text": "Fraud Risk Index", "font": {"size": 15, "color": "#94A3B8"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#475569"},
                "bar": {"color": bar_color, "thickness": 0.32},
                "bgcolor": "rgba(15, 23, 42, 0.6)",
                "borderwidth": 1,
                "bordercolor": "rgba(148, 163, 184, 0.2)",
                "steps": [
                    {"range": [0, 40], "color": "rgba(16, 185, 129, 0.16)"},
                    {"range": [40, 60], "color": "rgba(245, 158, 11, 0.16)"},
                    {"range": [60, 100], "color": "rgba(239, 68, 68, 0.18)"},
                ],
                "threshold": {
                    "line": {"color": "#F8FAFC", "width": 3},
                    "thickness": 0.8,
                    "value": 50,
                },
            },
        )
    )
    fig.update_layout(
        height=230,
        margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif"},
    )
    return fig


def build_feature_chart(fake_drivers, genuine_drivers):
    items = []
    for feat, val in genuine_drivers[:5]:
        items.append((feat, val, "#10B981"))
    for feat, val in fake_drivers[:5]:
        items.append((feat, val, "#EF4444"))
    items.sort(key=lambda x: x[1])

    fig = go.Figure(
        go.Bar(
            x=[x[1] for x in items],
            y=[x[0] for x in items],
            orientation="h",
            marker_color=[x[2] for x in items],
            text=[f"{x[1]:+.4f}" for x in items],
            textposition="outside",
            textfont={"color": "#E2E8F0", "size": 11},
        )
    )
    fig.update_layout(
        title={
            "text": "Top Linguistic Drivers (Green = Genuine Signal | Red = Fraud Signal)",
            "font": {"size": 14, "color": "#E2E8F0"},
        },
        height=310,
        margin=dict(l=10, r=45, t=40, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.45)",
        xaxis={"gridcolor": "rgba(148,163,184,0.12)", "zerolinecolor": "#64748B", "tickfont": {"color": "#94A3B8"}},
        yaxis={"tickfont": {"color": "#E2E8F0", "size": 12}},
        font={"family": "Inter, sans-serif"},
    )
    return fig


def get_top_influential_features(pipeline, cleaned_text, top_k=6):
    try:
        vec = pipeline[0]
        clf = pipeline[-1]
        X_vec = vec.transform([cleaned_text])
        if not hasattr(clf, "coef_"):
            return [], []
        coefs = clf.coef_[0]
        feature_names = vec.get_feature_names_out()
        nonzero_idx = X_vec.nonzero()[1]
        if len(nonzero_idx) == 0:
            return [], []

        contributions = [
            (feature_names[i].replace("word__", "").replace("char__", "char: "), float(X_vec[0, i] * coefs[i]))
            for i in nonzero_idx
        ]
        fake_drivers = sorted(
            [c for c in contributions if c[1] > 0], key=lambda x: x[1], reverse=True
        )[:top_k]
        genuine_drivers = sorted(
            [c for c in contributions if c[1] < 0], key=lambda x: x[1]
        )[:top_k]
        return fake_drivers, genuine_drivers
    except Exception:
        return [], []


pipeline, model_info = load_artifacts()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("## :material/verified_user: FraudGuard")
    st.caption("Cross-Domain Recruitment Screening Engine")
    st.divider()

    st.markdown("### :material/account_tree: Pipeline Architecture")
    st.markdown(
        f"- **Selected Model:** `{model_info.get('experiment_id', 'Exp_8')}`\n"
        f"- **Vectorizer:** Word (1–2) + Char (3–5) TF-IDF\n"
        f"- **Classifier:** `{model_info.get('classifier', 'LinearSVC')}`\n"
        f"- **Feature Space:** 50,000 n-gram dimensions"
    )

    st.markdown("### :material/analytics: Verified Benchmarks")
    c1, c2 = st.columns(2)
    c1.metric("Test PR-AUC", "0.8428")
    c2.metric("Precision", "95.95%")
    c3, c4 = st.columns(2)
    c3.metric("Val F1", "0.8776")
    c4.metric("Accuracy", "98.36%")

    st.divider()
    st.markdown("### :material/gpp_maybe: Monitored Fraud Signals")
    st.markdown(
        "- Upfront registration / training fees\n"
        "- Unrealistic weekly payouts\n"
        "- No interview or skills required\n"
        "- Early requests for bank or ID copies"
    )
    st.caption("BSCS Project • NUML Lahore")

# --- HERO BANNER ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">Recruitment Threat Screener • Exp_8 LinearSVC</div>
        <h1 class="hero-title">Cross-Domain Fake Job Advertisement Detection</h1>
        <p class="hero-sub">
            Screen English-language job postings in real time using dual-granularity Word &amp; Character TF-IDF 
            representations trained on 15,872 deduplicated recruitment records.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

sample_genuine = (
    "Software Engineer - Backend (Python/Django). We are a well-established fintech company "
    "building scalable payment infrastructure. Requirements: Bachelor's degree in Computer Science, "
    "2+ years of experience with Python, PostgreSQL, REST APIs, and Docker. "
    "Benefits include health insurance, annual bonus, provident fund, and paid annual leave."
)

sample_fake = (
    "URGENT HIRING! Work From Home Data Entry Clerk - Earn $3,500 Weekly! "
    "No experience or interview required. Immediate start today! "
    "Applicants must pay a refundable $50 registration and software setup fee via wire transfer "
    "before receiving training materials. Send your full name, bank details, and ID copy now."
)

if "ad_input" not in st.session_state:
    st.session_state["ad_input"] = ""

tab_paste, tab_structured = st.tabs([
    ":material/article: Full Text Screener",
    ":material/view_quilt: Structured Ad Builder",
])

analyze_clicked = False
structured_clicked = False

with tab_paste:
    b1, b2, b3, _ = st.columns([1.35, 1.35, 0.9, 2.4])
    if b1.button("Load Genuine Sample", icon=":material/check_circle:", use_container_width=True):
        st.session_state["ad_input"] = sample_genuine
    if b2.button("Load Scam Sample", icon=":material/warning:", use_container_width=True):
        st.session_state["ad_input"] = sample_fake
    if b3.button("Clear", icon=":material/delete_sweep:", use_container_width=True):
        st.session_state["ad_input"] = ""

    raw_text = st.text_area(
        "Job Advertisement Content",
        key="ad_input",
        height=195,
        placeholder="Paste full job title, company profile, job description, requirements, and salary details...",
        label_visibility="collapsed",
    )
    analyze_clicked = st.button(
        "Run Fraud Analysis",
        icon=":material/search_check:",
        type="primary",
        use_container_width=True,
    )

with tab_structured:
    col_a, col_b = st.columns(2)
    s_title = col_a.text_input("Job Title", placeholder="e.g., Backend Python Developer")
    s_salary = col_b.text_input("Salary / Compensation", placeholder="e.g., PKR 180,000 / month")
    s_company = st.text_area("Company Profile", height=75, placeholder="Brief overview of the hiring organization...")
    s_desc = st.text_area("Job Description & Requirements", height=105, placeholder="Role responsibilities, skills, qualifications...")
    structured_clicked = st.button(
        "Analyze Structured Advertisement",
        icon=":material/search_check:",
        type="primary",
        use_container_width=True,
    )
    if structured_clicked:
        raw_text = f"{s_title}. {s_company}. {s_desc}. {s_salary}".strip(". ")

if analyze_clicked or structured_clicked:
    cleaned = clean_text(raw_text)
    if not cleaned:
        st.warning("Please enter valid job advertisement text before running analysis.", icon=":material/info:")
    else:
        with st.spinner("Extracting 50,000 word & character n-gram features..."):
            time.sleep(0.35)
            pred = int(pipeline.predict([cleaned])[0])
            clf = pipeline[-1]
            score = (
                float(pipeline.decision_function([cleaned])[0])
                if hasattr(clf, "decision_function")
                else float(pipeline.predict_proba([cleaned])[0][1])
            )
            risk_pct = decision_to_risk_pct(score)
            word_count = len(cleaned.split())
            fake_drivers, genuine_drivers = get_top_influential_features(pipeline, cleaned)

        st.divider()

        if pred == 1:
            st.markdown(
                """
                <div class="verdict-fake">
                    <div class="verdict-title">High Risk: Potentially Fraudulent Advertisement</div>
                    <p class="verdict-desc">
                        Linguistic and structural patterns in this posting align closely with known recruitment scams.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="verdict-genuine">
                    <div class="verdict-title">Low Risk: Likely Genuine Advertisement</div>
                    <p class="verdict-desc">
                        This posting exhibits standard professional terminology and shows low statistical fraud risk.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")

        g_col, k_col = st.columns([1.15, 1.85])
        with g_col:
            st.plotly_chart(build_risk_gauge(risk_pct, pred == 1), use_container_width=True)

        with k_col:
            st.write("")
            c_m1, c_m2, c_m3 = st.columns(3)
            with c_m1:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Classification</div>
                        <div class="kpi-value">{'FAKE (1)' if pred == 1 else 'GENUINE (0)'}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c_m2:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">SVM Margin Score</div>
                        <div class="kpi-value">{score:+.4f}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c_m3:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Cleaned Tokens</div>
                        <div class="kpi-value">{word_count}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.write("")
            st.info(
                "**Disclaimer:** This score reflects statistical text patterns learned from the international "
                "EMSCAD dataset and is an automated screening indicator—not definitive proof of fraud or legitimacy. "
                "Always verify employers through official channels and never pay advance fees.",
                icon=":material/policy:",
            )

        if fake_drivers or genuine_drivers:
            st.plotly_chart(build_feature_chart(fake_drivers, genuine_drivers), use_container_width=True)
