"""Trace and determinant of the return derivative on the attracting part of the
chart branch of the width box: every INC and CONVEX chart cell (and every
physical graph cell, if any) of box_<tag>, uniformly over the slab and the
width box (slab_cells.section with E_z a state, wext.install_cells).  For a
chart cell [d0, d1] with Krawczyk box K the physical box is
y in [8 - d1, 8 + 10^-13 - d0] (p_y in [8, 8 + 10^-14]),
z = 1 + delta c in [1 + d0 c_lo, 1 + d1 c_hi] (c_lo > 0), kappa in K_kappa;
it contains every crossing of the cell's zero curve.
If the bounds fail on that box, the cell is cut into 2, 4, 8 or 16 equal
pieces [a, b] in delta with the boxes y in [8 - b, 8 + 10^-13 - a],
z in [1 + a c_lo, 1 + b c_hi], kappa in K_kappa (their union contains every
crossing of the cell, because y = p_y - delta and z = 1 + delta c with
c in [c_lo, c_hi], c_lo > 0); the record then lists the pieces, and its
tr_lower and det_upper are the minimum and maximum over them (FAILED.md W25).
Cells that pass on the whole box are recorded exactly as before.
Usage: PROCS=4 python wfloquet.py -> box_<tag>/floquet.json"""
import wconfig as C
import json, os
from fractions import Fraction as Fr
from multiprocessing import Pool


def chart_sigma(r):
    from wassemble import ball
    d0, d1 = Fr(r['d0']), Fr(r['d1'])
    clo, chi = ball(r['K'][0])
    elo, ehi = ball(r['K'][2])
    assert clo > 0
    return [str(v) for v in (8 - d1, 8 + Fr(1, 10**13) - d0, 1 + d0 * clo, 1 + d1 * chi, elo, ehi)]


SPLITS = (2, 4, 8, 16)


def piece_sigmas(sigma, n):
    """The n equal delta-pieces of a chart box (see the module docstring),
    computed from the chart box alone: d1 = 8 - y_lo, d0 = 8 + 10^-13 - y_hi,
    c_lo = (z_lo - 1)/d0, c_hi = (z_hi - 1)/d1 (exact rationals)."""
    s = [Fr(v) for v in sigma]
    d1, d0 = 8 - s[0], 8 + Fr(1, 10**13) - s[1]
    assert 0 < d0 < d1
    clo, chi = (s[2] - 1) / d0, (s[3] - 1) / d1
    assert clo > 0
    out = []
    for i in range(n):
        a, b = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n
        out.append((a, b, [str(v) for v in (8 - b, 8 + Fr(1, 10**13) - a, 1 + a * clo, 1 + b * chi, s[4], s[5])]))
    return out


def bounds(sigma):
    import slab_cells as SC
    out = SC.section(*[Fr(v) for v in sigma])
    if not out['ok']:
        return None, out['why']
    D = out['DP']
    return (D[1, 1] + D[2, 2], D[1, 1] * D[2, 2] - D[1, 2] * D[2, 1]), None


def one(r):
    tdet, why = bounds(r['stage1']['sigma'])
    if tdet is None:
        return dict(y0=r['y0'], y1=r['y1'], d0=r.get('d0'), ok=False, why=why)
    tr, det = tdet
    extra = dict(d0=r['d0'], label=r['label']) if 'd0' in r else {}
    rec = dict(y0=r['y0'], y1=r['y1'], sigma=r['stage1']['sigma'], **extra, ok=bool(tr > 0 and det < 1),
               tr_lower=tr.lower().str(10, radius=False), det_upper=det.upper().str(10, radius=False),
               tr=tr.str(6, radius=True), det=det.str(6, radius=True))
    if rec['ok'] or 'd0' not in r:
        return rec
    for n in SPLITS:
        pieces = []
        for a, b, sg in piece_sigmas(r['stage1']['sigma'], n):
            tdet, why = bounds(sg)
            if tdet is None or not (tdet[0] > 0 and tdet[1] < 1):
                break
            pieces.append(dict(d0=str(a), d1=str(b), sigma=sg, tr_lower=tdet[0].lower().str(10, radius=False),
                               det_upper=tdet[1].upper().str(10, radius=False)))
        else:
            rec.update(ok=True, whole_box_tr_lower=rec['tr_lower'], whole_box_det_upper=rec['det_upper'],
                       tr_lower=min((q['tr_lower'] for q in pieces), key=Fr),
                       det_upper=max((q['det_upper'] for q in pieces), key=Fr), pieces=pieces)
            return rec
    return rec


def tasks():
    G = []
    pc = os.path.join(C.OUT, 'cells_ledger.json')
    if os.path.exists(pc):
        G += [r for r in json.load(open(pc))['leaves'] if r['status'] in ('DEC', 'CONVEX', 'INC')]
    X = json.load(open(os.path.join(C.OUT, 'chart_ledger.json')))['leaves']
    G += [dict(y0=str(8 - Fr(r['d1'])), y1=str(8 + Fr(1, 10**13) - Fr(r['d0'])), d0=r['d0'], label=r['status'],
               stage1=dict(sigma=chart_sigma(r))) for r in X if r['status'] in ('INC', 'CONVEX')]
    return G


if __name__ == '__main__':
    G = tasks()
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = pool.map(one, G, chunksize=1)
    out.sort(key=lambda d: Fr(d['y0']))
    json.dump(out, open(os.path.join(C.OUT, 'floquet.json'), 'w'), indent=0)
    bad = [d for d in out if not d['ok']]
    print(len(out), 'cells; failing', len(bad))
    if out and len(bad) < len(out):
        print('tr min', min(float(d['tr_lower']) for d in out if 'tr_lower' in d),
              'det max', max(float(d['det_upper']) for d in out if 'det_upper' in d))
    print('W_FLOQUET_PASS' if not bad else 'W_FLOQUET_FAIL')
    if bad:
        raise SystemExit(1)
