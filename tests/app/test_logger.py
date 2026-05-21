import logging

from app.logger import _APP_LOGGER_NAME, get_logger, setup_logging


def test_setup_logging_returns_when_handlers_already_exist():
    app_logger = logging.getLogger(_APP_LOGGER_NAME)
    original_handlers = app_logger.handlers[:]
    original_level = app_logger.level
    original_propagate = app_logger.propagate
    existing_handler = logging.NullHandler()

    app_logger.handlers = [existing_handler]

    try:
        setup_logging()

        assert app_logger.handlers == [existing_handler]
    finally:
        app_logger.handlers = original_handlers
        app_logger.setLevel(original_level)
        app_logger.propagate = original_propagate


def test_get_logger_prefixes_non_app_namespaces():
    logger = get_logger("payments")

    assert logger.name == "app.payments"
