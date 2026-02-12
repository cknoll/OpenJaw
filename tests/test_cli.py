"""Tests for CLI functionality."""

import unittest
from unittest.mock import patch, MagicMock
import sys
from io import StringIO
from datetime import datetime

from src.openjaw.cli import main


class TestCLI(unittest.TestCase):
    """Test CLI functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.original_argv = sys.argv.copy()

    def tearDown(self):
        """Clean up after tests."""
        sys.argv = self.original_argv

    # TODO-AIDER: make an actual system call to the OpenJaw CLI. only test that debug message is produced, but not its exact wording.
    # time stamp should be present checking should simply check that the format is correct

    @patch('src.openjaw.cli.load_config')
    @patch('src.openjaw.cli.validate_config')
    @patch('src.openjaw.cli.setup_logging')
    def test_debug_flag_logs_debug_message(self, mock_setup_logging, mock_validate_config, mock_load_config):
        """Test that --debug flag produces debug message with timestamp."""
        # Mock configuration
        mock_config = MagicMock()
        mock_config.logging.level = "INFO"
        mock_load_config.return_value = mock_config

        # Mock logger
        mock_logger = MagicMock()
        mock_setup_logging.return_value = mock_logger

        # Set up command line arguments
        sys.argv = ['openjaw', '--validate-only', '--debug']

        # Capture stdout to verify the validation message
        with patch('builtins.print') as mock_print:
            # Run the CLI
            main()

        # Verify config level was set to DEBUG
        self.assertEqual(mock_config.logging.level, "DEBUG")

        # Verify debug message was logged
        mock_logger.debug.assert_any_call(unittest.mock.ANY)

        # Check that the debug message contains expected content
        debug_calls = [call for call in mock_logger.debug.call_args_list
                      if 'Started in debugging mode at' in str(call)]
        self.assertEqual(len(debug_calls), 1)

        # Verify the debug message format
        debug_message = debug_calls[0][0][0]
        self.assertIn('Started in debugging mode at', debug_message)

        # Verify timestamp format (YYYY-MM-DD HH:MM:SS)
        timestamp_part = debug_message.split('Started in debugging mode at ')[1]
        try:
            datetime.strptime(timestamp_part, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            self.fail(f"Timestamp format is incorrect: {timestamp_part}")

        # Verify validation message was printed
        mock_print.assert_called_with("Configuration is valid!")


if __name__ == '__main__':
    unittest.main()
