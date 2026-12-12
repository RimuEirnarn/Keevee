from typing import Any

from keevee.client.commands.common import mcast
from keevee.client.types import CommandMixin


class ListMixin(CommandMixin):
    def lpush(self, key: str, *values: Any) -> bool:
        """Push item(s) at the beginning"""
        return self.execute("LPUSH", key, *mcast(values)) == "set"

    def rpush(self, key: str, *values: Any) -> bool:
        """Push item(s) at the end"""
        return self.execute("RPUSH", key, *mcast(values)) == "set"

    def lpop(self, key: str):
        """Pop the first element"""
        return self.execute("LPOP", key)

    def rpop(self, key: str):
        """Pop the last element"""
        return self.execute("RPOP", key)
