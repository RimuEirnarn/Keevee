from typing import TYPE_CHECKING, Any

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, cast, to_status
from keevee.utils import Error, is_error, is_ok

if TYPE_CHECKING:
    from keevee.engine.kind import DefaultKind


@register("set")
def make_set(name: str, value: Any):
    operations.setval(name, value)
    return Status("ok", "ok")


@register("get")
def make_get(name: str):
    data = operations.get(name)
    if is_error(data):
        return Status("error", str(data.unwrap_error()))
    return unwrap_entry(data)


@register("settyped")
def make_settyped(name: str, typeof: DefaultKind, value: Any):
    res = operations.settyped(name, typeof, value)
    return to_status(res)


@register("mset")
def make_mset(*pairs: str):
    res = operations.mset(*pairs)
    return to_status(res)


@register("mget")
def make_mget(*keys: str):
    res = operations.mget(*keys).unwrap()
    return res


@register("mgettype")
def make_mgettype(*keys: str):
    res = operations.mgettype(*keys).unwrap()
    return res


@register("setnx")
def make_setnx(key: str, value: str):
    res = operations.setnx(key, value)
    return to_status(res)


@register("getset")
@register("setex")
def make_getset(key: str, value: str):
    res = operations.getset(key, value).unwrap()
    return None if not res else unwrap_entry(res)


@register("append")
def make_append(key: str, value: str):
    res = operations.append(key, value)
    return to_status(res)


@register("incr")
def make_incr(key: str):
    return to_status(operations.incr(key))


@register("decr")
def make_decr(key: str):
    return to_status(operations.decr(key))


@register("incrby")
def make_incrby(key: str, value: str):
    rnum = cast(int, value)
    if is_error(rnum):
        return to_status(rnum)
    return to_status(operations.incrby(key, rnum.unwrap()))


@register("decrby")
def make_decrby(key: str, value: str):
    try:
        return to_status(operations.decrby(key, value))
    except (ValueError, TypeError) as e:
        return to_status(Error(e))


@register("strlen")
def make_strlen(key: str):
    ret = operations.strlen(key)
    if is_error(ret):
        return to_status(ret)
    return ret.unwrap()
