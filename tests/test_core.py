import unittest
from fisa_teren.core import run

class Tests(unittest.TestCase):
    def test_eternit(self):
        result = run({"material": "eternit", "area_m2": 40}, {"phase_limit_kw": 6, "watts_per_m2": 200, "usable": 0.85})
        self.assertTrue(result["stop"])

    def test_phase_limit(self):
        result = run({"material": "tile", "area_m2": 80, "phases": 1, "azimuth": "s", "shade": "none"}, {"phase_limit_kw": 6, "watts_per_m2": 200, "usable": 0.85})
        self.assertGreater(result["kwp"], 6)
        self.assertIn("trifazat", result["lines"][0])

if __name__ == '__main__':
    unittest.main()
