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

**No finding meets the acceptance criteria for invalidity.** (Consequential-dependency follow-up: §8. On the complete compiled proof graph, every degenerate construction reaches `riemannHypothesis` only through the proof of one geometry-free proposition, `Nonempty HypsAlt`, §8.7.) The audit found none of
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
| C1–C6 `geoDegenerate`/`geoDegenerateNoTau` fail every algebro-geometric contract | **Narrative or semantic mismatch** (a valid model of the under-axiomatised `DV.Geo`); the off-diagonal `inter` (C6) is a **confirmed local mathematical defect**; its only in-cone consumers are ∀G transports (§8.3) |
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

## 8. Consequential dependency (follow-up audit)

This section answers the follow-up question: do the confirmed local defects feed an inference
on the path `allChi` → `rhOfAll`? All edges below are **compiled proof-term edges**. They are
constants occurring in the stored type or value of a declaration, read by `tools/owalk` from
the submitted `.olean` files one module at a time. Imports and source text are not used.

### 8.1 The backward walk

`tools/run_walk.sh` runs `owalk` from `riemannHypothesis` over the whole 175,187-module `Main`
closure. It fetches, digest-checks, reads and deletes each module in turn, so it never hits the map limit. It writes
`graph.tsv`, one line per project constant in the backward cone, with its kind, its module and
the constants it uses. `tools/graph_analyze.py` computes from that file the shortest root→target
proof paths, the direct in-cone referrers and the transitive consumers.

**The walk is complete** (`receipts/owalk_riemannHypothesis.out`, 3 h 47 min). It read
146,201 of the 175,187 project modules; the others contain no constant of the cone. There were
0 fetch errors. The cone has 1,476,922 constants (1,263,965 in project modules), and its axioms
are exactly `propext`, `Classical.choice`, `Quot.sound`.

**Index gap, and how it was closed.** The main walk left 167 referenced names unresolved. The
cause was a bug in `tools/walk_plan.py`'s source index, which locates candidate modules:

- declarations with explicit universes, `theorem X.{u}`, were indexed as `X.`;
- in a few files, `end Foo` closing a dotted namespace `namespace A.B.Foo` lost the whole namespace.

The tooling fixes:

- the `.{u}` case is fixed in `walk_plan.py`;
- the remaining 24 names were located by grep (`walk2/index_supp.tsv`);
- `owalk` gained a supplementary mode: `OWALK_KNOWN` skips everything already walked, and
  `OWALK_ROOTS` starts from the missed names (`tools/run_supp_walk.sh`).

Two supplementary walks (`receipts/owalk_supp.out`, `owalk_supp2.out`) resolved all 127
ordinary names. They added 1,257 project constants and no new axioms.

The last 40 names are auto-generated equation lemmas (`f.eq_N`) and congruence lemmas
(`X.congr_simp`), which no module's constant table stores. For every one of them, the base
declaration `f` / `X` is in the cone (`receipts/realized_bases.tsv`). Their statements and
proofs mention only `f`'s body, `X`'s type, and core/Mathlib congruence lemmas, so they add
no edges to project constants beyond those already present.

The analysis below runs on the **merged** graph: main walk plus both supplementary walks,
1,333,240 project nodes, all reachable from the root.

### 8.2 The geometric slot on the main spine

The `anyGeometry` chain is **on the main proof spine**. The shortest compiled proof path
has 15 edges:

```
riemannHypothesis → rhOfAll → allChi → everyCharacter → everyCharacter_of_row
→ every_character_of_literature_of_vWin → every_character_of_theta_integrals_local_matching
→ nonempty_hyps_definite_side_of_closed_bound → hypotheses_nonempty_of_unramified_exponents_alt
→ large_unramified_exponent_bundles_exist_alt → member_bundles_large_unramified_exponents_alt
→ member_exists_baseLattice_alt → exists_baseLattice_of_prime_alt → exists_baseLattice_of_pair_alt
→ memberE_closing_alt_alt → divEx_geoCl → divEx_of_ox → divEx_prov → exists_divT → geoOver_stages
```

(The path continues 5 more edges to `geoOver_stages`. In §5 and §7 the closing lemma was named as
`memberE_closing`. The compiled spine actually uses its variant `memberE_closing_alt_alt`;
`memberE_closing` itself is not in the cone: final walk.)

In-cone direct referrers of `GlobalTheory.Mem.Top.Bl.anyGeometry`, at least these 16 (`graph_partial2.out`, a mid-walk snapshot; final paths are in `owalk_riemannHypothesis.out`):

- `parametersOfDependence`;
- `open_orbit_of_unramified_exponents_alt`;
- `UpperTheory.GalC.final_of_alt`;
- `nonempty_hyps_definite_side_of_closed_bound`;
- every link from `hypotheses_nonempty_of_unramified_exponents_alt` down to `divEx_prov`.

The faithful filter `geoOf` is **not in the cone** (final walk).

**Where the geometry is erased.** Compiled types were dumped with `oshow`, raw `Expr` with fully
qualified names (`receipts/oshow_spine.out`, `oshow_HypsAlt_mk.out.gz`).

| declaration (on spine, top-down) | type mentions `anyGeometry` / `geoCl` |
|---|---|
| `every_character_of_green_v_win`, `zero_free_all_of_green_v_win` | no |
| `every_character_of_theta_integrals_local_matching` | no |
| `nonempty_hyps_definite_side_of_closed_bound` | **no**: its conclusion is `Nonempty (HypsAlt …)` |
| `GlobalTheory.Fc.HypsAlt`, and every field type of `HypsAlt.mk` (8.3 MB dump) | no; also no `GeoP`, `DivX` or `DV.Geo` |
| `hypotheses_nonempty_of_unramified_exponents_alt` | **yes**, in its hypotheses |
| `exists_baseLattice_of_prime_alt`, `exists_baseLattice_of_pair_alt`, `memberE_closing_alt_alt`, `divEx_geoCl` | yes |

So the degenerate geometric layer is internal to the proof of the single proposition
`Nonempty (HypsAlt (fun 𝒞 => Closed 𝒞 fun Fm _ => LinkN Fm) DefiniteSideCondition)`. Its type is
geometry-free. Inside that proof, `geoCl anyGeometry` is passed as the slot-filter argument
`Γ : GeoP` to Γ-polymorphic lemmas:

- `open_and_linked_of_stronger_extension_alt`;
- `linked_bundles_l3_of_open_alt`;
- the `rowFun_at_gridA_alt` output `hCF0`.

These are stated ∀ Γ (source lines 63–71 of `SiegelEisensteinSecondTermHypotheses.lean`).
Only one lemma uses the instance: `divEx_geoCl`, which supplies `DivEx` for the trivial
filter (`OAt.geo := trivial`, §5 C11).

**Consequence.** Everything above `nonempty_hyps_definite_side_of_closed_bound` sees only
the inhabitant of a geometry-free `Prop`. Its value is irrelevant (proof irrelevance), and so is
the route by which it was obtained. The narrative step "the slots are realised by geometric
divisors (`geoOf`: true surfaces)" is **not** what the proof establishes. The proof establishes
the weaker statement with the filter `True`, and it then needs nothing more. This confirms C11
as a **narrative mismatch that is legitimately bypassed**, not as an invalid inference. A
faithful replacement Γ = `geoCl (geoOf Q)` would require a new proof of `DivEx` for true surfaces. The
submission contains no such proof (W4 `ablated`). The final theorem does not need one, because
`HypsAlt` never mentions Γ.

### 8.3 The intersection number `inter`

`DV.Geo.inter` **is** in the cone. That overturns the earlier "never consumed" wording, which was
based on the GeoTiedPGraft closure only. The final walk lists 7 in-cone referrers:

- `AlgPkg.mk` and `AlgPkg.degA_ofW`, the structure contract;
- `algDegenerate` and its `_proof_3`/`_proof_4`, the degenerate instance;
- `GeoDivTr.formsT._proof_3` and `GeoDivTr.shimUT._proof_4`, in
  `DivisionLocalDataPreservedDivisionLatticeChange`.

The two `GeoDivTr` proofs have compiled types beginning
`∀ {D : D7} {G : DV.Geo …} … {algW : ∀ j, AlgPkg D G …}` (`receipts/oshow_GeoDivTr_inter.out`). They
are the auto-generated field proofs of `formsT`/`shimUT`, which transport an `AlgPkg`/`FormsPkg`
along `setDiv`, field by field (`{ P with … }`). The contract and the degenerate instance are
treated in 8.7.

Both are **universally quantified over the geometry `G`**. They therefore cannot use any
property of the particular values `inter(λ,0,0) = 6`, `inter(0,λ,0) = 0`. Whatever they need
about `inter` arrives through the `AlgPkg` argument, and every constructed instance of that
argument is itself kernel-checked. No consumer of `inter` needs symmetry, multilinearity,
numerical equivalence or positivity *as a property of the degenerate model*.

The bridge Props that do demand such properties are false on the model:

- `AsymptoticRiemannRoch`, `GloballyGeneratedNef`, `AdmG` are false on the model (W5, below);
- `KawamataViehweg`, `ArithmeticHilbertSamuel` are trivially true (`rfl`).

Their only consumer is `HeightShare`. `HeightShare` uses them as *hypotheses* (`ShareGeneral G C :
AdmG G → …`). So on the model, `ShareGeneral` is vacuous, and W5 proves it outright with an empty
argument.

### 8.4 W5: kernel-checked bridge counterexamples (`witness/Witness/W5_Bridges.lean`)

| theorem (against the unmodified `geoDegenerate`, `HeightShare` bridges) | result |
|---|---|
| `inter_lam : G.inter 3 (fun _ => lam) = 6`, `inter_zero : G.inter 3 (fun _ => 0) = 0` | proved |
| `not_asymptoticRiemannRoch : ¬ AsymptoticRiemannRoch G` (`h⁰ = 1` against `inter·τ³/3!`, take τ = ⌈\|C\|⌉+2) | proved |
| `not_globallyGeneratedNef : ¬ GloballyGeneratedNef G` (`big ↔ 0 < inter` fails at `N = 0`) | proved |
| `kawamataViehweg_holds`, `arithmeticHilbertSamuel_holds` (`hdim = 0`, `arVol = arTop = 0`) | proved by `rfl` |
| `not_admG : ¬ AdmG G`, hence `shareGeneral_vacuous : ShareGeneral G C` | proved |

`receipts/W5.out`: every theorem depends only on `[propext, Classical.choice, Quot.sound]`.

### 8.5 Classification of each candidate

Patterns:

- **(A)** an ∃/`Nonempty` supply whose placeholder fields are not consumed beyond the structure's contract;
- **(B)** a degenerate witness inside the proof of a ∀-statement;
- **(C)** a bridge Prop that is false on the model, so the guarded statement is vacuous there;
- **(D)** a geometric class instantiated as `True`.

| candidate | in cone (final) | pattern | does it propagate to a geometry-dependent conclusion? |
|---|---|---|---|
| `anyGeometry`, `geoCl anyGeometry`, `divEx_prov`, `divEx_of_ox`, `divEx_geoCl`, `exists_divT`, `geoOver_stages`, `memberE_closing_alt_alt` | yes (spine) | D / A | no: erased at `Nonempty HypsAlt` (8.2) |
| `DV.Geo.inter` | yes | ∀G transport | no (8.3) |
| `geoDegenerate`, `padDegenerate`, `algDegenerate` | yes, via `geoOver_stages` | A (W1/W3) | no: behind the single cut (8.7) |
| `geoDegenerateNoTau`, `geoFl_inter`, `geoTiedP_satisfiable`, `memberE_closing`, `geoOf` | **not in cone** | n/a | n/a |
| `divXFl`, `famFlJ`, `graft` | referenced from `geoOver_stages`/`exists_divT` | A | `GeoOver (fun _ => True)`: only the contract fields are extracted |
| `SpectralModel.exists_sStage`, `exists_sStage_true`, `exists_sStage_loc` | yes | A | placeholder spectral fields (`Term := Unit`, `aTerm := 0`, …) are an ∃-witness of `SStage` |
| `emptyPairs` | yes | B | used inside `countConst_eq_unscaledConst`, whose statement is ∀ Q; true for every Q, so the witness carries no information |
| `provWithPoints`, `provisionalDivX` | yes / referenced | A | ∃-witnesses with placeholder `Lev`/`shv` |
| `HeightShare` bridges (`AdmG`, ARR, GGN, KV, AHS) | 98 name hits | C | vacuous on the model (W5); its only outside user is `FlipOneTwo` |

### 8.6 Why no defect can propagate past a `Prop` boundary

In each case the degenerate object's last appearance is inside the proof of a proposition whose
type does not mention it: `Nonempty HypsAlt`, `∀ Q, …`, `∃ s : SStage, …`. Lean's `Prop` is
proof-irrelevant. A consumer of such a proposition receives only its statement, so it can use
only what the statement asserts. For the result to be invalid, one of these geometry-free
statements would itself have to be false, and that would contradict its kernel check.
The trust boundary already covers that case (§2: standard axioms only, no `sorry`/`unsafe`/opaque
constants, no `implemented_by`, and an independent `leanchecker --fresh` pass on the
GeoTiedPGraft closure).

What the audit **cannot** certify is narrative fidelity. The Lean statements on the spine, `HypsAlt` and
its fields among them, are much weaker or differently shaped than the literature theorems they are named
after. That affects only how one *reads* the proof. It does not affect whether Mathlib's
`RiemannHypothesis` follows, provided the full term is kernel-valid (§6, unresolved here).

### 8.7 Single vertex cut (final graph)

`tools/graph_cuts.py` runs on the merged graph (`receipts/graph_cuts_merged.out`). For each cut,
it deletes that declaration and checks which targets remain reachable from `riemannHypothesis`.

**Deleting the single declaration `UpperTheory.Lit.nonempty_hyps_definite_side_of_closed_bound`
disconnects all of these:**

- `geoDegenerate`, `padDegenerate`, `algDegenerate`;
- `divXFl`, `famFlJ`, `graft`, `divEx_prov`, `divEx_geoCl`;
- both `exists_sStage`, `provisionalDivX`, `emptyPairs`, `provWithPoints`;
- every proof-level use of `inter`: `AlgPkg.degA_ofW`, `GeoDivTr.formsT._proof_3`, `GeoDivTr.shimUT._proof_4`, `algDegenerate`.

The compiled conclusion of that declaration is `Nonempty (HypsAlt …)`. Its type, and the
type of every field of `HypsAlt.mk`, mentions no geometry (8.2). So every degenerate
construction reaches the final theorem only through the proof of one geometry-free proposition.

Three targets survive the cut. Each one's only surviving referrer:

| target | only referrer reachable without the cut | why it carries no information |
|---|---|---|
| `anyGeometry`, `geoCl` | `parametersOfDependence := parametersOfExtension (extensionWithList hL cDep) SExt.none (geoCl anyGeometry)` | it is passed to `boundAtTwoThree_linked_of_recT (hP) (p : Parameters hL)`, which is proved **for every** `p` |
| `inter` | `AlgPkg.mk`: the *type* of the structure constructor, reached through type definitions `closed_linkEta_of_duty → TiedDataSAlt → GeoTiedP → ShimFam → ShimU → AlgPkg` | the one `AlgPkg` contract about `inter` is `degA_ofW : degA c (G.ofW … Δ …) = G.inter (Yv c) (fun _ => Δ)`. It evaluates `inter` only at **equal arguments**, so it cannot see the off-diagonal defect. Every concrete `AlgPkg` instance in the cone is behind the cut. |

Control cuts:

- deleting `geoOver_stages` disconnects only the `geoDegenerate`/`padDegenerate`/`divXFl`/`famFlJ` group;
- deleting `divEx_geoCl` disconnects that group plus `graft`/`divEx_prov`;
- deleting `HypsAlt` (the type) disconnects nothing.

### 8.8 Answer to the follow-up question

- **Earliest inference whose mathematical justification is narrative-only:**
  `divEx_geoCl`, which instantiates the geometric slot filter as `True`. The divisor-realisation
  step of the narrative is therefore not formalised as described.
- **Does it propagate into an invalid inference in `allChi` / `rhOfAll`?** No. Every
  degenerate construction is confined to the proof of `Nonempty HypsAlt`, a geometry-free
  `Prop` (8.7). Everything above it (`zero_free_all_of_green_v_win` → `imprimitive` →
  `everyCharacter` → `allChi` → `rhOfAll`) depends on that statement and not on its proof.
  For the result to be invalid, a kernel-checked statement would have to be false.
- **Properties checked for the defective `inter`:**
  - symmetry, multilinearity, numerical equivalence and positivity: no in-cone consumer requires
    them of the model;
  - the only demand is the diagonal identity `degA_ofW`, which ignores the off-diagonal defect;
  - the bridge Props that require Riemann–Roch / nef behaviour are false on the model (W5) and
    appear only as hypotheses.

### 8.9 Still open

- `HypsAlt` might be inhabitable degenerately, for example with an empty family class `𝒜`. Then
  `zero_free_all_of_green_v_win` would draw its content from `Green`/`VWin`/`supplyChi`
  instead. This affects only *where* the analytic content sits, not validity. It was not settled.
- Literature fidelity of the spine Props (`HypsAlt` fields, `Row0b`, the `HypAAlt` published
  inputs): these Lean statements are weaker than, or shaped differently from, the theorems they
  are named after. That was not checked one theorem at a time.
- Kernel replay of the full 175,187-module term: **blocked** here (map limit 65,530, 15 GB RAM).
- The `oscan` constant counts in §2 include duplicated entries. An `owalk` recount of the
  CritLine closure gives 54,775 distinct constants, against the 54,817 reported by `oscan`.
  None of the duplicates is an axiom, opaque or unsafe constant, so the trust-boundary
  result is unchanged.

## 9. Mollifier truncation, zero detection and zero density (load-bearing analytic chain)

This section answers the question raised after §8: do the length constraints from mollifier
truncation and from the large-sieve-type counting conflict, and does the zero-density step rely
on uniformity in the conductor that the truncation step lacks?

### 9.1 Location and load-bearing status

The chain is in `src/Formalism/GL3MeanSquares/GenusMeanAsymptotics/JacobiCharacterSums/CountZ*.lean`, namespace
`Formalism.HermitianLattices.Ext.PrimitiveCharacterCasts.ZD`. Compiled statements are in
`receipts/oshow_zero_density.out`.

It is **on the proof path and not behind the §8.7 cut**. Compiled path (`receipts/graph_path_zero_density.out`):

```
riemannHypothesis → rhOfAll → allChi → everyCharacter → … → every_character_of_green_v_win
→ zero_free_all_of_green_v_win → supplyChi → supplyOfAdm → supplyOfAdmOf → QH.pairEx → pair_exists
→ pair_share → stage1 → stage → count_bad → count_bad_core → ZD.zero_density_box → ZD.zero_detection
```

The truncation lemma `Formalism.FX.l_function_partial_sum` is in the cone via this route and also via
`zerosWindow_closed`.

`zero_density_box := final_bound_of_assembly (coefficient_square_bound divisor_weight_bound)
(zero_detection mollifier_identity) (blockCountOf_statement duality_inequality (pair_twist_bound pair_sum_bound))
numeric_constants`.

### 9.2 The exact statements

Notation: PC = primitive Dirichlet characters, encoded as `Σ N, DirichletCharacter ℂ (N+1)`. The lemma
names are as in `CountZDefs.lean`.

| piece | Lean statement (paraphrase exact up to notation) |
|---|---|
| truncation `LPartialSum` (`FX.l_function_partial_sum`) | ∀ q, χ ≠ 1, B with ∀M \|Σ_{n≤M} χ(n)\| ≤ B, ∀ s with σ = Re s > 0, ∀ N ≥ 1: \|L(s,χ) − Σ_{n≤N} χ(n)n^{-s}\| ≤ **2B(1+\|s\|/σ)N^{-σ}** |
| partial sums (`norm_character_sum_Icc_le`) | χ ≠ 1 mod q ⇒ \|Σ_{n≤M} χ(n)\| ≤ q + 1, used as B |
| mollifier identity `MollId` | 1 ≤ Y ≤ N ≤ … ⇒ (Σ_{n≤N} χ(n)n^{-s})(Σ_{d≤Y} μ(d)χ(d)d^{-s}) = 1 + Σ_{Y<n≤YN} mco(n)χ(n)n^{-s}, with mco(n) = Σ_{d≤Y, m≤N, dm=n} μ(d) |
| parameters | X = ⌈Q⌉, **Y = X⁴**, J = 8(⌊log₂X⌋+1), **N = 2^J ≥ X⁸**, σ₀ = **1 − 1/400** |
| detection `Detect` | Q ≥ 20, χ primitive with conductor 1 < q ≤ Q, L(ρ,χ) = 0, Re ρ > σ₀, \|Im ρ\| ≤ Q ⇒ ∃ j < J: ‖blk_{Y·2^j}(ρ)‖ ≥ 1/(2J) |
| Gram bound `PairSum`/`PairTwist` | distinct primitive χ, χ': \|Σ_{U<n≤2U} χχ̄'(n)n^{-w}\| ≤ 2qq'(1+\|w\|), for Re w > 0 |
| duality `DualIneq` | Σ_i \|Σ_n b_n v_i(n)\|² ≤ ‖b‖²·Δ when every Gram row sum is ≤ Δ (Schur-test form of the large-sieve duality) |
| coefficients `CoeffSq` | ∃ C ∀ Y N U: Σ_{U<n≤2U} (\|mco(n)\| n^{-σ₀})² ≤ C U^{-197/200}, from the divisor bound d(n) ≤ C n^{1/400} |
| `ZeroDensityBox` | ∃ C ∀ Q ≥ 3: #{primitive χ, conductor ≤ Q, with some zero Re s > σ₀, \|Im s\| ≤ Q} ≤ C Q^{1/4} |
| only consumer `QH.count_bad_core` → `count_bad` → `stage` | uses the same box: `ZeroFreeBox Q χ := ∀ s, 1 − 1/400 < Re s → \|Im s\| ≤ Q → L(s,χ) ≠ 0` |

### 9.3 Conductor uniformity of the truncation step

`LPartialSum` is **fully explicit and uniform**:

- absolute constant 2;
- explicit dependence on the conductor through B;
- valid for every q, every non-principal χ, every s with Re s > 0, and every N ≥ 1.

It is the textbook partial-summation bound. `zero_detection` instantiates B = q + 1 and then
bounds q ≤ X, \|ρ\|/Re ρ ≤ 1 + 2Q and N^{-Re ρ} ≤ N^{-15/16} ≤ (4X⁷)^{-1}. That yields
‖P_N(ρ)‖·Y ≤ 3/X ≤ 1/2 for every admissible (q, χ, ρ) with the same X. No hidden
q-dependence remains.

**Independent numerical test** (`tools/numeric/test_lpartialsum.py`, `receipts/numeric_lpartialsum.out`):

- L(s,χ) is computed independently through Hurwitz zeta (mpmath, 30 digits). The sanity check
  L(2,χ₋₄) = Catalan's constant passes.
- Test set: 26 primitive quadratic characters with conductor 3…401, and 6 complex characters
  modulo primes up to 401.
- Grid: σ ∈ {0.05, 0.5, 1−1/400, 1.5}, t ∈ {0, q/2, q}, N ∈ {1, 10, q, q²}. That is 1,536 points.
- Maximum of error/bound: **0.042** with B = q+1, and 0.258 with B = the true maximal partial sum.
- The ratio *decreases* with the conductor: 0.04 at q = 3, 0.006 at q = 401. Taking B = q+1
  rather than ≈ √q log q makes the inequality more conservative as q grows, not less.

### 9.4 Do the truncation and counting constraints coexist?

Write δ = 1 − σ₀ and keep the Lean parameter shapes, Y = X⁴, N ≈ X⁸, U ∈ [Y, YN]:

1. **Truncation / detection:** ‖P_N‖·Y ≲ X·X·N^{-(1-δ)}·X⁴ ≤ 1/2 needs 8(1−δ) > 6, so **δ < 1/4**.
2. **Counting** (`BlockCount`, with Δ = U + \|T\|·8Q³ from the Gram bound): write the coefficient
   energy as U^{-(1-κ)}. In Lean, κ = 3/200 = 6δ. The ideal value is 2δ + ε: the divisor bound
   d(n) ≤ C n^{δ} plus slack costs the rest. The T-term is absorbed when 64·C·J²·Q³ ≤ U^{1-κ}. At the
   smallest block U = Y = Q⁴ this needs 4(1 − κ) > 3, so **κ < 1/4**. Lean: Q³·U^{-197/200} ≤ Q^{-0.94}.
3. **Final count** (`Num`): 1 + J·8J²C·(YN)^{κ} ≤ C'Q^{1/4} with YN ≈ X¹² needs **12κ < 1/4**. Lean:
   (X¹²)^{3/200} = X^{0.18}, and with log³ factors this stays ≤ Q^{1/4}.

With these parameter shapes, all three constraints hold together when κ < 1/48:

- with Lean's own losses, κ = 6δ, the condition is δ < 1/288;
- with sharp bookkeeping, κ ≈ 2δ, it is δ < 1/96.

The formalisation uses **one fixed** δ = 1/400, inside both windows. `numeric_constants` proves the
threshold Q₀ exists for every coefficient constant C.

The constraints would *not* coexist for larger δ (beyond 1/288 with Lean's losses, and beyond about 1/96 even with sharp bookkeeping), and in particular not near the critical line.
**No statement in the cone asks for that.** `ZeroDensityBox`, `ZeroFreeBox`, `count_bad_core`,
`count_bad` and `stage` all use the same σ₀ = 1 − 1/400. `stage` also carries the matching
`(Y^K)^400` exponent. Downstream uses the density bound only as #bad ≤ C·Q^{1/4} with
Q = F·U ≤ U^{3/2}, i.e. ≤ C·U^{3/8}, against a set of primes of size ≫ U/log U.

The argument is a crude Montgomery-type zero-density estimate near σ = 1. The "large sieve" is
replaced by the trivial Gram bound qq' and paid for with a long mollifier, Y = Q⁴. That is
legitimate, because only a fixed σ₀ close to 1 is needed.

**Effectivity note.** C in `CoeffSq` comes from d(n) ≤ C n^{1/400}, so C, Q₀ and the derived
constants are existential and astronomically large, roughly exp(e^{270}) for C. Every consumer
quantifies them existentially (∃ C, ∃ Y₀), so ineffectivity is not a defect here.

### 9.5 Conclusion for this chain

- **Load-bearing:** yes (9.1).
- **Uniformity in the conductor:** present, explicit and kernel-checked (9.2–9.3); it is also confirmed numerically.
- **Mollifier length versus counting constraints:** jointly satisfiable at the single required
  distance δ = 1/400, which lies inside the window, δ < 1/288 for the proof's own bookkeeping (9.4). Nothing in the cone requires
  other distances.
- **Counterexample under the exact hypotheses:** none possible. Each statement above is a
  kernel-checked theorem using only the standard axioms; the numerical test additionally confirms
  the truncation inequality against an independent evaluation of L(s,χ).
- **Status of the "suspected defect" (truncation lacking conductor uniformity):** **refuted** for
  this formalisation. The truncation lemma is uniform, and the zero-density step relies only on the
  uniformity that the lemma provides.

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
# 4. proof-dependency walk (≈4 h) and cut analysis; graph.tsv is 2.6 GB (sha256 in receipts/walk_outputs.sha256)
python3 -I tools/walk_plan.py rh Main $S/walk && S=... R=... tools/run_walk.sh > receipts/owalk_riemannHypothesis.out
S=... R=... tools/run_supp_walk.sh      # supplementary roots: receipts/walk2/roots.txt (then roots2.txt)
python3 -I tools/graph_cuts.py $S/walk/graph.tsv $S/walk2/graph_supp.tsv $S/walk2/graph_supp2.tsv
```
