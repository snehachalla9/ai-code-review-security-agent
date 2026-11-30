
import ast


class CodeAnalysisAgent:

    def analyze(self, code: str, filename: str = "submitted.py"):
        findings = []
        seen_findings = set()

        def add_finding(issue_type, severity, message, line, recommendation):
            # Avoid duplicate findings of the same type on the same line.
            key = (issue_type, line, message)

            if key in seen_findings:
                return

            seen_findings.add(key)

            findings.append({
                "agent": "Code Analysis Agent",
                "type": issue_type,
                "severity": severity,
                "message": message,
                "line": line,
                "recommendation": recommendation
            })

        # Parse and validate Python syntax.
        try:
            tree = ast.parse(code)
        except SyntaxError as error:
            return [{
                "agent": "Code Analysis Agent",
                "type": "Syntax Error",
                "severity": "High",
                "message": error.msg,
                "line": error.lineno,
                "recommendation": (
                    "Correct the syntax error before code analysis."
                )
            }]

        # Helper: walk a function without entering nested functions/classes.
        def walk_current_scope(node):
            yield node

            for child in ast.iter_child_nodes(node):
                if isinstance(child, (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.Lambda
                )):
                    continue

                yield from walk_current_scope(child)

        # Helper: find statements that occur after an unconditional exit.
        def check_unreachable_statements(statements):
            exit_seen = False

            for statement in statements:
                if exit_seen:
                    add_finding(
                        "Unreachable Code",
                        "Low",
                        "This statement appears after an unconditional "
                        "return, raise, break, or continue.",
                        statement.lineno,
                        "Remove unreachable statements or correct the control flow."
                    )

                if isinstance(statement, (ast.Return, ast.Raise,
                                          ast.Break, ast.Continue)):
                    exit_seen = True

                # Check nested blocks too.
                for _, value in ast.iter_fields(statement):
                    if isinstance(value, list):
                        child_statements = [
                            item for item in value
                            if isinstance(item, ast.stmt)
                        ]
                        if child_statements:
                            check_unreachable_statements(child_statements)

        # Check unreachable statements in module-level code.
        check_unreachable_statements(tree.body)

        # Inspect all functions and classes.
        for node in ast.walk(tree):

            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

                function_length = (
                    node.end_lineno - node.lineno + 1
                    if node.end_lineno else 1
                )

                if function_length > 50:
                    add_finding(
                        "Long Function",
                        "Medium",
                        f"Function '{node.name}' has {function_length} lines.",
                        node.lineno,
                        "Break the function into smaller functions with "
                        "clear responsibilities."
                    )

                # Collect all function parameters.
                args = node.args

                parameters = (
                    args.posonlyargs
                    + args.args
                    + args.kwonlyargs
                )

                if args.vararg:
                    parameters.append(args.vararg)

                if args.kwarg:
                    parameters.append(args.kwarg)

                if len(parameters) > 5:
                    add_finding(
                        "Too Many Parameters",
                        "Medium",
                        f"Function '{node.name}' has "
                        f"{len(parameters)} parameters.",
                        node.lineno,
                        "Group related parameters into a configuration "
                        "object or data class."
                    )

                # Check unclear parameter names.
                unclear_names = [
                    arg.arg for arg in parameters
                    if len(arg.arg) == 1
                    and arg.arg not in ("i", "j", "k")
                    and arg.arg not in ("self", "cls")
                ]

                if unclear_names:
                    add_finding(
                        "Poor Variable Naming",
                        "Low",
                        f"Function '{node.name}' uses unclear parameter "
                        f"names: {', '.join(unclear_names)}.",
                        node.lineno,
                        "Use descriptive names that explain the purpose "
                        "of each parameter."
                    )

                # Check unused parameters in this function's own scope.
                loaded_names = {
                    child.id
                    for child in walk_current_scope(node)
                    if isinstance(child, ast.Name)
                    and isinstance(child.ctx, ast.Load)
                }

                unused_parameters = [
                    arg.arg for arg in parameters
                    if arg.arg not in loaded_names
                    and arg.arg not in ("self", "cls")
                ]

                if unused_parameters:
                    add_finding(
                        "Unused Parameters",
                        "Low",
                        f"Function '{node.name}' has unused parameters: "
                        f"{', '.join(unused_parameters)}.",
                        node.lineno,
                        "Remove unused parameters or use them where required."
                    )

                # Check missing docstrings.
                if ast.get_docstring(node) is None:
                    add_finding(
                        "Missing Function Docstring",
                        "Low",
                        f"Function '{node.name}' does not have a docstring.",
                        node.lineno,
                        "Add a short docstring describing the function's "
                        "purpose, parameters, and return value."
                    )

                # Check mutable default arguments.
                mutable_defaults = []

                for default in args.defaults + args.kw_defaults:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        mutable_defaults.append(default)

                if mutable_defaults:
                    add_finding(
                        "Mutable Default Argument",
                        "Medium",
                        f"Function '{node.name}' uses a mutable default "
                        "argument.",
                        node.lineno,
                        "Use None as the default and create the mutable "
                        "object inside the function."
                    )

                # Calculate cyclomatic complexity for this function only.
                complexity = 1
                max_nesting = 0

                decision_nodes = (
                    ast.If,
                    ast.For,
                    ast.AsyncFor,
                    ast.While,
                    ast.ExceptHandler,
                    ast.IfExp
                )

                for child in walk_current_scope(node):

                    if isinstance(child, decision_nodes):
                        complexity += 1

                    elif isinstance(child, ast.BoolOp):
                        complexity += len(child.values) - 1

                if complexity > 10:
                    add_finding(
                        "High Cyclomatic Complexity",
                        "High",
                        f"Function '{node.name}' has an approximate "
                        f"complexity score of {complexity}.",
                        node.lineno,
                        "Simplify conditional logic and divide the function "
                        "into smaller functions."
                    )

                # Check excessive nested conditional/loop blocks.
                def check_nesting(statements, depth=0):
                    nonlocal max_nesting

                    for statement in statements:
                        if isinstance(statement, (
                            ast.If,
                            ast.For,
                            ast.AsyncFor,
                            ast.While
                        )):
                            current_depth = depth + 1
                            max_nesting = max(max_nesting, current_depth)

                            check_nesting(
                                statement.body,
                                current_depth
                            )
                            check_nesting(
                                statement.orelse,
                                current_depth
                            )

                        elif isinstance(statement, ast.Try):
                            check_nesting(statement.body, depth)
                            check_nesting(statement.orelse, depth)
                            check_nesting(statement.finalbody, depth)

                            for handler in statement.handlers:
                                check_nesting(handler.body, depth)

                check_nesting(node.body)

                if max_nesting > 3:
                    add_finding(
                        "Excessive Nesting",
                        "Medium",
                        f"Function '{node.name}' has a nesting depth "
                        f"of {max_nesting}.",
                        node.lineno,
                        "Reduce nested conditions using early returns "
                        "or smaller helper functions."
                    )

                # Check unreachable statements inside this function.
                check_unreachable_statements(node.body)

                # Basic SQLite resource management check.
                sqlite_connections = set()
                closed_connections = set()
                context_managed_connections = set()

                for child in walk_current_scope(node):

                    if isinstance(child, ast.Assign):
                        if (
                            isinstance(child.value, ast.Call)
                            and isinstance(child.value.func, ast.Attribute)
                            and isinstance(child.value.func.value, ast.Name)
                            and child.value.func.value.id == "sqlite3"
                            and child.value.func.attr == "connect"
                        ):
                            for target in child.targets:
                                if isinstance(target, ast.Name):
                                    sqlite_connections.add(target.id)

                    if isinstance(child, ast.Call):
                        if (
                            isinstance(child.func, ast.Attribute)
                            and child.func.attr == "close"
                            and isinstance(child.func.value, ast.Name)
                        ):
                            closed_connections.add(child.func.value.id)

                for child in ast.walk(node):
                    if isinstance(child, ast.With):
                        for item in child.items:
                            if (
                                isinstance(item.context_expr, ast.Call)
                                and isinstance(item.context_expr.func, ast.Attribute)
                                and isinstance(item.context_expr.func.value, ast.Name)
                                and item.context_expr.func.value.id == "sqlite3"
                                and item.context_expr.func.attr == "connect"
                                and item.optional_vars
                                and isinstance(item.optional_vars, ast.Name)
                            ):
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
                            f"SQLite connection '{connection_name}' does "
                            "not have a detected close() call or context manager.",
                            node.lineno,
                            "Close the database connection in a finally block "
                            "or use a context manager."
                        )

            # Check exception handling.
            if isinstance(node, ast.ExceptHandler):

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

            # Check obvious dead branches.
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

            # Check oversized classes.
            if isinstance(node, ast.ClassDef):
                methods = [
                    item for item in node.body
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                ]

                if len(methods) > 20:
                    add_finding(
                        "Large Class",
                        "Medium",
                        f"Class '{node.name}' contains {len(methods)} methods.",
                        node.lineno,
                        "Consider splitting the class into smaller classes "
                        "with focused responsibilities."
                    )

        return findings


if __name__ == "__main__":

    sample_code = """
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

    agent = CodeAnalysisAgent()
    results = agent.analyze(sample_code)

    print("\\nCode Analysis Results:")

    for finding in results:
        print("\\n-----------------------------")
        print("Type:", finding["type"])
        print("Severity:", finding["severity"])
        print("Line:", finding["line"])
        print("Message:", finding["message"])
        print("Recommendation:", finding["recommendation"])

    print("\\nTotal Findings:", len(results))
