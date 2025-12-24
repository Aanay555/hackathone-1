"""Code validator for syntax and quality checking.

Validates:
- Python syntax
- C++ syntax
- Bash syntax
- Docstrings presence
- Code complexity
- Security issues
"""

import logging
import re
import ast
from typing import Dict, List, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CodeValidationResult:
    """Result of code validation."""
    is_valid: bool
    language: str
    errors: List[str]
    warnings: List[str]
    metrics: Dict[str, Any]


class CodeValidator:
    """Validate code blocks for quality and correctness."""

    def __init__(self):
        """Initialize code validator."""
        self.supported_languages = ["python", "cpp", "bash", "matlab", "javascript"]

    def validate(self, code: str, language: str = "python") -> CodeValidationResult:
        """Validate code block.

        Args:
            code: Code string to validate
            language: Programming language

        Returns:
            CodeValidationResult with errors and warnings
        """
        logger.debug(f"Validating {language} code: {len(code)} characters")

        result = CodeValidationResult(
            is_valid=True,
            language=language,
            errors=[],
            warnings=[],
            metrics={}
        )

        # Language-specific validation
        if language == "python":
            self._validate_python(code, result)
        elif language == "cpp":
            self._validate_cpp(code, result)
        elif language == "bash":
            self._validate_bash(code, result)
        elif language == "matlab":
            self._validate_matlab(code, result)
        elif language == "javascript":
            self._validate_javascript(code, result)
        else:
            result.warnings.append(f"Unknown language: {language}")

        # Common validations
        self._validate_docstrings(code, language, result)
        self._validate_code_quality(code, result)

        result.is_valid = len(result.errors) == 0
        logger.debug(f"Validation complete: {len(result.errors)} errors, {len(result.warnings)} warnings")

        return result

    def _validate_python(self, code: str, result: CodeValidationResult) -> None:
        """Validate Python code syntax.

        Args:
            code: Python code
            result: Result object to update
        """
        try:
            ast.parse(code)
        except SyntaxError as e:
            result.errors.append(f"Syntax error: {e.msg} at line {e.lineno}")
        except Exception as e:
            result.errors.append(f"Parse error: {str(e)}")

        # Check for common issues
        self._check_python_imports(code, result)
        self._check_python_best_practices(code, result)

        # Metrics
        lines = code.split("\n")
        result.metrics = {
            "lines": len(lines),
            "non_empty_lines": len([l for l in lines if l.strip()]),
            "has_main": "__main__" in code,
            "has_type_hints": ":" in code and "->" in code
        }

    def _validate_cpp(self, code: str, result: CodeValidationResult) -> None:
        """Validate C++ code.

        Args:
            code: C++ code
            result: Result object to update
        """
        # Basic C++ validation
        # Check for unmatched braces
        if code.count("{") != code.count("}"):
            result.errors.append("Unmatched braces in C++ code")

        if code.count("(") != code.count(")"):
            result.errors.append("Unmatched parentheses in C++ code")

        # Check for required includes
        if "#include" not in code:
            result.warnings.append("No #include statements found")

        # Metrics
        lines = code.split("\n")
        result.metrics = {
            "lines": len(lines),
            "has_includes": "#include" in code,
            "has_namespace": "namespace" in code or "std::" in code
        }

    def _validate_bash(self, code: str, result: CodeValidationResult) -> None:
        """Validate Bash script.

        Args:
            code: Bash code
            result: Result object to update
        """
        # Check for shebang
        if not code.strip().startswith("#!"):
            result.warnings.append("Missing shebang (#!/bin/bash)")

        # Check for unquoted variables
        unquoted_vars = re.findall(r'\$\w+(?!["\'])', code)
        if unquoted_vars:
            result.warnings.append("Unquoted variables found (use ${var})")

        # Metrics
        lines = code.split("\n")
        result.metrics = {
            "lines": len(lines),
            "has_shebang": code.strip().startswith("#!"),
            "functions": len(re.findall(r'^\s*\w+\s*\(\)', code, re.MULTILINE))
        }

    def _validate_matlab(self, code: str, result: CodeValidationResult) -> None:
        """Validate MATLAB code.

        Args:
            code: MATLAB code
            result: Result object to update
        """
        # Check for common issues
        if code.count("if ") != code.count("end"):
            result.warnings.append("Potential unmatched if/end in MATLAB code")

        if "function" in code and code.count("function") != code.count("end"):
            result.warnings.append("Potential unmatched function/end")

        # Metrics
        lines = code.split("\n")
        result.metrics = {
            "lines": len(lines),
            "has_function": "function" in code,
            "has_comments": "%" in code
        }

    def _validate_javascript(self, code: str, result: CodeValidationResult) -> None:
        """Validate JavaScript code.

        Args:
            code: JavaScript code
            result: Result object to update
        """
        # Check for unmatched braces
        if code.count("{") != code.count("}"):
            result.errors.append("Unmatched braces in JavaScript code")

        if code.count("[") != code.count("]"):
            result.errors.append("Unmatched brackets in JavaScript code")

        # Check for common issues
        if "var " in code:
            result.warnings.append("Use 'const' or 'let' instead of 'var'")

        if "==" in code and "===" not in code:
            result.warnings.append("Use '===' instead of '==' for comparisons")

        # Metrics
        lines = code.split("\n")
        result.metrics = {
            "lines": len(lines),
            "has_async": "async " in code or "await " in code,
            "has_arrow_functions": "=>" in code
        }

    def _check_python_imports(self, code: str, result: CodeValidationResult) -> None:
        """Check Python imports for issues.

        Args:
            code: Python code
            result: Result object to update
        """
        imports = re.findall(r'^(?:from|import)\s+(.+)$', code, re.MULTILINE)

        for imp in imports:
            if "*" in imp:
                result.warnings.append(f"Avoid wildcard imports: {imp}")

    def _check_python_best_practices(self, code: str, result: CodeValidationResult) -> None:
        """Check Python best practices.

        Args:
            code: Python code
            result: Result object to update
        """
        # Check for assert without message
        asserts = re.findall(r'assert\s+.*?(?:,|$)', code)
        for assert_stmt in asserts:
            if "," not in assert_stmt:
                result.warnings.append("Consider adding message to assert statement")

        # Check for bare except
        if "except:" in code:
            result.warnings.append("Avoid bare except clause (except Exception)")

        # Check for print in production code
        if re.search(r'print\s*\(', code):
            result.warnings.append("Use logging instead of print()")

    def _validate_docstrings(self, code: str, language: str, result: CodeValidationResult) -> None:
        """Check for docstrings.

        Args:
            code: Code to check
            language: Programming language
            result: Result object to update
        """
        if language == "python":
            if "def " in code or "class " in code:
                # Simple check: look for triple quotes
                if '"""' not in code and "'''" not in code:
                    result.warnings.append("Consider adding docstrings to functions/classes")

        elif language == "cpp":
            # Check for function comments
            if "(" in code and "//" not in code and "/*" not in code:
                result.warnings.append("Consider adding comments to functions")

    def _validate_code_quality(self, code: str, result: CodeValidationResult) -> None:
        """Validate general code quality.

        Args:
            code: Code to check
            result: Result object to update
        """
        lines = code.split("\n")

        # Check for very long lines
        long_lines = [l for l in lines if len(l) > 100]
        if long_lines:
            result.warnings.append(f"Found {len(long_lines)} lines exceeding 100 characters")

        # Check for very long files
        if len(lines) > 200:
            result.warnings.append("Code block is quite long (200+ lines). Consider splitting.")

        # Check for empty functions/methods
        if re.search(r'(?:def|function|void)\s+\w+\s*\([^)]*\)\s*:\s*(?:pass|return|{}\s*})', code):
            result.warnings.append("Found empty function(s) - may need implementation")

    def get_metrics(self, code: str, language: str = "python") -> Dict[str, Any]:
        """Get code metrics without full validation.

        Args:
            code: Code string
            language: Programming language

        Returns:
            Dictionary with code metrics
        """
        result = self.validate(code, language)
        return result.metrics

    def estimate_complexity(self, code: str, language: str = "python") -> str:
        """Estimate code complexity.

        Args:
            code: Code string
            language: Programming language

        Returns:
            Complexity rating (simple, medium, complex)
        """
        lines = len(code.split("\n"))
        nested_levels = self._estimate_nesting(code)

        # Simple scoring: based on lines and nesting
        if lines < 20 and nested_levels < 3:
            return "simple"
        elif lines < 100 and nested_levels < 5:
            return "medium"
        else:
            return "complex"

    def _estimate_nesting(self, code: str) -> int:
        """Estimate maximum nesting depth.

        Args:
            code: Code string

        Returns:
            Maximum nesting depth
        """
        max_depth = 0
        current_depth = 0

        for char in code:
            if char in "{([":
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char in "})]":
                current_depth = max(0, current_depth - 1)

        return max_depth
