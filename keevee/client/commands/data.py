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
        """Set the value associated with the specified key. Replace the existing value when the key is already present."""
        self.execute("SET", name, cast(value))

    def settyped(self, name: str, typeof: str, data: Any):
        """Set the value associated with the specified key using the specified data type. Replace the existing value and data type when the key is already present."""
        if isinstance(data, bytes) and typeof == "blob":
            data = Blob(data)
        self.execute("SETTYPED", name, typeof, data)

    def get(self, name: str) -> Any:
        """Return the value associated with the specified key. Return the server response when the key does not exist."""
        data = self.execute("GET", name)
        if isinstance(data, list) and len(data) == 1:
            return data[0]
        return data

    def mget(self, *names: str) -> list[Any]:
        """Return the values associated with the specified keys in request order. Preserve the server response for keys that do not exist."""
        x = self.execute("MGET", *names)
        return x  # type: ignore
    
    def mgettype(self, *names) -> list[str]:
        """Return the data types associated with the specified keys in request order. Preserve the server response for keys that do not exist."""
        x = self.execute("MGETTYPE", *names)
        return x

    def mset(self, *pairs: tuple[str, Any]):
        """Set multiple key-value pairs in one request. Replace the existing values associated with the specified keys."""
        bare = []
        for pair in pairs:
            bare.extend(pair)
        self.execute("MSET", *bare)

    def setnx(self, name: str, value: Any) -> bool:
        """Set the value associated with the specified key only when the key does not exist. Return True when the assignment succeeds and False when the server reports a KeeveeError."""
        try:
            return self.execute("SETNX", name, value) == "set"
        except KeeveeError:
            return False

    def getset(self, name: str, value: Any) -> Any:
        """Set a new value for the specified key and return the server response containing its previous value."""
        return self.execute("GETSET", name, value)

    def append(self, key: str, value: str | bytes):
        """Append the specified value to the value stored at the specified key."""
        self.execute("APPEND", key, value)

    def incr(self, key: str):
        """Increment the integer value stored at the specified key by one."""
        self.execute("INCR", key)
    
    def decr(self, key: str):
        """Decrement the integer value stored at the specified key by one."""
        self.execute("DECR", key)

    def incrby(self, key: str, value: int):
        """Increment the integer value stored at the specified key by the specified integer amount."""
        self.execute("INCRBY", key, value)

    def decrby(self, key: str, value: int):
        """Decrement the integer value stored at the specified key by the specified integer amount."""
        self.execute("DECRBY", key, value)

    def strlen(self, key: str) -> int:
        """Return the length of the value stored at the specified key."""
        return self.execute("STRLEN", key)