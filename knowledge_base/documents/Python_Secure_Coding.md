
# Python Secure Coding Guidelines

This document describes common Python security vulnerabilities, their risks, unsafe coding patterns, and recommended secure coding practices.

## 1. Unsafe Dynamic Code Execution Using eval()

### Description
Python's `eval()` function evaluates a string as a Python expression. Using `eval()` with untrusted user input can allow attackers to execute unintended expressions and potentially access sensitive application resources.

### Vulnerable Code

```python
user_input = input("Enter expression: ")
result = eval(user_input)
```

### Security Risks
- Arbitrary expression execution.
- Unauthorized access to application data.
- Potential information disclosure.
- Unexpected application behavior.

### Recommended Prevention
- Avoid using `eval()` with untrusted input.
- Use `ast.literal_eval()` when parsing simple Python literals.
- Validate input against an expected format.
- Use explicit parsing and allowlisted operations.

### Secure Code Example

```python
import ast

user_input = "[1, 2, 3]"
result = ast.literal_eval(user_input)
```

**Important:** `ast.literal_eval()` supports Python literals and container structures. It is not a general-purpose expression evaluator.

---

## 2. Command Injection

### Description
Command injection occurs when an application constructs an operating system command using untrusted input. An attacker may manipulate the command and execute unintended operations.

### Vulnerable Code

```python
import os

filename = input("Enter filename: ")
os.system("cat " + filename)
```

### Security Risks
- Unauthorized system command execution.
- File access and modification.
- Information disclosure.
- Potential system compromise.

### Recommended Prevention
- Prefer `subprocess.run()` with an argument list.
- Avoid `shell=True` when handling untrusted input.
- Validate user-supplied arguments.
- Use allowlists for permitted commands and filenames.

### Secure Code Example

```python
import subprocess

filename = "report.txt"

subprocess.run(
    ["cat", filename],
    check=True,
    shell=False
)
```

---

## 3. Hardcoded Credentials and Secrets

### Description
Hardcoded credentials occur when passwords, API keys, access tokens, or other sensitive information are directly written into source code.

### Vulnerable Code

```python
API_KEY = "my-secret-api-key"
DATABASE_PASSWORD = "admin123"
```

### Security Risks
- Exposure of sensitive credentials.
- Unauthorized access to external services.
- Credential leakage through public repositories.
- Potential account or database compromise.

### Recommended Prevention
- Store secrets in environment variables or a secret manager.
- Never commit real credentials to Git repositories.
- Add `.env` files to `.gitignore`.
- Rotate credentials if they are accidentally exposed.

### Secure Code Example

```python
import os

api_key = os.getenv("API_KEY")

if not api_key:
    raise ValueError("API_KEY is not configured")
```

---

## 4. Insecure Password Hashing

### Description
Insecure password storage occurs when applications store passwords in plaintext or use fast general-purpose hashing algorithms such as MD5 or SHA-1.

### Vulnerable Code

```python
import hashlib

password = "user_password"
hashed_password = hashlib.md5(
    password.encode()
).hexdigest()
```

### Security Risks
- Password recovery through brute-force attacks.
- Exposure of user credentials.
- Credential reuse attacks.
- Compromise of user accounts.

### Recommended Prevention
- Use established password hashing algorithms such as Argon2id, bcrypt, scrypt, or PBKDF2.
- Use maintained password-hashing libraries.
- Use a unique salt for each password.
- Never log plaintext passwords.

---

## 5. Unsafe File Handling and Path Traversal

### Description
Unsafe file handling occurs when applications access files using untrusted paths without appropriate validation.

Path traversal may allow an attacker to access files outside the intended directory.

### Vulnerable Code

```python
filename = input("Enter filename: ")

with open(filename, "r") as file:
    content = file.read()
```

### Security Risks
- Unauthorized file access.
- Exposure of sensitive system files.
- Reading or modifying files outside the permitted directory.
- Information disclosure.

### Recommended Prevention
- Restrict file access to an approved directory.
- Validate file names and extensions.
- Resolve paths and verify that they remain inside the permitted directory.
- Apply appropriate file permissions.
- Avoid trusting user-supplied paths.

### Secure Code Example

```python
from pathlib import Path

BASE_DIR = Path("uploads").resolve()
filename = "report.txt"

target = (BASE_DIR / filename).resolve()

if not target.is_relative_to(BASE_DIR):
    raise ValueError("Invalid file path")

content = target.read_text(encoding="utf-8")
```

---

## 6. Improper Exception Handling

### Description
Improper exception handling occurs when applications use broad exception handlers or silently ignore errors.

### Vulnerable Code

```python
try:
    process_data()
except:
    pass
```

### Security Risks
- Hidden application failures.
- Difficult debugging.
- Undetected security problems.
- Loss of important diagnostic information.

### Recommended Prevention
- Catch specific exceptions.
- Log useful diagnostic information without exposing secrets.
- Do not silently ignore unexpected failures.
- Return safe error messages to users.

### Secure Code Example

```python
try:
    process_data()
except ValueError as error:
    print(f"Invalid input: {error}")
```

---

## 7. Insufficient Input Validation

### Description
Input validation failures occur when applications accept user input without checking its type, length, format, or permitted values.

### Security Risks
- Injection vulnerabilities.
- Unexpected application behavior.
- Data corruption.
- Unauthorized operations.

### Recommended Prevention
- Validate input type, length, and format.
- Use allowlists for accepted values.
- Use parameterized SQL queries for database operations.
- Perform server-side validation.
- Reject unexpected input.

---

## 8. SQL Injection in Python Applications

### Description
SQL injection occurs when untrusted input is directly combined with SQL query strings, allowing attackers to modify the intended database query.

### Vulnerable Code

```python
query = "SELECT * FROM users WHERE name = '" + username + "'"
cursor.execute(query)
```

### Security Risks
- Unauthorized database access.
- Exposure of confidential records.
- Modification or deletion of database information.
- Authentication bypass.

### Recommended Prevention
- Always use parameterized SQL queries.
- Avoid string concatenation for SQL commands.
- Validate input where appropriate.
- Apply least-privilege database permissions.

### Secure Code Example

```python
query = "SELECT * FROM users WHERE name = ?"
cursor.execute(query, (username,))
```

---

## 9. General Python Secure Coding Best Practices

- Avoid executing untrusted code.
- Keep dependencies and frameworks updated.
- Follow the principle of least privilege.
- Do not expose sensitive information in error messages.
- Use secure application configuration.
- Validate all untrusted input.
- Protect credentials and sensitive data.
- Review third-party packages before using them.
- Follow secure coding standards during development.

## Conclusion

Secure Python development requires proper input validation, safe execution of commands, secure password storage, protected credentials, safe file handling, and appropriate exception management.

Developers should follow these practices to reduce vulnerabilities and improve application security.
