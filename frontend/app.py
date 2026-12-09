
import json
import html
from datetime import datetime

import requests
import streamlit as st
from streamlit_ace import st_ace


# ==========================================================
# CONFIGURATION
# ==========================================================

API_URL = "http://127.0.0.1:8000"
MAX_FILE_SIZE = 1024 * 1024

st.set_page_config(
    page_title="SecureCode AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================================
# SESSION STATE
# ==========================================================

defaults = {
    "source_code": "",
    "filename": "main.py",
    "review_result": None,
    "review_time": None,
    "editor_reset": 0,
    "last_uploaded_file": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================================
# PROFESSIONAL DARK THEME
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #080d17;
    --surface: #101827;
    --surface2: #151f30;
    --border: #273449;
    --text: #e8edf5;
    --muted: #8998ad;
    --blue: #5797ff;
    --red: #ff6878;
    --yellow: #f2bd5b;
    --green: #52d6a0;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: var(--bg);
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 20px;
    margin-bottom: 30px;
}

.logo {
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.7px;
    color: white;
}

.logo span {
    color: var(--blue);
}

.logo-caption {
    font-size: 9px;
    letter-spacing: 2px;
    color: var(--muted);
    margin-top: 4px;
}

.product-tag {
    color: #8eb9ff;
    background: #142b4a;
    border: 1px solid #244a78;
    padding: 7px 13px;
    border-radius: 7px;
    font-size: 11px;
    font-weight: 700;
}

.page-title {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -0.7px;
    color: white;
}

.page-description {
    color: var(--muted);
    font-size: 13px;
    margin-top: 5px;
    margin-bottom: 25px;
}

.section-heading {
    color: #e8edf5;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 10px;
}

.section-caption {
    color: var(--muted);
    font-size: 11px;
    margin-bottom: 13px;
}

.panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 17px;
}

.metric {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    min-height: 105px;
}

.metric-label {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 1px;
    font-weight: 700;
}

.metric-number {
    color: white;
    font-size: 29px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-caption {
    color: var(--muted);
    font-size: 10px;
    margin-top: 3px;
}

.finding {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 15px;
    margin-bottom: 9px;
}

.finding-title {
    font-size: 13px;
    font-weight: 700;
    color: white;
}

.finding-meta {
    color: var(--muted);
    font-size: 11px;
    margin-top: 7px;
}

.finding-message {
    color: #c2ccda;
    font-size: 12px;
    margin-top: 10px;
    line-height: 1.6;
}

.muted {
    color: var(--muted);
    font-size: 12px;
}

hr {
    border-color: var(--border);
}

.stButton > button {
    min-height: 43px;
    border-radius: 8px;
    font-weight: 700;
}

.stDownloadButton > button {
    min-height: 40px;
    border-radius: 8px;
}

div[data-testid="stTabs"] button {
    font-size: 12px;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #75aaff;
    border-bottom-color: #5797ff;
}

div[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
}

div[data-testid="stFileUploader"] {
    background: var(--surface);
    border: 1px dashed #40516b;
    border-radius: 9px;
    padding: 10px;
}

div[data-testid="stFileUploader"] section {
    background: transparent;
}

div[data-testid="stTextInput"] input {
    background: #111a29;
    color: white;
    border-color: var(--border);
}

.footer {
    text-align: center;
    color: #64748b;
    font-size: 10px;
    padding: 30px 0 10px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def severity_of(finding):
    return str(finding.get("severity", "Low")).capitalize()


def finding_title(finding):
    return (
        finding.get("type")
        or finding.get("vulnerability")
        or "Code Finding"
    )


def finding_line(finding):
    return finding.get("line", "Not specified")


def finding_message(finding):
    return finding.get(
        "message",
        "No additional description was provided."
    )


def finding_recommendation(finding):
    return finding.get(
        "recommendation",
        "Review this issue and apply an appropriate correction."
    )


def calculate_severity(findings):
    result = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for finding in findings:
        severity = severity_of(finding)

        if severity in result:
            result[severity] += 1

    return result


def metric_card(label, number, caption, color=None):
    number_color = color or "#ffffff"

    st.markdown(
        f"""
        <div class="metric">
            <div class="metric-label">{html.escape(str(label))}</div>
            <div class="metric-number" style="color:{number_color}">
                {html.escape(str(number))}
            </div>
            <div class="metric-caption">{html.escape(str(caption))}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_findings(findings):
    if not findings:
        st.success("No findings were reported in this category.")
        return

    for finding in findings:
        if not isinstance(finding, dict):
            continue

        title = html.escape(str(finding_title(finding)))
        message = html.escape(str(finding_message(finding)))
        line = html.escape(str(finding_line(finding)))
        severity = severity_of(finding)

        if severity == "High":
            color = "#ff6878"
        elif severity == "Medium":
            color = "#f2bd5b"
        else:
            color = "#52d6a0"

        st.markdown(
            f"""
            <div class="finding">
                <div style="display:flex;justify-content:space-between;gap:12px;">
                    <div class="finding-title">{title}</div>
                    <div style="color:{color};font-size:10px;font-weight:800;">
                        {html.escape(severity.upper())}
                    </div>
                </div>
                <div class="finding-meta">Line {line}</div>
                <div class="finding-message">{message}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.expander("View details and recommendation"):
            st.markdown("**Recommendation**")
            st.write(finding_recommendation(finding))

            if finding.get("corrected_code"):
                st.markdown("**Suggested code**")
                st.code(
                    finding["corrected_code"],
                    language="python"
                )

            with st.expander("Technical details"):
                st.json(finding)


def analyze_code(code, filename):
    if not code.strip():
        st.warning("Enter Python code or upload a file first.")
        return

    if len(code.encode("utf-8")) > MAX_FILE_SIZE:
        st.error("The source code exceeds the 1 MB file limit.")
        return

    try:
        with st.spinner("Analyzing your source code..."):
            response = requests.post(
                f"{API_URL}/api/submit-code",
                json={
                    "code": code,
                    "language": "python"
                },
                timeout=180
            )

        if response.status_code != 200:
            try:
                message = response.json().get(
                    "detail",
                    response.text
                )
            except ValueError:
                message = response.text

            st.error(f"Analysis failed: {message}")
            return

        result = response.json()

        # Keep the submitted filename consistent throughout the report.
        result["filename"] = filename

        code_review = result.get("code_review")

        if isinstance(code_review, dict):
            code_review["filename"] = filename

            pr_summary = code_review.get("pr_summary")

            if isinstance(pr_summary, dict):
                pr_summary["filename"] = filename

                executive_overview = pr_summary.get(
                    "executive_overview"
                )

                if isinstance(executive_overview, dict):
                    executive_overview["filename"] = filename

        st.session_state.review_result = result
        st.session_state.review_time = datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )

    except requests.Timeout:
        st.error("The analysis took too long. Please try again.")

    except requests.ConnectionError:
        st.error("Unable to complete the request. Please try again.")

    except requests.RequestException as error:
        st.error(f"Request failed: {error}")

    except ValueError:
        st.error("The server returned an invalid response.")


# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
<div class="topbar">
    <div>
        <div class="logo">🛡 SecureCode <span>AI</span></div>
        <div class="logo-caption">INTELLIGENT CODE REVIEW & SECURITY</div>
    </div>
    <div class="product-tag">PYTHON WORKSPACE</div>
</div>
""", unsafe_allow_html=True)


# ==========================================================
# PAGE INTRODUCTION
# ==========================================================

st.markdown(
    '<div class="page-title">Code Review</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-description">'
    'Identify potential vulnerabilities and code quality issues before your code reaches production.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# CODE EDITOR
# ==========================================================

st.markdown(
    '<div class="section-heading">Source code</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-caption">'
    'Upload a Python file or write your code directly in the editor.'
    '</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload Python file",
    type=["py"],
    key="python_upload"
)

if uploaded_file is not None:
    if uploaded_file.name != st.session_state.last_uploaded_file:
        file_bytes = uploaded_file.getvalue()

        if len(file_bytes) > MAX_FILE_SIZE:
            st.error("File exceeds the 1 MB upload limit.")
        else:
            try:
                st.session_state.source_code = file_bytes.decode("utf-8")
                st.session_state.filename = uploaded_file.name
                st.session_state.last_uploaded_file = uploaded_file.name
                st.session_state.editor_reset += 1
            except UnicodeDecodeError:
                st.error("The uploaded file is not valid UTF-8.")

editor_left, editor_right = st.columns([5, 1])

with editor_left:
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:8px;margin:8px 0 10px;">
            <span style="color:#e5edf7;font-size:12px;font-weight:700;">
                {html.escape(st.session_state.filename)}
            </span>
            <span style="color:#5797ff;font-size:10px;">PYTHON</span>
        </div>
        """,
        unsafe_allow_html=True
    )

with editor_right:
    st.markdown(
        '<div style="text-align:right;color:#8998ad;font-size:11px;margin-top:12px;">'
        'MAX 1 MB'
        '</div>',
        unsafe_allow_html=True
    )

editor_value = st_ace(
    value=st.session_state.source_code,
    language="python",
    theme="tomorrow_night",
    key=f"securecode_editor_{st.session_state.editor_reset}",
    height=390,
    font_size=14,
    tab_size=4,
    show_gutter=True,
    show_print_margin=False,
    wrap=False,
    auto_update=True
)

if editor_value is not None:
    st.session_state.source_code = editor_value


# ==========================================================
# ACTION BAR
# ==========================================================

action_left, action_right = st.columns([3, 1])

with action_left:
    st.caption("Python source files only · Maximum file size: 1 MB")

with action_right:
    analyze_clicked = st.button(
        "▶  Analyze Code",
        type="primary",
        use_container_width=True
    )

if analyze_clicked:
    analyze_code(
        st.session_state.source_code,
        st.session_state.filename
    )


# ==========================================================
# REVIEW RESULTS
# ==========================================================

result = st.session_state.review_result

if result:
    st.markdown("---")

    st.markdown(
        '<div class="page-title">Review Results</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-description">'
        f'{html.escape(str(result.get("filename", "main.py")))}'
        f' &nbsp; · &nbsp; '
        f'{html.escape(str(st.session_state.review_time))}'
        f'</div>',
        unsafe_allow_html=True
    )

    syntax = result.get("syntax_validation", {})
    review = result.get("code_review", {})

    if not syntax.get("valid", False):
        st.error("Unable to analyze this source because it contains a syntax error.")
        st.write(
            syntax.get(
                "message",
                "Please correct the syntax and try again."
            )
        )

    elif review.get("status") == "skipped":
        st.warning(review.get("message", "Review was skipped."))

    elif review.get("status") == "not_implemented":
        st.warning(review.get("message", "Review is not implemented."))

    else:
        code_findings = review.get(
            "code_analysis_findings",
            []
        )

        security_findings = review.get(
            "security_findings",
            []
        )

        all_findings = review.get(
            "all_findings",
            []
        )

        if not isinstance(code_findings, list):
            code_findings = []

        if not isinstance(security_findings, list):
            security_findings = []

        if not isinstance(all_findings, list):
            all_findings = []

        if not all_findings:
            all_findings = code_findings + security_findings

        counts = calculate_severity(all_findings)

        # Project-defined code health indicator (0-100).
        # This is a prioritization aid, not a standardized security score.
        health_score = max(
            0,
            100
            - (counts["High"] * 15)
            - (counts["Medium"] * 7)
            - (counts["Low"] * 3)
        )

        # Calculate category totals from the separate backend result lists.
        security_count = len(security_findings)
        quality_count = len(code_findings)
        total_count = len(all_findings)

        st.success("Review completed successfully.")

        # ----------------------------------------------
        # CODE HEALTH SCORE
        # ----------------------------------------------

        st.markdown("### Overall Code Health")

        health_col1, health_col2 = st.columns([1, 3])

        with health_col1:
            metric_card(
                "CODE HEALTH SCORE",
                f"{health_score}/100",
                "Project-defined severity-weighted indicator",
                "#52d6a0" if health_score >= 85
                else "#f2bd5b" if health_score >= 60
                else "#ff6878"
            )

        with health_col2:
            st.progress(health_score / 100)

            if health_score >= 85:
                st.success("Good code health")
            elif health_score >= 60:
                st.warning("Code needs improvement")
            else:
                st.error("Critical improvements required")

        # ----------------------------------------------
        # CATEGORY METRICS
        # ----------------------------------------------

        st.markdown("### Issue Overview")

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card(
                "TOTAL ISSUES",
                total_count,
                "All reported findings"
            )

        with c2:
            metric_card(
                "SECURITY ISSUES",
                security_count,
                "Potential security vulnerabilities",
                "#ff6878"
            )

        with c3:
            metric_card(
                "CODE QUALITY",
                quality_count,
                "Code quality and maintainability",
                "#5797ff"
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # ----------------------------------------------
        # SEVERITY METRICS
        # ----------------------------------------------

        st.markdown("### Severity Breakdown")

        c4, c5, c6 = st.columns(3)

        with c4:
            metric_card(
                "HIGH",
                counts["High"],
                "High priority",
                "#ff6878"
            )

        with c5:
            metric_card(
                "MEDIUM",
                counts["Medium"],
                "Needs attention",
                "#f2bd5b"
            )

        with c6:
            metric_card(
                "LOW",
                counts["Low"],
                "Improvements",
                "#52d6a0"
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # ----------------------------------------------
        # FINDING CATEGORIES
        # ----------------------------------------------

        tab_all, tab_security, tab_quality, tab_summary = st.tabs([
            "All Findings",
            "Security",
            "Code Quality",
            "Review Summary"
        ])

        with tab_all:
            st.markdown("### All detected issues")

            if all_findings:
                severity_filter = st.selectbox(
                    "Severity",
                    ["All", "High", "Medium", "Low"],
                    key="all_severity_filter"
                )

                filtered = [
                    item for item in all_findings
                    if severity_filter == "All"
                    or severity_of(item) == severity_filter
                ]

                st.caption(
                    f"Showing {len(filtered)} of {len(all_findings)} findings."
                )

                render_findings(filtered)
            else:
                st.success("No issues were reported.")

        with tab_security:
            st.markdown("### Security findings")
            st.caption(
                "Potential vulnerabilities identified in the submitted source."
            )
            render_findings(security_findings)

        with tab_quality:
            st.markdown("### Code quality findings")
            st.caption(
                "Code quality and maintainability issues identified in the source."
            )
            render_findings(code_findings)

        with tab_summary:
            st.markdown("### Review summary")

            pr_summary = review.get("pr_summary", {})

            if isinstance(pr_summary, dict):
                st.markdown("**Review decision**")

                st.write(
                    pr_summary.get(
                        "overall_status",
                        review.get("status", "completed")
                    )
                )

                st.markdown("**Summary**")

                st.write(
                    pr_summary.get(
                        "summary",
                        "Review completed. Please inspect the findings."
                    )
                )

                if pr_summary.get("severity_summary"):
                    st.markdown("**Severity summary**")
                    st.json(pr_summary["severity_summary"])

                # Prioritized PR fix list from PRSummaryAgent
                st.markdown("---")
                st.markdown("### Prioritized fix list")

                prioritized_fixes = pr_summary.get(
                    "prioritized_fix_list",
                    []
                )

                if prioritized_fixes:
                    for fix in prioritized_fixes:
                        if not isinstance(fix, dict):
                            continue

                        priority = fix.get("priority", "-")
                        severity = str(
                            fix.get("severity", "Low")
                        ).upper()
                        issue_type = fix.get("type", "Finding")
                        line = fix.get("line", "Not specified")
                        action = fix.get(
                            "action",
                            "Review this finding and apply an appropriate fix."
                        )

                        with st.expander(
                            f"#{priority} · {severity} · {issue_type}"
                        ):
                            st.caption(f"Line: {line}")
                            st.write(action)

                            if fix.get("message"):
                                st.markdown("**Finding details**")
                                st.write(fix["message"])
                else:
                    st.info(
                        "No prioritized fix list is available. "
                        "Ensure the backend PR Summary Agent returns "
                        "'prioritized_fix_list'."
                    )

            st.markdown("---")

            st.markdown("### Remediation recommendations")

            remediation = review.get(
                "remediation_results",
                []
            )

            if remediation:
                for index, item in enumerate(remediation, start=1):
                    if not isinstance(item, dict):
                        continue

                    finding_name = (
                        item.get("vulnerability")
                        or item.get("type")
                        or item.get("finding_type")
                        or "Finding"
                    )

                    with st.expander(f"{index}. {finding_name}"):
                        st.markdown("**Recommendation**")
                        st.write(
                            item.get(
                                "recommendation",
                                "No recommendation available."
                            )
                        )

                        if item.get("explanation"):
                            st.markdown("**Why this matters**")
                            st.write(item["explanation"])

                        if item.get("fix_status"):
                            st.caption(
                                f"Remediation status: {item['fix_status']}"
                            )

                        if item.get("corrected_code"):
                            st.markdown("**Suggested code**")
                            st.code(
                                item["corrected_code"],
                                language="python"
                            )
            else:
                st.info("No remediation recommendations were returned.")

            st.markdown("---")

            st.markdown("### Export report")

            # Create a separate report for downloading.
            export_result = result.copy()

            # Include the dashboard health score.
            export_result["code_health_score"] = health_score

            export_result["health_score_description"] = (
                "Project-defined severity-weighted indicator, "
                "not a standardized security score."
            )

            report = json.dumps(
                export_result,
                indent=4,
                ensure_ascii=False
            )

            st.download_button(
                "⬇ Download review report",
                data=report,
                file_name="securecode_review_report.json",
                mime="application/json",
                use_container_width=True
            )

            with st.expander("View submitted source"):
                st.code(
                    st.session_state.source_code,
                    language="python"
                )

# ==========================================================
# CONVERSATIONAL CODE ASSISTANT - MILESTONE 3
# ==========================================================

if "assistant_messages" not in st.session_state:
    st.session_state.assistant_messages = []

st.markdown("---")

st.markdown(
    '<div class="page-title">Conversational Code Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    "Ask questions about vulnerabilities, secure coding practices, "
    "and remediation. Answers are generated using the security knowledge base."
)

# Clear chat control
clear_col, info_col = st.columns([1, 4])

with clear_col:
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.assistant_messages = []
        st.rerun()

with info_col:
    st.caption("Powered by RAG · ChromaDB · Sentence Transformers · Groq")

# Display previous conversation
for message in st.session_state.assistant_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Suggested questions
with st.expander("Try these security questions"):
    st.markdown("""
    - How can I prevent SQL injection?
    - Why is using eval() dangerous?
    - How can I securely store passwords?
    - What is command injection?
    - Explain secure file handling in Python.
    """)

# Chat input
user_question = st.chat_input(
    "Ask your secure coding question..."
)

if user_question:

    # Display and store user message
    st.session_state.assistant_messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    # Call existing FastAPI RAG endpoint
    with st.chat_message("assistant"):

        with st.spinner("Searching security knowledge base..."):

            try:
                response = requests.post(
                    f"{API_URL}/api/assistant/ask",
                    json={"question": user_question},
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                if result.get("status") == "success":

                    answer = result.get(
                        "answer",
                        "The assistant returned an empty response."
                    )

                else:
                    answer = (
                        "Unable to generate an answer: "
                        + str(result.get("message", "Unknown error"))
                    )

            except requests.Timeout:
                answer = (
                    "The request timed out. Please try again."
                )

            except requests.ConnectionError:
                answer = (
                    "Cannot connect to the backend. "
                    "Please ensure FastAPI is running."
                )

            except requests.RequestException as error:
                answer = f"Request failed: {error}"

            except ValueError:
                answer = (
                    "The backend returned an invalid response."
                )

        st.markdown(answer)

    # Store assistant response
    st.session_state.assistant_messages.append({
        "role": "assistant",
        "content": answer
    })



# ==========================================================
# FOOTER
# ==========================================================

st.markdown("""
<div class="footer">
    SECURECODE AI · CODE REVIEW & SECURITY ANALYSIS
    <br>
    Static analysis results should be reviewed and tested before deployment.
</div>
""", unsafe_allow_html=True)