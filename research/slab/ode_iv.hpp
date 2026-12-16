#pragma once
#include "iv.hpp"
#include <array>
#include <vector>
#include <utility>
#include <cmath>

namespace ode {
using iv::Iv;

using Vec3 = std::array<Iv, 3>;
using Mat3 = std::array<std::array<Iv, 3>, 3>;

inline Vec3 operator+(const Vec3& a, const Vec3& b) {
    return {a[0] + b[0], a[1] + b[1], a[2] + b[2]};
}
inline Vec3 operator-(const Vec3& a, const Vec3& b) {
    return {a[0] - b[0], a[1] - b[1], a[2] - b[2]};
}
inline Vec3 operator*(const Vec3& a, const Iv& s) {
    return {a[0] * s, a[1] * s, a[2] * s};
}
inline Vec3 operator*(const Mat3& A, const Vec3& v) {
    Vec3 r;
    for (int i = 0; i < 3; ++i)
        r[i] = A[i][0] * v[0] + A[i][1] * v[1] + A[i][2] * v[2];
    return r;
}
inline Mat3 operator+(const Mat3& A, const Mat3& B) {
    Mat3 R;
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            R[i][j] = A[i][j] + B[i][j];
    return R;
}
inline Mat3 operator-(const Mat3& A, const Mat3& B) {
    Mat3 R;
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            R[i][j] = A[i][j] - B[i][j];
    return R;
}
inline Mat3 operator*(const Mat3& A, const Mat3& B) {
    Mat3 R;
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            R[i][j] = A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j];
    return R;
}
inline Mat3 operator*(const Mat3& A, const Iv& s) {
    Mat3 R;
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            R[i][j] = A[i][j] * s;
    return R;
}

inline Mat3 id3() {
    Mat3 I{};
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            I[i][j] = Iv(i == j ? 1.0 : 0.0);
    return I;
}

inline Iv det3(const Mat3& A) {
    return A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1])
         - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0])
         + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
}

inline Mat3 inv3_iv(const Mat3& A) {
    Iv d = det3(A);
    Mat3 C;
    C[0][0] =  (A[1][1] * A[2][2] - A[1][2] * A[2][1]) / d;
    C[1][0] = -(A[1][0] * A[2][2] - A[1][2] * A[2][0]) / d;
    C[2][0] =  (A[1][0] * A[2][1] - A[1][1] * A[2][0]) / d;

    C[0][1] = -(A[0][1] * A[2][2] - A[0][2] * A[2][1]) / d;
    C[1][1] =  (A[0][0] * A[2][2] - A[0][2] * A[2][0]) / d;
    C[2][1] = -(A[0][0] * A[2][1] - A[0][1] * A[2][0]) / d;

    C[0][2] =  (A[0][1] * A[1][2] - A[0][2] * A[1][1]) / d;
    C[1][2] = -(A[0][0] * A[1][2] - A[0][2] * A[1][0]) / d;
    C[2][2] =  (A[0][0] * A[1][1] - A[0][1] * A[1][0]) / d;
    return C;
}

inline double mat_inf_norm(const Mat3& A) {
    double m = 0.0;
    for (int i = 0; i < 3; ++i) {
        double s = iv::add_up(iv::add_up(A[i][0].abs_max(), A[i][1].abs_max()), A[i][2].abs_max());
        if (s > m) m = s;
    }
    return m;
}

inline Mat3 mat_mid(const Mat3& A) {
    Mat3 M;
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            M[i][j] = Iv(A[i][j].mid());
    return M;
}

inline Vec3 vec_mid(const Vec3& v) {
    return {Iv(v[0].mid()), Iv(v[1].mid()), Iv(v[2].mid())};
}

inline Mat3 basis_P() {
    return {{
        {Iv(1.0), Iv(0.0), Iv(1.0)},
        {Iv(1156.0) / Iv(1000.0), Iv(-1813.0) / Iv(1000.0), Iv(-333.0) / Iv(1000.0)},
        {Iv(4.0), Iv(784.0) / Iv(1000.0), Iv(-2500.0) / Iv(1000.0)}
    }};
}

inline Iv eps_width() {
    return Iv(43.0) / Iv(100.0);
}

inline Vec3 field(const Vec3& X, const Iv& e) {
    const Iv E = eps_width();
    const Iv& x = X[0];
    const Iv& y = X[1];
    const Iv& z = X[2];
    Iv H = (x * (Iv(10.0) - y) - iv::tanh(y / E)) * Iv(0.5);
    return {
        z * (Iv(1.0) - x) - x,
        H,
        e * iv::tanh(z / E) * H + Iv(1.0) - z
    };
}

inline Mat3 jacobian(const Vec3& X, const Iv& e) {
    const Iv E = eps_width();
    const Iv& x = X[0];
    const Iv& y = X[1];
    const Iv& z = X[2];
    Iv a = iv::tanh(y / E);
    Iv b = iv::tanh(z / E);
    Iv c = (Iv(1.0) - iv::sqr(a)) / E;
    Iv d = (Iv(1.0) - iv::sqr(b)) / E;
    Iv H = (x * (Iv(10.0) - y) - a) * Iv(0.5);
    Iv u = (Iv(10.0) - y) * Iv(0.5);
    Iv v = -(x + c) * Iv(0.5);
    return {{
        {-(Iv(1.0) + z), Iv(0.0), Iv(1.0) - x},
        {u, v, Iv(0.0)},
        {e * b * u, e * b * v, e * d * H - Iv(1.0)}
    }};
}

constexpr int MAX_ORDER = 20;

struct JetFixed {
    Vec3 X[MAX_ORDER + 1];
    Mat3 J[MAX_ORDER];
    Vec3 fe[MAX_ORDER];
};

inline Iv conv_arr(const Iv* a, const Iv* b, int n) {
    Iv s(0.0);
    for (int i = 0; i <= n; ++i) s += a[i] * b[n - i];
    return s;
}

inline void compute_jet_fixed(const Vec3& X0, const Iv& e, int N, bool variation, JetFixed& res) {
    const Iv E = eps_width();
    Iv x[MAX_ORDER + 1], y[MAX_ORDER + 1], z[MAX_ORDER + 1];
    Iv a[MAX_ORDER + 1], b[MAX_ORDER + 1];
    Iv c[MAX_ORDER], d[MAX_ORDER], H[MAX_ORDER];

    x[0] = X0[0]; y[0] = X0[1]; z[0] = X0[2];
    a[0] = iv::tanh(y[0] / E);
    b[0] = iv::tanh(z[0] / E);
    res.X[0] = X0;

    for (int k = 0; k < N; ++k) {
        Iv t(k == 0 ? 1.0 : 0.0);
        c[k] = (t - conv_arr(a, a, k)) / E;
        d[k] = (t - conv_arr(b, b, k)) / E;
        H[k] = (Iv(10.0) * x[k] - conv_arr(x, y, k) - a[k]) * Iv(0.5);
        if (variation) {
            Iv u = (Iv(10.0) * t - y[k]) * Iv(0.5);
            Iv v = -(x[k] + c[k]) * Iv(0.5);
            res.J[k] = {{
                {-t - z[k], Iv(0.0), t - x[k]},
                {u, v, Iv(0.0)},
                {e * (Iv(10.0) * b[k] - conv_arr(b, y, k)) * Iv(0.5),
                 -e * (conv_arr(b, x, k) + conv_arr(b, c, k)) * Iv(0.5),
                 e * conv_arr(d, H, k) - t}
            }};
            res.fe[k] = {Iv(0.0), Iv(0.0), conv_arr(b, H, k)};
        }
        Iv inv_k1 = Iv(1.0) / Iv(static_cast<double>(k + 1));
        x[k + 1] = (z[k] - conv_arr(z, x, k) - x[k]) * inv_k1;
        y[k + 1] = H[k] * inv_k1;
        z[k + 1] = (e * conv_arr(b, H, k) + t - z[k]) * inv_k1;
        a[k + 1] = conv_arr(c, H, k) * inv_k1;
        Iv bz(0.0);
        for (int i = 0; i <= k; ++i) {
            bz += d[k - i] * Iv(static_cast<double>(i + 1)) * z[i + 1];
        }
        b[k + 1] = bz * inv_k1;
        res.X[k + 1] = {x[k + 1], y[k + 1], z[k + 1]};
    }
}

inline void var_taylor_fixed(const Mat3* J, int n, const Mat3& V0, Mat3* vs) {
    vs[0] = V0;
    for (int k = 0; k < n; ++k) {
        Mat3 s{};
        for (int i = 0; i <= k; ++i) s = s + J[i] * vs[k - i];
        vs[k + 1] = s * (Iv(1.0) / Iv(static_cast<double>(k + 1)));
    }
}

inline void inh_taylor_fixed(const Mat3* J, const Vec3* fe, int n, const Vec3& w0, Vec3* ws) {
    ws[0] = w0;
    for (int k = 0; k < n; ++k) {
        Vec3 s = fe[k];
        for (int i = 0; i <= k; ++i) s = s + J[i] * ws[k - i];
        ws[k + 1] = s * (Iv(1.0) / Iv(static_cast<double>(k + 1)));
    }
}

inline Vec3 horner_vec_fixed(const Vec3* A, int len, const Iv& h) {
    Vec3 r = A[len - 1];
    for (int i = len - 2; i >= 0; --i) r = A[i] + r * h;
    return r;
}

inline Mat3 horner_mat_fixed(const Mat3* A, int len, const Iv& h) {
    Mat3 r = A[len - 1];
    for (int i = len - 2; i >= 0; --i) r = A[i] + r * h;
    return r;
}

struct FlowResult {
    Vec3 X_end;
    Mat3 U_end;
    Vec3 we_end;
    Vec3 F_end;
    std::vector<std::pair<int, bool>> crossings;
};

inline FlowResult flow_validated(const Vec3& X_init, const Iv& T, const Iv& e,
                                 int steps = 256, int N = 12, bool need_deriv = true,
                                 bool check_crossings = true) {
    const Mat3 P = basis_P();
    const Mat3 Q = inv3_iv(P);
    const Mat3 I = id3();

    Iv h = T / Iv(static_cast<double>(steps));
    double h_abs = h.abs_max();

    Vec3 center = vec_mid(X_init);
    Vec3 B_init = X_init - center;
    Vec3 QB_init = Q * B_init;
    Mat3 W = I;
    Vec3 dx = {Iv(0.0), Iv(0.0), Iv(0.0)};
    Vec3 we = {Iv(0.0), Iv(0.0), Iv(0.0)};

    JetFixed Ac, Dt, Jx;
    Mat3 v_rem[MAX_ORDER + 1], v_list[MAX_ORDER + 1];
    Vec3 w_rem[MAX_ORDER + 1], w_list[MAX_ORDER + 1];

    FlowResult out;
    out.crossings.reserve(32);

    for (int k = 0; k < steps; ++k) {
        Vec3 X = center + P * (W * QB_init + dx);
        Vec3 F = field(X, e);
        double rad[3];
        for (int j = 0; j < 3; ++j) {
            rad[j] = iv::add_up(iv::mul_up(iv::mul_up(1.5, h_abs), F[j].abs_max()), 1e-5);
        }
        Vec3 tube, G;
        bool tube_ok = false;
        for (int it = 0; it < 14; ++it) {
            for (int j = 0; j < 3; ++j) tube[j] = X[j] + Iv::ball(0.0, rad[j]);
            G = field(tube, e);
            bool ok = true;
            for (int j = 0; j < 3; ++j) {
                if (!(iv::mul_up(h_abs, G[j].abs_max()) < rad[j])) {
                    ok = false;
                    rad[j] = iv::mul_up(rad[j], 2.0);
                }
            }
            if (ok) { tube_ok = true; break; }
        }
        if (!tube_ok) throw std::runtime_error("Tube enclosure failed");
        if (!(tube[0].lo() > 0.0 && tube[0].hi < 1.0 &&
              tube[1].lo() > 0.0 && tube[1].hi < 10.0 &&
              tube[2].lo() > 0.0)) {
            throw std::runtime_error("Tube exited physical domain");
        }
        if (check_crossings && tube[0].contains(0.5)) {
            if (G[0].contains(0.0)) throw std::runtime_error("Zero-speed section crossing");
            out.crossings.push_back({k, G[0].lo() > 0.0});
        }

        compute_jet_fixed(center, e, N, false, Ac);
        compute_jet_fixed(tube, e, N, true, Dt);
        compute_jet_fixed(X, e, N - 1, true, Jx);

        double jnorm = mat_inf_norm(Dt.J[0]);
        Iv exp_jh = iv::exp(Iv(jnorm) * Iv(h_abs));
        if (!(exp_jh.hi < 2.0)) {
            throw std::runtime_error("Variational step bound exp(jnorm*h) >= 2");
        }
        Mat3 V_bnd;
        for (int i = 0; i < 3; ++i)
            for (int j = 0; j < 3; ++j)
                V_bnd[i][j] = Iv(i == j ? 1.0 : 0.0) + Iv::ball(0.0, 1.0);
        var_taylor_fixed(Dt.J, N, V_bnd, v_rem);
        var_taylor_fixed(Jx.J, N - 1, I, v_list);
        v_list[N] = v_rem[N];
        Mat3 U = horner_mat_fixed(v_list, N + 1, h);

        Ac.X[N] = Dt.X[N];
        Mat3 step = Q * U * P;

        if (need_deriv) {
            double fmax = Dt.fe[0][2].abs_max();
            double zb = iv::mul_up(iv::mul_up(2.0, h_abs), fmax);
            Vec3 z_bnd = {Iv::ball(0.0, zb), Iv::ball(0.0, zb), Iv::ball(0.0, zb)};
            inh_taylor_fixed(Dt.J, Dt.fe, N, z_bnd, w_rem);
            inh_taylor_fixed(Jx.J, Jx.fe, N - 1, {Iv(0.0), Iv(0.0), Iv(0.0)}, w_list);
            w_list[N] = w_rem[N];
            Vec3 z_loc = horner_vec_fixed(w_list, N + 1, h);
            we = step * we + Q * z_loc;
        }

        W = step * W;
        Vec3 end = horner_vec_fixed(Ac.X, N + 1, h);
        center = vec_mid(end);
        dx = step * dx + Q * (end - center);
    }

    out.X_end = center + P * (W * QB_init + dx);
    out.U_end = P * W * Q;
    out.we_end = P * we;
    out.F_end = field(out.X_end, e);
    return out;
}

} // namespace ode
