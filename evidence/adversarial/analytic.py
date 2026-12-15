"""Source-bound Python models of MollId and Detect. Run with a pinned RH checkout."""
from pathlib import Path
from hashlib import sha1
from fractions import Fraction as F
from math import exp, gcd
import json
import sys

if not __debug__:
    raise RuntimeError("Assertions required")

root = Path(sys.argv[1])
pins = json.loads((Path(__file__).resolve().parents[1] / "rh-closure/pins.json").read_text())
inputs = pins["inputs"]
inputs["G"] = dict(path="src/Formalism/LFunctionBounds/LFunctionBoundsProofs/LFunctionEqGOfOneLt.lean",
                   sha="3c16302236a74301773f2594c50485e0c98f18c8")
source = {}
for k in {s[0] for s in pins["sites"]} | {
        "G", "CountZDefs", "CountZMoll", "CountZDetect", "LGrowth", "LPartialSum", "PositivityBound"}:
    raw = (root / inputs[k]["path"]).read_bytes()
    assert sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == inputs[k]["sha"], k
    source[k] = raw.decode()
assert "zero_detection mollifier_identity" in source["CountZAll"]
assert "moebius_mul_coe_zeta" in source["CountZMoll"]
assert "l_function_partial_sum" in source["CountZDetect"]
assert "LFunction_eq_G χ" in source["LPartialSum"]
assert "DirichletCharacter.LFunction_eq_LSeries" in source["G"]

# mu by primes, independently of the divisor-sum identity.
Y = 20**4
mu = [1] * (2*Y + 1)
prime = bytearray([1]) * len(mu)
for p in range(2, len(mu)):
    if prime[p]:
        for i in range(p, len(mu), p):
            mu[i] *= -1
            prime[i] = 0
        for i in range(p*p, len(mu), p*p):
            mu[i] = 0


def coeff(y, n, end):
    a = [0]*(end+1)
    for d in range(1, y+1):
        for b in range(1, min(n, end//d)+1):
            a[d*b] += mu[d]
    return a


pairs = 0
for y in range(1, 13):
    for n in range(y, 17):
        k = y*n + 2
        a = coeff(y, n, k)
        assert a[1] == 1 and not any(a[2:y+1]) and not any(a[y*n+1:])
        for q in (1, 4, 6, 9):
            # Principal characters, including the modulus-one character, at s=1.
            w = [F(gcd(i, q) == 1, i) if i else 0 for i in range(k+1)]
            assert sum(w[1:n+1])*sum(mu[d]*w[d] for d in range(1, y+1)) == (
                1 + sum(a[i]*w[i] for i in range(y+1, k+1)))
            pairs += 1

assert coeff(2, 1, 2)[2] == -1  # N<Y
assert coeff(2, 2, 4)[4] == -1  # K=3 omits n=4
assert not any(coeff(0, 3, 3))
assert coeff(2, 3, 3)[3] == 1   # no cancellation through Y+1
assert sum(int(gcd(i, 3) == 1) for i in range(1, 10)) > 3+1  # principal breaks LGrowth

# Actual first block at Q=20. N dwarfs 2Y. Reconstruct by two distinct methods.
a = coeff(Y, 2**40, 2*Y)
assert a[1] == 1 and not any(a[2:Y+1])
assert all(a[i] == -mu[i] for i in range(Y+1, 2*Y+1))
nonzero = sum(bool(x) for x in a[Y+1:])
assert nonzero

# Every shifted prefix over a period for all real nonprincipal characters
# modulo q<=16, allowing imprimitive characters.
chars = 0
for q in range(2, 17):
    units = [i for i in range(q) if gcd(i, q) == 1]
    for mask in range(1, 1 << (len(units)-1)):
        c = [0]*q
        c[1] = 1
        for j, u in enumerate(units[1:]):
            c[u] = 1 - 2*((mask >> j) & 1)
        if any(c[i*j % q] != c[i]*c[j] for i in units for j in units):
            continue
        assert sum(c) == 0
        for shift in range(q):
            for r in range(q+1):
                assert abs(sum((c+c)[shift:shift+r])) <= min(r, q-r)
        chars += 1

# Diagonal negative control. Exact integer checks of the sufficient bound
# 2 X^(1+1) (1+400 T/399) N^(-31/32) < 1/4, including dyadic jumps.
assert exp(-64) < 1e-25
for x in (20, 21, 31, 32, 33, 63, 64, 65, 255, 256, 257, 2**32-1, 2**32):
    n = 2**(8*x.bit_length())
    assert exp(-n*(1/n)) == exp(-1)
    assert x**8 <= n <= (2*x)**8
    for cutoff, t in ((x**4, x), (n, x**5)):
        assert (8*x*x*(399+400*t))**32 < 399**32 * cutoff**31
print(f"MollId products={pairs}, Q=20 first block nonzero={nonzero}, real characters={chars}, "
      "cutoff/height checks=26, diagonal and guard controls reproduced")
