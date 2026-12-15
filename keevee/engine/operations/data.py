from typing import TYPE_CHECKING, Any

from keevee.engine.basic import Entry, kind_casting
from keevee.engine.kind import DEFAULT_KIND
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.protocol.types import NotFound
from keevee.utils import Error, Ok, Result

if TYPE_CHECKING:
    from keevee.engine.kind import DefaultKind


@atomic
def _incr(key: str, value: int):
    if not isinstance(value, int):
        kind, xval = kind_casting(value)
        if kind != "integer":
            return Error(ValueError("Value must be integer"))
    else:
        xval = value
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    if not past.kind == "integer":
        return Error(ValueError("Type mismatch"))
    past.value += xval
    return Ok("OK")


@atomic
def setval(key: str, value: Any):
    store.put(key, Entry(*kind_casting(value)))
    return Ok("ok")


@atomic
def settyped(key: str, typed: DefaultKind, value: Any):
    typev, xval = kind_casting(value)
    if (
        not typev == typed
        and not typev == "string"
        and typev not in ("integer", "float")
    ):
        return Error(
            ValueError(f"Type for {key} is invalid, asked for {typed}, got {typev}")
        )
    try:
        assert typed in ("string", "blob", "integer", "float")
    except AssertionError as e:
        return Error(e)

    store.put(key, entry=Entry(typed, xval))
    return Ok("ok")


def mset(*pairs: Any):
    if len(pairs) % 2 != 0:
        return Error(ValueError("Pairs must come in even length"))
    with store.atomic():
        for index in range(0, len(pairs), 2):
            key, value = pairs[index : index + 2]
            store.put(key, Entry(*kind_casting(value)))
    return Ok("ok")


@atomic
def get(key: str) -> Result[Entry, ValueError | TypeError]:
    data = store.fetch_live(key)
    if not data:
        return Error(ValueError("Not found"))
    if data.kind not in DEFAULT_KIND:
        return Error(TypeError("Invalid type is fetched"))
    return Ok(data)


@atomic
def mget(*keys: str):
    x = []
    for key in keys:
        data = store.fetch_live(key)
        if data is None or data.kind not in DEFAULT_KIND:
            x.append(NotFound)
            continue
        x.append(data)
    return Ok(x)


@atomic
def mgettype(*keys: str):
    x = [store.fetch_live(key, Entry("none", "")).kind for key in keys]
    return Ok(x)


@atomic
def setnx(key: str, value: Any):
    if store.fetch_live(key):
        return Error(NameError("exists"))
    store.put(key, Entry(*kind_casting(value)))
    return Ok("set")


@atomic
def getset(key: Any, value: Any) -> Result[Entry | None, TypeError]:
    past = store.fetch_live(key, None)
    if not past:
        store.put(key, Entry(*kind_casting(value)))
        return Ok(None)
    if past.kind not in DEFAULT_KIND:
        return Error(TypeError("Invalid type is fetched"))
    store.put(key, Entry(*kind_casting(value)))
    return Ok(past)


@atomic
def append(key: str, value: str | bytes) -> Result[str, ValueError]:
    past = store.fetch_live(key, None)
    if not past:
        return Error(ValueError("Not found"))
    if past.kind not in ("string", "blob"):
        return Error(ValueError(f"Type fails, got {past.kind}"))
    if past.kind == "string" and isinstance(value, str):
        past.value += value
        return Ok("OK")
    if past.kind == "string" and isinstance(value, bytes):
        return Error(ValueError(f"Cannot append on string with blob"))
    past.value += value if isinstance(value, bytes) else value.encode()
    return Ok("OK")


def incr(key: str):
    return _incr(key, 1)


def decr(key: str):
    return _incr(key, -1)


def incrby(key: str, value: int):
    return _incr(key, value)


def decrby(key: str, value: str):
    if value[0] == "-":
        value = value[1:]
    else:
        value = "-" + value
    return _incr(key, int(value))


@atomic
def strlen(key: str):
    past = store.fetch_live(key, None)
    if not past:
        return Error(ValueError("Not found"))
    if past.kind not in ("string", "blob"):
        return Error(ValueError(f"Type fails, got {past.kind}"))
    return Ok(len(past.value))
