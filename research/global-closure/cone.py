"""Backward-comparison localisation of attractor points on x = 1/2.

Lemma (piecewise-linear comparison curves).  Let a be a point of the global
attractor A on x = 1/2 and gamma(s) = a + (0, sgn*s, zeta(s)), 0 <= s <= t, a
piecewise-linear curve with tangent v_j = (0, sgn, sgn*m_j) on piece j.  Suppose
for every piece there is tau_j <= tau* such that D Phi_{-tau_j}(q) v_j is
strictly negative in the competitive order (pattern (-,+,+) in (x,y,z)) for all
q on the piece (and all a in its certified box), and all backward orbits of the
pieces stay in the convex physical strip up to tau*.  Then every attractor point
q on x = 1/2 with y_q = y_a + sgn*t satisfies z_q < z_a + zeta(t).  With the
pattern (+,-,-) the conclusion is z_q > z_a + zeta(t).

Proof: strict sign persists to tau* because the reverse-time variational matrix
is strictly positive; integrating along gamma gives Phi_{-tau*}(gamma(t)) << or >>
Phi_{-tau*}(a); a weakly ordered attractor point would then be strictly ordered
with a after reverse time, contradicting unorderedness of A.
"""
import json, os, sys, time
from fractions import Fraction as Fr
import numpy as np
from multiprocessing import Pool
from rigorous_return import *
from references import CYCLES, GAIN

TAU_STEPS, TAU_END = 170, Fr(17, 5)        # tau* = 3.4, h = 1/50
EPS = {('A+', 'upper'): Fr(1, 1000), ('A+', 'lower'): Fr(2, 1000),
       ('S-', 'upper'): Fr(2, 1000), ('S-', 'lower'): Fr(1, 1000),
       ('S+', 'upper'): Fr(1, 1000), ('S+', 'lower'): Fr(2, 1000),
       ('P-', 'upper'): Fr(1, 1000), ('P-', 'lower'): Fr(1, 1000)}
PIECE = Fr(3, 100000)
MODEL = json.load(open(os.path.join(os.path.dirname(__file__) or '.', 'trace_model.json')))


def slope_model(y):
    return float(np.polyval(MODEL['slope'], y - 7.97))


def ref_box(name):
    if name == 'equilibrium':
        return Fr(8), Fr(1), arb(PY), arb(1)           # p_y bracket, z exactly 1
    c = CYCLES[name]
    from references import certify_cycle  # noqa (hulls recorded in references log)
    return Fr(c['y']), Fr(c['z']), None, None


def F2a(q):
    return arb(q.numerator) / arb(q.denominator)


# axis-aligned hulls of the certified Krawczyk parallelograms (from references.py)
# hulls of the inner Krawczyk images (they contain the unique fixed points)
HULL = {'saddle': ('2e-10', '1e-10'), 'attracting': ('3e-11', '2e-11')}


def zones():
    ys, ya = Fr(CYCLES['saddle']['y']), Fr(CYCLES['attracting']['y'])
    pad = Fr(2, 10000)
    t1 = (ys - ya) / 2 + pad
    t2 = (8 - ys) / 2 + pad
    return {
        'A+': ('attracting', +1, t1),
        'S-': ('saddle', -1, t1),
        'S+': ('saddle', +1, t2),
        'P-': ('equilibrium', -1, t2),
    }


def plan(zone):
    ref, sgn, tmax = zones()[zone]
    yr = Fr(CYCLES[ref]['y']) if ref != 'equilibrium' else Fr(8)
    n = int(-(-tmax // PIECE))
    out = []
    for bound in ('upper', 'lower'):
        zeta = Fr(0)
        for j in range(n):
            s0, s1 = j * PIECE, (j + 1) * PIECE
            ym = float(yr + sgn * (s0 + s1) / 2)
            k = Fr(int(round(slope_model(ym) * 10**12)), 10**12)
            # dz/dy on the piece
            eps = EPS[(zone, bound)]
            if (bound == 'upper') == (sgn > 0):
                m = k + eps
            else:
                m = k - eps
            out.append(dict(zone=zone, ref=ref, sgn=sgn, bound=bound, j=j, s0=str(s0), s1=str(s1),
                            m=str(m), zeta0=str(zeta)))
            zeta += sgn * m * PIECE
    return out


def run_piece(p):
    t0 = time.time()
    sgn, m = p['sgn'], Fr(p['m'])
    s0, s1, zeta0 = Fr(p['s0']), Fr(p['s1']), Fr(p['zeta0'])
    sm, hw = (s0 + s1) / 2, (s1 - s0) / 2
    zm = zeta0 + sgn * m * (sm - s0)
    if p['ref'] == 'equilibrium':
        ya = PY
        za = arb(1)
        ry, rz = arb(0), arb(0)
    else:
        c = CYCLES[p['ref']]
        ya = arb(c['y'])
        za = arb(c['z'])
        ry, rz = arb(HULL[p['ref']][0]), arb(HULL[p['ref']][1])
    cy = ya + sgn * F2a(sm) - PY          # chart offset (delta = 1)
    cz = za + F2a(zm) - 1
    c0 = [arb(0), cy.mid(), cz.mid()]
    r0 = [arb(0), arb(0, cy.rad()) + arb(0, ry), arb(0, cz.rad()) + arb(0, rz)]
    M0 = arb_mat([[0], [sgn * F2a(hw)], [sgn * F2a(m) * F2a(hw)]])
    v = col([arb(0), arb(sgn), sgn * F2a(m)])
    want = '-++' if p['bound'] == 'upper' else '+--'
    rec = dict(p)
    state = {}

    def mon(k, V, X):
        if 'sig' in state:
            return False
        w = V * v
        a = [w[i, 0] for i in range(3)]
        if want == '-++' and a[0] < 0 and a[1] > 0 and a[2] > 0:
            state['sig'] = k + 1
        if want == '+--' and a[0] > 0 and a[1] < 0 and a[2] < 0:
            state['sig'] = k + 1
        return False
    try:
        Flow(BackChart(GAIN), 20).run(c0, M0, r0, F2a(TAU_END), TAU_STEPS, monitor=mon, sections=False)
        rec['status'] = 'PASS' if 'sig' in state else 'NOSIGN'
    except ArithmeticError as ex:
        rec['status'] = 'FAIL:' + str(ex)[:60]
    rec['sign_step'] = state.get('sig')
    rec['seconds'] = round(time.time() - t0, 2)
    return rec


if __name__ == '__main__':
    zs = sys.argv[1:] or list(zones())
    outf = 'cone_results.jsonl'
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            d = json.loads(line)
            done.add((d['zone'], d['bound'], d['j']))
    todo = [p for z in zs for p in plan(z) if (p['zone'], p['bound'], p['j']) not in done]
    print('pieces to run', len(todo), flush=True)
    with Pool(4) as pool, open(outf, 'a') as f:
        for rec in pool.imap_unordered(run_piece, todo, chunksize=4):
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec['status'] != 'PASS':
                print('NOT PASS', rec['zone'], rec['bound'], rec['j'], rec['status'], flush=True)
    print('done')
