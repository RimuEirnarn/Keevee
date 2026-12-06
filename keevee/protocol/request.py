from typing import Any

from keevee.error import ProtocolError
from keevee.protocol.reader import ProtocolReader


def read_request(reader: ProtocolReader):
    base, tokens = reader.read_header()
    if not tokens:
        raise ProtocolError("Empty request")
    
    request: list[Any] = []
    
    for token in tokens:
        if token.startswith("$"):
            try:
                length = int(token[1:])
            except ValueError:
                raise ProtocolError("Invalid blob declaration") from None
            request.append(reader.read_blob(length))
            continue
        request.append(token)
    return base, request