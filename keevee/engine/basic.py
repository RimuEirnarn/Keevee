from dataclasses import dataclass
from re import compile as re_compile
from typing import Any, Literal, Protocol, runtime_checkable

INTEGER = re_compile(r"^[\-]?\d+$")
FLOAT = re_compile(r"^[\-]?\d+([\.]\d+)")
type DefaultKind = Literal["string", "blob", "integer", "float", "none"]
type AllKind = Literal[
    "string", "blob", "integer", "float", "none", "hash", "list", "set", "sortedset"
]
type HashableKind = Literal["string", "integer", "float"]
type AdvKidn = Literal["hash", "list", "set", "sortedset"]

ALL_KIND = (
    "string",
    "blob",
    "integer",
    "float",
    "none",
    "hash",
    "list",
    "set",
    "sortedset",
)
DEFAULT_KIND = ALL_KIND[:5]
HASHABLE_KIND = ("string", "integer", "float")
ADV_KIND = ALL_KIND[5:]


@runtime_checkable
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
        return "blob", value
    if INTEGER.match(value):
        return "integer", int(value)
    if FLOAT.match(value):
        return "float", float(value)
    return "string", str(value)
