from collections.abc import Callable
from functools import wraps
from random import SystemRandom
from typing import ParamSpec, Sequence, TypeVar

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


def randchoice[T](seq: Sequence[T]) -> T:
    sysrand = SystemRandom()
    return sysrand.choice(seq)
