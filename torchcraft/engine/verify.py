"""Code verification and validation."""

import ast
from typing import Optional, List, Any
from dataclasses import dataclass, field

from .stage import StageConfig


@dataclass
class ValidationResult:
    success: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    output: str = ""
    metrics: dict = field(default_factory=dict)


class CodeVerifier:
    """Verifies user code against stage requirements."""

    def __init__(self, stage: StageConfig):
        self.stage = stage

    def verify(self, code: str) -> ValidationResult:
        result = ValidationResult(success=True)
        static_result = self._static_check(code)
        result.errors.extend(static_result.errors)
        result.warnings.extend(static_result.warnings)
        if static_result.errors:
            result.success = False
            return result
        exec_result = self._execute(code)
        result.errors.extend(exec_result.errors)
        result.warnings.extend(exec_result.warnings)
        result.output = exec_result.output
        result.metrics.update(exec_result.metrics)
        if exec_result.errors:
            result.success = False
        if self.stage.benchmark:
            bench_result = self._check_benchmark(exec_result.metrics, exec_result.globals)
            result.success = result.success and bench_result
            if not bench_result:
                result.errors.append("Benchmark check failed")
        return result

    def _static_check(self, code: str) -> ValidationResult:
        result = ValidationResult(success=True)
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            result.success = False
            result.errors.append(f"Syntax error: {e}")
            return result

        imported_modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported_modules.add(node.module.split(".")[0])

        if self.stage.required_imports:
            missing = [m for m in self.stage.required_imports if m not in imported_modules]
            if missing:
                result.warnings.append(f"Missing required imports: {missing}")

        if self.stage.forbidden_imports:
            found_forbidden = [m for m in self.stage.forbidden_imports if m in imported_modules]
            if found_forbidden:
                result.errors.append(f"Forbidden imports detected: {found_forbidden}")
                result.success = False

        return result

    def _execute(self, code: str) -> ValidationResult:
        result = ValidationResult(success=True)
        import io
        from contextlib import redirect_stdout, redirect_stderr

        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        try:
            ns = {"__builtins__": __builtins__, "torch": __import__("torch"), "nn": __import__("torch.nn")}
            exec(compile(code, "<stage>", "exec"), ns)
            result.output = stdout_buf.getvalue()
            result.globals = ns
        except Exception as e:
            result.errors.append(f"Execution error: {type(e).__name__}: {e}")
            result.output = stderr_buf.getvalue()
            result.globals = {}
            result.success = False
        return result

    def _check_benchmark(self, metrics: dict, globals: dict = None) -> bool:
        if not self.stage.benchmark:
            return True
        benchmark = self.stage.benchmark
        for key, expected in benchmark.items():
            actual = metrics.get(key)
            if actual is not None:
                if not self._compare_metric(key, actual, expected):
                    return False
                continue

            # Try to extract from globals (tensor variables)
            if globals and key in globals:
                val = globals[key]
                import torch
                if isinstance(val, torch.Tensor):
                    if isinstance(expected, int) and len(val.shape) == 1:
                        actual = len(val)
                    else:
                        actual = list(val.shape)
                    if not self._compare_metric(key, actual, expected):
                        return False
            else:
                return False
        return True

    def _compare_metric(self, key: str, actual, expected) -> bool:
        if isinstance(expected, dict):
            if "eq" in expected and actual != expected["eq"]:
                return False
            if "min" in expected and actual < expected["min"]:
                return False
            if "max" in expected and actual > expected["max"]:
                return False
            if "gt" in expected and actual <= expected["gt"]:
                return False
            if "lt" in expected and actual >= expected["lt"]:
                return False
            return True
        elif isinstance(expected, (int, float)):
            return actual == expected
        elif isinstance(expected, list):
            return list(actual) == expected
        elif callable(expected):
            return expected(actual)
        return False
