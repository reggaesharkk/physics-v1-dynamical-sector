"""Exact anchor inclusion on the authenticated NEON-01 binary64 ledger."""
import hashlib, json, sys
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'global-closure/neon01'))
from check_continuation import check, X, tube
DIGEST='7e358370a43a066895b8f68cf9efcae334467c319e880957d9cb41a4a983b815'
def require(c,why):
    if not c: raise ValueError(why)

def anchor(S,name,row,radii):
    y,z,t,e=map(F,row.split())
    dy,*dr=map(F,radii.split())
    hits=[s for s in S if X(s['y_lo'])<=y+dy and X(s['y_hi'])>=y-dy]
    require(len(hits)==1,name+' segment count')
    s=hits[0]
    require(X(s['y_lo'])<y-dy<y+dy<X(s['y_hi']),name+' coverage')
    ratio=max((abs(q-p)+u)/r for a in (y-dy,y+dy)
              for (p,r),q,u in zip(tube(s,a,'rho'),(z,t,e),dr))
    require(ratio<F(1,100),name+' containment')
    print(name,s['id'],'max fraction of radius',float(ratio))
    return s['id']

def main(path):
    S=check(path)['segments']
    require(len(S)==11361,'length')
    require(hashlib.sha256(json.dumps(S,sort_keys=True).encode()).hexdigest()==DIGEST,'archive mismatch')
    for i,s in enumerate(S):
        require(s['id']==i and X(s['y_lo'])<X(s['y_mid'])<X(s['y_hi']),'grid')
        for j,(lo,hi) in enumerate(((1,2),(16,17),(5,6))):
            for a in (X(s['y_lo']),X(s['y_hi'])):
                p,r=tube(s,a,'rho')[j]
                require(lo<p-r<p+r<hi,'physical box')
    r='2e-11 2e-11 2e-9 4e-16'
    a=anchor(S,'outer430','7.95632785190423936 1.01880558704583956 16.044018211978216 5.292430',r)
    b=anchor(S,'fold','7.96543831600854273 1.01489760628111537 16.03512641982357 5.29242459657590115','1e-15 1e-15 1e-15 1e-15')
    c=anchor(S,'inner430','7.97733275302474708 1.00978346867531985 16.026219649567573 5.292430',r)
    require(0<a<b<c<len(S)-1,'ordering')
    print('BRIDGE_PASS')
if __name__=='__main__': main(sys.argv[1])
