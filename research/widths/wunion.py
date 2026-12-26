"""Union of width boxes with a common E_y range whose E_z ranges tile an
interval: exact rational composition of the per-box assemblies.

For boxes B_1, ..., B_m (in increasing E_z order) the script checks, in exact
arithmetic:
  * every box has an assembly (wassemble.py, W_ASSEMBLY_PASS), a Hopf surface
    (hopf_surface.py) and derived bounds (derived_w.py) on file, and these
    files name the box given by wconfig.BOXES;
  * the E_y ranges coincide and E_z(B_i) and E_z(B_{i+1}) share exactly one
    end point (no gap, no overlap beyond the common face);
  * on every common face the two fold enclosures intersect (both contain
    the fold value of the face widths: a disjoint pair would be contradictory
    certificates);
and composes
  * the classification over the union: for a width in box B_i it holds for
    kappa in [K_LO(B_i), K_TOP], K_TOP = min over the boxes (on a face, for
    kappa in the union of the two slabs); a single common lower end is not
    available in general, since the fold surface moves across the union by
    more than the slab bottoms differ;
  * union bounds on kappa_F, kappa_H - kappa_F, d kappa_F/d E_z (hulls of the
    per-box enclosures) and the strictly positive lower separation bound.
On a common face both boxes certify the classification, so the fold
surfaces of the boxes are one function there (the fold is the unique gain
minimum of the joined branch); WIDTHS.md, Corollary W-U, gives the argument
for C^1 across faces.
Usage: python wunion.py B2 B3 [...]  -> union/union_<tags>.json, prints W_UNION_PASS
"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wconfig import BOXES


class UnionError(Exception):
    pass


def need(c, *m):
    if not c:
        raise UnionError(' '.join(str(x) for x in m))


def load(tag):
    d = os.path.join(HERE, 'box_' + tag)
    A = json.load(open(os.path.join(d, 'assembly.json')))
    H = json.load(open(os.path.join(d, 'hopf_surface.json')))
    D = json.load(open(os.path.join(d, 'derived.json')))
    log = open(os.path.join(d, 'logs', 'assembly.log')).read()
    need('W_ASSEMBLY_PASS' in log, tag, 'assembly log without W_ASSEMBLY_PASS')
    need(D.get('sep_positive') is True, tag, 'derived bounds without positive separation')
    want = BOXES[tag].split(',')
    for rec in (A['box'], D['box']):
        need(rec['E_y'] == want[:2] and rec['E_z'] == want[2:], tag, 'box record differs from wconfig.BOXES')
    need(A['kappa'] == D['kappa_slab'], tag, 'assembly and derived slabs differ')
    return dict(tag=tag, A=A, H=H, D=D,
                ey=[Fr(x) for x in A['box']['E_y']], ez=[Fr(x) for x in A['box']['E_z']],
                k=[Fr(x) for x in A['kappa']], kF=[Fr(x) for x in A['kappa_F']],
                kH=[Fr(x) for x in H['kappa_H']], dk=[Fr(x) for x in A['dkappaF_dEz']])


def compose(tags):
    need(len(tags) >= 2, 'a union needs at least two boxes')
    B = sorted((load(t) for t in tags), key=lambda b: b['ez'][0])
    for b in B:
        need(b['ez'][0] < b['ez'][1], b['tag'], 'empty E_z range')
        need(b['k'][0] < b['kF'][0] and b['kH'][1] < b['k'][1], b['tag'], 'fold or Hopf surface outside the slab')
        need(b['kF'][1] < b['kH'][0], b['tag'], 'separation not positive')
    faces = []
    for p, q in zip(B, B[1:]):
        need(p['ey'] == q['ey'], p['tag'], q['tag'], 'E_y ranges differ')
        need(p['ez'][1] == q['ez'][0], p['tag'], q['tag'], 'E_z ranges not adjacent (gap or overlap)')
        lo, hi = max(p['kF'][0], q['kF'][0]), min(p['kF'][1], q['kF'][1])
        need(lo <= hi, p['tag'], q['tag'], 'fold enclosures disjoint on the common face')
        faces.append(dict(E_z=str(q['ez'][0]), boxes=[p['tag'], q['tag']],
                          kappa_F_at_face=[str(lo), str(hi)], kappa_F_at_face_float=[float(lo), float(hi)]))
    ktop = min(b['k'][1] for b in B)
    kF = [min(b['kF'][0] for b in B), max(b['kF'][1] for b in B)]
    kH = [min(b['kH'][0] for b in B), max(b['kH'][1] for b in B)]
    need(kH[1] < ktop, 'Hopf surface not below the common slab top')
    sep_lo = min(b['kH'][0] - b['kF'][1] for b in B)
    sep_hi = max(b['kH'][1] - b['kF'][0] for b in B)
    need(sep_lo > 0, 'union separation not positive')
    dk = [min(b['dk'][0] for b in B), max(b['dk'][1] for b in B)]
    need(dk[0] > 0, 'fold surface not increasing in E_z on every box')
    out = dict(boxes=[b['tag'] for b in B],
               E_y=[str(x) for x in B[0]['ey']], E_z=[str(B[0]['ez'][0]), str(B[-1]['ez'][1])],
               faces=faces,
               per_box=[dict(tag=b['tag'], E_z=[str(x) for x in b['ez']], kappa_slab=[str(x) for x in b['k']],
                             kappa_F=[str(x) for x in b['kF']], sep_kappa_lower=str(b['kH'][0] - b['kF'][1]),
                             e_F=b['D']['e_F'], sep_e=b['D']['sep_e']) for b in B],
               kappa_top=str(ktop),
               kappa_F=[str(x) for x in kF], kappa_F_float=[float(x) for x in kF],
               kappa_H=[str(x) for x in kH], sep_kappa=[str(sep_lo), str(sep_hi)],
               sep_kappa_float=[float(sep_lo), float(sep_hi)],
               dkappaF_dEz=[str(x) for x in dk], dkappaF_dEz_float=[float(x) for x in dk],
               # outward-rounded decimal strings of derived_w.py, kept verbatim
               e_F=[min((b['D']['e_F'][0] for b in B), key=Fr), max((b['D']['e_F'][1] for b in B), key=Fr)],
               sep_e=[min((b['D']['sep_e'][0] for b in B), key=Fr), max((b['D']['sep_e'][1] for b in B), key=Fr)])
    need(Fr(out['sep_e'][0]) > 0, 'union separation in e not positive')
    return out


if __name__ == '__main__':
    tags = sys.argv[1:]
    out = compose(tags)
    path = os.path.join(HERE, 'union', 'union_%s.json' % '_'.join(out['boxes']))
    json.dump(out, open(path, 'w'), indent=1)
    print(json.dumps(out, indent=1))
    print('W_UNION_PASS')
