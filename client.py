from contextlib import suppress
from datetime import datetime
from time import perf_counter, sleep, time

from keevee.client.connection import Connection
from keevee.error import KeeveeError

HOST = "127.0.0.1"
PORT = 6371


def test_server(db: Connection) -> None:
    print("Server info:", db.execute("SERVERINFO"))


def test_basic_values(db: Connection) -> None:
    db.set("name", "Rimu Aerisya")
    db.set("rank", "T0")
    db.set("level", 100)
    db.set("something", b"123\x03\x93")
    db.set("broken:1", "haha")

    db.mset(("data:1", "T0"), ("data:2", "T1"))


def test_conditional_and_replace(db: Connection) -> None:
    db.setnx("data:3", "2")
    if db.setnx("data:3", "3") is False:
        print("SETNX data:3: key already exists")

    print("GETSET rank:", db.getset("rank", "T1"))
    print("GETSET data:4:", db.getset("data:4", "999"))


def test_numeric_and_string_operations(db: Connection) -> None:
    db.incr("level")
    db.decr("level")
    db.incrby("level", 20)
    db.decrby("level", 5)
    db.append("rank", ".5")

    print("name:", db.get("name"))
    print("name length:", db.strlen("name"))
    print("something:", db.get("something"))


def test_key_operations(db: Connection) -> None:
    db.rename("data:4", "unused")

    print("keys:", db.keys())
    print("database size:", db.size())
    print("name exists:", db.exists("name"))
    print("name type:", db.typeof("name"))

    db.delete("rank")
    db.delete("unused")


def test_typed_values(db: Connection) -> None:
    db.settyped("rank", "float", "3.1")

    keys = ("name", "rank", "level", "something", "broken:1")
    print("database size:", db.size())
    print("values:", db.mget(*keys))
    print("types:", db.mgettype(*keys))


def test_expiration(db: Connection) -> None:
    db.set("data:e5", "valid for 2 seconds")
    db.expire("data:e5", 2)
    assert db.get("data:e5")
    sleep(2)
    with suppress(KeeveeError):
        db.get("data:e5")


def test_expiration_stage2(db: Connection):
    db.set("data:5", "valid for 250ms")
    db.pexpire("data:5", 250)
    assert db.get("data:5")
    sleep(0.25)
    with suppress(KeeveeError):
        db.get("data:5")


def test_expiration_stage3(db: Connection):
    db.set("data:5", "valid for <this time>")
    timed = time() + 2
    db.expireat("data:5", timed)
    assert db.get("data:5")
    sleep(2)
    with suppress(KeeveeError):
        db.get("data:5")


def test_ttl(db: Connection):
    db.set("data:6", "valid for 3 hours")
    db.expire("data:6", 3600 * 3)
    timer = datetime.fromtimestamp(db.ttl("data:6"))
    timerms = db.pttl("data:6")
    print(f"TTL: {timer.isoformat()}")
    print(f"PTT: {timerms}")
    db.persist("data:6")
    print(f"Persistent: ", db.ttl("data:6"))
    db.expire("data:6", 3600 * 3)


def test_diagnostics(db: Connection):
    print(db.info())
    print(db.info("keyspace"))
    print(db.clientid())
    print(db.client_list())


def test_ping(db: Connection) -> None:
    start = perf_counter()
    response = db.ping()
    client_end = perf_counter()
    server_end = float(response.split("!")[1])

    print(
        f"Performance timing: {server_end - start:.6f}s (server) | "
        f"{client_end - start:.6f}s (client)"
    )


def test_hashes(db: Connection):
    db.hset("user", "name", "Rimu Aerisya")
    db.hset("user", "level", 100)
    db.hset("user", "rank", "T0")
    db.hset("user", "score", 95.150)
    db.hset("user", "id", b"\r\n")
    print("Name:", db.hget("user", "name"))
    print("Name & Level:", db.hmget("user", "name", "level"))
    print("Rank in user?", db.hexists("user", "rank"))
    print("user", db.hgetall("user"))


def main() -> None:
    db = Connection(HOST, PORT)
    try:
        test_server(db)
        test_basic_values(db)
        test_conditional_and_replace(db)
        test_numeric_and_string_operations(db)
        test_key_operations(db)
        test_typed_values(db)
        # test_expiration(db)
        # test_expiration_stage2(db)
        # test_expiration_stage3(db)
        test_hashes(db)
        test_ttl(db)
        test_ping(db)
        test_diagnostics(db)
        db.clear()
    finally:
        db.close()


if __name__ == "__main__":
    main()
