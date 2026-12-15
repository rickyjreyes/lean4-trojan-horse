"""Finite Selmer controls. Invoke with a checkout of the original RH pin."""
from pathlib import Path
from itertools import product, permutations
from fractions import Fraction
import subprocess
import sys
if not __debug__:
    raise RuntimeError("Assertions required")

root = Path(sys.argv[1])
assert subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip() == "dfb571ff830b527224f1af09b00c7cccfc3b7ab3"

def length(n, p):
    k = 0
    while n > 1:
        assert n % p == 0
        n //= p
        k += 1
    return k

def exact(p):
    # Compute actual image, kernel and cokernel and count p-filtration factors.
    A, B = range(p), range(p*p)
    image = {p*x for x in A}
    assert len(image) == p
    assert image == {y for y in B if y % p == 0}
    assert {y % p for y in B} == set(A)
    modules = (A, B, A)
    lens = [length(len(M), p) for M in modules]
    dims = [length(len(M) // len({p*x % len(M) for x in M}), p) for M in modules]
    assert lens == [1, 2, 1] and dims == [1, 1, 1]
    assert {x % p for x in image} == {0}

for p in (2, 3, 5, 7, 11, 13, 17, 19):
    exact(p)
print("Eight exact sequences: lengths 1,2,1. Reduced dimensions 1,1,1. Reduced injection zero.")

# Bind the transcriptions to git blobs, including the critical branch points.
ad = root / "src/Formalism/AdmissibleDesigns"
anchors = {
    "InertiaActsTrivially": {57: "if w ∈ qsN", 59: "(c : ℕ) = 1", 66: "Fin.cases"},
    "BlockTwistedCyclotomic": {22: "lcH1 ρ ⊓", 26: "if w ∈ qs then unrH1", 42: "Ideal.span", 73: "shaLen"},
    "SelmerMatchFinal": {28: "tieSel2_rec"},
    "CoefChangeRec": {31: "exact tieSel2_rec", 32: "coefChange_rec"},
    "CocZeroOfUnr": {223: "τ m0 -", 293: "selZ_le_map", 311: "theorem zlSha"},
    "H1MapMemLcH1": {192: "Fall_eq_Fsha", 247: "blkTw_of_def"},
    "H1MapMemLocallyConstant": {326: "theorem coefChange", 341: "length_restrictScalars"},
    "NonemptyPl": {24: "equivFin", 27: "equivFin.symm"},
    "HigherColumnInvariantsBound": {138: "rowLen n ≠ ⊤", 170: "what₂ ∪ qs", 211: "Module.length", 436: "sum_rowsN"},
}
for name, checks in anchors.items():
    src = ad / (name + ".lean")
    assert src.read_bytes() == subprocess.check_output(
        ["git", "-C", root, "show", "HEAD:" + str(src.relative_to(root))])
    lines = src.read_text().splitlines()
    assert all(substr in lines[i-1] for i, substr in checks.items())
print("Checked source anchors and", len(anchors), "exact blobs")

# C3² semidirect C2, inversion. Q inertia A is the first C3.
# Q decomposition is C3². At 3, take a reflection subgroup.
def mul(g, h):
    a,b,t = g
    x,y,s = h
    return ((a+(-1)**t*x)%3,(b+(-1)**t*y)%3,(t+s)%2)

G = list(product(range(3),range(3),range(2)))
I = [g for g in G if g[1:] == (0,0)]
D = [g for g in G if not g[2]]
L = [g for g in G if g[:2] == (0,0)]
L2 = [g for g in G if g[0] == g[2] == 0]
def act(g): return (-1)**g[2]

def check(n):
    # A cocycle is determined by values on the three generators.
    # First two have order 3 with trivial action, last acts by -1.
    U = [a for a in range(n) if (3*a)%n == 0]
    full, sel, sha, strict = set(), set(), set(), set()
    alternate_local = set()
    for a,b,c in product(U,U,range(n)):
        z = {g:(a*g[0]+b*g[1]+c*g[2])%n for g in G}
        assert all(z[mul(g,h)] == (z[g]+act(g)*z[h])%n for g in G for h in G)
        def zero(H):
            return any(all(z[g] == (act(g)*m-m)%n for g in H) for m in range(n))
        # quotient by all coboundaries. Full inflation of quotient cocycles
        # is enumerated via the quotient generators b,c, i.e. a = 0.
        cls = min(tuple((z[g]-(act(g)-1)*m)%n for g in G) for m in range(n))
        if zero(L):
            full.add(cls)
            if zero(I): sel.add(cls)
            if zero(D): strict.add(cls)
            if zero(I) and zero(L2): alternate_local.add(cls)
            if a == 0: sha.add(cls)
        # Transport the local primitive to every conjugate reflection.
        m = (-c * pow(2,-1,n)) % n
        for g in G:
            inv = ((-act(g)*g[0])%3,(-act(g)*g[1])%3,g[2])
            h = mul(mul(g,L[1]),inv)
            assert z[h] == ((act(h)-1)*(act(g)*m-z[g]))%n
    assert len(alternate_local) == 1 < len(sel)
    assert sel == sha and (len(full),len(sel),len(strict)) == (9,3,1)
    print("Z/",n,": classes without Q, at Q, strict Q =",len(full),len(sel),len(strict))

for n in (3,9,27):
    check(n)

# Ramified O=Z_3[pi], pi²=3, truncated mod 9. Two independent
# coordinates for z at b give the 3-torsion, quotienting out c as above.
M = {(a,b) for a,b in product(range(9),repeat=2) if (3*a)%9 == (3*b)%9 == 0}
sizes = [len(M)]
while M != {(0,0)}:
    M = {((3*b)%9,a) for a,b in M}
    sizes.append(len(M))
assert sizes == [9,3,1]
print("Ramified filtration",sizes,"O-length 2, reduction dimension 1")

def fall(c,q,row,f0):
    if not c: return f0
    if q: return "unr"
    if row: return "lc+unr" if c==1 else "zero"
    return "unr" if c==1 else "zero"

for c,q,row,f0 in product(range(2,11),range(2),range(2),("zero","all")):
    assert fall(c,q,row,f0) == ("unr" if q else "zero")
assert fall(1,False,False,"zero") != "zero"
assert fall(0,False,False,"all") != "zero"

def tie(E,L,B):
    return L is not None and L <= E*B
assert not tie(2,None,0)  # infinity. toNat alone would return 0.
trials = 0
for E in (1,2,5):
    for k in range(5):
        for order in permutations(range(k)):
            for mask in range(1<<k):
                row = [i for i in range(k) if mask>>i&1]
                indexed = {order[i]:i+1 for i in row}
                B = {i:Fraction(i+1,E) for i in row}
                assert all(tie(E,L,B[order.index(n)]) for n,L in indexed.items())
                assert sum(Fraction(L,E) for L in indexed.values()) == sum(B.values())
                trials += 1
print("72 higher-character branches,",trials,"exact row reindexing tests")

if "--extract" in sys.argv:
    # Print exact Lean declarations (including proofs up to the indicated line).
    for name, lo, hi in [
        ("SelmerMatchFinal",20,28), ("CoefChangeRec",20,32),
        ("InertiaActsTrivially",56,67), ("H1MapMemLcH1",217,248), ("BlockTwistedCyclotomic",20,42),
        ("BlockTwistedCyclotomic",50,73), ("CocZeroOfUnr",293,318),
        ("H1MapMemLocallyConstant",326,356), ("HigherColumnInvariantsBound",137,138),
        ("HigherColumnInvariantsBound",206,211), ("HigherColumnInvariantsBound",371,396),
    ]:
        path = ad / (name+".lean")
        print(path.relative_to(root))
        for i,line in enumerate(path.read_text().splitlines()[lo-1:hi],lo):
            print(i,line)

# Named proof arguments, including the path around selmer_match_final.
tp=root/'src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries'
ie=root/'src/Development/AbelianVarietyTheory/Proofs/InertiaEigenvalues'
for folder,stem,line,key in [
    (tp,'EveryCharacterOfLiteratureOfVWin',811,'every_character_of_theta_integrals_local_matching'),
    (tp,'SiegelEisensteinSecondTermHypotheses',73,'boundAtTwoThree_linked_of_recT'),
    (tp,'At23OfAll',26,'at23_family_alt'),
    (tp,'At23OfAll',20,'exists_nonneg_twoC_constants_of_prints'),
    (tp,'NRowTwo',46,'onAt_eq_two_bounds_of_setup'),
    (tp,'NRowTwo',24,'conclusion_split_alt'),
    (tp,'NRowTwo',35,'hz hB'),
    (tp,'ConclusionSplitOfHub',80,'splitCase_bound_at_point_of_admitted_items_alt'),
    (tp,'ConclusionSplitOfHub',81,'⟨hB,'),
    (ie,'SplitCaseBoundAtPointOfAdmittedItemsStatement',11,'GlobalTheory.splitCase_bound_at_point_of_admitted_items'),
    (ie,'SplitCaseBoundAtPointOfAdmittedItems',29,'globalLatticeIndexTheorem_of_lengthBoundAtPlaces'),
    (ie,'SelmerLengthBoundAtPointStatement',12,'SelmerBoundAtPoint.main'),
    (ie,'SelmerLengthBoundAtPoint',27,'theorem_n5_from_inputs'),
    (ad,'StatementOneBFromUnramified',173,'open_inputs_at_normalized'),
    (ad,'StatementOneBFromUnramified',90,'StC.chi_of'),
    (ad,'FirstCharacterIndexNeZero',130,'tieSel2_full'),
    (ad,'CoefChangeRec',31,'tieSel2_rec'),
    (ad,'CoefChangeRec',32,'zlSha')]:
    assert key in (folder/(stem+'.lean')).read_text().splitlines()[line-1],stem
print('18 Selmer source anchors including hB use')
for stem,line,key in [
    ('StatementOneBFromUnramified',149,'theorem_n5_of_open_b'),
    ('StatementOneBChangedOfOpen',358,'theorem_n5_of_ring_inputs'),
    ('StatementOneBChangedOfOpen',282,'theorem_of_display_and_g2'),
    ('StatementOneBChangedOfOpen',290,'selmer_inequality_three'),
    ('KernelLengthHigherColumns',193,'theorem_of_display'),
    ('HigherColumnInvariantsBound',553,'theorem_of_display_inequality'),
    ('HigherColumnInvariantsBound',539,'selmer_length_inequality')]:
    assert key in (ad/(stem+'.lean')).read_text().splitlines()[line-1],stem
print('7 S4 display anchors')
