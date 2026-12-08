#!/usr/bin/env python3
"""Source structural integrity lint. No Lean build or execution required."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
import corpus_scan
from scan import mask
from validation_rules import inspect_extra
from finite_contracts import constant_predicates
from validate_scan import summarize

IDENT = r"(?:[^\W\d]|_)[\w'.₀-₉]*"
DECL = re.compile(r"(?m)^[ \t]*(?:(?:private|protected|public|noncomputable|unsafe|partial|local|scoped)\s+)*(theorem|lemma|def|abbrev|axiom|opaque|instance)\s+("+IDENT+r")(?=\s|[:({])")
TOK = re.compile(r":=|=>|→|↔|∀|∃|[(){}\[\]:,=]|"+IDENT+r"|\S")
ID = re.compile(IDENT)
BINDER = re.compile(r"[\(\{]\s*("+IDENT+r")\s*:\s*([^(){}\n]+)[\)\}]")
LAMBDA = re.compile(r"\bfun[ \t]+([^=\n]{1,300})=>[ \t]*([^\n]+)")
FIELD = re.compile(r"(?m)^[ \t]*("+IDENT+r")\s*:=\s*([^\n]+)")
TRUTH = {"True","true","False","false"}
AXIOM = re.compile(r"\b(?:sorry|admit|sorryAx)\b")
TRUST = re.compile(r"\b(?:native_decide|implemented_by|unsafe|debug\.skipKernelTC|debug\.skipKernelChecking)\b")
PAIR = {"(":")","{":"}","[":"]"}
BOUNDARY = re.compile(r"(?m)^[ \t]*(?:end\b|namespace\b|section\b|open\b|variable\b|set_option\b|attribute\b|#\w+)")

def strip_parens(ts):
    while len(ts)>=2 and ts[0]=="(" and ts[-1]==")":
        d=0
        for i,t in enumerate(ts):
            if t=="(":d+=1
            if t==")":d-=1
            if d==0:break
        if i!=len(ts)-1:break
        ts=ts[1:-1]
    return ts

def tokens(s):return TOK.findall(s)

def same(a,b):return strip_parens(tokens(a))==strip_parens(tokens(b))

def split_header(s):
    """Find declaration result colon and assignment at delimiter depth zero."""
    stack=[]; colon=None
    for m in TOK.finditer(s):
        t=m.group()
        if t in PAIR:stack.append(PAIR[t])
        elif stack and t==stack[-1]:stack.pop()
        elif not stack:
            if t==":" and colon is None:colon=m.start()
            # Equation-style definitions have no declaration :=. A later
            # let assignment in a recursive branch is not the declaration RHS.
            if t=="|" and not s[s.rfind("\n",0,m.start())+1:m.start()].strip():
                return (s[:colon] if colon is not None else s[:m.start()],
                        s[colon+1:m.start()] if colon is not None else "",
                        s[m.start():],m.start())
            if t in (":=", "where"):
                return (s[:colon] if colon is not None else s[:m.start()],
                        s[colon+1:m.start()] if colon is not None else "",
                        s[m.end():],m.end())
    return s[:colon] if colon is not None else s,s[colon+1:] if colon is not None else "", "",len(s)

def literal_kind(s):
    """Conservative exact expression shapes, not a general reducer."""
    t=strip_parens(tokens(s.strip().rstrip(",;")))
    if t in (["True"],["true"]):return "constant_true"
    if t in (["False"],["false"]):return "constant_false"
    if t in (["by","exact","True"],["by","exact","true"]):return "constant_true"
    if t in (["by","exact","False"],["by","exact","false"]):return "constant_false"
    if len(t)==3 and t[1] in ("=","↔") and t[0]==t[2] and ID.fullmatch(t[0]):return "reflexive_tautology"
    if t and (t==["0"] or t==["1"] or t==["none"] or t==["Unit.unit"] or t==["PUnit.unit"] or t==["(",")"]):return "constant_value"
    return None

def candidate_alias(s):
    t=strip_parens(tokens(s.strip().rstrip(",;")))
    if not t or not ID.fullmatch(t[0]) or t[0] in TRUTH|{"by","fun","if","match","let","do","where","none","rfl","trivial"}:return None
    if not all(ID.fullmatch(x) or x.isdecimal() for x in t):return None
    return t[0]

def inspect(source):
    clean=mask(source); starts=[0]+[m.end() for m in re.finditer("\n",source)]
    ds=list(DECL.finditer(clean)); local=defaultdict(list); findings=[]; aliases=[]
    def add(rule,pos,decl=None,detail=None,span=None,priority="review"):
        line=bisect_right(starts,pos)
        end=span if span is not None else clean.find("\n",pos)
        if end<0:end=len(clean)
        findings.append({"signature":rule,"line":line,"column":pos-starts[line-1]+1,
            "end_line":bisect_right(starts,max(pos,end-1)),"code":source[pos:min(end,pos+600)],
            "declaration":decl,"detail":detail,"priority":priority,"status":"source_candidate"})
    for i,m in enumerate(ds):
        name,kind=m[2],m[1]
        end=ds[i+1].start() if i+1<len(ds) else len(clean)
        part=clean[m.end():end]
        boundary=BOUNDARY.search(part)
        if boundary:part=part[:boundary.start()]
        pre,statement,body,off=split_header(part)
        base=m.end()+off
        st=statement.strip()
        binder=list(BINDER.finditer(pre))
        if kind=="axiom":add("E03_axiom",m.start(),name,priority="high")
        if kind in ("theorem","lemma"):
            for b in binder:
                h,ty=b[1],b[2]
                if st and same(st,ty):
                    add("E02_conclusion_as_premise",m.end()+b.start(),name,{"premise":h,"conclusion":st[:500]},priority="high")
                if ty.strip() in ("False","Empty","PEmpty","Fin 0"):
                    add("E05_E06_empty_or_false_premise",m.end()+b.start(),name,{"premise":h,"type":ty},priority="high")
                # Textual non-use is only a candidate: tactics, implicit elaboration and instances can use it.
                if h!="_" and not re.search(r"(?<![\w'.])"+re.escape(h)+r"(?![\w'.])",body) and not re.search(r"(?<![\w'.])"+re.escape(h)+r"(?![\w'.])",pre[b.end():]+statement):
                    add("E10_unmentioned_premise",m.end()+b.start(),name,{"premise":h,"type":ty[:250]},priority="low")
            # Implication chain P → P, and simple universally reflexive statements.
            t=tokens(st)
            if "→" in t:
                j=t.index("→")
                if strip_parens(t[:j])==strip_parens(t[j+1:]):
                    add("E02_identity_implication",m.start(),name,{"statement":st[:500]},priority="high")
            if literal_kind(st) in ("constant_true","reflexive_tautology"):
                add("E01_tautological_statement",m.start(),name,{"statement":st[:500]})
            direct=re.match(r"\s*(?:by\s+exact\s+)?("+IDENT+r")\s*(?:$|\n)",body)
            if direct and direct[1]==name:
                add("E04_direct_self_reference",base+direct.start(1),name,priority="high")
        if kind in ("def","abbrev","opaque"):
            rhs=body.strip()
            lam=re.match(r"fun\s+[^=]{1,300}=>\s*(.*)",rhs,re.S)
            reduced=lam[1].strip() if lam else rhs
            k=literal_kind(reduced)
            if k:
                local[name].append((k,None,m.start()))
                if k!="constant_value" or binder or lam:
                    add("E01_"+k if k!="constant_value" else "E09_constant_value_definition",m.start(),name,
                        {"result":reduced[:500]},priority="high" if k=="constant_true" else "review")
            else:
                target=candidate_alias(reduced)
                if target:
                    local[name].append(("alias",target,m.start()))
        for hit in AXIOM.finditer(body):
            add("E03_admission",base+hit.start(),name,priority="high")
        for hit in TRUST.finditer(part):
            add("E11_trust_mechanism",m.end()+hit.start(),name)
        for f in FIELD.finditer(body):
            rhs=f[2].strip(); lam=re.match(r"fun\s+[^=]{1,300}=>\s*(.*)",rhs)
            result=lam[1] if lam else rhs
            k=literal_kind(result)
            if k:
                add("E01_field_"+k if k!="constant_value" else "E09_constant_model_field",base+f.start(2),name,
                    {"field":f[1],"result":result[:500]},priority="high" if k=="constant_true" else "review")
            if result.strip() in ("Unit","PUnit","Empty","PEmpty","Fin 0","Fin 1"):
                add("E09_degenerate_model_field",base+f.start(2),name,{"field":f[1],"result":result})
        inspect_extra(kind,name,pre,statement,body,m.start(),base,tokens,strip_parens,add)
    # Include lambdas outside recognized declaration bodies and multiline commands.
    positions=[m.start() for m in ds]
    for m in LAMBDA.finditer(clean):
        k=literal_kind(m[2])
        if k and k!="constant_value":
            j=bisect_right(positions,m.start())-1
            add("E01_lambda_"+k,m.start(),ds[j][2] if j>=0 else None,{"result":m[2][:500]})
    # Only resolve unique simple aliases inside this file; no guessing across namespaces.
    for name,rows in local.items():
        if len(rows)!=1:continue
        k,target,pos=rows[0]
        if k!="alias":continue
        chain=[name]; cur=target
        while cur in local and len(local[cur])==1:
            if cur in chain:
                add("E04_local_alias_cycle",pos,name,{"chain":chain+[cur]},priority="high")
                break
            chain.append(cur)
            typ,nxt,_=local[cur][0]
            if typ!="alias":
                if typ!="constant_value":
                    add("E01_alias_to_"+typ,pos,name,{"chain":chain},priority="high")
                break
            cur=nxt
            if len(chain)>256:
                add("analysis_alias_depth_limit",pos,name,{"chain":chain})
                break
    for name,pos,value,assignments,body in constant_predicates(clean):
        add("V09_finite_boolean_constant",pos,name,
            {"value":value,"assignments":assignments,"expression":body,
             "interpretation":"restricted Boolean fragment; not a kernel proof"})
    return findings

def candidates(source):yield from inspect(source)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("output",type=Path)
    p.add_argument("--repository",required=True)
    p.add_argument("--ai-only",action="store_true",help="require pinned AI-authorship evidence and scan only documented source")
    a=p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",a.commit):p.error("full SHA required")
    corpus_scan.candidates=candidates
    from ai_scope import target_for
    target=target_for(a.repository,a.commit) if a.ai_only else None
    code=corpus_scan.run(a.root,a.commit,a.output,a.repository,ai_target=target)
    summary=a.output/"summary.json"
    s=json.loads(summary.read_text())
    s.update(scope="source structural lint; compile not required; approximate declaration parsing and same-file alias resolution; not elaborated proof dependencies",
        tool="integrity_lint",confirmed_headline_defects=None,semantic_dependency_analysis="not_performed")
    summary.write_text(json.dumps(s,indent=2)+"\n")
    validation=summarize(a.output)
    (a.output/"validation.json").write_text(json.dumps(validation,indent=2)+"\n")
    print("LINT_SUMMARY "+json.dumps({**s,"errors":len(s["errors"])}))
    return code or (2 if validation["verdict"]=="incomplete" else 0)
if __name__=="__main__":raise SystemExit(main())
