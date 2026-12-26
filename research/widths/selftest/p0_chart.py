"""Self-test of the width-parameterised chart integrator at the point
E_y = E_z = 43/100 (box P0): a chart cell is recomputed with the c-range of
the S2 chain ledger record of the same cell (research/hopf/chain_ledger.json
or chain_ext_ledger.json;
the cone of the width box is not computed at P0) and its centre gain
kappa/tanh(1/E_z) is compared with the S2 centre gain e.
Usage: BOX_TAG=P0 python selftest/p0_chart.py d0 d1"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assert os.environ.get('BOX_TAG') == 'P0'
import wconfig as C
import wchart as WC
from fractions import Fraction as Fr
from flint import arb
HOPF = os.path.join(os.path.dirname(C.SRC), 'hopf')
d0, d1 = sys.argv[1], sys.argv[2]
L = [q for f in ('chain_ledger.json', 'chain_ext_ledger.json')
     for q in json.load(open(os.path.join(HOPF, f)))['leaves']]
s = [q for q in L if q['d0'] == d0 and q['d1'] == d1][0]
WC.c_bounds = lambda a, b: (Fr(s['c_bounds'][0]), Fr(s['c_bounds'][1]))
r = WC.cell(dict(d0=d0, d1=d1))
r.pop('return', None)


def ball(t):
    m = re.fullmatch(r'\[(?:(\S+) )?\+/- (\S+)\]', t.strip())
    mid = arb(m.group(1)) if m.group(1) else arb(0)
    return mid + arb(0, arb(m.group(2)).upper())


t0 = (arb(100) / arb(43)).tanh()
out = dict(cell=[d0, d1], status=[r['status'], s['status']])
if 'K_centre' in r:
    e_from_kappa = ball(r['K_centre'][2]) / t0
    e_s2 = ball(s['K_centre'][2])
    out.update(e_from_kappa=e_from_kappa.str(20, radius=True, more=True), e_s2=s['K_centre'][2],
               overlap=bool(e_from_kappa.overlaps(e_s2)),
               h1=[r['h1_cell_bounds'], s['h1_cell_bounds']], h2=[r['h2_cell_bounds'], s['h2_cell_bounds']])
    ok = out['overlap'] and r['status'] == s['status']
else:
    ok = False
out['pass'] = ok
print(json.dumps(out, indent=1))
print('W_SELFTEST_P0_PASS' if ok else 'W_SELFTEST_P0_FAIL')
