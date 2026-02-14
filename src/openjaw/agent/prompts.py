"""System prompt templates for OpenJaw."""

# TODO: Implement prompt assembly
# - System prompt templates
# - Tool definition injection
# - Context file integration (IDENTITY.md, SOUL.md, etc.)
# - Dynamic prompt building based on available tools


from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..logging import get_logger


class PromptBuilder:
    """Builds system prompts with context files and tool definitions."""

    def __init__(self, workspace_dir: str = "./workspace"):
        self.workspace_dir = Path(workspace_dir)
        self.logger = get_logger()

    def build_system_prompt(
        self, tools: Optional[List[Dict[str, Any]]] = None, include_context_files: bool = True
    ) -> str:
        """Build a complete system prompt.

        Args:
            tools: List of tool definitions to include
            include_context_files: Whether to include workspace context files

        Returns:
            Complete system prompt string
        """
        prompt_parts = []

        # Base system prompt
        prompt_parts.append(self._get_base_prompt())

        # Context files from workspace
        if include_context_files:
            context_content = self._load_context_files()
            if context_content:
                prompt_parts.append("## Context Information")
                prompt_parts.append(context_content)

        # Tool definitions
        if tools:
            prompt_parts.append(self._format_tools_section(tools))

        # Current timestamp
        prompt_parts.append(f"\nCurrent time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        return "\n\n".join(prompt_parts)

    def _get_base_prompt(self) -> str:
        """Get the base system prompt."""
        return """You are OpenJaw, a helpful AI assistant that can execute tools to help users with various tasks.

You have access to tools that allow you to:
- Read and write files
- Execute shell commands (with appropriate safety measures)
- Manage your own memory in form of .md-files (create, write, read)

When using tools:
1. Always explain what you're going to do before executing tools
2. Use tools step by step, one at a time when possible
3. Validate tool results before proceeding
4. If a tool fails, explain the error and suggest alternatives
5. Note: If the tool-output is big (more than 1k characters), it will be postprocessed

Be helpful, accurate, and safe in your responses."""

    def _load_context_files(self) -> str:
        """Load context files from workspace directory."""
        context_files = ["IDENTITY.md", "SOUL.md", "USER.md", "HEARTBEAT.md", "memories/LESSONS_LEARNED.md"]

        context_parts = []

        for filename in context_files:
            file_path = self.workspace_dir / filename
            if file_path.exists():
                try:
                    content = file_path.read_text(encoding="utf-8").strip()
                    if content:
                        context_parts.append(f"### {filename}")
                        context_parts.append(content)
                except Exception as e:
                    self.logger.warning(f"Failed to read context file {filename}: {e}")

        return "\n\n".join(context_parts) if context_parts else ""

    def _format_tools_section(self, tools: List[Dict[str, Any]]) -> str:
        """Format the tools section of the prompt."""
        if not tools:
            return ""

        tools_section = ["## Available Tools"]
        tools_section.append("Tools are described in the `tools`-part of the prompt, see below.")

        if 0:
            tools_section.append("You have access to the following tools:")
            for tool in tools:
                name = tool.get("name", "unknown")
                description = tool.get("description", "No description")

                # Show parameters if available
                parameters = tool.get("parameters", {}).get("properties", {})
                if parameters:
                    param_list = []
                    required = tool.get("parameters", {}).get("required", [])
                    for param_name, param_info in parameters.items():
                        param_type = param_info.get("type", "unknown")
                        param_desc = param_info.get("description", "")
                        required_marker = " (required)" if param_name in required else " (optional)"
                        param_list.append(f"  - {param_name} ({param_type}){required_marker}: {param_desc}")

                    params_text = "\n".join(param_list)
                    tools_section.append(f"- **{name}**: {description}\n{params_text}")
                else:
                    tools_section.append(f"- **{name}**: {description}")

        tools_section.append(
            "\nUse tools by calling them with the correct name and appropriate parameters. Always explain what you're doing before using a tool."
        )

        return "\n".join(tools_section)

    def format_conversation_history(
        self, messages: List[Dict[str, str]], max_messages: Optional[int] = None
    ) -> List[Dict[str, str]]:
        """Format conversation history for LLM input.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_messages: Maximum number of messages to include

        Returns:
            Formatted message list
        """
        if max_messages and len(messages) > max_messages:
            # Keep the system message (if present) and the most recent messages
            system_messages = [msg for msg in messages if msg.get("role") == "system"]
            other_messages = [msg for msg in messages if msg.get("role") != "system"]

            if system_messages:
                recent_messages = other_messages[-(max_messages - len(system_messages)) :]
                return system_messages + recent_messages
            else:
                return other_messages[-max_messages:]

        return messages

    def create_tool_result_message(self, tool_name: str, result: str, success: bool = True) -> Dict[str, str]:
        """Create a formatted message for tool execution results.

        Args:
            tool_name: Name of the executed tool
            result: Tool execution result
            success: Whether the tool executed successfully

        Returns:
            Formatted message dict
        """
        status = "✓" if success else "✗"
        content = f"Tool: {tool_name} {status}\n\nResult:\n{result}"

        return {"role": "user", "content": content}
