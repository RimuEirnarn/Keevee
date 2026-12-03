from dataclasses import dataclass


@dataclass(frozen=True)
class BlobLength:
    length: int

@dataclass(frozen=True)
class Blob:
    data: bytes