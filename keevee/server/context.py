from contextvars import ContextVar, Token
from dataclasses import dataclass


@dataclass(slots=True)
class ClientContext:
    id: int
    address: tuple[str, int]
    connected_at: float
    last_activity: float
    last_command: str | None = None


_current_client: ContextVar[ClientContext | None] = ContextVar(
    "current_client", default=None
)


def get_current_client():
    return _current_client.get()


def set_current_client(client: ClientContext):
    return _current_client.set(client)


def reset_current_client(token: Token[ClientContext | None]):
    return _current_client.reset(token)
