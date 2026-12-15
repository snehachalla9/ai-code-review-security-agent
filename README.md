# Development of Smart Code Inspection Platform with Vulnerability Detection System

### SecureCode AI – Intelligent Code Review & Security Analysis Agent

An individual internship project developed under **Infosys Springboard**.

## 1. Project Overview

The **Development of Smart Code Inspection Platform with Vulnerability Detection System** aims to build an intelligent platform that analyzes source code, identifies potential security vulnerabilities, detects code quality issues, and provides recommendations for improving code security and maintainability.

The application, named **SecureCode AI**, supports Python and Java source code analysis. It combines static code analysis, security vulnerability detection, AI-assisted remediation, multi-agent orchestration, and a Retrieval-Augmented Generation (RAG) conversational assistant.

The platform provides developers with a centralized workspace to submit or upload source code, inspect detected issues, understand security risks, explore suggested fixes, and generate downloadable PDF review reports.

## 2. Project Objectives

- Develop an intelligent code inspection platform.
- Identify potential security vulnerabilities in source code.
- Detect code quality and maintainability issues.
- Support Python and Java code analysis.
- Provide severity-based vulnerability classification.
- Generate remediation recommendations and corrected-code examples.
- Implement a conversational assistant for secure coding guidance.
- Generate structured code review and security analysis reports.

## 3. Key Features

### 3.1 Multi-Language Code Inspection

Supports source code analysis for:

- Python
- Java

Features include:
- Language detection and validation.
- Syntax validation for Python.
- Java compilation validation using the Java compiler.
- Language-specific code inspection.
- Detection of potential code quality issues.
- Line-level findings and recommendations.

### 3.2 Security Vulnerability Detection

The Security Vulnerability Agent identifies potential security weaknesses, including:

| Vulnerability | Description |
|---|---|
| Hardcoded Secrets | Detects passwords, API keys, and credentials embedded in source code. |
| SQL Injection | Identifies potentially unsafe dynamic SQL construction. |
| Unsafe Dynamic Code Execution | Detects potentially dangerous `eval()` and `exec()` usage. |
| Command Injection | Identifies potentially unsafe command execution patterns. |
| Weak Cryptographic Hashing | Detects insecure hashing algorithms such as MD5 and SHA1. |
| Insecure Random Generation | Identifies potentially unsafe random number generation. |
| Unsafe Deserialization | Detects potentially unsafe object deserialization patterns. |
| Insecure TLS Validation | Identifies potentially unsafe TLS certificate validation patterns. |

Additional language-specific security checks are implemented for Python and Java.

### 3.3 Code Quality Analysis

The Code Analysis Agent identifies potential code quality and maintainability issues, such as:

- Missing function documentation.
- Long functions.
- Excessive function parameters.
- Unused parameters.
- Mutable default arguments in Python.
- High cyclomatic complexity.
- Deeply nested code.
- Unreachable code.
- Potentially unclosed SQLite connections.
- Empty exception handling in Java.
- Long Java methods and other maintainability concerns.

### 3.4 Multi-Agent Code Review Orchestration

The platform uses a modular multi-agent architecture.

The Orchestrator coordinates the code analysis and security vulnerability agents concurrently.

The workflow includes:

1. Source code submission.
2. Language and input validation.
3. Code quality analysis.
4. Security vulnerability analysis.
5. Finding aggregation.
6. Remediation recommendation generation.
7. Pull request summary generation.
8. Final review result.

The system combines the results into a unified code review report.

### 3.5 AI-Assisted Remediation

The Remediation Agent provides recommendations for detected issues.

Features include:
- Vulnerability-specific explanations.
- Suggested remediation approaches.
- Illustrative corrected-code templates where available.
- Manual review indicators when an automatic template is unavailable.
- Language-specific remediation guidance for Python and Java.

### 3.6 Intelligent PR Summary

The PR Summary Agent generates an overall review summary.

Review decisions include:

| Status | Meaning |
|---|---|
| APPROVED | No findings detected. |
| REVIEW REQUIRED | Findings exist, but no high-severity finding was detected. |
| CHANGES REQUIRED | At least one high-severity finding was detected. |

The summary also includes:
- Total findings.
- High, Medium, and Low severity counts.
- Security and code quality assessments.
- Prioritized remediation roadmap.
- Individual issue descriptions and recommendations.

### 3.7 RAG-Based Conversational Code Assistant

The platform includes a conversational assistant powered by Retrieval-Augmented Generation.

It uses:
- Sentence Transformers for text embeddings.
- ChromaDB as the vector database.
- Relevant secure coding documents for retrieval.
- Groq API for AI-generated responses.

Features include:
- Answers secure coding questions.
- Retrieves relevant knowledge-base information.
- Uses submitted code and review findings as context.
- Supports filename and review-summary context.
- Maintains conversation history for follow-up questions.

### 3.8 PDF Code Review Reports

The platform generates downloadable PDF reports using ReportLab.

Each report includes:

- Project information.
- Source filename and programming language.
- Review decision.
- Total findings and code health score.
- Severity breakdown.
- Security vulnerability findings.
- Code quality findings.
- Remediation recommendations.
- Suggested corrected-code examples.
- Prioritized remediation roadmap.
- Report notes and limitations.

## 4. System Architecture

The application follows a modular multi-agent architecture.

### Main Components

| Component | Responsibility |
|---|---|
| Streamlit Frontend | Provides the interactive code inspection workspace. |
| FastAPI Backend | Handles API requests, validation, and application workflows. |
| Code Analysis Agent | Detects potential code quality issues. |
| Security Vulnerability Agent | Detects potential security vulnerabilities. |
| Orchestrator | Coordinates agents and combines analysis results. |
| Remediation Agent | Generates vulnerability-specific recommendations. |
| PR Summary Agent | Generates review decisions and prioritized summaries. |
| AI Repair Agent | Supports AI-assisted code repair. |
| RAG Assistant | Retrieves secure coding knowledge and generates contextual answers. |
| PDF Report Generator | Creates downloadable review reports. |

### Code Review Workflow

```text
          Source Code
               |
               v
       FastAPI Backend
               |
               v
      Input Validation
               |
               v
          Orchestrator
               |
        +------+------+
        |             |
        v             v
  Code Analysis   Security
      Agent       Vulnerability
                      Agent
        |             |
        +------+------+
               |
               v
       Combined Findings
               |
        +------+------+
        |             |
        v             v
   Remediation    PR Summary
      Agent         Agent
        |             |
        +------+------+
               |
               v
       Review Results
               |
        +------+------+
        |             |
        v             v
   Streamlit UI    PDF Report
```

The conversational assistant operates through a separate RAG workflow using the secure coding knowledge base and available review context.

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, Java |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI/LLM | Groq API |
| Embedding Model | Sentence Transformers |
| Vector Database | ChromaDB |
| RAG | Retrieval-Augmented Generation |
| PDF Generation | ReportLab |
| Code Analysis | Python AST and heuristic source-code analysis |
| Java Validation | Java Compiler (`javac`) |
| Testing | Pytest |
| Version Control | Git and GitHub |

## 6. Project Structure

```text
ai-code-review-security-agent/
│
├── backend/
│   ├── agents/
│   │   ├── ai_repair_agent.py
│   │   ├── code_analysis_agent.py
│   │   ├── orchestrator.py
│   │   ├── pr_summary_agent.py
│   │   ├── remediation_agent.py
│   │   └── security_vulnerability_agent.py
│   │
│   ├── rag/
│   │   ├── answer_generator.py
│   │   ├── document_loader.py
│   │   ├── embed_documents.py
│   │   ├── retriever.py
│   │   └── vector_store.py
│   │
│   ├── reports/
│   │   └── pdf_report_generator.py
│   │
│   ├── config.py
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── tests/
│   ├── test_api.py
│   ├── test_assistant.py
│   ├── test_orchestrator.py
│   └── test_security_vulnerability_agent.py
│
├── knowledge_base/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 7. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Java JDK with `javac` configured in PATH.
- Git.
- Groq API key.

### Step 1: Clone the Repository

Replace `YOUR_USERNAME` with your GitHub username.

```bash
git clone https://github.com/YOUR_USERNAME/ai-code-review-security-agent.git

cd ai-code-review-security-agent
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your own valid Groq API key.

**Important:** Never upload `.env` or expose API keys in a public repository.

### Step 5: Start the FastAPI Backend

```bash
uvicorn backend.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### Step 6: Start the Streamlit Frontend

Open another terminal and activate the virtual environment.

```bash
cd ai-code-review-security-agent

source venv/bin/activate

python -m streamlit run frontend/app.py
```

Frontend URL:

`http://localhost:8501`

## 8. API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend health. |
| POST | `/api/submit-code` | Submits source code for analysis. |
| POST | `/api/upload-file` | Uploads Python or Java source files. |
| POST | `/api/assistant/ask` | Sends questions to the conversational assistant. |
| POST | `/api/fix-code` | Requests AI-assisted code repair. |
| POST | `/api/generate-report` | Generates a downloadable PDF report. |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## 9. Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

### Current Test Coverage

The current automated test suite contains **31 tests**.

| Test Module | Number of Tests | Coverage |
|---|---:|---|
| `test_security_vulnerability_agent.py` | 8 | Python and Java security detection. |
| `test_orchestrator.py` | 6 | Multi-agent orchestration and review results. |
| `test_api.py` | 10 | Backend endpoints, validation, PDF generation, and repair. |
| `test_assistant.py` | 7 | Assistant context, conversation history, and API integration. |
| **Total** | **31** | |

Latest recorded test result: **31 passed**.

## 10. Limitations

- Security detection relies on static and heuristic checks and is not exhaustive.
- Some detected issues may be false positives.
- Some vulnerabilities may not be detected.
- Java source analysis uses heuristic checks and is not a complete Java static analysis engine.
- Java compilation validation requires a compatible JDK.
- AI-generated remediation examples may require modification before use.
- Some findings require manual review when a dedicated remediation template is unavailable.
- The RAG assistant's responses depend on retrieved knowledge and the quality of the provided context.
- The platform does not guarantee that submitted code is completely secure.

## 11. Future Enhancements

- Improve vulnerability detection accuracy.
- Expand Java static analysis capabilities.
- Add support for additional programming languages.
- Expand the secure coding knowledge base.
- Improve context-aware automated code repair.
- Integrate GitHub pull request analysis.
- Introduce CI/CD pipeline integration.
- Add more comprehensive security testing and validation.

## 12. Project Outcome

SecureCode AI brings code inspection, security vulnerability detection, remediation recommendations, conversational secure coding assistance, and structured reporting together in a single application.

The project demonstrates the application of Python, Java, multi-agent orchestration, LLM integration, RAG, vector databases, FastAPI, Streamlit, and automated testing to a practical software security problem.

---

**Project Title:** Development of Smart Code Inspection Platform with Vulnerability Detection System

**Application Name:** SecureCode AI

**Internship:** Infosys Springboard

**Development:** Individual Internship Project