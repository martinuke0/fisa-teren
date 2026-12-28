import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from fisa_teren.cli import main
from fisa_teren.core import run

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def _run(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.stdin", io.StringIO(stdin)):
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_eternit(self):
        result = run({"material": "eternit", "area_m2": 40}, {"phase_limit_kw": 6, "watts_per_m2": 200, "usable": 0.85})
        self.assertTrue(result["stop"])

    def test_phase_limit(self):
        result = run(
            {"material": "tile", "area_m2": 80, "phases": 1, "azimuth": "s", "shade": "none"},
            {"phase_limit_kw": 6, "watts_per_m2": 200, "usable": 0.85},
        )
        self.assertGreater(result["kwp"], 6)
        self.assertIn("trifazat", result["lines"][0])

    def test_sample_output(self):
        code, out, err = self._run([str(ROOT / "examples" / "sample.json")])
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        self.assertNotIn("Traceback", out)
        expected = (ROOT / "examples" / "sample.out.json").read_text(encoding="utf-8")
        self.assertEqual(out, expected)

    def test_bad_input_exits_2(self):
        code, out, err = self._run(["-"], "{")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertNotIn("Traceback", err)
        body = json.loads(err)
        self.assertEqual(set(body), {"error"})
        self.assertTrue(body["error"])

        code, out, err = self._run(["-"], "{}")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertNotIn("Traceback", err)
        self.assertIn("area_m2", json.loads(err)["error"])

        payload = {"area_m2": 36, "shade": "low", "material": "tile", "phases": "1", "azimuth": "s"}
        code, out, err = self._run(["-"], json.dumps(payload))
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertNotIn("Traceback", err)
        self.assertIn("phases", json.loads(err)["error"])

        code, out, err = self._run([str(ROOT / "examples" / "lipsa.json")])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertNotIn("Traceback", err)
        self.assertIn("error", json.loads(err))

    def test_bad_config_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text("{", encoding="utf-8")
            code, out, err = self._run([str(ROOT / "examples" / "sample.json"), "--config", str(path)])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertNotIn("Traceback", err)
        self.assertIn("error", json.loads(err))


if __name__ == "__main__":
    unittest.main()
