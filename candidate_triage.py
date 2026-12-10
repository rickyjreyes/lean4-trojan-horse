#!/usr/bin/env python3
"""Occurrence-level adversarial triage from a provenance-checked scan.

Source import reachability is NOT declaration dependence. An identity-shaped lemma
is NOT a circular proof. Novelty is never inferred from silence in search results.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
from validate_scan import rows
from corpus_scan import git

REGISTRY=Path(__file__).parent/"corpus/triage-reviews.json"
PREFIXES=("E01","E02","E04","V01","V02","V07","V08","V09")
def key(r):
    return (r["path"],r["blob"],r["line"],r["signature"])
def candidate(r):return r["signature"].startswith(PREFIXES)

def triage(directory, registry=REGISTRY, root=None):
    directory=Path(directory)
    summary=json.loads((directory/"summary.json").read_text())
    if not summary["complete_regular_source_scan"] or summary["errors"]:raise ValueError("incomplete source scan")
    repo,commit=summary["repository"],summary["commit"]
    with gzip.open(directory/"source-dependencies.json.gz","rt") as f:deps=json.load(f)
    if (deps["repository"],deps["commit"])!=(repo,commit):raise ValueError("dependency pin mismatch")
    reviews={}
    for r in json.loads(Path(registry).read_text()):
        if (r["repository"],r["commit"])!=(repo,commit):continue
        k=key(r)
        if k in reviews:raise ValueError("duplicate review key")
        if root is not None:
            blob=git(root,"rev-parse",commit+":"+r["path"]).decode().strip()
            if blob!=r["blob"]:raise ValueError("review blob mismatch")
            raw=git(root,"cat-file","blob",blob)
            if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=blob:
                raise ValueError("review source hash mismatch")
            lines=raw.decode().splitlines()
            if "\n".join(lines[r["context_start"]-1:r["context_end"]])!=r["context_excerpt"]:
                raise ValueError("review context mismatch")
        reviews[k]=r
    reachable=defaultdict(list)
    roots_by_closure=defaultdict(list)
    for r in deps["roots"]:
        if r.get("closure_key"):roots_by_closure[r["closure_key"]].append(r["root"])
    for k,c in deps["file_closures"].items():
        for f in c["flagged_files"]:
            reachable[f["path"]].extend(roots_by_closure[k])
    out=[];matched=set()
    for r in rows(directory/"candidates.jsonl.gz"):
        if not candidate(r):continue
        k=key(r);review=reviews.get(k)
        if review:matched.add(k)
        sig=r["signature"]
        # Only classify observed shape automatically. Do not grant a validity verdict.
        shape=("assumed_conclusion_shape" if sig.startswith(("E02","V08")) else
               "implication_parser_candidate" if sig.startswith("V01") else
               "constant_false_shape" if "constant_false" in sig else
               "constant_true_shape" if "constant_true" in sig else
               "reflexive_or_other_candidate")
        out.append({**r,"occurrence_id":hashlib.sha256(json.dumps([repo,commit,*k,r["column"],r.get("detail")],sort_keys=True).encode()).hexdigest(),
                    "shape":shape,"source_import_roots":sorted(set(reachable[r["path"]])),
                    "review_status":review["classification"] if review else "not_individually_adjudicated",
                    "prior_disclosure":review["prior_disclosure"] if review else "unverified",
                    "review_reason":review["reason"] if review else None,
                    "root_dependency":"not_established","headline_refutation":"not_established"})
    if set(reviews)!=matched:raise ValueError("review not found in candidate stream")
    expected=sum(v for k,v in summary["candidate_counts"].items() if k.startswith(PREFIXES))
    if len(out)!=expected:raise ValueError("candidate count mismatch")
    ids=[r["occurrence_id"] for r in out]
    if len(set(ids))!=len(ids):raise ValueError("duplicate occurrence identity")
    return {"repository":repo,"commit":commit,"occurrences":len(out),
            "source_import_reachable":sum(bool(r["source_import_roots"]) for r in out),
            "review_status_counts":dict(Counter(r["review_status"] for r in out)),
            "prior_disclosure_counts":dict(Counter(r["prior_disclosure"] for r in out)),
            "review_anchors_verified":root is not None,"confirmed_novel_headline_defects":None,
            "rows":out}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("directory",type=Path)
    p.add_argument("--git",type=Path);p.add_argument("--registry",type=Path,default=REGISTRY);a=p.parse_args()
    report=triage(a.directory,a.registry,a.git)
    (a.directory/"candidate-triage.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("CANDIDATE_TRIAGE",json.dumps({k:v for k,v in report.items() if k!="rows"}))
if __name__=="__main__":main()
