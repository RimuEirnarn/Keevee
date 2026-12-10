"""Not to be confused with hash(), it's just a field-value type"""
from typing import Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result

type Hash = dict[str, Entry]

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
