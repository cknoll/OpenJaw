"""Test bootstrap functionality."""

import unittest
import subprocess
import tempfile
import os
import shutil
from pathlib import Path


class TestBootstrap(unittest.TestCase):
    """Test bootstrap functionality."""

    def _copy_example_config_files(self, target_dir):
        """Copy example config files to target directory and rename them."""
        # Get the project root directory (assuming we're in tests/ subdirectory)
        project_root = Path(__file__).parent.parent
        
        # Copy config-example.toml to config.toml
        config_example = project_root / "config-example.toml"
        config_target = Path(target_dir) / "config.toml"
        shutil.copy2(config_example, config_target)
        
        # Copy secrets-example.toml to secrets.toml
        secrets_example = project_root / "secrets-example.toml"
        secrets_target = Path(target_dir) / "secrets.toml"
        shutil.copy2(secrets_example, secrets_target)

    def test_bootstrap_non_interactive_system_call(self):
        """Test that 'openjaw bootstrap --non-interactive' creates expected files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Change to temporary directory
            original_cwd = os.getcwd()
            os.chdir(temp_dir)

            try:
                # Copy example config files to temp directory
                self._copy_example_config_files(temp_dir)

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
