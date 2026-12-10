import json
import sys
import tempfile
import unittest
from pathlib import Path
from bounded_replay import replay
from semantic_report import analyze


def stream(truncated=False):
    rows = [
        dict(event="start", root="r"),
        dict(event="node", declaration="r", kind="theorem", type_dependencies=["d"] if truncated else [],
             value_dependencies=[], metadata_dependencies=[]),
        dict(event="end", root="r", visited=1, analysis_errors=0, truncated=truncated)]
    return ["TROJAN_JSON "+json.dumps(r) for r in rows]


class ReplayTests(unittest.TestCase):
    def test_frontier(self):
        r = analyze(stream(True))["reports"][0]
        self.assertFalse(r["analysis_complete"])
        self.assertEqual(r["missing_nodes"], ["d"])

    def test_explicit_truncation_even_without_frontier(self):
        rows=stream()
        rows[-1]=rows[-1].replace("false","true")
        self.assertFalse(analyze(rows)["reports"][0]["analysis_complete"])

    def test_complete(self):
        with tempfile.TemporaryDirectory() as d:
            r = replay([sys.executable, "-c", "print("+repr("\n".join(stream()))+")"], Path(d)/"a", (2,))
            self.assertEqual(r["status"], "complete_structural_review_required")

    def test_timeout_retry(self):
        with tempfile.TemporaryDirectory() as d:
            r = replay([sys.executable, "-c", "import time; time.sleep(5)"], Path(d)/"a", (.03,.03))
            self.assertEqual(r["status"], "unknown")
            self.assertEqual(len(r["attempts"]),2)
            self.assertTrue(all(a["timed_out"] for a in r["attempts"]))

    def test_nonzero_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            r = replay([sys.executable, "-c", "print("+repr("\n".join(stream()))+"); raise SystemExit(1)"], Path(d)/"a",(2,))
            self.assertEqual(r["status"],"unknown")


    def test_empty_output_never_complete(self):
        with tempfile.TemporaryDirectory() as d:
            r = replay([sys.executable, "-c", "pass"], Path(d)/"a", (2,))
            self.assertEqual(r["status"], "unknown")

    def test_empty_expected_roots_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                replay([sys.executable, "-c", "pass"], Path(d)/"a", (2,), expected_roots=[])

    def test_receipt_binds_command_and_roots(self):
        with tempfile.TemporaryDirectory() as d:
            argv = [sys.executable, "-c", "print("+repr("\n".join(stream()))+")"]
            r = replay(argv, Path(d)/"a", (2,), expected_roots=["r"])
            self.assertEqual(r["argv"], argv)
            self.assertEqual(r["expected_roots"], ["r"])
            self.assertEqual(r["status"], "complete_structural_review_required")
