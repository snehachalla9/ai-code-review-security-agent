
import html
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# Generate a unique key for every Plotly chart rendered in this run.
st.session_state["_plotly_chart_counter"] = 0

def unique_plotly_key(prefix="chart"):
    st.session_state["_plotly_chart_counter"] += 1
    number = st.session_state["_plotly_chart_counter"]
    return f"{prefix}_{number}"



try:
    from streamlit_ace import st_ace
except ImportError:
    st_ace = None


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = "http://127.0.0.1:8000"
MAX_FILE_SIZE = 1024 * 1024

st.set_page_config(
    page_title="SecureCode AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "source_code": (
        "import sqlite3\n\n"
        "def get_user(username):\n"
        "    connection = sqlite3.connect('users.db')\n"
        "    cursor = connection.cursor()\n"
        "    query = \"SELECT * FROM users WHERE username = '\" + username + \"'\"\n"
        "    cursor.execute(query)\n"
        "    return cursor.fetchall()\n"
    ),
    "filename": "main.py",
    "language": "python",
    "review_result": None,
    "reviewed_source_code": None,
    "reviewed_filename": None,
    "reviewed_language": None,
    "pdf_report_bytes": None,
    "pdf_report_filename": "securecode_review_report.pdf",
    "review_time": None,
    "assistant_messages": [],
    "editor_reset": 0,
    "last_uploaded_file": None,
    "theme_mode": "dark",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# STYLING
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --bg: #080d18;
        --surface: #101a2b;
        --surface-2: #142239;
        --line: rgba(148, 163, 184, .16);
        --text: #edf4ff;
        --muted: #94a6bf;
        --blue: #60a5fa;
        --cyan: #67e8f9;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 8% -8%, rgba(37,99,235,.18), transparent 34%),
            radial-gradient(ellipse at 96% 4%, rgba(124,58,237,.14), transparent 30%),
            var(--bg) !important;
        color: var(--text);
        font-family: Inter, sans-serif;
    }
    [data-testid="stMain"] { background: transparent; }
    [data-testid="stMainBlockContainer"] {
        max-width: 1580px;
        padding-top: 2.1rem;
        padding-bottom: 4rem;
    }
    [data-testid="stHeader"] {
        background: rgba(8,13,24,.82);
        backdrop-filter: blur(18px);
        border-bottom: 1px solid rgba(148,163,184,.08);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#0d1728 0%,#091220 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }

    .brand {
        display:flex; align-items:center; gap:12px;
        padding:12px 0 22px; margin-bottom:20px;
        border-bottom:1px solid var(--line);
    }
    .brand-icon {
        width:46px; height:46px; border-radius:15px;
        display:flex; align-items:center; justify-content:center;
        background:linear-gradient(135deg,#1476df,#6748d5);
        box-shadow:0 8px 26px rgba(37,99,235,.25);
        font-size:22px;
    }
    .brand-name { font-size:18px; font-weight:800; color:#f5f8ff; letter-spacing:-.4px; }
    .brand-sub { font-size:9px; color:#8297b4; letter-spacing:1.45px; margin-top:2px; }
    .section-label { font-size:9px; font-weight:800; letter-spacing:1.7px; color:#7f9ab9; margin:24px 0 10px; }

    .workspace-title {
        font-size:clamp(28px,3vw,39px); font-weight:800;
        letter-spacing:-1.5px; line-height:1.15;
        background:linear-gradient(90deg,#f5f8ff 0%,#a8d8ff 55%,#b7a8ff 100%);
        -webkit-background-clip:text; background-clip:text;
        -webkit-text-fill-color:transparent;
    }
    .workspace-subtitle { font-size:13px; color:var(--muted); line-height:1.75; margin-top:10px; max-width:760px; }

    .panel {
        background:linear-gradient(145deg,rgba(20,34,56,.96),rgba(12,22,38,.98));
        border:1px solid rgba(125,158,201,.20);
        border-radius:17px; padding:19px; margin-bottom:13px;
        box-shadow:0 12px 34px rgba(0,0,0,.12);
    }
    .metric {
        position:relative; overflow:hidden; min-height:122px;
        padding:20px 19px; border-radius:16px;
        background:linear-gradient(145deg,#172943,#101b2e);
        border:1px solid rgba(119,157,207,.22);
        box-shadow:0 10px 26px rgba(0,0,0,.13);
        transition:transform .18s ease,border-color .18s ease;
    }
    .metric:hover { transform:translateY(-2px); border-color:rgba(96,165,250,.42); }
    .metric:after {
        content:""; position:absolute; width:110px; height:110px; right:-48px; top:-55px;
        border-radius:50%; background:rgba(96,165,250,.07); pointer-events:none;
    }
    .metric-label { color:#9db0ca; font-size:9px; letter-spacing:1.35px; font-weight:800; }
    .metric-value { font-size:31px; font-weight:800; margin-top:15px; color:#f4f8ff; overflow-wrap:anywhere; letter-spacing:-.7px; }

    .finding {
        background:linear-gradient(120deg,#142239,#0e192a);
        border:1px solid rgba(129,153,185,.18); border-radius:14px;
        padding:17px 18px; margin:12px 0;
        box-shadow:0 8px 22px rgba(0,0,0,.10);
    }
    .finding-title { color:#e8f0fc; font-size:13px; font-weight:700; }
    .finding-detail { color:#adbed3; font-size:12px; margin-top:8px; line-height:1.8; }
    .severity-high,.severity-medium,.severity-low {
        display:inline-block; border-radius:999px; padding:5px 10px;
        font-size:10px; font-weight:800; white-space:nowrap; letter-spacing:.25px;
    }
    .severity-high { color:#ffb6c1; background:rgba(190,45,75,.18); border:1px solid rgba(248,113,133,.28); }
    .severity-medium { color:#ffdc91; background:rgba(180,120,24,.16); border:1px solid rgba(245,185,75,.27); }
    .severity-low { color:#9be7c1; background:rgba(28,145,96,.16); border:1px solid rgba(74,222,128,.25); }

    .recommendation {
        background:linear-gradient(120deg,#142b45,#111f33);
        border:1px solid rgba(80,155,226,.24); border-left:3px solid #54b7ff;
        border-radius:14px; padding:17px 19px; margin:13px 0;
    }
    .recommendation-title { color:#c4e4ff; font-size:13px; font-weight:750; }
    .recommendation-text { color:#b7c7da; font-size:12px; line-height:1.8; margin-top:8px; }
    .status { display:inline-block; padding:6px 11px; border-radius:999px; font-size:9px; font-weight:800; letter-spacing:.45px; }
    .status-online { color:#8af0c6; background:rgba(16,120,82,.17); border:1px solid rgba(52,211,153,.27); }
    .status-offline { color:#ffb6c1; background:rgba(190,45,75,.17); border:1px solid rgba(248,113,133,.27); }
    .muted { color:var(--muted); font-size:12px; }
    .footer { color:#71849f; font-size:10px; border-top:1px solid var(--line); padding-top:16px; margin-top:30px; line-height:1.8; }

    div.stButton > button, div.stDownloadButton > button,
    [data-testid="stFormSubmitButton"] button {
        border-radius:10px; min-height:42px; font-weight:700;
        font-size:12px; border:1px solid rgba(125,157,199,.25);
        transition:all .18s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        border-color:rgba(96,165,250,.65); color:#fff;
        transform:translateY(-1px);
    }
    div.stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] button[kind="primary"] {
        background:linear-gradient(105deg,#1769d2,#5748c9);
        border:1px solid rgba(125,165,255,.55); color:white;
        box-shadow:0 7px 20px rgba(37,99,235,.18);
    }
    [data-testid="stTabs"] [role="tablist"] { gap:7px; border-bottom:1px solid var(--line); }
    [data-testid="stTabs"] button[role="tab"] {
        border-radius:9px 9px 0 0; padding:11px 14px;
        color:#9eb0c8; font-size:12px; font-weight:650;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        color:#a9d8ff; border-bottom:2px solid #55b7ff;
        background:rgba(50,117,190,.11);
    }
    div[data-testid="stChatMessage"] {
        background:linear-gradient(145deg,#142239,#101a2b);
        border:1px solid var(--line); border-radius:14px;
    }
    textarea,input { font-family:'JetBrains Mono',monospace !important; }
    [data-testid="stFileUploader"] {
        background:rgba(17,29,48,.72); border:1px dashed rgba(103,183,255,.38);
        border-radius:13px; padding:12px;
    }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
    [data-testid="stAlert"],[data-testid="stExpander"] { border-radius:12px; }
    [data-testid="stExpander"] { background:rgba(16,26,43,.55); border:1px solid var(--line); }
    [data-testid="stMetric"] { background:rgba(20,34,56,.65); border:1px solid var(--line); border-radius:12px; padding:12px; }
    hr { border-color:var(--line) !important; }
    h1,h2,h3 { letter-spacing:-.45px; }

    @media(max-width:900px) {
        [data-testid="stMainBlockContainer"] { padding-left:1rem; padding-right:1rem; }
        .metric { min-height:100px; padding:14px; }
        .metric-value { font-size:25px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Theme-specific overrides. The original dark styling remains the default.
if st.session_state.theme_mode == "light":
    st.markdown(
        """
        <style>
        :root {
            --bg: #f4f7fb;
            --surface: #ffffff;
            --surface-2: #edf2f8;
            --line: rgba(51, 65, 85, .16);
            --text: #172033;
            --muted: #64748b;
            --blue: #2563eb;
            --cyan: #0891b2;
        }
        html, body, [data-testid="stAppViewContainer"] {
            background: #f4f7fb !important;
            color: #172033 !important;
        }
        [data-testid="stHeader"] {
            background: rgba(255,255,255,.92) !important;
            border-bottom: 1px solid #e2e8f0 !important;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg,#ffffff 0%,#f1f5f9 100%) !important;
            border-right: 1px solid #dbe3ee !important;
        }
        [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li, label, small,
        [data-testid="stCaptionContainer"] {
            color: #334155;
        }
        .brand-name { color: #172033 !important; }
        .brand-sub, .section-label { color: #64748b !important; }
        .workspace-title {
            background: none !important;
            -webkit-text-fill-color: #1d4ed8 !important;
            color: #1d4ed8 !important;
        }
        .workspace-subtitle { color: #64748b !important; }
        .panel, .metric, .finding, .recommendation,
        div[data-testid="stChatMessage"], [data-testid="stMetric"] {
            background: #ffffff !important;
            color: #172033 !important;
            border-color: #dbe3ee !important;
            box-shadow: 0 5px 18px rgba(15,23,42,.05) !important;
        }
        .metric-label, .finding-detail, .recommendation-text,
        .muted, .footer { color: #64748b !important; }
        .metric-value, .finding-title, .recommendation-title {
            color: #172033 !important;
        }
        [data-testid="stTabs"] button[role="tab"] { color: #475569 !important; }
        [data-testid="stTabs"] button[aria-selected="true"] {
            color: #1d4ed8 !important;
            background: #eff6ff !important;
        }
        [data-testid="stFileUploader"] {
            background: #ffffff !important;
            border-color: #93c5fd !important;
        }
        [data-testid="stExpander"] {
            background: #ffffff !important;
            border-color: #dbe3ee !important;
        }
        div.stButton > button, div.stDownloadButton > button,
        [data-testid="stFormSubmitButton"] button {
            background: #ffffff;
            color: #1e293b;
            border-color: #cbd5e1;
        }
        div.stButton > button:hover, div.stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover {
            color: #1d4ed8 !important;
            border-color: #60a5fa !important;
        }
        textarea, input, [data-baseweb="select"] > div {
            background-color: #ffffff !important;
            color: #172033 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# GENERAL HELPERS
# ============================================================

def safe_text(value, default=""):
    if value is None:
        return default
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)


def get_review_data(result):
    if not isinstance(result, dict):
        return {}

    review = result.get("code_review")
    return review if isinstance(review, dict) else result


def get_list(data, *keys):
    if not isinstance(data, dict):
        return []

    for key in keys:
        value = data.get(key)
        if isinstance(value, list):
            return value

    return []


def severity_of(finding):
    if not isinstance(finding, dict):
        return "LOW"

    value = safe_text(finding.get("severity", "LOW")).upper()

    if value in ("CRITICAL", "SEVERE"):
        return "HIGH"

    if value in ("WARNING", "MODERATE"):
        return "MEDIUM"

    return value if value in ("HIGH", "MEDIUM", "LOW") else "LOW"


def finding_title(finding):
    if not isinstance(finding, dict):
        return "Code issue"

    return safe_text(
        finding.get("type")
        or finding.get("vulnerability")
        or finding.get("title")
        or finding.get("name"),
        "Code issue",
    )


def finding_line(finding):
    if not isinstance(finding, dict):
        return "?"

    return finding.get("line", finding.get("line_number", "?"))


def finding_message(finding):
    if not isinstance(finding, dict):
        return safe_text(finding)

    return safe_text(
        finding.get("message")
        or finding.get("description")
        or finding.get("details")
        or finding.get("original_message"),
        "No additional details provided.",
    )


def finding_recommendation(finding):
    if not isinstance(finding, dict):
        return "Review this issue."

    return safe_text(
        finding.get("recommendation")
        or finding.get("suggestion")
        or finding.get("fix")
        or finding.get("action"),
        "Review this issue and apply a secure coding practice.",
    )


def get_findings(result):
    review = get_review_data(result)

    security = get_list(
        review,
        "security_findings",
        "security_vulnerabilities",
    )

    quality = get_list(
        review,
        "code_analysis_findings",
        "code_quality_findings",
        "quality_findings",
    )

    all_findings = get_list(review, "all_findings")

    combined = []
    seen = set()

    for finding in security + quality + all_findings:
        if not isinstance(finding, dict):
            continue

        try:
            identity = json.dumps(
                finding,
                sort_keys=True,
                default=str,
            )
        except (TypeError, ValueError):
            identity = str(finding)

        if identity not in seen:
            seen.add(identity)
            combined.append(finding)

    return combined


def classify_findings(result):
    review = get_review_data(result)

    security = get_list(
        review,
        "security_findings",
        "security_vulnerabilities",
    )

    quality = get_list(
        review,
        "code_analysis_findings",
        "code_quality_findings",
        "quality_findings",
    )

    if security or quality:
        return security, quality

    security = []
    quality = []

    keywords = (
        "sql injection",
        "hardcoded secret",
        "hardcoded password",
        "xss",
        "cross-site scripting",
        "command injection",
        "path traversal",
        "insecure deserialization",
        "authentication",
        "authorization",
        "weak cryptography",
        "weak cryptographic hash",
    )

    for finding in get_findings(result):
        title = finding_title(finding).lower()

        category = safe_text(
            finding.get("category")
            or finding.get("agent")
            or finding.get("source")
        ).lower()

        if (
            "security" in category
            or "vulnerability" in category
            or any(word in title for word in keywords)
        ):
            security.append(finding)
        else:
            quality.append(finding)

    return security, quality


def count_severities(findings):
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}

    for finding in findings:
        severity = severity_of(finding)
        if severity in counts:
            counts[severity] += 1

    return counts


def find_score(result, findings):
    review = get_review_data(result)

    for container in (
        review,
        result if isinstance(result, dict) else {},
    ):
        for key in (
            "code_health_score",
            "health_score",
            "overall_score",
            "quality_score",
            "score",
        ):
            value = container.get(key)

            if isinstance(value, (int, float)) and not isinstance(value, bool):
                return max(0, min(100, float(value))), "backend"

    counts = count_severities(findings)

    score = max(
        0,
        100
        - counts["HIGH"] * 15
        - counts["MEDIUM"] * 7
        - counts["LOW"] * 3,
    )

    return float(score), "calculated"


def get_decision(result):
    review = get_review_data(result)
    summary = get_pr_summary(result)

    if isinstance(summary, dict):
        decision = (
            summary.get("overall_status")
            or summary.get("decision")
            or summary.get("status")
            or summary.get("review_status")
        )

        if decision:
            return safe_text(decision)

    return safe_text(
        review.get("decision")
        or review.get("pr_status")
        or review.get("status"),
        "Review completed",
    )


def get_pr_summary(result):
    review = get_review_data(result)

    value = (
        review.get("pr_summary")
        or review.get("pull_request_summary")
        or review.get("summary")
    )

    return value if isinstance(value, (dict, str)) else {}


def backend_status():
    try:
        response = requests.get(f"{API_URL}/health", timeout=3)
        return response.status_code == 200
    except requests.RequestException:
        return False


def review_is_stale():
    reviewed_code = st.session_state.reviewed_source_code

    if reviewed_code is None:
        return False

    return (
        st.session_state.source_code != reviewed_code
        or st.session_state.filename != st.session_state.reviewed_filename
        or st.session_state.language != st.session_state.reviewed_language
    )


def reset_review():
    st.session_state.review_result = None
    st.session_state.reviewed_source_code = None
    st.session_state.reviewed_filename = None
    st.session_state.reviewed_language = None
    st.session_state.review_time = None
    st.session_state.pdf_report_bytes = None
    st.session_state.pdf_report_filename = "securecode_review_report.pdf"
    st.session_state.assistant_messages = []


def set_language(language):
    language = language.lower()

    if language not in ("python", "java"):
        return

    if language == st.session_state.language:
        return

    st.session_state.language = language
    st.session_state.filename = (
        "main.py" if language == "python" else "Main.java"
    )
    st.session_state.source_code = ""
    st.session_state.last_uploaded_file = None

    reset_review()
    st.session_state.editor_reset += 1


# ============================================================
# BACKEND REVIEW REQUEST
# ============================================================

def analyze_code():
    code = st.session_state.source_code
    language = st.session_state.language
    filename = st.session_state.filename

    if not code.strip():
        st.error("Please enter source code before starting the review.")
        return

    if len(code.encode("utf-8")) > MAX_FILE_SIZE:
        st.error("The source file exceeds the 1 MB limit.")
        return

    try:
        with st.spinner(f"Analyzing your {language.upper()} code..."):
            response = requests.post(
                f"{API_URL}/api/submit-code",
                json={
                    "code": code,
                    "language": language,
                    "filename": filename,
                },
                timeout=180,
            )

        if response.status_code != 200:
            st.error(
                f"Review failed ({response.status_code}): "
                f"{response.text[:700]}"
            )
            return

        payload = response.json()

        if not isinstance(payload, dict):
            st.error("The backend returned an unexpected response.")
            return

        if payload.get("status") != "success":
            st.error("The backend did not report a successful review.")
            st.json(payload)
            return

        # Save the exact version that was analyzed.
        st.session_state.review_result = payload
        st.session_state.reviewed_source_code = code
        st.session_state.reviewed_filename = filename
        st.session_state.reviewed_language = language

        st.session_state.review_time = datetime.now().strftime(
            "%d %b %Y, %I:%M:%S %p"
        )

        st.session_state.pdf_report_bytes = None
        st.session_state.assistant_messages = []

        syntax = payload.get("syntax_validation", {})

        if isinstance(syntax, dict) and syntax.get("valid") is True:
            st.success(
                f"{language.upper()} code analysis completed successfully."
            )
        elif isinstance(syntax, dict) and syntax.get("valid") is False:
            st.warning(
                "Syntax validation failed. Check the validation message "
                "and findings returned by the backend."
            )
        else:
            st.warning("Syntax validation could not be confirmed.")

    except requests.RequestException as exc:
        st.error(f"Could not connect to backend: {exc}")
    except ValueError:
        st.error("The backend returned an invalid JSON response.")


# ============================================================
# FINDING DISPLAY
# ============================================================

def render_finding(finding, index):
    severity = severity_of(finding)

    severity_class = {
        "HIGH": "severity-high",
        "MEDIUM": "severity-medium",
        "LOW": "severity-low",
    }[severity]

    title = html.escape(finding_title(finding))
    message = html.escape(finding_message(finding))
    recommendation = html.escape(finding_recommendation(finding))
    line = html.escape(str(finding_line(finding)))

    st.markdown(
        f"""
        <div class="finding">
            <div style="display:flex;justify-content:space-between;gap:10px;">
                <div class="finding-title">{index}. {title}</div>
                <span class="{severity_class}">{severity}</span>
            </div>
            <div class="finding-detail">
                <b>Line:</b> {line}<br>{message}
            </div>
            <div class="finding-detail">
                <b>Suggested action:</b> {recommendation}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_finding_group(title, findings):
    st.markdown(f"### {title} ({len(findings)})")

    if not findings:
        st.success("No findings in this category.")
        return

    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

    sorted_findings = sorted(
        findings,
        key=lambda item: order.get(severity_of(item), 3),
    )

    for index, finding in enumerate(sorted_findings, start=1):
        render_finding(finding, index)


# ============================================================
# CHART HELPERS
# ============================================================

def apply_chart_theme(fig, height=330):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#1e293b" if st.session_state.theme_mode == "light" else "#e8eef8"},
        margin=dict(l=15, r=15, t=35, b=15),
        legend_title_text="",
    )
    return fig


def render_severity_chart(findings, title="Severity breakdown"):
    counts = count_severities(findings)

    data = pd.DataFrame({
        "Severity": ["High", "Medium", "Low"],
        "Findings": [
            counts["HIGH"],
            counts["MEDIUM"],
            counts["LOW"],
        ],
    })

    data = data[data["Findings"] > 0]

    st.markdown(f"**{title}**")

    if data.empty:
        st.info("No findings to display.")
        return

    fig = px.pie(
        data,
        names="Severity",
        values="Findings",
        hole=0.58,
        color="Severity",
        color_discrete_map={
            "High": "#fb7185",
            "Medium": "#fbbf24",
            "Low": "#34d399",
        },
        template=("plotly_white" if st.session_state.theme_mode == "light" else "plotly_dark"),
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
    )

    apply_chart_theme(fig)
    fig.update_layout(showlegend=False)

    st.plotly_chart(
        fig,
        width="stretch",
        key=unique_plotly_key("dashboard")
    )


def render_category_chart(security, quality):
    st.markdown("**Issue category split**")

    data = pd.DataFrame({
        "Category": ["Security", "Code quality"],
        "Findings": [len(security), len(quality)],
    })

    data = data[data["Findings"] > 0]

    if data.empty:
        st.info("No findings to display.")
        return

    fig = px.pie(
        data,
        names="Category",
        values="Findings",
        hole=0.45,
        color="Category",
        color_discrete_map={
            "Security": "#a78bfa",
            "Code quality": "#38bdf8",
        },
        template=("plotly_white" if st.session_state.theme_mode == "light" else "plotly_dark"),
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
    )

    apply_chart_theme(fig)
    fig.update_layout(showlegend=False)

    st.plotly_chart(
        fig,
        width="stretch",
        key=unique_plotly_key("dashboard")
    )


def render_health_gauge(score):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(score),
            number={
                "suffix": "/100",
                "font": {"size": 34},
            },
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#60a5fa", "thickness": 0.28},
                "bgcolor": "rgba(255,255,255,0.06)",
                "borderwidth": 0,
                "steps": [
                    {
                        "range": [0, 50],
                        "color": "rgba(251,113,133,.22)",
                    },
                    {
                        "range": [50, 75],
                        "color": "rgba(251,191,36,.20)",
                    },
                    {
                        "range": [75, 100],
                        "color": "rgba(52,211,153,.18)",
                    },
                ],
            },
        )
    )

    apply_chart_theme(fig, 300)
    st.plotly_chart(
        fig,
        width="stretch",
        key=unique_plotly_key("dashboard")
    )


# ============================================================
# RECOMMENDATIONS AND REMEDIATION
# ============================================================

def get_remediation_items(review):
    return get_list(
        review,
        "remediation_results",
        "remediations",
        "remediation",
    )


def render_remediation_item(item, index):
    if not isinstance(item, dict):
        st.write(item)
        return

    title = safe_text(
        item.get("vulnerability")
        or item.get("type")
        or item.get("title"),
        f"Recommendation {index}",
    )

    severity = safe_text(item.get("severity", "Not specified")).upper()
    line = item.get("line", "?")
    status = safe_text(
        item.get("fix_status", "manual_review_required")
    )

    explanation = safe_text(item.get("explanation"))
    recommendation = safe_text(
        item.get("recommendation")
        or item.get("action")
        or item.get("suggestion")
    )

    original_message = safe_text(item.get("original_message"))
    corrected_code = item.get("corrected_code")

    st.markdown(
        f"""
        <div class="recommendation">
            <div class="recommendation-title">
                {html.escape(title)}
            </div>
            <div class="recommendation-text">
                <b>Severity:</b> {html.escape(severity)}
                &nbsp; · &nbsp;
                <b>Line:</b> {html.escape(str(line))}<br>
                <b>Status:</b>
                {html.escape(status.replace('_', ' ').title())}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if original_message:
        st.markdown("**What was detected**")
        st.write(original_message)

    if recommendation:
        st.markdown("**What you should do**")
        st.write(recommendation)

    if explanation:
        st.markdown("**Why this fix matters**")
        st.write(explanation)

    if corrected_code:
        st.markdown("**Suggested corrected code**")
        st.code(str(corrected_code), language=st.session_state.language)
        st.caption(
            "This is a suggested code template. Review it in context "
            "and test it before applying it to your project."
        )
    else:
        st.info(
            "No automatic code template is available for this finding. "
            "Apply the recommendation manually and review the result."
        )


def render_recommendations(result, all_findings):
    review = get_review_data(result)
    remediation_items = get_remediation_items(review)
    pr_summary = get_pr_summary(result)

    prioritized = []

    if isinstance(pr_summary, dict):
        prioritized = get_list(pr_summary, "prioritized_fix_list")

    st.markdown("### Fix priority")
    st.caption(
        "Address high-severity issues first, followed by medium "
        "and low-severity findings."
    )

    if prioritized:
        priority_rows = []

        for item in prioritized:
            if isinstance(item, dict):
                priority_rows.append({
                    "Priority": item.get(
                        "priority",
                        len(priority_rows) + 1,
                    ),
                    "Issue": safe_text(item.get("type"), "Code issue"),
                    "Severity": safe_text(
                        item.get("severity"),
                        "Unknown",
                    ).title(),
                    "Line": item.get("line", "?"),
                    "Action": safe_text(item.get("action")),
                })

        if priority_rows:
            st.dataframe(
                pd.DataFrame(priority_rows),
                hide_index=True,
                width="stretch",
            )

        severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

        chart_rows = []

        for item in prioritized:
            if not isinstance(item, dict):
                continue

            severity = safe_text(item.get("severity")).upper()

            urgency = {
                "HIGH": 3,
                "MEDIUM": 2,
                "LOW": 1,
            }.get(severity, 0)

            chart_rows.append({
                "Fix": safe_text(item.get("type"), "Code issue"),
                "Urgency": urgency,
                "Severity": severity.title(),
            })

        if chart_rows:
            st.markdown("### Fix priority analytics")

            priority_df = pd.DataFrame(chart_rows)

            priority_fig = px.bar(
                priority_df.sort_values("Urgency", ascending=True),
                x="Urgency",
                y="Fix",
                color="Severity",
                orientation="h",
                text="Severity",
                color_discrete_map={
                    "High": "#fb7185",
                    "Medium": "#fbbf24",
                    "Low": "#34d399",
                },
                template=("plotly_white" if st.session_state.theme_mode == "light" else "plotly_dark"),
            )

            priority_fig.update_layout(
                height=max(300, min(620, 48 * len(priority_df) + 100)),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#1e293b" if st.session_state.theme_mode == "light" else "#e8eef8"},
                margin=dict(l=10, r=20, t=25, b=10),
                xaxis_title="Relative urgency",
                yaxis_title="",
                showlegend=False,
            )

            priority_fig.update_traces(textposition="inside")
            st.plotly_chart(priority_fig, width="stretch", key=unique_plotly_key("dashboard"))

            st.caption(
                "Relative urgency scale: High = 3, Medium = 2, "
                "Low = 1. This is not a measured risk score."
            )
    else:
        st.info("The backend did not return a prioritized fix list.")

    security, quality = classify_findings(result)

    st.markdown("### Findings distribution")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        render_severity_chart(all_findings)

    with chart_col2:
        render_category_chart(security, quality)

    st.markdown("### Recommended fixes")

    if remediation_items:
        for index, item in enumerate(remediation_items, start=1):
            render_remediation_item(item, index)
    else:
        st.info("No separate remediation results were returned.")

    st.markdown("### Additional recommendations from findings")

    if all_findings:
        for index, finding in enumerate(all_findings, start=1):
            st.markdown(
                f"**{index}. {finding_title(finding)}**"
                f" — {finding_recommendation(finding)}"
            )
    else:
        st.success("No findings were returned.")


# ============================================================
# REPORT EXPORT
# ============================================================

def build_report_metadata():
    result = st.session_state.review_result

    return {
        "filename": st.session_state.reviewed_filename,
        "language": st.session_state.reviewed_language,
        "review_time": st.session_state.review_time,
        "original_code": st.session_state.reviewed_source_code,
        "review_result": result,
        "code_review": result.get("code_review", result),
    }


def export_report():
    result = st.session_state.review_result

    if not result:
        return

    if review_is_stale():
        st.warning(
            "The source code has changed since this review. "
            "Run a new review before exporting a report."
        )
        return

    report = build_report_metadata()

    st.markdown("### Export review")

    st.download_button(
        "⬇ Download review report (JSON)",
        data=json.dumps(report, indent=4, ensure_ascii=False, default=str),
        file_name=(
            f"{Path(st.session_state.reviewed_filename).stem}"
            "_review_report.json"
        ),
        mime="application/json",
        width="stretch",
    )

    st.markdown("### PDF report")

    if st.button(
        "Generate PDF report",
        key="generate_pdf_report",
        width="stretch",
    ):
        # Include the original source code so the PDF generator
        # can include it in the detailed report.
        report_payload = {
            "filename": st.session_state.reviewed_filename,
            "language": st.session_state.reviewed_language,
            "review_time": st.session_state.review_time,
            "original_code": st.session_state.reviewed_source_code,
            "code_review": result.get("code_review", result),
        }

        try:
            with st.spinner("Generating your PDF report..."):
                response = requests.post(
                    f"{API_URL}/api/generate-report",
                    json=report_payload,
                    timeout=120,
                )

            if response.ok and response.content.startswith(b"%PDF"):
                safe_filename = (
                    Path(st.session_state.reviewed_filename).stem
                    or "code_review"
                )

                st.session_state.pdf_report_bytes = response.content
                st.session_state.pdf_report_filename = (
                    f"{safe_filename}_report.pdf"
                )

                st.success("PDF report generated successfully.")
            else:
                st.session_state.pdf_report_bytes = None

                st.error(
                    f"PDF generation failed. "
                    f"Server returned status {response.status_code}."
                )

                if response.text:
                    st.code(response.text[:1000])

        except requests.RequestException as exc:
            st.session_state.pdf_report_bytes = None
            st.error(f"Unable to connect to the backend: {exc}")

    if st.session_state.pdf_report_bytes:
        st.download_button(
            "⬇ Download review report (PDF)",
            data=st.session_state.pdf_report_bytes,
            file_name=st.session_state.pdf_report_filename,
            mime="application/pdf",
            key="download_pdf_report",
            width="stretch",
        )


# ============================================================
# AI ASSISTANT
# ============================================================

def ask_assistant(question):
    if not question.strip():
        return

    result = st.session_state.review_result
    stale = review_is_stale()

    if result and not stale:
        code_for_assistant = st.session_state.reviewed_source_code
        filename_for_assistant = st.session_state.reviewed_filename
        findings = get_findings(result)
        pr_summary = get_pr_summary(result)
    else:
        code_for_assistant = st.session_state.source_code
        filename_for_assistant = st.session_state.filename
        findings = []
        pr_summary = {}

    history = st.session_state.assistant_messages[-10:]

    st.session_state.assistant_messages.append({
        "role": "user",
        "content": question,
    })

    payload = {
        "question": question,
        "code": code_for_assistant,
        "filename": filename_for_assistant,
        "findings": findings,
        "review_summary": (
            pr_summary if isinstance(pr_summary, dict) else {}
        ),
        "chat_history": history,
    }

    try:
        with st.spinner("AI assistant is thinking..."):
            response = requests.post(
                f"{API_URL}/api/assistant/ask",
                json=payload,
                timeout=120,
            )

        if response.status_code == 200:
            data = response.json()

            answer = safe_text(
                data.get("answer")
                or data.get("response")
                or data.get("message"),
                "The assistant returned an empty response.",
            )
        else:
            answer = (
                f"Request failed ({response.status_code}): "
                f"{response.text[:400]}"
            )

    except requests.RequestException as exc:
        answer = f"Backend connection error: {exc}"
    except ValueError:
        answer = "The backend returned an invalid response."

    st.session_state.assistant_messages.append({
        "role": "assistant",
        "content": answer,
    })


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-icon">🛡️</div>
            <div>
                <div class="brand-name">SecureCode AI</div>
                <div class="brand-sub">INTELLIGENT CODE WORKSPACE</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Appearance")
    selected_theme = st.radio(
        "Dashboard theme",
        options=["dark", "light"],
        index=0 if st.session_state.theme_mode == "dark" else 1,
        format_func=lambda value: "🌙 Dark mode" if value == "dark" else "☀️ Light mode",
        horizontal=True,
        key="theme_selector",
    )
    if selected_theme != st.session_state.theme_mode:
        st.session_state.theme_mode = selected_theme
        st.rerun()

    st.markdown(
        '<div class="section-label">EXPLORER</div>',
        unsafe_allow_html=True,
    )

    st.markdown("**⌄ PROJECT FILES**")

    language_icon = "🐍" if st.session_state.language == "python" else "☕"

    st.markdown(
        f"""
        <div style="padding:10px;background:#17263b;
        border-left:3px solid #60a5fa;border-radius:5px;
        font-family:monospace;font-size:12px;color:#e5edf8;">
        {language_icon} {html.escape(st.session_state.filename)}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-label">OPEN FILE</div>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload Python or Java file",
        type=["py", "java"],
        help="Maximum file size: 1 MB.",
        key="source_file_upload",
    )

    if uploaded_file is not None:
        if uploaded_file.name != st.session_state.last_uploaded_file:
            file_bytes = uploaded_file.getvalue()

            if len(file_bytes) > MAX_FILE_SIZE:
                st.error("File exceeds the 1 MB limit.")
            else:
                try:
                    uploaded_code = file_bytes.decode("utf-8")
                    extension = Path(uploaded_file.name).suffix.lower()

                    selected_language = {
                        ".py": "python",
                        ".java": "java",
                    }.get(extension)

                    if selected_language:
                        st.session_state.source_code = uploaded_code
                        st.session_state.filename = uploaded_file.name
                        st.session_state.language = selected_language
                        st.session_state.last_uploaded_file = uploaded_file.name

                        reset_review()
                        st.session_state.editor_reset += 1
                        st.rerun()

                except UnicodeDecodeError:
                    st.error("Could not read this file as UTF-8.")

    st.caption("Maximum upload size: 1 MB · Python · Java")

    st.markdown(
        '<div class="section-label">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    if st.button("＋ New empty file", width="stretch"):
        st.session_state.source_code = ""
        st.session_state.filename = (
            "new_file.py"
            if st.session_state.language == "python"
            else "Main.java"
        )
        st.session_state.last_uploaded_file = None

        reset_review()
        st.session_state.editor_reset += 1
        st.rerun()

    if st.button("Clear review results", width="stretch"):
        reset_review()
        st.rerun()

    st.markdown(
        '<div class="section-label">BACKEND STATUS</div>',
        unsafe_allow_html=True,
    )

    if backend_status():
        st.markdown(
            '<span class="status status-online">● BACKEND ONLINE</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="status status-offline">● BACKEND OFFLINE</span>',
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="footer">
            SecureCode AI<br>
            Python and Java Code Review Workspace<br>
            Built with Streamlit and FastAPI
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# TOP HEADER
# ============================================================

header_left, header_language, header_button, header_status = st.columns(
    [4, 1.4, 1.7, 1.2]
)

with header_left:
    st.markdown(
        '<div class="workspace-title">Secure Code Workspace</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="workspace-subtitle">'
        'A unified workspace to inspect code quality, uncover security '
        'risks and prioritize safer fixes.'
        '</div>',
        unsafe_allow_html=True,
    )

with header_language:
    selected_language = st.selectbox(
        "Language",
        options=["python", "java"],
        index=0 if st.session_state.language == "python" else 1,
        format_func=lambda value: value.upper(),
        key="language_selector",
    )

    if selected_language != st.session_state.language:
        set_language(selected_language)
        st.rerun()

with header_button:
    if st.button(
        "▶ Review code",
        type="primary",
        width="stretch",
    ):
        analyze_code()

with header_status:
    st.markdown(
        f"""
        <div style="text-align:right;padding-top:8px;">
            <span class="status status-online">
                {st.session_state.language.upper()}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()


# ============================================================
# CODE WORKSPACE
# ============================================================

st.markdown("## Source editor")

language = st.session_state.language
language_icon = "🐍" if language == "python" else "☕"

st.markdown(
    f"""
    <div class="panel" style="padding:10px 13px;">
        <span style="font-family:monospace;font-size:12px;">
            {language_icon} {html.escape(st.session_state.filename)}
        </span>
        <span style="float:right;color:#9aabc1;font-size:10px;">
            {language.upper()} SOURCE
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)

if st_ace is not None:
    edited_code = st_ace(
        value=st.session_state.source_code,
        language=language,
        theme=("tomorrow" if st.session_state.theme_mode == "light" else "tomorrow_night"),
        key=f"code_editor_{st.session_state.editor_reset}",
        height=480,
        font_size=14,
        tab_size=4,
        show_gutter=True,
        show_print_margin=False,
        wrap=False,
        auto_update=True,
        min_lines=18,
        annotations=[],
    )

    if edited_code is not None:
        st.session_state.source_code = edited_code
else:
    st.session_state.source_code = st.text_area(
        f"{language.upper()} source code",
        value=st.session_state.source_code,
        height=480,
        key=f"fallback_editor_{st.session_state.editor_reset}",
    )

source_size = len(st.session_state.source_code.encode("utf-8"))

st.caption(
    f"{st.session_state.filename} · "
    f"{len(st.session_state.source_code.splitlines())} lines · "
    f"{source_size} bytes"
)

if source_size > MAX_FILE_SIZE:
    st.error("The current source exceeds the 1 MB review limit.")

file_col, review_col = st.columns(2)

with file_col:
    file_mime = (
        "text/x-python" if language == "python"
        else "text/x-java-source"
    )

    st.download_button(
        f"⬇ Download {language.upper()} file",
        data=st.session_state.source_code,
        file_name=st.session_state.filename,
        mime=file_mime,
        width="stretch",
    )

with review_col:
    if st.button(
        "▶ Analyze source code",
        type="primary",
        width="stretch",
    ):
        analyze_code()


# ============================================================
# REVIEW RESULTS
# ============================================================

result = st.session_state.review_result

if result:
    review = get_review_data(result)
    all_findings = get_findings(result)

    security_findings, quality_findings = classify_findings(result)
    counts = count_severities(all_findings)

    score, score_source = find_score(result, all_findings)
    decision = get_decision(result)
    pr_summary = get_pr_summary(result)

    syntax_result = result.get("syntax_validation", {})

    review_language = safe_text(
        st.session_state.reviewed_language or st.session_state.language
    ).upper()

    st.divider()
    st.markdown("## Review overview")

    st.caption(
        f"File: {st.session_state.reviewed_filename} · "
        f"Language: {review_language} · "
        f"Reviewed: {st.session_state.review_time or 'Unavailable'}"
    )

    stale = review_is_stale()

    if stale:
        st.warning(
            "The editor content has changed since this review. "
            "The results below belong to the previously reviewed version. "
            "Run a new analysis to refresh the findings and reports."
        )

    if isinstance(syntax_result, dict):
        if syntax_result.get("valid") is True:
            st.success(
                syntax_result.get("message", "Syntax validation passed.")
            )
        elif syntax_result.get("valid") is False:
            st.error(
                syntax_result.get("message", "Syntax validation failed.")
            )
        else:
            st.warning(
                syntax_result.get(
                    "message",
                    "Syntax validation was unavailable.",
                )
            )

    if review.get("status") == "skipped":
        st.warning(
            review.get("message", "Code analysis was skipped.")
        )

    metric_columns = st.columns(4)

    metric_data = [
        ("CODE HEALTH", f"{score:.0f}/100"),
        ("TOTAL FINDINGS", str(len(all_findings))),
        ("SECURITY ISSUES", str(len(security_findings))),
        ("CODE QUALITY", str(len(quality_findings))),
    ]

    for column, (label, value) in zip(metric_columns, metric_data):
        with column:
            st.markdown(
                f"""
                <div class="metric">
                    <div class="metric-label">{html.escape(label)}</div>
                    <div class="metric-value">{html.escape(value)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if score_source == "calculated":
        st.caption(
            "Frontend-calculated health score: High −15, Medium −7, "
            "Low −3 from 100. This is a project display metric, "
            "not a measured security guarantee."
        )
    else:
        st.caption("Health score was returned by the backend.")

    score_col, decision_col = st.columns([1, 2])

    with score_col:
        st.markdown("**Code health**")
        st.progress(score / 100)
        st.markdown(f"### {score:.0f} / 100")

    with decision_col:
        st.markdown("**Pull request decision**")

        if "CHANGES REQUIRED" in decision.upper():
            st.error(decision)
        elif "REVIEW REQUIRED" in decision.upper():
            st.warning(decision)
        elif "APPROVED" in decision.upper():
            st.success(decision)
        else:
            st.info(decision)

        if isinstance(pr_summary, dict) and pr_summary.get("summary"):
            st.write(pr_summary["summary"])

    st.markdown("### Findings at a glance")

    severity_columns = st.columns(3)

    for column, label, value in zip(
        severity_columns,
        ["High", "Medium", "Low"],
        [counts["HIGH"], counts["MEDIUM"], counts["LOW"]],
    ):
        with column:
            st.metric(f"{label} severity", value)

    st.divider()

    (
        overview_tab,
        quality_tab,
        security_tab,
        recommendations_tab,
        pr_tab,
    ) = st.tabs([
        "Overview",
        "Code analysis",
        "Security",
        "Recommendations & remediation",
        "PR summary",
    ])

    # --------------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------------

    with overview_tab:
        st.markdown("### Review snapshot")

        st.write(
            f"This review checks the submitted {review_language} "
            "source for maintainability issues and potential "
            "security vulnerabilities."
        )

        overview_rows = [
            {"Metric": "Total findings", "Value": len(all_findings)},
            {"Metric": "Security findings", "Value": len(security_findings)},
            {"Metric": "Code quality findings", "Value": len(quality_findings)},
            {"Metric": "High severity", "Value": counts["HIGH"]},
            {"Metric": "Medium severity", "Value": counts["MEDIUM"]},
            {"Metric": "Low severity", "Value": counts["LOW"]},
            {"Metric": "PR decision", "Value": decision},
        ]

        st.dataframe(
            pd.DataFrame(overview_rows).astype({"Value": "string"}),
            hide_index=True,
            width="stretch",
        )

        st.markdown("### Visual security overview")

        overview_left, overview_right = st.columns(2)

        with overview_left:
            st.markdown("**Code health score**")
            render_health_gauge(score)

        with overview_right:
            st.markdown("**Finding composition**")

            composition = []

            for group_name, group_findings in (
                ("Security", security_findings),
                ("Code quality", quality_findings),
            ):
                for severity in ("HIGH", "MEDIUM", "LOW"):
                    count = sum(
                        1 for finding in group_findings
                        if severity_of(finding) == severity
                    )

                    if count:
                        composition.append({
                            "Group": group_name,
                            "Severity": severity.title(),
                            "Count": count,
                        })

            if composition:
                composition_df = pd.DataFrame(composition)

                composition_fig = px.treemap(
                    composition_df,
                    path=["Group", "Severity"],
                    values="Count",
                    color="Severity",
                    color_discrete_map={
                        "High": "#fb7185",
                        "Medium": "#fbbf24",
                        "Low": "#34d399",
                    },
                    template=("plotly_white" if st.session_state.theme_mode == "light" else "plotly_dark"),
                )

                apply_chart_theme(composition_fig, 300)
                st.plotly_chart(
                    composition_fig,
                    width="stretch",
                    key=unique_plotly_key("dashboard"),
                )
            else:
                st.info("No findings to display.")

        chart_left, chart_right = st.columns(2)

        with chart_left:
            render_severity_chart(all_findings, "Severity distribution")

        with chart_right:
            render_category_chart(
                security_findings,
                quality_findings,
            )

    # --------------------------------------------------------
    # CODE ANALYSIS
    # --------------------------------------------------------

    with quality_tab:
        st.markdown("### Code quality analysis")
        st.caption(
            "Readability, maintainability, resource handling "
            "and coding practices."
        )

        render_finding_group(
            "Code quality findings",
            quality_findings,
        )

    # --------------------------------------------------------
    # SECURITY
    # --------------------------------------------------------

    with security_tab:
        st.markdown("### Security vulnerability analysis")
        st.caption(
            "Potential weaknesses that could expose data, "
            "accounts or systems."
        )

        render_finding_group(
            "Security vulnerabilities",
            security_findings,
        )

    # --------------------------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------------------------

    with recommendations_tab:
        st.markdown("### Recommendations and remediation")
        st.caption(
            "Use the priority list to decide what to fix first. "
            "Review suggested code before applying it."
        )

        render_recommendations(result, all_findings)

    # --------------------------------------------------------
    # PR SUMMARY
    # --------------------------------------------------------

    with pr_tab:
        st.markdown("### Pull request summary")
        st.markdown("**Decision**")

        if "CHANGES REQUIRED" in decision.upper():
            st.error(decision)
        elif "REVIEW REQUIRED" in decision.upper():
            st.warning(decision)
        elif "APPROVED" in decision.upper():
            st.success(decision)
        else:
            st.info(decision)

        if isinstance(pr_summary, dict):
            if pr_summary.get("summary"):
                st.markdown("### Executive summary")
                st.write(pr_summary["summary"])

            executive = pr_summary.get("executive_overview")

            if isinstance(executive, dict):
                st.markdown("### Executive overview")

                for key, value in executive.items():
                    with st.expander(
                        safe_text(key).replace("_", " ").title()
                    ):
                        if isinstance(value, (dict, list)):
                            st.json(value)
                        else:
                            st.write(value)

            roadmap = pr_summary.get("remediation_roadmap")

            if isinstance(roadmap, dict):
                st.markdown("### Remediation roadmap")

                for phase_key in (
                    "phase_1",
                    "phase_2",
                    "phase_3",
                ):
                    phase = roadmap.get(phase_key)

                    if isinstance(phase, dict):
                        with st.expander(
                            safe_text(
                                phase.get("title", phase_key)
                            )
                        ):
                            st.write(phase.get("description", ""))
                            st.caption(
                                f"Findings: {phase.get('finding_count', 0)}"
                            )

                            tasks = phase.get("tasks")

                            if isinstance(tasks, list):
                                for task in tasks:
                                    st.markdown(f"- {safe_text(task)}")

            prioritized = get_list(
                pr_summary,
                "prioritized_fix_list",
            )

            if prioritized:
                st.markdown("### Prioritized fix list")

                priority_display = []

                for item in prioritized:
                    if isinstance(item, dict):
                        priority_display.append({
                            "Priority": item.get("priority", ""),
                            "Issue": item.get("type", ""),
                            "Severity": item.get("severity", ""),
                            "Line": item.get("line", ""),
                            "Action": item.get("action", ""),
                        })

                if priority_display:
                    st.dataframe(
                        pd.DataFrame(priority_display),
                        hide_index=True,
                        width="stretch",
                    )

            if pr_summary.get("quality_assessment"):
                st.markdown("### Quality assessment")
                st.write(pr_summary["quality_assessment"])

        elif isinstance(pr_summary, str):
            st.write(pr_summary)
        else:
            st.info(
                "No separate PR summary was returned by the backend."
            )

        st.markdown("### Review statistics")

        statistics = pd.DataFrame([
            {"Metric": "Total findings", "Count": len(all_findings)},
            {"Metric": "Security findings", "Count": len(security_findings)},
            {"Metric": "Code quality findings", "Count": len(quality_findings)},
            {"Metric": "High severity", "Count": counts["HIGH"]},
            {"Metric": "Medium severity", "Count": counts["MEDIUM"]},
            {"Metric": "Low severity", "Count": counts["LOW"]},
        ])

        st.dataframe(
            statistics,
            hide_index=True,
            width="stretch",
        )

    st.divider()
    export_report()

else:
    st.divider()

    st.info(
        f"No review results yet. Analyze your "
        f"{st.session_state.language.upper()} source code to see "
        "the health score, code analysis, security findings, "
        "recommendations and PR summary."
    )


# ============================================================
# AI CODE ASSISTANT
# ============================================================

st.divider()
st.markdown("## AI code assistant")

st.markdown(
    """
    <div class="panel">
        <div style="font-weight:700;font-size:15px;">
            🤖 Code-aware help
        </div>
        <div class="muted" style="margin-top:7px;">
            Ask questions about your submitted Python or Java code,
            detected findings, security risks and possible fixes.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if review_is_stale():
    st.caption(
        "Your editor has changed since the last review. "
        "The assistant will receive the current source without "
        "the previous review findings."
    )

chat_container = st.container(height=450)

with chat_container:
    if not st.session_state.assistant_messages:
        st.info(
            "Welcome! Ask me about your Python or Java code, "
            "security issues or code quality findings."
        )

    for message in st.session_state.assistant_messages:
        role = message.get("role", "assistant")

        with st.chat_message(
            "user" if role == "user" else "assistant"
        ):
            st.markdown(message.get("content", ""))

with st.form("assistant_form", clear_on_submit=True):
    question = st.text_input(
        "Ask your code assistant",
        placeholder=(
            "Example: Explain the security vulnerability "
            "in my submitted code..."
        ),
    )

    submitted = st.form_submit_button(
        "Send message ➤",
        type="primary",
        width="stretch",
    )

if submitted and question.strip():
    ask_assistant(question)
    st.rerun()


# ============================================================
# SUGGESTED QUESTIONS
# ============================================================

with st.expander("Suggested questions", expanded=False):
    suggestions = [
        "What is wrong with my submitted code?",
        "Explain my security vulnerabilities.",
        "How do I fix SQL injection?",
        "Explain my code quality issues.",
        "Show secure code for my function.",
        "What did I ask in my previous question?",
    ]

    for index, suggestion in enumerate(suggestions):
        if st.button(
            suggestion,
            key=f"suggestion_{index}",
            width="stretch",
        ):
            ask_assistant(suggestion)
            st.rerun()

if st.button("Clear conversation", width="stretch"):
    st.session_state.assistant_messages = []
    st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        SecureCode AI · Intelligent Code Review and Security Workspace
    </div>
    """,
    unsafe_allow_html=True,
)