from typing import Any

from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, cast, mcast, to_status
from keevee.utils import is_error, is_ok


@register("sadd")
def setadd(key: str, *members: Any):
    return to_status(operations.setadd(key, *members))


@register("srem")
def setrem(key: str, *members: Any):
    return to_status(operations.setremove(key, *members))


@register("smembers")
def setmembers(key: str):
    data = operations.setmembers(key)
    if is_error(data):
        return to_status(data)
    return tuple(data.unwrap())


@register("sismember")
def setismember(key: str, value: Any):
    data = operations.setismember(key, value)
    return to_status(data)


@register("slen")
def setlength(key: str):
    data = operations.setlength(key)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("spop")
def setrandpop(key: str):
    data = operations.setrandpop(key)
    if is_error(data):
        return to_status(data)
    return unwrap_entry(data)


@register("srandmem")
def setrandom(key: str):
    data = operations.srandmem(key)
    if is_error(data):
        return to_status(data)
    return unwrap_entry(data)


@register("sunion")
def sunion(*keys: str):
    data = operations.sunion(*keys)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("sinter")
def sinter(*keys: str):
    data = operations.sinter(*keys)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("sdiff")
def sdiff(*keys: str):
    data = operations.sdiff(*keys)
    if is_error(data):
        return to_status(data)
    return data.unwrap()
