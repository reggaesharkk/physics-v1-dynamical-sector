"""Robustness margins of a width-box certificate, read from its ledgers
(box_<tag>/chart_ledger.json, floquet.json, assembly.json).  Report only: the
acceptance decisions are made by wassemble.py and wfloquet.py; this script
states by how much each strict inequality they check holds.
Usage: BOX_TAG=B3 python margins_w.py  -> box_<tag>/margins.json
"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from flint import arb
TAG = os.environ.get('BOX_TAG', 'B1')
D = os.path.join(HERE, 'box_' + TAG)
L = json.load(open(os.path.join(D, 'chart_ledger.json')))['leaves']
F = json.load(open(os.path.join(D, 'floquet.json')))
A = json.load(open(os.path.join(D, 'assembly.json')))
run_hi = Fr(A['run'][1])
klo, ktop = (Fr(x) for x in A['kappa'])


def lst(v):
    return v if isinstance(v, list) else eval(v, {})


def b(rec, key, i):
    return float(lst(rec[key])[i])


run = [r for r in L if Fr(r['d1']) <= run_hi]
by = lambda s: [r for r in run if r['status'] == s]
hopf = by('CONCAVE0')[0]
out_g = [arb(lst(r['K'])[2]).lower() for r in L if r['status'] == 'OUTSIDE']
m = dict(box=A['box'], kappa_slab=A['kappa'],
         dec_slope_max=max(b(r, 'h1_cell_bounds', 1) for r in by('DEC')),
         concave_h2_max=max(b(r, 'h2_cell_bounds', 1) for r in by('CONCAVE')) if by('CONCAVE') else None,
         inc_slope_min=min(b(r, 'h1_cell_bounds', 0) for r in by('INC')),
         convex_h2_min=min(b(r, 'h2_cell_bounds', 0) for r in by('CONVEX')),
         convex_cells=len(by('CONVEX')),
         hopf_cell_h2=[b(hopf, 'h2_cell_bounds', 0), b(hopf, 'h2_cell_bounds', 1)],
         run_end_gain_minus_K_TOP=A['run_end_gain_lower'] - float(ktop),
         fold_minus_K_LO=float(Fr(A['kappa_F'][0]) - klo),
         detB_min=min(float(arb(r['detB']).lower()) for r in run if 'detB' in r),
         floquet_tr_min=min(float(f['tr_lower']) for f in F),
         floquet_det_max=max(float(f['det_upper']) for f in F),
         outside_gain_min=float(min(out_g)) if out_g else None,
         outside_gain_minus_K_TOP=float(min(out_g)) - float(ktop) if out_g else None)
# The same strict inequalities as the exact assembly re-derives them from the
# outward-rounded records (wassemble.chart_slope): the acceptance bounds.  The
# cell-procedure bounds above are Arb enclosures over each cell, replayed
# exactly by verify_w.py, and slightly stronger (FAILED.md W20).
import wassemble as WA
cs = {r['d0']: WA.chart_slope(r) for r in run if r['status'] in ('DEC', 'INC', 'CONVEX', 'CONCAVE')}


def acc(s, i, f):
    v = [cs[r['d0']][i] for r in by(s)]
    return float(f(v)) if v else None
m.update(assembly_dec_slope_max=acc('DEC', 1, max), assembly_concave_h2_max=acc('CONCAVE', 6, max),
         assembly_inc_slope_min=acc('INC', 0, min), assembly_convex_h2_min=acc('CONVEX', 5, min))
json.dump(m, open(os.path.join(D, 'margins.json'), 'w'), indent=1)
print(json.dumps(m, indent=1))
