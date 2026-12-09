
class RemediationAgent:
    """
    Remediation Agent for SecureCode AI.

    Generates recommendations, explanations, and secure code examples
    for security vulnerabilities and code quality findings.

    This implementation uses predefined remediation templates.
    It does not automatically modify the submitted source code.
    """

    REMEDIATIONS = {
        "Hardcoded Secret": {
            "recommendation": (
                "Do not store passwords, API keys, or tokens directly "
                "in source code. Use environment variables or a secure "
                "secrets manager. Rotate exposed credentials."
            ),
            "explanation": (
                "Credentials stored in source code can be exposed "
                "through repositories, logs, or application packages."
            ),
            "corrected_code": '''import os

password = os.getenv("DB_PASSWORD")

if not password:
    raise ValueError(
        "DB_PASSWORD environment variable is not configured."
    )
'''
        },

        "Possible SQL Injection": {
            "recommendation": (
                "Use parameterized SQL queries instead of string "
                "formatting or concatenation. Use placeholders supported "
                "by your database driver."
            ),
            "explanation": (
                "Parameterized queries separate SQL instructions "
                "from untrusted user input."
            ),
            "corrected_code": '''import sqlite3

connection = sqlite3.connect("app.db")

query = "SELECT * FROM users WHERE name = ?"
cursor = connection.execute(query, (user_input,))

results = cursor.fetchall()
'''
        },

        "Unsafe Dynamic Code Execution": {
            "recommendation": (
                "Avoid eval() and exec() when processing untrusted input. "
                "Use explicit validation or a dedicated parser. "
                "ast.literal_eval is suitable only for Python literals."
            ),
            "explanation": (
                "Dynamic code execution can allow an attacker to "
                "execute arbitrary operations using application privileges."
            ),
            "corrected_code": '''import ast

# Only for input that must represent a Python literal.
value = ast.literal_eval(user_input)
'''
        },

        "Bare Except": {
            "recommendation": (
                "Catch specific exception types instead of catching "
                "every exception. Handle unexpected failures explicitly."
            ),
            "explanation": (
                "Broad exception handling can hide programming errors "
                "and make failures difficult to diagnose."
            ),
            "corrected_code": '''try:
    perform_operation()
except ValueError as error:
    print(f"Invalid value: {error}")
'''
        },

        "Unsafe Shell Execution": {
            "recommendation": (
                "Avoid shell=True when processing untrusted input. "
                "Pass executable arguments separately and validate "
                "externally supplied values."
            ),
            "explanation": (
                "Passing untrusted strings to a shell can allow "
                "additional commands to be executed."
            ),
            "corrected_code": '''import ipaddress
import subprocess

target = str(ipaddress.ip_address(host))

subprocess.run(
    ["ping", "-c", "1", target],
    check=True,
    shell=False
)
'''
        },

        "Possible Command Injection": {
            "recommendation": (
                "Avoid constructing shell commands using untrusted input. "
                "Use subprocess with a list of arguments, shell=False, "
                "and strict input validation."
            ),
            "explanation": (
                "Untrusted command arguments can change the behavior "
                "of operating system commands."
            ),
            "corrected_code": '''import ipaddress
import subprocess

target = str(ipaddress.ip_address(host))

subprocess.run(
    ["ping", "-c", "1", target],
    check=True,
    shell=False
)
'''
        },

        "Weak Cryptographic Hash": {
            "recommendation": (
                "Avoid MD5 and SHA-1 for security-sensitive cryptographic "
                "uses. Choose an appropriate modern algorithm. "
                "For passwords, use Argon2id, bcrypt, or scrypt."
            ),
            "explanation": (
                "MD5 and SHA-1 have known collision weaknesses. "
                "SHA-256 can be appropriate for some integrity checks "
                "but should not be used alone for password storage."
            ),
            "corrected_code": '''import hashlib

# Example for non-password data integrity.
digest = hashlib.sha256(data).hexdigest()

# Do not use SHA-256 alone to store passwords.
'''
        },

        "Insecure Password Hashing": {
            "recommendation": (
                "Do not use fast general-purpose hashes such as MD5 "
                "or SHA-1 for password storage. Use Argon2id, bcrypt, "
                "or scrypt."
            ),
            "explanation": (
                "Password hashing algorithms use salts and configurable "
                "computational costs to make password guessing harder."
            ),
            "corrected_code": '''from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

password_hash = generate_password_hash(password)

is_valid = check_password_hash(
    password_hash,
    entered_password
)
'''
        },

        "Possible Cross-Site Scripting (XSS)": {
            "recommendation": (
                "Escape untrusted content in the correct output context. "
                "Prefer framework template rendering with automatic "
                "escaping. Never mark untrusted HTML as safe."
            ),
            "explanation": (
                "Unescaped user-controlled content can be interpreted "
                "as executable browser markup or script."
            ),
            "corrected_code": '''from markupsafe import escape

safe_username = escape(username)

# Render safe_username as escaped content.
'''
        },

        "Potential CSRF Vulnerability": {
            "recommendation": (
                "Enable CSRF protection and validate CSRF tokens "
                "on state-changing requests."
            ),
            "explanation": (
                "CSRF protection helps prevent attackers from tricking "
                "an authenticated browser into submitting unwanted requests."
            ),
            "corrected_code": '''from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)

# Include and validate CSRF tokens in state-changing forms.
'''
        },

        "Potential Broken Access Control": {
            "recommendation": (
                "Check authorization for every protected resource. "
                "Verify that the authenticated user has permission "
                "to access the requested object."
            ),
            "explanation": (
                "Authentication alone does not establish authorization "
                "to access a particular resource."
            ),
            "corrected_code": '''from flask import abort

def verify_document_access(current_user, document):
    if document.owner_id != current_user.id:
        abort(403)

    return True
'''
        },

        "Potential Insecure Authentication": {
            "recommendation": (
                "Verify passwords using a secure password hashing "
                "library instead of direct plaintext comparison."
            ),
            "explanation": (
                "Storing or directly comparing plaintext passwords "
                "exposes credentials if application data is compromised."
            ),
            "corrected_code": '''from werkzeug.security import check_password_hash

is_valid = check_password_hash(
    stored_password_hash,
    entered_password
)
'''
        },

        "Syntax Error": {
            "recommendation": (
                "Correct the reported syntax error before performing "
                "further code analysis."
            ),
            "explanation": (
                "Invalid syntax prevents the source from being parsed "
                "and executed correctly."
            ),
            "corrected_code": None
        }
    }

    ALIASES = {
        "Unsafe Shell Execution": "Unsafe Shell Execution",
        "Command Injection": "Possible Command Injection",
        "SQL Injection": "Possible SQL Injection",
        "Hardcoded Credentials": "Hardcoded Secret",
        "Hardcoded Password": "Hardcoded Secret",
        "Cross-Site Scripting": "Possible Cross-Site Scripting (XSS)",
        "XSS": "Possible Cross-Site Scripting (XSS)",
        "CSRF": "Potential CSRF Vulnerability",
        "Broken Access Control": "Potential Broken Access Control",
        "Insecure Authentication": "Potential Insecure Authentication",
    }

    def generate_remediation(self, findings):
        """
        Generate remediation guidance for every valid finding.

        Preserves the existing output keys used by the orchestrator
        and frontend.
        """

        remediation_results = []

        if not isinstance(findings, list):
            return remediation_results

        for finding in findings:

            if not isinstance(finding, dict):
                continue

            vulnerability = str(
                finding.get("type", "Unknown")
            )

            canonical_type = self.ALIASES.get(
                vulnerability,
                vulnerability
            )

            template = self.REMEDIATIONS.get(canonical_type)

            if template:

                recommendation = template["recommendation"]
                explanation = template["explanation"]
                corrected_code = template["corrected_code"]

                fix_status = (
                    "template_available"
                    if corrected_code is not None
                    else "manual_review_required"
                )

            else:

                recommendation = finding.get(
                    "recommendation",
                    "Review this issue and follow secure coding practices."
                )

                explanation = (
                    "No dedicated remediation template is available "
                    "for this finding. Review the source code and "
                    "apply a context-specific fix."
                )

                corrected_code = None
                fix_status = "manual_review_required"

            remediation_results.append({

                "vulnerability": vulnerability,

                "severity": finding.get(
                    "severity",
                    "Unknown"
                ),

                "line": finding.get("line"),

                "original_message": finding.get("message"),

                "recommendation": recommendation,

                "explanation": explanation,

                "corrected_code": corrected_code,

                "fix_status": fix_status

            })

        return remediation_results
