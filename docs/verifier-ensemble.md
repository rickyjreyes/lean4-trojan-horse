# Executable verifier ensembles

This extension of Richard J. Reyes's Mathematical Trojan Horse investigation
moves beyond an endorsement-policy implication to a computational model and
explicit countermodels. See [VerifierEnsemble.lean](../lean/VerifierEnsemble.lean).

## Model

A total Boolean checker is a terminating decision on an input, which may encode
a proof artifact and a statement. An ensemble of size n accepts exactly when
all n checkers return true. An independently specified Boolean contract labels
valid inputs. The generic theorem quantifies over arbitrary total Boolean
decision functions; it does not model divergence, a particular type theory,
kernel implementation, or real-world fault probabilities.

The exact necessary and sufficient condition for sound unanimous aggregation
is rejection coverage: every input violating the intended contract is rejected
by at least one member. Thus one sound member suffices, and even two individually
unsound checkers can jointly be sound if their rejection coverage is complementary.
A proof-specific coverage condition also suffices for a single accepted input.
A separate classical theorem extends the exact criterion to arbitrary validity
predicates (not necessarily decidable).

## Constructive countermodel for every positive ensemble size

A circuit is a finite syntax tree with bit reads, negation and conjunction,
evaluated by structural recursion. The common formal contract is bit 1; the
independent intended contract is bit 0. Checker i computes bit 1 AND bit (i+2).

Every checker is individually sound relative to the formal contract. Every
distinct pair has a distinguishing input, so they are behaviorally distinct,
not just copies of the same decision procedure. On a concrete assignment with
bit 0 false and every other bit true, all n checkers accept, the formal
contract holds, and the intended contract fails. This holds for every n >= 1.
CI additionally executes the 5- and 100-checker instances.

Behavioral distinctness is not organizational or probabilistic independence.
The countermodel shows that multiple distinct correct checkers may share a
specification mismatch; it does not show that any particular set of real
checkers has such a mismatch. To apply the model to RH requires independent
evidence of an actual root-relevant fidelity failure, or an actual soundness
failure. No such failure is asserted here.

## Verification

```sh
cd lean
lean VerifierEnsemble.lean > verifier-ensemble.log
cd ..
python check_verifier_ensemble.py lean/verifier-ensemble.log
```

The check requires eleven terminal axiom reports with only the standard allowed
axioms and both executable witnesses. A passing receipt establishes the
mathematical model, not the unconditional soundness of Lean itself or a
verdict on the RH candidate.
