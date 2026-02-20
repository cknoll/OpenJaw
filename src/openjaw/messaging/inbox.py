"""Inbox manager for file-based message storage."""

import json
from pathlib import Path
from typing import List, Optional

from .message import AgentMessage


class InboxManager:
    """Manages reading and writing to inbox.json files."""

    def __init__(self, workspace_path: Path):
        self.inbox_path = workspace_path / "inbox.json"
        self._ensure_inbox_exists()

    def _ensure_inbox_exists(self) -> None:
        """Create inbox.json if it doesn't exist."""
        if not self.inbox_path.exists():
            self.inbox_path.parent.mkdir(parents=True, exist_ok=True)
            self._write_messages([])

    def _read_raw(self) -> dict:
        """Read raw JSON from inbox file."""
        try:
            with open(self.inbox_path, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"messages": []}

    def _write_raw(self, data: dict) -> None:
        """Write raw JSON to inbox file with 2-space indentation."""
        with open(self.inbox_path, "w") as f:
            json.dump(data, f, indent=2)

    def _write_messages(self, messages: List[AgentMessage]) -> None:
        """Write messages list to inbox file."""
        data = {"messages": [msg.to_dict() for msg in messages]}
        self._write_raw(data)

    def read_messages(self) -> List[AgentMessage]:
        """Read all messages from inbox."""
        data = self._read_raw()
        return [AgentMessage.from_dict(msg) for msg in data.get("messages", [])]

    def add_message(self, message: AgentMessage) -> None:
        """Add a new message to inbox."""
        messages = self.read_messages()
        messages.append(message)
        self._write_messages(messages)

    def mark_as_read(self, message_id: str) -> None:
        """Mark a message as read."""
        messages = self.read_messages()
        for msg in messages:
            if msg.id == message_id:
                msg.read = True
        self._write_messages(messages)

    def get_unread_messages(self) -> List[AgentMessage]:
        """Get all unread messages."""
        return [msg for msg in self.read_messages() if not msg.read]

    def clear_messages(self) -> None:
        """Clear all messages from inbox."""
        self._write_messages([])
