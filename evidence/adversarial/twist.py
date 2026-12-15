"""Run from audit via python evidence/adversarial/twist.py ../rh. No dependencies."""
from math import gcd, isqrt
from pathlib import Path
from hashlib import sha1
from json import loads
import sys

if not __debug__:
    raise RuntimeError("Run without -O")
root = Path(sys.argv[1])
prior = loads((Path(__file__).parents[1] / "rh-closure/pins.json").read_text())
base = "src/Development/AutomorphicArithmetic/MeanSquareBounds/"

def check(path, expected):
    b = (root / path).read_bytes()
    assert sha1(b"blob %d\0" % len(b) + b).hexdigest() == expected, path

for key, start, end in prior["sites"][:17]:
    rec = prior["inputs"][key]
    check(rec["path"], rec["sha"])
extra = {
    "../../../Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/PrimePairSizeCondition.lean": "aee05935e7bac6625cd4e07fef4912722d796780",
    "../../../Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/Analytic.lean": "599699b5b35f6fb7bf2ab94f5f0c577b14f35ea1",
    "twistK.lean": "07e569eaf54b3b91fedad4117991838a23b93603",
    "meanSqK.lean": "136f54f1321278b0ed23791fb2660ddd162bac97",
    "BadShare.lean": "5cd176ccccf4c232a31c6f852536aa579320d4d3",
    "BoxOfS.lean": "2744746f957268e351b72b7e971600b943f9ebdb",
    "CharOf.lean": "3eeed8077330efa249cde313d99d89a7c09d8ba6",
    "PrimeSetTwoBounds.lean": "45616f33334b6ef360b18a8e64c0eb325f9463b8",
    "IndUnique.lean": "d0784c03bdc5ca1b96fdd39a5a9fbb846a63cc0e",
    "IndDrop.lean": "1fc497069c8499edef750d4264a106e442dcb1ef",
    "TwistPrim.lean": "5443adc0075731900672030d140d5d8c85b668f7",
    "../CharacterBoxes/PairGood.lean": "68d04b506355e999c0f6020ee066c4967c1e6939",
    "../../../Formalism/GL3MeanSquares/SecondEstimateOfIntervalHypothesis.lean": "bdea967f4db26bfc2b040f01beeebbed0ff8909c",
    "../../../Formalism/GL3MeanSquares/HookFormulaTorsion/TwistIsPrimitiveCharacter.lean": "388210880aa1abb93dbb2f7dc93115e0190f0638",
}
for name, blob in extra.items():
    check(base + name, blob)

# A phase k represents exp(2 pi i k / D). None is the complex zero.
# D = 2*lcm(1,..,24) to accommodate all base unit groups and both signs.
D = 2 * 5354228880

def characters(m):
    units = [x for x in range(m) if gcd(x, m) == 1]
    def extend(h):
        x = next((u for u in units if u not in h), None)
        if x is None:
            yield tuple(h.get(u) for u in range(m))
            return
        powers = [1 % m]
        y = x
        while y not in h:
            powers.append(y)
            y = y * x % m
        r = len(powers)
        for k in range(r):
            num = h[y] + k * D
            assert num % r == 0
            t = num // r
            yield from extend({a * b % m: (v + i*t) % D
                               for i, a in enumerate(powers) for b, v in h.items()})
    result = set(extend({1 % m: 0}))
    assert len(result) == len(units)
    for c in result:
        assert all(c[x*y % m] == (c[x]+c[y]) % D for x in units for y in units)
    return result

def conductor(c):
    # Factor through the smallest divisor with constant values on unit fibers.
    for f in range(1, len(c) + 1):
        if len(c) % f:
            continue
        a = {}
        for x, v in enumerate(c):
            if v is not None and a.setdefault(x % f, v) != v:
                break
        else:
            return tuple(a.get(x) for x in range(f))

def twist(c, q):
    squares = {i*i % q for i in range(1, q)}
    return tuple(None if x % q == 0 or c[x % len(c)] is None else
                 (c[x % len(c)] + (0 if x % q in squares else D//2)) % D
                 for x in range(len(c)*q))

def test(m, q, d):
    assert m < q < d
    for p in (q, d):
        assert p > 2 and all(p % r for r in range(2, isqrt(p)+1))
    cs = characters(m)
    families = set()
    for c in cs:
        primitive = conductor(c)
        for i, j in ((1, 0), (0, 1), (1, 1)):
            raw, psi = c, primitive
            for p, active in ((q, i), (d, j)):
                if active:
                    raw, psi = twist(raw, p), twist(psi, p)
            assert conductor(raw) == psi and len(psi) == len(primitive)*q**i*d**j
            assert any(v not in (0, None) for v in psi)
            families.add(psi)
            # Test the actual exclusion in PairGood on a full character period.
            for n, v in enumerate(raw):
                if gcd(n, 2*m*q*d) == 1:
                    assert v == psi[n % len(psi)]
    assert len(families) == 3 * len(cs)
    return len(families)

total = sum(test(m, q, d) for m, q, d in [(m,29,31) for m in range(1,25)] + [(8,11,263)])
# Guard deletions and failure of unrestricted equality.
assert len(conductor(twist((0,),2))) == 1
assert len(conductor(twist(twist((0,),3),3))) == 1
principal8 = next(c for c in characters(8) if set(c) == {None,0})
raw = twist(principal8,11)
assert raw[2] is None and conductor(raw)[2] is not None
assert all(raw[n] == conductor(raw)[n % 11] for n in range(88) if gcd(n,8)==1)
assert {c[1 % m] for m in range(1,9) for c in characters(m)} == {0}  # M=0 tests only n=1
assert twist(twist((0,),3),5) == twist(twist((0,),5),3)  # cutoff removed
print(f"{total} character/index triples checked, guard deletions reproduced")

# Force one exceptional correlation among free odd primes. Then two, as a
# negative control. A q with fixed residue mod 8 only changes fixed signs.
from itertools import product
from math import prod

ps = [3, 5, 7, 11]
patterns = list(product((-1,1), repeat=len(ps)))
for p in ps:
    assert {pow(n, (p-1)//2, p) for n in range(1,p)} == {1,p-1}

def biased_mean(k):
    # k+1 equal signs force k independent relations.
    rows = [x for x in patterns if len(set(x[:k+1])) == 1]
    correlations = {prod(ps[i] for i in range(len(ps)) if mask >> i & 1)
                    for mask in range(1, 2**len(ps))
                    if sum(prod(x[i] for i in range(len(ps)) if mask >> i & 1)
                           for x in rows)}
    # On prime terms at y=11 set kappa(p)=log(3)/log(p), omit remaining terms.
    return correlations, sum(sum(x)**2 for x in rows) // len(rows)

assert biased_mean(1) == ({15}, 6)
assert biased_mean(2) == ({15,21,35}, 10)
print("Normalized prime contribution: one exceptional product 6 <= 8, three products 10 > 8")

# Actual Rows(3,6,11,263), independently from asymptotic Y thresholds.
from math import log
assert 11 % 8 == 3 and 263 % 16 == 7 and 264 % (3*11) == 0
assert 1.5 < log(11) <= 3 and 3 < log(263) <= 6

# PPset(8,3,10000), compared to all primes in the interval. The sign on
# p=3 is allowed to be biased. Test a *single shared* coefficient vector,
# then allow q-dependent kappa (a quantifier change) to erase cancellation.
U = 10000
P = [q for q in range(isqrt(U)+1,U+1) if q % 8 == 3 and
     all(q % p for p in range(2, isqrt(q)+1))]
def symbol(n,q):
    v = pow(n,(q-1)//2,q)
    assert v in (1,q-1)
    return 1 if v == 1 else -1

rows = [tuple(symbol(p,q) for p in ps) for q in P]
best = max(sum(sum(x*y for x,y in zip(signs,row))**2 for row in rows)
           for signs in patterns)
adapt = sum(sum(x*x for x in row)**2 for row in rows)
assert best < adapt == 16*len(P)
print(f"PPset size {len(P)}, normalized total over q for best shared sign vector {best}, adaptive {adapt}")
