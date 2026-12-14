from shutil import get_terminal_size
from textwrap import wrap
from typing import NamedTuple

from keevee.repl.color import style, color

class HelpEntry(NamedTuple):
    doc: str
    syntax: str = "<unavailable>"
    alias: tuple[str, ...] = ()

    def docstring(self):
        if not self.alias:
            return self.doc
        return self.doc + f" (Alias: {', '.join(self.alias)})"


LINE_BREAK = "\n\t\t\t"

helpdesk: dict[str, HelpEntry] = {
    "append": HelpEntry(
        "Append the specified value to the end of the string stored at the specified key.  Create the key if it does not exist.",
        "APPEND key value",
    ),
    "clear": HelpEntry(
        "Remove all stored values in the database.",
        "CLEAR",
        alias=("dbflush",),
    ),
    "client list": HelpEntry(
        "Return a list of all currently connected clients. Include the connection identifier and relevant connection information for each client.",
        "CLIENT LIST",
    ),
    "client id": HelpEntry(
        "Return the unique identifier assigned to the current client connection.",
        "CLIENT ID",
    ),
    "close": HelpEntry(
        "Close the current client connection and release its associated resources.",
        "CLOSE",
    ),
    "decr": HelpEntry(
        "Decrement the integer value stored at the specified key by one.", "DECR key"
    ),
    "decrby": HelpEntry(
        "Decrement the integer value stored at the specified key by the specified decrement amount.",
        "DECRBY key decrement",
    ),
    "delete": HelpEntry(
        "Remove one or more specified keys and their associated values from the database.",
        "DELETE key [key ...]",
    ),
    "exists": HelpEntry(
        "Determine whether one or more specified keys exist in the database.",
        "EXISTS key [key ...]",
    ),
    "expire": HelpEntry(
        "Set a time-to-live (TTL) for the specified key in seconds.",
        "EXPIRE key seconds",
    ),
    "expireat": HelpEntry(
        "Set an absolute expiration time for the specified key using a Unix timestamp in seconds.",
        "EXPIREAT key timestamp",
    ),
    "get": HelpEntry(
        "Retrieve the value associated with the specified key.", "GET key"
    ),
    "getset": HelpEntry(
        "Retrieve the current value associated with the specified key and replace it with a new value.",
        "GETSET key value",
        ("setex",),
    ),
    "incr": HelpEntry(
        "Increment the integer value stored at the specified key by one.", "INCR key"
    ),
    "incrby": HelpEntry(
        "Increment the integer value stored at the specified key by the specified increment amount.",
        "INCRBY key increment",
    ),
    "info": HelpEntry(
        "Return diagnostic information and statistics about the server. Support an optional information section.",
        "INFO [section]",
    ),
    "keys": HelpEntry("Return the names of all keys.", "KEYS"),
    "mget": HelpEntry(
        "Retrieve the values associated with multiple specified keys in a single operation.",
        "MGET key [key ...]",
    ),
    "mgettype": HelpEntry(
        "Retrieve the data types associated with multiple specified keys in a single operation.",
        "MGETTYPE key [key ...]",
    ),
    "mset": HelpEntry(
        "Set multiple key-value pairs in a single operation.",
        "MSET key value [key value ...]",
    ),
    "persist": HelpEntry(
        "Remove the expiration time associated with the specified key.", "PERSIST key"
    ),
    "pexpire": HelpEntry(
        "Set a time-to-live (TTL) for the specified key in milliseconds.",
        "PEXPIRE key milliseconds",
    ),
    "ping": HelpEntry(
        "Test the availability and responsiveness of the server.", "PING"
    ),
    "pttl": HelpEntry(
        "Return the remaining time-to-live (TTL) of the specified key in milliseconds.",
        "PTTL key",
    ),
    "rename": HelpEntry(
        "Rename an existing key to the specified destination key.", "RENAME key newkey"
    ),
    "serverinfo": HelpEntry(
        "Return general information about the server instance.", "SERVERINFO"
    ),
    "server_time": HelpEntry("Return the current server time.", "TIME"),
    "set": HelpEntry(
        "Assign the specified value to the specified key. Replace the existing value and expiration settings.",
        "SET key value",
    ),
    "setnx": HelpEntry(
        "Set the specified value only when the specified key does not already exist.",
        "SETNX key value",
    ),
    "settyped": HelpEntry(
        "Assign the specified value and an explicit data type to the specified key.",
        "SETTYPED key type value",
    ),
    "size": HelpEntry(
        "Return the total number of key-value pairs currently stored in the database.",
        "DBSIZE",
    ),
    "strlen": HelpEntry(
        "Return the length of the string value associated with the specified key.",
        "STRLEN key",
    ),
    "ttl": HelpEntry(
        "Return the remaining time-to-live (TTL) of the specified key in seconds.",
        "TTL key",
    ),
    "typeof": HelpEntry(
        "Return the data type associated with the specified key.", "TYPEOF key"
    ),
    "hset": HelpEntry(
        "Assign fields and values to a hash key.",
        "HSET key field value [field value ...]",
    ),
    "hget": HelpEntry("Retrieve a field of a hash key.", "HGET key field"),
    "hmget": HelpEntry(
        "Retrieve multiple fields of a hash key.", "HMGET key field [field ...]"
    ),
    "hgetall": HelpEntry("Retrieve fields and values of a hash key.", "HGETALL key"),
    "hdel": HelpEntry("Remove a field from a hash key.", "HDEL key field"),
    "hexists": HelpEntry("Return 1 if a field exists.", "HEXISTS key field"),
    "hkeys": HelpEntry("Retrieve all fields of a hash key.", "HKEYS key"),
    "hvals": HelpEntry("Retrieve all values of a hash key.", "HVALS key"),
    "hlen": HelpEntry("Retrieve the length of a hash key.", "HLEN key"),
    "hincrby": HelpEntry(
        "Increment a field of a hash key by an amount.", "HINCRBY key field increment"
    ),
    "lpush": HelpEntry(
        "Append values to the beginning of a list.", "LPUSH key value [value ...]"
    ),
    "rpush": HelpEntry(
        "Append values to the end of a list.", "RPUSH key value [value ...]"
    ),
    "lpop": HelpEntry("Remove and return the first value of a list.", "LPOP key"),
    "rpop": HelpEntry("Remove and return the last value of a list.", "RPOP key"),
    "lgetall": HelpEntry("Retrieve all values of a list.", "LGETALL key"),
    "lrange": HelpEntry("Retrieve sliced segments of a list.", "LRANGE key start stop"),
    "llen": HelpEntry("Retrieve the length of a list.", "LLEN key"),
    "lindex": HelpEntry("Retrieve a value by list index.", "LINDEX key index"),
    "lset": HelpEntry("Insert a value at a list index.", "LSET key index value"),
    "lrem": HelpEntry("Remove matching values from a list.", "LREM key count value"),
    "ltrim": HelpEntry("Keep only the sliced part of a list.", "LTRIM key start stop"),
    "shutdown": HelpEntry("Shutdown the server.", "SHUTDOWN"),
}


def format_table(
    rows: list[tuple[str, str]],
    *,
    indent: str = "",
    gap: int = 3,
) -> str:
    terminal_width = get_terminal_size().columns

    key_width = max(
        (len(key) for key, _ in rows),
        default=0,
    )

    doc_width = max(terminal_width - len(indent) - key_width - gap, 10)

    output = []

    for key, doc in rows:
        lines = wrap(doc, width=doc_width) or [""]
        if style.USE_COLOR:
            skey = (
                f"{style.BOLD}{color.CYAN_FG}"
                f"{key:<{key_width}}"
                f"{style.RESET}"
            )
        else:
            skey = f"{key:<{key_width}}"

        output.append(f"{indent}{skey}{' ' * gap}{lines[0]}")

        for index, line in enumerate(lines[1:]):
            suffix = "\n" if index == len(lines) - 2 else ""
            extra = f"{indent}{'':<{key_width}}{' ' * gap}{line}{suffix}"
            # NOTE: query-0001: Why the hell does this works?
            if extra.strip():
                output.append(extra)

    return "\n".join(output)


def query(key: str):
    key = key.strip().lower()
    if key == "all":
        return helpdesk.items()
    entry = helpdesk.get(key)
    if entry is not None:
        return entry
    for candidate in helpdesk.values():
        if key in candidate.alias:
            return candidate
    return ""


def print_query(key: str):
    x = query(key)
    if not x:
        print(f"Command {key!r} not found")
        return
    if isinstance(x, HelpEntry):
        syntax = x.syntax if x.syntax != "<unavailable>" else key.upper()
        rows = [(syntax, x.docstring())]
    else:
        rows = [
            (
                v.syntax if v.syntax != "<unavailable>" else k.upper(),
                v.docstring(),
            )
            for k, v in x
        ]

    print(format_table(rows))
