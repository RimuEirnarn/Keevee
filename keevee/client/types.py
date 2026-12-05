from typing import Any, Protocol

class CommandExecutor(Protocol):
    def execute(self, command: str, *args: Any) -> Any:
        ...

class CommandMixin:
    def execute(self, command: str, *args: Any) -> Any:
        raise NotImplementedError