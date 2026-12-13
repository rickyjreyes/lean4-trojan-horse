# Condensed RH: mixed Gram and product-formula bridge

The proof works with arbitrary field automorphisms of C, not just continuous
ones. A naive assertion that they commute with complex conjugation is false,
and using it at the covolume step could invalidate a size bound. This audit
tests precisely that issue in the unmodified condensed candidate.

## An exact noncommuting example

Let $a=\sqrt[3]{2}$ be real and let $w$ be a primitive cube root of unity.
The splitting field $K=\mathbb Q(a,w)$ has the automorphism
$\sigma(a)=wa$, $\sigma(w)=w$. In this field:

$$
\sigma(\overline a)=wa\ne w^2a=\overline{\sigma(a)}.
$$

For a single vector with entry $a$ and identity metric, the incorrect
commuting-conjugation formula gives $|\sigma(a)|^2=a^2$, whereas
$\sigma(|a|^2)=w^2a^2$. This is an exact counterexample to that formula.

## What the actual source does

The pinned TauCeti `GeometryOfNumbers/Covolume/Basic.lean:87–108`
does **not** make this error. It uses the second automorphism
$\tau=\operatorname{conj}\circ\sigma\circ\operatorname{conj}$.
For an arbitrary rectangular matrix $A$ and a rational positive definite
metric $G$, its identity is

$$
\sigma(\det(A^*GA))=\det((\tau A)^*G(\sigma A)).
$$

This follows entrywise because $\overline{\tau(x)}=\sigma(\overline x)$
and rational matrix entries are fixed. Cauchy–Schwarz on exterior powers
bounds the modulus squared of the mixed determinant by the product of the
two nonnegative Gram determinants. Both automorphisms are in the
quantifier of the original covolume bound. Thus the explicit
noncommutation counterexample does not disprove the actual statement.

`Heights.lean:84–131` proves algebraicity of a height multiplier using
uniform automorphism bounds, then uses the rational product formula for
its nonzero field norm. `TwistedLattice.lean:470–524` has both
nonzero-volume guards and uses the same selected twist in reciprocal
ratios; the two correction matrices come from conjugate places and
are independent of the selected allowed twist.

## Reproducible controls

`python rh_gram_frontier.py --snapshot rh-condensed-snapshot` performs
exact arithmetic in the six-dimensional splitting field, not floating-point
approximation. The deterministic rectangular-matrix experiment uses
64 matrices with a nontrivial rational metric. All 64 fail the naive
same-automorphism identity, while the actual mixed identity and the
mixed Gram inequality pass all checks. The test also checks 128
Hadamard inequalities and 336 cubic field norms against the finite
rational product formula.

These controls reproduce a real mathematical counterexample to a
tempting simplification and exclude that simplification as an explanation
of the upstream proof: the unmodified source explicitly avoids it.
They do not validate the other hypotheses of the proof or replace
independent kernel checking. No terminal refutation has been established.
