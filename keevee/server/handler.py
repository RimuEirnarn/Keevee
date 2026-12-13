import socketserver
from binascii import b2a_hex
from contextvars import Token
from os import urandom
from time import time

from keevee.engine.basic import TypedValue
from keevee.error import ProtocolError
from keevee.protocol.reader import (
    ProtocolReader,
    bind_bulk_response,
    bind_frame,
    bind_map,
)
from keevee.protocol.request import read_request
from keevee.protocol.types import Frame, NotFound
from keevee.server.commands._registry import REGISTRY
from keevee.server.context import (
    ClientContext,
    reset_current_client,
    set_current_client,
)
from keevee.server.logs import LOGGER
from keevee.server.utils import Response, Status, get_server, serverlock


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
            header, payload_data = bind_bulk_response(data)
            is_all_empty = all(map(lambda x: x is NotFound, data))
            assert isinstance(header, bytes)
            assert isinstance(payload_data, bytes)
            # NOTE: edge-0003
            if payload_data:
                response = header + b"\r\n" + payload_data + b"\r\n"
            else:
                response = header + b"\r\n"
            if is_all_empty:  # It considered to have a response data
                response += b"\r\n"
            print(repr(response))
            return response
        if isinstance(data, dict):
            response = bind_map(data)
            return response
        return b"-UNKNOWN RESPONSE\r\n"
