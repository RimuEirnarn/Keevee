from io import BufferedIOBase
from shlex import split
from typing import Sequence, TypeGuard

from keevee.engine.basic import TypedValue
from keevee.engine.store import Entry
from keevee.error import KeeveeError, ProtocolError
from keevee.protocol import MAX_SIZE
from keevee.protocol.types import Frame, NotFound, type_casting


def parse_bulk_query(data: list[bytes]) -> list[tuple[str, int]]:
    """Bulk query

    Example:
        > $string:5,none:0,integer:4"""
    x: list[tuple[str, int]] = []
    for val in data:
        nval = val.decode()
        if not ":" in nval:
            raise ProtocolError("Cannot parse without type and length declaration")
        typeof, size = nval.split(":")
        x.append((typeof, int(size)))
    return x


def array_all_string(data) -> TypeGuard[Sequence[str | bytes]]:
    return all(isinstance(x, (str, bytes)) for x in data)


def _parse_length(entry: TypedValue):
    if entry.kind in ("string", "blob"):
        return len(entry.value)
    return len(str(entry.value))


def bind(entry: TypedValue):
    length = _parse_length(entry)
    return f"{entry.kind}:{length}"


def stringify(data: str | bytes | int | float):
    if isinstance(data, str):
        return data.encode()
    if isinstance(data, (int, float)):
        return str(data).encode()
    return data


def bind_bulk_response(
    data: Sequence[TypedValue | object] | Sequence[str | bytes],
) -> tuple[bytes, bytes]:
    if array_all_string(data):
        return (
            b"$" + b",".join(x if isinstance(x, bytes) else x.encode() for x in data),
            b"",
        )
    x = b"$"
    y = b""
    for z in data:
        if z is NotFound:
            x += b"none:0,"
            continue
        x += f"{bind(z)},".encode()  # type: ignore
        y += stringify(z.value)  # type: ignore
    return x[:-1], y


def bind_frame(frame: Frame):
    if frame.typeof == "none":
        header = f"*{len(frame)}".encode()
    else:
        header = f"*{frame.typeof}:{len(frame)}".encode()
    payload = b""
    for data in frame:
        payload += f"${len(data)}\r\n{data}".encode()
    return header + b"\r\n" + payload


def bind_map(mapped: dict[str, TypedValue]):
    header = b""
    payload = b""
    for key, value in mapped.items():
        klen = len(key)
        vlen = _parse_length(value)
        kind = value.kind
        header += f"{kind}:{klen}:{vlen},".encode()
        payload += key.encode() + stringify(value.value) + b"\r\n"
    return b"%" + header[:-1] + b"\r\n" + payload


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

        if prefix == b"*":
            typeof = "blob"
            if b":" in payload:
                typeof_raw, length_raw = payload.split(b":", 1)
                typeof = typeof_raw.decode()
                length = int(length_raw)
            else:
                length = int(payload)
            xdata = []
            for _ in range(length):
                subprefix = self.read_exactly(1)
                key = self.read_line()
                if subprefix != b"$":
                    raise ProtocolError("Invalid prefix found!")
                sublength = int(key)
                subdata = type_casting(self.read_exactly(sublength), typeof)
                xdata.append(subdata)
            return xdata

        if prefix == b"%":
            # %string:4:4,integer:5:3,float:5:6\r\nnamerimu\r\nlevel100\r\nscore100.56\r\n
            xmap: dict[str, bytes | str | int | float] = {}
            subprefixes = payload.split(b",")
            for subprefix in subprefixes:
                # NOTE: Example string:4:2
                kind_raw, klen_raw, vlen_raw = subprefix.split(b":", 2)
                kind = kind_raw.decode()
                klen = int(klen_raw)
                vlen = int(vlen_raw)
                key = self.read_exactly(klen)
                value = self.read_exactly(vlen)
                xmap[key.decode()] = type_casting(value, kind)
                if self.read_exactly(2) != b"\r\n":
                    raise ConnectionError("Invalid bulk terminator")
            return xmap

        if prefix == b"$":
            array = payload.split(b",")
            xdata = []
            if b":" in payload:
                # uses: string:5,...
                for index, (typeof, size) in enumerate(parse_bulk_query(array)):
                    # NOTE: edge-0001, edge-0002
                    if typeof == "none":
                        xdata.append(None)
                        continue
                    if size == -1:
                        xdata.append(None)
                        continue
                    if size < 0:
                        raise ConnectionError("Invalid bulk length")
                    server_payload = self.read_exactly(size)
                    xdata.append(type_casting(server_payload, typeof))

                # NOTE: edge-0003
                if self.read_exactly(2) != b"\r\n":
                    raise ConnectionError("Invalid bulk terminator")
                if len(xdata) == 1:
                    return xdata[0]
                return xdata
            else:
                # uses: string,integer
                # or querying keys
                for data in array:
                    xdata.append(data.decode())
                if len(xdata) == 1:
                    return xdata[0]
                return xdata

        if prefix == b"_":
            if payload:
                raise ConnectionError("Invalid null response")
            return None

        raise ConnectionError("Unknown response type")

    def read_header(self) -> tuple[str, list[str]]:
        line = self.stream.readline()

        if not line:
            raise EOFError

        if not line.endswith(b"\r\n"):
            raise ProtocolError("Invalid header")

        xline = line[:-2].decode("utf-8")
        return xline, split(xline)

    def read_blob(self, length: int) -> bytes:
        if length < 0 or length > MAX_SIZE:
            raise ProtocolError("Invalid blob length")

        data = self.read_exactly(length)

        if self.read_exactly(2) != b"\r\n":
            raise ProtocolError("Invalid blob terminator")

        return data
