
import logging

from ddgs import DDGS
from pydantic import BaseModel, Field, HttpUrl, field_validator, ValidationError


logger = logging.getLogger(__name__)


class WebSearchInput(BaseModel):
    query: str = Field(
        min_length=1,
        description="The search query"
    )

    max_results: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Maximum number of search results"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Search query cannot be empty")

        return value


class SearchResult(BaseModel):
    title: str
    url: HttpUrl
    snippet: str


class WebSearchTool:

    def search(
        self,
        query: str,
        max_results: int = 5
    ) -> list[SearchResult]:

        # 1. Validate input
        search_input = WebSearchInput(
            query=query,
            max_results=max_results
        )

        # 2. Execute search
        try:
            raw_results = DDGS().text(
                search_input.query,
                max_results=search_input.max_results
            )

        except Exception as exc:
            logger.exception("DuckDuckGo search failed")
            raise RuntimeError("Web search execution failed") from exc

        # 3. Handle empty results
        if not raw_results:
            logger.info("No search results found for query: %s", search_input.query)
            return []

        # 4. Normalize and validate results
        structured_results = []

        for item in raw_results:
            try:
                result = SearchResult(
                    title=item["title"],
                    url=item["href"],
                    snippet=item["body"]
                )

                structured_results.append(result)

            except (KeyError, TypeError, ValidationError) as exc:
                logger.warning(
                    "Skipping malformed search result: %s",
                    exc
                )
                continue

        # 5. Return standardized results
        return structured_results
