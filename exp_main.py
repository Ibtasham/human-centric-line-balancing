"""Main computational study (re-run with the deterministic albsolve solver).

Models
  M0  time only, nominal cycle time
  M1  ergonomic cap, nominal cycle time objective
  M2  ergonomic cap + fatigue cap (F must not exceed the time-optimal design's
      own steady-state fatigue), realised cycle time objective
  M3  M2 plus budget-of-uncertainty robustness, Gamma = 2

Each instance is calibrated so the time-optimal design's exposure index equals
TARGET_E = 2.4, which places the acceptable-band cap (2.2) just below the
unconstrained optimum: the regime where the cap can discriminate.

Search: albsolve.solve, deterministic iteration budget scaling with instance
size (iters = iter_k * n * m per start), multi-start, warm starts from the
less-constrained model's best feasible design (M0 -> M1 -> M2/M3).

Usage:  python3 exp_main.py [n ...]
Appends to results/main.csv.
"""

import csv
import os
import sys
import time

import albcore as A
import albsolve as S

E_CAP = 2.2
GAMMA = 2.0
CV = 0.15
TARGET_E = 2.4
OS_LIST = (0.2, 0.4, 0.6)
REPS = {20: 5, 50: 5, 100: 3}
TL = {20: 1.2, 50: 2.0, 100: 7.0}

FIELDS = ["n", "m", "os", "cv", "target_E", "seed", "model", "C0", "C_real",
          "C_wc", "E_max", "E_mean", "L_max", "F_max", "F_mean", "empty",
          "lb", "gap_pct", "feasible", "tasks_moved", "crew_changed", "secs",
          "iters", "starts", "budget"]


def run(ns):
    os.makedirs("results", exist_ok=True)
    path = os.path.join("results", "main.csv")
    new = not os.path.exists(path)
    existing = set()
    if os.path.exists(path):
        with open(path, newline="") as ef:
            for r in csv.DictReader(ef):
                existing.add((r["n"], r["seed"], r["model"]))
    f = open(path, "a", newline="")
    w = csv.DictWriter(f, fieldnames=FIELDS)
    if new:
        w.writeheader()

    for n in ns:
        m = max(3, int(round(n / 7.0)))
        for os_t in OS_LIST:
            for rep in range(REPS[n]):
                seed = 1000 * n + int(os_t * 100) + rep
                if all((str(n), str(seed), mdl) in existing for mdl in ("M0","M1","M2","M3")):
                    print(f"skip n={n} seed={seed}", flush=True)
                    continue
                inst = A.gen_instance(n, m, os_t, CV, seed)
                lb = A.lower_bounds(inst, e_cap=E_CAP)

                t0 = time.time()
                a0, wp0, st0 = S.solve(inst, "M0", n_starts=3, seed=rep,
                                       iter_k=120)
                r0 = A.evaluate(inst, a0, wp0, 0.0)
                scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
                inst.a = [v * scale for v in inst.a]
                r0 = A.evaluate(inst, a0, wp0, 0.0)
                f_bar = r0["F_max"]

                base = {"n": n, "m": m, "os": round(inst.os, 3), "cv": CV,
                        "target_E": TARGET_E, "seed": seed, "lb": round(lb, 3)}

                out = {}

                def emit(model, a, wp, r, feas, st, tstart, moved, crew):
                    w.writerow(dict(base, model=model,
                                    C0=round(r["C0"], 3),
                                    C_real=round(r["C_real"], 3),
                                    C_wc=round(r["C_wc"], 3),
                                    E_max=round(r["E_max"], 3),
                                    E_mean=round(r["E_mean"], 3),
                                    L_max=round(r["L_max"], 3),
                                    F_max=round(r["F_max"], 4),
                                    F_mean=round(r["F_mean"], 4),
                                    empty=r["empty"], feasible=int(feas),
                                    gap_pct=round(100 * (r["C0"] - lb) / lb, 2),
                                    tasks_moved=round(moved, 4),
                                    crew_changed=crew,
                                    secs=round(time.time() - tstart, 2),
                                    iters=st["iters"], starts=st["runs"],
                                    budget=st["budget"]))
                    f.flush()
                    print(f"n={n:3d} os={inst.os:.2f} r={rep} {model:2s} "
                          f"C0={r['C0']:7.2f} Cr={r['C_real']:7.2f} "
                          f"Cwc={r['C_wc']:7.2f} E={r['E_max']:5.2f} "
                          f"F={r['F_max']:.3f} feas={int(feas)}", flush=True)

                # M0
                moved0 = 0.0
                crew0 = 0
                emit("M0", a0, wp0, r0, True, st0, t0, moved0, crew0)
                out["M0"] = (a0, wp0, r0, True, st0)

                for model in ("M1", "M2", "M3"):
                    ecap = None if model == "M0" else E_CAP
                    fcap = f_bar if model in ("M2", "M3") else None
                    g = GAMMA if model == "M3" else 0.0
                    warm = []
                    if model == "M1":
                        warm = [(a0, wp0)]
                    elif model == "M2":
                        if "M1" in out:
                            warm.append((out["M1"][0], out["M1"][1]))
                        warm.append((a0, wp0))
                    else:
                        if "M2" in out:
                            warm.append((out["M2"][0], out["M2"][1]))
                        if "M1" in out:
                            warm.append((out["M1"][0], out["M1"][1]))
                        warm.append((a0, wp0))
                    t1 = time.time()
                    ns_ = 4 if model in ("M2", "M3") else 3
                    a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap,
                                        gamma=g, n_starts=ns_, seed=rep,
                                        warm=warm, iter_k=120 if model in ("M0", "M1") else 30)
                    r = A.evaluate(inst, a, wp, g)
                    feas = (r["empty"] == 0
                            and (ecap is None or r["E_max"] <= E_CAP + 1e-6)
                            and (fcap is None or r["F_max"] <= fcap + 1e-6))
                    moved = sum(1 for i in range(n) if a[i] != a0[i]) / n
                    crew = int(list(wp) != list(wp0))
                    emit(model, a, wp, r, feas, st, t1, moved, crew)
                    out[model] = (a, wp, r, feas, st)
    f.close()


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1:]] or [20]
    run(ns)
