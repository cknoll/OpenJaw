"""Tests for CLI functionality."""

import unittest
from unittest.mock import patch, MagicMock
import sys
from io import StringIO
from datetime import datetime
import tempfile
from pathlib import Path
import json

# for manual interactive debugging
from ipydex import IPS

from src.openjaw.cli import main


class TestCLI(unittest.TestCase):
    """Test CLI functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.original_argv = sys.argv.copy()

    def tearDown(self):
        """Clean up after tests."""
        sys.argv = self.original_argv

    def test_010_debug_flag_logs_debug_message(self):
        """Test that --debug flag produces debug message with timestamp via actual CLI call."""
        import subprocess
        import re

        # Run the actual CLI command with debug flag
        result = subprocess.run(
            [sys.executable, "-m", "openjaw.cli", "--validate-only", "--debug"], capture_output=True, text=True, cwd="."
        )

        # Check that the command succeeded
        self.assertEqual(result.returncode, 0, f"CLI failed with stderr: {result.stderr}")

        # Check that debug output contains a message about debugging mode
        debug_output = result.stdout
        self.assertIn("debugging mode", debug_output.lower())

        # Check for timestamp format (YYYY-MM-DD HH:MM:SS) in the debug output
        timestamp_pattern = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}"
        self.assertRegex(debug_output, timestamp_pattern, "Debug output should contain a properly formatted timestamp")

        # Verify validation message was printed to stdout
        self.assertIn("Configuration is valid!", result.stdout)


class TestCLISessionArguments(unittest.TestCase):
    """Test CLI session-related arguments."""

    def setUp(self):
        """Set up test fixtures."""
        self.original_argv = sys.argv.copy()
        self.temp_dir = tempfile.mkdtemp()
        self.sessions_dir = Path(self.temp_dir) / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

        # Create a sample session file
        self.sample_session_id = "20260214-123456-abcd"
        session_data = {
            "id": self.sample_session_id,
            "created_at": datetime.now().isoformat(),
            "messages": [{"role": "system", "content": "Test system prompt"}, {"role": "user", "content": "Hello"}],
        }
        session_file = self.sessions_dir / f"{self.sample_session_id}.json"
        with open(session_file, "w") as f:
            json.dump(session_data, f)

    def tearDown(self):
        """Clean up after tests."""
        sys.argv = self.original_argv
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    @patch("src.openjaw.cli.load_config")
    @patch("src.openjaw.cli.validate_config")
    @patch("src.openjaw.cli.setup_logging")
    def test_060_session_argument_does_not_raise_typeerror(
        self, mock_setup_logging, mock_validate_config, mock_load_config
    ):
        """Test --session argument does not raise TypeError about session_id.

        This test verifies that passing --session to the CLI does not cause:
        TypeError: interactive_loop() got an unexpected keyword argument 'session_id'
        """
        # Setup mock config
        mock_config = MagicMock()
        mock_config.memory.sessions_directory = str(self.sessions_dir)
        mock_config.logging.level = "INFO"
        mock_config.logging.directory = str(Path(self.temp_dir) / "logs")
        mock_config.DEVMODE = False
        mock_load_config.return_value = mock_config

        # Set up CLI args with session
        sys.argv = ["openjaw", "--session", self.sample_session_id]

        # This should NOT raise TypeError about session_id
        # Currently it does, so this test will fail until the bug is fixed
        try:
            main()
        except TypeError as e:
            if "session_id" in str(e):
                self.fail(f"interactive_loop() should accept session_id keyword argument: {e}")
            raise
        except SystemExit:
            # SystemExit is ok - it means the CLI ran without TypeError
            pass

    @patch("src.openjaw.cli.load_config")
    @patch("src.openjaw.cli.validate_config")
    @patch("src.openjaw.cli.setup_logging")
    @patch("src.openjaw.memory.session.SessionManager")
    def test_020_list_sessions_command(
        self, mock_session_manager_class, mock_setup_logging, mock_validate_config, mock_load_config
    ):
        """Test --list-sessions command lists available sessions."""
        # Setup mock config
        mock_config = MagicMock()
        mock_config.memory.sessions_directory = str(self.sessions_dir)
        mock_config.logging.level = "INFO"
        mock_config.logging.directory = str(Path(self.temp_dir) / "logs")
        mock_config.DEVMODE = False
        mock_load_config.return_value = mock_config

        # Setup mock SessionManager
        mock_session_manager = MagicMock()
        mock_session_manager.list_sessions.return_value = [
            {"session_id": self.sample_session_id, "last_updated": datetime.now().isoformat(), "message_count": 2}
        ]
        mock_session_manager_class.return_value = mock_session_manager

        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output

        # Set up CLI args
        sys.argv = ["openjaw", "--list-sessions"]

        try:
            main()
        except SystemExit as e:
            # Should exit with code 0
            self.assertEqual(e.code, 0)

        # Restore stdout
        sys.stdout = sys.__stdout__

        # Verify output contains session info
        output = captured_output.getvalue()
        self.assertIn(self.sample_session_id, output)
        self.assertIn("2", output)  # message count

    @patch("src.openjaw.cli.load_config")
    @patch("src.openjaw.cli.validate_config")
    @patch("src.openjaw.cli.setup_logging")
    @patch("src.openjaw.memory.session.SessionManager")
    def test_030_list_sessions_empty_directory(
        self, mock_session_manager_class, mock_setup_logging, mock_validate_config, mock_load_config
    ):
        """Test --list-sessions with no sessions shows appropriate message."""
        # Setup mock config
        mock_config = MagicMock()
        mock_config.memory.sessions_directory = str(self.sessions_dir)
        mock_config.logging.level = "INFO"
        mock_config.logging.directory = str(Path(self.temp_dir) / "logs")
        mock_config.DEVMODE = False
        mock_load_config.return_value = mock_config

        # Setup mock SessionManager with empty list
        mock_session_manager = MagicMock()
        mock_session_manager.list_sessions.return_value = []
        mock_session_manager_class.return_value = mock_session_manager

        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output

        # Set up CLI args
        sys.argv = ["openjaw", "--list-sessions"]

        try:
            main()
        except SystemExit as e:
            self.assertEqual(e.code, 0)

        # Restore stdout
        sys.stdout = sys.__stdout__

        # Verify output indicates no sessions
        output = captured_output.getvalue()
        self.assertIn("no sessions found", output.lower())

    @patch("src.openjaw.cli.asyncio.run")
    @patch("src.openjaw.cli.core.interactive_loop", new_callable=MagicMock)  # see _async-mock-hint_
    @patch("src.openjaw.cli.load_config")
    @patch("src.openjaw.cli.validate_config")
    @patch("src.openjaw.cli.setup_logging")
    # _async-mock-hint_: Python 3.11+ automatically uses AsyncMock when patch targets an async function
    # (like core.interactive_loop). Here, however, that heuristic is wrong because we are not awaiting
    # the mock—you're intercepting the call and passing the resulting coroutine to another mock that never
    # executes it.
    def test_040_session_argument_passed_to_interactive_loop(
        self, mock_setup_logging, mock_validate_config, mock_load_config, mock_interactive_loop, mock_asyncio_run
    ):
        """Test --session argument is passed to interactive_loop."""
        # Setup mock config
        mock_config = MagicMock()
        mock_config.memory.sessions_directory = str(self.sessions_dir)
        mock_config.logging.level = "INFO"
        mock_config.logging.directory = str(Path(self.temp_dir) / "logs")
        mock_config.DEVMODE = False
        mock_load_config.return_value = mock_config

        # Set up CLI args with session
        sys.argv = ["openjaw", "--session", self.sample_session_id]

        main()

        # Verify interactive_loop was called with session_id
        mock_interactive_loop.assert_called_once()
        call_kwargs = mock_interactive_loop.call_args.kwargs
        self.assertEqual(call_kwargs.get("session_id"), self.sample_session_id)

    @patch("src.openjaw.cli.asyncio.run")
    @patch("src.openjaw.cli.core.interactive_loop", new_callable=MagicMock)  # see _async-mock-hint_
    @patch("src.openjaw.cli.load_config")
    @patch("src.openjaw.cli.validate_config")
    @patch("src.openjaw.cli.setup_logging")
    def test_050_new_session_argument_creates_new_session(
        self, mock_setup_logging, mock_validate_config, mock_load_config, mock_interactive_loop, mock_asyncio_run
    ):
        """Test --new-session forces creation of new session."""
        # Setup mock config
        mock_config = MagicMock()
        mock_config.memory.sessions_directory = str(self.sessions_dir)
        mock_config.logging.level = "INFO"
        mock_config.logging.directory = str(Path(self.temp_dir) / "logs")
        mock_config.DEVMODE = False
        mock_load_config.return_value = mock_config

        # Set up CLI args with --new-session
        sys.argv = ["openjaw", "--new-session"]

        main()

        # Verify interactive_loop was called with session_id=None (forces new session)
        mock_interactive_loop.assert_called_once()
        call_kwargs = mock_interactive_loop.call_args.kwargs
        self.assertIsNone(call_kwargs.get("session_id"))


if __name__ == "__main__":
    unittest.main()
