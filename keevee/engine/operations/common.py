from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

from keevee.engine.store import store

P = ParamSpec("P")
R = TypeVar("R")
type CommonError = TypeError | ValueError


def atomic(fn: Callable[P, R]):
    @wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        with store.atomic():
            return fn(*args, **kwargs)

    return wrapper
