from typing import Literal

from keevee.engine.basic import Entry
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result


@atomic
def delete(*keys: str) -> Ok[Literal["ok"]]:
    _ = [store.remove(key) is not None for key in keys]
    return Ok("ok")


@atomic
def typeof(key: str) -> Result[str, ValueError]:
    if not store.contains(key):
        return Error(ValueError("Not found"))
    data = store[key]
    assert isinstance(data, Entry)
    return Ok(data.kind)


@atomic
def keys() -> Ok[tuple[str, ...]]:
    return Ok(tuple(store.keys()))


@atomic
def keys_with_expiretime() -> Ok[tuple[tuple[str, float | None], ...]]:
    default = Entry("none", None)
    mapped = tuple((key, store.fetch(key, default).expires_at) for key in store)
    return Ok(mapped)


@atomic
def exists(*keys: str) -> Ok[int]:
    data = sum([store.contains(key) for key in keys])
    return Ok(data)


@atomic
def clear() -> Ok[None]:
    store.clear()
    return Ok(None)


@atomic
def size() -> Ok[int]:
    return Ok(len(store))


@atomic
def rename(key: str, newkey: str) -> Result[str, ValueError]:
    if store.contains(newkey):
        return Error(ValueError("The new key is already exists"))
    if not store.contains(key):
        return Error(ValueError("The key doesn't exists"))
    past = store.remove(key)
    assert past
    store.put(newkey, past)
    return Ok("renamed")
