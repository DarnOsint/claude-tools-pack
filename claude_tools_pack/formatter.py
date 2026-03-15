"""Format tool results for the Claude API."""

from __future__ import annotations

import json
from typing import Any


def format_tool_result(
    tool_use_id: str,
    result: Any,
    *,
    is_error: bool = False,
) -> dict[str, Any]:
    """Format a tool execution result into a Claude API tool_result block.

    Args:
        tool_use_id: The ``id`` from Claude's ``tool_use`` content block.
        result: The value returned by the tool's ``execute`` method.
        is_error: Whether the result represents an error.

    Returns:
        A dict suitable for inclusion in the ``messages`` list as a
        ``tool_result`` content block.
    """
    if isinstance(result, str):
        content = result
    elif isinstance(result, dict) or isinstance(result, list):
        content = json.dumps(result, indent=2, default=str)
    else:
        content = str(result)

    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": content,
        "is_error": is_error,
    }


def format_tool_error(tool_use_id: str, error: Exception) -> dict[str, Any]:
    """Format an exception as a Claude API tool_result error block.

    Args:
        tool_use_id: The ``id`` from Claude's ``tool_use`` content block.
        error: The exception that occurred.

    Returns:
        A dict representing an error tool_result.
    """
    return format_tool_result(
        tool_use_id,
        f"{type(error).__name__}: {error}",
        is_error=True,
    )
