from typing import Literal

type NonHashableKind = Literal["blob", "none"]
type HashableKind = Literal["string", "integer", "float"]
type DefaultKind = HashableKind | NonHashableKind
type AdvKind = Literal["hash", "list", "set", "sortedset"]
type AllKind = DefaultKind | AdvKind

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

STRING: HashableKind = "string"
BLOB: NonHashableKind = "blob"
INTEGER: HashableKind = "integer"
FLOAT: HashableKind = "float"
NONE: NonHashableKind = "none"
HASH: AdvKind = "hash"
LIST: AdvKind = "list"
SET: AdvKind = "set"
SORTEDSET: AdvKind = "sortedset"
