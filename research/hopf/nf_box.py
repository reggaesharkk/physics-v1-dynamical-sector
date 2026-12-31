"""Hopf surface over a box of the two gate widths (COMPUTER-ASSISTED, Arb).

Parameters: gain e, y-gate width E_y, z-gate width E_z.  On every closed
sub-box Q of the width box W (rational endpoints, Arb balls)
the script encloses, uniformly in (E_y, E_z) in Q:

  e_H(E_y, E_z)                  closed form 2 a_H/(t TP), a_H = 2 + 3m - 2m/(3+m)
  omega, third eigenvalue        -(3+m) < 0
  Re lambda'(e_H) > 0            transversal crossing
  l1 = Re C1/omega > 0           subcritical
  l2 = Re C2/omega < 0           (C2 in the gauge X_21 perp p; Re C2 is gauge
                                  independent only when Re C1 = 0, it is used
                                  here as the Bautin sign indicator only)

The y-gate width enters only through sech^2(p_y/E_y) ~ e^-37, so E_y is
taken as one ball [2/5, 23/50]; E_z in [429/1000, 431/1000] is bisected
adaptively until every piece passes.  Usage: python nf_box.py
Writes nf_box.json and prints NF_BOX_PASS when every piece passes.
"""
import json, os, sys, time
from fractions import Fraction as F
from flint import arb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normal_form import normal_form, setup

def fb(lo, hi):
    a = arb(f"{lo.numerator}/{lo.denominator}")
    b = arb(f"{hi.numerator}/{hi.denominator}")
    return a.union(b)


def s(x, n=12):
    return x.str(n, radius=True)


def piece(ey, ez):
    P = setup(fb(*ey), fb(*ez))
    R = normal_form(5, "perp", P)
    om = P["om"]
    l1 = R["C"][1].a.real / om
    l2 = R["C"][2].a.real / om
    rl = R["lam"].b.real
    third = -(3 + P["m"])
    ok = bool(l1 > 0 and l2 < 0 and rl > 0 and third < 0 and P["eH"] > 0)
    lo = lambda x: x.lower().str(15, radius=False)
    hi = lambda x: x.upper().str(15, radius=False)
    return dict(ey=[str(ey[0]), str(ey[1])], ez=[str(ez[0]), str(ez[1])], ok=ok,
                eH=[lo(P["eH"]), hi(P["eH"])], l1=[lo(l1), hi(l1)], l2=[lo(l2), hi(l2)],
                re_lambda_prime=[lo(rl), hi(rl)], third=[lo(third), hi(third)], omega=s(om))


EY = (F(2, 5), F(23, 50))            # y-gate width range
EZ = (F(429, 1000), F(431, 1000))    # z-gate width range


def main(ey=EY, ez=EZ, start=200, min_w=F(1, 10**9)):
    t0 = time.time()
    todo = [(ez[0] + (ez[1] - ez[0]) * F(i, start), ez[0] + (ez[1] - ez[0]) * F(i + 1, start)) for i in range(start)]
    out, bad = [], []
    while todo:
        a, b = todo.pop(0)
        p = piece(ey, (a, b))
        if p["ok"]:
            out.append(p)
        elif b - a > min_w:
            m = (a + b) / 2
            todo[:0] = [(a, m), (m, b)]
        else:
            bad.append(p)
    out.sort(key=lambda p: F(p["ez"][0]))
    if not bad:
        for u, v in zip(out, out[1:]):
            assert F(u["ez"][1]) == F(v["ez"][0]), "gap in the E_z cover"
        assert F(out[0]["ez"][0]) == ez[0] and F(out[-1]["ez"][1]) == ez[1], "E_z cover ends"
    res = dict(E_y=[str(ey[0]), str(ey[1])], E_z=[str(ez[0]), str(ez[1])], n_pieces=len(out), failing=len(bad),
               eH_range=[min((p["eH"][0] for p in out), key=F), max((p["eH"][1] for p in out), key=F)],
               l1_lower_min=min((p["l1"][0] for p in out), key=F),
               l2_upper_max=max((p["l2"][1] for p in out), key=F),
               re_lambda_prime_lower_min=min((p["re_lambda_prime"][0] for p in out), key=F),
               runtime_s=round(time.time() - t0, 1), pieces=out)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nf_box.json"), "w"), indent=0)
    print({k: v for k, v in res.items() if k != "pieces"})
    print("NF_BOX_PASS" if not bad else "NF_BOX_FAIL")


if __name__ == "__main__":
    main()
