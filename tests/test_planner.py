
import pytest

from src.research_agent.planner import ResearchPlan, ResearchTask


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
