"""Main agent logic for OpenJaw AI Assistant."""

import asyncio
from typing import List, Dict, Any, Optional

from .llm import LLMClient, LLMResponse, LLMClientError
from .prompts import PromptBuilder
from ..config import Config
from ..logging import get_logger


class Agent:
    """Main AI agent that handles conversation flow and LLM interactions."""

    def __init__(self, config: Config):
        self.config = config
        self.logger = get_logger()
        self.llm_client = LLMClient(config)
        self.prompt_builder = PromptBuilder()
        
        # In-memory conversation history
        self.conversation_history: List[Dict[str, str]] = []
        
        # Initialize with system prompt
        self._initialize_system_prompt()

    def _initialize_system_prompt(self):
        """Initialize conversation with system prompt."""
        system_prompt = self.prompt_builder.build_system_prompt(
            tools=None,  # No tools for now
            include_context_files=True
        )
        
        self.conversation_history.append({
            "role": "system",
            "content": system_prompt
        })
        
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
        self.conversation_history.append({
            "role": "user", 
            "content": user_message
        })
        
        try:
            # Send conversation to LLM
            async with self.llm_client as client:
                response = await client.chat(
                    messages=self.conversation_history,
                    tools=None  # No tools for now
                )
            
            # Add assistant response to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": response.content
            })
            
            self.logger.debug(f"LLM response received: {len(response.content)} characters")
            
            # For now, we're not handling tool calls - just return the content
            if response.tool_calls:
                self.logger.warning(f"Received {len(response.tool_calls)} tool calls but tool execution not implemented yet")
            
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
