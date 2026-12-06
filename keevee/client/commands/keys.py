from keevee.client.types import CommandMixin

class KeysMixin(CommandMixin):
    def delete(self, *keys: str):
        return self.execute("DELETE", *keys) == 'ok'

    def exists(self, *keys: str):
        ret = self.execute("EXISTS", *keys)
        return ret == len(keys)
    
    def keys(self) -> tuple[str]:
        data =  self.execute("KEYS")
        assert isinstance(data, list)
        return tuple(key.decode() for key in data)

    def typeof(self, name: str) -> str:
        data = self.execute("TYPEOF", name)
        assert isinstance(data, str)
        return data

    def rename(self, old: str, new: str):
        return self.execute("RENAME", old, new)