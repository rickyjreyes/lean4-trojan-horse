# Condensed RH: analytic reduction audit

This audit attempts to falsify the actual prime-sum-to-GRH bridge, not a
modified statement. It pins eight upstream source blobs from the condensed
candidate and TauCeti. The verified controls do not independently reconstruct
the zero-density estimates, the Landau theorem or the main inequality.

## Independent derivation of the sign

In the pinned `PrimeError.lean`, let $L(s)$ denote the weighted Dirichlet
series, $G(s)$ the specified logarithmic-derivative mean, and $c=G(1)$.
The source gives $L(s)=s/(\varphi(q)(s-1))+G(s)$. Applying the normalized
first Riesz transform and subtracting the logarithmic main term gives
$$
   \frac{L(s)/s-1/(\varphi(q)(s-1))-c}{s-1}
   =\frac{G(s)/s-c}{s-1}.
$$
At a nontrivial zero $\rho\ne0,1$, if $u$ and $t$ are the untwisted
and twisted zero orders, the residue of $G$ is $(t-u)/\varphi(q)$.
Dividing by $\rho(\rho-1)$ yields
$$
   r(\rho)=\frac{u-t}{\varphi(q)\rho(1-\rho)}.
$$
Thus the sign in the source is consistent with the transform. At a real
point in (0,1), it is nonnegative exactly when $u\ge t$.
The actual criterion uses this inequality and positive real beta. The
zero-density step chooses a prime whose twists avoid the entire prescribed
finite-height box, including its real points and the target zero.
The order of the quantifiers is important: the prime may depend on the
target, while the one-sided bound is assumed for every prime in the class.

## Necessity of the residue-sign hypothesis

For beta=2/3 and sigma=3/4 take $E(v)=-\exp((\sigma-1)v)$.
This satisfies $E(v)\le 0$ and hence the one-sided upper bound with any
positive constant. Its transform is $-1/(s-\sigma)$, with a genuine
pole at sigma to the right of beta, of residue -1. This falsifies a
**modified** Landau claim that omits the nonnegative-real-residue
hypothesis; it does not falsify the source, which includes the hypothesis.

## Controls

`python rh_analytic_frontier.py --snapshot rh-condensed-snapshot` reproduces
18,650 exact rational/integer controls: 225 transform manipulations, 7,425
residue-sign checks, 10,000 modulus-class checks and 1,000 exponent-transfer
checks. These are arithmetic sanity checks, not a substitute for the
general algebraic derivations above. The modulus and exponent checks target
the actual `grh` and `eventually_primeRemainder_le_mul_rpow` statements.

The principal source obligations still open to adversarial review are the
zero-density estimates producing the twist, the unconditional simultaneous
admissible-data existence, and the three main bounds that establish the
critical one-sided inequality. No counterexample to the exact analytic
bridge has been established.
