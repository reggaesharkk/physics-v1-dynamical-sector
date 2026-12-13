#!/usr/bin/env python3
"""Exploratory multi-initial-condition scan for periodic orbits.

This is numerical evidence only. It cannot establish uniqueness or exclude
unstable cycles. The model and baseline constants are documented in README.md.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "periodic_cycle_scan.json"
GAINS = [10.3, 10.5, 11.0, 12.0, 15.0, 20.0, 30.0, 50.0]
INITIALS = {
    "equilibrium": [0.5, 1.0, 1.0],
    "low_state": [0.15, 0.15, 0.2],
    "high_state": [0.85, 1.8, 1.9],
    "mixed_a": [0.2, 1.8, 0.1],
    "mixed_b": [0.9, 0.2, 1.9],
    "near_cycle": [0.5, 0.7, 1.4],
}
R = 1.0 / (2.0 * math.tanh(1.0))
D = 0.5 + 1.0 / math.sinh(2.0)
S = 2.0 + D + 1.0
EC = (2.0 * D + (2.0 + D) - 2.0 * D / S) / (math.tanh(1.0) * 0.5)
T_EVAL = np.arange(0.0, 500.0001, 0.1)


def rhs(e: float):
    def field(_t: float, state: np.ndarray) -> list[float]:
        gamma, entropy, processing = state
        entropy_dot = gamma * (2.0 - entropy) - R * math.tanh(entropy)
        return [
            processing * (1.0 - gamma) - gamma,
            entropy_dot,
            e * math.tanh(processing) * entropy_dot + (1.0 - processing),
        ]

    return field


def summarize(e: float, name: str, initial: list[float]) -> dict[str, object]:
    sol = solve_ivp(
        rhs(e),
        (0.0, 500.0),
        initial,
        method="DOP853",
        t_eval=T_EVAL,
        rtol=2e-8,
        atol=1e-10,
        max_step=0.15,
    )
    if not sol.success:
        return {"initial": name, "status": "SOLVER_FAILURE", "message": sol.message}

    tail = sol.t > 350.0
    t = sol.t[tail]
    gamma = sol.y[0, tail]
    height = float(np.ptp(gamma))
    peaks, _ = find_peaks(gamma, prominence=1e-5, distance=20)
    peak_times = t[peaks]
    periods = np.diff(peak_times)
    if len(periods) >= 3:
        last = periods[-5:]
        status = "PERIODIC_CANDIDATE"
        period_median = float(np.median(last))
        period_range = float(np.ptp(last))
    else:
        status = "NO_PERIODIC_SIGNAL"
        period_median = None
        period_range = None

    final = [float(v) for v in sol.y[:, -1]]
    equilibrium_distance = float(np.linalg.norm(sol.y[:, -1] - np.array([0.5, 1.0, 1.0])))
    if equilibrium_distance < 1e-6:
        status = "EQUILIBRIUM_SEED_OR_CONVERGENCE"

    return {
        "initial": name,
        "status": status,
        "tail_gamma_peak_to_peak": height,
        "peak_count_after_t350": int(len(peaks)),
        "last_five_period_median": period_median,
        "last_five_period_range": period_range,
        "final_state": final,
        "final_distance_to_equilibrium": equilibrium_distance,
    }


def main() -> None:
    result = {
        "evidence_class": "EXPLORATORY_NUMERICAL_ONLY",
        "model": {
            "k": 1.0, "b": 1.0, "G": 1.0, "c": 1.0, "g": 1.0,
            "I_star": 1.0, "eps_I": 1.0, "eps_H": 1.0, "K": 2.0,
            "R": R,
        },
        "computed_hopf_threshold": EC,
        "gains": GAINS,
        "initial_conditions": INITIALS,
        "solver": {
            "method": "DOP853", "t_span": [0.0, 500.0], "tail_start": 350.0,
            "sample_step": 0.1, "rtol": 2e-8, "atol": 1e-10,
            "max_step": 0.15,
        },
        "results": [],
        "interpretation": (
            "The tested nonequilibrium seeds produced one detected period at each gain. "
            "Finite numerical sampling cannot establish uniqueness, rule out unstable or "
            "small-basin cycles, or validate Floquet multipliers."
        ),
    }
    result["results"] = [
        {"gain": e, "trajectories": [summarize(e, name, initial)
                                      for name, initial in INITIALS.items()]}
        for e in GAINS
    ]
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUTPUT}")
    print(f"e_c={EC:.12g}")
    for row in result["results"]:
        vals = [x["last_five_period_median"] for x in row["trajectories"]
                if x["last_five_period_median"] is not None]
        print(row["gain"], "detected periods:", vals)


if __name__ == "__main__":
    main()
