import logging
import os
import socketserver
import sys
from argparse import ArgumentParser
from binascii import b2a_hex
from contextvars import Token
from os import getpid, urandom
from pathlib import Path
from subprocess import Popen
from threading import RLock, Thread
from time import sleep, time
from typing import Any, Iterable

import keevee
from keevee.engine.basic import TypedValue
from keevee.error import ProtocolError
from keevee.protocol.reader import (
    ProtocolReader,
    bind_bulk_response,
    bind_frame,
    bind_map,
)
from keevee.protocol.request import read_request
from keevee.protocol.types import Frame
from keevee.server.commands._registry import REGISTRY
from keevee.server.context import (
    ClientContext,
    reset_current_client,
    set_current_client,
)
from keevee.server.utils import ClientRegistry, Response, ServerStats, Status

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 6371
LOGGER = logging.getLogger("keevee.server")
_server: KeeveeServer | None = None


def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    LOGGER.setLevel(level)
    LOGGER.addHandler(handler)
    LOGGER.propagate = False


def get_server() -> KeeveeServer:
    if not _server:
        raise RuntimeError("Server was not started")
    return _server


def serverlock():
    return get_server().lock


def get_clients():
    return get_server().clients


class KeeveeHandler(socketserver.StreamRequestHandler):
    peer: str
    request_number: int
    client_id: int
    since: float
    context: ClientContext
    token: Token[ClientContext | None]

    def setup(self) -> None:
        with serverlock():
            super().setup()
            server = get_server()
            self.peer = f"{self.client_address[0]}:{self.client_address[1]}"
            self.request_number = 0
            self.since = time()
            self.client_id = hash(self.peer + b2a_hex(urandom(8)).decode())
            self.context = ClientContext(
                self.client_id, self.client_address, self.since, self.since
            )
            self.token = set_current_client(self.context)
            server.clients.clients[self.client_id] = self
            server.stats.total_connections_received += 1
        LOGGER.info("connection_open peer=%s id=%s", self.peer, self.client_id)

    def finish(self) -> None:
        LOGGER.info("connection_close peer=%s", getattr(self, "peer", "unknown"))
        with serverlock():
            try:
                server = get_server()
                server.clients.clients.pop(self.client_id)
            except KeyError:
                pass
            finally:
                reset_current_client(self.token)
                super().finish()

    def handle(self):
        reader = ProtocolReader(self.rfile)

        while True:
            try:
                base, args = read_request(reader)
                self.request_number += 1
                with serverlock():
                    get_server().stats.total_commands_processed += 1
                    self.context.last_activity = time()
                    self.context.last_command = base
                LOGGER.info(
                    "request_received peer=%s request=%d args=%s",
                    self.peer,
                    self.request_number,
                    self.format_context(args),
                )
                response = self.dispatch(args)
            except EOFError:
                break
            except ProtocolError as e:
                response = f"-ERR {str(e)}\r\n".encode("utf-8")
                LOGGER.warning(
                    "request_rejected peer=%s request=%d reason=%s",
                    self.peer,
                    self.request_number,
                    str(e),
                )
            except (ValueError, UnicodeDecodeError) as e:
                response = b"-ERR malformed request\r\n"
                LOGGER.warning(
                    "request_malformed peer=%s request=%d reason=%s",
                    self.peer,
                    self.request_number,
                    str(e),
                )
            except ConnectionError, ConnectionResetError, BrokenPipeError:
                break
            except Exception as e:
                LOGGER.exception(
                    "request_error peer=%s request=%d",
                    self.peer,
                    self.request_number,
                )
                response = f"-ERR {str(e)}\r\n".encode("utf-8")

            LOGGER.info(
                "response_sent peer=%s request=%d response=%s",
                self.peer,
                self.request_number,
                self.format_context(response),
            )
            try:
                self.wfile.write(response)
                self.wfile.flush()
            except ConnectionError, BrokenPipeError:
                LOGGER.info("connection_write_failed peer=%s", self.peer)
                break

    @staticmethod
    def format_context(value) -> str:
        if isinstance(value, bytes):
            text = value.decode("utf-8", errors="replace").rstrip("\r\n")
            return repr(text[:256])

        if isinstance(value, list):
            parts = []
            for item in value:
                if isinstance(item, bytes):
                    preview = item[:256]
                    suffix = "..." if len(item) > 256 else ""
                    parts.append(f"Blob({preview!r}{suffix})")
                else:
                    parts.append(repr(item))
            return "[" + ", ".join(parts) + "]"

        return repr(value)

    def dispatch(self, args: list[str]) -> bytes:
        command = args[0].upper()
        if command not in REGISTRY:
            LOGGER.warning(
                "unknown_command peer=%s request=%d command=%s",
                self.peer,
                self.request_number,
                command,
            )
            return b"-ERR unknown command\r\n"
        fn = REGISTRY[command]
        data: Response[TypedValue] = fn(*args[1:])
        if data is None:
            return b"_\r\n"
        if isinstance(data, Status):
            if data.kind == "error":
                return f"-{data.message}\r\n".encode()
            return f"+{data.message}\r\n".encode()
        if isinstance(data, int):
            return f":{data}\r\n".encode()
        if isinstance(data, float):
            return f"#{data}\r\n".encode()
        if isinstance(data, Frame):
            return bind_frame(data)
        if isinstance(data, (list, tuple)):
            header, payload_data = bind_bulk_response(data)  # type: ignore
            assert isinstance(header, bytes)
            assert isinstance(payload_data, bytes)
            if payload_data:
                response = header + b"\r\n" + payload_data + b"\r\n"
            else:
                response = header + b"\r\n"
            return response
        if isinstance(data, dict):
            response = bind_map(data)
            return response
        return b"-UNKNOWN RESPONSE\r\n"


class KeeveeServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128
    block_on_close = False
    stats = ServerStats()
    clients = ClientRegistry()
    lock = RLock()

    def __init__(self, server_address, RequestHandlerClass, dev: bool = False):
        self.dev = dev
        super().__init__(server_address, RequestHandlerClass)


def start_server(
    host: str = "127.0.0.1",
    port: int = 6371,
    log_level: int = logging.INFO,
    dev: bool = False,
):
    """Start keevee server with default host and port (127.0.0.1:6371)."""
    import keevee.server.commands

    global _server
    configure_logging(log_level)
    LOGGER.info("server_start pid=%s host=%s port=%d dev=%s", getpid(), host, port, dev)
    LOGGER.info("registered_commands=%s total=%s", sorted(REGISTRY), len(REGISTRY))
    with KeeveeServer((host, port), KeeveeHandler, dev=dev) as server:
        _server = server
        server.stats.started_at = time()
        if dev:
            source_watcher = Thread(
                target=watch_for_source_changes,
                name="keevee-source-watcher",
                daemon=True,
            )
            source_watcher.start()
            LOGGER.info("development_auto_reload_enabled")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            LOGGER.info("Have a great day~")
            server.shutdown()
            server.stats.started_at = -1
            _server = None


def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("Keevee Server", description="Keevee Server")
    parser.add_argument(
        "-H", "--host", default=DEFAULT_HOST, help="Keevee server hostname"
    )
    parser.add_argument(
        "-p", "--port", default=DEFAULT_PORT, type=int, help="Keevee server port"
    )
    parser.add_argument(
        "-d",
        "--dev",
        action="store_true",
        help="watch source files and restart when they change",
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"%(prog)s {keevee.__version__}"
    )
    parser.add_argument(
        "-l",
        "--log",
        type=int,
        choices=(
            logging.DEBUG,
            logging.INFO,
            logging.WARNING,
            logging.ERROR,
            logging.CRITICAL,
        ),
        default=logging.INFO,
    )
    return parser.parse_args(argv)


def start_server_cli():
    args = parse_args()
    start_server(args.host, args.port, dev=args.dev, log_level=args.log)


def source_fingerprint(root: Path | None = None) -> tuple[tuple[str, int, int], ...]:
    """Return a stable snapshot of Python source files below *root*."""
    if root is None:
        root = Path(keevee.__file__).resolve().parent

    result: list[tuple[str, int, int]] = []
    try:
        files = root.rglob("*.py")
        for path in files:
            try:
                stat = path.stat()
                result.append((str(path.resolve()), stat.st_mtime_ns, stat.st_size))
            except OSError:
                continue
    except OSError:
        return ()
    return tuple(sorted(result))


def restart_for_source_change() -> None:
    """Restart the current server process and preserve its original arguments."""
    LOGGER.info(
        "source_changed restarting server exe=%s, argv=%s",
        sys.executable,
        repr([sys.executable, *sys.argv]),
    )
    # os.execv(sys.executable, [sys.executable, *sys.argv])
    Popen([sys.executable, *sys.argv], executable=sys.executable, close_fds=True)
    os._exit(0)


def watch_for_source_changes(
    root: Path | None = None, poll_interval: float = 1.0
) -> None:
    """Watch Python source files and restart the process when they change."""
    snapshot = source_fingerprint(root)
    while True:
        sleep(poll_interval)
        current = source_fingerprint(root)
        if current != snapshot:
            restart_for_source_change()
