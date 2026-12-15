"""Exact consequences of NEON-02 bounds. Does not integrate the ODE."""
import ast, hashlib, json, sys
from fractions import Fraction as F
from pathlib import Path

def need(ok, where):
    if not ok:
        raise ValueError(where)

raw = Path(sys.argv[1]).read_bytes()
need(hashlib.sha256(raw).hexdigest() ==
     '59779fe338fa70166cede1652ee47d9df8f2d4202256b75b7eceac108942294f', 'ledger')
S = json.loads(raw, parse_float=lambda x: F(float(x)))['segments']
need(len(S) == 5000, 'length')
b = F('5.292434')

def center(s, y):
    return [q + v*(y-s['y_mid']) for q,v in zip(s['q0'], s['v0'], strict=True)]

for i,s in enumerate(S):
    l,m,h = (s['y_'+key] for key in ('lo','mid','hi'))
    r,k = s['rho'],s['K_hi']
    need(s['i']==i and 7<l<m<h<8 and 0<=k<r and 0<=s['L_norm']<1, i)
    need(0<=s['K_pt_hi']<r and 0<=s['L_pt']<1 and s['detB'][0]>0, i)
    for y in (l,h):
        z,t,g = center(s,y)
        need(1+r<z<2-r and 16+r<t<17-r and 5+r<g<6-r, i)
    if i:
        a=S[i-1]
        need(a['y_hi']==l, i)
        gap=max(abs(u-v) for u,v in zip(center(a,l),center(s,l)))
        need(gap+a['K_hi']<r or gap+k<a['rho'], i)
        if gap+a['K_hi']>=r: print('reverse join',i)
    if i<1641 or i>=2041:
        d=max(m-l,h-m)*max(map(abs,s['e_double_prime']))
        lo,hi=s['e_pt_prime']
        need(hi+d<0 if i<1641 else lo-d>0, i)
    else:
        need(s['e_double_prime'][0]>0, i)
for s,y in [(S[0],S[0]['y_lo']), (S[-1],S[-1]['y_hi'])]:
    need(center(s,y)[2]-s['K_hi']>b, 'end gain')
print('5000 tubes; 4999 joins; 1641 decreasing / 400 convex / 2959 increasing; ends above b')

def anchor(name, point, radii):
    y,*q=map(F,point)
    dy,*dr=map(F,radii)
    hits=[]
    for s in S:
        l,h=max(y-dy,s['y_lo']),min(y+dy,s['y_hi'])
        if l>h:
            continue
        hits.append(s['i'])
        for a in (l,h):
            need(all(abs(u-v)+d<s['rho'] for u,v,d in zip(q,center(s,a),dr)), name)
    need(hits and S[hits[0]]['y_lo']<=y-dy and S[hits[-1]]['y_hi']>=y+dy,name)
    print(name, hits)

tree=ast.parse((Path(__file__).resolve().parents[1]/'validate.py').read_text())
seeds=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
           and getattr(n.targets[0],'id',None)=='seeds')
for name,p in zip(('inner','outer'),seeds,strict=True):
    anchor(name, [*p,b], ['2e-12','2e-12','1e-10',0])
anchor('fold','7.96543831600854273 1.01489760628111537 16.03512641982357 5.29242459657590115'.split(),['1e-15']*4)
print('PASS: ledger implications only')
