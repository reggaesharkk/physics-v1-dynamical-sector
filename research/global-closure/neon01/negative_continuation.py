"""Negative controls for check_continuation.py.

Usage: python3 negative_continuation.py LEDGER.json
Each control corrupts an in-memory copy of a continuation ledger and requires
check_continuation.check to reject it.  Prints NEGATIVE_CONTINUATION_PASS."""
import copy, gzip, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_continuation as CC


def rejected(d):
    tmp = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'neg_cont_%d.json' % os.getpid())
    json.dump(d, open(tmp, 'w'))
    try:
        CC.check(tmp)
    except SystemExit as ex:
        return ex.code != 0
    finally:
        os.remove(tmp)
    return False


def main(path):
    op = gzip.open if path.endswith('.gz') else open
    d0 = json.load(op(path, 'rt'))
    CC.check(path)
    S = len(d0['segments'])
    cases = {
        'segment removed (gap)': lambda d: d['segments'].pop(S // 2),
        'overlap flag false': lambda d: d['segments'][S // 3].__setitem__('overlap_prev', False),
        'primitive flag false': lambda d: d['segments'][5].__setitem__('primitive', False),
        'Krawczyk radius exceeded': lambda d: d['segments'][9].__setitem__('K_hi', [r for r in d['segments'][9]['rho']]),
        'contraction L >= 0.9': lambda d: d['segments'][11].__setitem__('L_norm', 0.95),
        'det B not positive': lambda d: d['segments'][13].__setitem__('detB', [-1e-6, 1e-4]),
        'interior tube shifted (branch identity broken)': lambda d: d['segments'][S // 2]['q0'].__setitem__(1, d['segments'][S // 2]['q0'][1] + 3 * d['segments'][S // 2]['rho'][1]),
        'epsilon altered': lambda d: d.__setitem__('epsilon', '44/100'),
        'attracting-end gain shifted': lambda d: d['segments'][0]['q0'].__setitem__(2, d['segments'][0]['q0'][2] + 2 * d['segments'][0]['rho'][2]),
        'saddle-end tube moved in z': lambda d: d['segments'][-1]['q0'].__setitem__(0, d['segments'][-1]['q0'][0] + d['segments'][-1]['rho'][0]),
        'branch truncated before the saddle cycle': lambda d: d.__setitem__('segments', d['segments'][:-1]),
    }
    ok = True
    for name, mut in cases.items():
        d = copy.deepcopy(d0)
        mut(d)
        r = rejected(d)
        ok &= r
        print(('rejected ' if r else 'ACCEPTED ') + name)
    print('%d controls' % len(cases))
    print('NEGATIVE_CONTINUATION_PASS' if ok else 'NEGATIVE_CONTINUATION_FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main(sys.argv[1])
