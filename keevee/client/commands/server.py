from keevee.client.types import CommandMixin


class ServerMixin(CommandMixin):
    def clear(self):
        return self.execute("CLEAR")

    def size(self):
        data = self.execute("DBSIZE")
        assert isinstance(data, int)
        return data

    def ping(self):
        data = self.execute("PING")
        assert isinstance(data, str)
        return data

    def server_info(self) -> str:
        return self.execute("SERVERINFO")
    
    def server_time(self):
        return float(self.execute("TIME"))

    def info(self, section: str = ""):
        return self.execute("INFO", section)

    def clientid(self):
        return self.execute("CLIENT", "ID")
    
    def client_list(self):
        return self.execute("CLIENT", "LIST")