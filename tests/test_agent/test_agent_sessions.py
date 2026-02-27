"""Integration tests for Agent + Sessions functionality."""

import unittest
from unittest.mock import patch, MagicMock, AsyncMock
import tempfile
import json
from pathlib import Path
import asyncio

from src.openjaw.agent.agent import Agent
from src.openjaw.memory.session import SessionManager
from src.openjaw.config import Config, LLMConfig, MemoryConfig, LoggingConfig


class TestAgentSessions(unittest.TestCase):
    """Test Agent integration with SessionManager."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.sessions_dir = Path(self.temp_dir) / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

        # Create minimal config for testing
        self.config = MagicMock(spec=Config)
        self.config.memory = MagicMock(spec=MemoryConfig)
        self.config.memory.sessions_directory = str(self.sessions_dir)
        self.config.memory.auto_save_sessions = True
        self.config.llm = MagicMock(spec=LLMConfig)
        self.config.llm.default_provider = "test_provider"
        self.config.logging = MagicMock(spec=LoggingConfig)
        self.config.logging.level = "INFO"
        self.config.logging.directory = str(Path(self.temp_dir) / "logs")

        # Create logs directory
        (Path(self.temp_dir) / "logs").mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_010_agent_creates_new_session_when_no_id_provided(self):
        """Test that Agent creates a new session when no session_id is provided."""
        with patch("src.openjaw.agent.agent.get_registry") as mock_get_registry, patch(
            "src.openjaw.agent.agent.ToolExecutor"
        ), patch("src.openjaw.agent.agent.LLMClient"), patch(
            "src.openjaw.agent.agent.PromptBuilder"
        ) as mock_prompt_builder:

            # Setup mocks
            mock_registry = MagicMock()
            mock_registry.list_tools.return_value = []
            mock_get_registry.return_value = mock_registry

            mock_prompt_builder_instance = MagicMock()
            mock_prompt_builder_instance.build_system_prompt.return_value = "Test system prompt"
            mock_prompt_builder.return_value = mock_prompt_builder_instance

            # Create agent without session_id
            agent = Agent(self.config, session_id=None)

            # Verify session was created
            self.assertIsNotNone(agent.session_id)
            self.assertTrue(len(agent.session_id) > 0)

            # Verify session file exists
            session_manager = SessionManager(str(self.sessions_dir))
            session_path = session_manager.get_session_path(agent.session_id)
            self.assertTrue(session_path.exists())

    def test_020_agent_uses_provided_session_id(self):
        """Test that Agent uses provided session_id."""
        # First create a session manually
        session_manager = SessionManager(str(self.sessions_dir))
        existing_session_id = session_manager.create_session()

        # Add some messages to the session
        session_manager.save_session(
            existing_session_id,
            [{"role": "system", "content": "Test system prompt"}, {"role": "user", "content": "Hello"}],
        )

        with patch("src.openjaw.agent.agent.get_registry") as mock_get_registry, patch(
            "src.openjaw.agent.agent.ToolExecutor"
        ), patch("src.openjaw.agent.agent.LLMClient"), patch(
            "src.openjaw.agent.agent.PromptBuilder"
        ) as mock_prompt_builder:

            mock_registry = MagicMock()
            mock_registry.list_tools.return_value = []
            mock_get_registry.return_value = mock_registry

            mock_prompt_builder_instance = MagicMock()
            mock_prompt_builder_instance.build_system_prompt.return_value = "Test system prompt"
            mock_prompt_builder.return_value = mock_prompt_builder_instance

            # Create agent with existing session_id
            agent = Agent(self.config, session_id=existing_session_id)

            # Verify the session_id was used
            self.assertEqual(agent.session_id, existing_session_id)

    def test_030_agent_auto_saves_after_process_message(self):
        """Test that Agent auto-saves session after processing a message."""
        with patch("src.openjaw.agent.agent.get_registry") as mock_get_registry, patch(
            "src.openjaw.agent.agent.ToolExecutor"
        ), patch("src.openjaw.agent.agent.LLMClient") as mock_llm_client, patch(
            "src.openjaw.agent.agent.PromptBuilder"
        ) as mock_prompt_builder:

            # Setup mocks
            mock_registry = MagicMock()
            mock_registry.list_tools.return_value = []
            mock_get_registry.return_value = mock_registry

            mock_prompt_builder_instance = MagicMock()
            mock_prompt_builder_instance.build_system_prompt.return_value = "Test system prompt"
            mock_prompt_builder.return_value = mock_prompt_builder_instance

            # Mock LLM client
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.content = "Test response"
            mock_response.tool_calls = []
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client.chat = AsyncMock(return_value=mock_response)
            mock_llm_client.return_value = mock_client

            # Create agent
            agent = Agent(self.config, session_id=None)
            initial_session_id = agent.session_id

            # Process a message
            asyncio.run(agent.process_message("Hello"))

            # Verify session was saved with messages
            session_manager = SessionManager(str(self.sessions_dir))
            messages = session_manager.load_session(initial_session_id)

            # Should have system prompt, user message, and assistant response
            self.assertEqual(len(messages), 3)
            self.assertEqual(messages[0]["role"], "system")
            self.assertEqual(messages[1]["role"], "user")
            self.assertEqual(messages[1]["content"], "Hello")
            self.assertEqual(messages[2]["role"], "assistant")
            self.assertEqual(messages[2]["content"], "Test response")

    def test_040_clear_conversation_preserves_session(self):
        """Test that clear_conversation resets messages but keeps same session."""
        with patch("src.openjaw.agent.agent.get_registry") as mock_get_registry, patch(
            "src.openjaw.agent.agent.ToolExecutor"
        ), patch("src.openjaw.agent.agent.LLMClient") as mock_llm_client, patch(
            "src.openjaw.agent.agent.PromptBuilder"
        ) as mock_prompt_builder:

            # Setup mocks
            mock_registry = MagicMock()
            mock_registry.list_tools.return_value = []
            mock_get_registry.return_value = mock_registry

            mock_prompt_builder_instance = MagicMock()
            mock_prompt_builder_instance.build_system_prompt.return_value = "Test system prompt"
            mock_prompt_builder.return_value = mock_prompt_builder_instance

            # Mock LLM client
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.content = "Test response"
            mock_response.tool_calls = []
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client.chat = AsyncMock(return_value=mock_response)
            mock_llm_client.return_value = mock_client

            # Create agent and process a message
            agent = Agent(self.config, session_id=None)
            original_session_id = agent.session_id

            asyncio.run(agent.process_message("Hello"))

            # Verify messages exist
            self.assertEqual(agent.get_conversation_length(), 3)

            # Clear conversation
            agent.clear_conversation()

            # Verify session_id is preserved
            self.assertEqual(agent.session_id, original_session_id)

            # Verify messages were cleared (only system prompt remains)
            self.assertEqual(agent.get_conversation_length(), 1)
            self.assertEqual(agent.conversation_history[0]["role"], "system")

    def test_050_list_available_sessions_delegates_to_session_manager(self):
        """Test that list_available_sessions delegates to SessionManager."""
        # patch('module.name') replaces the specified object with a MagicMock (or AsyncMock)
        # for the duration of the with block. After the block ends, the original is restored automatically.
        with patch("src.openjaw.agent.agent.get_registry") as mock_get_registry, patch(
            "src.openjaw.agent.agent.ToolExecutor", new_callable=MagicMock
        ), patch("src.openjaw.agent.agent.LLMClient", new_callable=MagicMock), patch(
            "src.openjaw.agent.agent.PromptBuilder", new_callable=MagicMock
        ) as mock_prompt_builder:

            # justification of new_callable=MagicMock:
            # Python 3.11+ automatically uses AsyncMock when patch targets an async function
            # (like core.interactive_loop). Here, however, that heuristic is wrong because we are not
            # awaiting the mock—you're intercepting the call and passing the resulting coroutine to
            # another mock that never executes it. Thus we prevent this autodetection

            mock_registry = MagicMock()
            mock_registry.list_tools.return_value = []
            mock_get_registry.return_value = mock_registry

            mock_prompt_builder_instance = MagicMock()
            mock_prompt_builder_instance.build_system_prompt.return_value = "Test system prompt"
            mock_prompt_builder.return_value = mock_prompt_builder_instance

            # Create multiple sessions
            session_manager = SessionManager(str(self.sessions_dir))
            session_manager.create_session()
            session_manager.create_session()
            session_manager.create_session()

            # Create agent
            agent = Agent(self.config, session_id=None)

            # Get sessions through agent
            sessions = agent.list_available_sessions()

            # Should have 4 sessions (3 created above + 1 from agent init)
            self.assertEqual(len(sessions), 4)


if __name__ == "__main__":
    unittest.main()
