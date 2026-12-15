# Arithmetic truncation and Möbius inversion

Both verdicts concern mathematical statements at the specified definitions. Neither verdict covers the whole density argument, arithmetic supply, or RH. The source revision is `dfb571ff830b527224f1af09b00c7cccfc3b7ab3`. Paths below use `D = src/Formalism/GL3MeanSquares/GenusMeanAsymptotics/JacobiCharacterSums/` and `F = src/Formalism/LFunctionBounds/`. Exact statements are transcribed below in conventional notation. For verbatim Lean, see the specified lines of the pinned blobs checked by [analytic.py](analytic.py).

**Reachability for both.** [pins.json](../rh-closure/pins.json) lists the source edges in `route` and the corresponding declaration/use lines in `sites`. From `riemannHypothesis` the path goes through `zero_free_all_of_green_v_win`, `supplyChi`, `pairEx`, `stage`, `count_bad_core` and `D/CountZAll.lean:13–15`. There `zero_density_box` applies `zero_detection mollifier_identity` as the detection input to `final_bound_of_assembly`. The test checks the Git blobs for this entire route. This is source use, without a fresh elaborated term export. The count concerns distinct primitive characters with at least one zero. A failed detector would compromise this derivation of that count. It would not by itself rule out another derivation or imply a counterexample to RH.

## Möbius cancellation in the detector · VERIFIED

**Intent.** Inverting Euler factors through a finite cutoff should remove precisely the low-degree terms other than the unit coefficient. It must retain every residual term.

**Formal contract.** `D/CountZMoll.lean:79`, `mollifier_identity : MollId`. See `D/CountZDefs.lean:18–22,38–42`. For every positive modulus q, character χ modulo q, complex s and natural numbers 1 ≤ Y ≤ N, K ≥ YN, define

- $P_N=\sum_{b=1}^{N}\chi(b)b^{-s}$ and $M_Y=\sum_{d=1}^{Y}\mu(d)\chi(d)d^{-s}$.
- $a_n=\sum_{1\le d\le Y,\ 1\le b\le N,\ db=n}\mu(d)$ (`mco`).
- The equality is $P_N M_Y=1+\sum_{Y<n\le K}a_n\chi(n)n^{-s}$.

**Reconstruction.** Regroup the finite rectangular product by n=db. Both powers use positive real bases, so logarithms add. Complete multiplicativity holds at nonunits too. A pair outside n≤YN is impossible. For 1≤n≤Y every divisor d fits, as does n/d. The squarefree divisors correspond to subsets of the distinct prime factors. If n>1, toggling membership of the least prime pairs opposite signs. At n=1 the empty subset contributes 1. This independently supplies `mco_sum_moebius_divisors` and `mco_eq_zero` (`CountZMoll:48–58`), where Lean uses `moebius_mul_coe_zeta`. No asymptotic estimate of a partial sum of μ occurs. For Y<n≤2Y≤N the only excluded divisor is n itself, hence $a_n=-\mu(n)$. Extending the cancellation range would be wrong.

**Executed controls.** 504 exact rational products at s=1 across q=1,4,6,9 and all 1≤Y≤12, Y≤N≤16 with K=YN+2 agree. Setting Y=0 loses the constant. Y=2,N=1 leaves $a_2=-1$. Y=N=2,K=3 drops $a_4=-1$. Taking Y=2,N=3 gives $a_3=1$. With the actual Q=20 cutoffs Y=160000,N=2⁴⁰ the rectangular sum gives 97,280 nonzero first-block coefficients, all equal to −μ(n), and none surviving for 2≤n≤Y. Counts refer to coefficients before twisting. **Open premises within this identity** are none. Other uses of Möbius sums outside this route are outside the verdict.

## Uniform detection at a putative zero · VERIFIED

**Intent.** A single controlled block must detect each eligible zero as the conductor, height and cutoff vary together, without assuming reciprocal convergence at a zero.

**Formal contract.** `D/CountZDetect.lean:43–162` proves `zero_detection : DetectOf`, meaning `MollId → Detect` (`D/CountZDefs.lean:12–22,48–56,76`). For all real Q≥20 let X=⌈Q⌉, Y=X⁴, J=8(⌊log₂ X⌋+1), N=2ᴶ. For every primitive χ with 1<q≤Q and every zero s=σ+it of L(s,χ) satisfying σ>399/400 and |t|≤Q there exists an integer 0≤j<J such that, for U=Y·2ʲ,

$$\left|\sum_{U<n\le 2U}a_n\chi(n)n^{-s}\right|\ge 1/(2J).$$

The encoded modulus is p.1+1, and p.1≠0 excludes q=1. The principal character has conductor one since its restriction to units factors through the singleton group. Thus primitivity excludes it here.

**Discharging the tail bound.** `CountZDetect:72–77` uses `norm_character_sum_Icc_le` (`src/Formalism/LandauZeroFreeBounds/ExceptionalZeroBounds/LGrowth.lean:10–40`) and `l_function_partial_sum` (`F/LFunctionBoundsProofs/LPartialSum.lean:136`). The latter contract (`F/PositivityBound.lean:62–67`) takes any nonprincipal character, any bound B on every initial sum, σ>0 and N≥1, and bounds $|L-P_N|$ by $2B(1+|s|/\sigma)N^{-\sigma}$. Write $A_N(u)=\sum_{N<n\le u}\chi(n)$. Then $|A_N|\le 2B$. Integrating the derivative of $u^{-s}$ over each unit interval and telescoping gives

$$L-P_N=s\int_N^\infty A_N(u)u^{-s-1}du.$$

Indeed the finite endpoint term at R is bounded by $2BR^{-\sigma}$ and vanishes. The integral bound $2B|s|N^{-\sigma}/\sigma$ proves locally uniform convergence on σ>0 by bounding |s| above and σ below on each compact set. Thus these polynomials converge to a holomorphic function agreeing with the defining Dirichlet series on σ>1. Uniqueness on the connected half-plane identifies it with the continuation. This also constructs that continuation independently there. The identification in Lean uses `F/LFunctionBoundsProofs/LFunctionEqGOfOneLt.lean:191–244`, including equality with the L-series and analyticity for nonprincipal χ.

**Stronger simultaneous bound.** Multiplication by a unit on which χ differs from 1 permutes a period and forces its sum to vanish. After full periods, the remaining r entries of any shifted interval have norm at most r and at most q−r by summing the complement. Hence $|A_N|\le q/2$ regardless of N. This supplies the required initial bound as well. Since σ≥31/32, $|M_Y|\le\sum_{d\le Y}d^{-3/4}\le 4X$. For |t|≤T, T≥20,

$$|M_Y(L-P_N)|\le 2X^2(1+400T/399)N^{-31/32}.$$

With T=X⁵ and the source N≥X⁸ this is at most $2.12 X^{-3/4}<1/4$ for all X≥20. Even replacing N by Y and taking T=X gives $2.12 X^{-7/8}<1/4$ for the product error alone. The latter change need not give the same dyadic partition. At any eligible zero the original product therefore has norm below 1/4. By the first contract with K=YN the residual has norm above 3/4. The J disjoint half-open blocks cover (Y,YN] exactly, so one has norm at least 3/(4J). This proves the requested detector with room to spare.

**Executed controls.** For $f_N(t)=\exp(-Nt)$ the fixed positive t limit vanishes while the diagonal t=1/N gives $e^{-1}$ at every tested source cutoff. A pointwise argument fails this control. The explicit simultaneous estimate above survives 26 exact integer comparisons across 13 X values including dyadic transitions. All 22 nonprincipal real characters for q≤16 obeyed the shifted bound at every offset and residue length. The principal character modulo 3 has sum 6 through 9, exceeding q+1. Its exclusion matters. The script models the formulas in Python and checks source identities by blob hash. It does not execute Lean or claim to have found a zero in this region.

**Open premises within the detector** are none under the usual meaning of the Dirichlet L-function. No existence of such a zero is needed to prove this implication. The estimates do not supply any downstream arithmetic witness, nor does the counterexample to pointwise reasoning apply to this explicit uniform estimate.
