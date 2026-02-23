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
from .messaging import MessageHub, AgentAdapter


async def interactive_loop(config):
    """Run the interactive conversation loop."""
    logger = get_logger()

    # Initialize session manager and create/get session
    session_manager = SessionManager(config.memory.sessions_directory)
    session_id = session_manager.create_session()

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


async def multi_agent_loop(config, workspaces: list[str], initial_message: str = None):
    """Run the multi-agent communication loop.

    Args:
        config: Configuration object
        workspaces: List of workspace directory paths
        initial_message: Optional initial message to send from the first agent
    """
    logger = get_logger()
    logger.info(f"Starting multi-agent mode with {len(workspaces)} agents")

    # Create workspace Path objects
    workspace_paths = [Path(w) for w in workspaces]

    # Extract agent names from workspace directory names
    agent_names = [ws.name for ws in workspace_paths]

    print("=" * 60)
    print("Multi-Agent Mode")
    print(f"Agents: {', '.join(agent_names)}")
    print(f"Mode: {config.messaging.mode}")
    print("=" * 60)

    # Create message hub
    hub = MessageHub(workspaces=workspace_paths, agent_names=agent_names)

    # Create agent adapters
    agents = {}
    for name, ws in zip(agent_names, workspace_paths):
        agents[name] = AgentAdapter(config=config, agent_name=name, session_id=None)
        logger.debug(f"Created agent adapter for {name} in {ws}")

    # Send initial message if provided
    if initial_message:
        first_agent = agent_names[0]
        second_agent = agent_names[1] if len(agent_names) > 1 else None

        if second_agent:
            logger.info(f"Sending initial message from {first_agent} to {second_agent}")
            print(f"\n[◀ {first_agent}]")
            print(f"{initial_message}")

            if config.messaging.mode == "default":
                confirm = input("Confirm? [Y/n]: ").strip().lower()
                if confirm == "n":
                    print("Message rejected. Exiting.")
                    return
                # Default is to confirm (empty input)

            await hub.send_message(
                from_agent=first_agent,
                to_agent=second_agent,
                content=initial_message,
                sender_id=first_agent,
            )
            print(f"✓ Message sent to {second_agent}\n")
        else:
            logger.warning("Cannot send initial message: need at least 2 agents")

    # Main loop
    try:
        while True:
            # Check each agent's inbox for new messages
            for agent_name in agent_names:
                messages = await hub.check_for_messages(agent_name)

                for msg in messages:
                    if not msg.read:
                        # Display message
                        print(f"\n[◀ {msg.sender_name}]")
                        print(f"{msg.content}")

                        # Mark as read
                        inbox = hub.get_inbox_manager(agent_name)
                        inbox.mark_as_read(msg.id)

                        # In default mode, allow user to respond
                        if config.messaging.mode == "default":
                            response = input("Respond? [Y/n]: ").strip().lower()
                            if response == "n":
                                print("Exiting multi-agent mode.")
                                return
                            # Default is to respond

                            # Get user input for response
                            user_response = input("Your response: ").strip()
                            if user_response:
                                # Send response to other agents
                                for other_agent in agent_names:
                                    if other_agent != agent_name:
                                        await hub.send_message(
                                            from_agent=agent_name,
                                            to_agent=other_agent,
                                            content=user_response,
                                            sender_id=agent_name,
                                        )
                                print(f"✓ Response sent to other agents\n")
                        else:
                            # Auto mode: process with agent
                            adapter = agents[agent_name]
                            await adapter.process_incoming_messages([msg])

                            # Get response from agent
                            response = input(f"\n[{agent_name}] Enter response (or press Enter to skip): ").strip()
                            if response:
                                await adapter.send_response(hub, response)
                                print(f"✓ Response sent\n")

            # Poll at interval
            await asyncio.sleep(config.messaging.polling_interval)

    except KeyboardInterrupt:
        logger.info("Multi-agent mode interrupted")
        print("\nGoodbye!")
    except EOFError:
        logger.info("EOF received in multi-agent mode")
        print("\nGoodbye!")
