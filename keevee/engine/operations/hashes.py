"""Not to be confused with hash(), it's just a field-value type"""
from typing import Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result

type Hash = dict[str, Entry]


def retrieve_hash(key: str) -> Result[Hash, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("Not found"))

    if entry.kind != "hash":
        return Error(TypeError("Invalid type"))

    return Ok(entry.value)

@atomic
def hset(key: str, field: str, value: Any) -> Result[str, ValueError]:
    past = store.fetch_live(key)
    if not past:
        data = {}
        store.put(key, Entry("hash", data))
    elif past.kind == "hash":
        data = past.value
    else:
        return Error(ValueError("Cannot overwrite existing key, unset first"))

    data[field] = Entry(*kind_casting(value))
    return Ok("set")

@atomic
def hget(key: str, field: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    if field not in past.value:
        return Error(ValueError("Field not found"))
    return Ok(past.value[field])

@atomic
def hmget(key: str, *fields: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    x = []
    for key in fields:
        if key not in past.value:
            x.append(NotFound)
            continue
        x.append(past.value[key])
    return Ok(x)

@atomic
def hgetall(key: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    return Ok(tuple(past.value.values()))

@atomic
def hdel(key: str, field: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    if field not in past.value:
        return Ok("ok")
    del past.value[field]
    if not past.value:
        store.remove(key)
    return Ok("ok")

@atomic
def hexists(key: str, field: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    return Ok("exists" if field in past.value else "not found")

@atomic
def hkeys(key: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    return Ok(tuple(past.value.keys()))

@atomic
def hvals(key: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "hash":
        return Error(TypeError("Invalid type"))
    return Ok(tuple(past.value.values()))
