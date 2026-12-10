import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from reviewed_candidates import validate

class ReviewTests(unittest.TestCase):
    def test_review_anchor_and_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            def git(*args):
                return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.DEVNULL).decode().strip()
            git("init");git("config","user.email","fixture@example.test");git("config","user.name","Fixture")
            (root/"README.md").write_text("AI fixture\n")
            (root/"Source").mkdir();path="Source/Test.lean"
            excerpt="def predicate : Prop := True"
            (root/path).write_text(excerpt+"\n")
            git("add",".");git("commit","-m","fixture");commit=git("rev-parse","HEAD")
            blob=git("rev-parse",commit+":"+path)
            entry={"id":"review","repository":"test/repo","commit":commit,"path":path,"blob":blob,
                   "line":1,"end_line":1,"signature":"E01_constant_true","source_excerpt":excerpt}
            criterion={k:entry[k] for k in ("path","line","signature","blob")}
            with gzip.open(root/"candidates.jsonl.gz","wt") as f:f.write(json.dumps(criterion)+"\n")
            reg=root/"registry.json";reg.write_text(json.dumps([entry]))
            target={"includes":["Source"],"evidence":[{"path":"README.md","blob":git("rev-parse",commit+":README.md")}]}
            r=validate(root,"test/repo",commit,root,target,reg)
            self.assertEqual(r["reviewed_local_findings"],1)
            self.assertIsNone(r["confirmed_headline_defects"])
            entry["source_excerpt"]="stale";reg.write_text(json.dumps([entry]))
            with self.assertRaises(ValueError):validate(root,"test/repo",commit,root,target,reg)
