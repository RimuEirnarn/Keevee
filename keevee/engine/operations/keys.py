from typing import Literal

from keevee.engine.basic import Entry
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result

def delete(*keys: str) -> Ok[Literal['ok']]:
    with store.atomic():
        _ = [store.remove(key) is not None for key in keys]
        return Ok("ok")

def typeof(key: str) -> Result[str, ValueError]:
    with store.atomic():
        if not store.contains(key):
            return Error(ValueError("Not found"))
        data = store[key]
        assert isinstance(data, Entry)
        return Ok(data.kind)

def keys() -> Ok[tuple[str, ...]]:
    with store.atomic():
        return Ok(tuple(store.keys()))

def keys_with_expiretime() -> Ok[tuple[tuple[str, float | None], ...]]:
    default = Entry("none", None)
    with store.atomic():
        mapped = tuple((key, store.fetch(key, default).expires_at) for key in store)
        return Ok(mapped)

def exists(*keys: str) -> Ok[int]:
    with store.atomic():
        data = sum([store.contains(key) for key in keys])
        return Ok(data)

def clear() -> Ok[None]:
    with store.atomic():
        store.clear()
        return Ok(None)

def size() -> Ok[int]:
    with store.atomic():
        return Ok(len(store))

def rename(key: str, newkey: str) -> Result[str, ValueError]:
    with store.atomic():
        if store.contains(newkey):
            return Error(ValueError("The new key is already exists"))
        if not store.contains(key):
            return Error(ValueError("The key doesn't exists"))
        past = store.remove(key)
        assert past
        store.put(newkey, past)
        return Ok("renamed")