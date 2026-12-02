from dataclasses import dataclass
from typing import NoReturn
from .error import UnwrapError

@dataclass(frozen=True, slots=True)
class Ok[T]:
    value: T
    
    def unwrap(self) -> T:
        return self.value
    
    def unwrap_error(self) -> NoReturn:
        raise UnwrapError(f"Called unwrap_error() on Ok: {self.value!r}")

@dataclass(frozen=True, slots=True)
class Error[E: Exception]:
    value: E
    
    def unwrap(self) -> NoReturn:
        raise UnwrapError(f"Called unwrap() on Error: {self.value!r}")

    def unwrap_error(self) -> E:
        return self.value

type Result[T, E: Exception] = Ok[T] | Error[E]