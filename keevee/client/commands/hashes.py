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
        self.execute("HSET", key, field, cast(value))
