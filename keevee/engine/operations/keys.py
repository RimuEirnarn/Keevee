from keevee.engine.basic import Entry
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result

def delete(key: str) -> Ok[bool]:
    return Ok(store.remove(key) is not None)

def typeof(key: str) -> Result[str, ValueError]:
    if not store.contains(key):
        return Error(ValueError("Not found"))
    data = store[key]
    assert isinstance(data, Entry)
    return Ok(data.kind)

def keys() -> Ok[tuple[str, ...]]:
    return Ok(tuple(store.keys()))

def exists(key: str) -> Ok[bool]:
    return Ok(key in store)

def clear() -> Ok[None]:
    store.clear()
    return Ok(None)

def size() -> Ok[int]:
    return Ok(len(store))