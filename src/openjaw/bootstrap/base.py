"""Main bootstrapping logic for OpenJaw setup."""

import os
import shutil
from pathlib import Path
from string import Template

# This module will handle:
# - asking key questions to the user
# - running some commands to explore the machine
# - connecting to an LLM
# - setting up initial configuration files
# - creating workspace directory structure


class BootstrapManager:
    def __init__(self, config=None):
        self.config = config
        self.workspace_dir = None
        self.template_dir = Path(__file__).parent / "files"

        # Set default values from config or use fallbacks
        if config:
            self.default_ai_name = config.bootstrap.ai_name
            self.default_ai_vibe = config.bootstrap.ai_vibe
            self.default_user_name = config.bootstrap.user_name
            self.default_user_pronouns = config.bootstrap.user_pronouns
            self.default_user_timezone = config.bootstrap.user_timezone
            self.default_user_notes = config.bootstrap.user_notes
        else:
            self.default_ai_name = "Aladin"
            self.default_ai_vibe = "Helpful and cautious"
            self.default_user_name = "User"
            self.default_user_pronouns = "_(to learn)_"
            self.default_user_timezone = "_(to learn)_"
            self.default_user_notes = "Just met during bootstrap."

    def bootstrap(self, non_interactive=False, target_dir=None, no_secrets=False):
        """Main bootstrap entry point."""
        self.create_workspace(target_dir)
        self.copy_example_config_files(target_dir, no_secrets=no_secrets)
        self.create_context_files(non_interactive=non_interactive)

    def create_workspace(self, target_dir=None):
        self.workspace_dir = self._get_target_dir_as_path(target_dir) / "workspace"
        """Create workspace directory if it doesn't exist."""
        self.workspace_dir.mkdir(exist_ok=True)

    def _get_target_dir_as_path(self, target_dir=None):
        if target_dir is None:
            target_dir = Path.cwd()
        else:
            target_dir = Path(target_dir)
        return target_dir

    def copy_example_config_files(self, target_dir=None, no_secrets=False):
        """Copy example config files to target directory and rename them."""
        target_dir = self._get_target_dir_as_path(target_dir)

        # Get the project root directory (go up from src/openjaw/bootstrap/)
        project_root = Path(__file__).parent.parent.parent.parent

        # Copy config-example.toml to config.toml
        config_example = project_root / "config-example.toml"
        config_target = target_dir / "config.toml"
        if config_example.exists():
            shutil.copy2(config_example, config_target)

        # Copy secrets-example.toml to secrets.toml (unless --no-secrets is specified)
        if no_secrets:
            # logging mechanism is not yet established
            print("Skipping secrets.toml")
        else:
            secrets_example = project_root / "secrets-example.toml"
            secrets_target = target_dir / "secrets.toml"
            if secrets_example.exists():
                shutil.copy2(secrets_example, secrets_target)

    def _gather_user_input(self):
        """Gather user input for bootstrap configuration."""
        print("Welcome to OpenJaw bootstrap!")
        print("I'll ask you a few questions to set up your workspace.\n")

        # Gather information for IDENTITY.md
        print("First, let me learn about your AI assistant identity:")
        ai_name = (
            input(f"What would you like to name your AI assistant? [{self.default_ai_name}]: ").strip()
            or self.default_ai_name
        )
        ai_vibe = (
            input(f"How would you describe the assistant's personality/vibe? [{self.default_ai_vibe}]: ").strip()
            or self.default_ai_vibe
        )

        # Gather information for USER.md
        print("\nNow, let me learn about you:")
        user_name = input(f"What's your name? [{self.default_user_name}]: ").strip() or self.default_user_name
        user_call_name = input(f"What should the assistant call you? [{user_name}]: ").strip() or user_name
        user_pronouns = input("What are your pronouns? (optional): ").strip() or self.default_user_pronouns
        user_timezone = input("What's your timezone? (optional): ").strip() or self.default_user_timezone
        user_notes = (
            input(f"Any initial notes about yourself? [{self.default_user_notes}]: ").strip() or self.default_user_notes
        )

        return {
            "ai_name": ai_name,
            "ai_vibe": ai_vibe,
            "user_name": user_name,
            "user_call_name": user_call_name,
            "user_pronouns": user_pronouns,
            "user_timezone": user_timezone,
            "user_notes": user_notes,
        }

    def render_template(self, template_path: Path|str, target_path: Path|str, data: dict|None = None):
        if data is None:
            data = {}
        with open(template_path, "r") as f:
            template = Template(f.read())

        # Convert target_path to Path object and resolve relative to workspace_dir
        target_path = Path(target_path)
        if not target_path.is_absolute():
            target_path = self.workspace_dir / target_path

        # Create parent directories if they don't exist
        target_path.parent.mkdir(parents=True, exist_ok=True)

        with open(target_path, "w") as f:
            f.write(template.substitute(**data))

    def create_context_files(self, non_interactive=False):
        """Bootstrap OpenJaw by asking user questions and setting up workspace files."""
        if non_interactive:
            print("Running bootstrap in non-interactive mode with default values...")
            user_data = {
                "ai_name": self.default_ai_name,
                "ai_vibe": self.default_ai_vibe,
                "user_name": self.default_user_name,
                "user_call_name": self.default_user_name,
                "user_pronouns": self.default_user_pronouns,
                "user_timezone": self.default_user_timezone,
                "user_notes": self.default_user_notes,
            }
        else:
            user_data = self._gather_user_input()

        # Create IDENTITY.md from template
        identity_template_path = self.template_dir / "template_IDENTITY.md"
        self.render_template(
            identity_template_path,
            "IDENTITY.md",
            {"ai_name": user_data["ai_name"], "ai_vibe": user_data["ai_vibe"]}
        )

        # Create USER.md from template
        user_template_path = self.template_dir / "template_USER.md"
        self.render_template(
            user_template_path,
            "USER.md",
            {
                "user_name": user_data["user_name"],
                "user_call_name": user_data["user_call_name"],
                "user_pronouns": user_data["user_pronouns"],
                "user_timezone": user_data["user_timezone"],
                "user_notes": user_data["user_notes"],
            }
        )

        # Copy other template files to workspace using render_template
        # Copy HEARTBEAT.md template
        heartbeat_template_path = self.template_dir / "template_HEARTBEAT.md"
        self.render_template(heartbeat_template_path, "HEARTBEAT.md")

        # Copy SOUL.md template
        soul_template_path = self.template_dir / "template_SOUL.md"
        self.render_template(soul_template_path, "SOUL.md")

        # Create LESSONS_LEARNED.md in memories directory
        memories_template_path = self.template_dir / "template_LESSONS_LEARNED.md"
        self.render_template(
            memories_template_path, "memories/LESSONS_LEARNED.md", {"ai_name": user_data["ai_name"]}
        )

        print(f"\nBootstrap complete! Files created in {self.workspace_dir.absolute()}:")
        print(f"- IDENTITY.md (AI assistant: {user_data['ai_name']})")
        print(f"- USER.md (User: {user_data['user_name']})")
        print("- HEARTBEAT.md")
        print("- SOUL.md")
        print("- memories/ directory")
        print("\nYou can now start using OpenJaw!")


def bootstrap(non_interactive=False, config=None, no_secrets=False):
    """Legacy function wrapper for backward compatibility."""
    manager = BootstrapManager(config)
    manager.bootstrap(non_interactive=non_interactive, no_secrets=no_secrets)
