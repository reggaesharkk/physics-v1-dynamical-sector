"""Independent acceptance check of the outer ledger (zone A-), as verify_ledger.py."""
import json, os, random, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import verify_ledger as V


def check(L, conef='cone_outer_results.jsonl'):
    import cone_outer as CO
    from references import CYCLES
    import exclusion as X
    got = {}
    for line in open(conef):
        d = json.loads(line)
        V.need(d['status'] == 'PASS', 'uncertified outer piece', d['bound'], d['j'])
        V.need((d['bound'], d['j']) not in got, 'duplicate outer piece')
        got[(d['bound'], d['j'])] = d
    plan = CO.plan()
    V.need(len(plan) == len(got), 'outer piece count')
    for p in plan:
        q = got.get((p['bound'], p['j']))
        V.need(q is not None, 'missing outer piece', p['bound'], p['j'])
        for f in ('m', 'zeta0', 's0', 's1', 'sgn', 'ref'):
            V.need(q[f] == p[f], 'outer piece differs from plan', p['bound'], p['j'], f)
    ya = Fr(CYCLES['attracting']['y'])
    V.need(L['W_CYC'] == str(X.W_CYC) and L['T_OUT'] == str(CO.T_OUT), 'outer parameters')
    V.need(Fr(L['y1']) == ya - X.W_CYC and Fr(L['y0']) == ya - CO.T_OUT + Fr(1, 10**9), 'outer endpoints')
    lv = L['leaves']
    V.need(Fr(lv[0]['y0']) == Fr(L['y0']) and Fr(lv[-1]['y1']) == Fr(L['y1']), 'outer ends')
    for l in lv:
        V.need(Fr(l['y0']) < Fr(l['y1']) and l['status'] == 'EXCLUDED', 'outer cell', l['y0'])
    for a, b in zip(lv, lv[1:]):
        V.need(Fr(a['y1']) == Fr(b['y0']), 'outer gap or overlap', a['y1'])
    c = L['cycle_cell']
    V.need(c['status'] == 'CERTIFIED_CYCLE_NEIGHBOURHOOD' and c['w'] == str(X.W_CYC) and c['zone'] == 'A-', 'outer cycle cell')
    V.need(L['accepted'] is True and not L['unresolved'], 'outer not accepted')
    return len(lv), len(plan)


def main(argv):
    try:
        V.check_manifest('SHA256SUMS')
        L = json.load(open('exclusion_outer_ledger.json'))
        n, npieces = check(L)
        nre = nrc = 0
        if '--recheck' in argv or '--recheck-cone' in argv:
            import exclusion_outer as XO, cone_outer as CO, cone
            XO.init()
            import exclusion as X
            rnd = random.Random(3)
            for l in rnd.sample(L['leaves'], min(int(argv[argv.index('--recheck') + 1]), len(L['leaves']))) if '--recheck' in argv else []:
                r = X.test_cell(dict(zone='A-', y0=l['y0'], y1=l['y1']), rounds=3)
                V.need(r['status'] == 'EXCLUDED', 'outer recheck failed', l['y0'])
                nre += 1
            for p in rnd.sample(CO.plan(), int(argv[argv.index('--recheck-cone') + 1])) if '--recheck-cone' in argv else []:
                V.need(cone.run_piece(p)['status'] == 'PASS', 'outer cone recheck failed', p['bound'], p['j'])
                nrc += 1
    except V.Reject as ex:
        print('OUTER_REJECTED:', ex)
        return 1
    print('outer pieces', npieces, 'outer cells', n, 'cells rechecked', nre, 'pieces rechecked', nrc)
    print('OUTER_ACCEPTED')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
