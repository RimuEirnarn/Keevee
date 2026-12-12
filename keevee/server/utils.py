from time import time
from typing import Any, Literal, TYPE_CHECKING, Sequence
from dataclasses import dataclass, field

from keevee.engine.store import Entry
from keevee.utils import Result, is_ok

if TYPE_CHECKING:
    from keevee.server import KeeveeHandler
@dataclass(frozen=True, slots=True)
class Status:
    kind: Literal['error', 'ok']
    message: str

@dataclass(slots=True)
class ServerStats:
    started_at: float = field(default_factory=time)
    total_connections_received: int = 0
    total_commands_processed: int = 0

@dataclass(slots=True)
class ClientRegistry:
    clients: dict[int, "KeeveeHandler"] = field(default_factory=dict)

def unwrap(res: Result[Any, Any]):
    if is_ok(res):
        return Status('ok', str(res.unwrap()))
    return Status("error", str(res.unwrap_error()))

type Map = dict[str, Entry]
type Response = Status | int | float | str | list[str] | list[bytes] | tuple[str, ...] | tuple[bytes, ...] | Entry | Sequence[Entry] | list[Entry | object] | Map | None