"""Main agent logic for OpenJaw AI Assistant."""

import asyncio
from typing import List, Dict, Any, Optional

from .llm import LLMClient, LLMResponse, LLMClientError
from .prompts import PromptBuilder
from ..config import Config
from ..logging import get_logger
from ..memory.session import SessionManager
from ..tools import get_registry, ToolExecutor


class Agent:
    """Main AI agent that handles conversation flow and LLM interactions."""

    def __init__(self, config: Config, session_id: Optional[str] = None):
        self.config = config
        self.logger = get_logger()
        self.llm_client = LLMClient(config)
        self.prompt_builder = PromptBuilder()

        # Tool system
        self.tool_registry = get_registry()
        self.tool_executor = ToolExecutor(self.tool_registry)

        # Session management
        self.session_manager = SessionManager(config.memory.sessions_directory)
        if session_id is None:
            self.session_id = self.session_manager.create_session()
        else:
            self.session_id = session_id

        # In-memory conversation history
        self.conversation_history: List[Dict[str, str]] = []

        # Initialize with system prompt
        self._initialize_system_prompt()

    def _initialize_system_prompt(self):
        """Initialize conversation with system prompt."""
        # Get available tools for prompt building (use default provider format)
        provider_name = self.config.llm.default_provider
        available_tools = (
            self.tool_registry.get_tool_schemas(provider_name) if self.tool_registry.list_tools() else None
        )

        system_prompt = self.prompt_builder.build_system_prompt(tools=available_tools, include_context_files=True)

        self.conversation_history.append({"role": "system", "content": system_prompt})

        self.logger.debug("Initialized agent with system prompt")

    async def process_message(self, user_message: str) -> str:
        """Process a user message and return the assistant's response.

        Args:
            user_message: The user's input message

        Returns:
            The assistant's response text

        Raises:
            LLMClientError: If there's an error communicating with the LLM
        """
        self.logger.debug(f"Processing user message: {user_message[:100]}...")

        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "content": user_message})

        try:
            # Get available tools for LLM (format for the provider being used)
            provider_name = self.config.llm.default_provider
            tools = self.tool_registry.get_tool_schemas(provider_name) if self.tool_registry.list_tools() else None

            # Send conversation to LLM with tools
            async with self.llm_client as client:
                response_object = await client.chat(messages=self.conversation_history, tools=tools)

            # check if coroutine (this is the case in some debugging scenarios)
            if isinstance(response_object, asyncio.Task):
                response_object = await response_object
            else:
                response = response_object

            self.logger.debug(f"Raw LLM response: {response}")
            self.logger.debug(f"Tool calls: {response.tool_calls}")

            # Handle tool calls in a loop to allow multiple rounds
            while response.tool_calls:
                self.logger.info(f"Executing {len(response.tool_calls)} tool calls")

                # Build the confirmation message with tool names and args
                tools_description = "The agent wants to execute the following tools:\n"
                for tc in response.tool_calls:
                    tools_description += f"  - {tc.name}: {tc.arguments}\n"

                self.logger.info(tools_description)

                # Ask for confirmation
                confirm = input(f"{tools_description}Confirm (Y/n)? ")
                if confirm.lower() not in ("", "y", "yes"):
                    self.logger.info("Tool execution cancelled by user")
                    # Add a message to the conversation indicating cancellation
                    self.conversation_history.append({"role": "assistant", "content": response.content})
                    self.conversation_history.append({
                        "role": "user",
                        "content": "Tool execution was cancelled by the user."
                    })
                    break

                # Add assistant message with tool calls to history
                self.conversation_history.append({"role": "assistant", "content": response.content})

                # Execute each tool call
                for tool_call in response.tool_calls:
                    self.logger.debug(f"Executing tool: {tool_call.name} with args: {tool_call.arguments}")

                    # Execute the tool
                    tool_result = await self.tool_executor.execute(tool_call.name, tool_call.arguments)

                    self.logger.debug(f"Tool {tool_call.name} result: {tool_result.result}")

                    # Format result for LLM and add to conversation
                    formatted_result = self.tool_executor.format_result_for_llm(tool_result)
                    self.logger.debug(f"Tool result string for LLM: {formatted_result}")

                    self.conversation_history.append({"role": "user", "content": formatted_result})

                # Get next response from LLM after tool execution (may have more tool calls)
                async with self.llm_client as client:
                    response = await client.chat(messages=self.conversation_history, tools=tools)

                self.logger.debug(f"Raw LLM response: {response}")
                self.logger.debug(f"Tool calls: {response.tool_calls}")
            # Add final assistant response to conversation history
            self.conversation_history.append({"role": "assistant", "content": response.content})

            self.logger.debug(f"LLM response received: {len(response.content)} characters")

            # Auto-save session if enabled
            if self.config.memory.auto_save_sessions:
                self.session_manager.save_session(self.session_id, self.conversation_history)

            return response.content

        except LLMClientError as e:
            self.logger.error(f"LLM client error: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error processing message: {e}")
            raise LLMClientError(f"Failed to process message: {e}")

    def clear_conversation(self):
        """Clear conversation history and reinitialize with system prompt."""
        self.logger.info("Clearing conversation history")
        self.conversation_history.clear()
        self._initialize_system_prompt()

    def get_conversation_length(self) -> int:
        """Get the number of messages in conversation history."""
        return len(self.conversation_history)

    def get_last_messages(self, count: int = 5) -> List[Dict[str, str]]:
        """Get the last N messages from conversation history."""
        return self.conversation_history[-count:] if count > 0 else []

    def list_available_sessions(self) -> List[Dict[str, Any]]:
        """List all available sessions with metadata."""
        return self.session_manager.list_sessions()
