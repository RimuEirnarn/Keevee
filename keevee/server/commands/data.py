from typing import Any

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.utils import Status
from keevee.utils import Result

def unwrap(res: Result[Any, Any]):
    if res.is_ok():
        return Status('ok', str(res.unwrap()))
    return Status("error", str(res.unwrap_error()))

@register("set")
def make_set(name: str, value: Any):
    operations.setval(name, value)
    return Status('ok', 'ok')

@register("get")
def make_get(name: str):
    data = operations.get(name)
    if data.is_error():
        return Status('error', str(data.unwrap_error()))
    xdata = data.unwrap()
    if xdata.kind == "integer":
        return xdata.value
    if xdata.kind == "float":
        return xdata.value
    if xdata.kind == 'blob':
        assert isinstance(xdata.value, bytes)
        return [xdata]
    return [xdata]

@register("settyped")
def make_settyped(name: str, typeof: str, value: Any):
    res = operations.settyped(name, typeof, value)
    return unwrap(res)

@register("mset")
def make_mset(*pairs: Any):
    res = operations.mset(*pairs)
    return unwrap(res)

@register("mget")
def make_mget(*keys):
    res = operations.mget(*keys).unwrap()
    return res

@register("mgettype")
def make_mgettype(*keys):
    res = operations.mgettype(*keys).unwrap()
    return res

@register("setnx")
def make_setnx(key: str, value: Any):
    res = operations.setnx(key, value)
    return unwrap(res)

@register("getset")
def make_getset(key: str, value: Any):
    res = operations.getset(key, value).unwrap()
    return None if not res else [res]

@register("append")
def make_append(key: str, value: str | bytes):
    res = operations.append(key, value)
    return unwrap(res)

@register('incr')
def make_incr(key: str):
    return unwrap(operations.incr(key))

@register('decr')
def make_decr(key: str):
    return unwrap(operations.decr(key))

@register('incrby')
def make_incrby(key: str, value: int):
    return unwrap(operations.incrby(key, value))

@register('decrby')
def make_decrby(key: str, value: int):
    return unwrap(operations.decrby(key, value))

@register('strlen')
def make_strlen(key: str):
    return unwrap(operations.strlen(key))