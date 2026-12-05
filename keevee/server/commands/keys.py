from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.utils import Status


@register("exists")
def make_exists(name: str):
    data = operations.exists(name).unwrap()
    return Status('ok', "EXISTS" if data else 'NOTFOUND')

@register('keys')
def make_keys():
    data = operations.keys().unwrap()
    return Frame(data)

@register('typeof')
def make_typeof(name: str):
    data = operations.typeof(name)
    if data.is_error():
        return Status('error', "not found")
    return (data.unwrap(),)

@register('delete')
def make_delete(name: str):
    data = operations.delete(name).unwrap()
    return Status('ok', "DELETED" if data else 'NOTFOUND')

@register('rename')
def make_rename(key: str, newkey: str):
    data = operations.rename(key, newkey)
    if data.is_ok():
        return Status('ok', 'renamed')
    return Status('error', str(data.unwrap_error()))
