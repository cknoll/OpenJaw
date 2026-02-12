"""Command-line interface for OpenJaw."""

import sys
import argparse
from pathlib import Path

from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger
from . import core

# useful for debugging
# from ipydex import IPS, activate_ips_on_exception
# activate_ips_on_exception()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="OpenJaw AI Assistant")
    parser.add_argument(
        "cmd",
        nargs="?",
        help="Command to run (optional, starts interactive mode if not provided)"
    )
    parser.add_argument(
        "--config",
        default="config.toml",
        help="Path to configuration file (default: config.toml)"
    )
    parser.add_argument(
        "--secrets",
        default="secrets.toml",
        help="Path to secrets file (default: secrets.toml)"
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate configuration and exit"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Run bootstrap in non-interactive mode using default values"
    )

    args = parser.parse_args()

    logger = None

    # TODO-AIDER: Solve the following Problem:

    # config files are usually not available during bootstrapping but currently the cli workflow expects it.
    # Proposed solution:
    # Add optional argument "allow_fallback" in config-loading (default: false).
    # The if we are in bootstrapping mode this argument should be true.

    # `allow_fallback=True` has the consequence, that we do not load the "real" config files but the example config files instead.
    # Hint: to implement this you do not need the content of those files, just assume they are there.

    try:
        # Load and validate configuration
        config = load_config(args.config, args.secrets)
        validate_config(config)

        # Override log level if debug flag is set
        if args.debug:
            config.logging.level = "DEBUG"

        # Setup logging
        logger = setup_logging(config.logging)

        # Log debug mode activation with human-readable timestamp
        if args.debug:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            logger.debug(f"Started in debugging mode at {timestamp}")

        logger.info("OpenJaw CLI starting")
        logger.debug(f"Arguments: {vars(args)}")

        if args.validate_only:
            logger.info("Configuration validation requested")
            print("Configuration is valid!")
            return

        if args.cmd:
            logger.info(f"Running command: {args.cmd}")
            if args.cmd == "bootstrap":
                logger.info("Starting bootstrap procedure")
                from .bootstrap.base import bootstrap
                bootstrap(non_interactive=args.non_interactive, config=config)
            else:
                print(f"Unknown command: {args.cmd}")
                core.main()
        else:
            # Interactive mode
            logger.info("Starting interactive mode")
            print("OpenJaw AI Assistant")
            print(f"Provider: {config.llm.default_provider}")
            print(f"Model: {config.llm.default_model}")
            print("Type 'exit' to quit, 'help' for commands")
            print("-" * 50)

            # TODO: Start conversation loop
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
    finally:
        if logger:
            logger.info("OpenJaw CLI shutting down")


if __name__ == "__main__":
    main()
