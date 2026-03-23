import os
from typing import Any, Dict, List
from llm_agents.tools.base import Tool
from googleapiclient.discovery import build


def _google_search_results(params: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Query the Google Custom Search API and return the results."""
    service = build("customsearch", "v1", developerKey=params["api_key"])
    res = service.cse().list(
        q=params["q"], cx=params["cse_id"], num=params.get("max_results", 10)
    ).execute()
    return res.get("items", [])


def search(query: str, max_results: int = 10) -> str:
    """Perform a Google search using environment variables for API credentials."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    cse_id = os.environ.get("GOOGLE_CSE_ID")

    if not api_key or not cse_id:
        return "Google API key or CSE ID is missing in environment variables."

    params = {"q": query, "cse_id": cse_id, "api_key": api_key, "max_results": max_results}
    try:
        results = _google_search_results(params)
    except Exception as e:
        return f"Google search failed: {e}"

    snippets = [item.get("snippet", "") for item in results]
    return " ".join(snippets) if snippets else "No results found."


class GoogleSearchTool(Tool):
    """
    Tool for searching Google via Custom Search Engine.
    Input: {"query": "your search query"}
    Output: Concatenated top search snippets.
    """

    name = "google_search"
    description = (
        "Get specific information from a search query. "
        "Input should be a dictionary: {'query': 'your question'}. "
        "Returns the top search snippets from Google."
    )

    def execute(self, args: Dict[str, Any]) -> str:
        query = args.get("query", "")
        if not query:
            return "No query provided."
        return search(query)


# Quick test
if __name__ == "__main__":
    tool = GoogleSearchTool()
    result = tool.execute({"query": "Who was the pope in 2023?"})
    print(result)