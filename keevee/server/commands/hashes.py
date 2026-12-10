from typing import Any

from keevee.engine import operations
from keevee.server.commands._registry import register
from keevee.server.utils import Status, unwrap

@register("hset")
def hset(key: str, field: str, value: Any):
    return unwrap(operations.hset(key, field, value))
