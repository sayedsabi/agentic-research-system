from typing import Literal
from pydantic import BaseModel, field_validator, model_validator
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI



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

    @model_validator(mode="after")
    def validate_unique_task_descriptions(self):
     descriptions = [
        task.description.strip().casefold()
        for task in self.tasks
    ]

     if len(descriptions) != len(set(descriptions)):
        raise ValueError("Task descriptions must be unique")

     return self


class ResearchPlanner:

    def __init__(self):

        load_dotenv()

        self.llm = ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL"),
            max_output_tokens=512
        )

        self.structured_llm = self.llm.with_structured_output(
            ResearchPlan
        )

    def generate_plan(self, question: str) -> ResearchPlan:

        if not question.strip():
            raise ValueError("Research question cannot be empty")

        prompt = f"""
        You are an expert research planning assistant.

        Break the following research question into
        3 to 5 independent, actionable research tasks.

        Requirements:
        - Each task must investigate a distinct aspect.
        - Avoid duplicate or overlapping tasks.
        - Keep descriptions clear and specific.
        - Assign unique integer task IDs starting from 1.
        - Every task must have pending status.

        Research question:
        {question}
        """

        research_plan = self.structured_llm.invoke(prompt)

        return ResearchPlan.model_validate(research_plan)
  