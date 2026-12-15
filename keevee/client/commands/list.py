from typing import Any

from keevee.client.commands.common import mcast
from keevee.client.types import CommandMixin
from keevee.ext.extmypy import trait


@trait
class ListMixin(CommandMixin):
    def lpush(self, key: str, *values: Any) -> bool:
        """Push item(s) at the beginning"""
        return self.execute("LPUSH", key, *mcast(values)) == "set"

    def rpush(self, key: str, *values: Any) -> bool:
        """Push item(s) at the end"""
        return self.execute("RPUSH", key, *mcast(values)) == "set"

    def lpop(self, key: str):
        """Pop the first element"""
        return self.execute("LPOP", key)

    def rpop(self, key: str):
        """Pop the last element"""
        return self.execute("RPOP", key)

    def lgetall(self, key: str) -> tuple[Any, ...]:
        """Return all the elements of key"""
        return tuple(self.execute("LGETALL", key))

    def lrange(self, key: str, start: int, stop: int) -> tuple[Any, ...]:
        """Return elements from start to end"""
        return tuple(self.execute("LRANGE", key, start, stop))

    def llen(self, key: str):
        """Return the length of the list"""
        return self.execute("LLEN", key)

    def lindex(self, key: str, index: int):
        """Return a value based on the index"""
        return self.execute("LINDEX", key, index)

    def lset(self, key: str, index: int, value: Any):
        """Sets a value by an index to key"""
        return self.execute("LSET", key, index, value)

    def lrem(self, key: str, count: int, value: Any):
        """Removes n-th occurrences of value, for n = count"""
        return self.execute("LREM", key, count, value)

    def ltrim(self, key: str, start: int, stop: int):
        """Keep only the slice parts with start to the end"""
        return self.execute("LTRIM", key, start, stop)
