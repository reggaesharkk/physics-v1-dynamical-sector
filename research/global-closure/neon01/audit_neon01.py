"""Exact-arithmetic audit of the NEON-01 Kamke-fence exclusion ledger.

Checks (all in rational arithmetic on the exact binary64 values of the ledger):
  1. source files match the archive manifest (SHA-256);
  2. parameters are 5292434/1000000 and 43/100;
  3. every leaf is ok, has z_lo < z_hi, an upper-type exit face for the upper
     fence and a lower-type exit face for the lower fence;
  4. MVT leaves: the functional enclosure excludes 0; direct leaves: the
     enclosure of the returned y-coordinates is disjoint from [y0, y1];
  5. the leaves tile exactly the claimed union of y-intervals;
  6. the exit thresholds used by the prover lie strictly outside the a-priori
     box of Lemma K (and hence of Lemma K'), checked in ball arithmetic;
  7. optionally, a replayed ledger has the same leaves and certificates.
Exit code 0 and NEON01_LEDGER_ACCEPTED only if every check passes.
"""
import argparse, gzip, hashlib, json, os, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

CLAIMED = [(F(7.0), F(7.951)), (F(7.962), F(7.974)), (F(7.989), F(7.993))]
UPPER = {'x<u(m)', 'y>v(u(M))', 'z>M'}
LOWER = {'x>u(M)', 'y<v(u(m))', 'z<m'}


def fail(msg):
    print('REJECT:', msg)
    sys.exit(1)


def exact(v):
    return F(float(v))


def load(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        return json.load(f)


def check_sources():
    man = {}
    for line in open(os.path.join(HERE, 'archive_SHA256SUMS.txt')):
        h, name = line.split()
        man[name] = h
    for f in ('iv.hpp', 'ode_iv.hpp', 'kamke_excl_prover.cpp'):
        h = hashlib.sha256(open(os.path.join(HERE, 'src', f), 'rb').read()).hexdigest()
        if man.get('04_GLOBAL_EXCLUSION/' + f) != h:
            fail('source hash mismatch ' + f)
    h = hashlib.sha256(open(os.path.join(HERE, 'src_continuation', 'cont_prover.cpp'), 'rb').read()).hexdigest()
    if man.get('03_CONTINUATION/cont_prover.cpp') != h:
        fail('source hash mismatch cont_prover.cpp')
    print('sources: 4 files match the archive manifest')


def check_thresholds():
    from flint import arb
    E, e = arb(43) / 100, arb(5292434) / 10**6
    m = 1 / (1 + e / (2 * E))
    M = 1 + 5 * e
    um, uM = m / (1 + m), M / (1 + M)
    g = lambda x, y: x * (10 - y) - (y / E).tanh()
    ok = (arb('0.122') < um and arb('0.965') > uM and arb('27.47') > M and arb('0.139') < m
          and g(um, arb('1.84')) > 0 and g(uM, arb('8.97')) < 0)
    if not ok:
        fail('exit thresholds not outside the a-priori box')
    from kbox import KBOX
    K = {k: F(v) for k, v in KBOX.items()}
    if not (F('0.122') < K['xl'] and F('0.965') > K['xu'] and F('27.47') > K['zu']
            and F('0.139') < K['zl'] and F('1.84') < K['yl'] and F('8.97') > K['yu']):
        fail("thresholds not outside K'")
    print('thresholds: x<0.122, y>8.97, z>27.47, x>0.965, y<1.84, z<0.139 lie outside K and K\'')


def check_ledger(L):
    if L.get('gain') != '5292434/1000000' or L.get('epsilon') != '43/100':
        fail('parameters')
    S = L['segments']
    if L.get('failed_leaf_segments', 1) != 0 or L.get('passed_leaf_segments') != len(S):
        fail('header counts')
    for s in S:
        y0, y1, zl, zh = exact(s['y0']), exact(s['y1']), exact(s['z_lo']), exact(s['z_hi'])
        if not s['ok'] or not y0 < y1 or not zl < zh:
            fail('leaf flags %r' % s)
        if s['face_hi'] not in UPPER or s['face_lo'] not in LOWER:
            fail('faces %r' % s)
        c0, c1 = exact(s['cert'][0]), exact(s['cert'][1])
        if c0 > c1:
            fail('cert order %r' % s)
        if s['method'] == 'kamke+mvt':
            if c0 <= 0 <= c1:
                fail('mvt certificate contains 0 %r' % s)
        elif s['method'] == 'kamke+direct':
            if not (c1 < y0 or c0 > y1):
                fail('direct certificate meets the strip %r' % s)
        else:
            fail('method')
    segs = sorted(S, key=lambda s: exact(s['y0']))
    union = []
    for s in segs:
        a, b = exact(s['y0']), exact(s['y1'])
        if union and a == union[-1][1]:
            union[-1] = (union[-1][0], b)
        elif union and a < union[-1][1]:
            fail('overlap/out of order at %s' % s['y0'])
        else:
            union.append((a, b))
    if union != CLAIMED:
        fail('coverage %s' % [(float(a), float(b)) for a, b in union])
    print('ledger: %d leaves, exact union %s' % (len(S), [(float(a), float(b)) for a, b in union]))
    return segs


def compare(A, B):
    key = lambda s: (s['y0'], s['y1'], s['z_lo'], s['z_hi'], s['face_hi'], s['face_lo'], s['method'], s['ok'],
                     tuple(s['cert']), s['alpha'])
    if [key(s) for s in A['segments']] != [key(s) for s in B['segments']]:
        fail('replayed ledger differs from the reference')
    print('replay: %d leaves identical (endpoints, faces, certificates)' % len(A['segments']))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--ledger', default=os.path.join(HERE, 'kamke_exclusion_ledger.archive.json.gz'))
    ap.add_argument('--compare', action='append', default=[])
    a = ap.parse_args()
    check_sources()
    check_thresholds()
    L = load(a.ledger)
    check_ledger(L)
    ref = load(os.path.join(HERE, 'kamke_exclusion_ledger.archive.json.gz'))
    for c in a.compare + ([a.ledger] if a.ledger != os.path.join(HERE, 'kamke_exclusion_ledger.archive.json.gz') else []):
        compare(load(c), ref)
    print('NEON01_LEDGER_ACCEPTED')
