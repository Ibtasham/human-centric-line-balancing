"""Merge every run of the main study into results/main.csv.

Candidates per (n, seed, model): the original run and every re-run. The
reported value is the best feasible design; if no run is feasible, the design
with the smallest cap violation is reported and flagged infeasible.

Run before stats_figs.py.
"""

import csv
import glob

OBJ = {"M0": "C0", "M1": "C0", "M2": "C_real", "M3": "C_wc"}
E_CAP = 2.2
FIELDS = ["n", "m", "os", "cv", "target_E", "seed", "model", "C0", "C_real",
          "C_wc", "E_max", "E_mean", "L_max", "F_max", "F_mean", "empty",
          "lb", "gap_pct", "feasible", "tasks_moved", "crew_changed", "secs",
          "best_of"]


def violation(r):
    v = max(0.0, float(r["E_max"]) - E_CAP)
    if r["model"] in ("M2", "M3"):
        v += max(0.0, float(r["F_max"]) - 1.0) * 0  # F cap not stored; use flag
    return v


def rank(r):
    return (0 if r["feasible"] == "1" else 1,
            0.0)
def key(r):
    return (int(r["n"]), int(r["seed"]), r["model"])


def main():
    files = ["results/main_7s_backup.csv"] + sorted(
        glob.glob("results/main_long*.csv"))
    cands = {}
    for fn in files:
        with open(fn, newline="") as f:
            for r in csv.DictReader(f):
                cands.setdefault(key(r), []).append((fn, r))

    merged = []
    picks = {}
    for k, lst in cands.items():
        model = k[2]
        feas = [(fn, r) for fn, r in lst if r["feasible"] == "1"]
        if feas:
            fn, r = min(feas, key=lambda c: float(c[1][OBJ[model]]))
            tag = "feasible"
        else:
            # no feasible run: keep the one closest to the caps
            fn, r = min(lst, key=lambda c: float(c[1]["E_max"]))
            tag = "none"
        out = dict(r)
        out["best_of"] = tag
        merged.append(out)
        picks[fn] = picks.get(fn, 0) + 1

    merged.sort(key=lambda r: (int(r["n"]), float(r["os"]), int(r["seed"]),
                               r["model"]))
    with open("results/main.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in merged:
            w.writerow(r)

    print(f"rows: {len(merged)}")
    for fn, c in sorted(picks.items(), key=lambda x: -x[1]):
        print(f"  {c:3d} from {fn}")
    bad = [r for r in merged if r["feasible"] == "0"]
    print(f"rows with no feasible design found: {len(bad)}")
    for r in bad:
        print(f"  n={r['n']} seed={r['seed']} {r['model']} "
              f"E={r['E_max']} F={r['F_max']}")


if __name__ == "__main__":
    main()
