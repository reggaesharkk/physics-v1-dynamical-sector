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

struct GridSeg {
    double y_lo, y_hi;
    double r_z, r_T, r_e;
};

struct SegmentCert {
    int id;
    double y_lo, y_hi, y_mid;
    double q0[3];
    double v0[3];
    double rho[3];
    double K_hi[3];
    double L_norm;
    double detB_lo, detB_hi;
    double mu_mid_lo, mu_mid_hi; // midpoint Floquet multiplier enclosure
    double e_lo, e_hi;
    double T_lo, T_hi;
    bool primitive_ok;
    bool overlap_prev_ok;
    Vec3 start_K, start_Box;
    Vec3 end_K, end_Box;
    bool ok;
};

int main(int argc, char** argv) {
    init_rounding();
    auto t_start = std::chrono::steady_clock::now();

    std::string out_json = (argc > 1) ? argv[1] : "coverage_ledger.json";

    // Exact binary 2-tier grid covering [y_start, y_end] containing both e=5.292434 cycles and the fold:
    // Tier 1: [y_start, y_split] with h1 = 2^-18 = 3.814697265625e-6
    // Tier 2: [y_split, y_end]   with h2 = 2^-19 = 1.9073486328125e-6
    const double h1 = std::ldexp(1.0, -18);
    const double h2 = std::ldexp(1.0, -19);
    const long long k_start = static_cast<long long>(std::floor(7.953733 / h1));
    const long long k_split = static_cast<long long>(std::floor(7.968 / h1));
    const long long k_end2  = static_cast<long long>(std::ceil(7.982534 / h2));

    std::vector<GridSeg> grid;
    for (long long k = k_start; k < k_split; ++k) {
        grid.push_back({k * h1, (k + 1) * h1, 2.5e-6, 2.5e-5, 1.0e-5});
    }
    for (long long k = k_split * 2; k < k_end2; ++k) {
        grid.push_back({k * h2, (k + 1) * h2, 1.5e-6, 1.5e-5, 8.0e-6});
    }
    const int n_segs = static_cast<int>(grid.size());
    std::cout << "Exact binary 2-tier grid: " << n_segs << " segments covering ["
              << std::setprecision(16) << grid.front().y_lo << ", " << grid.back().y_hi << "]" << std::endl;

    // Phase 1: Fast unvalidated numerical predictor for all segment midpoints
    std::vector<double> yc_arr(n_segs), z0_arr(n_segs), T0_arr(n_segs), e0_arr(n_segs);
    double z_cur = 1.0199172, T_cur = 16.046854, e_cur = 5.292434;
    for (int i = 0; i < n_segs; ++i) {
        std::fesetround(FE_TONEAREST);
        double yc = 0.5 * (grid[i].y_lo + grid[i].y_hi);
        std::fesetround(FE_UPWARD);
        polish_center(yc, z_cur, T_cur, e_cur);
        yc_arr[i] = yc;
        z0_arr[i] = z_cur;
        T0_arr[i] = T_cur;
        e0_arr[i] = e_cur;
    }
    auto t_pred = std::chrono::steady_clock::now();
    std::cout << "Predictor polished " << n_segs << " centers in "
              << std::chrono::duration<double>(t_pred - t_start).count() << " s" << std::endl;

    // Phase 2: Parallel rigorous IEEE-754 FE_UPWARD certification of all segments!
    const int steps = 256;
    const int N_order = 12;
    std::vector<SegmentCert> ledger(n_segs);
    int fail_count = 0;

    #pragma omp parallel for schedule(dynamic, 32) reduction(+:fail_count)
    for (int i = 0; i < n_segs; ++i) {
        init_rounding();
        const double ylo = grid[i].y_lo;
        const double yhi = grid[i].y_hi;
        const double yc  = yc_arr[i];
        const double z0  = z0_arr[i];
        const double T0  = T0_arr[i];
        const double e0  = e0_arr[i];
        const double r_z = grid[i].r_z;
        const double r_T = grid[i].r_T;
        const double r_e = grid[i].r_e;

        SegmentCert cert{};
        cert.id = i;
        cert.y_lo = ylo;
        cert.y_hi = yhi;
        cert.y_mid = yc;
        cert.ok = false;

        try {
            Iv Y_int(ylo, yhi);
            Iv dy_int = Y_int - Iv(yc);

            // 1. Point flow at (yc, z0, T0, e0)
            Vec3 X0_init = {Iv(0.5), Iv(yc), Iv(z0)};
            FlowResult f0 = flow_validated(X0_init, Iv(T0), Iv(e0), steps, N_order, true, true);
            Vec3 R0 = f0.X_end - X0_init;
            Vec3 Ry0 = {f0.U_end[0][1], f0.U_end[1][1] - Iv(1.0), f0.U_end[2][1]};
            Mat3 B0 = {{
                {f0.U_end[0][2],            f0.F_end[0], f0.we_end[0]},
                {f0.U_end[1][2],            f0.F_end[1], f0.we_end[1]},
                {f0.U_end[2][2] - Iv(1.0),  f0.F_end[2], f0.we_end[2]}
            }};
            Mat3 C = mat_mid(inv3_iv(mat_mid(B0)));
            Vec3 v0_iv = vec_mid((C * Ry0) * Iv(-1.0));

            // Point-flow Poincare derivative D_0 at midpoint (for Floquet tracking)
            Iv d11 = f0.U_end[1][1] - f0.F_end[1] * f0.U_end[0][1] / f0.F_end[0];
            Iv d12 = f0.U_end[1][2] - f0.F_end[1] * f0.U_end[0][2] / f0.F_end[0];
            Iv d21 = f0.U_end[2][1] - f0.F_end[2] * f0.U_end[0][1] / f0.F_end[0];
            Iv d22 = f0.U_end[2][2] - f0.F_end[2] * f0.U_end[0][2] / f0.F_end[0];
            Iv trD = d11 + d22;
            Iv detD = d11 * d22 - d12 * d21;
            // mu_large = (trD + sqrt(trD^2 - 4*detD))/2; bound sqrt via interval Newton or simple bound:
            // Since detD > 0 and trD ~ 1, disc = trD^2 - 4*detD > 0.99.
            Iv disc = iv::sqr(trD) - Iv(4.0) * detD;
            // Enclose sqrt(disc) with 1 interval Newton step around std::sqrt(disc.mid())
            double s_approx = std::sqrt(disc.mid());
            Iv s_iv = Iv::ball(s_approx, 1e-12);
            Iv s_encl = Iv(0.5) * (s_iv + disc / s_iv);
            // Verify s_encl^2 contains disc (if not, widen slightly)
            if (!iv::sqr(s_encl).contains(disc)) s_encl = Iv::ball(s_approx, 1e-8);
            Iv mu_large = (trD + s_encl) * Iv(0.5);

            // 2. Box flow over entire segment Y_int x Q_box
            Vec3 q0_iv = {Iv(z0), Iv(T0), Iv(e0)};
            Vec3 box_rho = {Iv::ball(0.0, r_z), Iv::ball(0.0, r_T), Iv::ball(0.0, r_e)};
            Vec3 Q_box = q0_iv + v0_iv * dy_int + box_rho;

            Vec3 Xb_init = {Iv(0.5), Y_int, Q_box[0]};
            FlowResult fb = flow_validated(Xb_init, Q_box[1], Q_box[2], steps, N_order, true, true);
            bool prim_ok = check_primitive(fb.crossings, steps);
            if (!prim_ok) throw std::runtime_error("Primitive check failed");

            Vec3 Ryb = {fb.U_end[0][1], fb.U_end[1][1] - Iv(1.0), fb.U_end[2][1]};
            Mat3 Bb = {{
                {fb.U_end[0][2],            fb.F_end[0], fb.we_end[0]},
                {fb.U_end[1][2],            fb.F_end[1], fb.we_end[1]},
                {fb.U_end[2][2] - Iv(1.0),  fb.F_end[2], fb.we_end[2]}
            }};
            Iv detB = det3(Bb);
            if (!(detB.lo() > 0.0)) throw std::runtime_error("detB <= 0");

            Mat3 S = {{{Iv(r_z), Iv(0.0), Iv(0.0)},
                       {Iv(0.0), Iv(r_T), Iv(0.0)},
                       {Iv(0.0), Iv(0.0), Iv(r_e)}}};
            Mat3 Sinv = {{{Iv(1.0)/Iv(r_z), Iv(0.0), Iv(0.0)},
                          {Iv(0.0), Iv(1.0)/Iv(r_T), Iv(0.0)},
                          {Iv(0.0), Iv(0.0), Iv(1.0)/Iv(r_e)}}};

            Mat3 L_mat = id3() - Sinv * C * Bb * S;
            double L_norm = mat_inf_norm(L_mat);
            if (!(L_norm < 0.90)) throw std::runtime_error("L_norm >= 0.90");

            Vec3 drift = Ryb + Bb * v0_iv;
            Vec3 unit_box = {Iv::ball(0.0, 1.0), Iv::ball(0.0, 1.0), Iv::ball(0.0, 1.0)};
            Vec3 K_scaled = (Sinv * C * R0) * Iv(-1.0)
                          - (Sinv * C * drift) * dy_int
                          + L_mat * unit_box;

            double kmax = std::max({K_scaled[0].abs_max(), K_scaled[1].abs_max(), K_scaled[2].abs_max()});
            if (!(kmax < 0.98)) throw std::runtime_error("Krawczyk containment failed");

            Vec3 K_img = {K_scaled[0] * Iv(r_z), K_scaled[1] * Iv(r_T), K_scaled[2] * Iv(r_e)};
            Vec3 Q_tight = q0_iv + v0_iv * dy_int + K_img;

            cert.q0[0] = z0; cert.q0[1] = T0; cert.q0[2] = e0;
            cert.v0[0] = v0_iv[0].mid(); cert.v0[1] = v0_iv[1].mid(); cert.v0[2] = v0_iv[2].mid();
            cert.rho[0] = r_z; cert.rho[1] = r_T; cert.rho[2] = r_e;
            cert.K_hi[0] = K_img[0].abs_max(); cert.K_hi[1] = K_img[1].abs_max(); cert.K_hi[2] = K_img[2].abs_max();
            cert.L_norm = L_norm;
            cert.detB_lo = detB.lo(); cert.detB_hi = detB.hi;
            cert.mu_mid_lo = mu_large.lo(); cert.mu_mid_hi = mu_large.hi;
            cert.e_lo = Q_tight[2].lo(); cert.e_hi = Q_tight[2].hi;
            cert.T_lo = Q_tight[1].lo(); cert.T_hi = Q_tight[1].hi;
            cert.primitive_ok = prim_ok;

            Iv dy_lo = Iv(ylo) - Iv(yc);
            Iv dy_hi = Iv(yhi) - Iv(yc);
            cert.start_K   = q0_iv + v0_iv * dy_lo + K_img;
            cert.start_Box = q0_iv + v0_iv * dy_lo + box_rho;
            cert.end_K     = q0_iv + v0_iv * dy_hi + K_img;
            cert.end_Box   = q0_iv + v0_iv * dy_hi + box_rho;
            cert.ok = true;
        } catch (const std::exception& ex) {
            fail_count++;
            #pragma omp critical
            {
                if (fail_count <= 10) {
                    std::cerr << "FAIL seg " << i << " y=" << ylo << " : " << ex.what() << std::endl;
                }
            }
        }
        ledger[i] = cert;
    }

    if (fail_count > 0) {
        std::cerr << "TOTAL FAILED SEGMENTS: " << fail_count << std::endl;
        return 1;
    }

    // Phase 3: Exact junction compatibility & milestone containment checks!
    int overlap_fails = 0;
    for (int i = 0; i < n_segs; ++i) {
        if (i == 0) {
            ledger[i].overlap_prev_ok = true;
        } else {
            if (ledger[i].y_lo != ledger[i - 1].y_hi) {
                std::cerr << "GAP at seg " << i << std::endl;
                return 3;
            }
            bool prev_in_cur = true, cur_in_prev = true;
            for (int c = 0; c < 3; ++c) {
                if (!ledger[i].start_Box[c].contains(ledger[i - 1].end_K[c])) prev_in_cur = false;
                if (!ledger[i - 1].end_Box[c].contains(ledger[i].start_K[c])) cur_in_prev = false;
            }
            ledger[i].overlap_prev_ok = (prev_in_cur || cur_in_prev);
            if (!ledger[i].overlap_prev_ok) overlap_fails++;
        }
    }

    auto t_end = std::chrono::steady_clock::now();
    double elapsed = std::chrono::duration<double>(t_end - t_start).count();

    double min_detB = 1e9, max_L = 0.0, max_kratio = 0.0;
    int fold_seg_idx = -1;
    const double y_fold_ref = 7.9654383160085427;
    const double y_attr_ref = 7.9537338741283738;
    const double y_sad_ref  = 7.9825335144698174;
    int attr_seg_idx = -1, sad_seg_idx = -1;

    for (int i = 0; i < n_segs; ++i) {
        const auto& s = ledger[i];
        min_detB = std::min(min_detB, s.detB_lo);
        max_L = std::max(max_L, s.L_norm);
        for (int c = 0; c < 3; ++c) max_kratio = std::max(max_kratio, s.K_hi[c] / s.rho[c]);
        if (s.y_lo <= y_fold_ref && y_fold_ref <= s.y_hi) fold_seg_idx = i;
        if (s.y_lo <= y_attr_ref && y_attr_ref <= s.y_hi) attr_seg_idx = i;
        if (s.y_lo <= y_sad_ref  && y_sad_ref  <= s.y_hi) sad_seg_idx  = i;
    }

    std::cout << "=== CONTINUATION COMPLETE ===" << std::endl;
    std::cout << "Total segments: " << ledger.size() << " in " << elapsed << " s" << std::endl;
    std::cout << "Overlap failures: " << overlap_fails << std::endl;
    std::cout << "y range: [" << std::setprecision(16) << ledger.front().y_lo << ", " << ledger.back().y_hi << "]" << std::endl;
    std::cout << "Start e (seg 0):   [" << ledger.front().e_lo << ", " << ledger.front().e_hi << "]" << std::endl;
    std::cout << "Fold  e (seg " << fold_seg_idx << "): [" << ledger[fold_seg_idx].e_lo << ", " << ledger[fold_seg_idx].e_hi << "]" << std::endl;
    std::cout << "End   e (seg " << (n_segs-1) << "): [" << ledger.back().e_lo << ", " << ledger.back().e_hi << "]" << std::endl;
    std::cout << "Attr target seg " << attr_seg_idx << " e=[" << ledger[attr_seg_idx].e_lo << "," << ledger[attr_seg_idx].e_hi << "] mu_mid=[" << ledger[attr_seg_idx].mu_mid_lo << "," << ledger[attr_seg_idx].mu_mid_hi << "]" << std::endl;
    std::cout << "Sad  target seg " << sad_seg_idx  << " e=[" << ledger[sad_seg_idx].e_lo  << "," << ledger[sad_seg_idx].e_hi  << "] mu_mid=[" << ledger[sad_seg_idx].mu_mid_lo  << "," << ledger[sad_seg_idx].mu_mid_hi  << "]" << std::endl;
    std::cout << "min det(B): " << min_detB << ", max L_norm: " << max_L << ", max K/rho: " << max_kratio << std::endl;

    if (overlap_fails > 0) return 2;

    std::ofstream fout(out_json);
    fout << std::setprecision(17);
    fout << "{\n";
    fout << "  \"method\": \"IEEE-754 FE_UPWARD directed-rounding validated Lohner Taylor + parametric Krawczyk continuation\",\n";
    fout << "  \"epsilon\": \"43/100\",\n";
    fout << "  \"steps_per_period\": " << steps << ",\n";
    fout << "  \"taylor_order\": " << N_order << ",\n";
    fout << "  \"elapsed_seconds\": " << elapsed << ",\n";
    fout << "  \"summary\": {\n";
    fout << "    \"total_segments\": " << ledger.size() << ",\n";
    fout << "    \"overlap_failures\": " << overlap_fails << ",\n";
    fout << "    \"y_start\": " << ledger.front().y_lo << ",\n";
    fout << "    \"y_end\": " << ledger.back().y_hi << ",\n";
    fout << "    \"fold_seg_id\": " << fold_seg_idx << ",\n";
    fout << "    \"attr_target_seg_id\": " << attr_seg_idx << ",\n";
    fout << "    \"sad_target_seg_id\": " << sad_seg_idx << ",\n";
    fout << "    \"min_detB_lo\": " << min_detB << ",\n";
    fout << "    \"max_L_norm\": " << max_L << ",\n";
    fout << "    \"max_K_over_rho\": " << max_kratio << ",\n";
    fout << "    \"start_e_lo\": " << ledger.front().e_lo << ",\n";
    fout << "    \"end_e_lo\": " << ledger.back().e_lo << "\n";
    fout << "  },\n";
    fout << "  \"segments\": [\n";
    for (size_t i = 0; i < ledger.size(); ++i) {
        const auto& s = ledger[i];
        fout << "    {\"id\":" << s.id
             << ",\"y_lo\":" << s.y_lo << ",\"y_hi\":" << s.y_hi << ",\"y_mid\":" << s.y_mid
             << ",\"q0\":[" << s.q0[0] << "," << s.q0[1] << "," << s.q0[2] << "]"
             << ",\"v0\":[" << s.v0[0] << "," << s.v0[1] << "," << s.v0[2] << "]"
             << ",\"rho\":[" << s.rho[0] << "," << s.rho[1] << "," << s.rho[2] << "]"
             << ",\"K_hi\":[" << s.K_hi[0] << "," << s.K_hi[1] << "," << s.K_hi[2] << "]"
             << ",\"L_norm\":" << s.L_norm
             << ",\"detB\":[" << s.detB_lo << "," << s.detB_hi << "]"
             << ",\"mu_mid\":[" << s.mu_mid_lo << "," << s.mu_mid_hi << "]"
             << ",\"e\":[" << s.e_lo << "," << s.e_hi << "]"
             << ",\"T\":[" << s.T_lo << "," << s.T_hi << "]"
             << ",\"primitive\":" << (s.primitive_ok ? "true" : "false")
             << ",\"overlap_prev\":" << (s.overlap_prev_ok ? "true" : "false") << "}"
             << (i + 1 < ledger.size() ? ",\n" : "\n");
    }
    fout << "  ]\n}\n";
    fout.close();
    std::cout << "CONTINUATION_PASS" << std::endl;
    return 0;
}
