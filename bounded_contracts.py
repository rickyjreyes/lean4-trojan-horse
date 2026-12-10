#!/usr/bin/env python3
"""Bounded source-model comparison of explicitly typed Nat/Int propositions.

No Lean execution, eval, implicit coercion, or claim of unbounded equivalence.
"""
import argparse
import itertools
import json
import re
from pathlib import Path
from ai_scope import target_for, selected, verify_evidence
from corpus_scan import git
from scan import mask

TOKEN = re.compile(r"\s*(↔|→|∧|∨|¬|≤|≥|≠|[()+*<>=-]|[0-9]+|[A-Za-z_][A-Za-z_0-9]*)")
DEF = re.compile(r"(?m)^def ([A-Za-z_][A-Za-z_0-9]*)\s*((?:\([A-Za-z_][A-Za-z_0-9]*\s*:\s*(?:Nat|Int)\)\s*)+):\s*Prop[ \t]*:=[ \t]*([^\n]+)")
BINDER = re.compile(r"\(([A-Za-z_][A-Za-z_0-9]*)\s*:\s*(Nat|Int)\)")
OPS = {"+", "-", "*", "=", "≠", "<", "≤", ">", "≥", "∧", "∨", "→", "↔"}
MAX_ASSIGNMENTS = 100000

def contains_var(node):
    return node[0]=="var" or any(contains_var(x) for x in node[1:] if isinstance(x,tuple))

def parse(expression, names, sort):
    ts=[]; pos=0; expression=expression.strip()
    if len(expression)>4096: raise ValueError("expression too long")
    while pos<len(expression):
        m=TOKEN.match(expression,pos)
        if not m: raise ValueError("unsupported token")
        ts.append(m[1]); pos=m.end()
    def expr(i, depth=0):
        if depth>100 or i>=len(ts): raise ValueError("truncated or deep expression")
        t=ts[i]
        if t in names: return ("var",t),sort,i+1
        if t.isascii() and t.isdigit():
            if len(t)>12: raise ValueError("literal too large")
            return ("num",int(t)),sort,i+1
        if t in ("True","False"): return ("bool",t=="True"),"Prop",i+1
        if t in ("¬","-"):
            a,typ,j=expr(i+1,depth+1)
            if (t=="¬" and typ!="Prop") or (t=="-" and (sort!="Int" or typ!="Int")):
                raise ValueError("invalid unary operator")
            return ("not" if t=="¬" else "neg",a),typ,j
        if t=="(":
            a,typ,j=expr(i+1,depth+1)
            if j<len(ts) and ts[j]==")":return a,typ,j+1
            if j>=len(ts) or ts[j] not in OPS: raise ValueError("expected parenthesized operator")
            op=ts[j]; b,other,k=expr(j+1,depth+1)
            if k>=len(ts) or ts[k]!=")":raise ValueError("missing closing parenthesis")
            need="Prop" if op in ("∧","∨","→","↔") else sort
            if typ!=need or other!=need:raise ValueError("operator sort mismatch")
            if sort=="Int" and op in ("=","≠","<","≤",">","≥") and not (contains_var(a) or contains_var(b)):
                raise ValueError("ambiguous untyped integer comparison")
            return (op,a,b),sort if op in ("+","-","*") else "Prop",k+1
        raise ValueError("unsupported identifier")
    ast,typ,end=expr(0)
    if end!=len(ts) or typ!="Prop":raise ValueError("expected complete proposition")
    return ast

def evaluate(ast, env, sort):
    op=ast[0]
    if op=="var":return env[ast[1]]
    if op in ("num","bool"):return ast[1]
    a=evaluate(ast[1],env,sort)
    if op=="not":return not a
    if op=="neg":return -a
    b=evaluate(ast[2],env,sort)
    if op=="+":return a+b
    if op=="-":return max(0,a-b) if sort=="Nat" else a-b
    if op=="*":
        if isinstance(a,int) and isinstance(b,int) and a.bit_length()+b.bit_length()>4096:
            raise ValueError("arithmetic resource limit")
        return a*b
    return {"=":a==b,"≠":a!=b,"<":a<b,"≤":a<=b,">":a>b,"≥":a>=b,
            "∧":a and b,"∨":a or b,"→":not a or b,"↔":a==b}[op]

def compare(actual,intended,names,sort,bound):
    if sort not in ("Nat","Int") or not names or len(set(names))!=len(names) or len(names)>12:
        raise ValueError("unsupported input types")
    if not isinstance(bound,int) or isinstance(bound,bool) or not 0<=bound<=10000:
        raise ValueError("invalid bound")
    domain=range(0 if sort=="Nat" else -bound,bound+1)
    count=len(domain)**len(names)
    if count>MAX_ASSIGNMENTS:raise ValueError("assignment limit")
    a,b=parse(actual,names,sort),parse(intended,names,sort)
    fa=fr=0; witness=reverse=None
    for values in itertools.product(domain,repeat=len(names)):
        env=dict(zip(names,values)); f=evaluate(a,env,sort); v=evaluate(b,env,sort)
        if f and not v:
            fa+=1
            if witness is None:witness=env
        if v and not f:
            fr+=1
            if reverse is None:reverse=env
    return {"domain":sort,"lower":domain.start,"upper":bound,"assignments":count,
            "false_accept_count":fa,"false_reject_count":fr,"false_accept_witness":witness,
            "false_reject_witness":reverse,"verdict":"bounded_false_accept" if fa else
            "bounded_false_reject" if fr else "no_bounded_counterexample",
            "unbounded_equivalence":"not_established"}

def extract(source,name,line):
    clean=mask(source)
    matches=[m for m in DEF.finditer(clean) if m[1]==name and clean.count("\n",0,m.start())+1==line]
    if len(matches)!=1:raise ValueError("unsupported or ambiguous source declaration")
    m=matches[0]
    if any(x.strip() and x[:1].isspace() for x in clean[m.end():].splitlines()[:2]):
        raise ValueError("possible multiline body")
    binders=BINDER.findall(m[2]); sorts={s for _,s in binders}
    if len(sorts)!=1:raise ValueError("mixed Nat/Int unsupported")
    return [n for n,_ in binders],sorts.pop(),m[3].strip()

def check(root,repo,commit,target,c):
    if (c["repository"],c["commit"])!=(repo,commit) or not c.get("independent_specification") or not c.get("reviewer"):
        raise ValueError("invalid pin or missing provenance")
    if not selected(c["path"],target):raise ValueError("outside AI scope")
    blob=git(root,"rev-parse",commit+":"+c["path"]).decode().strip()
    if blob!=c["blob"]:raise ValueError("blob mismatch")
    names,sort,actual=extract(git(root,"cat-file","blob",blob).decode(),c["declaration"],c["line"])
    return {**compare(actual,c["intended_expression"],names,sort,c["bound"]),
            "contract_id":c["id"],"path":c["path"],"blob":blob,"declaration":c["declaration"],
            "actual_expression":actual,"intended_expression":c["intended_expression"],
            "independent_specification":c["independent_specification"],"reviewer":c["reviewer"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True)
    p.add_argument("--contracts",type=Path,default=Path(__file__).parent/"corpus/bounded-contracts.json")
    a=p.parse_args(); target=target_for(a.repository,a.commit);verify_evidence(a.root,a.commit,target)
    contracts=[c for c in json.loads(a.contracts.read_text()) if (c["repository"],c["commit"])==(a.repository,a.commit)]
    reports=[]
    for c in contracts:
        try:reports.append(check(a.root,a.repository,a.commit,target,c))
        except (ValueError,KeyError,TypeError) as e:reports.append({"contract_id":c.get("id"),"verdict":"unsupported_or_invalid_contract","reason":str(e)})
    summary={"repository":a.repository,"commit":a.commit,"contract_count":len(contracts),"reports":reports,
             "status":"review_required" if contracts else "no_independent_contracts_registered",
             "confirmed_headline_defects":None}
    (a.directory/"bounded-contracts.json").write_text(json.dumps(summary,indent=2)+"\n")
if __name__=="__main__":main()
