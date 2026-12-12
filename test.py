from src.research_agent.tools.web_search import WebSearchTool, WebSearchInput, SearchResult
tool=WebSearchTool()
results=tool.search("Python programming", max_results=3)
print(results)