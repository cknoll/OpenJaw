"""Logging setup with colored CLI output for OpenJaw."""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional

from .config import LoggingConfig


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colored output for different log levels."""

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
    }
    RESET = '\033[0m'

    def __init__(self, fmt: Optional[str] = None, use_colors: bool = True):
        """Initialize colored formatter.

        Args:
            fmt: Log format string
            use_colors: Whether to use colored output
        """
        super().__init__(fmt)
        self.use_colors = use_colors

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors if enabled."""
        if self.use_colors and record.levelname in self.COLORS:
            # Color the level name
            original_levelname = record.levelname
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.RESET}"

            # Format the message
            formatted = super().format(record)

            # Restore original level name
            record.levelname = original_levelname

            return formatted
        else:
            return super().format(record)


def setup_logging(config: LoggingConfig) -> logging.Logger:
    """Setup logging with the given configuration.

    Args:
        config: Logging configuration

    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_dir = Path(config.directory)
    log_dir.mkdir(parents=True, exist_ok=True)

    # Get root logger
    logger = logging.getLogger('openjaw')
    logger.setLevel(getattr(logging, config.level.upper()))

    # Clear any existing handlers
    logger.handlers.clear()

    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, config.level.upper()))

    # Use colors if stdout is a terminal
    use_colors = sys.stdout.isatty()
    console_formatter = ColoredFormatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        use_colors=use_colors
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler with rotation
    log_file = log_dir / 'openjaw.log'
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=config.max_file_size,
        backupCount=config.backup_count
    )
    file_handler.setLevel(logging.DEBUG)  # Always log everything to file

    file_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


def get_logger(name: str = 'openjaw') -> logging.Logger:
    """Get a logger instance.

    Args:
        name: Logger name (defaults to 'openjaw')

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def shutdown_logging():
    """Shutdown logging and close all handlers."""
    logging.shutdown()
