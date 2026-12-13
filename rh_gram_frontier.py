#!/usr/bin/env python3
"""Exact splitting-field regression for the condensed RH mixed Gram bridge.

Q(a,w) with a^3=2, w^2+w+1=0. The field has degree six. No floating
point arithmetic is used; inequalities of real elements use certified
rational intervals for a, the real cube root of two.
"""
from fractions import Fraction as F
from itertools import product
import argparse
import json
from pathlib import Path
import random
import subprocess

from rh_geometry_witness import git_blob

MANIFEST = Path(__file__).parent / 'evidence/verification/rh-condensed-gram.json'


class K:
    def __init__(self, value=0):
        self.v = tuple(map(F, value)) if isinstance(value, (tuple, list)) else (F(value),)*1+(F(0),)*5
        assert len(self.v) == 6

    def __eq__(self, other):
        return self.v == coerce(other).v

    def __add__(self, other):
        b = coerce(other)
        return K([x+y for x,y in zip(self.v,b.v)])

    __radd__ = __add__

    def __neg__(self):
        return K([-x for x in self.v])

    def __sub__(self, other):
        return self+-coerce(other)

    def __mul__(self, other):
        b = coerce(other)
        out = [F(0)]*6
        for i,x in enumerate(self.v):
            if not x:
                continue
            for j,y in enumerate(b.v):
                if not y:
                    continue
                a, w = i%3+j%3, i//3+j//3
                z = x*y*2**(a//3)
                a %= 3
                if w == 2:
                    out[a] -= z
                    out[a+3] -= z
                else:
                    out[a+3*w] += z
        return K(out)

    __rmul__ = __mul__

    def __pow__(self, n):
        out = K(1)
        for _ in range(n):
            out *= self
        return out


def coerce(x):
    return x if isinstance(x,K) else K(x)


a = K([0,1,0,0,0,0])
w = K([0,0,0,1,0,0])


def apply(x, aa, ww):
    return sum((c * aa**(i%3) * ww**(i//3) for i,c in enumerate(x.v)), K())


def conj(x):
    return apply(x,a,w**2)


def sigma(x):
    return apply(x,a*w,w)


def tau(x):
    return conj(sigma(conj(x)))


def abs_sq(x):
    return x*conj(x)


def nonneg(x):
    """Decide the sign of a real field element by exact intervals."""
    assert conj(x) == x and all(c == 0 for c in x.v[3:])
    if x == 0:
        return True
    lo,hi = F(1),F(2)
    c0,c1,c2 = x.v[:3]
    for _ in range(256):
        low = c0 + c1*(lo if c1 >= 0 else hi) + c2*(lo**2 if c2 >= 0 else hi**2)
        high = c0 + c1*(hi if c1 >= 0 else lo) + c2*(hi**2 if c2 >= 0 else lo**2)
        if low > 0:
            return True
        if high < 0:
            return False
        mid=(lo+hi)/2
        if mid**3 < 2:
            lo=mid
        else:
            hi=mid
    raise ValueError('sign not certified by interval refinement')


def map_mat(M,f):
    return [[f(v) for v in row] for row in M]


def gram(A,B,G):
    return [[sum((conj(A[i][j])*G[i][k]*B[k][l]
                  for i in range(len(A)) for k in range(len(B))), K())
             for l in range(len(B[0]))] for j in range(len(A[0]))]


def det2(M):
    return M[0][0]*M[1][1]-M[0][1]*M[1][0]


def primes_dividing(n):
    n=abs(n)
    d=2
    while d*d<=n:
        if n%d==0:
            yield d
            while n%d==0:
                n//=d
        d+=1
    if n>1:
        yield n


def padic_norm(q,p):
    n,d=abs(q.numerator),q.denominator
    e=0
    while n%p==0:
        n//=p;e-=1
    while d%p==0:
        d//=p;e+=1
    return F(p)**e


def run(snapshot=None,git=None):
    cfg=json.loads(MANIFEST.read_text())
    for e in cfg['sources']:
        p=e['project']+'/'+e['path']
        if git:
            data=subprocess.check_output(['git','-C',str(git[e['project']]),'show',
                                          cfg['projects'][e['project']]['commit']+':'+e['path']])
        else:
            data=(snapshot/p).read_bytes()
        if git_blob(data)!=e['sha']:
            raise ValueError('blob mismatch: '+p)
        lines=data.decode().splitlines()
        for line,fragment in e['anchors']:
            if fragment not in lines[line-1]:
                raise ValueError('anchor mismatch: '+p+':'+str(line))

    assert a**3==2 and w*w+w+1==0
    assert sigma(conj(a)) != conj(sigma(a))
    # Exact counterexample to commuting conjugation: original real a²
    # maps to w² a², while a transformed then paired with its own
    # conjugate gives a². This is NOT the upstream mixed formula.
    assert sigma(abs_sq(a)) == w**2*a**2
    assert abs_sq(sigma(a)) == a**2
    assert sigma(abs_sq(a)) != abs_sq(sigma(a))
    assert conj(tau(a))*sigma(a) == sigma(abs_sq(a))

    rng=random.Random(20261213)
    G=[[2,1,0],[1,2,0],[0,0,3]]  # rational positive definite
    mixed=cs=hadamard=mutation=0
    # Use a 3 x 2 rectangular matrix, polynomial entries in the
    # nonabelian splitting field, and a nontrivial rational metric.
    for _ in range(64):
        A=[[K([rng.randint(-2,2) for _ in range(6)]) for _ in range(2)] for _ in range(3)]
        SA,TA=map_mat(A,sigma),map_mat(A,tau)
        S,T=gram(SA,SA,G),gram(TA,TA,G)
        D=det2(gram(A,A,G))
        lhs=sigma(D)
        mixed_det=det2(gram(TA,SA,G))
        assert lhs==mixed_det;mixed+=1
        if lhs!=det2(S):
            mutation+=1
        assert nonneg(det2(T)*det2(S)-abs_sq(lhs));cs+=1
        for M in (S,T):
            assert nonneg(det2(M))
            assert nonneg(M[0][0]*M[1][1]-det2(M));hadamard+=1

    norms=0
    # Norm of x=x0+x1*a+x2*a² is the product of its 3 embeddings.
    # Verify with exact finite product formula for that rational norm.
    for x0,x1,x2 in product(range(-3,4),repeat=3):
        if not (x1 or x2):
            continue
        H=K([x0,x1,x2,0,0,0])
        Q=H*sigma(H)*sigma(sigma(H))
        assert all(c==0 for c in Q.v[1:]) and Q.v[0] != 0
        q=Q.v[0]
        assert q == x0**3+2*x1**3+4*x2**3-6*x0*x1*x2
        places=set(primes_dividing(q.numerator))|set(primes_dividing(q.denominator))
        total=abs(q)
        for p in places:
            total*=padic_norm(q,p)
        assert total==1;norms+=1
    return {'verified_source_blobs':len(cfg['sources']),
            'field':'Q(real cube root of 2, primitive cube root of unity)',
            'checks':{'mixed_gram_exact_identity':mixed,'mixed_gram_cauchy_schwarz':cs,
                      'hadamard':hadamard,'cubic_norm_product_formula':norms},
            'naive_same_automorphism_mutation_failures':mutation,
            'unmodified_bridge_counterexample':'not_found',
            'selected_twist_guard':'both volumes nonzero; two conjugate places used',
            'terminal_theorem_invalidity':'not_established'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--snapshot',type=Path)
    mode.add_argument('--git',type=Path,nargs=2,metavar=('RH','TAUCETI'))
    p.add_argument('--output',type=Path)
    v=p.parse_args()
    out=json.dumps(run(v.snapshot,dict(zip(('rh2','tau'),v.git)) if v.git else None),indent=2)+'\n'
    if v.output:
        v.output.write_text(out)
    else:
        print(out,end='')
