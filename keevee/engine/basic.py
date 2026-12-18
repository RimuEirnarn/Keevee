from dataclasses import dataclass
from re import compile as re_compile
from typing import Any, Protocol

from keevee.engine import kind
from keevee.engine.kind import AllKind, HashableKind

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
        return kind.BLOB, value
    if INTEGER_PATTERN.match(value):
        return kind.INTEGER, int(value)
    if FLOAT_PATTERN.match(value):
        return kind.FLOAT, float(value)
    return kind.STRING, str(value)


def hashable_kind_casting(value: Any) -> tuple[kind.HashableKind, str | int | float]:
    if isinstance(value, bytes):
        raise ValueError("Not hashable object")
    if INTEGER_PATTERN.match(value):
        return kind.INTEGER, int(value)
    if FLOAT_PATTERN.match(value):
        return kind.FLOAT, float(value)
    return kind.STRING, str(value)
