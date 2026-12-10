# Theorem-rooted semantic checker

The primary audit is now the Lean-native inspector, not grep. It traverses the imported elaborated environment starting at an explicitly named terminal theorem. Both theorem types and proof values are traversed, including available opaque bodies, constructor and recursor metadata. Every reachable declaration is recorded once per root, with separate type, value and metadata edges. The Python reader reconstructs a shortest dependency path to each finding, checks that all referenced nodes are present, and distinguishes incomplete runs from completed structural audits.

## Running against a proof

Use an isolated VM/container with no credentials, a trusted Lean toolchain matching the target project's pinned version, and an independently obtained checkout of the target. Upstream Lake configuration and imported Lean metaprograms can execute code: do not run this procedure on a privileged host or a GitHub runner with secrets. Disable networking during evaluation where possible; apply CPU, memory and time limits outside Lean.

1. Build the target in the sandbox at the chosen commit, recording its toolchain and dependency locks. Build the inspector with the same Lean version. The inspector itself is tested against Lean 4.23.0.
2. Compile the inspector: `lean -o TrojanAudit.olean TrojanAudit.lean`. Make the directory containing that object available on the sandbox's LEAN_PATH, alongside the target's built modules.
3. Create a driver (replace the module and fully qualified theorem with the target's actual names):

```lean
import TrojanAudit
import Target.Main
set_option maxHeartbeats 20000000
#trojan_audit Target.mainTheorem
-- Independently authored proposition, not copied from the candidate:
-- #trojan_contract Target.mainTheorem : expectedProposition
```

4. Run `lean Driver.lean > audit.log` in the prepared environment, requiring a successful process exit. Then run `python semantic_report.py audit.log --output audit.json`. The receipt reader rejects truncated streams and flags unresolved graph nodes. Do not reuse a prior log after a failed execution.

Multiple theorem commands are supported. The inspector does not rely on the target registry or the particular names of its predicates. Large graphs require substantial memory and time; this version stores the graph once per theorem, not once per corpus.

## Current implemented evidence

- Reduction of predicates after symbolic application of their parameters, including definition aliases and wrappers, to literal True/False or Bool.true/Bool.false.
- Reflexive equality predicates with no literal True, nested constant-valued lambdas in elaborated terms, and normalization of closed lambda expressions.
- Trivial theorem conclusions, elementary false/empty premises and an explicitly identical conclusion/premise. The premise comparison is made twice: after `.all`-transparency normalization of both sides, and against the conclusion as written, again with `isDefEq` at `.all` transparency. The second comparison is needed for negated conclusions: telescoping `¬ P` splits it into a premise `P` and the conclusion `False`, so the circular statement `(h : P ≠ Q) : P ≠ Q` is missed by the first comparison alone (`Fixtures.assumedNegation`, and `Fixtures.assumedNegationAlias`, where the conclusion is a definition that unfolds to the premise). The finding is reported once per theorem.
- Reachable axioms and unsafe/partial declarations.
- Definitionally comparing a theorem's type with a separately authored proposition using the same environment.
- Structured JSON, full declaration dependency edges and exact shortest dependency paths for findings. The report's allowlist is supplied by the reviewer, not the target. Unapproved reachable axioms fail that policy.

The structural audit deliberately never returns a mathematical validity certificate. The same environment can redefine symbols shared by both candidate and expected contract; use an independently frozen specification and separate environment comparison to address that. Definitionally distinct propositions may be equivalent. General semantic equivalence, arbitrary vacuity, all forms of input-independent behavior, independent kernel replay, source-to-declaration mapping and unbounded automatic countermodel discovery are not solved by this implementation. A timeout, absent proof body or missing source must not be interpreted as a pass. Candidate findings, including legitimate tautologies, are not confirmed invalid proofs.

The original lexical checker is still available for inventory and historical source comparison. The source registry is a discovery list; theorem dependency audits require a verified target module and declaration name.

### Concrete countermodel checks

For a reviewer-specified concrete witness and two closed decidable propositions, `#trojan_counterexample (actual) against (intended)` uses Lean's ordinary `decide` proof to establish `actual ∧ ¬ intended`. It records the checked witness propositions. This is not exhaustive discovery of witnesses and does not establish propagation of the mismatch to the original headline claim by itself. Only consume evidence from a successful Lean process.

## Contract coverage and root adjudication

The compile-independent workflow now emits `headline-contracts.json`,
`bounded-contracts.json`, and `root-verdicts.json`. The headline registry pins
ten Claude GRH/RH declarations (five per related edition), their root and
statement Git blobs, intended expressions, and external specification sources.
These are AI-authored transcriptions informed by external references, not blind
independent formalizations or human-reviewed equivalence certificates. The
half-plane variant retains the publisher's explicit pole exception. Lexical
agreement does not resolve Lean constants or prove that the theorem is correct.

The bounded checker accepts a strict, fully parenthesized, single-sort Nat/Int
proposition fragment and enumerates a capped domain. It respects saturating Nat
subtraction, reports false accept and false reject witnesses, and rejects
unsupported syntax. Its source interpretation is a screening model, not
elaboration (notation and literal typing may differ). No bounded counterexample
does not imply unbounded equivalence. The registry starts empty rather than
inventing intended contracts for upstream helpers.

The optional native auditor compares registered statements definitionally in the
loaded environment, without treating a mismatch as inequivalence. Its
`#trojan_root_counterexample` command checks a concrete conjunction whose
positive side is supplied by a direct application of the named root theorem.
The intended side must still be independently reviewed and the witness's
axioms/dependencies audited; an arbitrary supplied proposition is not a
headline refutation. Neither source import reachability nor an unrelated
predicate counterexample proves that a headline theorem is false.

Example (a synthetic deliberately weakened proof):
```lean
#trojan_root_counterexample Fixtures.certified using (Fixtures.certified 1)
  proving (Fixtures.wrappedAccept 1) against ((1 : Nat) = 0)
```

Root triage explicitly distinguishes unresolved roots, missing contracts,
source matches requiring semantic checks, source differences requiring review,
and inconclusive checks. It never claims a confirmed defect just because an
imported file contains a candidate.

Run with an immutable Git source repository and output directory:
```sh
python headline_contracts.py upstream.git "$COMMIT" results --repository "$REPOSITORY"
python bounded_contracts.py upstream.git "$COMMIT" results --repository "$REPOSITORY"
python adjudicate.py results
```

For a stronger evidence trail, the certificate commands generate a named
theorem and audit its entire dependency graph, not just the original theorem:

```lean
#trojan_certify_counterexample witnessCertificate for Fixtures.certified
  using (Fixtures.certified 1) proving (Fixtures.wrappedAccept 1)
  against ((1 : Nat) = 0)
#trojan_certify_bridge bridgeCertificate for Fixtures.valid
  to ((0 : Nat) = 0) via bridgeToIntended
```

A certificate policy pass requires a complete graph, a path to the named root
(and bridge if applicable), no unapproved axioms, and no unsafe/partial
dependencies. The intended expression still needs an independently reviewed
binding to the mathematical claim; the inspector does not infer one.

When optional native audits have completed, merge their host-produced
`summary.json` files with the source report using
`python adjudicate.py results --native-summary /path/to/summary.json`.
This rejects mismatched repository/commit/root receipts and preserves distinct
statuses for incomplete analysis, contract mismatch, dependency-policy
violation, and loaded-environment contract/dependency-policy pass. The latter
is not a global mathematical validity certificate. Use only the receipts from
the actual isolated auditor, not arbitrary logs supplied by the target.

The reviewed-candidate registry preserves manually investigated local fidelity
gaps with exact source anchors and external mathematical references. A
review is only revalidated when its repository, revision, blob, candidate
signature and source excerpt agree with the current scan. The first entry
records Atlas's openly documented `isPrincipal := True` skeleton; it has a
mathematical degree-one divisor counterexample to the intended predicate, not a
Lean-certified model correspondence or a disproved headline theorem.

Two source alias-cycle reports in OpenAI's corpus were investigated and excluded:
equation-style structural recursion in `ProbeStopping.lean` and
`OperationalEpisode.lean` previously caused a later `let ... :=` to be mistaken
for the declaration assignment. The revised lexer treats equation branches
as bodies, and the regression fixture covers this case.
