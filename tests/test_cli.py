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

    def test_debug_flag_logs_debug_message(self):
        """Test that --debug flag produces debug message with timestamp via actual CLI call."""
        import subprocess
        import re
        
        # Run the actual CLI command with debug flag
        result = subprocess.run(
            [sys.executable, '-m', 'openjaw.cli', '--validate-only', '--debug'],
            capture_output=True,
            text=True,
            cwd='.'
        )
        
        # Check that the command succeeded
        self.assertEqual(result.returncode, 0, f"CLI failed with stderr: {result.stderr}")
        
        # Check that debug output contains a message about debugging mode
        debug_output = result.stderr  # Debug logs typically go to stderr
        self.assertIn('debugging mode', debug_output.lower())
        
        # Check for timestamp format (YYYY-MM-DD HH:MM:SS) in the debug output
        timestamp_pattern = r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}'
        self.assertRegex(debug_output, timestamp_pattern, 
                        "Debug output should contain a properly formatted timestamp")
        
        # Verify validation message was printed to stdout
        self.assertIn("Configuration is valid!", result.stdout)


if __name__ == '__main__':
    unittest.main()
