import pytest

from backend.agents.orchestrator import CodeReviewOrchestrator


@pytest.fixture
def orchestrator():
    return CodeReviewOrchestrator()


def test_python_review_returns_complete_report(orchestrator):
    code = '''
password = "admin123"

def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    return query
'''

    result = orchestrator.review_code(
        code,
        "sample.py",
        "python"
    )

    assert result["language"] == "python"
    assert result["filename"] == "sample.py"
    assert result["status"] == "completed"
    assert "all_findings" in result
    assert "security_findings" in result
    assert "code_analysis_findings" in result
    assert "remediation_results" in result
    assert "pr_summary" in result


def test_java_review_returns_complete_report(orchestrator):
    code = '''
public class Main {
    private String password = "admin123";

    public void getUser(String username) throws Exception {
        String query = "SELECT * FROM users WHERE name = '" + username + "'";
        statement.executeQuery(query);
    }
}
'''

    result = orchestrator.review_code(
        code,
        "Main.java",
        "java"
    )

    assert result["language"] == "java"
    assert result["filename"] == "Main.java"
    assert result["status"] == "completed"

    assert any(
        finding["type"] == "Hardcoded Secret"
        for finding in result["all_findings"]
    )

    assert any(
        finding["type"] == "Possible SQL Injection"
        for finding in result["all_findings"]
    )


def test_severity_counts_match_findings(orchestrator):
    code = '''
password = "admin123"

def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    return query
'''

    result = orchestrator.review_code(
        code,
        "sample.py",
        "python"
    )

    counts = result["severity_summary"]

    assert sum(counts.values()) == result["total_findings"]


def test_python_alias_is_normalized(orchestrator):
    result = orchestrator.review_code(
        "x = 10",
        "sample.py",
        "py"
    )

    assert result["language"] == "python"


def test_unsupported_language_is_rejected(orchestrator):
    with pytest.raises(ValueError):
        orchestrator.review_code(
            "some code",
            "sample.js",
            "javascript"
        )


def test_clean_java_code_is_approved(orchestrator):
    code = '''
public class Main {
    public static void main(String[] args) {
        System.out.println("Hello World");
    }
}
'''

    result = orchestrator.review_code(
        code,
        "Main.java",
        "java"
    )

    assert result["total_findings"] == 0
    assert result["pr_summary"]["overall_status"] == "APPROVED"
