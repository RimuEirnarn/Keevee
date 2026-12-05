from typing import Any

from keevee.client.types import CommandMixin
from keevee.protocol.types import Blob

class DataMixin(CommandMixin):
    def set(self, name: str, value: str | int | float | Blob | bytes):
        data = value
        if isinstance(data, bytes):
            data = Blob(data)
        return self.execute("SET", name, data) == 'OK'

    def settyped(self, name: str, typeof: str, data: Any):
        if isinstance(data, bytes) and typeof == "blob":
            data = Blob(data)
        return self.execute("SETTYPED", name, typeof, data)

    def get(self, name: str) -> Any:
        data = self.execute("GET", name)
        if isinstance(data, list) and len(data) == 1:
                return data[0]
        return data

    def mget(self, *names: str) -> list[Any]:
        x = self.execute("MGET", *names)
        return x  # type: ignore
    
    def mgettype(self, *names) -> list[str]:
        x = self.execute("MGETTYPE", *names)
        return x