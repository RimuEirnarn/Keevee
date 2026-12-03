
import logging
from typing import Callable

LOGGER = logging.getLogger("keevee.engine.parser")
REGISTRY: dict[str, Callable[..., bytes]] = {}

def register(name: str):
    def reg(fn: Callable[..., bytes]):
        REGISTRY[name.upper()] = fn
        LOGGER.debug("command_signature name=%s", name)
        return fn
    return reg