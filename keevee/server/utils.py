import logging
from dataclasses import dataclass, field
from time import time
from typing import TYPE_CHECKING, Any, Callable, Literal, Sequence, TypeVar

from keevee.engine.basic import TypedValue
from keevee.utils import Error, Ok, Result, is_ok

if TYPE_CHECKING:
    from keevee.server.handler import KeeveeHandler
    from keevee.server.server import KeeveeServer

_server: KeeveeServer | None = None
LOGGER = logging.getLogger("keevee.server")


def set_server(server: KeeveeServer | None):
    global _server
    _server = server


def get_server() -> KeeveeServer:
    if not _server:
        raise RuntimeError("Server was not started")
    return _server


def serverlock():
    return get_server().lock


def get_clients():
    return get_server().clients


@dataclass(frozen=True, slots=True)
class Status:
    kind: Literal["error", "ok"]
    message: str


@dataclass(slots=True)
class ServerStats:
    started_at: float = field(default_factory=time)
    total_connections_received: int = 0
    total_commands_processed: int = 0


@dataclass(slots=True)
class ClientRegistry:
    clients: dict[int, "KeeveeHandler"] = field(default_factory=dict)


def to_status(res: Result[Any, Any]):
    if is_ok(res):
        return Status("ok", str(res.unwrap()))
    return Status("error", str(res.unwrap_error()))


def cast[T](type_: Callable[[Any], T], value: Any) -> Result[T, ValueError | TypeError]:
    try:
        return Ok(type_(value))
    except (ValueError, TypeError) as e:
        return Error(e)


def mcast[T](
    type_: Callable[[Any], T], values: Sequence[Any]
) -> Result[tuple[T, ...], ValueError | TypeError]:
    x = []
    for val in values:
        res = cast(type_, val)
        if is_ok(res):
            x.append(res.unwrap())
            continue
        return res
    return Ok(tuple(x))


type Map = dict[str, TypedValue]
TypedV = TypeVar("TypedV", bound=TypedValue)
type Response[TypedV] = Status | int | float | str | list[str] | list[bytes] | tuple[
    str, ...
] | tuple[bytes, ...] | TypedV | Sequence[TypedV] | list[TypedV | object] | Map | None
