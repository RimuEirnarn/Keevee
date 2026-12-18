from typing import TYPE_CHECKING, Any, Literal

from keevee.engine import kind
from keevee.engine.basic import Entry, HashableEntry, TypedValue, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

if TYPE_CHECKING:
    from keevee.engine.operations.common import CommonError

type SetArray = set[HashableEntry]
default_entry = Entry(kind.NONE, None)


def retrieve_array(key: str) -> Result[SetArray, CommonError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.SET:
        return Error(TypeError("invalid type"))

    return Ok(entry.value)


def retrieve_entry(key: str) -> Result[Entry, CommonError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.SET:
        return Error(TypeError("invalid type"))

    return Ok(entry)


@atomic
def setadd(key: str, *members: Any) -> Result[str, CommonError]:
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
def setremove(key: str, *members: Any) -> Result[str, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data: SetArray = past.unwrap()
    for member in members:
        data.discard(member)
    return Ok("removed")


@atomic
def setmembers(key: str) -> Result[tuple[HashableEntry, ...], CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    return Ok(tuple(past.unwrap()))
