from sys import path
from os.path import realpath

path.insert(0, realpath(__file__ + "/../../"))

from keevee.parser import execute
from keevee.store import store

def test_set():
    execute("SET name 'Rimu Aerisya'")
    assert store.get("name") == "Rimu Aerisya"

def test_get():
    execute("SET name 'Rimu Aerisya'")
    assert execute("GET name") == "Rimu Aerisya"

def test_delete():
    execute("SET name 'Rimu Aerisya'")
    assert execute("DELETE name") is not False

def test_clear():
    execute("SET name 'Rimu Aerisya'")
    execute("CLEAR")
    assert execute("DBSIZE") == 0

def test_exists():
    execute("SET name 'Rimu Aerisya'")
    assert execute("EXISTS name") is True

def test_keys():
    execute("CLEAR")
    execute("SET name 'Rimu Aerisya'")
    assert execute("KEYS") == ("name",)