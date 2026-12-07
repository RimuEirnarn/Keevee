# Keevee - A yet another In-Memory KV Database

Keevee is a Redis-inspired in-memory key-value database. Not exactly 1:1 replica of Redis, though.

This is a hobby project. Use wisely.

## Installing

For now, you can clone this repository

### Using (Server)

Once cloned, you can run `server.py`

### Using (Client)

You can test it via running `client.py` or if you want to directly interact with it, try the repl `repl.py`

#### REPL Example

```
set counter 0
incr counter # increment the counter by 1
get counter # return the current value of the counter
```

## License

PolyForm noncommercial license 1.0.0
