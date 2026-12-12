from typing import Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

type Array = list[Entry]
default_entry = Entry("none", None)


def retrieve_array(key: str) -> Result[Array, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("Not found"))

    if entry.kind != "list":
        return Error(TypeError("Invalid type"))

    return Ok(entry.value)


@atomic
def lpush(key: str, *values: Any) -> Result[str, TypeError]:
    past = store.fetch_live(key)
    data: list[Entry] = []
    if not past:
        store.put(key, Entry("list", data))
    elif past.kind == "list":
        data = past.value
    else:
        return Error(TypeError("Invalid type"))

    for value in values:
        data.insert(0, Entry(*kind_casting(value)))
    return Ok("set")


@atomic
def rpush(key: str, *values: Any) -> Result[str, TypeError]:
    past = store.fetch_live(key)
    data: list[Entry] = []
    if not past:
        store.put(key, Entry("list", data))
    elif past.kind == "list":
        data = past.value
    else:
        return Error(TypeError("Invalid type"))

    for value in values:
        data.append(Entry(*kind_casting(value)))
    return Ok("set")


@atomic
def lpop(key: str) -> Result[Entry, ValueError | TypeError]:
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap().pop(0)
    return Ok(data)
