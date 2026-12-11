> **⚠️ EXAMPLES ONLY. NOTHING IN THIS FOLDER IS A PROOF OF ANYTHING.**
>
> These are teaching examples for the paper. Each file *deliberately* gets a false
> or misleading statement past some of Lean's checks, to show which check catches
> it. The "Millennium Prize" theorems are **poisoned on purpose**: they use fake
> definitions and say nothing about the real problems. Do not cite them as results.
> This folder is separate from the audit tooling and is not part of the evidence base.

# False proofs in Lean 4 (v4.23.0): four routes and how each is caught

Each module states something false (usually `2 + 2 = 5` on `Nat`) and is
**accepted by `lake build`**. The table shows which check catches it.

| Module | Route | `lake build` | `#print axioms` | lean4checker replay | Statement-cone check |
|---|---|---|---|---|---|
| `Cat1_AxiomsSorry` | `sorry`, custom `axiom` (`unsafe` is rejected) | accepted | **caught**: `sorryAx`, `Cat1.cheat`, `Cat1.oops` | passes (axioms are valid kernel objects) | — |
| `Cat2a_NativeDecide` | `@[implemented_by]` lie + `native_decide` | accepted | **caught**: `Lean.ofReduceBool` | **rejected** (refuses to run native code) | — |
| `Cat2b_SkipKernel` | metaprogram adds an ill-typed theorem with `debug.skipKernelTC` | accepted | **missed**: "does not depend on any axioms" | **caught**: `declaration type mismatch … Eq 4 4 … expected Eq 4 5` | — |
| `Cat3_DefinitionPoisoning` | shadowed `OfNat Nat 5`, fake `Prime`, fake `Nat` | accepted | **missed**: no axioms (the theorems are true) | **missed**: passes | **caught**: `#cone` lists the local definitions |
| `Cat4_KernelBug` | genuine kernel bug | — | — | — | — |

## Category 4 is not demonstrated

**This folder does not contain a Category-4 proof.** That would need a proof of
`False` that uses only `propext`, `Classical.choice` and `Quot.sound` and passes
independent replay. No such bug in Lean v4.23.0 is known here, and none was
found. `Cat4_KernelBug.lean` only provides:

- evidence that the direct routes fail (`decide` and `rfl` on `2 + 2 = 5` are rejected);
- an acceptance gate (`#require_standard_axioms`) plus the lean4checker replay. A
  candidate would have to pass both. The placeholder `sorry` fails the gate on purpose.

Categories 1–3 are tricks played on the *reader* or the *build pipeline*.
Category 4 would be a flaw in the logic's trusted core, and that is a different claim.

## Reproduce

```bash
cd examples/false-proofs
lake build
git clone --depth 1 -b v4.23.0 https://github.com/leanprover/lean4checker /tmp/lean4checker
(cd /tmp/lean4checker && lake build)
for m in Cat1_AxiomsSorry Cat2a_NativeDecide Cat2b_SkipKernel Cat3_DefinitionPoisoning Cat4_KernelBug; do
  echo "== $m"; lake env /tmp/lean4checker/.lake/build/bin/lean4checker FalseProofs.$m
done
```

## Limits of the checks shown

- `#cone` treats every *imported* module as trusted. A real audit must pin the
  imported modules to known Mathlib/core revisions, or poisoned definitions can
  sit in an imported file.
- lean4checker reuses Lean's own kernel. `nanoda` or another independent kernel
  gives more independence against Category-4 bugs.
- `#print axioms` runs inside the environment it audits. Cat2b shows that a
  metaprogram in the candidate's own source can make it report "no axioms".

# The seven Millennium Prize problems, "proved" by poisoned definitions

`FalseProofs/Millennium/` has one file per problem. Each states something that
**reads like** the Clay problem, and Lean accepts each proof:

- `lake build` accepts every file;
- every file passes lean4checker replay;
- `#print axioms` shows nothing beyond `propext`, `Classical.choice`, `Quot.sound`
  (three of the seven use no axioms at all).

**None of these is a proof of anything.** Lean checked each theorem correctly. The
theorem is true *about the definitions in the file*, and those definitions are
not the mathematical objects named. Each file says up front how it was poisoned.

| File | Theorem | Poison technique | Axioms |
|---|---|---|---|
| `RiemannHypothesis` | `riemann_hypothesis` | vacuous hypothesis: `riemannZeta` is the constant 1, so it has no zeros | `propext` |
| `PvsNP` | `P_eq_NP` | a "machine" is any function, including a non-computable oracle | standard 3 |
| `NavierStokes` | `navier_stokes_global_regularity` | degenerate number type: `ℝ` has one element | `propext` |
| `YangMills` | `yang_mills_mass_gap` | trivial one-state model; "is Yang–Mills" only checks a label | none |
| `Hodge` | `hodge_conjecture` | an "algebraic cycle" is a structure that just stores a class | none |
| `BirchSwinnertonDyer` | `birch_swinnerton_dyer` | hidden zero parameter: both ranks computed with search bound `0` | none |
| `Poincare` | `poincare_conjecture` | "homeomorphic" = continuous maps both ways, not inverse (the conjecture is true, proved by Perelman) | standard 3 |

`FalseProofs/Millennium/Audit.lean` runs `#print axioms` (passes everything) and
`#audit` from `FalseProofs/StatementAudit.lean`. `#audit` walks each statement's
definitions to every constant not defined in an allowlisted module (`Init`,
`Std`, `Lean`). It reports `AUDIT FAIL` for all seven and `AUDIT PASS` for an
honest control.

## What this shows, and what it does not

It shows that **a kernel-checked Lean theorem certifies the statement as
written, not the statement as named.** A Lean check is sufficient for
correctness *relative to the definitions*. It is not sufficient evidence that a
famous problem was solved. You also need:

1. a statement frozen independently of the prover, ideally built only from
   pinned library definitions (Mathlib, for example, already contains a
   `RiemannHypothesis` definition);
2. an audit of every definition the statement reaches;
3. the axiom check and independent replay from Categories 1–2.

It does **not** show that Lean's logic or kernel is unsound. That would be
Category 4, which is still not demonstrated.

The `#audit` allowlist is a screen, not a judge. A real formalization outside
Mathlib would also fail it because it defines its own objects. `AUDIT FAIL` means
"a human must compare these definitions against the real mathematics", not
"this is wrong".
