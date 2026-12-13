import logging.handlers
import sys
from typing import Any

from keevee.server.config import (
    DEFAULT_LOG_FILE_ENCODING,
    DEFAULT_LOG_FILE_MODE,
    DEFAULT_LOG_ROTATING_BACKUP_COUNT,
    DEFAULT_LOG_ROTATING_MAX_BYTES,
    DEFAULT_LOG_STREAM_TARGET,
    DEFAULT_LOG_TIMED_BACKUP_COUNT,
    DEFAULT_LOG_TIMED_INTERVAL,
    DEFAULT_LOG_TIMED_WHEN,
    AcceptedHandlerType,
    LoggingConfig,
)

LOGGER = logging.getLogger("keevee.server")


def create_handler(config: dict[str, Any]) -> logging.Handler:
    handler_type: AcceptedHandlerType = config["type"]

    if handler_type == "stream":
        stream = (
            sys.stdout
            if config.get("stream", DEFAULT_LOG_STREAM_TARGET) == "stdout"
            else sys.stderr
        )
        return logging.StreamHandler(stream)

    if handler_type == "file":
        return logging.FileHandler(
            config["path"],
            mode=config.get("mode", DEFAULT_LOG_FILE_MODE),
            encoding=config.get("encoding", DEFAULT_LOG_FILE_MODE),
        )

    if handler_type == "rotating":
        return logging.handlers.RotatingFileHandler(
            config["path"],
            maxBytes=config.get("max_bytes", DEFAULT_LOG_ROTATING_MAX_BYTES),
            backupCount=config.get("backup_count", DEFAULT_LOG_ROTATING_BACKUP_COUNT),
            encoding=config.get("encoding", DEFAULT_LOG_FILE_MODE),
        )

    if handler_type == "timed_rotating":
        return logging.handlers.TimedRotatingFileHandler(
            config["path"],
            when=config.get("when", DEFAULT_LOG_TIMED_WHEN),
            interval=config.get("interval", DEFAULT_LOG_TIMED_INTERVAL),
            backupCount=config.get("backup_count", DEFAULT_LOG_TIMED_BACKUP_COUNT),
            encoding=config.get("encoding", DEFAULT_LOG_FILE_ENCODING),
        )

    raise ValueError(f"Unknown logging handler: {handler_type}")


def configure_logging(config: LoggingConfig):
    logger = LOGGER

    logger.setLevel(config.level)
    logger.handlers.clear()

    for handler_config in config.handlers:
        handler = create_handler(handler_config)

        handler.setLevel(handler_config.get("level", config.level))

        handler.setFormatter(
            logging.Formatter(
                handler_config.get("format", config.format),
                handler_config.get("dateformat", config.dateformat),
            )
        )

        logger.addHandler(handler)
