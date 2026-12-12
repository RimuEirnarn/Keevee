from typing import Any

from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, cast, mcast, to_status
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


@register("lrange")
def lrange(key: str, start: str, stop: str):
    res = mcast(int, (start, stop))
    if is_error(res):
        return to_status(res)
    x, y = res.unwrap()
    res = operations.lrange(key, x, y)
    if is_error(res):
        return to_status(res)
    return res.unwrap()


@register("llen")
def llen(key: str):
    res = operations.llen(key)
    if is_error(res):
        return to_status(res)
    return res.unwrap()


@register("lindex")
def lindex(key: str, index: str):
    res = cast(int, index)
    if is_error(res):
        return to_status(res)
    ret = operations.lindex(key, res.unwrap())
    if is_error(ret):
        return to_status(ret)
    return unwrap_entry(ret)


@register("lset")
def lset(key: str, index: str, value: Any):
    res = cast(int, index)
    if is_error(res):
        return to_status(res)
    ret = operations.lset(key, res.unwrap(), value)
    return to_status(ret)


@register("lrem")
def lrem(key: str, count: str, value: Any):
    res = cast(int, count)
    if is_error(res):
        return to_status(res)
    ret = operations.lrem(key, res.unwrap(), value)
    return to_status(ret)


@register("ltrim")
def ltrim(key: str, start: str, stop: str):
    res = mcast(int, (start, stop))
    if is_error(res):
        return to_status(res)
    x, y = res.unwrap()
    res = operations.ltrim(key, x, y)
    return to_status(res)
