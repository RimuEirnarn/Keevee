from typing import Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result

def setval(key: str, value: Any):
    store.put(key, Entry(*kind_casting(value)))
    return Ok(None)

def settyped(key: str, typed: str, value: Any):
    typev, xval = kind_casting(value)
    if not typev == typed and not typev == "string":
        return Error(ValueError(f"Type for {key} is invalid, asked for {typed}, got {typev}"))
    store.put(key, Entry(typev, xval))
    return Ok(None)

def get(key: str) -> Result[Entry, ValueError]:
    data = store.fetch_live(key)
    if not data:
        return Error(ValueError("Not found"))
    return Ok(data)

def mget(*keys: str):
    x = [store.fetch_live(key, NotFound) for key in keys]
    return Ok(x)

def mgettype(*keys: str):
    x = [store.fetch_live(key, Entry("none", "")).kind for key in keys]
    return Ok(x)