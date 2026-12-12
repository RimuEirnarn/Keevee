from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.utils import Status
from keevee.utils import is_error, is_ok


@register("exists")
def make_exists(*names: str):
    data = operations.exists(*names).unwrap()
    return data


@register("keys")
def make_keys():
    data = operations.keys().unwrap()
    return Frame(data).set_type("string")


@register("typeof")
def make_typeof(name: str):
    data = operations.typeof(name)
    if is_error(data):
        return Status("error", "not found")
    return (data.unwrap(),)


@register("delete")
def make_delete(*names: str):
    data = operations.delete(*names).unwrap()
    return Status("ok", data)


@register("rename")
def make_rename(key: str, newkey: str):
    data = operations.rename(key, newkey)
    if is_ok(data):
        return Status("ok", "renamed")
    return Status("error", str(data.unwrap_error()))
