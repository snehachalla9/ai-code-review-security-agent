
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel,Field
from pathlib import Path
import ast
import shutil
import subprocess
import tempfile
from backend.agents.orchestrator import CodeReviewOrchestrator
from backend.agents.ai_repair_agent import AIRepairAgent
import re

# Create the FastAPI application
app = FastAPI(
    title="AI Code Review and Security Analysis Agent",
    description="Backend for submitting and validating Python and Java code",
    version="1.0.0"
)

# Maximum allowed source file size: 1 MB
MAX_FILE_SIZE = 1024 * 1024
review_orchestrator = CodeReviewOrchestrator()


# Request model for directly pasted code
class CodeSubmission(BaseModel):
    code: str
    language: str
class AssistantQuestion(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=50000,
        description="Question for the AI security and code remediation assistant"
    )
class CodeRepairRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=100000)
    findings: list[dict] = Field(default_factory=list)
    language: str = "python"

# Check whether the language is supported
def validate_language(language: str):
    language = language.lower().strip()

    if language not in ["python", "java"]:
        raise HTTPException(
            status_code=400,
            detail="Only Python and Java are supported."
        )

    return language


# Validate Python syntax
def validate_python(code: str):
    try:
        ast.parse(code)

        return {
            "valid": True,
            "message": "Python syntax is valid."
        }

    except SyntaxError as error:
        return {
            "valid": False,
            "message": error.msg,
            "line": error.lineno,
            "column": error.offset
        }


# Validate Java syntax using javac if installed

def validate_java(code: str):

    javac_path = shutil.which("javac")

    if javac_path is None:
        return {
            "valid": None,
            "message": "Java compiler (javac) is not installed. Syntax validation was not performed."
        }

    # Detect the public top-level Java type name.
    match = re.search(
        r"\bpublic\s+(?:(?:abstract|final|sealed|non-sealed)\s+)*(?:class|interface|enum|record)\s+([A-Za-z_$][\w$]*)",
        code
    )

    class_name = match.group(1) if match else "Main"

    # Detect an optional package declaration.
    package_match = re.search(
        r"^\s*package\s+([\w.]+)\s*;",
        code,
        re.MULTILINE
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
                [
                    javac_path,
                    "-d",
                    temp_dir,
                    str(java_file)
                ],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=temp_dir
            )

            if result.returncode == 0:
                return {
                    "valid": True,
                    "message": "Java compilation succeeded."
                }

            return {
                "valid": False,
                "message": result.stderr[:2000]
            }

        except subprocess.TimeoutExpired:
            return {
                "valid": False,
                "message": "Java compilation timed out."
            }



# Common validation function

def analyze_submission(code: str, language: str):

    language = validate_language(language)

    if not code.strip():
        raise HTTPException(
            status_code=400,
            detail="Submitted code cannot be empty."
        )

    # First validate syntax
    if language == "python":
        syntax_result = validate_python(code)
    else:
        syntax_result = validate_java(code)

    # Run agents only when syntax validation succeeds
    if language == "python" and syntax_result["valid"] is True:

        code_review = review_orchestrator.review_code(
            code,
            "submitted.py"
        )

    elif language == "java" and syntax_result["valid"] is True:

        code_review = {
            "status": "not_implemented",
            "message": "Java syntax validation succeeded, but Java code analysis is not implemented yet."
        }

    else:

        code_review = {
            "status": "skipped",
            "message": "Code analysis was skipped because syntax validation failed or could not be performed."
        }

    return {
        "status": "success",
        "language": language,
        "code_length": len(code),
        "syntax_validation": syntax_result,
        "code_review": code_review
    }



# API 1: Check whether backend is running
@app.get("/health")
def health_check():

    return {
        "status": "running",
        "message": "AI Code Review backend is working."
    }


# API 2: Accept directly pasted code
@app.post("/api/submit-code")
def submit_code(submission: CodeSubmission):

    return analyze_submission(
        submission.code,
        submission.language
    )


# API 3: Accept uploaded Python or Java file
@app.post("/api/upload-file")
async def upload_file(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    supported_extensions = {
        ".py": "python",
        ".java": "java"
    }

    if extension not in supported_extensions:
        raise HTTPException(
            status_code=400,
            detail="Upload only .py or .java files."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 1 MB."
        )

    try:
        code = content.decode("utf-8")

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File must contain valid UTF-8 text."
        )

    language = supported_extensions[extension]

    result = analyze_submission(code, language)

    result["filename"] = Path(filename).name

    return result
@app.post("/api/assistant/ask")
def ask_security_assistant(request: AssistantQuestion):
    try:
        from backend.rag.answer_generator import generate_answer

        answer = generate_answer(request.question)

        return {
            "status": "success",
            "question": request.question,
            "answer": answer
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
# API 5: AI-powered complete code repair
@app.post("/api/fix-code")
def fix_code(request: CodeRepairRequest):

    language = validate_language(request.language)

    if not request.code.strip():
        raise HTTPException(
            status_code=400,
            detail="Source code cannot be empty."
        )

    if len(request.code.encode("utf-8")) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Source code cannot exceed 1 MB."
        )

    try:
        repair_agent = AIRepairAgent()

        corrected_code = repair_agent.repair_code(
            request.code,
            request.findings,
            language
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
                "message": "AI generated code, but syntax validation failed.",
                "warning": "Do not use this generated code until the syntax errors are corrected."
            }

        return {
            "status": "success",
            "language": language,
            "original_code": request.code,
            "corrected_code": corrected_code,
            "syntax_validation": syntax_result,
            "message": "AI repair generated and syntax validation completed.",
            "warning": (
                "Syntax validation does not guarantee functional correctness "
                "or complete security. Review and test the generated code "
                "before using it."
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI code repair failed: {str(error)}"
        )
