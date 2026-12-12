from typing import Any, Sequence

from keevee.protocol.types import Blob


def cast(val: Any):
    if isinstance(val, bytes):
        return Blob(val)
    return val


def mcast(vals: Sequence[Any]):
    return tuple(cast(val) for val in vals)
