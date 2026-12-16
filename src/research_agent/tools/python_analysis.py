
import logging
import math
import statistics
from typing import Literal

from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)

AnalysisOperation = Literal["mean", "median", "min", "max", "sum", "count"]


class PythonAnalysisInput(BaseModel):
    values: list[float] = Field(
        description="Numerical values to analyse",
        min_length=1,
    )
    operation: AnalysisOperation = Field(
        description="Statistical operation to perform"
    )

    @field_validator("values")
    @classmethod
    def validate_values(cls, values: list[float]) -> list[float]:
        if not all(math.isfinite(value) for value in values):
            raise ValueError("All values must be finite numbers")
        return values


class PythonAnalysisResult(BaseModel):
    operation: AnalysisOperation
    result: float | int
    count: int


class PythonAnalysisTool:

    def analyze(
        self,
        values: list[float],
        operation: AnalysisOperation,
    ) -> PythonAnalysisResult:

        analysis_input = PythonAnalysisInput(
            values=values,
            operation=operation,
        )

        data = analysis_input.values

        operations = {
            "mean": lambda: statistics.mean(data),
            "median": lambda: statistics.median(data),
            "min": lambda: min(data),
            "max": lambda: max(data),
            "sum": lambda: sum(data),
            "count": lambda: len(data),
        }

        result = operations[analysis_input.operation]()

        logger.info(
            "Completed Python analysis: operation=%s, count=%d",
            analysis_input.operation,
            len(data),
        )

        return PythonAnalysisResult(
            operation=analysis_input.operation,
            result=result,
            count=len(data),
        )
