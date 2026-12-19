
from fastapi import FastAPI, UploadFile, File, HTTPException, Response
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Literal
from datetime import datetime
import ast
import shutil
import subprocess
import tempfile
import re

from backend.agents.orchestrator import CodeReviewOrchestrator
from backend.agents.ai_repair_agent import AIRepairAgent
from backend.reports.pdf_report_generator import generate_pdf_report


# ==================================================
# CREATE FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="AI Code Review and Security Analysis Agent",
    description="Backend for submitting and validating Python and Java code",
    version="1.0.0",
)

MAX_FILE_SIZE = 1024 * 1024

review_orchestrator = CodeReviewOrchestrator()


# ==================================================
# REQUEST MODELS
# ==================================================

class CodeSubmission(BaseModel):
    code: str
    language: str
    filename: str | None = None


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=6000)


class AssistantQuestion(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=50000,
        description="Question for the AI security and code remediation assistant",
    )

    code: str | None = Field(default=None, max_length=100000)
    filename: str | None = Field(default=None, max_length=255)
    findings: list[dict] = Field(default_factory=list, max_length=100)
    review_summary: dict = Field(default_factory=dict)
    chat_history: list[ChatMessage] = Field(default_factory=list, max_length=12)


class CodeRepairRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=100000)
    findings: list[dict] = Field(default_factory=list)
    language: str = "python"


# ==================================================
# LANGUAGE VALIDATION
# ==================================================

def validate_language(language: str):

    language = language.lower().strip()

    if language == "py":
        language = "python"

    if language not in ("python", "java"):
        raise HTTPException(
            status_code=400,
            detail="Only Python and Java are supported.",
        )

    return language


# ==================================================
# PYTHON SYNTAX VALIDATION
# ==================================================

def validate_python(code: str):

    try:
        ast.parse(code)

        return {
            "valid": True,
            "message": "Python syntax is valid.",
        }

    except SyntaxError as error:

        return {
            "valid": False,
            "message": error.msg,
            "line": error.lineno,
            "column": error.offset,
        }


# ==================================================
# JAVA SYNTAX VALIDATION
# ==================================================

def validate_java(code: str):

    javac_path = shutil.which("javac")

    if javac_path is None:
        return {
            "valid": None,
            "message": (
                "Java compiler (javac) is not installed. "
                "Syntax validation was not performed."
            ),
        }

    match = re.search(
        r"\bpublic\s+(?:(?:abstract|final|sealed|non-sealed)\s+)*"
        r"(?:class|interface|enum|record)\s+([A-Za-z_$][\w$]*)",
        code,
    )

    class_name = match.group(1) if match else "Main"

    package_match = re.search(
        r"^\s*package\s+([\w.]+)\s*;",
        code,
        re.MULTILINE,
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        source_dir = Path(temp_dir)

        if package_match:
            package_path = package_match.group(1).replace(".", "/")
            source_dir = Path(temp_dir) / package_path
            source_dir.mkdir(parents=True, exist_ok=True)

        java_file = source_dir / f"{class_name}.java"

        java_file.write_text(code, encoding="utf-8")

        try:
            result = subprocess.run(
                [javac_path, "-d", temp_dir, str(java_file)],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=temp_dir,
            )

            if result.returncode == 0:
                return {
                    "valid": True,
                    "message": "Java compilation succeeded.",
                }

            return {
                "valid": False,
                "message": result.stderr[:2000],
            }

        except subprocess.TimeoutExpired:
            return {
                "valid": False,
                "message": "Java compilation timed out.",
            }


# ==================================================
# COMMON CODE ANALYSIS FUNCTION
# ==================================================

def analyze_submission(
    code: str,
    language: str,
    filename: str | None = None,
):

    language = validate_language(language)

    if not code.strip():
        raise HTTPException(
            status_code=400,
            detail="Submitted code cannot be empty.",
        )

    if len(code.encode("utf-8")) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Source code cannot exceed 1 MB.",
        )

    filename = (
        Path(filename).name
        if filename
        else ("submitted.py" if language == "python" else "Main.java")
    )

    # STEP 1: Syntax validation
    if language == "python":
        syntax_result = validate_python(code)
    else:
        syntax_result = validate_java(code)

    # STEP 2: Code review
    if syntax_result["valid"] is True:

        code_review = review_orchestrator.review_code(
            code=code,
            filename=filename,
            language=language,
        )

    else:

        code_review = {
            "status": "skipped",
            "message": (
                "Code analysis was skipped because syntax "
                "validation failed or could not be performed."
            ),
            "filename": filename,
            "language": language,
            "total_findings": 0,
            "severity_summary": {
                "High": 0,
                "Medium": 0,
                "Low": 0,
            },
            "code_analysis_findings": [],
            "security_findings": [],
            "all_findings": [],
            "remediation_results": [],
            "pr_summary": {},
        }

    # STEP 3: Return complete result
    return {
        "status": "success",
        "filename": filename,
        "language": language,
        "code_length": len(code),
        "source_code": code,
        "syntax_validation": syntax_result,
        "code_review": code_review,
    }


# ==================================================
# API 1: BACKEND HEALTH CHECK
# ==================================================

@app.get("/health")
def health_check():

    return {
        "status": "running",
        "message": "AI Code Review backend is working.",
    }


# ==================================================
# API 2: SUBMIT CODE
# ==================================================

@app.post("/api/submit-code")
def submit_code(submission: CodeSubmission):

    return analyze_submission(
        code=submission.code,
        language=submission.language,
        filename=submission.filename,
    )


# ==================================================
# API 3: UPLOAD CODE FILE
# ==================================================

@app.post("/api/upload-file")
async def upload_file(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    supported_extensions = {
        ".py": "python",
        ".java": "java",
    }

    if extension not in supported_extensions:
        raise HTTPException(
            status_code=400,
            detail="Upload only .py or .java files.",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 1 MB.",
        )

    try:
        code = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File must contain valid UTF-8 text.",
        )

    return analyze_submission(
        code=code,
        language=supported_extensions[extension],
        filename=Path(filename).name,
    )


# ==================================================
# API 4: CODE-AWARE CONVERSATIONAL ASSISTANT
# ==================================================

@app.post("/api/assistant/ask")
def ask_security_assistant(request: AssistantQuestion):

    try:
        from backend.rag.answer_generator import generate_answer

        code = request.code or ""

        filename = (
            Path(request.filename).name
            if request.filename
            else "Not provided"
        )

        findings = request.findings

        chat_history = [
            message.model_dump()
            for message in request.chat_history[-10:]
        ]

        answer = generate_answer(
            request.question,
            code=code,
            filename=filename,
            findings=findings,
            review_summary=request.review_summary,
            chat_history=chat_history,
        )

        return {
            "status": "success",
            "question": request.question,
            "answer": answer,
            "code_context_used": bool(code.strip()),
            "findings_context_used": bool(findings),
            "chat_history_used": bool(chat_history),
            "chat_history_messages": len(chat_history),
        }

    except Exception as error:
        print(f"Assistant error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Assistant failed to generate an answer.",
        )


# ==================================================
# API 5: AI-POWERED COMPLETE CODE REPAIR
# ==================================================

@app.post("/api/fix-code")
def fix_code(request: CodeRepairRequest):

    language = validate_language(request.language)

    if not request.code.strip():
        raise HTTPException(
            status_code=400,
            detail="Source code cannot be empty.",
        )

    if len(request.code.encode("utf-8")) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Source code cannot exceed 1 MB.",
        )

    try:
        repair_agent = AIRepairAgent()

        corrected_code = repair_agent.repair_code(
            request.code,
            request.findings,
            language,
        )

        if language == "python":
            syntax_result = validate_python(corrected_code)
        else:
            syntax_result = validate_java(corrected_code)

        syntax_valid = syntax_result.get("valid")

        if syntax_valid is False:
            return {
                "status": "validation_failed",
                "language": language,
                "original_code": request.code,
                "corrected_code": corrected_code,
                "syntax_validation": syntax_result,
                "message": (
                    "AI generated code, but syntax validation failed."
                ),
                "warning": (
                    "Do not use this generated code until "
                    "the syntax errors are corrected."
                ),
            }

        if syntax_valid is None:
            return {
                "status": "validation_unavailable",
                "language": language,
                "original_code": request.code,
                "corrected_code": corrected_code,
                "syntax_validation": syntax_result,
                "message": (
                    "AI repair was generated, but syntax validation "
                    "could not be performed."
                ),
                "warning": (
                    "Review and compile the generated code before "
                    "using it."
                ),
            }

        return {
            "status": "success",
            "language": language,
            "original_code": request.code,
            "corrected_code": corrected_code,
            "syntax_validation": syntax_result,
            "message": (
                "AI repair generated and syntax validation completed."
            ),
            "warning": (
                "Syntax validation does not guarantee functional "
                "correctness or complete security. Review and test "
                "the generated code before using it."
            ),
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"Code repair error: {error}")

        raise HTTPException(
            status_code=500,
            detail="AI code repair failed.",
        )


# ==================================================
# API 6: GENERATE PDF CODE REVIEW REPORT
# ==================================================

@app.post("/api/generate-report")
def generate_report(report_data: dict):

    try:
        report_data = dict(report_data)

        # STEP 1: Validate language
        language = validate_language(
            str(report_data.get("language", "python"))
        )

        report_data["language"] = language

        # STEP 2: Sanitize filename
        filename = Path(
            str(report_data.get("filename") or "code_review")
        ).name

        report_data["filename"] = filename

        # STEP 3: Preserve original submitted source code
        original_code = (
            report_data.get("original_code")
            or report_data.get("source_code")
            or ""
        )

        if not isinstance(original_code, str):
            raise HTTPException(
                status_code=400,
                detail="Original source code must be text.",
            )

        if len(original_code.encode("utf-8")) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Source code cannot exceed 1 MB.",
            )

        report_data["original_code"] = original_code

        # STEP 4: Normalize review data
        code_review = report_data.get("code_review", {})

        if not isinstance(code_review, dict):
            raise HTTPException(
                status_code=400,
                detail="Invalid code review data.",
            )

        report_data["code_review"] = code_review

        # STEP 5: Review timestamp
        report_data.setdefault(
            "review_time",
            datetime.now().strftime("%d %b %Y, %I:%M %p"),
        )

        # STEP 6: Generate PDF
        pdf_bytes = generate_pdf_report(report_data)

        if not pdf_bytes or not pdf_bytes.startswith(b"%PDF"):
            raise ValueError("PDF generation returned invalid data.")

        # STEP 7: Safe download filename
        safe_name = re.sub(
            r"[^A-Za-z0-9._-]",
            "_",
            Path(filename).stem,
        )

        report_filename = (
            f"{safe_name or 'code_review'}_report.pdf"
        )

        # STEP 8: Return PDF
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{report_filename}"'
                )
            },
        )

    except HTTPException:
        raise

    except Exception as error:
        print(f"PDF generation error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate the PDF report.",
        )
