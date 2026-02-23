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


def _setup_multi_agent_workspaces(workspaces: list[str]) -> tuple[list[Path], list[str]]:
    """Setup workspace paths and extract agent names.

    Args:
        workspaces: List of workspace directory paths

    Returns:
        Tuple of (workspace_paths, agent_names)
    """
    workspace_paths = [Path(w) for w in workspaces]
    agent_names = [ws.name for ws in workspace_paths]
    return workspace_paths, agent_names


def _create_message_hub(workspace_paths: list[Path], agent_names: list[str]) -> MessageHub:
    """Create the message hub for inter-agent communication.

    Args:
        workspace_paths: List of workspace Path objects
        agent_names: List of agent names

    Returns:
        Configured MessageHub instance
    """
    return MessageHub(workspaces=workspace_paths, agent_names=agent_names)


def _create_agent_adapters(
    config, workspace_paths: list[Path], agent_names: list[str]
) -> dict[str, AgentAdapter]:
    """Create agent adapters for each workspace.

    Args:
        config: Configuration object
        workspace_paths: List of workspace Path objects
        agent_names: List of agent names

    Returns:
        Dictionary mapping agent names to their adapters
    """
    logger = get_logger()
    agents = {}
    for name, ws in zip(agent_names, workspace_paths):
        agents[name] = AgentAdapter(config=config, agent_name=name, session_id=None)
        logger.debug(f"Created agent adapter for {name} in {ws}")
    return agents


async def _send_initial_message(
    hub: MessageHub,
    agent_names: list[str],
    initial_message: str,
    messaging_mode: str,
) -> bool:
    """Send initial message from first agent to second agent.

    Args:
        hub: MessageHub instance
        agent_names: List of agent names
        initial_message: Message to send
        messaging_mode: "default" or "auto"

    Returns:
        True if message was sent, False if cancelled or not possible
    """
    logger = get_logger()
    first_agent = agent_names[0]
    second_agent = agent_names[1] if len(agent_names) > 1 else None

    if not second_agent:
        logger.warning("Cannot send initial message: need at least 2 agents")
        return False

    logger.info(f"Sending initial message from {first_agent} to {second_agent}")
    print(f"\n[◀ {first_agent}]")
    print(f"{initial_message}")

    if messaging_mode == "default":
        confirm = input("Confirm? [Y/n]: ").strip().lower()
        if confirm == "n":
            print("Message rejected. Exiting.")
            return False

    await hub.send_message(
        from_agent=first_agent,
        to_agent=second_agent,
        content=initial_message,
        sender_id=first_agent,
    )
    print(f"✓ Message sent to {second_agent}\n")
    return True


async def _process_agent_messages(
    hub: MessageHub,
    agents: dict[str, AgentAdapter],
    agent_names: list[str],
    messaging_mode: str,
    polling_interval: float,
) -> None:
    """Main loop: process incoming messages for all agents.

    Args:
        hub: MessageHub instance
        agents: Dictionary of agent adapters
        agent_names: List of agent names
        messaging_mode: "default" or "auto"
        polling_interval: Seconds between inbox checks
    """
    logger = get_logger()

    try:
        while True:
            for agent_name in agent_names:
                messages = await hub.check_for_messages(agent_name)

                for msg in messages:
                    if not msg.read:
                        print(f"\n[◀ {msg.sender_name}]")
                        print(f"{msg.content}")

                        inbox = hub.get_inbox_manager(agent_name)
                        inbox.mark_as_read(msg.id)

                        if messaging_mode == "default":
                            response = input("Respond? [Y/n]: ").strip().lower()
                            if response == "n":
                                print("Exiting multi-agent mode.")
                                return

                            user_response = input("Your response: ").strip()
                            if user_response:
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
                            adapter = agents[agent_name]

                            # Show thinking indicator
                            print(f"\n🤔 [{agent_name}] Thinking...")

                            # Process message and get LLM response
                            response = await adapter.process_message_and_get_response([msg])

                            # Display the response
                            print(f"\n[▶ {agent_name}]")
                            print(f"{response}")

                            # Ask for human confirmation
                            confirm = input("Confirm? [Y/n]: ").strip().lower()
                            if confirm == "n":
                                print("Message rejected. Exiting.")
                                return

                            # Send response to other agents
                            await adapter.send_response(hub, response)
                            print(f"✓ Response sent to other agents\n")

            await asyncio.sleep(polling_interval)

    except KeyboardInterrupt:
        logger.info("Multi-agent mode interrupted")
        print("\nGoodbye!")
    except EOFError:
        logger.info("EOF received in multi-agent mode")
        print("\nGoodbye!")


async def multi_agent_loop(config, workspaces: list[str], initial_message: str = None):
    """Run the multi-agent communication loop.

    Args:
        config: Configuration object
        workspaces: List of workspace directory paths
        initial_message: Optional initial message to send from the first agent
    """
    logger = get_logger()
    logger.info(f"Starting multi-agent mode with {len(workspaces)} agents")

    workspace_paths, agent_names = _setup_multi_agent_workspaces(workspaces)

    print("=" * 60)
    print("Multi-Agent Mode")
    print(f"Agents: {', '.join(agent_names)}")
    print(f"Mode: {config.messaging.mode}")
    print("=" * 60)

    hub = _create_message_hub(workspace_paths, agent_names)
    agents = _create_agent_adapters(config, workspace_paths, agent_names)

    if initial_message:
        sent = await _send_initial_message(
            hub, agent_names, initial_message, config.messaging.mode
        )
        if not sent:
            return

    await _process_agent_messages(
        hub, agents, agent_names, config.messaging.mode, config.messaging.polling_interval
    )
