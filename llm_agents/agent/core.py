from llm_agents.agent.loop import AgentLoop
from llm_agents.memory.buffer import ConversationMemory


class Agent:
    def __init__(self, llm, tools):
        self.loop = AgentLoop(
            llm=llm,
            tools=tools,
            memory=ConversationMemory()
        )

    def run(self, query: str):
        return self.loop.run(query)