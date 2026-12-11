from typing import Any

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, unwrap
from keevee.protocol.types import Frame

@register("hset")
def hset(key: str, field: str, value: Any):
    return unwrap(operations.hset(key, field, value))

@register("hget")
def hget(key: str, field: str):
    xdata = operations.hget(key, field)
    if xdata.is_error():
        return Status("error", str(xdata.unwrap_error()))
    return unwrap_entry(xdata.unwrap())

@register("hmget")
def hmget(key: str, *fields: str):
    xdata = operations.hmget(key, *fields)
    if xdata.is_error():
        return Status("error", str(xdata.unwrap_error()))
    return xdata.unwrap()

@register("hgetall")
def hgetall(key: str):
    xdata = operations.hgetall(key)
    if xdata.is_error():
        return Status('error', str(xdata.unwrap_error()))
    return xdata.unwrap()

@register('hdel')
def hdel(key: str, field: str):
    return unwrap(operations.hdel(key, field))

@register('hexists')
def hexists(key: str, field: str):
    return unwrap(operations.hexists(key, field))

@register('hkeys')
def hkeys(key: str):
    data = operations.hkeys(key)
    if data.is_error():
        return Status("error", str(data.unwrap_error()))
    return Frame(data.unwrap())

@register('hvals')
def hvals(key: str):
    data = operations.hvals(key)
    if data.is_error():
        return Status("error", str(data.unwrap_error()))
    return data.unwrap()

