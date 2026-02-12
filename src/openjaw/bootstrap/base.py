"""Main bootstrapping logic for OpenJaw setup."""

import os
from pathlib import Path
from string import Template

# This module will handle:
# - asking key questions to the user
# - running some commands to explore the machine
# - connecting to an LLM
# - setting up initial configuration files
# - creating workspace directory structure



class BootstrapManager:
    def __init__(self):
        pass

# TODO-AIDER: convert the following functions to use BootstrapManager. important data should be stored as instance variables

def bootstrap(non_interactive=False, config=None):
    create_context_files(non_interactive=non_interactive, config=config)

def create_workspace():
    # Create workspace directory if it doesn't exist
    workspace_dir = Path("workspace")
    workspace_dir.mkdir(exist_ok=True)

def create_context_files(non_interactive=False, config=None):
    """Bootstrap OpenJaw by asking user questions and setting up workspace files."""
    # TODO-AIDER: Get default values from config or raise exception if not found
    if config:
        default_ai_name = config.bootstrap.ai_name
        default_ai_vibe = config.bootstrap.ai_vibe
        default_user_name = config.bootstrap.user_name
        default_user_pronouns = config.bootstrap.user_pronouns
        default_user_timezone = config.bootstrap.user_timezone
        default_user_notes = config.bootstrap.user_notes
    else:
        default_ai_name = "Aladin"
        default_ai_vibe = "Helpful and cautious"
        default_user_name = "User"
        default_user_pronouns = "_(to learn)_"
        default_user_timezone = "_(to learn)_"
        default_user_notes = "Just met during bootstrap."

    if non_interactive:
        print("Running bootstrap in non-interactive mode with default values...")
        ai_name = default_ai_name
        ai_vibe = default_ai_vibe
        user_name = default_user_name
        user_call_name = default_user_name
        user_pronouns = default_user_pronouns
        user_timezone = default_user_timezone
        user_notes = default_user_notes
    else:
        # TODO-AIDER: convert this user-interaction to a separate method of the class
        print("Welcome to OpenJaw bootstrap!")
        print("I'll ask you a few questions to set up your workspace.\n")

        # Gather information for IDENTITY.md
        print("First, let me learn about your AI assistant identity:")
        ai_name = input(f"What would you like to name your AI assistant? [{default_ai_name}]: ").strip() or default_ai_name
        ai_vibe = input(f"How would you describe the assistant's personality/vibe? [{default_ai_vibe}]: ").strip() or default_ai_vibe

        # Gather information for USER.md
        print("\nNow, let me learn about you:")
        user_name = input(f"What's your name? [{default_user_name}]: ").strip() or default_user_name
        user_call_name = input(f"What should the assistant call you? [{user_name}]: ").strip() or user_name
        user_pronouns = input("What are your pronouns? (optional): ").strip() or default_user_pronouns
        user_timezone = input("What's your timezone? (optional): ").strip() or default_user_timezone
        user_notes = input(f"Any initial notes about yourself? [{default_user_notes}]: ").strip() or default_user_notes


    # Template directory
    template_dir = Path(__file__).parent / "files"

    # Create IDENTITY.md from template
    identity_template_path = template_dir / "template_IDENTITY.md"
    with open(identity_template_path, "r") as f:
        identity_template = Template(f.read())

    identity_content = identity_template.substitute(
        ai_name=ai_name,
        ai_vibe=ai_vibe
    )

    # TODO-AIDER: Note that `workspace_dir` is unknown in the rest of this function. This can be solved by conversion to a class with proper instance variables

    identity_path = workspace_dir / "IDENTITY.md"
    with open(identity_path, "w") as f:
        f.write(identity_content)

    # Create USER.md from template
    user_template_path = template_dir / "template_USER.md"
    with open(user_template_path, "r") as f:
        user_template = Template(f.read())

    user_content = user_template.substitute(
        user_name=user_name,
        user_call_name=user_call_name,
        user_pronouns=user_pronouns,
        user_timezone=user_timezone,
        user_notes=user_notes
    )

    user_path = workspace_dir / "USER.md"
    with open(user_path, "w") as f:
        f.write(user_content)

    # Copy other template files to workspace (no templating needed)
    # Copy HEARTBEAT.md template
    heartbeat_src = template_dir / "template_HEARTBEAT.md"
    heartbeat_dst = workspace_dir / "HEARTBEAT.md"
    if heartbeat_src.exists():
        with open(heartbeat_src, "r") as src, open(heartbeat_dst, "w") as dst:
            dst.write(src.read())

    # Copy SOUL.md template
    soul_src = template_dir / "template_SOUL.md"
    soul_dst = workspace_dir / "SOUL.md"
    if soul_src.exists():
        with open(soul_src, "r") as src, open(soul_dst, "w") as dst:
            dst.write(src.read())

    # Create memories directory
    memories_dir = workspace_dir / "memories"
    memories_dir.mkdir(exist_ok=True)

    print(f"\nBootstrap complete! Files created in {workspace_dir.absolute()}:")
    print(f"- IDENTITY.md (AI assistant: {ai_name})")
    print(f"- USER.md (User: {user_name})")
    print("- HEARTBEAT.md")
    print("- SOUL.md")
    print("- memories/ directory")
    print("\nYou can now start using OpenJaw!")
