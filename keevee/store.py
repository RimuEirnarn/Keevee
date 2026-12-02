class KVStore:
    def __init__(self) -> None:
        self._data = {}

    def set(self, key: str, value: str):
        self._data[key] = value
    
    def get(self, key: str):
        return self._data.get(key)

    def delete(self, key: str):
        return self._data.pop(key, None) is not None
    
    def exists(self, key: str):
        return key in self._data

    def clear(self):
        self._data.clear()

    def size(self):
        return len(self._data)

    def keys(self):
        return tuple(self._data.keys())

store = KVStore()