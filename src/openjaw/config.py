"""Configuration loading and validation for OpenJaw."""

import os
import tomllib
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field


@dataclass
class ModelConfig:
    """Configuration for a specific LLM model."""

    name: str
    alias: str
    max_tokens: int


@dataclass
class ProviderConfig:
    """Configuration for an LLM provider."""

    base_url: str
    models: List[ModelConfig]
    api_key: Optional[str] = None


@dataclass
class LLMConfig:
    """LLM configuration."""

    default_provider: str
    default_model: str
    providers: Dict[str, ProviderConfig] = field(default_factory=dict)


@dataclass
class ToolsConfig:
    """Tools configuration."""

    enabled: List[str] = field(default_factory=list)
    shell: Dict[str, Any] = field(
        default_factory=lambda: {
            "allowed_commands": [],  # Empty means use defaults
            "forbidden_patterns": [],  # Additional patterns to block
            "max_execution_time": 30,
            "max_output_size": 10000,
            "enable_networking": False,  # TODO: Implement network isolation
            "enable_filesystem_sandbox": False,  # TODO: Implement sandboxing
        }
    )
    filesystem: Dict[str, Any] = field(default_factory=dict)
    web: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryConfig:
    """Memory configuration."""

    directory: str = "./workspace/memories"
    sessions_directory: str = "./sessions"
    auto_save_sessions: bool = True
    max_file_size: int = 10000
    auto_save_interval: int = 300


@dataclass
class LoggingConfig:
    """Logging configuration."""

    level: str = "INFO"
    directory: str = "./logs"
    max_file_size: int = 10485760
    backup_count: int = 5


@dataclass
class MessagingConfig:
    """Messaging configuration for multi-agent mode."""

    # TODO: This should also be represented in config-example.toml

    enabled: bool = False
    mode: str = "default"  # "default" or "auto"
    polling_interval: float = 2.0


@dataclass
class BootstrapConfig:
    """Bootstrap configuration."""

    ai_name: str = "Aladin"
    ai_vibe: str = "Helpful and cautious"
    user_name: str = "User"
    user_pronouns: str = "_(to learn)_"
    user_timezone: str = "_(to learn)_"
    user_notes: str = "Just met during bootstrap."


@dataclass
class Config:
    """Main configuration class."""

    llm: LLMConfig
    tools: ToolsConfig = field(default_factory=ToolsConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    bootstrap: BootstrapConfig = field(default_factory=BootstrapConfig)
    messaging: MessagingConfig = field(default_factory=MessagingConfig)

    # hardcoded flag to prevent exceptions from being caught (simplifies debugging)
    DEVMODE = True


class ConfigError(Exception):
    """Configuration-related error."""

    pass


def load_config(
    config_path: str = "config.toml", secrets_path: str = "secrets.toml", allow_fallback: bool = False
) -> Config:
    """Load configuration from TOML files.

    Args:
        config_path: Path to the main configuration file
        secrets_path: Path to the secrets configuration file
        allow_fallback: If True, fall back to example config files when main files don't exist

    Returns:
        Config: Loaded and validated configuration

    Raises:
        ConfigError: If configuration is invalid or files cannot be loaded
    """
    if config_path is None:
        config_file = None
    else:
        config_file = Path(config_path)

    if secrets_path is None:
        secrets_file = None
    else:
        secrets_file = Path(secrets_path)

    fallback_base_dir = Path(__file__).parent.parent.parent

    # Load main config
    if config_file is None or not config_file.exists():
        if allow_fallback:
            # Fall back to example config file
            config_file = fallback_base_dir / "config-example.toml"
            if not config_file.exists():
                raise ConfigError(f"Neither configuration file nor example file found: {config_path}")
        else:
            # for manual debugging
            # from ipydex import IPS
            # IPS()

            raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with open(config_file, "rb") as f:
            config_data = tomllib.load(f)
    except Exception as e:
        raise ConfigError(f"Failed to load configuration file {config_path}: {e}")

    # Load secrets if available
    secrets_data = {}
    if secrets_file is not None and secrets_file.exists():
        try:
            with open(secrets_file, "rb") as f:
                secrets_data = tomllib.load(f)
        except Exception as e:
            raise ConfigError(f"Failed to load secrets file {secrets_path}: {e}")
    elif allow_fallback:
        # Fall back to example secrets file
        secrets_fallback = config_file = fallback_base_dir / "secrets-example.toml"
        if secrets_fallback.exists():
            try:
                with open(secrets_fallback, "rb") as f:
                    secrets_data = tomllib.load(f)
            except Exception as e:
                raise ConfigError(f"Failed to load example secrets file {secrets_fallback}: {e}")

    # Merge secrets into config
    _merge_secrets(config_data, secrets_data)

    # Validate and create config objects
    try:
        return _create_config(config_data)
    except Exception as e:
        raise ConfigError(f"Invalid configuration: {e}")


def _merge_secrets(config_data: Dict[str, Any], secrets_data: Dict[str, Any]) -> None:
    """Merge secrets data into config data."""
    if "llm" in secrets_data and "providers" in secrets_data["llm"]:
        if "llm" not in config_data:
            config_data["llm"] = {}
        if "providers" not in config_data["llm"]:
            config_data["llm"]["providers"] = {}

        for provider_name, provider_secrets in secrets_data["llm"]["providers"].items():
            if provider_name in config_data["llm"]["providers"]:
                config_data["llm"]["providers"][provider_name].update(provider_secrets)


def _create_config(data: Dict[str, Any]) -> Config:
    """Create Config object from loaded data."""
    # Parse LLM config
    llm_data = data.get("llm", {})

    # Parse providers
    providers = {}
    for provider_name, provider_data in llm_data.get("providers", {}).items():
        models = []
        for model_data in provider_data.get("models", []):
            models.append(
                ModelConfig(name=model_data["name"], alias=model_data["alias"], max_tokens=model_data["max_tokens"])
            )

        providers[provider_name] = ProviderConfig(
            base_url=provider_data["base_url"], models=models, api_key=provider_data.get("api_key")
        )

    llm_config = LLMConfig(
        default_provider=llm_data.get("default_provider", "anthropic"),
        default_model=llm_data.get("default_model", "claude-3-5-sonnet-20241022"),
        providers=providers,
    )

    # Parse tools config
    tools_data = data.get("tools", {})
    tools_config = ToolsConfig(
        enabled=tools_data.get("enabled", []),
        shell=tools_data.get("shell", {}),
        filesystem=tools_data.get("filesystem", {}),
        web=tools_data.get("web", {}),
    )

    # Parse memory config
    memory_data = data.get("memory", {})
    memory_config = MemoryConfig(
        directory=memory_data.get("directory", "./workspace/memories"),
        sessions_directory=memory_data.get("sessions_directory", "./sessions"),
        auto_save_sessions=memory_data.get("auto_save_sessions", True),
        max_file_size=memory_data.get("max_file_size", 10000),
        auto_save_interval=memory_data.get("auto_save_interval", 300),
    )

    # Parse logging config
    logging_data = data.get("logging", {})
    logging_config = LoggingConfig(
        level=logging_data.get("level", "INFO"),
        directory=logging_data.get("directory", "./logs"),
        max_file_size=logging_data.get("max_file_size", 10485760),
        backup_count=logging_data.get("backup_count", 5),
    )

    # Parse bootstrap config
    bootstrap_data = data.get("bootstrap", {})
    bootstrap_config = BootstrapConfig(
        ai_name=bootstrap_data.get("ai_name", "Aladin"),
        ai_vibe=bootstrap_data.get("ai_vibe", "Helpful and cautious"),
        user_name=bootstrap_data.get("user_name", "User"),
        user_pronouns=bootstrap_data.get("user_pronouns", "_(to learn)_"),
        user_timezone=bootstrap_data.get("user_timezone", "_(to learn)_"),
        user_notes=bootstrap_data.get("user_notes", "Just met during bootstrap."),
    )

    # Parse messaging config
    messaging_data = data.get("messaging", {})
    messaging_config = MessagingConfig(
        enabled=messaging_data.get("enabled", False),
        mode=messaging_data.get("mode", "default"),
        polling_interval=messaging_data.get("polling_interval", 2.0),
    )

    return Config(
        llm=llm_config,
        tools=tools_config,
        memory=memory_config,
        logging=logging_config,
        bootstrap=bootstrap_config,
        messaging=messaging_config,
    )


def validate_config(config: Config) -> None:
    """Validate configuration for common issues.

    Args:
        config: Configuration to validate

    Raises:
        ConfigError: If configuration is invalid
    """
    # Validate default provider exists
    if config.llm.default_provider not in config.llm.providers:
        raise ConfigError(f"Default provider '{config.llm.default_provider}' not found in providers")

    # Validate default model exists in default provider
    default_provider = config.llm.providers[config.llm.default_provider]
    model_names = [model.name for model in default_provider.models]
    model_aliases = [model.alias for model in default_provider.models]

    if config.llm.default_model not in model_names and config.llm.default_model not in model_aliases:
        raise ConfigError(
            f"Default model '{config.llm.default_model}' not found in provider " f"'{config.llm.default_provider}'"
        )

    # Validate API keys for non-local providers
    for provider_name, provider in config.llm.providers.items():
        if provider_name != "ollama" and not provider.api_key:
            raise ConfigError(f"API key required for provider '{provider_name}'")

    # Validate directories exist or can be created
    for directory in [config.memory.directory, config.memory.sessions_directory, config.logging.directory]:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise ConfigError(f"Cannot create directory '{directory}': {e}")


def get_model_by_name_or_alias(provider: ProviderConfig, model_identifier: str) -> Optional[ModelConfig]:
    """Get model by name or alias from a provider.

    Args:
        provider: Provider configuration
        model_identifier: Model name or alias

    Returns:
        ModelConfig if found, None otherwise
    """
    for model in provider.models:
        if model.name == model_identifier or model.alias == model_identifier:
            return model
    return None
