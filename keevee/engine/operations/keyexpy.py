from time import time

from keevee.engine.basic import Entry
from keevee.engine.operations.common import atomic
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result


@atomic
def _expire(key: str, timed: float):
    """Primitive, timed param is absolute time"""
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    past.expires_at = timed
    return Ok("set")


def expire(key: str, timed: float):
    expiration = time() + timed
    return _expire(key, expiration)


def expirems(key: str, timed: float):
    expiration = time() + (timed / 1000)
    return _expire(key, expiration)


def expireat(key: str, timed: float):
    return _expire(key, timed)


@atomic
def ttl(key: str):
    past = store.fetch_live(key)
    if not past:
        return Ok(-2)
    timed = (past.expires_at - time()) if past.expires_at else -1
    return Ok(timed)


@atomic
def pttl(key: str):
    past = store.fetch_live(key)
    if not past:
        return Ok(-2)
    if past.expires_at:
        timed = past.expires_at - time()
        return Ok(timed * 1000)
    return Ok(-1)


@atomic
def persist(key: str):
    past = store.fetch_live(key)
    if not past:
        return Error(ValueError("Not found"))
    past.expires_at = None
    return Ok("set")
