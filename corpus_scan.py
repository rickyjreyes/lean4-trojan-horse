#!/usr/bin/env python3
"""Read all tracked Lean blobs from one pinned Git commit; never execute upstream code."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
from scan import mask

# Screening rules, not semantic adjudications. S07-S09 need elaboration or manual review.
RULES = {
    "S01_true": r"\bfun\s+[^=\n]{1,400}=>\s*(?:True|true)\b",
    "S02_false": r"\bfun\s+[^=\n]{1,400}=>\s*(?:False|false)\b",
    "S03_constant": r"\bfun\s+[^=\n]{1,400}=>\s*(?:\d+|none|Unit\.unit|id)\b",
    "S03_constant_unit": r"\bfun\s+[^=\n]{1,400}=>\s*\(\s*\)",
    "S04_degenerate": r"\b(?:State\s*:=\s*Unit|Fin\s+[01]\b|Empty\b|PEmpty\b)",
    "S05_assumption": r"\b(?:axiom|sorry|admit|sorryAx)\b",
    "S06_trivial": r"\b(?:False\.elim|by\s+trivial)\b",
    "S10_noncomputable": r"\b(?:noncomputable\s+def|Classical\.choose)\b",
    "S11_executable": r"\b(?:unsafe\s+def|implemented_by|native_decide)\b",
    "S12_heartbeat": r"\bset_option\s+maxHeartbeats\s+0\b",
    "extra_constant_predicate": r"\bProp\s*:=\s*(?:True|False)\b",
    "extra_accept": r"\b(?:accept|verify|valid|admissible)\s*:=\s*fun\s+[^=\n]{1,400}=>\s*(?:true|True)\b",
}
COMPILED = {k: re.compile(v) for k,v in RULES.items()}

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def inventory(root, commit):
    if git(root,"rev-parse",commit).decode().strip() != commit:
        raise ValueError("commit must be pinned to full SHA")
    for record in git(root,"ls-tree","-r","-z",commit).split(b"\0"):
        if not record:
            continue
        meta,path=record.split(b"\t",1)
        mode,kind,sha=meta.decode().split()
        if path.endswith(b".lean"):
            yield mode,kind,sha,path.decode("utf-8",errors="surrogateescape")

def candidates(source):
    clean=mask(source)
    # Avoid repeatedly counting newlines from the start of large generated files.
    from bisect import bisect_right
    starts=[0]+[m.end() for m in re.finditer("\n",clean)]
    for key,pattern in COMPILED.items():
        for m in pattern.finditer(clean):
            line=bisect_right(starts,m.start())
            yield {"signature":key,"line":line,"column":m.start()-starts[line-1]+1,
                   "end_line":bisect_right(starts,m.end()-1),"code":source[m.start():m.end()]}

def write_jsonl(stream,obj):
    stream.write(json.dumps(obj,ensure_ascii=True)+"\n")

def run(root,commit,output,repository,ai_target=None):
    output.mkdir(parents=True,exist_ok=True)
    tree=list(inventory(root,commit))
    total_paths=len(tree)
    if ai_target is not None:
        from ai_scope import selected, verify_evidence
        verify_evidence(root,commit,ai_target)
        tree=[row for row in tree if selected(row[3],ai_target)]
        if not tree:
            raise ValueError("AI provenance scope selected no Lean files")
    counts=Counter(); errors=[]; scanned=0; lines=0; byte_count=0
    unique=set()
    proc=subprocess.Popen(["git","-C",str(root),"cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        with gzip.open(output/"inventory.jsonl.gz","wt",encoding="utf-8") as inv, gzip.open(output/"candidates.jsonl.gz","wt",encoding="utf-8") as hits:
            for mode,kind,sha,path in tree:
                row={"path":path,"blob":sha,"mode":mode,"kind":kind}
                if kind!="blob" or mode=="120000":
                    row["status"]="not_regular_source"
                    errors.append(row.copy())
                    write_jsonl(inv,row)
                    continue
                try:
                    proc.stdin.write((sha+"\n").encode());proc.stdin.flush()
                    head=proc.stdout.readline().split()
                    if len(head)!=3 or head[1]!=b"blob":
                        raise RuntimeError("missing or invalid blob response")
                    size=int(head[2]);raw=proc.stdout.read(size)
                    if len(raw)!=size or proc.stdout.read(1)!=b"\n":
                        raise RuntimeError("incomplete blob")
                    if hashlib.sha1(b"blob "+str(size).encode()+b"\0"+raw).hexdigest()!=sha:
                        raise RuntimeError("blob hash mismatch")
                    source=raw.decode("utf-8")
                    nlines=len(source.splitlines())
                    row.update(status="scanned",bytes=size,lines=nlines,sha256=hashlib.sha256(raw).hexdigest())
                    scanned+=1;lines+=nlines;byte_count+=size;unique.add(sha)
                    for hit in candidates(source):
                        counts[hit["signature"]]+=1
                        write_jsonl(hits,{**hit,"path":path,"blob":sha})
                except UnicodeError as exc:
                    row.update(status="decode_error",error=str(exc));errors.append(row.copy())
                except Exception as exc:
                    row.update(status="read_error",error=str(exc));errors.append(row.copy())
                    write_jsonl(inv,row)
                    raise
                write_jsonl(inv,row)
    finally:
        proc.stdin.close();proc.stdout.close();proc.wait()
        summary={"repository":repository,"commit":commit,"tracked_lean_paths":len(tree),
                 "scanned_paths":scanned,"unique_scanned_blobs":len(unique),"lines":lines,
                 "bytes":byte_count,"candidate_counts":dict(counts),"errors":errors,
                 "complete_regular_source_scan":scanned==len(tree),
                 "semantic_dependency_analysis":"not_performed","confirmed_headline_defects":None,
                 "scope":"lexical candidates; overlaps possible; S07-S09 require structural analysis"}
        if ai_target is not None:
            summary.update(ai_provenance=ai_target, total_repository_lean_paths=total_paths,
                           out_of_scope_lean_paths=total_paths-len(tree))
        (output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
        print(json.dumps(summary))
    return 0 if scanned==len(tree) else 1

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("output",type=Path)
    p.add_argument("--repository",required=True)
    a=p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",a.commit):
        p.error("full SHA-1 commit required")
    raise SystemExit(run(a.root,a.commit,a.output,a.repository))
