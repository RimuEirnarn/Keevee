from sys import path
from os.path import realpath

import pytest


path.insert(0, realpath(__file__ + "/../../"))

from keevee.engine.parser import execute
from keevee.engine.store import store

@pytest.fixture(autouse=True)
def clean_store():
    execute("CLEAR")
    yield
    execute("CLEAR")

def test_set():
    execute("SET name 'Rimu Aerisya'")
    assert store.get("name").unwrap().value == "Rimu Aerisya"

def test_get():
    execute("SET name 'Rimu Aerisya'")
    assert execute("GET name").unwrap().value == "Rimu Aerisya"

def test_delete():
    execute("SET name 'Rimu Aerisya'")
    assert execute("DELETE name").unwrap() is True

def test_clear():
    execute("SET name 'Rimu Aerisya'")
    execute("CLEAR")
    assert execute("DBSIZE").unwrap() == 0

def test_exists():
    execute("SET name 'Rimu Aerisya'")
    assert execute("EXISTS name").unwrap() is True

def test_keys():
    execute("SET name 'Rimu Aerisya'")
    assert execute("KEYS").unwrap() == ("name",)

def test_typeof():
    execute("SET name 'Rimu Aerisya'")
    execute("SET rarity 5")
    execute("SET spd 192.52")
    
    assert store.get("name").unwrap().kind == "string"
    assert store.get("rarity").unwrap().kind == "integer"
    assert store.get("spd").unwrap().kind == "float"