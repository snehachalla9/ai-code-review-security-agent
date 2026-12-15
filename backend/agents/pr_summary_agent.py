
class PRSummaryAgent:
    """
    PR Summary Agent for SecureCode AI.

    Generates language-aware review summaries, severity breakdowns,
    prioritized remediation roadmaps, and executive assessments.

    Supports Python and Java.
    """

    SEVERITY_PRIORITY = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    def generate_summary(self, filename, findings, language="python"):

        if not isinstance(findings, list):
            findings = []

        language = str(language).strip().lower()

        if language == "py":
            language = "python"

        if language not in ("python", "java"):
            language = "unknown"

        total = len(findings)

        severity_counts = {
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        # Normalize severity and count findings.
        for finding in findings:

            if not isinstance(finding, dict):
                continue

            severity = str(
                finding.get("severity", "Low")
            ).capitalize()

            if severity in severity_counts:
                severity_counts[severity] += 1

        # Determine overall PR review status.
        if total == 0:

            overall_status = "APPROVED"

            summary = (
                "No code quality or security issues were detected "
                "by the configured analysis checks."
            )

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

        # Prepare detailed issue information.
        issue_details = []

        for finding in findings:

            if not isinstance(finding, dict):
                continue

            issue_details.append({
                "type": finding.get("type"),
                "severity": finding.get("severity", "Low"),
                "line": finding.get("line"),
                "message": finding.get("message"),
                "recommendation": finding.get("recommendation"),
                "agent": finding.get("agent", "Unknown")
            })

        # Sort findings: High -> Medium -> Low.
        prioritized_findings = sorted(
            [
                finding
                for finding in findings
                if isinstance(finding, dict)
            ],
            key=lambda finding: self.SEVERITY_PRIORITY.get(
                str(finding.get("severity", "Low")).capitalize(),
                4
            )
        )

        prioritized_fix_list = []

        for index, finding in enumerate(
            prioritized_findings,
            start=1
        ):

            severity = str(
                finding.get("severity", "Low")
            ).capitalize()

            if severity == "High":
                action_priority = "Fix immediately"

            elif severity == "Medium":
                action_priority = "Fix before merging"

            else:
                action_priority = "Address during code cleanup"

            prioritized_fix_list.append({
                "priority": index,
                "severity": finding.get("severity", "Low"),
                "type": finding.get("type"),
                "line": finding.get("line"),
                "action": finding.get("recommendation"),
                "message": finding.get("message"),
                "action_priority": action_priority
            })

        # Overall code quality assessment.
        if total == 0:

            quality_assessment = (
                "No issues were identified by the configured checks. "
                "This does not guarantee that the code is completely secure."
            )

        elif severity_counts["High"] > 0:

            quality_assessment = (
                "The code requires significant attention because "
                "high-severity security or quality findings were identified."
            )

        elif severity_counts["Medium"] > 0:

            quality_assessment = (
                "The code has issues that should be reviewed and "
                "addressed before production use."
            )

        else:

            quality_assessment = (
                "Only low-severity findings were identified. "
                "Address them to improve maintainability and code quality."
            )

        # Remediation roadmap.
        remediation_roadmap = {
            "phase_1": {
                "title": "Critical fixes",
                "description": (
                    "Resolve all high-severity security and code quality issues."
                ),
                "finding_count": severity_counts["High"]
            },
            "phase_2": {
                "title": "Important improvements",
                "description": (
                    "Resolve medium-severity issues and review their impact."
                ),
                "finding_count": severity_counts["Medium"]
            },
            "phase_3": {
                "title": "Code quality improvements",
                "description": (
                    "Address low-severity findings and improve maintainability."
                ),
                "finding_count": severity_counts["Low"]
            }
        }

        # Executive overview.
        executive_overview = {
            "filename": filename,
            "language": language,
            "total_findings": total,
            "high_severity": severity_counts["High"],
            "medium_severity": severity_counts["Medium"],
            "low_severity": severity_counts["Low"],
            "overall_status": overall_status,
            "quality_assessment": quality_assessment
        }

        return {
            # Existing fields retained for frontend compatibility.
            "filename": filename,
            "overall_status": overall_status,
            "summary": summary,
            "executive_overview": executive_overview,
            "total_findings": total,
            "severity_summary": severity_counts,
            "issues": issue_details,
            "prioritized_fix_list": prioritized_fix_list,

            # Additional fields for PDF reporting.
            "language": language,
            "quality_assessment": quality_assessment,
            "remediation_roadmap": remediation_roadmap
        }
