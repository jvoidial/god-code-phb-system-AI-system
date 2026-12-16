import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phbmem import MemoryStore, embed


class MemoryTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.store = MemoryStore(self.path, dim=128)

    def tearDown(self):
        self.store.conn.close()
        os.unlink(self.path)

    def test_embed_is_normalised(self):
        vec = embed("circle square triangle", 128)
        self.assertEqual(len(vec), 128)
        self.assertAlmostEqual(sum(v * v for v in vec), 1.0, places=5)

    def test_add_and_search(self):
        self.store.add("circle square triangle golden proportion", page={"page_id": "a"})
        self.store.add("shadow mirror veil opacity darkness", page={"page_id": "b"})
        hits = self.store.search("golden proportion", 1)
        self.assertEqual(hits[0]["id"], "a")

    def test_add_page_and_stats(self):
        pid = self.store.add_page({"page_id": "p9", "sequence": ["CIRCLE", "LIGHT"],
                                   "portal": "GATE", "insight": "clarity"})
        self.assertEqual(pid, "p9")
        self.assertEqual(self.store.stats()["count"], 1)

    def test_recent_order(self):
        self.store.add("first", rec_id="1")
        self.store.add("second", rec_id="2")
        self.assertEqual(self.store.recent(1)[0]["id"], "2")


if __name__ == "__main__":
    unittest.main()
