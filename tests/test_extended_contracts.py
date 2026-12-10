import unittest
from bounded_contracts import compare, extract
from headline_contracts import extract_root, extract_alias, normalize
from adjudicate import adjudicate

class BoundedTests(unittest.TestCase):
    def test_weakened_inequality(self):
        r=compare("(x ≤ y)","(x < y)",["x","y"],"Nat",5)
        self.assertEqual(r["false_accept_count"],6)
        self.assertEqual(r["false_accept_witness"],{"x":0,"y":0})
    def test_nat_saturation(self):
        r=compare("((x - 1) = 0)","(x = 0)",["x"],"Nat",5)
        self.assertEqual(r["false_accept_witness"],{"x":1})
    def test_int_negative(self):
        r=compare("True","(x ≥ 0)",["x"],"Int",3)
        self.assertEqual(r["false_accept_witness"],{"x":-3})
    def test_no_witness_is_not_equivalence(self):
        r=compare("True","(x ≤ 10)",["x"],"Nat",4)
        self.assertEqual(r["verdict"],"no_bounded_counterexample")
        self.assertEqual(r["unbounded_equivalence"],"not_established")
    def test_reverse(self):
        self.assertEqual(compare("False","(x = 0)",["x"],"Nat",5)["false_reject_count"],1)
    def test_unsupported(self):
        for expr in ("x ≤ 5","(x / 2 = 0)","(f x = 0)","(True + x)"):
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                compare(expr,"True",["x"],"Nat",5)
        with self.assertRaises(ValueError):compare("True","True",["a","b","c"],"Nat",100)
    def test_mixed(self):
        with self.assertRaises(ValueError):extract("def f (x : Nat) (y : Int) : Prop := True","f",1)

class HeadlineTests(unittest.TestCase):
    def test_extract(self):
        self.assertEqual(extract_root("theorem root : Spec := by trivial","root"),"Spec")
        self.assertEqual(normalize(extract_alias("def Spec : Prop :=\n  True\n\ndef Other : Prop := False","Spec")),["True"])
        self.assertNotEqual(normalize("a b"),normalize("ab"))
    def test_missing_and_difference(self):
        pin={"repository":"r","commit":"p"}
        d={**pin,"roots":[{"scope":"s","root":"a","status":"source_import_reachability","closure_key":"f"},{"scope":"s","root":"b","status":"source_import_reachability"}],
           "file_closures":{"f":{"flagged_files":[{"signatures":{"tautology":3}}]}}}
        c={**pin,"reports":[{"scope":"s","root":"a","verdict":"source_contract_difference","contract_id":"c"}]}
        f={**pin,"reports":[{"contract_id":"x","false_accept_witness":{"n":0}}]}
        r=adjudicate(d,c,f,{**pin,"reports":[]})
        self.assertEqual(r["roots"][0]["status"],"statement_difference_review_required")
        self.assertEqual(r["roots"][1]["status"],"independent_contract_missing")
        self.assertIsNone(r["confirmed_headline_defects"])
        self.assertEqual(r["predicate_witnesses"][0]["verdict"],"predicate_witness_not_headline_refutation")
        with self.assertRaises(ValueError):adjudicate(d,c,f,{"repository":"other","commit":"p","reports":[]})

    def test_native_policy_is_not_global_validity(self):
        pin={"repository":"r","commit":"p"}
        d={**pin,"roots":[{"scope":"project/src","root":"T","status":"source_import_reachability"}],"file_closures":{}}
        c={**pin,"reports":[{"scope":"project/src","root":"T","verdict":"source_contract_match","contract_id":"id"}]}
        empty={**pin,"reports":[]}
        row={"root":"T","commit":"p","status":"structural_review_required","graph_complete":True,"analysis_complete":True,
             "contract_id":"id","contract_status":"definitionally_equal_in_loaded_environment","unapproved_axioms":[],"trust_flags":[]}
        native={**pin,"project":"project","receipts":[row]}
        a=adjudicate(d,c,empty,empty,[native])
        self.assertEqual(a["roots"][0]["status"],"loaded_environment_contract_and_dependency_policy_pass")
        self.assertIsNone(a["confirmed_headline_defects"])
        self.assertEqual(a["mathematical_validity"],"not_established")
        row["unapproved_axioms"]=["A"]
        a=adjudicate(d,c,empty,empty,[native])
        self.assertEqual(a["roots"][0]["status"],"native_dependency_policy_violation_review_required")
        row["commit"]="wrong"
        with self.assertRaises(ValueError):adjudicate(d,c,empty,empty,[native])
