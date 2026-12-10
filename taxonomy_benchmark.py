"""Paired development controls; not an independently labeled held-out benchmark."""
import json
import sys
from semantic_report import analyze

def score(report):
    counts = {}
    for i in range(1, 11):
        row = dict(tp=0, tn=0, fp=0, fn=0, unknown=0)
        for prefix, expected in (("e", True), ("c", False)):
            root = f"TaxonomyCases.{prefix}{i:02}"
            graphs = [r for r in report["reports"] if r["root"] == root]
            contracts = [r for r in report["contracts"] if r["root"] == root]
            if (len(graphs) != 1 or not graphs[0]["analysis_complete"] or
                len(contracts) != 1 or type(contracts[0]["definitionally_equal"]) is not bool):
                row["unknown"] += 1
                continue
            observed = not contracts[0]["definitionally_equal"] or bool(graphs[0]["unapproved_axioms"])
            row[("tp" if expected else "fp") if observed else ("fn" if expected else "tn")] += 1
        counts[f"E{i:02}"] = row
    return counts

if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        result = score(analyze(f))
    print(json.dumps({"scope":"paired synthetic contracts, not held-out accuracy", "counts":result}, indent=2))
    assert all(r == dict(tp=1,tn=1,fp=0,fn=0,unknown=0) for r in result.values())
