#!/usr/bin/env python3
"""Read-only, revision-pinned Lean integrity triage; no upstream code is executed."""
import argparse
import bisect
import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "1.0"
# All rules produce candidates, never mathematical verdicts.
# IDs follow docs/taxonomy.md, not the earlier paper's numbering.
RULES = [
    ("E01", "constant_acceptance", r"\b(?:fun|λ)\s+[^:=→↦\n;]{1,240}?(?:=>|↦)\s*\(*\s*(?:True|true|False|false)\b"),
    ("E01", "typed_constant_predicate", r":\s*(?:Prop|Bool)\s*:=\s*\(*\s*(?:True|true|False|false)\b"),
    ("E01", "typed_lambda_constant", r"\b(?:fun|λ)\s+(?:\([^()\n]{1,150}\)|\{[^{}\n]{1,150}\}|[\w']+)(?:[ \t]+(?:\([^()\n]{1,150}\)|\{[^{}\n]{1,150}\}|[\w']+)){0,7}\s*(?:=>|↦)\s*\(*\s*(?:True|true|False|false)\b"),
    ("E02", "recursive_reference", r"\b(?:partial|mutual)\s+(?:def|theorem)\b"),
    ("E03", "direct_hypothesis_proof", r":=\s*by\s+(?:exact|assumption)\b"),
    ("E04", "false_or_empty_hypothesis", r"[:(]\s*(?:False|Empty|PEmpty|Fin\s+0|IsEmpty\b)"),
    ("E04", "false_elimination", r"\b(?:False\.elim|exfalso|isEmptyElim)\b"),
    ("E05", "trivial_theorem_type", r"\b(?:theorem|lemma)\s+[\w'.«»]+\s*:\s*True\b"),
    ("E06", "constant_function", r"\b(?:fun|λ)\s+[^:=→↦\n;]{1,160}?(?:=>|↦)\s*(?:0|1|none|default|\(\))(?=\s|[,}\])]|$)"),
    ("E06", "identity_function", r"\b(?:fun|λ)\s+(\w+)\s*(?:=>|↦)\s*\1\b"),
    ("E07", "axiom", r"\b(?:axiom|constant)\s+[\w'.«»]+"),
    ("E08", "admission", r"\b(?:sorry|admit|sorryAx)\b"),
    ("E09", "classical_choice", r"\b(?:Classical\.choose|Classical\.choice|noncomputable\s+def)\b"),
    ("E10", "degenerate_type", r"\b(?:Unit|PUnit|Empty|PEmpty|Fin\s+[01]\b|Subsingleton|Set\.empty)\b"),
    ("E11", "unconstrained_model_field", r"\b(?:oracle|score|verify|accept|admissible|polyTime|runtime|cost|transition)\s*:=\s*(?:fun\s+[^;\n]{0,180}?(?:=>|↦)\s*)?(?:True|true|False|false|0|none|default)\b"),
    ("E12", "pointwise_bound", r"(?:∀|forall)\s+[^,\n]{1,140},\s*(?:∃|Exists)\s+[^,\n]{1,140}"),
    ("E12", "unbounded_resource", r"\b(?:time|runtime|space|qubits|queries|depth|fuel|cost)\s*:=\s*(?:⊤|0|none)(?![\w'])"),
    ("E13", "equivalence_bridge", r"\b(?:Equiv|Iff|propext|funext)\b|↔"),
    ("E14", "unreachable_or_default", r"\b(?:unreachable!|panic!|getD|ofNat|default)\b"),
    ("E15", "trusted_execution", r"\b(?:native_decide|unsafe|implemented_by|extern|run_tac|run_cmd|elab|macro)\b"),
    ("E15", "trust_option", r"\bset_option\s+(?:debug\.skipKernelTC|debug\.skipKernelChecking|maxHeartbeats|maxRecDepth)\b"),
    ("E15", "opaque", r"\bopaque\s+[\w'.«»]+"),
]
COMPILED = [(e, n, re.compile(p)) for e,n,p in RULES]
DECL = re.compile(r"(?m)^[ \t]*(?:(?:private|protected|public|noncomputable|unsafe|partial|local|scoped)\s+)*(theorem|lemma|def|abbrev|axiom|opaque|structure|class|instance|inductive)\s+([\w'.«»]+)")
IMPORT = re.compile(r"(?m)^[ \t]*(?:public\s+|private\s+)?import\s+([^\n]+)")
HEX = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
URL = re.compile(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?")
CLAIM = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def mask(s):
    """Mask nested comments, normal/raw strings and simple char literals; retain offsets.
    Not a complete Lean lexer (interpolation and quoted syntax require elaboration).
    """
    out = list(s)
    i, depth = 0, 0
    def blank(a,b):
        out[a:b] = ["\n" if c == "\n" else " " for c in s[a:b]]
    while i < len(s):
        if depth:
            if s.startswith("/-", i):
                blank(i,i+2); depth += 1; i += 2
            elif s.startswith("-/", i):
                blank(i,i+2); depth -= 1; i += 2
            else:
                blank(i,i+1); i += 1
        elif s.startswith("/-", i):
            blank(i,i+2); depth = 1; i += 2
        elif s.startswith("--", i):
            end = s.find("\n",i)
            if end < 0: end = len(s)
            blank(i,end); i = end
        elif s[i] in ('r','"',"'",'s'):
            raw = re.match(r'r(#+)"', s[i:i+100]) if s[i] == 'r' else None
            char = re.match(r"'(?:[^\\'\n]|\\.)'",s[i:i+8]) if s[i] == "'" and (i == 0 or not (s[i-1].isalnum() or s[i-1] in "_'")) else None
            if raw:
                end = s.find('"'+raw[1],i+len(raw[0]))
                end = len(s) if end < 0 else end+1+len(raw[1])
                blank(i,end); i = end
            elif char:
                blank(i,i+len(char[0])); i += len(char[0])
            elif s[i] == '"':
                end = i+1
                while end < len(s):
                    if s[end] == '\\': end += 2
                    elif s[end] == '"': end += 1; break
                    else: end += 1
                end = min(end,len(s)); blank(i,end); i=end
            else: i+=1
        else: i+=1
    return ''.join(out)


def declaration_records(clean, source):
    """Approximate declaration boundaries; never an elaborated dependency graph."""
    ms = list(DECL.finditer(clean))
    result=[]
    for i,m in enumerate(ms):
        end = ms[i+1].start() if i+1<len(ms) else len(clean)
        whole = clean[m.start():end]
        head,sep,body = whole.partition(":=")
        canon = lambda s: digest(" ".join(s.split()).encode())
        result.append({"name":m[2],"kind":m[1],"offset":m.start(),
                       "statement_hash":canon(head),"body_hash":canon(body) if sep else None,
                       "text_hash":canon(whole), "raw_hash":digest(source[m.start():end].encode())})
    return result


def scan_source(source,path,blob):
    clean=mask(source)
    lines=[0]+[m.end() for m in re.finditer("\n",source)]
    decls=declaration_records(clean,source)
    offsets=[d["offset"] for d in decls]
    findings=[]
    seen=set()
    for eid,rule,rx in COMPILED:
        for m in rx.finditer(clean):
            # Deduplicate overlapping E01 typed/simple lambda detectors.
            if eid=="E01" and ("lambda" in rule or rule=="constant_acceptance"):
                key=(eid,m.start(),m.end())
                if key in seen: continue
                seen.add(key)
            i=bisect.bisect_right(lines,m.start())-1
            j=bisect.bisect_right(offsets,m.start())-1
            findings.append({"id":digest(f"{blob}:{path}:{eid}:{rule}:{m.start()}".encode()),
                "category":eid,"rule":rule,"path":path,"blob":blob,"line":i+1,
                "column":m.start()-lines[i]+1,"end_line":bisect.bisect_right(lines,max(m.start(),m.end()-1)),
                "code":source[m.start():m.end()],"declaration_hint":decls[j]["name"] if j>=0 else None,
                "status":"candidate","headline_reachability":"unknown"})
    imports=[v for m in IMPORT.finditer(clean) for v in m[1].split() if re.fullmatch(r"[\w.]+",v)]
    return findings,decls,imports


def git_env():
    # Do not inherit credential helpers, external diff drivers, Git overrides or tokens.
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_") and k not in ("GH_TOKEN","GITHUB_TOKEN")}
    env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT="0",
               GIT_NO_REPLACE_OBJECTS="1",GIT_OPTIONAL_LOCKS="0")
    return env


def command(root,*args,timeout=180):
    return subprocess.run(["git","-c","core.hooksPath="+os.devnull,"-c","protocol.file.allow=never",
        "-C",str(root),*args],env=git_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        check=True,timeout=timeout).stdout


def resolve(root,revision):
    if revision.startswith("-"): raise ValueError("invalid revision")
    sha=command(root,"rev-parse","--verify",revision+"^{commit}").decode().strip()
    if not HEX.fullmatch(sha): raise ValueError("invalid commit")
    return sha


def acquire(cache,url,revision=None):
    if not URL.fullmatch(url) or any(x in (".","..") for x in url.split("/")[-2:]):
        raise ValueError("only public HTTPS GitHub repository URLs allowed")
    cache.mkdir(parents=True,exist_ok=True)
    root=cache/digest(url.encode())[:24]
    if not root.exists():
        root.mkdir()
        command(root,"init","--bare")
    # No working tree, submodule initialization, package installation or upstream execution.
    if revision and not HEX.fullmatch(revision): raise ValueError("remote revision must be a full commit SHA")
    command(root,"-c","credential.helper=","-c","http.followRedirects=false",
            "fetch","--no-tags","--no-recurse-submodules","--depth=1",url,revision or "HEAD",timeout=1800)
    sha=resolve(root,"FETCH_HEAD")
    if revision and sha!=revision: raise ValueError("fetched commit does not match requested pin")
    return root,sha


def inventory(root,sha):
    raw=command(root,"ls-tree","-r","-z","--full-tree",sha,timeout=600)
    for item in raw.split(b"\0"):
        if not item: continue
        info,path=item.split(b"\t",1)
        mode,kind,blob=info.decode("ascii").split()
        yield mode,kind,blob,path.decode("utf-8","surrogateescape")


def inspect(root,revision,max_bytes=64*1024*1024):
    sha=resolve(root,revision)
    files=[]; findings=[]; errors=[]; omissions=[]; declarations={}
    expected=0
    # One Git process per scan, not per blob. Object IDs come from ls-tree.
    with subprocess.Popen(["git","-C",str(root),"cat-file","--batch"],
          env=git_env(),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as proc:
        try:
            for mode,kind,blob,path in inventory(root,sha):
                if kind=="commit":
                    omissions.append({"path":path,"reason":"submodule not fetched","revision":blob})
                    continue
                if not path.endswith(".lean"): continue
                expected+=1
                if mode=="120000" or kind!="blob":
                    omissions.append({"path":path,"reason":"nonregular Lean file"});continue
                proc.stdin.write((blob+"\n").encode()); proc.stdin.flush()
                header=proc.stdout.readline().split()
                if len(header)!=3 or header[0].decode()!=blob or header[1]!=b"blob":
                    errors.append({"path":path,"reason":"missing or unexpected Git object"});continue
                size=int(header[2])
                if size>max_bytes:
                    remaining=size+1
                    while remaining:
                        block=proc.stdout.read(min(remaining,1048576))
                        if not block: raise IOError("truncated object stream")
                        remaining-=len(block)
                    omissions.append({"path":path,"reason":"size limit","bytes":size});continue
                raw=proc.stdout.read(size)
                if len(raw)!=size or proc.stdout.read(1)!=b"\n": raise IOError("truncated object stream")
                if raw.startswith(b"version https://git-lfs.github.com/spec/v1"):
                    omissions.append({"path":path,"reason":"Git LFS pointer"});continue
                try: source=raw.decode("utf-8")
                except UnicodeError:
                    errors.append({"path":path,"reason":"invalid UTF-8"});continue
                hits,ds,imports=scan_source(source,path,blob)
                files.append({"path":path,"blob":blob,"sha256":digest(raw),"bytes":size,
                              "lines":len(source.splitlines()),"imports":imports,
                              "candidate_counts":dict(Counter(x["category"] for x in hits))})
                findings.extend(hits);declarations[path]=ds
        finally:
            proc.stdin.close()
            proc.wait(timeout=60)
    return {"schema_version":VERSION,"commit":sha,"inventory_scope":"all tracked .lean blobs in commit; submodules separate",
        "expected_lean_files":expected,"files_scanned":len(files),"lines_scanned":sum(f["lines"] for f in files),
        "candidate_counts":dict(Counter(x["category"] for x in findings)),
        "rule_counts":dict(Counter(x["rule"] for x in findings)),
        "files":files,"findings":findings,"errors":errors,"omissions":omissions,
        "lexical_complete":expected==len(files) and not errors and not omissions,
        "semantic_audit":"not_performed","confirmed_headline_defects":None,
        "kernel_replay":"not_performed","declarations":declarations}


def compare(before,after):
    changes=[]
    old={f["path"]:f for f in before["files"]};new={f["path"]:f for f in after["files"]}
    for p in sorted(old.keys()|new.keys()):
        if p not in old or p not in new:
            changes.append({"path":p,"kind":"added" if p in new else "removed"});continue
        if old[p]["blob"]==new[p]["blob"]:continue
        a=defaultdict(list);b=defaultdict(list)
        for d in before["declarations"][p]:a[d["name"]].append(d)
        for d in after["declarations"][p]:b[d["name"]].append(d)
        for name in sorted(a.keys()|b.keys()):
            if len(a[name])!=1 or len(b[name])!=1:
                kind="added" if not a[name] else "removed" if not b[name] else "ambiguous"
            elif a[name][0]["kind"]!=b[name][0]["kind"]:kind="declaration_kind_changed"
            elif a[name][0]["statement_hash"]!=b[name][0]["statement_hash"]:kind="statement_text_changed"
            elif a[name][0]["body_hash"]!=b[name][0]["body_hash"]:kind="body_text_changed"
            elif a[name][0]["text_hash"]!=b[name][0]["text_hash"]:kind="declaration_text_changed"
            elif a[name][0]["raw_hash"]!=b[name][0]["raw_hash"]:kind="raw_source_changed"
            else:continue
            changes.append({"path":p,"declaration_hint":name,"kind":kind,
                            "before":a[name],"after":b[name],"status":"candidate",
                            "semantic_relation":"unknown"})
    return {"baseline":before["commit"],"candidate":after["commit"],
            "complete_inputs":before["lexical_complete"] and after["lexical_complete"],
            "changes":changes}


def claim_view(report,claim):
    # A prefix is a source grouping, not a theorem dependency closure.
    prefixes=claim.get("source_prefixes") or []
    if prefixes and any(not isinstance(p,str) or not p or p.startswith("/") or ".." in p.split("/") for p in prefixes):
        raise ValueError("invalid source prefix")
    def matches(p):return not prefixes or any(p==x.rstrip("/") or p.startswith(x.rstrip("/")+"/") for x in prefixes)
    files=[f for f in report["files"] if matches(f["path"])]
    hits=[h for h in report["findings"] if matches(h["path"])]
    return {"claim_id":claim["id"],"topic":claim["topic"],"repository_url":claim.get("repository_url"),
            "commit":report["commit"],"working_tree_status":"",
            "scope":"source-prefix triage, not theorem dependency closure" if prefixes else "repository-wide triage, not theorem dependency closure",
            "source_prefixes":prefixes,"terminal_theorems":claim.get("terminal_theorems",[]),
            "files_scanned":len(files),"lines_scanned":sum(f["lines"] for f in files),
            "candidate_counts":dict(Counter(h["category"] for h in hits)),
            "candidate_ids":[h["id"] for h in hits],
            "errors":report["errors"],"omissions":report["omissions"],
            "semantic_audit":"not_performed","confirmed_headline_defects":None,
            "coverage_status":"no_matching_source" if not files else "lexical_only" if report["lexical_complete"] else "partial_lexical",
            "repository_scan_complete":report["lexical_complete"]}


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:json.dump(obj,f,ensure_ascii=True,indent=2);f.write("\n")
        except BaseException:tmp.unlink(missing_ok=True);raise
    os.replace(tmp,path)


def run_registry(registry,cache,out):
    claims=json.loads(registry.read_text(encoding="utf-8"))
    ids=[c["id"] for c in claims]
    if len(ids)!=len(set(ids)) or not all(CLAIM.fullmatch(x) for x in ids):raise ValueError("invalid or duplicate claim ids")
    scans={};receipts=[];incomplete=False
    for c in claims:
        url=c.get("repository_url"); rev=c.get("commit")
        if not url:
            receipt={"claim_id":c["id"],"topic":c["topic"],"status":"source_unavailable_or_unmapped",
                     "confirmed_headline_defects":None}
            incomplete=True
        else:
            key=(url,rev)
            try:
                if key not in scans:
                    root,sha=acquire(cache,url,rev)
                    r=inspect(root,sha)
                    r["repository_url"]=url
                    name=digest(url.encode())[:16]+"-"+sha+".json"
                    write(out/"repositories"/name,r)
                    scans[key]=(name,r)
                name,r=scans[key]
                receipt=claim_view(r,c);receipt["repository_report"]="repositories/"+name
                incomplete |= receipt["coverage_status"]!="lexical_only"
            except (OSError,ValueError,subprocess.SubprocessError) as e:
                receipt={"claim_id":c["id"],"topic":c["topic"],"status":"scan_failed",
                         "error":str(e),"confirmed_headline_defects":None}
                incomplete=True
        write(out/"claims"/(c["id"]+".json"),receipt);receipts.append(receipt)
        print(c["id"],receipt.get("coverage_status",receipt.get("status")),flush=True)
    write(out/"index.json",{"schema_version":VERSION,"claims":receipts,
                          "complete_lexical_coverage":not incomplete,"semantic_audit":"not_performed"})
    return 2 if incomplete else 0


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    local=sub.add_parser("scan",help="scan a local Git revision, ignoring working-tree edits")
    local.add_argument("root",type=Path);local.add_argument("--revision",default="HEAD")
    local.add_argument("--baseline");local.add_argument("--output",type=Path,required=True)
    batch=sub.add_parser("all",help="scan every registry entry, caching shared repository scans")
    batch.add_argument("--registry",type=Path,default=Path("targets.json"))
    batch.add_argument("--cache",type=Path,default=Path(".audit-cache"))
    batch.add_argument("--output",type=Path,default=Path("audit-results"))
    a=p.parse_args()
    if a.mode=="all":return run_registry(a.registry,a.cache,a.output)
    r=inspect(a.root,a.revision)
    if a.baseline:r["historical_comparison"]=compare(inspect(a.root,a.baseline),r)
    write(a.output,r)
    print(f"{r['files_scanned']}/{r['expected_lean_files']} Lean files; {len(r['findings'])} candidate hits; no semantic verdict.")
    return 0 if r["lexical_complete"] else 2

if __name__=="__main__":
    raise SystemExit(main())
