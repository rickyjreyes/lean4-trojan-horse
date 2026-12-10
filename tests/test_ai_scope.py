import unittest
from ai_scope import load_targets, target_for, selected

class AIProvenanceTests(unittest.TestCase):
    def test_primary_targets(self):
        rows = load_targets()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(x["authorship"] == "reported_ai_generated" for x in rows))
        for repo in ("rickyjreyes/PVNP","leanprover-community/mathlib4","leanprover/lean4",
                     "homeowmorphism/riemann-hypothesis-original"):
            with self.assertRaises(ValueError):
                target_for(repo,"a"*40)

    def test_scope(self):
        r=next(x for x in load_targets() if x["repository"]=="anthropics/formal-math")
        self.assertTrue(selected("eth/proof/Main.lean",r))
        self.assertFalse(selected("eth/Challenge.lean",r))
        self.assertFalse(selected("eth/Challenge/Main.lean",r))
        self.assertFalse(selected("eth/scripts/Check.lean",r))
        self.assertFalse(selected("3sum-apsp/Solution.lean",r))
        r=next(x for x in load_targets() if x["repository"]=="lsernau/grh-lean")
        self.assertTrue(selected("grh/src/Main.lean",r))
        self.assertFalse(selected("grh/Challenge.lean",r))
        with self.assertRaises(ValueError):
            target_for(r["repository"],"0"*40)
