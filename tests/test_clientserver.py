from contextlib import suppress
from os.path import realpath
from random import sample
from string import ascii_letters
from sys import path
from time import perf_counter, sleep, time
from typing import Any, Sequence

import pytest

path.insert(0, realpath(__file__ + "/../../"))
from keevee.client.connection import Connection
from keevee.error import KeeveeError

HOST = "127.0.0.1"
PORT = 6371


def within_sequence(data: Sequence[Any], testcase: Sequence[Any]) -> bool:
    return all(x in testcase for x in data)


def unzip(seq: Sequence[tuple[Any, ...]]) -> tuple[Any, ...]:
    a = []
    for s in seq:
        a.extend(s)
    return tuple(a)


@pytest.fixture
def db():
    connection = Connection(HOST, PORT)
    connection.clear()
    yield connection
    connection.clear()
    connection.close()


def test_set(db: Connection):
    db.set("name", "Rimu Aerisya")
    assert db.get("name") == "Rimu Aerisya"


def test_get(db: Connection):
    db.set("name", "Rimu Aerisya")
    assert db.get("name") == "Rimu Aerisya"


def test_delete(db: Connection):
    db.set("name", "Rimu Aerisya")
    assert db.delete("name") is True


def test_exists(db: Connection):
    db.set("name", "Rimu Aerisya")
    assert db.exists("name") is True


def test_keys(db: Connection):
    db.set("name", "Rimu Aerisya")
    db.set("level", 100)
    db.set("rank", "T0")
    assert within_sequence(db.keys(), ("name", "rank", "level"))


def test_typeof(db: Connection):
    db.set("name", "Rimu Aerisya")
    assert db.typeof("name") == "string"


def test_server(db: Connection):
    response = db.server_info()
    assert "127.0.0.1" in response


def test_basic_values(db: Connection):
    db.set("name", "Rimu Aerisya")
    db.set("rank", "T0")
    db.set("level", 100)
    db.set("something", b"123\x03\x93")
    db.set("broken:1", "haha")
    db.mset(("data:1", "T0"), ("data:2", "T1"))

    assert db.get("name") == "Rimu Aerisya"
    assert db.get("rank") == "T0"
    assert db.get("level") == 100
    assert db.get("something") == b"123\x03\x93"


def test_conditional_and_replace(db: Connection):
    assert db.setnx("data:3", "2") is True
    assert db.setnx("data:3", "3") is False
    assert db.get("data:3") == 2

    db.set("rank", "T0")
    assert db.getset("rank", "T1") == "T0"
    assert db.get("rank") == "T1"
    assert db.getset("data:4", "999") is None


def test_numeric_and_string_operations(db: Connection):
    db.set("name", "Rimu Aerisya")
    db.set("rank", "T0")
    db.set("level", 100)
    db.set("something", b"123\x03\x93")

    db.incr("level")
    db.decr("level")
    db.incrby("level", 20)
    db.decrby("level", 5)
    db.append("rank", ".5")

    assert db.get("name") == "Rimu Aerisya"
    assert db.strlen("name") == 12
    assert db.get("rank") == "T0.5"
    assert db.get("level") == 115
    assert db.get("something") == b"123\x03\x93"


def test_key_operations(db: Connection):
    for name, value in (
        ("name", "Rimu Aerisya"),
        ("rank", "T0"),
        ("level", 100),
        ("something", b"123\x03\x93"),
        ("broken:1", "haha"),
        ("data:1", "T0"),
        ("data:2", "T1"),
        ("data:3", "2"),
        ("data:4", "999"),
    ):
        db.set(name, value)

    db.rename("data:4", "unused")
    assert within_sequence(
        db.keys(),
        (
            "name",
            "rank",
            "level",
            "something",
            "broken:1",
            "data:1",
            "data:2",
            "data:3",
            "unused",
        ),
    )
    assert db.size() == 9
    assert db.exists("name") is True
    assert db.typeof("name") == "string"

    assert db.delete("rank") is True
    assert db.delete("unused") is True
    assert db.size() == 7


def test_typed_values(db: Connection):
    db.set("name", "Rimu Aerisya")
    db.set("level", 100)
    db.set("something", b"123\x03\x93")
    db.set("broken:1", "haha")
    db.settyped("rank", "float", "3.1")

    keys = ("name", "rank", "level", "something", "broken:1")
    assert db.mget(*keys) == ["Rimu Aerisya", 3.1, 100, b"123\x03\x93", "haha"]
    assert db.mgettype(*keys) == ["string", "float", "integer", "blob", "string"]


@pytest.mark.skip("Skipped for stalling")
def test_expiration(db: Connection):
    db.set("data:e5", "valid for 2 seconds")
    db.expire("data:e5", 2)
    assert db.get("data:e5") == "valid for 2 seconds"
    sleep(2)
    with suppress(KeeveeError):
        db.get("data:e5")
    assert not db.exists("data:e5")


@pytest.mark.skip("Skipped for stalling")
def test_expiration_stage2(db: Connection):
    db.set("data:5", "valid for 250ms")
    db.pexpire("data:5", 250)
    assert db.get("data:5") == "valid for 250ms"
    sleep(0.25)
    with suppress(KeeveeError):
        db.get("data:5")
    assert not db.exists("data:5")


@pytest.mark.skip("Skipped for stalling")
def test_expiration_stage3(db: Connection):
    db.set("data:5", "valid for <this time>")
    timed = time() + 2
    db.expireat("data:5", timed)
    assert db.get("data:5") == "valid for <this time>"
    sleep(2)
    with suppress(KeeveeError):
        db.get("data:5")
    assert not db.exists("data:5")


def test_ttl(db: Connection):
    db.set("data:6", "valid for 3 hours")
    db.expire("data:6", 3600 * 3)
    assert 0 < db.ttl("data:6") <= 3600 * 3
    assert 0 < db.pttl("data:6") <= 3600 * 3000

    assert db.persist("data:6") == "set"
    assert db.ttl("data:6") == -1
    assert db.pttl("data:6") == -1


def test_diagnostics(db: Connection):
    assert "keevee_version" in db.info()
    assert "Keyspace" in db.info("keyspace")
    assert isinstance(db.clientid(), int)
    assert db.client_list()


def test_ping(db: Connection):
    start = perf_counter()
    response = db.ping()
    client_end = perf_counter()

    assert "!" in response
    server_end = float(response.split("!")[1])
    assert server_end >= start
    assert client_end >= start


def test_hashes(db: Connection):
    db.hset("user", "name", "Rimu Aerisya")
    db.hset("user", "level", 100)
    db.hset("user", "rank", "T0")
    db.hset("user", "score", 95.150)
    db.hset("user", "id", b"\r\n")

    assert db.hget("user", "name") == "Rimu Aerisya"
    assert db.hmget("user", "name", "level") == ["Rimu Aerisya", 100]
    assert db.hexists("user", "rank") is True
    assert db.hgetall("user") == {
        "name": "Rimu Aerisya",
        "level": 100,
        "rank": "T0",
        "score": 95.15,
        "id": b"\r\n",
    }


def test_lists(db: Connection):
    assert db.lpush("onlines", "Rimu", "Eve", "Cyrene")
    assert db.rpush("onlines", "Lilith", "Nihilux")

    assert db.lpop("onlines") == "Cyrene"
    assert db.rpop("onlines") == "Rimu"

    assert db.lrange("onlines", 0, 2) == ("Eve", "Lilith")
    assert db.llen("onlines") == 3
    assert db.lindex("onlines", 1) == "Lilith"
    assert db.lset("onlines", 0, "Stelle")
    assert db.lindex("onlines", 0) == "Stelle"

    db.rpush("list0", 1, 2, 3, 4, 5, 5, 5)
    assert db.lrem("list0", 2, 5)
    assert 5 in db.lgetall("list0")

    db.rpush("list1", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
    assert db.ltrim("list1", 2, 8)
    assert db.lgetall("list1") == (3, 4, 5, 6, 7, 8)


def test_sets(db: Connection):
    db.sadd("onlines", "Rimu", "Cyrene", "Lilith")
    db.sadd("offlines", "Rimu", "Nihilux", "Stelle", "Phainon")
    assert within_sequence(
        db.sunion("onlines", "offlines"),
        (
            "Rimu",
            "Stelle",
            "Lilith",
            "Cyrene",
            "Phainon",
            "Nihilux",
        ),
    )
    assert db.sinter("onlines", "offlines") == ("Rimu",)
    assert within_sequence(db.sdiff("onlines", "offlines"), ("Cyrene", "Lilith"))


def test_sortedsets(db: Connection):
    db.zadd("leaderboard", 100.0, "Rimu", 95.0, "Cyrene", 0.0, "Kaila")
    db.zrem("leaderboard", "Kaila")
    assert db.zscore("leaderboard", "Cyrene") == 95.0
    assert db.zrank("leaderboard") == ("Cyrene", "Rimu")
    assert db.zrevrank("leaderboard") == ("Rimu", "Cyrene")

    db.zadd("localleader", 100.0, "Rimu", 95.5, "Cyrene", 97.2, "Nihilux")
    assert db.zrange("localleader", 0, 2) == ("Cyrene", "Nihilux")
    assert db.zrevrange("localleader", 0, 2) == ("Rimu", "Nihilux")
    assert db.zlen("leaderboard") == 2
    assert db.zlen("localleader") == 3
    assert db.zcount("localleader", 96, 100) == 2
    assert db.zrangebyscore("localleader", 96, 100) == ("Rimu", "Nihilux")
    db.zincrby("leaderboard", 20.0, "Rimu")
    assert db.zscore("leaderboard", "Rimu") == 120.0

    base = [(i, "".join(sample(ascii_letters, 5))) for i in range(100)]
    db.zadd("x", *unzip(base))
    db.zremrangebyrank("x", 0, 5)
    assert db.zlen("x") == 95
