from typing import Any, Literal
from dataclasses import dataclass

from keevee.engine.store import Entry

@dataclass(frozen=True, slots=True)
class Status:
    kind: Literal['error', 'ok']
    message: str

type Response = Status | int | float | str | list[str] | list[bytes] | tuple[str, ...] | tuple[bytes, ...] | Entry | list[Entry] | list[Entry | object] | None