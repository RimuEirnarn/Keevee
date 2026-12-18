from typing import Any, Literal

from keevee.engine import kind
from keevee.engine.basic import Entry, HashableEntry, TypedValue, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

type SetArray = set[HashableEntry]
default_entry = Entry(kind.NONE, None)


def retrieve_array(key: str) -> Result[Entry, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.SET:
        return Error(TypeError("invalid type"))

    return Ok(entry.value)


def retrieve_entry(key: str) -> Result[Entry, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.SET:
        return Error(TypeError("invalid type"))

    return Ok(entry)


@atomic
def setadd(key: str, *members: Any) -> Result[str, ValueError | TypeError]:
    past = retrieve_entry(key)
    if isinstance(past.unwrap_error(), ValueError):
        data: SetArray = set()
        store.put(key, Entry(kind.SET, data))
    elif is_error(past):
        return past
    else:
        # assert isinstance(past, Ok)
        data: SetArray = past.unwrap().value
    data.update(members)
    return Ok("set")


@atomic
def setremove(key: str, *members: Any) -> Result[str, ValueError | TypeError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data: SetArray = past.unwrap().value
    for member in members:
        data.discard(member)
    return Ok("removed")
