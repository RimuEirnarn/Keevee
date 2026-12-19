from typing import Any, Sequence, Type

from keevee.client.commands.common import cast
from keevee.client.types import CommandMixin
from keevee.error import KeeveeError
from keevee.ext.extmypy import trait
from keevee.protocol.types import Blob


@trait
class SetsMixin(CommandMixin):
    def sadd(self, key: str, *members: Any):
        """Add members to a set"""
        self.execute("SADD", key, *members)

    def srem(self, key: str, *members: Any):
        """Remove members from a set"""
        self.execute("SREM", key, *members)

    def smembers(self, key: str) -> tuple[Any, ...]:
        """Return members of a set"""
        return tuple(self.execute("SMEMBERS", key))

    def sismember(self, key: str, value: Any) -> bool:
        """Return true if value exists in a set"""
        return self.execute("SISMEMBER", key, value) == "exists"

    def slen(self, key: str) -> int:
        """Return length of a set"""
        return self.execute("SLEN", key)

    def spop(self, key: str) -> Any:
        """Remove and return a random member"""
        return self.execute("SPOP", key)

    def srandmem(self, key: str) -> Any:
        """Return a random member"""
        return self.execute("SRANDMEM", key)

    def sunion(self, *keys: str) -> Any:
        """Return the union of given sets"""
        return self.execute("SUNION", *keys)

    def sinter(self, *keys: str) -> Any:
        """Return the intersection of given sets"""
        return self.execute("SINTER", *keys)

    def sdiff(self, *keys: str) -> Any:
        """Return the difference of given sets"""
        return self.execute("SDIFF", *keys)
