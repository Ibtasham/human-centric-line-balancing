"""Human-centric balancing on the Scholl (1993) benchmark instances.

Data: bench/instances.json, built by benchdata.py from the published archive.

Three studies
  A  classical check: CV(e) = 0, M0 only, gap to the published SALBP-2 optimum.
     With no heterogeneity and no human constraint this model is exactly SALBP-2.
  B  human-centric: the same instance at CV(e) = 0.15 with load attributes from
     the stated rule, models M0-M3, costs relative to the same-instance best.
  C  mechanism: cap-binding regime at four dispersion levels, M0 vs M1.

Load rule (fixed, no per-instance tuning):
  phi_i  = clip(1 + 0.5 * (p_i / mean(p) - 1), 1, 2)
  a_i    = round(0.30 * p_i)                      # 18 technical actions per minute
  a      rescaled once per instance so that the time-optimal design's index is
         2.4 (the same calibration as the synthetic study).

Usage:  python3 exp_bench.py A|B|C [name ...]
Appends to results/bench_<part>.csv
"""

import csv
import hashlib
import json
import os
import sys

import albcore as A
import albsolve as S

E_CAP = 2.2
GAMMA = 2.0
CV = 0.15
TARGET_E = 2.4

# name -> fixed seed. The station count is taken from the published pairs.
PLAN = {
    "buxey": 101, "sawyer": 102, "lutz1": 103, "gunther": 104,
    "hahn": 105, "warnecke": 106, "tonge": 107, "wee-mag": 108,
    "arcus1": 109, "lutz3": 110, "mukherje": 111, "kilbridge": 112,
    "mitchell": 113, "roszieg": 114, "heskia": 115,
}

# tighter search for the few instances still above 1%
TIGHT = {    "warnecke": 120, "tonge": 160
}
TONGE_DETAIL = {"warnecke": 120, "tonge": 160}



def pick_m(rec):
    """Station count: the published pair with median c*, else n/5."""
    closed = sorted(o["cstar"] for o in rec["optima"] if not o["open"])
    if not closed:
        return max(3, int(round(rec["n"] / 5.0)))
    med = closed[len(closed) // 2]
    cands = [o for o in rec["optima"] if not o["open"]]
    return min(cands, key=lambda o: abs(o["cstar"] - med))["m"]


def BP_bound(p, m):
    """Scholl-type superior lower bound for SALBP-2 (min max station time).
    LB1 = total work / m. Then a bin-packing bound at C = LB1."""
    import math
    L = sum(p)
    lb1 = L / m
    cs = sorted(p, reverse=True)
    b = lb1
    for j in range(2, m + 1):
        cnt = sum(1 for x in cs if x > lb1 / j)
        b = max(b, cnt / j)
    return max(lb1, b)  # real value, not ceil

ALIAS = {"arc83": "arcus1", "arc111": "arcus2", "sawyer30": "sawyer",
         "tonge70": "tonge", "kilbrid": "kilbridge"}


def closure_count(succ, n):
    reach = [0] * n
    for i in range(n - 1, -1, -1):
        b = 0
        for j in succ[i]:
            b |= (1 << j) | reach[j]
        reach[i] = b
    return sum(bin(x).count("1") for x in reach)


def build(rec, m, cv, seed, target_E=None):
    n = rec["n"]
    p = [float(x) for x in rec["p"]]
    succ = rec["succ"]
    topo = rec["topo"]
    mean_p = sum(p) / n
    phi = [min(2.0, max(1.0, 1.0 + 0.5 * (x / mean_p - 1.0))) for x in p]
    a = [max(1, int(round(0.30 * x))) for x in p]
    ocra_fp = [1.0 / x for x in phi]
    ocra_re = [0.7 if pp < 8.0 else (0.85 if pp < 15.0 else 1.0) for pp in p]
    ocra_ad = [1.0] * n

    rng = A.random.Random(seed)
    e = [[1.0] * m for _ in range(n)]
    kappa = [1.0] * m
    for w in range(m):
        delta = min(0.50, abs(rng.gauss(0, cv))) if cv > 0 else 0.0
        kappa[w] = 1.0 + 1.2 * delta
        for i in range(n):
            e[i][w] = 1.0 / (1.0 + delta * (0.70 + 0.60 * rng.random()))

    os_ = closure_count(succ, n) / (n * (n - 1) / 2.0)
    inst = A.Instance(n, m, p, a, phi, succ, topo, e, kappa, os_, None,
                      ocra_fp=ocra_fp, ocra_re=ocra_re, ocra_ad=ocra_ad)
    return inst


def calibrate(inst, seed):
    a0, wp0, st = S.solve(inst, "M0", n_starts=2, seed=seed)
    r0 = A.evaluate(inst, a0, wp0, 0.0)
    scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
    inst.a = [v * scale for v in inst.a]
    r0 = A.evaluate(inst, a0, wp0, 0.0)
    return a0, wp0, r0, st


FIELDS_A = ["name", "n", "m", "os", "cstar", "C0", "gap_opt_pct",
            "gap_lb_pct", "gap_bp_pct", "iters", "starts", "feasible"]
FIELDS_B = ["name", "n", "m", "os", "cstar", "model", "C0", "C_real", "C_wc",
            "E_max", "F_max", "feasible", "gap_lb_pct", "iters", "starts"]
FIELDS_C = ["name", "n", "m", "target", "cv", "F0", "F1", "shift", "pace_share"]


def load():
    with open("bench/instances.json") as f:
        recs = {r["name"]: r for r in json.load(f)}
    return recs


def optimum(rec, m):
    for o in rec["optima"]:
        if o["m"] == m and not o["open"]:
            return o["cstar"]
    return None


def part_a(recs, names):
    path = "results/bench_a.csv"
    new = not os.path.exists(path)
    f = open(path, "a", newline="")
    w = csv.DictWriter(f, fieldnames=FIELDS_A)
    if new:
        w.writeheader()
    for nm in names:
        rec, seed = recs[nm], PLAN[nm]
        m = pick_m(rec)
        inst = build(rec, m, 0.0, seed)
        ik = TIGHT.get(nm, None)
        a, wp, st = S.solve(inst, "M0", n_starts=5, seed=seed, iter_k=ik)
        r = A.evaluate(inst, a, wp, 0.0)
        cs = optimum(rec, m)
        p = [float(x) for x in rec["p"]]
        bplb = None if cs is None else BP_bound(p, m)
        gap = None if cs is None else 100 * (r["C0"] - cs) / cs
        w.writerow(dict(name=nm, n=rec["n"], m=m, os=round(inst.os, 2),
                        cstar=cs, C0=round(r["C0"], 2),
                        gap_opt_pct=None if gap is None else round(gap, 3),
                        gap_lb_pct=round(100*(r["C0"] - max(r["C0"], bplb)) / max(r["C0"], bplb), 3) if bplb else None,
                        gap_bp_pct=None if bplb else None,
                        iters=st["iters"], starts=st["runs"], feasible=1))
        f.flush()
        print(f"A {nm:9s} n={rec['n']:3d} m={m:2d} C0={r['C0']:8.2f} "
              f"c*={cs} gap={gap if gap is None else round(gap,2)}% "
              f"[{st['budget']} iters]", flush=True)
    f.close()


def part_b(recs, names):
    path = "results/bench_b.csv"
    new = not os.path.exists(path)
    f = open(path, "a", newline="")
    w = csv.DictWriter(f, fieldnames=FIELDS_B)
    if new:
        w.writeheader()
    for nm in names:
        rec, seed = recs[nm], PLAN[nm]
        m = pick_m(rec)
        inst = build(rec, m, CV, seed)
        a0, wp0, r0, st0 = calibrate(inst, seed)
        f_bar = r0["F_max"]
        lb = A.lower_bounds(inst, e_cap=E_CAP)
        out = {}
        for model in ("M0", "M1", "M2", "M3"):
            ecap = None if model == "M0" else E_CAP
            fcap = f_bar if model in ("M2", "M3") else None
            g = GAMMA if model == "M3" else 0.0
            warm = None
            if model == "M0":
                a, wp, st = a0, wp0, st0
            else:
                if model in ("M2", "M3") and "M1" in out:
                    warm = [(out["M1"][0], out["M1"][1])]
                elif model == "M1":
                    warm = [(a0, wp0)]
                a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=g,
                                    n_starts=2, seed=seed, warm=warm)
            r = A.evaluate(inst, a, wp, g)
            feas = (r["empty"] == 0
                    and (ecap is None or r["E_max"] <= E_CAP + 1e-6)
                    and (fcap is None or r["F_max"] <= fcap + 1e-6))
            out[model] = (a, wp, r, feas)
            w.writerow(dict(name=nm, n=rec["n"], m=m, os=round(inst.os, 2),
                            cstar=optimum(rec, m), model=model,
                            C0=round(r["C0"], 2), C_real=round(r["C_real"], 2),
                            C_wc=round(r["C_wc"], 2), E_max=round(r["E_max"], 3),
                            F_max=round(r["F_max"], 4), feasible=int(feas),
                            gap_lb_pct=round(100 * (r["C0"] - lb) / lb, 2),
                            iters=st["iters"], starts=st["runs"]))
            f.flush()
            print(f"B {nm:9s} {model} C0={r['C0']:8.2f} Cr={r['C_real']:8.2f} "
                  f"Cwc={r['C_wc']:8.2f} E={r['E_max']:5.2f} feas={int(feas)}",
                  flush=True)
    f.close()


def part_c(recs, names, targets=(2.6,)):
    path = "results/bench_c.csv"
    new = not os.path.exists(path)
    f = open(path, "a", newline="")
    w = csv.DictWriter(f, fieldnames=FIELDS_C)
    if new:
        w.writeheader()
    for nm in names:
        rec, seed = recs[nm], PLAN[nm]
        m = pick_m(rec)
        for target in targets:
            for cv in (0.0, 0.10, 0.20, 0.30):
                inst = build(rec, m, cv, seed)
                a0, wp0, r0, _ = calibrate(inst, seed)
                # rescale to the requested cap stringency
                scale = target / TARGET_E
                inst.a = [v * scale for v in inst.a]
                a0, wp0, st = S.solve(inst, "M0", n_starts=2, seed=seed)
                r0 = A.evaluate(inst, a0, wp0, 0.0)
                a1, wp1, st1 = S.solve(inst, "M1", e_cap=E_CAP, n_starts=2,
                                       seed=seed, warm=[(a0, wp0)])
                r1 = A.evaluate(inst, a1, wp1, 0.0)
                shift = r1["F_max"] - r0["F_max"]
                pace = 0.0 if r0["C0"] <= 0 else (r1["C0"] - r0["C0"]) / r0["C0"]
                w.writerow(dict(name=nm, n=rec["n"], m=m, target=target, cv=cv,
                                F0=round(r0["F_max"], 5),
                                F1=round(r1["F_max"], 5),
                                shift=round(shift, 5),
                                pace_share=round(pace, 5)))
                f.flush()
                print(f"C {nm:9s} target={target} cv={cv:.2f} "
                      f"F0={r0['F_max']:.4f} F1={r1['F_max']:.4f} "
                      f"shift={shift:+.4f} pace={pace:+.3f}", flush=True)
    f.close()


if __name__ == "__main__":
    part = sys.argv[1]
    recs = load()
    names = sys.argv[2:] or [k for k in PLAN if k in recs]
    names = [n for n in names if n in recs]
    {"A": part_a, "B": part_b, "C": part_c}[part](recs, names)
