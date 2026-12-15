from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Iterable, Self

if TYPE_CHECKING:
    from keevee.engine.kind import DefaultKind


@dataclass(frozen=True)
class BlobLength:
    length: int


@dataclass(frozen=True)
class Blob:
    data: bytes


class Frame:
    __slots__ = ("_data", "typeof")

    def __init__(self, iterable: Iterable) -> None:
        self._data = list(iterable)
        self.typeof: DefaultKind = "none"

    def set_type(self, typeof: DefaultKind) -> Self:
        self.typeof = typeof
        return self

    def __iter__(self) -> Iterator:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __getitem__(self, index):
        return self._data[index]


TYPES = ("integer", "string", "blob", "float", "none")
CASTER: dict[str, Callable[[Any], Any]] = {
    "integer": int,
    "string": lambda s: str(s) if not isinstance(s, bytes) else s.decode(),
    "blob": bytes,
    "float": float,
    "none": lambda x: x,
}
NotFound = object()


def type_casting(value: bytes, typeof: str) -> Any:
    """Type casting from typeof"""
    if typeof in TYPES and typeof != "none":
        return CASTER[typeof](value)
    return value
