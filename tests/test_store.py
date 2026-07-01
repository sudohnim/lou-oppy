import threading
from unittest.mock import patch

import pytest

from store import KVStore


def test_basic():
    store = KVStore()
    store.set("a", 1)
    assert store.get("a") == 1


def test_get_missing():
    store = KVStore()
    assert store.get("missing") is None


def test_delete_returns_false_missing():
    store = KVStore()
    assert store.delete("missing") is False


@patch("store.time.time", return_value=100.0)
def test_ttl_expiry(mock_time):
    store = KVStore()
    store.set("b", 2, ttl=1)
    assert store.get("b") == 2
    mock_time.return_value = 102.0
    assert store.get("b") is None


@patch("store.time.time", return_value=100.0)
def test_ttl_not_expired(mock_time):
    store = KVStore()
    store.set("c", 3, ttl=10)
    assert store.get("c") == 3


@patch("store.time.time", return_value=100.0)
def test_keys_excludes_expired(mock_time):
    store = KVStore()
    store.set("d", 4)
    store.set("e", 5, ttl=1)
    assert set(store.keys()) == {"d", "e"}
    mock_time.return_value = 102.0
    assert store.keys() == ["d"]


@patch("store.time.time", return_value=100.0)
def test_cleanup(mock_time):
    store = KVStore()
    store.set("f", 6, ttl=1)
    store.set("g", 7, ttl=1)
    store.set("h", 8)
    mock_time.return_value = 102.0
    assert store.cleanup() == 2
    assert len(store) == 1


@patch("store.time.time", return_value=100.0)
def test_len(mock_time):
    store = KVStore()
    store.set("i", 9)
    store.set("j", 10, ttl=1)
    assert len(store) == 2
    mock_time.return_value = 102.0
    assert len(store) == 1


def test_overwrite():
    store = KVStore()
    store.set("k", 1)
    store.set("k", 2)
    assert store.get("k") == 2


def test_concurrent_writes():
    store = KVStore()

    def writer(thread_id: int) -> None:
        for i in range(100):
            store.set(f"key_{thread_id}_{i}", thread_id * 100 + i)

    threads = [threading.Thread(target=writer, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(store) == 1000
