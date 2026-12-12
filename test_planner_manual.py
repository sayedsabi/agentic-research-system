from src.research_agent.planner import ResearchPlanner, ResearchPlan, ResearchTask

research_planner = ResearchPlanner()
research_question = "Research the applications, limitations and future of small language models."
research_plan= research_planner.generate_plan(research_question)
print(research_plan)


from src.research_agent.tools.web_search import WebSearchInput
WebSearchInput(query="latest LLM research")
WebSearchInput(query="   ")
WebSearchInput(query="AI", max_results=15)
WebSearchInput(query="AI")  