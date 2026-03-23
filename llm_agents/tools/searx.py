import os
import requests
import json
from typing import Any, Dict
from llm_agents.tools.base import Tool


def _searx_search_results(params: Dict[str, Any]) -> Dict[str, Any]:
    """Perform a Searx search and return the JSON response."""
    search_params = {
        "q": params['q'],
        "safesearch": 1 if params.get('safesearch') else 0,
        "format": "json",
    }

    try:
        res = requests.post(params['instance_url'], data=search_params, timeout=5)
        res.raise_for_status()
        json_results = res.json()
    except Exception as e:
        return {"error": str(e)}

    return json_results


def search(query: str) -> str:
    """Run a Searx search using SEARX_INSTANCE_URL from environment variables."""
    instance_url = os.environ.get("SEARX_INSTANCE_URL")
    if not instance_url:
        return "SEARX_INSTANCE_URL is missing in environment variables."

    params = {
        "q": query,
        "instance_url": instance_url,
        "safesearch": True,
        "max_results": 10
    }

    res = _searx_search_results(params)

    if "error" in res:
        return f"Error from Searx: {res['error']}"

    if (not res or 
        (len(res.get("answers", [])) == 0 and
         len(res.get("infoboxes", [])) == 0 and
         len(res.get("results", [])) == 0)):
        return "No good Searx Search Result was found"

    # Collect content
    contents = []

    for key in ["answers", "infoboxes", "results"]:
        for item in res.get(key, []):
            if "content" in item:
                contents.append(item["content"])

    return " ".join(contents) if contents else "No good Searx Search Result was found"


class SearxSearchTool(Tool):
    """Tool for performing searches via Searx."""

    name = "searx_search"
    description = (
        "Get specific information from a search query using a Searx instance. "
        "Input: {'query': 'your question'}; Output: top results' content."
    )

    def execute(self, args: Dict[str, str]) -> str:
        query = args.get("query", "").strip()
        if not query:
            return "No query provided."
        return search(query)


# Quick test
if __name__ == "__main__":
    tool = SearxSearchTool()
    result = tool.execute({"query": "Who was the pope in 2023?"})
    print(result)