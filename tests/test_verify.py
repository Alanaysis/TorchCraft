"""Tests for code verifier."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from torchcraft.engine.stage import StageConfig
from torchcraft.engine.verify import CodeVerifier


def create_stage(**kwargs):
    defaults = {
        "id": "test.01",
        "name": "Test",
        "module": "test",
        "difficulty": "beginner",
        "description": "test",
        "prerequisites": [],
        "hints": {},
        "benchmark": None,
        "required_imports": [],
        "forbidden_imports": [],
    }
    defaults.update(kwargs)
    return StageConfig(**defaults)


def test_syntax_error():
    stage = create_stage()
    verifier = CodeVerifier(stage)
    result = verifier.verify("import torch\nx = ")
    assert result.success is False
    assert len(result.errors) > 0


def test_missing_required_import():
    stage = create_stage(required_imports=["torch"])
    verifier = CodeVerifier(stage)
    result = verifier.verify("x = 1")
    assert result.warnings  # Should have warning about missing torch
    # Should still pass if no forbidden imports and no execution error


def test_forbidden_import():
    stage = create_stage(forbidden_imports=["numpy"])
    verifier = CodeVerifier(stage)
    result = verifier.verify("import numpy as np\nx = 1")
    assert result.success is False


def test_benchmark_pass():
    code = """
import torch
zeros_tensor = torch.zeros(3, 4)
ones_tensor = torch.ones(2, 5)
"""
    stage = create_stage(
        benchmark={
            "zeros_tensor": [3, 4],
            "ones_tensor": [2, 5],
        }
    )
    verifier = CodeVerifier(stage)
    result = verifier.verify(code)
    assert result.success is True


def test_benchmark_fail():
    code = """
import torch
zeros_tensor = torch.zeros(3, 4)
"""
    stage = create_stage(
        benchmark={
            "zeros_tensor": [3, 4],
            "ones_tensor": [2, 5],
        }
    )
    verifier = CodeVerifier(stage)
    result = verifier.verify(code)
    assert result.success is False


def test_execution_error():
    stage = create_stage()
    verifier = CodeVerifier(stage)
    result = verifier.verify("x = torch.randn(3, 4) + undefined_var")
    assert result.success is False


def test_correct_tensor_ops():
    code = """
import torch
a = torch.randn(3, 3)
b = torch.randn(3, 3)
add_result = a + b
"""
    stage = create_stage(benchmark={"add_result": [3, 3]})
    verifier = CodeVerifier(stage)
    result = verifier.verify(code)
    assert result.success is True
