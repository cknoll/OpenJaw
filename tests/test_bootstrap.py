"""Test bootstrap functionality."""

import unittest
import subprocess
import tempfile
import os
from pathlib import Path


class TestBootstrap(unittest.TestCase):
    """Test bootstrap functionality."""

    def test_bootstrap_non_interactive_system_call(self):
        """Test that 'openjaw bootstrap --non-interactive' creates expected files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Change to temporary directory
            original_cwd = os.getcwd()
            os.chdir(temp_dir)

            # TODO-AIDER: I do not like this approach of specifying config data here as hardcoded string. Instead it should be taken from the example config files.
            # to achieve this: the first step of the bootstrapping process should be to copy the example config files to the workspace where the bootstrap command is run
            # (in case of this test the temp_dir)

            try:
                # Create minimal config files needed for the command to work
                config_content = """
[llm]
default_provider = "openai"
default_model = "gpt-3.5-turbo"

[llm.providers.openai]
api_base = "https://api.openai.com/v1"

[[llm.providers.openai.models]]
name = "gpt-3.5-turbo"
aliases = ["gpt35"]

[tools]
enabled = ["filesystem", "shell", "web", "memory"]

[memory]
max_conversation_length = 50

[logging]
level = "INFO"
use_colors = true

[bootstrap]
ai_name = "TestAI"
ai_vibe = "Test personality"
user_name = "TestUser"
user_pronouns = "they/them"
user_timezone = "UTC"
user_notes = "Test notes"
"""

                secrets_content = """
[llm.providers.openai]
api_key = "test-key"
"""

                with open("config.toml", "w") as f:
                    f.write(config_content)

                with open("secrets.toml", "w") as f:
                    f.write(secrets_content)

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
                self.assertIn("TestAI", identity_content,
                            "IDENTITY.md should contain the configured AI name")

                # Check that USER.md contains the configured user name
                user_content = Path("workspace/USER.md").read_text()
                self.assertIn("TestUser", user_content,
                            "USER.md should contain the configured user name")

            finally:
                # Always restore original working directory
                os.chdir(original_cwd)
