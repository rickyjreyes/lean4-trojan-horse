import subprocess
import tempfile
import unittest
from pathlib import Path
from general_checker import scan_source, inspect, compare, claim_view, mask, URL

class GeneralCheckerTests(unittest.TestCase):
    def test_constant_and_masks(self):
        s='-- sorry\n/- /- axiom nope -/ sorry -/\ndef t := "sorry"\ndef f := fun (_ : Nat) => True\ndef g := fun a b c => true\n'
        hits,_,_=scan_source(s,"X.lean","abc")
        self.assertEqual(sorted((h["line"],h["category"]) for h in hits if h["category"] in ("E01","E07","E08")),[(4,"E01"),(5,"E01")])
        self.assertEqual(len(mask(s)),len(s))
    def test_token_candidates(self):
        s='axiom questionable : False\ntheorem t : True := by sorry\ndef r := { time := 0 }\n'
        hits,_,_=scan_source(s,"X.lean","abc")
        self.assertTrue({"E04","E05","E07","E08","E12"} <= {h["category"] for h in hits})
        self.assertTrue(all(h["status"]=="candidate" and h["headline_reachability"]=="unknown" for h in hits))
    def test_exact_offsets(self):
        hits,_,_=scan_source("def x := 0\n  sorry\n","X.lean","abc")
        h=next(x for x in hits if x["category"]=="E08")
        self.assertEqual((h["line"],h["column"],h["end_line"],h["code"]),(2,3,2,"sorry"))
    def test_pinned_inventory_history_and_scope(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def git(*args):
                return subprocess.check_output(["git","-C",d,*args],stderr=subprocess.DEVNULL).decode().strip()
            git("init");git("config","user.name","Test");git("config","user.email","test@example.invalid")
            (p/"A.lean").write_text("def valid : Prop := False\n")
            (p/"other").mkdir()
            (p/"other"/"B.lean").write_text("theorem t : True := by sorry\n")
            git("add",".");git("commit","-m","baseline");old=git("rev-parse","HEAD")
            (p/"A.lean").write_text("def valid : Prop := True\n")
            git("add",".");git("commit","-m","changed")
            (p/"A.lean").write_text("uncommitted dirty content")
            (p/"Untracked.lean").write_text("sorry")
            a,b=inspect(p,old),inspect(p,"HEAD")
            self.assertTrue(b["lexical_complete"])
            self.assertEqual(b["files_scanned"],2)
            self.assertIsNone(b["confirmed_headline_defects"])
            self.assertTrue(any(c["kind"]=="body_text_changed" for c in compare(a,b)["changes"]))
            c=claim_view(b,{"id":"T","topic":"Test","source_prefixes":["other"]})
            self.assertEqual(c["files_scanned"],1)
            self.assertEqual(c["candidate_counts"]["E08"],1)
            self.assertEqual(claim_view(b,{"id":"Z","topic":"Missing","source_prefixes":["nope"]})["coverage_status"],"no_matching_source")
            self.assertFalse(inspect(p,"HEAD",max_bytes=1)["lexical_complete"])
    def test_url_boundary(self):
        self.assertTrue(URL.fullmatch("https://github.com/org/project"))
        self.assertFalse(URL.fullmatch("https://github.com/org/project?x=1"))
        self.assertFalse(URL.fullmatch("https://evil.example/org/project"))

if __name__=="__main__":
    unittest.main()
