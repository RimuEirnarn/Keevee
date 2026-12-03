from typing import Any, Literal
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Status:
    kind: Literal['error', 'ok']
    message: str

type Response = Status | int | float | str | list[str] | list[bytes] | tuple[str, ...] | tuple[bytes, ...]