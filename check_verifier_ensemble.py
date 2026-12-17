#!/usr/bin/env python3
"""Fail closed on missing theorem receipts, unauthorized axioms or wrong witnesses."""
import argparse
import json
from pathlib import Path
import re

THEOREMS = {
    "unanimous_iff_all",
    "unanimous_false_has_reject",
    "collective_sound_iff_rejection_coverage",
    "collective_prop_sound_iff_rejection_coverage",
    "one_sound_member_suffices",
    "collective_formal_soundness_and_fidelity",
    "proof_specific_rejection_coverage",
    "each_checker_formally_sound",
    "shared_checkers_pairwise_behaviorally_distinct",
    "arbitrary_ensemble_shared_specification_countermodel",
    "complementary_unsound_members_can_be_collectively_sound",
}
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
WITNESSES = {
    "ENSEMBLE_5 accepted=true formal=true intended=false",
    "ENSEMBLE_100 accepted=true formal=true intended=false",
}


def check(log):
    reports = {}
    for name, axioms in re.findall(
        r"^'VerifierEnsemble\.([^']+)' (?:does not depend on any axioms|"
        r"depends on axioms: \[([^\]]*)\])$", log, re.MULTILINE
    ):
        if name in reports:
            raise ValueError(f"duplicate theorem: {name}")
        reports[name] = {x.strip() for x in axioms.split(",") if x.strip()}
    if reports.keys() != THEOREMS:
        raise ValueError("missing or unexpected theorem axiom report")
    for name, axioms in reports.items():
        if not axioms <= ALLOWED:
            raise ValueError(f"unauthorized axiom in {name}: {axioms}")
    observed = [line for line in log.splitlines() if line.startswith("ENSEMBLE_")]
    if len(observed) != len(WITNESSES) or set(observed) != WITNESSES:
        raise ValueError("incorrect executable witness")
    return {
        "theorem_axioms": {k: sorted(v) for k, v in sorted(reports.items())},
        "executable_witnesses": sorted(observed),
        "scope": "abstract total Boolean decision model and finite circuits",
        "actual_kernel_defect": "not_established",
        "rh_candidate_validity": "not_determined",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.log.read_text()), indent=2))


if __name__ == "__main__":
    main()
