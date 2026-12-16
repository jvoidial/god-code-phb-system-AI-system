"""Supabase mirror tests. Live checks run only when explicitly enabled."""

import os
import unittest

from phbmem.supabase import SupabaseStore


class SupabaseStoreTest(unittest.TestCase):
    def test_disabled_without_config(self):
        store = SupabaseStore(url="", key="")
        self.assertFalse(store.enabled)
        self.assertFalse(store.push_page({"page_id": "x"}))
        self.assertEqual(store.recent(), [])
        self.assertEqual(store.search("x"), [])
        self.assertEqual(store.stats()["count"], 0)

    def test_row_shape(self):
        row = SupabaseStore.row(
            {"page_id": "p1", "ts": 10, "coherence": 0.5, "insight": "hello"},
            node="phone",
        )
        self.assertEqual(row["page_id"], "p1")
        self.assertEqual(row["ts"], 10.0)
        self.assertEqual(row["node"], "phone")
        self.assertEqual(row["coherence"], 0.5)
        self.assertEqual(row["content"], "hello")

    @unittest.skipUnless(os.environ.get("PHB_TEST_SUPABASE") == "1", "set PHB_TEST_SUPABASE=1")
    def test_live_round_trip(self):
        store = SupabaseStore()
        self.assertTrue(store.enabled, "SUPABASE_URL and a service key are required")
        page = {"page_id": "unit-supabase-1", "ts": 1, "coherence": 0.1, "insight": "unit smoke"}
        self.assertTrue(store.push_page(page, node="unit"))
        rows = store.search("unit smoke")
        self.assertTrue(any(r["page_id"] == "unit-supabase-1" for r in rows))


if __name__ == "__main__":
    unittest.main()
