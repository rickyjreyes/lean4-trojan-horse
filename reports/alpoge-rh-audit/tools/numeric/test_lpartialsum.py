#!/usr/bin/env python3
"""Independent numerical test of the truncation lemma used by zero_detection.

Lean statement (Formalism/LFunctionBounds/PositivityBound.lean:62, proved in LPartialSum.lean:136):
  LPartialSum : ∀ q [NeZero q] (χ : DirichletCharacter ℂ q), χ ≠ 1 → ∀ B,
    (∀ M, ‖∑_{n∈[1,M]} χ n‖ ≤ B) → ∀ s, 0 < s.re → ∀ N ≥ 1,
      ‖L(s,χ) − ∑_{n∈[1,N]} χ(n) n^{-s}‖ ≤ 2 B (1 + ‖s‖/s.re) N^{-s.re}
zero_detection instantiates B := q + 1 (LGrowth.norm_character_sum_Icc_le).

L(s,χ) is computed independently: L(s,χ) = q^{-s} Σ_{a=1}^{q} χ(a) ζ(s, a/q) (Hurwitz, mpmath).
For each test point we report the ratio  actual error / Lean bound  (must be ≤ 1),
both with B = q+1 (as instantiated) and with B = the true max partial sum.
"""
import sys, math, cmath
import mpmath as mp
mp.mp.dps = 30

def kronecker(d, n):
    # Kronecker symbol (d/n), n ≥ 1
    if math.gcd(d, n) != 1: return 0
    r = 1
    while n % 2 == 0:
        n //= 2
        if d % 8 in (3, 5): r = -r
    a, m = d % n if n > 1 else 0, n
    # Jacobi (a/m), m odd
    if m == 1: return r
    a %= m
    while a:
        while a % 2 == 0:
            a //= 2
            if m % 8 in (3, 5): r = -r
        a, m = m, a
        if a % 4 == 3 and m % 4 == 3: r = -r
        a %= m
    return r if m == 1 else 0

def is_fundamental(d):
    if d in (0, 1): return False
    if d % 4 == 1:
        m = abs(d)
        return all(m % (p*p) for p in range(3, int(m**0.5) + 1, 2))
    if d % 4 == 0:
        m = d // 4
        if m % 4 not in (2, 3): return False
        m = abs(m)
        return all(m % (p*p) for p in range(2, int(m**0.5) + 1))
    return False

def prim_root(p):
    fac = [f for f in range(2, p) if (p - 1) % f == 0 and all(f % g for g in range(2, f))]
    return next(g for g in range(2, p) if all(pow(g, (p - 1)//f, p) != 1 for f in fac))

def chars():
    # primitive quadratic characters, conductor |d|
    for d in [-3, -4, 5, -7, 8, -8, 12, -11, 13, -15, 17, -19, 21, -23, 24, 29, -31, 33, -43, 61, -67, 101, -163, 197, -227, 401]:
        assert is_fundamental(d), d
        q = abs(d); yield f"quad d={d}", q, [kronecker(d, a) for a in range(q)]
    # complex primitive characters mod primes (all non-trivial characters mod p are primitive)
    for p, m in [(7, 1), (11, 3), (31, 5), (101, 7), (211, 40), (401, 13)]:
        g = prim_root(p); ind = {pow(g, k, p): k for k in range(p - 1)}
        vals = [0] + [cmath.exp(2j * math.pi * m * ind[a] / (p - 1)) for a in range(1, p)]
        yield f"mod {p} index {m}", p, vals

def L(s, q, vals):
    return mp.power(q, -s) * mp.fsum(complex(vals[a % q]) * mp.zeta(s, mp.mpf(a) / q) for a in range(1, q + 1))

def main():
    # sanity: L(2, χ_{-4}) = Catalan's constant; L(1/2+0i) for d=5 vs direct Hurwitz is the same formula, so test Catalan only
    cat = L(mp.mpf(2), 4, [kronecker(-4, a) for a in range(4)])
    assert abs(cat - mp.catalan) < mp.mpf(10)**-25, cat
    print(f'# sanity: L(2,chi_-4) = {mp.nstr(cat, 20)} (Catalan {mp.nstr(mp.catalan, 20)})')
    worst = 0.0; worst_true = 0.0; n = 0
    print("char\tq\tsigma\tt\tN\terr\tbound(B=q+1)\tratio\tratio(B=true max)")
    for name, q, vals in chars():
        ps = [0j]; acc = 0j
        for k in range(1, 4 * q + 1):
            acc += vals[k % q]; ps.append(acc)
        Btrue = max(abs(x) for x in ps)  # periodic with period q; partial sums over [1,M] repeat
        for sigma in (0.05, 0.5, 1 - 1/400, 1.5):
            for t in (0.0, q / 2, float(q)):
                s = mp.mpc(sigma, t)
                Ls = L(s, q, vals)
                for N in sorted({1, 10, q, q * q}):
                    P = mp.fsum(complex(vals[k % q]) * mp.power(k, -s) for k in range(1, N + 1))
                    err = float(abs(Ls - P))
                    fac = 2 * (1 + float(abs(s)) / sigma) * N ** (-sigma)
                    b1 = (q + 1) * fac; b2 = Btrue * fac
                    r1, r2 = err / b1, err / b2
                    worst = max(worst, r1); worst_true = max(worst_true, r2); n += 1
                    print(f"{name}\t{q}\t{sigma:.4f}\t{t:g}\t{N}\t{err:.3e}\t{b1:.3e}\t{r1:.3e}\t{r2:.3e}")
    print(f"\n# test points: {n}; max ratio (B=q+1): {worst:.4f}; max ratio (B=true max partial sum): {worst_true:.4f}")
    print("# PASS" if worst <= 1 and worst_true <= 1 else "# FAIL")

main()
