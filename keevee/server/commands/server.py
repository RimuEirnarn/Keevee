from os import getpid
from time import perf_counter, time

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.utils import Status
import keevee.server

@register("clear")
def make_clear():
    operations.clear()
    return Status('ok', "CLEAR")

@register('dbsize')
def make_size():
    data = operations.size().unwrap()
    return data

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

@register("time")
def server_time():
    return Status("ok", str(time()))
