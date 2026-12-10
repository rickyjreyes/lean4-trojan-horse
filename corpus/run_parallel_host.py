#!/usr/bin/env python3
"""Host-controlled execution, bounded per target. Missing roots remain explicitly untested."""
import hashlib, json, os, subprocess, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from semantic_report import analyze

def main():
    target, base = sys.argv[1], Path(sys.argv[2]).resolve()
    r=next(x for x in json.loads((base/"corpus/semantic-targets.json").read_text()) if x["id"]==target)
    if not r["roots"] or len(set(r["roots"])) != len(r["roots"]):
        raise ValueError("empty or duplicate root manifest")
    contracts=json.loads((base/"corpus/headline-contracts.json").read_text())
    out=base/"results"
    rows=[]
    start=time.monotonic()
    budget=3600
    for i,root in enumerate(r["roots"]):
        rec={"root":root,"commit":r["commit"],"status":"not_run","confirmed_headline_defects":None}
        if time.monotonic()-start < budget:
            log=out/f"root-{i:04d}.log"
            container="trojan-"+uuid.uuid4().hex
            args=["docker","run","--rm","--name",container,"--network","none","--cap-drop","ALL","--security-opt","no-new-privileges",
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
                finally:
                    subprocess.run(["docker","rm","-f",container],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30,check=False)
            with log.open("rb") as f:
                rec["log_sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
            rec.update(exit_code=code,status="failed_or_timed_out" if code else "unparsed")
            if code==0:
                try:
                    with log.open(encoding="utf-8") as f:
                        result=analyze(f, set(r["permitted_axioms"]))
                    if len(result["reports"])!=1 or result["reports"][0]["root"]!=root:
                        raise ValueError("unexpected audit roots")
                    report=result["reports"][0]
                    matched=[c for c in contracts if (c["repository"],c["commit"],c["scope"],c["root"])==
                             (r["repository"],r["commit"],r["project"]+"/src",root)]
                    if len(matched)>1:raise ValueError("ambiguous registered contract")
                    events=result["contracts"]
                    if matched:
                        if len(events)!=1 or events[0]["root"]!=root or not isinstance(events[0]["definitionally_equal"],bool):
                            raise ValueError("missing or invalid contract event")
                        rec.update(contract_id=matched[0]["id"],
                                   contract_status="definitionally_equal_in_loaded_environment" if events[0]["definitionally_equal"]
                                   else "not_definitionally_equal_review_required")
                    elif events:
                        raise ValueError("unexpected contract event")
                    else:rec["contract_status"]="not_registered"
                    rec["mathematical_validity"]="not_established"
                    (out/f"root-{i:04d}.json").write_text(json.dumps(result,indent=2))
                    rec.update(status="structural_review_required" if report["analysis_complete"] else "incomplete_graph",
                               reachable_nodes=len(report["nodes"]),candidate_counts=report["candidate_counts"],
                               unapproved_axioms=report["unapproved_axioms"],graph_complete=report["graph_complete"],
                               analysis_complete=report["analysis_complete"],
                               trust_flags=[n for n,v in report["nodes"].items() if v.get("unsafe") or v.get("partial")])
                except Exception as e:
                    rec.update(status="invalid_receipt",error=str(e))
        rows.append(rec)
        (out/"summary.json").write_text(json.dumps({"target":target,"repository":r["repository"],"commit":r["commit"],"project":r["project"],
            "scope":"cache-assisted Lean environment inspection, not independent kernel replay or mathematical equivalence",
            "registered_roots":len(r["roots"]),"receipts":rows,"pending_roots":len(r["roots"])-len(rows)},indent=2)+"\n")
        print(root, rec["status"], rec.get("reachable_nodes"), flush=True)
    return 0 if rows and len(rows)==len(r["roots"]) and all(x["status"]=="structural_review_required" for x in rows) else 2
if __name__=="__main__":
    raise SystemExit(main())

