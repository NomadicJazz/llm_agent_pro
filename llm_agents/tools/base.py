# llm_agents/tools/base.py

from abc import ABC, abstractmethod


class Tool(ABC):
    name: str
    description: str

    @abstractmethod
    def execute(self, args: dict) -> str:
        pass