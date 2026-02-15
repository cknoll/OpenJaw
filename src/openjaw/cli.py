"""Command-line interface for OpenJaw."""

import sys
import argparse
import asyncio
from pathlib import Path

from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger
from . import core
from . import release

# useful for debugging
from ipydex import IPS, activate_ips_on_exception

activate_ips_on_exception()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="OpenJaw AI Assistant")
    parser.add_argument("cmd", nargs="?", help="Command to run (optional, starts interactive mode if not provided)")
    parser.add_argument("--config", default="config.toml", help="Path to configuration file (default: config.toml)")
    parser.add_argument("--secrets", default="secrets.toml", help="Path to secrets file (default: secrets.toml)")
    parser.add_argument("--validate-only", action="store_true", help="Only validate configuration and exit")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument(
        "--non-interactive", action="store_true", help="Run bootstrap in non-interactive mode using default values"
    )
    parser.add_argument(
        "--no-secrets", action="store_true", help="Skip copying secrets file during bootstrap"
    )
    parser.add_argument("--version", action="store_true", help="Print version and exit")

    args = parser.parse_args()

    if args.version:
        print(f"OpenJaw {release.__version__}")
        sys.exit(0)

    logger = None

    try:
        # Load and validate configuration
        # if an error occurs here, it requires special treatment
        try:
            # Use fallback to example config files when in bootstrap mode
            allow_fallback = args.cmd == "bootstrap"
            config = load_config(args.config, args.secrets, allow_fallback=allow_fallback)
        except ConfigError as e:
            config = None
            raise
        # validate configuration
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

                bootstrap(non_interactive=args.non_interactive, config=config, no_secrets=args.no_secrets)
            else:
                print(f"Unknown command: {args.cmd}")
                core.main()
        else:
            # Interactive mode
            logger.info("Starting interactive mode")
            asyncio.run(core.interactive_loop(config))

    except ConfigError as e:
        if logger:
            logger.error(f"Configuration error: {e}")
        print(f"Configuration error: {e}", file=sys.stderr)
        if config and config.DEVMODE:
            raise
        sys.exit(1)
    except Exception as e:
        if logger:
            logger.exception(f"Unexpected error: {e}")
        print(f"Unexpected error: {e}", file=sys.stderr)
        if config and config.DEVMODE:
            raise
        sys.exit(1)
    finally:
        if logger:
            logger.info("OpenJaw CLI shutting down")


if __name__ == "__main__":
    main()
