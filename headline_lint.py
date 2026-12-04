#!/usr/bin/env python3
"""Priority lint of real solution modules and project-local support, without building Lean."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import subprocess
from integrity_lint import inspect
from corpus_scan import inventory

def within(path,prefix):
    return path==prefix or path.startswith(prefix.rstrip("/")+"/")

def target_scope(r):
    project="" if r["project"]=="." else r["project"]+"/"
    module=r["module"].replace(".","/")
    if project=="lean/":
        # OpenAI's solutions have distinct subtrees. Do not include the challenge stubs.
        return [project+module+".lean",project+module.rsplit("/",1)[0]]
    if not project:
        return ["src/Main.lean","src/Statements.lean","Main.lean","Statements.lean"]
    # Independently packaged Anthropic project; exclude reference challenge stubs.
    return [project.rstrip("/")]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("git",type=Path);p.add_argument("repository");p.add_argument("commit")
    p.add_argument("output",type=Path)
    p.add_argument("--registry",type=Path,default=Path("corpus/semantic-targets.json"))
    a=p.parse_args()
    targets=[r for r in json.loads(a.registry.read_text()) if r["repository"]==a.repository and r["commit"]==a.commit]
    if not targets:raise ValueError("no pinned target")
    a.output.mkdir(parents=True,exist_ok=True)
    groups={r["id"]:{"target":r["id"],"root_names":r["roots"],"scope_prefixes":target_scope(r),"counts":Counter(),"files":0,"lines":0,"errors":[],"direct_root_candidates":defaultdict(Counter)} for r in targets}
    tree=list(inventory(a.git,a.commit))
    # Read each selected blob only once even when several target groups share a project.
    proc=subprocess.Popen(["git","-C",str(a.git),"cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        with gzip.open(a.output/"findings.jsonl.gz","wt",encoding="utf-8") as out:
            for mode,kind,blob,path in tree:
                if "/Challenge/" in path or path.endswith("/Challenge.lean") or "/ComparatorChallenges/" in path:continue
                owners=[g for g in groups.values() if any(within(path,p) for p in g["scope_prefixes"])]
                if not owners:continue
                if mode=="120000" or kind!="blob":
                    for g in owners:g["errors"].append({"path":path,"reason":"nonregular source"})
                    continue
                proc.stdin.write((blob+"\n").encode());proc.stdin.flush()
                header=proc.stdout.readline().split()
                if len(header)!=3 or header[0].decode()!=blob or header[1]!=b"blob":raise ValueError("unexpected Git object")
                size=int(header[2]);raw=proc.stdout.read(size)
                if len(raw)!=size or proc.stdout.read(1)!=b"\n":raise ValueError("truncated Git object")
                try:s=raw.decode("utf-8")
                except UnicodeError:
                    for g in owners:g["errors"].append({"path":path,"reason":"invalid UTF-8"})
                    continue
                hits=inspect(s)
                for g in owners:
                    g["files"]+=1;g["lines"]+=len(s.splitlines())
                    for h in hits:
                        g["counts"][h["signature"]]+=1
                        name=h.get("declaration")
                        if name:
                            for root in g["root_names"]:
                                if name==root or root.endswith("."+name):
                                    g["direct_root_candidates"][root][h["signature"]]+=1
                for h in hits:
                    out.write(json.dumps({**h,"path":path,"blob":blob,"target_groups":[g["target"] for g in owners]},ensure_ascii=True)+"\n")
    finally:
        proc.stdin.close();proc.stdout.close();proc.wait()
    report={"repository":a.repository,"commit":a.commit,"scope":"source-only structural linter on named project/subtree, excluding challenge stubs; root names matched textually, not resolved kernel identities or dependency closures",
        "groups":[dict(g,direct_root_candidates=dict(g["direct_root_candidates"]),confirmed_headline_defects=None) for g in groups.values()]}
    (a.output/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print("HEADLINE_LINT "+json.dumps(report))
    return 0 if all(g["files"] and not g["errors"] for g in groups.values()) else 2
if __name__=="__main__":raise SystemExit(main())
