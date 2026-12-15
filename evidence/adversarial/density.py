"""Finite controls for the two distinct host sets. Assertions require unoptimized Python."""
from fractions import Fraction as F
from itertools import product, permutations
from math import log, sqrt
from pathlib import Path
import sys
if not __debug__:
    raise RuntimeError("assertions required")
root = Path(sys.argv[1]) / 'src'
aa = root / 'Development/AutomorphicArithmetic'
f = root / 'Formalism'
def check(path, *keys):
    s = path.read_text()
    for key in keys:
        assert key in s, (path, key)

check(f/'FrobeniusOrbits/HostThickExists.lean', 'j * ((s₂ : ℤ) - s₁) ≠ i * ((s₃ : ℤ) - s₁)', '4 * L * s < n')
check(aa/'ThickFrames/ThickFrame2Large.lean', 'T.erase 0','x ^ (-eps) * φ.ord','hostThickExists')
check(aa/'ShortNorms/hostOfFieldOf.lean', 'TT := ∅, T2 := T','{ D with TT := TT }','topsChoiceH','thickFrame2')
check(aa/'ThickFrames/topsGroup.lean', 'if γ ∈ A0 then 4 else 3','4 * (Cb * x ^ (-2 : ℝ))','bs h t + i • h = t')
check(f/'SubspaceCounting/GoodOrbitIntervalTileCondition.lean', 'T ∩ cell r u s c = {x} ∧ Even x','CondIntervals')
check(f/'SharpRestriction/GrowthBounds/UnramifiedQuadraticSetting.lean', '⌈1 / de⌉₊','(6 * r + 1)','6 * Real.exp 1')
def no_rel(T,L):
    coeff = set(range(-L,L+1))-{0}
    return all(j*(b-a)!=i*(c-a) for a,b,c in permutations(T,3)
               for i,j in permutations(coeff,2))

assert no_rel([],2) and not no_rel([0,1,2],2)
def shell(k,d,B):
    by_norm = {}
    for v in product(range(d),repeat=k):
        by_norm.setdefault(sum(a*a for a in v),[]).append(sum(a*B**i for i,a in enumerate(v)))
    return max(by_norm.values(),key=len)

for L in (2,3,5):
    k,d = 3,5
    B = 4*L*d
    T = shell(k,d,B)
    assert len(set(T))==len(T) and no_rel(T,L)
    assert len(T)*k*d*d >= d**k and 4*L*max(T)<4*L*B**k
assert not no_rel(shell(3,5,5),2)  # insufficient carry protection
# Test the nontrivial asymptotic branch in log coordinates without exponent overflow.
for L in (2,17,10**6):
    for r in (33,45,100,1000):
        y=log(L)
        a=r*r*y
        b=(a-log(4*L))/r
        assert b>=log(8*L)
        assert a-32*sqrt(a*y)-y <= r*(b-log(8*L))-log(r)-2*b
# Exact cell probabilities with one prescribed parity. Event includes no other points.
for u in range(11,81):
    delta=F(1,u)
    assert (1-delta)**u>F(1,10)
    assert (u//2)*F(3,4)*delta*(1-delta)**(u-1)>F(1,10)
# Tiny cyclic group, two cosets. Enumerate all subsets and conditional orbit events.
A=range(10)
p=[F(1,2) if i%2==0 else F(3,8) for i in A]
mass=mean=bad=even=joint=0
for flags in product((0,1),repeat=len(A)):
    prob=F(1)
    for i,b in enumerate(flags):
        prob*=p[i] if b else 1-p[i]
    S={i for i in A if flags[i]}
    mass+=prob
    mean+=len(S)*prob
    even+=sum(i%2==0 for i in S)*prob
    joint+=prob*(S==set(range(7))) # 4:3 and cardinality inside [2.5,10]
    # CondA with cyclic windows of size 3, K=2, prescribed selected point 0
    bad+=prob*(0 in S and any(all((i+j)%10 in S for j in range(3)) for i in A))
assert mass==1 and mean==F(35,8) and even==F(4,7)*mean and joint>0
assert bad/p[0] <= 3*F(1,2)**2 + 7*F(1,2)**3
assert F(1,2)!=F(4,7)  # uniform sampling has wrong share
print('3 shells, 12 log regimes, 70 cells, 1024 subsets. Conditional short failure',bad/p[0])
# Same CondA experiment at lower density, where the bound is strictly below one.
fail=F(0)
for flags in product((0,1),repeat=9):
    S={0}|{i for i,b in enumerate(flags,1) if b}
    prob=F(1)
    for i in range(1,10):
        pi=p[i]/2
        prob*=pi if i in S else 1-pi
    if any(all((i+j)%10 in S for j in range(3)) for i in A):
        fail+=prob
assert 0 < fail <= 3*F(1,4)**2 + 7*F(1,4)**3 < 1

# A forced index can spoil its own marked tile. Check cyclic wrapping and
# odd/even absolute positions in the exact finite Marked/CondTiles definitions.
def marked(T,r,u,s):
    for c in range(1,6*r+2):
        start=(s*(6*r+1)+c-1)*u
        seen=T.intersection(range(start,start+u))
        if c%2 and seen:
            return False
        if c%2==0 and (len(seen)!=1 or next(iter(seen))%2):
            return False
    return True

def tiles(T,n,r,u,M):
    count=n//((6*r+1)*u)
    return all(any(marked(T,r,u,(start+j)%count) for j in range(M+1))
               for start in range(count))
T={2,6,10,16,20,24}
assert tiles(T,28,1,2,0)
for i in range(28):
    assert tiles(T|{i},28,1,2,1)
assert not tiles(T|{0,14},28,1,2,1)
assert not marked({3,6,10},1,2,0)
print('Lower-density forced failure',fail,'and 28 forced tile positions checked')
