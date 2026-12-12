from typing import Any, Sequence

from keevee.client.types import CommandMixin
from keevee.error import KeeveeError
from keevee.protocol.types import Blob

def cast(val: Any):
    if isinstance(val, bytes):
        return Blob(val)
    return val

class HashesMixin(CommandMixin):
    def hset(self, key: str, field: str, value: Any):
        """Set a field to a hash"""
        self.execute("HSET", key, field, cast(value))

    def hget(self, key: str, field: str):
        """Get a value of a field of a hash key"""
        return self.execute("HGET", key, field)
    
    def hmget(self, key: str, *fields: str) -> list[Any]:
        """Get values of fields of a hash key"""
        a = self.execute("HMGET", key, *fields)
        if not isinstance(a, list):
            return [a]
        return a
    
    def hgetall(self, key: str) -> dict[str, Any]:
        """Return all values of a hash key"""
        return self.execute("HGETALL", key)

    def hdel(self, key: str, field: str) -> bool:
        """Remove a field from a hash key"""
        return self.execute("HDEL", key, field) == "ok"
    
    def hexists(self, key: str, field: str) -> bool:
        """Check whether a field from a hash key exists"""
        return self.execute("HEXISTS", key, field) == "exists"
    
    def hkeys(self, key: str):
        """Return keys of a hash"""
        return tuple(a.decode() for a in self.execute("HKEYS", key))

    def hvals(self, key: str) -> list[Any]:
        """Return values of a hash"""
        return self.execute("HVALS", key)

    def hlen(self, key: str) -> int:
        """Return the length of a hash"""
        return self.execute("HLEN", key)

    def hincrby(self, key: str, field: str, value: int):
        """Increment a field of a hash by a value"""
        return self.execute("HINCRBY", key, field, value)