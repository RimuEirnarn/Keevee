from typing import Any

from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, to_status
from keevee.utils import is_error, is_ok


@register("lpush")
def lpush(key: str, *values: Any):
    return to_status(operations.lpush(key, *values))


@register("rpush")
def rpush(key: str, *values: Any):
    return to_status(operations.rpush(key, *values))


@register("lpop")
def lpop(key: str):
    res = operations.lpop(key)
    if is_error(res):
        return to_status(res)
    return unwrap_entry(res)


@register("rpop")
def rpop(key: str):
    res = operations.rpop(key)
    if is_error(res):
        return to_status(res)
    return unwrap_entry(res)


@register("lgetall")
def lgetall(key: str):
    res = operations.lgetall(key)
    if is_error(res):
        return to_status(res)
    return res.unwrap()
