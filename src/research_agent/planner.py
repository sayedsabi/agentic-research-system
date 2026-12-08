from typing import Literal
from pydantic import BaseModel, field_validator


class ResearchTask(BaseModel):
    task_id: int
    description: str
    status: Literal["pending", "completed", "failed"] = "pending"


class ResearchPlan(BaseModel):
    question: str
    tasks: list[ResearchTask]

    @field_validator("tasks")
    @classmethod
    def validate_tasks(cls, v):
        if not v:
            raise ValueError("Tasks list cannot be empty")
        return v