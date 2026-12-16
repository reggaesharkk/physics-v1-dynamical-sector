#include "ode_iv.hpp"
#include <iostream>
#include <fstream>
#include <iomanip>
#include <vector>
#include <chrono>
#include <cmath>
#include <string>
#include <omp.h>

using namespace iv;
using namespace ode;

static inline void ode_rhs_d(const double u[12], double du[12], double e) {
    constexpr double E = 0.43;
    double x = u[0], y = u[1], z = u[2];
    double a = std::tanh(y / E);
    double b = std::tanh(z / E);
    double H = 0.5 * (x * (10.0 - y) - a);
    du[0] = z * (1.0 - x) - x;
    du[1] = H;
    du[2] = e * b * H + 1.0 - z;

    double c = (1.0 - a * a) / E;
    double d = (1.0 - b * b) / E;
    double J[3][3] = {
        {-(1.0 + z), 0.0, 1.0 - x},
        {0.5 * (10.0 - y), -0.5 * (x + c), 0.0},
        {0.5 * e * b * (10.0 - y), -0.5 * e * b * (x + c), e * d * H - 1.0}
    };
    for (int col = 0; col < 3; ++col) {
        for (int row = 0; row < 3; ++row) {
            double s = 0.0;
            for (int k = 0; k < 3; ++k) s += J[row][k] * u[3 + k * 3 + col];
            if (row == 2 && col == 2) s += b * H;
            du[3 + row * 3 + col] = s;
        }
    }
}

static void shoot_double(double y0, double z0, double T, double e,
                         double R_out[3], double B_out[3][3], double Ry_out[3]) {
    std::fesetround(FE_TONEAREST);
    double u[12] = {0.5, y0, z0,
                    0.0, 0.0, 0.0,
                    1.0, 0.0, 0.0,
                    0.0, 1.0, 0.0};
    int steps = 400;
    double h = T / steps;
    double k1[12], k2[12], k3[12], k4[12], tmp[12];
    for (int s = 0; s < steps; ++s) {
        ode_rhs_d(u, k1, e);
        for (int i = 0; i < 12; ++i) tmp[i] = u[i] + 0.5 * h * k1[i];
        ode_rhs_d(tmp, k2, e);
        for (int i = 0; i < 12; ++i) tmp[i] = u[i] + 0.5 * h * k2[i];
        ode_rhs_d(tmp, k3, e);
        for (int i = 0; i < 12; ++i) tmp[i] = u[i] + h * k3[i];
        ode_rhs_d(tmp, k4, e);
        for (int i = 0; i < 12; ++i) u[i] += (h / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
    }
    double fend[12];
    ode_rhs_d(u, fend, e);
    R_out[0] = u[0] - 0.5;
    R_out[1] = u[1] - y0;
    R_out[2] = u[2] - z0;
    for (int i = 0; i < 3; ++i) {
        Ry_out[i] = u[3 + i * 3 + 0] - (i == 1 ? 1.0 : 0.0);
        B_out[i][0] = u[3 + i * 3 + 1] - (i == 2 ? 1.0 : 0.0);
        B_out[i][1] = fend[i];
        B_out[i][2] = u[3 + i * 3 + 2];
    }
    std::fesetround(FE_UPWARD);
}

static bool solve3_d(double A[3][3], double b[3], double x[3]) {
    std::fesetround(FE_TONEAREST);
    double M[3][4];
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) M[i][j] = A[i][j];
        M[i][3] = b[i];
    }
    for (int p = 0; p < 3; ++p) {
        int best = p;
        for (int i = p + 1; i < 3; ++i)
            if (std::abs(M[i][p]) > std::abs(M[best][p])) best = i;
        if (std::abs(M[best][p]) < 1e-18) { std::fesetround(FE_UPWARD); return false; }
        for (int j = p; j < 4; ++j) std::swap(M[p][j], M[best][j]);
        double piv = M[p][p];
        for (int i = p + 1; i < 3; ++i) {
            double f = M[i][p] / piv;
            for (int j = p; j < 4; ++j) M[i][j] -= f * M[p][j];
        }
    }
    for (int i = 2; i >= 0; --i) {
        double s = M[i][3];
        for (int j = i + 1; j < 3; ++j) s -= M[i][j] * x[j];
        x[i] = s / M[i][i];
    }
    std::fesetround(FE_UPWARD);
    return true;
}

static void polish_center(double yc, double& z, double& T, double& e) {
    for (int it = 0; it < 6; ++it) {
        double R[3], B[3][3], Ry[3], dx[3];
        shoot_double(yc, z, T, e, R, B, Ry);
        double maxR = std::max({std::abs(R[0]), std::abs(R[1]), std::abs(R[2])});
        if (maxR < 1e-14) break;
        if (!solve3_d(B, R, dx)) break;
        std::fesetround(FE_TONEAREST);
        z -= dx[0]; T -= dx[1]; e -= dx[2];
        std::fesetround(FE_UPWARD);
    }
}

static bool check_primitive(const std::vector<std::pair<int, bool>>& crossings, int steps) {
    std::vector<int> pos;
    bool has_neg = false;
    for (auto& kv : crossings) {
        if (kv.second) pos.push_back(kv.first);
        else has_neg = true;
    }
    if (!has_neg || pos.empty()) return false;
    if (pos.front() != 0 || pos.back() != steps - 1) return false;
    int max_lo = -1, min_hi = steps;
    for (int k : pos) {
        if (k < steps / 2) max_lo = std::max(max_lo, k);
        else min_hi = std::min(min_hi, k);
    }
    if (max_lo < 0 || min_hi >= steps) return false;
    std::vector<int> expected;
    for (int k = 0; k <= max_lo; ++k) expected.push_back(k);
    for (int k = min_hi; k < steps; ++k) expected.push_back(k);
    return pos == expected;
}


// Experimental: Krawczyk test on one y-segment with large radii.
int main(int argc, char** argv) {
    init_rounding();
    double ylo = atof(argv[1]), yhi = atof(argv[2]);
    double r_z = atof(argv[3]), r_T = atof(argv[4]), r_e = atof(argv[5]);
    int steps = argc > 6 ? atoi(argv[6]) : 256;
    std::fesetround(FE_TONEAREST);
    double yc = 0.5*(ylo+yhi);
    double z0 = atof(argc>7?argv[7]:"1.0199172"), T0 = 16.04, e0 = 5.29243;
    std::fesetround(FE_UPWARD);
    polish_center(yc, z0, T0, e0);
    const int N_order = 12;
    Iv Y_int(ylo, yhi);
    Iv dy_int = Y_int - Iv(yc);
    Vec3 X0_init = {Iv(0.5), Iv(yc), Iv(z0)};
    FlowResult f0 = flow_validated(X0_init, Iv(T0), Iv(e0), steps, N_order, true, true);
    Vec3 R0 = f0.X_end - X0_init;
    Vec3 Ry0 = {f0.U_end[0][1], f0.U_end[1][1] - Iv(1.0), f0.U_end[2][1]};
    Mat3 B0 = {{ {f0.U_end[0][2], f0.F_end[0], f0.we_end[0]}, {f0.U_end[1][2], f0.F_end[1], f0.we_end[1]}, {f0.U_end[2][2] - Iv(1.0), f0.F_end[2], f0.we_end[2]} }};
    Mat3 C = mat_mid(inv3_iv(mat_mid(B0)));
    Vec3 v0_iv = vec_mid((C * Ry0) * Iv(-1.0));
    Vec3 q0_iv = {Iv(z0), Iv(T0), Iv(e0)};
    Vec3 box_rho = {Iv::ball(0.0, r_z), Iv::ball(0.0, r_T), Iv::ball(0.0, r_e)};
    Vec3 Q_box = q0_iv + v0_iv * dy_int + box_rho;
    Vec3 Xb_init = {Iv(0.5), Y_int, Q_box[0]};
    FlowResult fb = flow_validated(Xb_init, Q_box[1], Q_box[2], steps, N_order, true, true);
    bool prim_ok = check_primitive(fb.crossings, steps);
    Vec3 Ryb = {fb.U_end[0][1], fb.U_end[1][1] - Iv(1.0), fb.U_end[2][1]};
    Mat3 Bb = {{ {fb.U_end[0][2], fb.F_end[0], fb.we_end[0]}, {fb.U_end[1][2], fb.F_end[1], fb.we_end[1]}, {fb.U_end[2][2] - Iv(1.0), fb.F_end[2], fb.we_end[2]} }};
    Mat3 S = {{{Iv(r_z), Iv(0.0), Iv(0.0)}, {Iv(0.0), Iv(r_T), Iv(0.0)}, {Iv(0.0), Iv(0.0), Iv(r_e)}}};
    Mat3 Sinv = {{{Iv(1.0)/Iv(r_z), Iv(0.0), Iv(0.0)}, {Iv(0.0), Iv(1.0)/Iv(r_T), Iv(0.0)}, {Iv(0.0), Iv(0.0), Iv(1.0)/Iv(r_e)}}};
    Mat3 L_mat = id3() - Sinv * C * Bb * S;
    double L_norm = mat_inf_norm(L_mat);
    Vec3 drift = Ryb + Bb * v0_iv;
    Vec3 unit_box = {Iv::ball(0.0, 1.0), Iv::ball(0.0, 1.0), Iv::ball(0.0, 1.0)};
    Vec3 K_scaled = (Sinv * C * R0) * Iv(-1.0) - (Sinv * C * drift) * dy_int + L_mat * unit_box;
    std::cout << std::setprecision(10) << "yc " << yc << " z0 " << z0 << " T0 " << T0 << " e0 " << e0
              << " prim " << prim_ok << " detB " << det3(Bb).lo() << " L " << L_norm
              << " K " << K_scaled[0].abs_max() << " " << K_scaled[1].abs_max() << " " << K_scaled[2].abs_max()
              << " v0 " << v0_iv[0].mid() << " " << v0_iv[1].mid() << " " << v0_iv[2].mid() << std::endl;
    for (int i=0;i<3;i++){ for(int j=0;j<3;j++) std::cout << " " << L_mat[i][j].abs_max(); std::cout << " |"; }
    std::cout << std::endl;
    return 0;
}
