"""BaseTool: abstract base class for all Claude tools."""

from __future__ import annotations

import abc
from typing import Any

from .schema import ToolSchema


class BaseTool(abc.ABC):
    """Abstract base class that every tool must extend.

    Subclasses must set ``name`` and ``description`` and implement
    ``execute(**kwargs)``.  The ``input_schema`` is derived automatically
    from the ``execute`` method's signature via :class:`ToolSchema`.
    """

    name: str = ""
    description: str = ""

    @abc.abstractmethod
    def execute(self, **kwargs: Any) -> Any:
        """Run the tool and return a result."""
        ...

    @property
    def input_schema(self) -> dict[str, Any]:
        """Return the JSON Schema for this tool's inputs."""
        schema = ToolSchema.from_function(
            self.execute, name=self.name, description=self.description
        )
        return schema["input_schema"]

    def to_claude_schema(self) -> dict[str, Any]:
        """Return the full Claude ``tool_use`` schema dict."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r}>"
