"""Direct parser

This module can be used directly. If you rather want to use client-server, see client.connection"""

from collections.abc import Callable
from math import inf
from shlex import split
from inspect import getfullargspec, ismethod
import logging

from keevee.error import NoSuchCommandError
from keevee.engine.store import store
from keevee.utils import Result

LOGGER = logging.getLogger("keevee.engine.parser")

CommandHandler = Callable[..., Result]

_COMMANDS: dict[str, tuple[CommandHandler, int | float]] = {}


def register_command(name: str, handler: CommandHandler, arity: int | float = -1) -> None:
    """Register a command and the exact number of arguments it accepts."""
    # if arity < 0:
    #     raise ValueError("Command arity cannot be negative")
    
    if arity < 0:
        sig = getfullargspec(handler)
        if not sig.varargs:
            extra = 1 if ismethod(handler) else 0
            arity = (len(sig.args)-extra) - len(sig.defaults or ())
            LOGGER.debug("command_signature name=%s signature=%s arity=%d", name, sig, arity)
        else:
            arity = inf

    _COMMANDS[name.upper()] = (handler, arity)


register_command("SET", store.set)
register_command("GET", store.get)
register_command("EXISTS", store.exists)
register_command("DELETE", store.delete)
register_command("CLEAR", store.clear)
register_command("DBSIZE", store.size)
register_command("KEYS", store.keys)
register_command("TYPEOF", store.typeof)

COMMANDS = tuple(_COMMANDS)

def execute(data: str):
    xdata = split(data)
    if not xdata:
        raise ValueError("No command supplied")

    name = xdata[0].upper()
    if name not in _COMMANDS:
        raise NoSuchCommandError(f"Command {name} was not found.")

    handler, arity = _COMMANDS[name]
    args = xdata[1:]
    if len(args) != arity and arity != inf:
        raise ValueError(
            f"Command {name} expects {arity} argument(s), received {len(args)}"
        )

    return handler(*args)