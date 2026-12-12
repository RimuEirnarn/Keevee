from os.path import realpath
from sys import path
from typing import Any, Sequence

path.insert(0, realpath(__file__ + "/../../"))
from keevee.client.connection import Connection

HOST = "127.0.0.1"
PORT = 6371


def within_sequence(data: Sequence[Any], testcase: Sequence[Any]):
    return all(((lambda y: y in testcase)(x) for x in data))


db = Connection(HOST, PORT)


def test_set():
    db.set("name", "Rimu Aerisya")


def test_get():
    db.set("name", "Rimu Aerisya")
    assert db.get("name") == "Rimu Aerisya"


def test_delete():
    db.set("name", "Rimu Aerisya")
    assert db.delete("name") is True


def test_exists():
    db.set("name", "Rimu Aerisya")
    assert db.exists("name") is True


def test_keys():
    db.set("name", "Rimu Aerisya")
    db.set("level", 100)
    db.set("rank", "T0")
    assert within_sequence(db.keys(), ("name", "rank", "level"))


def test_typeof():
    db.set("name", "Rimu Aerisya")
    assert db.typeof("name") == "string"
