"""Nondegeneracy of the Hopf points beyond the Proposition W box (Arb).

Proposition W (../hopf/NORMAL_FORM.md, ../hopf/nf_box.json) certifies, on
W = [2/5, 23/50] x [429/1000, 431/1000], that every Hopf point is nondegenerate
and subcritical: third eigenvalue < 0, Re lambda'(e_H) > 0, l1 > 0 (and the
Bautin sign indicator l2 < 0).  This script repeats the same computation, with
the same functions (../hopf/nf_box.py: piece, unchanged and only imported), on
the E_z range EXT = [431/1000, 43106/100000], below the Bautin width
E_B ~ 0.431106 where l1 vanishes, and writes nf_ext.json in this directory.
E_y is one ball [2/5, 23/50]; E_z starts with pieces of width 10^-6 and is
bisected adaptively.  Usage: python nf_box_ext.py  (prints NF_EXT_PASS)
"""
import json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hopf'))
from nf_box import piece          # noqa: E402  (research/hopf, read only)

EY = (F(2, 5), F(23, 50))
EXT = (F(431, 1000), F(43106, 100000))


def main(ey=EY, ez=EXT, w0=F(1, 10**6), min_w=F(1, 10**10), write=True):
    """Recompute; with write=False return the result dict (for comparison) and write nothing."""
    t0 = time.time()
    n = int((ez[1] - ez[0]) / w0)
    assert ez[0] + n * w0 == ez[1]
    todo = [(ez[0] + i * w0, ez[0] + (i + 1) * w0) for i in range(n)]
    out, bad = [], []
    while todo:
        a, b = todo.pop(0)
        p = piece(ey, (a, b))
        if p['ok']:
            out.append(p)
        elif b - a > min_w:
            m = (a + b) / 2
            todo[:0] = [(a, m), (m, b)]
        else:
            bad.append(p)
    out.sort(key=lambda p: F(p['ez'][0]))
    if not bad:
        for u, v in zip(out, out[1:]):
            assert F(u['ez'][1]) == F(v['ez'][0]), 'gap in the E_z cover'
        assert F(out[0]['ez'][0]) == ez[0] and F(out[-1]['ez'][1]) == ez[1], 'E_z cover ends'
    res = dict(E_y=[str(ey[0]), str(ey[1])], E_z=[str(ez[0]), str(ez[1])], n_pieces=len(out), failing=len(bad),
               eH_range=[min((p['eH'][0] for p in out), key=F), max((p['eH'][1] for p in out), key=F)],
               l1_lower_min=min((p['l1'][0] for p in out), key=F),
               l2_upper_max=max((p['l2'][1] for p in out), key=F),
               re_lambda_prime_lower_min=min((p['re_lambda_prime'][0] for p in out), key=F),
               third_upper_max=max((p['third'][1] for p in out), key=F),
               pieces=out)
    if not write:
        return res
    json.dump(res, open(os.path.join(HERE, 'nf_ext.json'), 'w'), indent=0)
    print({k: v for k, v in res.items() if k != 'pieces'}, 'runtime_s', round(time.time() - t0, 1))
    print('NF_EXT_PASS' if not bad else 'NF_EXT_FAIL')
    return not bad


if __name__ == '__main__':
    raise SystemExit(0 if main() else 1)
