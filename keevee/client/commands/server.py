from keevee.client.types import CommandMixin
from keevee.ext.extmypy import trait


@trait
class ServerMixin(CommandMixin):
    def clear(self):
        """Remove all key-value pairs from the database and return the server response."""
        return self.execute("CLEAR")

    def size(self):
        """Return the number of key-value pairs reported by the server."""
        data = self.execute("DBSIZE")
        assert isinstance(data, int)
        return data

    def ping(self):
        """Send a PING request and return the server response."""
        data = self.execute("PING")
        assert isinstance(data, str)
        return data

    def server_info(self) -> str:
        """Return the server information response as a string."""
        return self.execute("SERVERINFO")

    def server_time(self):
        """Return the server time converted to a floating-point value."""
        return float(self.execute("TIME"))

    def info(self, section: str = ""):
        """Return server information for the specified section. Use an empty section name when no section is specified."""
        return self.execute("INFO", section)

    def clientid(self):
        """Return the identifier reported by the server for the current client connection."""
        return self.execute("CLIENT", "ID")

    def client_list(self):
        """Return the client list response reported by the server."""
        return self.execute("CLIENT", "LIST")
