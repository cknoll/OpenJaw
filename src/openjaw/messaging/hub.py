"""Message hub for coordinating inter-agent communication."""

import asyncio
from pathlib import Path
from typing import Dict, List, Optional

from .message import AgentMessage
from .inbox import InboxManager


class MessageHub:
    """Coordinates message exchange between agents."""

    def __init__(self, workspaces: List[Path], agent_names: List[str]):
        if len(workspaces) != len(agent_names):
            raise ValueError("Number of workspaces must match number of agent names")

        self.inbox_managers: Dict[str, InboxManager] = {
            name: InboxManager(ws) for name, ws in zip(agent_names, workspaces)
        }
        self.agent_names = agent_names

    def get_inbox_manager(self, agent_name: str) -> Optional[InboxManager]:
        """Get inbox manager for a specific agent."""
        return self.inbox_managers.get(agent_name)

    async def check_for_messages(self, agent_name: str) -> List[AgentMessage]:
        """Poll inbox for new messages."""
        inbox = self.inbox_managers.get(agent_name)
        if inbox is None:
            return []
        return inbox.get_unread_messages()

    async def send_message(
        self, from_agent: str, to_agent: str, content: str, sender_id: str
    ) -> None:
        """Send a message to a specific agent."""
        inbox = self.inbox_managers.get(to_agent)
        if inbox is None:
            raise ValueError(f"Unknown agent: {to_agent}")

        message = AgentMessage(
            sender_id=sender_id,
            sender_name=from_agent,
            content=content,
        )
        inbox.add_message(message)

    async def broadcast_message(self, from_agent: str, content: str, sender_id: str) -> None:
        """Send a message to all agents except the sender."""
        for agent_name in self.agent_names:
            if agent_name != from_agent:
                await self.send_message(from_agent, agent_name, content, sender_id)

    def get_workspace_for_agent(self, agent_name: str) -> Optional[Path]:
        """Get workspace path for an agent."""
        for name, inbox in self.inbox_managers.items():
            if name == agent_name:
                return inbox.inbox_path.parent
        return None
