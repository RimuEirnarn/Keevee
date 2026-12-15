import socketserver
from threading import RLock
from typing import TYPE_CHECKING, Generic, Type, TypeVar

from typing_extensions import Self

from keevee.server.utils import ClientRegistry, ServerStats

if TYPE_CHECKING:
    from keevee.server.handler import KeeveeHandler

T = TypeVar("T", bound=socketserver.BaseRequestHandler)


class KeeveeServer(socketserver.ThreadingTCPServer, Generic[T]):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128
    block_on_close = False
    stats: ServerStats
    clients: ClientRegistry
    lock: RLock

    def __init__(
        self,
        server_address: tuple[str, int],
        RequestHandlerClass: Type[T],
        dev: bool = False,
    ):
        self.dev = dev
        self.stats = ServerStats()
        self.clients = ClientRegistry()
        self.lock = RLock()
        super().__init__(server_address, RequestHandlerClass)

    def __enter__(self) -> Self:
        return super().__enter__()
