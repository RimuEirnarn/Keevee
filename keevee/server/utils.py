from typing import Any, Literal
from dataclasses import dataclass

from keevee.engine.store import Entry
from keevee.utils import Result

@dataclass(frozen=True, slots=True)
class Status:
    kind: Literal['error', 'ok']
    message: str

def unwrap(res: Result[Any, Any]):
    if res.is_ok():
        return Status('ok', str(res.unwrap()))
    return Status("error", str(res.unwrap_error()))


type Response = Status | int | float | str | list[str] | list[bytes] | tuple[str, ...] | tuple[bytes, ...] | Entry | list[Entry] | list[Entry | object] | None