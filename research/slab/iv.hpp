#pragma once
#include <cfenv>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <algorithm>
#include <limits>

// Compile with: g++ -O2 -frounding-math -fno-fast-math -ffp-contract=off
// Uses persistent FE_UPWARD rounding mode with (-lo, hi) representation.
// All elementary operations (+, -, *, /, exp, tanh) use ONLY IEEE-754 hardware
// directed rounding on (+, -, *, /), with zero reliance on libm rounding.

namespace iv {

inline double add_up(double a, double b) {
    volatile double va = a, vb = b;
    return va + vb;
}
inline double sub_up(double a, double b) {
    volatile double va = a, vb = b;
    return va - vb;
}
inline double mul_up(double a, double b) {
    volatile double va = a, vb = b;
    return va * vb;
}
inline double div_up(double a, double b) {
    volatile double va = a, vb = b;
    return va / vb;
}

inline void init_rounding() {
    if (std::fesetround(FE_UPWARD) != 0) {
        throw std::runtime_error("Failed to set FE_UPWARD rounding mode");
    }
    // Runtime verification of upward rounding
    volatile double one = 1.0;
    volatile double tiny = 1e-300;
    volatile double r1 = one + tiny;
    volatile double r2 = (-one) + tiny;
    if (!(r1 > 1.0) || !(r2 > -1.0)) {
        throw std::runtime_error("FE_UPWARD runtime self-test failed");
    }
    volatile double r3 = one / 3.0;
    volatile double r4 = (-one) / 3.0;
    if (!(r3 + r4 > 0.0)) {
        throw std::runtime_error("FE_UPWARD division self-test failed");
    }
}

struct Iv {
    double nl; // = -lo (rounded upward, so lo = -nl <= exact)
    double hi; // = hi  (rounded upward, so exact <= hi)

    Iv() : nl(0.0), hi(0.0) {}
    explicit Iv(double x) : nl(-x), hi(x) {}
    Iv(double lo, double h) : nl(-lo), hi(h) {
        if (lo > h) throw std::runtime_error("Invalid interval lo > hi");
    }

    static Iv from_nl_hi(double neg_lo, double h) {
        Iv r;
        r.nl = neg_lo;
        r.hi = h;
        return r;
    }

    static Iv ball(double c, double r) {
        if (r < 0.0) throw std::runtime_error("Negative ball radius");
        return from_nl_hi(add_up(-c, r), add_up(c, r));
    }

    double lo() const { return -nl; }
    double mid() const {
        // Midpoint does not need directed rounding, just needs to be finite
        return 0.5 * (hi - nl);
    }
    double rad() const {
        // Upper bound on half-width: (hi - lo)/2 = (hi + nl)/2
        return mul_up(0.5, add_up(hi, nl));
    }
    double width() const {
        return add_up(hi, nl);
    }
    double abs_max() const {
        return std::max(nl, hi);
    }
    bool contains(double x) const {
        return (-nl <= x) && (x <= hi);
    }
    bool contains(const Iv& o) const {
        return (o.nl <= nl) && (o.hi <= hi);
    }
    bool strict_contains(const Iv& o) const {
        return (o.nl < nl) && (o.hi < hi);
    }
    bool disjoint(const Iv& o) const {
        return (hi < -o.nl) || (o.hi < -nl);
    }
    Iv hull(const Iv& o) const {
        return from_nl_hi(std::max(nl, o.nl), std::max(hi, o.hi));
    }

    Iv operator-() const {
        return from_nl_hi(hi, nl);
    }

    Iv operator+(const Iv& o) const {
        return from_nl_hi(add_up(nl, o.nl), add_up(hi, o.hi));
    }
    Iv operator-(const Iv& o) const {
        return from_nl_hi(add_up(nl, o.hi), add_up(hi, o.nl));
    }
    Iv operator*(const Iv& o) const {
        double a = -nl, b = hi, c = -o.nl, d = o.hi;
        // Upper bound of product: max(a*c, a*d, b*c, b*d) with FE_UPWARD
        double p1 = mul_up(a, c), p2 = mul_up(a, d), p3 = mul_up(b, c), p4 = mul_up(b, d);
        double h = std::max(std::max(p1, p2), std::max(p3, p4));
        // Upper bound of -(product) = (-a)*c, (-a)*d, (-b)*c, (-b)*d
        double q1 = mul_up(nl, c), q2 = mul_up(nl, d), q3 = mul_up(-b, c), q4 = mul_up(-b, d);
        double n = std::max(std::max(q1, q2), std::max(q3, q4));
        return from_nl_hi(n, h);
    }
    Iv operator/(const Iv& o) const {
        if (o.contains(0.0)) throw std::runtime_error("Interval division by zero");
        // 1 / [c, d] = [1/d, 1/c]
        double c = -o.nl, d = o.hi;
        double inv_hi = div_up(1.0, c);
        double inv_nl = div_up(-1.0, d);
        return (*this) * from_nl_hi(inv_nl, inv_hi);
    }

    Iv& operator+=(const Iv& o) { *this = *this + o; return *this; }
    Iv& operator-=(const Iv& o) { *this = *this - o; return *this; }
    Iv& operator*=(const Iv& o) { *this = *this * o; return *this; }
    Iv& operator/=(const Iv& o) { *this = *this / o; return *this; }
};

inline Iv operator+(double a, const Iv& b) { return Iv(a) + b; }
inline Iv operator+(const Iv& a, double b) { return a + Iv(b); }
inline Iv operator-(double a, const Iv& b) { return Iv(a) - b; }
inline Iv operator-(const Iv& a, double b) { return a - Iv(b); }
inline Iv operator*(double a, const Iv& b) { return Iv(a) * b; }
inline Iv operator*(const Iv& a, double b) { return a * Iv(b); }
inline Iv operator/(double a, const Iv& b) { return Iv(a) / b; }
inline Iv operator/(const Iv& a, double b) { return a / Iv(b); }

inline Iv sqr(const Iv& x) {
    if (x.contains(0.0)) {
        double m = x.abs_max();
        return Iv::from_nl_hi(0.0, mul_up(m, m));
    }
    double a = -x.nl, b = x.hi;
    if (a > 0.0) {
        return Iv::from_nl_hi(mul_up(-a, a), mul_up(b, b));
    } else {
        return Iv::from_nl_hi(mul_up(-b, b), mul_up(a, a));
    }
}

// Pure IEEE-754 outward-rounded exp(x) for scalar x using argument reduction x/2^k
// and degree-18 Taylor polynomial with rigorous Lagrange remainder.
inline Iv exp_point(double x) {
    if (!std::isfinite(x)) throw std::runtime_error("Non-finite exp argument");
    if (x > 700.0) throw std::runtime_error("exp overflow");
    if (x < -700.0) {
        // 0 < exp(x) < exp(-700) < 1e-303
        return Iv::from_nl_hi(0.0, 1e-303);
    }
    int k = 0;
    double ax = std::abs(x);
    while (ax > 0.125) {
        ax *= 0.5;
        k++;
    }
    // Exact binary scaling x / 2^k (exact in IEEE-754 for normal doubles!)
    double r = std::ldexp(x, -k);
    Iv ir(r);
    // Taylor sum sum_{j=0}^{16} r^j / j! via Horner
    Iv sum(1.0);
    for (int j = 16; j >= 1; --j) {
        sum = Iv(1.0) + sum * ir / Iv(static_cast<double>(j));
    }
    // Lagrange remainder: |r|^17 / 17! * exp(0.125)
    // |r| <= 0.125 = 2^-3, |r|^17 <= 2^-51, 17! = 3.556874e14, exp(0.125) < 1.14
    // Bound: 2^-51 * 1.14 / 3.556e14 < 1.5e-30. Use generous 1e-28.
    sum = sum + Iv::ball(0.0, 1e-28);
    // Repeated squaring k times
    for (int i = 0; i < k; ++i) {
        sum = sqr(sum);
    }
    return sum;
}

inline Iv exp(const Iv& x) {
    // exp is strictly increasing
    Iv elo = exp_point(x.lo());
    Iv ehi = exp_point(x.hi);
    return Iv::from_nl_hi(elo.nl, ehi.hi);
}

inline Iv tanh_point(double x) {
    // tanh(x) = 1 - 2 / (1 + exp(2x)) for x >= 0, odd symmetry for x < 0
    if (x < 0.0) return -tanh_point(-x);
    if (x > 25.0) {
        // 1 - 2*exp(-2x) < tanh(x) < 1; for x > 25, 2*exp(-50) < 4e-22
        return Iv::from_nl_hi(-(1.0 - 1e-15), 1.0);
    }
    Iv e2 = exp_point(2.0 * x);
    Iv res = Iv(1.0) - Iv(2.0) / (Iv(1.0) + e2);
    // Clamp to [-1, 1] safely
    if (res.hi > 1.0) res.hi = 1.0;
    if (res.nl > 1.0) res.nl = 1.0;
    return res;
}

inline Iv tanh(const Iv& x) {
    // tanh is strictly increasing
    Iv tlo = tanh_point(x.lo());
    Iv thi = tanh_point(x.hi);
    return Iv::from_nl_hi(tlo.nl, thi.hi);
}

} // namespace iv
