#!/usr/bin/env python3
"""Exact integer countermodels to the original RH archive's geometric interface.

This independently evaluates the finite coefficient sum, not the Lean kernel.
The input sources must match the preserved commit's blob identities.
"""
import argparse
from itertools import permutations
import json
from math import factorial, prod
from pathlib import Path
import subprocess

from rh_geometry_witness import git_blob, source_path

MANIFEST = Path(__file__).resolve().parent / 'evidence/verification/rh-original-intersection.json'
MODEL = 'Inhabited.lean'
FORMULA = 'FlagDegFormula.lean'


def dimension(n):
    """Upstream dimFl for a one-element embedding index (Tau = Unit)."""
    return n * (n - 1) // 2


def sign(p):
    return (-1) ** sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p)))


def flag_degree(weights):
    """degFlZ(linRootZ(weights)^dimFl) for Tau = Unit, via multinomial expansion."""
    n = len(weights)
    dim = dimension(n)
    terms = []
    for p in permutations(range(n)):
        exponents = tuple(n - 1 - x for x in p)
        coefficient = factorial(dim) // prod(factorial(e) for e in exponents)
        coefficient *= prod((-w) ** e for w, e in zip(weights, exponents))
        terms.append(sign(p) * coefficient)
    return (-1) ** dim * sum(terms)


def intersection(n, divisors):
    """The exact geoDegenerate.inter branch for Tau = Unit."""
    if len(divisors) != dimension(n) or any(len(d) != n for d in divisors):
        raise ValueError('invalid divisor tuple')
    return flag_degree(divisors[0] if divisors else (0,) * n)


def evaluate_witnesses():
    u = (0, 1)
    negative = intersection(2, (u,))
    d, z = (2, 1, 0), (0, 0, 0)
    dd = tuple(2 * x for x in d)
    left = intersection(3, (d, z, z))
    right = intersection(3, (z, d, z))
    doubled = intersection(3, (dd, z, z))
    if (negative, left, right, doubled) != (-1, 6, 0, 48):
        raise ValueError('unexpected exact evaluations')
    return {
        'nef_nonnegative_degree': {
            'dimension': 1, 'N': 2, 'weights': u, 'model_nef': True,
            'intersection': negative, 'contract': 'fails',
        },
        'mixed_intersection': {
            'dimension': 3, 'N': 3, 'd': d, 'zero': z,
            'I_d_zero_zero': left, 'I_zero_d_zero': right,
            'I_2d_zero_zero': doubled, 'twice_I_d_zero_zero': 2 * left,
            'zero_slot_contract': 'fails', 'symmetry_contract': 'fails',
            'first_slot_additivity_contract': 'fails',
        },
    }


def check_manifest(manifest, read_file):
    if manifest['schema_version'] != 1 or manifest['commit'] != 'dfb571ff830b527224f1af09b00c7cccfc3b7ab3':
        raise ValueError('unexpected original commit')
    contents = {}
    for path, sha in manifest['sources'].items():
        data = read_file(source_path(path))
        if git_blob(data) != sha:
            raise ValueError(f'blob mismatch: {path}')
        name = Path(path).name
        if name in contents:
            raise ValueError(f'duplicate source name: {name}')
        contents[name] = data.decode('utf-8').splitlines()

    # Pin each relevant formula and every source inference described in the receipt.
    anchors = {
        FORMULA: {9: 'Fintype.card ι * (N * (N - 1) / 2)',
                  12: 'N - 1 - ((σ x.1 x.2 : Fin N) : ℕ)'},
        MODEL: {215: '(-1) ^ Formalism.DegreeFormula.dimFl ι N',
                216: 'Equiv.Perm.sign (σ τ) : ℤ))) * P.coeff (Formalism.DegreeFormula.permExp σ)',
                219: '-∑ x : ι × Fin N, MvPolynomial.C (lam x.1 x.2) * MvPolynomial.X x',
                221: 'degFlZ ι N (linRootZ ι N lam ^ Formalism.DegreeFormula.dimFl ι N)',
                243: 'dim := fun N => Formalism.DegreeFormula.dimFl Tau N',
                247: 'Dv := fun N => Tau → Fin N → ℤ',
                261: 'inter := fun N v => if h : 0 < Formalism.DegreeFormula.dimFl Tau N then flagDegZ Tau N (v ⟨0, h⟩) else flagDegZ Tau N 0',
                262: 'nef := fun _ _ => True',
                397: 'degA := fun _ L => ((geoDegenerate D.what₂.LL D.what₂.Tau).inter N (fun _ => L) : ℝ)',
                414: 'inter w.N (fun _ => la)',
                416: 'exact geoFl_inter D.what₂.LL D.what₂.Tau w.N la',
                831: 'geo := geoDegenerate D.what₂.LL D.what₂.Tau'},
        'DataDIV.lean': {45: 'inter : ∀ Y, (Fin (dim Y) → Dv Y) → ℤ',
                         47: 'nef : ∀ Y, Dv Y → Prop'},
        'ShimuraSheafOfIndefiniteSubspace.lean': {
            136: 'G.inter (U.alg.Yv c) (fun _ => U.alg.Lw c la)',
            142: 'G.inter (U.alg.Yv c) (fun _ => U.alg.Lw c la)'},
        'GeoTiedPGraft.lean': {14: '{ Xg with', 15: 'MjH := X₀.MjH',
                               18: 'qv := X₀.qv', 20: 'iMj := iM',
                               21: 'logLam := X₀.logLam', 22: 'kapR := X₀.kapR'},
        'TupPinsOfMuIsW.lean': {164: 'divXFl D jc X₀, fun _ _ => True',
                                189: 'geo := hG'},
        'TiedDataSAssemble.lean': {40: 'HEq S.geo geo', 76: 'q.x.div.inK q.x.div.geo'},
        'LinkedFamiliesFixedValues.lean': {35: 'geo : Geo.GeoTiedP Y inK',
                                           41: 'Nonempty (_root_.Formalism.L2.TiedDataSAlt ex)'},
        'CoreAltAltBis.lean': {48: 'geo : HEq S.geo q.x.div.geo'},
        'TiedSKAtWitnesses.lean': {44: '{ S with ker := t'},
        'GTiedFOfC2S.lean': {15: 'exact ⟨T.g⟩'},
        'ClosedRankTiesFC2S.lean': {19: 'exact mu0Tie_of_sym T.cols u'},
    }
    for name, checks in anchors.items():
        for line, fragment in checks.items():
            if fragment not in contents[name][line - 1]:
                raise ValueError(f'source anchor mismatch: {name}:{line}')

    return {
        'repository': manifest['repository'], 'commit': manifest['commit'],
        'verified_source_blobs': len(contents),
        'verified_source_anchors': sum(map(len, anchors.values())),
        'calculation': 'exact integer multinomial coefficient sum for Tau = Unit; no floating point or assumed Weyl identity',
        'counterexamples': evaluate_witnesses(),
        'consumer_trace': {
            'construction': 'geoOver_stages builds divXFl; graft preserves MjH, jM, qv, logLam, kapR',
            'diagonal_degree_consumers': ['algDegenerate.degA', 'MumfordU', 'chern_linRoot_pow', 'mumfordU_fl'],
            'diagonal_only': 'each inspected intersection call repeats one divisor, so the mixed-slot witness does not falsify those equalities',
            'spectral_record': 'q.x.div.geo is passed to TiedDataSAlt and retained in SpectralDataCompatible and TiedDataSKAlt',
            'rank_consumer': 'rankTiesF_of_C2S_alt uses T.cols',
            'group_consumer': 'gTiedF_of_C2S_alt uses T.g',
            'scope': 'specific source consumers, not an exhaustive elaborated dependency or information-flow graph',
        },
        'geometric_contract_failure': 'established_for_exact_source_model',
        'terminal_theorem_invalidity': 'not_established',
        'independent_kernel_replay': 'not_performed',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--git', type=Path)
    mode.add_argument('--snapshot', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    try:
        if args.git:
            def git(*argv):
                return subprocess.check_output(['git', '-C', str(args.git), *argv])
            pin = manifest['commit']
            if git('rev-parse', pin + '^{commit}').decode().strip() != pin:
                raise ValueError('wrong commit')
            def read_file(path):
                return git('show', pin + ':' + path)
        else:
            base = args.snapshot.resolve()
            def read_file(path):
                p = (base / path).resolve()
                if not p.is_relative_to(base):
                    raise ValueError('source path escaped snapshot')
                return p.read_bytes()
        receipt = check_manifest(manifest, read_file)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    result = json.dumps(receipt, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
