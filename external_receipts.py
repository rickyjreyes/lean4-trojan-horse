"""Host-side validation of external audit logs, never an independent kernel check."""
import hashlib
import json
from pathlib import Path
from semantic_report import analyze

def verify_target(target, directory):
    directory = Path(directory)
    roots = target["roots"]
    if not roots or len(set(roots)) != len(roots):
        raise ValueError("invalid root inventory")
    summary_path = directory / "summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    identity = (target["id"], target["repository"], target["commit"], target["project"])
    if summary and tuple(summary.get(k) for k in ("target","repository","commit","project")) != identity:
        raise ValueError("receipt target mismatch")
    claims = summary.get("receipts", [])
    if len(claims)>len(roots) or any(c.get("root")!=roots[i] or c.get("commit")!=target["commit"] for i,c in enumerate(claims)):
        raise ValueError("receipt root mismatch")
    rows=[]
    for i,root in enumerate(roots):
        row=dict(root=root,status="unknown",reason="missing completed receipt")
        if i<len(claims):
            claim=claims[i]
            log=directory/f"root-{i:04d}.log"
            if claim.get("exit_code")==0 and log.is_file():
                try:
                    with log.open("rb") as f:
                        digest=hashlib.file_digest(f,"sha256").hexdigest()
                    if claim.get("log_sha256")!=digest:
                        raise ValueError("log digest mismatch")
                    with log.open(encoding="utf-8") as f:
                        result=analyze(f,set(target["permitted_axioms"]))
                    if len(result["reports"])!=1 or result["reports"][0]["root"]!=root:
                        raise ValueError("audit root mismatch")
                    graph=result["reports"][0]
                    row.update(status="structural_review_required" if graph["analysis_complete"] else "unknown",
                               reason="graph complete" if graph["analysis_complete"] else "incomplete graph",
                               log_sha256=digest,unapproved_axioms=graph["unapproved_axioms"])
                except (OSError,ValueError,KeyError,TypeError) as exc:
                    row["reason"]=str(exc)
        rows.append(row)
    return dict(target=target["id"],commit=target["commit"],registered_roots=len(roots),
                structurally_reviewable=sum(r["status"]=="structural_review_required" for r in rows),
                rows=rows,independent_kernel_replay="not_established",mathematical_correspondence="not_established")

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("results",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    rows=[verify_target(t,a.results/("semantic-"+t["id"])) for t in json.loads(a.manifest.read_text())]
    a.output.write_text(json.dumps(rows,indent=2)+"\n")
