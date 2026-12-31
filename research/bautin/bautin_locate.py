"""The Bautin surface E_z = E_B(E_y) over E_y in [2/5, 23/50] (Arb).

Normal form of the Hopf point on the Hopf surface kappa = kappa_H(E_y), with
the widths separated: E_y enters as one ball (p_y, the y-gate), E_z as a
first-order jet (acb_series, cap 2), so every coefficient comes with its
E_z-derivative along the Hopf surface.  The homological recursion is that of
research/bautin.py (equal-width path, historical); the only changes are the
two widths and the equilibrium identity delta = (10 - p_y)/2 = tanh(p_y/E_y),
which is used in place of the bisection bracket of p_y.

Certified (BAUTIN_LOCATE_PASS):
  (L1) p_y in [8, 8 + 1e-13] for every E_y in the ball (sign change);
  (L2) on N = [431041/10^6, 4312/10^4], in pieces: d l1/d E_z < 0,
       l2 < 0, d Re(lambda)/d kappa > 0, third eigenvalue < 0;
  (L3) l1(E_lo) > 0 > l1(E_hi) for two rationals E_lo < E_hi, uniformly
       over the E_y ball.
Hence for every E_y in [2/5, 23/50] exactly one E_z = E_B(E_y) in N has
l1 = 0; it lies in [E_lo, E_hi]; l1 > 0 below it and l1 < 0 above it; and
the Bautin point is nondegenerate (l2 < 0) and regular (the map
(kappa, E_z) -> (Re lambda, l1) has Jacobian determinant
(d Re lambda/d kappa)(d l1/d E_z) != 0, because Re lambda does not depend on
E_z at fixed kappa, Lemma W).  Kuznetsov (2004), Theorem 8.2.
Cross-checks (no proof weight): l1 against research/hopf/nf_box.piece (an
independent implementation, research/hopf/normal_form.py) at sample points,
and the zero against the historical equal-width bracket of research/bautin.log.

Usage: python bautin_locate.py   -> bautin_locate.json, prints BAUTIN_LOCATE_PASS
"""
import json, os, sys, time
from decimal import Decimal, Context, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from flint import arb, acb, acb_series as D, ctx

ctx.prec = 512
ctx.cap = 2
HERE = os.path.dirname(os.path.abspath(__file__))
EY = (F(2, 5), F(23, 50))
N = (F(431041, 10**6), F(4312, 10**4))
PY_HI = F(8) + F(1, 10**13)



def ostr(v, side, n=12):
    """the exact Arb point v (radius 0) as a decimal string with n significant
    digits, rounded down (side 'lo') or up (side 'hi'); checked exactly"""
    assert v.rad() == 0
    m, e = (int(t) for t in v.mid().man_exp())
    q = F(m) * F(2) ** e
    if q == 0:
        return '0'
    ctx_d = Context(prec=4 * (len(str(abs(q.numerator))) + len(str(q.denominator))) + 20)
    d = ctx_d.divide(Decimal(q.numerator), Decimal(q.denominator))
    assert F(d) == q                      # a dyadic rational has a finite decimal expansion
    k = n - 1 - d.adjusted()
    r = d.quantize(Decimal(1).scaleb(-k), rounding=ROUND_FLOOR if side == 'lo' else ROUND_CEILING,
                   context=ctx_d)
    assert (F(r) <= q) if side == 'lo' else (F(r) >= q)
    return str(r)

def qb(x):
    x = F(x)
    return arb(x.numerator) / x.denominator


def ball(lo, hi):
    a, b = qb(lo), qb(hi)
    return a.union(b)


def tanh(x):
    y = (2 * x).exp()
    return (y - 1) / (y + 1)


def bar(x):
    return D([x[j].conjugate() for j in range(2)])


def equilibrium_bracket(Ey=None):
    """(10 - y)/4 - tanh(y/E_y)/2 changes sign on [8, 8 + 1e-13] for every E_y in
    [2/5, 23/50]; tanh(y/E_y) is decreasing in E_y, so the endpoint values bound it
    (Arb's tanh of a wide ball is too crude)."""
    e1, e2 = qb(EY[0]), qb(EY[1])
    f_lo = (10 - qb(8)) / 4 - (qb(8) / e1).tanh() / 2           # min over E_y at y = 8
    f_hi = (10 - qb(PY_HI)) / 4 - (qb(PY_HI) / e2).tanh() / 2   # max over E_y at y = 8 + 1e-13
    if not (f_lo > 0 and f_hi < 0):
        raise ArithmeticError('p_y bracket')
    return arb(8).union(qb(PY_HI))


def gate_y():
    """tanh(p_y/E_y) and sech^2(p_y/E_y) over the E_y ball: monotone in x = p_y/E_y,
    x in [8/(23/50), (8 + 1e-13)/(2/5)], so endpoint values bound them."""
    x_lo, x_hi = qb(8) / qb(EY[1]), qb(PY_HI) / qb(EY[0])
    tv = x_lo.tanh().union(x_hi.tanh())
    cp = (1 / x_hi.cosh() ** 2).union(1 / x_lo.cosh() ** 2)
    return tv, cp


def coefficients(Ey, Ez):
    """Normal-form data on the Hopf surface for the E_y ball Ey and the E_z ball Ez:
    returns (l1, dl1/dEz, l2, dl2/dEz, dRe(lambda)/dkappa, third eigenvalue, omega),
    each an arb ball valid for every (E_y, E_z) in the balls."""
    H = equilibrium_bracket(Ey)
    ey = D([acb(Ey), acb(0)])
    ez = D([acb(Ez), acb(1)])
    h = D([acb(H), acb(0)])
    # gates at the equilibrium with Arb's monotone tanh (a quotient of exponentials
    # over the wide E_y ball loses all precision); s carries its exact E_z-derivative
    tv, cp = gate_y()                                  # tanh and sech^2 of p_y/E_y
    t = D([acb(tv), acb(0)])
    sv = (1 / Ez).tanh()
    s = D([acb(sv), acb(-(1 - sv * sv) / (Ez * Ez))])
    m = D([acb(1)]) / 4 + D([acb(cp), acb(0)]) / (2 * ey)
    delta = t                       # (10 - p_y)/2 = tanh(p_y/E_y) at the equilibrium
    S = 3 + m
    w = (2 * m / S).sqrt()
    iw = w * acb(0, 1)
    gain = 6 * (2 + m) * (1 + m) / (delta * S * s)      # e_H; kappa_H = gain * s
    eff = gain * s
    q = [D([1]), delta / (m + iw), 2 * (2 + iw)]
    norm = sum(x * bar(x) for x in q).sqrt()
    q = [x / norm for x in q]
    X = {(1, 0): q, (0, 1): list(map(bar, q))}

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

    C = {}
    for n in range(2, 6):
        x, y, z = ({k: v[i] for k, v in X.items()} for i in range(3))
        xy, xz = mul(x, y), mul(x, z)
        ty = gate(y, t, ey)
        dy = {k: delta * x[k] - y[k] / 4 - (xy.get(k, 0) + ty[k]) / 2 for k in X}
        prod = mul(gate(z, s, ez), dy)
        for j in range(n // 2 + 1):
            i = n - j
            key = i, j
            B = -(xy.get(key, 0) + ty[key]) / 2
            rhs = [-xz[key], B, eff * B + gain * prod[key]]
            for r, c in C.items():
                if j >= r and (i - r, j - r) in X:
                    factor = (i - r) * c + (j - r) * bar(c)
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
                X[j, i] = list(map(bar, vec))
    l1 = C[1] / w
    l2 = C[2] / w
    # d Re(lambda)/d e at the Hopf point (research/bautin.py) divided by d kappa/d e = s
    cross = (delta * S / (4 * (S * S + w * w)))[0].real
    third = -(3 + m)[0].real
    return dict(l1=l1[0].real, dl1=l1[1].real, l2=l2[0].real, dl2=l2[1].real,
                cross=cross, third=third, omega=w[0].real, kappa_H=eff[0].real)


def hstr(x, n=20):
    return x.str(n, radius=True)


def main():
    t0 = time.time()
    Ey = ball(*EY)
    out = dict(E_y=[str(EY[0]), str(EY[1])], N=[str(N[0]), str(N[1])], prec=ctx.prec)
    # (L3) bracket of the zero: bisection in E_z on rationals, point E_z, E_y ball
    lo, hi = F(4311059, 10**7), F(4311062, 10**7)
    clo, chi = coefficients(Ey, qb(lo)), coefficients(Ey, qb(hi))
    assert clo['l1'] > 0 and chi['l1'] < 0, 'initial bracket'
    steps = 0
    while hi - lo > F(1, 10**15):
        mid = (lo + hi) / 2
        mid = F(round(mid * 10**18), 10**18)
        v = coefficients(Ey, qb(mid))['l1']
        if v > 0:
            lo = mid
        elif v < 0:
            hi = mid
        else:
            break
        steps += 1
    clo, chi = coefficients(Ey, qb(lo)), coefficients(Ey, qb(hi))
    assert clo['l1'] > 0 and chi['l1'] < 0
    out['bracket'] = dict(E_lo=str(lo), E_hi=str(hi), width=float(hi - lo), steps=steps,
                          l1_at_E_lo=[clo['l1'].lower().str(6, radius=False), clo['l1'].upper().str(6, radius=False)],
                          l1_at_E_hi=[chi['l1'].lower().str(6, radius=False), chi['l1'].upper().str(6, radius=False)])
    # (L2) monotonicity and nondegeneracy over N in pieces (adaptive bisection)
    w0 = F(1, 10**6)
    n = int((N[1] - N[0]) / w0)
    todo = [(N[0] + i * w0, N[0] + (i + 1) * w0) for i in range(n)]
    if todo[-1][1] < N[1]:
        todo.append((todo[-1][1], N[1]))
    pieces, worst = [], dict(dl1=None, l2=None, cross=None, third=None)
    while todo:
        a, b = todo.pop(0)
        c = coefficients(Ey, ball(a, b))
        ok = c['dl1'] < 0 and c['l2'] < 0 and c['cross'] > 0 and c['third'] < 0
        if not ok:
            if b - a < F(1, 10**10):
                raise ArithmeticError('piece %s %s not certified' % (a, b))
            mid = (a + b) / 2
            todo[:0] = [(a, mid), (mid, b)]
            continue
        pieces.append(dict(E_z=[str(a), str(b)], l1=hstr(c['l1'], 12), dl1=hstr(c['dl1'], 12),
                           l2=hstr(c['l2'], 12), cross=hstr(c['cross'], 12)))
        for k, better in (('dl1', 'upper'), ('l2', 'upper'), ('cross', 'lower'), ('third', 'upper')):
            v = getattr(c[k], better)()
            if worst[k] is None or (v > worst[k] if better == 'upper' else v < worst[k]):
                worst[k] = v
    if [p['E_z'][0] for p in pieces][0] != str(N[0]) or pieces[-1]['E_z'][1] != str(N[1]) or \
            any(p['E_z'][1] != q['E_z'][0] for p, q in zip(pieces, pieces[1:])):
        raise ArithmeticError('pieces do not tile N')
    out['pieces'] = pieces
    out['n_pieces'] = len(pieces)
    # exact Arb endpoints as decimal strings rounded outward (Arb's str rounds to
    # nearest, which can be inward in the last digit: FAILED.md B25)
    out['sup_dl1'] = ostr(worst['dl1'], 'hi')
    out['sup_l2'] = ostr(worst['l2'], 'hi')
    out['inf_dRelambda_dkappa'] = ostr(worst['cross'], 'lo')
    out['sup_third_eigenvalue'] = ostr(worst['third'], 'hi')
    # data at the bracket (for the s-chart cross-checks and the documents)
    cb = coefficients(Ey, ball(lo, hi))
    out['at_E_B'] = {k: hstr(v, 16) for k, v in cb.items()}
    # cross-checks, no proof weight
    xc = {}
    try:
        sys.path.insert(0, os.path.join(HERE, '..', 'hopf'))
        from nf_box import piece
        for ez in (F(431041, 10**6), F(4311, 10**4), F(4312, 10**4)):
            r = piece(EY, (ez, ez))
            mine = coefficients(Ey, qb(ez))['l1']
            other = arb(r['l1'][0]).union(arb(r['l1'][1]))
            xc[str(ez)] = dict(this=hstr(mine, 15), nf_box=r['l1'], overlap=bool(other.overlaps(mine)))
    except Exception as ex:                      # the cross-check is informative only
        xc['error'] = repr(ex)[:200]
    hist = (F(431106008887, 10**12), F(431106009484, 10**12))
    xc['historical_equal_width_bracket'] = [str(hist[0]), str(hist[1])]
    xc['inside_historical'] = bool(hist[0] <= lo and hi <= hist[1])
    out['cross_checks'] = xc
    out['sec'] = round(time.time() - t0, 1)
    json.dump(out, open(os.path.join(HERE, 'bautin_locate.json'), 'w'), indent=1)
    print('E_B in [%s, %s] (width %.2e); sup dl1/dEz %s; sup l2 %s; inf dRe/dkappa %s; pieces %d; %.0f s'
          % (lo, hi, float(hi - lo), out['sup_dl1'], out['sup_l2'], out['inf_dRelambda_dkappa'],
             len(pieces), out['sec']))
    print('cross-checks', json.dumps(xc)[:400])
    print('BAUTIN_LOCATE_PASS')


if __name__ == '__main__':
    main()
