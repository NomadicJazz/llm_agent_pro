import os
import sys
import tempfile
from pathlib import Path
from typing import Generator, Dict, Any
from unittest.mock import Mock, MagicMock

import pytest

# Ensure llm_agents is importable from project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_tool():
    """Create a generic mock tool for testing."""
    tool = Mock()
    tool.name = "mock_tool"
    tool.description = "A mock tool for testing"
    tool.use = Mock(return_value="Mock result")
    return tool


@pytest.fixture
def dummy_llm():
    """Provide a dummy LLM that subclasses BaseLLM and returns fixed output."""
    from llm_agents.llms.base import BaseLLM

    class DummyLLM(BaseLLM):
        def generate(self, messages):
            return {"content": "Test response", "tool_call": None}

    return DummyLLM()


@pytest.fixture(autouse=True)
def set_env_vars(monkeypatch):
    """Set dummy environment variables for tests."""
    test_env = {
        "OPENAI_API_KEY": "test-openai-key",
        "GOOGLE_API_KEY": "test-google-key",
        "GOOGLE_CSE_ID": "test-cse-id",
        "SERPAPI_API_KEY": "test-serpapi-key",
        "SEARX_INSTANCE_URL": "https://test-searx-instance.com"
    }
    for key, val in test_env.items():
        monkeypatch.setenv(key, val)
    yield
    for key in test_env:
        monkeypatch.delenv(key, raising=False)