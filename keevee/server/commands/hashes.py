from typing import Any

from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, to_status
from keevee.utils import is_error


@register("hset")
def hset(key: str, field: str, value: str):
    return to_status(operations.hset(key, field, value))


@register("hget")
def hget(key: str, field: str):
    xdata = operations.hget(key, field)
    if is_error(xdata):
        return Status("error", str(xdata.unwrap_error()))
    print(xdata)
    return unwrap_entry(xdata.unwrap())


@register("hmget")
def hmget(key: str, *fields: str):
    xdata = operations.hmget(key, *fields)
    if is_error(xdata):
        return Status("error", str(xdata.unwrap_error()))
    return xdata.unwrap()


@register("hgetall")
def hgetall(key: str):
    xdata = operations.hgetall(key)
    if is_error(xdata):
        return Status("error", str(xdata.unwrap_error()))
    return xdata.unwrap()


@register("hdel")
def hdel(key: str, field: str):
    return to_status(operations.hdel(key, field))


@register("hexists")
def hexists(key: str, field: str):
    return to_status(operations.hexists(key, field))


@register("hkeys")
def hkeys(key: str):
    data = operations.hkeys(key)
    if is_error(data):
        return Status("error", str(data.unwrap_error()))
    return Frame(data.unwrap()).set_type("string")


@register("hvals")
def hvals(key: str):
    data = operations.hvals(key)
    if is_error(data):
        return Status("error", str(data.unwrap_error()))
    return data.unwrap()


@register("hlen")
def hlen(key: str):
    data = operations.hlen(key)
    if is_error(data):
        return Status("error", str(data.unwrap_error()))
    return data.unwrap()


@register("hincrby")
def hincrby(key: str, field: str, value: str):
    try:
        return to_status(operations.hincrby(key, field, int(value)))
    except (TypeError, ValueError) as e:
        return Status("error", str(e))
