from typing import Any, Literal

from keevee.engine import kind
from keevee.engine.basic import Entry, TypedValue, kind_casting
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result, is_error

type Array = list[TypedValue]
default_entry = Entry(kind.NONE, None)


def retrieve_array(key: str) -> Result[Array, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.LIST:
        return Error(TypeError("invalid type"))

    return Ok(entry.value)


def retrieve_entry(key: str) -> Result[Entry, ValueError | TypeError]:
    entry = store.fetch_live(key)

    if not entry:
        return Error(ValueError("not found"))

    if entry.kind != kind.LIST:
        return Error(TypeError("invalid type"))

    return Ok(entry)


@atomic
def lpush(key: str, *values: Any) -> Result[str, TypeError]:
    past = store.fetch_live(key)
    if not past:
        data: list[Entry] = []
        store.put(key, Entry(kind.LIST, data))
    elif past.kind == kind.LIST:
        data = past.value
    else:
        return Error(TypeError("Invalid type"))

    for value in values:
        data.insert(0, Entry(*kind_casting(value)))
    return Ok("set")


@atomic
def rpush(key: str, *values: Any) -> Result[str, TypeError]:
    past = store.fetch_live(key)
    if not past:
        data: list[Entry] = []
        store.put(key, Entry(kind.LIST, data))
    elif past.kind == kind.LIST:
        data = past.value
    else:
        return Error(TypeError("Invalid type"))

    for value in values:
        data.append(Entry(*kind_casting(value)))
    return Ok("set")


@atomic
def lpop(key: str) -> Result[TypedValue, ValueError | TypeError]:
    result = retrieve_array(key)
    if is_error(result):
        return result
    array = result.unwrap()
    if len(array) == 0:
        return Error(ValueError("Popped on empty array"))
    data = array.pop(0)
    if len(array) == 0:
        store.remove(key)
    return Ok(data)


@atomic
def rpop(key: str) -> Result[TypedValue, ValueError | TypeError]:
    result = retrieve_array(key)
    if is_error(result):
        return result
    array = result.unwrap()
    if len(array) == 0:
        return Error(ValueError("Popped on empty array"))
    data = array.pop(1)
    if len(array) == 0:
        store.remove(key)
    return Ok(data)


@atomic
def lgetall(key: str):
    result = retrieve_array(key)
    if is_error(result):
        return result
    return Ok(result.unwrap())


@atomic
def lrange(key: str, start: int, stop: int):
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap()
    return Ok(data[start:stop])


@atomic
def llen(key: str):
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap()
    return Ok(len(data))


@atomic
def lindex(key: str, index: int) -> Result[TypedValue, ValueError | TypeError]:
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap()
    try:
        return Ok(data[index])
    except IndexError:
        return Error(ValueError("Index out of range"))


@atomic
def lset(
    key: str, index: int, value: Any
) -> Result[Literal["set"], ValueError | TypeError]:
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap()
    try:
        data[index] = Entry(*kind_casting(value))
        return Ok("set")
    except IndexError:
        return Error(ValueError("Index out of range"))


@atomic
def lrem(key: str, count: int, value: Any):
    result = retrieve_array(key)
    if is_error(result):
        return result
    data = result.unwrap()
    base = Entry(*kind_casting(value))
    for _ in range(count):
        try:
            data.remove(base)
        except ValueError:
            return Ok("removed")
    return Ok("removed")


@atomic
def ltrim(
    key: str, start: int, stop: int
) -> Result[Literal["sliced"], ValueError | TypeError]:
    result = retrieve_entry(key)
    if is_error(result):
        return result
    data = result.unwrap()
    array: Array = data.value
    try:
        data.value = array[start:stop]
        print(data.value)
    except IndexError as e:
        return Error(ValueError(str(e)))
    return Ok("sliced")
