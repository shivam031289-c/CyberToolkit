"""
utils/logger.py
----------------
Centralized logging for CyberToolkit. Every tool/module should obtain a
logger via get_logger(__name__) rather than configuring logging itself.

Design goals:
    - Single log file for the whole application (configurable in config.py)
    - Never log secrets (passwords, API keys, raw sensitive input)
    - Optional console echo, off by default to keep the CLI clean
"""

import logging
import os
import sys

# Allow running this file/module standalone or as part of the package
try:
    import config
except ImportError:  # pragma: no cover
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import config

_LEVEL_MAP = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

_configured = False


def _configure_root_logger():
    """Configure the root 'cybertoolkit' logger exactly once."""
    global _configured
    if _configured:
        return

    logger = logging.getLogger("cybertoolkit")
    logger.setLevel(_LEVEL_MAP.get(config.LOG_LEVEL, logging.INFO))
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt=config.DATE_FORMAT,
    )

    file_handler = logging.FileHandler(config.LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    if config.LOG_TO_CONSOLE:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    _configured = True


def get_logger(name: str = "cybertoolkit") -> logging.Logger:
    """
    Return a namespaced logger, e.g. get_logger('network.ping').
    All namespaced loggers funnel into the same file via the parent
    'cybertoolkit' logger configuration.
    """
    _configure_root_logger()
    full_name = "cybertoolkit" if name in ("cybertoolkit", "__main__") else f"cybertoolkit.{name}"
    return logging.getLogger(full_name)


def redact(value: str, keep: int = 2) -> str:
    """
    Utility to redact a sensitive string before it is ever logged,
    e.g. redact(password) -> 'pa******'.
    """
    if not value:
        return ""
    if len(value) <= keep:
        return "*" * len(value)
    return value[:keep] + "*" * (len(value) - keep)
