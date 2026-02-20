"""Shell execution tools for OpenJaw with safety restrictions."""

import os
import subprocess
import shlex
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional, Set

from .registry import register_tool
from ..logging import get_logger


# TODO: Make these configurable via config.toml
ALLOWED_COMMANDS = {
    # File operations
    "ls",
    "dir",
    "cat",
    "head",
    "tail",
    "wc",
    "file",
    "stat",
    # Directory operations
    "pwd",
    "cd",
    "mkdir",
    "rmdir",
    # Text processing
    "grep",
    "sort",
    "uniq",
    "cut",
    "awk",
    "sed",
    # System info
    "whoami",
    "date",
    "uptime",
    "df",
    "du",
    "ps",
    # Network (safe read-only)
    "ping",
    "curl",
    "wget",
    # Git operations
    "git",
    # Python
    "python",
    "python3",
    "pip",
}

# TODO: Add more dangerous patterns and make configurable
FORBIDDEN_PATTERNS = {
    "rm -rf",
    "sudo",
    "su",
    "chmod +x",
    ">/dev/",
    "format",
    "fdisk",
    "dd if=",
    "mkfs",
    "> /etc/",
    "crontab",
    "systemctl",
    "service",
}

# TODO: Make configurable
MAX_EXECUTION_TIME = 30  # seconds
MAX_OUTPUT_SIZE = 10000  # characters


@register_tool(
    name="execute_shell",
    description="Execute shell commands with safety restrictions. Only allows whitelisted commands and blocks dangerous operations.",
    schema={
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to execute (will be validated for safety)"},
                "working_directory": {
                    "type": ("string", "null"),
                    "description": "Working directory for command execution (optional, defaults to current directory)",
                },
            },
            "required": ["command"],
        }
    },
    category="shell",
)
async def execute_shell(command: str, working_directory: str | None = ".") -> Dict[str, Any]:
    """Execute a shell command with safety restrictions.

    Args:
        command: Shell command to execute
        working_directory: Directory to execute command in

    Returns:
        Dictionary with execution results

    Raises:
        ValueError: If command is not allowed or contains forbidden patterns
        FileNotFoundError: If working directory doesn't exist
        subprocess.TimeoutExpired: If command takes too long
    """
    logger = get_logger()

    # Validate and sanitize command
    _validate_command(command)

    # Validate working directory
    if working_directory is None:
        working_directory = os.getcwd()
    work_dir = Path(working_directory).resolve()
    if not work_dir.exists():
        raise FileNotFoundError(f"Working directory does not exist: {working_directory}")
    if not work_dir.is_dir():
        raise NotADirectoryError(f"Working directory is not a directory: {working_directory}")

    logger.info(f"Executing shell command: {command} (in {work_dir})")

    try:
        # TODO: Add resource limits (memory, CPU)
        # TODO: Add network isolation options
        # TODO: Add filesystem sandboxing

        # Execute command with timeout
        process = await asyncio.create_subprocess_shell(
            command,
            cwd=work_dir,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            # TODO: Add environment variable filtering
        )

        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=MAX_EXECUTION_TIME)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise subprocess.TimeoutExpired(command, MAX_EXECUTION_TIME)

        # Decode output
        stdout_text = stdout.decode("utf-8", errors="replace")
        stderr_text = stderr.decode("utf-8", errors="replace")

        # Truncate output if too large
        # TODO: Add streaming output for large results
        if len(stdout_text) > MAX_OUTPUT_SIZE:
            stdout_text = stdout_text[:MAX_OUTPUT_SIZE] + "\n... (output truncated)"
        if len(stderr_text) > MAX_OUTPUT_SIZE:
            stderr_text = stderr_text[:MAX_OUTPUT_SIZE] + "\n... (output truncated)"

        result = {
            "command": command,
            "working_directory": str(work_dir),
            "exit_code": process.returncode,
            "stdout": stdout_text,
            "stderr": stderr_text,
            "success": process.returncode == 0,
            "execution_time": None,  # TODO: Track actual execution time
        }

        if process.returncode == 0:
            logger.debug(f"Command executed successfully: {command}")
        else:
            logger.warning(f"Command failed with exit code {process.returncode}: {command}")

        return result

    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out after {MAX_EXECUTION_TIME}s: {command}")
        raise ValueError(f"Command timed out after {MAX_EXECUTION_TIME} seconds")
    except Exception as e:
        logger.error(f"Error executing command '{command}': {e}")
        raise


def _validate_command(command: str) -> None:
    """Validate that a command is safe to execute.

    Args:
        command: Command string to validate

    Raises:
        ValueError: If command is not allowed
    """
    if not command or not command.strip():
        raise ValueError("Command cannot be empty")

    command_lower = command.lower()

    # Check for forbidden patterns
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in command_lower:
            raise ValueError(f"Command contains forbidden pattern: {pattern}")

    # TODO: Add more sophisticated parsing for complex commands
    # TODO: Handle pipes, redirects, and command chaining

    # Extract the base command (first word)
    try:
        # Simple parsing - just get the first command
        # TODO: Improve parsing for complex shell syntax
        tokens = shlex.split(command)
        if not tokens:
            raise ValueError("No command found")

        base_command = tokens[0]

        # Handle commands with path
        if "/" in base_command:
            base_command = Path(base_command).name

        # Check if base command is allowed
        if base_command not in ALLOWED_COMMANDS:
            raise ValueError(f"Command '{base_command}' is not in the allowed list")

    except ValueError as e:
        # Re-raise validation errors
        raise
    except Exception as e:
        # Handle shlex parsing errors
        raise ValueError(f"Failed to parse command: {e}")

    # TODO: Add argument validation for specific commands
    # TODO: Add path traversal protection
    # TODO: Add file extension restrictions


# TODO: Add more shell tools:
# - execute_script: Run shell scripts from files with validation
# - get_environment: Get environment variables safely
# - set_working_directory: Change working directory for subsequent commands
# - list_processes: Safe process listing
# - kill_process: Controlled process termination
