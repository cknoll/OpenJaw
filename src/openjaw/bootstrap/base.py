"""Main bootstrapping logic for OpenJaw setup."""

import os
from pathlib import Path

# This module will handle:
# - asking key questions to the user
# - running some commands to explore the machine
# - connecting to an LLM
# - setting up initial configuration files
# - creating workspace directory structure

def bootstrap():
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
    
    # Create IDENTITY.md based on template with user input
    identity_content = f"""# IDENTITY.md - Who Am I?

- **Name:** {ai_name}
- **Creature:** AI assistant
- **Vibe:** {ai_vibe}

---

This is who I'm becoming. Quick to help, careful with actions.
"""
    
    identity_path = workspace_dir / "IDENTITY.md"
    with open(identity_path, "w") as f:
        f.write(identity_content)
    
    # Create USER.md based on template with user input
    user_content = f"""# USER.md - About Your Human

_Learn about the person you're helping. Update this as you go._

- **Name:** {user_name}
- **What to call them:** {user_call_name}
- **Pronouns:** {user_pronouns}
- **Timezone:** {user_timezone}
- **Notes:** {user_notes}

## Context

_(What do they care about? What projects are they working on? What annoys them? What makes them laugh? Build this over time.)_

---

The more you know, the better you can help. But remember — you're learning about a person, not building a dossier. Respect the difference.
"""
    
    user_path = workspace_dir / "USER.md"
    with open(user_path, "w") as f:
        f.write(user_content)
    
    # Copy other template files to workspace
    template_dir = Path(__file__).parent / "files"
    
    # Copy HEARTBEAT.md template
    heartbeat_src = template_dir / "template_HEARTBEAT.md"
    heartbeat_dst = workspace_dir / "HEARTBEAT.md"
    if heartbeat_src.exists():
        with open(heartbeat_src, "r") as src, open(heartbeat_dst, "w") as dst:
            dst.write(src.read())
    
    # Copy SOUL.md template (using content as is)
    soul_dst = workspace_dir / "SOUL.md"
    with open(soul_dst, "w") as f:
        # Using the content from template_SOUL.md as provided
        f.write(open(template_dir / "template_SOUL.md", "r").read())
    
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
