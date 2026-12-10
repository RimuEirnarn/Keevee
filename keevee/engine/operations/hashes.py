"""Not to be confused with hash(), it's just a field-value type"""
from typing import Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result

type Hash = dict[str, Entry]

def retrieve_hash(key: str):
    return store.fetch_live(key, NotFound)

def hset(key: str, field: str, value: Any) -> Result[str, ValueError]:
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            store.put(key, Entry("hash", {field: Entry(*kind_casting(value))}))
            return Ok("set")
        if not past.kind == "hash":
            return Error(ValueError("Cannot overwrite existing key, unset first"))
        val: Hash = past.value
        val[field] = Entry(*kind_casting(value))
        return Ok("set")

def hget(key: str, field: str):
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            return Error(ValueError("Not found"))
        if not past.kind == "hash":
            return Error(TypeError("Invalid type"))
        if field not in past.value:
            return Error(ValueError("Field not found"))
        return Ok(past.value[field])

def hmget(key: str, *fields: str):
    with store.atomic():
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

def hgetall(key: str):
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            return Error(ValueError("Not found"))
        if not past.kind == "hash":
            return Error(TypeError("Invalid type"))
        return Ok(tuple(past.value.values()))