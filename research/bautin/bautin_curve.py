"""Nondegeneracy of the whole Bautin curve E_z = E_B(E_y), E_y in (0, 23/50] (Arb).

bautin_locate.py certifies l2 < 0 and the transversality for E_y in
[2/5, 23/50]; Proposition G (l1_structure.py) shows that for every E_y in
(0, 23/50] the only zero of l1 lies in the bracket [E_lo, E_hi].  This
script evaluates the homological recursion of bautin_locate.coefficients
(unchanged, the recursion of research/bautin.py) with the y-gate entered
through its Taylor coefficients at p_y as balls valid for every E_y in
(0, 23/50]:

    T^(n)(p_y) = R_n(t) (1 - t^2)/E_y^n,  t = tanh(p_y/E_y) in [tanh(8/E_max), 1],
    R_1 = 1, R_2 = -2t, R_3 = -2(1 - 3t^2), R_4 = 8t(2 - 3t^2), R_5 = 8(2 - 15t^2 + 15t^4),

so |T^(n)(p_y)|/n! <= max|R_n| sech^2(8/E_max)/(n! E_max^n) (p_y >= 8, and
sech^2(8/E) E^-n is increasing in E on (0, E_max] for n <= 5), and
(10 - p_y)/2 = t, T'(p_y) >= 0.  E_z is the bracket [E_lo, E_hi] of
bautin_locate.json as a first-order jet.  Certified (BA_BAUTIN_CURVE_PASS):
l2 < 0, dl1/dE_z < 0, dRe(lambda)/dkappa > 0 and third eigenvalue < 0 at
every (E_y, E_z) with E_y in (0, 23/50] and E_z in [E_lo, E_hi]; and, as
consistency checks, the mean value form of l1 on the bracket contains 0, and
on E_y in [2/5, 23/50] every enclosure overlaps that of bautin_locate.
Usage: python bautin_curve.py  -> bautin_curve.json, prints BA_BAUTIN_CURVE_PASS"""
import json, math, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bautin_locate as BL                 # noqa: E402
from flint import arb, acb, acb_series as D, ctx   # noqa: E402

EY_MAX = F(23, 50)


def ydata5():
    """t = (10 - p_y)/2 = tanh(p_y/E_y) and the balls of T^(n)(p_y)/n!, n = 1..5"""
    E = BL.qb(EY_MAX)
    v = BL.qb(8) / E
    tlo = v.tanh()
    t = tlo.union(arb(1))
    sig = 1 / v.cosh() ** 2                                  # sech^2(8/E_max)
    R = [arb(1), -2 * t, -2 * (1 - 3 * t * t), 8 * t * (2 - 3 * t * t), 8 * (2 - 15 * t * t + 15 * t ** 4)]
    c = []
    for n in range(1, 6):
        b = abs(R[n - 1]).upper() * sig / (math.factorial(n) * E ** n)
        c.append(arb(0).union(b) if n == 1 else arb(0, b.upper()))
    return t, c


def coefficients_data(Ez, yc_override=None):
    """bautin_locate.coefficients with the y-gate data of ydata5 in place of the
    E_y ball (the recursion itself is copied unchanged); yc_override: hostile
    controls only"""
    t_b, yc = ydata5()
    if yc_override is not None:
        yc = yc_override
    ez = D([acb(Ez), acb(1)])
    t = D([acb(t_b), acb(0)])
    sv = (1 / Ez).tanh()
    s = D([acb(sv), acb(-(1 - sv * sv) / (Ez * Ez))])
    m = D([acb(1)]) / 4 + D([acb(yc[0]), acb(0)]) / 2      # (1/2 + T')/2
    delta = t
    S = 3 + m
    w = (2 * m / S).sqrt()
    iw = w * acb(0, 1)
    gain = 6 * (2 + m) * (1 + m) / (delta * S * s)
    eff = gain * s
    q = [D([1]), delta / (m + iw), 2 * (2 + iw)]
    norm = sum(x * BL.bar(x) for x in q).sqrt()
    q = [x / norm for x in q]
    X = {(1, 0): q, (0, 1): list(map(BL.bar, q))}

    def mul(u, v):
        out = {}
        for (i, j), x in u.items():
            for (k, l), y in v.items():
                if i + j + k + l <= 5:
                    key = i + k, j + l
                    out[key] = out.get(key, 0) + x * y
        return out

    def gate(u, v, eps):
        """tanh((c + u)/eps) - tanh(c/eps) to order 5 in u, v = tanh(c/eps)."""
        coeff = [v]
        out = {}
        power = {(0, 0): D([1])}
        for n in range(1, 6):
            coeff.append(((n == 1) * 1 - sum(coeff[i] * coeff[n - 1 - i] for i in range(n))) / (n * eps))
            power = mul(power, u)
            for key, x in power.items():
                out[key] = out.get(key, 0) + coeff[n] * x
        return out

    def gate_y(u):
        """T(p_y + u) - T(p_y) to order 5 in u, with the coefficient balls yc"""
        out = {}
        power = {(0, 0): D([1])}
        for n in range(1, 6):
            power = mul(power, u)
            for key, x in power.items():
                out[key] = out.get(key, 0) + D([acb(yc[n - 1]), acb(0)]) * x
        return out

    C = {}
    for n in range(2, 6):
        x, y, z = ({k: v[i] for k, v in X.items()} for i in range(3))
        xy, xz = mul(x, y), mul(x, z)
        ty = gate_y(y)
        dy = {k: delta * x[k] - y[k] / 4 - (xy.get(k, 0) + ty[k]) / 2 for k in X}
        prod = mul(gate(z, s, ez), dy)
        for j in range(n // 2 + 1):
            i = n - j
            key = i, j
            B = -(xy.get(key, 0) + ty[key]) / 2
            rhs = [-xz[key], B, eff * B + gain * prod[key]]
            for r, c in C.items():
                if j >= r and (i - r, j - r) in X:
                    factor = (i - r) * c + (j - r) * BL.bar(c)
                    rhs = [u - factor * v for u, v in zip(rhs, X[i - r, j - r])]
            L = (i - j) * iw

            def residual(v):
                return v[2] + 2 * (1 + L) * v[0] - eff * m * v[1] / (m + L)
            if i - j == 1:
                c = residual(rhs) / residual(q)
                C[j] = c
                rhs = [u - c * v for u, v in zip(rhs, q)]
                u = D([0])
            else:
                u = residual(rhs) / (2 * (1 + L) * (2 + L) - eff * delta * L / (m + L))
            vec = [u, (rhs[1] + delta * u) / (m + L), 2 * ((2 + L) * u - rhs[0])]
            X[key] = vec
            if i != j:
                X[j, i] = list(map(BL.bar, vec))
    l1 = C[1] / w
    l2 = C[2] / w
    cross = (delta * S / (4 * (S * S + w * w)))[0].real
    third = -(3 + m)[0].real
    return dict(l1=l1[0].real, dl1=l1[1].real, l2=l2[0].real, dl2=l2[1].real,
                cross=cross, third=third, omega=w[0].real, kappa_H=eff[0].real)


def main(bracket=None, yc_override=None):
    """bracket, yc_override: replaced only by the hostile controls of negative_tests_b.py"""
    loc = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    El, Eh = (F(loc['bracket']['E_lo']), F(loc['bracket']['E_hi'])) if bracket is None else bracket
    t_b, yc = ydata5()
    r = coefficients_data(BL.ball(El, Eh), yc_override)
    if not (r['l2'] < 0 and r['dl1'] < 0 and r['cross'] > 0 and r['third'] < 0):
        raise AssertionError('Bautin curve nondegeneracy not certified: %s' % {k: BL.hstr(v, 8) for k, v in r.items()})
    # mean value form of l1 on the bracket: it must contain 0 (Proposition G puts the zero there)
    mid = (El + Eh) / 2
    l1_mv = coefficients_data(BL.qb(mid), yc_override)['l1'] + r['dl1'] * arb(0, BL.qb((Eh - El) / 2))
    if not l1_mv.contains(0):
        raise AssertionError('l1 (mean value form) on the bracket does not contain 0')
    # consistency with bautin_locate.json at the bracket (E_y in [2/5, 23/50])
    ref = BL.coefficients(BL.ball(*BL.EY), BL.ball(El, Eh))
    ok = all(r[k].overlaps(ref[k]) for k in ('l1', 'dl1', 'l2', 'cross', 'third'))
    if not ok:
        raise AssertionError('inconsistent with bautin_locate on [2/5, 23/50]')
    return dict(E_y=['0', str(EY_MAX)], E_z=[str(El), str(Eh)], prec=ctx.prec,
                y_data=dict(t=BL.hstr(t_b, 18), Taylor=[BL.hstr(x, 3) for x in yc]),
                l1=BL.hstr(r['l1'], 8), l1_mean_value=BL.hstr(l1_mv, 8), dl1=BL.hstr(r['dl1'], 12), l2=BL.hstr(r['l2'], 12),
                dl2=BL.hstr(r['dl2'], 10), cross=BL.hstr(r['cross'], 14), third=BL.hstr(r['third'], 14),
                omega=BL.hstr(r['omega'], 14), kappa_H=BL.hstr(r['kappa_H'], 14),
                sup_l2=r['l2'].upper().str(12), sup_dl1=r['dl1'].upper().str(12),
                consistent_with_locate_on_2_5_23_50=ok)


if __name__ == '__main__':
    t0 = time.time()
    o = main()
    print('time %.1f s' % (time.time() - t0))
    json.dump(o, open(os.path.join(HERE, 'bautin_curve.json'), 'w'), indent=1)
    print(json.dumps(o, indent=1))
    print('BA_BAUTIN_CURVE_PASS')
