from keevee.client.types import CommandMixin


class KeyExpirityMixin(CommandMixin):
    def expire(self, key: str, time: float):
        self.execute("EXPIRE", key, time)

    def pexpire(self, key: str, time: float):
        self.execute("PEXPIRE", key, time)

    def expireat(self, key: str, time: float):
        self.execute("EXPIREAT", key, time)

    def ttl(self, key: str) -> float:
        return self.execute("TTL", key)

    def pttl(self, key: str) -> float:
        return self.execute("PTTL", key)

    def persist(self, key: str):
        return self.execute("PERSIST", key)