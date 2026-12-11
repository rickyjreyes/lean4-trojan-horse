import tempfile
import unittest
from pathlib import Path
from trojan import check

class CheckerTests(unittest.TestCase):
    def test_rescan(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "A.lean"
            p.write_text("def acceptance (n : Nat) : Prop := True\n")
            (root / "B.lean").write_text("def identity (n : Nat) : Nat := n\n")
            (root / ".lake").mkdir()
            (root / ".lake" / "Ignored.lean").write_text("axiom bad : False\n")
            first = check(root)
            self.assertTrue(first["complete"])
            self.assertEqual(len(first["files"]), 2)
            self.assertEqual(first["files"][0]["file"], "A.lean")
            self.assertGreater(first["total"], 0)
            p.write_text("def acceptance (n : Nat) : Prop := n = 0\n")
            second = check(root)
            self.assertLess(second["total"], first["total"])
            self.assertNotEqual(first["files"][0]["sha256"], next(f["sha256"] for f in second["files"] if f["file"] == "A.lean"))

    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(check(Path(d))["complete"])
