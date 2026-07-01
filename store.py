import threading

class KVStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.store = {}

    def set(self, key, value):
        with self.lock:
            self.store[key] = {'value': value}

    def get(self, key):
        with self.lock:
            return self.store.get(key, {}).get('value', None)

    def delete(self, key):
        with self.lock:
            if key in self.store:
                del self.store[key]
                return True
            else:
                return False

    def keys(self):
        with self.lock:
            current_time = time.time()
            return [k for k, v in self.store.items() if (v['expire'] is None or v['expire'] > current_time)]

    def cleanup(self):
        with self.lock:
            current_time = time.time()
            expired_keys = [k for k, v in self.store.items() if v['expire'] is not None and v['expire'] <= current_time]
            for key in expired_keys:
                del self.store[key]
            return len(expired_keys)

    def __len__(self):
        with self.lock:
            current_time = time.time()
            valid_entries = [k for k, v in self.store.items() if (v['expire'] is None or v['expire'] > current_time)]
            return len(valid_entries)