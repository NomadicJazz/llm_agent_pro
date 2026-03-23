from llm_agents.observability.logging import logger


class AgentLoop:

    def __init__(self, llm, tools, memory):
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.memory = memory

    def run(self, user_input: str):
        self.memory.add("user", user_input)

        while True:
            response = self.llm.generate(self.memory.get())

            if response["tool_call"]:
                tool_call = response["tool_call"]
                tool_name = tool_call.function.name
                args = eval(tool_call.function.arguments)

                logger.info(f"Calling tool: {tool_name} with {args}")

                tool = self.tools.get(tool_name)
                result = tool.execute(args)

                self.memory.add("tool", result)

            else:
                self.memory.add("assistant", response["content"])
                return response["content"]