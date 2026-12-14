import unittest

import phb_symbolic as symbolic


class SymbolicTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(symbolic.describe()["protocol"], "phb-symbolic")

    def test_vortex_deterministic(self):
        first = symbolic.execute("VORTEX", {"seed": "god-code"})
        second = symbolic.execute("VORTEX", {"seed": "god-code"})
        self.assertTrue(first["ok"])
        self.assertEqual(first["sequence"], second["sequence"])

    def test_boundary(self):
        result = symbolic.execute("CLASSIFY", {"text": "philosopher's stone"})
        self.assertEqual(result["label"], "not science")

    def test_commands(self):
        self.assertEqual(symbolic.execute("scan")["python"], symbolic.execute("SCAN_ENV")["python"])


if __name__ == "__main__":
    unittest.main()
