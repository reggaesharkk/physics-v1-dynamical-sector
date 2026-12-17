"""Audit of the Hopf/Bautin normal form at common width E = 43/100.

Certified (Arb balls): e_H, omega, Re lambda'(e_H), Re C_j and d Re C_j/de
for j <= 4 in two gauges; agreement of l1 with the archived Kuznetsov-formula
enclosure; blow-up chart jets c(0), T(0), kappa, h''(0).
Numerical (mpmath, not certified): truncated-radial-equation fold
predictions compared with the certified fold f of research/slab.
Writes nf_audit.json.
"""
import json, sys, time, hashlib, os
from fractions import Fraction as F
import mpmath as mp
from flint import arb, acb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normal_form import normal_form, setup

ORDER = 9
FOLD = arb("5.29242459657590115242906477119") + arb("0", "2e-28")
ARCHIVE_L1 = arb("0.0036746618373835176045583366118702939280535421507003") + arb(0, "1.31e-53")
ARCHIVE_EH = arb("5.292442193872439706831870138717356864749") + arb(0, "4.16e-40")
BAUTIN_L2_HIST = "-1.01 +/- 3.01e-3 (on E in [0.431106008887, 0.431106009484])"
BAUTIN_CROSS_HIST = "0.0743672 +/- 2.38e-8 (same E bracket)"


def s(b, n=30):
    return b.str(n, radius=True)


def chart_jets(R):
    q = [x.a for x in R["q"]]
    w = acb(0, 1)
    yv, zv = 2 * (w * q[1]).real, 2 * (w * q[2]).real
    xv = 2 * (w * q[0]).real
    if yv > 0:
        yv, zv = -yv, -zv
    assert xv.contains(0)
    kap = -yv
    c0 = zv / kap
    a = R["C"][1].a.real
    lame = R["lam"].b.real
    h2 = -a / (lame * kap * kap)
    return dict(kappa=kap, c0=c0, T0=2 * arb.pi() / R["P"]["om"], h2=h2, hpp0=2 * h2)


def predictions(R):
    mp.mp.dps = 40
    v = lambda b: mp.mpf(b.mid().str(45, radius=False).strip("[]"))
    P = R["P"]
    eH, m, t, dl = v(P["eH"]), v(P["m"]), v(P["t"]), v(P["dlt"])
    f = v(FOLD)

    def mu(e):
        a = e * t * dl / 2
        r = mp.polyroots([1, 3 + m, 2 + 3 * m - a, 2 * m], maxsteps=200, extraprec=200)
        return max(mp.re(x) for x in r)
    C = {j: (v(c.a.real), v(c.b.real)) for j, c in R["C"].items()}
    lame = v(R["lam"].b.real)
    gap = eH - f
    out = {"validated_gap_eH_minus_f": mp.nstr(gap, 20)}
    a, b = C[1][0], C[2][0]
    d0 = a * a / (4 * abs(b) * lame)
    out["leading"] = dict(gap=mp.nstr(d0, 16), rel=mp.nstr((d0 - gap) / gap, 6))
    for K in (2, 3, 4):
        for dep in (False, True):
            def G(rho, e):
                acc = mu(e)
                for j in range(1, K + 1):
                    acc += (C[j][0] + (C[j][1] * (e - eH) if dep else 0)) * rho ** j
                return acc
            sol = mp.findroot(lambda r, e: [G(r, e), mp.diff(lambda x: G(x, e), r)],
                              (a / (2 * abs(b)), eH - d0))
            d = eH - sol[1]
            out[f"K{K}_{'gain_dependent' if dep else 'frozen'}"] = dict(
                gap=mp.nstr(d, 16), rel=mp.nstr((d - gap) / gap, 6), rho=mp.nstr(sol[0], 10))
    return out


def main():
    t0 = time.time()
    res = {"width": "43/100", "order": ORDER, "gauges": {}}
    for g in ("perp", "x0"):
        R = normal_form(ORDER, g)
        P, om = R["P"], R["P"]["om"]
        if g == "perp":
            assert P["eH"].overlaps(ARCHIVE_EH), "e_H mismatch with archive"
            l1 = R["C"][1].a.real / om
            assert l1.overlaps(ARCHIVE_L1), "l1 mismatch with archived Kuznetsov enclosure"
            assert l1 > 0 and R["lam"].b.real > 0
            assert (R["C"][2].a.real / om) < 0
            res.update(e_H=s(P["eH"]), omega=s(om), p_y=s(P["py"]), m=s(P["m"]),
                       re_lambda_prime=s(R["lam"].b.real),
                       third_eigenvalue=s(-(3 + P["m"])),
                       l1=s(l1), l1_archive_overlap=True,
                       chart={k: s(v) for k, v in chart_jets(R).items()})
        res["gauges"][g] = {f"C{j}": dict(re=s(c.a.real), im=s(c.a.imag),
                                           d_re_de=s(c.b.real), l=s(c.a.real / om))
                            for j, c in sorted(R["C"].items())}
        res["gauges"][g]["prediction_numerical"] = predictions(R)
    a, b = (res["gauges"][g]["C2"]["re"] for g in ("perp", "x0"))
    res["re_C2_gauge_agreement"] = arb(a.split("+/-")[0].strip("[ ")).overlaps(arb(b.split("+/-")[0].strip("[ ")))
    res["historical"] = dict(l2_bautin=BAUTIN_L2_HIST, crossing_bautin=BAUTIN_CROSS_HIST)
    res["fold_certified"] = s(FOLD)
    res["runtime_s"] = round(time.time() - t0, 2)
    res["source_sha256"] = {n: hashlib.sha256(open(os.path.join(os.path.dirname(__file__), n), "rb").read()).hexdigest()
                            for n in ("normal_form.py", "nf_audit.py")}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nf_audit.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))
    print("PASS")


if __name__ == "__main__":
    main()
