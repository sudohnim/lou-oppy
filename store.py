import threading
import time
from typing import Any


class KVStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._store: dict = {}

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        with self._lock:
            expire = time.time() + ttl if ttl is not None else None
            self._store[key] = {"value": value, "expire": expire}

    def get(self, key: str) -> Any | None:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            if entry["expire"] is not None and time.time() > entry["expire"]:
                return None
            return entry["value"]

    def delete(self, key: str) -> bool:
        with self._lock:
            if key in self._store:
                del self._store[key]
                return True
            return False

    def keys(self) -> list[str]:
        with self._lock:
            now = time.time()
            return [k for k, v in self._store.items()
                    if v["expire"] is None or v["expire"] > now]

    def cleanup(self) -> int:
        with self._lock:
            now = time.time()
            expired = [k for k, v in self._store.items()
                       if v["expire"] is not None and v["expire"] <= now]
            for k in expired:
                del self._store[k]
            return len(expired)

    def __len__(self) -> int:
        with self._lock:
            now = time.time()
            return sum(1 for v in self._store.values()
                       if v["expire"] is None or v["expire"] > now)
