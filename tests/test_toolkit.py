import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from hpc_reproducibility import records as rec
from hpc_reproducibility.analysis import paired, restart
from hpc_reproducibility.report import render


class Toolkit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def file(self, text, name="input"):
        path = self.root / name
        path.write_text(text)
        return path

    def cli(self, *args, code=0):
        p = subprocess.run(args, cwd=self.root, check=False, text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        if p.stdout:
            return json.loads(p.stdout)

    def test_nested_override(self):
        self.assertEqual(
            rec.configuration({"x": {"a": 0}}, {"x": {"a": 1, "b": 2}}),
            {"x": {"a": 0, "b": 2}},
        )

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            rec.load(self.file('{"x":1,"x":2}'))

    def test_inventory_privacy(self):
        with patch.dict(
            os.environ, {"WORLD_SIZE": "4", "USER_SECRET": "do-not-include"}
        ):
            info = rec.inventory()
        self.assertNotIn("do-not-include", str(info))
        self.assertEqual(info["launch"]["WORLD_SIZE"], "4")

    def test_unknown(self):
        s = rec.snapshot()
        self.assertIn(["dataset"], rec.difference(s, s)["unknown"])

    def test_change(self):
        a = rec.snapshot()
        b = dict(a, config={"v": 2})
        a["config"] = {"v": 1}
        self.assertEqual(rec.difference(a, b)["changes"][0]["field"], ["config", "v"])

    def test_saved_state(self):
        rng = np.random.Generator(np.random.PCG64(8))
        rng.random(30)
        s = rec.save_state(rng)
        np.testing.assert_array_equal(rng.random(5), rec.restore(s).random(5))

    def test_data_modified(self):
        folder = self.root / "data"
        folder.mkdir()
        p = self.file("old", "data/a")
        self.cli("repro-data", folder, "--output", "record")
        p.write_text("new")
        d = self.cli("repro-data", folder, "--check", "record", code=1)
        self.assertEqual(d["modified"], ["a"])

    def test_symlink(self):
        p = self.file("abc")
        (self.root / "link").symlink_to(p)
        with self.assertRaises(ValueError):
            rec.manifest(self.root)

    def test_guard_output(self):
        self.file("keep", "out")
        self.cli("repro-capture", "--output", "out", code=2)
        self.assertEqual((self.root / "out").read_text(), "keep")

    def test_equivalence(self):
        p = self.file("pair,a,b\na,0,-.003\nb,0,-.001\nc,0,.001\nd,0,.003\ne,0,.005\n")
        self.assertEqual(paired(p, 0.01)["decision"], "equivalent")
        self.assertEqual(paired(p, 0.002)["decision"], "inconclusive")
        self.assertAlmostEqual(paired(p, 0.01)["ci90"][0], -0.0020148866381)

    def test_outside(self):
        p = self.file("pair,a,b\na,0,10\nb,0,11\nc,0,12\n")
        self.assertEqual(paired(p, 0.1)["decision"], "outside_margin")

    def test_constant(self):
        p = self.file("pair,a,b\na,0,0\nb,0,0\n")
        self.assertIsNone(paired(p, 0.01)["ci90"])

    def test_invalid_pairs(self):
        for rows in ("a,0,1", "a,0,1\na,1,0", "a,1,nan\nb,1,2"):
            with self.assertRaises(ValueError):
                paired(self.file("pair,a,b\n" + rows), 0.01)

    def test_restart(self):
        a = self.file("step,value\n1,1\n2,2\n3,3\n")
        b = self.file("step,value\n1,1\n3,3\n", "other")
        self.assertTrue(restart(a, a, 0, 0)["ok"])
        self.assertEqual(restart(a, b, 0, 0)["first_difference"]["step"], 2)

    def test_invalid_order(self):
        p = self.file("step,value\n2,1\n1,2")
        with self.assertRaises(ValueError):
            restart(p, p, 0, 0)

    def test_escaped_report(self):
        s = rec.snapshot()
        s["environment"]["os"] = "<script>"
        self.assertNotIn("<script>", render([s], "<script>"))

    def test_demo(self):
        example = Path(__file__).resolve().parents[1] / "examples" / "toolkit.py"
        import sys

        r = subprocess.run(
            [sys.executable, example], capture_output=True, text=True, check=True
        )
        page = Path(r.stdout.strip()).read_text()
        self.assertIn("Step 10", page)
        self.assertIn("Mean equivalence supported", page)
