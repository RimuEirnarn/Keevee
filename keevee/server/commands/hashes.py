from typing import Any

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, unwrap

@register("hset")
def hset(key: str, field: str, value: Any):
    return unwrap(operations.hset(key, field, value))

@register("hget")
def hget(key: str, field: str):
    xdata = operations.hget(key, field)
    if xdata.is_error():
        return Status("error", str(xdata.unwrap_error()))
    return unwrap_entry(xdata.unwrap())
