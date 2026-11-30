
class PRSummaryAgent:

    def generate_summary(self, filename, findings):

        total = len(findings)

        severity_counts = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        for finding in findings:
            severity = finding.get("severity", "Low")

            if severity in severity_counts:
                severity_counts[severity] += 1

        if total == 0:
            overall_status = "APPROVED"
            summary = "No code quality or security issues were detected."

        elif severity_counts["High"] > 0:
            overall_status = "CHANGES REQUIRED"
            summary = (
                "High-severity issues were detected. "
                "Fix these issues before merging the code."
            )

        else:
            overall_status = "REVIEW REQUIRED"
            summary = (
                "Some code quality or security issues were detected. "
                "Review the recommendations before merging."
            )

        issue_details = []

        for finding in findings:
            issue_details.append({
                "type": finding.get("type"),
                "severity": finding.get("severity"),
                "line": finding.get("line"),
                "message": finding.get("message"),
                "recommendation": finding.get("recommendation")
            })

        return {
            "filename": filename,
            "overall_status": overall_status,
            "summary": summary,
            "total_findings": total,
            "severity_summary": severity_counts,
            "issues": issue_details
        }
