import threading
import time

class KVStore:
    def __init__(self):
        self.store = {}
        self.lock = threading.Lock()

    def set(self, key, value, ttl=None):
        with self.lock:
            now = time.time()
            if ttl is not None:
                expiry_time = now + ttl
                self.store[key] = (value, expiry_time)
            else:
                self.store[key] = (value, None)

    def get(self, key):
        with self.lock:
            entry = self.store.get(key)
            if entry:
                value, expiry_time = entry
                if expiry_time is not None and time.time() > expiry_time:
                    del self.store[key]
                    return None
                return value
            return None

    def delete(self, key):
        with self.lock:
            if key in self.store:
                del self.store[key]
                return True
            return False

    def keys(self):
        with self.lock:
            now = time.time()
            return [key for key, entry in self.store.items() if entry[1] is None or entry[1] > now]

    def cleanup(self):
        with self.lock:
            now = time.time()
            count = 0
            for key, (value, expiry_time) in list(self.store.items()):
                if expiry_time is not None and now > expiry_time:
                    del self.store[key]
                    count += 1
            return count

    def __len__(self):
        with self.lock:
            now = time.time()
            return sum(1 for entry in self.store.values() if entry[1] is None or entry[1] > now)