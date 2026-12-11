"""Classify controlled ablation receipts without conflating build and semantics."""
import argparse
import json
import re

def classify(case):
    if not re.fullmatch(r"[0-9a-f]{40}", case.get("baseline_commit", "")):
        return "unknown"
    if case.get("baseline_build") != "pass" or not case.get("patch_sha256"):
        return "unknown"
    if case.get("environment_match") is not True:
        return "unknown"
    if case.get("post_build") == "fail":
        return "build_sensitive"  # not proof of mathematical necessity
    if case.get("post_build") != "pass":
        return "unknown"
    if case.get("contract") == "fail":
        return "semantic_regression"
    if case.get("contract") != "pass" or case.get("dependency_audit") != "pass":
        return "unknown"
    if case.get("trust_audit") != "pass":
        return "unknown"
    return "removal_verified"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", help="JSON array of independently verified receipts")
    args = parser.parse_args()
    with open(args.receipts, encoding="utf-8") as stream:
        cases = json.load(stream)
    print(json.dumps([{"id": c["id"], "outcome": classify(c)} for c in cases], indent=2))

if __name__ == "__main__":
    main()
