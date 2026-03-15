"""ToolRegistry: register, discover, and execute tools."""

from __future__ import annotations

from typing import Any

from .base import BaseTool


class ToolRegistry:
    """Central registry that manages available tools.

    Usage::

        registry = ToolRegistry()
        registry.register_all()          # load every built-in tool
        schemas = registry.get_schemas_for_claude()
        result  = registry.execute_tool_call("calculator", {"expression": "1+1"})
    """

    def __init__(self) -> None:
        self.tools: dict[str, BaseTool] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, tool: BaseTool) -> None:
        """Register a single tool instance."""
        self.tools[tool.name] = tool

    def register_all(self) -> None:
        """Register every built-in tool shipped with the package."""
        from .tools.calculator import Calculator, DateCalculator, UnitConverter
        from .tools.data import CSVReader, JSONParser, SQLiteQuery
        from .tools.file import FileList, FileRead, FileWrite
        from .tools.system import GetEnvVar, RunCommand, SystemInfo
        from .tools.text import Summarize, Translate, WordCount
        from .tools.web import WebFetch, WebSearch

        builtin_tools: list[BaseTool] = [
            Calculator(),
            UnitConverter(),
            DateCalculator(),
            WebFetch(),
            WebSearch(),
            FileRead(),
            FileWrite(),
            FileList(),
            WordCount(),
            Summarize(),
            Translate(),
            JSONParser(),
            CSVReader(),
            SQLiteQuery(),
            RunCommand(),
            GetEnvVar(),
            SystemInfo(),
        ]
        for tool in builtin_tools:
            self.register(tool)

    # ------------------------------------------------------------------
    # Schema helpers
    # ------------------------------------------------------------------

    def get_schemas_for_claude(self) -> list[dict[str, Any]]:
        """Return a list of tool schemas formatted for the Claude API."""
        return [tool.to_claude_schema() for tool in self.tools.values()]

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def execute_tool_call(
        self, tool_name: str, tool_input: dict[str, Any]
    ) -> Any:
        """Look up a tool by name and execute it.

        Args:
            tool_name: The name of the registered tool.
            tool_input: The input dict (matches the tool's ``input_schema``).

        Returns:
            The tool's return value.

        Raises:
            KeyError: If no tool with *tool_name* is registered.
        """
        if tool_name not in self.tools:
            raise KeyError(
                f"Unknown tool {tool_name!r}. "
                f"Available: {', '.join(sorted(self.tools))}"
            )
        return self.tools[tool_name].execute(**tool_input)

    def list_tools(self) -> list[str]:
        """Return sorted list of registered tool names."""
        return sorted(self.tools)

    def __len__(self) -> int:
        return len(self.tools)

    def __contains__(self, name: str) -> bool:
        return name in self.tools
