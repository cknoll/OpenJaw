"""Messaging module for multi-agent communication."""

from .message import AgentMessage
from .inbox import InboxManager
from .hub import MessageHub
from .adapter import AgentAdapter

__all__ = ["AgentMessage", "InboxManager", "MessageHub", "AgentAdapter"]
