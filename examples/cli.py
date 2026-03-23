# examples/cli.py
import os
from dotenv import load_dotenv
from llm_agents.agent.core import Agent
from llm_agents.llms.openai_llm import OpenAILLM
from llm_agents.tools import (
    PythonREPLTool,
    HackerNewsSearchTool,
    SerpAPITool,
)

def main():
    load_dotenv()

    # Load API keys
    openai_api_key = os.environ.get("OPENAI_API_KEY")
    searx_url = os.environ.get("SEARX_INSTANCE_URL")

    missing_keys = [name for name, val in [
        ("OPENAI_API_KEY", openai_api_key),
        ("SEARX_INSTANCE_URL", searx_url)
    ] if not val]

    if missing_keys:
        raise ValueError(f"Missing environment variables: {', '.join(missing_keys)}")

    # Initialize agent
    agent = Agent(
        llm=OpenAILLM(api_key=openai_api_key),
        tools=[PythonREPLTool(), HackerNewsSearchTool(), SerpAPITool()]
    )

    # Interactive loop
    while True:
        try:
            query = input(">> ").strip()
            if query.lower() in {"exit", "quit"}:
                print("Exiting agent.")
                break

            result = agent.run(query)
            print(f"Final answer: {result}\n")

        except KeyboardInterrupt:
            print("\nExiting agent.")
            break

if __name__ == "__main__":
    main()
    