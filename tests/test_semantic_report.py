import unittest
import json
from semantic_report import analyze

def event(**k): return "TROJAN_JSON " + json.dumps(k)
def node(n, kind="theorem", deps=()):
    return event(event="node", declaration=n, kind=kind, type_dependencies=[], value_dependencies=list(deps), metadata_dependencies=[])

class EvidenceTests(unittest.TestCase):
    def test_dependency_chain(self):
        result = analyze([event(event="start",root="T"),node("T",deps=["D"]),node("D",deps=["A"]),node("A","axiom"),
            event(event="finding",declaration="A",rule="axiom_dependency"),
            event(event="end",root="T",visited=3,analysis_errors=0)])["reports"][0]
        self.assertTrue(result["analysis_complete"])
        self.assertEqual(result["unapproved_axioms"],["A"])
        self.assertEqual(len(result["unapproved_axiom_paths"]["A"]),2)
        self.assertEqual(result["axiom_policy"],"fail")
        self.assertIsNone(result["confirmed_headline_defects"])
    def test_incomplete(self):
        r=analyze([event(event="start",root="T"),node("T",deps=["A"]),
            event(event="missing",declaration="A"),event(event="end",root="T",visited=2,analysis_errors=1)])["reports"][0]
        self.assertFalse(r["analysis_complete"])
        self.assertEqual(r["axiom_policy"],"unknown")
    def test_truncated(self):
        with self.assertRaises(ValueError):
            analyze([event(event="start",root="T"),node("T")])

    def test_certificate_incomplete(self):
        with self.assertRaises(ValueError):
            analyze([event(event="certified_counterexample",root="T",certificate="C"),
                     event(event="start",root="T"),node("T"),event(event="end",root="T",visited=1,analysis_errors=0)])
    def test_certificate_wrong_root(self):
        r=analyze([event(event="certified_counterexample",root="T",certificate="C"),
                   event(event="start",root="C"),node("C"),event(event="end",root="C",visited=1,analysis_errors=0)])
        self.assertEqual(r["certificates"][0]["verdict"],"certificate_review_required")
    def test_certificate_uses_unapproved_axiom(self):
        r=analyze([event(event="certified_counterexample",root="T",certificate="C"),
                   event(event="start",root="C"),node("C",deps=["T","A"]),node("T"),node("A","axiom"),
                   event(event="end",root="C",visited=3,analysis_errors=0)])
        self.assertEqual(r["certificates"][0]["verdict"],"certificate_review_required")
        self.assertEqual(r["certificates"][0]["unapproved_axioms"],["A"])
