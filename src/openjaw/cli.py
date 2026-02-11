"""Command-line interface for OpenJaw."""

import sys
import argparse
from pathlib import Path

from .config import load_config, validate_config, ConfigError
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
    
    args = parser.parse_args()
    
    try:
        # Load and validate configuration
        config = load_config(args.config, args.secrets)
        validate_config(config)
        
        if args.validate_only:
            print("Configuration is valid!")
            return
        
        if args.cmd:
            print(f"Command: {args.cmd}")
            core.main()
        else:
            # Interactive mode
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
                        print("Goodbye!")
                        break
                    elif user_input.lower() == "help":
                        print("Available commands:")
                        print("  exit, quit, q - Exit the program")
                        print("  help - Show this help message")
                        print("  clear - Clear conversation history")
                    elif user_input.lower() == "clear":
                        print("Conversation history cleared.")
                    elif user_input:
                        # TODO: Send to agent for processing
                        print(f"You said: {user_input}")
                        print("(Agent processing not implemented yet)")
                    
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break
                except EOFError:
                    print("\nGoodbye!")
                    break
                
    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
