"""Machine-readable acceptance decisions for the width-box work (ACCEPTANCE.json).

A computer-assisted result is ACCEPTED only if the exact assembly passes on
the committed ledgers of its box.  CI replay status is recorded in REPORT.md,
not here.  Usage: python make_acceptance_w.py B1 [B2 ...]
(each box tag is assembled in its own interpreter: wconfig is per box).
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
from wslab import Y_STAR, chart_ext


def git(*a):
    return subprocess.run(['git', *a], cwd=HERE, capture_output=True, text=True).stdout.strip()


def assemble(tag):
    env = dict(os.environ, BOX_TAG=tag)
    env.pop('WIDTH_BOX', None)
    p = subprocess.run([sys.executable, 'wassemble.py'], cwd=HERE, env=env, capture_output=True, text=True)
    ok = p.returncode == 0 and 'W_ASSEMBLY_PASS' in p.stdout
    info = json.load(open(os.path.join(HERE, 'box_' + tag, 'assembly.json'))) if ok else dict(error=p.stderr[-400:])
    hs = json.load(open(os.path.join(HERE, 'box_' + tag, 'hopf_surface.json')))
    return ok, info, hs


def lean_file(tag):
    return 'WLedger.lean' if tag == 'B1' else 'WLedger%s.lean' % tag


def axioms_file(tag):
    return 'AxiomsW.lean' if tag == 'B1' else 'AxiomsW%s.lean' % tag


def box_results(tag, ok, info, hs):
    CA = 'COMPUTER-ASSISTED CERTIFIED'
    dec = 'ACCEPTED' if ok else 'NOT ACCEPTED'
    B = info.get('box', {})
    box = 'E_y in [%s, %s], E_z in [%s, %s]' % (*B.get('E_y', ['?', '?']), *B.get('E_z', ['?', '?']))
    sl = info.get('kappa', ['?', '?'])
    return [
        dict(id='HOPF-SURFACE-' + tag, classification='PROVED (Lemma H-kappa) with certified bounds',
             statement='Over %s: kappa_H(E_y) in %s, independent of E_z; e_H in %s; d e_H/d E_z in %s; '
                       '|d kappa_H/d E_y| <= %s' % (box, hs['kappa_H'], hs['e_H'], hs['de_H_dEz'],
                                                   hs['dkappa_H_dEy_abs_upper']),
             evidence=['hopf_surface.py', 'box_%s/hopf_surface.json' % tag, 'WIDTHS.md#2'], decision='ACCEPTED'),
        dict(id='LEM-K-MONO-W-' + tag, classification='PROVED with certified signs',
             statement='The absorbing box computed at kappa = %s over %s contains the global attractor for every '
                       'kappa in (0, %s] and every width in the box' % (sl[1], box, sl[1]),
             evidence=['kbox.py', 'wconfig.py', 'WIDTHS.md#3'], decision=dec),
        dict(id='EXT-' + tag, classification=CA,
             statement='No periodic orbit with kappa in [%s, %s] and widths in the box meets the lower ray at '
                       'y in [Y_L, Y_B] (%s strips)' % (sl[0], sl[1], info.get('exterior')),
             evidence=['wexterior.py', 'wext.py', 'box_%s/exterior_ledger.json' % tag], decision=dec),
        dict(id='CELLS-' + tag, classification=CA,
             statement='No periodic orbit with kappa in the slab and widths in the box meets the lower ray at '
                       'y in [Y_B, Y_STAR_W], Y_STAR_W = Y_STAR - %s = %s (%s cells, labels %s)'
                       % ('2/100' if chart_ext(tag) == Fr(2, 100) else chart_ext(tag),
                          float(Y_STAR - chart_ext(tag)), info.get('cells'), info.get('cell_labels')),
             evidence=['wcells.py', 'wext.py', 'box_%s/cells_ledger.json' % tag], decision=dec),
        dict(id='CONE-' + tag, classification=CA,
             statement='Zone P- comparison pieces certified on each kappa sub-slab for every width in the box '
                       '(knots %s)' % info.get('cone_knots'),
             evidence=['wcone.py', 'box_%s/cone_part*.jsonl' % tag], decision=dec),
        dict(id='CHART-' + tag, classification=CA,
             statement="On delta in [0, D_EXT] the blow-up chart has, for every delta and every width in the box, "
                       "exactly one zero (c, T, kappa) in the certified box of its cell or none; the cells meeting "
                       "the slab form one joined run %s from delta = 0 with label word %s (CONCAVE0 CONCAVE* DEC* "
                       "CONVEX+ INC+); all other unique cells have gain enclosures missing the slab"
                       % (info.get('run'), info.get('run_word')),
             evidence=['wchart.py', 'c2eps.py', 'rr4.py', 'box_%s/chart_ledger.json' % tag,
                       'box_%s/chart_results.jsonl' % tag], decision=dec),
        dict(id='JOINS-' + tag, classification=CA,
             statement='At each common end of consecutive unique chart cells an exact rational box containing both '
                       'end enclosures holds exactly one zero for every width in the box',
             evidence=['wjoins.py', 'box_%s/joins.json' % tag], decision=dec),
        dict(id='FLOQ-' + tag, classification=CA,
             statement='tr DP > 0 and det DP < 1 on the physical box of every CONVEX and INC chart cell, uniformly '
                       'over the slab and the box',
             evidence=['wfloquet.py', 'box_%s/floquet.json' % tag], decision=dec),
        dict(id='FOLD-SURFACE-' + tag, classification=CA,
             statement='For every width in the box the chart gain h has exactly one critical point delta_F in %s, '
                       'a strict minimum with h\'\' > 0; kappa_F(E) = h(delta_F) lies in %s; '
                       'd kappa_F/d E_z in %s (envelope theorem)'
                       % (info.get('fold_scale'), info.get('kappa_F'), info.get('dkappaF_dEz')),
             evidence=['wassemble.py', 'WIDTHS.md#6', 'box_%s/assembly.json' % tag], decision=dec),
        dict(id='SEPARATION-' + tag, classification=CA,
             statement='kappa_H(E_y) - kappa_F(E_y, E_z) in [%s, %s] over the box (lower bound strictly positive)'
                       % tuple(info.get('sep_kappa_float', ['?', '?'])),
             evidence=['wassemble.py', 'box_%s/assembly.json' % tag],
             decision=dec if ok and float(info.get('sep_kappa_float', [0])[0]) > 0 else 'NOT ACCEPTED'),
        dict(id='THM-W-' + tag, classification=CA,
             statement='For every (E_y, E_z) in %s and kappa = e tanh(1/E_z) in [%s, %s]: unique equilibrium '
                       '(hyperbolic sink for kappa < kappa_H, saddle-focus above); no nonconstant periodic orbit '
                       'for kappa < kappa_F(E); exactly one (saddle-node cycle) at kappa_F; exactly two (attracting '
                       'and saddle, hyperbolic) for kappa_F < kappa < kappa_H; exactly one (attracting, hyperbolic) '
                       'for kappa_H <= kappa <= %s; all cycles on one joined chart curve from the Hopf point'
                       % (box, sl[0], sl[1], sl[1]),
             evidence=['REPORT.md', 'WIDTHS.md#7', 'wassemble.py'], decision=dec),
        dict(id='LEAN-' + tag, classification='KERNEL-VERIFIED',
             statement='Bookkeeping only: the ray ledger tiles [Y_L, Y_STAR_W] with every cell excluded or with '
                       'exported gain bounds missing the slab; the chart ledger tiles [0, D_EXT], starts with the '
                       'Hopf cell at 0, has tag word 1+ 2+ 3+ (0|4)*, its tag-4 cells have exported gain bounds '
                       'missing the slab, and it reaches the ray ledger',
             evidence=['formal/gen_ledger_w.py', 'formal/' + lean_file(tag), 'formal/' + axioms_file(tag)],
             decision='ACCEPTED (subject to the CI Lean job)'
             if os.path.exists(os.path.join(HERE, 'formal', lean_file(tag))) else 'NOT EXECUTED'),
    ]


def main():
    tags = sys.argv[1:] or ['B1']
    res, assemblies = [], {}
    for t in tags:
        ok, info, hs = assemble(t)
        assemblies[t] = dict(pass_=ok, info=info)
        res += box_results(t, ok, info, hs)
    ey = os.path.join(HERE, 'box_EY43', 'ey_fold.json')
    if os.path.exists(ey):
        E = json.load(open(ey))
        res.append(dict(id='FOLD-EY-SENSITIVITY', classification='COMPUTER-ASSISTED CERTIFIED',
                        statement='For all E_y in [2/5, 23/50] at E_z = 43/100: kappa_F in %s, so its oscillation in '
                                  'E_y is at most %.3e; the enclosure contains f tanh(100/43) of Theorem S: %s'
                                  % (E['kappa_F_float'], E['oscillation_in_Ey_upper'], E['consistent_with_theorem_S']),
                        evidence=['ey_fold.py', 'box_EY43/ey_fold.json', 'box_EY43/ey_fold_results.jsonl'],
                        decision='ACCEPTED' if E['consistent_with_theorem_S'] else 'NOT ACCEPTED'))
    for t in tags:
        dp = os.path.join(HERE, 'box_' + t, 'derived.json')
        if os.path.exists(dp) and assemblies[t]['pass_']:
            Dd = json.load(open(dp))
            res.append(dict(id='DERIVED-E-' + t, classification='COMPUTER-ASSISTED CERTIFIED',
                            statement='In the gain e: e_H - e_F in %s; d e_F/d E_z in %s; d e_H/d E_z in %s; '
                                      'd(e_H - e_F)/d E_z in %s' % (Dd['sep_e'], Dd['de_F_dEz'], Dd['de_H_dEz'],
                                                                     Dd['dsep_e_dEz']),
                            evidence=['derived_w.py', 'box_%s/derived.json' % t], decision='ACCEPTED'))
    covered = None
    for ut in (('B2', 'B3'), ('B2', 'B3', 'B4'), ('B8', 'B2', 'B3', 'B4'), ('B9', 'B8', 'B2', 'B3', 'B4'),
               ('B10', 'B9', 'B8', 'B2', 'B3', 'B4'), ('B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13'),
               ('B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20', 'B21'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20', 'B21', 'B22'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20', 'B21', 'B22', 'B23'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20', 'B21', 'B22', 'B23', 'B24'),
               ('B12', 'B11', 'B10', 'B9', 'B8', 'B2', 'B3', 'B4', 'B13', 'B14', 'B15', 'B16', 'B17', 'B18', 'B19', 'B20', 'B21', 'B22', 'B23', 'B24', 'B25')):
        name = '_'.join(ut)
        up = os.path.join(HERE, 'union', 'union_%s.json' % name)
        if not (os.path.exists(up) and all(assemblies.get(t, {}).get('pass_') for t in ut)):
            continue
        import wunion
        Uu = wunion.compose(list(ut))
        same = Uu == json.load(open(up))
        faces = '; '.join('E_z = %s (fold value there in %s)' % (f['E_z'], f['kappa_F_at_face_float'])
                          for f in Uu['faces'])
        names = ['W' + t[1:] for t in ut]
        thms = ', '.join(names[:-1]) + ' and ' + names[-1]
        res.append(dict(id='COR-W-UNION-' + '-'.join(ut), classification='COMPUTER-ASSISTED CERTIFIED',
                        statement='Over %s = [2/5, 23/50] x [%s, %s]: the classification of Theorems %s '
                                  'holds for each width over the slab of its box; one fold surface, C^1 across the '
                                  'face%s %s; kappa_F in %s; kappa_H - kappa_F in %s; e_H - e_F in %s'
                                  % (' u '.join(ut), Uu['E_z'][0], Uu['E_z'][1], thms,
                                     's' if len(Uu['faces']) > 1 else '', faces, Uu['kappa_F_float'],
                                     Uu['sep_kappa_float'], Uu['sep_e']),
                        evidence=['wunion.py', 'union/union_%s.json' % name, 'negative_tests_union.py',
                                  'union/negative_tests_%s.log' % name, 'WIDTHS.md#7c'],
                        decision='ACCEPTED' if same else 'NOT ACCEPTED (union file differs from recomputation)'))
        if same:
            covered = (ut, Uu['E_z'])
    res += [
        dict(id='SURVEY-W', classification='NUMERICALLY SUPPORTED',
             statement='Floating-point fold survey over [2/5, 23/50] x [429/1000, 431/1000]: fold below the Hopf '
                       'surface at every sampled width; kappa_H - kappa_F ~ 14.09 (E_B - E_z)^2, E_B ~ 0.4311067',
             evidence=['survey/fold_survey.py', 'survey/fold_survey.json', 'WIDTHS.md#9'], decision='NO PROOF WEIGHT'),
        dict(id='KAPPA-REDUCTION', classification='PROVED',
             statement='e tanh(z/E_z) = kappa rho(z), rho(1) = 1, kappa = e tanh(1/E_z); at fixed widths e -> kappa is '
                       'an increasing linear bijection, so cycle counts in e and kappa coincide',
             evidence=['WIDTHS.md#1'], decision='ACCEPTED'),
        dict(id='COR-S2-ROUNDING', classification='AUDIT NOTE',
             statement='research/hopf/assemble_s2.py compares 12-digit decimals of interval endpoints (h2_cell_bounds, '
                       'tr_lower, det_upper) without outward widening; margins exceed the rounding error by more than '
                       'ten orders of magnitude, so no S2 conclusion changes; the width assembly widens them',
             evidence=['AUDIT.md'], decision='NO CHANGE TO S2 CLAIMS'),
        (dict(id='BOX-W-FULL', classification='COMPUTER-ASSISTED CERTIFIED',
              statement='Cycle count over the full Proposition W box [2/5, 23/50] x [429/1000, 431/1000], for every '
                        'width over the kappa-slab [K_LO(E_z), 1622597/312500] of its box: certified by the exact union '
                        'of %s (union/%s)' % (' u '.join(covered[0]), 'union_' + '_'.join(covered[0]) + '.json'),
              evidence=['REPORT.md', 'WIDTHS.md', 'union/union_' + '_'.join(covered[0]) + '.json'],
              decision='ACCEPTED')
         if covered and Fr(covered[1][0]) <= Fr(429, 1000) and Fr(covered[1][1]) >= Fr(431, 1000) else
         dict(id='BOX-W-FULL', classification='OPEN',
             statement='Cycle count over the full Proposition W box [2/5, 23/50] x [429/1000, 431/1000]; ' +
                       ('certified on [2/5, 23/50] x [%s, %s] (%s); open for E_z in %s'
                        % (covered[1][0], covered[1][1], ' u '.join(covered[0]),
                           ' and '.join(p for p, nonempty in (
                               ('[429/1000, %s)' % covered[1][0], Fr(covered[1][0]) > Fr(429, 1000)),
                               ('(%s, 431/1000]' % covered[1][1], Fr(covered[1][1]) < Fr(431, 1000))) if nonempty)
                           or 'no part of the box')
                        if covered else 'open'),
             evidence=['REPORT.md'], decision='OPEN')),
        dict(id='NF-REMAINDER', classification='NOT EXECUTED',
             statement='Rigorous remainder bound for the truncated normal-form fold prediction',
             evidence=['REPORT.md'], decision='NOT EXECUTED'),
        dict(id='GAINS-OUTSIDE-SLAB', classification='OPEN',
             statement='Classification for kappa outside the slab of each box', evidence=['REPORT.md'], decision='OPEN'),
        dict(id='WIDTHS-OUTSIDE-W', classification='OPEN',
             statement='Classification for widths outside [2/5, 23/50] x [429/1000, %s], in particular '
                       'E_z in (%s, E_B] up to the Bautin width E_B ~ 0.4311067, where the chart method ends'
                       % ((covered[1][1],) * 2 if covered and Fr(covered[1][1]) > Fr(431, 1000) else ('431/1000',) * 2),
             evidence=['REPORT.md', 'WIDTHS.md#9'], decision='OPEN'),
    ]
    xp = os.path.join(HERE, 'nf_ext.json')
    if os.path.exists(xp):
        import nf_box_ext
        X = json.load(open(xp))
        Xr = nf_box_ext.main(write=False)
        res.append(dict(id='PROP-W-EXT', classification='COMPUTER-ASSISTED CERTIFIED',
                        statement='Over [%s, %s] x [%s, %s]: third eigenvalue <= %s, Re lambda\'(e_H) >= %s, '
                                  'l1 >= %s > 0, l2 <= %s (Bautin sign indicator), e_H in %s: every Hopf point is '
                                  'nondegenerate and subcritical (computation of ../hopf/nf_box.py, %d E_z pieces)'
                                  % (*X['E_y'], *X['E_z'], X['third_upper_max'], X['re_lambda_prime_lower_min'],
                                     X['l1_lower_min'], X['l2_upper_max'], X['eH_range'], X['n_pieces']),
                        evidence=['nf_box_ext.py', 'nf_ext.json', 'WIDTHS.md#7zk'],
                        decision='ACCEPTED' if X['failing'] == 0 and Xr == X else
                        'NOT ACCEPTED (nf_ext.json differs from recomputation)'))
    out = dict(baseline=dict(parent='8396f6935ff1882d2ef7d2861d5114543492d724',
                             parent_branch='research/fold-hopf-global-classification',
                             branch='research/three-parameter-bifurcation-classification',
                             head_at_generation=git('rev-parse', 'HEAD')),
               assemblies=assemblies, results=res)
    json.dump(out, open(os.path.join(HERE, 'ACCEPTANCE.json'), 'w'), indent=1)
    print('ACCEPTANCE written;', {t: a['pass_'] for t, a in assemblies.items()})


if __name__ == '__main__':
    main()
