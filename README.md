# 🛡️ SecureCode AI – Intelligent Code Review & Security Analysis Agent

### Development of Smart Code Inspection Platform with Vulnerability Detection System

**An Individual Internship Project | Infosys Springboard**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Java](https://img.shields.io/badge/Java-Supported-orange?logo=openjdk&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-purple)
![RAG](https://img.shields.io/badge/RAG-ChromaDB-green)
![Tests](https://img.shields.io/badge/Tests-31%20Passed-brightgreen)

---

## 🎥 Project Demonstration

Watch the complete SecureCode AI application demonstration:

[▶️ Watch SecureCode AI – Project Demo](https://drive.google.com/file/d/19koVJu9XlU01dV_Hz2gQMsZJiXHiiP1E/view?usp=sharing)

The demonstration showcases the application workspace, source code submission, analysis workflow, review results, AI-assisted capabilities, and PDF report generation.

---

## 📸 Application Preview

### SecureCode AI – Code Review Workspace

![SecureCode AI Dashboard](docs/images/code.png)

*SecureCode AI dashboard – A unified workspace for Python and Java code inspection, editing, and security analysis.*

**Dashboard Capabilities**

- Upload Python or Java source files.
- Create and edit source code.
- Select the programming language.
- Submit code for automated review.
- View backend connection status.
- Clear previous review results.

**Maximum file upload size:** 1 MB per file.

---

## 📑 Table of Contents

1. [Project Overview](#-1-project-overview)
2. [Problem Statement](#-2-problem-statement)
3. [Project Objectives](#-3-project-objectives)
4. [Solution Overview](#-4-solution-overview)
5. [Key Features](#-5-key-features)
6. [Security Vulnerability Detection](#-6-security-vulnerability-detection)
7. [Code Quality Analysis](#-7-code-quality-analysis)
8. [Multi-Agent Architecture](#-8-multi-agent-architecture)
9. [Code Review Workflow](#-9-code-review-workflow)
10. [RAG-Based Conversational Assistant](#-10-rag-based-conversational-assistant)
11. [AI-Assisted Code Repair](#-11-ai-assisted-code-repair)
12. [PDF Report Generation](#-12-pdf-report-generation)
13. [Technology Stack](#-13-technology-stack)
14. [Project Structure](#-14-project-structure)
15. [Installation and Setup](#-15-installation-and-setup)
16. [API Documentation](#-16-api-documentation)
17. [Testing and Validation](#-17-testing-and-validation)
18. [Limitations](#-18-limitations)
19. [Future Enhancements](#-19-future-enhancements)
20. [Project Outcome](#-20-project-outcome)

---

## 🚀 1. Project Overview

**SecureCode AI** is an intelligent code review and security analysis platform developed to help developers identify potential security vulnerabilities, detect code quality issues, and improve the maintainability of their source code.

The platform supports **Python and Java** and provides a unified developer workspace where users can submit source code, inspect potential problems, understand security risks, and explore remediation recommendations.

Traditional code review often requires developers to manually inspect source code for different types of security and maintainability problems. SecureCode AI addresses this challenge by combining automated source-code analysis with specialized analysis agents and AI-assisted capabilities.

The system follows a modular **multi-agent architecture** in which dedicated agents handle different code inspection responsibilities. An orchestrator coordinates the analysis agents, combines their findings, and passes the results to subsequent review components.

The application also integrates Retrieval-Augmented Generation (RAG) for secure coding assistance, AI-assisted code repair, and structured PDF report generation.

### What the Platform Provides

- Multi-language source code inspection.
- Automated security vulnerability detection.
- Code quality and maintainability analysis.
- Severity-based issue classification.
- Concurrent multi-agent code review.
- Consolidated review summaries.
- Remediation recommendations.
- AI-assisted code repair.
- RAG-based conversational secure coding assistance.
- Downloadable PDF reports.

---

## 🎯 2. Problem Statement

Software applications can contain security vulnerabilities and code quality problems that are difficult to identify through manual inspection alone.

Developers may face several challenges:

- Hardcoded credentials and insecure coding patterns can remain unnoticed.
- SQL injection and command injection risks may be introduced during development.
- Poor code structure can make applications difficult to maintain.
- Reviewing source code manually can be time-consuming.
- Different security and quality problems require different analysis techniques.
- Understanding the impact and severity of a finding can be difficult.
- Developers need practical recommendations to correct identified problems.
- Review results need to be organized in a form that developers can understand and share.

### Proposed Solution

SecureCode AI provides a centralized code inspection workspace that combines static and heuristic source-code analysis, specialized analysis agents, and generative AI capabilities.

It helps developers:

1. Submit Python or Java source code.
2. Identify potential security and code quality problems.
3. Understand the severity and impact of findings.
4. Receive recommendations for improving problematic code.
5. Explore secure coding information through a conversational assistant.
6. Generate structured PDF code review reports.

The objective is to make code inspection more organized, understandable, and actionable.

---

## 🎯 3. Project Objectives

- Develop an intelligent source code inspection platform.
- Support Python and Java source code analysis.
- Detect common security vulnerabilities.
- Identify code quality and maintainability issues.
- Classify detected findings by severity.
- Implement concurrent multi-agent code review.
- Provide issue-specific remediation recommendations.
- Integrate an AI-assisted code repair component.
- Build a RAG-based conversational secure coding assistant.
- Generate downloadable PDF code review reports.
- Develop an interactive frontend and backend API.

---

## 💡 4. Solution Overview

SecureCode AI brings different code inspection capabilities together in a single application.

### High-Level Application Flow

| Stage | Component | Responsibility |
|---|---|---|
| 1 | Streamlit Workspace | Accepts source code from the developer. |
| 2 | FastAPI Backend | Receives and processes application requests. |
| 3 | Input Validation | Validates source code and supported language. |
| 4 | Code Review Orchestrator | Coordinates the analysis workflow. |
| 5 | Code Analysis Agent | Inspects code quality and maintainability. |
| 6 | Security Vulnerability Agent | Inspects potentially insecure coding patterns. |
| 7 | Remediation Agent | Provides recommendations for detected issues. |
| 8 | PR Summary Agent | Generates a consolidated review summary. |
| 9 | AI Repair Agent | Supports AI-assisted code correction. |
| 10 | Report Generator | Generates downloadable PDF reports. |

The conversational assistant uses a separate RAG workflow to retrieve relevant secure coding knowledge and generate responses using the available context.

---

## ✨ 5. Key Features

### 5.1 Multi-Language Code Inspection

SecureCode AI supports source code inspection for:

- Python
- Java

Users can submit source code through the editor or upload a supported source file.

**Capabilities:**

- Programming language selection.
- Python and Java file upload.
- Source code editing.
- Language-specific inspection.
- Python syntax validation.
- Java compilation validation using `javac`.
- Code quality checks.
- Security vulnerability checks.
- Source-level findings and recommendations where available.

### 5.2 Automated Security Analysis

The Security Vulnerability Agent examines source code for potentially insecure coding patterns.

It identifies supported vulnerability categories and provides findings that developers can investigate and address.

### 5.3 Automated Code Quality Analysis

The Code Analysis Agent identifies potential maintainability and structural problems.

It helps developers understand areas of code that may require improvement.

### 5.4 Concurrent Multi-Agent Processing

The Orchestrator coordinates the Code Analysis Agent and Security Vulnerability Agent concurrently.

This separates security inspection from code quality inspection and combines their results into a unified review.

### 5.5 Severity-Based Findings

Findings are organized into High, Medium, and Low severity categories to help developers prioritize remediation.

### 5.6 Remediation Guidance

The Remediation Agent provides explanations and recommendations for detected issues, including corrected-code templates where available.

### 5.7 Intelligent Review Summary

The PR Summary Agent consolidates findings and produces an overall review decision.

### 5.8 AI-Assisted Code Repair

The AI Repair Agent supports AI-assisted code correction and helps developers explore possible improvements.

### 5.9 Conversational Secure Coding Assistant

The RAG-based assistant retrieves relevant secure coding information and uses an LLM to generate responses.

### 5.10 PDF Report Generation

The application generates downloadable PDF reports containing organized code review information, findings, severity details, and recommendations.

---

## 🔐 6. Security Vulnerability Detection

The Security Vulnerability Agent identifies potentially insecure coding patterns in supported source code.

### Implemented Detection Areas

| Vulnerability | Description |
|---|---|
| Hardcoded Secrets | Identifies passwords, API keys, and credentials embedded in source code. |
| SQL Injection | Detects potentially unsafe dynamic SQL construction. |
| Unsafe Dynamic Execution | Identifies potentially dangerous `eval()` and `exec()` usage. |
| Command Injection | Detects potentially unsafe command execution patterns. |
| Weak Cryptographic Hashing | Identifies insecure hashing algorithms such as MD5 and SHA1. |
| Insecure Random Generation | Identifies potentially unsafe random number generation. |
| Unsafe Deserialization | Detects potentially unsafe object deserialization patterns. |
| Insecure TLS Validation | Identifies potentially unsafe TLS certificate validation patterns. |

Findings are presented with issue descriptions, severity, and relevant source locations where available.

### Example: SQL Injection

**Potentially vulnerable Python code:**

```python
import sqlite3

def get_user(username):
    connection = sqlite3.connect("users.db")
    cursor = connection.cursor()

    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)

    return cursor.fetchall()
```

The query is constructed by directly concatenating user-controlled input into an SQL statement. This can introduce SQL injection risks.

**Safer approach:**

```python
import sqlite3

def get_user(username):
    with sqlite3.connect("users.db") as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        return cursor.fetchall()
```

Parameterized queries separate SQL instructions from user-provided values.

*This is an illustrative secure coding example, not a claim that the application automatically transforms every SQL injection finding into this exact correction.*

---

## 🧹 7. Code Quality Analysis

The Code Analysis Agent inspects source code for potential maintainability and structural problems.

### Python Analysis Examples

- Missing function documentation.
- Long functions.
- Excessive function parameters.
- Unused parameters.
- Mutable default arguments.
- High cyclomatic complexity.
- Deeply nested code.
- Unreachable code.
- Potentially unclosed SQLite connections.

### Java Analysis Examples

- Long methods.
- Empty exception handling.
- Potential maintainability problems.
- Supported language-specific code quality concerns.

### Why Code Quality Analysis Matters

Security is not the only factor that affects software quality.

Poorly structured code can become difficult to understand, debug, test, and maintain.

By combining quality analysis with security inspection, SecureCode AI provides a broader view of potential source-code problems.

---

## 🏗️ 8. Multi-Agent Architecture

SecureCode AI follows a modular multi-agent architecture in which each agent has a specific responsibility.

### Main Agents and Their Responsibilities

| Agent | Responsibility |
|---|---|
| Code Analysis Agent | Examines code quality and maintainability. |
| Security Vulnerability Agent | Identifies potentially insecure coding patterns. |
| Orchestrator | Coordinates analysis agents and aggregates their findings. |
| Remediation Agent | Provides issue-specific remediation recommendations. |
| PR Summary Agent | Generates a consolidated review summary and decision. |
| AI Repair Agent | Supports AI-assisted source-code repair. |

### Architecture Diagram

```mermaid
flowchart TD
    A[Developer] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[Input Validation]
    D --> E[Code Review Orchestrator]

    E --> F[Code Analysis Agent]
    E --> G[Security Vulnerability Agent]

    F --> H[Combined Findings]
    G --> H

    H --> I[Remediation Agent]
    H --> J[PR Summary Agent]
    H --> K[AI Repair Agent]

    I --> L[Review Results]
    J --> L
    K --> L

    L --> B
    L --> M[PDF Report Generator]

    N[Secure Coding Documents] --> O[Document Loader]
    O --> P[Sentence Transformers]
    P --> Q[ChromaDB Vector Database]

    R[User Question and Available Review Context] --> S[RAG Retriever]
    Q --> S
    S --> T[Groq LLM]
    T --> U[Assistant Response]
    U --> B
```

### Architecture Explanation

**1. Frontend Layer**

The Streamlit frontend provides the developer workspace for source code submission, editing, and review interaction.

**2. Backend Layer**

The FastAPI backend receives application requests, validates inputs, and coordinates the required processing components.

**3. Analysis Layer**

The Orchestrator coordinates the Code Analysis Agent and Security Vulnerability Agent concurrently.

**4. Review Processing Layer**

The findings are aggregated and passed to remediation and summary components.

**5. AI Assistance Layer**

The AI Repair Agent supports AI-assisted corrections. The RAG assistant retrieves relevant secure coding knowledge and generates responses.

**6. Reporting Layer**

The PDF Report Generator organizes review results into a downloadable document.

---

## 🔄 9. Code Review Workflow

The main code review process follows these stages:

### Step 1 – Source Code Submission

The developer uploads a Python or Java file or enters source code in the workspace editor.

### Step 2 – Input Validation

The backend validates the submitted code and supported programming language.

### Step 3 – Orchestration

The validated source code is passed to the Code Review Orchestrator.

### Step 4 – Parallel Analysis

The Orchestrator coordinates two analysis tasks:

- Code quality inspection.
- Security vulnerability inspection.

### Step 5 – Finding Aggregation

The results from both analysis agents are combined into a unified set of findings.

### Step 6 – Remediation

The Remediation Agent processes the findings and provides recommendations.

### Step 7 – Review Summary

The PR Summary Agent organizes the results and generates the overall review decision.

### Step 8 – Result Presentation

The application presents the review information in the Streamlit workspace.

### Step 9 – Report Generation

The developer can generate a downloadable PDF report containing the review information.

### Review Decision Logic

| Status | Meaning |
|---|---|
| APPROVED | No findings were detected. |
| REVIEW REQUIRED | Findings exist, but no high-severity finding was detected. |
| CHANGES REQUIRED | At least one high-severity finding was detected. |

These statuses represent the project's implemented review decision rules.

---

## 🤖 10. RAG-Based Conversational Assistant

SecureCode AI integrates a conversational assistant using **Retrieval-Augmented Generation (RAG)**.

RAG combines information retrieval with LLM-based response generation.

Instead of depending entirely on the model's general knowledge, the assistant retrieves relevant information from a secure coding knowledge base and uses it as additional context when generating answers.

### RAG Architecture

```mermaid
flowchart TD
    A[Secure Coding Documents] --> B[Document Loader]
    B --> C[Text Processing and Chunking]
    C --> D[Sentence Transformer Embeddings]
    D --> E[ChromaDB Vector Database]

    F[User Question] --> G[Retriever]
    E --> G

    G --> H[Relevant Context]
    F --> I[Context and Question]
    H --> I

    I --> J[Groq LLM]
    J --> K[Generated Answer]
    K --> L[Conversational Assistant]
```

### RAG Components

| Component | Technology | Responsibility |
|---|---|---|
| Document Processing | Python | Loads and processes secure coding documents. |
| Text Embeddings | Sentence Transformers | Converts text into vector representations. |
| Vector Database | ChromaDB | Stores and retrieves document embeddings. |
| Retriever | Custom retrieval component | Finds relevant knowledge for a user query. |
| LLM Integration | Groq API | Generates responses using the available context. |

### RAG Workflow

1. Secure coding documents are loaded into the knowledge base.
2. Documents are divided into smaller text chunks.
3. Sentence Transformers generates embeddings for the chunks.
4. Embeddings are stored in ChromaDB.
5. A user submits a question.
6. The retriever searches for relevant knowledge.
7. Retrieved context is provided to the LLM.
8. The assistant generates a response using the available context.

### Assistant Capabilities

- Answers secure coding questions.
- Explains common vulnerabilities.
- Retrieves relevant knowledge-base information.
- Provides secure coding recommendations.
- Uses available code review context.
- Supports conversational follow-up questions.

### Technologies

- Sentence Transformers
- ChromaDB
- Groq API
- Retrieval-Augmented Generation

---

## 🛠️ 11. AI-Assisted Code Repair

SecureCode AI includes an AI Repair Agent to support code correction.

The repair component is intended to help developers explore possible improvements to problematic source code.

### Repair Workflow

1. Source code or a detected issue is provided to the repair component.
2. Relevant information is processed.
3. AI-assisted correction is requested.
4. A suggested correction is returned when available.
5. The developer can inspect and validate the proposed result.

### Important Consideration

AI-generated code is not guaranteed to be correct or secure.

Developers should review, test, and validate suggested corrections before using them in production applications.

---

## 📄 12. PDF Report Generation

SecureCode AI provides downloadable PDF code review reports using **ReportLab**.

The purpose of report generation is to convert code inspection results into an organized document that developers can retain and review.

### Report Information

Reports can include:

- Project information.
- Source filename.
- Programming language.
- Review decision.
- Total findings.
- Code health information.
- Severity distribution.
- Security vulnerability details.
- Code quality findings.
- Issue descriptions.
- Remediation recommendations.
- Corrected-code examples where available.
- Prioritized remediation roadmap.
- Report notes and limitations.

### Report Generation Flow

```text
Code Review Results
        |
        v
Report Data Preparation
        |
        v
PDF Report Generator
        |
        v
ReportLab Document Creation
        |
        v
Downloadable PDF Report
```

The generated report makes it easier to retain, inspect, and share code review results.

---

## 💻 13. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development and analysis logic. |
| Java | Supported source-code analysis and validation. |
| Streamlit | Interactive frontend and developer workspace. |
| FastAPI | Backend API development. |
| Uvicorn | ASGI application server. |
| Groq | LLM integration for AI-assisted functionality. |
| Sentence Transformers | Text embedding generation. |
| ChromaDB | Vector storage and similarity-based retrieval. |
| RAG | Context-based conversational assistance. |
| ReportLab | PDF report generation. |
| Python AST | Python source-code structural analysis. |
| `javac` | Java compilation validation. |
| Pytest | Automated testing. |
| Git | Version control. |
| GitHub | Repository hosting and project management. |

---

## 📂 14. Project Structure

```text
ai-code-review-security-agent/
│
├── backend/
│   │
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
├── docs/
│   └── images/
│       └── code.png
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ 15. Installation and Setup

Follow these instructions to run SecureCode AI locally.

### Prerequisites

Install the following before starting:

- Python 3.10 or later.
- Java JDK with `javac` available in PATH.
- Git.
- A valid Groq API key.

### Step 1 – Clone the Repository

```bash
git clone https://github.com/snehachalla9/ai-code-review-security-agent.git

cd ai-code-review-security-agent
```

### Step 2 – Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the environment.

**Linux/macOS:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### Step 3 – Install Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4 – Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Groq configuration:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace `your_groq_api_key` with your actual API key.

**Security note:** Never upload your `.env` file or expose your API key in a public repository.

### Step 5 – Start the FastAPI Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

### Step 6 – Start the Streamlit Frontend

Open a second terminal.

Navigate to the project directory and activate the virtual environment.

```bash
cd ai-code-review-security-agent

source venv/bin/activate
```

Run the frontend:

```bash
python -m streamlit run frontend/app.py --server.port 8501
```

Open the application in your browser:

```text
http://localhost:8501
```

### Step 7 – Open API Documentation

FastAPI provides interactive API documentation through Swagger UI.

```text
http://127.0.0.1:8000/docs
```

You can inspect and test the available API endpoints from this interface.

---

## 🔌 16. API Documentation

The backend exposes the following application endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Checks backend health and availability. |
| POST | `/api/submit-code` | Submits source code for analysis. |
| POST | `/api/upload-file` | Uploads a Python or Java source file. |
| POST | `/api/assistant/ask` | Sends a question to the conversational assistant. |
| POST | `/api/fix-code` | Requests AI-assisted code repair. |
| POST | `/api/generate-report` | Generates a downloadable PDF report. |

### Interactive API Testing

Start the backend and open:

[Open FastAPI Swagger Documentation](http://127.0.0.1:8000/docs)

The Swagger interface allows developers to inspect endpoint definitions and send API requests.

---

## 🧪 17. Testing and Validation

SecureCode AI uses **Pytest** for automated testing.

The test suite covers important application components, including security vulnerability detection, orchestration, API functionality, and assistant functionality.

### Run the Complete Test Suite

```bash
python -m pytest -v
```

### Latest Recorded Test Result

![Tests](https://img.shields.io/badge/Result-31%20Passed-brightgreen)

**31 tests passed.**

| Test Module | Tests | Testing Area |
|---|---:|---|
| `test_security_vulnerability_agent.py` | 8 | Security vulnerability detection. |
| `test_orchestrator.py` | 6 | Agent orchestration and review processing. |
| `test_api.py` | 10 | API endpoints and backend functionality. |
| `test_assistant.py` | 7 | Conversational assistant functionality. |
| **Total** | **31** | **Automated test suite.** |

### Run Individual Test Modules

**Security Agent Tests**

```bash
python -m pytest tests/test_security_vulnerability_agent.py -v
```

**Orchestrator Tests**

```bash
python -m pytest tests/test_orchestrator.py -v
```

**API Tests**

```bash
python -m pytest tests/test_api.py -v
```

**Assistant Tests**

```bash
python -m pytest tests/test_assistant.py -v
```

---

## ⚠️ 18. Limitations

SecureCode AI is an internship project and has the following limitations:

- Security detection is based on implemented static and heuristic checks and is not exhaustive.
- False positives and undetected vulnerabilities are possible.
- Java inspection is not a complete enterprise-grade static analysis engine.
- Java compilation validation requires a compatible JDK.
- AI-generated code corrections require developer review and testing.
- Remediation templates may not cover every detected issue.
- RAG responses depend on retrieved knowledge and available context.
- The application does not guarantee that reviewed source code is completely secure.
- The current file upload limit is 1 MB per file.

The platform is designed to assist developers during code review, not to replace professional security audits or manual code review.

---

## 🚀 19. Future Enhancements

Potential improvements for future versions include:

- Improve security vulnerability detection accuracy.
- Expand Java source-code analysis capabilities.
- Support additional programming languages.
- Expand the secure coding knowledge base.
- Improve context-aware AI code repair.
- Add more comprehensive security test cases.
- Integrate GitHub pull request analysis.
- Introduce CI/CD pipeline integration.
- Improve remediation validation.
- Expand reporting and analysis capabilities.

---

## 🏆 20. Project Outcome

SecureCode AI demonstrates how automated code inspection, security analysis, multi-agent orchestration, and generative AI can be combined into a single developer workspace.

The project brings together:

- Python and Java source-code inspection.
- Static and heuristic code analysis.
- Security vulnerability detection.
- Concurrent multi-agent processing.
- AI-assisted remediation.
- Retrieval-Augmented Generation.
- Vector database integration.
- FastAPI backend development.
- Streamlit frontend development.
- Automated testing with Pytest.
- PDF report generation.

### Key Learning Areas

This project provided practical experience in:

- Designing modular backend applications.
- Building REST APIs using FastAPI.
- Developing interactive applications using Streamlit.
- Implementing code analysis logic.
- Building multi-agent processing workflows.
- Integrating LLM-based functionality.
- Implementing RAG with embeddings and vector databases.
- Generating structured PDF documents.
- Writing and executing automated tests.
- Managing source code using Git and GitHub.

The overall goal is to help developers move beyond simply identifying code problems by providing explanations, prioritization, and recommendations that support more secure and maintainable software development.

---

<p align="center">

**Developed As**

**Individual Internship Project – Infosys Springboard**

**SecureCode AI – Intelligent Code Review & Security Analysis Agent**

[GitHub Repository](https://github.com/snehachalla9/ai-code-review-security-agent) · [Project Demonstration](https://drive.google.com/file/d/19koVJu9XlU01dV_Hz2gQMsZJiXHiiP1E/view?usp=sharing)

*Built using Python, Java, FastAPI, Streamlit, Groq, Sentence Transformers, ChromaDB and ReportLab.*

</p>
