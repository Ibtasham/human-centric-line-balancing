"""
Core model for: robust human-centric assembly line balancing under fatigue,
skill heterogeneity and ergonomic risk.

All modelling constants follow the manuscript. The fatigue steady state is
solved with Steffensen-accelerated fixed point iteration; `exp_validate.py`
checks it against long plain iteration and checks the metaheuristic against
exhaustive enumeration.
"""

import math
import random
import time

# ----------------------------------------------------------------- constants
LAMBDA0 = 1.5e-4   # fatigue accumulation rate per second at load multiplier 1
MU = 1.4e-3        # recovery rate per second of non-working time
BETA = 0.25        # execution slowdown at full fatigue
REST0 = 7.0        # scheduled rest allowance per cycle (s)
AREF = 15.0        # reference technical actions per minute
RHO = 0.20         # relative task-time deviation for the robust model


# ------------------------------------------------------------------ instance
class Instance:
    __slots__ = ("n", "m", "p", "a", "phi", "succ", "topo", "e", "kappa",
                 "os", "cells", "ocra_fp", "ocra_re", "ocra_ad")

    def __init__(self, n, m, p, a, phi, succ, topo, e, kappa, os_, cells,
                 ocra_fp=None, ocra_re=None, ocra_ad=None):
        self.n = n
        self.m = m
        self.p = p
        self.a = a
        self.phi = phi
        self.succ = succ
        self.topo = topo
        self.e = e            # e[i][w] competence in (0,1]
        self.kappa = kappa    # exertion multiplier per worker
        self.os = os_
        self.cells = cells
        self.ocra_fp = ocra_fp if ocra_fp is not None else [1.0 / x for x in phi]
        self.ocra_re = ocra_re if ocra_re is not None else [1.0] * n
        self.ocra_ad = ocra_ad if ocra_ad is not None else [1.0] * n


def _closure(os_edges, n):
    """Transitive closure as bitmasks; edges only go forward (i < j)."""
    reach = [0] * n
    for i in range(n - 1, -1, -1):
        b = 0
        for j in os_edges[i]:
            b |= (1 << j) | reach[j]
        reach[i] = b
    return reach


def _count(b):
    return bin(b).count("1")


def gen_instance(n, m, os_target, cv, seed, pmin=1.0, pmax=20.0):
    """Random instance with controlled order strength and skill dispersion."""
    rng = random.Random(seed)
    tot_pairs = n * (n - 1) / 2.0

    # bisect edge probability q so that closure density hits os_target
    lo, hi = 0.0, 0.60
    succ = [set() for _ in range(n)]
    best = None
    for _ in range(22):
        q = 0.5 * (lo + hi)
        r2 = random.Random(seed * 7919 + 13)
        s = [set() for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if r2.random() < q:
                    s[i].add(j)
        reach = _closure(s, n)
        dens = sum(_count(reach[i]) for i in range(n)) / tot_pairs
        best = s, dens
        if dens < os_target:
            lo = q
        else:
            hi = q
    succ, dens = best
    succ = [sorted(x) for x in succ]

    # task times and ergonomic attributes (load correlated with duration)
    p = [rng.uniform(pmin, pmax) for _ in range(n)]
    phi = []
    for i in range(n):
        v = 1.0 + 0.60 * (p[i] - pmin) / (pmax - pmin) + rng.gauss(0, 0.15)
        phi.append(min(2.2, max(1.0, v)))
    a = [max(1, int(round(1.0 + 0.27 * p[i]))) for i in range(n)]

    # crew: task-specific competence, exertion correlated with slowness
    e = [[1.0] * m for _ in range(n)]
    kappa = [1.0] * m
    for w in range(m):
        delta = min(0.50, abs(rng.gauss(0, cv))) if cv > 0 else 0.0
        kappa[w] = 1.0 + 1.2 * delta
        for i in range(n):
            e[i][w] = 1.0 / (1.0 + delta * (0.70 + 0.60 * rng.random()))

    topo = list(range(n))
    cells = None
    ocra_fp = [1.0 / x for x in phi]
    ocra_re = [0.7 if pp < 8.0 else (0.85 if pp < 15.0 else 1.0) for pp in p]
    ocra_ad = [1.0] * n
    return Instance(n, m, p, a, phi, succ, topo, e, kappa, dens, cells,
                    ocra_fp=ocra_fp, ocra_re=ocra_re, ocra_ad=ocra_ad)


# ---------------------------------------------------------------- evaluation
def station_sets(assign, m):
    st = [[] for _ in range(m)]
    for i, s in enumerate(assign):
        st[s].append(i)
    return st


def _pass(inst, tasks, w, f):
    t = 0.0
    e = inst.e
    p = inst.p
    phi = inst.phi
    for i in tasks:
        d = p[i] / e[i][w] * (1.0 + BETA * f)
        t += d
        f = 1.0 - (1.0 - f) * math.exp(-LAMBDA0 * phi[i] * inst.kappa[w] * d)
    return t, f


def _G(inst, st, wperm, F):
    m = inst.m
    t = [0.0] * m
    fe = [0.0] * m
    for k in range(m):
        t[k], fe[k] = _pass(inst, st[k], wperm[k], F[k])
    C = max(t)
    Fn = [0.0] * m
    for k in range(m):
        idle = C - t[k]
        if idle < 0.0:
            idle = 0.0
        Fn[k] = fe[k] * math.exp(-MU * inst.kappa[wperm[k]] * (idle + REST0))
    return Fn, C, t


def fixed_point(inst, st, wperm, tol=1e-11, maxit=60):
    """Steffensen-accelerated fixed point of the fatigue map."""
    m = inst.m
    F = [0.0] * m
    C = 0.0
    t = [0.0] * m
    for _ in range(maxit):
        F1, C1, t1 = _G(inst, st, wperm, F)
        F2, C2, t2 = _G(inst, st, wperm, F1)
        newF = [0.0] * m
        for k in range(m):
            d1 = F1[k] - F[k]
            d2 = F2[k] - 2.0 * F1[k] + F[k]
            if abs(d2) > 1e-15:
                step = -d1 * d1 / d2
            else:
                step = d1
            v = F[k] + step
            if v < 0.0:
                v = 0.0
            elif v > 1.0:
                v = 1.0
            newF[k] = v
        delta = max(abs(newF[k] - F[k]) for k in range(m))
        F = newF
        C, t = C1, t1
        if delta < tol:
            break
    # one confirmation pass so (F, C, t) are mutually consistent
    F, C, t = _G(inst, st, wperm, F)
    return F, C, t


def plain_fixed_point(inst, st, wperm, iters=4000):
    """Reference implementation: unaccelerated iteration (for validation)."""
    F = [0.0] * inst.m
    for _ in range(iters):
        F, C, t = _G(inst, st, wperm, F)
    return F, C, t


def evaluate(inst, assign, wperm, gamma=0.0):
    """Full metric set for one solution."""
    m = inst.m
    st = station_sets(assign, m)
    empty = sum(1 for k in range(m) if not st[k])

    t0 = [0.0] * m
    load = [0.0] * m
    for k in range(m):
        w = wperm[k]
        s = 0.0
        ld = 0.0
        for i in st[k]:
            s += inst.p[i] / inst.e[i][w]
            ld += inst.a[i] * inst.phi[i]
        t0[k] = s
        load[k] = ld
    C0 = max(t0) if m else 0.0

    E = [60.0 * load[k] / (AREF * C0) if C0 > 0 else 0.0 for k in range(m)]

    F, C_real, t = fixed_point(inst, st, wperm)

    # robust worst case: budget gamma on the largest task-time deviations
    C_wc = 0.0
    g = int(math.floor(gamma))
    frac = gamma - g
    for k in range(m):
        w = wperm[k]
        devs = sorted((RHO * inst.p[i] / inst.e[i][w] for i in st[k]), reverse=True)
        over = sum(devs[:g])
        if frac > 0.0 and g < len(devs):
            over += frac * devs[g]
        c = t0[k] + over
        if c > C_wc:
            C_wc = c

    return {
        "empty": empty,
        "C0": C0,
        "C_real": C_real,
        "C_wc": C_wc,
        "E_max": max(E),
        "E_mean": sum(E) / m,
        "L_max": max(load),
        "F_max": max(F),
        "F_mean": sum(F) / m,
        "F": F,
        "load": load,
        "t0": t0,
    }


def evaluate_ocra(inst, assign, wperm):
    """Full OCRA index (EN 1005-5) as an evaluator, separate from the optimiser.

    Uses the task-level inputs stored on the instance (ocra_fp = force*posture
    multiplier, ocra_re = repetitiveness multiplier, ocra_ad = additional
    factors) and the per-station pause pattern.  Returns the maximum over
    stations and the per-station list.
    """
    m = inst.m
    st = station_sets(assign, m)
    t0 = [0.0] * m
    for k in range(m):
        w = wperm[k]
        s = 0.0
        for i in st[k]:
            s += inst.p[i] / inst.e[i][w]
        t0[k] = s
    C = max(t0) if m else 0.0

    vals = []
    for k in range(m):
        w = wperm[k]
        Dsum = 0.0
        a_sum = 0
        for i in st[k]:
            d = inst.p[i] / inst.e[i][w]
            mult = inst.ocra_fp[i] * inst.ocra_re[i] * inst.ocra_ad[i]
            Dsum += mult * d
            a_sum += inst.a[i]
        idle = C - t0[k]
        if idle < 0.0:
            idle = 0.0
        rc = 1.0 if (idle + REST0) >= 10.0 else 0.9
        denom = 0.5 * rc * 1.0 * Dsum   # 0.5 = 30 actions/min / 60 s
        vals.append(a_sum / denom if denom > 0 else float("inf"))
    return max(vals) if vals else 0.0, vals


def lower_bounds(inst, e_cap=None, gamma=0.0):
    """Valid relaxation: every task on its fastest worker, load spread evenly.

    Time bound: no station can beat its tasks' fastest-crew times, and the
    total work must fit in m stations.
    Ergonomic bound: sum of station loads is fixed, so with m stations at least
    one has load >= total/m, and E_k <= e_cap forces C >= 60*load/(AREF*e_cap).
    """
    m = inst.m
    fast = [min(inst.p[i] / inst.e[i][w] for w in range(m))
            for i in range(inst.n)]
    lb = max(max(fast), sum(fast) / m)
    if e_cap is not None:
        tot_load = sum(inst.a[i] * inst.phi[i] for i in range(inst.n))
        lb = max(lb, 60.0 * tot_load / (AREF * e_cap * m))
    return lb


# ---------------------------------------------------------------- heuristic
def repair(assign, succ, m):
    a = list(assign)
    for i in range(len(a)):
        for j in succ[i]:
            if a[j] < a[i]:
                a[j] = a[i]
    for i in range(len(a)):          # keep indices in range
        if a[i] >= m:
            a[i] = m - 1
    return a


def objective(inst, assign, wperm, model, e_cap=None, f_cap=None, gamma=0.0):
    r = evaluate(inst, assign, wperm, gamma)
    if model == "M0":
        val = r["C0"]
    elif model == "M1":
        val = r["C0"]
    elif model == "M2":
        val = r["C_real"]
    else:
        val = r["C_wc"]
    pen = 0.0
    if r["empty"]:
        pen += 1e6 * r["empty"]
    if e_cap is not None and r["E_max"] > e_cap:
        pen += 1e4 * (r["E_max"] - e_cap) * (r["C0"] if r["C0"] > 0 else 1.0)
    if f_cap is not None and r["F_max"] > f_cap:
        pen += 1e4 * (r["F_max"] - f_cap)
    return val + pen, r


def initial(inst, rng, model, e_cap=None, f_cap=None, gamma=0.0):
    """Ranked-positional-weight construction with a feasibility-seeking try."""
    n, m = inst.n, inst.m
    best, bv = None, None
    for _ in range(6):
        wperm = list(range(m))
        rng.shuffle(wperm)
        # positional weight = own time + successors' time
        wt = [0.0] * n
        for i in range(n - 1, -1, -1):
            t = 0.0
            for j in inst.succ[i]:
                t = max(t, wt[j])
            wt[i] = inst.p[i] + t
        order = sorted(range(n), key=lambda i: -wt[i])
        assign = [0] * n
        cur = 0
        used = 0.0
        target = sum(inst.p) / m
        for i in order:
            if used + inst.p[i] > target * 1.12 and cur < m - 1:
                cur += 1
                used = 0.0
            assign[i] = cur
            used += inst.p[i]
        assign = repair(assign, inst.succ, m)
        v, _ = objective(inst, assign, wperm, model, e_cap, f_cap, gamma)
        if bv is None or v < bv:
            best, bv = (assign, wperm), v
    return best


def solve(inst, model, e_cap=None, f_cap=None, gamma=0.0, time_limit=3.0,
          seed=0, T0=6.0, Tend=0.02):
    """Simulated annealing over (task->station, worker->station)."""
    rng = random.Random(seed)
    n, m = inst.n, inst.m
    assign, wperm = initial(inst, rng, model, e_cap, f_cap, gamma)
    cur_v, _ = objective(inst, assign, wperm, model, e_cap, f_cap, gamma)
    best_a, best_w, best_v = list(assign), list(wperm), cur_v

    t_start = time.time()
    it = 0
    while True:
        it += 1
        if (it & 31) == 0:
            el = (time.time() - t_start) / time_limit
            if el >= 1.0:
                break
        T = T0 * (Tend / T0) ** min(1.0, it / 4000.0) if False else \
            T0 * (Tend / T0) ** ((time.time() - t_start) / time_limit)

        r = rng.random()
        na, nw = list(assign), list(wperm)
        if r < 0.55:                                  # relocate one task
            i = rng.randrange(n)
            k = rng.randrange(m)
            if k == na[i]:
                continue
            na[i] = k
            na = repair(na, inst.succ, m)
        elif r < 0.85:                                # swap two tasks' stations
            i = rng.randrange(n)
            j = rng.randrange(n)
            na[i], na[j] = na[j], na[i]
            na = repair(na, inst.succ, m)
        else:                                         # reassign workers
            a = rng.randrange(m)
            b = rng.randrange(m)
            nw[a], nw[b] = nw[b], nw[a]

        v, _ = objective(inst, na, nw, model, e_cap, f_cap, gamma)
        if v <= cur_v or rng.random() < math.exp(-(v - cur_v) / max(1e-9, T)):
            assign, wperm, cur_v = na, nw, v
            if v < best_v - 1e-12:
                best_a, best_w, best_v = list(na), list(nw), v
    return best_a, best_w, best_v
