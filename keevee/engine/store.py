from threading import RLock
from time import time
from typing import overload

from keevee.engine.basic import Entry


class KVStore:
    def __init__(self) -> None:
        self._data: dict[str, Entry] = {}
        self._lock = RLock()

    def atomic(self):
        return self._lock

    def put(self, key: str, entry: Entry):
        self._data[key] = entry

    @overload
    def fetch(self, key: str) -> Entry | None: ...

    @overload
    def fetch[T](self, key: str, default: T) -> Entry | T: ...

    def fetch[T](self, key: str, default: T | None = None) -> Entry | T | None:
        return self._data.get(key, default)

    @overload
    def fetch_live(self, key: str) -> Entry | None: ...

    @overload
    def fetch_live[T](self, key: str, default: T) -> Entry | T: ...

    def fetch_live[T](self, key: str, default: T | None = None) -> Entry | T | None:
        current = time()
        data = self.fetch(key)
        if (
            isinstance(data, Entry)
            and data.expires_at is not None
            and current > data.expires_at
        ):
            del self[key]
            return data
        if isinstance(data, Entry):
            return data
        return default

    def keys(self):
        return self._data.keys()

    def remove(self, key: str) -> Entry | None:
        return self._data.pop(key, None)

    def contains(self, key: str) -> bool:
        return key in self._data

    def __contains__(self, item: str):
        return self.contains(item)

    def __getitem__(self, key: str):
        return self.fetch(key)

    def __setitem__(self, key: str, value: Entry):
        return self.put(key, value)

    def __delitem__(self, key: str):
        self.remove(key)

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(self._data)

    def clear(self):
        self._data.clear()


store = KVStore()
