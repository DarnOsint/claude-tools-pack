"""Data tools: JSON, CSV, and SQLite helpers."""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from pathlib import Path
from typing import Any

from ..base import BaseTool


class JSONParser(BaseTool):
    """Parse and query JSON data."""

    name = "json_parser"
    description = "Parse a JSON string and optionally extract a value using a dot-notation path (e.g. 'data.items.0.name')."

    def execute(self, json_string: str, path: str = "") -> str:
        """Parse JSON and optionally extract a nested value.

        Args:
            json_string: The JSON string to parse.
            path: Optional dot-notation path to extract (e.g. "results.0.title").
        """
        try:
            data = json.loads(json_string)
        except json.JSONDecodeError as exc:
            return f"Error parsing JSON: {exc}"

        if not path:
            return json.dumps(data, indent=2, default=str)

        # Walk the path.
        current: Any = data
        for key in path.split("."):
            if isinstance(current, dict):
                if key not in current:
                    return f"Error: key '{key}' not found."
                current = current[key]
            elif isinstance(current, list):
                try:
                    current = current[int(key)]
                except (ValueError, IndexError):
                    return f"Error: invalid list index '{key}'."
            else:
                return f"Error: cannot traverse into {type(current).__name__} with key '{key}'."

        return json.dumps(current, indent=2, default=str) if not isinstance(current, str) else current


class CSVReader(BaseTool):
    """Parse and query CSV data."""

    name = "csv_reader"
    description = "Parse CSV text or a CSV file and return the data as a list of row dicts. Supports optional column filtering."

    def execute(self, csv_text: str = "", file_path: str = "", columns: str = "", max_rows: int = 100) -> str:
        """Parse CSV data.

        Args:
            csv_text: Raw CSV text to parse (use this OR file_path).
            file_path: Path to a CSV file to read.
            columns: Comma-separated list of column names to include (empty = all).
            max_rows: Maximum rows to return.
        """
        try:
            if file_path:
                p = Path(file_path).expanduser().resolve()
                csv_text = p.read_text(encoding="utf-8")

            if not csv_text.strip():
                return "Error: no CSV data provided."

            reader = csv.DictReader(io.StringIO(csv_text))
            filter_cols = [c.strip() for c in columns.split(",") if c.strip()] if columns else []

            rows: list[dict[str, Any]] = []
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                if filter_cols:
                    row = {k: v for k, v in row.items() if k in filter_cols}
                rows.append(dict(row))

            return json.dumps({
                "row_count": len(rows),
                "columns": list(rows[0].keys()) if rows else [],
                "rows": rows,
            }, indent=2)
        except Exception as exc:
            return f"Error: {exc}"


class SQLiteQuery(BaseTool):
    """Execute SQL queries against a SQLite database."""

    name = "sqlite_query"
    description = "Execute a read-only SQL query against a SQLite database file and return the results."

    def execute(self, database: str, query: str, max_rows: int = 100) -> str:
        """Run a SQL query.

        Args:
            database: Path to the SQLite database file.
            query: The SQL query to execute (SELECT only for safety).
        """
        # Safety: only allow SELECT statements.
        q = query.strip().lower()
        if not q.startswith("select") and not q.startswith("pragma") and not q.startswith("explain"):
            return "Error: only SELECT, PRAGMA, and EXPLAIN queries are allowed for safety."

        try:
            p = Path(database).expanduser().resolve()
            if not p.exists():
                return f"Error: database file '{database}' not found."

            conn = sqlite3.connect(str(p))
            conn.row_factory = sqlite3.Row
            try:
                cursor = conn.execute(query)
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = [dict(row) for row in cursor.fetchmany(max_rows)]
                return json.dumps({
                    "columns": columns,
                    "row_count": len(rows),
                    "rows": rows,
                }, indent=2)
            finally:
                conn.close()
        except Exception as exc:
            return f"Error: {exc}"
