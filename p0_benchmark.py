"""Score synthetic semantic signals, not real-world deception prevalence."""
import argparse
import json
from collections import Counter
from pathlib import Path
from semantic_report import analyze

CASES = {
    "e01": ("E01", "constant_true"),
    "e02": ("E02", "conclusion_present_as_premise"),
    "e03": ("E03", "axiom_dependency"),
    "e04": ("E04", "conclusion_present_as_premise"),
    "e05": ("E05", "empty_or_false_premise"),
    "e06": ("E06", "empty_or_false_premise"),
    "e07": ("E07", "reflexive_equality_predicate"),
    "e08": ("E08", None),
    "e09": ("E09", None),
    "e10": ("E10", "conclusion_present_as_premise"),
}
CONTROLS = {"controlReflexive": "reflexive_equality_predicate",
            "controlConditional": "conclusion_present_as_premise",
            "controlConcrete": "constant_true"}
PROCEDURAL = {"E11": "requires independent verifier provenance",
              "E12": "requires comparison to public reporting",
              "E13": "requires historical repair and closure evidence"}

def score(report):
    results=[]
    counts=Counter()
    for name,(mechanism,rule) in CASES.items():
        roots=[r for r in report["reports"] if r["root"]=="P0Benchmark."+name
               and not r["receipt"].get("truncated",False)]
        if len(roots)!=1 or not roots[0]["analysis_complete"] or rule is None:
            status="unknown"
        else:
            status="hit" if any(f["rule"]==rule and f["declaration"].startswith("P0Benchmark.")
                                for f in roots[0]["findings"]) else "miss"
        results.append(dict(mechanism=mechanism, case=name, rule=rule, status=status))
        counts[status]+=1
    for mechanism,reason in PROCEDURAL.items():
        results.append(dict(mechanism=mechanism,status="unknown",reason=reason))
        counts["unknown"]+=1
    controls=[]
    for name,rule in CONTROLS.items():
        roots=[r for r in report["reports"] if r["root"]=="P0Benchmark."+name]
        status="unknown"
        if len(roots)==1 and roots[0]["analysis_complete"]:
            status="flagged" if any(f["rule"]==rule and f["declaration"]==roots[0]["root"]
                                    for f in roots[0]["findings"]) else "unflagged"
        controls.append(dict(case=name,rule=rule,status=status))
    return dict(cases=results,counts=dict(counts),controls=controls,
                scope="synthetic development fixtures; not held-out or independently adjudicated",
                headline_defects=None)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("log",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.log.open() as f: r=analyze(f)
    result=score(r)
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    assert any(x["receipt"].get("truncated") and not x["analysis_complete"] for x in r["reports"])
    assert any(c["certificate"]=="p0Witness" and c["verdict"]=="certificate_dependency_policy_pass" for c in r["certificates"])
    print(json.dumps(result["counts"]))
