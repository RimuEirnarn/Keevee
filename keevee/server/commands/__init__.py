from os import getpid
from typing import Any
from time import perf_counter

from keevee.engine.store import store
from keevee.server.commands._registry import register
from keevee.server.utils import Status
import keevee.server

@register("set")
def make_set(name: str, value: Any):
    store.set(name, value)
    return Status('ok', 'ok')

@register("get")
def make_get(name: str):
    data = store.get(name)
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

@register("exists")
def make_exists(name: str):
    data = store.exists(name).unwrap()
    return Status('ok', "EXISTS" if data else 'NOTFOUND')

@register("clear")
def make_clear():
    store.clear()
    return Status('ok', "CLEAR")

@register('dbsize')
def make_size():
    data = store.size().unwrap()
    return data

@register('keys')
def make_keys():
    data = store.keys().unwrap()
    return data

@register('typeof')
def make_typeof(name: str):
    data = store.typeof(name)
    if data.is_error():
        return Status('error', "not found")
    return (data.unwrap(),)

@register('delete')
def make_delete(name: str):
    data = store.delete(name).unwrap()
    return Status('ok', "DELETED" if data else 'NOTFOUND')

@register("settyped")
def make_settyped(name: str, typeof: str, value: Any):
    res = store.settyped(name, typeof, value)
    if res.is_ok():
        return Status('ok', "Set")
    return Status('error', str(res.unwrap_error()))

@register("mget")
def make_mget(*keys):
    res = store.mget(*keys).unwrap()
    return res

@register("mgettype")
def make_mgettype(*keys):
    res = store.mgettype(*keys).unwrap()
    return res

@register("serverinfo")
def server_info():
    server = keevee.server.get_server()
    response = f"PID {getpid()} | server {server.server_address[0]}:{server.server_address[1]}"
    return Status("ok", response)

@register("ping")
def server_ping():
    server_time = perf_counter()
    response = f'PONG!{server_time}'
    return Status("ok", response)