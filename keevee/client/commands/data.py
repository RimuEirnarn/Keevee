from typing import Any, Sequence

from keevee.client.types import CommandMixin
from keevee.error import KeeveeError
from keevee.protocol.types import Blob

def cast(val: Any):
    if isinstance(val, bytes):
        return Blob(val)
    return val

class DataMixin(CommandMixin):
    def set(self, name: str, value: str | int | float | Blob | bytes):
        self.execute("SET", name, cast(value))

    def settyped(self, name: str, typeof: str, data: Any):
        if isinstance(data, bytes) and typeof == "blob":
            data = Blob(data)
        self.execute("SETTYPED", name, typeof, data)

    def get(self, name: str) -> Any:
        data = self.execute("GET", name)
        if isinstance(data, list) and len(data) == 1:
            return data[0]
        return data

    def mget(self, *names: str) -> list[Any]:
        x = self.execute("MGET", *names)
        return x  # type: ignore
    
    def mgettype(self, *names) -> list[str]:
        x = self.execute("MGETTYPE", *names)
        return x

    def mset(self, *pairs: tuple[str, Any]):
        bare = []
        for pair in pairs:
            bare.extend(pair)
        self.execute("MSET", *bare)

    def setnx(self, name: str, value: Any) -> bool:
        try:
            return self.execute("SETNX", name, value) == "set"
        except KeeveeError:
            return False

    def getset(self, name: str, value: Any) -> Any:
        return self.execute("GETSET", name, value)

    def append(self, key: str, value: str | bytes):
        self.execute("APPEND", key, value)

    def incr(self, key: str):
        self.execute("INCR", key)
    
    def decr(self, key: str):
        self.execute("DECR", key)

    def incrby(self, key: str, value: int):
        self.execute("INCRBY", key, value)

    def decrby(self, key: str, value: int):
        self.execute("DECRBY", key, value)

    def strlen(self, key: str) -> int:
        return self.execute("STRLEN", key)