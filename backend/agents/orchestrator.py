
from concurrent.futures import ThreadPoolExecutor

from backend.agents.code_analysis_agent import CodeAnalysisAgent
from backend.agents.security_vulnerability_agent import (
    SecurityVulnerabilityAgent
)
from backend.agents.remediation_agent import RemediationAgent
from backend.agents.pr_summary_agent import PRSummaryAgent


class CodeReviewOrchestrator:

    def __init__(self):
        self.code_agent = CodeAnalysisAgent()
        self.security_agent = SecurityVulnerabilityAgent()
        self.remediation_agent = RemediationAgent()
        self.pr_summary_agent = PRSummaryAgent()

    def review_code(self, code: str, filename: str = "submitted.py"):

        # Step 1: Run Code Analysis and Security Agents in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:

            code_future = executor.submit(
                self.code_agent.analyze,
                code,
                filename
            )

            security_future = executor.submit(
                self.security_agent.analyze,
                code,
                filename
            )

            code_findings = code_future.result()
            security_findings = security_future.result()

        # Step 2: Combine findings from both agents
        all_findings = code_findings + security_findings

        # Step 3: Generate remediation recommendations
        remediation_results = self.remediation_agent.generate_remediation(
            all_findings
        )

        # Step 4: Generate PR summary
        pr_summary = self.pr_summary_agent.generate_summary(
            filename,
            all_findings
        )

        # Step 5: Calculate severity counts
        severity_counts = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        for finding in all_findings:
            severity = finding.get("severity", "Low")

            if severity in severity_counts:
                severity_counts[severity] += 1

        # Step 6: Return complete code review report
        return {
            "filename": filename,
            "status": "completed",
            "total_findings": len(all_findings),
            "severity_summary": severity_counts,
            "code_analysis_findings": code_findings,
            "security_findings": security_findings,
            "all_findings": all_findings,
            "remediation_results": remediation_results,
            "pr_summary": pr_summary
        }


if __name__ == "__main__":

    sample_code = '''
import sqlite3

password = "admin123"

def get_user(user_input):
    query = f"SELECT * FROM users WHERE name = '{user_input}'"
    connection = sqlite3.connect("users.db")
    connection.execute(query)
    eval(user_input)
'''

    orchestrator = CodeReviewOrchestrator()

    result = orchestrator.review_code(
        sample_code,
        "sample.py"
    )

    print("\n========== CODE REVIEW REPORT ==========")
    print("Filename:", result["filename"])
    print("Status:", result["status"])
    print("Total Findings:", result["total_findings"])

    print("\n========== SEVERITY SUMMARY ==========")
    print(result["severity_summary"])

    print("\n========== ALL FINDINGS ==========")

    for finding in result["all_findings"]:
        print("\n-----------------------------")
        print("Agent:", finding.get("agent", "Not specified"))
        print("Type:", finding.get("type", "Unknown"))
        print("Severity:", finding.get("severity", "Unknown"))
        print("Line:", finding.get("line", "Unknown"))
        print("Message:", finding.get("message", ""))
        print("Recommendation:", finding.get("recommendation", ""))

    print("\n========== REMEDIATION RESULTS ==========")

    for item in result["remediation_results"]:
        print("\nIssue:", item.get("vulnerability", "Unknown"))
        print("Fix:", item.get("recommendation", ""))

    print("\n========== PR SUMMARY ==========")
    print("Status:", result["pr_summary"]["overall_status"])
    print("Summary:", result["pr_summary"]["summary"])
    print("Severity:", result["pr_summary"]["severity_summary"])
