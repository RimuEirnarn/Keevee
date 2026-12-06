from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.utils import unwrap


@register("expire")
def make_expire(key: str, timed: float):
    return unwrap(operations.expire(key, float(timed)))

@register("pexpire")
def make_pexpire(key: str, timed: float):
    return unwrap(operations.expirems(key, float(timed)))

@register("expireat")
def make_expireat(key: str, timed: float):
    return unwrap(operations.expireat(key, float(timed)))

@register("ttl")
def make_ttl(key: str):
    return operations.ttl(key).unwrap()

@register("pttl")
def make_pttl(key: str):
    return operations.pttl(key).unwrap()

@register("persist")
def make_persist(key: str):
    return unwrap(operations.persist(key))
