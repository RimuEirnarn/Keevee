from typing import Any, Sequence, Type

from keevee.client.commands.common import cast
from keevee.client.types import CommandMixin
from keevee.error import KeeveeError
from keevee.ext.extmypy import trait
from keevee.protocol.types import Blob


@trait
class SetsMixin(CommandMixin):
    def sadd(self, key: str, *members: Any):
        """Add members to a set"""
        self.execute(key, *members)
