from os.path import realpath
from sys import path

path.insert(0, realpath(__file__ + "/../../"))
from keevee.client.connection import Connection

HOST = "127.0.0.1"
PORT = 6371

db = Connection(HOST, PORT)

def test_set():
    assert db.set("name", "Rimu Aerisya") is not None

def test_get():
    db.set("name", "Rimu Aerisya")
    assert db.get("name") == 'Rimu Aerisya'

def test_delete():
    db.set("name", 'Rimu Aerisya')
    assert db.delete("name") is True

def test_exists():
    db.set('name', "Rimu Aerisya")
    assert db.exists("name") is True

def test_keys():
    db.set('name', "Rimu Aerisya")
    db.set("level", 100)
    db.set("rank", "T0")
    assert db.keys() == ['name', 'level', 'rank']

def test_typeof():
    db.set('name', "Rimu Aerisya")
    assert db.typeof('name') == "string"