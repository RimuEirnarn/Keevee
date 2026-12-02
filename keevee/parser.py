from shlex import split

from keevee.error import NoSuchCommandError
from keevee.store import store

COMMANDS = ("SET", "GET", "EXISTS", "DELETE", "CLEAR")

def execute(data: str):
    xdata = split(data)
    match xdata:
        case ["SET", name, value]:
            return store.set(name, value)
        case ["GET", name]:
            return store.get(name)
        case ["DELETE", name]:
            return store.delete(name)
        case ["CLEAR"]:
            return store.clear()
        case ["EXISTS", name]:
            return store.exists(name)
        case ["DBSIZE"]:
            return store.size()
        case ["KEYS"]:
            return store.keys()
        case _:
            if xdata[0] not in COMMANDS:
                raise NoSuchCommandError(f"Command {xdata[0]} was not found.")
            raise ValueError(f"Parameter for supplied command was not enough")