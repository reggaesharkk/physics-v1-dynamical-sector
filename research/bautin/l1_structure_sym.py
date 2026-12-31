"""Exact coefficients of Proposition G (BAUTIN.md, Section 3a) by symbolic
computation (SymPy): the invariant formula for the first Lyapunov
coefficient at the idealized Hopf data p_y = 8, T' = T'' = T''' = 0,
kappa_H = 135/26, w = sqrt(2/13), with the z-gate derivatives a = e g'(1),
b = e g''(1) as symbols.  The result is compared with the constants of
l1_structure.py:

    l1 = 78 sqrt(26)/1498181485 * (1957236 - 958723 a + 80652 a^2 + 721215 b).

Usage: python l1_structure_sym.py   (prints BA_L1_SYMBOLIC_PASS)"""
import os, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l1_structure import DEN, NUM          # noqa: E402


def main():
    a, b = sp.symbols('a b', real=True)
    k = sp.Rational(135, 26)
    a21, a22 = sp.Integer(1), sp.Rational(-1, 4)
    A = sp.Matrix([[-2, 0, sp.Rational(1, 2)], [a21, a22, 0], [k * a21, k * a22, -1]])
    w = sp.sqrt(sp.Rational(2, 13))
    I = sp.I
    # Hopf data: the characteristic polynomial is (l + 13/4)(l^2 + 2/13)
    lam = sp.symbols('lam')
    cp = sp.expand((lam * sp.eye(3) - A).det())
    assert sp.expand(cp - (lam + sp.Rational(13, 4)) * (lam ** 2 + sp.Rational(2, 13))) == 0
    q = sp.Matrix([1, a21 / (I * w - a22), 2 * (2 + I * w)])
    assert sp.simplify((A - I * w * sp.eye(3)) * q) == sp.zeros(3, 1)
    q = q / sp.sqrt(sp.nsimplify(sp.simplify(sum(sp.Abs(x) ** 2 for x in q))))
    p3 = 1 / (2 * (1 - I * w))
    p = sp.Matrix([1, -k * a22 * p3 / (a22 + I * w), p3])
    assert sp.simplify((A.T + I * w * sp.eye(3)) * p) == sp.zeros(3, 1)
    ip = lambda u, v: sum(sp.conjugate(u[i]) * v[i] for i in range(3))
    p = p / sp.conjugate(sp.simplify(ip(p, q)))
    assert sp.simplify(ip(p, q) - 1) == 0 and sp.simplify(ip(q, q) - 1) == 0
    Df2 = sp.Matrix([a21, a22, 0])
    B2 = lambda u, v: -sp.Rational(1, 2) * (u[0] * v[1] + u[1] * v[0])
    B = lambda u, v: sp.Matrix([-(u[0] * v[2] + u[2] * v[0]), B2(u, v),
                                k * B2(u, v) + a * (u[2] * Df2.dot(v) + v[2] * Df2.dot(u))])
    C = lambda u, v, x: sp.Matrix([0, 0, a * (u[2] * B2(v, x) + v[2] * B2(u, x) + x[2] * B2(u, v))
                                   + b * (u[2] * v[2] * Df2.dot(x) + u[2] * x[2] * Df2.dot(v)
                                          + v[2] * x[2] * Df2.dot(u))])
    qb = q.applyfunc(sp.conjugate)
    t1 = ip(p, C(q, q, qb))
    t2 = -2 * ip(p, B(q, A.inv() * B(q, qb)))
    t3 = ip(p, B(qb, (2 * I * w * sp.eye(3) - A).inv() * B(q, q)))
    l1 = sp.expand(sp.simplify(sp.re(sp.expand((t1 + t2 + t3) / (2 * w)))))
    target = sp.expand(78 * sp.sqrt(26) / DEN * (NUM[0] + NUM[1] * a + NUM[2] * a ** 2 + NUM[3] * b))
    diff = sp.simplify(l1 - target)
    print('l1 =', sp.factor(l1))
    print('difference to the constants of l1_structure.py:', diff)
    if diff != 0:
        raise SystemExit('symbolic coefficients differ')
    print('BA_L1_SYMBOLIC_PASS')


if __name__ == '__main__':
    main()
