from keevee.engine.basic import Entry
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result

def delete(key: str) -> Ok[bool]:
    with store.atomic():
        return Ok(store.remove(key) is not None)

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

def exists(key: str) -> Ok[bool]:
    with store.atomic():
        return Ok(key in store)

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