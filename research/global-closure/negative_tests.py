"""Negative tests: deliberately corrupted evidence must be rejected.

Each case corrupts one item in a temporary copy (never the committed files)
and requires an explicit rejection.  Prints NEGATIVE_TESTS_PASS only if every
corruption is rejected and the uncorrupted evidence is accepted."""
import copy, json, os, shutil, subprocess, sys, tempfile
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import verify_ledger as V

results = []


def expect_reject(name, fn):
    try:
        fn()
    except V.Reject as ex:
        results.append((name, True, str(ex)[:70]))
        return
    except ArithmeticError as ex:
        results.append((name, True, 'ArithmeticError ' + str(ex)[:55]))
        return
    results.append((name, False, 'ACCEPTED'))


def ledger():
    return json.load(open('exclusion_ledger.json'))


def cone_lines():
    return [json.loads(l) for l in open('cone_results.jsonl')]


def write_cone(lines, path):
    with open(path, 'w') as f:
        for d in lines:
            f.write(json.dumps(d) + '\n')


def main():
    references, cone = V.check_sources()
    tmp = tempfile.mkdtemp()
    base = cone_lines()
    L0 = ledger()

    # baseline must be accepted
    V.check_manifest('SHA256SUMS')
    V.check_cone(cone, 'cone_results.jsonl')
    V.check_ledger(L0, cone, references)
    results.append(('baseline accepted', True, ''))

    # --- comparison pieces (certificate bounds, ordering, status)
    def cone_case(mut):
        lines = copy.deepcopy(base)
        mut(lines)
        p = os.path.join(tmp, 'cone.jsonl')
        write_cone(lines, p)
        V.check_cone(cone, p)
    expect_reject('cone slope bound changed', lambda: cone_case(lambda ls: ls[100].update(m=str(Fr(ls[100]['m']) + Fr(1, 10**6)))))
    expect_reject('cone offset changed', lambda: cone_case(lambda ls: ls[200].update(zeta0=str(Fr(ls[200]['zeta0']) + Fr(1, 10**12)))))
    expect_reject('cone piece status corrupted', lambda: cone_case(lambda ls: ls[300].update(status='NOSIGN')))
    expect_reject('cone piece removed', lambda: cone_case(lambda ls: ls.pop(400)))
    expect_reject('cone piece duplicated', lambda: cone_case(lambda ls: ls.append(dict(ls[5]))))

    # --- coverage ledger (intervals, ordering, status, parameters)
    def ledger_case(mut):
        L = copy.deepcopy(L0)
        mut(L)
        V.check_ledger(L, cone, references)

    def shift(L):
        l = L['leaves'][1000]
        l['y1'] = str(Fr(l['y1']) - Fr(1, 10**30))
    expect_reject('coverage gap', lambda: ledger_case(shift))

    def overlap(L):
        l = L['leaves'][2000]
        l['y1'] = str(Fr(l['y1']) + Fr(1, 10**30))
    expect_reject('coverage overlap', lambda: ledger_case(overlap))

    def swap(L):
        ls = L['leaves']
        ls[10], ls[11] = ls[11], ls[10]
    expect_reject('cell ordering swapped', lambda: ledger_case(swap))
    expect_reject('cell status OPEN', lambda: ledger_case(lambda L: L['leaves'][500].update(status='OPEN')))
    expect_reject('cell removed', lambda: ledger_case(lambda L: L['leaves'].pop(3000)))
    expect_reject('zone end truncated', lambda: ledger_case(lambda L: L['leaves'].pop()))
    expect_reject('cycle cell width changed', lambda: ledger_case(lambda L: L.update(W_CYC='1/100000000')))
    expect_reject('equilibrium cell missing', lambda: ledger_case(
        lambda L: L.update(entries=[e for e in L['entries'] if e['kind'] != 'LYAPUNOV'])))
    expect_reject('acceptance flag false', lambda: ledger_case(lambda L: L.update(accepted=False)))

    # --- manifest and source definitions
    def manifest_case(target):
        d = os.path.join(tmp, 'm')
        os.makedirs(d, exist_ok=True)
        for line in open('SHA256SUMS'):
            name = line.split()[1].lstrip('*')
            os.makedirs(os.path.dirname(os.path.join(d, name)) or d, exist_ok=True)
            shutil.copy(name, os.path.join(d, name))
        shutil.copy('SHA256SUMS', os.path.join(d, 'SHA256SUMS'))
        src = open(os.path.join(d, target)).read()
        if target.endswith('.py'):
            src = src.replace('(10 - PY)', '(10.001 - PY)', 1) if '(10 - PY)' in src else src + '\n# changed\n'
        else:
            src = src[:-2] + ('0' if src[-2] != '0' else '1') + src[-1]
        open(os.path.join(d, target), 'w').write(src)
        V.check_manifest(os.path.join(d, 'SHA256SUMS'))
    expect_reject('source definition changed (manifest)', lambda: manifest_case('rigorous_return.py'))
    expect_reject('ledger file changed (manifest)', lambda: manifest_case('exclusion_ledger.json'))

    def manifest_entry_removed():
        p = os.path.join(tmp, 'SHA256SUMS')
        lines = open('SHA256SUMS').read().splitlines()
        open(p, 'w').write('\n'.join(l.replace(l.split()[0], '0' * 64) if i == 0 else l
                                     for i, l in enumerate(lines)) + '\n')
        for line in lines:
            name = line.split()[1].lstrip('*')
            os.makedirs(os.path.dirname(os.path.join(tmp, name)) or tmp, exist_ok=True)
            shutil.copy(name, os.path.join(tmp, name))
        V.check_manifest(p)
    expect_reject('manifest hash corrupted', manifest_entry_removed)

    # --- parameter corruption in the validated code
    import references as R
    from rigorous_return import arb, Chart

    def wrong_gain():
        old_gain, old_ch = R.GAIN, R.CH
        R.GAIN = arb(5292435) / 10**6
        R.CH = Chart(R.GAIN)
        try:
            R.certify_cycle('saddle')
        finally:
            R.GAIN, R.CH = old_gain, old_ch
    expect_reject('gain corrupted by 1e-6 (Krawczyk)', wrong_gain)

    def wrong_gain_sources():
        old = R.GAIN
        R.GAIN = arb(5292435) / 10**6
        try:
            V.check_sources()
        finally:
            R.GAIN = old
    expect_reject('gain corrupted (source check)', wrong_gain_sources)

    # --- derivative sign corruption: the Lyapunov certificate must fail
    import lyapunov_ball as LB
    orig = LB.jac

    def flipped(X, e=LB.GAIN):
        J = orig(X, e)
        J[1, 0] = -J[1, 0]            # wrong sign of dH/dx in the checked Jacobian
        return J

    def lyap_flip():
        B = LB.basis()                # adapted basis from the correct Jacobian
        ob = LB.basis
        LB.basis, LB.jac = (lambda: B), flipped
        try:
            ok, _, _ = LB.certify('3e-8')
            if not ok:
                raise V.Reject('Gershgorin test failed')
        finally:
            LB.jac, LB.basis = orig, ob
    expect_reject('Jacobian sign corrupted (Lyapunov)', lyap_flip)

    def lyap_radius():
        ok, _, _ = LB.certify('1e-6')
        if not ok:
            raise V.Reject('radius too large')
    expect_reject('Lyapunov radius inflated', lyap_radius)

    # --- Lean kernel must reject a corrupted ledger
    lake = os.environ.get('LAKE', 'lake')
    if shutil.which(lake) or os.path.exists(lake):
        src = open(os.path.join('formal', 'Ledger.lean')).read()
        i = src.index('⟨', src.index('def chunk3 '))
        j = src.index(',', i)
        bad = src[:i + 1] + str(int(src[i + 1:j]) + 1) + src[j:]
        p = os.path.join('formal', 'LedgerCorrupt.lean')
        open(p, 'w').write(bad)
        try:
            r = subprocess.run([lake, 'env', 'lean', 'LedgerCorrupt.lean'], cwd='formal', capture_output=True, text=True)
        finally:
            os.remove(p)
        results.append(('Lean kernel rejects corrupted chunk', r.returncode != 0, (r.stdout + r.stderr)[:70].replace('\n', ' ')))
    else:
        results.append(('Lean kernel rejects corrupted chunk', False, 'NOT EXECUTED: lake not found'))

    shutil.rmtree(tmp)
    ok = all(r[1] for r in results)
    for name, good, msg in results:
        print('%-42s %s  %s' % (name, 'REJECTED' if good and name != 'baseline accepted' else ('OK' if good else 'FAILED'), msg))
    print('NEGATIVE_TESTS_PASS' if ok else 'NEGATIVE_TESTS_FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
