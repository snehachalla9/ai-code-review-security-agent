
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, String, Rect
from reportlab.graphics.charts.piecharts import Pie
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)


class PDFReportGenerator:

    def __init__(self):

        self.styles = getSampleStyleSheet()

        self.styles.add(ParagraphStyle(
            name="ReportTitle",
            parent=self.styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=30,
            textColor=colors.HexColor("#17365D"),
            alignment=TA_CENTER,
            spaceAfter=10,
        ))

        self.styles.add(ParagraphStyle(
            name="Subtitle",
            parent=self.styles["Normal"],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER,
        ))

        self.styles.add(ParagraphStyle(
            name="SectionHeading",
            parent=self.styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=1,
        ))

        self.styles.add(ParagraphStyle(
            name="SubHeading",
            parent=self.styles["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#2563EB"),
            spaceBefore=7,
            spaceAfter=5,
            keepWithNext=1,
        ))

        self.styles.add(ParagraphStyle(
            name="BodySmall",
            parent=self.styles["BodyText"],
            fontSize=8.5,
            leading=12,
            spaceAfter=5,
            wordWrap="CJK",
        ))

        self.styles.add(ParagraphStyle(
            name="FindingTitle",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#1E293B"),
            spaceBefore=5,
        ))

        self.styles.add(ParagraphStyle(
            name="TableHeader",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.white,
        ))

        self.styles.add(ParagraphStyle(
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
        ))

    # ========================================================
    # DATA HELPERS
    # ========================================================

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

        severity = aliases.get(severity, severity)

        if severity not in ("HIGH", "MEDIUM", "LOW"):
            return "LOW"

        return severity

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
    def get_source_code(report_data, review):

        keys = (
            "source_code",
            "submitted_code",
            "code",
            "original_code",
        )

        for data in (report_data, review):

            if not isinstance(data, dict):
                continue

            for key in keys:

                value = data.get(key)

                if isinstance(value, str) and value.strip():
                    return value

        return None

    @staticmethod
    def get_severity_counts(findings):

        counts = {
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
        }

        for finding in findings:

            severity = PDFReportGenerator.get_severity(finding)
            counts[severity] += 1

        return counts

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
    def get_review_decision(counts, total):

        if counts["HIGH"] > 0:
            return "CHANGES REQUIRED"

        if total > 0:
            return "REVIEW REQUIRED"

        return "APPROVED"

    @staticmethod
    def generate_executive_summary(counts, total):

        if total == 0:

            return (
                "The analysis completed without returning any "
                "security vulnerabilities or code quality findings. "
                "This result applies only to the checks configured "
                "in the current analysis pipeline and does not "
                "guarantee that the source code is completely secure."
            )

        summary = (
            f"The analysis returned {total} findings: "
            f"{counts['HIGH']} High, "
            f"{counts['MEDIUM']} Medium, and "
            f"{counts['LOW']} Low severity. "
        )

        if counts["HIGH"]:

            summary += (
                "High-severity findings should be prioritized "
                "and corrected before the code is approved."
            )

        else:

            summary += (
                "The reported issues should be reviewed and "
                "appropriate corrections should be applied."
            )

        return summary

    # ========================================================
    # PARAGRAPH HELPERS
    # ========================================================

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
        safe_code = safe_code.replace("\t", "    ")
        safe_code = safe_code.replace("\n", "<br/>")

        return Paragraph(
            safe_code,
            self.styles["CodeBlock"],
        )

    # ========================================================
    # FINDINGS COLLECTION
    # ========================================================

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

        actual_security = []
        actual_quality = []

        for finding in findings:

            agent = str(
                finding.get("agent", "")
            ).lower()

            if "security" in agent:
                actual_security.append(finding)

            elif "code analysis" in agent or "quality" in agent:
                actual_quality.append(finding)

        if not actual_security:

            actual_security = [
                item for item in security
                if isinstance(item, dict) and item in findings
            ]

        if not actual_quality:

            actual_quality = [
                item for item in quality
                if isinstance(item, dict) and item in findings
            ]

        return findings, actual_security, actual_quality

    # ========================================================
    # TABLE HELPER
    # ========================================================

    def make_table(self, rows, widths=None):

        table = Table(
            rows,
            colWidths=widths,
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(TableStyle([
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
        ]))

        return table

    # ========================================================
    # CHART HELPERS
    # ========================================================

    def make_pie_chart(self, labels, values, title, chart_colors):

        drawing = Drawing(245, 150)

        drawing.add(String(
            122,
            137,
            title,
            textAnchor="middle",
            fontName="Helvetica-Bold",
            fontSize=9,
            fillColor=colors.HexColor("#17365D"),
        ))

        positive = [
            (label, int(value))
            for label, value in zip(labels, values)
            if isinstance(value, (int, float)) and value > 0
        ]

        if not positive:

            drawing.add(String(
                122,
                70,
                "No findings to display",
                textAnchor="middle",
                fontName="Helvetica",
                fontSize=8,
                fillColor=colors.HexColor("#64748B"),
            ))

            return drawing

        pie = Pie()

        pie.x = 8
        pie.y = 18
        pie.width = 112
        pie.height = 112

        pie.data = [value for _, value in positive]
        pie.labels = [
            f"{label}: {value}"
            for label, value in positive
        ]

        pie.sideLabels = True
        pie.slices.strokeWidth = 0.7
        pie.slices.strokeColor = colors.white

        for index in range(len(positive)):

            pie.slices[index].fillColor = (
                chart_colors[index % len(chart_colors)]
            )

        drawing.add(pie)

        return drawing

    def make_health_gauge(self, score):

        drawing = Drawing(245, 75)

        drawing.add(String(
            8,
            58,
            "CODE HEALTH",
            fontName="Helvetica-Bold",
            fontSize=9,
            fillColor=colors.HexColor("#17365D"),
        ))

        drawing.add(String(
            237,
            56,
            f"{score}/100",
            textAnchor="end",
            fontName="Helvetica-Bold",
            fontSize=12,
            fillColor=colors.HexColor("#17365D"),
        ))

        x, y, width, height = 8, 27, 229, 13

        drawing.add(Rect(
            x,
            y,
            width,
            height,
            fillColor=colors.HexColor("#E2E8F0"),
            strokeColor=None,
            rx=6,
            ry=6,
        ))

        fill_width = width * max(0, min(100, score)) / 100

        if score >= 80:
            fill = colors.HexColor("#16A34A")
        elif score >= 60:
            fill = colors.HexColor("#D97706")
        else:
            fill = colors.HexColor("#DC2626")

        if fill_width > 0:

            drawing.add(Rect(
                x,
                y,
                fill_width,
                height,
                fillColor=fill,
                strokeColor=None,
                rx=6,
                ry=6,
            ))

        drawing.add(String(
            x,
            10,
            "0",
            fontSize=7,
            fillColor=colors.HexColor("#64748B"),
        ))

        drawing.add(String(
            x + width,
            10,
            "100",
            textAnchor="end",
            fontSize=7,
            fillColor=colors.HexColor("#64748B"),
        ))

        return drawing

    # ========================================================
    # PAGE FOOTER
    # ========================================================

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

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            18 * mm,
            10 * mm,
            "SecureCode AI - Detailed Code Review Report",
        )

        canvas.drawRightString(
            page_width - 18 * mm,
            10 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    # ========================================================
    # DETAILED FINDING REPORT
    # ========================================================

    def add_detailed_finding(self, story, finding, index):

        title = self.get_title(finding)
        severity = self.get_severity(finding)
        line = finding.get("line", "Not specified")

        story.append(
            self.paragraph(
                f"{index}. {title}",
                "FindingTitle",
            )
        )

        details = [
            [
                self.paragraph("Property", "TableHeader"),
                self.paragraph("Result", "TableHeader"),
            ],
            [
                self.paragraph("Severity"),
                self.paragraph(severity),
            ],
            [
                self.paragraph("Source line"),
                self.paragraph(line),
            ],
            [
                self.paragraph("Finding category"),
                self.paragraph(finding.get("agent", "Not specified")),
            ],
            [
                self.paragraph("Issue type"),
                self.paragraph(title),
            ],
        ]

        story.append(
            self.make_table(
                details,
                [45 * mm, 127 * mm],
            )
        )

        story.append(
            self.paragraph(
                "Problem identified",
                "FindingTitle",
            )
        )

        story.append(
            self.paragraph(self.get_message(finding))
        )

        explanation = (
            finding.get("explanation")
            or finding.get("impact")
            or finding.get("details")
        )

        if explanation:

            story.append(
                self.paragraph(
                    "Technical explanation",
                    "FindingTitle",
                )
            )

            story.append(self.paragraph(explanation))

        story.append(
            self.paragraph(
                "Recommended solution",
                "FindingTitle",
            )
        )

        story.append(
            self.paragraph(
                self.get_recommendation(finding)
            )
        )

        original = (
            finding.get("code")
            or finding.get("snippet")
            or finding.get("original_code")
            or finding.get("code_snippet")
        )

        if original:

            story.append(
                self.paragraph(
                    "Original code excerpt",
                    "FindingTitle",
                )
            )

            story.append(self.code_paragraph(original))

        corrected = (
            finding.get("corrected_code")
            or finding.get("fixed_code")
        )

        if corrected:

            story.append(
                self.paragraph(
                    "Suggested corrected code",
                    "FindingTitle",
                )
            )

            story.append(self.code_paragraph(corrected))

        story.append(Spacer(1, 12))

    def add_all_detailed_findings(self, story, findings):

        if not findings:

            story.append(
                self.paragraph(
                    "No findings were returned in this category."
                )
            )

            return

        for index, finding in enumerate(findings, start=1):

            if isinstance(finding, dict):

                self.add_detailed_finding(
                    story,
                    finding,
                    index,
                )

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

        for index, finding in enumerate(findings, start=1):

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

            story.append(KeepTogether(block))

    # ========================================================
    # REMEDIATION RESULTS
    # ========================================================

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

        for index, item in enumerate(valid_items, start=1):

            title = (
                item.get("type")
                or item.get("vulnerability")
                or item.get("title")
                or f"Remediation {index}"
            )

            status = item.get("fix_status", "Not specified")

            recommendation = (
                item.get("recommendation")
                or item.get("action")
                or "Review and apply a suitable fix."
            )

            explanation = item.get("explanation")

            story.append(
                self.paragraph(
                    f"{index}. {title}",
                    "FindingTitle",
                )
            )

            story.append(
                self.paragraph(f"Status: {status}")
            )

            story.append(
                self.paragraph(
                    f"Recommendation: {recommendation}"
                )
            )

            if explanation:

                story.append(
                    self.paragraph(
                        f"Explanation: {explanation}"
                    )
                )

            corrected_code = item.get("corrected_code")

            if corrected_code:

                story.append(
                    self.paragraph(
                        "Suggested corrected code",
                        "FindingTitle",
                    )
                )

                story.append(
                    self.code_paragraph(corrected_code)
                )

            else:

                story.append(
                    self.paragraph(
                        "No automatic correction template was supplied "
                        "for this remediation result."
                    )
                )

            story.append(Spacer(1, 9))

    # ========================================================
    # SOLUTION OVERVIEW
    # ========================================================

    def add_solution_overview(self, story):

        components = [
            (
                "1. Code Analysis Agent",
                "Examines submitted source code for code quality "
                "problems using configured language-specific checks."
            ),
            (
                "2. Security Vulnerability Agent",
                "Checks for supported insecure coding patterns, including "
                "hardcoded secrets, unsafe dynamic SQL, command execution "
                "risks, weak hashing and other configured security issues."
            ),
            (
                "3. Concurrent Orchestrator",
                "Coordinates the code quality and security analysis "
                "components and combines their findings."
            ),
            (
                "4. Remediation Agent",
                "Provides language-aware recommendations and corrected-code "
                "templates for supported issue types."
            ),
            (
                "5. PR Summary Agent",
                "Produces a review decision using the returned findings "
                "and severity classifications."
            ),
            (
                "6. RAG Conversational Assistant",
                "Uses retrieved secure-coding knowledge to help explain "
                "security concepts and review-related questions."
            ),
            (
                "7. PDF Report Generator",
                "Organizes review results, findings, severity information, "
                "remediation suggestions and recommendations into a "
                "shareable technical report."
            ),
        ]

        for heading, description in components:

            story.append(
                self.paragraph(
                    heading,
                    "FindingTitle",
                )
            )

            story.append(self.paragraph(description))
            story.append(Spacer(1, 6))

    # ========================================================
    # TESTING INFORMATION
    # ========================================================

    def add_testing_information(self, story, review):

        test_data = (
            review.get("testing_results")
            or review.get("test_results")
            or review.get("validation_results")
        )

        if isinstance(test_data, dict):

            rows = [[
                self.paragraph("Test property", "TableHeader"),
                self.paragraph("Result", "TableHeader"),
            ]]

            for key, value in test_data.items():

                rows.append([
                    self.paragraph(key),
                    self.paragraph(value),
                ])

            story.append(
                self.make_table(
                    rows,
                    [65 * mm, 107 * mm],
                )
            )

        elif isinstance(test_data, list) and test_data:

            rows = [[
                self.paragraph("Test", "TableHeader"),
                self.paragraph("Result", "TableHeader"),
            ]]

            for item in test_data:

                if isinstance(item, dict):

                    rows.append([
                        self.paragraph(
                            item.get("name", item.get("test", "Test"))
                        ),
                        self.paragraph(
                            item.get(
                                "status",
                                item.get("result", "Not specified"),
                            )
                        ),
                    ])

            story.append(
                self.make_table(
                    rows,
                    [85 * mm, 87 * mm],
                )
            )

        else:

            story.append(
                self.paragraph(
                    "No separate automated test execution results "
                    "were supplied to the report generator. The "
                    "findings in this report represent code analysis "
                    "results, not proof that every suggested fix "
                    "has passed a test."
                )
            )

    # ========================================================
    # REMEDIATION ROADMAP
    # ========================================================

    def add_remediation_roadmap(self, story, findings):

        phases = [
            (
                "HIGH",
                "Phase 1 - High Severity",
                "Prioritize and resolve high-severity issues.",
            ),
            (
                "MEDIUM",
                "Phase 2 - Medium Severity",
                "Address important security and maintainability issues.",
            ),
            (
                "LOW",
                "Phase 3 - Low Severity",
                "Complete code quality improvements.",
            ),
        ]

        if not findings:

            story.append(
                self.paragraph(
                    "No findings were returned. Continue regular "
                    "code review and testing."
                )
            )

            return

        for severity, title, description in phases:

            matching = [
                finding for finding in findings
                if self.get_severity(finding) == severity
            ]

            if not matching:
                continue

            story.append(
                self.paragraph(
                    f"{title} ({len(matching)} findings)",
                    "FindingTitle",
                )
            )

            story.append(self.paragraph(description))

            for finding in matching:

                story.append(
                    self.paragraph(
                        f"{self.get_title(finding)} "
                        f"(line {finding.get('line', '?')}): "
                        f"{self.get_recommendation(finding)}"
                    )
                )

            story.append(Spacer(1, 7))

    # ========================================================
    # TECHNICAL LIMITATIONS
    # ========================================================

    def add_limitations(self, story):

        limitations = [
            "Static and heuristic analysis is limited to the "
            "patterns implemented in the analysis components.",

            "A finding may be a false positive and should be "
            "manually reviewed.",

            "The absence of findings does not prove that source "
            "code is completely secure.",

            "Suggested corrected code may be a template rather "
            "than a complete replacement for the submitted file.",

            "Developers should review imports, dependencies, "
            "application context and business logic before "
            "applying suggested corrections.",

            "Every applied fix should be validated using suitable "
            "unit tests, integration tests and security testing.",
        ]

        for item in limitations:

            story.append(
                self.paragraph("- " + item)
            )

            story.append(Spacer(1, 4))

    # ========================================================
    # REPORT GENERATION
    # ========================================================

    def generate(self, report_data):

        if not isinstance(report_data, dict):
            raise ValueError("Report data must be a dictionary.")

        review = self.get_review_data(report_data)

        findings, security, quality = self.collect_findings(review)

        counts = self.get_severity_counts(findings)

        total = len(findings)

        decision = self.get_review_decision(counts, total)

        score = self.calculate_health_score(counts)

        executive_summary = self.generate_executive_summary(
            counts,
            total,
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
            datetime.now().strftime("%d %b %Y, %I:%M %p"),
        )

        source_code = self.get_source_code(report_data, review)

        pr_summary = (
            review.get("pr_summary")
            or review.get("pull_request_summary")
            or {}
        )

        if not isinstance(pr_summary, dict):
            pr_summary = {}

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=22 * mm,
            title="SecureCode AI - Detailed Code Review Report",
            author="SecureCode AI",
            subject="Code Quality and Security Analysis",
        )

        story = []

        # ----------------------------------------------------
        # COVER PAGE
        # ----------------------------------------------------

        story.append(Spacer(1, 35 * mm))

        story.append(
            Paragraph(
                "SECURECODE AI",
                self.styles["ReportTitle"],
            )
        )

        story.append(
            Paragraph(
                "DETAILED CODE REVIEW AND SECURITY ANALYSIS",
                self.styles["Subtitle"],
            )
        )

        story.append(Spacer(1, 20 * mm))

        cover_rows = [
            [
                self.paragraph("Report property", "TableHeader"),
                self.paragraph("Details", "TableHeader"),
            ],
            [
                self.paragraph("Project"),
                self.paragraph("SecureCode AI"),
            ],
            [
                self.paragraph("Source file"),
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
            [
                self.paragraph("Total findings"),
                self.paragraph(total),
            ],
        ]

        story.append(
            self.make_table(
                cover_rows,
                [55 * mm, 117 * mm],
            )
        )

        story.append(Spacer(1, 18 * mm))

        story.append(
            self.paragraph(
                "This report provides a detailed record of the submitted "
                "code review, identified code quality problems, supported "
                "security findings, severity classification, available "
                "remediation suggestions and recommended follow-up actions."
            )
        )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 1. EXECUTIVE SUMMARY
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "1. Executive Summary",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(executive_summary)
        )

        summary_rows = [
            [
                self.paragraph("Metric", "TableHeader"),
                self.paragraph("Result", "TableHeader"),
            ],
            [
                self.paragraph("Total findings"),
                self.paragraph(total),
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
                self.paragraph("High severity"),
                self.paragraph(counts["HIGH"]),
            ],
            [
                self.paragraph("Medium severity"),
                self.paragraph(counts["MEDIUM"]),
            ],
            [
                self.paragraph("Low severity"),
                self.paragraph(counts["LOW"]),
            ],
            [
                self.paragraph("Code health score"),
                self.paragraph(f"{score}/100"),
            ],
            [
                self.paragraph("Review decision"),
                self.paragraph(decision),
            ],
        ]

        story.append(
            self.make_table(
                summary_rows,
                [85 * mm, 87 * mm],
            )
        )

        story.append(self.make_health_gauge(score))

        story.append(
            self.paragraph(
                "The code health score is a project-defined indicator "
                "calculated from the returned finding counts. It is "
                "not an industry-standard security score."
            )
        )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 2. PROJECT AND SUBMISSION INFORMATION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "2. Project and Submission Information",
                self.styles["SectionHeading"],
            )
        )

        info_rows = [
            [
                self.paragraph("Property", "TableHeader"),
                self.paragraph("Value", "TableHeader"),
            ],
            [
                self.paragraph("Project name"),
                self.paragraph("SecureCode AI"),
            ],
            [
                self.paragraph("Filename"),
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
                self.paragraph("Review status"),
                self.paragraph(decision),
            ],
        ]

        story.append(
            self.make_table(
                info_rows,
                [60 * mm, 112 * mm],
            )
        )

        story.append(
            self.paragraph(
                "The submitted source code is processed through the "
                "available validation and analysis pipeline. The "
                "following sections document the returned findings."
            )
        )

        if source_code:

            story.append(
                Paragraph(
                    "Submitted Source Code",
                    self.styles["SectionHeading"],
                )
            )

            story.append(self.code_paragraph(source_code))

        else:

            story.append(
                self.paragraph(
                    "Original source code was not supplied to the PDF "
                    "generator. Therefore, this report documents the "
                    "analysis results but cannot reproduce the complete "
                    "submitted source file."
                )
            )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 3. PROBLEM IDENTIFICATION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "3. Problems Identified in the Submitted Code",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(
                "This section lists the problems returned by the "
                "analysis pipeline. Each finding includes its issue "
                "name, severity, and source line where available."
            )
        )

        if findings:

            problem_rows = [[
                self.paragraph("No.", "TableHeader"),
                self.paragraph("Issue", "TableHeader"),
                self.paragraph("Severity", "TableHeader"),
                self.paragraph("Line", "TableHeader"),
            ]]

            for index, finding in enumerate(findings, start=1):

                problem_rows.append([
                    self.paragraph(index),
                    self.paragraph(self.get_title(finding)),
                    self.paragraph(self.get_severity(finding)),
                    self.paragraph(finding.get("line", "?")),
                ])

            story.append(
                self.make_table(
                    problem_rows,
                    [15 * mm, 88 * mm, 35 * mm, 34 * mm],
                )
            )

        else:

            story.append(
                self.paragraph(
                    "No findings were returned by the analysis pipeline."
                )
            )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 4. SECURITY FINDINGS
        # ----------------------------------------------------

        self.add_findings_section(
            story,
            "4. Security Vulnerability Analysis",
            security,
        )

        self.add_all_detailed_findings(
            story,
            security,
        )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 5. CODE QUALITY FINDINGS
        # ----------------------------------------------------

        self.add_findings_section(
            story,
            "5. Code Quality Analysis",
            quality,
        )

        self.add_all_detailed_findings(
            story,
            quality,
        )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 6. COMPLETE FINDINGS REGISTER
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "6. Complete Findings Register",
                self.styles["SectionHeading"],
            )
        )

        if findings:

            register_rows = [[
                self.paragraph("No.", "TableHeader"),
                self.paragraph("Finding", "TableHeader"),
                self.paragraph("Severity", "TableHeader"),
                self.paragraph("Line", "TableHeader"),
                self.paragraph("Source", "TableHeader"),
            ]]

            for index, finding in enumerate(findings, start=1):

                register_rows.append([
                    self.paragraph(index),
                    self.paragraph(self.get_title(finding)),
                    self.paragraph(self.get_severity(finding)),
                    self.paragraph(finding.get("line", "?")),
                    self.paragraph(finding.get("agent", "Not specified")),
                ])

            story.append(
                self.make_table(
                    register_rows,
                    [12 * mm, 66 * mm, 27 * mm, 20 * mm, 47 * mm],
                )
            )

        else:

            story.append(
                self.paragraph("No findings to register.")
            )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 7. REMEDIATION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "7. Remediation and Corrected Code",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(
                "This section presents remediation information "
                "returned by the Remediation Agent. Suggestions and "
                "corrected-code templates must be reviewed and tested "
                "before being applied."
            )
        )

        self.add_remediation_results(story, review)

        story.append(
            Paragraph(
                "Finding-Level Correction Suggestions",
                self.styles["SectionHeading"],
            )
        )

        correction_count = 0

        for index, finding in enumerate(findings, start=1):

            corrected = (
                finding.get("corrected_code")
                or finding.get("fixed_code")
            )

            if corrected:

                correction_count += 1

                story.append(
                    self.paragraph(
                        f"{index}. {self.get_title(finding)}",
                        "FindingTitle",
                    )
                )

                story.append(self.code_paragraph(corrected))

        if correction_count == 0:

            story.append(
                self.paragraph(
                    "No corrected code was attached directly to "
                    "individual findings. Refer to the remediation "
                    "results above for available suggestions."
                )
            )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 8. SECURECODE AI SOLUTION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "8. How SecureCode AI Addresses the Problems",
                self.styles["SectionHeading"],
            )
        )

        self.add_solution_overview(story)

        story.append(PageBreak())

        # ----------------------------------------------------
        # 9. RESULTS AND VISUAL ANALYTICS
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "9. Review Results and Visual Analytics",
                self.styles["SectionHeading"],
            )
        )

        severity_rows = [
            [
                self.paragraph("Severity", "TableHeader"),
                self.paragraph("Count", "TableHeader"),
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

        severity_chart = self.make_pie_chart(
            ["High", "Medium", "Low"],
            [
                counts["HIGH"],
                counts["MEDIUM"],
                counts["LOW"],
            ],
            "Severity distribution",
            [
                colors.HexColor("#DC2626"),
                colors.HexColor("#F59E0B"),
                colors.HexColor("#16A34A"),
            ],
        )

        category_chart = self.make_pie_chart(
            ["Security", "Code Quality"],
            [len(security), len(quality)],
            "Finding categories",
            [
                colors.HexColor("#2563EB"),
                colors.HexColor("#8B5CF6"),
            ],
        )

        chart_table = Table(
            [[severity_chart, category_chart]],
            colWidths=[86 * mm, 86 * mm],
        )

        chart_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ]))

        story.append(chart_table)
        story.append(self.make_health_gauge(score))

        if pr_summary:

            story.append(
                Paragraph(
                    "Pull Request Review Summary",
                    self.styles["SectionHeading"],
                )
            )

            for key, value in pr_summary.items():

                story.append(
                    self.paragraph(
                        f"{str(key).replace('_', ' ').title()}: {value}"
                    )
                )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 10. TESTING AND VALIDATION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "10. Testing and Validation",
                self.styles["SectionHeading"],
            )
        )

        self.add_testing_information(story, review)

        story.append(
            self.paragraph(
                "After applying corrections, developers should rerun "
                "the code review and execute suitable tests to confirm "
                "that the changes resolve the original issues without "
                "introducing regressions."
            )
        )

        story.append(PageBreak())

        # ----------------------------------------------------
        # 11. REMEDIATION ROADMAP
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "11. Recommended Remediation Roadmap",
                self.styles["SectionHeading"],
            )
        )

        self.add_remediation_roadmap(
            story,
            findings,
        )

        story.append(
            Paragraph(
                "Recommended Follow-up Activities",
                self.styles["SectionHeading"],
            )
        )

        follow_up = [
            "Prioritize and review High-severity findings.",
            "Inspect and apply suitable corrected-code suggestions.",
            "Run unit and integration tests after each change.",
            "Address Medium- and Low-severity findings.",
            "Run SecureCode AI again on the updated source code.",
            "Compare the new results with the original report.",
            "Perform additional security testing where appropriate.",
        ]

        for item in follow_up:

            story.append(self.paragraph("- " + item))

        story.append(PageBreak())

        # ----------------------------------------------------
        # 12. LIMITATIONS AND CONCLUSION
        # ----------------------------------------------------

        story.append(
            Paragraph(
                "12. Limitations and Technical Notes",
                self.styles["SectionHeading"],
            )
        )

        self.add_limitations(story)

        story.append(
            Paragraph(
                "Final Conclusion",
                self.styles["SectionHeading"],
            )
        )

        story.append(
            self.paragraph(
                f"The review of {filename} completed with a result "
                f"of {decision}. The analysis pipeline returned "
                f"{total} findings, including {counts['HIGH']} High, "
                f"{counts['MEDIUM']} Medium and {counts['LOW']} Low "
                "severity findings. This report documents the available "
                "analysis results and remediation suggestions. Final "
                "approval should be based on manual review and successful "
                "validation of the corrected application."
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
