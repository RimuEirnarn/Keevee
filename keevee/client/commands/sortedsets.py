from typing import Any, Sequence, Type

from keevee.client.commands.common import cast
from keevee.client.types import CommandMixin
from keevee.error import KeeveeError
from keevee.ext.extmypy import trait
from keevee.protocol.types import Blob

type HashableType = str | int | float


@trait
class SortedSetMixin(CommandMixin):
    def zadd(self, key: str, *kv_pairs: Any):
        """Add a member with a score"""
        if len(kv_pairs) % 2 != 0:
            x = ValueError("Expected input arguments to be even-sized")
            x.add_note(f"Expected: <score>, <member>, ...")
            raise x
        xpairs: list[Any] = []
        for index in range(0, len(kv_pairs), 2):
            score, member = kv_pairs[index : index + 2]
            xpairs.extend((score, cast(member)))
        self.execute("ZADD", key, *xpairs)

    def zrem(self, key: str, member: HashableType):
        """Remove a member from sorted set"""
        self.execute("ZREM", key, member)

    def zscore(self, key: str, member: HashableType) -> float:
        """Retrieve a score of a member"""
        return self.execute("ZSCORE", key, member)

    def zrank(self, key: str) -> tuple[Any, ...]:
        """Return all items in ascending rank"""
        data = self.execute("ZRANK", key)
        if not isinstance(data, list):
            return (data,)
        return tuple(data)

    def zrevrank(self, key: str) -> tuple[Any, ...]:
        """Return all items in descending rank"""
        data = self.execute("ZREVRANK", key)
        if not isinstance(data, list):
            return (data,)
        return tuple(data)

    def zrange(self, key: str, start: int, stop: int) -> tuple[Any, ...]:
        """Return selection of items in ascending rank"""
        data = self.execute("ZRANGE", key, start, stop)
        if not isinstance(data, list):
            return (data,)
        return tuple(data)

    def zrevrange(self, key: str, start: int, stop: int) -> tuple[Any, ...]:
        """Return selection of items in descending rank"""
        data = self.execute("ZREVRANGE", key, start, stop)
        if not isinstance(data, list):
            return (data,)
        return tuple(data)

    def zlen(self, key: str) -> int:
        """Return length of the sorted set"""
        return self.execute("ZLEN", key)

    def zcount(self, key: str, min: float, max: float) -> int:
        """Return total number selection of items in, based on its min and max range"""
        return self.execute("ZCOUNT", key, min, max)

    def zrangebyscore(self, key: str, min: float, max: float) -> tuple[Any, ...]:
        """Return selection of items in descending rank, based on min and max range."""
        data = self.execute("ZRANGEBYSCORE", key, min, max)
        if not isinstance(data, list):
            return (data,)
        return tuple(data)

    def zincrby(self, key: str, amount: float, member: HashableType):
        """Increment a member's score by an amount"""
        self.execute("ZINCRBY", key, amount, member)

    def zremrangebyrank(self, key: str, start: int, stop: int):
        """Remove selections based on start to stop"""
        self.execute("ZREMRANGEBYRANK", key, start, stop)
