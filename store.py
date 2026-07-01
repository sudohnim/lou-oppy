import threading
from typing import Any, Dict
import time

class KVStore:
    def __init__(self):
        self.store: Dict[str, (Any, float)] = {}
        self.lock = threading.Lock()
        self.time = time.time

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        with self.lock:
            if ttl is not None:
                expire_time = self.time() + ttl
            else:
                expire_time = 0
            self.store[key] = (value, expire_time)

    def get(self, key: str) -> Any | None:
        with self.lock:
            value, expire_time = self.store.get(key, (None, 0))
            if expire_time > self.time():
                return value
            else:
                del self.store[key]
                return None

    def delete(self, key: str) -> bool:
        with self.lock:
            if key in self.store:
                del self.store[key]
                return True
            return False

    def keys(self) -> list[str]:
        with self.lock:
            return [key for key, (val, exp) in self.store.items() if exp > self.time()]

    def cleanup(self) -> int:
        with self.lock:
            current_time = self.time()
            expired_keys = [key for key, (_, exp) in self.store.items() if exp <= current_time]
            for key in expired_keys:
                del self.store[key]
            return len(expired_keys)

    def __len__(self) -> int:
        with self.lock:
            current_time = self.time()
            non_expired_count = sum(1 for _, (val, exp) in self.store.items() if exp > current_time)
            return non_expired_count