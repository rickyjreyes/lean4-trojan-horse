"""Run with python evidence/adversarial/mink.py ../rh. No Lean execution."""
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PIN = 'dfb571ff830b527224f1af09b00c7cccfc3b7ab3'
T = 'Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/'
F = 'Formalism/'
G = F + 'SharpRestriction/GlobalSchurBounds/'
A = 'Development/AbelianVarietyTheory/'
S = F + 'FlagUnipotentLattices/MemOfOrthogonalAnisotropic'
P = F + 'PeriodIntegrals/Minkowski'
route = [
    ('Main', 4, ':= rhOfAll'),
    ('Supplements/Kernels/MainTheorems', 9, 'rh_of_every allChi'),
    ('Supplements/Kernels/MainTheorems', 7, 'FinalTheorems.everyCharacter'),
    ('Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion', 11, 'everyCharacter_of_row'),
    ('Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion', 8, 'every_character_of_literature_of_vWin'),
    (T+'EveryCharacterOfLiteratureOfVWin', 811, 'every_character_of_theta_integrals_local_matching'),
    (T+'SiegelEisensteinSecondTermHypotheses', 72, 'every_character_of_green_v_win'),
    (T+'TopPlug', 18, 'zero_free_all_of_green_v_win'),
    (T+'TopPlug', 15, 'shape_closed_link_n_of_green'),
    (T+'TopShape', 52, '2 3 2 0 hE'),
    (T+'TopShape', 50, 'designExists_of_tuSize_aux4n_litThin'),
    (T+'LinkEx', 35, 'hEx minkowski_bound_rat'),
    (F+'PeriodIntegrals/OrbitalBoundsConclusion/MinkowskiQ', 6, 'minkowski_bound_rat : PI.MinkowskiBoundQ'),
]


I = A + 'Proofs/IwasawaDecomposition/'
# Branch from the same theta-integrals theorem, at its Hyps argument.
dg_route = route[:6] + [
    (T+'SiegelEisensteinSecondTermHypotheses', 73, 'nonempty_hyps_definite_side_of_closed_bound'),
    (T+'SiegelEisensteinSecondTermHypotheses', 68, 'hypotheses_nonempty_of_unramified_exponents_alt'),
    (T+'HypothesesNonemptyOfUnramifiedExponents', 43, 'large_unramified_exponent_bundles_exist_alt'),
    (T+'MemberBundlesLargeUnramifiedExponents', 70, 'member_bundles_large_unramified_exponents_alt'),
    (T+'MemberBundlesLargeUnramifiedExponents', 61, 'member_exists_baseLattice_alt'),
    (T+'ExistsBaseLatticeOfPrime', 81, 'exists_baseLattice_of_prime_alt'),
    (T+'ExistsBaseLatticeOfPrime', 70, 'exists_baseLattice_of_pair_alt'),
    (T+'ExistsBaseLatticeOfPrime', 53, 'memberE_closing_alt_alt'),
    (T+'MemberEClosing', 19, 'exists_member_of_construction_steps_secondPass'),
    (I+'ExistsMemberOfConstructionStepsSecondPassStatement', 13, 'memberE_of_steps2'),
    (I+'ExistsMemberOfConstructionStepsSecondPass', 48, 'exists_constructedCore_of_all_construction_stages'),
    (I+'ExistsConstructedCoreOfAllConstructionStagesStatement', 13, 'stepW_core'),
    (I+'ExistsConstructedCoreOfAllConstructionStages', 92, 'columnLayerConditions_trueColumns_laterStages'),
    (I+'ColumnLayerConditionsTrueColumnsLaterStagesStatement', 9, 'colLay_colT'),
    (I+'ColumnLayerConditionsTrueColumnsLaterStages', 92, 'colLay_of_tie'),
    (I+'ColumnLayerConditionsTrueColumnsLaterStages', 80, 'colLay_of_tied'),
    (I+'MemRangeOfPowG', 109, 'colLay_of_herm'),
    (I+'MemRangeOfPowG', 103, 'dGamChoice_of_lcm'),
    (I+'MemRangeOfPowG', 87, 'DGam_dvd_of_minkMult'),
]


def check_sources(root):
    paths = set()

    def lines(name):
        path = 'src/' + name + '.lean'
        paths.add(path)
        return (root / path).read_text(encoding='utf-8').splitlines()

    for name, number, token in route + dg_route:
        assert token in lines(name)[number-1], (name, number)
    assert 'MinkDiv → DesignChoices' in lines(T+'LinkEx')[16]
    assert '∀ n : ℕ, MinkMult n (minkM n)' in lines(F+'SharpRestriction/DesignExistsOfChoices')[11]
    assert 'Formalism.HermitianLatticeCounting.S6.minkowskiM n' in lines(F+'LocalRingCardinality/DataMink')[5]
    assert '∀ H : Subgroup (Matrix.GeneralLinearGroup (Fin n) ℚ), Finite H → Nat.card H ∣ M' in lines(G+'MainIn')[51]
    assert '∀ (N : ℕ) (G : Subgroup (Matrix.GeneralLinearGroup (Fin N) ℚ)), Finite G →' in lines(P+'Q')[11]
    assert lines(P+'Q')[12].strip() == 'Nat.card G ∣ minkowskiM N'
    assert lines(S)[497:504] == lines(P)[4:11]
    assert lines(P)[4].endswith('∑ i ∈ Finset.range (N + 1), N / (p ^ i * (p - 1))')
    assert lines(P)[6].endswith('∏ p ∈ (Finset.range (N + 2)).filter Nat.Prime, p ^ minkowskiExp N p')
    assert 'ℤ)), Finite G →' in lines(P)[9]
    dg = lines(A+'Definitions/AutomorphicMembership/PredMemGamRanks')
    assert 'UF E n ⊓ autLat N' in dg[321]
    assert '(gamOrd E R).Finite then h.toFinset.lcm id else 0' in dg[337]
    assert 'MinkMult (2 * X.f * R.N R.m) M → DGam X.E R ∣ M' in lines(A+'Proofs/IwasawaDecomposition/DGamDvdOfMinkMult')[29]
    subprocess.run(['git', 'diff', '--exit-code', PIN, '--', *sorted(paths)], cwd=root, check=True)


def bound(n):
    # Direct transcription of both checked Finset expressions.
    return math.prod(p**sum(n // (p**i * (p-1)) for i in range(n+1))
                     for p in range(2, n+2) if all(p % d for d in range(2, p)))


def matrix(n, entry):
    return tuple(tuple(entry(i, j) for j in range(n)) for i in range(n))


def multiply(a, b):
    cols = tuple(zip(*b))
    return tuple(tuple(sum(x*y for x, y in zip(row, col)) for col in cols) for row in a)


def closure(n, generators, expected):
    todo = [matrix(n, lambda i, j: int(i == j))]
    seen = set(todo)
    while todo:
        a = todo.pop()
        for g in generators:
            b = multiply(a, g)
            if b not in seen:
                seen.add(b)
                todo.append(b)
                assert len(seen) <= expected
    assert len(seen) == expected and bound(n) % len(seen) == 0
    return len(seen)


def run():
    for n in range(97):
        m = bound(n)
        # Every prime-power contribution is attained by a rational wreath product.
        assert math.factorial(2*n) % m == 0
        for p in range(2, n+2):
            if any(p % d == 0 for d in range(2, math.isqrt(p)+1)):
                continue
            r = n // (p-1)
            order = p**r * math.factorial(r)
            assert m % order == 0 and (m//p) % order != 0
    sizes = []
    for n in range(5):
        gens = []
        if n:
            gens.append(matrix(n, lambda i,j: int(i == j) * (-1 if i == 0 else 1)))
        for k in range(n-1):
            gens.append(matrix(n, lambda i,j: int(j == (2*k+1-i if i in (k,k+1) else i))))
        sizes.append(closure(n, gens, 2**n * math.factorial(n)))
    # Rational conjugate of C4, rational C3, C5 and C3 wr S3.
    c4 = closure(2, [((0, -2), (Fraction(1, 2), 0))], 4)
    a = ((0, -1), (1, -1))
    c3 = closure(2, [a], 3)
    c5 = closure(4, [matrix(4, lambda i,j: -1 if j == 3 else int(i == j+1))], 5)
    w = closure(6, [matrix(6, lambda i,j: a[i][j] if max(i,j)<2 else int(i==j)),
                    matrix(6, lambda i,j: int(j == (i+2)%6)),
                    matrix(6, lambda i,j: int(j == (i^2 if i<4 else i)))], 162)
    assert (bound(6)//3) % w and (bound(4)//5) % c5 and (bound(2)//2) % sizes[2]
    assert math.lcm(sizes[2], c3, c4) == bound(2) == 24
    assert math.lcm() == 1 and 0 % c3 == 0 and bound(1) % c4 != 0
    # Gaussian lattice, rank one, four units of norm one.
    units = [(x,y) for x in range(-1,2) for y in range(-1,2) if x*x + y*y == 1]
    assert len(units) == c4 and bound(2) % len(units) == 0
    for m in range(2, 14, 2):
        for k in range(m+4, m+18, 2):
            for t in range(1, 64, 2):
                r = k + m - 1
                ranks = [k+j*(t+1) for j in range(1,m+1)] + [r+m*t, r+(m-1)*t, r+t]
                assert max(ranks) == k+m*(t+1)
    print('M(0..8)', [bound(n) for n in range(9)], 'matrix orders', sizes+[c4,c3,c5,w])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    check_sources(Path(sys.argv[1]))
    run()
