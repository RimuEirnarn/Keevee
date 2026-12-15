from dataclasses import dataclass
from re import compile as re_compile
from typing import Any, Protocol, runtime_checkable

from keevee.engine.kind import *

INTEGER_PATTERN = re_compile(r"^[\-]?\d+$")
FLOAT_PATTERN = re_compile(r"^[\-]?\d+([\.]\d+)")


# @runtime_checkable
class TypedValue(Protocol):
    @property
    def kind(self) -> AllKind: ...

    @property
    def value(self) -> Any: ...


@dataclass(slots=True)
class Entry:
    kind: AllKind
    value: Any
    expires_at: float | None = None


@dataclass(frozen=True, slots=True)
class HashableEntry:
    kind: HashableKind
    value: str | int | float


def kind_casting(value: Any):
    if isinstance(value, bytes):
        return BLOB, value
    if INTEGER_PATTERN.match(value):
        return INTEGER, int(value)
    if FLOAT_PATTERN.match(value):
        return FLOAT, float(value)
    return STRING, str(value)
