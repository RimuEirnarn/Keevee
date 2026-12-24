import math
from typing import Any

from keevee.engine import operations
from keevee.protocol.types import Frame
from keevee.server.commands._registry import register
from keevee.server.commands.common import unwrap_entry
from keevee.server.utils import Status, cast, mcast, to_status
from keevee.utils import is_error, is_ok


@register("zadd")
def zadd(key: str, *pairs: Any):
    if len(pairs) % 2 != 0:
        return Status("error", "Arguments does not come in pairs (score, member)")
    x = []
    for index in range(0, len(pairs), 2):
        _score, member = pairs[index : index + 2]
        _score1 = cast(float, _score)
        if is_error(_score1):
            return to_status(_score1)
        score = _score1.unwrap()
        if score in (math.nan, math.inf):
            return Status("error", "Received an invalid score")
        x.append((score, member))
    return to_status(operations.zadd(key, *x))


@register("zrem")
def zrem(key: str, member: str):
    return to_status(operations.zrem(key, member))


@register("zscore")
def zscore(key: str, member: str):
    data = operations.zscore(key, member)
    if is_error(data):
        return data
    return data.unwrap()


@register("zrank")
def zrank(key: str):
    data = operations.zrank(key)
    if is_error(data):
        return data
    return data.unwrap()


@register("zrevrank")
def zrevrank(key: str):
    data = operations.zrevrank(key)
    if is_error(data):
        return data
    return data.unwrap()


@register("zrange")
def zrange(key: str, start: str, stop: str):
    composed = mcast(int, (start, stop))
    if is_error(composed):
        return to_status(composed)
    st, stp = composed.unwrap()
    data = operations.zrange(key, st, stp)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("zrevrange")
def zrevrange(key: str, start: str, stop: str):
    composed = mcast(int, (start, stop))
    if is_error(composed):
        return to_status(composed)
    st, stp = composed.unwrap()
    data = operations.zrevrange(key, st, stp)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("zlen")
def zlen(key: str):
    data = operations.zlen(key)
    if is_error(data):
        return to_status(data)
    return data.unwrap()


@register("zcount")
def zcount(key: str, min: str, max: str):
    tmp = mcast(float, (min, max))
    if is_error(tmp):
        return to_status(tmp)
    xmin, xmax = tmp.unwrap()
    if xmin in (math.nan, math.inf) or xmax in (math.nan, math.inf):
        return Status("error", "Received an invalid score")
    data = operations.zcount(key, xmin, xmax)
    if is_error(data):
        return data
    return data.unwrap()


@register("zrangebyscore")
def zrangebyscore(key: str, min: str, max: str):
    tmp = mcast(float, (min, max))
    if is_error(tmp):
        return to_status(tmp)
    xmin, xmax = tmp.unwrap()
    if xmin in (math.nan, math.inf) or xmax in (math.nan, math.inf):
        return Status("error", "Received an invalid score")
    data = operations.zrangebyscore(key, xmin, xmax)
    if is_error(data):
        return data
    return data.unwrap()


@register("zincrby")
def zincrby(key: str, amount: str, member: str):
    tmp = cast(float, amount)
    if is_error(tmp):
        return to_status(tmp)
    xamount = tmp.unwrap()
    return to_status(operations.zincrby(key, xamount, member))


@register("zremrangebyrank")
def zremrangebyrank(key: str, start: str, stop: str):
    composed = mcast(int, (start, stop))
    if is_error(composed):
        return to_status(composed)
    st, stp = composed.unwrap()
    data = operations.zremrangebyrank(key, st, stp)
    return to_status(data)
