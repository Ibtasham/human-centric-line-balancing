"""Re-run the n = 100 cells with a longer search budget.

The 7 s budget was found to be short on 1 of 9 instances for M3 (14.3%) and by
about 1% on average for M0. This script repeats the calibration once, caches
it, then solves each model at the same enlarged budget so the four-model
comparison stays balanced.

Usage:  python3 exp_rerun.py calib
        python3 exp_rerun.py <model> <budget_s>
Writes results/calib100.json and appends to results/main_long.csv.
"""

import csv
import json
import os
import sys
import time

import albcore as A

E_CAP = 2.2
GAMMA = 2.0
CV = 0.15
TARGET_E = 2.4
TL = 7.0
N = 100
CACHE = "results/calib100.json"

FIELDS = ["n", "m", "os", "cv", "target_E", "seed", "model", "C0", "C_real",
          "C_wc", "E_max", "E_mean", "L_max", "F_max", "F_mean", "empty",
          "lb", "gap_pct", "feasible", "tasks_moved", "crew_changed", "secs",
          "budget"]


def seeds():
    out = []
    for os_t in (0.2, 0.4, 0.6):
        for rep in range(3):
            out.append((os_t, rep, 1000 * N + int(os_t * 100) + rep))
    return out


def calib():
    m = max(3, int(round(N / 7.0)))
    cache = {}
    for os_t, rep, seed in seeds():
        inst = A.gen_instance(N, m, os_t, CV, seed)
        a0, wp0, _ = A.solve(inst, "M0", time_limit=TL, seed=rep)
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
        inst.a = [v * scale for v in inst.a]
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        cache[str(seed)] = dict(os=inst.os, rep=rep, scale=scale,
                                f_bar=r0["F_max"], a0=a0, wp0=wp0,
                                lb=A.lower_bounds(inst, e_cap=E_CAP))
        print(f"calib os={inst.os:.3f} seed={seed} scale={scale:.4f} "
              f"F={r0['F_max']:.4f} C0={r0['C0']:.2f}", flush=True)
    os.makedirs("results", exist_ok=True)
    with open(CACHE, "w") as f:
        json.dump(cache, f)


def run_model(model, budget):
    with open(CACHE) as f:
        cache = json.load(f)
    path = "results/main_long.csv"
    new = not os.path.exists(path)
    fh = open(path, "a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if new:
        w.writeheader()

    m = max(3, int(round(N / 7.0)))
    for os_t, rep, seed in seeds():
        c = cache[str(seed)]
        inst = A.gen_instance(N, m, os_t, CV, seed)
        inst.a = [v * c["scale"] for v in inst.a]
        a0, wp0 = c["a0"], c["wp0"]
        gamma = GAMMA if model == "M3" else 0.0
        fcap = c["f_bar"] if model in ("M2", "M3") else None
        ecap = None if model == "M0" else E_CAP

        t0 = time.time()
        a, wp, _ = A.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=gamma,
                           time_limit=budget, seed=rep)
        r = A.evaluate(inst, a, wp, gamma)
        feas = (r["empty"] == 0
                and (ecap is None or r["E_max"] <= ecap + 1e-6)
                and (fcap is None or r["F_max"] <= fcap + 1e-6))
        moved = sum(1 for i in range(N) if a[i] != a0[i]) / N
        crew = int(list(wp) != list(wp0))
        w.writerow({"n": N, "m": m, "os": round(inst.os, 3), "cv": CV,
                    "target_E": TARGET_E, "seed": seed, "model": model,
                    "C0": round(r["C0"], 3), "C_real": round(r["C_real"], 3),
                    "C_wc": round(r["C_wc"], 3), "E_max": round(r["E_max"], 3),
                    "E_mean": round(r["E_mean"], 3), "L_max": round(r["L_max"], 3),
                    "F_max": round(r["F_max"], 4), "F_mean": round(r["F_mean"], 4),
                    "empty": r["empty"], "lb": round(c["lb"], 3),
                    "gap_pct": round(100 * (r["C0"] - c["lb"]) / c["lb"], 2),
                    "feasible": int(feas), "tasks_moved": round(moved, 4),
                    "crew_changed": crew, "secs": round(time.time() - t0, 2),
                    "budget": budget})
        fh.flush()
        print(f"os={inst.os:.2f} r={rep} {model} C0={r['C0']:7.2f} "
              f"Cr={r['C_real']:7.2f} Cwc={r['C_wc']:7.2f} "
              f"E={r['E_max']:5.2f} feas={int(feas)}", flush=True)
    fh.close()


if __name__ == "__main__":
    if sys.argv[1] == "calib":
        calib()
    else:
        run_model(sys.argv[1], float(sys.argv[2]))
