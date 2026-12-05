# TODO

## Data Operations

- [x] MSET `MSET key value ...`. Set multiple values.
- [ ] SETNX `SETNX key value`. Set a value only if the key doesn't exist.
- [ ] GETSET `GETSET key value`. Replace a value and return the previous value.
- [ ] APPEND `APPEND key value`. Append data to an existing string or blob.
- [ ] INCR `INCR key`. Increment an integer value by 1.
- [ ] DECR `DECR key`. Decrement an integer value by 1.
- [ ] INCRBY `INCRBY key amount`. Increment an integer value by the specified amount.
- [ ] DECRBY `DECRBY key amount`. Decrement an integer value by the specified amount.
- [ ] STRLEN `STRLEN key`. Return the length of a string or blob.

## Key Operations

- [ ] EXPIRE `EXPIRE key seconds`. Set the key's expiration time in seconds.
- [ ] PEXPIRE `PEXPIRE key ms`. Set the key's expiration time in milliseconds.
- [ ] EXPIREAT `EXPIREAT key <ts>`. Set the key's expiration to an absolute timestamp.
- [ ] TTL `TTL key`. Return the key's remaining time to live in seconds.
- [ ] PTTL `PTTL key`. Return the key's remaining time to live in milliseconds.
- [ ] PERSIST `PERSIST key`. Remove the key's expiration time.
- [ ] RENAME `RENAME key new`. Rename a key.

## Server Operations

- [ ] SAVE `SAVE`. Persist all database data.
- [ ] BGSAVE `BGSAVE`. Persist all database data, saving them in background.
- [ ] CLIENT, `CLIENT ID` and `CLIENT LIST`, retrieve the client's connection ID, and all connection lists.
- [ ] TIME `TIME`. Return the server's time.
- [ ] INFO `INFO [section]`. Return server information based on the section.
- [ ] SHUTDOWN `SHUTDOWN`. Gracefully shut down the database server.

## Server

- [x] Make the server concurrent
