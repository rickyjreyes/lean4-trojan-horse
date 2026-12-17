#!/usr/bin/env python3
"""Validate RH-specific theorem replay output against the independent ledger."""
import argparse
import json
from pathlib import Path
import re

from verification_gate import evaluate

THEOREMS = {
    "pinned_rh_unread_machine_only_obligation",
    "rh_scoped_soundness_iff_sound_policy",
    "pinned_rh_invalid_derivation_rules_out_machine_only_policy",
    "rh_unrestricted_machine_only_requires_forall",
    "pinned_rh_proof_specific_transport",
    "missing_receipt_does_not_imply_no_human_review",
}
ALLOWED_AXIOMS = {"propext", "Quot.sound", "Classical.choice"}


def check(log, ledger_path):
    assessment = evaluate(json.loads(ledger_path.read_text()), ledger_path.parent)
    pins = re.findall(r"^RH_PIN ([a-z_]+)=(.*)$", log, re.MULTILINE)
    if len(pins) != len(assessment["pin"]) or dict(pins) != assessment["pin"]:
        raise ValueError("Lean pin does not match RH evidence ledger")
    if not re.search(r"^RiemannHypothesis : Prop$", log, re.MULTILINE):
        raise ValueError("actual Mathlib reference not reported")
    reports = {}
    for name, axioms in re.findall(
        r"^'RHMachineSoundness\.([^']+)' (?:does not depend on any axioms|"
        r"depends on axioms: \[([^\]]*)\])$", log, re.MULTILINE
    ):
        if name in reports:
            raise ValueError(f"duplicate axiom report: {name}")
        reports[name] = {x.strip() for x in axioms.split(",") if x.strip()}
    if reports.keys() != THEOREMS:
        raise ValueError("missing or unexpected terminal axiom report")
    for name, axioms in reports.items():
        if not axioms <= ALLOWED_AXIOMS:
            raise ValueError(f"unexpected axiom in {name}: {axioms}")
    return {
        "pin": assessment["pin"],
        "theorem_axioms": {k: sorted(v) for k, v in sorted(reports.items())},
        "independently_reviewed_human_status": assessment["checks"]["human_review"]["reviewed_status"],
        "assurance_levels": assessment["assurance_levels"],
        "rh_truth": "not_determined",
        "candidate_validity": "not_determined",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.log.read_text(), args.ledger), indent=2))


if __name__ == "__main__":
    main()
