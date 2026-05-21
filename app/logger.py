"""Centralized logging configuration for the Coffee Shop Trio API.

Usage:
    from app.logger import get_logger

    logger = get_logger(__name__)
    logger.info("Something happened")
    logger.error("Something went wrong", extra={"user_id": 42})
"""

import logging
import sys

from app.config import EnvironmentEnum, settings

_DEV_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
_PROD_FORMAT = (
    '{"time": "%(asctime)s", "level": "%(levelname)s",'
    ' "logger": "%(name)s", "line": %(lineno)d, "message": "%(message)s"}'
)

_APP_LOGGER_NAME = "app"


def setup_logging() -> None:
    """Configure the root application logger.

    Should be called once during application startup.  Subsequent calls are
    idempotent — handlers are not duplicated if the logger already has one.
    """
    is_dev = settings.environment == EnvironmentEnum.DEVELOPMENT
    level = logging.DEBUG if is_dev else logging.INFO
    fmt = _DEV_FORMAT if is_dev else _PROD_FORMAT

    logger = logging.getLogger(_APP_LOGGER_NAME)

    if logger.handlers:
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(fmt, datefmt="%Y-%m-%dT%H:%M:%S"))
    handler.setLevel(level)

    logger.setLevel(level)
    logger.addHandler(handler)
    logger.propagate = False


def get_logger(name: str) -> logging.Logger:
    """Return a child logger scoped under the application namespace.

    Args:
        name: Typically ``__name__`` of the calling module.

    Returns:
        A :class:`logging.Logger` named ``app.<name>`` (or ``app`` when
        *name* is already ``"app"``).

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Order created", extra={"order_id": 7})
    """
    if name == _APP_LOGGER_NAME or name.startswith(f"{_APP_LOGGER_NAME}."):
        return logging.getLogger(name)
    return logging.getLogger(f"{_APP_LOGGER_NAME}.{name}")
