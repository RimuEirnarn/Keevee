from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class BlobLength:
    length: int

@dataclass(frozen=True)
class Blob:
    data: bytes

class Frame(list):
    pass

TYPES = ("integer", "string", "blob", "float", "none")
CASTER = dict(zip(TYPES, (int, str, bytes, float, lambda x: x)))
NotFound = object()

def type_casting(value: bytes, typeof: str) -> Any:
    if typeof in TYPES and typeof != "none":
        if typeof == "string":
            return value.decode()
        return CASTER[typeof](value)
    return value