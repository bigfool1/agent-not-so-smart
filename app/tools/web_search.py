"""DuckDuckGo 网页搜索工具"""
import httpx
from pydantic import BaseModel, Field

from .registry import tool


class WebSearchInput(BaseModel):
    query: str = Field(..., description="The search query to look up")


@tool(
    name="web_search",
    description="Search the web for information using DuckDuckGo and return results.",
    input_model=WebSearchInput,
)
def web_search(params: WebSearchInput) -> str:
    try:
        resp = httpx.get(
            "https://api.duckduckgo.com/",
            params={"q": params.query, "format": "json", "no_html": "1"},
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
        abstract = data.get("AbstractText", "")
        if abstract:
            return abstract
        related = data.get("RelatedTopics", [])
        results = []
        for topic in related[:5]:
            if isinstance(topic, dict) and "Text" in topic:
                results.append(topic["Text"])
        if results:
            return "\n".join(results)
        return f"No results found for '{params.query}'."
    except httpx.RequestError as e:
        return f"Search failed due to network error: {e}"
    except Exception as e:
        return f"Search failed: {e}"
