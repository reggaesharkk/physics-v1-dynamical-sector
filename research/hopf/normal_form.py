"""Gain-parametric Hopf normal form at common width E = 43/100.

Independent recursion (bordered homological solve, gain-dual arithmetic).
Model: x' = z(1-x) - x, y' = H = (x(10-y) - tanh(y/E))/2,
       z' = e tanh(z/E) H + 1 - z, equilibrium (1/2, p_y, 1).
Centered coordinates u = (x-1/2, y-p_y, z-1).  Complex normal form

    w' = lambda(e) w + sum_{j>=1} C_j(e) w^{j+1} wbar^j ,

with unit Euclidean eigenvector q (first component real positive) and
state = p + w q + conj(w q) + sum X_ij w^i wbar^j.  Every scalar is a pair
(value, d/de) of Acb balls; derivatives are exact first-order jets in e at
e = e_H (no finite differences).  Radial coefficients Re C_j are
gauge dependent for j >= 2 whenever Re C_1 != 0; the gauge is a parameter.
"""
import sys
from fractions import Fraction as F
from flint import arb, acb, ctx

PREC = 320
ctx.prec = PREC
EW = F(43, 100)


class Dl:
    """First-order jet a + b*de over acb."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = a if isinstance(a, acb) else acb(a)
        self.b = b if isinstance(b, acb) else acb(b)

    def __add__(s, o):
        o = lift(o); return Dl(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __sub__(s, o):
        o = lift(o); return Dl(s.a - o.a, s.b - o.b)

    def __rsub__(s, o):
        return lift(o) - s

    def __neg__(s):
        return Dl(-s.a, -s.b)

    def __mul__(s, o):
        o = lift(o); return Dl(s.a * o.a, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def __truediv__(s, o):
        o = lift(o)
        return Dl(s.a / o.a, (s.b * o.a - s.a * o.b) / (o.a * o.a))

    def __rtruediv__(s, o):
        return lift(o) / s

    def conj(s):
        return Dl(s.a.conjugate(), s.b.conjugate())

    def sqrt(s):
        r = s.a.sqrt(); return Dl(r, s.b / (2 * r))


def lift(o):
    return o if isinstance(o, Dl) else Dl(o)


def qb(x):
    x = F(x); return arb(f"{x.numerator}/{x.denominator}")


def equilibrium_y(Eb, nbits=300):
    """Bisection root of (10-y)/4 - tanh(y/E)/2 on [0,10]; returns ball."""
    lo, hi = F(0), F(10)
    f = lambda y: (10 - qb(y)) / 4 - (qb(y) / Eb).tanh() / 2
    assert f(lo) > 0 and f(hi) < 0
    for _ in range(nbits):
        mid = (lo + hi) / 2
        v = f(mid)
        if v > 0:
            lo = mid
        elif v < 0:
            hi = mid
        elif Eb.rad() > 0:
            # width ball: the sign is unresolved within the ball; the root lies in [lo, hi]
            break
        else:
            raise ArithmeticError("bisection unresolved")
    return qb(lo).union(qb(hi))


def solve(M, v):
    """Gaussian elimination over Dl; pivot by largest |midpoint| of value."""
    n = len(v)
    A = [row[:] + [v[i]] for i, row in enumerate(M)]
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(A[i][k].a.mid()))
        A[k], A[piv] = A[piv], A[k]
        if A[k][k].a.contains(0):
            raise ArithmeticError("singular pivot")
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            for j in range(k, n + 1):
                A[i][j] = A[i][j] - f * A[k][j]
    x = [None] * n
    for i in reversed(range(n)):
        s = A[i][n]
        for j in range(i + 1, n):
            s = s - A[i][j] * x[j]
        x[i] = s / A[i][i]
    return x


def setup(E=EW, Ez=None):
    """Equilibrium data.  E is the width of the y-gate, Ez that of the z-gate
    (Ez = E when omitted: common width).  Widths may be rationals or Arb balls."""
    Eb = E if isinstance(E, arb) else qb(E)
    Ezb = Eb if Ez is None else (Ez if isinstance(Ez, arb) else qb(Ez))
    py = equilibrium_y(Eb)
    TP = (py / Eb).tanh()
    CP = 1 - TP * TP
    dlt = (10 - py) / 2            # = TP at the equilibrium
    m = arb(1) / 4 + CP / (2 * Eb)
    t = (1 / Ezb).tanh()
    S = 3 + m
    aH = 2 + 3 * m - 2 * m / S
    eH = 2 * aH / (t * dlt)
    om = (2 * m / S).sqrt()
    return dict(E=Eb, Ez=Ezb, py=py, TP=TP, CP=CP, dlt=dlt, m=m, t=t, S=S, eH=eH, om=om)


def gate_coeffs(v, Eb, N):
    """Taylor coefficients of tanh(v0 + u) - tanh(v0) in u, v = tanh(v0)."""
    c = [acb(v)]
    for n in range(1, N + 1):
        s = acb(1 if n == 1 else 0)
        for i in range(n):
            s -= c[i] * c[n - 1 - i]
        c.append(s / (n * acb(Eb)))
    return c


def normal_form(N=7, gauge="perp", P=None):
    P = P or setup()
    Eb, dlt, m, t = P["E"], P["dlt"], P["m"], P["t"]
    e = Dl(acb(P["eH"]), acb(1))
    lam0 = acb(0, P["om"])
    # dlambda/de from p(lam) = (lam+1)(lam+2)(lam+m) - (e t dlt/2) lam
    aH = P["eH"] * t * dlt / 2
    dp = 3 * lam0 * lam0 + 2 * (3 + m) * lam0 + (2 + 3 * m - aH)
    lam = Dl(lam0, lam0 * (t * dlt / 2) / dp)
    lamb = lam.conj()
    J = [[Dl(-2), Dl(0), Dl(arb(1) / 2)],
         [Dl(dlt), Dl(-m), Dl(0)],
         [e * (t * dlt), e * (-t * m), Dl(-1)]]
    qr = [Dl(1), Dl(dlt) / (lam + m), 2 * (2 + lam)]
    nrm = (qr[0] * qr[0].conj() + qr[1] * qr[1].conj() + qr[2] * qr[2].conj()).sqrt()
    q = [x / nrm for x in qr]
    pl = [2 * (1 + lam), -(e * (t * m)) / (m + lam), Dl(1)]      # p^T J = lam p^T
    # residual checks of eigen-relations (value and derivative)
    for i in range(3):
        r = sum((J[i][k] * q[k] for k in range(3)), Dl(0)) - lam * q[i]
        assert r.a.contains(0) and r.b.contains(0), "right eigvec"
        r = sum((pl[k] * J[k][i] for k in range(3)), Dl(0)) - lam * pl[i]
        assert r.a.contains(0) and r.b.contains(0), "left eigvec"
    ty = gate_coeffs(P["TP"], Eb, N)
    tz = gate_coeffs(t, P.get("Ez", Eb), N)

    X = {(1, 0): q, (0, 1): [x.conj() for x in q]}

    def mul(u, v):
        out = {}
        for (i, j), a in u.items():
            for (k, l), b in v.items():
                if i + j + k + l <= N:
                    key = (i + k, j + l)
                    out[key] = out.get(key, Dl(0)) + a * b
        return out

    def gate(u, c):
        out, pw = {}, {(0, 0): Dl(1)}
        for n in range(1, N + 1):
            pw = mul(pw, u)
            for k, a in pw.items():
                out[k] = out.get(k, Dl(0)) + c[n] * a
        return out

    C = {}
    for n in range(2, N + 1):
        x, y, z = ({k: v[i] for k, v in X.items()} for i in range(3))
        xz, xy = mul(x, z), mul(x, y)
        gy, gz = gate(y, ty), gate(z, tz)
        # nonlinear part of H: -(x*y)/2 - (gy - linear)/2 ; linear part handled by J
        Hfull = {}
        for k in set(x) | set(y) | set(xy) | set(gy):
            Hfull[k] = (Dl(dlt) * x.get(k, Dl(0)) - y.get(k, Dl(0)) / 4
                        - (xy.get(k, Dl(0)) + gy.get(k, Dl(0))) / 2)
        prod = mul(gz, Hfull)
        for j in range(n // 2 + 1):
            i = n - j
            key = (i, j)
            Bn = -(xy.get(key, Dl(0)) + gy.get(key, Dl(0))) / 2
            rhs = [-xz.get(key, Dl(0)), Bn, e * t * Bn + e * prod.get(key, Dl(0))]
            for r, c in C.items():
                if j >= r and (i - r, j - r) in X:
                    f = (i - r) * c + (j - r) * c.conj()
                    rhs = [u - f * v for u, v in zip(rhs, X[(i - r, j - r)])]
            L = i * lam + j * lamb
            A = [[(L if a == b else Dl(0)) - J[a][b] for b in range(3)] for a in range(3)]
            if i - j == 1:
                if gauge == "perp":
                    Mb = [A[0] + [q[0]], A[1] + [q[1]], A[2] + [q[2]], pl + [Dl(0)]]
                else:   # gauge 'x0': first component of X_ij is zero
                    Mb = [A[0] + [q[0]], A[1] + [q[1]], A[2] + [q[2]],
                          [Dl(1), Dl(0), Dl(0), Dl(0)]]
                sol = solve(Mb, rhs + [Dl(0)])
                vec, C[j] = sol[:3], sol[3]
            else:
                vec = solve(A, rhs)
            X[key] = vec
            if i != j:
                X[(j, i)] = [v.conj() for v in vec]
    return dict(P=P, lam=lam, q=q, C=C, X=X)


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for g in ("perp", "x0"):
        R = normal_form(N, g)
        om = R["P"]["om"]
        print("gauge", g)
        print(" e_H", R["P"]["eH"].str(30), " omega", om.str(30))
        print(" Re lam'", R["lam"].b.real.str(30))
        for j, c in sorted(R["C"].items()):
            print(f" Re C{j} ", c.a.real.str(25), " d/de ", c.b.real.str(20),
                  "  l%d" % j, (c.a.real / om).str(25))
