# llm_agents/schemas/tool_call.py

from pydantic import BaseModel
from typing import Dict, Any


class ToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]