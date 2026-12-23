"""Search-budget check at the final n = 100 budget.

Re-solves each n = 100 instance of the main study with a longer budget and
reports the change in the reported objective. For M3 the calibration solve of
exp_main.py is repeated, because the ergonomic cap depends on the action
counts.

Usage:  python3 exp_budget.py <model> [factor]
        python3 exp_budget.py M3 2.0
Writes results/budget_<model>.csv and prints a line per instance.
"""

import csv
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


def load_main():
    m0, m3 = {}, {}
    with open("results/main.csv", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["n"]) != N:
                continue
            if r["model"] == "M0":
                m0[int(r["seed"])] = r
            elif r["model"] == "M3":
                m3[int(r["seed"])] = r
    return m0, m3


def main(model, factor):
    os.makedirs("results", exist_ok=True)
    out = f"results/budget_{model}.csv"
    m0, m3 = load_main()
    m = max(3, int(round(N / 7.0)))
    changes = []

    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "os", "seed", "model", "budget_short", "budget_long",
                    "short", "long", "change_pct"])
        for seed in sorted(m0):
            row = m0[seed]
            os_t = float(row["os"])
            rep = seed - 1000 * N - int(os_t * 100)   # same stream as main.csv
            inst = A.gen_instance(N, m, os_t, CV, seed)

            # calibration solve, exactly as exp_main.py (a does not affect C0)
            a0, wp0, _ = A.solve(inst, "M0", time_limit=TL, seed=rep)
            r0 = A.evaluate(inst, a0, wp0, 0.0)
            scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
            inst.a = [v * scale for v in inst.a]
            r0 = A.evaluate(inst, a0, wp0, 0.0)
            f_bar = r0["F_max"]

            t0 = time.time()
            if model == "M0":
                a, wp, _ = A.solve(inst, "M0", time_limit=factor * TL, seed=rep)
                res = A.evaluate(inst, a, wp, 0.0)
                key = "C0"
                short_v = float(row["C0"])
            else:
                a, wp, _ = A.solve(inst, "M3", e_cap=E_CAP, f_cap=f_bar,
                                   gamma=GAMMA, time_limit=factor * TL, seed=rep)
                res = A.evaluate(inst, a, wp, GAMMA)
                key = "C_wc"
                short_v = float(m3[seed]["C_wc"]) if seed in m3 else None
            long_v = res[key]
            d = None if short_v is None else 100.0 * (long_v - short_v) / short_v
            changes.append(d)
            w.writerow([N, row["os"], seed, model, TL, factor * TL,
                        short_v, round(long_v, 3),
                        None if d is None else round(d, 3)])
            print(f"os={os_t:.2f} seed={seed} {model} long({factor*TL:.0f}s)="
                  f"{long_v:7.2f} E={res['E_max']:5.2f} F={res['F_max']:.3f} "
                  f"{'' if d is None else f'change={d:+.2f}%'} "
                  f"[{time.time()-t0:5.1f}s]", flush=True)

    ds = [d for d in changes if d is not None]
    print(f"\nmean change {TL:.0f}s -> {factor*TL:.0f}s : {sum(ds)/len(ds):+.3f}%")
    print(f"instances improved             : {sum(1 for d in ds if d < -1e-9)}/{len(ds)}")
    print(f"worst instance                 : {min(ds):+.3f}%")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "M0",
         float(sys.argv[2]) if len(sys.argv) > 2 else 3.0)
