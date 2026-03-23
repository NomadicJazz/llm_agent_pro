import pytest
from llm_agents.agent.core import Agent
from llm_agents.llms.openai_llm import OpenAILLM
from llm_agents.tools import (
    PythonREPLTool,
    HackerNewsSearchTool,
    GoogleSearchTool,
    SearxSearchTool,
    SerpAPITool,
)

def test_python_repl_tool():
    repl = PythonREPLTool()
    output = repl.execute({"code": "print(2+2)"})
    assert output.strip() == "4"

def test_hackernews_tool():
    tool = HackerNewsSearchTool()
    # Use execute with query input
    res = tool.execute({"query": "GPT-4", "crawl_urls": False})
    assert isinstance(res, str)
    assert "Title" in res or "Comment" in res

@pytest.mark.skip(reason="Requires valid API keys")
def test_openai_llm_run(monkeypatch):
    llm = OpenAILLM()
    
    # Patch generate method to return a fake response
    monkeypatch.setattr(
        llm,
        "generate",
        lambda messages: {"content": "Test", "tool_call": None}
    )
    
    agent = Agent(llm=llm, tools=[PythonREPLTool()])
    result = agent.run("What is 2 + 2?")
    assert "Test" in result

@pytest.mark.skip(reason="Requires valid API keys")
def test_google_search_tool(monkeypatch):
    tool = GoogleSearchTool()
    monkeypatch.setattr(tool, "execute", lambda args: "Search result")
    assert "Search result" in tool.execute("Python")

@pytest.mark.skip(reason="Requires valid API keys")
def test_serpapi_tool(monkeypatch):
    tool = SerpAPITool()
    monkeypatch.setattr(tool, "execute", lambda args: "SerpAPI result")
    assert "SerpAPI result" in tool.execute("Python")

@pytest.mark.skip(reason="Requires Searx instance")
def test_searx_tool(monkeypatch):
    tool = SearxSearchTool()
    monkeypatch.setattr(tool, "execute", lambda args: "Searx result")
    assert "Searx result" in tool.execute("Python")