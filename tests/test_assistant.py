from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.rag import answer_generator


client = TestClient(app)


def mock_groq_client(monkeypatch, answer="This is a test security answer."):
    captured = {}

    def fake_create(**kwargs):
        captured["messages"] = kwargs["messages"]

        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=answer)
                )
            ]
        )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=fake_create)
        )
    )

    monkeypatch.setattr(answer_generator, "client", fake_client)

    return captured


def mock_retrieval(monkeypatch):
    captured = {}

    def fake_retrieve(query, top_k=5):
        captured["query"] = query
        captured["top_k"] = top_k

        return [
            {
                "content": "Use parameterized queries to prevent SQL injection."
            }
        ]

    monkeypatch.setattr(
        answer_generator,
        "retrieve_documents",
        fake_retrieve
    )

    return captured


def test_general_security_question(monkeypatch):
    captured = mock_groq_client(monkeypatch)
    retrieval = mock_retrieval(monkeypatch)

    answer = answer_generator.generate_answer(
        "Why is eval() dangerous in Python?"
    )

    assert answer == "This is a test security answer."
    assert retrieval["top_k"] == 5
    assert "eval()" in retrieval["query"]

    prompt = captured["messages"][-1]["content"]

    assert "No source code was submitted" in prompt
    assert "No code review findings were supplied" in prompt


def test_submitted_code_and_filename_are_included(monkeypatch):
    captured = mock_groq_client(monkeypatch)
    mock_retrieval(monkeypatch)

    answer_generator.generate_answer(
        question="Explain the issue in my code",
        code="password = 'admin123'",
        filename="sample.py"
    )

    prompt = captured["messages"][-1]["content"]

    assert "sample.py" in prompt
    assert "password = 'admin123'" in prompt
    assert "SUBMITTED SOURCE CODE" in prompt


def test_security_findings_are_included(monkeypatch):
    captured = mock_groq_client(monkeypatch)
    mock_retrieval(monkeypatch)

    findings = [
        {
            "type": "Hardcoded Secret",
            "severity": "High",
            "line": 5,
            "message": "A hardcoded password was detected."
        }
    ]

    answer_generator.generate_answer(
        question="Explain my security finding",
        findings=findings
    )

    prompt = captured["messages"][-1]["content"]

    assert "Hardcoded Secret" in prompt
    assert '"severity": "High"' in prompt
    assert '"line": 5' in prompt


def test_conversation_history_is_used(monkeypatch):
    captured = mock_groq_client(monkeypatch)
    retrieval = mock_retrieval(monkeypatch)

    history = [
        {
            "role": "user",
            "content": "What is SQL injection?"
        },
        {
            "role": "assistant",
            "content": "SQL injection occurs when unsafe SQL is executed."
        }
    ]

    answer_generator.generate_answer(
        question="How do I prevent it?",
        chat_history=history
    )

    messages = captured["messages"]

    assert messages[1]["role"] == "user"
    assert "What is SQL injection?" in messages[1]["content"]

    assert messages[2]["role"] == "assistant"
    assert "unsafe SQL" in messages[2]["content"]

    assert "SQL injection" in retrieval["query"]
    assert "How do I prevent it?" in retrieval["query"]


def test_assistant_api_success(monkeypatch):
    def fake_generate_answer(
        question,
        code=None,
        filename=None,
        findings=None,
        review_summary=None,
        chat_history=None
    ):
        assert question == "Explain this vulnerability"
        assert "password" in code
        assert filename == "sample.py"
        assert findings[0]["type"] == "Hardcoded Secret"

        return "The password is hardcoded and should be stored securely."

    monkeypatch.setattr(
        answer_generator,
        "generate_answer",
        fake_generate_answer
    )

    response = client.post(
        "/api/assistant/ask",
        json={
            "question": "Explain this vulnerability",
            "code": "password = 'admin123'",
            "filename": "sample.py",
            "findings": [
                {
                    "type": "Hardcoded Secret",
                    "severity": "High"
                }
            ],
            "review_summary": {
                "overall_status": "CHANGES REQUIRED"
            },
            "chat_history": [
                {
                    "role": "user",
                    "content": "What is a hardcoded secret?"
                }
            ]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["code_context_used"] is True
    assert data["findings_context_used"] is True
    assert data["chat_history_used"] is True
    assert data["chat_history_messages"] == 1
    assert "hardcoded" in data["answer"]


def test_assistant_rejects_short_question():
    response = client.post(
        "/api/assistant/ask",
        json={
            "question": "Hi"
        }
    )

    assert response.status_code == 422


def test_assistant_handles_generation_error(monkeypatch):
    def fake_generate_answer(*args, **kwargs):
        raise RuntimeError("Simulated assistant failure")

    monkeypatch.setattr(
        answer_generator,
        "generate_answer",
        fake_generate_answer
    )

    response = client.post(
        "/api/assistant/ask",
        json={
            "question": "Explain SQL injection"
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Assistant failed to generate an answer."
    )
