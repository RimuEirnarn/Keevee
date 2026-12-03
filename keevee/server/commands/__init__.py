from os import getpid
from typing import Any

from keevee.engine.store import store
from keevee.server.commands._registry import register
import keevee.server

@register("set")
def make_set(name: str, value: Any):
    store.set(name, value)
    return b"+OK\r\n"

@register("get")
def make_get(name: str):
    data = store.get(name)
    if data.is_error():
        return f'-{data.unwrap_error()}\r\n'.encode()
    xdata = data.unwrap()
    if xdata.kind == "integer":
        return f":{xdata.value}\r\n".encode()
    if xdata.kind == "float":
        return f"#{xdata.value}\r\n".encode()
    if xdata.kind == 'blob':
        assert isinstance(xdata.value, bytes)
        return f"${len(xdata.value)}\r\n".encode() + xdata.value + b"\r\n"
    return f"+{xdata.value}\r\n".encode()

@register("exists")
def make_exists(name: str):
    data = store.exists(name).unwrap()
    return b"+EXISTS\r\n" if data else b'+NOTFOUND\r\n'

@register("clear")
def make_clear():
    store.clear()
    return b"+CLEAR\r\n"

@register('dbsize')
def make_size():
    data = store.size().unwrap()
    return f":{data}\r\n".encode()

@register('keys')
def make_keys():
    data = store.keys().unwrap()
    return f"+{','.join(data)}\r\n".encode()

@register('typeof')
def make_typeof(name: str):
    data = store.typeof(name)
    if data.is_error():
        return b"-Key not found\r\n"
    return f"+{data.unwrap()}\r\n".encode()

@register('delete')
def make_delete(name: str):
    data = store.delete(name).unwrap()
    return b"+DELETED\r\n" if data else b'+NOTFOUND\r\n'

@register("serverinfo")
def server_info():
    server = keevee.server.get_server()
    response = f"+PID {getpid()} | server {server.server_address[0]}:{server.server_address[1]}\r\n".encode()
    return response