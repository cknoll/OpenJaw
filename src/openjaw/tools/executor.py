"""Tool execution logic for OpenJaw."""

import json
import asyncio
from typing import Dict, Any, Optional, Union
from dataclasses import dataclass

from .registry import ToolRegistry, get_registry
from ..logging import get_logger


@dataclass
class ToolResult:
    """Result of tool execution."""

    success: bool
    result: Any
    error: Optional[str] = None
    tool_name: str = ""
    execution_time: float = 0.0
    # TODO: add size


class ToolExecutor:
    """Executes tools safely with input validation and error handling."""

    def __init__(self, registry: Optional[ToolRegistry] = None):
        self.registry = registry or get_registry()
        self.logger = get_logger()

    async def execute(self, tool_name: str, arguments: Dict[str, Any]) -> ToolResult:
        """Execute a tool with given arguments.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments as key-value pairs

        Returns:
            ToolResult with execution outcome
        """
        import time
        start_time = time.time()

        self.logger.debug(f"Executing tool: {tool_name} with args: {arguments}")

        # Get tool definition
        tool_def = self.registry.get_tool(tool_name)
        if not tool_def:
            error_msg = f"Tool '{tool_name}' not found in registry"
            self.logger.error(error_msg)
            return ToolResult(
                success=False,
                result=None,
                error=error_msg,
                tool_name=tool_name,
                execution_time=time.time() - start_time
            )

        try:
            # Validate arguments against schema
            validation_error = self._validate_arguments(arguments, tool_def.schema)
            if validation_error:
                self.logger.error(f"Argument validation failed for {tool_name}: {validation_error}")
                return ToolResult(
                    success=False,
                    result=None,
                    error=f"Invalid arguments: {validation_error}",
                    tool_name=tool_name,
                    execution_time=time.time() - start_time
                )

            # Execute the tool function
            if asyncio.iscoroutinefunction(tool_def.function):
                result = await tool_def.function(**arguments)
            else:
                result = tool_def.function(**arguments)

            execution_time = time.time() - start_time
            self.logger.debug(f"Tool {tool_name} executed successfully in {execution_time:.3f}s")

            return ToolResult(
                success=True,
                result=result,
                tool_name=tool_name,
                execution_time=execution_time
            )

        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Tool execution failed: {str(e)}"
            self.logger.error(f"Error executing {tool_name}: {error_msg}")

            return ToolResult(
                success=False,
                result=None,
                error=error_msg,
                tool_name=tool_name,
                execution_time=execution_time
            )

    def _validate_arguments(self, arguments: Dict[str, Any], schema: Dict[str, Any]) -> Optional[str]:
        """Validate tool arguments against schema.

        Args:
            arguments: Provided arguments
            schema: Tool schema with parameters definition

        Returns:
            Error message if validation fails, None if valid
        """
        try:
            parameters = schema.get("parameters", {})
            properties = parameters.get("properties", {})
            required = parameters.get("required", [])

            # Check required parameters
            for param in required:
                if param not in arguments:
                    return f"Missing required parameter: {param}"

            # Check parameter types (basic validation)
            for param, value in arguments.items():
                if param in properties:
                    expected_type = properties[param].get("type")
                    if expected_type and not self._check_type(value, expected_type):
                        return f"Parameter '{param}' has wrong type. Expected: {expected_type}"

            return None

        except Exception as e:
            return f"Schema validation error: {str(e)}"

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected JSON schema type."""
        type_mapping = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict
        }

        expected_python_type = type_mapping.get(expected_type)
        if expected_python_type is None:
            return True  # Unknown type, skip validation

        return isinstance(value, expected_python_type)

    def format_result_for_llm(self, result: ToolResult) -> str:
        """Format tool result for LLM consumption.

        Args:
            result: Tool execution result

        Returns:
            Formatted string suitable for LLM
        """
        if not result.success:
            return f"❌ Tool '{result.tool_name}' failed: {result.error}"

        # Format successful result
        if isinstance(result.result, (dict, list)):
            try:
                formatted_result = json.dumps(result.result, indent=2, ensure_ascii=False)
            except (TypeError, ValueError):
                formatted_result = str(result.result)
        else:
            formatted_result = str(result.result)

        # Truncate very long results
        if len(formatted_result) > 1000:
            formatted_result = formatted_result[:1000] + "\n... (truncated)"

        return f"✅ Tool '{result.tool_name}' completed in {result.execution_time:.3f}s:\n{formatted_result}"
