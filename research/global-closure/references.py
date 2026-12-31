"""Certified reference points at the exact gain e = 5292434/1000000.

Each cycle is enclosed by a Krawczyk parallelogram in the (weak, strong)
eigenframe of the section map; the proof is redone here, independently of
research/validate.py, at a larger radius."""
from fractions import Fraction as Fr
from rigorous_return import *

GAIN = arb(5292434) / 1000000
CH = Chart(GAIN)

# decimal seeds (exact rationals); frames are fixed decimals, not bounds
CYCLES = {
    'saddle': dict(y='7.9825335144698174344478300473727908668', z='1.0075430913449718231528290083883346904',
                   T='16.023373545604183207007906457938727849',
                   u=('0.91832616', '-0.39582453'), s=('0.22309167', '0.97479747'), ru='1e-8', rs='1e-10'),
    'attracting': dict(y='7.9537338741283738286059042836473375246', z='1.0199168363467480703400508733044677400',
                       T='16.046853228079555276360227102448895215',
                       u=('0.9192463', '-0.39368293'), s=('0.22278902', '0.97486668'), ru='1e-8', rs='1e-10'),
}


def frame_mats(c):
    u = [arb(t) for t in c['u']]
    s = [arb(t) for t in c['s']]
    Bm = arb_mat([[u[0], s[0]], [u[1], s[1]]])
    return u, s, Bm, Bm.inv()


def certify_cycle(name, ru=None, rs=None):
    c = CYCLES[name]
    u, s, Bm, Bi = frame_mats(c)
    ru, rs = arb(ru or c['ru']), arb(rs or c['rs'])
    cy = arb(c['y']) - PY
    c0 = [arb(0), cy.mid(), (arb(c['z']) - 1).mid()]
    r0 = [arb(0), arb(0, cy.rad()), arb(0)]
    M0 = arb_mat([[0, 0], [u[0] * ru, s[0] * rs], [u[1] * ru, s[1] * rs]])
    out = first_return(CH, c0, M0, r0, arb(c['T']).mid(), 320)
    D = arb_mat([[out['DP'][a, b] for b in (1, 2)] for a in (1, 2)])
    I2 = arb_mat([[1, 0], [0, 1]])
    J = Bi * (D - I2) * Bm
    C = J.mid().inv()
    L = I2 - C * J
    res = Bi * col([out['Pc'][1, 0] - c0[1], out['Pc'][2, 0] - c0[2]])
    box = col([arb(0, ru), arb(0, rs)])
    img = -C * res + L * box
    ok = abs(img[0, 0]) < ru and abs(img[1, 0]) < rs and rownorm(L) < 1
    need(ok, 'krawczyk', name, img)
    tr = D[0, 0] + D[1, 1]
    large = (tr + (tr * tr - 4 * D.det()).sqrt()) / 2
    # axis-aligned hull of the parallelogram (physical y,z offsets)
    hy = abs(u[0]) * ru + abs(s[0]) * rs
    hz = abs(u[1]) * ru + abs(s[1]) * rs
    return dict(name=name, krawczyk=[str(v) for v in img.entries()], contraction=str(rownorm(L)),
                period=str(out['tau']), multiplier=str(large), DP=str(D),
                hull_y=str(arb(c['y']) + arb(0, hy.upper())), hull_z=str(arb(c['z']) + arb(0, hz.upper())))


if __name__ == '__main__':
    import json, sys, time
    res = {}
    for nm in CYCLES:
        t0 = time.time()
        res[nm] = certify_cycle(nm)
        # the Krawczyk image contains the unique fixed point; certify again on
        # a box containing that image to enclose the multiplier sharply
        inner = certify_cycle(nm, ru='3e-9', rs='1e-13')
        res[nm]['inner'] = inner
        res[nm]['multiplier'] = inner['multiplier']
        res[nm]['seconds'] = round(time.time() - t0, 2)
        print(json.dumps(res[nm]), flush=True)
    lg = res['saddle']['multiplier']
    need(arb(lg) > 1, 'saddle multiplier')
    need(arb(res['attracting']['multiplier']) < 1, 'attracting multiplier')
    print('REFERENCES_PASS')
