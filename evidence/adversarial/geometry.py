"""Recheck the old receipts, then compare a polarized pairing against the actual projection."""
from pathlib import Path
from itertools import product
import subprocess
import sys

if not __debug__:
    raise RuntimeError("assertions required")
here=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(here))
from rh_intersection_witness import intersection

root=Path(sys.argv[1])
for name in ['geometry','intersection','placeholder']:
    out=subprocess.check_output([sys.executable,here/f'rh_{name}_witness.py','--snapshot',root])
    suffix=name+'s' if name=='placeholder' else name
    assert out==(here/f'evidence/verification/rh-original-{suffix}-receipt.json').read_bytes()
p=root/'src/Development/AbelianVarietyTheory'
q=p/'Proofs/IwasawaDecomposition'
for path,n,key in [
    (p/'Definitions/AutomorphicMembership/OverIx',19,'fun _ _ _ => True'),
    (p/'Definitions/AutomorphicMembership/NotGeoClFalse',22,'| base'),
    (q/'PublishedInputsImplyConclusion',49,'geoCl_of o.geo, o.lam'),
    (q/'DivisionGeometryScalarsTransferSetDivision',106,'GeoCl.step'),
    (q/'DivisionGeometryScalarsTransferSetDivision',107,'lamAre_copy'),
    (q/'TupPinsOfMuIsW',209,'trivial, lamAre_heq')]:
    assert key in path.with_suffix('.lean').read_text().splitlines()[n-1],path

def mixed(*args):
    xy=[(a-b,b-c) for a,b,c in args]
    return sum(xy[i][0]*xy[j][1]*(xy[3-i-j][0]+xy[3-i-j][1])
               for i in range(3) for j in range(3) if i!=j)//2
# For separate integral formula omit the division by two and choose
# the exceptional coordinate supplying y in xxy or x in xyy.
def polar(*args):
    v=[(a-b,b-c) for a,b,c in args]
    return sum(v[i][1-j]*v[(i+1)%3][j]*v[(i+2)%3][j] for i in range(3) for j in (0,1))

for d in product(range(-3,4),repeat=3):
    assert intersection(3,(d,d,d))==polar(d,d,d)
diff=0
for args in product(list(product(range(-1,2),repeat=3)),repeat=3):
    assert polar(*args)==mixed(*args)
    diff+=polar(*args)!=intersection(3,args)
assert diff>0
d=(2,1,0)
assert intersection(3,(d,d,tuple(-a for a in d)))==6
assert polar(d,d,tuple(-a for a in d))==-6
print('3 old receipts identical. All 343 diagonals agree. Mixed disagreements', diff, 'of',27**3)
