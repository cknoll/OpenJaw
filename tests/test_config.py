"""Tests for configuration loading and validation."""

import tempfile
import unittest
from pathlib import Path

from openjaw.config import (
    Config, ConfigError, load_config, validate_config,
    get_model_by_name_or_alias
)


def _get_example_config_dir():
    """Get the directory containing example config files."""
    # Two directories up from openjaw.core module
    import openjaw.core
    core_path = Path(openjaw.core.__file__).parent
    return core_path.parent.parent


class TestConfig(unittest.TestCase):
    """Test configuration loading and validation."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = Path(self.temp_dir) / "config.toml"
        self.secrets_path = Path(self.temp_dir) / "secrets.toml"

    def test_load_basic_config(self):
        """Test loading a basic configuration."""
        example_config_dir = _get_example_config_dir()
        
        # Load content from example files
        config_content = (example_config_dir / "config-example.toml").read_text()
        secrets_content = (example_config_dir / "secrets-example.toml").read_text()
        
        # Replace example API key with test key
        secrets_content = secrets_content.replace(
            'api_key = "your-anthropic-api-key-here"',
            'api_key = "test-api-key"'
        )
        secrets_content = secrets_content.replace(
            'api_key = "your-openai-api-key-here"',
            'api_key = "test-openai-key"'
        )

        self.config_path.write_text(config_content)
        self.secrets_path.write_text(secrets_content)

        config = load_config(str(self.config_path), str(self.secrets_path))

        self.assertEqual(config.llm.default_provider, "anthropic")
        self.assertEqual(config.llm.default_model, "claude-3-5-sonnet-20241022")
        self.assertIn("anthropic", config.llm.providers)
        self.assertEqual(config.llm.providers["anthropic"].api_key, "test-api-key")
        self.assertEqual(len(config.llm.providers["anthropic"].models), 3)  # Updated to match example config
        self.assertEqual(config.tools.enabled, ["filesystem", "shell", "web", "memory"])  # Updated to match example config

    def test_config_file_not_found(self):
        """Test error when config file doesn't exist."""
        with self.assertRaises(ConfigError) as cm:
            load_config("nonexistent.toml")

        self.assertIn("Configuration file not found", str(cm.exception))

    def test_validate_config_missing_provider(self):
        """Test validation fails when default provider doesn't exist."""
        config_content = '''
[llm]
default_provider = "nonexistent"
default_model = "some-model"
'''

        self.config_path.write_text(config_content)

        config = load_config(str(self.config_path), str(self.secrets_path))

        with self.assertRaises(ConfigError) as cm:
            validate_config(config)

        self.assertIn("Default provider 'nonexistent' not found", str(cm.exception))

    def test_validate_config_missing_model(self):
        """Test validation fails when default model doesn't exist in provider."""
        config_content = '''
[llm]
default_provider = "anthropic"
default_model = "nonexistent-model"

[llm.providers.anthropic]
base_url = "https://api.anthropic.com"
models = [
    { name = "claude-3-5-sonnet-20241022", alias = "sonnet-3-5", max_tokens = 200000 }
]
'''

        secrets_content = '''
[llm.providers.anthropic]
api_key = "test-api-key"
'''

        self.config_path.write_text(config_content)
        self.secrets_path.write_text(secrets_content)

        config = load_config(str(self.config_path), str(self.secrets_path))

        with self.assertRaises(ConfigError) as cm:
            validate_config(config)

        self.assertIn("Default model 'nonexistent-model' not found", str(cm.exception))

    def test_get_model_by_alias(self):
        """Test getting model by alias."""
        example_config_dir = _get_example_config_dir()
        
        # Load content from example files
        config_content = (example_config_dir / "config-example.toml").read_text()
        secrets_content = (example_config_dir / "secrets-example.toml").read_text()
        
        # Modify config to use alias as default model
        config_content = config_content.replace(
            'default_model = "claude-3-5-sonnet-20241022"',
            'default_model = "sonnet-3-5"'
        )
        
        # Replace example API key with test key
        secrets_content = secrets_content.replace(
            'api_key = "your-anthropic-api-key-here"',
            'api_key = "test-api-key"'
        )
        secrets_content = secrets_content.replace(
            'api_key = "your-openai-api-key-here"',
            'api_key = "test-openai-key"'
        )

        self.config_path.write_text(config_content)
        self.secrets_path.write_text(secrets_content)

        config = load_config(str(self.config_path), str(self.secrets_path))
        provider = config.llm.providers["anthropic"]

        model = get_model_by_name_or_alias(provider, "sonnet-3-5")
        self.assertIsNotNone(model)
        self.assertEqual(model.name, "claude-3-5-sonnet-20241022")
        self.assertEqual(model.alias, "sonnet-3-5")

        model = get_model_by_name_or_alias(provider, "claude-3-5-sonnet-20241022")
        self.assertIsNotNone(model)

        model = get_model_by_name_or_alias(provider, "nonexistent")
        self.assertIsNone(model)


if __name__ == "__main__":
    unittest.main()
