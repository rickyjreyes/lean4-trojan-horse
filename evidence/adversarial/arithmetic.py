"""Replay against an unpacked original checkout. Add --statements for source excerpts."""
from pathlib import Path
from math import isqrt
import sys

if not __debug__:
    raise RuntimeError("Run without -O")
root = Path(sys.argv[1]) / "src"
av = "Development/AbelianVarietyTheory/"
gt = av + "Definitions/GlobalTwisting/"
gi = av + "Proofs/GlobalInterpolation/"
iw = av + "Proofs/IwasawaDecomposition/"
aa = "Development/AutomorphicArithmetic/"
cb = aa + "CharacterBoxes/"
tp = aa + "ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/"
v = gt + "ValidForConstructedPointClassesEventuallyWorking"
a = gt + "AuxiliaryPrimeMemAvoidedPrimes"


def site(name, start, stop, *required):
    path = name + ".lean"
    part = "\n".join((root / path).read_text().splitlines()[start-1:stop])
    for term in required:
        assert term in part, (name, start, stop, term)
    if "--statements" in sys.argv:
        print(path, start, stop, part, sep="\n")


site("Main", 4, 4, "rhOfAll")
site("Supplements/Kernels/MainTheorems", 7, 9, "everyCharacter", "rh_of_every allChi")
site(cb+"MainConclusion", 7, 11, "every_character_of_literature_of_vWin", "everyCharacter_of_row")
site(tp+"EveryCharacterOfLiteratureOfVWin", 810, 813, "every_character_of_theta_integrals_local_matching")
site(tp+"SiegelEisensteinSecondTermHypotheses", 68, 73, "StageU.hypotheses_nonempty", "nonempty_hyps_definite_side", "every_character_of_green_v_win")
site(tp+"HypothesesNonemptyOfUnramifiedExponents", 57, 61, "nonempty_hyps_of_allRows_alt")
site(tp+"NonemptyHypsOfAllRows", 51, 51, "classSel")
site(tp+"TopPlug", 12, 18, "supplyChi", "zero_free_all_of_green_v_win")
site(cb+"SupplyChi", 8, 16, "admissibleClassesTwistedChar")
site(aa+"CoprimeRanks/AdmChi", 13, 20, "exists_ranks_rankVal_frame")
site(cb+"ClassSel", 22, 28, "recS", "memberTop_final_contextParameters")
site(cb+"ObjCTrue", 30, 36, "hR hM", "hostWW", "objC_true hO", "kitS _ la G hW hO", "designS")
site(cb+"HostWW", 27, 87, "DC.WClosed", "kit_of_points", "Fm.Ix_win")
site(cb+"KitS", 14, 62, "exists_injective_words", "hHost s hs hxH hmem", "hObj s R H q0 a b _ c i.1")
site(cb+"DesignS", 21, 48, "KitCPW", "DC.DesignChoices", "exists_std_large", "exists_famP_of_kits")
site(v, 120, 125, "ParEv", "0 < κ.C5")
site(v, 190, 218, "∀ Lv : LevCh P", "∀ p : LedPart", "Function.Injective c", "ThickSetLowerBound")
site(a, 49, 55, "DesignChoices", "DGamDvdF")
site(a, 122, 129, "HostWW", "WinOK", "WOK")
site(iw+"MemberTopFinalContextParameters", 14, 23, "layeredAutomorphicData_exists_of_twoPasses")
site(iw+"ExistsLayeredDataOfGoodScaleContexts", 16, 59, "exists_du_nat", "DsP P", "hq' hp K")
site(gi+"ExistsObjectsOfAdmissibleTwistDatum", 70, 123, "exists_levCh_of_levelPrime", "hRec Lv l1 l2 l3", "Led.exists_ledPart", "hQ p n1 n2 n3 n4")
site("Formalism/LocalRingCardinality/Params", 6, 32, "2 * R.n", "R.k + R.m - 1")
site("Formalism/LocalRingCardinality/DataParams₂", 23, 45, "s.x ^ s.eps", "s.x ^ (-(s.eps / 8))")
site(gt+"PairRowIffQdRows", 17, 32, "377", "8 * ⌈10", "9 / 2 + 10 * s.eps", "8 * R.f * R.r + 4")
site(gi+"ExistsRanksRankValFrame", 45, 47, "R.toFrame = φ ∧ RankVal s R")
site(gi+"MPowFiveMulFMulLLe", 40, 40, "CG * (R.m : ℝ) ^ 5 * R.f * s.L", "Fin (R.k - 2) → Bool")
site(av+"Definitions/AutomorphicMembership/DuStarPos", 38, 56, "T_prime", "piT_cong", "T_win")
site(gi+"ExistsLevChOfLevelPrime", 20, 111, "Lv.duStar = du", "normOne_host")
site(gi+"NormPrimesAndLevelPrimeUnconditional", 22, 82, "normOne_pair_form", "levelPrimeN")
site(aa+"ShortNorms/ShortNorm", 8, 16, "Real.sqrt (Real.log X)", "normPrimes")
site(gt+"LogCondLeThree", 15, 18, "Arith.CongOne M π")
site(gt+"LogCondLeThree", 81, 85, "NormOne d (N * (g0 * g1) ^ 2) T")
site(av+"Definitions/Foundations/RayPrimes", 40, 46, "A - 2 - B", "(M : ℤ) ∣ B")
site("Formalism/LocalToGlobal/GlobalTheory/IsResidueClassZero", 371, 371, "π.1 - 2 - π.2")

# x = 2^(16d), eps = 1/d. All real powers here are exact integers.
for d in [53, 61, 100, 503]:
    L = 2**16
    x = L**d
    for mult in [1, 2]:
        n = mult*x**2*L**8
        f = 2*n
        m = mult*2**(8*d-1)
        k = mult*2**(72*d+160)
        r = k+m-1
        W = 8*((10*r*(f*m+f**2*(k-1)**3*L**2)+8*m-1)//(8*m))
        t = 8*f*r+4+x**377*W-r
        assert m % 2 == k % 2 == 0 and t % 2 == 1
        assert 2 <= m <= f <= k and k >= m+3 and t >= r+5 and t > 3*m
        assert m*m <= k+m*(t+1) and W % 8 == 0
        for G, F in [(0, 0), (1, 1), (100, 500)]:
            assert 2 + 4*G*m**5*f*L + F*16*d <= k-2  # e < 4
        assert 2*k*m**5*f*L > k  # illicit CG=k would overflow
print("8 exact rank tuples, 24 code bounds, 8 growing-CG failures")


def prime(p):
    return p >= 2 and all(p % j for j in range(2, isqrt(p)+1))


def norm(d, M, A, B, p):
    return A*A + d*B*B == 4*p and B % M == 0 and (A-2-B) % (2*M) == 0


d = 103
for M in [3, 4, 103, 103*(2*3)**2]:
    for B in range(-30, 31):
        for A in range(-30, 31):
            p = (A*A+d*B*B)//4
            ring = (A-B) % 2 == 0 and B % M == 0 and ((A-B)//2-1) % M == 0
            assert norm(d,M,A,B,p) == ring
            if ring:
                assert p % M == 1
    B = 2*M
    for z in range(1000):
        A = 2+B+2*M*z
        p = (A*A+d*B*B)//4
        if prime(p):
            assert norm(d,M,A,B,p)
            print("M,A,B,p", M,A,B,p)
            break
    else:
        raise AssertionError(M)
assert prime(619) and 619 % 103 == 1 and 4*619 < 103**3
assert isqrt(619)**2 != 619
print("14884 ring comparisons. Progression prime 619 excluded by NormOne.")
site(av+"Proofs/IwasawaDecomposition/NormOneIffOfSqrt", 128, 138, "normOne_iff_host", "H.φ₀.injective")
site(gi+"NormOnePrimeElements", 15, 19, "normOne_iff_host")
site(iw+"ModEqOneOfNorm", 47, 65, "choose π p", "T_win")
site(aa+"PrimeDiscriminants/Scales", 9, 39, "x ≤ Y ^ la", "S.Mem s")
site(v, 250, 256, "κ.Pos → ∀ c", "Built Q Lk")
site(a, 142, 143, "WeightVectorExists")
site(gt+"ThinScalesIffHostBound", 120, 123, "HostExW", "HostGood")
site(gi+"NormPrimesImagQuadShortIntervalLowerBound", 98, 110, "exists_lam_zero_sum_shortInterval_ge", "exists_lFam_normOne_of_mod_four_eq_three")

# T_win as an exact integer inequality with fk=10, Gamma=2, du=1.
# These partial tuples do not instantiate the field or Host. Both words
# may use the same T, but the corresponding word code must be injective.
from fractions import Fraction
p = 1358983
assert norm(103,103,1032,206,p)
assert all(norm(103,103,1032,206,T) and prime(T) for T in [p,p])
for X in [p, Fraction(10*p,11), p+1, Fraction(10*p,11)-1]:
    Ds = 4*X**10
    assert (Ds <= 4*p**10 <= Ds*Fraction(11,10)**10) == (X <= p <= Fraction(11,10)*X)
    assert (X <= p <= Fraction(11,10)*X) == (X in [p,Fraction(10*p,11)])
assert len(set([0,0])) < 2
assert len(set([0,1])) == 2
# Universal quantifiers in RecExP can be vacuous in isolation. Verify the
# matching-equality filter and joint positivity distinguish the empty cases.
from itertools import product
key = (1,4*p**10,2)
for levels in [[], [(1,key[1]+1,2)], [key]]:
    assert all(False for level in levels if level == key) == (key not in levels)
for constants in product([-1,0,1], repeat=3):
    pos = all(z > 0 for z in constants)
    assert (not pos or False) == (constants != (1,1,1))
for y in [2, 9, 10**10]:
    assert y**2 <= y**3  # x = Y, la = 3/2
    assert y**2 > y     # la = 1/2 allows empty windows
print("4 exact T_win endpoints, repeated level, empty/mismatched levels, 27 sign triples, window controls")

site(aa+"ShortNorms/ShortNorm",8,11,"def ShortNorm","Real.sqrt","normPrimes")
site(aa+"ShortNorms/Primes",5,5,"normPrimesImagQuad_short_interval_lower_bound")
site(gi+"NormPrimesAndLevelPrimeUnconditional",49,50,"levelPrimeN UpperTheory.T3.shortNorm")
site(av+"Definitions/Foundations/RayPrimes",40,46,"Ioc","NormOne d M p")
# Ray generators a+b*omega in O_K versus formal integer pairs.
count=0
for d in (103,107,127):
    for M in (3,4,7):
        top=20000
        hits=[]
        for b in range(-isqrt(4*top//d),isqrt(4*top//d)+1):
            for a in range(-200,201):
                p=a*a+a*b+(d+1)//4*b*b
                if (a-1)%M==0 and b%M==0 and 2<=p<=top and prime(p):
                    hits.append(p)
        formal=set()
        for B in range(-isqrt(4*top//d), isqrt(4*top//d)+1):
            for A in range(-isqrt(4*top),isqrt(4*top)+1):
                p=(A*A+d*B*B)//4
                if 2<=p<=top and norm(d,M,A,B,p) and prime(p):
                    formal.add(p)
        assert formal==set(hits) and len(hits)==2*len(formal) and formal
        for p in formal:
            assert p not in range(p+1,2*p+1) and p in range(p//2+1,p+1)
        count+=len(formal)
print('AR5 distinct (d,M,p) cases',count)
