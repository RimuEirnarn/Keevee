from dataclasses import dataclass
from typing import Any, Callable, NoReturn, TypeGuard

from .error import UnwrapError


@dataclass(frozen=True, slots=True)
class Ok[T]:
    value: T

    def is_ok(self):
        return True

    def is_error(self):
        return False

    def inspect(self, callback: "Callable[[T], None]") -> None:
        callback(self.value)

    def inspect_err(self, callback: "Callable[[T], None]") -> None:
        pass

    def unwrap(self) -> T:
        return self.value

    def unwrap_error(self) -> NoReturn:
        raise UnwrapError(f"Called unwrap_error() on Ok: {self.value!r}")

    def and_then[A, E: Exception](
        self, callback: Callable[[T], "Result[A, E]"]
    ) -> "Result[A, E]":
        return callback(self.value)

    def or_else[A, F: Exception](
        self, callback: "Callable[[T], Result[A, F]]"
    ) -> "Ok[T]":
        return self

    def map[A](self, callback: "Callable[[T], A]") -> "Ok[A]":
        return Ok(callback(self.value))

    def map_err[F: Exception](self, callback: "Callable[[Exception], F]") -> "Ok[T]":
        return self

    def ok(self) -> T:
        return self.value

    def error(self) -> None:
        return None

    def __repr__(self) -> str:
        return f"Ok[{self.value!r}]"


@dataclass(frozen=True, slots=True)
class Error[E: Exception]:
    value: E

    def is_ok(self):
        return False

    def is_error(self):
        return True

    def map[A](self, callback: Callable[[Any], Ok[A]]) -> "Error[E]":
        return self

    def inspect(self, callback: "Callable[[E], None]") -> None:
        pass

    def inspect_err(self, callback: "Callable[[E], None]") -> None:
        callback(self.value)

    def map_error[A: Exception](self, callback: Callable[[E], A]) -> "Error[A]":
        return Error(callback(self.value))

    def and_then[A, F: Exception](
        self, callback: Callable[[object], "Result[A, F]"]
    ) -> "Error[E]":
        return self

    def unwrap(self) -> NoReturn:
        raise UnwrapError(f"Called unwrap() on Error: {self.value!r}")

    def or_else[A, F: Exception](
        self, callback: "Callable[[E], Result[A, F]]"
    ) -> "Result[A, F]":
        return callback(self.value)

    def unwrap_error(self) -> E:
        return self.value

    def ok(self) -> None:
        return None

    def error(self) -> E:
        return self.value

    def __repr__(self) -> str:
        return f"Error[{self.value!r}]"


type Result[T, E: Exception] = Ok[T] | Error[E]


def is_ok[T, E: Exception](result: Result[T, E]) -> TypeGuard[Ok[T]]:
    return isinstance(result, Ok)


def is_error[T, E: Exception](result: Result[T, E]) -> TypeGuard[Error[E]]:
    return isinstance(result, Error)
