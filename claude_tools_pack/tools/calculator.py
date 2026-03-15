"""Calculator tools: arithmetic, unit conversion, and date math."""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta
from typing import Any

from ..base import BaseTool


class Calculator(BaseTool):
    """Evaluate mathematical expressions safely."""

    name = "calculator"
    description = "Evaluate a mathematical expression and return the result. Supports basic arithmetic, exponents, and common math functions (sin, cos, sqrt, log, etc.)."

    # Whitelist of safe names for eval.
    _SAFE_NAMES: dict[str, Any] = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
        "pow": pow,
        "int": int,
        "float": float,
        # math module helpers
        "pi": math.pi,
        "e": math.e,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "ceil": math.ceil,
        "floor": math.floor,
        "factorial": math.factorial,
    }

    def execute(self, expression: str) -> str:
        """Evaluate a math expression.

        Args:
            expression: A mathematical expression to evaluate (e.g. "2 + 2", "sqrt(16)").
        """
        # Basic sanitisation: reject obvious code-injection attempts.
        if any(kw in expression for kw in ("import", "__", "exec", "eval", "open")):
            return "Error: expression contains disallowed keywords."

        try:
            result = eval(expression, {"__builtins__": {}}, self._SAFE_NAMES)  # noqa: S307
            return str(result)
        except Exception as exc:
            return f"Error: {exc}"


class UnitConverter(BaseTool):
    """Convert between common units."""

    name = "unit_converter"
    description = "Convert a numeric value from one unit to another. Supports length, weight, temperature, and volume."

    # Conversion factors to a canonical base unit per category.
    _LENGTH = {
        "m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001,
        "mi": 1609.344, "yd": 0.9144, "ft": 0.3048, "in": 0.0254,
    }
    _WEIGHT = {
        "kg": 1.0, "g": 0.001, "mg": 1e-6, "lb": 0.453592, "oz": 0.0283495,
    }
    _VOLUME = {
        "l": 1.0, "ml": 0.001, "gal": 3.78541, "qt": 0.946353,
        "pt": 0.473176, "cup": 0.236588, "fl_oz": 0.0295735,
    }

    _CATEGORIES = {"length": _LENGTH, "weight": _WEIGHT, "volume": _VOLUME}

    def execute(self, value: float, from_unit: str, to_unit: str) -> str:
        """Convert a value between units.

        Args:
            value: The numeric value to convert.
            from_unit: Source unit (e.g. "km", "lb", "C", "gal").
            to_unit: Target unit.
        """
        fu = from_unit.lower().strip()
        tu = to_unit.lower().strip()

        # Temperature special case.
        if fu in ("c", "f", "k") or tu in ("c", "f", "k"):
            return self._convert_temperature(value, fu, tu)

        for _cat_name, table in self._CATEGORIES.items():
            if fu in table and tu in table:
                base = value * table[fu]
                result = base / table[tu]
                return f"{value} {from_unit} = {result:.6g} {to_unit}"

        return f"Error: cannot convert from '{from_unit}' to '{to_unit}'."

    @staticmethod
    def _convert_temperature(value: float, fu: str, tu: str) -> str:
        # Convert to Celsius first.
        if fu == "c":
            c = value
        elif fu == "f":
            c = (value - 32) * 5 / 9
        elif fu == "k":
            c = value - 273.15
        else:
            return f"Error: unknown temperature unit '{fu}'."

        if tu == "c":
            result = c
        elif tu == "f":
            result = c * 9 / 5 + 32
        elif tu == "k":
            result = c + 273.15
        else:
            return f"Error: unknown temperature unit '{tu}'."

        return f"{value} {fu.upper()} = {result:.6g} {tu.upper()}"


class DateCalculator(BaseTool):
    """Perform date arithmetic."""

    name = "date_calculator"
    description = "Calculate the difference between two dates, or add/subtract days from a date."

    def execute(self, operation: str, date1: str, date2: str = "", days: int = 0) -> str:
        """Perform a date calculation.

        Args:
            operation: Either "diff" (difference between two dates) or "add" (add days to a date).
            date1: The first/base date in YYYY-MM-DD format.
            date2: The second date (required for "diff" operation).
            days: Number of days to add (can be negative; used with "add").
        """
        fmt = "%Y-%m-%d"
        try:
            d1 = datetime.strptime(date1, fmt)
        except ValueError:
            return f"Error: cannot parse date '{date1}'. Use YYYY-MM-DD format."

        if operation == "diff":
            if not date2:
                return "Error: 'date2' is required for the 'diff' operation."
            try:
                d2 = datetime.strptime(date2, fmt)
            except ValueError:
                return f"Error: cannot parse date '{date2}'. Use YYYY-MM-DD format."
            delta = d2 - d1
            return f"Difference: {delta.days} days"

        if operation == "add":
            result = d1 + timedelta(days=days)
            return f"Result: {result.strftime(fmt)}"

        return f"Error: unknown operation '{operation}'. Use 'diff' or 'add'."
