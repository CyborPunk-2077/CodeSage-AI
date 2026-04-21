from __future__ import annotations

import ast
from dataclasses import asdict, dataclass


@dataclass
class ASTSummary:
    language: str
    parseable: bool
    syntax_error: str | None
    imports: list[str]
    functions: list[str]
    classes: list[str]
    issues: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


class ASTAnalyzer:
    def analyze(self, code: str, language: str) -> dict:
        if language.lower() != "python":
            return ASTSummary(
                language=language,
                parseable=False,
                syntax_error=None,
                imports=[],
                functions=[],
                classes=[],
                issues=[
                    "AST structural analysis is currently optimized for Python inputs."
                ],
            ).to_dict()

        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            return ASTSummary(
                language=language,
                parseable=False,
                syntax_error=f"Line {exc.lineno}: {exc.msg}",
                imports=[],
                functions=[],
                classes=[],
                issues=["Python parser detected a syntax error before inference."],
            ).to_dict()

        imports: list[str] = []
        functions: list[str] = []
        classes: list[str] = []
        issues: list[str] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                imports.append(module)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node.name)
                if not ast.get_docstring(node):
                    issues.append(f"Function '{node.name}' has no docstring.")
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.Try) and not node.handlers:
                issues.append("Try block found without explicit exception handlers.")

        return ASTSummary(
            language=language,
            parseable=True,
            syntax_error=None,
            imports=sorted(set(imports)),
            functions=functions,
            classes=classes,
            issues=issues,
        ).to_dict()
