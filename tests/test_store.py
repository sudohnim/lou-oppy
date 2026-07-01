import pytest
from unittest.mock import patch
from store import KVStore

# Test basic set/get functionality
def test_basic():
    store = KVStore()
    store.set("a", 1)
    assert store.get("a") == 1

# Test TTL expiry
@patch('store.KVStore.time', return_value=0.5)
def test_ttl_expiry(mock_time):
    store = KVStore()
    store.set("b", 2, ttl=0.3)
    
    # TTL should expire after 0.3 seconds
    assert store.get("b") == 2
    
    # Move time forward to simulate passage of time
    mock_time.return_value = 1.0
    assert store.get("b") is None

# Test delete functionality
def test_delete():
    store = KVStore()
    store.set("c", 3)
    deleted = store.delete("c")
    assert deleted == True
    assert store.get("c") is None

# Test keys method
def test_keys():
    store = KVStore()
    store.set("d", 4)
    store.set("e", 5, ttl=1)
    
    assert store.keys() == ["d"]
    
    # Move time forward to simulate passage of time and TTL expiry
    def mock_time():
        return 2.0
    
    with patch('store.KVStore.time', new=mock_time):
        assert store.keys() == []

# Test cleanup method
def test_cleanup():
    store = KVStore()
    store.set("f", 6, ttl=1)
    store.set("g", 7, ttl=1)
    
    # Move time forward to simulate passage of time and TTL expiry
    def mock_time():
        return 2.0
    
    with patch('store.KVStore.time', new=mock_time):
        cleaned = store.cleanup()
        assert cleaned == 2
        assert len(store) == 0

# Test concurrent writes
def test_concurrent_writes(tmp_path):
    store = KVStore()
    
    def writer(key, value):
        for _ in range(10):
            store.set(key, value)
    
    threads = []
    for i in range(10):
        thread = threading.Thread(target=writer, args=(f"key{i}", i))
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    assert len(store) == 10