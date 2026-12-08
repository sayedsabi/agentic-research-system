
import pytest

from src.research_agent.planner import ResearchPlan, ResearchTask, ResearchPlanner
from unittest.mock import MagicMock
from pydantic import ValidationError


def test_valid_research_plan():
    task = ResearchTask(
        task_id=1,
        description="Research applications"
    )

    plan = ResearchPlan(
        question="Research small language models",
        tasks=[task]
    )

    assert plan.question == "Research small language models"
    assert len(plan.tasks) == 1
    assert plan.tasks[0].status == "pending"


def test_empty_research_question():
    with pytest.raises(ValueError):
        ResearchPlan(
            question="",
            tasks=[
                ResearchTask(
                    task_id=1,
                    description="Research applications"
                )
            ]
        )


def test_empty_task_description():
    with pytest.raises(ValueError):
        ResearchTask(
            task_id=1,
            description="   "
        )


def test_empty_tasks_list():
    with pytest.raises(ValueError):
        ResearchPlan(
            question="Research small language models",
            tasks=[]
        )


def test_duplicate_task_ids():
    tasks = [
        ResearchTask(task_id=1, description="Research applications"),
        ResearchTask(task_id=1, description="Research limitations")
    ]

    with pytest.raises(ValueError):
        ResearchPlan(
            question="Research small language models",
            tasks=tasks
        )

def test_generate_valid_research_plan():

    # Arrange: Create a fake planner without initialising Gemini
    planner = ResearchPlanner.__new__(ResearchPlanner)

    fake_plan = ResearchPlan(
        question="Research small language models",
        tasks=[
            ResearchTask(
                task_id=1,
                description="Research applications"
            ),
            ResearchTask(
                task_id=2,
                description="Research limitations"
            )
        ]
    )

    planner.structured_llm = MagicMock()
    planner.structured_llm.invoke.return_value = fake_plan

    # Act
    result = planner.generate_plan(
        "Research small language models"
    )

    # Assert
    assert isinstance(result, ResearchPlan)
    assert len(result.tasks) == 2
    assert result.tasks[0].description == "Research applications"

    planner.structured_llm.invoke.assert_called_once()

def test_generate_plan_with_empty_question():
    planner= ResearchPlanner.__new__(ResearchPlanner)
    planner.structured_llm= MagicMock()  
    with pytest.raises(ValueError): 
        result=planner.generate_plan("")
    planner.structured_llm.invoke.assert_not_called()    

def test_generate_plan_when_llm_fails():
    planner= ResearchPlanner.__new__(ResearchPlanner)
    planner.structured_llm= MagicMock()
    planner.structured_llm.invoke.side_effect = RuntimeError("Gemini API unavailable")
    with pytest.raises(RuntimeError):
        result=planner.generate_plan("reaserch llms")

def test_generate_plan_with_invalid_output():      
    fake_plan={
        "question" : "Research LLMs"
    }
    planner=ResearchPlanner.__new__(ResearchPlanner)
    planner.structured_llm=MagicMock()
    planner.structured_llm.invoke.return_value=fake_plan
    with pytest.raises(ValidationError):
        result=planner.generate_plan("Research LLMs") 

def test_generate_plan_with_duplicate_task_descriptions():
    with pytest.raises(ValueError):
        ResearchPlan(
            question="Research small language models",
            tasks=[
                ResearchTask(
                    task_id=1,
                    description="Research applications"
                ),
                ResearchTask(
                    task_id=2,
                    description="Research applications"
                )
            ]
        )
