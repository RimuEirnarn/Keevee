from shlex import join

from keevee.protocol.types import Blob


class ProtocolWriter:
    def encode(self, command: str, *args) -> bytes:
        header = [command]
        payloads = []

        for arg in args:
            if isinstance(arg, Blob):
                header.append(f"${len(arg.data)}")
                payloads.append(arg.data + b"\r\n")
            else:
                header.append(str(arg))

        line = join(header).encode("utf-8") + b"\r\n"

        return line + b"".join(payloads)
