import logging

import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field, HttpUrl, field_validator, ValidationError

logger = logging.getLogger(__name__)

class WebPageReaderInput(BaseModel):
    url: HttpUrl=Field(description="The URL of the webpage to retrieve")

class WebpageContent(BaseModel):    
    url:HttpUrl
    title: str
    content: str

class WebpageReaderTool:
    def read(self,url:str)->WebpageContent:
        reader_input=WebPageReaderInput(url=url)
        try:
            response=httpx.get(
                str(reader_input.url),
                timeout=15.0,
                follow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (compatible; ResearchAgent/1.0)"}
            )

            response.raise_for_status()
        except httpx.TimeoutException as exc:
            logger.warning("Webpage retrieval timed out: %s", reader_input.url)
            raise RuntimeError("Webpage retrieval timed out") from exc

        except httpx.HTTPStatusError as exc:
            logger.warning("HTTP error retrieving webpage: %s", exc)
            raise RuntimeError(
                f"Webpage returned HTTP status {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            logger.exception("Webpage request failed")
            raise RuntimeError("Failed to retrieve webpage") from exc   

         # 3. Parse HTML
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove elements that do not contain useful page text
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        title = soup.title.get_text(strip=True) if soup.title else ""

        content = soup.get_text(separator=" ", strip=True)

        # 4. Validate extracted content
        if not content:
            raise ValueError("No readable content found on webpage")

        # 5. Return structured output
        return WebpageContent(
            url=reader_input.url,
            title=title,
            content=content
        )
 
