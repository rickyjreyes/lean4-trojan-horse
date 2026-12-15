# Original RH | Mathematical comparisons

The [pin table](../evidence/rh-closure/pins.json) maps short names below to exact source paths, Git blobs and revisions. The table's `sites` pairs are 1-based declaration and use lines. These are manual source-level derivations. The historical printed terms are secondary evidence. None of the derivations is a new kernel replay.

## What is actually required at the endpoint?

Compare [DLMF 25.2](https://dlmf.nist.gov/25.2) and [25.10](https://dlmf.nist.gov/25.10) with `RiemannZeta`, especially lines 173–186 and 214–219. Differentiability off 1 and the shifted Dirichlet series on Re s > 1 identify the function uniquely by the identity theorem on the connected punctured plane. The shift avoids a convention at zero. The predicate excludes 1 and exactly the negative even integers, with n+1 ranging over positive integers. It does not exclude nonreal zeros or require a strip hypothesis. The value at the pole cannot change this statement. This comparison assumes the pinned Mathlib analytic results and ordinary complex operations.

`Main:4 → MainTheorems:9 → CritLine.rh_of_every` uses `EveryCharacter` only at modulus one, the trivial character, and s ≠ 1. `LFunction_modOne_eq` yields right-half-plane nonvanishing. `RhOfRight` excludes s=0 by ζ(0)=−1/2. If Re s < 1/2, put t=1−s. Then Re t > 1/2, t ≠ 1 and the functional equation expresses ζ(s) as a product of ζ(t), a nonzero power factor, Γ(t) and cos(πt/2). A cosine zero would give s=−2k, with k integral. The half-plane forces k≥0, and both k=0 and k>0 have been excluded. Conversely RH implies this nonvanishing directly. Thus **only the modulus-one restriction is needed at this interface**. The supplied theorem proves a stronger family statement. No logical necessity for all twists, all Selmer data or a particular proof of an intermediate estimate follows.

## A conditional exclusion for the empty-family objection

The [historical question](https://github.com/rickyjreyes/lean4-trojan-horse/blob/df07d515175ea818dc9f534537b1440c20211326/reports/alpoge-rh-audit/README.md) in section 8.9 concerns the class 𝒜, not whether every index set in every family is inhabited.

1. `TopPlug:12–15` has VWin and a witness h of HypsAlt. `Hyps:26` gives h.hEx from MinkDiv to ExS. `ShapeOf` passes this field on. `LinkEx:35` supplies minkowski_bound_rat to a design implication of the same form. The latter is a finite rational matrix subgroup order bound (`MainIn`, `MinkowskiQDef`, `MinkowskiQ`). Retain this as an explicit premise pending elaboration.
2. Choose ψ by `PChar.of` applied to the trivial character mod 1, as in the generic construction in `Imprimitive`. `SupplyChi` with VWin at ψ supplies HostExW at 3/2. Apply `ExS` with GChi ψ and 3/2 > 1.
3. `DesignExistsOfChoices.DesignChoices` gives ε₀ > 0. Take ε=ε₀ and the element of `ParamsHeightRankConstant.TransportedAlt` consisting of 0 and three constant zero functions. The resulting existential contains Fm with `WithTw (fun Fm => 𝒜 Fm ∧ G.cls la Fm) Fm`. By `MuTuOfTuSize` this projects to 𝒜 Fm.

Hence under those premises no empty 𝒜 can witness this application, even if every universally quantified row condition is vacuous in isolation. This does not prove the upstream inputs or identify Fm with classical geometry. [Exact-import driver](../evidence/rh-closure/Family.lean) is uncompiled.

## Independent proof of the character count

`CountSt` and the separately namespaced `ZeroDensityBox` have identical defining text. `CountZAll` uses the former. The unit of count is a **distinct primitive character with at least one zero**, not a zero with multiplicity. Choose one such ρ per character. Put σ₀=399/400, X=⌈Q⌉, Y=X⁴, J=8(⌊log₂ X⌋+1), N=2ᴶ. Thus X⁸ ≤ N ≤ (2X)⁸. Ignore modulus one at cost at most one. A primitive character of larger modulus is nonprincipal. The following proves the requested bound independently of the archive's particular divisor-weight estimate, assuming the usual Dirichlet series continuation and elementary character theory.

**Detection.** A nonprincipal character has sum zero on a period by translating by a unit whose value differs from one. Therefore each prefix is bounded by q. Abel summation from N to infinity gives a tail bounded by
$q(1+|ρ|/\Re ρ) N^{-\Re ρ}$.
Indeed the boundary term is at most $qN^{-\Re ρ}$ and integrating the absolute derivative gives the second term. The series converges locally uniformly on Re s > 0 by the same bound, hence agrees with the continuation. `PositivityBound.LPartialSum` allows twice this estimate for a supplied prefix bound B, and `LGrowth` uses q+1. Since $1+|ρ|/\Re ρ\le 2+Q/σ₀\le3X$, even the looser source bound times Y is at most $12X^6 X^{-8(15/16)}=12X^{-3/2}<1/2$ for X≥20. This uses no cancellation of μ.

Expand the two finite sums in `CountZDefs:38–43` by complete multiplicativity. The coefficient
$a_n=\sum_{d\mid n,\ d\le Y,\ n/d\le N}\mu(d)$
is 1 at n=1 and zero for 1<n≤Y by the product over primes of (1−1). No term survives above YN. At a zero the short L-sum times the mollifier has norm ≤1/2. Subtract the constant 1 and partition (Y,YN] into J disjoint blocks (U,2U]. One block has norm ≥1/(2J). No single block need work for all characters. The controls at modulus one and s=0 distinguish dropping Y≤N or K≥YN in the finite identity. They are not tests at an L-zero.

**Pairs and duality.** For distinct primitive characters, the product with the conjugate lifted to the product modulus is nonprincipal. Equality on the common units would give the same primitive inducing character by uniqueness of conductor and then the same original pair. Every prefix is bounded by qq′. For Re w>0, summation by parts on (U,2U] costs at most $qq'(2+|w|\log 2)$, within `PairTwist`. Equal characters would break the prefix argument, as the diagonal mod 3 sum through 18 is 12>9.

Group characters by selected block. Write $b_n=a_n n^{-σ₀}$ and $v_{in}=\chi_i(n)n^{-(ρ_i-σ₀)}$. In a group of size T each diagonal Gram entry is ≤U. For distinct rows use $w=ρ_i+\overline{ρ_j}-2σ₀$. Nonvanishing on Re s≥1 for nonprincipal characters, used in `CountZFinal`, gives $0<\Re w<2/400$ and $|\Im w|\le2Q$. Thus each off-diagonal absolute entry is ≤8Q³ for Q≥3. Alternatively the Euler product alone gives Re ρ≤1, sufficient for this estimate. For any vector z, bound the Gram quadratic form by summing $|G_{ij}|(|z_i|^2+|z_j|^2)/2$. Hermitian symmetry gives the maximum absolute row-sum bound. By finite-dimensional duality,
$$T/(4J^2)\le (U+8TQ^3)\sum_{U<n\le 2U}|b_n|^2.$$

**Alternative coefficient estimate.** For prime powers, $(a+1)^2\le {a+3\choose3}$ since $a(a-1)\ge0$. Multiplicativity gives $|a_n|^2\le d(n)^2\le d_4(n)$. Counting ordered quadruples by fixing the first three yields $\sum_{n\le x}d_4(n)\le x(1+\log x)^3$. Therefore the energy is at most $2U^{-199/200}(1+\log(2U))^3$. This also implies the stated `CoeffSq` exponent −197/200 with a uniform constant.

For the independent proof retain the logarithm. Uniformly over all blocks, $8Q^3$ times the energy is $O(Q^{-49/50}\log^3 Q)$ and eventually ≤1/(8J²). Absorb the T-term. Each group has size $O(J^2 U^{1/200}\log^3 Q)$. Since $U\le YN=O(Q^{12})$, summing gives
$$1+O(Q^{3/50}\log^6 Q)=O(Q^{1/4}).$$
A bounded initial Q interval is covered by the finite list of characters up to its upper endpoint. Constants are independent of the set and chosen zeros. This proves the mathematical count at the fixed threshold. It supplies no estimate for a count of all zeros, nor an independent proof of the rest of RH.

## Two different uses and the Burgess question

- `CountOut → CountFinal` keeps a positive modulus t fixed. Equality of levels tq=tq′ forces q=q′. The source invokes primitivity for odd prime q coprime to t. This is a parallel source consumer, with no claim it lies on the same terminal path.
- `StagePow:101–142 → CountBad → CountBadCore` allows f to vary. If fq=f′q′ with positive cofactors ≤F and distinct primes >F, then q divides f′, impossible. Relax the cutoff and 15=5·3=3·5 loses injectivity. The collision is at the level of factorization only. `TwistPrim` invokes `TwistIsPrimitiveCharacter` for ξ times the quadratic character, with q odd and q∤f. By CRT, varying the q component detects the nontrivial Legendre factor and fixing that component retains the full conductor f. Primitivity therefore survives. For F≤√U the quarter power at FU is ≤U^(3/8), with margin 21/40 below the stage exponent 9/10. `StagePow` also needs a mean square estimate, prime supply and box control. None follows from this margin.
- The two estimates used for detection and pair cancellation follow from periodicity. A [Burgess short-sum saving](https://www.homepages.ucl.ac.uk/~ucahpet/Burgess.pdf) is unnecessary here. No named Burgess dependency was identified by targeted lookup. Other regions could use differently named or equivalent estimates. No global absence is inferred.
- `TrueGeometryQuadraticTwistLevel` and the alternate `QLevOfReads` concern place indexing, values and scalar action. The bijections use both injectivity and surjectivity from Reads. Transport along equal rank plus pointwise HEq fixes the indexed data. The value and scalar clauses invoke further theorems. This is a different obligation from a primitive Dirichlet twist.

## Selmer aggregation

`TheoremFromNormalizedOpen.selmer_inequality_two` passes explicit local conditions, coverage, row exclusions and TieRow to `SelmerInequalityOfInputs`. `HigherColumnInvariantsBound:512–539` existentially packages the display with its ties. The left side is the length of a quotient by a congruence ideal. It is not simply a sum of Selmer group cardinalities.

At lines 137–138, 385–442 each row length is finite before conversion from extended naturals. With E=(eON i).toNat > 0 and L the row length, the supplied tie is L≤E·B. Divide by E, sum, then reindex by `sum_rowsN` and `plOf_idx`. An unguarded conversion would send infinity to zero. The actual proof extracts hR from the first conjunct and uses the second for the bound. Other terms require separate finiteness for twist invariants, Sha, ζ−1 valuations and related lengths. A repeated label can reduce a sum over an image, so the reindexing theorem matters independently. This excludes the specific unguarded-row objection. The correctness of the local conditions, transports, all finiteness inputs, global inequality and exact root dependence remains open in this audit.
