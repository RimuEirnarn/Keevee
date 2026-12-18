"""Not to be confused with hash(), it's just a field-value type"""

from typing import TYPE_CHECKING, Any

from keevee.engine import kind
from keevee.engine.basic import Entry, TypedValue, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

if TYPE_CHECKING:
    from keevee.engine.operations.common import CommonError

type Hash = dict[str, TypedValue]
default_entry = Entry(kind.NONE, None)


def retrieve_hash(key: str) -> Result[Hash, CommonError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("Not found"))

    if entry.kind != "hash":
        return Error(TypeError("Invalid type"))

    return Ok(entry.value)


@atomic
def hset(key: str, *pairs: Any) -> Result[str, ValueError]:
    if len(pairs) % 2 != 0:
        return Error(ValueError("Pairs must come in even length"))
    past = store.fetch_live(key)
    if not past:
        data: dict[str, Entry] = {}
        store.put(key, Entry(kind.HASH, data))
    elif past.kind == kind.HASH:
        data = past.value
    else:
        return Error(ValueError("Cannot overwrite existing key, unset first"))
    for index in range(0, len(pairs), 2):
        field, value = pairs[index : index + 2]

        data[field] = Entry(*kind_casting(value))
    return Ok("set")


@atomic
def hget(key: str, field: str) -> Result[TypedValue, CommonError]:
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()

    if field not in past:
        return Error(ValueError("Field not found"))
    return Ok(past[field])


@atomic
def hmget(key: str, *fields: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    data: Hash = result.unwrap()
    return Ok([data.get(field, NotFound) for field in fields])


@atomic
def hgetall(key: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    return Ok(past)


@atomic
def hdel(key: str, field: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    if field not in past:
        return Ok("ok")
    del past[field]
    if not past:
        store.remove(key)
    return Ok("ok")


@atomic
def hexists(key: str, field: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    return Ok("exists" if field in past else "not found")


@atomic
def hkeys(key: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    return Ok(tuple(past.keys()))


@atomic
def hvals(key: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    return Ok(tuple(past.values()))


@atomic
def hlen(key: str):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    return Ok(len(past))


@atomic
def hincrby(key: str, field: str, value: int):
    result = retrieve_hash(key)
    if is_error(result):
        return result
    past = result.unwrap()
    if past.get(field, default_entry).kind != kind.INTEGER:
        return Error(TypeError("Type must be integer"))
    x: Entry = past.get(field)  # type: ignore
    x.value += value
    return Ok("set")
