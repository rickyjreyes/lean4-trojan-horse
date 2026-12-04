#!/usr/bin/env python3
"""Host-controlled execution, bounded per target. Missing roots remain explicitly untested."""
import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from semantic_report import analyze

def main():
    target, base = sys.argv[1], Path(sys.argv[2]).resolve()
    r=next(x for x in json.loads((base/"corpus/semantic-targets.json").read_text()) if x["id"]==target)
    out=base/"results"
    rows=[]
    start=time.monotonic()
    budget=3600
    for i,root in enumerate(r["roots"]):
        rec={"root":root,"commit":r["commit"],"status":"not_run","confirmed_headline_defects":None}
        if time.monotonic()-start < budget:
            log=out/f"root-{i:04d}.log"
            args=["docker","run","--rm","--network","none","--cap-drop","ALL","--security-opt","no-new-privileges",
                  "--pids-limit","2048","--user",f"{os.getuid()}:{os.getgid()}","-e","HOME=/work/home",
                  "-e","PATH=/work/home/.elan/bin:/usr/local/bin:/usr/bin:/bin",
                  "-v",f"{base}:/audit:ro","-v",f"{base/'work'}:/work:rw","-w","/work",
                  "trojan-audit-runtime","python3","/audit/corpus/run_semantic_target.py","inspect",target,"--root-index",str(i)]
            with log.open("wb") as f:
                try:
                    p=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=min(1300,max(1,int(budget-time.monotonic()+start))))
                    code=p.returncode
                except subprocess.TimeoutExpired:
                    code=124
            rec.update(exit_code=code,status="failed_or_timed_out" if code else "unparsed")
            if code==0:
                try:
                    with log.open(encoding="utf-8") as f:
                        result=analyze(f, set(r["permitted_axioms"]))
                    if len(result["reports"])!=1 or result["reports"][0]["root"]!=root:
                        raise ValueError("unexpected audit roots")
                    report=result["reports"][0]
                    (out/f"root-{i:04d}.json").write_text(json.dumps(result,indent=2))
                    rec.update(status="structural_review_required" if report["analysis_complete"] else "incomplete_graph",
                               reachable_nodes=len(report["nodes"]),candidate_counts=report["candidate_counts"],
                               unapproved_axioms=report["unapproved_axioms"],graph_complete=report["graph_complete"])
                except Exception as e:
                    rec.update(status="invalid_receipt",error=str(e))
        rows.append(rec)
        (out/"summary.json").write_text(json.dumps({"target":target,"repository":r["repository"],"commit":r["commit"],
            "scope":"cache-assisted Lean environment inspection, not independent kernel replay or mathematical equivalence",
            "registered_roots":len(r["roots"]),"receipts":rows,"pending_roots":len(r["roots"])-len(rows)},indent=2)+"\n")
        print(root, rec["status"], rec.get("reachable_nodes"), flush=True)
    return 0 if all(x["status"]=="structural_review_required" for x in rows) else 2
if __name__=="__main__":
    raise SystemExit(main())
