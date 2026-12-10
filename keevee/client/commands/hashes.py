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
        """Get a value of a field of a key"""
        return self.execute("HGET", key, field)