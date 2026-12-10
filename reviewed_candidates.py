#!/usr/bin/env python3
"""Revalidate manually reviewed local semantic gaps against immutable AI-source hits."""
import argparse
import json
from pathlib import Path
from ai_scope import target_for, selected, verify_evidence
from corpus_scan import git
from validate_scan import rows

REGISTRY=Path(__file__).parent/"corpus/reviewed-candidates.json"

def validate(root,repo,commit,directory,target,registry=REGISTRY):
    verify_evidence(root,commit,target)
    entries=[r for r in json.loads(Path(registry).read_text()) if (r["repository"],r["commit"])==(repo,commit)]
    if len({r["id"] for r in entries})!=len(entries):raise ValueError("duplicate review id")
    wanted={(r["path"],r["line"],r["signature"],r["blob"]) for r in entries}
    hits=set()
    if wanted:
        for r in rows(Path(directory)/"candidates.jsonl.gz"):
            key=(r["path"],r["line"],r["signature"],r["blob"])
            if key in wanted:hits.add(key)
    results=[]
    for r in entries:
        key=(r["path"],r["line"],r["signature"],r["blob"])
        if not selected(r["path"],target) or key not in hits:raise ValueError("review not anchored to current scoped candidate")
        if git(root,"rev-parse",commit+":"+r["path"]).decode().strip()!=r["blob"]:
            raise ValueError("reviewed blob mismatch")
        lines=git(root,"cat-file","blob",r["blob"]).decode().splitlines()
        start,end=r["line"],r["end_line"]
        if not (1<=start<=end<=len(lines)) or "\n".join(lines[start-1:end])!=r["source_excerpt"]:
            raise ValueError("reviewed excerpt mismatch")
        results.append({**r,"evidence_status":"source_anchor_verified","headline_dependency":"not_established",
                        "kernel_witness":"not_checked","intentional_deception":"not_established"})
    return {"repository":repo,"commit":commit,"reviewed_local_findings":len(results),"reviews":results,
            "confirmed_headline_defects":None,"status":"reviewed_local_findings" if results else "no_registered_reviews"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True);p.add_argument("--reviews",type=Path,default=REGISTRY);a=p.parse_args()
    report=validate(a.root,a.repository,a.commit,a.directory,target_for(a.repository,a.commit),a.reviews)
    (a.directory/"reviewed-candidates.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("REVIEWED_CANDIDATES",report["reviewed_local_findings"])
if __name__=="__main__":main()
