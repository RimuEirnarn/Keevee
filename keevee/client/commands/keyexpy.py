from keevee.client.types import CommandMixin
from keevee.ext.extmypy import trait


@trait
class KeyExpirityMixin(CommandMixin):
    def expire(self, key: str, time: float):
        """Set the expiration interval for the specified key using the supplied time value in seconds."""
        self.execute("EXPIRE", key, time)

    def pexpire(self, key: str, time: float):
        """Set the expiration interval for the specified key using the supplied time value in milliseconds."""
        self.execute("PEXPIRE", key, time)

    def expireat(self, key: str, time: float):
        """Set the expiration time for the specified key using the supplied absolute time value."""
        self.execute("EXPIREAT", key, time)

    def ttl(self, key: str) -> float:
        """Return the remaining time-to-live for the specified key in seconds."""
        return self.execute("TTL", key)

    def pttl(self, key: str) -> float:
        """Return the remaining time-to-live for the specified key in milliseconds."""
        return self.execute("PTTL", key)

    def persist(self, key: str):
        """Remove the expiration setting from the specified key and return the server response."""
        return self.execute("PERSIST", key)
