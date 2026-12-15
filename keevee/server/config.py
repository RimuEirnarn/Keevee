import tomllib
from dataclasses import dataclass, field
from typing import Any, Literal

from keevee.server.types import FileMode, LogLevel

type AcceptedHandlerType = Literal["file", "stream", "rotating"]

DEFAULT_HOST: str = "127.0.0.1"
DEFAULT_PORT: int = 6371
DEFAULT_LOG_LEVEL: LogLevel = "INFO"
DEFAULT_LOG_FORMAT: str = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
DEFAULT_LOG_DATEFORMAT: str = "%Y-%m-%d %H:%M:%S"
DEFAULT_LOG_STREAM_TARGET: str = "stderr"
DEFAULT_LOG_FILE_MODE: FileMode = "a"
DEFAULT_LOG_FILE_ENCODING = "utf-8"
DEFAULT_LOG_ROTATING_MAX_BYTES = 10_485_760
DEFAULT_LOG_ROTATING_BACKUP_COUNT = 5
DEFAULT_LOG_TIMED_WHEN = "midnight"
DEFAULT_LOG_TIMED_INTERVAL = 1
DEFAULT_LOG_TIMED_BACKUP_COUNT = 7


@dataclass(slots=True)
class LoggingConfig:
    level: LogLevel = DEFAULT_LOG_LEVEL
    format: str = DEFAULT_LOG_FORMAT
    dateformat: str = DEFAULT_LOG_DATEFORMAT
    handlers: list[dict[str, Any]] = field(default_factory=list)


@dataclass(slots=True)
class ServerConfig:
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    logging: LoggingConfig = field(default_factory=LoggingConfig)


DEFAULT_LOGGING_CONFIG = {
    "level": DEFAULT_LOG_LEVEL,
    "format": DEFAULT_LOG_FORMAT,
    "dateformat": DEFAULT_LOG_DATEFORMAT,
    "handlers": [{"type": "stream", "stream": "stderr"}],
}

DEFAULT_SERVER_CONFIG = ServerConfig(
    logging=LoggingConfig(
        level=DEFAULT_LOG_LEVEL,
        format=DEFAULT_LOG_FORMAT,
        dateformat=DEFAULT_LOG_DATEFORMAT,
        handlers=[{"type": "stream", "stream": "stderr"}],
    )
)


def load_config(path: str) -> ServerConfig:
    if path == "":
        return DEFAULT_SERVER_CONFIG
    with open(path, "rb") as f:
        data = tomllib.load(f)

    config: ServerConfig = ServerConfig(
        host=data.get("host", DEFAULT_HOST),
        port=data.get("port", DEFAULT_PORT),
        logging=LoggingConfig(**data.get("logging", DEFAULT_LOGGING_CONFIG)),
    )
    return config
