
from concurrent.futures import ThreadPoolExecutor

from backend.agents.code_analysis_agent import CodeAnalysisAgent
from backend.agents.security_vulnerability_agent import (
    SecurityVulnerabilityAgent
)
from backend.agents.remediation_agent import RemediationAgent
from backend.agents.pr_summary_agent import PRSummaryAgent


class CodeReviewOrchestrator:
    """
    Coordinates the complete code review workflow.

    Supports Python and Java through unified analysis agents.
    """

    def __init__(self):

        self.code_agent = CodeAnalysisAgent()
        self.security_agent = SecurityVulnerabilityAgent()
        self.remediation_agent = RemediationAgent()
        self.pr_summary_agent = PRSummaryAgent()

    # ==========================================================
    # MAIN CODE REVIEW WORKFLOW
    # ==========================================================

    def review_code(
        self,
        code: str,
        filename: str = "submitted.py",
        language: str = "python"
    ):

        language = language.lower().strip()

        if language == "py":
            language = "python"

        if language not in ("python", "java"):
            raise ValueError(
                f"Unsupported language: {language}. "
                "Supported languages: Python and Java."
            )

        # ------------------------------------------------------
        # STEP 1: RUN BOTH ANALYSIS AGENTS IN PARALLEL
        # ------------------------------------------------------

        with ThreadPoolExecutor(max_workers=2) as executor:

            code_future = executor.submit(
                self.code_agent.analyze,
                code,
                filename,
                language
            )

            security_future = executor.submit(
                self.security_agent.analyze,
                code,
                filename,
                language
            )

            code_findings = code_future.result()
            security_findings = security_future.result()

        # ------------------------------------------------------
        # STEP 2: COMBINE ALL FINDINGS
        # ------------------------------------------------------

        all_findings = code_findings + security_findings

        # ------------------------------------------------------
        # STEP 3: GENERATE REMEDIATION RECOMMENDATIONS
        # ------------------------------------------------------

        remediation_results = (
            self.remediation_agent.generate_remediation(
                all_findings,
                language=language
            )
        )

        # ------------------------------------------------------
        # STEP 4: GENERATE PR SUMMARY
        # ------------------------------------------------------

        pr_summary = self.pr_summary_agent.generate_summary(
            filename,
            all_findings,
            language=language
        )

        # ------------------------------------------------------
        # STEP 5: CALCULATE SEVERITY COUNTS
        # ------------------------------------------------------

        severity_counts = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        for finding in all_findings:

            severity = finding.get("severity", "Low")

            if severity in severity_counts:
                severity_counts[severity] += 1

        # ------------------------------------------------------
        # STEP 6: RETURN COMPLETE REVIEW REPORT
        # ------------------------------------------------------

        return {
            "filename": filename,
            "language": language,
            "status": "completed",
            "total_findings": len(all_findings),
            "severity_summary": severity_counts,
            "code_analysis_findings": code_findings,
            "security_findings": security_findings,
            "all_findings": all_findings,
            "remediation_results": remediation_results,
            "pr_summary": pr_summary
        }


# ==============================================================
# BASIC TESTING
# ==============================================================

if __name__ == "__main__":

    orchestrator = CodeReviewOrchestrator()

    python_sample = """
import sqlite3

password = "admin123"

def get_user(user_input):
    query = f"SELECT * FROM users WHERE name = '{user_input}'"
    connection = sqlite3.connect("users.db")
    connection.execute(query)
    eval(user_input)
    return query
"""

    java_sample = """
import java.sql.*;
import java.security.MessageDigest;

public class Main {

    private String password = "admin123";

    public void getUser(String userInput) throws Exception {

        String query =
            "SELECT * FROM users WHERE name = '" + userInput + "'";

        Statement statement = connection.createStatement();
        statement.executeQuery(query);

        MessageDigest digest = MessageDigest.getInstance("MD5");
    }
}
"""

    # ----------------------------------------------------------
    # PYTHON REVIEW
    # ----------------------------------------------------------

    print("\n========== PYTHON CODE REVIEW ==========")

    python_result = orchestrator.review_code(
        python_sample,
        "sample.py",
        "python"
    )

    print("Language:", python_result["language"])
    print("Filename:", python_result["filename"])
    print("Total Findings:", python_result["total_findings"])
    print("Severity:", python_result["severity_summary"])

    print("\nPython Findings:")

    for finding in python_result["all_findings"]:
        print(
            finding["severity"],
            "|",
            finding["type"],
            "| Line:",
            finding["line"]
        )

    # ----------------------------------------------------------
    # JAVA REVIEW
    # ----------------------------------------------------------

    print("\n========== JAVA CODE REVIEW ==========")

    java_result = orchestrator.review_code(
        java_sample,
        "Main.java",
        "java"
    )

    print("Language:", java_result["language"])
    print("Filename:", java_result["filename"])
    print("Total Findings:", java_result["total_findings"])
    print("Severity:", java_result["severity_summary"])

    print("\nJava Findings:")

    for finding in java_result["all_findings"]:
        print(
            finding["severity"],
            "|",
            finding["type"],
            "| Line:",
            finding["line"]
        )

    # ----------------------------------------------------------
    # PR SUMMARY
    # ----------------------------------------------------------

    print("\n========== JAVA PR SUMMARY ==========")

    print(
        "Status:",
        java_result["pr_summary"]["overall_status"]
    )

    print(
        "Summary:",
        java_result["pr_summary"]["summary"]
    )
