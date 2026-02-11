"""Core functionality for OpenJaw."""

import sys
from pathlib import Path

from .release import __version__
from .config import load_config, validate_config, ConfigError


def main():
    """Main entry point for OpenJaw core functionality."""
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        print(f"OpenJaw v{__version__} initialized successfully!")
        print(f"Provider: {config.llm.default_provider}")
        print(f"Default model: {config.llm.default_model}")
        print(f"Enabled tools: {', '.join(config.tools.enabled)}")
        
        # TODO: Initialize agent and start conversation loop
        print("Configuration loaded successfully!")
        
    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
