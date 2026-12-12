from dataclasses import dataclass
from re import compile as re_compile
from typing import Any, Literal

INTEGER = re_compile(r"^[\-]?\d+$")
FLOAT = re_compile(r"^[\-]?\d+([\.]\d+)")
type DefaultKind = Literal["string", "blob", "integer", "float", "none"]
type AllKind = Literal[
    "string", "blob", "integer", "float", "none", "hash", "list", "set", "sortedset"
]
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
ADV_KIND = ALL_KIND[5:]


@dataclass
class Entry:
    kind: AllKind
    value: Any
    expires_at: float | None = None


def kind_casting(value: Any):
    if isinstance(value, bytes):
        return "blob", value
    if INTEGER.match(value):
        return "integer", int(value)
    if FLOAT.match(value):
        return "float", float(value)
    return "string", str(value)
