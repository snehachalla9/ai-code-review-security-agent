# SecureCode AI – Intelligent Code Review & Security Analysis Agent

<p align="center">
  <strong>Development of Smart Code Inspection Platform with Vulnerability Detection System</strong>
</p>

<p align="center">
  An Individual Internship Project developed under <strong>Infosys Springboard</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/Java-Supported-orange" alt="Java">
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688" alt="FastAPI">
  <img src="https://img.shields.io/badge/Frontend-Streamlit-FF4B4B" alt="Streamlit">
  <img src="https://img.shields.io/badge/AI-Groq-purple" alt="Groq">
  <img src="https://img.shields.io/badge/RAG-ChromaDB-green" alt="RAG">
  <img src="https://img.shields.io/badge/Tests-31%20Passed-brightgreen" alt="Tests">
</p>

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

**SecureCode AI** is an intelligent code review and security analysis platform designed to help developers identify potential security vulnerabilities and code quality problems in their source code.

The application supports **Python and Java** and provides a unified workspace where developers can write or upload source files, inspect potential issues, understand security risks, and explore recommendations for improving their code.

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
- RAG-based secure coding assistance.
- Conversational code-related guidance.
- Downloadable PDF code review reports.

## 2. Demo Video

Watch the complete SecureCode AI application demonstration:

<p align="center">
  <a href="https://drive.google.com/file/d/19koVJu9XlU01dV_Hz2gQMsZJiXHiiP1E/view?usp=sharing">
    <strong>▶ Watch SecureCode AI – Project Demonstration</strong>
  </a>
</p>

The demonstration showcases the application workspace, source code submission, analysis workflow, review results, AI-assisted capabilities, and report generation.

## 3. Application Preview

### SecureCode AI – Code Review Workspace

The application provides a dark-themed workspace for Python and Java source code inspection.

![SecureCode AI Dashboard](docs/images/securecode-dashboard.png)

### Dashboard capabilities

- Upload Python or Java source files.
- Create a new empty source file.
- Select the programming language.
- Edit source code in the workspace.
- Submit source code for review.
- Check backend connection status.
- Clear previous review results.

**File upload limit:** 1 MB per file.

## 4. Problem Statement

Code review is an important part of software development. However, identifying security weaknesses and maintainability problems requires careful inspection and technical knowledge.

Developers may encounter several challenges:

- Security vulnerabilities can remain hidden in source code.
- Manually reviewing large code sections can be time-consuming.
- Different types of code issues require different analysis approaches.
- Understanding the impact and severity of a finding can be difficult.
- Developers need practical recommendations to correct identified problems.
- Review findings may be scattered across different tools and reports.

### Proposed Solution

SecureCode AI
