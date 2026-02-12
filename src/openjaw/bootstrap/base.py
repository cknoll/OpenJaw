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


# TODO-AIDER: Add cli-option to make bootstrap non-interactive (just use default values)
# Also: read all default values from config.toml and adapt config-example.toml accordingly.


def bootstrap():
    create_context_files()

def create_context_files():
    """Bootstrap OpenJaw by asking user questions and setting up workspace files."""
    print("Welcome to OpenJaw bootstrap!")
    print("I'll ask you a few questions to set up your workspace.\n")

    # Create workspace directory if it doesn't exist
    workspace_dir = Path("workspace")
    workspace_dir.mkdir(exist_ok=True)

    # Gather information for IDENTITY.md
    print("First, let me learn about your AI assistant identity:")
    ai_name = input("What would you like to name your AI assistant? [Aladin]: ").strip() or "Aladin"
    ai_vibe = input("How would you describe the assistant's personality/vibe? [Helpful and cautious]: ").strip() or "Helpful and cautious"

    # Gather information for USER.md
    print("\nNow, let me learn about you:")
    user_name = input("What's your name? [User]: ").strip() or "User"
    user_call_name = input(f"What should the assistant call you? [{user_name}]: ").strip() or user_name
    user_pronouns = input("What are your pronouns? (optional): ").strip() or "_(to learn)_"
    user_timezone = input("What's your timezone? (optional): ").strip() or "_(to learn)_"
    user_notes = input("Any initial notes about yourself? [Just met during bootstrap.]: ").strip() or "Just met during bootstrap."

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
