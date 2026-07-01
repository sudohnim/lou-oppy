import unittest
from unittest.mock import patch
from store import KVStore

class TestKVStore(unittest.TestCase):
    def setUp(self):
        self.store = KVStore()

    @patch('store.time.time', return_value=0)
    def test_basic_set_get_delete(self, mock_time):
        self.store.set("a", 1)
        self.assertEqual(self.store.get("a"), 1)
        self.assertTrue(self.store.delete("a"))
        self.assertIsNone(self.store.get("a"))

    def test_missing_key_get(self):
        self.assertIsNone(self.store.get("nonexistent_key"))

    def test_missing_key_delete(self):
        self.assertFalse(self.store.delete("nonexistent_key"))

    @patch('store.time.time', side_effect=[0, 5])
    def test_ttl_expiry(self, mock_time):
        self.store.set("key", "value", ttl=2)
        with patch.object(time, 'time', side_effect=[7]):
            self.assertIsNone(self.store.get("key"))

    @patch('store.time.time', side_effect=[0, 1])
    def test_ttl_not_expired(self, mock_time):
        self.store.set("key", "value", ttl=2)
        self.assertEqual(self.store.get("key"), "value")

    @patch('store.time.time', return_value=10)
    def test_keys_excludes_expired_entries(self, mock_time):
        self.store.set("key1", "value1", ttl=5)
        self.store.set("key2", "value2")
        self.assertEqual(set(self.store.keys()), {"key2"})

    @patch('store.time.time', return_value=10)
    def test_cleanup_removes_expired_entries_and_returns_count(self, mock_time):
        self.store.set("key1", "value1", ttl=5)
        self.store.set("key2", "value2")
        removed_count = self.store.cleanup()
        with patch.object(time, 'time', side_effect=[18]):
            removed_count += self.store.cleanup()
        self.assertGreater(removed_count, 0)
        self.assertEqual(len(self.store), 0)
        self.assertIsNone(self.store.get("key1"))
        self.assertIsNone(self.store.get("key2"))

    @patch('store.time.time', return_value=10)
    def test_len_counts_only_non_expired_keys(self, mock_time):
        self.store.set("key1", "value1", ttl=5)
        self.assertEqual(len(self.store), 1")
        with patch.object(time, 'time', side_effect=[18]):
            self.store.cleanup()
        self.assertEqual(self.store.__len__(), 0)

    @patch('store.threading.Thread')
    def test_concurrent_writes(self, MockThread):
        store = KVStore()

        def worker(i):
            for _ in range(100):
                key = f"key_{i}"
                store.set(key, i)
        
        threads = []
        for i in range(10):
            thread = MockThread(target=worker, args=(i,))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

    @patch('time.time', return_value=10)
    def test_overwrite(self, mock_time):
        store.set("key", "value1")
        self.assertEqual(store.get("key"), "value1")
        store.set("key", "value2")
        self.assertEqual(store.get("key"), "value2")

if __name__ == "__main__":
    unittest.main()