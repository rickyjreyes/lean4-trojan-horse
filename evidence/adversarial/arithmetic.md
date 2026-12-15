# Simultaneous arithmetic realization

AR1–AR4 cover the construction. AR5 below discharges a further input using an independent theorem.

Run `python evidence/adversarial/arithmetic.py ../rh --statements` from the audit root with original revision `dfb571ff830b527224f1af09b00c7cccfc3b7ab3`. This prints the exact source spans and runs arithmetic tests. The tests are independent Python translations of specified projections, with source assertions. They do not elaborate Lean or construct an entire Host. Line references are under `src/`, with these prefixes.

| Alias | Path |
|---|---|
| B | Development/AutomorphicArithmetic/CharacterBoxes |
| T | Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries |
| G | Development/AbelianVarietyTheory/Proofs/GlobalInterpolation |
| I | Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition |
| D | Development/AbelianVarietyTheory/Definitions/GlobalTwisting |
| V | D/ValidForConstructedPointClassesEventuallyWorking.lean |
| A | D/AuxiliaryPrimeMemAvoidedPrimes.lean |

## Source dependency evidence

Following explicit applications, read each filename below with suffix `.lean`. Main:4 → Supplements/Kernels/MainTheorems:9,7 → B/MainConclusion:10–11,7–8 → T/EveryCharacterOfLiteratureOfVWin:810–813 → T/SiegelEisensteinSecondTermHypotheses:69–73. There are two converging branches.

* Line 73 invokes the theorem at 44–68 → T/HypothesesNonemptyOfUnramifiedExponents:57 → T/NonemptyHypsOfAllRows:51 → B/ClassSel:22–28 → B/ObjCTrue:30–36 (`recS`) → B/KitS:14–62 and B/DesignS:21–98. This branch supplies a design conditional on a host request.
* Line 72 invokes T/TopPlug:16–18,12–15 → B/SupplyChi:8–16 → Development/AutomorphicArithmetic/CoprimeRanks/AdmChi:13–20. This supplies the character-specific host input at λ = 3/2 from VWin. See B/Supply:38–43 for ExD and GChi.

These are source proof references. No claim about minimum proof dependencies, or that every character is needed for RH.

## AR1. Frame completion, VERIFIED

G/ExistsRanksRankValFrame:45–47, `exists_ranks_rankVal_frame`. Intended and actual obligation agree. For every fixed 0 < ε < 1/52, eventually every scale of that ε and **every supplied frame** of order n in [x^(2+8ε), 2x^(2+8ε)] admit R retaining that frame with RankVal. Definitions in Formalism/LocalRingCardinality/Params:6–32, DataParams₂:9–27,45 and D/PairRowIffQdRows:17–32. This is the rank step in AdmChi:17.

Independently, take x ≥ 16. Round x^(1/2−ε/16) and x^(9/2+10ε) **up to even integers** m,k. Each base exceeds 2 so both rounded values are within twice their base. Then m ≤ 2√x ≤ 2n = f ≤ 4x³ ≤ k, and k ≥ m+3. Put r=k+m−1. Compute the exact nWv from r,f,k,m,L=x^ε and TOv=⌈x^377⌉ before defining t. Although nWv takes R as input, it uses no t. Set t=(8f−1)r+4+TOv·nWv. Since nWv is a multiple of eight and r odd, t is odd. Also t ≥ 7r+4 ≥ r+5, t > 3m and m² ≤ m(t+1). This supplies every extra Ranks field and the RankVal equation. No further premises for this universal implication. It does not supply a field on the frame.

The test uses ε=1/d for d=53,61,100,503, x=2^(16d), and both endpoints for n,m,k. All eight exact integer completions satisfy parity, size and t conditions. Zero order violates the lower bound.

## AR2. Simultaneous code capacity, VERIFIED

G/MPowFiveMulFMulLLe:40, `exists_injective_words`, used at B/HostWW:48,59 and B/KitS:35,41. Intended and formal statements require positive M and an injection of Fin M into binary strings of length k−2 for every sufficiently large valid rank at fixed ε, G=CG ≥ 0 and F=CF ≥ 0, where M=⌈3 exp(G m⁵ f L)² x^F⌉.

By RankVal, m⁵ f L ≤ 128 x^(9/2+139ε/16). The ratio of the logarithm of the unrounded quantity to k−2 is therefore O((1+log x)/x^(9/2+10ε) + G x^(−21ε/16)) for fixed F. It tends uniformly in R to zero. Eventually the unrounded quantity lies in (0,2^(k−2)], so rounding up preserves the bound. Use padded binary expansion of indices starting at zero. No unproved premise remains for this universal implication.

All 24 bounds, including the constant case G=F=0, hold by integer comparison using e<4. Replacing G by k violates capacity in all eight tuples since already 2k m⁵ f L > k. This diagonal is excluded by the actual quantifiers. B/KitS chooses C before the scale threshold. A constant code cannot work for M≥3.

## AR3. Norm and congruence, VERIFIED

I/NormOneIffOfSqrt:128–138, `normOne_iff_host`, used by G/NormOnePrimeElements:15–19 → G/ExistsLevChOfLevelPrime:93–111 → G/ExistsObjectsOfAdmissibleTwistDatum:87,99. The intended quadratic-integer ray condition agrees with Development/AbelianVarietyTheory/Definitions/Foundations/RayPrimes:40–46, D/LogCondLeThree:15 and Formalism/LocalToGlobal/GlobalTheory/IsResidueClassZero:371. For any host and natural M,p the formal pair condition is

    A²+dB²=4p, M divides B, 2M divides A−2−B.

It is equivalent to existence of π in the host's quadratic subfield, integral in E, with π·conj(π)=p and π−1 in M O_E. In Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/ConjEMemHostFIff:12–31,60 and Formalism/FrobeniusOrbits/Statement:13–14 the host has d prime, d≡7 mod 16, s²=−d and K=ℚ(s). The specified complex embedding takes s to an imaginary square root and intertwines conjugation, hence conjugation negates s.

Put ω=(1+s)/2. It satisfies the monic polynomial X²−X+(1+d)/4. Conversely for any integral a+bs with rational a,b, trace 2a and norm a²+db² are rational algebraic integers, hence integers. Thus d(2b)² is integral, so the reduced denominator of 2b has square dividing the prime d and equals one. Reduction mod 4 shows 2a,2b have equal parity. The integral elements of K are therefore exactly ℤ+ℤω. For M positive, if π−1=M y with y integral in E, y belongs to K by division. Consequently π=(A+Bs)/2 is congruent to one exactly under the two stated divisibilities. Taking norms gives the equation. For M=0 both sides force π=1, p=1, A=2, B=0. No host existence assumption is needed to prove the universally quantified equivalence.

14,884 signed-coordinate comparisons agreed, including B=0 and negative coordinates. At d=103 the search found prime norm witnesses (M,A,B,p)=(103,1032,206,1358983) and (3708,66746,7416,2529931321). The tempting replacement p≡1 mod M fails. The prime 619 is 1 mod 103, but 4·619 < 103³ forces B=0 and would make p square. This separates a weaker arithmetic progression test from the actual condition. It is no defect in the formalization.

## AR4. Joint arithmetic realization on the terminal route, CONDITIONAL

The intended contract is a single family satisfying the character request and all arithmetic duties simultaneously on arbitrarily large windows. The actual B/ObjCTrue:30–36 conclusion is ExD (clsP QO) cT assuming MinkDiv and a MinkDiv-to-RecExP construction. It quantifies over λ>1 and requests G with HostExW λ G.req. A:49–55 requires for each sufficiently small positive ε and **every** transported threshold K a single Fm, CH,C5,Cb satisfying class membership, twisting, size, thick set, TT, Bad, QD, code, boxes, QD rows, divisibility, CTu, tame distinctness, CF equality, code upper bound and CYL≤9. This is not an unconditional assertion for arbitrary G. The specific GChi has EAtH and VVle conjuncts in B/Supply:42–43.

### Where the existential quantifiers become active

1. V:120–125,190–200. ParEv fixes a small-ε threshold, then admits all C8≥1 and C5,c6,Cb, then K0, then every Std C meeting the large and Cpde constraints, then successive lower bounds for cD and ch. RecExP chooses cs>0 and x0 before every large ChGood input. It chooses positive du(u), Ds with log X_u ≥ cs m L, where X_u=(Ds/du(u))^(1/(fk))Γ^(−2/(fk)), Γ=GamS. Every matching LevCh must admit D,Y with Over, RecOK, LedOK, TWAt. Only qualifying LedPart objects must satisfy QO. Neither universal by itself entails inhabitation.
2. The actual call G/ExistsObjectsOfAdmissibleTwistDatum:70–123 takes the maximum of **six** scale thresholds. At 97–100 it obtains ChGood, du and Ds, invokes the matching-level constructor on those very values, then applies RecExP. At 101–119 the resulting D,Y feed size data and Led.exists_ledPart, and the same p with its four guards feeds hQ. This excludes substituting a level of different discriminant or invoking hQ on an unrelated point. V:204–210 (ObjCP) requires a point satisfying Val, HostArith, From, CanonInst and Q for every admissible host, windows, prescribed word count, injective code and u0<n.
3. B/ObjCTrue:16–28 discards the extra predicate only after producing a valid point. B/HostWW:27–87 uses this weakened ObjC and preliminary HostExQW (A:109, D/ThinScalesIffHostBound:120–123) to build a preliminary family. A:142–143 (WClosed) supplies weight vectors. Lines 79–86 use Ix_win and equality of x, ε and J to transfer back. Thus HostWW (A:122–129) adds weights vanishing off TT satisfying WinOK and WOK on the same host. This construction does not call kitS to obtain HostWW. B/KitS:40–62 then invokes the **original** ObjCP, on a common host with one code for all u0 in Fin n. RankVal excludes n=0. The conjunction in V:212–218 includes ThickSetLowerBound, ChBad and ChQD per point. B/DesignS:28–48 uses exists_std_large and combines thresholds with those for NumAt before constructing the family.
4. The potential empty-window attack fails independently. Development/AutomorphicArithmetic/PrimeDiscriminants/Scales:9–39 requires some Y≥max(2,x0) whose entire [Y,Y^λ] lies in Win. Choose x=Y, J=S.J. At λ=3/2 the interval contains Y. At λ=1/2 this reasoning would fail. The guard κ.Pos in V:250–256 is substantive. B/ClassSel:26–28 contracts P→P→R to P→R. HostWW supplies all three positive constants, so the remaining guard activates for the terminal parameters.

### Independent uniformity check and stopping point

For the level prime, D/LogCondLeThree:17–18,81–85 requires a prime T in [X_u,(1+1/(fk))X_u] with the **strong** norm certificate at M=N(g₀g₁)², d dividing positive N and gᵢ≤exp(9L). Use Development/AutomorphicArithmetic/ShortNorms/ShortNorm:8–11 as a premise. Uniformly over u,

    log(4dM²) ≤ log 4 + 9 x^(ε/5) log² x + 72 x^ε,
    sqrt(log X_u) ≥ sqrt(cs) x^(1/4+15ε/32).

The first is little-o of the second because ε<1/52. Also log(fk)=O(log x) by RankVal. Hence h=1/(fk) is in the permitted range [exp(−c√log X_u),1] for every word at one common scale threshold. The lower bound c' h X_u / ((4dM²)^A log X_u) is strictly positive, enough for a prime **per word**. AR3 supplies the congruence. G/ExistsLevChOfLevelPrime:85–101 excludes the two pde primes by size. I/ModEqOneOfNorm:47–65 chooses wordwise. Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/DuStarPos:38–56 does not require T injective. A union bound over words or a single prime in every interval would impose a different obligation.

Four exact interval cases tested both endpoints and values just outside for fk=10, Γ=2, du=1, Ds=4X^10. The same norm prime works twice on identical projected windows. Empty and mismatched level lists satisfy a universal false conclusion vacuously in isolation, but fail the matching-existence step. Of 27 sign triples only the all-positive triple activates κ.Pos. These are guard tests, not complete ChGood inputs.

AR5 below supplies the positive short-interval lower bound by a separate argument. G/NormPrimesImagQuadShortIntervalLowerBound:98–110 invokes the trivial-class weighted lower bound and LFam realization. The primality witnesses above do not establish it. Still unresolved are VWin and host manufacture, WClosed, and the simultaneous two-pass construction at I/MemberTopFinalContextParameters:14–23. I/ExistsLayeredDataOfGoodScaleContexts:29–59 takes cs=1 and constructs du, DsP, but uses window_lower with SiegelMassRatioCM, the RecAtG input and the eventual QO link. In particular, existence of layered D,Y with all the listed properties has not been derived independently. No local cycle or counterexample to this route was found. Source application alone does not eliminate an encoded conclusion in these remaining inputs. No terminal failure follows.

## AR5. Uniform norm primes and level-prime selection, VERIFIED

**Source and claim.** G/NormPrimesImagQuadShortIntervalLowerBound:98 → same stem with Statement:8–9 → Development/AutomorphicArithmetic/ShortNorms/Primes:5, ShortNorm:8–11, levelPrimeN:36–42 → G/NormPrimesAndLevelPrimeUnconditional:49–82 → B/ObjCTrue:34. For prime d≥100 congruent to 3 mod 4, integer M≥3, B=4dM², X≥1, s=√log X, log B≤cs, exp(−cs)≤h≤1, count distinct rational primes in (X,X(1+h)] satisfying AR3's two divisibilities and norm equation. The required lower bound is c′hX/(B^A log X), with all three positive constants absolute. Definitions/Foundations/RayPrimes:40–46 uses floors and excludes the left endpoint.

**Independent route.** We use unconditional published results as mathematical theorems. This avoids relying on the internal LFam construction. Use [global class field theory, ray class fields and conductors](https://www.math.ucsd.edu/~csorense/teaching/math204B_W19/Milne_CFT.pdf#page=132) and [Thorner and Zaman, A unified and improved Chebotarev density theorem, Theorems 1.4 and 3.3, equations (1.11), (3.1)](https://arxiv.org/pdf/1803.02823). These inputs do not assume RH.

Let K=ℚ(√−d), with absolute discriminant d as in AR3. Take its full ray class field L of modulus M O_K. Use base field F=K, abelian subgroup H=Gal(L/K) and identity class. Every Hecke conductor divides the modulus, so the theorem's parameter Q* = 4d max Norm(fχ) is ≤B. Also g=[L:K]≤M² h_K by the ray class sequence. Minkowski's ideal class bound gives a representative of norm ≤√d in each class. At norm m there are at most τ(m) integral ideals by prime splitting, hence h_K≤Σ_{m≤√d} m ≤ d and g≤B.

Take c sufficiently small. Since s≥log(3600)/c, both endpoints meet Theorem 1.4's fixed power threshold. Uniformly for X≤z≤2X, the prime ideal count in the identity class is

    (Li(z) − θ Li(z^β))/g + O(X exp(−a s)/(g log X))

for absolute a>0 independent of c≤1. Indeed log Q*≤s and the base degree is two. Here θ=0 without an exceptional character and θ=1 otherwise. In the latter case Theorem 3.3 gives (1−β)log Q* ≫ (Q*)^(−2), hence 1−β ≫ B^(−3). The derivative of the numerator is (1−θ z^(β−1))/log z. The factor β cancels. Since 1−exp(−u)≥min(1,u)/2 for u≥0, this derivative is ≫ B^(−3)/log X throughout, including the exceptional case. Subtraction yields ≫ hX/(g B³ log X) because the ratio of the two endpoint errors to this scale is O(exp((4c−a)s)). Choose c<a/8 and decrease it further to absorb fixed constants uniformly at the minimum possible s.

Degree-two prime ideals contribute at most √(2X). Primes dividing the modulus have norm ≤M²<X. Discarding these leaves the lower bound intact since exp(s²/2−5cs)/s² tends uniformly above every fixed constant as c decreases over s≥log(3600)/c. Each remaining degree-one ideal has prime norm p and trivial ray class. A generator congruent to 1 locally at the modulus is integral since the ideal is integral, hence congruent to 1 globally modulo M O_K. AR3 now gives the required coordinates. At most two ideals lie over each p. This proves the estimate with A=4. No interchange of an exceptional-zero limit and a conductor limit occurs.

For levelPrimeN take X=Ts, h=1/V. Even its weaker m≥x^(1/3) yields s≥√cs₀ x^(1/6+ε/2) where cs₀ denotes the positive scale constant. For M=N(g₁g₂)² we have log B≤log 4+9 x^(ε/5)log² x+8 CY x^ε. This and log V≤12 log x are o(s) uniformly for the specified ε. Positivity gives a prime strictly above Ts. Reusing that theorem for every word requires no union bound. It supplies neither VWin nor the joint layered objects in AR4.

**Controls.** arithmetic.py compares rational prime filters with enumeration of integral generators in the quadratic basis, removes conjugate duplicates, and checks half-open endpoints. Finite cases test the conversion only. They are not estimates of the asymptotic constants.
