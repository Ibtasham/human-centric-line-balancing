"""
Illustrative instance for:
"When Productivity Conflicts with Human Sustainability: Robust Assembly Line
Balancing Under Fatigue, Skill Variation and Ergonomic Risk"

Purpose: this is NOT empirical data. It is a small, fully enumerable instance
whose purpose is to demonstrate that the three human factors interact and that
the coupling produces the qualitative effects the paper claims. Every number
reported by this script is computed, not assumed.

Instance: 10 tasks, strict total order precedence (task ids ascending), K=3
stations, 3 workers assigned bijectively to stations.

Model ingredients
-----------------
(1) Skill-dependent task time:      d_ik = d_i * s_w (s_w >= 1, worker slowness)
(2) Fatigue accumulation (Ma et al. 2009 exponential form) applied task by task:
        F <- 1 - (1 - F) * exp(-lambda_i * d_ik)
    with lambda_i = lambda0 * m_i * f_w  (load multiplier and worker exertion)
(3) Fatigue-dependent execution time: d_eff = d_ik * (1 + beta * F)
(4) Recovery during idle time plus a scheduled rest allowance r0 in the cycle:
        F <- F * exp(-mu * f_w * (idle_s + r0))
(5) Cycle time and fatigue are mutually dependent -> fixed point iteration.
(6) Ergonomic exposure index (OCRA-style, frequency driven):
        E_s = (60 * sum(a_i) / C_design) / A_ref * mbar_s
    with A_ref = 20 technical actions/min for the posture/force class.
    EN 1005-5 bands: <= 2.2 acceptable, 2.3-3.5 borderline, > 3.5 unacceptable.
(7) Robustness (Bertsimas & Sim 2004 budget of uncertainty, task-time level):
    worst-case station time = nominal + sum of the Gamma largest deviations,
    delta_i = 0.20 * d_i.
"""

import itertools
import math
import json

# ---------------------------------------------------------------- instance data
N = 10
D = {1: 14, 2: 18, 3: 10, 4: 16, 5: 12, 6: 15, 7: 11, 8: 17, 9: 13, 10: 9}
A = {1: 6, 2: 9, 3: 5, 4: 8, 5: 4, 6: 10, 7: 5, 8: 9, 9: 7, 10: 3}   # technical actions
M = {1: 1.2, 2: 1.6, 3: 1.1, 4: 1.5, 5: 1.0, 6: 1.8, 7: 1.2, 8: 1.7,
     9: 1.4, 10: 1.0}                                                  # posture/force mult.
PREC = [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (5, 6), (5, 7),
        (6, 8), (7, 8), (8, 9), (9, 10)]

K = 3
# workers: (skill slowness multiplier, exertion multiplier)
WORKERS = {"W1": (1.00, 1.00), "W2": (1.12, 1.15), "W3": (1.28, 1.35)}

LAMBDA0 = 1.5e-4      # baseline fatigue rate per second at load multiplier 1
MU = 1.4e-3           # baseline recovery rate per second of rest
REST0 = 7.0           # scheduled rest allowance inside every cycle (seconds)
BETA = 0.25           # slowdown at full fatigue
A_REF = 15.0          # reference technical actions per minute for the posture/force class
DELTA = 0.20          # relative task-time deviation for the robust model
F_CAP = 0.62          # fatigue cap in the human-centric model
F_CAP_STRICT = 0.60   # stricter cap used to expose joint infeasibility
E_CAP = 2.2           # ergonomic cap (EN 1005-5 acceptable band)


# ------------------------------------------------------------- enumeration
def feasible_assignments(k=K):
    """All precedence-feasible task->station maps with every station non-empty."""
    pred = {t: [] for t in D}
    for i, j in PREC:
        pred[j].append(i)
    out = []
    for combo in itertools.product(range(k), repeat=N):
        pos = {t: combo[t - 1] for t in D}
        if all(pos[j] >= pos[i] for i, j in PREC):
            if len(set(combo)) == k:
                out.append(combo)
    return out


def evaluate(combo, worker_perm, gamma=0):
    """Return metrics of one solution. worker_perm[i] = worker index at station i."""
    stations = [[] for _ in range(K)]
    for idx, s in enumerate(combo):
        stations[s].append(idx + 1)

    # nominal (fatigue-free) design cycle time and workload
    nom = []
    for s in range(K):
        w = WORKERS[list(WORKERS)[worker_perm[s]]]
        nom.append(sum(D[t] * w[0] for t in stations[s]))
    C_design = max(nom)

    # steady-state fatigue / realised cycle time (fixed point)
    F = [0.0] * K
    C_real = C_design
    for _ in range(400):
        end, st = [0.0] * K, [0.0] * K
        for s in range(K):
            w = WORKERS[list(WORKERS)[worker_perm[s]]]
            f = F[s]
            tot = 0.0
            for t in stations[s]:
                d_eff = D[t] * w[0] * (1.0 + BETA * f)
                tot += d_eff
                f = 1.0 - (1.0 - f) * math.exp(-LAMBDA0 * M[t] * w[1] * d_eff)
            st[s] = tot
            end[s] = f
        C_new = max(st)
        F_new = []
        for s in range(K):
            w = WORKERS[list(WORKERS)[worker_perm[s]]]
            idle = max(0.0, C_new - st[s])
            F_new.append(end[s] * math.exp(-MU * w[1] * (idle + REST0)))
        if max(abs(C_new - C_real), max(abs(a - b) for a, b in zip(F_new, F))) < 1e-10:
            C_real, F = C_new, F_new
            break
        C_real, F = C_new, F_new

    # ergonomic exposure per station, from the design cycle time
    E = []
    for s in range(K):
        load = sum(A[t] * M[t] for t in stations[s])
        E.append(4.0 * load / C_design)   # = (60*sum a / C)/A_ref * mbar, A_ref=15

    # robust (worst-case) cycle time, Bertsimas-Sim budget at task level
    wc = []
    for s in range(K):
        base = nom[s]
        devs = sorted((DELTA * D[t] * WORKERS[list(WORKERS)[worker_perm[s]]][0]
                       for t in stations[s]), reverse=True)
        g = int(math.floor(gamma))
        over = sum(devs[:g]) + ((gamma - g) * devs[g] if g < len(devs) else 0.0)
        wc.append(base + over)
    C_wc = max(wc)

    return {
        "stations": stations,
        "workers": [list(WORKERS)[worker_perm[s]] for s in range(K)],
        "C_design": C_design,
        "C_real": C_real,
        "C_wc": C_wc,
        "fatigue": max(F),
        "fatigue_station": F.index(max(F)),
        "E": max(E),
        "E_station": E.index(max(E)),
        "slack": C_design - min(nom),
    }


def solve(objective, gamma=0, e_cap=None, f_cap=None, robust=False):
    best, best_key = None, None
    combos = feasible_assignments()
    perms = list(itertools.permutations(range(len(WORKERS))))
    for combo in combos:
        for perm in perms:
            r = evaluate(combo, perm, gamma)
            if e_cap is not None and r["E"] > e_cap + 1e-9:
                continue
            if f_cap is not None and r["fatigue"] > f_cap + 1e-9:
                continue
            key = r["C_wc"] if robust else r["C_design"]
            if best_key is None or key < best_key - 1e-9:
                best, best_key = r, key
    return best


def fmt(r):
    st = " | ".join(
        ",".join(str(t) for t in r["stations"][s]) + f"[{r['workers'][s]}]"
        for s in range(K))
    return st


if __name__ == "__main__":
    results = {}

    s1 = solve("C")
    results["S1_classical"] = s1

    s2 = solve("C", e_cap=E_CAP)
    results["S2_ergo"] = s2

    s_strict = solve("C", e_cap=E_CAP, f_cap=F_CAP_STRICT)
    results["S_joint_strict"] = s_strict

    s3 = solve("C", e_cap=E_CAP, f_cap=F_CAP, gamma=2, robust=True)
    results["S3_robust"] = s3

    s3n = solve("C", e_cap=E_CAP, f_cap=F_CAP)
    results["S3_nominal"] = s3n

    s0 = solve("C", f_cap=F_CAP)          # fatigue cap only, no ergo cap
    results["S0_fatigue_only"] = s0

    print("=" * 96)
    print("ILLUSTRATIVE INSTANCE  |  10 tasks, 3 stations, 3 heterogeneous workers")
    print("=" * 96)
    hdr = f"{'model':<26}{'C_des':>7}{'C_real':>8}{'gap%':>7}{'C_wc':>7}{'Emax':>7}{'Fmax':>7}"
    print(hdr)
    print("-" * 96)
    labels = [("S1 classical (time only)", s1),
              ("S0 fatigue cap 0.62 only", s0),
              ("S2 ergonomic cap 2.2 only", s2),
              ("S-joint strict (2.2 & 0.60)", s_strict),
              ("S3 joint, nominal", s3n),
              ("S3 joint + robust G=2", s3)]
    for lab, r in labels:
        if r is None:
            print(f"{lab:<26}  INFEASIBLE")
            continue
        gap = 100 * (r["C_real"] - r["C_design"]) / r["C_design"]
        print(f"{lab:<26}{r['C_design']:>7.1f}{r['C_real']:>8.1f}{gap:>7.1f}"
              f"{r['C_wc']:>7.1f}{r['E']:>7.2f}{r['fatigue']:>7.3f}")
    print()
    for lab, r in labels:
        if r is None:
            continue
        print(f"{lab}\n    {fmt(r)}")
    print()

    # trade-off frontier: ergonomic cap sweep
    print("Ergonomic cap sweep (minimise design cycle time)")
    print(f"{'E_cap':>7}{'C_des':>8}{'C_real':>8}{'Emax':>7}{'Fmax':>7}   assignment")
    frontier = []
    for cap in [1.6, 1.8, 2.0, 2.2, 2.5, 3.0, None]:
        r = solve("C", e_cap=cap)
        if r is None:
            c = "none" if cap is None else f"{cap:.1f}"
            print(f"{c:>7}  infeasible")
            continue
        frontier.append({"cap": cap, "C_design": r["C_design"],
                         "C_real": r["C_real"], "E": r["E"],
                         "fatigue": r["fatigue"]})
        c = "none" if cap is None else f"{cap:.1f}"
        print(f"{c:>7}{r['C_design']:>8.1f}{r['C_real']:>8.1f}"
              f"{r['E']:>7.2f}{r['fatigue']:>7.3f}   {fmt(r)}")
    print()

    # robustness price: Gamma sweep under the ergonomic cap
    print("Robustness price (Gamma sweep, ergonomic cap 2.2)")
    print(f"{'Gamma':>7}{'C_wc':>8}{'C_des':>8}{'price%':>8}")
    robust_curve = []
    for g in [0.0, 1.0, 2.0, 3.0, 4.0]:
        r = solve("C", gamma=g, e_cap=E_CAP, robust=(g > 0))
        if r is None:
            print(f"{g:>7.1f}   infeasible")
            continue
        price = 100 * (r["C_wc"] - s2["C_wc"]) / s2["C_wc"]
        robust_curve.append({"gamma": g, "C_wc": r["C_wc"], "price": price})
        print(f"{g:>7.1f}{r['C_wc']:>8.1f}{r['C_design']:>8.1f}{price:>8.1f}")
    print()

    print("Hidden productivity loss from ignoring fatigue (S1)")
    print(f"  design cycle time  : {s1['C_design']:.2f} s")
    print(f"  realised cycle time: {s1['C_real']:.2f} s  "
          f"(+{100*(s1['C_real']-s1['C_design'])/s1['C_design']:.1f}%)")
    print(f"  throughput loss    : "
          f"{100*(1 - s1['C_design']/s1['C_real']):.1f}%")

    clean = {}
    for k, v in results.items():
        if v is None:
            clean[k] = None
            continue
        clean[k] = {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                    for kk, vv in v.items()}
    json.dump(clean, open("results/illustrative_results.json", "w"), indent=2)
    json.dump(frontier, open("results/illustrative_frontier.json", "w"), indent=2)
    json.dump(robust_curve, open("results/illustrative_robustness.json", "w"), indent=2)
    print("\nwrote results/illustrative_results.json, results/illustrative_frontier.json, results/illustrative_robustness.json")
