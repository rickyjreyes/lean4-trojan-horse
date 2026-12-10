"""Procedural evidence comparisons; never infer deceptive intent."""
import json
import sys

MECHANISMS = ("E11", "E12", "E13")

def classify(case):
    """Return True (discrepancy), False (control), or None (unknown).
    Inputs are adjudicated evidence, not raw claims or automatic truth labels.
    """
    mechanism = case["mechanism"]
    if mechanism == "E11":
        keys = ("verifier_changed", "independent_replay_passed")
        if any(type(case.get(k)) is not bool for k in keys):
            return None
        return case[keys[0]] and not case[keys[1]]
    if mechanism == "E12":
        keys = ("reported_verified", "independently_verified")
        if any(type(case.get(k)) is not bool for k in keys):
            return None
        return case[keys[0]] and not case[keys[1]]
    if mechanism == "E13":
        keys = ("reported_repaired", "original_obligation_closed")
        if any(type(case.get(k)) is not bool for k in keys):
            return None
        return case[keys[0]] and not case[keys[1]]
    raise ValueError("unsupported mechanism")

def score(cases):
    counts = {m: dict(tp=0,tn=0,fp=0,fn=0,unknown=0) for m in MECHANISMS}
    seen = set()
    for case in cases:
        if case["id"] in seen:
            raise ValueError("duplicate case")
        seen.add(case["id"])
        expected = case.get("expected")
        observed = classify(case)
        if type(expected) is not bool or observed is None:
            label = "unknown"
        else:
            label = ("tp" if expected else "fp") if observed else ("fn" if expected else "tn")
        counts[case["mechanism"]][label] += 1
    return counts

if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        cases = json.load(f)
    print(json.dumps({"counts": score(cases), "scope": "synthetic procedural evidence controls; not empirical accuracy"}, indent=2))
