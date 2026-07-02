import logging
from pathlib import Path

from app.config.settings import LOG_FILE, LOG_LEVEL


def get_logger(name: str) -> logging.Logger:
    """Create and return a configured logger.

    Args:
        name: The name of the calling module, typically __name__.

    Returns:
        A configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Prevent duplicate handlers
    if logger.hasHandlers():
        return logger

    logger.setLevel(getattr(logging, LOG_LEVEL.upper()))

    # Create logs directory
    log_path = Path(LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL.upper()))

    # File Handler
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(getattr(logging, LOG_LEVEL.upper()))

    # Formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger