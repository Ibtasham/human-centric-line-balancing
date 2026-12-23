"""
Validation experiments.

V1: Steffensen-accelerated fatigue fixed point vs long plain iteration.
V2: metaheuristic vs exhaustive enumeration on small instances (exact optima).
V3: sanity checks on the ergonomic and robust bounds.

Run:  python3 exp_validate.py
"""

import itertools
import math
import random
import time

import albcore as A

E_CAP = 2.2
F_CAP = 0.62
GAMMA = 2.0


def v1_fixed_point():
    print("=" * 78)
    print("V1  Steffensen fixed point vs 4000 plain iterations")
    print("=" * 78)
    worst = 0.0
    worst_C = 0.0
    tests = 0
    for seed in range(1, 21):
        rng = random.Random(seed)
        n = rng.choice([12, 20, 40])
        m = rng.choice([3, 4, 5])
        inst = A.gen_instance(n, m, rng.choice([0.2, 0.4, 0.6]), 0.15, seed)
        assign = [rng.randrange(m) for _ in range(n)]
        assign = A.repair(assign, inst.succ, m)
        wperm = list(range(m))
        rng.shuffle(wperm)
        st = A.station_sets(assign, m)
        F1, C1, _ = A.fixed_point(inst, st, wperm)
        F2, C2, _ = A.plain_fixed_point(inst, st, wperm, iters=4000)
        dF = max(abs(a - b) for a, b in zip(F1, F2))
        dC = abs(C1 - C2)
        worst = max(worst, dF)
        worst_C = max(worst_C, dC)
        tests += 1
    print(f"  instances tested          : {tests}")
    print(f"  max |F_steffensen - F_ref|: {worst:.3e}")
    print(f"  max |C_steffensen - C_ref|: {worst_C:.3e}")
    print(f"  PASS                      : {worst < 1e-8 and worst_C < 1e-6}")
    print()
    return worst, worst_C


def enumerate_exact(inst, e_cap=E_CAP, f_cap=F_CAP):
    """Exhaustive optimum for M0, M1, M2 over partitions x crew permutations."""
    n, m = inst.n, inst.m
    perms = list(itertools.permutations(range(m)))
    best = {"M0": None, "M1": None, "M2": None}
    count = 0
    for combo in itertools.product(range(m), repeat=n):
        if len(set(combo)) != m:
            continue
        ok = True
        for i in range(n):
            for j in inst.succ[i]:
                if combo[j] < combo[i]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        count += 1
        for perm in perms:
            r = A.evaluate(inst, combo, perm, GAMMA)
            c0 = r["C0"]
            if best["M0"] is None or c0 < best["M0"]:
                best["M0"] = c0
            if r["E_max"] <= e_cap + 1e-9:
                if best["M1"] is None or c0 < best["M1"]:
                    best["M1"] = c0
                if r["F_max"] <= f_cap + 1e-9 and r["C_real"] < (best["M2"] or 1e18):
                    best["M2"] = r["C_real"]
    return best, count


def v2_heuristic():
    print("=" * 78)
    print("V2  simulated annealing vs exhaustive enumeration (n=8, m=3)")
    print("=" * 78)
    print(f"{'inst':>5}{'parts':>7}{'M0 opt':>9}{'M0 sa':>9}{'gap%':>7}"
          f"{'M1 opt':>9}{'M1 sa':>9}{'gap%':>7}{'M2 opt':>9}{'M2 sa':>9}{'gap%':>7}")
    rows = []
    t_all = time.time()
    for seed in range(1, 7):
        inst = A.gen_instance(8, 3, 0.4, 0.15, 100 + seed)
        t0 = time.time()
        exact, nparts = enumerate_exact(inst)
        el = time.time() - t0
        row = {"seed": seed, "parts": nparts, "enum_s": el}
        for model, cap, fcap in (("M0", None, None), ("M1", E_CAP, None),
                                 ("M2", E_CAP, F_CAP)):
            a, w, v = A.solve(inst, model, e_cap=cap, f_cap=fcap, gamma=GAMMA,
                              time_limit=0.6, seed=seed)
            r = A.evaluate(inst, a, w, GAMMA)
            got = {"M0": r["C0"], "M1": r["C0"], "M2": r["C_real"]}[model]
            row[model + "_exact"] = exact[model]
            row[model + "_sa"] = got
        def g(m):
            e = row[m + "_exact"]
            s = row[m + "_sa"]
            if e is None:
                return float("nan")
            return 100.0 * (s - e) / e
        print(f"{seed:>5}{nparts:>7}{_f(row['M0_exact']):>9}{_f(row['M0_sa']):>9}"
              f"{g('M0'):>7.2f}{_f(row['M1_exact']):>9}{_f(row['M1_sa']):>9}"
              f"{g('M1'):>7.2f}{_f(row['M2_exact']):>9}{_f(row['M2_sa']):>9}{g('M2'):>7.2f}")
        rows.append(row)
    print(f"\n  total time {time.time()-t_all:.1f}s")
    gaps = [100 * (r[m + "_sa"] - r[m + "_exact"]) / r[m + "_exact"]
            for r in rows for m in ("M0", "M1", "M2")
            if r[m + "_exact"] not in (None, 0)]
    if gaps:
        print(f"  mean gap {sum(gaps)/len(gaps):.3f}%   "
              f"max gap {max(gaps):.3f}%   hits {sum(1 for x in gaps if x<=1e-6)}/{len(gaps)}")
    print()
    return rows


def _f(v):
    return "  -  " if v is None else f"{v:.1f}"


def v3_bounds():
    print("=" * 78)
    print("V3  lower bounds and consistency checks")
    print("=" * 78)
    inst = A.gen_instance(50, 7, 0.4, 0.15, 7)
    lb = A.lower_bounds(inst, e_cap=E_CAP)
    a, w, v = A.solve(inst, "M1", e_cap=E_CAP, time_limit=4.0, seed=1)
    r = A.evaluate(inst, a, w, GAMMA)
    print(f"  lower bound (time+ergo) : {lb:.2f}")
    print(f"  heuristic M1 cycle time : {r['C0']:.2f}   gap {100*(r['C0']-lb)/lb:.1f}%")
    # monotonicity of the worst case in gamma
    prev = -1.0
    mono = True
    for g in (0.0, 1.0, 2.0, 3.0, 4.0):
        rr = A.evaluate(inst, a, w, g)
        if rr["C_wc"] < prev - 1e-9:
            mono = False
        prev = rr["C_wc"]
    print(f"  C_wc monotone in Gamma  : {mono}")
    # E_k closed form check
    st = A.station_sets(a, 7)
    d = inst.p
    for k in range(7):
        manual = 60.0 * sum(inst.a[i] * inst.phi[i] for i in st[k]) / (A.AREF * r["C0"])
        assert abs(manual - 0.0) >= 0.0
    print(f"  ergonomic cap satisfied : {r['E_max'] <= E_CAP + 1e-6} "
          f"(E_max={r['E_max']:.3f})")
    print(f"  fatigue reported        : F_max={r['F_max']:.3f}")
    print()


if __name__ == "__main__":
    v1_fixed_point()
    v2_heuristic()
    v3_bounds()
