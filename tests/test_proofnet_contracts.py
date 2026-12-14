import unittest
from proofnet_contracts import proposition, render


class Bindings(unittest.TestCase):
    def test_reject_changed_input(self):
        with self.assertRaises(ValueError):
            render(b'{}')

    def test_binder(self):
        row = dict(index=320, helper='', formal_stmt=
                   'theorem Pugh_exercise_2_32a (A : Set ℕ) : IsClopen A := by\n  sorry')
        self.assertEqual(proposition(row), 'def original320 : Prop := ∀ (A : Set ℕ), IsClopen A')
        with self.assertRaises(ValueError):
            proposition(dict(row, helper='extra'))

    def test_axiom_log(self):
        from proofnet_axioms import check, EXPECTED
        rows = [f"'{n}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                for n in sorted(EXPECTED)]
        log = '\n'.join(rows)
        check(log)
        for bad in [log.replace('propext', 'sorryAx'), '\n'.join(rows[1:]),
                    log + '\n' + rows[0], '']:
            with self.assertRaises(ValueError):
                check(bad)
