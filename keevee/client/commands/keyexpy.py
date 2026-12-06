from keevee.client.types import CommandMixin


class KeyExpirityMixin(CommandMixin):
    def expire(self, key: str, time: float):
        self.execute("EXPIRE", key, time)
