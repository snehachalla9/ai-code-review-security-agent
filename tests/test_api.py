import pytest
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_python_code_submission():
    response = client.post(
        "/api/submit-code",
        json={
            "code": "def greet():\n    return 'Hello'",
            "language": "python",
            "filename": "sample.py"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["language"] == "python"
    assert data["filename"] == "sample.py"
    assert data["syntax_validation"]["valid"] is True
    assert data["code_review"]["status"] == "completed"


def test_java_code_submission():
    code = """
public class Main {
    public static void main(String[] args) {
        System.out.println("Hello World");
    }
}
"""

    response = client.post(
        "/api/submit-code",
        json={
            "code": code,
            "language": "java",
            "filename": "Main.java"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["language"] == "java"
    assert data["filename"] == "Main.java"
    assert data["syntax_validation"]["valid"] is True
    assert data["code_review"]["status"] == "completed"


def test_invalid_python_syntax_skips_review():
    response = client.post(
        "/api/submit-code",
        json={
            "code": "def greet(:\n    print('Hello')",
            "language": "python",
            "filename": "invalid.py"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["syntax_validation"]["valid"] is False
    assert data["code_review"]["status"] == "skipped"


def test_unsupported_language_is_rejected():
    response = client.post(
        "/api/submit-code",
        json={
            "code": "console.log('Hello')",
            "language": "javascript",
            "filename": "sample.js"
        }
    )

    assert response.status_code == 400


def test_empty_code_is_rejected():
    response = client.post(
        "/api/submit-code",
        json={
            "code": "   ",
            "language": "python"
        }
    )

    assert response.status_code == 400


def test_python_file_upload():
    response = client.post(
        "/api/upload-file",
        files={
            "file": (
                "sample.py",
                b"def greet():\n    return 'Hello'",
                "text/x-python"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["language"] == "python"
    assert data["filename"] == "sample.py"


def test_unsupported_file_upload():
    response = client.post(
        "/api/upload-file",
        files={
            "file": (
                "sample.txt",
                b"Some text",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_pdf_report_generation():
    report_data = {
        "filename": "sample.py",
        "language": "python",
        "code_review": {
            "filename": "sample.py",
            "language": "python",
            "all_findings": [],
            "total_findings": 0,
            "severity_summary": {
                "High": 0,
                "Medium": 0,
                "Low": 0
            },
            "code_analysis_findings": [],
            "security_findings": [],
            "remediation_results": [],
            "pr_summary": {
                "overall_status": "APPROVED"
            }
        }
    }

    response = client.post(
        "/api/generate-report",
        json=report_data
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_code_repair_endpoint(monkeypatch):
    class FakeRepairAgent:
        def repair_code(self, code, findings, language):
            return code

    monkeypatch.setattr(
        "backend.main.AIRepairAgent",
        FakeRepairAgent
    )

    response = client.post(
        "/api/fix-code",
        json={
            "code": "print('Hello World')",
            "findings": [],
            "language": "python"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["language"] == "python"
    assert data["syntax_validation"]["valid"] is True
