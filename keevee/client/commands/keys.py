from keevee.client.types import CommandMixin
from keevee.ext.extmypy import trait


@trait
class KeysMixin(CommandMixin):
    def delete(self, *keys: str):
        """Delete the specified keys and return True when the server response is equal to 'ok'."""
        return self.execute("DELETE", *keys) == "ok"

    def exists(self, *keys: str):
        """Check whether all specified keys exist and return True when the server response equals the number of requested keys."""
        ret = self.execute("EXISTS", *keys)
        return ret == len(keys)

    def keys(self) -> tuple[str]:
        """Return the names of the keys in the database as a tuple of decoded strings."""
        data = self.execute("KEYS")
        assert isinstance(data, list)
        return tuple(key for key in data)

    def typeof(self, name: str) -> str:
        """Return the data type reported by the server for the specified key."""
        data = self.execute("TYPEOF", name)
        assert isinstance(data, str)
        return data

    def rename(self, old: str, new: str):
        """Rename the specified key and return the server response."""
        return self.execute("RENAME", old, new)
