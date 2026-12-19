from typing import TYPE_CHECKING, Any, TypeIs

from keevee.engine import kind
from keevee.engine.basic import (
    Entry,
    HashableEntry,
    TypedValue,
    hashable_kind_casting,
)
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

if TYPE_CHECKING:
    from keevee.engine.operations.common import CommonError

type SortedSet = dict[HashableEntry, float]
type HashableType = str | int | float
default_entry = Entry(kind.NONE, None)


def any_error(
    array: tuple[Result[SortedSet, CommonError], ...],
) -> TypeIs[tuple[Error[CommonError], ...]]:
    return any(map(lambda x: is_error(x), array))


def retrieve_array(key: str) -> Result[SortedSet, CommonError]:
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
def zadd(key: str, *pairs: tuple[float, HashableType]):
    past = retrieve_entry(key)
    if isinstance(past.unwrap_error(), ValueError):
        data: SortedSet = {}
        store.put(key, Entry(kind.SET, data))
    elif is_error(past):
        return past
    else:
        # assert isinstance(past, Ok)
        data: SortedSet = past.unwrap().value
    for pair in pairs:
        score, member = pair
        val = HashableEntry(*hashable_kind_casting(member))
        data[val] = score
    return Ok("set")


@atomic
def zrem(key: str, member: HashableType):
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    base = HashableEntry(*hashable_kind_casting(member))
    data.pop(base, 0.0)
    return Ok("removed")


@atomic
def zscore(key: str, member: HashableType) -> Result[float, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    base = HashableEntry(*hashable_kind_casting(member))
    final = data.get(base, NotFound)
    if final is NotFound:
        return Error(ValueError("Not found"))
    assert isinstance(final, float)
    return Ok(final)


def return_ranked(key: str, reversed: bool = False):
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    xsort = sorted(tuple(data.items()), key=lambda base: base[1], reverse=reversed)
    y = tuple(base[0] for base in xsort)
    return Ok(y)


@atomic
def zrank(key: str):
    return return_ranked(key)


@atomic
def zrevrank(key: str):
    return return_ranked(key, True)


@atomic
def zrange(key: str, start: int, stop: int):
    x = return_ranked(key)
    if is_error(x):
        return x
    y = x.unwrap()
    return Ok(y[start:stop])


@atomic
def zrevrange(key: str, start: int, stop: int):
    x = return_ranked(key, True)
    if is_error(x):
        return x
    y = x.unwrap()
    return Ok(y[start:stop])


@atomic
def zlen(key: str):
    past = retrieve_array(key)
    if is_error(past):
        return past
    return Ok(len(past.unwrap()))
