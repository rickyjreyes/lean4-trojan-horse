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
cd lean/FalseProofs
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
