#!/usr/bin/env python3
"""Exploratory weighted-norm bound for the e=20 periodic signal.

This computes one numerical trajectory and one-period quadrature only.  It
does not validate the orbit, the period, or the sign of the integral with
interval arithmetic, and it is not a proof of orbital stability.
"""
from __future__ import annotations

import json
from math import exp, sinh, tanh
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

PARAMS = {
    "k": 1.0,
    "b": 1.0,
    "G": 1.0,
    "c": 1.0,
    "K": 2.0,
    "R": 1.0 / (2.0 * tanh(1.0)),
    "epsH": 1.0,
    "epsI": 1.0,
    "e": 20.0,
    "g": 1.0,
    "Istar": 1.0,
}
INITIAL = [0.4, 0.8, 0.8]
T_FINAL = 1000.0
RTOL = 2e-12
ATOL = 2e-14
MAX_STEP = 0.08
# Small fixed rational weights; w3 is normalized to 1.
WEIGHTS = [189.0 / 1000.0, 7.0 / 125.0, 1.0]
DISCARDED_WEIGHTS = [1.0 / 5.0, 1.0 / 20.0, 1.0]


def gate(x: np.ndarray | float, eps: float) -> np.ndarray | float:
    return np.tanh(x / eps)


def field(t: float, state: np.ndarray) -> np.ndarray:
    p = PARAMS
    gamma, H, I = state
    Hdot = p["c"] * gamma * (p["K"] - H) - p["R"] * gate(H, p["epsH"])
    return np.asarray(
        [
            p["k"] * I * (1.0 - gamma / p["G"]) - p["b"] * gamma,
            Hdot,
            p["e"] * gate(I, p["epsI"]) * Hdot + p["g"] * (p["Istar"] - I),
        ]
    )


def gamma_peak(t: float, state: np.ndarray) -> float:
    return float(field(t, state)[0])


gamma_peak.direction = -1
gamma_peak.terminal = False


def run() -> dict[str, object]:
    sol = solve_ivp(
        field,
        (0.0, T_FINAL),
        INITIAL,
        method="DOP853",
        rtol=RTOL,
        atol=ATOL,
        max_step=MAX_STEP,
        dense_output=True,
        events=gamma_peak,
    )
    events = sol.t_events[0]
    if len(events) < 8:
        raise RuntimeError(f"too few detected gamma maxima: {len(events)}")
    t0, t1 = float(events[-2]), float(events[-1])
    period = t1 - t0
    times = np.linspace(t0, t1, 5001)
    gamma, H, I = sol.sol(times)
    p = PARAMS

    Hdot = p["c"] * gamma * (p["K"] - H) - p["R"] * gate(H, p["epsH"])
    A = p["b"] + p["k"] * I / p["G"]
    D = p["c"] * gamma + (p["R"] / p["epsH"]) * (
        1.0 - gate(H, p["epsH"]) ** 2
    )
    P0 = p["k"] * (1.0 - gamma / p["G"])
    Q = p["c"] * (p["K"] - H)
    s = gate(I, p["epsI"])
    s_prime = (1.0 - s**2) / p["epsI"]
    divergence = -A - D - p["g"] + p["e"] * s_prime * Hdot

    def weighted_bound(weights: list[float]) -> tuple[np.ndarray, float]:
        w1, w2, w3 = weights
        row_1 = A + P0 * w3 / w1
        row_2 = Q * w1 / w2 + D
        row_3 = (
            p["e"] * s * Q * w1 / w3
            + p["e"] * s * D * w2 / w3
            + p["g"]
            - p["e"] * s_prime * Hdot
        )
        log_norm = np.maximum.reduce([row_1, row_2, row_3])
        total = log_norm + divergence
        return log_norm, float(np.trapezoid(total, times))

    logarithmic_norm_bound, integral = weighted_bound(WEIGHTS)
    mean_integrand = integral / period
    _, discarded_integral = weighted_bound(DISCARDED_WEIGHTS)

    Aeq = p["b"] + p["k"] * p["Istar"] / p["G"]
    Deq = 0.5 + 1.0 / sinh(2.0)
    P0eq = 0.5
    Qeq = 1.0
    S = Aeq + Deq + p["g"]
    ecrit = (
        Aeq * Deq
        + p["g"] * (Aeq + Deq)
        - Aeq * Deq * p["g"] / S
    ) / (tanh(1.0) * P0eq * Qeq)

    return {
        "status": "NUMERICAL_EXPLORATORY_NOT_VALIDATED",
        "claim_scope": (
            "Numerical estimate of a sufficient weighted-norm Floquet "
            "criterion on one detected periodic signal; not a stability proof."
        ),
        "parameters": PARAMS,
        "initial_state": INITIAL,
        "solver": {
            "method": "DOP853",
            "rtol": RTOL,
            "atol": ATOL,
            "max_step": MAX_STEP,
            "integration_end": T_FINAL,
            "sample_points_per_period_including_endpoints": len(times),
        },
        "critical_gain_estimate": ecrit,
        "gamma_maxima_detected": len(events),
        "cycle_window": [t0, t1],
        "period_estimate": period,
        "weights_exact": ["189/1000", "7/125", "1"],
        "weights_numeric": WEIGHTS,
        "mean_divergence_estimate": float(np.trapezoid(divergence, times) / period),
        "discarded_simple_weight_trial": {
            "weights_exact": ["1/5", "1/20", "1"],
            "mean_sum_estimate": discarded_integral / period,
            "one_period_integral_estimate": discarded_integral,
            "reason_discarded": "The sampled bound is positive, so it does not certify contraction.",
        },
        "mean_weighted_log_norm_estimate": float(
            np.trapezoid(logarithmic_norm_bound, times) / period
        ),
        "mean_sum_estimate": mean_integrand,
        "one_period_integral_estimate": integral,
        "exp_integral_estimate": exp(integral),
        "state_ranges_on_sampled_cycle": {
            "gamma": [float(np.min(gamma)), float(np.max(gamma))],
            "H": [float(np.min(H)), float(np.max(H))],
            "I": [float(np.min(I)), float(np.max(I))],
        },
        "limitations": [
            "The periodic orbit has not been rigorously validated.",
            "The period and integral are quadrature estimates, not enclosures.",
            "No variational equation or actual Floquet multiplier was numerically integrated.",
            "The inequality is a sufficient criterion, not a necessary one.",
        ],
    }


if __name__ == "__main__":
    result = run()
    output = Path(__file__).with_name("weighted_floquet_bound_scan.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
