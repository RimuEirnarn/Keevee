from re import compile as re_compile
from dataclasses import dataclass
from typing import Any, Literal

INTEGER = re_compile(r"^[\-]?\d+$")
FLOAT = re_compile(r"^[\-]?\d+([\.]\d+)")

@dataclass
class Entry:
    kind: Literal['string', 'blob', 'integer', 'float', "none"]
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

