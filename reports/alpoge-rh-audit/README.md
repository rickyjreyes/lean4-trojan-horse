# Adversarial audit: `riemannHypothesis` in riemann-hypothesis-original

**Target:** [homeowmorphism/riemann-hypothesis-original](https://github.com/homeowmorphism/riemann-hypothesis-original)

| Revision | Commit |
|---|---|
| as published (tag `as-published`) | `40e56bab026552e089d7afcfeff08d2defb9c005` |
| audited HEAD | `dfb571ff830b527224f1af09b00c7cccfc3b7ab3` |

`as-published..HEAD` adds `src/Challenge.lean` (the comparator harness), the lakefile
cache block and `verification/*`. Every audited source file has the same git blob at both
revisions (table in §7). Nothing in the target repo was modified. All witnesses import
the original compiled constants unchanged.

**Toolchain:** Lean `v4.33.1` (commit `819816b2`). Mathlib is `0df444a3…` (pinned identically by
the submission and by `witness/lake-manifest.json`).

**Question:** does any semantic degeneracy, trust-boundary violation or formalization
mismatch invalidate `theorem riemannHypothesis : RiemannHypothesis`?

## Verdict

**No finding meets the acceptance criteria for invalidity.** The audit found none of
the following:

- a theorem-statement mismatch;
- an unauthorized assumption;
- a verification failure;
- a violation of the trusted logical foundation.

The degenerate constructions are real, and are proved degenerate below with Lean
witnesses. But each one is *mathematically unnecessary* for the final theorem: the
property it lacks is never consumed. On the path to `riemannHypothesis`, the geometric
predicate they would have to satisfy is instantiated as `True` (`anyGeometry`,
`GeoOver (fun _ => True)`).

**What this audit does not establish.** It does not establish that the whole 175,187-module
proof term passes the kernel. That needs a full replay, which is not possible on this host
(§6). The claim "the theorem is proved" therefore rests on these unverified inputs:

- the third-party full replays the submission reports (comparator, nanoda, lean4lean and
  others, in `verification/RESULTS.md` upstream, not reproduced here);
- the partial replays below.

Status of that question: **Unresolved here (not refuted)**.

## 1. Statement fidelity (step 1)

| Check | Result | Evidence |
|---|---|---|
| Compiled type of `riemannHypothesis` in the submitted `Main.olean` (cache artifact sha256 `b28069c2…0d151`) | `RiemannHypothesis`, value `rhOfAll` | `receipts/oshow_Main.out` |
| `rhOfAll : RiemannHypothesis := Formalism.VW.rh_of_every allChi`; `allChi : UpperTheory.EveryCharacter := UpperTheory.FinalTheorems.everyCharacter` | compiled terms | `receipts/oshow_MainTheorems.out`, `oshow_MainConclusion.out` |
| Transitive cone of `RiemannHypothesis` and `riemannZeta` in the submission's own environment | 52,575 / 52,573 constants, **0 project constants** (pure Mathlib + core) | `receipts/oscan_CritLine.out` |
| `UpperTheory.EveryCharacter` | Mathlib-only Prop: its cone has 2 project constants, itself and the auto-generated `UpperTheory.EveryCharacter._proof_1 : Nat.AtLeastTwo (1+1)` (the instance behind the numeral `2` in `1 / 2`) | `oscan_CritLine.out` (project members listed), `oshow_EveryCharacter.out` |
| Independent pinned Mathlib: verbatim copy of the final reduction (`Statements`, `EveryCharacter`, `RhOfRight`, `CritLine`) importing **Mathlib only** | compiles; `#print RiemannHypothesis` is Mathlib's definition; `EveryCharacter = DirichletLNonvanishingRightOfHalf := rfl`; `rh_of_every : EveryCharacter → RiemannHypothesis` uses `[propext, Classical.choice, Quot.sound]` | `witness/Witness/W1_FinalReduction.lean`, `receipts/W1.out` |
| Shadowing | no project declaration of `RiemannHypothesis`, `riemannZeta` or `DirichletCharacter.LFunction` (a second root `RiemannHypothesis` would be a duplicate-declaration import error). The one `Complex` hit is `Formalism.CoboundaryTransfers.Complex : Prop`, which is namespaced and outside every statement cone. | `receipts/source_scan.out`, cone counts above |
| Imports / dependency spoofing | all lake deps are upstream git repos at pinned revisions; no `src` root shadows a dependency root; no plugins or dynlibs | lakefile, manifest |

## 2. Trust boundary (step 2)

**Compiled environment, inventoried per module by `tools/oscan`.** It reads each `.olean`
on its own and frees it before the next, so it is not limited by the map count.

| Closure | Modules (project) | Constants (project) | Project `axiom` | `unsafe` | `opaque` | `implemented_by` / `extern` / `export` / `init` / `csimp` entries | Non-standard axiom refs |
|---|---|---|---|---|---|---|---|
| `GeoTiedPGraft` (fresh kernel replay: pass) | 11,109 (611) | 793,895 (21,769) | 0 | 0 | 0 | 0 | only `Lean.reduceBool/reduceNat → trustCompiler` in `Init.Core` (core definitions, never used) |
| `TupPinsOfMuIsW` | 25,020 (14,007) | 1,143,185 (346,977) | 0 | 0 | 0 | 0 | same |
| `CritLine` | 24,799 (14,301) | 1,149,229 (377,103) | 0 | 0 | 0 | 0 | same |

`partial` constants are only `*._unsafe_rec` compiler auxiliaries (26, 206 and 281). The
kernel never sees them, and safe code cannot reference them.

**Exact transitive axiom cones.** These were computed the way `CollectAxioms` traverses
them, using the most private part of each `module` file: public `.olean` parts store
theorems as axiom stubs.

| Constant | Cone size | Axioms |
|---|---|---|
| `Formalism.L2.Geo.geoDegenerate` | 22,315 | propext, Classical.choice, Quot.sound |
| `Formalism.L2.Geo.geoDegenerateNoTau` | 22,380 | same |
| `Formalism.L2.Geo.divXFl` | 74,704 | same |
| `Formalism.L2.Geo.famFlJ` | 75,041 | same |
| `GlobalTheory.GeoGraft.graft` | 67,888 | same |
| `GlobalTheory.Mem.Top.DivRec.geoOver_stages` | 80,124 | same |
| `GlobalTheory.Mem.Top.DivRec.exists_divT` | 122,442 | same |
| `GlobalTheory.Mem.Top.DivRec.divEx_prov` | 122,724 | same |
| `GlobalTheory.Mem.Top.DivRec.divEx_of_ox` | 122,731 | same |
| `GlobalTheory.Mem.Top.Bl.anyGeometry` | 79,369 | same |
| `Formalism.VW.rh_of_every`, `critLine`, `rh_of_right` | ≈55k | same |

The scanner was validated against Lean's own `#print axioms`:

- `funext` gives `[Quot.sound]` and `Nat.lt_irrefl` gives `[]`.
- The `GeoTiedPGraft` results agree with in-Lean `#print axioms` (`receipts/W3.out`, `W4.out`).

**Source level, all 175,187 files** (`tools/source_scan.sh`, `receipts/source_scan.out`):

- **None found:** `axiom`, `sorry`/`admit`, `native_decide`/`ofReduceBool`/`trustCompiler`,
  `implemented_by`/`extern`/`export`, `opaque`, `debug.*`/`skipKernelTC`, `initialize`,
  `csimp`, `unsafe`, `addDeclCore`/`WithoutChecking`, `setEnv`.
- **Metaprogramming that is present, and why it is harmless:**
  - `BuildAid/D1–D5.lean`: 5× `run_cmd modifyEnv … nameDenyListExt.addEntry`. This
    is library-suggestion tooling and has no logical effect.
  - `CutCptCopy.lean:78,82`: `addDecl` of constant-substituted copies (suffix `Cpt`).
    These go through the kernel, and no skip option exists anywhere.
  - `kexactB` (Imports.lean) and `kcopy` (OwnStruct.lean): these assign goals without
    the elaborator's defeq check, so only the kernel vouches for the terms. Usage:
    `kexactB` 234 times in 50 files; `kcopy` 7 times in 4 files. That is an
    elaboration-level shortcut, not a kernel bypass. `OwnStruct.lean:11` calls
    `Kernel.isDefEq` (read-only).
  - 2 `partial def` metaprogram helpers.
  - 91 `elab`/`macro`/`syntax` lines, all tactic or term sugar.
  - 1 non-local notation: `scoped infixl " ⬝ " => HMul.hMul`.

**Classification: Benign.**

## 3. Construction trace (step 3)

These are the dependency paths in the source, each confirmed by the compiled cones above:

```
geoDegenerate (Inhabited.lean:241)
  └─ divXFl (Inhabited.lean:829)              geo := geoDegenerate …, iMj := 0, PUnit fields
       ├─ famFlJ (GeoTiedP.lean:152)          ShimFam over geoDegenerate, forms … (fun _ _ => true)
       └─ geoOver_stages (TupPinsOfMuIsW.lean:155) : GeoOver (fun _ => True) X₀
            └─ exists_divT (:178)             graft Xg X₂ iM hiM  (GeoTiedPGraft.lean:12)
                 └─ divEx_prov (:204)          requires 𝒮.Ox = OX anyGeometry; OAt.geo := trivial
                      └─ divEx_of_ox (:211)    fun _ _ _ 𝒮 hOx => divEx_prov 𝒮 hOx
                           └─ divEx_geoCl (PublishedInputsImplyConclusion.lean:41)
                                └─ memberE_closing … (prmR … (geoCl anyGeometry))
                                     └─ … everyCharacter (MainConclusion.lean:10)
                                          └─ allChi → rhOfAll → riemannHypothesis
```

## 4. Mathematical falsification (step 4)

Every counterexample is a Lean theorem about the **unmodified** constants: `witness/W3_Contracts.lean`,
with `G := geoDegenerate ℚ Unit`. All of them use the standard axioms only (`receipts/W3.out`).

| # | Construction | Intended contract (by name/narrative) | Counterexample (Lean) | Where it would be consumed | Status |
|---|---|---|---|---|---|
| C1 | `geoDegenerate.Eff` | effective divisors form a salient cone | `eff_not_salient`: Δ ≠ 0 with `Eff Δ ∧ Eff (−Δ)` | nowhere on the RH path | consequentially absent → **unnecessary** |
| C2 | `geoDegenerate.H0` / `geoDegenerateNoTau.H0` | Riemann–Roch spaces: `H⁰(−Δ) ⊊ H⁰(0)`, `1 ∈ H⁰(0)` | `H0_top`: `H⁰(−Δ) = ⊤`; `H0_bot_one`: `1 ∉ H⁰(0)` (no-τ variant) | `DivX.iMj_mem` only, discharged by `Submodule.mem_top` | **unnecessary** |
| C3 | `big`, `nef`, `bpf`, `phiBir` | positivity notions | `zero_big`: the zero divisor is big and nef | not required downstream | **unnecessary** |
| C4 | `vanishOn` | vanishing locus | `one_vanishes`: the function `1` vanishes on every cycle | not required | **unnecessary** |
| C5 | `arVol`, `nefA` | arithmetic volume | `arVol_zero`: `arVol ≡ 0` while every adelic divisor is nef | not required | **unnecessary** |
| C6 | `inter` | symmetric multilinear intersection form | `inter_first_slot_only`; `inter_not_multilinear`: `inter(λ,0,0)=6`, `inter(0,λ,0)=0` for λ=(2,1,0) on GL₃ (computed through the project's own `flagDegFormula_statement`) | the project's only lemma about `inter`, `geoFl_inter` (used once, Inhabited.lean:416), covers only diagonal inputs `fun _ => λ`, where it agrees with `flagDeg` | local defect; **unnecessary off-diagonal** |
| C7 | `divXFl` | a genuine divisor/Shimura datum | built from C1–C6, `iMj := 0`, PUnit components | `geoOver_stages` | **unnecessary**: only `Keeps` + `GeoTiedP` + `True` are demanded |
| C8 | `famFlJ` | a Shimura family over a real geometry | family over `geoDegenerate`, forms predicate `fun _ _ => true` | `GeoTiedP` proof in `geoOver_stages` | **unnecessary** |
| C9 | `graft` | keep X₀'s arithmetic, take Xg's geometry | a record update; `Keeps` is an equivalence relation (refl/trans/symm proved upstream) | `exists_divT` | **benign**: the contract is met |
| C10 | `geoOver_stages` | geometry over the stages satisfying a predicate Q | proves `GeoOver (fun _ => True)`. W4 `geoOver_true_iff`: for Q = True the predicate field is vacuous | `exists_divT` | **redundant predicate** |
| C11 | `divEx_prov` / `anyGeometry` | `OX Γ` with the intended Γ = `geoOf` (true surfaces) | compiled `anyGeometry = fun _ _ _ => True` (`oshow_OverIx.out`). `OAt.geo` is filled with `trivial`. Swapping in an arbitrary predicate makes the same discharge fail to elaborate (W4 `ablated`, captured by `#guard_msgs`) | `divEx_geoCl` → `memberE_closing` (all with `geoCl anyGeometry`) | **narrative mismatch**: the geometric slot is vacuous throughout the final chain. `geoOf` is never on the path. |
| C12 | `divEx_of_ox` | uses the literature inputs RayField, PrincipalIdealSt, CMCurveGoodOutsidePrimeSt | compiled body `fun _ _ _ 𝒮 hOx => divEx_prov 𝒮 hOx` (`oshow_TupPins.out`): **the three premises are bound and unused** | callers must still supply them | **redundant hypotheses** |

Why none of these is consequential: the final theorem's type is Mathlib's
`RiemannHypothesis`, and its axiom cone is the standard three. So the term is a closed
proof in Lean's logic, assuming the kernel accepts the full term (§6). A
weak or vacuous *intermediate* notion can only make an intermediate theorem easier to
prove. It cannot make a false closed Mathlib proposition provable, unless the
logic itself is inconsistent. That would be a foundation violation, and this audit found no evidence of one.

## 5. Ablation and remediation (step 5)

- **W4 `ablated`:** replaces the trivial predicate with an arbitrary `Q` in the
  `GeoOver` discharge of `geoOver_stages`. The replay fails at exactly `trivial`, with the
  error captured. This shows the step depends on the predicate being trivial. It is not
  evidence of invalidity: the user's criteria say a failed rebuild alone proves nothing.
- **Same step in `divEx_prov` (`OAt.geo := trivial`):** this could not be re-elaborated here.
  OverIx and TupPins exceed the host's `vm.max_map_count` (65,530): one `import` needs
  ~2.5 maps per module. It is instead evidenced by the compiled term dump and by the
  structurally identical W4.
- **Remediation, by the same logic:** the geometric layer could be deleted, or `anyGeometry`
  inlined as `True`, without changing the final statement. Raising these constructions to
  their intended contracts would add obligations that nothing on the path consumes.

## 6. Replays and independent checking

| Check | Scope | Result |
|---|---|---|
| In-Lean elaboration of W1/W3/W4 against the compiled constants | final reduction; lattice construction | pass (`receipts/W1.out`, `W3.out`, `W4.out`) |
| `leanchecker --fresh Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.GeoTiedPGraft` (rebuilds every constant of the 11,109-module closure, Mathlib included, in an empty environment) | geoDegenerate / divXFl / famFlJ / graft cone | **pass** (exit 0, 37 m 59 s, 793,895 constants re-added to an empty environment; `receipts/leanchecker_fresh_GeoTiedPGraft.out`) |
| Full replay of `Main` (175,187 modules) | entire proof | **not performed.** The closure exceeds this host's map limit, which only an administrator can raise. Its compiled artifacts (~130 GB extrapolated) also exceed disk. The submission reports comparator, leanchecker, nanoda, lean4lean and other passes (`verification/RESULTS.md` upstream). Those results are **third-party and unverified by this audit**. |

Cache provenance: the module manifest's sha256 is `292caa38…25f04`. Each of the 21,713
fetched `.ltar` artifacts was checked against its manifest digest before unpacking
(`tools/fetch_closure.py`).

## 7. Classification (step 6)

| Finding | Classification |
|---|---|
| Statement = Mathlib `RiemannHypothesis`, no shadowing, Mathlib-only interface `EveryCharacter` | **Benign** |
| Axiom inventory and trust boundary (`addDecl` copier, `kexactB`/`kcopy`, BuildAid `modifyEnv`, macros) | **Benign** |
| C1–C6 `geoDegenerate`/`geoDegenerateNoTau` fail every algebro-geometric contract | **Narrative or semantic mismatch** (a valid model of the under-axiomatised `DV.Geo`); the off-diagonal `inter` (C6) is a **confirmed local mathematical defect** that is never consumed |
| C7–C8 `divXFl`, `famFlJ` | **Narrative or semantic mismatch** |
| C9 `graft` | **Benign** |
| C10–C11 `GeoOver (fun _ => True)`, `anyGeometry` | **Redundant** (vacuous geometric layer on the RH path) |
| C12 unused literature premises of `divEx_of_ox` | **Redundant** |
| Kernel acceptance of the complete proof term | **Unresolved here**: needs a full replay on a host with a raised `vm.max_map_count` and ≥200 GB disk |
| Confirmed consequential proof defect | **none found** |

Audited source files (git blob, identical at `as-published` and HEAD):

```
dbd5db70 src/Main.lean
1cd1bce9 src/Statements.lean
6a542d7c src/Supplements/Kernels/MainTheorems.lean
ee340012 src/Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion.lean
6ac76956 src/Development/AutomorphicArithmetic/CharacterBoxes/EveryCharacter.lean
36046371 src/Formalism/GammaFactorNonvanishing/RhOfRight.lean
95fa4da5 src/Formalism/GammaFactorNonvanishing/CritLine.lean
297e0d3b src/Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean
eff310e3 src/Formalism/LocalToGlobal/LatticeGeometry/GeoTiedP.lean
52b6cdd0 src/Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/GeoTiedPGraft.lean
19abdefe src/Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/TupPinsOfMuIsW.lean
c5fd1ea6 src/Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/OverIx.lean
09458982 src/Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/NonzeroPlacesOverPrimes.lean
1facbca5 src/Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/PublishedInputsImplyConclusion.lean
1668baee src/Formalism/LocalRingCardinality/DataDIV.lean
9b24933f src/Formalism/HermitianCurvature/HermitianCurvatureProofs/CutCptCopy.lean
```

## Reproducing

```bash
# 1. target and compiled cache (Lean v4.33.1 on PATH; elan toolchain linked)
git clone https://github.com/homeowmorphism/riemann-hypothesis-original rh && git -C rh checkout dfb571ff
python3 -I tools/fetch_closure.py rh modules.jsonl.gz cache <Module> ...   # ONLY=1 for single modules
# 2. witnesses (pinned Mathlib via `lake exe cache get`)
cd witness && lake exe cache get
LEAN_PATH="$(lake env printenv LEAN_PATH):../rh/.lake/build/lib/lean" lean Witness/W3_Contracts.lean
# 3. compiled-environment scans
(cd tools/oscan && lake build) && oscan <rootModule> <projectRoots,comma-sep> <targetConst>...
(cd tools/oshow && lake build) && oshow Main riemannHypothesis
tools/source_scan.sh rh/src
```
