"""Machine-readable acceptance decisions for the Bautin box (ACCEPTANCE.json).

A computer-assisted result is ACCEPTED only if the exact assembly passes on
the committed ledgers (bassemble.py, BA_ASSEMBLY_PASS) and its supporting
certificate files are present; analytical results are recorded with their
classification.  CI replay status is recorded in the pull request, not here.
Usage: python make_acceptance_b.py
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def git(*a):
    return subprocess.run(['git', *a], cwd=HERE, capture_output=True, text=True).stdout.strip()


def run(cmd, env=None):
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    return p.returncode, p.stdout


def main():
    rc, out = run([sys.executable, 'bassemble.py'], env=dict(BOX_TAG='BA'))
    ok = rc == 0 and 'BA_ASSEMBLY_PASS' in out
    A = json.load(open(os.path.join(HERE, 'box_BA', 'assembly.json')))
    L = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    U = json.load(open(os.path.join(HERE, 'union_U21_BA.json')))
    neg = open(os.path.join(HERE, 'box_BA', 'logs', 'negative_tests.log')).read()
    lean = os.path.exists(os.path.join(HERE, 'formal', 'BLedger.lean'))
    CA, PR = 'COMPUTER-ASSISTED CERTIFIED', 'PROVED'
    dec = 'ACCEPTED' if ok else 'NOT ACCEPTED'
    S, B = A['s_chart'], A['bautin']
    res = [
        dict(id='PROP-L', classification=CA,
             statement='For every E_y in [2/5, 23/50], l1(E_y, .) has exactly one zero E_B(E_y) in N = '
                       '[431041/10^6, 4312/10^4], E_B in [%s, %s]; l1 > 0 below, < 0 above; dl1/dE_z <= %s; '
                       'l2 <= %s; dRe(lambda)/dkappa >= %s; third eigenvalue <= %s'
                       % (L['bracket']['E_lo'], L['bracket']['E_hi'], L['sup_dl1'], L['sup_l2'],
                          L['inf_dRelambda_dkappa'], L['sup_third_eigenvalue']),
             evidence=['bautin_locate.py', 'bautin_locate.json', 'BAUTIN.md#3'],
             decision='ACCEPTED' if 'BAUTIN_LOCATE_PASS' in open(os.path.join(HERE, 'box_BA', 'logs',
                                                                              'bautin_locate.log')).read()
             else 'NOT ACCEPTED'),
        dict(id='PROP-M', classification=PR,
             statement="h''(0) = 2 K_s(0); at E_B the label CONCAVE0 of the delta-chart is impossible on any box "
                       "containing E_B; inflection point and fold curvature scale as (E_B - E_z)^(1/2), (E_B - E_z)",
             evidence=['BAUTIN.md#2'], decision='ACCEPTED'),
        dict(id='LEM-S', classification=PR,
             statement='The symmetric half-period residual R(y; s, E) is real-analytic in (y, s, E), including '
                       's = 0; for s > 0 its zeros with positive flight times are the periodic orbits through '
                       'W+ and W-; at s = 0 every zero has kappa = kappa_H(E_y)',
             evidence=['BAUTIN.md#4', 'capd/schart.cpp', 'schart.py'], decision='ACCEPTED'),
        dict(id='LEM-B', classification=PR, statement='Label word CONVEX+ INC+ per column => one nondegenerate '
             'minimum of K for K_s(0) < 0, K increasing for K_s(0) >= 0', evidence=['BAUTIN.md#6'],
             decision='ACCEPTED'),
        dict(id='LEM-I', classification=PR + ' (with certified inclusions I1-I5)',
             statement='The s-chart branch and the delta-chart zero curve coincide on (0, s_L]; s -> orbit is a '
                       'bijection onto the periodic orbits with gain in the slab',
             evidence=['BAUTIN.md#7', 'bassemble.py'], decision=dec),
        dict(id='GLOBAL-BA', classification=CA,
             statement='No periodic orbit with kappa in [%s, %s] and widths in BA meets the lower ray at '
                       'y <= Y_STAR_W (exterior %s strips, physical cells %s)'
                       % (A['kappa'][0], A['kappa'][1], A['global']['exterior'], A['global']['cells']),
             evidence=['run_global.sh', 'box_BA/exterior_ledger.json', 'box_BA/cells_ledger.json',
                       'box_BA/cone_part0of2.jsonl', 'box_BA/cone_part1of2.jsonl'], decision=dec),
        dict(id='DCHART-BA', classification=CA,
             statement='delta-chart over [0, D_TOP]: %s leaves (%s); DELTA_LINK = %s'
                       % (A['delta_chart']['leaves'], A['delta_chart']['labels'], A['delta_chart']['delta_link']),
             evidence=['bchart.py', 'box_BA/bchart_ledger.json'], decision=dec),
        dict(id='SCHART-BA', classification=CA,
             statement='s-chart over N x [0, %s]: %s columns, %s cells, words CONVEX+ INC+, s-joins and E-joins; '
                       "K'' in [%s, %s] on the CONVEX blocks, K_sE(0) in [%s, %s]"
                       % (S['s_top'], S['columns'], S['leaves'], *S['Kpp_convex'], *S['KsE_at_0']),
             evidence=['schart.py', 'schart_run.py', 'capd/schart.cpp', 'box_BA/schart_ledger.json',
                       'box_BA/schart_joins.jsonl', 'box_BA/schart_ejoins.jsonl'], decision=dec),
        dict(id='BPOINT', classification=CA,
             statement="K_s(0; a) < 0 < K_s(0; b) with [a, b] = [%s, %s]; K_ss(0; E_B) in %s, K_sE(0; E_B) in %s"
                       % (B['E_B_direct'][0], B['E_B_direct'][1], B['Kss'], B['KsE']),
             evidence=['bpoint.py', 'box_BA/bpoint.json'], decision=dec),
        dict(id='IDENT-EB', classification=PR + ' (classical branching formula); consistency ' + CA,
             statement='The zero of K_s(0; .) is the zero of l1: E_B^K = E_B; [E_lo, E_hi] lies in (a, b)',
             evidence=['BAUTIN.md#6'], decision=dec),
        dict(id='THEOREM-BA', classification=CA,
             statement='Over BA x [K_LO, K_TOP]: below the Bautin surface 0/1/2/1 periodic orbits below/at/between/'
                       'at-and-above the fold and Hopf surfaces, with saddle and attracting cycles; at and above it '
                       '0 for kappa <= kappa_H and one attracting cycle above; one branch; fold surface with '
                       'kappa_H - kappa_F in [%s, %s] (E_B - E_z)^2'
                       % tuple(S['sep_constant_float']),
             evidence=['BAUTIN.md#10', 'box_BA/assembly.json'], decision=dec),
        dict(id='THEOREM-L', classification=PR + '; constants ' + CA,
             statement='(kappa_H - kappa_F)/(E_B - E_z)^2 -> C_sep in %s; s_F/(E_B - E_z) -> C_amp in %s'
                       % (B['C_sep'], B['C_amp']),
             evidence=['BAUTIN.md#9', 'box_BA/bpoint.json'], decision=dec),
        dict(id='PROP-N', classification=PR + '; consistency ' + CA,
             statement='K_ss(0; E_B) = -2 l2 c^2 (dRe lambda/dkappa)/omega: the s-chart enclosure and the '
                       'closed-form value overlap (relative difference bound %s)'
                       % B['normal_form']['relative_difference_bound'],
             evidence=['BAUTIN.md#9', 'box_BA/bpoint.json'], decision=dec),
        dict(id='COROLLARY-BA-U', classification=CA,
             statement='The classification over U = [2/5, 23/50] x [429/1000, 4312/10^4] = U21 u BA; the fold '
                       'surfaces agree on the face E_z = 431041/10^6 (enclosure %s)'
                       % U['face']['kappa_F_at_face'],
             evidence=['bunion.py', 'union_U21_BA.json', 'BAUTIN.md#11'], decision=dec),
        dict(id='NEGATIVE-CONTROLS-BA', classification='VERIFICATION',
             statement='Hostile ledger corruptions and soundness probes: %s'
                       % ('all rejected' if 'BA_NEGATIVE_PASS' in neg else 'FAILED'),
             evidence=['negative_tests_b.py', 'box_BA/logs/negative_tests.log'],
             decision='ACCEPTED' if 'BA_NEGATIVE_PASS' in neg else 'NOT ACCEPTED'),
        dict(id='LEAN-BA', classification='KERNEL-VERIFIED (exact propositions only)',
             statement='Coverage, tag words and rational facts of the BA ledgers (formal/BLedger.lean); not the '
                       'validated integration, Krawczyk tests or sign tests', evidence=['formal/'],
             decision='ACCEPTED' if lean else 'NOT EXECUTED'),
        dict(id='NF-REMAINDER', classification='NOT EXECUTED',
             statement='Explicit remainder of the truncated normal form r(mu + omega l1 r^2 + omega l2 r^4): not '
                       'needed; replaced by the certified quadratic model of K in s (BAUTIN.md#9)',
             evidence=['BAUTIN.md#12'], decision='NOT EXECUTED'),
        dict(id='OPEN-BA', classification='OPEN',
             statement='Gains outside [K_LO, K_TOP]; widths outside U; basin geometry over BA; formal '
                       'verification of the continuous dynamics', evidence=['BAUTIN.md#12'], decision='OPEN'),
        dict(id='CORRECTION-EB', classification='CORRECTION',
             statement='The approximate value E_B ~ 0.4311067 quoted in research/widths (README.md, REPORT.md, '
                       'WIDTHS.md, CHRONOLOGY.md) is wrong in the seventh digit; certified: E_B in [%s, %s] '
                       '(~0.43110601)' % (L['bracket']['E_lo'], L['bracket']['E_hi']),
             evidence=['bautin_locate.json', 'REPORT.md'], decision='ACCEPTED'),
    ]
    out = dict(baseline=dict(parent='7f1460ecd69367816411b9e28aff9c8f07852b71',
                             parent_branch='research/three-parameter-bifurcation-classification',
                             branch='research/bautin-unfolding-closure', head_at_generation=git('rev-parse', 'HEAD')),
               assembly_pass=ok, results=res)
    json.dump(out, open(os.path.join(HERE, 'ACCEPTANCE.json'), 'w'), indent=1)
    print('ACCEPTANCE.json:', sum(1 for r in res if r['decision'] == 'ACCEPTED'), 'accepted of', len(res))


if __name__ == '__main__':
    main()
