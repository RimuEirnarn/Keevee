from keevee.engine.basic import Entry
from keevee.engine.store import store
from keevee.utils import Error, Ok, Result

from time import time

def _expire(key: str, timed: float):
    """Primitive, timed param is absolute time"""
    with store.atomic():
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

def ttl(key: str):
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            return Ok(-2)
        timed = (past.expires_at - time()) if past.expires_at else -1
        return Ok(timed)

def pttl(key: str):
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            return Ok(-2)
        if past.expires_at:
            timed = past.expires_at - time()
            return Ok(timed * 1000)
        return Ok(-1)

def persist(key: str):
    with store.atomic():
        past = store.fetch_live(key)
        if not past:
            return Error(ValueError("Not found"))
        past.expires_at = None
        return Ok("set")
