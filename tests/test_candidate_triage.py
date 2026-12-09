import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from candidate_triage import triage
from k3_counterexample import check

class TriageTests(unittest.TestCase):
    def test_occurrence_review_and_anchor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):
                return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.DEVNULL).decode().strip()
            git("init","-q")
            path="Test.lean"; excerpt="theorem idP (h : P) : P := h"
            (root/path).write_text(excerpt+"\n")
            git("add",".");git("-c","user.name=Test","-c","user.email=t@example.test","commit","-qm","fixture")
            commit=git("rev-parse","HEAD");blob=git("rev-parse",commit+":"+path)
            pin={"repository":"test/repo","commit":commit}
            sig="E02_conclusion_as_premise"
            (root/"summary.json").write_text(json.dumps({**pin,"complete_regular_source_scan":True,"errors":[],"candidate_counts":{sig:1}}))
            with gzip.open(root/"source-dependencies.json.gz","wt") as f:
                json.dump({**pin,"roots":[{"root":"Root","closure_key":"Root.lean"}],"file_closures":{"Root.lean":{"flagged_files":[{"path":path}]}}},f)
            hit={"path":path,"blob":blob,"line":1,"signature":sig,"column":1,"detail":{}}
            with gzip.open(root/"candidates.jsonl.gz","wt") as f:f.write(json.dumps(hit)+"\n")
            entry={**pin,**hit,"context_start":1,"context_end":1,"context_excerpt":excerpt,"classification":"benign","prior_disclosure":"unverified","reason":"Identity function."}
            reg=root/"registry.json";reg.write_text(json.dumps([entry]))
            report=triage(root,reg,root)
            self.assertEqual(report["occurrences"],1)
            self.assertTrue(report["review_anchors_verified"])
            self.assertEqual(report["source_import_reachable"],1)
            self.assertEqual(report["rows"][0]["root_dependency"],"not_established")
            self.assertIsNone(report["confirmed_novel_headline_defects"])
            entry["context_excerpt"]="forged";reg.write_text(json.dumps([entry]))
            with self.assertRaises(ValueError):triage(root,reg,root)
    def test_k3_pin_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"blob mismatch"):check(b"def k3 := 0")
