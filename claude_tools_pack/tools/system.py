"""System tools: run commands, read env vars, and get system info."""

from __future__ import annotations

import json
import os
import platform
import subprocess
from typing import Any

from ..base import BaseTool


class RunCommand(BaseTool):
    """Run a shell command."""

    name = "run_command"
    description = "Execute a shell command and return its stdout, stderr, and exit code. Use with caution."

    def execute(self, command: str, timeout: int = 30, cwd: str = "") -> str:
        """Run a shell command.

        Args:
            command: The shell command to execute.
            timeout: Maximum seconds to wait for the command to finish.
            cwd: Working directory for the command (defaults to current dir).
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=cwd or None,
            )
            return json.dumps({
                "exit_code": result.returncode,
                "stdout": result.stdout[:50_000] if result.stdout else "",
                "stderr": result.stderr[:10_000] if result.stderr else "",
            }, indent=2)
        except subprocess.TimeoutExpired:
            return f"Error: command timed out after {timeout} seconds."
        except Exception as exc:
            return f"Error: {exc}"


class GetEnvVar(BaseTool):
    """Read an environment variable."""

    name = "get_env_var"
    description = "Retrieve the value of an environment variable."

    def execute(self, name: str, default: str = "") -> str:
        """Get an environment variable.

        Args:
            name: The environment variable name.
            default: Value to return if the variable is not set.
        """
        value = os.environ.get(name, default)
        return json.dumps({"name": name, "value": value})


class SystemInfo(BaseTool):
    """Return system information."""

    name = "system_info"
    description = "Return information about the current system: OS, architecture, Python version, hostname, etc."

    def execute(self) -> str:
        """Gather and return system information."""
        import sys

        info = {
            "os": platform.system(),
            "os_version": platform.version(),
            "os_release": platform.release(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "hostname": platform.node(),
            "python_version": sys.version,
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
        }
        return json.dumps(info, indent=2)
