# Landau window audit

## Scope and ledger

All paths are in the original dfb571ff source. Write A for
`src/Development/AutomorphicArithmetic`, D for `A/DedekindLFunctions`,
L for `D/LandauTheorems`, H for
`src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses`.
The parent audit's [pins](../rh-closure/pins.json) give the first nine nodes through
`UpperTheory.Top.zero_free_all_of_green_v_win`. Follow
`A/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/TopPlug.lean:12-15`
at la = 3/2 into `A/CharacterBoxes/ZeroFreeAllOfTopG.lean:26-34`.
The actual invocation supplies `formB` to `H/TopWin.lean:90-94` then
`zeroFreeOn_of_tiedWin` and `level_of_tiedWin` at 68-89, which applies hB at 78.
This is source proof use. No exported proof graph or logical uniqueness is inferred.

* **L1 VERIFIED**. Uniform localization, `L/landauTails.lean:80-82`,
  `Deduction.landau_tails`. Intended to suppress both complementary rays for a
  growth envelope exp(2u). The exact quantified inequality is proved below.
  No character or window supply premise. This feeds `landau_window_key`.
* **L2 CONDITIONAL**. Zero exclusion on the selected levels. The intended
  claim is that arbitrarily late power windows of one-sided Chebyshev control
  exclude a zero further right for every retained character. The actual
  `UpperTheory.Comparison₂.formB` in `A/PrimitiveCosets/Imports.lean:8-19`
  universally quantifies levels. By `H/Window.lean:7-8,30-33`, for every
  la > 1 and 0 < θ < 1 the hypothesis is
  ∀ y₀ ∃ Y ≥ y₀ ∀ y ∈ [Y,Y^la], Λ.Gm(y) ≤ y^θ. The conclusion is
  ∀ ψ ∈ Λ.KEPT ∀ s with Re s > θ, L(ψ,s) ≠ 0. The implication is
  independently reconstructed below. Its application still needs the same
  level's arithmetic window supply and bound. No conclusion about unconditional
  RH follows here. In particular the other argument supplied at
  `ZeroFreeAllOfTopG.lean:29` runs through
  `A/PrimitiveCosets/LevelGmLeOnFamilyScales.lean:13-30` and
  `windowInequality_of_artinInputs`. Fixing a target zero first permits
  θ=1/2+min(Re s−1/2,1/2)/2, then one ε and family for all large
  windows. A family varying arbitrarily with the lower cutoff would
  not discharge the input in `TopWin.lean:75-81`.

## Independent uniform bound for L1

For every δ > 0 we need some σ > 2 and C independent of U ≥ 1 and an
integer k ≥ U depending on U such that
$$
\int_{(0,\infty)\setminus[U,(1+δ)U]} u^k e^{(2-σ)u}\,du/k! \le C σ^{-k}.
$$
Take d=min(δ,1), a=1024/d², σ=a+2, k=floor(a(1+d/2)U), n=k+1.
Then k ≥ U and aU ≤ n ≤ a(1+3d/4)U since 1 ≤ adU/4.
The rescaled interval [aU,a(1+δ)U] contains [n(1−d/8),n(1+d/8)].
The integral equals a^(-n) times the outside probability for a unit-rate
gamma variable X of shape n. Integration by parts gives the normalizer
(n−1)! and E exp(tX)=(1−t)^(-n) for t<1. Markov with
t=±r/(1±r), r=d/8, bounds each tail by exp(−nr²/4), since
±r−log(1±r) ≥ r²/4 by integration of x/(1±x) on [0,r].
After multiplication by σ^k the two tails total at most
(2/a)exp(2k/a−nd²/256) ≤ 2/a. This proves the exact claim even at
U=1. Dependence on fixed δ is essential.

## Matching all analytic inputs of L2

`A/PrimitiveCosets/LevelFamily.lean:9-52` uses the subtype of KEPT,
weight 1 for the primitive principal character and Λ.wt elsewhere.
By `H/ExplicitFormulaErrorOfHostConditions.lean:24-38`, the latter is 1
at Λ.psK and 1/(3Λ.o+1) otherwise, always positive even at order zero.
Primitivity forces principal modulus one. The principal term is present by
Λ.one_mem. The index subtype preserves every quantifier in ZeroFree.
`GChiEq.lean:6-36` and `GzEq.lean:6-39` in that directory agree on the
ramp because n=0 contributes zero and y/n ≥ 1 on 1 ≤ n ≤ floor y.
The empty family makes the abstract conclusion vacuous but is unavailable
for these levels. `L/ZeroFreeOfRpowWindow.lean:11-14` uses C=1 and
δ=la−1. `L/lemmaL.lean:13-22` uses the *same* family for the window
and pole witnesses. The definition in `D/CharFamily.lean:10-45` yields
g(u)=Σ aᵢ Re Gχᵢ(exp u). Set U=log Y, taking Y arbitrarily large.
With R(u)=exp(θu), the weighted integral on [U,(1+δ)U] is δU ≤ exp(ηU)
eventually for every η>0. This verifies the precise
`D/LandauZeroFreeCriterion.lean:25-29` condition whenever the window exists.
For general fixed C replace R by max(C,0) times R.

For `L/poleData.lean:137-196,248ff` and the seven fields of
`D/LandauZeroFreeCriterion.lean:15-23`, measurability follows from piecewise
affine ramps and continuous corrections. Since Λ(n) ≤ log n ≤ n, the ramp
is bounded by y² for y≥1. Corrections are O(y²), with constants depending
only on the fixed finite family. Under y=exp u the Laplace measure becomes
y^(-s−1)dy. Integrating (y/n−1) from n to infinity against it gives
n^(-s)/(s(s−1)). Absolute exchange for Re s > 1 follows by summing
log(n)n^(-Re s) and using the real kernel integral. Euler products now
give the ramp transform −(L'/L)(s)/(s(s−1)). For nonprincipal χ add
(L'/L)(1)/(s−1). For modulus one add −1/(s−1)²+(1+γ)/(s−1),
as in `L/mellinGchiOfNeOne.lean:116-119` and
`L/mellinGchiModOne.lean:115-118`. With h=s−1 the zeta logarithmic
derivative is −1/h+γ+O(h), so both singular terms cancel exactly.

Here the usual analytic facts require no RH. Periodic nonprincipal partial
sums are bounded, hence partial summation gives holomorphy for Re s>0.
For zeta subtract ∫₁^∞ x^(-s)dx termwise on unit intervals, obtaining a
holomorphic remainder there with value γ at one by telescoping.
Euler products exclude Re s>1. For σ>1,
ζ(σ)^3 |L(χ,σ+it)|^4 |L(χ²,σ+2it)| ≥ 1 by taking logarithms prime
power by prime power and using 3+4cos x+cos(2x)=2(1+cos x)², with
only the positive zeta contribution at omitted primes. A zero on the line
would make this tend to zero except possibly t=0 and χ real.
For real nonprincipal χ a zero at one would make ζL holomorphic on
Re s>0, with nonnegative Dirichlet coefficients Σ_{d|n}χ(d) by
multiplicativity and at least 1 at every square. Its Taylor expansion
from 2 to 1/2 converges inside the disk of radius 2. Interchanging its
nonnegative terms at that point would sum those coefficients against
n^(-1/2), impossible on squares. At the principal pole Lean uses the
separate convention `riemannZeta_one_ne_zero` (poleData line 196),
irrelevant to the ordinary meromorphic assertion and explicitly excluded
in `A/CharacterBoxes/EveryCharacter.lean:13-14`.

Conjugating the ramp replaces χ by its inverse, including the correction.
Thus use the mean of the two transforms, never the real part at complex s.
Zeros are isolated by analyticity and nonidentity, also across the finite
union. At ρ with positive real part in that union, the residue is
Σ aᵢ(mᵢ(ρ)+mᵢ(conj ρ))/(2ρ(1−ρ)), by factoring out each zero order.
Every summand has the same denominator and the numerator is strictly
positive. This gives a genuine simple pole, positive residue at real poles.
There is no conductor-uniform continuation requirement.

## Why a sparse sequence of windows suffices

For `L/landauWindow.lean:40-82,83-166` put
Aₖ(z)=(-1)^k Φ^(k)(z)/k! for the Laplace transform. Differentiation at
Re z=σ>2 is dominated for each fixed k by a polynomial times an integrable
exponential on a smaller neighborhood. For any real t,
|Aₖ(σ+it)|+Re Aₖ(σ) ≤ 2∫ g₊(u) u^k exp(−σu) du/k!
by the triangle inequality. On the window use
x^k/k! ≤ exp x with x=(σ−θ)u. Outside use L1. Together the bound is
O(exp(ηU)(σ−θ)^(-k)) with k≥U chosen independently of t.

Suppose a pole lies right of θ. Put E=σ−θ. If the nearest pole to σ
is unique, real and at distance b<E, subtract its principal part. Cauchy's
estimate on a slightly larger pole-free circle after subtraction gives
Re Aₖ(σ)=c b^(-k−1)+O(e^(-k)) for c>0 and some radius e>b.
Otherwise find a vertical shift with a unique nearest pole at distance
b smaller than both E and the unshifted nearest distance. If a nearest
nonreal pole is closer than E, move slightly toward its height. If the
unshifted open E-disk is clear, align with the height of the hypothesized
pole. In either case perturb slightly to remove ties. In a compact
subdisk of radius < E accommodating those nearest poles for nearby shifts,
only finitely many poles occur. Their squared distances to σ+it differ
by affine functions of t, never identically zero since all real parts
are ≤2<σ. Cauchy after subtraction now gives the same dominant magnitude
at the shifted center and only O(e^(-k)) at σ for a common radius e>b.
In both cases choose 0<η<log(E/b), multiply by b^k and send U to infinity
along the available windows. The positive constant cannot tend to zero.
This disposes of tied conjugates and requires no uniform gap over all poles.

## Falsification record

Run `python evidence/adversarial/landau.py ../rh`. The executed controls
checked 19 source anchors, 768 kernel integrals, 21 Laurent substitutions,
108 weighted multiplicities, 25 exact gamma certificates including δ=10⁻⁸,
six Poisson tail comparisons and 15 numerical ramp comparisons at real and
complex arguments (cutoff 4096, absolute tolerance 10⁻¹²). The last two are
floating-point diagnostics. The singularity checks show why permitting a
principal character mod 2 leaves a −log 2 simple-pole coefficient.
Removing the residue sign admits g=−exp(3u/4) with θ=1/2 and R=0.
Removing fixed positive relative width admits exp(3u/4)cos u on intervals
[(2j+1)π,(2j+1)π+1] with R=0. Forty pairs were sampled. Neither weakened
model meets the actual contract. Zero or constant g cannot manufacture a
nonremovable pole right of θ by uniqueness of continuation.
No Lean execution or unconditional construction of the tied arithmetic
families is claimed. The window supply remains the substantive open input.
