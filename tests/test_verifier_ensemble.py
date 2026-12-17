import unittest

from check_verifier_ensemble import THEOREMS, WITNESSES, check


class VerifierEnsembleReceiptTests(unittest.TestCase):
    def log(self):
        return "\n".join([
            *(f"'VerifierEnsemble.{n}' does not depend on any axioms"
              for n in sorted(THEOREMS)),
            *sorted(WITNESSES),
        ])

    def test_valid(self):
        result = check(self.log())
        self.assertEqual(len(result["theorem_axioms"]), 11)
        self.assertEqual(result["rh_candidate_validity"], "not_determined")

    def test_bad_axiom(self):
        with self.assertRaisesRegex(ValueError, "unauthorized"):
            check(self.log().replace("does not depend on any axioms", "depends on axioms: [sorryAx]"))

    def test_missing_theorem(self):
        with self.assertRaisesRegex(ValueError, "theorem"):
            check("\n".join(self.log().splitlines()[1:]))

    def test_changed_witness(self):
        with self.assertRaisesRegex(ValueError, "witness"):
            check(self.log().replace("intended=false", "intended=true"))


if __name__ == "__main__":
    unittest.main()
