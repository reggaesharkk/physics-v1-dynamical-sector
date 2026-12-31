"""Independent acceptance check of the exclusion ledger (no validated integration).

Checks, in exact rational arithmetic and in the recorded order:
  1. the SHA-256 manifest of the evidence files;
  2. the parameters and zone endpoints recomputed from the cycle seeds;
  3. every comparison piece of the cone plan is present, certified and equal to
     the plan (slopes, offsets, chaining);
  4. the leaves of each zone are listed in increasing order, are nondegenerate,
     consecutive without gaps or overlaps, and start and end exactly at the
     zone endpoints; every leaf is EXCLUDED;
  5. the special cells (two-sided cycle neighbourhoods, equilibrium ball) are
     present with the recorded widths and certified status, and close the
     coverage of [y_a*, p_y);
  6. optionally re-runs a random sample of cells (--recheck N) and of comparison
     pieces (--recheck-cone N) with the validated code.
Exit code 0 and the line LEDGER_ACCEPTED only if every check passes."""
import hashlib, json, os, random, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
GAIN = Fr(5292434, 10**6)
E = Fr(43, 100)
PIECE = Fr(3, 100000)


class Reject(Exception):
    pass


def need(c, *msg):
    if not c:
        raise Reject(' '.join(str(m) for m in msg))


def check_manifest(path):
    base = os.path.dirname(path)
    n = 0
    for line in open(path):
        h, name = line.split()
        name = name.lstrip('*')
        with open(os.path.join(base, name), 'rb') as f:
            need(hashlib.sha256(f.read()).hexdigest() == h, 'manifest mismatch', name)
        n += 1
    need(n > 0, 'empty manifest')
    return n


def check_sources():
    import references, cone, rigorous_return as rr
    need(Fr(references.CYCLES['saddle']['y']) > Fr(references.CYCLES['attracting']['y']), 'cycle order')
    # parameters of the validated code, compared with the exact targets
    need(rr.E.contains(rr.arb(43) / 100) and (rr.arb(43) / 100).contains(rr.E), 'E differs')
    g = references.GAIN
    need(g.contains(rr.arb(5292434) / 10**6) and (rr.arb(5292434) / 10**6).contains(g), 'gain differs')
    need(cone.PIECE == PIECE, 'piece length differs')
    return references, cone


def check_cone(cone, path):
    got = {}
    for line in open(path):
        d = json.loads(line)
        need(d['status'] == 'PASS', 'uncertified piece', d['zone'], d['bound'], d['j'])
        key = (d['zone'], d['bound'], d['j'])
        need(key not in got, 'duplicate piece', key)
        got[key] = d
    n = 0
    for z in cone.zones():
        for p in cone.plan(z):
            key = (z, p['bound'], p['j'])
            need(key in got, 'missing piece', key)
            for f in ('m', 'zeta0', 's0', 's1', 'sgn', 'ref'):
                need(got[key][f] == p[f], 'piece differs from plan', key, f)
            n += 1
    need(n == len(got), 'extra pieces')
    return n


def check_ledger(L, cone, references):
    import exclusion as X
    segs = X.segments()
    need(L['W_CYC'] == str(X.W_CYC) and L['DELTA0'] == str(X.DELTA0), 'cell widths differ')
    leaves = L['leaves']
    total = 0
    for zone, a, b in segs:
        zl = [l for l in leaves if l['zone'] == zone]
        need(zl, 'empty zone', zone)
        need(Fr(zl[0]['y0']) == a, 'zone start', zone)
        need(Fr(zl[-1]['y1']) == b, 'zone end', zone)
        for l in zl:
            need(Fr(l['y0']) < Fr(l['y1']), 'degenerate or reversed cell', zone, l['y0'])
            need(l['status'] == 'EXCLUDED', 'unexcluded cell', zone, l['y0'], l['status'])
        for p, q in zip(zl, zl[1:]):
            need(Fr(p['y1']) == Fr(q['y0']), 'gap or overlap', zone, p['y1'], q['y0'])
        total += len(zl)
    need(total == len(leaves), 'leaves outside zones')
    # zones are adjacent except at the cycle cells
    for (z1, a1, b1), (z2, a2, b2) in zip(segs, segs[1:]):
        need(b1 <= a2, 'zone order', z1, z2)
    ya, ys = Fr(references.CYCLES['attracting']['y']), Fr(references.CYCLES['saddle']['y'])
    need(segs[0][1] == ya + X.W_CYC and segs[1][2] == ys - X.W_CYC and segs[2][1] == ys + X.W_CYC
         and segs[1][1] == segs[0][2] and segs[3][1] == segs[2][2] and segs[3][2] == 8 - X.DELTA0, 'zone endpoints')
    kinds = {}
    for e in L['entries']:
        kinds[(e['kind'], e.get('cycle'), e['zone'])] = e
    for key in [('KRAWCZYK', 'attracting', 'A+'), ('KRAWCZYK', 'saddle', 'S-'), ('KRAWCZYK', 'saddle', 'S+')]:
        need(key in kinds and kinds[key]['status'] == 'CERTIFIED_CYCLE_NEIGHBOURHOOD'
             and kinds[key]['w'] == str(X.W_CYC), 'cycle cell', key)
    lk = ('LYAPUNOV', None, 'P-')
    need(lk in kinds and kinds[lk]['status'] == 'CERTIFIED_EQUILIBRIUM_NEIGHBOURHOOD'
         and kinds[lk]['delta0'] == str(X.DELTA0), 'equilibrium cell')
    s0 = Fr(kinds[lk]['s0'])
    need(X.DELTA0 + Fr(1, 10**14) < s0, 'equilibrium cell does not reach zone P-')
    need(L['accepted'] is True and not L['unresolved'], 'ledger not accepted')
    return total


def recheck(L, n, seed=1):
    import exclusion as X
    X.init(os.path.join(HERE, 'cone_results.jsonl'))
    rnd = random.Random(seed)
    sample = rnd.sample(L['leaves'], min(n, len(L['leaves'])))
    for l in sample:
        r = X.test_cell(dict(zone=l['zone'], y0=l['y0'], y1=l['y1']), rounds=3)
        need(r['status'] == 'EXCLUDED', 'recheck failed', l['zone'], l['y0'])
    return len(sample)


def recheck_cone(n, seed=2):
    import cone
    rnd = random.Random(seed)
    plan = [p for z in cone.zones() for p in cone.plan(z)]
    sample = rnd.sample(plan, min(n, len(plan)))
    for p in sample:
        r = cone.run_piece(p)
        need(r['status'] == 'PASS', 'cone recheck failed', p['zone'], p['bound'], p['j'], r['status'])
    return len(sample)


def main(argv):
    os.chdir(HERE)
    sys.path.insert(0, HERE)
    ledger = argv[argv.index('--ledger') + 1] if '--ledger' in argv else 'exclusion_ledger.json'
    conef = argv[argv.index('--cone') + 1] if '--cone' in argv else 'cone_results.jsonl'
    manifest = argv[argv.index('--manifest') + 1] if '--manifest' in argv else 'SHA256SUMS'
    try:
        m = check_manifest(manifest)
        references, cone = check_sources()
        npieces = check_cone(cone, conef)
        L = json.load(open(ledger))
        nleaves = check_ledger(L, cone, references)
        nre = recheck(L, int(argv[argv.index('--recheck') + 1])) if '--recheck' in argv else 0
        nrc = recheck_cone(int(argv[argv.index('--recheck-cone') + 1])) if '--recheck-cone' in argv else 0
    except Reject as ex:
        print('LEDGER_REJECTED:', ex)
        return 1
    print('manifest files', m, 'cone pieces', npieces, 'leaves', nleaves, 'cells rechecked', nre, 'pieces rechecked', nrc)
    print('LEDGER_ACCEPTED')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
