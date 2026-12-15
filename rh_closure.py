"""Replay source identity and independent finite controls. No upstream code runs."""
import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent / "evidence/rh-closure"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_inputs(folder, fetch=False, published=False):
    pins = json.loads((HERE / "pins.json").read_text())
    texts = {}
    for key, info in pins["inputs"].items():
        if published and info["repository_full_name"] == "homeowmorphism/riemann-hypothesis-original":
            info = dict(info, ref="40e56bab026552e089d7afcfeff08d2defb9c005")
        path = folder / key
        if fetch and not path.exists():
            folder.mkdir(exist_ok=True, parents=True)
            url = "https://raw.githubusercontent.com/{repository_full_name}/{ref}/{path}".format(**info)
            with urlopen(url, timeout=60) as response:
                data = response.read()
        else:
            data = path.read_bytes()
        obj = b"blob %d\0" % len(data) + data
        require(hashlib.sha1(obj).hexdigest() == info["sha"], key)
        if not path.exists():
            path.write_bytes(data)
        texts[key] = data.decode()
    return pins, texts


def inspect(pins, texts):
    # Positions were reviewed manually. These checks establish spelling and bytes only.
    names = pins["route"]
    rows = pins["sites"]
    require(len(rows) == 20 == len(names)-1, "route size")
    reported = texts["graph_path_zero_density.out"].split("== ")[2].splitlines()[1:]
    require(names == [v.strip() for v in reported], "historical route")
    for i, (key, start, end) in enumerate(rows):
        lines = texts[key].splitlines()
        for name, n in zip(names[i:i+2], [start, end]):
            require(re.search(r"\b"+re.escape(name.split(".")[-1])+r"\b", lines[n-1]), key)
        require("theorem " in lines[start-1], key)
    # Explicitly distinguish truncated definition bodies from truncated proofs.
    blocks = texts["oshow_zero_density.out"].split("\n== ")[1:]
    require(len(blocks) == 19, "declaration displays")
    clipped = {"def": [], "theorem": []}
    for block in blocks:
        name, kind = block.split(" [", 1)
        head, value = block.split("-- value (", 1)
        require("…" not in head, name)
        if "…" in value:
            clipped[kind.split("]")[0]].append(name.split(".")[-1])
    # Selected operation and argument order checks only, never expression equality.
    observations = {
        "s0": ["HSub.hSub", "Real 1 ", "HDiv.hDiv", "Real 1 ", "Real 400 "],
        "q0": ["Nat.ceil", "Real.instFloorRing"],
        "pY": ["HPow.hPow", "Nat Nat Nat", ".q0 Q", "Nat 4 "],
        "pJ": ["HMul.hMul", "Nat 8 ", "HAdd.hAdd", "Nat.log", "Nat 2 ", ".q0 Q", "Nat 1 "],
        "pN": ["HPow.hPow", "Nat Nat Nat", "Nat 2 ", ".pJ Q"],
        "DetectOf": [".MollId ->", ".Detect"],
        "CoeffSq": ["Neg.neg", "HDiv.hDiv", "Real 197 ", "Real 200 "],
    }
    for key, markers in observations.items():
        block = next(b for b in blocks if "."+key+" [def]" in b)
        tail = block.split("-- value (")[1].split("\nmodule ")[0]
        require("…" not in tail, key)
        for marker in markers:
            _, found, tail = tail.partition(marker)
            require(found, key + " " + marker)
    assembly = next(b for b in blocks if ".zero_density_box [" in b)
    terms = "final_bound_of_assembly coefficient_square_bound divisor_weight_bound zero_detection mollifier_identity blockCountOf_statement duality_inequality pair_twist_bound pair_sum_bound numeric_constants".split()
    for term in terms:
        require(term in texts["CountZAll"] and "."+term in assembly, term)
    def box(key):
        return texts[key].split("def ZeroDensityBox : Prop :=")[1].split("\n\n")[0]
    require(box("CountSt") == box("ZeroDensityBox"), "namespace comparison")
    labels = re.findall(r"^- \*\*(\d+)\*\* \| (\w+) \| provable=(\w+)", texts["summary.md"], re.M)
    require(len(set(int(i) for i, _, _ in labels)) == len(labels) == 205, "benchmark rows")
    return dict(blob_count=len(texts), source_reference_steps=len(rows),
                assembly_terms=terms, historical_display_clips=clipped,
                historical_ordered_markers=observations,
                proofnet_strength=Counter(k for _, k, _ in labels),
                proofnet_provability=Counter(v for _, _, v in labels),
                new_kernel_runs=0, new_elaborations=0, complete_region_certificates=0)


def controls():
    # Enumerate coefficients in Z[X] with index multiplication, then compare
    # with independent divisor inversion. No complex floating-point arithmetic.
    mu = [0, 1]
    for n in range(2, 33):
        mu.append(-sum(mu[d] for d in range(1, n) if n % d == 0))
    checks = Counter()
    for n in range(1, 33):
        for y in range(1, n+1):
            coeff = Counter()
            for d in range(1, y+1):
                for m in range(1, n+1):
                    coeff[d*m] += mu[d]
            for k in range(1, y*n+3):
                ref = sum(mu[d] for d in range(1, y+1) if k % d == 0 and k//d <= n)
                require(coeff[k] == (int(k == 1) if k <= y else ref), "convolution")
                checks["coefficients"] += 1
    # Specialize to the character mod 1 and s=0. Reverse one guard at a time.
    def moll(y, n, limit):
        lhs = n * sum(mu[1:y+1])
        rhs = 1 + sum(mu[d] for d in range(1, y+1) for m in range(1, n+1)
                      if y < d*m <= limit)
        return lhs == rhs
    require(moll(2, 2, 4) and not moll(2, 1, 2) and not moll(2, 2, 3), "cutoffs")
    # Quadratic characters, including zero extension. Compare the conductors
    # using nonzero residues at the other prime and a CRT lift of a nonsquare.
    primes = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
    def leg(p, n):
        return 0 if n % p == 0 else (1 if pow(n, (p-1)//2, p) == 1 else -1)
    for p in primes:
        for q in primes:
            if p == q:
                continue
            period = [leg(p, n)*leg(q, n) for n in range(p*q)]
            require(sum(period) == 0, "pair cancellation")
            for r in (p, q):
                require(any(period[n] != period[n % r] and n % p and n % q
                            and n % r == 1 for n in range(p*q)), "proper conductor")
            checks["ordered_prime_pairs"] += 1
    require(sum(leg(3,n)**2 for n in range(18)) == 12 > 9, "diagonal")
    for cap in range(1, 31):
        seen = {}
        for q in primes:
            if q <= cap:
                continue
            for f in range(1, cap+1):
                require(seen.setdefault(f*q, q) == q, "variable cofactor")
                checks["levels"] += 1
    relaxed = [(q, f) for q in (3, 5) for f in range(1, 6) if q*f == 15]
    require(len({q for q, f in relaxed}) == 2, "relaxed prime collision")
    # Divisor-square majorant and its independent four-factor count.
    d = [0] + [sum(n % i == 0 for i in range(1, n+1)) for n in range(1, 513)]
    for n in range(1, 513):
        d4 = sum(d[i]*d[n//i] for i in range(1, n+1) if n % i == 0)
        require(d[n]**2 <= d4, "divisor energy")
        checks["divisor_energy"] += 1
    # Three rows of aggregation. Check a non-injective labelling separately.
    for e in range(1, 8):
        for a in range(10):
            for b in range(10):
                for c in range(10):
                    lengths = (a, b, c)
                    bounds = [F(x, e)+F(i, 7) for i, x in enumerate(lengths)]
                    require(F(sum(lengths), e) <= sum(bounds), "row sum")
                    checks["finite_rows"] += 1
    require(sum({1: 2}.values()) < sum([2, 2]), "index collision")
    def row_ok(length, bound, guarded):
        projected = 0 if length is None else length
        return (not guarded or length is not None) and projected <= bound
    require(row_ok(None, 0, False) and not row_ok(None, 0, True), "infinite length")
    # Existential family selection vs a vacuous universal.
    for family in (set(), {0}, {1}, {0, 1}):
        for host in (False, True):
            for mink in (False, True):
                ex = not (host and mink) or any(i in family for i in (0, 1))
                require(not (ex and host and mink and not family), "empty family")
                checks["family_guards"] += 1
    require(all(False for _ in []) and not any(True for _ in []), "empty domain")
    require(all(any(i == j for j in range(2)) for i in range(2)) and
            not any(all(i == j for i in range(2)) for j in range(2)), "witness swap")
    # Correct and incorrect transports of a pointwise observable under relabelling.
    f = (0, 7, 2)
    perm = (2, 0, 1)
    require(sum(f) == sum(f[i] for i in perm) and f[0] != f[perm[0]], "aggregate")
    # A finite set of observations cannot identify an unrestricted predicate.
    baseline = lambda n: n % 2 == 0
    variant = lambda n: baseline(n) != (n == 32)
    require(all(baseline(n) == variant(n) for n in range(32))
            and baseline(32) != variant(32), "finite probes")
    for power in range(1, 25):
        for x in (2**power-1, 2**power, 2**power+1):
            n = 2**(8*x.bit_length())
            require(x**8 <= n <= (2*x)**8, "dyadic rounding")
            checks["dyadic_boundaries"] += 1
    k = F(2,400)
    require(3-4*(1-k) == -F(49,50) and 12*k == F(3,50), "energy")
    require(F(3,8)+F(21,40) == F(9,10), "stage margin")
    return dict(checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing pinned inputs")
    parser.add_argument("--published", action="store_true", help="fetch RH files from as-published in a fresh directory")
    args = parser.parse_args()
    result = inspect(*read_inputs(args.snapshot, args.fetch, args.published))
    result["bounded_controls"] = controls()
    print(json.dumps(result, sort_keys=True, indent=2))
