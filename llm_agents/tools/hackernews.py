import requests
from bs4 import BeautifulSoup
from llm_agents.tools.base import Tool
from typing import Optional

ENDPOINT = "https://hn.algolia.com/api/v1/search_by_date"


def extract_text_from(url: str, max_len: int = 2000) -> str:
    """Fetch text content from a URL and truncate to max_len characters."""
    try:
        html = requests.get(url, timeout=5).text
        soup = BeautifulSoup(html, features="html.parser")
        text = soup.get_text()

        lines = (line.strip() for line in text.splitlines())
        return "\n".join(line for line in lines if line)[:max_len]
    except Exception as e:
        return f"Error fetching URL {url}: {e}"


def search_hn(query: str, crawl_urls: bool = False) -> str:
    """Search Hacker News for top stories related to the query."""
    try:
        params = {"query": query, "tags": "story", "numericFilters": "points>100"}
        response = requests.get(ENDPOINT, params=params, timeout=5)
        response.raise_for_status()
        hits = response.json().get("hits", [])

        results = []
        for hit in hits[:5]:
            title = hit.get("title", "No title")
            url = hit.get("url")
            entry = f"Title: {title}\n"

            if url and crawl_urls:
                entry += f"\tExcerpt: {extract_text_from(url)}\n"
            else:
                objectID = hit.get("objectID")
                if objectID:
                    comments_url = f"{ENDPOINT}?tags=comment,story_{objectID}&hitsPerPage=1"
                    try:
                        comment_resp = requests.get(comments_url, timeout=5)
                        comment_resp.raise_for_status()
                        comment_hit = comment_resp.json().get("hits", [{}])[0]
                        comment_text = comment_hit.get("comment_text", "No comment")
                        entry += f"\tComment: {comment_text}\n"
                    except Exception as e:
                        entry += f"\tComment fetch error: {e}\n"
            results.append(entry)

        return "\n".join(results) if results else "No results found."
    except Exception as e:
        return f"Hacker News search failed: {e}"


class HackerNewsSearchTool(Tool):
    """
    Tool to get insights from Hacker News posts.
    Accepts a query string and returns the top 5 relevant stories with comments or excerpts.
    """

    name = "hackernews_search"
    description = (
        "Get insight from Hacker News users for a specific query. "
        "Input should be a search term (e.g., 'GPT-4'). "
        "Returns recent stories with user comments or excerpts."
    )

    def execute(self, args: dict) -> str:
        query = args.get("query", "")
        crawl_urls = args.get("crawl_urls", False)
        if not query:
            return "No query provided."
        return search_hn(query, crawl_urls)


# Quick test when running the file directly
if __name__ == "__main__":
    hn_tool = HackerNewsSearchTool()
    result = hn_tool.execute({"query": "GPT-4", "crawl_urls": False})
    print(result)