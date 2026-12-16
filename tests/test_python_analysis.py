
import math

import pytest
from pydantic import ValidationError

from src.research_agent.tools.python_analysis import (
    PythonAnalysisTool,
)


@pytest.fixture
def tool():
    return PythonAnalysisTool()


@pytest.mark.parametrize(
    ("operation", "expected"),
    [
        ("mean", 30.0),
        ("median", 30.0),
        ("min", 10.0),
        ("max", 50.0),
        ("sum", 150.0),
        ("count", 5),
    ],
)
def test_analysis_operations(tool, operation, expected):
    result = tool.analyze(
        values=[10, 20, 30, 40, 50],
        operation=operation,
    )

    assert result.operation == operation
    assert result.result == expected
    assert result.count == 5


def test_analysis_with_negative_values(tool):
    result = tool.analyze(
        values=[-10, 0, 10],
        operation="mean",
    )

    assert result.result == 0.0


def test_analysis_with_single_value(tool):
    result = tool.analyze(
        values=[42],
        operation="mean",
    )

    assert result.result == 42.0
    assert result.count == 1


def test_empty_values_are_rejected(tool):
    with pytest.raises(ValidationError):
        tool.analyze(
            values=[],
            operation="mean",
        )


def test_unsupported_operation_is_rejected(tool):
    with pytest.raises(ValidationError):
        tool.analyze(
            values=[1, 2, 3],
            operation="variance",
        )


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_values_are_rejected(tool, invalid_value):
    with pytest.raises(ValidationError):
        tool.analyze(
            values=[1, invalid_value, 3],
            operation="mean",
        )
