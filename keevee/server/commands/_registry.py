import logging
from typing import Any, Callable

from keevee.server.utils import Response

LOGGER = logging.getLogger("keevee.engine.parser")
REGISTRY: dict[str, Callable[..., Response]] = {}


def register(name: str):
    def reg(fn: Callable[..., Response]):
        REGISTRY[name.upper()] = fn
        LOGGER.debug("command_signature name=%s", name)
        return fn

    return reg
