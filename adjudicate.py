#!/usr/bin/env python3
"""Conservative root-level triage: never inflate source candidates into proof defects."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

def adjudicate(dependencies, contracts, finite, bounded):
    pin=(dependencies["repository"],dependencies["commit"])
    for r in (contracts,finite,bounded):
        if (r["repository"],r["commit"])!=pin:raise ValueError("evidence pin mismatch")
    byroot={}
    for c in contracts["reports"]:
        key=(c["scope"],c["root"])
        if key in byroot:raise ValueError("duplicate contract")
        byroot[key]=c
    roots=[]
    seen=set()
    for r in dependencies["roots"]:
        key=(r["scope"],r["root"])
        if key in seen:raise ValueError("duplicate root")
        seen.add(key)
        c=byroot.get(key)
        closure=dependencies["file_closures"].get(r.get("closure_key"),{})
        files=closure.get("flagged_files",[])
        tally=Counter()
        for f in files:tally.update(f["signatures"])
        if r["status"]!="source_import_reachability":status="root_unresolved"
        elif c is None:status="independent_contract_missing"
        elif c["verdict"]=="source_contract_match":status="source_match_kernel_and_semantics_unverified"
        elif c["verdict"]=="source_contract_difference":status="statement_difference_review_required"
        else:status="contract_check_inconclusive"
        roots.append({"scope":key[0],"root":key[1],"status":status,"contract_id":c.get("contract_id") if c else None,
                      "reachable_flagged_files":len(files),"reachable_candidate_counts":dict(tally),
                      "actual_theorem_dependency":"not_established","confirmed_mathematical_defect":None})
    unmatched=[c for k,c in byroot.items() if k not in seen]
    witnesses=[{"engine":engine,"contract_id":c.get("contract_id"),"witness":c["false_accept_witness"],
                "verdict":"predicate_witness_not_headline_refutation"}
               for engine,report in (("boolean",finite),("bounded",bounded))
               for c in report["reports"] if c.get("false_accept_witness") is not None]
    return {"repository":pin[0],"commit":pin[1],"roots":roots,"root_status_counts":dict(Counter(r["status"] for r in roots)),
            "unmatched_contracts":unmatched,"predicate_witnesses":witnesses,
            "confirmed_headline_defects":None,"mathematical_validity":"not_established",
            "note":"A reachable source flag or predicate counterexample does not prove the headline false. Missing evidence is not a pass."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("directory",type=Path);a=p.parse_args()
    with gzip.open(a.directory/"source-dependencies.json.gz","rt") as f:d=json.load(f)
    reports=[json.loads((a.directory/n).read_text()) for n in ("headline-contracts.json","finite-contracts.json","bounded-contracts.json")]
    result=adjudicate(d,*reports)
    (a.directory/"root-verdicts.json").write_text(json.dumps(result,indent=2)+"\n")
    print("ROOT_VERDICTS",json.dumps(result["root_status_counts"]))
if __name__=="__main__":main()
