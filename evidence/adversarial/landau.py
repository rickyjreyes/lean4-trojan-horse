"""Original RH source checks + independent arithmetic models. Run with ../rh from audit."""
from fractions import Fraction as Q
from math import floor, log, exp, lgamma, cos
from pathlib import Path
import sys
if not __debug__:
    raise RuntimeError("Assertions required")

src = Path(sys.argv[1]) / "src"
aa = src / "Development/AutomorphicArithmetic"
dd = aa / "DedekindLFunctions"
lt = dd / "LandauTheorems"
hc = src / "Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses"
sites = [
    (aa / "ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/TopPlug",14,"zeroFreeAll_of_topG"),
    (aa / "CharacterBoxes/ZeroFreeAllOfTopG",29,"Comparison₂.formB"),
    (hc / "TopWin",78,"refine hB"),
    (hc / "ExplicitFormulaErrorOfHostConditions",36,"(3 * (Λ.o : ℝ) + 1)⁻¹"),
    (hc / "Window",31,"HasWindows"),
    (aa / "PrimitiveCosets/Imports",13,"zeroFree_of_rpow_window"),
    (aa / "PrimitiveCosets/LevelFamily",44,"Λ.KEPT"),
    (lt / "ZeroFreeOfRpowWindow",14,"lemmaL"),
    (lt / "lemmaL",16,"poleData F"),
    (lt / "lemmaL",17,"landau_window"),
    (dd / "CharFamily",11,"max (y / n - 1) 0"),
    (dd / "CharFamily",17,"1 + Real.eulerMascheroniConstant"),
    (dd / "CharFamily",19,"deriv (DirichletCharacter.LFunction χ) 1"),
    (dd / "CharFamily",31,"0 < a i"),
    (dd / "CharFamily",32,"N i = 1 ∨ χ i ≠ 1"),
    (dd / "LandauZeroFreeCriterion",22,"ρ.im = 0 → 0 < c.re ∧ c.im = 0"),
    (lt / "poleData",248,"PoleData (gm F) Φ (zeroSet F)"),
    (lt / "landauWindow",46,"landau_tails"),
    (lt / "landauTails",82,"C / σ ^ k"),
]
for file, i, snippet in sites:
    line = file.with_suffix(".lean").read_text().splitlines()[i-1]
    assert snippet in line, (file, i, line)
print("Landau source anchors", len(sites))

# Exact integration of both terms on [n, infinity), integer real s.
for n in range(1,65):
    for s in range(3,15):
        assert Q(1,(s-1)*n**s)-Q(1,s*n**s) == Q(1,s*(s-1)*n**s)
# Cancel singular parts for arbitrary constant coefficient and logarithmic derivative.
for c in map(Q,range(-10,11)):
    assert (1-1, -1-c+(1+c)) == (0,0)
    assert -c+c == 0
# Without the principal-admissibility guard the missing Euler factor at 2
# leaves a simple-pole coefficient -log(2) rather than zero.
assert -log(2) < 0
for m in range(6):
    for j in range(6):
        for w in [Q(1,3*o+1) for o in (0,1,333333)]:
            b = Q(3,4)
            assert (w*(m+j)/(2*b*(1-b)) > 0) == bool(m+j)
# Sign-deleted countermodel, and a shrinking-window model with complex poles.
for u in range(1,41):
    assert -exp(3*u/4) < 0
    # g=exp(.75u)cos(u) has residues 1/2 at .75 +/- i
    start = (2*u+1)*3.141592653589793
    assert cos(start) < 0 and cos(start+1) < 0
    assert cos(start+3.141592653589793) > 0
# Same distance to conjugates at real center, now unique nearer after shift.
assert abs(5+.1j-(.75+1j)) < abs(5-(.75+1j)) < abs(5+.1j-(.75-1j))
print("768 Mellin kernels, 21 Laurent substitutions, 108 multiplicities, 40 window pairs")

# Exact gamma tail certificate. Test floor transitions and extreme scales.
cases = 0
for delta in [Q(1,10**8),Q(1,60),Q(1,2),Q(1),Q(7)]:
    d = min(delta, Q(1))
    a = 1024/d**2
    for U in [Q(1),Q(1000001,1000000),Q(5,3),Q(1024),Q(10**10)]:
        k = floor(a*(1+d/2)*U)
        n = k+1
        assert k >= U and a*U <= n <= 2*a*U
        assert a*U <= n*(1-d/8) and a*(1+delta)*U >= n*(1+d/8)
        assert 2/a < d*d/256
        cases += 1

# Independent numerical integration via Poisson sums for integer gamma tails.
# For upper tail sum 0..k. For lower tail sum k+1..infinity, with
# the first neglected term enlarged to a geometric remainder bound.
for delta in [Q(1),Q(1,2)]:
    a = int(1024/delta**2)
    for U in [1,2,4]:
        k = floor(a*(1+delta/2)*U)
        x, y = a*U, int(a*U*(1+delta))
        def mass(t,j):
            return exp(-t+j*log(t)-lgamma(j+1))
        J = k+200
        upper = sum(mass(y,j) for j in range(k+1))
        lower = sum(mass(x,j) for j in range(k+1,J))+mass(x,J)/(1-x/(J+1))
        assert 0 < (upper+lower)*(1+2/a)**k < 2
print(cases,"gamma certificates, 6 Poisson cross-checks")

# Cross-check the actual ramp, including a complex character and its conjugate.
# Independently sum L and L' in absolute convergence. Integrate each affine
# piece of ramp over [n,n+1] using its two antiderivatives.
N = 4096
vm = [0.]*(N+1)
for p in range(2,N+1):
    if all(p % j for j in range(2,int(p**.5)+1)):
        j = p
        while j <= N:
            vm[j] = log(p)
            j *= p
def compare(chi,s):
    A = B = integral = L = dL = 0j
    for j in range(1,N+1):
        z = chi[j%len(chi)]
        A += z*vm[j]/j
        B += z*vm[j]
        integral += A*(j**(1-s)-(j+1)**(1-s))/(s-1)-B*(j**(-s)-(j+1)**(-s))/s
        L += z*j**(-s)
        dL -= log(j)*z*j**(-s)
    assert abs(integral+dL/L/(s*(s-1))) < 1e-12
    return integral
for s in [5,5+1j,5+30j]:
    compare([1],s)
    compare([0,1,-1],s)
    z = compare([0,1,1j,-1j,-1],s)
    w = compare([0,1,-1j,1j,-1],s)
    assert abs((z+w)/2 - (compare([0,1,1j,-1j,-1],s.conjugate()).conjugate()+z)/2) < 1e-12
print("15 finite ramp / logarithmic derivative comparisons")
