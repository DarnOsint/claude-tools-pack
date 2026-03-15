"""ToolSchema: generate Claude tool_use format from Python functions."""

from __future__ import annotations

import inspect
from typing import Any, Callable, get_type_hints


# Mapping from Python types to JSON Schema types.
_TYPE_MAP: dict[type, str] = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
}


def _python_type_to_json_schema(py_type: type) -> dict[str, Any]:
    """Convert a Python type annotation to a JSON Schema snippet."""
    origin = getattr(py_type, "__origin__", None)

    if origin is list:
        args = getattr(py_type, "__args__", ())
        items = _python_type_to_json_schema(args[0]) if args else {}
        return {"type": "array", "items": items}

    if origin is dict:
        return {"type": "object"}

    json_type = _TYPE_MAP.get(py_type, "string")
    return {"type": json_type}


def _parse_docstring_params(docstring: str | None) -> dict[str, str]:
    """Extract parameter descriptions from a Google-style docstring."""
    if not docstring:
        return {}
    descriptions: dict[str, str] = {}
    in_args = False
    for line in docstring.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("args:"):
            in_args = True
            continue
        if in_args:
            if stripped == "" or (not stripped.startswith("-") and ":" not in stripped):
                # End of args section on blank or non-param line.
                if stripped and not stripped[0].isspace():
                    in_args = False
                continue
            # Remove leading dash/whitespace.
            param_line = stripped.lstrip("- ")
            if ":" in param_line:
                name, desc = param_line.split(":", 1)
                # Handle "name (type): description" pattern.
                paren_idx = name.find("(")
                if paren_idx != -1:
                    name = name[:paren_idx]
                descriptions[name.strip()] = desc.strip()
    return descriptions


class ToolSchema:
    """Generate a Claude ``tool_use`` JSON schema from a Python callable."""

    @staticmethod
    def from_function(
        func: Callable[..., Any],
        *,
        name: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Return a Claude-compatible tool definition dict.

        Args:
            func: The Python function to introspect.
            name: Override for the tool name (defaults to ``func.__name__``).
            description: Override for the tool description (defaults to first
                line of the docstring).

        Returns:
            A dict with ``name``, ``description``, and ``input_schema`` keys
            ready to pass to the Claude API ``tools`` parameter.
        """
        sig = inspect.signature(func)
        hints = get_type_hints(func) if hasattr(func, "__annotations__") else {}
        docstring = inspect.getdoc(func) or ""
        param_docs = _parse_docstring_params(docstring)

        tool_name = name or func.__name__
        tool_desc = description or docstring.split("\n")[0] if docstring else tool_name

        properties: dict[str, Any] = {}
        required: list[str] = []

        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            py_type = hints.get(param_name, str)
            prop = _python_type_to_json_schema(py_type)
            if param_name in param_docs:
                prop["description"] = param_docs[param_name]
            properties[param_name] = prop
            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        input_schema: dict[str, Any] = {
            "type": "object",
            "properties": properties,
        }
        if required:
            input_schema["required"] = required

        return {
            "name": tool_name,
            "description": tool_desc,
            "input_schema": input_schema,
        }
