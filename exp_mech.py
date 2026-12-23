"""
Mechanism experiments.

A) Cap stringency x skill dispersion. Two channels are separated:
   - imbalance channel: present at CV(e)=0, the cap forces a longer cycle which
     is bought by concentrating work, raising fatigue on the bottleneck;
   - skill channel: at CV(e)>0, whether the least competent worker ends up on
     the most heavily loaded station.
   Competence is measured on each station's own task set, not on all tasks.
B) Uncertainty budget Gamma.

Usage:  python3 exp_mech.py
"""

import csv
import os
import statistics
import time

import albcore as A

E_CAP = 2.2
GAMMA = 2.0
N, M = 50, 7
REPS = 9
TL = 1.5


def calibrated_instance(target, cv, seed):
    inst = A.gen_instance(N, M, 0.4, cv, seed)
    a0, wp0, _ = A.solve(inst, "M0", time_limit=TL, seed=seed % 7)
    r0 = A.evaluate(inst, a0, wp0, 0.0)
    scale = target * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
    inst.a = [v * scale for v in inst.a]
    return inst, a0, wp0


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    if sx < 1e-12 or sy < 1e-12:
        return 0.0
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def part_a():
    os.makedirs("results", exist_ok=True)
    f = open(os.path.join("results", "mech.csv"), "w", newline="")
    fl = ["target", "cv", "seed", "cap_slack", "C0_M0", "C0_M1", "C_real_M0",
          "C_real_M1", "E_M0", "E_M1", "L_M0", "L_M1", "F_M0", "F_M1",
          "shift", "pace_share", "load_share", "low_on_heavy", "corr_comp_load"]
    w = csv.DictWriter(f, fieldnames=fl)
    w.writeheader()
    for target in (2.0, 2.6):
        for cv in (0.0, 0.10, 0.20, 0.30):
            for rep in range(REPS):
                seed = 7000 + int(cv * 100) * 13 + rep + int(target * 100)
                inst, a0, wp0 = calibrated_instance(target, cv, seed)
                r0 = A.evaluate(inst, a0, wp0, GAMMA)
                a1, wp1, _ = A.solve(inst, "M1", e_cap=E_CAP, time_limit=TL,
                                     seed=rep)
                r1 = A.evaluate(inst, a1, wp1, GAMMA)

                st1 = A.station_sets(a1, inst.m)
                comp = []
                for k in range(inst.m):
                    w_k = wp1[k]
                    tasks = st1[k]
                    comp.append(sum(inst.e[i][w_k] for i in tasks) / len(tasks)
                                if tasks else 0.0)
                k_low = comp.index(min(comp))
                k_heavy = r1["load"].index(max(r1["load"]))
                row = {
                    "target": target, "cv": cv, "seed": seed,
                    "cap_slack": int(r0["E_max"] <= E_CAP + 1e-9),
                    "C0_M0": round(r0["C0"], 3), "C0_M1": round(r1["C0"], 3),
                    "C_real_M0": round(r0["C_real"], 3),
                    "C_real_M1": round(r1["C_real"], 3),
                    "E_M0": round(r0["E_max"], 3), "E_M1": round(r1["E_max"], 3),
                    "L_M0": round(r0["L_max"], 3), "L_M1": round(r1["L_max"], 3),
                    "F_M0": round(r0["F_max"], 4), "F_M1": round(r1["F_max"], 4),
                    "shift": round(r1["F_max"] - r0["F_max"], 4),
                    "pace_share": round(1.0 - r0["C0"] / r1["C0"], 4),
                    "load_share": round(1.0 - r1["L_max"] / r0["L_max"], 4),
                    "low_on_heavy": int(k_low == k_heavy),
                    "corr_comp_load": round(pearson(comp, r1["load"]), 4),
                }
                w.writerow(row)
                f.flush()
                print(f"tgt={target:.1f} cv={cv:.2f} r={rep} "
                      f"dF={row['shift']:+.4f} pace={100*row['pace_share']:5.1f}% "
                      f"load={100*row['load_share']:5.1f}% "
                      f"corr={row['corr_comp_load']:+.2f} "
                      f"loH={row['low_on_heavy']}", flush=True)
    f.close()


def part_b():
    f = open(os.path.join("results", "robust.csv"), "w", newline="")
    fl = ["n", "seed", "gamma", "C_wc", "C0", "E_max", "F_max", "price"]
    w = csv.DictWriter(f, fieldnames=fl)
    w.writeheader()
    for rep in range(6):
        seed = 8100 + rep
        inst = A.gen_instance(N, M, 0.4, 0.15, seed)
        a0, wp0, _ = A.solve(inst, "M0", time_limit=TL, seed=rep)
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        scale = 2.4 * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
        inst.a = [v * scale for v in inst.a]
        base = None
        for g in (0.0, 1.0, 2.0, 3.0):
            a, wp, _ = A.solve(inst, "M3", e_cap=E_CAP, gamma=g,
                               time_limit=TL, seed=rep)
            r = A.evaluate(inst, a, wp, g)
            if base is None:
                base = r["C_wc"]
            w.writerow({"n": N, "seed": seed, "gamma": g,
                        "C_wc": round(r["C_wc"], 3),
                        "C0": round(r["C0"], 3),
                        "E_max": round(r["E_max"], 3),
                        "F_max": round(r["F_max"], 4),
                        "price": round(100.0 * (r["C_wc"] - base) / base, 2)})
            f.flush()
    f.close()


if __name__ == "__main__":
    t = time.time()
    print("=== A ===")
    part_a()
    print("=== B ===")
    part_b()
    print(f"total {time.time()-t:.1f}s")
