import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import corpus_scan
import integrity_lint
from validate_scan import summarize, replay, rows


class ValidationReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self.output = Path(self.tmp.name) / "out"
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args]).decode().strip()
        git("init", "-q")
        (self.root / "Example.lean").write_text("theorem t (h : P) : P := h\n")
        git("add", "Example.lean")
        git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "fixture")
        self.commit = git("rev-parse", "HEAD")
        original = corpus_scan.candidates
        try:
            corpus_scan.candidates = integrity_lint.candidates
            corpus_scan.run(self.root, self.commit, self.output, "test/repo")
        finally:
            corpus_scan.candidates = original

    def test_review_and_replay(self):
        report = summarize(self.output)
        self.assertTrue(report["report_consistent"])
        self.assertEqual(report["verdict"], "review_required")
        self.assertEqual(report["candidate_family_counts"]["conclusion_as_assumption"], 1)
        self.assertIsNone(report["confirmed_invalid_proofs"])
        self.assertEqual(replay(self.root,self.output,self.commit,"test/repo")["independent_source_replay"], "pass")

    def test_forged_source_evidence(self):
        path = self.output / "candidates.jsonl.gz"
        hits = list(rows(path))
        hits[0]["code"] = "forged"
        with gzip.open(path,"wt") as stream:
            for hit in hits:
                stream.write(json.dumps(hit)+"\n")
        self.assertTrue(summarize(self.output)["report_consistent"])
        self.assertEqual(replay(self.root,self.output,self.commit,"test/repo")["verdict"], "incomplete")

    def test_bad_count(self):
        path = self.output / "summary.json"
        summary = json.loads(path.read_text())
        summary["scanned_paths"] = 0
        path.write_text(json.dumps(summary))
        self.assertEqual(summarize(self.output)["verdict"], "incomplete")
