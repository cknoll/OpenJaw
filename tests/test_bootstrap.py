"""Test bootstrap functionality."""

import unittest
import subprocess
import tempfile
import os
from pathlib import Path
from openjaw.bootstrap.base import BootstrapManager

from ipydex import IPS

DEFAULT_AI_NAME = "Aladin"
DEFAULT_USER_NAME = "User"


class TestBootstrap(unittest.TestCase):
    """Test bootstrap functionality."""

    def test_bootstrap_non_interactive_system_call(self):
        """Test that 'openjaw bootstrap --non-interactive' creates expected files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Change to temporary directory
            original_cwd = os.getcwd()
            os.chdir(temp_dir)

            # TODO: remove this try-finally block and handle it with setUp and TearDown if possible.

            try:
                # Run the bootstrap command
                result = subprocess.run(
                    ["openjaw", "bootstrap", "--non-interactive"],
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                # Check that command succeeded
                self.assertEqual(result.returncode, 0,
                               f"Command failed with stderr: {result.stderr}")

                # Check that workspace directory was created
                workspace_dir = Path("workspace")
                self.assertTrue(workspace_dir.exists(), "workspace directory should be created")
                self.assertTrue(workspace_dir.is_dir(), "workspace should be a directory")

                # Check that expected files were created
                expected_files = [
                    "workspace/IDENTITY.md",
                    "workspace/USER.md",
                    "workspace/HEARTBEAT.md",
                    "workspace/SOUL.md"
                ]

                for file_path in expected_files:
                    path = Path(file_path)
                    self.assertTrue(path.exists(), f"{file_path} should be created")
                    self.assertTrue(path.is_file(), f"{file_path} should be a file")

                    # Check that files are not empty
                    content = path.read_text()
                    self.assertGreater(len(content.strip()), 0,
                                     f"{file_path} should not be empty")

                # Check that memories directory was created
                memories_dir = Path("workspace/memories")
                self.assertTrue(memories_dir.exists(), "memories directory should be created")
                self.assertTrue(memories_dir.is_dir(), "memories should be a directory")

                # Check that IDENTITY.md contains the configured AI name
                identity_content = Path("workspace/IDENTITY.md").read_text()
                self.assertIn(DEFAULT_AI_NAME, identity_content,
                            "IDENTITY.md should contain the configured AI name")

                # Check that USER.md contains the configured user name
                user_content = Path("workspace/USER.md").read_text()
                self.assertIn(DEFAULT_USER_NAME, user_content,
                            "USER.md should contain the configured user name")

            finally:
                # Always restore original working directory
                os.chdir(original_cwd)
