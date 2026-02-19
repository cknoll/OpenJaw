"""Session management for OpenJaw."""

import json
import random
import string
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


class SessionManager:
    """Manages conversation session persistence."""

    def __init__(self, sessions_directory: str = "./sessions"):
        self.sessions_dir = Path(sessions_directory)
        self._ensure_directory_exists()

    def _ensure_directory_exists(self):
        """Create sessions directory if it doesn't exist."""
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def _generate_session_id(self) -> str:
        """Generate a unique session ID.
        
        Format: {YYYYMMDD-HHMMSS}-{4char-random} (e.g., 20260214-143022-a3f9)
        """
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        return f"{timestamp}-{random_suffix}"

    def _get_session_path(self, session_id: str) -> Path:
        """Get filesystem path for a session file."""
        return self.sessions_dir / f"{session_id}.json"

    def create_session(self) -> str:
        """Create a new session and return its ID."""
        session_id = self._generate_session_id()
        session_data = {
            "id": session_id,
            "created_at": datetime.now().isoformat(),
            "messages": []
        }
        
        session_path = self._get_session_path(session_id)
        with open(session_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)
        
        return session_id

    def load_session(self, session_id: str) -> List[Dict[str, Any]]:
        """Load messages from a session file.
        
        Args:
            session_id: The session ID to load
            
        Returns:
            List of message dictionaries
            
        Raises:
            FileNotFoundError: If session doesn't exist
        """
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            raise FileNotFoundError(f"Session not found: {session_id}")
        
        with open(session_path, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        return session_data.get("messages", [])

    def save_session(self, session_id: str, messages: List[Dict[str, Any]]) -> None:
        """Save messages to a session file.
        
        Args:
            session_id: The session ID to save
            messages: List of message dictionaries to save
        """
        session_path = self._get_session_path(session_id)
        
        # Load existing data to preserve created_at
        if session_path.exists():
            with open(session_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
        else:
            session_data = {
                "id": session_id,
                "created_at": datetime.now().isoformat()
            }
        
        session_data["messages"] = messages
        
        with open(session_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)

    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all available sessions with metadata.
        
        Returns:
            List of session metadata dicts with keys: id, created_at, message_count
        """
        sessions = []
        
        if not self.sessions_dir.exists():
            return sessions
        
        for session_file in sorted(self.sessions_dir.glob("*.json"), reverse=True):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                
                sessions.append({
                    "session_id": session_data.get("id", session_file.stem),
                    "last_updated": session_data.get("created_at", "unknown"),
                    "message_count": len(session_data.get("messages", []))
                })
            except (json.JSONDecodeError, IOError):
                # Skip corrupted session files
                continue
        
        return sessions

    def get_session_path(self, session_id: str) -> Path:
        """Get filesystem path for a session file.
        
        Args:
            session_id: The session ID
            
        Returns:
            Path to the session file
        """
        return self._get_session_path(session_id)
