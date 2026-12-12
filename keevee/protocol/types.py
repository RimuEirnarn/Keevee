from dataclasses import dataclass
from typing import Any, Iterable, Self

from keevee.engine.basic import DefaultKind


@dataclass(frozen=True)
class BlobLength:
    length: int


@dataclass(frozen=True)
class Blob:
    data: bytes


class Frame(list):
    def __init__(self, iterable: Iterable) -> None:
        super().__init__(iterable)
        self.typeof: DefaultKind = "none"

    def set_type(self, typeof: DefaultKind) -> Self:
        self.typeof = typeof
        return self


TYPES = ("integer", "string", "blob", "float", "none")
CASTER = dict(zip(TYPES, (int, str, bytes, float, lambda x: x)))
NotFound = object()


def type_casting(value: bytes, typeof: str) -> Any:
    """Type casting from typeof"""
    if typeof in TYPES and typeof != "none":
        if typeof == "string":
            return value.decode()
        return CASTER[typeof](value)
    return value
