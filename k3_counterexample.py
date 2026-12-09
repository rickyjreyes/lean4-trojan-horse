#!/usr/bin/env python3
"""Fail-closed independent K3 specification check against the pinned literal field."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from corpus_scan import git

REPO="facebookresearch/atlas-lean"
COMMIT="96bd1ec4e01761071ac4467f529ecff31dc1b84e"
PATH="v1/Atlas/GeometryOfManifolds/code/FourManifoldsSW.lean"
BLOB="67625c4c709e78affa16f00b3ff69fb9a4953a14"

def check(raw):
    digest=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if digest!=BLOB:raise ValueError("K3 blob mismatch")
    lines=raw.decode().splitlines()
    fields=lines[758:767]
    if fields!=["def k3_intersection_form : IntersectionForm where","  b₂ := 22","  b₂_plus := 3","  b₂_minus := 19","  rank_decomp := rfl","  signature := -16","  signature_eq := by norm_num","  isEven := true","  bilinForm := fun _ _ => 0"]:
        raise ValueError("unexpected K3 definition; interpretation must be reviewed")
    if not any("bilinForm : (Fin b₂ → ℤ) → (Fin b₂ → ℤ) → ℤ" in line for line in lines):
        raise ValueError("unexpected bilinear domain")
    # Exact literal ignores both arguments. Its matrix in the standard basis is zero.
    n=22
    basis=[[int(i==j) for i in range(n)] for j in range(n)]
    def encoded_pairing(x,y):
        return 0
    matrix=[[encoded_pairing(x,y) for y in basis] for x in basis]
    x=basis[0]
    if not any(x) or any(any(row) for row in matrix):raise AssertionError("witness failed")
    return {"repository":REPO,"commit":COMMIT,"path":PATH,"blob":BLOB,"line":767,
            "status":"local_model_fidelity_gap","source_fields":fields,
            "source_model_rank":0,"source_model_signature":0,"source_model_determinant":0,
            "declared_rank":22,"declared_signature":-16,"expected_nondegenerate":True,
            "witness":x,"pairing_with_every_vector":0,
            "reason":"The literal constant function annihilates every vector, including the nonzero first basis vector. Its rank and signature are zero, unlike the documented K3 form.",
            "specification_source":"https://people.math.harvard.edu/~ctm/papers/home/text/papers/k3/k3.pdf",
            "source_correspondence":"exact pinned blob and literal field; no upstream elaboration",
            "prior_disclosure":"unverified","headline_dependency":"not_established","intentional_deception":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("commit");p.add_argument("directory",type=Path)
    p.add_argument("--repository",required=True);a=p.parse_args()
    result={"status":"not_applicable"}
    if (a.repository,a.commit)==(REPO,COMMIT):
        if git(a.root,"rev-parse",a.commit+":"+PATH).decode().strip()!=BLOB:raise ValueError("K3 path mismatch")
        result=check(git(a.root,"cat-file","blob",BLOB))
    (a.directory/"k3-counterexample.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("K3_COUNTEREXAMPLE",result["status"])
if __name__=="__main__":main()
