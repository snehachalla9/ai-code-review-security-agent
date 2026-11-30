
class RemediationAgent:

    def generate_remediation(self, findings):

        remediation_results = []

        for finding in findings:

            vulnerability = finding.get("type", "")
            recommendation = finding.get(
                "recommendation",
                "Review this issue and follow secure coding practices."
            )
            corrected_code = None

            # 1. Hardcoded secrets
            if vulnerability == "Hardcoded Secret":

                recommendation = (
                    "Do not store passwords, API keys, or tokens directly "
                    "in source code. Use environment variables or a "
                    "secure secrets manager."
                )

                corrected_code = '''
import os

password = os.getenv("DB_PASSWORD")

if not password:
    raise ValueError("DB_PASSWORD environment variable is not configured.")
'''

            # 2. SQL injection
            elif vulnerability == "Possible SQL Injection":

                recommendation = (
                    "Use parameterized SQL queries instead of string formatting "
                    "or concatenation. This separates SQL commands from user input."
                )

                corrected_code = '''
query = "SELECT * FROM users WHERE name = ?"
connection.execute(query, (user_input,))
'''

            # 3. Unsafe eval and exec
            elif vulnerability == "Unsafe Dynamic Code Execution":

                recommendation = (
                    "Avoid eval() and exec() when processing user input. "
                    "Use safe alternatives based on the required operation."
                )

                corrected_code = '''
import ast

value = ast.literal_eval(user_input)
'''

            # 4. Bare except
            elif vulnerability == "Bare Except":

                recommendation = (
                    "Catch specific exception types instead of catching "
                    "every exception."
                )

                corrected_code = '''
try:
    perform_operation()
except ValueError as error:
    print(error)
'''

            # 5. Unsafe subprocess execution
            elif vulnerability == "Unsafe Shell Execution":

                recommendation = (
                    "Avoid shell=True. Pass the command and its arguments "
                    "as a list and validate untrusted input."
                )

                corrected_code = '''
import subprocess

subprocess.run(["ls", "-l"], check=True)
'''

            # 6. Weak cryptographic hash
            elif vulnerability == "Weak Cryptographic Hash":

                recommendation = (
                    "Avoid MD5 and SHA-1 for security-sensitive hashing. "
                    "Use an appropriate modern cryptographic algorithm. "
                    "For password storage, use Argon2id, bcrypt, or scrypt."
                )

                corrected_code = '''
import hashlib

digest = hashlib.sha256(data).hexdigest()
'''

            # 7. Insecure password hashing
            elif vulnerability == "Insecure Password Hashing":

                recommendation = (
                    "Do not use fast general-purpose hashes such as MD5 "
                    "or SHA-1 for passwords. Use Argon2id, bcrypt, or scrypt."
                )

                corrected_code = '''
from werkzeug.security import generate_password_hash, check_password_hash

password_hash = generate_password_hash(password)

# Verify a password
is_valid = check_password_hash(password_hash, entered_password)
'''

            # 8. Potential XSS
            elif vulnerability == "Possible Cross-Site Scripting (XSS)":

                recommendation = (
                    "Escape untrusted HTML content. Prefer framework-provided "
                    "template rendering with automatic escaping."
                )

                corrected_code = '''
from markupsafe import escape

safe_username = escape(username)
'''

            # 9. CSRF vulnerability
            elif vulnerability == "Potential CSRF Vulnerability":

                recommendation = (
                    "Enable CSRF protection and validate CSRF tokens "
                    "on state-changing requests."
                )

                corrected_code = '''
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)
'''

            # 10. Potential broken access control
            elif vulnerability == "Potential Broken Access Control":

                recommendation = (
                    "Verify authentication and authorization before allowing "
                    "access to protected routes or resources."
                )

                corrected_code = '''
from functools import wraps
from flask import session, abort

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("user_id"):
            abort(401)

        return function(*args, **kwargs)

    return wrapper
'''

            # 11. Potential insecure authentication
            elif vulnerability == "Potential Insecure Authentication":

                recommendation = (
                    "Verify passwords using a secure password hashing "
                    "library instead of direct plaintext comparison."
                )

                corrected_code = '''
from werkzeug.security import check_password_hash

is_valid = check_password_hash(
    stored_password_hash,
    entered_password
)
'''

            # 12. Unsafe dynamic SQL or command construction
            elif vulnerability == "Possible Command Injection":

                recommendation = (
                    "Avoid constructing shell commands using untrusted input. "
                    "Use subprocess with a list of arguments and shell=False."
                )

                corrected_code = '''
import subprocess

subprocess.run(
    ["ping", "-c", "1", host],
    check=True,
    shell=False
)
'''

            # 13. Syntax errors
            elif vulnerability == "Syntax Error":

                recommendation = (
                    "Correct the reported syntax error before performing "
                    "security analysis."
                )

            # 14. Unknown or unsupported findings
            else:

                recommendation = finding.get(
                    "recommendation",
                    "Review this issue and follow secure coding practices."
                )

            remediation_results.append({

                "vulnerability": vulnerability,

                "severity": finding.get(
                    "severity",
                    "Unknown"
                ),

                "line": finding.get("line"),

                "original_message": finding.get("message"),

                "recommendation": recommendation,

                "corrected_code": corrected_code

            })

        return remediation_results
