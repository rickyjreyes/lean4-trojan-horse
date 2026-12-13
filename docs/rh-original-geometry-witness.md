# Original RH: explicit geometry path and distinguishing witness

## Reproduced result

The [pinned manifest](../evidence/verification/rh-original-geometry.json) and
[generated receipt](../evidence/verification/rh-original-geometry-receipt.json)
record 17 verified Git source blobs, 21 explicit source-body references and 26
field/declaration anchors, at commit
`dfb571ff830b527224f1af09b00c7cccfc3b7ab3` of the preserved original proof.
These references are not merely file imports. They include named calls in
actual theorem/definition bodies. They do not certify the elaborated proof
term, tactic selection, proof relevance, or extraction of information from the
geometry certificate. The condensed rewrite is a different target.

The source reference chain begins with `riemannHypothesis`, continues through
`rhOfAll`, `allChi`, `everyCharacter`, the literature/half-plane reduction,
`hypotheses_nonempty_of_unramified_exponents_alt`,
`member_exists_baseLattice_alt`, `memberE_closing_alt_alt`, `divEx_geoCl`,
`divEx_of_ox`, `divEx_prov`, `exists_divT`, `geoOver_stages`, and `divXFl`,
and ends at `geoDegenerate`. The receipt retains each intervening edge and its
exact source coordinate rather than inferring a path from imports.

## Distinguishing mathematical test

At the [exact model](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/src/Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean#L241-L270),
`Dv` is a lattice of integer-valued arrays, and `Eff` is identically `True`.
For `Tau = Unit` and `N = 2`, choose `d = (1,0)` and `-d = (-1,0)`.
Both are effective in the implemented predicate and `d ≠ 0`.

Under the conventional interpretation of ordinary Weil divisors as formal
integer combinations of prime divisors, effectivity requires each coefficient
to be nonnegative. If both a divisor and its negative are effective, every
coefficient is zero. Hence the effective cone is pointed. The exact source
model fails that independent contract. There is no injective additive map from
this model's divisors to ordinary Weil divisors that sends all its effective
divisors to effective divisors: applying it to both `d` and `-d` would send `d`
to zero, contradicting injectivity.

Importantly, `DV.Geo` requires only zero effectivity and closure under addition,
not pointedness. This witness establishes a failure of the stronger *faithful
ordinary-divisor interpretation*, not a violation of the explicitly weak
Lean structure's axioms. It does not alone show that the numerical inequality
uses pointedness or that a kernel accepted a false proposition.

## Independent cross-field dimension contract

The same source sets `Fn Y = F`, `H0 Y d = ⊤`, and `hdim Y i d = 0` for
all inputs. Therefore the section space at degree zero is the whole field
as a vector space over itself, of dimension exactly 1, whereas the reported
zero-degree cohomological dimension is 0. If `hdim` is meant to compute
cohomology dimensions, the necessary identity `hdim Y 0 d = finrank F (H0 Y d)`
fails for every divisor. This uses the actual field type and actual projection
values rather than interpreting a weight vector as a geometric divisor. The
weak `DV.Geo` axioms do not require that identity, and use of degree-zero
`hdim` in the terminal proof has not been established. It is a second local
contract mismatch, not a formal contradiction.

## Other verified source observations

- `geoCl anyGeometry` is universally inhabited via the base constructor. It
  requires no actual geometric property of the input (compare `geoOf`).
- The model makes `H0` top and `vanishOn` true for all arguments.
- `divXFl` chooses a single component and an identically zero section map
  `iMj`; if a domain is nontrivial that map cannot be injective. `divXFl`
  satisfies section membership using top. The nontriviality and actual use
  of the section map must be assessed at the concrete root.
- `graft` retains the original numerical/lattice fields while installing the
  selected section map. `divEx_of_ox` ignores its first three named inputs
  and calls `divEx_prov` with the slots and equality.

The distinction matters: an abstract intermediate construction can be
coherent and sufficient for a proof even when it does not model the ordinary
geometry suggested by its names. An actual RH refutation requires a failed
necessary inference, a mismatch in the authentic terminal statement or
trusted definitions, or a reproducible failure of the relevant verification
pipeline. The original archive's [verification report](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/verification/RESULTS.md)
records independent checks; this source test does not overturn them.

## Reproduce

Read only Git objects (no upstream build, import, or code execution):

```sh
python rh_geometry_witness.py --git original.git --output geometry-receipt.json
```

Alternatively supply exact source snapshots fetched for the listed commit:

```sh
python rh_geometry_witness.py --snapshot /path/to/snapshot
RH_SOURCE_SNAPSHOT=/path/to/snapshot python -m unittest discover -s tests -p test_rh_geometry_witness.py -v
```

This verifies each source file's Git blob hash and exact body anchor. It is a
purpose-built source check, not a Lean parser. The committed receipt was
reproduced against exact pinned snapshots, not reconstructed from screenshots.

[Optional exact-upstream Lean driver](../examples/rh-original-geometry/Witness.lean):
run `lake env lean /absolute/path/to/Witness.lean` inside an isolated checkout
of the original proof, with the original toolchain and verified dependencies.
The driver was authored for the upstream definitions but **has not been
compiled or replayed** in this audit. The original full dependency closure
requires resources beyond the local audit environment. The next decisive step
is to obtain the actual elaborated proof-value dependency path and test the
necessary numeric lemmas against strengthened, independently frozen contracts.
