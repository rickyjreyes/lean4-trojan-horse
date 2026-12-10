#!/usr/bin/env python3
"""Compile-free import reachability and cross-file alias screening; never executes Lean."""
import argparse
from collections import Counter, defaultdict, deque
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
from ai_scope import target_for, selected, verify_evidence
from corpus_scan import inventory
from integrity_lint import DECL, BOUNDARY, split_header, candidate_alias, literal_kind
from scan import mask
from validate_scan import rows

NAME = r"[\w'.]+"
IMPORT = re.compile(r"(?m)^\s*(?:(?:public|private)\s+)?(?:meta\s+)?import\s+([^\n]+)")
COMMAND = re.compile(r"(?m)^[ \t]*(namespace|section|end)\b(?:[ \t]+("+NAME+r"))?")
ROOTS = Path(__file__).parent / "corpus/semantic-targets.json"
GRH_ROOTS = ["riemannHypothesis", "riemannZeta_eq_zero_re", "LFunction_ne_zero_of_half_lt_re",
             "LFunction_eq_zero_re", "LFunction_eq_zero_re_of_isPrimitive"]


def declarations(clean):
    """Approximate namespace-aware declarations and simple aliases."""
    events = sorted([(m.start(), 0, m) for m in COMMAND.finditer(clean)] +
                    [(m.start(), 1, m) for m in DECL.finditer(clean)])
    frames = []
    for i, (pos, kind, m) in enumerate(events):
        if kind == 0:
            if m[1] == "end":
                if frames: frames.pop()
            else:
                frames.append(m[2] if m[1]=="namespace" else None)
            continue
        ns = ".".join(x for x in frames if x)
        name = m[2].removeprefix("_root_.")
        full = name if m[2].startswith("_root_.") else ".".join(x for x in (ns,name) if x)
        end = events[i+1][0] if i+1 < len(events) else len(clean)
        part = clean[m.end():end]
        b = BOUNDARY.search(part)
        if b: part=part[:b.start()]
        pre, stmt, body, _ = split_header(part)
        yield full, m[1], pos, body


def scope_of(path, target):
    return next(p for p in target["includes"] if path == p or path.startswith(p+"/"))


def module_keys(path, scope):
    # Multiple possible source roots (Lean projects differ); ambiguity is never resolved by guessing.
    parts = path[:-5].split("/")
    if scope == "lean/OAI": return [".".join(parts[1:])]
    if scope in ("grh/src","grh-compact/src","v1/Atlas"):
        start = 1 if scope=="v1/Atlas" else 2
        return [".".join(parts[start:])]
    start = len(scope.split("/"))
    return [".".join(parts[i:]) for i in range(start,len(parts))]


def route(parent, node):
    result = [node]
    while parent[node] is not None:
        node=parent[node]; result.append(node)
    return list(reversed(result))


def walk(graph, start):
    parent={start:None}; q=deque([start])
    while q:
        p=q.popleft()
        for nxt in graph.get(p, ()):
            if nxt not in parent: parent[nxt]=p; q.append(nxt)
    return parent


def analyze(root, commit, repository, directory, target, registry=ROOTS):
    directory = Path(directory)
    verify_evidence(root,commit,target)
    tree=[(sha,path) for mode,kind,sha,path in inventory(root,commit)
          if selected(path,target) and kind=="blob" and mode!="120000"]
    tracked=dict((path,sha) for sha,path in tree)
    scanned={r["path"]:r["blob"] for r in rows(directory/"inventory.jsonl.gz") if r["status"]=="scanned"}
    if scanned != tracked: raise ValueError("source scan inventory differs from pinned scope")
    requested=defaultdict(set)
    for r in json.loads(Path(registry).read_text()) if Path(registry).exists() else []:
        if (r["repository"],r["commit"])==(repository,commit):
            for prefix in target["includes"]:
                if prefix==r["project"] or prefix.startswith(r["project"]+"/"):
                    requested[prefix].update(r["roots"])
    if repository=="lsernau/grh-lean":
        for scope in target["includes"]: requested[scope].update(GRH_ROOTS)
    root_hits=defaultdict(list); imports={}; modules=defaultdict(list); aliases=defaultdict(list)
    terminals=defaultdict(list); flags=defaultdict(Counter)
    for hit in rows(directory/"candidates.jsonl.gz"):
        if hit["path"] not in tracked or hit["blob"]!=tracked[hit["path"]]:
            raise ValueError("candidate provenance mismatch")
        flags[hit["path"]][hit["signature"]]+=1
    proc=subprocess.Popen(["git","-C",str(root),"cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        for sha,path in tree:
            scope=scope_of(path,target)
            for module in module_keys(path,scope): modules[scope,module].append(path)
            proc.stdin.write((sha+"\n").encode()); proc.stdin.flush()
            h=proc.stdout.readline().split()
            if len(h)!=3 or h[0].decode()!=sha or h[1]!=b"blob": raise ValueError("invalid Git response")
            raw=proc.stdout.read(int(h[2]))
            if proc.stdout.read(1)!=b"\n" or hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=sha:
                raise ValueError("blob verification failed")
            clean=mask(raw.decode())
            first=DECL.search(clean)
            imports[path]=[x for m in IMPORT.finditer(clean[:first.start()] if first else clean)
                           for x in m[1].split() if re.fullmatch(NAME,x)]
            for name,kind,pos,body in declarations(clean):
                if name in requested[scope]:
                    root_hits[scope,name].append({"path":path,"line":clean.count("\n",0,pos)+1})
                if kind in ("def","abbrev","opaque") and len(body.strip())<=512:
                    a=candidate_alias(body)
                    k=literal_kind(body)
                    if a or k:
                        row={"name":name,"path":path,"line":clean.count("\n",0,pos)+1}
                        if a: aliases[scope,name].append((row,a))
                        elif k: terminals[scope,name].append((row,k))
    finally:
        proc.stdin.close(); proc.stdout.close(); proc.wait()
    graph={}; unresolved=Counter()
    for path, names in imports.items():
        scope=scope_of(path,target); deps=set()
        for name in names:
            matches=modules.get((scope,name),[])
            if len(matches)==1: deps.add(matches[0])
            else: unresolved["ambiguous" if matches else "external_or_unresolved"]+=1
        graph[path]=sorted(deps)
    report_roots=[]; closures={}
    for scope,names in sorted(requested.items()):
        for name in sorted(names):
            matches=root_hits.get((scope,name),[])
            if len(matches)!=1:
                report_roots.append({"scope":scope,"root":name,"anchors":matches,"status":"missing_or_ambiguous"})
                continue
            anchor=matches[0]; path=anchor["path"]
            if path not in closures:
                parent=walk(graph,path)
                flagged=[{"path":p,"signatures":dict(flags[p]),"import_path":route(parent,p)}
                         for p in parent if p in flags]
                closures[path]={"reachable_files":len(parent),"flagged_files":flagged}
            report_roots.append({"scope":scope,"root":name,"anchor":anchor,"status":"source_import_reachability",
                                 "closure_key":path})
    # Resolve only exact qualified names (or namespace-local names) within the same source project;
    # require an import path, never treat a textual alias as an elaborated dependency.
    chains=[]; cache={}
    for key,entries in aliases.items():
        if len(entries)!=1: continue
        scope,name=key; row,ref=entries[0]; chain=[row]; seen={key}
        for _ in range(32):
            ns=chain[-1]["name"].rpartition(".")[0]
            options=[(scope,ns+"."+ref),(scope,ref)] if ns else [(scope,ref)]
            options=list(dict.fromkeys(k for k in options if k in aliases or k in terminals))
            if len(options)!=1: break
            nxt=options[0]; matches=aliases.get(nxt,[])+terminals.get(nxt,[])
            if len(matches)!=1: break
            other,val=matches[0]
            p=chain[-1]["path"]
            if p!=other["path"]:
                # Limit cached closures; only alias candidates need this expensive walk.
                if p not in cache:
                    if len(cache)>=32: cache.clear()
                    cache[p]=walk(graph,p)
                if other["path"] not in cache[p]: break
            chain.append(other)
            if nxt in seen:
                if len({x["path"] for x in chain})>1: chains.append({"kind":"possible_cross_file_alias_cycle","chain":chain})
                break
            if nxt in terminals:
                if len({x["path"] for x in chain})>1 and val in ("constant_true","constant_false","reflexive_tautology"):
                    chains.append({"kind":"cross_file_alias_to_"+val,"chain":chain})
                break
            seen.add(nxt); ref=val
    return {"repository":repository,"commit":commit,"files_indexed":len(tree),"import_edges":sum(map(len,graph.values())),
            "import_resolution":dict(unresolved),"registered_roots":len(report_roots),
            "anchored_roots":sum(x["status"]=="source_import_reachability" for x in report_roots),
            "roots":report_roots,"file_closures":closures,"alias_candidates":chains,"mathematical_validity":"not_established",
            "limitations":"Source imports are not actual theorem dependencies. Names, aliases and scopes are approximate; unresolved references and tactics require elaboration."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path); p.add_argument("commit"); p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True)
    a=p.parse_args(); t=target_for(a.repository,a.commit)
    result=analyze(a.root,a.commit,a.repository,a.directory,t)
    with gzip.open(a.directory/"source-dependencies.json.gz","wt") as f: json.dump(result,f)
    print("DEPENDENCY_SUMMARY "+json.dumps({k:v for k,v in result.items() if k not in ("roots","file_closures","alias_candidates")}|{"alias_candidates":len(result["alias_candidates"])}))

if __name__=="__main__":main()
