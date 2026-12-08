from typing import Literal
from pydantic import BaseModel, field_validator, model_validator
from langchain_ollama import ChatOllama


class ResearchTask(BaseModel):
    task_id: int
    description: str
    status: Literal["pending", "completed", "failed"] = "pending"
    @field_validator("description")
    @classmethod
    def validate_description(cls, v):
        if not v.strip():
            raise ValueError("Description cannot be empty")
        return v


class ResearchPlan(BaseModel):
    question: str
    tasks: list[ResearchTask]

    @field_validator("tasks")
    @classmethod
    def validate_tasks(cls, v):
        if not v:
            raise ValueError("Tasks list cannot be empty")
        return v
    @field_validator("question")
    @classmethod
    def validate_question(cls, v):
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v
    @model_validator(mode="after")
    def validate_unique_task_ids(self):
     task_ids = [task.task_id for task in self.tasks]

     if len(task_ids) != len(set(task_ids)):
        raise ValueError("Task IDs must be unique")

     return self

llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)    