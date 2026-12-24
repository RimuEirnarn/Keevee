from typing import TYPE_CHECKING, Any, Literal, TypeIs, overload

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


@overload
def return_ranked(
    key: str, reversed: bool = False, include_score: Literal[False] = False
) -> Result[tuple[HashableEntry, ...], CommonError]: ...


@overload
def return_ranked(
    key: str, reversed: bool = False, include_score: Literal[True] = True
) -> Result[tuple[tuple[HashableEntry, float], ...], CommonError]: ...


def return_ranked(
    key: str, reversed: bool = False, include_score: bool = False
) -> Result[Any, CommonError]:
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    xsort = sorted(tuple(data.items()), key=lambda base: base[1], reverse=reversed)
    if include_score:
        y = tuple(base for base in xsort)
    else:
        y = tuple(base[0] for base in xsort)
    return Ok(y)


def return_by_rank(key: str, min: float, max: float):
    past = return_ranked(key, True, include_score=True)
    if is_error(past):
        return past
    # NOTE: effiency-0001
    # I think this needs to be effectively chipped later on
    data = past.unwrap()
    stored: list[HashableEntry] = []
    for member, score in data:
        if score < min or score > max:
            continue
        stored.append(member)
    return Ok(tuple(stored))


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


@atomic
def zcount(key: str, min: float, max: float):
    x = return_by_rank(key, min, max)
    if is_error(x):
        return x
    return Ok(len(x.unwrap()))


@atomic
def zrangebyscore(key: str, min: float, max: float):
    return return_by_rank(key, min, max)


@atomic
def zincrby(key: str, amount: float, member: HashableType):
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    xmem = HashableEntry(*hashable_kind_casting(member))
    try:
        data[xmem] += amount
        return Ok("set")
    except KeyError:
        return Error(KeyError("not found"))


@atomic
def zremrangebyrank(key: str, start: int, stop: int) -> Result[str, CommonError]:
    if start > stop:
        return Error(ValueError("Stop must be bigger than start"))
    past = retrieve_array(key)
    if is_error(past):
        return past
    data = past.unwrap()
    xsort = sorted(tuple(data.items()), key=lambda base: base[1])
    for index, (val, _) in enumerate(xsort, start):
        if (index) == (stop):
            break
        data.pop(val, NotFound)
    return Ok("removed")
