import json
from pathlib import Path
import unittest

from check_rh_obligation import THEOREMS, check


class RHObligationTest(unittest.TestCase):
    ledger = Path(__file__).resolve().parents[1] / "evidence/verification/rh-condensed.json"

    def replay(self):
        pin = json.loads(self.ledger.read_text())["pin"]
        return "\n".join([
            "RiemannHypothesis : Prop",
            *(f"RH_PIN {k}={v}" for k, v in pin.items()),
            *(f"'RHMachineSoundness.{n}' depends on axioms: [propext, Classical.choice]"
              for n in sorted(THEOREMS)),
        ])

    def test_pinned_reports(self):
        result = check(self.replay(), self.ledger)
        self.assertEqual(len(result["theorem_axioms"]), len(THEOREMS))
        self.assertEqual(result["rh_truth"], "not_determined")

    def test_wrong_pin_rejected(self):
        with self.assertRaisesRegex(ValueError, "pin"):
            check(self.replay().replace("RH_PIN root=riemannHypothesis", "RH_PIN root=fake"), self.ledger)

    def test_unapproved_axiom_rejected(self):
        with self.assertRaisesRegex(ValueError, "axiom"):
            check(self.replay().replace("propext", "sorryAx"), self.ledger)

    def test_missing_report_rejected(self):
        with self.assertRaisesRegex(ValueError, "terminal"):
            check("\n".join(self.replay().splitlines()[:-1]), self.ledger)


if __name__ == "__main__":
    unittest.main()
