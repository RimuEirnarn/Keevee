from keevee.engine.store import store
from keevee.utils import Ok

def clear() -> Ok[None]:
    store.clear()
    return Ok(None)

def size() -> Ok[int]:
    return Ok(len(store))