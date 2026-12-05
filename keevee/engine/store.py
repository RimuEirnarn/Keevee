from dataclasses import dataclass
from typing import Any
from re import compile as re_compile

from keevee.protocol.types import NotFound

from ..utils import Ok, Error, Result

INTEGER = re_compile(r"^[\-]?\d+$")
FLOAT = re_compile(r"^[\-]?\d+([\.]\d+)")

@dataclass
class Entry:
    kind: str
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


class KVStore:
    def __init__(self) -> None:
        self._data: dict[str, Entry] = {}

    def set(self, key: str, value: Any):
        self._data[key] = Entry(*kind_casting(value))
        return Ok(None)
    
    def settyped(self, key: str, typed: str, value: Any):
        typev, xval = kind_casting(value)
        if not typev == typed and not typev == "string":
            return Error(ValueError(f"Type for {key} is invalid, asked for {typed}, got {typev}"))
        self._data[key] = Entry(typev, xval)
        return Ok(None)
    
    def get(self, key: str) -> Result[Entry, ValueError]:
        data = self._data.get(key)
        if not data:
            return Error(ValueError("Not found"))
        return Ok(data)
    
    def mget(self, *keys: str):
        x = [self._data.get(key, NotFound) for key in keys]
        return Ok(x)
    
    def mgettype(self, *keys: str):
        x = [self._data.get(key, Entry("none", "")).kind for key in keys]
        return Ok(x)

    def delete(self, key: str) -> Ok[bool]:
        return Ok(self._data.pop(key, None) is not None)
    
    def exists(self, key: str) -> Ok[bool]:
        return Ok(key in self._data)

    def clear(self) -> Ok[None]:
        self._data.clear()
        return Ok(None)

    def size(self) -> Ok[int]:
        return Ok(len(self._data))

    def typeof(self, key: str) -> Result[str, ValueError]:
        if not self.exists(key).value:
            return Error(ValueError("Not found"))
        data = self._data[key]
        return Ok(data.kind)

    def keys(self) -> Ok[tuple[str, ...]]:
        return Ok(tuple(self._data.keys()))

store = KVStore()