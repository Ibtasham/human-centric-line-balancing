"""Second run of the main study at any size, with a longer budget.

Paired with the first run by exp_main.py, this gives two runs per
(instance, model) so the reported value can be the better feasible solution.

Usage:  python3 exp_rerun_n.py calib <n>
        python3 exp_rerun_n.py run <n> <model> <budget_s>
Writes results/calib<n>.json and appends to results/main_long_<n>.csv.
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
TL = {20: 1.2, 50: 2.0, 100: 7.0}
REPS = {20: 5, 50: 5, 100: 3}
OS_LIST = (0.2, 0.4, 0.6)

FIELDS = ["n", "m", "os", "cv", "target_E", "seed", "model", "C0", "C_real",
          "C_wc", "E_max", "E_mean", "L_max", "F_max", "F_mean", "empty",
          "lb", "gap_pct", "feasible", "tasks_moved", "crew_changed", "secs",
          "budget"]


def seeds(n):
    out = []
    for os_t in OS_LIST:
        for rep in range(REPS[n]):
            out.append((os_t, rep, 1000 * n + int(os_t * 100) + rep))
    return out


def calib(n):
    m = max(3, int(round(n / 7.0)))
    cache = {}
    for os_t, rep, seed in seeds(n):
        inst = A.gen_instance(n, m, os_t, CV, seed)
        a0, wp0, _ = A.solve(inst, "M0", time_limit=TL[n], seed=rep)
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
        inst.a = [v * scale for v in inst.a]
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        cache[str(seed)] = dict(os=inst.os, rep=rep, scale=scale,
                                f_bar=r0["F_max"], a0=a0, wp0=wp0,
                                lb=A.lower_bounds(inst, e_cap=E_CAP))
        print(f"calib n={n} os={inst.os:.3f} seed={seed} scale={scale:.4f} "
              f"F={r0['F_max']:.4f} C0={r0['C0']:.2f}", flush=True)
    with open(f"results/calib{n}.json", "w") as f:
        json.dump(cache, f)


def run(n, model, budget, offset=0):
    with open(f"results/calib{n}.json") as f:
        cache = json.load(f)
    path = f"results/main_long_{n}.csv"
    new = not os.path.exists(path)
    fh = open(path, "a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if new:
        w.writeheader()

    m = max(3, int(round(n / 7.0)))
    for os_t, rep, seed in seeds(n):
        c = cache[str(seed)]
        inst = A.gen_instance(n, m, os_t, CV, seed)
        inst.a = [v * c["scale"] for v in inst.a]
        a0, wp0 = c["a0"], c["wp0"]
        gamma = GAMMA if model == "M3" else 0.0
        fcap = c["f_bar"] if model in ("M2", "M3") else None
        ecap = None if model == "M0" else E_CAP

        t0 = time.time()
        a, wp, _ = A.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=gamma,
                           time_limit=budget, seed=rep + 100 * offset)
        r = A.evaluate(inst, a, wp, gamma)
        feas = (r["empty"] == 0
                and (ecap is None or r["E_max"] <= ecap + 1e-6)
                and (fcap is None or r["F_max"] <= fcap + 1e-6))
        moved = sum(1 for i in range(n) if a[i] != a0[i]) / n
        crew = int(list(wp) != list(wp0))
        w.writerow({"n": n, "m": m, "os": round(inst.os, 3), "cv": CV,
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
        print(f"n={n} os={inst.os:.2f} r={rep} {model} C0={r['C0']:7.2f} "
              f"Cr={r['C_real']:7.2f} Cwc={r['C_wc']:7.2f} "
              f"E={r['E_max']:5.2f} feas={int(feas)}", flush=True)
    fh.close()


if __name__ == "__main__":
    if sys.argv[1] == "calib":
        calib(int(sys.argv[2]))
    else:
        run(int(sys.argv[2]), sys.argv[3], float(sys.argv[4]),
            int(sys.argv[5]) if len(sys.argv) > 5 else 0)
