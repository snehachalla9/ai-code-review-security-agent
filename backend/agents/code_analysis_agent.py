
import ast
import re


class CodeAnalysisAgent:
    """
    Unified code-quality analysis agent.

    Supports:
        - Python: AST-based analysis
        - Java: Static, pattern-based analysis

    Both languages return the same finding structure.
    """

    def analyze(
        self,
        code: str,
        filename: str = "submitted.py",
        language: str = "python"
    ):
        language = language.lower().strip()

        if language in ("python", "py"):
            return self._analyze_python(code, filename)

        if language == "java":
            return self._analyze_java(code, filename)

        raise ValueError(
            f"Unsupported language: {language}. "
            "Supported languages: Python and Java."
        )

    # ==========================================================
    # COMMON FINDING HANDLER
    # ==========================================================

    @staticmethod
    def _add_finding(
        findings,
        agent,
        issue_type,
        severity,
        message,
        line,
        recommendation
    ):
        key = (issue_type, line, message)

        if any(
            (
                item["type"],
                item["line"],
                item["message"]
            ) == key
            for item in findings
        ):
            return

        findings.append({
            "agent": agent,
            "type": issue_type,
            "severity": severity,
            "message": message,
            "line": line or 1,
            "recommendation": recommendation
        })

    # ==========================================================
    # PYTHON SCOPE HELPER
    # ==========================================================

    @staticmethod
    def _walk_current_scope(scope):
        """
        Walk through a function's current scope.

        Nested functions, classes and lambdas are excluded
        so their complexity is not counted in the parent.
        """

        stack = list(reversed(getattr(scope, "body", [])))

        while stack:
            node = stack.pop()

            yield node

            if isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.Lambda
                )
            ):
                continue

            stack.extend(reversed(list(ast.iter_child_nodes(node))))

    # ==========================================================
    # PYTHON UNREACHABLE CODE CHECK
    # ==========================================================

    def _check_python_unreachable(
        self,
        statements,
        add_finding
    ):
        """
        Detect statements following return, raise, break or continue.
        This is a basic static check, not full control-flow analysis.
        """

        terminating_nodes = (
            ast.Return,
            ast.Raise,
            ast.Break,
            ast.Continue
        )

        terminated = False

        for statement in statements:

            if terminated:
                add_finding(
                    "Unreachable Code",
                    "Medium",
                    "A statement appears after a control-flow "
                    "terminator and may never execute.",
                    statement.lineno,
                    "Remove unreachable statements or restructure "
                    "the control flow."
                )

            if isinstance(statement, terminating_nodes):
                terminated = True

            # Inspect nested blocks independently.
            if isinstance(statement, (ast.If, ast.For, ast.AsyncFor, ast.While)):
                self._check_python_unreachable(
                    statement.body,
                    add_finding
                )
                self._check_python_unreachable(
                    statement.orelse,
                    add_finding
                )

            elif isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue

            elif isinstance(statement, ast.Try):
                self._check_python_unreachable(
                    statement.body,
                    add_finding
                )
                self._check_python_unreachable(
                    statement.orelse,
                    add_finding
                )
                self._check_python_unreachable(
                    statement.finalbody,
                    add_finding
                )

                for handler in statement.handlers:
                    self._check_python_unreachable(
                        handler.body,
                        add_finding
                    )

    # ==========================================================
    # PYTHON ANALYSIS
    # ==========================================================

    def _analyze_python(self, code, filename):

        findings = []

        def add_finding(
            issue_type,
            severity,
            message,
            line,
            recommendation
        ):
            self._add_finding(
                findings,
                "Code Analysis Agent",
                issue_type,
                severity,
                message,
                line,
                recommendation
            )

        # ------------------------------------------------------
        # 1. PYTHON SYNTAX VALIDATION
        # ------------------------------------------------------

        try:
            tree = ast.parse(code, filename=filename)

        except SyntaxError as error:

            add_finding(
                "Syntax Error",
                "High",
                error.msg,
                error.lineno or 1,
                "Correct the Python syntax error before reviewing the code."
            )

            return findings

        # ------------------------------------------------------
        # 2. FUNCTION QUALITY ANALYSIS
        # ------------------------------------------------------

        for node in ast.walk(tree):

            if not isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                continue

            function_name = node.name
            function_lines = node.end_lineno - node.lineno + 1

            current_scope = list(
                self._walk_current_scope(node)
            )

            # 2A. Long functions

            if function_lines > 50:

                add_finding(
                    "Long Function",
                    "Medium",
                    f"Function '{function_name}' contains "
                    f"approximately {function_lines} lines.",
                    node.lineno,
                    "Divide the function into smaller functions "
                    "with focused responsibilities."
                )

            # 2B. Too many parameters

            arguments = (
                node.args.posonlyargs
                + node.args.args
                + node.args.kwonlyargs
            )

            parameter_count = len(arguments)

            if parameter_count > 5:

                add_finding(
                    "Too Many Parameters",
                    "Medium",
                    f"Function '{function_name}' has "
                    f"{parameter_count} parameters.",
                    node.lineno,
                    "Group related parameters into a suitable "
                    "object or split the function."
                )

            # 2C. Unclear one-character parameter names

            for argument in arguments:

                if (
                    len(argument.arg) == 1
                    and argument.arg not in (
                        "i", "j", "k", "self", "cls"
                    )
                ):
                    add_finding(
                        "Unclear Parameter Name",
                        "Low",
                        f"Parameter '{argument.arg}' in "
                        f"function '{function_name}' has "
                        "a potentially unclear name.",
                        argument.lineno,
                        "Use a descriptive parameter name."
                    )

            # 2D. Unused parameters

            loaded_names = set()

            for child in current_scope:

                if (
                    isinstance(child, ast.Name)
                    and isinstance(child.ctx, ast.Load)
                ):
                    loaded_names.add(child.id)

            for argument in arguments:

                if argument.arg not in loaded_names:

                    add_finding(
                        "Unused Parameter",
                        "Low",
                        f"Parameter '{argument.arg}' in "
                        f"function '{function_name}' is not used.",
                        argument.lineno,
                        "Remove the parameter if it is unnecessary "
                        "or use it appropriately."
                    )

            # 2E. Missing function docstrings

            if ast.get_docstring(node) is None:

                add_finding(
                    "Missing Function Docstring",
                    "Low",
                    f"Function '{function_name}' does not have "
                    "a documentation string.",
                    node.lineno,
                    "Add a docstring describing the function's purpose, "
                    "parameters and return value."
                )

            # 2F. Mutable default arguments

            default_arguments = (
                list(node.args.defaults)
                + [
                    item
                    for item in node.args.kw_defaults
                    if item is not None
                ]
            )

            for default in default_arguments:

                if isinstance(
                    default,
                    (ast.List, ast.Dict, ast.Set)
                ):
                    add_finding(
                        "Mutable Default Argument",
                        "Medium",
                        f"Function '{function_name}' uses a mutable "
                        "default argument.",
                        default.lineno,
                        "Use None as the default and create the "
                        "mutable object inside the function."
                    )

            # --------------------------------------------------
            # 3. CYCLOMATIC COMPLEXITY
            # --------------------------------------------------

            complexity = 1

            decision_nodes = (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.IfExp
            )

            for child in current_scope:

                if isinstance(child, decision_nodes):
                    complexity += 1

                elif isinstance(child, ast.BoolOp):
                    complexity += len(child.values) - 1

            if complexity > 10:

                add_finding(
                    "High Cyclomatic Complexity",
                    "High",
                    f"Function '{function_name}' has an approximate "
                    f"complexity score of {complexity}.",
                    node.lineno,
                    "Simplify conditional logic and divide the function "
                    "into smaller functions."
                )

            # --------------------------------------------------
            # 4. EXCESSIVE NESTING
            # --------------------------------------------------

            max_nesting = 0

            def check_nesting(statements, depth=0):

                nonlocal max_nesting

                for statement in statements:

                    if isinstance(
                        statement,
                        (
                            ast.If,
                            ast.For,
                            ast.AsyncFor,
                            ast.While
                        )
                    ):

                        current_depth = depth + 1

                        max_nesting = max(
                            max_nesting,
                            current_depth
                        )

                        check_nesting(
                            statement.body,
                            current_depth
                        )

                        check_nesting(
                            statement.orelse,
                            current_depth
                        )

                    elif isinstance(statement, ast.Try):

                        check_nesting(
                            statement.body,
                            depth
                        )

                        check_nesting(
                            statement.orelse,
                            depth
                        )

                        check_nesting(
                            statement.finalbody,
                            depth
                        )

                        for handler in statement.handlers:

                            check_nesting(
                                handler.body,
                                depth
                            )

            check_nesting(node.body)

            if max_nesting > 3:

                add_finding(
                    "Excessive Nesting",
                    "Medium",
                    f"Function '{function_name}' has a nesting "
                    f"depth of {max_nesting}.",
                    node.lineno,
                    "Reduce nested conditions using early returns "
                    "or smaller helper functions."
                )

            # --------------------------------------------------
            # 5. UNREACHABLE STATEMENTS
            # --------------------------------------------------

            self._check_python_unreachable(
                node.body,
                add_finding
            )

            # --------------------------------------------------
            # 6. SQLITE RESOURCE MANAGEMENT
            # --------------------------------------------------

            sqlite_connections = set()
            closed_connections = set()
            context_managed_connections = set()

            for child in current_scope:

                if isinstance(child, (ast.Assign, ast.AnnAssign)):

                    value = child.value

                    if (
                        isinstance(value, ast.Call)
                        and isinstance(value.func, ast.Attribute)
                        and isinstance(value.func.value, ast.Name)
                        and value.func.value.id == "sqlite3"
                        and value.func.attr == "connect"
                    ):

                        targets = (
                            child.targets
                            if isinstance(child, ast.Assign)
                            else [child.target]
                        )

                        for target in targets:

                            if isinstance(target, ast.Name):
                                sqlite_connections.add(target.id)

                if isinstance(child, ast.Call):

                    if (
                        isinstance(child.func, ast.Attribute)
                        and child.func.attr == "close"
                        and isinstance(child.func.value, ast.Name)
                    ):
                        closed_connections.add(
                            child.func.value.id
                        )

                if isinstance(child, ast.With):

                    for item in child.items:

                        context_expression = item.context_expr

                        if (
                            isinstance(context_expression, ast.Call)
                            and isinstance(
                                context_expression.func,
                                ast.Attribute
                            )
                            and isinstance(
                                context_expression.func.value,
                                ast.Name
                            )
                            and context_expression.func.value.id == "sqlite3"
                            and context_expression.func.attr == "connect"
                        ):

                            if isinstance(item.optional_vars, ast.Name):
                                context_managed_connections.add(
                                    item.optional_vars.id
                                )

            for connection_name in sqlite_connections:

                if (
                    connection_name not in closed_connections
                    and connection_name not in context_managed_connections
                ):

                    add_finding(
                        "Possible Unclosed Database Connection",
                        "Medium",
                        f"SQLite connection '{connection_name}' does not "
                        "have a detected close() call or context manager.",
                        node.lineno,
                        "Close the database connection in a finally block "
                        "or use a context manager."
                    )

        # ------------------------------------------------------
        # 7. EXCEPTION HANDLING
        # ------------------------------------------------------

        for node in ast.walk(tree):

            if not isinstance(node, ast.ExceptHandler):
                continue

            if node.type is None:

                add_finding(
                    "Bare Except",
                    "Medium",
                    "A bare except block catches all exceptions.",
                    node.lineno,
                    "Catch specific exception types instead."
                )

            elif (
                isinstance(node.type, ast.Name)
                and node.type.id in ("Exception", "BaseException")
            ):

                add_finding(
                    "Broad Exception Handling",
                    "Medium",
                    "The code catches a broad exception type.",
                    node.lineno,
                    "Catch only the specific exceptions expected."
                )

            if (
                node.type is not None
                and len(node.body) == 1
                and isinstance(node.body[0], ast.Pass)
            ):

                add_finding(
                    "Silent Exception Handling",
                    "Medium",
                    "The exception is caught and silently ignored.",
                    node.lineno,
                    "Log the exception or handle it appropriately."
                )

        # ------------------------------------------------------
        # 8. OBVIOUS DEAD BRANCHES
        # ------------------------------------------------------

        for node in ast.walk(tree):

            if (
                isinstance(node, ast.If)
                and isinstance(node.test, ast.Constant)
                and node.test.value is False
            ):

                add_finding(
                    "Dead Code",
                    "Low",
                    "An if False block will never execute.",
                    node.lineno,
                    "Remove unreachable code or correct the condition."
                )

        # ------------------------------------------------------
        # 9. OVERSIZED CLASSES
        # ------------------------------------------------------

        for node in ast.walk(tree):

            if not isinstance(node, ast.ClassDef):
                continue

            methods = [
                item
                for item in node.body
                if isinstance(
                    item,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                )
            ]

            if len(methods) > 20:

                add_finding(
                    "Large Class",
                    "Medium",
                    f"Class '{node.name}' contains "
                    f"{len(methods)} methods.",
                    node.lineno,
                    "Consider splitting the class into smaller "
                    "classes with focused responsibilities."
                )

        return findings

    # ==========================================================
    # JAVA COMMENT AND STRING MASKING
    # ==========================================================

    @staticmethod
    def _mask_java_non_code(code):
        """
        Mask comments and string/character literals while preserving
        line breaks and character positions.

        This prevents braces inside comments and strings from
        affecting basic method-body detection.
        """

        pattern = re.compile(
            r'//[^\n]*'
            r'|/\*.*?\*/'
            r'|"(?:\\.|[^"\\])*"'
            r"|'(?:\\.|[^'\\])*'",
            re.DOTALL
        )

        def replace(match):

            return re.sub(
                r"[^\n]",
                " ",
                match.group(0)
            )

        return pattern.sub(replace, code)

    # ==========================================================
    # JAVA PARAMETER COUNT HELPER
    # ==========================================================

    @staticmethod
    def _count_java_parameters(parameters):
        """
        Count top-level comma-separated parameters.
        Attempts to handle commas inside generic type arguments.
        """

        if not parameters.strip():
            return 0

        count = 1
        angle_depth = 0

        for character in parameters:

            if character == "<":
                angle_depth += 1

            elif character == ">":
                angle_depth = max(0, angle_depth - 1)

            elif character == "," and angle_depth == 0:
                count += 1

        return count

    # ==========================================================
    # JAVA ANALYSIS
    # ==========================================================

    def _analyze_java(self, code, filename):

        findings = []

        def add_finding(
            issue_type,
            severity,
            message,
            line,
            recommendation
        ):
            self._add_finding(
                findings,
                "Code Analysis Agent",
                issue_type,
                severity,
                message,
                line,
                recommendation
            )

        masked_code = self._mask_java_non_code(code)

        # ------------------------------------------------------
        # 1. TODO AND FIXME COMMENTS
        # ------------------------------------------------------

        for line_number, line in enumerate(
            code.splitlines(),
            start=1
        ):

            if re.search(
                r"\b(TODO|FIXME)\b",
                line,
                re.IGNORECASE
            ):

                add_finding(
                    "Unfinished Code Comment",
                    "Low",
                    "A TODO or FIXME comment indicates potentially "
                    "unfinished work.",
                    line_number,
                    "Review the comment and complete the required implementation."
                )

        # ------------------------------------------------------
        # 2. EMPTY CATCH BLOCKS
        # ------------------------------------------------------

        empty_catch_pattern = re.compile(
            r"\bcatch\s*\([^)]*\)\s*\{\s*\}"
        )

        for match in empty_catch_pattern.finditer(masked_code):

            line_number = (
                code.count("\n", 0, match.start()) + 1
            )

            add_finding(
                "Empty Exception Handling",
                "Medium",
                "An empty catch block silently ignores an exception.",
                line_number,
                "Handle the exception appropriately or log useful "
                "diagnostic information."
            )

        # ------------------------------------------------------
        # 3. JAVA METHOD DECLARATIONS
        # ------------------------------------------------------

        method_pattern = re.compile(
            r"""
            ^[ \t]*
            (?:(?:public|protected|private|static|final|
                abstract|synchronized|native|strictfp|default)
                \s+)*
            (?:<[^>\n]+>\s*)?
            [\w$.\[\]<>?, ]+
            \s+
            [\w$]+
            \s*\(
                (?P<parameters>[^)]*)
            \)
            \s*
            (?:throws\s+[\w$.,\s]+)?
            \{
            """,
            re.MULTILINE | re.VERBOSE
        )

        for match in method_pattern.finditer(masked_code):

            method_line = (
                code.count("\n", 0, match.start()) + 1
            )

            parameters = match.group("parameters")

            parameter_count = self._count_java_parameters(
                parameters
            )

            # 3A. Too many parameters

            if parameter_count > 5:

                add_finding(
                    "Too Many Method Parameters",
                    "Medium",
                    f"Java method has approximately "
                    f"{parameter_count} parameters.",
                    method_line,
                    "Group related parameters into a suitable object "
                    "or divide the method."
                )

            # 3B. Find the method body using brace matching.

            opening_brace = match.end() - 1
            depth = 0
            closing_brace = None

            for position in range(
                opening_brace,
                len(masked_code)
            ):

                character = masked_code[position]

                if character == "{":
                    depth += 1

                elif character == "}":
                    depth -= 1

                    if depth == 0:
                        closing_brace = position
                        break

            if closing_brace is None:
                continue

            method_end_line = (
                code.count("\n", 0, closing_brace) + 1
            )

            method_length = (
                method_end_line - method_line + 1
            )

            # 3C. Long methods

            if method_length > 50:

                add_finding(
                    "Long Method",
                    "Medium",
                    f"Java method contains approximately "
                    f"{method_length} lines.",
                    method_line,
                    "Break the method into smaller methods "
                    "with focused responsibilities."
                )

            # 3D. Approximate cyclomatic complexity

            method_body = masked_code[
                opening_brace + 1:closing_brace
            ]

            decision_pattern = re.compile(
                r"\b(if|for|while|case|catch)\b|&&|\|\|"
            )

            complexity = (
                1 + len(decision_pattern.findall(method_body))
            )

            if complexity > 10:

                add_finding(
                    "High Cyclomatic Complexity",
                    "High",
                    "Java method has an approximate complexity "
                    f"score of {complexity}.",
                    method_line,
                    "Simplify conditional logic and divide the "
                    "method into smaller methods."
                )

        return findings


# ==============================================================
# BASIC TESTING
# ==============================================================

if __name__ == "__main__":

    agent = CodeAnalysisAgent()

    python_sample = """
import sqlite3

def process_user_data(u, t, x=None, debug=False):
    conn = sqlite3.connect("app.db")

    query = f"SELECT * FROM users WHERE username = '{u}'"

    try:
        if x:
            print(x)
    except Exception:
        pass

    if False:
        print("Never runs")

    return query
    print("Unreachable statement")
"""

    java_sample = """
public class Main {

    public void process(
        String a, String b, String c,
        String d, String e, String f
    ) {
        // TODO: complete validation

        try {
            System.out.println(a);
        } catch (Exception error) {
        }
    }
}
"""

    print("\n========== PYTHON ANALYSIS ==========")

    python_results = agent.analyze(
        python_sample,
        "sample.py",
        "python"
    )

    for finding in python_results:
        print(finding)

    print("\nTotal Python findings:", len(python_results))

    print("\n========== JAVA ANALYSIS ==========")

    java_results = agent.analyze(
        java_sample,
        "Main.java",
        "java"
    )

    for finding in java_results:
        print(finding)

    print("\nTotal Java findings:", len(java_results))
