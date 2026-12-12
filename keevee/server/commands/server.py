from datetime import datetime
from os import getpid
from platform import python_version as python_v
from time import perf_counter, time
from typing import TYPE_CHECKING, Sequence

import keevee.server
from keevee.engine import operations
from keevee.engine.basic import Entry, TypedValue
from keevee.server.commands._registry import register
from keevee.server.context import get_current_client
from keevee.server.diagnostics import get_memory_usage
from keevee.server.utils import Status

if TYPE_CHECKING:
    from keevee.server import KeeveeHandler


def basic_server():
    with keevee.server.serverlock():
        server = keevee.server.get_server()
        server_version = keevee.__version__
        python_version = python_v()
        uptime = int(time()) - int(server.stats.started_at)
        return f"""# Server\nkeevee_version:{server_version}\npython_version:{python_version}\nuptime:{uptime}"""


def clients_info():
    with keevee.server.serverlock():
        clients = keevee.server.get_clients()
        return f"# Clients\nconnected_clients:{len(clients.clients)}"


def server_memory():
    try:
        ramusage = get_memory_usage()["peak_rss"]
    except NotImplementedError:
        ramusage = 0
    keys = len(operations.keys().unwrap())
    return f"# Memory\nused_memory:{ramusage}\ntotal_keys:{keys}"


def server_keyspace():
    keys = operations.keys_with_expiretime().unwrap()
    length = len(keys)
    total_expirity = sum(map(lambda x: 1 if x[1] else 0, keys))
    return f"# Keyspace\nthis:keys={length},expires={total_expirity}"


def server_stats():
    with keevee.server.serverlock():
        server = keevee.server.get_server()
        total_clients = server.stats.total_connections_received
        total_commands = server.stats.total_commands_processed
        return f"# Stats\ntotal_connections_received:{total_clients}\ntotal_commands_processed:{total_commands}"


def client_to_entries(seq: "Sequence[KeeveeHandler]") -> list[Entry]:
    x = []
    now = time()
    for client in seq:
        y = f"id={client.client_id} addr={client.peer} age={int(now-client.context.connected_at)} idle={int(now-client.context.last_activity)}"
        x.append(Entry("string", y))
    return x


@register("clear")
@register("dbflush")
def make_clear():
    operations.clear()
    return Status("ok", "CLEAR")


@register("dbsize")
def make_size():
    data = operations.size().unwrap()
    return data


@register("serverinfo")
def server_info():
    server = keevee.server.get_server()
    response = (
        f"PID {getpid()} | server {server.server_address[0]}:{server.server_address[1]}"
    )
    return Status("ok", response)


@register("ping")
def server_ping():
    server_time = perf_counter()
    response = f"PONG!{server_time}"
    return Status("ok", response)


@register("time")
def server_time():
    return Status("ok", str(datetime.now().isoformat()))


@register("info")
def server_xinfo(section: str = ""):
    if not section:
        segments = f"{basic_server()}\n\n{clients_info()}\n\n{server_memory()}\n\n{server_stats()}"
        return [Entry("string", segments)]
    match section:
        case "server":
            return [Entry("string", basic_server())]
        case "clients":
            return [Entry("string", clients_info())]
        case "memory":
            return [Entry("string", server_memory())]
        case "stats":
            return [Entry("string", server_stats())]
        case "keyspace":
            return [Entry("string", server_keyspace())]
        case "all":
            segments = f"{basic_server()}\n\n{clients_info()}\n\n{server_memory()}\n\n{server_keyspace()}\n\n{server_stats()}"
            return [Entry("string", segments)]
        case _:
            return Status("error", "section not found")


def client_id():
    client = get_current_client()
    if not client:
        return Status("error", "Invalid client, are you there?")
    return client.id


def client_list():
    clients = tuple(keevee.server.get_clients().clients.values())
    return client_to_entries(clients)


@register("client")
def client_x(compartment: str):
    if compartment.lower() == "id":
        return client_id()
    if compartment.lower() == "list":
        return client_list()
    return Status("error", "ERR unknown command")


@register("shutdown")
def server_shutdown():
    server = keevee.server.get_server()
    with server.lock:
        server.shutdown()
        return Status("ok", "bye-bye~")


@register("testmap")
def testmap():
    return {
        "key0": Entry("string", "value"),
        "key1": Entry("integer", 1),
        "key2": Entry("float", 123.56),
        "something": Entry("blob", b"\00\04"),
    }
