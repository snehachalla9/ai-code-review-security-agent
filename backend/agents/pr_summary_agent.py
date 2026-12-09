
class PRSummaryAgent:

    def generate_summary(self, filename, findings):

        total = len(findings)

        severity_counts = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        severity_priority = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        for finding in findings:
            severity = finding.get("severity", "Low")

            if severity in severity_counts:
                severity_counts[severity] += 1

        # Determine overall PR review status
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

        # Prepare detailed issue information
        issue_details = []

        for finding in findings:
            issue_details.append({
                "type": finding.get("type"),
                "severity": finding.get("severity", "Low"),
                "line": finding.get("line"),
                "message": finding.get("message"),
                "recommendation": finding.get("recommendation")
            })

        # Prioritize fixes: High -> Medium -> Low
        prioritized_findings = sorted(
            findings,
            key=lambda finding: severity_priority.get(
                finding.get("severity", "Low"), 4
            )
        )

        prioritized_fix_list = []

        for index, finding in enumerate(prioritized_findings, start=1):
            prioritized_fix_list.append({
                "priority": index,
                "severity": finding.get("severity", "Low"),
                "type": finding.get("type"),
                "line": finding.get("line"),
                "action": finding.get("recommendation"),
                "message": finding.get("message")
            })

        # Executive overview
        executive_overview = {
            "filename": filename,
            "total_findings": total,
            "high_severity": severity_counts["High"],
            "medium_severity": severity_counts["Medium"],
            "low_severity": severity_counts["Low"],
            "overall_status": overall_status
        }

        return {
            "filename": filename,
            "overall_status": overall_status,
            "summary": summary,
            "executive_overview": executive_overview,
            "total_findings": total,
            "severity_summary": severity_counts,
            "issues": issue_details,
            "prioritized_fix_list": prioritized_fix_list
        }
