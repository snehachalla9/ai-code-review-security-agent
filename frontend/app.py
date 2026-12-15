
import html
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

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
    "pdf_report_bytes": None,
    "pdf_report_filename": "securecode_review_report.pdf",
    "review_time": None,
    "assistant_messages": [],
    "editor_reset": 0,
    "last_uploaded_file": None,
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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --bg: #0b1020;
        --panel: #111b2b;
        --panel2: #172338;
        --border: #29384e;
        --text: #e8eef8;
        --muted: #9aabc1;
        --blue: #60a5fa;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--bg);
        color: var(--text);
        font-family: Inter, sans-serif;
    }

    [data-testid="stHeader"] {
        background: rgba(11,16,32,.96);
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 2.2rem;
        padding-bottom: 3rem;
        max-width: 1600px;
    }

    [data-testid="stSidebar"] {
        background: #0e1727;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: var(--text);
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 8px 0 18px;
        border-bottom: 1px solid var(--border);
        margin-bottom: 18px;
    }

    .brand-icon {
        width: 40px;
        height: 40px;
        border-radius: 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #18365d;
        font-size: 22px;
    }

    .brand-name {
        font-size: 17px;
        font-weight: 700;
        color: #f1f5f9;
    }

    .brand-sub {
        font-size: 10px;
        color: var(--muted);
        letter-spacing: 1.2px;
    }

    .section-label {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.3px;
        color: #8193ad;
        margin: 18px 0 9px;
    }

    .workspace-title {
        font-size: 25px;
        font-weight: 700;
        color: #f1f5f9;
        line-height: 1.3;
    }

    .workspace-subtitle {
        font-size: 13px;
        color: var(--muted);
        margin-top: 5px;
    }

    .panel {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 12px;
    }

    .metric {
        background: #131f31;
        border: 1px solid var(--border);
        padding: 15px;
        border-radius: 10px;
        min-height: 104px;
    }

    .metric-label {
        color: var(--muted);
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: .8px;
    }

    .metric-value {
        font-size: 24px;
        font-weight: 700;
        margin-top: 9px;
        color: #f1f5f9;
        overflow-wrap: anywhere;
    }

    .finding {
        border: 1px solid var(--border);
        background: #111b2b;
        border-radius: 9px;
        padding: 13px;
        margin: 9px 0;
    }

    .finding-title {
        color: #e5edf8;
        font-size: 13px;
        font-weight: 650;
    }

    .finding-detail {
        color: #a7b6ca;
        font-size: 12px;
        margin-top: 7px;
        line-height: 1.65;
    }

    .severity-high {
        color: #fda4af;
        background: #431d2a;
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .severity-medium {
        color: #fcd34d;
        background: #42331b;
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .severity-low {
        color: #86efac;
        background: #173a2d;
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .recommendation {
        background: #14243a;
        border: 1px solid #294568;
        border-left: 3px solid #60a5fa;
        border-radius: 9px;
        padding: 14px;
        margin: 10px 0;
    }

    .recommendation-title {
        color: #bfdbfe;
        font-size: 13px;
        font-weight: 700;
    }

    .recommendation-text {
        color: #c1ccda;
        font-size: 12px;
        line-height: 1.65;
        margin-top: 7px;
    }

    .status {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 10px;
        font-weight: 700;
    }

    .status-online {
        color: #6ee7b7;
        background: #10352e;
    }

    .status-offline {
        color: #fda4af;
        background: #401d2a;
    }

    .muted {
        color: var(--muted);
        font-size: 12px;
    }

    .footer {
        color: #718198;
        font-size: 10px;
        border-top: 1px solid var(--border);
        padding-top: 12px;
        margin-top: 24px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 7px;
        font-weight: 600;
        font-size: 12px;
        min-height: 38px;
    }

    div.stButton > button[kind="primary"] {
        background: #2563eb;
        border: 1px solid #3b82f6;
        color: white;
    }

    div[data-testid="stChatMessage"] {
        background: #121d2d;
        border: 1px solid var(--border);
        border-radius: 9px;
    }

    textarea, input {
        font-family: 'JetBrains Mono', monospace !important;
    }

    [data-testid="stFileUploader"] {
        background: #111b2b;
        border: 1px dashed #34445d;
        border-radius: 8px;
        padding: 8px;
    }

    [data-testid="stTabs"] button {
        font-weight: 600;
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
    return safe_text(
        finding.get("severity", "LOW")
    ).upper()


def finding_title(finding):
    return safe_text(
        finding.get("type")
        or finding.get("vulnerability")
        or finding.get("title")
        or finding.get("name"),
        "Code issue",
    )


def finding_line(finding):
    return finding.get(
        "line",
        finding.get("line_number", "?")
    )


def finding_message(finding):
    return safe_text(
        finding.get("message")
        or finding.get("description")
        or finding.get("details")
        or finding.get("original_message"),
        "No additional details provided.",
    )


def finding_recommendation(finding):
    return safe_text(
        finding.get("recommendation")
        or finding.get("suggestion")
        or finding.get("fix")
        or finding.get("action"),
        "Review this issue and apply a secure coding practice.",
    )


def get_findings(result):
    review = get_review_data(result)

    all_findings = get_list(review, "all_findings")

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

    combined = []

    for finding in security + quality + all_findings:
        if finding not in combined:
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

    security_keywords = (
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
            or any(word in title for word in security_keywords)
        ):
            security.append(finding)
        else:
            quality.append(finding)

    return security, quality


def count_severities(findings):
    counts = {
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
    }

    for finding in findings:

        severity = severity_of(finding)

        if severity in counts:
            counts[severity] += 1

    return counts


def find_score(result, all_findings):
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

    counts = count_severities(all_findings)

    derived = max(
        0,
        100
        - counts["HIGH"] * 15
        - counts["MEDIUM"] * 7
        - counts["LOW"] * 3,
    )

    return float(derived), "calculated"


def get_decision(result):
    review = get_review_data(result)

    summary = review.get("pr_summary", {})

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

        response = requests.get(
            f"{API_URL}/health",
            timeout=3,
        )

        return response.status_code == 200

    except requests.RequestException:
        return False


def reset_review():
    st.session_state.review_result = None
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
        "main.py"
        if language == "python"
        else "Main.java"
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

        with st.spinner(
            f"Analyzing your {language.upper()} code..."
        ):

            response = requests.post(
                f"{API_URL}/api/submit-code",
                json={
                    "code": code,
                    "language": language,
                    "filename": filename,
                },
                timeout=180,
            )

        if response.status_code == 200:

            payload = response.json()

            if payload.get("status") != "success":

                st.error(
                    "The backend did not report a successful review."
                )

                st.json(payload)
                return

            st.session_state.pdf_report_bytes = None
            st.session_state.review_result = payload

            st.session_state.review_time = datetime.now().strftime(
                "%d %b %Y, %I:%M:%S %p"
            )

            st.session_state.assistant_messages = []

            syntax_result = payload.get(
                "syntax_validation",
                {},
            )

            if syntax_result.get("valid") is True:

                st.success(
                    f"{language.upper()} code analysis completed successfully."
                )

            elif syntax_result.get("valid") is False:

                st.warning(
                    "Syntax validation failed. Code analysis was skipped."
                )

            else:

                st.warning(
                    "Syntax validation could not be performed. "
                    "Review the validation message."
                )

        else:

            st.error(
                f"Review failed ({response.status_code}): "
                f"{response.text[:700]}"
            )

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
    }.get(severity, "severity-low")

    title = html.escape(finding_title(finding))
    message = html.escape(finding_message(finding))
    recommendation = html.escape(
        finding_recommendation(finding)
    )
    line = html.escape(str(finding_line(finding)))

    st.markdown(
        f"""
        <div class="finding">
            <div style="display:flex;justify-content:space-between;gap:10px;">
                <div class="finding-title">{index}. {title}</div>
                <span class="{severity_class}">{html.escape(severity)}</span>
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

    order = {
        "HIGH": 0,
        "MEDIUM": 1,
        "LOW": 2,
    }

    sorted_findings = sorted(
        findings,
        key=lambda item: order.get(
            severity_of(item),
            3,
        ),
    )

    for index, finding in enumerate(
        sorted_findings,
        start=1,
    ):
        render_finding(finding, index)


# ============================================================
# RECOMMENDATIONS AND REMEDIATION
# ============================================================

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

    severity = safe_text(
        item.get("severity", "Not specified")
    ).upper()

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

    original_message = safe_text(
        item.get("original_message")
    )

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

        st.code(
            str(corrected_code),
            language=st.session_state.language,
        )

    else:

        st.info(
            "No automatic code template is available for this finding. "
            "Apply the recommendation manually and review the result."
        )


def render_recommendations(result, all_findings):

    review = get_review_data(result)

    remediation_items = get_list(
        review,
        "remediation_results",
        "remediations",
    )

    pr_summary = get_pr_summary(result)

    prioritized = []

    if isinstance(pr_summary, dict):

        prioritized = get_list(
            pr_summary,
            "prioritized_fix_list",
        )

    st.markdown("### Fix priority")

    st.caption(
        "Start with high-severity security issues, "
        "then address medium and low issues."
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
                    "Issue": safe_text(
                        item.get("type"),
                        "Code issue",
                    ),
                    "Severity": safe_text(
                        item.get("severity"),
                        "Unknown",
                    ).title(),
                    "Line": item.get("line", "?"),
                })

        if priority_rows:

            st.dataframe(
                pd.DataFrame(priority_rows),
                hide_index=True,
                width="stretch",
            )

        severity_order = {
            "HIGH": 0,
            "MEDIUM": 1,
            "LOW": 2,
        }

        sorted_priorities = sorted(
            [
                item
                for item in prioritized
                if isinstance(item, dict)
            ],
            key=lambda item: (
                int(item.get("priority", 999))
                if str(item.get("priority", "")).isdigit()
                else severity_order.get(
                    safe_text(item.get("severity")).upper(),
                    3,
                )
            ),
        )

        chart_rows = []

        for item in sorted_priorities:

            chart_rows.append({
                "Fix": safe_text(
                    item.get("type"),
                    "Code issue",
                ),
                "Priority score": max(
                    1,
                    4 - severity_order.get(
                        safe_text(item.get("severity")).upper(),
                        3,
                    ),
                ),
            })

        if chart_rows:

            st.markdown("### Recommendation priority graph")

            priority_df = pd.DataFrame(
                chart_rows
            ).set_index("Fix")

            st.bar_chart(
                priority_df,
                width="stretch",
            )

            st.caption(
                "The graph uses a display scale: High = 4, "
                "Medium = 3, Low = 2. It represents fix urgency, "
                "not measured risk."
            )

    else:

        st.info(
            "The backend did not return a prioritized fix list."
        )

    counts = count_severities(all_findings)

    st.markdown("### Findings by severity")

    severity_df = pd.DataFrame(
        {
            "Number of findings": [
                counts["HIGH"],
                counts["MEDIUM"],
                counts["LOW"],
            ]
        },
        index=["High", "Medium", "Low"],
    )

    st.bar_chart(
        severity_df,
        width="stretch",
    )

    security, quality = classify_findings(result)

    category_df = pd.DataFrame(
        {
            "Number of findings": [
                len(security),
                len(quality),
            ]
        },
        index=["Security", "Code quality"],
    )

    st.markdown("### Findings by category")

    st.bar_chart(
        category_df,
        width="stretch",
    )

    st.markdown("### Recommended fixes")

    if remediation_items:

        for index, item in enumerate(
            remediation_items,
            start=1,
        ):
            render_remediation_item(item, index)

    else:

        st.info(
            "No separate remediation results were returned."
        )

    st.markdown("### Additional recommendations from findings")

    if all_findings:

        for index, finding in enumerate(
            all_findings,
            start=1,
        ):

            st.markdown(
                f"**{index}. {finding_title(finding)}** — "
                f"{finding_recommendation(finding)}"
            )

    else:

        st.success("No findings were returned.")


# ============================================================
# REPORT EXPORT
# ============================================================

def export_report():

    result = st.session_state.review_result

    if not result:
        return

    report = {
        "filename": st.session_state.filename,
        "language": st.session_state.language,
        "review_time": st.session_state.review_time,
        "review_result": result,
    }

    # Existing JSON export.
    st.download_button(
        "⬇ Download review report (JSON)",
        data=json.dumps(
            report,
            indent=4,
            default=str,
        ),
        file_name="securecode_review_report.json",
        mime="application/json",
        width="stretch",
    )

    st.markdown("### PDF report")

    # Generate the PDF only when requested.
    if st.button(
        "Generate PDF report",
        key="generate_pdf_report",
        width="stretch",
    ):

        report_payload = {
            "filename": st.session_state.filename,
            "language": st.session_state.language,
            "review_time": st.session_state.review_time,
            "code_review": result.get("code_review", result),
        }

        try:

            with st.spinner("Generating your PDF report..."):

                response = requests.post(
                    f"{API_URL}/api/generate-report",
                    json=report_payload,
                    timeout=60,
                )

            if response.ok and response.content.startswith(b"%PDF"):

                safe_filename = Path(
                    st.session_state.filename
                ).stem or "code_review"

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

        except requests.RequestException:

            st.session_state.pdf_report_bytes = None

            st.error(
                "Unable to connect to the backend. "
                "Please check whether the FastAPI server is running."
            )

    # Keep the generated PDF available across Streamlit reruns.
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

    findings = get_findings(
        st.session_state.review_result
    )

    review = get_review_data(
        st.session_state.review_result
    )

    pr_summary = get_pr_summary(
        st.session_state.review_result
    )

    history = st.session_state.assistant_messages[-10:]

    st.session_state.assistant_messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    payload = {
        "question": question,
        "code": st.session_state.source_code,
        "filename": st.session_state.filename,
        "findings": findings,
        "review_summary": (
            pr_summary
            if isinstance(pr_summary, dict)
            else {}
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

    st.session_state.assistant_messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )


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

    st.markdown(
        '<div class="section-label">EXPLORER</div>',
        unsafe_allow_html=True,
    )

    st.markdown("**⌄ PROJECT FILES**")

    language_icon = (
        "🐍"
        if st.session_state.language == "python"
        else "☕"
    )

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

                    extension = Path(
                        uploaded_file.name
                    ).suffix.lower()

                    if extension == ".py":
                        selected_language = "python"

                    elif extension == ".java":
                        selected_language = "java"

                    else:
                        selected_language = None

                    if selected_language:

                        st.session_state.source_code = uploaded_code

                        st.session_state.filename = uploaded_file.name

                        st.session_state.language = selected_language

                        st.session_state.last_uploaded_file = uploaded_file.name

                        reset_review()

                        st.session_state.editor_reset += 1

                        st.rerun()

                except UnicodeDecodeError:

                    st.error(
                        "Could not read this file as UTF-8."
                    )

    st.caption(
        "Maximum upload size: 1 MB · Python (.py) · Java (.java)"
    )

    st.markdown(
        '<div class="section-label">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    if st.button(
        "＋ New empty file",
        width="stretch",
    ):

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

    if st.button(
        "Clear review results",
        width="stretch",
    ):

        reset_review()
        st.rerun()

    st.markdown(
        '<div class="section-label">BACKEND STATUS</div>',
        unsafe_allow_html=True,
    )

    if backend_status():

        st.markdown(
            '<span class="status status-online">'
            '● BACKEND ONLINE</span>',
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            '<span class="status status-offline">'
            '● BACKEND OFFLINE</span>',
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
        '<div class="workspace-title">Code Workspace</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="workspace-subtitle">'
        'Review code quality, identify security risks and understand how to fix them.'
        '</div>',
        unsafe_allow_html=True,
    )

with header_language:

    selected_language = st.selectbox(
        "Language",
        options=["python", "java"],
        index=(
            0
            if st.session_state.language == "python"
            else 1
        ),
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

    language_label = st.session_state.language.upper()

    st.markdown(
        f"""
        <div style="text-align:right;padding-top:8px;">
            <span class="status status-online">
                {language_label}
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

language_icon = (
    "🐍"
    if language == "python"
    else "☕"
)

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
        theme="tomorrow_night",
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

st.caption(
    f"{st.session_state.filename} · "
    f"{len(st.session_state.source_code.splitlines())} lines · "
    f"{len(st.session_state.source_code.encode('utf-8'))} bytes"
)

file_col, review_col = st.columns(2)

with file_col:

    file_mime = (
        "text/x-python"
        if language == "python"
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

    security_findings, quality_findings = classify_findings(
        result
    )

    counts = count_severities(all_findings)

    score, score_source = find_score(
        result,
        all_findings,
    )

    decision = get_decision(result)

    pr_summary = get_pr_summary(result)

    syntax_result = result.get(
        "syntax_validation",
        {},
    )

    review_language = safe_text(
        review.get(
            "language",
            st.session_state.language,
        )
    ).upper()

    st.divider()

    st.markdown("## Review overview")

    st.caption(
        f"File: {st.session_state.filename} · "
        f"Language: {review_language} · "
        f"Reviewed: {st.session_state.review_time or 'Time unavailable'}"
    )

    if syntax_result.get("valid") is True:

        st.success(
            syntax_result.get(
                "message",
                "Syntax validation passed.",
            )
        )

    elif syntax_result.get("valid") is False:

        st.error(
            syntax_result.get(
                "message",
                "Syntax validation failed.",
            )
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
            review.get(
                "message",
                "Code analysis was skipped.",
            )
        )

    metric_columns = st.columns(4)

    metric_data = [
        ("CODE HEALTH", f"{score:.0f}/100"),
        ("TOTAL FINDINGS", str(len(all_findings))),
        ("SECURITY ISSUES", str(len(security_findings))),
        ("CODE QUALITY", str(len(quality_findings))),
    ]

    for column, (label, value) in zip(
        metric_columns,
        metric_data,
    ):

        with column:

            st.markdown(
                f"""
                <div class="metric">
                    <div class="metric-label">
                        {html.escape(label)}
                    </div>
                    <div class="metric-value">
                        {html.escape(value)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if score_source == "calculated":

        st.caption(
            "Health score is calculated in the frontend using the "
            "project's existing rule: High −15, Medium −7, Low −3 "
            "from 100. The backend does not currently provide a "
            "health score."
        )

    else:

        st.caption(
            "Health score was returned by the backend."
        )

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

        if isinstance(pr_summary, dict):

            summary_text = pr_summary.get("summary")

            if summary_text:
                st.write(summary_text)

    st.markdown("### Findings at a glance")

    severity_columns = st.columns(3)

    for column, label, value in zip(
        severity_columns,
        ["High", "Medium", "Low"],
        [
            counts["HIGH"],
            counts["MEDIUM"],
            counts["LOW"],
        ],
    ):

        with column:

            st.metric(
                f"{label} severity",
                value,
            )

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
            {
                "Metric": "Total findings",
                "Value": len(all_findings),
            },
            {
                "Metric": "Security findings",
                "Value": len(security_findings),
            },
            {
                "Metric": "Code quality findings",
                "Value": len(quality_findings),
            },
            {
                "Metric": "High severity",
                "Value": counts["HIGH"],
            },
            {
                "Metric": "Medium severity",
                "Value": counts["MEDIUM"],
            },
            {
                "Metric": "Low severity",
                "Value": counts["LOW"],
            },
            {
                "Metric": "PR decision",
                "Value": decision,
            },
        ]

        st.dataframe(
            pd.DataFrame(overview_rows),
            hide_index=True,
            width="stretch",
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

        render_recommendations(
            result,
            all_findings,
        )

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

                st.markdown("**Executive summary**")

                st.write(pr_summary["summary"])

            executive = pr_summary.get(
                "executive_overview"
            )

            if isinstance(executive, dict):

                st.markdown("**Executive overview**")

                st.json(executive)

            roadmap = pr_summary.get(
                "remediation_roadmap"
            )

            if isinstance(roadmap, dict):

                st.markdown("**Remediation roadmap**")

                for phase_key in (
                    "phase_1",
                    "phase_2",
                    "phase_3",
                ):

                    phase = roadmap.get(phase_key)

                    if isinstance(phase, dict):

                        st.markdown(
                            f"**{phase.get('title', phase_key)}**"
                        )

                        st.write(
                            phase.get("description", "")
                        )

                        st.caption(
                            f"Findings: {phase.get('finding_count', 0)}"
                        )

            prioritized = get_list(
                pr_summary,
                "prioritized_fix_list",
            )

            if prioritized:

                st.markdown("**Prioritized fix list**")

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

                st.markdown("**Quality assessment**")

                st.write(
                    pr_summary["quality_assessment"]
                )

        elif isinstance(pr_summary, str):

            st.write(pr_summary)

        else:

            st.info(
                "No separate PR summary was returned by the backend."
            )

        st.markdown("**Review statistics**")

        st.write(
            f"- Total findings: {len(all_findings)}\n"
            f"- Security findings: {len(security_findings)}\n"
            f"- Code quality findings: {len(quality_findings)}\n"
            f"- High: {counts['HIGH']} · "
            f"Medium: {counts['MEDIUM']} · "
            f"Low: {counts['LOW']}"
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

# Conversation display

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

            st.markdown(
                message.get("content", "")
            )


# Question input

with st.form(
    "assistant_form",
    clear_on_submit=True,
):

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

with st.expander(
    "Suggested questions",
    expanded=False,
):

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


if st.button(
    "Clear conversation",
    width="stretch",
):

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
