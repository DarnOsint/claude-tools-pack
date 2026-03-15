"""File tools: read, write, and list files."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from ..base import BaseTool


class FileRead(BaseTool):
    """Read the contents of a file."""

    name = "file_read"
    description = "Read and return the contents of a file at the given path."

    def execute(self, path: str, encoding: str = "utf-8", max_bytes: int = 500_000) -> str:
        """Read a file.

        Args:
            path: Absolute or relative path to the file.
            encoding: Text encoding to use.
            max_bytes: Maximum number of bytes to read.
        """
        try:
            p = Path(path).expanduser().resolve()
            if not p.is_file():
                return f"Error: '{path}' is not a file or does not exist."
            size = p.stat().st_size
            if size > max_bytes:
                content = p.read_text(encoding=encoding)[:max_bytes]
                return content + f"\n... [truncated, file is {size} bytes]"
            return p.read_text(encoding=encoding)
        except Exception as exc:
            return f"Error: {exc}"


class FileWrite(BaseTool):
    """Write content to a file."""

    name = "file_write"
    description = "Write content to a file, creating it (and parent directories) if necessary."

    def execute(self, path: str, content: str, encoding: str = "utf-8", append: bool = False) -> str:
        """Write to a file.

        Args:
            path: Absolute or relative path for the file.
            content: The text content to write.
            encoding: Text encoding to use.
            append: If true, append to the file instead of overwriting.
        """
        try:
            p = Path(path).expanduser().resolve()
            p.parent.mkdir(parents=True, exist_ok=True)
            mode = "a" if append else "w"
            with p.open(mode, encoding=encoding) as f:
                f.write(content)
            return f"Successfully wrote {len(content)} characters to {p}"
        except Exception as exc:
            return f"Error: {exc}"


class FileList(BaseTool):
    """List files in a directory."""

    name = "file_list"
    description = "List files and directories at the given path, with optional glob pattern filtering."

    def execute(self, path: str = ".", pattern: str = "*", recursive: bool = False) -> str:
        """List directory contents.

        Args:
            path: Directory path to list.
            pattern: Glob pattern to filter entries (e.g. "*.py").
            recursive: Whether to search recursively.
        """
        try:
            p = Path(path).expanduser().resolve()
            if not p.is_dir():
                return f"Error: '{path}' is not a directory."

            if recursive:
                entries = sorted(p.rglob(pattern))
            else:
                entries = sorted(p.glob(pattern))

            items: list[dict[str, Any]] = []
            for entry in entries[:500]:  # cap to avoid huge outputs
                items.append({
                    "name": entry.name,
                    "path": str(entry),
                    "type": "directory" if entry.is_dir() else "file",
                    "size": entry.stat().st_size if entry.is_file() else None,
                })

            return json.dumps(items, indent=2)
        except Exception as exc:
            return f"Error: {exc}"
