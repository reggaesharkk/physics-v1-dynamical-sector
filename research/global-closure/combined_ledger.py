"""Combined exact coverage ledger of the lower section ray R = {x = 1/2, y < p_y, z > 1}
at E = 43/100, e = 5292434/10^6 (Theorem E of EXTERIOR.md).

Sources (all exact rationals, contiguity checked here in Fraction arithmetic):
  [0, Y_L)              Lemma K' (kbox.py): A has no point with y < Y_L
  [Y_L, Y_B)            Theorem D, exterior_ledger.json (374 strips)
  [Y_B, y_a - W)        Theorem B, exclusion_outer_ledger.json (1534 cells)
  [y_a - W, y_a + W]    cycle neighbourhood of C_a (two-sided Krawczyk certificate)
  (y_a + W, y_s - W)    Theorem A, zones A+, S- of exclusion_ledger.json
  [y_s - W, y_s + W]    cycle neighbourhood of C_s
  (y_s + W, 8 - d0)     Theorem A, zones S+, P-
  [8 - d0, p_y)         Lyapunov ball (lyapunov_ball.py), p_y in [8, 8 + 1e-14]
Overlay (independent cross-check, not needed for coverage): NEON-01 exclusion,
exact union [7, 7.951] u [7.962, 7.974] u [7.989, 7.993] (binary64 endpoints).

Endpoint conventions: the exterior strips and exclusion cells are closed
intervals; adjacent intervals share their endpoints.  Writes
combined_coverage_ledger.json and prints COMBINED_LEDGER_PASS."""
import json, os, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))


def fail(m):
    print('REJECT:', m)
    sys.exit(1)


def build():
    import kbox
    ext = json.load(open(os.path.join(HERE, 'exterior_ledger.json')))
    out = json.load(open(os.path.join(HERE, 'exclusion_outer_ledger.json')))
    inn = json.load(open(os.path.join(HERE, 'exclusion_ledger.json')))
    if F(ext['Y_L']) != kbox.KBOX['yl']:
        fail('Y_L differs from Lemma K\'')
    rows = []

    def add(y0, y1, cls, evidence, cells, status='EXCLUDED'):
        rows.append(dict(y0=F(y0), y1=F(y1), classification=cls, evidence=evidence, cells=cells, status=status))

    add(0, ext['Y_L'], 'outside the a-priori attractor box', "Lemma K' (kbox.py)", 1)
    if not all(r['status'] == 'EXCLUDED' for r in ext['leaves']):
        fail('exterior strip not excluded')
    add(ext['Y_L'], ext['Y_B'], 'excluded (order fences + first-return ribbon)', 'Theorem D, exterior_ledger.json', len(ext['leaves']))
    W = F(out['W_CYC'])
    if not (out['accepted'] and not out['unresolved'] and inn['accepted'] and not inn['unresolved']):
        fail('Stage I ledgers not accepted')
    add(out['y0'], out['y1'], 'excluded (comparison strips + mean-value test)', 'Theorem B, exclusion_outer_ledger.json', out['cells'])
    za = inn['zones']
    ya_lo, ya_hi = F(out['y1']), F(za['A+']['y0'])
    if ya_hi - ya_lo != 2 * W:
        fail('attracting cycle cell width')
    add(ya_lo, ya_hi, 'certified periodic-orbit neighbourhood: C_a only', 'two-sided Krawczyk certificate (exclusion_outer_ledger.json cycle_cell, exclusion_ledger.json entry A+)', 1, 'CYCLE C_a')
    add(za['A+']['y0'], za['A+']['y1'], 'excluded', 'Theorem A, zone A+', za['A+']['cells'])
    add(za['S-']['y0'], za['S-']['y1'], 'excluded', 'Theorem A, zone S-', za['S-']['cells'])
    if F(za['S+']['y0']) - F(za['S-']['y1']) != 2 * W:
        fail('saddle cycle cell width')
    add(za['S-']['y1'], za['S+']['y0'], 'certified periodic-orbit neighbourhood: C_s only', 'two-sided Krawczyk certificate (exclusion_ledger.json entries S-, S+)', 1, 'CYCLE C_s')
    add(za['S+']['y0'], za['S+']['y1'], 'excluded', 'Theorem A, zone S+', za['S+']['cells'])
    add(za['P-']['y0'], za['P-']['y1'], 'excluded', 'Theorem A, zone P-', za['P-']['cells'])
    add(za['P-']['y1'], 8, 'certified equilibrium neighbourhood (no periodic orbit)', 'Lyapunov ball r = 3e-8 (lyapunov_ball.py)', 1, 'SINK')
    for a, b in zip(rows, rows[1:]):
        if a['y1'] != b['y0']:
            fail('gap or overlap between %s and %s' % (a['evidence'], b['evidence']))
    for r in rows:
        if not r['y0'] < r['y1']:
            fail('empty interval %s' % r['evidence'])
    # the Lyapunov row ends at 8 <= p_y; the remainder [8, p_y) is inside the same ball (p_y - 8 <= 1e-14)
    return rows


if __name__ == '__main__':
    rows = build()
    neon = [(7.0, 7.951), (7.962, 7.974), (7.989, 7.993)]
    doc = dict(gain='5292434/1000000', E='43/100', section='R = {x = 1/2, y < p_y, z > 1}, p_y in [8, 8 + 1e-14]',
               rows=[dict(r, y0=str(r['y0']), y1=str(r['y1'])) for r in rows],
               last_row_note='[8, p_y) lies in the Lyapunov ball as well (p_y - 8 <= 1e-14 < 3e-8)',
               neon01_overlay=[[repr(a), repr(b)] for a, b in neon],
               periodic_orbits_on_R=['C_a', 'C_s'], unresolved=[])
    json.dump(doc, open(os.path.join(HERE, 'combined_coverage_ledger.json'), 'w'), indent=1)
    for r in rows:
        print('%-22.15f %-22.15f %-10s %6d  %s' % (float(r['y0']), float(r['y1']), r['status'], r['cells'], r['evidence']))
    print('total cells/strips %d; unresolved 0' % sum(r['cells'] for r in rows))
    print('COMBINED_LEDGER_PASS')
