from typing import Any

from keevee.client import Client
from keevee.protocol.types import Blob

class Connection:
    def __init__(self, host: str, port: int) -> None:
        self.connection = Client(host, port)

    def close(self):
        self.connection.close()

    def execute(self, command: str, *args: list[Any]):
        return self.connection.execute(command, *args)

    def set(self, name: str, value: str | int | float | Blob | bytes):
        data = value
        if isinstance(data, bytes):
            data = Blob(data)
        return self.connection.execute("SET", name, data) == 'OK'

    def settyped(self, name: str, typeof: str, data: Any):
        if isinstance(data, bytes) and typeof == "blob":
            data = Blob(data)
        return self.connection.execute("SETTYPED", name, typeof, data)

    def get(self, name: str) -> Any:
        data = self.connection.execute("GET", name)
        if isinstance(data, list):
            if len(data) == 1:
                return data
        return data

    def mget(self, *names: str) -> list[Any]:
        x = self.connection.execute("MGET", *names)
        return x  # type: ignore
    
    def mgettype(self, *names) -> list[str]:
        x = self.connection.execute("MGETTYPE", *names)
        return x # type: ignore

    def exists(self, name: str) -> bool:
        return self.connection.execute("EXISTS", name) == "EXISTS"

    def clear(self):
        return self.connection.execute("CLEAR")

    def delete(self, name: str):
        return self.connection.execute("DELETE", name) == "DELETED"

    def size(self):
        data = self.connection.execute("DBSIZE")
        assert isinstance(data, int)
        return data

    def keys(self) -> list[str]:
        data =  self.connection.execute("KEYS")
        assert isinstance(data, list)
        return data # type: ignore

    def typeof(self, name: str) -> str:
        data = self.connection.execute("TYPEOF", name)
        assert isinstance(data, str)
        return data

    def pong(self):
        data = self.connection.execute("PING")
        assert isinstance(data, str)
        return data