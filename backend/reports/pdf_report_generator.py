
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)


# ============================================================
# PDF REPORT GENERATOR
# ============================================================

class PDFReportGenerator:

    def __init__(self):

        self.styles = getSampleStyleSheet()

        self.styles.add(
            ParagraphStyle(
                name="ReportTitle",
                parent=self.styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=22,
                leading=28,
                textColor=colors.HexColor("#17365D"),
                alignment=TA_CENTER,
                spaceAfter=8,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="Subtitle",
                parent=self.styles["Normal"],
                fontSize=9,
                leading=13,
                textColor=colors.HexColor("#64748B"),
                alignment=TA_CENTER,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="SectionHeading",
                parent=self.styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                leading=17,
                textColor=colors.HexColor("#17365D"),
                spaceBefore=12,
                spaceAfter=7,
                keepWithNext=1,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="BodySmall",
                parent=self.styles["BodyText"],
                fontSize=8.5,
                leading=12,
                spaceAfter=4,
                wordWrap="CJK",
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="FindingTitle",
                parent=self.styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#1E293B"),
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="TableHeader",
                parent=self.styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=8,
                leading=10,
                textColor=colors.white,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="CodeBlock",
                parent=self.styles["BodyText"],
                fontName="Courier",
                fontSize=7,
                leading=9,
                textColor=colors.HexColor("#1E293B"),
                backColor=colors.HexColor("#F1F5F9"),
                borderColor=colors.HexColor("#CBD5E1"),
                borderWidth=0.5,
                borderPadding=7,
                spaceBefore=5,
                spaceAfter=9,
                wordWrap="CJK",
            )
        )

    # --------------------------------------------------------
    # DATA HELPERS
    # --------------------------------------------------------

    @staticmethod
    def safe_text(value, default="Not provided"):

        if value is None or value == "":
            return default

        if isinstance(value, (dict, list)):
            return str(value)

        return str(value)

    @staticmethod
    def get_review_data(data):

        if not isinstance(data, dict):
            return {}

        review = data.get("code_review")

        if isinstance(review, dict):
            return review

        return data

    @staticmethod
    def get_list(data, *keys):

        if not isinstance(data, dict):
            return []

        for key in keys:

            value = data.get(key)

            if isinstance(value, list):
                return value

        return []

    @staticmethod
    def get_severity(finding):

        severity = str(
            finding.get("severity", "LOW")
        ).strip().upper()

        aliases = {
            "CRITICAL": "HIGH",
            "SEVERE": "HIGH",
            "WARNING": "MEDIUM",
            "INFO": "LOW",
            "INFORMATIONAL": "LOW",
        }

        return aliases.get(severity, severity)

    @staticmethod
    def get_title(finding):

        return str(
            finding.get("type")
            or finding.get("title")
            or finding.get("vulnerability")
            or "Code issue"
        )

    @staticmethod
    def get_message(finding):

        return str(
            finding.get("message")
            or finding.get("description")
            or finding.get("details")
            or "No additional details provided."
        )

    @staticmethod
    def get_recommendation(finding):

        return str(
            finding.get("recommendation")
            or finding.get("suggestion")
            or finding.get("fix")
            or "Review this issue and apply a suitable fix."
        )

    @staticmethod
    def paragraph_text(value):

        return escape(str(value)).replace("\n", "<br/>")

    def paragraph(self, value, style="BodySmall"):

        return Paragraph(
            self.paragraph_text(value),
            self.styles[style],
        )

    def code_paragraph(self, code):

        safe_code = escape(str(code))

        safe_code = safe_code.replace(
            "\t",
            "    ",
        )

        safe_code = safe_code.replace(
            "\n",
            "<br/>",
        )

        return Paragraph(
            safe_code,
            self.styles["CodeBlock"],
        )

    # --------------------------------------------------------
    # FINDINGS
    # --------------------------------------------------------

    def collect_findings(self, review):

        all_findings = self.get_list(
            review,
            "all_findings",
        )

        security = self.get_list(
            review,
            "security_findings",
            "security_vulnerabilities",
        )

        quality = self.get_list(
            review,
            "code_analysis_findings",
            "code_quality_findings",
            "quality_findings",
        )

        # Use all_findings as the primary source when populated.
        # Otherwise, combine the separate category lists.

        if all_findings:

            findings = [
                item for item in all_findings
                if isinstance(item, dict)
            ]

        else:

            findings = []

            for item in security + quality:

                if isinstance(item, dict) and item not in findings:
                    findings.append(item)

        # Rebuild category lists using the actual combined findings.

        actual_security = []
        actual_quality = []

        for finding in findings:

            agent = str(
                finding.get("agent", "")
            ).lower()

            if "security" in agent:

                actual_security.append(finding)

            elif (
                "code analysis" in agent
                or "quality" in agent
            ):

                actual_quality.append(finding)

        # If agent names are not available, match the original
        # category lists against the combined findings.

        if not actual_security:

            actual_security = [
                item for item in security
                if isinstance(item, dict)
                and item in findings
            ]

        if not actual_quality:

            actual_quality = [
                item for item in quality
                if isinstance(item, dict)
                and item in findings
            ]

        return findings, actual_security, actual_quality

    def severity_counts(self, findings):

        counts = {
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
        }

        for finding in findings:

            severity = self.get_severity(finding)

            if severity in counts:
                counts[severity] += 1

        return counts

    # --------------------------------------------------------
    # REVIEW DECISION
    # --------------------------------------------------------

    @staticmethod
    def get_review_decision(counts, total_findings):

        if counts["HIGH"] > 0:
            return "CHANGES REQUIRED"

        if total_findings > 0:
            return "REVIEW REQUIRED"

        return "APPROVED"

    @staticmethod
    def calculate_health_score(counts):

        score = (
            100
            - counts["HIGH"] * 15
            - counts["MEDIUM"] * 7
            - counts["LOW"] * 3
        )

        return max(0, min(100, score))

    @staticmethod
    def generate_executive_summary(counts, total_findings):

        if total_findings == 0:

            return (
                "The analysis completed without detecting any "
                "security vulnerabilities or code quality findings. "
                "No remediation is currently required based on the "
                "findings returned by the analysis pipeline."
            )

        summary = (
            f"The analysis detected {total_findings} {'finding' if total_findings == 1 else 'findings'}: "
            f"{counts['HIGH']} High, "
            f"{counts['MEDIUM']} Medium, and "
            f"{counts['LOW']} Low severity. "
        )

        if counts["HIGH"] > 0:

            summary += (
                "High-severity findings require correction "
                "before the code should be approved."
            )

        else:

            summary += (
                "Review the reported findings and apply "
                "appropriate improvements."
            )

        return summary

    # --------------------------------------------------------
    # PAGE HEADER AND FOOTER
    # --------------------------------------------------------

    @staticmethod
    def add_page_number(canvas, document):

        canvas.saveState()

        page_width, _ = A4

        canvas.setStrokeColor(
            colors.HexColor("#CBD5E1")
        )

        canvas.line(
            18 * mm,
            15 * mm,
            page_width - 18 * mm,
            15 * mm,
        )

        canvas.setFont(
            "Helvetica",
            8,
        )

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            18 * mm,
            10 * mm,
            "SecureCode AI - Code Review Report",
        )

        canvas.drawRightString(
            page_width - 18 * mm,
            10 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    # --------------------------------------------------------
    # TABLE HELPERS
    # --------------------------------------------------------

    def make_table(self, rows, widths=None):

        table = Table(
            rows,
            colWidths=widths,
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#17365D"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#CBD5E1"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F1F5F9"),
                    ],
                ),
            ])
        )

        return table

    # --------------------------------------------------------
    # REMEDIATION REPORT HELPER
    # --------------------------------------------------------

    def add_remediation_results(self, story, review):

        remediation_items = self.get_list(
            review,
            "remediation_results",
            "remediations",
        )

        if not remediation_items:

            story.append(
                self.paragraph(
                    "No separate remediation results were returned."
                )
            )

            return

        valid_items = [
            item for item in remediation_items
            if isinstance(item, dict)
        ]

        if not valid_items:

            story.append(
                self.paragraph(
                    "No valid remediation results were returned."
                )
            )

            return

        for index, item in enumerate(
            valid_items,
            start=1,
        ):

            title = (
                item.get("type")
                or item.get("vulnerability")
                or item.get("title")
                or f"Remediation {index}"
            )

            status = item.get(
                "fix_status",
                "Not specified",
            )

            recommendation = (
                item.get("recommendation")
                or item.get("action")
                or item.get("explanation")
                or "Review the finding and apply the recommended fix."
            )

            explanation = item.get("explanation")
            corrected_code = item.get("corrected_code")

            basic_block = [
                self.paragraph(
                    f"{index}. {title}",
                    "FindingTitle",
                ),
                self.paragraph(
                    f"Status: {status}"
                ),
                self.paragraph(
                    f"Recommendation: {recommendation}"
                ),
            ]

            if explanation:

                basic_block.append(
                    self.paragraph(
                        f"Explanation: {explanation}"
                    )
                )

            story.append(
                KeepTogether(basic_block)
            )

            if corrected_code:

                story.append(
                    self.paragraph(
                        "Suggested corrected code:",
                        "FindingTitle",
                    )
                )

                story.append(
                    self.code_paragraph(corrected_code)
                )

            else:

                story.append(
                    self.paragraph(
                        "No automatic code template is available. "
                        "Manual review is required."
                    )
                )

            story.append(
                Spacer(1, 7)
            )

    # --------------------------------------------------------
    # ROADMAP HELPER
    # --------------------------------------------------------

    def add_remediation_roadmap(self, story, pr_summary):

        if not isinstance(pr_summary, dict):

            story.append(
                self.paragraph(
                    "No remediation roadmap was provided."
                )
            )

            return

        roadmap = pr_summary.get(
            "remediation_roadmap",
            {},
        )

        if not isinstance(roadmap, dict) or not roadmap:

            story.append(
                self.paragraph(
                    "No remediation roadmap was provided."
                )
            )

            return

        for phase_key in (
            "phase_1",
            "phase_2",
            "phase_3",
        ):

            phase = roadmap.get(phase_key)

            if not isinstance(phase, dict):
                continue

            title = phase.get(
                "title",
                phase_key.replace("_", " ").title(),
            )

            description = phase.get(
                "description",
                "",
            )

            count = phase.get(
                "finding_count",
                "Not specified",
            )

            story.append(
                self.paragraph(
                    f"{title} - {count} {'finding' if count == 1 else 'findings' if isinstance(count, int) else 'findings' if str(count).isdigit() and int(count) != 1 else 'finding' if str(count).isdigit() else 'findings'}",
                    "FindingTitle",
                )
            )

            if description:
                story.append(
                    self.paragraph(description)
                )

            story.append(
                Spacer(1, 5)
            )

    # --------------------------------------------------------
    # FINDING DISPLAY HELPER
    # --------------------------------------------------------

    def add_findings_section(self, story, title, findings):

        story.append(
            Paragraph(
                title,
                self.styles["SectionHeading"],
            )
        )

        if not findings:

            story.append(
                self.paragraph(
                    "No findings were returned in this category."
                )
            )

            return

        for index, finding in enumerate(
            findings,
            start=1,
        ):

            block = [
                self.paragraph(
                    f"{index}. {self.get_title(finding)}",
                    "FindingTitle",
                ),
                self.paragraph(
                    f"Severity: {self.get_severity(finding)} "
                    f"| Line: {finding.get('line', '?')}"
                ),
                self.paragraph(
                    self.get_message(finding)
                ),
                self.paragraph(
                    "Recommendation: "
                    + self.get_recommendation(finding)
                ),
                Spacer(1, 7),
            ]

            story.append(
                KeepTogether(block)
            )

    # --------------------------------------------------------
    # REPORT GENERATION
    # --------------------------------------------------------

    def generate(self, report_data):

        if not isinstance(report_data, dict):

            raise ValueError(
                "Report data must be a dictionary."
            )

        review = self.get_review_data(report_data)

        findings, security, quality = self.collect_findings(
            review
        )

        # All report metrics come from the same findings.
        counts = self.severity_counts(findings)

        total_findings = len(findings)

        decision = self.get_review_decision(
            counts,
            total_findings,
        )

        score = self.calculate_health_score(counts)

        score_note = (
            "Calculated from detected findings: "
            "High -15, Medium -7, Low -3."
        )

        executive_summary = self.generate_executive_summary(
            counts,
            total_findings,
        )

        filename = self.safe_text(
            report_data.get("filename")
            or review.get("filename"),
            "Unknown file",
        )

        language = self.safe_text(
            report_data.get("language")
            or review.get("language"),
            "Unknown",
        ).upper()

        review_time = self.safe_text(
            report_data.get("review_time"),
            datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
        )

        pr_summary = (
            review.get("pr_summary")
            or review.get("pull_request_summary")
            or {}
        )

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=22 * mm,
            title="SecureCode AI Code Review Report",
            author="SecureCode AI",
        )

        story = []

        # ----------------------------------------------------
        # TITLE
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "SECURECODE AI",
                self.styles["ReportTitle"],
            )
        )

        story.append(
            Paragraph(
                "INTELLIGENT CODE REVIEW AND SECURITY ANALYSIS REPORT",
                self.styles["Subtitle"],
            )
        )

        story.append(
            Spacer(1, 12)
        )

        # ----------------------------------------------------
        # 1. PROJECT INFORMATION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "1. Project Information",
                self.styles["SectionHeading"],
            )
        )

        info_rows = [
            [
                self.paragraph("Property", "TableHeader"),
                self.paragraph("Details", "TableHeader"),
            ],
            [
                self.paragraph("Project"),
                self.paragraph("SecureCode AI"),
            ],
            [
                self.paragraph("Source filename"),
                self.paragraph(filename),
            ],
            [
                self.paragraph("Programming language"),
                self.paragraph(language),
            ],
            [
                self.paragraph("Review date"),
                self.paragraph(review_time),
            ],
            [
                self.paragraph("Review decision"),
                self.paragraph(decision),
            ],
        ]

        story.append(
            self.make_table(
                info_rows,
                [55 * mm, 117 * mm],
            )
        )

        story.append(
            Spacer(1, 12)
        )

        # ----------------------------------------------------
        # 2. REVIEW OVERVIEW
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "2. Review Overview",
                self.styles["SectionHeading"],
            )
        )

        overview_rows = [
            [
                self.paragraph("Metric", "TableHeader"),
                self.paragraph("Result", "TableHeader"),
            ],
            [
                self.paragraph("Total findings"),
                self.paragraph(total_findings),
            ],
            [
                self.paragraph("Security findings"),
                self.paragraph(len(security)),
            ],
            [
                self.paragraph("Code quality findings"),
                self.paragraph(len(quality)),
            ],
            [
                self.paragraph("Code health score"),
                self.paragraph(f"{score}/100"),
            ],
        ]

        story.append(
            self.make_table(
                overview_rows,
                [85 * mm, 87 * mm],
            )
        )

        story.append(
            self.paragraph(score_note)
        )

        story.append(
            Spacer(1, 10)
        )

        # ----------------------------------------------------
        # 3. SEVERITY BREAKDOWN
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "3. Severity Breakdown",
                self.styles["SectionHeading"],
            )
        )

        severity_rows = [
            [
                self.paragraph("Severity", "TableHeader"),
                self.paragraph(
                    "Number of findings",
                    "TableHeader",
                ),
            ],
            [
                self.paragraph("High"),
                self.paragraph(counts["HIGH"]),
            ],
            [
                self.paragraph("Medium"),
                self.paragraph(counts["MEDIUM"]),
            ],
            [
                self.paragraph("Low"),
                self.paragraph(counts["LOW"]),
            ],
        ]

        story.append(
            self.make_table(
                severity_rows,
                [85 * mm, 87 * mm],
            )
        )

        story.append(
            Spacer(1, 10)
        )

        # ----------------------------------------------------
        # 4. EXECUTIVE SUMMARY
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "4. Executive Summary",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(executive_summary)
        )

        # ----------------------------------------------------
        # FINDINGS AND REMEDIATION
        # ----------------------------------------------------

        story.append(
            PageBreak()
        )

        # ----------------------------------------------------
        # 5. SECURITY FINDINGS
        # ----------------------------------------------------

        self.add_findings_section(
            story,
            "5. Security Vulnerability Findings",
            security,
        )

        # ----------------------------------------------------
        # 6. CODE QUALITY FINDINGS
        # ----------------------------------------------------

        self.add_findings_section(
            story,
            "6. Code Quality Findings",
            quality,
        )

        # ----------------------------------------------------
        # 7. REMEDIATION RESULTS
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "7. Remediation Results",
                self.styles["SectionHeading"],
            )
        )

        self.add_remediation_results(
            story,
            review,
        )

        # ----------------------------------------------------
        # 8. REMEDIATION ROADMAP
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "8. Remediation Roadmap",
                self.styles["SectionHeading"],
            )
        )

        self.add_remediation_roadmap(
            story,
            pr_summary,
        )

        # ----------------------------------------------------
        # 9. REPORT NOTES
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "9. Report Notes",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(
                "This report reflects the findings returned by the "
                "SecureCode AI analysis pipeline. Static and heuristic "
                "checks may produce false positives or miss issues. "
                "Suggested remediation must be reviewed and tested "
                "before applying it. Code examples are illustrative "
                "templates and may require adaptation to the submitted "
                "source code. Remediation suggestions are displayed "
                "separately and do not independently count as detected "
                "vulnerabilities. This report does not certify that "
                "the submitted source code is completely secure."
            )
        )

        # ----------------------------------------------------
        # BUILD PDF
        # ----------------------------------------------------

        document.build(
            story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number,
        )

        buffer.seek(0)

        return buffer.getvalue()


# ============================================================
# PUBLIC FUNCTION
# ============================================================

def generate_pdf_report(report_data):

    generator = PDFReportGenerator()

    return generator.generate(report_data)
