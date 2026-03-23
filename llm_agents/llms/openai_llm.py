import os
from openai import OpenAI
from llm_agents.llms.base import BaseLLM


class OpenAILLM(BaseLLM):
    def __init__(self, model="gpt-4o-mini", api_key: str = None):
        # Use provided api_key or fallback to environment variable
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY not found. Add it to your .env file or pass api_key explicitly."
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model

    def generate(self, messages):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=[{
                "type": "function",
                "function": {
                    "name": "python_repl",
                    "description": "Execute Python code",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "code": {"type": "string"}
                        },
                        "required": ["code"]
                    }
                }
            }]
        )

        message = response.choices[0].message

        return {
            "content": message.content,
            "tool_call": message.tool_calls[0] if message.tool_calls else None
        }