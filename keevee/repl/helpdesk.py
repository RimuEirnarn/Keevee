helpdesk = {
    "append": "Append the specified value to the end of the string stored at the specified key. Create the key if it does not exist.",
    "clear": "Remove all stored key-value pairs from the database. Leave the database instance operational and available for subsequent commands.",
    "client list": "Return a list of all currently connected clients. Include the connection identifier and relevant connection information for each client.",
    "client id": "Return the unique identifier assigned to the current client connection. The identifier shall remain consistent for the lifetime of the connection.",
    "close": "Close the current client connection and release its associated resources. The operation shall terminate further communication through the connection.",
    "decr": "Decrement the integer value stored at the specified key by one. Treat a missing key as having an initial value of zero.",
    "decrby": "Decrement the integer value stored at the specified key by the specified decrement amount. Treat a missing key as having an initial value of zero.",
    "delete": "Remove one or more specified keys and their associated values from the database. Return the number of keys successfully removed.",
    "execute": "Execute the specified command and its arguments against the connected server. Return the result produced by the command handler.",
    "exists": "Determine whether one or more specified keys exist in the database. Return the number of specified keys that currently exist.",
    "expire": "Set a time-to-live (TTL) for the specified key in seconds. Automatically remove the key when its expiration time is reached.",
    "expireat": "Set an absolute expiration time for the specified key using a Unix timestamp in seconds. Automatically remove the key when the specified time is reached.",
    "get": "Retrieve the value associated with the specified key. Return a null response if the key does not exist.",
    "getset": "Retrieve the current value associated with the specified key and replace it with a new value. Return the previous value, or a null response if the key does not exist.",
    "incr": "Increment the integer value stored at the specified key by one. Treat a missing key as having an initial value of zero.",
    "incrby": "Increment the integer value stored at the specified key by the specified increment amount. Treat a missing key as having an initial value of zero.",
    "info": "Return diagnostic information and statistics about the server. Support an optional information section to restrict the returned information to a specific category.",
    "keys": "Return the names of all keys matching the specified pattern. Apply the supported pattern-matching syntax when filtering the database keyspace.",
    "mget": "Retrieve the values associated with multiple specified keys in a single operation. Preserve the order of the requested keys and return a null response for each missing key.",
    "mgettype": "Retrieve the data types associated with multiple specified keys in a single operation. Preserve the order of the requested keys and return a null response for each missing key.",
    "mset": "Set multiple key-value pairs in a single operation. Replace existing values associated with the specified keys.",
    "persist": "Remove the expiration time associated with the specified key. Preserve the key and its value indefinitely unless another expiration is assigned.",
    "pexpire": "Set a time-to-live (TTL) for the specified key in milliseconds. Automatically remove the key when its expiration time is reached.",
    "ping": "Test the availability and responsiveness of the server. Return a successful response when the server is reachable.",
    "pttl": "Return the remaining time-to-live (TTL) of the specified key in milliseconds. Return the appropriate status value when the key does not exist or has no expiration.",
    "rename": "Rename an existing key to the specified destination key. Replace the destination key if it already exists.",
    "serverinfo": "Return general information about the server instance. Include server identification, version, runtime, and other relevant operational details.",
    "server_time": "Return the current server time. Provide the timestamp using the server's supported time representation.",
    "set": "Assign the specified value to the specified key. Replace the existing value and expiration settings associated with the key.",
    "setnx": "Set the specified value only when the specified key does not already exist. Return a status indicating whether the assignment was successful.",
    "settyped": "Assign the specified value and an explicit data type to the specified key. Replace the existing value and its associated type when the key already exists.",
    "size": "Return the total number of key-value pairs currently stored in the database. Exclude expired keys from the reported count.",
    "strlen": "Return the length of the string value associated with the specified key. Return zero when the key does not exist.",
    "ttl": "Return the remaining time-to-live (TTL) of the specified key in seconds. Return the appropriate status value when the key does not exist or has no expiration.",
    "typeof": "Return the data type associated with the specified key. Return a null response when the key does not exist.",
    "hset": "Assign the specific field of the key only when the specified key does not already exists.",
}


def query(key: str):
    if key == "all":
        return helpdesk.items()
    return helpdesk.get(key, "")


def print_query(key: str):
    x = query(key)
    if not x:
        print(f"Command {key!r} not found")
        return
    if isinstance(x, str):
        print(f"{key}\t\t{x}")
        return
    for k, v in x:
        print(f"{k}\t\t{v}")
