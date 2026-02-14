"""Tools module for OpenJaw AI Assistant."""

from .registry import ToolRegistry, ToolDefinition, get_registry, register_tool
from .executor import ToolExecutor, ToolResult

# Import filesystem tools to register them
from . import filesystem
from . import shell

__all__ = [
    "ToolRegistry",
    "ToolDefinition",
    "get_registry",
    "register_tool",
    "ToolExecutor",
    "ToolResult"
]


# TODO: create unittests for tool-support
