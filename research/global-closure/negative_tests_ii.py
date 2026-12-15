"""Negative controls for Stage II evidence (exterior ledger, Lemma K', NEON-01 audit).

Every case corrupts an in-memory or temporary copy (never the committed files)
and requires an explicit rejection.  Prints NEGATIVE_TESTS_II_PASS only if all
corruptions are rejected and the uncorrupted evidence is accepted."""
import copy, gzip, json, os, shutil, sys, tempfile
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'neon01'))
os.chdir(HERE)
import verify_exterior as VE
import audit_neon01 as AN

results = []


def outcome(fn):
    try:
        fn()
    except SystemExit as ex:
        return ex.code != 0
    except (ArithmeticError, KeyError, ValueError) as ex:
        return True
    return False


def expect_reject(name, fn):
    rej = outcome(fn)
    results.append((name, rej))


def main():
    L0 = json.load(open('exterior_ledger.json'))
    VE.structure(L0)
    results.append(('[baseline] exterior ledger accepted', True))

    def ext(mut):
        L = copy.deepcopy(L0)
        mut(L)
        return lambda: VE.structure(L)

    lv = L0['leaves']
    rib = next(i for i, r in enumerate(lv) if r['method'] == 'fences+ribbon')
    rib2 = next(i for i, r in enumerate(lv) if r['method'] == 'fences+ribbon' and len(r['ribbon']['parts']) > 1)
    full = next((i for i, r in enumerate(lv) if r['method'] == 'full-lower-fence'), None)
    c0 = next(i for i, r in enumerate(lv) if r['method'] == 'fences+ribbon' and r['ribbon']['parts'][0]['test'] == 'C0')

    expect_reject('drop a strip (coverage gap)', ext(lambda L: L['leaves'].pop(len(L['leaves']) // 2)))
    expect_reject('overlapping strip endpoint', ext(lambda L: L['leaves'][5].__setitem__('y0', str(F(L['leaves'][5]['y0']) - F(1, 10**6)))))
    expect_reject('upper end beyond Theorem B start', ext(lambda L: L.__setitem__('Y_B', str(F(L['Y_B']) + F(1, 10**6)))))
    expect_reject("lower end below Lemma K' bound", ext(lambda L: L.__setitem__('Y_L', '2')))
    expect_reject('strip marked OPEN', ext(lambda L: L['leaves'][rib].__setitem__('status', 'OPEN')))
    expect_reject('ribbon part removed (z gap)', ext(lambda L: L['leaves'][rib2]['ribbon']['parts'].pop(0)))
    expect_reject('ribbon with zl > zh', ext(lambda L: L['leaves'][rib].update(zl=L['leaves'][rib]['zh'], zh=L['leaves'][rib]['zl'])))
    expect_reject('upper fence not certified', ext(lambda L: L['leaves'][rib]['upper'].__setitem__('ok', False)))
    expect_reject('C0 record meeting its strip', ext(lambda L: L['leaves'][c0]['ribbon']['parts'][0].__setitem__('Py', [float(F(L['leaves'][c0]['y0'])), float(F(L['leaves'][c0]['y1']))])))
    expect_reject('ribbon part with unknown test', ext(lambda L: L['leaves'][rib]['ribbon']['parts'][0].__setitem__('test', 'NONE')))
    expect_reject('unknown method', ext(lambda L: L['leaves'][rib].__setitem__('method', 'assumed')))
    if full is not None:
        expect_reject('full lower fence below z_u', ext(lambda L: L['leaves'][full].__setitem__('zl', '15')))

    # parameter corruption: Lemma K' recomputed with a different gain no longer matches Y_L
    import kbox
    g0 = kbox.GAIN
    try:
        kbox.GAIN = kbox.arb(5292435) / 10**6
        expect_reject('gain changed in Lemma K\'', lambda: VE.structure(L0))
    finally:
        kbox.GAIN = g0

    # recomputation (soundness probe): an upper fence whose quadrant {y >= y0, z >= zh}
    # contains the certified crossing of C_a (y_a in 7.95373387 +/- 6.89e-9,
    # z_a in 1.01991684 +/- 4.84e-9), and a lower fence whose quadrant contains it too.
    # By Lemma F a certified exit would contradict C_a in A, so both must fail.
    # (Moving a valid fence elsewhere is not a corruption in general: Lemma F needs some
    # certified exit through the face set, not the first exit.)
    up = dict(y0='795373386/100000000', zh='101991683/100000000', y1='795373388/100000000',
              zl='101991685/100000000', method='fences')
    expect_reject('fence quadrants containing C_a (recomputed)', lambda: sys.exit(0 if VE.recheck(up) else 1))
    import exterior as XT
    expect_reject('lower fence quadrant containing C_a (recomputed)',
                  lambda: sys.exit(0 if XT.fence(F(up['y1']), F(up['zl']), -1)['ok'] else 1))

    # soundness probe of the ribbon test: a box containing the fixed point C_a ∩ R
    expect_reject('ribbon box containing C_a (recomputed)',
                  lambda: sys.exit(0 if XT.ribbon_box(F(795373, 100000), F(795374, 100000), F(10199, 10000), F(10200, 10000))['ok'] else 1))

    # combined ledger: a gap between sources must be rejected
    import combined_ledger as CL
    CL.build()
    results.append(('[baseline] combined ledger accepted', True))
    real = json.load(open('exterior_ledger.json'))
    def gap():
        orig = json.load
        def fake(fh, *a, **k):
            d = orig(fh, *a, **k)
            if isinstance(d, dict) and 'leaves' in d and 'Y_B' in d:
                d['Y_B'] = str(F(d['Y_B']) - F(1, 10**9))
            return d
        json.load = fake
        try:
            CL.build()
        finally:
            json.load = orig
    expect_reject('combined ledger with a gap at Y_B', gap)

    # --- NEON-01 audit
    A0 = AN.load(os.path.join(HERE, 'neon01', 'kamke_exclusion_ledger.archive.json.gz'))
    AN.check_ledger(A0)
    AN.check_sources()
    results.append(('[baseline] NEON-01 ledger accepted', True))

    def neon(mut):
        A = copy.deepcopy(A0)
        mut(A)
        return lambda: AN.check_ledger(A)
    S = A0['segments']
    mvt = next(i for i, s in enumerate(S) if s['method'] == 'kamke+mvt')
    dire = next(i for i, s in enumerate(S) if s['method'] == 'kamke+direct')
    expect_reject('NEON-01 MVT certificate containing 0', neon(lambda A: A['segments'][mvt].__setitem__('cert', [-1e-9, 1e-9])))
    expect_reject('NEON-01 direct hull meeting its strip', neon(lambda A: A['segments'][dire].__setitem__('cert', [A['segments'][dire]['y0'], A['segments'][dire]['y1']])))
    expect_reject('NEON-01 gain altered', neon(lambda A: A.__setitem__('gain', '5292435/1000000')))
    expect_reject('NEON-01 segment dropped', neon(lambda A: A['segments'].pop(100)))
    expect_reject('NEON-01 exit faces swapped', neon(lambda A: A['segments'][7].update(face_hi=A['segments'][7]['face_lo'])))
    expect_reject('NEON-01 z_lo >= z_hi', neon(lambda A: A['segments'][7].update(z_lo=A['segments'][7]['z_hi'])))
    expect_reject('NEON-01 failed leaf flagged', neon(lambda A: A['segments'][9].__setitem__('ok', False)))

    def replay_differs():
        A = copy.deepcopy(A0)
        A['segments'][11]['cert'][0] *= 1.0000001
        AN.compare(A, A0)
    expect_reject('NEON-01 replay ledger differs', replay_differs)

    tmp = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(HERE, 'neon01'), os.path.join(tmp, 'neon01'))
        p = os.path.join(tmp, 'neon01', 'src', 'ode_iv.hpp')
        s = open(p).read().replace('Iv(43.0) / Iv(100.0)', 'Iv(44.0) / Iv(100.0)')
        open(p, 'w').write(s)
        old = AN.HERE
        AN.HERE = os.path.join(tmp, 'neon01')
        try:
            expect_reject('NEON-01 source definition altered (E)', AN.check_sources)
        finally:
            AN.HERE = old
    finally:
        shutil.rmtree(tmp)

    ok = all(r for _, r in results)
    for name, r in results:
        print(name if name.startswith('[baseline]') else ('rejected ' if r else 'ACCEPTED ') + name)
    print('%d controls' % len(results))
    print('NEGATIVE_TESTS_II_PASS' if ok else 'NEGATIVE_TESTS_II_FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
