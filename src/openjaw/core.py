"""Core functionality for OpenJaw."""

import sys
from pathlib import Path

from .release import __version__
from .config import load_config, validate_config, ConfigError
from .logging import setup_logging, get_logger


def main():
    pass
