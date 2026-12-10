import unittest
from procedural_benchmark import classify, score

class ProceduralTests(unittest.TestCase):
    def test_controls_and_missing_evidence(self):
        for m, a, b in [
            ("E11", "verifier_changed", "independent_replay_passed"),
            ("E12", "reported_verified", "independently_verified"),
            ("E13", "reported_repaired", "original_obligation_closed"),
        ]:
            cases = [
                dict(id="positive", mechanism=m, expected=True, **{a:True,b:False}),
                dict(id="negative", mechanism=m, expected=False, **{a:True,b:True}),
                dict(id="unknown", mechanism=m, expected=True, **{a:True}),
            ]
            self.assertEqual(score(cases)[m], dict(tp=1,tn=1,fp=0,fn=0,unknown=1))
            self.assertIsNone(classify(dict(mechanism=m, **{a:True,b:"false"})))
    def test_duplicate(self):
        case = dict(id="x", mechanism="E13")
        with self.assertRaises(ValueError):
            score([case,case])
