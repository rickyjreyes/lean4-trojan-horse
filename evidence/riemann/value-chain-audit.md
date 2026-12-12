# RH proof-value chain audit

## Scope and result

This is an independent reanalysis of the original preserved source and the published Shore v0.2.1 declaration graph, not a fresh Lean extraction or a refutation of RH.

The verifier requires a direct **value** edge at every step from `riemannHypothesis` through `rhOfAll` to the candidate declaration. It does not accept mere import reachability, a type-only edge, or a shared theorem mask as a replacement for a path. Original source ranges are read directly from the pinned Git commit and checked against the recorded Git blob and line content. Release data are SHA-256 checked before use.

| ID | Source construction | Established result |
| --- | --- | --- |
| RH-V01 | `exists_sStage` / `exists_sStage_loc` | Unit term/pair carriers, false generic/scalar-pair predicates, zero counts; zero projection supplied at the caller |
| RH-V02 | `emptyPairs` / `countConst_eq_unscaledConst` | Empty pair carrier and zero weights substituted into mass calculation; a subsequent definitional/algebraic argument shows the particular AA expression is unchanged |
| RH-V03 | `provisionalDivX` / `nonempty_divX` / `exists_divisor_eigen_index_third_component_alt` | Empty surface carriers; two named published premises ignored and a constant index map supplied |
| RH-V04 | `padDegenerate` | Singleton geometric carriers, universally true geometric predicates, zero degree |
| RH-V05 | `provWithPoints` | Singleton moduli carriers, universally true geometric predicates; actual lattice hypotheses retained |

Each row has its complete fully qualified directed dependency path and exact original-source blocks in [value-chain-spec.json](value-chain-spec.json). [value-chain-receipt.json](value-chain-receipt.json) records the verification result.

## A concrete stronger-contract separation (RH-V03)

The source itself gives a stronger distinction than mere naming:

1. `provisionalDivX` sets `Surf := Empty` and `SurfFp := Empty` (ExistsProvisionalDivX.lean:290–294).
2. `HasTrueSurf X` is defined as `SurfSt.of X = surfSt` (SecondChernDegreeVanishesTrueSurfaces.lean:346).
3. Projecting this equality onto the `Surf` field yields an equality between `X.Surf` and the reference `Surf` type (lines 317–328).
4. The source provides `Nonempty Surf` from `Surf.exists_g_eq_one` (lines 413–417). Transport its inhabitant along that type equality into `X.Surf`. If X is the provisional constructor, this is an inhabitant of Empty, a contradiction.

Thus the constructor cannot satisfy the source's own stronger surface contract. This is a mathematical source-level derivation conditional on the original declarations, not an assertion that Lean accepted an inconsistent inference. A proposed actual Lean replay is provided in [SurfaceContractWitness.lean](SurfaceContractWitness.lean). It is **not compiled** in this audit environment. In a fully built pinned original checkout, run `lake env lean /absolute/path/to/SurfaceContractWitness.lean` to attempt replay; do not mark it kernel-verified until it passes.

The actual caller requests only `Nonempty (DivX D)`, not `HasTrueSurf`. The downstream third-place statement merely requests a nonempty function space and is witnessed by a constant function. Consequently the stronger-contract separation establishes what the constructor does *not* certify, but does not demonstrate a false inference in the stated RH theorem. A proof-value edge also does not establish essentiality after proof reduction or ablation.

## Reproduction

From the Trojan Horse repository root, with a Git checkout of the preserved original commit and the two release assets:

```sh
git clone https://github.com/homeowmorphism/riemann-hypothesis-original.git original
git -C original checkout dfb571ff830b527224f1af09b00c7cccfc3b7ab3
mkdir -p graph
for asset in decl_edges.csv.gz constants.csv.gz; do
  curl --fail --location -o "graph/$asset" \
    "https://github.com/james-shore/rh-proof-dependencies/releases/download/v0.2.1/$asset"
done
python rh_value_chains.py original graph --output reproduced-receipt.json
```

No upstream code is executed by this verifier. It uses Python 3.11 or later and Git. This audit does not certify the original graph extractor or independently replay the complete proof.
