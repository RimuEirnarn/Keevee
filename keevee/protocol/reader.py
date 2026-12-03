from io import BufferedIOBase
from shlex import split
from typing import Any

from keevee.error import KeeveeError, ProtocolError
from keevee.protocol import MAX_SIZE

class ProtocolReader:
    def __init__(self, stream: BufferedIOBase):
        self.stream = stream

    def read_exactly(self, length: int) -> bytes:
        chunks = bytearray()

        while len(chunks) < length:
            chunk = self.stream.read(length - len(chunks))

            if not chunk:
                raise ConnectionError("Unexpected EOF")

            chunks.extend(chunk)

        return bytes(chunks)

    def read_line(self) -> bytes:
        line = self.stream.readline()

        if not line:
            raise ConnectionError("Unexpected EOF")

        if not line.endswith(b"\r\n"):
            raise ConnectionError("Invalid response framing")

        return line[:-2]

    def read_response(self):
        prefix = self.read_exactly(1)
        payload = self.read_line()

        if prefix == b"+":
            return payload.decode("utf-8")

        if prefix == b"-":
            raise KeeveeError(payload.decode("utf-8"))

        if prefix == b":":
            return int(payload)

        if prefix == b"#":
            return float(payload)

        if prefix == b"$":
            if b"," in payload:
                array = tuple(map(int, payload.split(b',')))
                xdata: list[bytes] | list[str] | list[str | bytes] = []
                for size in array:
                    if size == -1:
                        return None
                    if size < 0:
                        raise ConnectionError("Invalid bulk length")
                    server_payload = self.read_exactly(size)
                    try:
                        xdata.append(server_payload.decode())
                    except UnicodeDecodeError:
                        print('failed for', repr(server_payload))
                        xdata.append(server_payload)
                
                if self.read_exactly(2) != b'\r\n':
                    raise ConnectionError("Invalid bulk terminator")
                return xdata
            else:
                length = int(payload)

                if length == -1:
                    return None

                if length < 0:
                    raise ConnectionError("Invalid bulk length")

                data: bytes = self.read_exactly(length)

                if self.read_exactly(2) != b"\r\n":
                    raise ConnectionError("Invalid bulk terminator")

                try:
                    return data.decode()
                except UnicodeDecodeError:
                    return data

        if prefix == b"_":
            if payload:
                raise ConnectionError("Invalid null response")
            return None

        raise ConnectionError("Unknown response type")

    def read_header(self) -> list[str]:
        line = self.stream.readline()

        if not line:
            raise EOFError

        if not line.endswith(b"\r\n"):
            raise ProtocolError("Invalid header")

        return split(line[:-2].decode("utf-8"))

    def read_blob(self, length: int) -> bytes:
        if length < 0 or length > MAX_SIZE:
            raise ProtocolError("Invalid blob length")

        data = self.read_exactly(length)

        if self.read_exactly(2) != b"\r\n":
            raise ProtocolError("Invalid blob terminator")

        return data