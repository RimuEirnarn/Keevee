from typing import Literal

type DefaultKind = Literal["string", "blob", "integer", "float", "none"]
type AllKind = Literal[
    "string", "blob", "integer", "float", "none", "hash", "list", "set", "sortedset"
]
type HashableKind = Literal["string", "integer", "float"]
type AdvKidn = Literal["hash", "list", "set", "sortedset"]

ALL_KIND = (
    "string",
    "blob",
    "integer",
    "float",
    "none",
    "hash",
    "list",
    "set",
    "sortedset",
)
DEFAULT_KIND = ALL_KIND[:5]
HASHABLE_KIND = ("string", "integer", "float")
ADV_KIND = ALL_KIND[5:]

STRING = "string"
BLOB = "blob"
INTEGER = "integer"
FLOAT = "float"
NONE = "none"
HASH = "hash"
LIST = "list"
SET = "set"
SORTEDSET = "sortedset"
