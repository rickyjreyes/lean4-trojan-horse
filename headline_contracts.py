#!/usr/bin/env python3
"""Compare pinned public theorem statements to separately specified mathematical targets.

Lexical comparisons are a preflight, not name resolution or kernel proof.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
from ai_scope import target_for, selected, verify_evidence
from corpus_scan import git
from scan import mask

REGISTRY=Path(__file__).parent/"corpus/headline-contracts.json"
IDENT=r"[A-Za-z_][A-Za-z_0-9]*"

def normalize(expression):
    # Preserve token boundaries (e.g. "ab" and "a b" must differ).
    return re.findall(r"[\w']+|[^\s]",expression)

def pinned_source(root, commit, target, path, blob):
    if not selected(path,target):raise ValueError("path outside AI source scope")
    if git(root,"rev-parse",commit+":"+path).decode().strip()!=blob:
        raise ValueError("source blob mismatch")
    return mask(git(root,"cat-file","blob",blob).decode())

def extract_root(source,name):
    pat=r"(?m)^theorem "+re.escape(name)+r"\s*:\s*([^\n]+?)\s*:=\s*"
    matches=list(re.finditer(pat,source))
    if len(matches)!=1:raise ValueError("missing, complex or ambiguous root declaration")
    return matches[0][1].strip()

def extract_alias(source,name):
    pat=r"(?m)^def "+re.escape(name)+r"\s*:\s*Prop\s*:=\s*([\s\S]*?)(?=^\S|\Z)"
    matches=list(re.finditer(pat,source))
    if len(matches)!=1:raise ValueError("missing or ambiguous proposition alias")
    return matches[0][1].strip()

def check(root,repo,commit,target,c):
    if (repo,commit)!=(c["repository"],c["commit"]):raise ValueError("contract pin mismatch")
    if not c["specification_sources"] or not c["specification_review"]:raise ValueError("missing specification provenance")
    src=pinned_source(root,commit,target,c["root_path"],c["root_blob"])
    signature=extract_root(src,c["root"])
    actual=signature
    if c.get("alias"):
        if signature!=c["alias"]:raise ValueError("root no longer refers to registered alias")
        statements=pinned_source(root,commit,target,c["statement_path"],c["statement_blob"])
        actual=extract_alias(statements,c["alias"])
    match=normalize(actual)==normalize(c["expected_expression"])
    return {"contract_id":c["id"],"scope":c["scope"],"root":c["root"],"root_path":c["root_path"],
            "root_blob":c["root_blob"],"source_signature":signature,"expanded_source_statement":actual,
            "expected_expression":c["expected_expression"],"specification_sources":c["specification_sources"],
            "specification_review":c["specification_review"],
            "verdict":"source_contract_match" if match else "source_contract_difference",
            "kernel_correspondence":"not_checked","mathematical_validity":"not_established"}

def run(root,repo,commit,target,registry=REGISTRY):
    verify_evidence(root,commit,target)
    contracts=[c for c in json.loads(Path(registry).read_text()) if (c["repository"],c["commit"])==(repo,commit)]
    if len({(c["scope"],c["root"]) for c in contracts})!=len(contracts):raise ValueError("duplicate root contract")
    reports=[]
    for c in contracts:
        try:reports.append(check(root,repo,commit,target,c))
        except (ValueError,KeyError,TypeError,subprocess.CalledProcessError) as e:
            reports.append({"contract_id":c.get("id"),"scope":c.get("scope"),"root":c.get("root"),
                            "verdict":"unsupported_or_invalid_contract","reason":str(e)})
    return {"repository":repo,"commit":commit,"contract_count":len(contracts),"reports":reports,
            "status":"source_preflight_only" if contracts else "no_independent_contracts_registered",
            "confirmed_headline_defects":None}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True);p.add_argument("--contracts",type=Path,default=REGISTRY)
    a=p.parse_args(); result=run(a.root,a.repository,a.commit,target_for(a.repository,a.commit),a.contracts)
    (a.directory/"headline-contracts.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print("HEADLINE_CONTRACT_SUMMARY",json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
