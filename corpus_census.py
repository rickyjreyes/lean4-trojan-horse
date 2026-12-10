"""Read-only pinned Git tree census. No checkout, upstream build or hooks."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

SHA = re.compile(r"[0-9a-f]{40}")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
def git(root, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL="/dev/null")
    return subprocess.check_output(["git", "-C", str(root), "-c", "core.hooksPath=/dev/null",
                                    "-c", "protocol.file.allow=never", *args], env=env, timeout=600)

def tree_rows(data):
    for raw in data.split(b"\0"):
        if not raw:
            continue
        meta, path = raw.split(b"\t", 1)
        mode, kind, blob = meta.decode().split()
        if path.endswith(b".lean"):
            yield dict(path=path.decode("utf-8", "surrogateescape"), mode=mode, kind=kind, blob=blob)

def inspect(root, pin):
    commit = pin["commit"]
    if git(root, "rev-parse", commit).decode().strip() != commit:
        raise ValueError("commit mismatch")
    actual_tree = git(root, "rev-parse", commit+":").decode().strip()
    if pin.get("tree") and pin["tree"] != actual_tree:
        raise ValueError("tree mismatch")
    rows = list(tree_rows(git(root, "ls-tree", "-rz", commit)))
    if len({r["path"] for r in rows}) != len(rows):
        raise ValueError("duplicate path")
    regular = [r for r in rows if r["mode"] in ("100644","100755") and r["kind"]=="blob"]
    return dict(repository=pin["repository"], commit=commit, tree=actual_tree,
                role=pin.get("role"), status="tree_complete", paths=len(rows),
                regular_paths=len(regular), nonregular_paths=len(rows)-len(regular),
                blobs=sorted({r["blob"] for r in regular}), source_inspection="not_performed",
                accepted_roots="not_established")

def pins(base):
    rows=json.loads((base/"corpus/pinned.json").read_text())
    known={(r["repository"],r["commit"]) for r in rows}
    for r in json.loads((base/"corpus/ai-targets.json").read_text())["targets"]:
        if (r["repository"],r["commit"]) not in known:
            rows.append(dict(repository=r["repository"],commit=r["commit"],role="reported AI-generated"))
            known.add((r["repository"],r["commit"]))
    return rows

def summarize(records, expected):
    keys=[(r["repository"],r["commit"]) for r in records]
    if len(keys)!=len(set(keys)) or set(keys)!=set(expected):
        raise ValueError("census manifest mismatch")
    good=[r for r in records if r["status"]=="tree_complete"]
    blobs=set().union(*(set(r["blobs"]) for r in good))
    return dict(pinned_revisions=len(expected), complete_trees=len(good),
                paths=sum(r["paths"] for r in good),
                regular_paths=sum(r["regular_paths"] for r in good),
                nonregular_paths=sum(r["paths"]-r["regular_paths"] for r in good),
                globally_unique_regular_blobs=len(blobs),
                complete=len(good)==len(expected),
                unresolved=[r["repository"] for r in records if r["status"]!="tree_complete"],
                source_inspection="not_performed", accepted_root_coverage="unknown")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    rows=pins(Path(__file__).resolve().parent)
    records=[]
    a.output.mkdir(parents=True,exist_ok=True)
    for pin in rows:
        repo, commit=pin["repository"],pin["commit"]
        if not REPO.fullmatch(repo) or not SHA.fullmatch(commit):
            raise ValueError("invalid revision pin")
        try:
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                git(root,"init","--bare")
                git(root,"-c","remote.origin.promisor=true","-c","remote.origin.partialclonefilter=blob:none",
                    "fetch","--depth=1","--filter=blob:none","--no-tags",
                    "https://github.com/"+repo+".git",commit)
                record=inspect(root,pin)
        except (subprocess.SubprocessError, OSError, ValueError) as e:
            record=dict(repository=repo,commit=commit,status="unknown",reason=str(e))
        records.append(record)
        print(json.dumps({k:v for k,v in record.items() if k!="blobs"}),flush=True)
    report=summarize(records,[(r["repository"],r["commit"]) for r in rows])
    data=json.dumps(records,sort_keys=True).encode()
    (a.output/"trees.json").write_bytes(data)
    report["trees_sha256"]=hashlib.sha256(data).hexdigest()
    (a.output/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CENSUS",json.dumps(report),flush=True)
    # Incomplete external evidence must not be reported as a complete census.
    return 0 if report["complete"] else 2
if __name__=="__main__":
    raise SystemExit(main())

