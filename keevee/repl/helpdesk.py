from shutil import get_terminal_size
from textwrap import wrap
from typing import NamedTuple


class HelpEntry(NamedTuple):
    doc: str
    alias: tuple[str, ...] = ()


LINE_BREAK = "\n\t\t\t"

helpdesk: dict[str, HelpEntry] = {
    "append": HelpEntry(
        "Append the specified value to the end of the string stored at the specified key.  Create the key if it does not exist."
    ),
    "clear": HelpEntry(
        "Remove all stored values in the database.",
        ("dbflush",),
    ),
    "client list": HelpEntry(
        "Return a list of all currently connected clients. Include the connection identifier and relevant connection information for each client."
    ),
    "client id": HelpEntry(
        "Return the unique identifier assigned to the current client connection."
    ),
    "close": HelpEntry(
        "Close the current client connection and release its associated resources."
    ),
    "decr": HelpEntry(
        "Decrement the integer value stored at the specified key by one."
    ),
    "decrby": HelpEntry(
        "Decrement the integer value stored at the specified key by the specified decrement amount."
    ),
    "delete": HelpEntry(
        "Remove one or more specified keys and their associated values from the database. Return the number of keys successfully removed."
    ),
    "exists": HelpEntry(
        "Determine whether one or more specified keys exist in the database. Return the number of specified keys that currently exist."
    ),
    "expire": HelpEntry(
        "Set a time-to-live (TTL) for the specified key in seconds. Automatically remove the key when its expiration time is reached."
    ),
    "expireat": HelpEntry(
        "Set an absolute expiration time for the specified key using a Unix timestamp in seconds. Automatically remove the key when the specified time is reached."
    ),
    "get": HelpEntry("Retrieve the value associated with the specified key."),
    "getset": HelpEntry(
        "Retrieve the current value associated with the specified key and replace it with a new value. Return the previous value, or a null response if the key does not exist."
    ),
    "incr": HelpEntry(
        "Increment the integer value stored at the specified key by one."
    ),
    "incrby": HelpEntry(
        "Increment the integer value stored at the specified key by the specified increment amount."
    ),
    "info": HelpEntry(
        "Return diagnostic information and statistics about the server. Support an optional information section to restrict the returned information to a specific category."
    ),
    "keys": HelpEntry("Return the names of all keys."),
    "mget": HelpEntry(
        "Retrieve the values associated with multiple specified keys in a single operation. Preserve the order of the requested keys and return a null response for each missing key."
    ),
    "mgettype": HelpEntry(
        "Retrieve the data types associated with multiple specified keys in a single operation. Preserve the order of the requested keys and return a null response for each missing key."
    ),
    "mset": HelpEntry(
        "Set multiple key-value pairs in a single operation. Replace existing values associated with the specified keys."
    ),
    "persist": HelpEntry(
        "Remove the expiration time associated with the specified key."
    ),
    "pexpire": HelpEntry(
        "Set a time-to-live (TTL) for the specified key in milliseconds. Automatically remove the key when its expiration time is reached."
    ),
    "ping": HelpEntry(
        "Test the availability and responsiveness of the server. Return a successful response when the server is reachable."
    ),
    "pttl": HelpEntry(
        "Return the remaining time-to-live (TTL) of the specified key in milliseconds. Return the appropriate status value when the key does not exist or has no expiration."
    ),
    "rename": HelpEntry(
        "Rename an existing key to the specified destination key. Replace the destination key if it already exists."
    ),
    "serverinfo": HelpEntry(
        "Return general information about the server instance. Include server identification, version, runtime, and other relevant operational details."
    ),
    "server_time": HelpEntry(
        "Return the current server time. Provide the timestamp using the server's supported time representation."
    ),
    "set": HelpEntry(
        "Assign the specified value to the specified key. Replace the existing value and expiration settings associated with the key."
    ),
    "setnx": HelpEntry(
        "Set the specified value only when the specified key does not already exist. Return a status indicating whether the assignment was successful."
    ),
    "settyped": HelpEntry(
        "Assign the specified value and an explicit data type to the specified key. Replace the existing value and its associated type when the key already exists."
    ),
    "size": HelpEntry(
        "Return the total number of key-value pairs currently stored in the database. Exclude expired keys from the reported count."
    ),
    "strlen": HelpEntry(
        "Return the length of the string value associated with the specified key. Return zero when the key does not exist."
    ),
    "ttl": HelpEntry(
        "Return the remaining time-to-live (TTL) of the specified key in seconds. Return the appropriate status value when the key does not exist or has no expiration."
    ),
    "typeof": HelpEntry(
        "Return the data type associated with the specified key. Return a null response when the key does not exist."
    ),
    "hset": HelpEntry(
        "Assign fields and the values to a hash key. Return an error when the key is not a hash."
    ),
    "hget": HelpEntry(""),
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

        output.append(f"{indent}{key:<{key_width}}{' ' * gap}{lines[0]}")

        for line in lines[1:]:
            output.append(f"{indent}{'':<{key_width}}{' ' * gap}{line}")
            # NOTE: query-0001: Why the hell does this works?
            output.append(output.pop() + "\n")

    return "\n".join(output)


def query(key: str):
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
        rows = [(key, x.doc)]
    else:
        rows = [(k, v.doc) for k, v in x]

    print(format_table(rows))
