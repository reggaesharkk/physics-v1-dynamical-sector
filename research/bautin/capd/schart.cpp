// Symmetric half-period chart near the Hopf point: validated C^0/C^1/C^2 data
// of the shooting map of the doubled system (BAUTIN.md, Section 3).
//
// The polynomial extension of the soft-wall system (deviations from the
// equilibrium p = (1/2, p_y, 1); v = tanh(z/E_z), w = tanh(y/E_y)):
//   X' = -2X + Z/2 - XZ
//   Y' = H = w0 X - Y/4 - XY/2 - W/2           (10 - p_y = 2 w0, w0 = tanh(p_y/E_y))
//   Z' = kappa H + e V H - Z                   (e = kappa / t1, t1 = tanh(1/E_z))
//   V' = (u1 - 2 t1 V - V^2) Z' / E_z          (u1 = 1 - t1^2)
//   W' = (cp - 2 w0 W - W^2) Y' / E_y          (cp = 1 - w0^2)
// Two orbit pieces u1 = p + rho a + s b, u2 = p - rho a + s b (s = rho^2), the
// first run for time T1 = Tb + rho dT, the second for T2 = Tb - rho dT, both
// rescaled to tau in [0, 1]; then
//   a' = Tb f_a + s dT f_b,   b' = Tb f_b + dT f_a,
// with f_a = (f(u1) - f(u2))/(2 rho), f_b = (f(u1) + f(u2))/(2 s) computed by
// the exact product rule of the doubled arithmetic (polynomial in s only):
//   (PQ)_a = P0 Q_a + Q0 P_a + s (P_a Q_b + P_b Q_a)
//   (PQ)_b = P0 Q_b + Q0 P_b + P_a Q_a + s P_b Q_b.
// Phase 1 (pseudo-time sigma in [0, 1]) moves the gate states from V = W = 0
// at the equilibrium along the straight segments z = 1 + sigma Z_pm(0),
// y = p_y + sigma Y_pm(0), so that V, W take their exact values
// tanh(z/E_z) - t1, tanh(y/E_y) - w0 at the two initial points without any
// special function or removable singularity.  Phase 2 is the flow above.
//
// State (15): Xa Ya Za Va Wa Xb Yb Zb Vb Wb s Tb dT kappa Ez.
// Parameters: w0, cp, 1/E_y (interval balls over the E_y box).
// Input (stdin, all numbers as C99 hexadecimal floats):
//   mode order          mode 0: value; 1: value + Jacobian; 2: + Hessian
//   15 lines lo hi      initial box of the state
//   3 lines lo hi       w0, cp, 1/E_y
// Output: "V i lo hi" for the 6 residual components
//   R = (Xa, Ya - 1, Za + gamma, Xb, Yb - beta_y, Zb - beta_z)(end),
// "J i j lo hi" for the derivatives with respect to the 8 inputs
//   (gamma, beta_y, beta_z, Tb, dT, kappa, s, Ez),
// "H i j k lo hi" (j <= k) for the second derivatives (not normalized), and
// "END" on success.  Every bound is an outward-rounded CAPD interval end.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include "capd/capdlib.h"
using namespace capd;
using capd::autodiff::Node;

struct T3 {            // doubled quantity: base value o (zero if zo), parts a, b
  Node o, a, b;
  bool zo;
};

static Node S_;        // the state s (set inside the field functions)

static T3 dev(const Node& a, const Node& b) { T3 r; r.a = a; r.b = b; r.zo = true; return r; }
static T3 add(const T3& p, const T3& q) {
  T3 r; r.a = p.a + q.a; r.b = p.b + q.b; r.zo = p.zo && q.zo;
  if (!r.zo) r.o = (p.zo ? q.o : (q.zo ? p.o : p.o + q.o));
  return r;
}
static T3 sub(const T3& p, const T3& q) {
  T3 r; r.a = p.a - q.a; r.b = p.b - q.b; r.zo = p.zo && q.zo;
  if (!r.zo) r.o = (p.zo ? -q.o : (q.zo ? p.o : p.o - q.o));
  return r;
}
static T3 scale(const Node& c, const T3& p) {
  T3 r; r.a = c * p.a; r.b = c * p.b; r.zo = p.zo; if (!p.zo) r.o = c * p.o; return r;
}
static T3 scaled(double c, const T3& p) {
  T3 r; r.a = c * p.a; r.b = c * p.b; r.zo = p.zo; if (!p.zo) r.o = c * p.o; return r;
}
static T3 mul(const T3& p, const T3& q) {
  T3 r;
  Node a = S_ * (p.a * q.b + p.b * q.a);
  Node b = p.a * q.a + S_ * (p.b * q.b);
  if (!p.zo) { a = a + p.o * q.a; b = b + p.o * q.b; }
  if (!q.zo) { a = a + q.o * p.a; b = b + q.o * p.b; }
  r.a = a; r.b = b; r.zo = p.zo || q.zo;
  if (!r.zo) r.o = p.o * q.o;
  return r;
}
static T3 withbase(const Node& o, const T3& p) {   // o + p, p with zero base
  T3 r = p; r.o = o; r.zo = false; return r;
}

struct Consts { Node t1, u1, iE, e; };
static Consts consts(Node in[]) {
  Consts c;
  Node q = exp((-2.0) / in[14]);
  c.t1 = (1.0 - q) / (1.0 + q);
  c.u1 = (4.0 * q) / sqr(1.0 + q);
  c.iE = 1.0 / in[14];
  c.e = in[13] / c.t1;
  return c;
}

// the doubled polynomial field f = (f1..f5) at the state
static void doubled_field(Node in[], Node params[], const Consts& c, T3 f[5]) {
  T3 X = dev(in[0], in[5]), Y = dev(in[1], in[6]), Z = dev(in[2], in[7]);
  T3 V = dev(in[3], in[8]), W = dev(in[4], in[9]);
  Node w0 = params[0], cp = params[1], iEy = params[2];
  T3 XZ = mul(X, Z), XY = mul(X, Y);
  f[0] = sub(add(scaled(-2.0, X), scaled(0.5, Z)), XZ);
  T3 H = sub(sub(sub(scale(w0, X), scaled(0.25, Y)), scaled(0.5, XY)), scaled(0.5, W));
  f[1] = H;
  T3 VH = mul(V, H);
  f[2] = sub(add(scale(in[13], H), scale(c.e, VH)), Z);
  T3 G = withbase(c.u1, sub(scale(-2.0 * c.t1, V), mul(V, V)));
  f[3] = scale(c.iE, mul(G, f[2]));
  T3 Gw = withbase(cp, sub(scale(-2.0 * w0, W), mul(W, W)));
  f[4] = scale(iEy, mul(Gw, H));
}

static void phase2(Node /*t*/, Node in[], int, Node out[], int, Node params[], int) {
  S_ = in[10];
  Consts c = consts(in);
  T3 f[5];
  doubled_field(in, params, c, f);
  Node Tb = in[11], dT = in[12];
  for (int i = 0; i < 5; ++i) {
    out[i] = Tb * f[i].a + S_ * (dT * f[i].b);
    out[5 + i] = Tb * f[i].b + dT * f[i].a;
  }
  for (int i = 10; i < 15; ++i) out[i] = 0.0 * in[i];
}

static void phase1(Node /*t*/, Node in[], int, Node out[], int, Node params[], int) {
  S_ = in[10];
  Consts c = consts(in);
  T3 Y = dev(in[1], in[6]), Z = dev(in[2], in[7]);
  T3 V = dev(in[3], in[8]), W = dev(in[4], in[9]);
  Node w0 = params[0], cp = params[1], iEy = params[2];
  T3 G = withbase(c.u1, sub(scale(-2.0 * c.t1, V), mul(V, V)));
  T3 dV = scale(c.iE, mul(G, Z));
  T3 Gw = withbase(cp, sub(scale(-2.0 * w0, W), mul(W, W)));
  T3 dW = scale(iEy, mul(Gw, Y));
  for (int i = 0; i < 15; ++i) out[i] = 0.0 * in[i];
  out[3] = dV.a; out[8] = dV.b;
  out[4] = dW.a; out[9] = dW.b;
}

static interval rd(FILE* f) {
  char a[128], b[128];
  if (fscanf(f, "%127s %127s", a, b) != 2) { fprintf(stderr, "input\n"); exit(2); }
  double lo = strtod(a, nullptr), hi = strtod(b, nullptr);
  if (!(lo <= hi)) { fprintf(stderr, "bad interval\n"); exit(2); }
  return interval(lo, hi);
}

static void pr(const char* tag, const interval& v) {
  printf("%s %a %a\n", tag, v.leftBound(), v.rightBound());
}

int main() {
  int mode, order;
  if (scanf("%d %d", &mode, &order) != 2) return 2;
  IVector x(15);
  for (int i = 0; i < 15; ++i) x[i] = rd(stdin);
  interval par[3];
  for (int i = 0; i < 3; ++i) par[i] = rd(stdin);
  try {
    IMap f1(phase1, 15, 15, 3, 2), f2(phase2, 15, 15, 3, 2);
    for (int i = 0; i < 3; ++i) { f1.setParameter(i, par[i]); f2.setParameter(i, par[i]); }
    IC2OdeSolver s1(f1, order), s2(f2, order);
    IC2TimeMap tm1(s1), tm2(s2);
    IVector val(15);
    IMatrix D(15, 15);
    IHessian Hs(15, 15);
    if (mode == 0) {
      C0Rect2Set set(x);
      tm1(interval(1.0), set);
      tm2(interval(2.0), set);
      val = IVector(set);
    } else if (mode == 1) {
      C1Rect2Set set(x);
      tm1(interval(1.0), set);
      tm2(interval(2.0), set);
      val = IVector(set);
      D = IMatrix(set);
    } else {
      C2Rect2Set set(x);
      tm1(interval(1.0), set);
      tm2(interval(2.0), set);
      val = IVector(set);
      D = IMatrix(set);
      Hs = IHessian(set);
    }
    const int rows[6] = {0, 1, 2, 5, 6, 7};
    const int cols[8] = {2, 6, 7, 11, 12, 13, 10, 14};
    interval R[6];
    R[0] = val[0]; R[1] = val[1] - 1.0; R[2] = val[2] + x[2];
    R[3] = val[5]; R[4] = val[6] - x[6]; R[5] = val[7] - x[7];
    char tag[64];
    for (int i = 0; i < 6; ++i) { snprintf(tag, sizeof tag, "V %d", i); pr(tag, R[i]); }
    if (mode >= 1) {
      for (int i = 0; i < 6; ++i)
        for (int j = 0; j < 8; ++j) {
          interval d = D[rows[i]][cols[j]];      // IMatrix: [] is 0-based, () is 1-based
          if (i == 2 && j == 0) d += 1.0;      // + gamma
          if (i == 4 && j == 1) d -= 1.0;      // - beta_y
          if (i == 5 && j == 2) d -= 1.0;      // - beta_z
          snprintf(tag, sizeof tag, "J %d %d", i, j); pr(tag, d);
        }
    }
    if (mode >= 2) {
      // CAPD stores normalized second-order coefficients: h(i,j,k) multiplies
      // dx_j dx_k in the Taylor expansion over j <= k; the second derivative is
      // 2 h(i,j,j) on the diagonal and h(i,j,k) (j < k) off it.
      for (int i = 0; i < 6; ++i)
        for (int j = 0; j < 8; ++j)
          for (int k = j; k < 8; ++k) {
            interval h = Hs(rows[i], cols[j], cols[k]);
            if (j == k) h = 2.0 * h;
            snprintf(tag, sizeof tag, "H %d %d %d", i, j, k); pr(tag, h);
          }
    }
    printf("END\n");
  } catch (std::exception& ex) {
    printf("FAIL %s\n", ex.what());
    return 1;
  }
  return 0;
}
