import socket
from typing import Any

from keevee.protocol.reader import ProtocolReader
from keevee.protocol.types import Blob
from keevee.protocol.writer import ProtocolWriter


class Client:
    def __init__(self, host: str, port: int):
        self.socket = socket.create_connection((host, port))
        self.reader = ProtocolReader(
            self.socket.makefile("rb")
        )
        self.writer = ProtocolWriter()

    def execute(self, command: str, *args):
        request = self.writer.encode(command, *args)
        self.socket.sendall(request)
        return self.reader.read_response()

    def close(self):
        try:
            self.reader.stream.close()
        finally:
            self.socket.close()