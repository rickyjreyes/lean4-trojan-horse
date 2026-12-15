# Two simultaneous host-set constructions

Paths use A = src/Development/AutomorphicArithmetic and F = src/Formalism. The source path in [pins](../rh-closure/pins.json) reaches UpperTheory.Top.supplyOfAdm. In A/CharacterBoxes/HostOfField.lean:8–23 it uses hostOfField, which invokes A/ShortNorms/hostOfFieldOf.lean:159–227. Lines 76, 173 and 207 select the second set, lines 171 and 218 select the first. Line 116's empty TT is temporary. Lines 221–227 install the new TT and retain T2. Thus these are genuine source inputs. Neither their logical indispensability nor the construction of all other host data follows. These proofs use no arithmetic-existence premise or RH.

## D2 · thickFrame2 · VERIFIED

A/ThickFrames/ThickFrame2Large.lean:29–34 and F/FrobeniusOrbits/HostThickExists.lean:13–16,30–32 (proof in FrobeniusOrbitsProofs/ThickExists.lean:181 onward). The intended large subset must survive passage from the cyclic factor to the whole group. Precisely, take a universal CT>0, then fixed 0<ε<1/52 and Co,CL. Eventually for **every** frame with m=ord=o n, n=n0, 1≤o≤Co, x^(2+8ε)/2≤m≤Co x^(2+8ε), and integer 2≤L≤CL log x, we need T with

* 4Ls<n on T and 4L|T|≤n,
* no distinct a,b,c in T with j(b−a)=i(c−a) for distinct nonzero signed i,j of magnitude ≤L,
* |T|≥max(m x^(−ε), n exp(−CT √(log n log L))/L).

**Independent construction.** Put y=log L, r=√(log n/y), s=ry. For the auxiliary HostThickExists bound with constant 32, n=0 allows ∅. If n>0 and n exp(−32s)/L≤1 use {0}. Otherwise r>32. Choose k=floor r, b=log(n/(4L))/k, d=floor(exp(b)/(4L)), B=4Ld. Since log(4L)≤3y, b≥(r²−3)y/r>log(8L), hence d≥exp(b)/(8L). Encode vectors in [0,d)ᵏ in base B. Their codes are <Bᵏ≤n/(4L). On one squared-norm shell there are at least dᵏ/(kd²) vectors by counting possible integer norms. A forbidden relation has digit differences of magnitude at most 2L(d−1)<B. Reduction modulo B followed by division thus forces the relation coordinatewise, impossible for three distinct collinear points on a sphere. The log loss from n is at most log(4L)+k log(8L)+log k+2b ≤ 3y+4s+2s+3s <32s, since k≥31r/32 and y>1/2. This proves the auxiliary estimate from scratch.

Now log n=(2+8ε) log x+O(1) uniformly, and log L=O(log log x). Thus Q=n exp(−32s)/L satisfies Q/(m x^(−ε))→∞ uniformly. Eventually Q≥2 and exp(32s)≥2. Removing zero costs at most one, retaining ≥Q/2 and both required bounds with CT=64. Positive distinct codes give |T|≤max T, proving the upper bound. If Co or CL precludes frames, no witness is demanded for that parameter. The argument also has nonempty numerical regimes, e.g. o=1, m=n=ceil(x^(2+8ε)), L=2, Co=2, CL=1. It does not construct an arithmetic host from those numbers.

## D1 · topsGroup · VERIFIED

A/ThickFrames/topsGroup.lean:64–76 → topsFrame → topsBase:79–129 → topsChoiceH:30–34. Intended and formal target is simultaneous selection with orbit control. Set h=2+8ε, δ=x^(−ε/8), K=ceil(8(h+2)/ε), r=K+1 (MarkedLow.lean:23–29). For each fixed ε>0, Co,Lb obtain Cb>0 and a uniform threshold. For every finite abelian A of size N between x^h/2 and Co x^h, subgroup of index o≤Co, L₂≤Lb, arbitrary starting rule bs with t on the orbit of bs(a,t) under a, finite labels with steps of orders n≥x^(ε/4) and nonnegative weights, find **one** TT with

* δN/2≤|TT|≤2δN and every coset count within x^(−1+ε)|TT| of λ|TT|, λ=4/(3o+1) on the identity coset and 3/(3o+1) elsewhere,
* weighted sum of counts of selected t failing IsGoodOrbit at their prescribed starts ≤4 Cb x^(−2) δN times total weight.

The actual orbit conditions are in F/SubspaceCounting/{StatementB:9–13,GoodOrbitIntervalTileCondition:10–26}. Parameters are in F/SharpRestriction/GrowthBounds/UnramifiedQuadraticSetting.lean:239–252.

**Independent proof.** Include each point independently with probability δ on the subgroup and 3δ/4 elsewhere. Expected total μ lies in [3δN/4,δN] and expected coset counts are λμ. Total and each coset have variance ≤δN. Put η=min(1,x^(−1+ε)). With probability tending uniformly to one, all errors are ≤ηδN/8 by Chebyshev and a union bound over ≤Co+1 counts, since η²δN→∞. This implies both size and share bounds.

Fix a label and t, conditioning on t selected. The n orbit indices represent distinct points, exactly one forced. No independence across labels or starting rules is required. The following failure bounds use unions over ≤n starts.

1. A cyclic L₂ window containing >K selected indices needs at least K unforced successes. Probability over all windows ≤n binom(floor Lb,K)δ^K ≤ Co binom(floor Lb,K)x^(−2).
2. Write u=ceil(1/δ), ℓ=(6r+1)u, α=10^(−(6r+1)), M=ceil((h+3)log x/α). Eventually (M+1)ℓ≤n since n≥δ^(−2). Among any M+1 successive complete tiles modulo floor(n/ℓ), at least M avoid the forced index. Within each, odd-numbered cells must be empty and even-numbered cells must have exactly one hit at an even absolute index. Independent cell probabilities are bounded below by (1−δ)^u and floor(u/2)(3δ/4)(1−δ)^(u−1), respectively. Their limits 1/e and 3/(8e) exceed 1/10. Hence each tile succeeds with probability ≥α. All-start failure ≤n exp(−αM)≤Co x^(−3).
3. For G=(M+5)ℓ and q=ceil(max(6eGδ,(h+3)log₂ x)), the formal cap is q+1. Violation requires at least q unforced hits. Union probability ≤n(eGδ/q)^q≤Co x^(−3), with probability zero if q>G.

Consequently conditional failure ≤Cb x^(−2) for fixed sufficiently large Cb. Multiply by selection probability ≤δ and sum with weights. Markov gives the required fourfold bound outside an event of probability ≤1/4 (zero total weight is automatic). Intersect with the count event. This discharges the simultaneous quantified selection, including arbitrary many labels. Passing from arithmetic prime rows to these input bounds and proving the rest of HostGood remain separate.

**Executed controls** in density.py check signed relations on three shells, a failing small-base shell, the empty and arithmetic-progression cases, 12 large log regimes, 70 cell sizes and exact enumeration of 1,024 subsets, 512 conditional configurations at lower density and all 28 forced positions across two small tiles. Uniform inclusion would give 1/2 instead of 4/7 for index two. The tiny orbit example tests the conditional count only. It does not instantiate the asymptotic threshold. Neither independent proof assumes the desired estimates upstream.
