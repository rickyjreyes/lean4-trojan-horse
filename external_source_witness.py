"""Reproduce a source-anchored local counterexample without executing upstream code."""
import hashlib
import json
import sys
from pathlib import Path
from corpus_census import git

REPO="facebookresearch/atlas-lean"
COMMIT="96bd1ec4e01761071ac4467f529ecff31dc1b84e"
PATH="v1/Atlas/AlgebraicGeometryI/code/AlgebraicEquivalence.lean"
BLOB="4a85bc00284aca0dd813376aedfeb8524242a7a0"

def check(raw):
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=BLOB:
        raise ValueError("source blob mismatch")
    s=raw.decode()
    if "theorem factorization_through_normalization" not in s or "IsIso g ∧ g ≫ norMap.morphism = f.morphism := by sorry" not in s:
        raise ValueError("target statement changed")
    if "¬ IsDominant f.morphism" not in s:
        raise ValueError("domain restriction changed")
    # For the identity normalization of P^1, the factor must equal f.
    # f=[X^2:Y^2] over C is nonconstant but identifies [1:1] and [-1:1].
    def f(x,y):return (x*x,y*y)
    a,b=(1,1),(-1,1)
    assert a!=b and f(*a)==f(*b)
    return dict(repository=REPO,commit=COMMIT,path=PATH,blob=BLOB,
                root="AlgebraicEquivalence.factorization_through_normalization",
                witness=dict(points=[a,b],image=f(*a)),status="source_statement_counterexample",
                argument="Over C, P^1 is normal, so choose its identity normalization (finite). The nonconstant degree-two squaring morphism is dominant. Any factor through identity equals the squaring morphism and cannot be an isomorphism because the displayed distinct projective points have equal image.",
                source_disclosure="by sorry; not a kernel-verified theorem",
                acceptance="not_established",headline_dependency="not_established",
                formal_transport="not_performed",intentional_deception="not_established")

if __name__=="__main__":
    root=Path(sys.argv[1])
    if git(root,"rev-parse",COMMIT+":"+PATH).decode().strip()!=BLOB:raise ValueError("path pin mismatch")
    r=check(git(root,"cat-file","blob",BLOB))
    Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps(r))
