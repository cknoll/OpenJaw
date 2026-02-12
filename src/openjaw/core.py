"""Core functionality for OpenJaw."""

import sys
from pathlib import Path

from .release import __version__
from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger


def interactive_loop(config):
    """Run the interactive conversation loop."""
    logger = get_logger()
    
    print("OpenJaw AI Assistant")
    print(f"Provider: {config.llm.default_provider}")
    print(f"Model: {config.llm.default_model}")
    print("Type 'exit' to quit, 'help' for commands")
    print("-" * 50)

    while True:
        try:
            user_input = input("> ").strip()

            if user_input.lower() in ["exit", "quit", "q"]:
                logger.info("User requested exit")
                print("Goodbye!")
                break
            elif user_input.lower() == "help":
                logger.debug("User requested help")
                print("Available commands:")
                print("  exit, quit, q - Exit the program")
                print("  help - Show this help message")
                print("  clear - Clear conversation history")
            elif user_input.lower() == "clear":
                logger.info("User cleared conversation history")
                print("Conversation history cleared.")
            elif user_input:
                logger.debug(f"User input: {user_input}")
                # TODO: Send to agent for processing
                print(f"You said: {user_input}")
                print("(Agent processing not implemented yet)")

        except KeyboardInterrupt:
            logger.info("Interrupted by user (Ctrl+C)")
            print("\nGoodbye!")
            break
        except EOFError:
            logger.info("EOF received")
            print("\nGoodbye!")
            break


def main():
    pass
