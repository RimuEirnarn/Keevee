from typing import Any

from keevee.client import Client
from keevee.client.commands.data import DataMixin
from keevee.client.commands.hashes import HashesMixin
from keevee.client.commands.keyexpy import KeyExpirityMixin
from keevee.client.commands.keys import KeysMixin
from keevee.client.commands.list import ListMixin
from keevee.client.commands.server import ServerMixin
from keevee.client.commands.sets import SetsMixin
from keevee.client.commands.sortedsets import SortedSetMixin


class Connection(
    DataMixin,
    KeysMixin,
    ServerMixin,
    KeyExpirityMixin,
    HashesMixin,
    ListMixin,
    SetsMixin,
    SortedSetMixin,
):
    """Connection class to Keevee server.

    To initialize you can pass the host and port."""

    def __init__(self, host: str, port: int) -> None:
        self.connection = Client(host, port)

    def close(self):
        """Close the client connection and release its associated resources."""
        self.connection.close()

    def execute(self, command: str, *args: Any):
        """Execute the specified command with the supplied arguments and return the server response."""
        return self.connection.execute(command, *args)
