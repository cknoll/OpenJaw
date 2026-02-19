"""Core functionality for OpenJaw."""

import sys
import asyncio
from pathlib import Path

from .release import __version__
from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger
from .agent.agent import Agent
from .agent.llm import LLMClientError
from .memory.session import SessionManager


async def interactive_loop(config):
    """Run the interactive conversation loop."""
    logger = get_logger()

    # Initialize session manager and create/get session
    session_manager = SessionManager(config.memory.sessions_directory)
    session = session_manager.create_session()
    session_id = session.session_id

    print("OpenJaw AI Assistant")
    print(f"Session: {session_id}")
    print(f"Provider: {config.llm.default_provider}")
    print(f"Model: {config.llm.default_model}")
    print("Type 'exit' to quit, 'help' for commands")
    print("-" * 50)

    # Initialize the agent with session_id
    try:
        agent = Agent(config, session_id=session_id)
        logger.info(f"Agent initialized successfully with session {session_id}")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        print(f"Error: Failed to initialize AI agent: {e}")
        return

    while True:
        try:
            user_input = input("> ").strip()

            if user_input.lower() in ["/exit", "/quit", "/q"]:
                logger.info("User requested exit")
                print("Goodbye!")
                break
            elif user_input.lower() == "/help":
                logger.debug("User requested help")
                print("Available commands:")
                print("  /exit, /quit, /q - Exit the program")
                print("  /help - Show this help message")
                print("  /clear - Clear conversation history")
                print("  /status - Show conversation status")
                print("  /sessions - List available sessions")
                print("  /save - Manually save current session")
            elif user_input.lower() == "/clear":
                logger.info("User cleared conversation history")
                agent.clear_conversation()
                print("Conversation history cleared.")
            elif user_input.lower() == "/status":
                logger.debug("User requested status")
                msg_count = agent.get_conversation_length()
                print(f"Session ID: {session_id}")
                print(f"Conversation messages: {msg_count}")
                print(f"Provider: {config.llm.default_provider}")
                print(f"Model: {config.llm.default_model}")
            elif user_input.lower() == "/sessions":
                logger.debug("User requested sessions list")
                sessions = session_manager.list_sessions()
                if sessions:
                    print("Available sessions:")
                    for sess in sessions:
                        print(f"  {sess['session_id']} - {sess['message_count']} messages ({sess['last_updated']})")
                else:
                    print("No saved sessions found.")
            elif user_input.lower() == "/save":
                logger.info("User requested manual session save")
                try:
                    session_manager.save_session(session_id, agent.conversation_history)
                    print(f"Session {session_id} saved successfully.")
                except Exception as e:
                    logger.error(f"Failed to save session: {e}")
                    print(f"❌ Error saving session: {e}")
            elif user_input:
                logger.debug(f"User input: {user_input}")

                # Show thinking indicator
                print("🤔 Thinking...")

                try:
                    # Process message with agent
                    response = await agent.process_message(user_input)
                    print(f"\n{response}\n")

                except LLMClientError as e:
                    logger.error(f"LLM error: {e}")
                    print(f"❌ Error communicating with AI: {e}")
                    print("Please check your configuration and try again.")
                    if config.DEVMODE:
                        raise

                except Exception as e:
                    logger.error(f"Unexpected error: {e}")
                    print(f"❌ Unexpected error: {e}")
                    if config.DEVMODE:
                        raise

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
