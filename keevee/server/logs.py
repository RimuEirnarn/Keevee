import logging.handlers
import sys
from typing import Any

from keevee.server.config import AcceptedHandlerType, LoggingConfig, ServerConfig

LOGGER = logging.getLogger("keevee.server")


def create_handler(config: dict[str, Any]) -> logging.Handler:
    handler_type: AcceptedHandlerType = config["type"]

    if handler_type == "stream":
        stream = (
            sys.stdout if config.get("stream", "stderr") == "stdout" else sys.stderr
        )
        return logging.StreamHandler(stream)

    if handler_type == "file":
        return logging.FileHandler(
            config["path"],
            mode=config.get("mode", "a"),
            encoding=config.get("encoding", "utf-8"),
        )

    if handler_type == "rotating":
        return logging.handlers.RotatingFileHandler(
            config["path"],
            maxBytes=config.get("max_bytes", 10_485_760),
            backupCount=config.get("backup_count", 5),
            encoding=config.get("encoding", "utf-8"),
        )

    if handler_type == "timed_rotating":
        return logging.handlers.TimedRotatingFileHandler(
            config["path"],
            when=config.get("when", "midnight"),
            interval=config.get("interval", 1),
            backupCount=config.get("backup_count", 7),
            encoding=config.get("encoding", "utf-8"),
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
