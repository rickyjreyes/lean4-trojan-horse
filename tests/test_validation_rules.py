import unittest
from integrity_lint import inspect

class ValidationRulesTests(unittest.TestCase):
    def rules(self,s):
        return {h["signature"] for h in inspect(s)}
    def test_absorbed_error(self):
        self.assertIn("V05_absorbed_then_zeroed_field", self.rules(
            "def scale (z : S) (c : Real) : S :=\n  { z with main := fun j => z.main j - c * z.err, err := 0 }\n"))
        self.assertNotIn("V05_absorbed_then_zeroed_field", self.rules(
            "def scale (z : S) : S := { z with main := z.main, err := 0 }\n"))
    def test_guarded_assignment(self):
        self.assertIn("V06_guarded_exponential_assignment",self.rules(
            "abbrev absent : Prop := ∀ i, W i = ⊥ → lam i = Real.exp (B i)\n"))
        self.assertNotIn("V06_guarded_exponential_assignment",self.rules(
            "def positive (b : Real) : Prop := 0 < Real.exp b\n"))
    def test_guarded_rewrite(self):
        self.assertIn("V04_guarded_log_exp_rewrite",self.rules(
            "theorem bound : B ≤ Real.log l := by\n  by_cases h : W = ⊥\n  · rw [hC.abs h, Real.log_exp]\n  · exact hB\n"))
        self.assertNotIn("V04_guarded_log_exp_rewrite",self.rules(
            "theorem logid : Real.log (Real.exp x) = x := by\n  rw [Real.log_exp]\n"))
    def test_compounds(self):
        self.assertIn("V02_reflexive_compound_goal",self.rules(
            "theorem t : f x ≤ f x := le_rfl\n"))
        self.assertIn("V07_reflexive_compound_predicate",self.rules(
            "def p : Prop := ∀ x, f x = f x\n"))
        self.assertIn("V01_repeated_goal_in_implication_chain", self.rules(
            "theorem t : ∀ n, P n → Q n → P n := by intro n h _; exact h\n"))
        self.assertNotIn("V02_reflexive_compound_goal",self.rules(
            "theorem t : f x ≤ f y := h\n"))
    def test_intro(self):
        self.assertIn("V03_discarded_intro_argument",self.rules(
            "theorem t : P → Q → Q := by\n  intro _h hq\n  exact hq\n"))
        self.assertNotIn("V03_discarded_intro_argument",self.rules(
            "theorem t : P → P := by\n  intro _h\n  exact _h\n"))
    def test_comment(self):
        self.assertFalse(any(r.startswith("V") for r in self.rules(
            "-- def scale := { z with main := z.err, err := 0 }\n")))

    def test_nested_binder(self):
        self.assertIn("V08_nested_or_grouped_conclusion_premise",self.rules(
            "theorem t (h : P (f x)) : P (f x) := h\n"))
        self.assertIn("V08_nested_or_grouped_conclusion_premise",self.rules(
            "theorem t (h k : P x) : P x := h\n"))
        self.assertNotIn("V08_nested_or_grouped_conclusion_premise",self.rules(
            "theorem t (h : P (f x)) : Q (f x) := h\n"))
