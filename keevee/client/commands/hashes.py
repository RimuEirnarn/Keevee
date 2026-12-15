from typing import Any

from keevee.client.commands.common import cast
from keevee.client.types import CommandMixin
from keevee.ext.extmypy import trait


@trait
class HashesMixin(CommandMixin):
    def hset(self, key: str, *kv_pairs: Any):
        """Set a field to a hash"""
        if len(kv_pairs) % 2 != 0:
            x = ValueError("Expected input arguments to be even-sized")
            x.add_note(f"Expected: <key>, <value>, ...")
            raise x
        xpairs: list[Any] = []
        for index in range(0, len(kv_pairs), 2):
            field, value = kv_pairs[index : index + 2]
            xpairs.extend((field, cast(value)))
        self.execute("HSET", key, *xpairs)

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
