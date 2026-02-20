"""Agent adapter for multi-agent mode."""

import asyncio
from pathlib import Path
from typing import Optional, List, Dict, Any

from ..config import Config
from ..agent.agent import Agent
from .hub import MessageHub
from .message import AgentMessage


class AgentAdapter:
    """Wraps Agent for multi-agent communication mode."""

    def __init__(
        self,
        config: Config,
        agent_name: str,
        session_id: Optional[str] = None,
    ):
        self.config = config
        self.agent_name = agent_name
        self.agent = Agent(config, session_id=session_id)
        self.workspace_path = Path(config.memory.directory).parent

    async def process_incoming_messages(self, messages: List[AgentMessage]) -> None:
        """Process incoming messages from other agents."""
        for message in messages:
            # Mark message as read
            self.agent.conversation_history.append({
                "role": "user",
                "content": f"[Message from {message.sender_name}]: {message.content}"
            })

    async def send_response(self, hub: MessageHub, content: str) -> None:
        """Send a response to other agents."""
        # Get other agents
        other_agents = [name for name in hub.agent_names if name != self.agent_name]

        for other_agent in other_agents:
            await hub.send_message(
                from_agent=self.agent_name,
                to_agent=other_agent,
                content=content,
                sender_id=self.agent_name,
            )

    async def chat(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None) -> str:
        """Chat with the LLM."""
        # Import here to avoid circular imports
        from ..agent.llm import LLMClientError

        try:
            async with self.agent.llm_client as client:
                response = await client.chat(messages=messages, tools=tools)
            return response.content
        except LLMClientError as e:
            raise RuntimeError(f"LLM error: {e}")
