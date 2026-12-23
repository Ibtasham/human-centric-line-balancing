"""Is the n = 20 joint model really infeasible, or did the search fail?

Re-solves every n = 20 (instance, model) reported as infeasible with a much
longer budget and reports whether a feasible solution appears.

Usage:  python3 exp_feas20.py [budget_s]
"""

import csv
import sys

import albcore as A

E_CAP = 2.2
GAMMA = 2.0
CV = 0.15
TARGET_E = 2.4
N = 20
TL = 1.2


def main(budget):
    with open("results/main_7s_backup.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if int(r["n"]) == N and r["feasible"] == "0"]
    m = max(3, int(round(N / 7.0)))
    ok = 0
    for r in rows:
        seed, model = int(r["seed"]), r["model"]
        os_t = float(r["os"])
        rep = seed - 1000 * N - int(os_t * 100)
        inst = A.gen_instance(N, m, os_t, CV, seed)
        a0, wp0, _ = A.solve(inst, "M0", time_limit=TL, seed=rep)
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
        inst.a = [v * scale for v in inst.a]
        r0 = A.evaluate(inst, a0, wp0, 0.0)
        f_bar = r0["F_max"]

        g = GAMMA if model == "M3" else 0.0
        a, wp, _ = A.solve(inst, model, e_cap=E_CAP, f_cap=f_bar, gamma=g,
                           time_limit=budget, seed=rep)
        res = A.evaluate(inst, a, wp, g)
        feas = (res["empty"] == 0 and res["E_max"] <= E_CAP + 1e-6
                and res["F_max"] <= f_bar + 1e-6)
        ok += int(feas)
        print(f"os={os_t:.2f} seed={seed} {model} feas={int(feas)} "
              f"E={res['E_max']:.3f} F={res['F_max']:.3f}/{f_bar:.3f} "
              f"C={res['C_real']:.2f}", flush=True)
    print(f"\nfeasible after {budget:.0f}s: {ok}/{len(rows)}")


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 6.0)
