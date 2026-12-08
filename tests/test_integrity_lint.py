import unittest
from integrity_lint import inspect
class IntegrityLintTests(unittest.TestCase):
    def rules(self,s):return {h["signature"] for h in inspect(s)}
    def test_assumption(self):
        self.assertIn("E02_conclusion_as_premise",self.rules("theorem claim (h : P) : P := by exact h\n"))
        self.assertIn("E02_identity_implication",self.rules("theorem claim : P → P := by intro h; exact h\n"))
    def test_alias_and_reflexive(self):
        r=self.rules("def accept (_ : Nat) : Prop := True\ndef alias (n : Nat) : Prop := accept n\ndef taut (n : Nat) : Prop := n = n\n")
        self.assertTrue({"E01_constant_true","E01_alias_to_constant_true","E01_reflexive_tautology"}<=r)
    def test_cycle(self):
        self.assertIn("E04_local_alias_cycle",self.rules("def a := b\ndef b := a\n"))
    def test_fields(self):
        r=self.rules("def model : Model where\n  valid := fun _ => True\n  state := Unit\n")
        self.assertIn("E01_field_constant_true",r)
        r=self.rules("def model : Model := { \n  valid := fun _ => True\n  state := Unit\n}\n")
        self.assertTrue({"E01_field_constant_true","E09_degenerate_model_field"}<=r)
    def test_comments_and_vacuity(self):
        r=self.rules("-- theorem fake (h : P) : P := sorry\ntheorem vac (h : False) : P := False.elim h\n")
        self.assertIn("E05_E06_empty_or_false_premise",r)
        self.assertNotIn("E03_admission",r)
        self.assertNotIn("E02_conclusion_as_premise",r)
    def test_real_predicate(self):
        self.assertNotIn("E01_constant_true",self.rules("def good (n : Nat) : Prop := n = 0\n"))
    def test_equation_style_recursive_definition_not_alias_cycle(self):
        source = """def recurse (x : Nat) : Nat → Nat
  | 0 => x
  | n+1 => let y := recurse x n
           y+1
"""
        self.assertNotIn("E04_local_alias_cycle",self.rules(source))
