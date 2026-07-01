import pytest
from store import KVStore
from unittest.mock import patch

def test_get_missing_key():
    store = KVStore()
    assert store.get("nonexistent") is None

def test_delete_nonexistent_key():
    store = KVStore()
    assert not store.delete("nonexistent")

@patch('store.time.time', return_value=10)
def test_ttl_expiry(mock_time):
    store = KVStore()
    store.set('key', 'value', ttl=5)
    pytest.mock_sleep(6)  # Mock sleep to let entry expire

    assert store.get('key') is None
    assert len(store) == 0
    assert store.cleanup() == 1
    assert store.keys() == []

@patch('store.time.time', return_value=10)
def test_ttl_not_expired(mock_time):
    store = KVStore()
    now = time.time()
    store.set('key', 'value', ttl=5)

    assert store.get('key') == 'value'
    assert len(store) == 1
    assert 'key' in store.keys()

def test_cleanup():
    store = KVStore()
    store.set('key1', 'value1', ttl=1)
    store.set('key2', 'value2')
    
    pytest.mock_sleep(2)  # Allow key1 to expire

    assert store.cleanup() == 1
    assert len(store) == 1
    assert 'key2' in store.keys()

def test_concurrent_writes():
    store = KVStore()
    num_threads, num_keys_per_thread = 10, 100

    def worker(start):
        for i in range(start, start + num_keys_per_thread):
            key = f"thread-{start}-{i}"
            store.set(key, key)

    threads = []
    for i in range(num_threads):
        thread = threading.Thread(target=worker, args=(i,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    assert len(store) == num_threads * num_keys_per_thread
    for i in range(num_threads):
        for j in range(num_keys_per_thread):
            key = f"thread-{i}-{j}"
            assert store.get(key) == key

def test_overwrite():
    store = KVStore()
    store.set('key', 'value1')
    store.set('key', 'value2')

    assert store.get('key') == 'value2'
    assert len(store) == 1