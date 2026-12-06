from typing import Any

from keevee.client import Client
from keevee.client.commands.data import DataMixin
from keevee.client.commands.keys import KeysMixin
from keevee.client.commands.server import ServerMixin
from keevee.client.commands.keyexpy import KeyExpirityMixin

class Connection(DataMixin, KeysMixin, ServerMixin, KeyExpirityMixin):
    def __init__(self, host: str, port: int) -> None:
        self.connection = Client(host, port)

    def close(self):
        self.connection.close()

    def execute(self, command: str, *args: Any):
        return self.connection.execute(command, *args)
