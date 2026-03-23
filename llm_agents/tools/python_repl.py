import sys
from io import StringIO
from typing import Dict, Optional
from llm_agents.tools.base import Tool


class PythonREPL:
    """Simulates a standalone Python REPL."""

    def __init__(self, globals_: Optional[Dict] = None, locals_: Optional[Dict] = None):
        self.globals = globals_ or {}
        self.locals = locals_ or {}

    def run(self, command: str) -> str:
        """Execute Python code and return printed output or exception."""
        old_stdout = sys.stdout
        sys.stdout = mystdout = StringIO()
        try:
            exec(command, self.globals, self.locals)
            sys.stdout = old_stdout
            output = mystdout.getvalue()
        except Exception as e:
            sys.stdout = old_stdout
            output = str(e)
        return output


def _get_default_repl() -> PythonREPL:
    return PythonREPL(globals_=globals(), locals_=None)


class PythonREPLTool(Tool):
    """
    Tool for executing Python code in a REPL environment.
    Input: {"code": "python code here"}
    Output: Printed result or exception.
    """

    name = "python_repl"
    description = (
        "A Python shell. Input a valid Python command as {'code': '...'} "
        "and get the printed output or any errors."
    )

    def __init__(self):
        self.repl = _get_default_repl()

    def execute(self, args: Dict[str, str]) -> str:
        code = args.get("code", "").strip()
        if not code:
            return "No code provided."
        return self.repl.run(code)


# Quick test
if __name__ == "__main__":
    tool = PythonREPLTool()
    result = tool.execute({"code": "print(5 * 7)"})
    print(result)  # Should output: 35