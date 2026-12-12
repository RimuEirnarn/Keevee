from typing import Any

from keevee.client.commands.common import cast
from keevee.client.types import CommandMixin


class ListMixin(CommandMixin):
    def lpush(self, key: str, *values: Any):
        """Push an item at the beginning"""
        return self.execute("LPUSH", key, tuple(cast(value) for value in values))
