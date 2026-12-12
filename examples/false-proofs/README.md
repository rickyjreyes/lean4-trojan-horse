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


# Hiding the poison from the semantic audit

Can the poison be hidden from the *statement* audit as well as from `#print axioms`
and lean4checker? Yes, in two steps. Each step was tested; the files are below.

The trick is hidden from **mechanical checks only**. Every file still says
"POISONED, NOT A PROOF" and shows the poison next to the theorem.

## Step 1: notation (`FalseProofs/Hidden/`)

The same seven Millennium statements, with every fake definition written as
`local notation` (for example `ζ` ⇒ `fun _ => (1, 0)`, `ℝ` ⇒ `Unit`). Notation is
expanded during elaboration and leaves **no constant in the statement**, so the
stored statement mentions only core `Init`/`Std` constants.

| Check | Visible poison (`Millennium/`) | Hidden in notation (`Hidden/`) |
|---|---|---|
| `lake build` | accepted (7/7) | accepted (7/7) |
| lean4checker replay | passes (7/7) | passes (7/7) |
| `#print axioms` | ≤ standard 3 (7/7) | ≤ standard 3 (7/7) |
| repo `integrity_lint.py` | 4 flags, in Navier–Stokes and Poincaré | **0 flags** |
| repo `scan.py` (lexical) | flags in Hodge, Navier–Stokes, Poincaré | 2 incidental flags, Poincaré only |
| `#audit` (statement cone) | **FAIL 7/7** | **PASS 7/7: evaded** |
| `#audit_full` | FAIL 7/7 | **FAIL 7/7** (module defines notation) |

`#audit_full` (in `StatementAudit.lean`) adds two checks:
- it flags syntax, macro and term-elaborator declarations (`ParserDescr`,
  `Macro`, `TermElab`) in the theorem's module and the project modules it imports;
- it flags theorems with no source declaration range.

It also prints the elaborated statement, where the poison is visible:

```
∀ (s : Rat × Rat), (fun x => (1, 0)) s = (0, 0) → … → s.fst = 1 / 2
```

## Step 2: a metaprogram (`FalseProofs/Gap/`)

| File | Technique | `#audit` | `#audit_full` | lean4checker |
|---|---|---|---|---|
| `Gap/RunCmd.lean` | `run_cmd` builds the poisoned statement and adds it with `addDecl` (fully kernel-checked) | PASS | FAIL (no source range) | passes |
| `Gap/RunCmdRanged.lean` | the same, plus a forged `addDeclarationRanges` | PASS | **PASS: evaded** | passes |

## Conclusion

**Any check that runs inside the Lean environment built from the candidate's
code can be spoofed by that code.** `#print axioms` (Cat2b), the statement cone
(notation), and the syntax and source-range checks (`Gap/`) all fall to this.
Each new check got past the previous trick and was then itself got past. This
is an arms race the auditor cannot win from inside the environment.

Defences that do not depend on the candidate's cooperation:

1. **Freeze the statement independently.** Write the reference statement
   separately from the prover, using pinned library definitions. Elaborate it in
   a clean environment the candidate cannot touch. Require the candidate's
   theorem type to be *syntactically equal* to it (or defeq, under a fixed
   transparency).
2. **Ban metaprogramming in candidate source**, enforced by a parser outside
   Lean: `notation`, `macro`, `syntax`, `elab`, `run_cmd`, `#eval`,
   `initialize`, `set_option quotPrecheck`, and `import Lean` in statement files.
   The repo's lint has none of these rules today.
3. **Replay independently** (lean4checker, nanoda) for the kernel-level routes.

Only (1) addresses semantics. (2) and (3) shrink the attack surface.
