"""Probe (not part of the certificate): exclusion near p in the rescaled chart
q = p + delta xi, delta in [0, delta0]."""
import exclusion as EX
from exclusion import *


def near_p_cell(delta0, sg0=Fr(1, 2), sg1=Fr(1), c0f=Fr(0), c1f=Fr(1), steps=640):
    t0 = time.time()
    up, lo = EX.CONE[('P-', 'upper')][1] / PIECE, EX.CONE[('P-', 'lower')][1] / PIECE
    ca, cb = lo + c0f * (up - lo), lo + c1f * (up - lo)
    cm, hc = (ca + cb) / 2, (cb - ca) / 2
    dl = F2a(delta0) * (arb(0, 1) + 1) / 2
    ch = Chart(GAIN, dl)
    sm, sh = (sg0 + sg1) / 2, (sg1 - sg0) / 2
    c0 = [arb(0), -F2a(sm), F2a(sm * cm)]
    r0 = [arb(0), arb(0), arb(0)]
    M0 = arb_mat([[0, 0], [-F2a(sh), 0], [F2a(sh * cm), F2a(sg1 * hc)]])
    _, _, T1, DPn = ret(8 - 1e-5, 1 + float(cm) * 1e-5)
    _, _, T2, _ = ret(8 - 2e-5, 1 + float(cm) * 2e-5)
    T = 2 * T1 - T2
    l = lrow(DPn)
    la = [F2a(l[0]), F2a(l[1])]
    out = first_return(ch, c0, M0, r0, arb(T), steps)
    DP, Pc = out['DP'], out['Pc']
    DM = DP * M0
    U = arb(0, 1)
    G = la[0] * (Pc[1, 0] - c0[1]) + la[1] * (Pc[2, 0] - c0[2])
    parts = []
    for j in range(2):
        g = (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j]))
        parts.append(g.str(3))
        G += g * U
    return dict(G=G.mid().str(5, radius=False), rad=G.rad().str(3, radius=False), parts=parts,
                Zx=out['Z'][0, 0].str(3), sec=round(time.time() - t0, 1))


if __name__ == '__main__':
    EX.init()
    d0 = Fr(sys.argv[1]); ns = int(sys.argv[2]); nc = int(sys.argv[3])
    print(near_p_cell(d0, Fr(1, 2), Fr(1, 2) + Fr(1, 2 * ns), Fr(0), Fr(1, nc)))
