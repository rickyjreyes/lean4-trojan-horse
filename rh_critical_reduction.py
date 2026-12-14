#!/usr/bin/env python3
"""Adversarial checks of selected quantitative obligations in condensed RH.

Pinned source anchors, an exact polynomial certificate, rational controls,
and explicit one-hypothesis mutation witnesses. Not a Lean proof-term replay.
"""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import subprocess

from rh_geometry_witness import git_blob

MANIFEST = Path(__file__).resolve().parent / 'evidence/verification/rh-condensed-critical.json'
PINS = {'rh2': 'f9db1db38bef7363accb37c41074459f41900a96',
        'tau': '1fb0789b2d6f20cffded6f99a9f4739c45dbb791'}


def comparison(d, n, M, R, E, I):
    """Source comparison: R = m*rem, E = sizeError, I = indexBudgetPerDim."""
    d, n, M, R, E, I = map(Q, (d, n, M, R, E, I))
    slacks = {
        'covolume_index_lower': n*(M-R+E)+2*d*I-d*(M-3*E),
        'rank_upper': d-n, 'rank_coverage': n-Q(7,8)*d,
        'main_nonnegative': M, 'size_nonnegative': E, 'index_cap': Q(45,2)*E-I,
    }
    # Each term is nonnegative when the source hypotheses hold.
    terms = [slacks['covolume_index_lower'], slacks['rank_upper']*M,
             slacks['rank_upper']*E, 2*d*slacks['index_cap'],
             56*E*slacks['rank_coverage']]
    if sum(terms) != n*(56*E-R):
        raise AssertionError('comparison slack identity')
    hypotheses = {k: v >= 0 for k,v in slacks.items()}
    hypotheses['positive_dimension'] = d > 0
    return hypotheses, R <= 56*E


def polynomial_certificate():
    """Coefficients of the five nonnegative terms in the slack identity."""
    terms = [
        {'Mn':1,'Md':-1,'Rn':-1,'En':1,'Ed':3,'Id':2},
        {'Md':1,'Mn':-1},
        {'Ed':1,'En':-1},
        {'Ed':45,'Id':-2},
        {'En':56,'Ed':-49},
    ]
    # Counter.update retains negatives; Counter addition would drop them.
    result = Counter()
    for t in terms:
        result.update(t)
    result = {k:v for k,v in result.items() if v}
    if result != {'En':56, 'Rn':-1}:
        raise AssertionError('wrong polynomial certificate')
    return result


def comparison_controls():
    # Satisfy every other selected premise, then falsify the desired bound.
    cases = {
        'covolume_index_lower': (8,7,0,100,1,Q(45,2)),
        'rank_coverage': (8,1,0,100,1,Q(45,2)),
        'rank_upper': (8,9,1000,100,1,Q(45,2)),
        'main_nonnegative': (8,7,-8,57,1,Q(45,2)),
        'index_cap': (8,7,0,100,1,50),
        'size_nonnegative': (8,7,0,Q(-559,10),-1,Q(-45,2)),
        'positive_dimension': (0,0,0,1,0,0),
    }
    out = {}
    for name, vals in cases.items():
        hypotheses, conclusion = comparison(*vals)
        if conclusion or {k for k,v in hypotheses.items() if not v} != {name}:
            raise AssertionError(f'bad mutation control: {name}')
        out[name] = dict(zip(('d','n','M','R','E','I'), map(str, vals)))
    return out


def two_cutoffs(a,m,A,B,C,L,R,Rq,R1):
    a,m,A,B,C,L,R,Rq,R1 = map(Q,(a,m,A,B,C,L,R,Rq,R1))
    rem = a*(B*(R-Rq)+A*R1)
    hypotheses = {'a_positive':a>0,'m_positive':m>0,'A_nonnegative':A>=0,
                  'B_positive':B>0,'C_nonnegative':C>=0,'share':A<=B*L,
                  'main_upper':m*rem<=C*A*a*L**5}
    return hypotheses, R<=C*L**6/m+abs(Rq)+L*abs(R1)


def validate_two_cutoffs():
    count = 0
    for a,m,B,C,L,Rq,R1,slack in product((1,2),(1,3),(1,2),(0,2),(1,2,3),(-2,0,2),(-2,0,2),(0,1)):
        for A in range(B*L+1):
            R=Q(C*A*L**5,B*m)+Rq-Q(A,B)*R1-slack
            hypotheses, result = two_cutoffs(a,m,A,B,C,L,R,Rq,R1)
            if not all(hypotheses.values()) or not result:
                raise AssertionError('valid two-cutoff control failed')
            count += 1
    bad = {'share':(1,1,2,1,1,1,2,0,0),
           'B_positive':(1,1,0,0,1,1,2,0,0)}
    out={}
    for name,vals in bad.items():
        h, result=two_cutoffs(*vals)
        if result or {k for k,v in h.items() if not v}!={name}:
            raise AssertionError('bad cutoff mutation')
        out[name]=dict(zip(('a','m','A','B','C','L','R','Rq','R1'),vals))
    return count,out


def prime_factors(n):
    p=2
    while p*p<=n:
        if n%p==0:
            yield p
            while n%p==0: n//=p
        p+=1
    if n>1: yield n


def pnorm(x,p):
    x=abs(Q(x))
    if not x: return Q(0)
    a,b=x.numerator,x.denominator
    out=Q(1)
    while a%p==0: a//=p; out/=p
    while b%p==0: b//=p; out*=p
    return out


def product_formula_controls():
    count=0
    for a,b in product(range(1,26),repeat=2):
        H=Q(a,b)
        ps=set(prime_factors(H.numerator))|set(prime_factors(H.denominator))
        v=abs(H)
        for p in ps: v*=pnorm(H,p)
        if v!=1: raise AssertionError('product formula')
        count+=1
    # A zero matrix passes the carrying membership check (0 is integral),
    # but cannot pass the source's strictly positive determinant lower bound.
    matrix_checks=0
    for p,e in product((2,3,5,7),range(8)):
        if Q(1,p**e)<=pnorm(0,p): raise AssertionError('zero determinant accepted')
        matrix_checks+=1
    return {'rational_product_formula_checks':count,
            'zero_determinant_rejections':matrix_checks,
            'missing_place_mutation': {'H':'1/2','archimedean_factor':'1/2',
                 'omitted_prime':2,'omitted_padic_factor':'2','full_product':'1'},
            'zero_multiplier_mutation':'H=0 would trivially satisfy size bounds; source explicitly excludes it'}


def checked_report(manifest, read_file):
    if manifest['schema_version'] != 1 or {k:v['commit'] for k,v in manifest['projects'].items()} != PINS:
        raise ValueError('wrong source pin')
    anchors=0
    for s in manifest['sources']:
        data=read_file(s['project'],s['path'])
        if git_blob(data)!=s['sha']: raise ValueError('blob mismatch: '+s['path'])
        lines=data.decode().splitlines()
        for a in s['anchors']:
            if not 0<a['line']<=len(lines) or a['fragment'] not in lines[a['line']-1]:
                raise ValueError('anchor mismatch: '+s['path'])
            anchors+=1
    # Confirm this exact candidate pins the external analytic/height dependency.
    lock=json.loads(read_file('rh2','lake-manifest.json'))
    tau=[p for p in lock['packages'] if p['name']=='TauCeti']
    if len(tau)!=1 or tau[0]['rev']!=PINS['tau']:
        raise ValueError('TauCeti dependency mismatch')
    two_count,two_mutations=validate_two_cutoffs()
    return {'projects':manifest['projects'],'verified_source_blobs':len(manifest['sources']),
            'verified_source_anchors':anchors,
            'comparison':{'certificate':polynomial_certificate(),
               'removed_hypothesis_counterexamples':comparison_controls()},
            'two_cutoffs':{'exact_valid_controls':two_count,'removed_hypothesis_counterexamples':two_mutations},
            'height_index':product_formula_controls(),
            'landau_sign_control':{
                'beta':'3/5','alpha':'3/4','E(v)':'-exp((alpha-1)*v)',
                'upper_bound':'0 for all v','laplace_transform':'-1/(s-alpha)',
                'residue_at_alpha':'-1','scope':'counterexample only after removing required nonnegative real residue'},
            'source_observations':[
                'Terminal statement is RiemannHypothesis; New.Main specializes genuine Dirichlet LFunction at level 1.',
                'The final criterion requires a fixed prime with twist zero-freeness in the target box; the selection is explicit.',
                'IndexLe includes a strictly positive lower bound on the determinant norm, excluding the zero-matrix shortcut.',
                'The lower bound explicitly uses injective lift and nonzero selected volumes.',
                'HeightLe excludes a zero multiplier, and the constant-one lower bound uses embedding extension and rational product formula.',
                'The two-cutoff bound uses positive scale and place count plus an explicit count ratio; the data definition contains divisibility and count constraints.',
                'The main comparison has a rational algebraic certificate with the stated inequalities.'
            ],
            'actual_target_falsification':'not_found_in_inspected_obligations',
            'scope':'source anchors and independent restricted arithmetic controls; not elaborated dependency coverage or full semantic audit',
            'kernel_replay':'not_performed'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--snapshot',type=Path)
    group.add_argument('--git',nargs=2,type=Path,metavar=('RH','TAUCETI'))
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    manifest=json.loads(MANIFEST.read_text())
    if args.snapshot:
        root=args.snapshot.resolve()
        def read(project,path):
            target=(root/project/path).resolve()
            if not target.is_relative_to(root/project): raise ValueError('snapshot path escape')
            return target.read_bytes()
    else:
        roots=dict(zip(PINS,args.git))
        def read(project,path):
            return subprocess.check_output(['git','-C',str(roots[project]),'show',PINS[project]+':'+path])
    report=checked_report(manifest,read)
    output=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if args.output: args.output.write_text(output)
    else: print(output,end='')


if __name__=='__main__': main()
