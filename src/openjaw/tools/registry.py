"""Tool registry for managing available tools in OpenJaw."""

from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass
import inspect
from ..logging import get_logger


@dataclass
class ToolDefinition:
    """Definition of a tool with its metadata and schema."""

    name: str
    description: str
    function: Callable
    schema: Dict[str, Any]
    category: str = "general"


class ToolRegistry:
    """Registry for managing available tools."""

    def __init__(self):
        self.logger = get_logger()
        self._tools: Dict[str, ToolDefinition] = {}

    def register(self, name: str, function: Callable, description: str,
                 schema: Dict[str, Any], category: str = "general") -> None:
        """Register a tool with the registry.

        Args:
            name: Tool name (must be unique)
            function: The callable function to execute
            description: Human-readable description
            schema: JSON schema for function calling
            category: Tool category for organization

        Raises:
            ValueError: If tool name already exists or schema is invalid
        """
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered")

        # Validate schema has required fields
        if not isinstance(schema, dict) or "parameters" not in schema:
            raise ValueError(f"Invalid schema for tool '{name}': missing 'parameters'")

        tool_def = ToolDefinition(
            name=name,
            description=description,
            function=function,
            schema=schema,
            category=category
        )

        self._tools[name] = tool_def
        self.logger.debug(f"Registered tool: {name} (category: {category})")

    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        """Get a tool definition by name.

        Args:
            name: Tool name

        Returns:
            ToolDefinition if found, None otherwise
        """
        return self._tools.get(name)

    def get_all_tools(self) -> Dict[str, ToolDefinition]:
        """Get all registered tools."""
        return self._tools.copy()

    def get_tools_by_category(self, category: str) -> Dict[str, ToolDefinition]:
        """Get all tools in a specific category."""
        return {name: tool for name, tool in self._tools.items()
                if tool.category == category}

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Get all tool schemas formatted for LLM function calling.

        Returns:
            List of tool schemas suitable for LLM APIs
        """

        # TODO-AIDER: I think for ollama the schema below is wrong.
        # I found the following example in the docs (might be helpful even if it refers to a simple use case)

#   curl -s http://localhost:11434/api/chat -H "Content-Type: application/json" -d '{
#   "model": "qwen3",
#   "messages": [{"role": "user", "content": "What is the temperature in New York?"}],
#   "stream": false,
#   "tools": [
#     {
#       "type": "function",
#       "function": {
#         "name": "get_temperature",
#         "description": "Get the current temperature for a city",
#         "parameters": {
#           "type": "object",
#           "required": ["city"],
#           "properties": {
#             "city": {"type": "string", "description": "The name of the city"}
#           }
#         }
#       }
#     }
#   ]
# }'

        # Maybe this function (get_tool_schemas) must know the target LLM and return the right schema



        schemas = []
        for tool in self._tools.values():
            schema = {
                "name": tool.name,
                "description": tool.description,
                **tool.schema
            }
            schemas.append(schema)
        return schemas

    def list_tools(self) -> List[str]:
        """Get list of all registered tool names."""
        return list(self._tools.keys())

    def unregister(self, name: str) -> bool:
        """Unregister a tool.

        Args:
            name: Tool name to remove

        Returns:
            True if tool was removed, False if not found
        """
        if name in self._tools:
            del self._tools[name]
            self.logger.debug(f"Unregistered tool: {name}")
            return True
        return False

    def clear(self) -> None:
        """Clear all registered tools."""
        count = len(self._tools)
        self._tools.clear()
        self.logger.debug(f"Cleared {count} tools from registry")


# Global registry instance
_global_registry = ToolRegistry()


def get_registry() -> ToolRegistry:
    """Get the global tool registry instance."""
    return _global_registry


def register_tool(name: str, description: str, schema: Dict[str, Any],
                  category: str = "general"):
    """Decorator to register a function as a tool.

    Args:
        name: Tool name
        description: Tool description
        schema: JSON schema for parameters
        category: Tool category
    """
    def decorator(func: Callable):
        get_registry().register(name, func, description, schema, category)
        return func
    return decorator
