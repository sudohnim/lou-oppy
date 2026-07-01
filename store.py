import threading
from typing import Any, Optional

class KVStore:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        with self.lock:
            now = time.time()
            if ttl is not None:
                expiry = now + ttl
            else:
                expiry = None
            self.data[key] = (value, expiry)

    def get(self, key: str) -> Any | None:
        with self.lock:
            entry = self.data.get(key)
            if entry is None:
                return None
            value, expiry = entry
            now = time.time()
            if expiry is not None and now > expiry:
                del self.data[key]
                return None
            return value

    def delete(self, key: str) -> bool:
        with self.lock:
            if key in self.data:
                del self.data[key]
                return True
            else:
                return False

    def keys(self) -> list[str]:
        with self.lock:
            now = time.time()
            return [k for k, (_, expiry) in self.data.items() if expiry is None or now <= expiry]

    def cleanup(self) -> int:
        with self.lock:
            now = time.time()
            expired_keys = [k for k, (_, expiry) in self.data.items() if expiry is not None and now > expiry]
            for key in expired_keys:
                del self.data[key]
            return len(expired_keys)

    def __len__(self) -> int:
        with self.lock:
            now = time.time()
            return sum(1 for _, (value, expiry) in self.data.items() if expiry is None or now <= expiry)