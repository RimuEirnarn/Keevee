from keevee.engine.store import store
from keevee.server.commands._registry import register
from keevee.server.utils import Status


@register("exists")
def make_exists(name: str):
    data = store.exists(name).unwrap()
    return Status('ok', "EXISTS" if data else 'NOTFOUND')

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