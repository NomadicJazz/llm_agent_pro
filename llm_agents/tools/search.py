import os
import sys
from typing import Any, Dict

from llm_agents.tools.base import Tool
from serpapi import GoogleSearch


class HiddenPrints:
    """Context manager to hide prints."""

    def __enter__(self) -> None:
        self._original_stdout = sys.stdout
        sys.stdout = open(os.devnull, "w")

    def __exit__(self, *_: Any) -> None:
        sys.stdout.close()
        sys.stdout = self._original_stdout


def _process_response(res: dict) -> str:
    """Process response from SerpAPI."""
    if "error" in res:
        return f"Got error from SerpAPI: {res['error']}"
    
    if "answer_box" in res:
        box = res["answer_box"]
        if "answer" in box:
            return box["answer"]
        if "snippet" in box:
            return box["snippet"]
        if "snippet_highlighted_words" in box:
            return box["snippet_highlighted_words"][0]

    if "sports_results" in res and "game_spotlight" in res["sports_results"]:
        return res["sports_results"]["game_spotlight"]

    if "knowledge_graph" in res and "description" in res["knowledge_graph"]:
        return res["knowledge_graph"]["description"]

    if "organic_results" in res and len(res["organic_results"]) > 0:
        return res["organic_results"][0].get("snippet", "")

    return "No good search result found."


def search(query: str) -> str:
    """Run a SerpAPI search using SERPAPI_API_KEY from env variables."""
    api_key = os.environ.get("SERPAPI_API_KEY")
    if not api_key:
        return "SERPAPI_API_KEY is missing in environment variables."

    params = {
        "engine": "google",
        "google_domain": "google.com",
        "gl": "us",
        "hl": "en",
        "q": query,
        "api_key": api_key,
    }

    with HiddenPrints():
        search_obj = GoogleSearch(params)
        res = search_obj.get_dict()

    return _process_response(res)


class SerpAPITool(Tool):
    """Tool for performing searches via SerpAPI."""

    name = "serp_api"
    description = (
        "Get specific information from a search query using SerpAPI. "
        "Input: {'query': 'your question'}; Output: Top search snippet."
    )

    def execute(self, args: Dict[str, str]) -> str:
        query = args.get("query", "").strip()
        if not query:
            return "No query provided."
        return search(query)


# Quick test
if __name__ == "__main__":
    tool = SerpAPITool()
    result = tool.execute({"query": "Who is the pope in 2023?"})
    print(result)