"""Core functionality for OpenJaw."""

import sys
from pathlib import Path

from .release import __version__
from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger


def main():
    """Main entry point for OpenJaw core functionality."""
    logger = None
    try:
        # Load configuration
        config = load_config()
        validate_config(config)
        
        # Setup logging
        logger = setup_logging(config.logging)
        logger.info(f"OpenJaw v{__version__} starting up")
        logger.info(f"Provider: {config.llm.default_provider}")
        logger.info(f"Default model: {config.llm.default_model}")
        logger.info(f"Enabled tools: {', '.join(config.tools.enabled)}")
        
        print(f"OpenJaw v{__version__} initialized successfully!")
        print(f"Provider: {config.llm.default_provider}")
        print(f"Default model: {config.llm.default_model}")
        print(f"Enabled tools: {', '.join(config.tools.enabled)}")
        
        # TODO: Initialize agent and start conversation loop
        logger.info("Configuration loaded successfully!")
        print("Configuration loaded successfully!")
        
    except ConfigError as e:
        if logger:
            logger.error(f"Configuration error: {e}")
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        if logger:
            logger.exception(f"Unexpected error: {e}")
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
