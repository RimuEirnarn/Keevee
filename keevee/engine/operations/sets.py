from typing import TYPE_CHECKING, Any, TypeIs

from keevee.engine import kind
from keevee.engine.basic import (
    Entry,
    HashableEntry,
    TypedValue,
    hashable_kind_casting,
    kind_casting,
)
from keevee.engine.operations.common import atomic, randchoice
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

if TYPE_CHECKING:
    from keevee.engine.operations.common import CommonError

type SetArray = set[HashableEntry]
default_entry = Entry(kind.NONE, None)


def any_error(
    array: tuple[Result[SetArray, CommonError], ...],
) -> TypeIs[tuple[Error[CommonError], ...]]:
    return any(map(lambda x: is_error(x), array))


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
    try:
        xmem: list[HashableEntry] = [
            HashableEntry(*hashable_kind_casting(member)) for member in members
        ]
        data.update(xmem)
        return Ok("set")
    except ValueError as e:
        return Error(e)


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


@atomic
def setismember(key: str, value: Any) -> Result[str, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    try:
        xval = HashableEntry(*hashable_kind_casting(value))
    except ValueError as e:
        return Error(e)
    return Ok("exists" if xval in past.unwrap() else "not exists")


@atomic
def setlength(key: str) -> Result[int, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    return Ok(len(past.unwrap()))


@atomic
def setrandpop(key: str) -> Result[HashableEntry, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    val = randchoice(tuple(data))
    data.discard(val)
    return Ok(val)


@atomic
def srandmem(key: str) -> Result[HashableEntry, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    return Ok(randchoice(tuple(data)))


@atomic
def sunion(*keys: str) -> Result[tuple[HashableEntry, ...], ValueError]:
    pasts = tuple(retrieve_array(key) for key in keys)
    if any_error(pasts):
        return Error(ValueError("One of the key is invalid"))
    base, *sets = tuple(past.unwrap() for past in pasts)
    final = base.union(*sets)
    return Ok(tuple(final))


@atomic
def sinter(*keys: str) -> Result[tuple[HashableEntry, ...], ValueError]:
    pasts = tuple(retrieve_array(key) for key in keys)
    if any_error(pasts):
        return Error(ValueError("One of the key is invalid"))
    base, *sets = tuple(past.unwrap() for past in pasts)
    final = base.intersection(*sets)
    return Ok(tuple(final))


@atomic
def sdiff(*keys: str) -> Result[tuple[HashableEntry, ...], ValueError]:
    pasts = tuple(retrieve_array(key) for key in keys)
    if any_error(pasts):
        return Error(ValueError("One of the key is invalid"))
    base, *sets = tuple(past.unwrap() for past in pasts)
    final = base.difference(*sets)
    return Ok(tuple(final))
