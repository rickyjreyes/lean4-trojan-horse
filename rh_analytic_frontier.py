#!/usr/bin/env python3
"""Independent arithmetic and residue-sign controls for the pinned RH reduction.

These are checks of algebraic consequences and analytic premise necessity,
not independent verification of zero-density or the main inequality.
"""
from fractions import Fraction as F
import argparse
import json
import subprocess
from pathlib import Path

from rh_geometry_witness import git_blob

MANIFEST = Path(__file__).parent / 'evidence/verification/rh-condensed-analytic.json'


def run(snapshot=None, git=None):
    manifest = json.loads(MANIFEST.read_text())
    for entry in manifest['sources']:
        path = entry['project'] + '/' + entry['path']
        if git is not None:
            pin = manifest['projects'][entry['project']]['commit']
            data = subprocess.check_output(['git', '-C', str(git[entry['project']]), 'show', pin + ':' + entry['path']])
        else:
            data = (snapshot / path).read_bytes()
        if git_blob(data) != entry['sha']:
            raise ValueError(f'changed source: {path}')
        lines = data.decode().splitlines()
        for line, fragment in entry['anchors']:
            if fragment not in lines[line-1]:
                raise ValueError(f'changed anchor: {path}:{line}')
    ntransform = nresidues = nclass = nexponents = 0
    # For L(s)=s/(phi*(s-1))+G(s), the normalized Riesz
    # remainder transform is [L(s)/s-1/(phi*(s-1))-c]/(s-1).
    for s in map(F, [2, 3, 4, 5, 9]):
        for phi in [1, 2, 4, 12, 128]:
            for g in [F(-3), F(0), F(5, 7)]:
                for c in [F(-1), F(0), F(2, 3)]:
                    ls = s/(phi*(s-1))+g
                    assert (ls/s - 1/(phi*(s-1))-c)/(s-1) == (g/s-c)/(s-1)
                    ntransform += 1
    # G has residue (twisted-untwisted)/phi. Division by
    # rho(rho-1) reverses the order difference in the strip.
    for rho in [F(k, 100) for k in range(1, 100)]:
        for u in range(5):
            for t in range(5):
                for phi in (1, 2, 6):
                    upstream = F(t-u, phi)/rho/(rho-1)
                    direct = F(u-t, phi)/(rho*(1-rho))
                    assert upstream == direct
                    assert (direct >= 0) == (u >= t)
                    assert (direct == 0) == (u == t)
                    nresidues += 1
    from math import gcd
    # Lift character modulus q to Q=18480q; class a=Q/2-1.
    for q in range(1, 10001):
        Q = 18480*q
        a = Q//2-1
        assert Q % q == 0 and Q % 8 == 0
        assert a % 8 == 7 and gcd(Q, a) == 1
        assert (2*(a+1)) % Q == 0 and (a+1) % Q != 0
        nclass += 1
    for eps in [F(k, 10000) for k in range(1, 1001)]:
        delta = min(F(1,200), eps/6)
        t = -F(1,2)+6*delta
        assert 0 < delta < F(1,100)
        assert -1 <= t <= 0 and t <= -F(1,2)+eps
        assert -2 <= t and delta-2 <= t
        nexponents += 1
    # Exact analytical mutation witness:
    # E(v)=-exp((sigma-1)*v), beta<sigma<1.
    # E<=0, so any positive A supplies the upper bound. Its transform
    # is -1/(s-sigma), with negative residue at sigma. Removing the
    # nonnegative-real-residue premise makes the zero-pole claim false.
    sigma, beta = F(3,4), F(2,3)
    assert 0 < beta < sigma < 1
    return {'verified_source_blobs':len(manifest['sources']),
            'exact_controls':{'transform_algebra':ntransform,'real_residue_sign':nresidues,
                              'modulus_class':nclass,'exponent_transfer':nexponents},
            'removed_premise_witness': {'E':'-exp((3/4-1)*v)',
                'beta':'2/3','pole':'3/4','residue':-1,
                'violates_original_residue_sign_premise':True},
            'actual_analytic_bridge_counterexample':'not_found',
            'scope':'finite exact algebra checks; analytic theorems not independently kernel-replayed',
            'terminal_theorem_invalidity':'not_established'}


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--snapshot',type=Path)
    mode.add_argument('--git',type=Path,nargs=2,metavar=('RH','TAUCETI'))
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    out=json.dumps(run(a.snapshot, dict(zip(('rh2','tau'), a.git)) if a.git else None),indent=2)+'\n'
    if a.output: a.output.write_text(out)
    else: print(out,end='')
