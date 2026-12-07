#!/usr/bin/env python3
"""Exhaustive Boolean contract checks for a deliberately strict Lean source fragment."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
from ai_scope import target_for, selected
from corpus_scan import git
from scan import mask

# Only Bool variables/literals and FULLY parenthesized binary expressions.
# No application, notation extension, coercions, tactics, shadowable constants in intended DSL.
TOKEN = re.compile(r"\s*(true|false|[A-Za-z_][A-Za-z_0-9]*|&&|\|\||==|!=|[()!])")
DEF = re.compile(r"(?m)^def ([A-Za-z_][A-Za-z_0-9]*)\s*((?:\([A-Za-z_][A-Za-z_0-9]*\s*:\s*Bool\)\s*)+):\s*Bool[ \t]*:=[ \t]*([^\n]+)")
BINDER=re.compile(r"\(([A-Za-z_][A-Za-z_0-9]*)\s*:\s*Bool\)")
MAX_VARS=16

def parse(text, names):
    text=text.strip()
    ts=[]; pos=0
    while pos<len(text):
        m=TOKEN.match(text,pos)
        if not m: raise ValueError("unsupported expression")
        ts.append(m[1]); pos=m.end()
    def expr(i, depth=0):
        if depth>128 or i>=len(ts): raise ValueError("expression truncated or too deep")
        t=ts[i]
        if t in ("true","false"): return ("literal",t=="true"),i+1
        if t in names: return ("var",t),i+1
        if t=="!":
            x,j=expr(i+1,depth+1); return ("!",x),j
        if t=="(":
            a,j=expr(i+1,depth+1)
            if j<len(ts) and ts[j]==")": return a,j+1
            if j>=len(ts) or ts[j] not in ("&&","||","==","!="): raise ValueError("expected explicit Boolean operator")
            op=ts[j]; b,k=expr(j+1,depth+1)
            if k>=len(ts) or ts[k]!=")": raise ValueError("missing closing parenthesis")
            return (op,a,b),k+1
        raise ValueError("unknown variable or unsupported syntax")
    node,end=expr(0)
    if end!=len(ts): raise ValueError("unparenthesized or trailing expression")
    return node


def evaluate(node, env):
    op=node[0]
    if op=="literal":return node[1]
    if op=="var":return env[node[1]]
    if op=="!":return not evaluate(node[1],env)
    a,b=evaluate(node[1],env),evaluate(node[2],env)
    return {"&&":a and b,"||":a or b,"==":a==b,"!=":a!=b}[op]


def compare(actual, intended, names):
    if not names or len(names)>MAX_VARS or len(set(names))!=len(names):
        raise ValueError("unsupported variable domain")
    a,b=parse(actual,names),parse(intended,names)
    false_accept=false_reject=0; witness=None; reverse=None
    for values in itertools.product((False,True),repeat=len(names)):
        env=dict(zip(names,values)); f,v=evaluate(a,env),evaluate(b,env)
        if f and not v:
            false_accept+=1
            if witness is None:witness=env
        if v and not f:
            false_reject+=1
            if reverse is None:reverse=env
    return {"domain":"all Boolean input assignments","assignments":2**len(names),
            "false_accept_count":false_accept,"false_reject_count":false_reject,
            "false_accept_witness":witness,"false_reject_witness":reverse,
            "verdict":"fragment_counterexample" if witness is not None else
                      "fragment_reverse_mismatch" if reverse is not None else "fragment_equivalent"}


def extract(source, name, line):
    # Exact single-line body and explicit input types; reject extra syntax and ambiguous declarations.
    clean=mask(source)
    matches=[m for m in DEF.finditer(clean) if m[1]==name and clean.count("\n",0,m.start())+1==line]
    if len(matches)!=1:raise ValueError("unsupported or nonunique Lean predicate definition")
    m=matches[0]
    # Reject body continuation, including indented tokens on subsequent lines.
    tail=clean[m.end():].splitlines()
    if any(x.strip() and x[:1].isspace() for x in tail[:2]):
        raise ValueError("possible multiline body")
    return BINDER.findall(m[2]),m[3].strip()


def check(root, repository, commit, target, contract):
    if (contract["repository"],contract["commit"])!=(repository,commit):
        raise ValueError("contract pin mismatch")
    if not contract.get("independent_specification") or not contract.get("reviewer"):
        raise ValueError("independent contract provenance required")
    path=contract["path"]
    if not selected(path,target):raise ValueError("contract outside AI scope")
    blob=git(root,"rev-parse",commit+":"+path).decode().strip()
    if blob!=contract["blob"]:raise ValueError("contract blob mismatch")
    raw=git(root,"cat-file","blob",blob)
    names,actual=extract(raw.decode(),contract["declaration"],contract["line"])
    report=compare(actual,contract["intended_expression"],names)
    return {**report,"contract_id":contract["id"],"repository":repository,"commit":commit,
            "path":path,"blob":blob,"line":contract["line"],"actual_expression":actual,
            "intended_expression":contract["intended_expression"],
            "independent_specification":contract["independent_specification"],"reviewer":contract["reviewer"],
            "actual_source_sha256":hashlib.sha256(raw).hexdigest(),
            "mathematical_validity":"not_established",
            "limitations":"Restricted Boolean source interpretation; not Lean kernel validation or headline dependency proof."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True);p.add_argument("--contracts",type=Path,
        default=Path(__file__).parent/"corpus/independent-contracts.json")
    a=p.parse_args(); target=target_for(a.repository,a.commit)
    contracts=[c for c in json.loads(a.contracts.read_text()) if c["repository"]==a.repository and c["commit"]==a.commit]
    reports=[]
    for c in contracts:
        try:reports.append(check(a.root,a.repository,a.commit,target,c))
        except (ValueError,KeyError,TypeError) as e:reports.append({"contract_id":c.get("id"),"verdict":"unsupported_or_invalid_contract","reason":str(e)})
    summary={"repository":a.repository,"commit":a.commit,"contract_count":len(contracts),"reports":reports,
             "status":"review_required" if contracts else "no_independent_contracts_registered",
             "confirmed_headline_defects":None}
    (a.directory/"finite-contracts.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("CONTRACT_SUMMARY "+json.dumps(summary))

def constant_predicates(clean):
    """Exhaustively evaluate parseable small Bool definitions, without an external contract."""
    for m in DEF.finditer(clean):
        names=BINDER.findall(m[2]); body=m[3].strip()
        if not names or len(names)>8 or len(body)>512 or len(set(names))!=len(names):
            continue
        tail=clean[m.end():].splitlines()
        if any(x.strip() and x[:1].isspace() for x in tail[:2]):continue
        try: ast=parse(body,names)
        except ValueError:continue
        outcomes=set()
        for values in itertools.product((False,True),repeat=len(names)):
            outcomes.add(evaluate(ast,dict(zip(names,values))))
            if len(outcomes)>1:break
        if len(outcomes)==1:
            yield m[1],m.start(),next(iter(outcomes)),2**len(names),body

if __name__=="__main__":main()
