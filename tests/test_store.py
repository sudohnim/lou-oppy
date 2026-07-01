# store.py
import threading
from typing import Any, Dict
import time

class KVStore:
    def __init__(self):
        self.store: Dict[str, (Any, float)] = {}
        self.lock = threading.Lock()

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        with self.lock:
            if ttl is not None:
                expire_time = time.time() + ttl
            else:
                expire_time = 0
            self.store[key] = (value, expire_time)

    def get(self, key: str) -> Any | None:
        with self.lock:
            value, expire_time = self.store.get(key, (None, 0))
            if expire_time > time.time():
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
            current_time = time.time()
            valid_keys = [k for k, (_, expire_time) in self.store.items() if expire_time <= 0 or expire_time > current_time]
            return valid_keys

    def cleanup(self) -> int:
        with self.lock:
            expired_count = 0
            current_time = time.time()
            for key, (_, expire_time) in self.store.items():
                if expire_time < current_time:
                    del self.store[key]
                    expired_count += 1
            return expired_count

    def __len__(self) -> int:
        with self.lock:
            current_time = time.time()
            non_expired_keys_count = sum(1 for _, (_, expire_time) in self.store.items() if expire_time <= 0 or expire_time > current_time)
            return non_expired_keys_count