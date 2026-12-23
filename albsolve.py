"""Deterministic-budget search for the human-centric balancing model.

Differences from `albcore.solve`:
  * the annealing schedule is driven by an iteration count, not wall clock,
    so a run is reproducible on any machine and the budget scales with the
    instance size;
  * several starts are run and the best feasible design is kept;
  * a caller can pass warm-start designs, which enter the candidate pool and
    therefore guarantee that a model with more constraints cannot report a
    worse value than a feasible design already known to it.

Budget: iters = ITER_K * n * m per start.
"""

import math
import random

import albcore as A

ITER_K = 30          # iterations per (task x station) per start
EPS = 1e-6


def fast_m01(inst, a, wp, e_cap):
    """Exact (value, C0, E_max, feasible) for M0/M1: no fatigue needed."""
    m = inst.m
    st = A.station_sets(a, m)
    C0 = 0.0
    Emax = 0.0
    empty = 0
    p, e, phi, aa = inst.p, inst.e, inst.phi, inst.a
    for k in range(m):
        tasks = st[k]
        if not tasks:
            empty += 1
            continue
        w = wp[k]
        t = 0.0
        load = 0.0
        for i in tasks:
            t += p[i] / e[i][w]
            load += aa[i] * phi[i]
        if t > C0:
            C0 = t
        if C0 > 0:
            pass
        st[k] = (t, load)
    for k in range(m):
        if isinstance(st[k], tuple) and C0 > 0:
            L = st[k][1]
            idx = 60.0 * L / (A.AREF * C0)
            if idx > Emax:
                Emax = idx
    feas = (empty == 0 and (e_cap is None or Emax <= e_cap + EPS))
    val = C0
    if empty:
        val += 1e6 * empty
    if e_cap is not None and Emax > e_cap:
        val += 1e4 * (Emax - e_cap) * (C0 if C0 > 0 else 1.0)
    return val, C0, Emax, feas


def clean(inst, a, wp, model, e_cap, f_cap, gamma):
    """Return (value, res, feasible) for one candidate."""
    if model in ("M0", "M1"):
        val, C0, Emax, feas = fast_m01(inst, a, wp, e_cap)
        return val, dict(C0=C0, E_max=Emax), feas
    val, r = A.objective(inst, a, wp, model, e_cap, f_cap, gamma)
    feas = (r["empty"] == 0
            and (e_cap is None or r["E_max"] <= e_cap + EPS)
            and (f_cap is None or r["F_max"] <= f_cap + EPS))
    return val, r, feas


def sa_run(inst, model, e_cap, f_cap, gamma, iters, seed, start=None,
           T0=6.0, Tend=0.02):
    """One annealing run with a fixed iteration budget."""
    rng = random.Random(seed)
    n, m = inst.n, inst.m
    if start is None:
        assign, wperm = A.initial(inst, rng, model, e_cap, f_cap, gamma)
    else:
        assign, wperm = list(start[0]), list(start[1])

    cur_v, _, cur_f = clean(inst, assign, wperm, model, e_cap, f_cap, gamma)
    best = None
    if cur_f:
        best = (cur_v, list(assign), list(wperm))

    for it in range(iters):
        T = T0 * (Tend / T0) ** (it / iters)
        r = rng.random()
        na, nw = list(assign), list(wperm)
        if r < 0.50:
            i = rng.randrange(n)
            k = rng.randrange(m)
            if k == na[i]:
                continue
            na[i] = k
            na = A.repair(na, inst.succ, m)
        elif r < 0.70:
            # bottleneck-directed: relieve the station that sets the cycle
            st = A.station_sets(assign, m)
            loads = [sum(inst.p[i] for i in st[k]) for k in range(m)]
            kk = loads.index(max(loads))
            if not st[kk]:
                continue
            i = rng.choice(st[kk])
            k = rng.randrange(m)
            if k == kk:
                continue
            na[i] = k
            na = A.repair(na, inst.succ, m)
        elif r < 0.85:
            i = rng.randrange(n)
            j = rng.randrange(n)
            na[i], na[j] = na[j], na[i]
            na = A.repair(na, inst.succ, m)
        else:
            x = rng.randrange(m)
            y = rng.randrange(m)
            nw[x], nw[y] = nw[y], nw[x]

        v, _, f = clean(inst, na, nw, model, e_cap, f_cap, gamma)
        if v <= cur_v or rng.random() < math.exp(-(v - cur_v) / max(1e-9, T)):
            assign, wperm, cur_v = na, nw, v
            if f and (best is None or v < best[0] - 1e-12):
                best = (v, list(na), list(nw))
    return best


def polish(inst, model, e_cap, f_cap, gamma, a, wp, max_passes=4):
    """Steepest-descent pass over single-task relocations."""
    best = list(a)
    bv, r, bf = clean(inst, best, wp, model, e_cap, f_cap, gamma)
    if not bf:
        return best, wp
    n, m = inst.n, inst.m
    for _ in range(max_passes):
        improved = False
        for i in range(n):
            cur = best[i]
            for k in range(m):
                if k == cur:
                    continue
                cand = list(best)
                cand[i] = k
                cand = A.repair(cand, inst.succ, m)
                v, _, f = clean(inst, cand, wp, model, e_cap, f_cap, gamma)
                if f and v < bv - 1e-9:
                    best, bv, improved = cand, v, True
                    cur = best[i]
        if not improved:
            break
    return best, wp


def solve(inst, model, e_cap=None, f_cap=None, gamma=0.0, n_starts=2,
          seed=0, warm=None, iter_k=None):
    """Multi-start search. Returns (a, wp, stats)."""
    if iter_k is None:
        iter_k = 120 if model in ("M0", "M1") else ITER_K
    iters = max(2000, int(iter_k * inst.n * inst.m))
    pool = []                      # (value, a, wp) of feasible designs
    best_inf = None                # least-violating design if nothing is feasible
    evals = 0

    if warm:
        for w in warm:
            v, r, f = clean(inst, w[0], w[1], model, e_cap, f_cap, gamma)
            evals += 1
            if f:
                pool.append((v, list(w[0]), list(w[1])))
            else:
                viol = max(0.0, r["E_max"] - (e_cap or 1e9)) + \
                       max(0.0, r.get("F_max", 0.0) - (f_cap or 1e9))
                if best_inf is None or viol < best_inf[0]:
                    best_inf = (viol, list(w[0]), list(w[1]), v)

    for s in range(n_starts):
        start = None
        if warm and s == 0:
            start = (warm[0][0], warm[0][1])
        res = sa_run(inst, model, e_cap, f_cap, gamma, iters, seed + 17 * s,
                     start=start)
        evals += iters
        if res is not None:
            pool.append(res)

    pool.sort(key=lambda t: t[0])
    if pool:
        v, a, wp = pool[0]
        a, wp = polish(inst, model, e_cap, f_cap, gamma, a, wp)
        v2, _, f2 = clean(inst, a, wp, model, e_cap, f_cap, gamma)
        if f2 and v2 < v:
            v = v2
        return a, wp, dict(obj=v, feasible=True, iters=iters, runs=n_starts,
                           evals=evals, budget=int(iters * n_starts))
    # nothing feasible: return the least-violating design found
    v, r, _ = clean(inst, best_inf[1], best_inf[2], model, e_cap, f_cap, gamma)
    return best_inf[1], best_inf[2], dict(obj=v, feasible=False, iters=iters,
                                          runs=n_starts, evals=evals,
                                          budget=int(iters * n_starts))
