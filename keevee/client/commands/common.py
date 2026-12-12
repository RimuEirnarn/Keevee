from typing import Any

from keevee.protocol.types import Blob


def cast(val: Any):
    if isinstance(val, bytes):
        return Blob(val)
    return val
