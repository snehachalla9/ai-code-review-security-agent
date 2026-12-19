# SecureCode AI – Intelligent Code Review & Security Analysis Agent

\<p align="center">
&#x20; \<strong>Development of Smart Code Inspection Platform with Vulnerability Detection System\</strong>
\</p>

\<p align="center">   An Individual Internship Project developed under \<strong>Infosys Springboard\</strong> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.10%2B-blue](https://img.shields.io/badge/Python-3.10%2B-blue)" alt="Python">   \<img src="[https://img.shields.io/badge/Java-Supported-orange](https://img.shields.io/badge/Java-Supported-orange)" alt="Java">   \<img src="[https://img.shields.io/badge/Backend-FastAPI-009688](https://img.shields.io/badge/Backend-FastAPI-009688)" alt="FastAPI">   \<img src="[https://img.shields.io/badge/Frontend-Streamlit-FF4B4B](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)" alt="Streamlit">   \<img src="[https://img.shields.io/badge/AI-Groq-purple](https://img.shields.io/badge/AI-Groq-purple)" alt="Groq">   \<img src="[https://img.shields.io/badge/RAG-ChromaDB-green](https://img.shields.io/badge/RAG-ChromaDB-green)" alt="RAG">   \<img src="[https://img.shields.io/badge/Tests-31%20Passed-brightgreen](https://img.shields.io/badge/Tests-31%20Passed-brightgreen)" alt="Tests"> \</p>

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Demo Video](#2-demo-video)
3. [Application Preview](#3-application-preview)
4. [Problem Statement](#4-problem-statement)
5. [Project Objectives](#5-project-objectives)
6. [Key Features](#6-key-features)
7. [System Architecture](#7-system-architecture)
8. [Code Review Workflow](#8-code-review-workflow)
9. [Technology Stack](#9-technology-stack)
10. [Project Structure](#10-project-structure)
11. [Installation and Setup](#11-installation-and-setup)
12. [API Documentation](#12-api-documentation)
13. [Testing and Validation](#13-testing-and-validation)
14. [Limitations](#14-limitations)
15. [Future Enhancements](#15-future-enhancements)
16. [Project Outcome](#16-project-outcome)

---

## 1. Project Overview

**SecureCode AI** is an intelligent code review and security analysis platform that helps developers identify potential security vulnerabilities and code quality problems in their source code.

The application supports **Python and Java** and provides a unified workspace where developers can write or upload source files, review potential issues, understand security risks, and explore recommendations for improving their code.

Instead of relying on a single analysis component, SecureCode AI uses a modular multi-agent architecture. Specialized agents perform code quality analysis and security vulnerability detection, while an orchestrator coordinates their execution and combines their findings into a unified review.

The platform also integrates AI-assisted remediation, a Retrieval-Augmented Generation (RAG) conversational assistant, and PDF report generation.

### What SecureCode AI provides

- Python and Java source code inspection.
- Automated code quality analysis.
- Security vulnerability detection.
- Severity-based issue classification.
- Concurrent multi-agent code review.
- Remediation recommendations.
- AI-assisted code repair.
- Context-aware secure coding assistance.
- Downloadable PDF code review reports.

## 2. Demo Video

Watch the complete SecureCode AI application demonstration:

[**▶ Watch SecureCode AI – Project Demo**](https://drive.google.com/file/d/19koVJu9XlU01dV_Hz2gQMsZJiXHiiP1E/view?usp=sharing)

The demonstration covers the application interface, code submission, analysis workflow, review results, AI-assisted capabilities, and report generation.

## 3. Application Preview

### SecureCode AI – Code Review Workspace

The application provides a dark-themed workspace for source code inspection.



**Dashboard capabilities:**

- Upload Python or Java source files.
- Create a new empty source file.
- Select the programming language.
- Edit source code in the workspace.
- Submit code for review.
- Check backend connection status.
- Clear previous review results.

**File upload limit:** 1 MB per file.

> Screenshot setup: Save your actual dashboard screenshot as `docs/images/securecode-dashboard.png` in the repository. Create the folders if they do not exist. The image above is a repository-relative path, so add the screenshot to GitHub for it to display.

## 4. Problem Statement

Code review is an important part of software development, but identifying security weaknesses and maintainability problems requires careful inspection and technical knowledge.

Developers may encounter several challenges:

- Security vulnerabilities can remain hidden in source code.
- Manually reviewing large code sections can be time-consuming.
- Different types of code issues require different analysis approaches.
- Understanding the impact and severity of a finding can be difficult.
- Developers need practical recommendations to correct identified problems.
- Review findings are often scattered across different tools and reports.

### Proposed Solution

SecureCode AI addresses these challenges through a centralized code inspection platform.

It combines static and heuristic source-code checks with specialized analysis agents and AI-assisted capabilities.

The application aims to help developers understand potential problems, prioritize findings, and improve code quality through actionable recommendations.

## 5. Project Objectives

- Build an intelligent source code inspection platform.
- Support Python and Java source code analysis.
- Detect potential security vulnerabilities.
- Identify code quality and maintainability issues.
- Classify findings according to severity.
- Coordinate specialized analysis agents.
- Provide remediation guidance for detected issues.
- Integrate a conversational assistant using RAG.
- Generate structured PDF code review reports.
- Provide an interactive frontend for code inspection.

## 6. Key Features

### 6.1 Multi-Language Code Inspection

SecureCode AI supports Python and Java source files.

Users can upload a source file or work with code in the source editor.

**Capabilities include:**

- Python and Java language selection.
- Source file upload.
- Source code editing.
- Language-specific inspection.
- Python syntax validation.
- Java compilation validation using `javac`.
- Code quality checks.
- Line-level issue reporting where available.

The current application supports a maximum file upload size of 1 MB per file.

### 6.2 Security Vulnerability Detection

The Security Vulnerability Agent identifies potentially insecure coding patterns.

The implemented detection areas include:

| Vulnerability              | What it checks                                                |
| -------------------------- | ------------------------------------------------------------- |
| Hardcoded Secrets          | Passwords, API keys, and credentials embedded in source code. |
| SQL Injection              | Potentially unsafe dynamic SQL construction.                  |
| Unsafe Dynamic Execution   | Dangerous usage patterns involving `eval()` and `exec()`.     |
| Command Injection          | Potentially unsafe command execution patterns.                |
| Weak Cryptographic Hashing | Insecure hashing algorithms such as MD5 and SHA1.             |
| Insecure Random Generation | Potentially unsafe random number generation.                  |
| Unsafe Deserialization     | Potentially unsafe object deserialization patterns.           |
| Insecure TLS Validation    | Potentially unsafe TLS certificate validation.                |

Findings are presented with information such as issue descriptions, severity, and relevant source locations where available.

### 6.3 Code Quality Analysis

The Code Analysis Agent inspects source code for potential maintainability and quality problems.

Examples include:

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
- Long Java methods.

These checks help developers identify code that may be difficult to understand, maintain, or extend.

### 6.4 Multi-Agent Code Review Orchestration

SecureCode AI uses a modular multi-agent architecture.

The Orchestrator coordinates two primary analysis agents:

**Code Analysis Agent**

- Examines code quality.
- Identifies maintainability concerns.
- Reports potential structural problems.

**Security Vulnerability Agent**

- Examines potentially insecure coding patterns.
- Detects supported vulnerability categories.
- Reports security-related findings.

Both analysis tasks are executed concurrently through the orchestrator. Their findings are combined for subsequent review processing.

### 6.5 Severity Classification

Detected findings are organized according to severity:

| Severity | Purpose                                                             |
| -------- | ------------------------------------------------------------------- |
| High     | Highlights serious potential problems requiring priority attention. |
| Medium   | Identifies issues that should be reviewed and addressed.            |
| Low      | Highlights lower-priority improvements and concerns.                |

The severity classification helps developers prioritize their remediation work.

### 6.6 Remediation Recommendations

The Remediation Agent processes detected findings and provides guidance for addressing them.

**Capabilities include:**

- Issue-specific explanations.
- Recommended remediation approaches.
- Corrected-code templates where available.
- Language-specific guidance.
- Manual review indicators when an automatic remediation template is unavailable.

The objective is not only to identify problems, but also to help developers understand how to address them.

### 6.7 Intelligent Pull Request Summary

The PR Summary Agent generates a consolidated review summary.

It organizes the analysis into an overall review decision.

| Review Status    | Meaning                                                    |
| ---------------- | ---------------------------------------------------------- |
| APPROVED         | No findings were detected.                                 |
| REVIEW REQUIRED  | Findings exist, but no high-severity finding was detected. |
| CHANGES REQUIRED | At least one high-severity finding was detected.           |

The summary can include:

- Total findings.
- Severity distribution.
- Security findings.
- Code quality findings.
- Overall review decision.
- Remediation priorities.
- Individual issue descriptions and recommendations.

### 6.8 AI-Assisted Code Repair

The platform includes an AI Repair Agent to support AI-assisted code repair.

It is intended to help developers work with problematic source code and explore possible improvements.

AI-generated corrections should always be reviewed, tested, and validated before being used in production code.

### 6.9 RAG-Based Conversational Code Assistant

SecureCode AI includes a conversational assistant built using Retrieval-Augmented Generation.

Rather than depending entirely on an LLM's general knowledge, the RAG workflow retrieves relevant information from a secure coding knowledge base and uses it to support response generation.

**RAG components:**

| Component             | Responsibility                                      |
| --------------------- | --------------------------------------------------- |
| Document Loader       | Loads secure coding reference documents.            |
| Sentence Transformers | Converts text into vector embeddings.               |
| ChromaDB              | Stores and retrieves relevant document chunks.      |
| Retriever             | Finds relevant knowledge for a user query.          |
| Groq API              | Generates AI responses using the available context. |

**Assistant capabilities:**

- Answers secure coding questions.
- Retrieves relevant knowledge-base information.
- Explains common security vulnerabilities.
- Provides secure coding guidance.
- Uses available code review context.
- Supports conversational follow-up questions.

### 6.10 PDF Code Review Report Generation

SecureCode AI generates downloadable PDF reports using ReportLab.

The reports organize the analysis results into a structured document.

Report information can include:

- Project and source file information.
- Programming language.
- Review decision.
- Total detected findings.
- Code health information.
- Severity distribution.
- Security vulnerability details.
- Code quality findings.
- Remediation recommendations.
- Corrected-code examples where available.
- Prioritized remediation roadmap.
- Report notes and limitations.

This makes it easier to retain, review, and share code inspection results.

## 7. System Architecture

SecureCode AI follows a modular architecture with separate responsibilities for frontend interaction, backend processing, code analysis, security inspection, remediation, AI assistance, and reporting.

### Main Components

| Component                    | Responsibility                                             |
| ---------------------------- | ---------------------------------------------------------- |
| Streamlit Frontend           | Provides the interactive code review workspace.            |
| FastAPI Backend              | Handles API requests and application processing.           |
| Code Analysis Agent          | Detects potential code quality issues.                     |
| Security Vulnerability Agent | Detects potential security vulnerabilities.                |
| Orchestrator                 | Coordinates analysis agents and combines findings.         |
| Remediation Agent            | Provides recommendations for detected issues.              |
| PR Summary Agent             | Generates consolidated review summaries.                   |
| AI Repair Agent              | Supports AI-assisted code repair.                          |
| RAG Assistant                | Retrieves secure coding knowledge and generates responses. |
| PDF Report Generator         | Creates downloadable code review reports.                  |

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

The RAG assistant is a separate knowledge-retrieval workflow that can use available code review context.

## 8. Code Review Workflow

The main code review process follows these stages:

1. **Code submission:** The developer uploads a Python or Java file or enters code in the editor.
2. **Input validation:** The backend validates the submitted source code and supported language.
3. **Orchestration:** The request is passed to the Orchestrator.
4. **Parallel analysis:** The Code Analysis Agent and Security Vulnerability Agent inspect the code concurrently.
5. **Finding aggregation:** The Orchestrator combines the results.
6. **Remediation:** The Remediation Agent provides recommendations for detected issues.
7. **Review summary:** The PR Summary Agent generates the consolidated review decision.
8. **Result presentation:** The findings and review information are presented in the Streamlit workspace.
9. **Report generation:** The application can generate a downloadable PDF report.

### Simplified Workflow

```text
Developer submits source code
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
       +-----+-----+
       |           |
       v           v
  Code Quality  Security
    Analysis    Analysis
       |           |
       +-----+-----+
             |
             v
     Combined Findings
             |
       +-----+------+
       |            |
       v            v
  Remediation   PR Summary
       |            |
       +-----+------+
             |
             v
      Review Results
             |
       +-----+------+
       |            |
       v            v
    Dashboard    PDF Report
```

## 9. Technology Stack

| Technology                     | Usage in the Project                            |
| ------------------------------ | ----------------------------------------------- |
| Python                         | Backend development and analysis logic.         |
| Java                           | Supported source code analysis and validation.  |
| Streamlit                      | Interactive frontend and source code workspace. |
| FastAPI                        | Backend API development.                        |
| Uvicorn                        | ASGI application server.                        |
| Groq                           | LLM integration for AI-assisted functionality.  |
| Sentence Transformers          | Text embedding generation for RAG.              |
| ChromaDB                       | Vector storage and similarity-based retrieval.  |
| Retrieval-Augmented Generation | Context-based conversational assistance.        |
| ReportLab                      | PDF report generation.                          |
| Python AST                     | Python source-code structural analysis.         |
| `javac`                        | Java compilation validation.                    |
| Pytest                         | Automated testing.                              |
| Git and GitHub                 | Version control and project hosting.            |

## 10. Project Structure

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
│       └── securecode-dashboard.png
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 11. Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later.
- Java JDK with `javac` available in PATH.
- Git.
- A valid Groq API key.

### Step 1: Clone the Repository

```bash
git clone https://github.com/snehachalla9/ai-code-review-security-agent.git

cd ai-code-review-security-agent
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the virtual environment.

**Linux/macOS:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace `your_groq_api_key` with your own API key.

**Important:** Never commit your `.env` file or expose your API key in a public repository.

### Step 5: Start the FastAPI Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend address:

```text
http://127.0.0.1:8000
```

### Step 6: Start the Streamlit Frontend

Open another terminal.

Navigate to the project directory and activate the virtual environment.

```bash
cd ~/Music/Projects/ai-code-review-security-agent

source venv/bin/activate
```

Start the frontend:

```bash
python -m streamlit run frontend/app.py --server.port 8501
```

Open the application:

```text
http://localhost:8501
```

### Step 7: Access API Documentation

FastAPI provides interactive API documentation.

```text
http://127.0.0.1:8000/docs
```

Use this page to inspect and test the available API endpoints.

## 12. API Documentation

The backend exposes the following application endpoints:

| Method | Endpoint               | Purpose                                           |
| ------ | ---------------------- | ------------------------------------------------- |
| GET    | `/health`              | Checks backend health and availability.           |
| POST   | `/api/submit-code`     | Submits source code for analysis.                 |
| POST   | `/api/upload-file`     | Uploads a Python or Java source file.             |
| POST   | `/api/assistant/ask`   | Sends a question to the conversational assistant. |
| POST   | `/api/fix-code`        | Requests AI-assisted code repair.                 |
| POST   | `/api/generate-report` | Generates a downloadable PDF report.              |

**Interactive API documentation:** [Open FastAPI Swagger UI](http://127.0.0.1:8000/docs)

## 13. Testing and Validation

SecureCode AI uses Pytest for automated testing.

Run the test suite:

```bash
python -m pytest -v
```

### Test Results

The latest recorded test run completed with:

\<details> \<summary>\<strong>31 tests passed\</strong>\</summary>

| Test Module                            |  Tests | Coverage                                   |
| -------------------------------------- | -----: | ------------------------------------------ |
| `test_security_vulnerability_agent.py` |      8 | Security vulnerability detection.          |
| `test_orchestrator.py`                 |      6 | Agent orchestration and review processing. |
| `test_api.py`                          |     10 | API endpoints and backend functionality.   |
| `test_assistant.py`                    |      7 | Conversational assistant functionality.    |
| **Total**                              | **31** | **Automated test suite.**                  |

\</details>

\<details> \<summary>\<strong>Example testing commands\</strong>\</summary>

```bash
# Run all tests
python -m pytest -v

# Run security agent tests
python -m pytest tests/test_security_vulnerability_agent.py -v

# Run orchestrator tests
python -m pytest tests/test_orchestrator.py -v

# Run API tests
python -m pytest tests/test_api.py -v

# Run assistant tests
python -m pytest tests/test_assistant.py -v
```

\</details>

## 14. Limitations

SecureCode AI is an internship project and has the following limitations:

- Security detection is based on implemented static and heuristic checks and is not exhaustive.
- False positives and undetected vulnerabilities are possible.
- Java inspection is not a complete enterprise-grade static analysis engine.
- Java compilation validation requires a compatible JDK.
- AI-generated code corrections require developer review and testing.
- Remediation templates may not cover every detected issue.
- RAG responses depend on the retrieved knowledge and available context.
- The application does not guarantee that reviewed source code is completely secure.
- The current file upload limit is 1 MB per file.

## 15. Future Enhancements

Potential improvements include:

- Improve vulnerability detection accuracy.
- Expand Java analysis capabilities.
- Support additional programming languages.
- Expand the secure coding knowledge base.
- Improve context-aware AI code repair.
- Add more comprehensive security test cases.
- Integrate GitHub pull request analysis.
- Introduce CI/CD pipeline integration.
- Improve analysis and remediation validation.

## 16. Project Outcome

SecureCode AI demonstrates how code inspection, security analysis, multi-agent orchestration, and generative AI can be combined into a single developer workspace.

The project brings together:

- Python and Java source code inspection.
- Static and heuristic code analysis.
- Security vulnerability detection.
- Concurrent multi-agent processing.
- AI-assisted remediation.
- Retrieval-Augmented Generation.
- Vector database integration.
- FastAPI backend development.
- Streamlit frontend development.
- Automated testing.
- PDF report generation.

The main goal is to help developers move beyond simply identifying code problems by providing explanations, prioritization, and recommendations that support more secure and maintainable software development.

---

\<p align="center">   \<strong>SecureCode AI\</strong> \</p>

\<p align="center">   Development of Smart Code Inspection Platform with Vulnerability Detection System \</p>

\<p align="center">
&#x20; Individual Internship Project · Infosys Springboard
\</p>

\<p align="center">
&#x20; Built using Python, Java, FastAPI, Streamlit, Groq, Sentence Transformers, ChromaDB and ReportLab.
\</p>
