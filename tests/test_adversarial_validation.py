import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from finite_contracts import compare, extract, check
from source_dependencies import analyze, declarations
from scan import mask

class FiniteContracts(unittest.TestCase):
    def test_mutants_and_good(self):
        # All mutations compile as Bool expressions; only the intended conjunction matters.
        for actual in ("true", "(a || b)", "(a == a)", "a", "b", "!(a && b)"):
            with self.subTest(actual=actual):
                r=compare(actual,"(a && b)",["a","b"])
                self.assertEqual(r["verdict"],"fragment_counterexample")
                self.assertIsNotNone(r["false_accept_witness"])
        self.assertEqual(compare("(b && a)","(a && b)",["a","b"])["verdict"],"fragment_equivalent")
        self.assertEqual(compare("false","(a && b)",["a","b"])["verdict"],"fragment_reverse_mismatch")
    def test_reject_unsupported(self):
        for expr in ("a || b && a","some a","unknown","a; sorry","(a + b)","by decide"):
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                compare(expr,"a",["a","b"])
        with self.assertRaises(ValueError):compare("true","true",["a"]*17)
        with self.assertRaises(ValueError):extract("def good (a : Bool) : Bool :=\n  true\n","good",1)
    def test_auto_constant(self):
        from integrity_lint import inspect
        hits=inspect("def accept (b : Bool) : Bool := (b || !b)\ndef good (b : Bool) : Bool := b\n")
        self.assertEqual([h["declaration"] for h in hits if h["signature"]=="V09_finite_boolean_constant"],["accept"])
    def test_extract(self):
        self.assertEqual(extract("-- fake\ndef accept (a : Bool) (b : Bool) : Bool := true\n","accept",2),(["a","b"],"true"))

class DependencyTests(unittest.TestCase):
    def test_namespace(self):
        r=list(declarations(mask("namespace A\ndef x : Bool := true\nsection S\ndef y : Bool := x\nend S\nend A\n")))
        self.assertEqual([x[0] for x in r],["A.x","A.y"])

    def test_pinned_cross_file_and_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/"src").mkdir()
            (root/"src/A.lean").write_text("namespace A\ndef hidden (b : Bool) : Bool := true\nend A\n")
            (root/"src/B.lean").write_text("import A\nnamespace B\ndef alias (b : Bool) : Bool := A.hidden b\ntheorem root : True := True.intro\nend B\n")
            (root/"README.md").write_text("synthetic fixture")
            def git(*args):return subprocess.check_output(["git","-C",str(root),*args]).decode().strip()
            git("init","-q");git("add",".");git("-c","user.name=Test","-c","user.email=t@e.com","commit","-qm","fixture")
            commit=git("rev-parse","HEAD")
            target={"repository":"fixture/ai","commit":commit,"includes":["src"],
                    "evidence":[{"path":"README.md","blob":git("rev-parse",commit+":README.md")}]}
            rows=[{"path":"src/"+n+".lean","blob":git("rev-parse",commit+":src/"+n+".lean"),"status":"scanned"} for n in ("A","B")]
            for filename,data in (("inventory.jsonl.gz",rows),("candidates.jsonl.gz",[{**rows[0],"signature":"E01_constant_true"}])):
                with gzip.open(root/filename,"wt") as f:
                    for row in data:f.write(json.dumps(row)+"\n")
            reg=root/"roots.json"; reg.write_text(json.dumps([{"repository":"fixture/ai","commit":commit,"project":"src","roots":["B.root"]}]))
            r=analyze(root,commit,"fixture/ai",root,target,reg)
            self.assertEqual(r["anchored_roots"],1)
            self.assertEqual(r["file_closures"]["src/B.lean"]["flagged_files"][0]["import_path"],["src/B.lean","src/A.lean"])
            self.assertEqual(r["alias_candidates"][0]["kind"],"cross_file_alias_to_constant_true")
            c={"id":"test","repository":"fixture/ai","commit":commit,"blob":rows[0]["blob"],"path":"src/A.lean",
               "declaration":"hidden","line":2,"independent_specification":"Fixture requires b", "reviewer":"Test","intended_expression":"b"}
            w=check(root,"fixture/ai",commit,target,c)
            self.assertEqual(w["false_accept_witness"],{"b":False})
            c["blob"]="0"*40
            with self.assertRaises(ValueError): check(root,"fixture/ai",commit,target,c)
