"""Point data of the reduced bifurcation function at s = 0 (BAUTIN.md, Section 8).

1. The direct Bautin bracket: K'(0; E_y, a) < 0 < K'(0; E_y, b) for every
   E_y in [2/5, 23/50], with [a, b] = E_B^l bracket (bautin_locate.json)
   widened by PAD on each side.  With K_sE > 0 on {0} x N (s-chart cells) the
   zero E_B^K(E_y) of K'(0; E_y, .) is unique in N and lies in (a, b).
2. Jets at the Bautin point: K_s, K_ss, K_sE over s = 0 and E_z in [a, b]
   (C^2 data of the s-chart on the point Krawczyk box), and the constants
     C_sep = K_sE^2 / (2 K_ss)   (fold-Hopf separation, kappa_H - kappa_F ~ C_sep (E_B - E_z)^2),
     C_amp = K_sE / K_ss         (fold amplitude, s_F ~ C_amp (E_B - E_z)).
3. The identity K_ss(0, E_B) = -2 l2 c^2 (dRe lambda/dkappa) / omega with
   c = K_sE / (-dl1/dE_z), an exact consequence of the Hopf normal form
   (see BAUTIN.md), compared with the closed-form l1, l2 of bautin_locate.py
   at the same point: a consistency check between two independent methods.
Output: box_BA/bpoint.json (the Krawczyk boxes are recorded exactly, the
images outward; `python bpoint.py verify` recomputes and compares).
"""
import json, os, sys, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schart as SC                       # noqa: E402
import bexact as X                        # noqa: E402
import bautin_locate as BL                # noqa: E402
from flint import arb                     # noqa: E402

PAD = Fr(1, 10**9)
G0 = [0.43269168, -1.583906, 0.637930, 8.00955099, -3.105457, 5.192307692307692]


def point_jets(E0, E1):
    """K', K'', K_sE at s = 0 over E_z in [E0, E1] (E_y over its ball)."""
    sb = SC.qb(0)
    Eb = SC.hull(E0, E1)
    yc = SC.newton(0.0, float((E0 + E1) / 2), G0)
    Y, Kb, A1, Rs1, RE1 = SC.point_krawczyk(sb, Eb, yc)
    V2, J2, H2 = SC.capd(2, Kb, sb, Eb)
    A = SC.jac_y(J2)
    ys, yE, Kss, KsE = SC.implicit_derivatives(A, SC.col(J2, 6), SC.col(J2, 7), H2)
    return dict(Y=Y, Kb=Kb, Ks=ys[5], Kss=Kss, KsE=KsE, ys=ys, yE=yE)


def main():
    t0 = time.time()
    loc = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    lo, hi = Fr(loc['bracket']['E_lo']), Fr(loc['bracket']['E_hi'])
    a, b = lo - PAD, hi + PAD
    out = dict(E_B_l=[str(lo), str(hi)], a=str(a), b=str(b), pad=str(PAD))
    Pa = point_jets(a, a)
    Pb = point_jets(b, b)
    out['Kp_at_a'] = X.outward(Pa['Ks'])
    out['Kp_at_b'] = X.outward(Pb['Ks'])
    out['kappa_at_a'] = X.outward(Pa['Kb'][5])
    out['kappa_at_b'] = X.outward(Pb['Kb'][5])
    # the zeros at (0, a) and (0, b): Krawczyk boxes (exact) and their images
    # (outward); the assembly checks the images lie in the first s-cell box of
    # the column containing a and b, so that K'(0; a), K'(0; b) belong to the
    # column's zero curve
    out['Y_a'] = [X.exact(x) for x in Pa['Y']]
    out['Y_b'] = [X.exact(x) for x in Pb['Y']]
    out['K_box_a'] = [X.outward(x) for x in Pa['Kb']]
    out['K_box_b'] = [X.outward(x) for x in Pb['Kb']]
    ok1 = bool(Pa['Ks'] < 0 and Pb['Ks'] > 0)
    out['bracket_ok'] = ok1
    P = point_jets(a, b)
    Kss, KsE, Ks = P['Kss'], P['KsE'], P['Ks']
    out.update(Ks=X.outward(Ks), Kss=X.outward(Kss), KsE=X.outward(KsE),
               kappa=X.outward(P['Kb'][5]), Tb=X.outward(P['Kb'][3]), gamma=X.outward(P['Kb'][0]),
               Y_ab=[X.exact(x) for x in P['Y']], K_box_ab=[X.outward(x) for x in P['Kb']])
    Csep = KsE * KsE / (2 * Kss)
    Camp = KsE / Kss
    out.update(C_sep=X.outward(Csep), C_amp=X.outward(Camp))
    # normal-form side at E_z in [a, b] (closed form of bautin_locate, E_y ball)
    co = BL.coefficients(BL.ball(*BL.EY), BL.ball(a, b))
    c = KsE / (-co['dl1'])
    rhs = -2 * co['l2'] * c * c * co['cross'] / co['omega']
    out['normal_form'] = dict(l1=X.outward(co['l1']), dl1=X.outward(co['dl1']), l2=X.outward(co['l2']),
                              cross=X.outward(co['cross']), omega=X.outward(co['omega']),
                              c=X.outward(c), Kss_predicted=X.outward(rhs),
                              overlap=bool(rhs.overlaps(Kss)),
                              relative_difference_bound=X.outward(abs(rhs - Kss) / Kss))
    # the classical fold-Hopf constant (omega/alpha') l1'^2/(4|l2|), from the normal form alone
    nf_sep = co['omega'] / co['cross'] * co['dl1'] * co['dl1'] / (4 * abs(co['l2']))
    out['normal_form']['C_sep_normal_form'] = X.outward(nf_sep)
    out['normal_form']['C_sep_overlap'] = bool(nf_sep.overlaps(Csep))
    out['sec'] = round(time.time() - t0, 1)
    out['show'] = dict(Kp_a=SC.bounds(Pa['Ks']), Kp_b=SC.bounds(Pb['Ks']), Kss=SC.bounds(Kss),
                       KsE=SC.bounds(KsE), C_sep=SC.bounds(Csep), C_amp=SC.bounds(Camp),
                       Kss_nf=SC.bounds(rhs), C_sep_nf=SC.bounds(nf_sep))
    return out, P


if __name__ == '__main__':
    out, P = main()
    print(json.dumps(out['show'], indent=1), out['bracket_ok'], out['sec'])
    path = os.path.join(HERE, 'box_BA', 'bpoint.json')
    if len(sys.argv) > 1 and sys.argv[1] == 'verify':
        rec = json.load(open(path))
        bad = [k for k in out if k not in ('sec',) and rec.get(k) != json.loads(json.dumps(out[k]))]
        print('BPOINT_REPLAY_ACCEPTED' if not bad and out['bracket_ok'] else 'BPOINT_REPLAY_REJECTED %s' % bad)
        if bad or not out['bracket_ok']:
            raise SystemExit(1)
    else:
        json.dump(out, open(path, 'w'), indent=1)
        print('BPOINT_PASS' if out['bracket_ok'] and out['normal_form']['overlap'] else 'BPOINT_FAIL')
