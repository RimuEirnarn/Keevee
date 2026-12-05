from keevee.client.types import CommandMixin

class KeysMixin(CommandMixin):
    def delete(self, name: str):
        return self.execute("DELETE", name) == "DELETED"
    
    def exists(self, name: str) -> bool:
        return self.execute("EXISTS", name) == "EXISTS"
    
    def keys(self) -> list[str]:
        data =  self.execute("KEYS")
        assert isinstance(data, list)
        return data # type: ignore

    def typeof(self, name: str) -> str:
        data = self.execute("TYPEOF", name)
        assert isinstance(data, str)
        return data

    def rename(self, old: str, new: str):
        return self.execute("RENAME", old, new)