import csv, os, time, statistics
import albcore as A
import albsolve as S
import exp_bench as EB

E_CAP = 2.2
CV = 0.15
TARGET_E = 2.4
OS_LIST = (0.2, 0.4, 0.6)
REPS = {20: 5, 50: 5, 100: 3}
REST0 = A.REST0
REC_THRESH = [5, 10, 15, 20]
REP_SPLITS = [(6, 12), (8, 15), (10, 18)]

def ocra_score(inst, assign, wperm, rec_thr, rep_a, rep_b):
    # temporarily set ocra_re based on split
    old_re = inst.ocra_re
    inst.ocra_re = [0.7 if pp < rep_a else (0.85 if pp < rep_b else 1.0) for pp in inst.p]
    st = A.station_sets(assign, inst.m)
    t0 = [0.0]*inst.m
    for k in range(inst.m):
        w = wperm[k]
        s = 0.0
        for i in st[k]:
            s += inst.p[i]/inst.e[i][w]
        t0[k] = s
    C = max(t0) if inst.m else 0.0
    vals = []
    for k in range(inst.m):
        w = wperm[k]
        Dsum = 0.0
        a_sum = 0
        for i in st[k]:
            d = inst.p[i]/inst.e[i][w]
            mult = inst.ocra_fp[i] * inst.ocra_re[i] * inst.ocra_ad[i]
            Dsum += mult*d
            a_sum += inst.a[i]
        idle = C - t0[k]
        if idle < 0: idle = 0.0
        rc = 1.0 if (idle + REST0) >= rec_thr else 0.9
        denom = 0.5 * rc * 1.0 * Dsum
        vals.append(a_sum/denom if denom>0 else float('inf'))
    inst.ocra_re = old_re
    return max(vals) if vals else 0.0

def spearman(xs, ys):
    def rnk(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0]*len(v)
        i = 0
        while i < len(v):
            j = i
            while j+1 < len(v) and v[order[j+1]] == v[order[i]]:
                j += 1
            avg = (i+j)/2 + 1
            for k in range(i, j+1):
                r[order[k]] = avg
            i = j+1
        return r
    rx = rnk(xs); ry = rnk(ys)
    n = len(xs)
    mx = sum(rx)/n; my = sum(ry)/n
    num = sum((rx[i]-mx)*(ry[i]-my) for i in range(n))
    dx = (sum((x-mx)**2 for x in rx))**0.5
    dy = (sum((y-my)**2 for y in ry))**0.5
    return num/(dx*dy)

# collect per-instance designs
designs = []  # list of dict: source, id, n, model, inst, assign, wperm

# synthetic
for n in [20, 50, 100]:
    m = max(3, int(round(n/7.0)))
    for os_t in OS_LIST:
        for rep in range(REPS[n]):
            seed = 1000*n + int(os_t*100) + rep
            inst = A.gen_instance(n, m, os_t, CV, seed)
            a0, wp0, st0 = S.solve(inst, "M0", n_starts=3, seed=rep, iter_k=120)
            r0 = A.evaluate(inst, a0, wp0, 0.0)
            scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
            inst.a = [v*scale for v in inst.a]
            r0 = A.evaluate(inst, a0, wp0, 0.0)
            f_bar = r0["F_max"]
            out = {}
            out["M0"] = (a0, wp0, r0)
            for model in ("M1", "M2"):
                ecap = E_CAP
                fcap = f_bar if model == "M2" else None
                warm = [(a0, wp0)] if model == "M1" else ([(out["M1"][0], out["M1"][1]), (a0, wp0)] if "M1" in out else [(a0, wp0)])
                ns_ = 3 if model == "M1" else 4
                ik = 120 if model == "M1" else 30
                a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=0.0,
                                    n_starts=ns_, seed=rep, warm=warm, iter_k=ik)
                r = A.evaluate(inst, a, wp, 0.0)
                out[model] = (a, wp, r)
            for model in ("M0", "M1", "M2"):
                a, wp, r = out[model]
                designs.append({"source": "synthetic", "id": f"n{n}_os{os_t}_rep{rep}",
                                "n": n, "model": model, "inst": inst, "assign": a, "wperm": wp,
                                "E_max": r["E_max"], "feasible_simplified": int(model != "M0" and r["E_max"] <= E_CAP + 1e-6)})

# benchmark
recs = EB.load()
names = ['arcus1', 'buxey', 'gunther', 'hahn', 'heskia', 'kilbridge', 'lutz1', 'lutz3',
         'mitchell', 'mukherje', 'roszieg', 'wee-mag']
for nm in names:
    rec, seed = recs[nm], EB.PLAN[nm]
    m = EB.pick_m(rec)
    inst = EB.build(rec, m, CV, seed)
    a0, wp0, r0, st0 = EB.calibrate(inst, seed)
    f_bar = r0["F_max"]
    out = {}
    out["M0"] = (a0, wp0, r0)
    for model in ("M1", "M2"):
        ecap = E_CAP
        fcap = f_bar if model == "M2" else None
        warm = [(a0, wp0)] if model == "M1" else ([(out["M1"][0], out["M1"][1])] if "M1" in out else [])
        a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=0.0,
                            n_starts=2, seed=seed, warm=warm)
        r = A.evaluate(inst, a, wp, 0.0)
        out[model] = (a, wp, r)
    for model in ("M0", "M1", "M2"):
        a, wp, r = out[model]
        designs.append({"source": "benchmark", "id": nm, "n": rec["n"], "model": model,
                        "inst": inst, "assign": a, "wperm": wp, "E_max": r["E_max"],
                        "feasible_simplified": int(model != "M0" and r["E_max"] <= E_CAP + 1e-6)})

# run grid
results = []
for rec_thr in REC_THRESH:
    for (ra, rb) in REP_SPLITS:
        # compute ocra for each design
        for d in designs:
            d[f"ocra_{rec_thr}_{ra}_{rb}"] = ocra_score(d["inst"], d["assign"], d["wperm"], rec_thr, ra, rb)
        for src in ["synthetic", "benchmark"]:
            sub = [d for d in designs if d["source"] == src]
            m12 = [d for d in sub if d["model"] in ("M1", "M2") and d["feasible_simplified"] == 1]
            both = sum(1 for d in m12 if d[f"ocra_{rec_thr}_{ra}_{rb}"] <= E_CAP + 1e-9)
            miss = [d[f"ocra_{rec_thr}_{ra}_{rb}"] - E_CAP for d in m12 if d[f"ocra_{rec_thr}_{ra}_{rb}"] > E_CAP + 1e-9]
            # spearman across all designs in source
            xs = [d["E_max"] for d in sub]
            ys = [d[f"ocra_{rec_thr}_{ra}_{rb}"] for d in sub]
            rho = spearman(xs, ys)
            # ordering
            means = {}
            for model in ["M0", "M1", "M2"]:
                vals = [d[f"ocra_{rec_thr}_{ra}_{rb}"] for d in sub if d["model"] == model]
                means[model] = sum(vals)/len(vals)
            ordering = means["M0"] > means["M1"] > means["M2"]
            results.append({
                "recovery_threshold_s": rec_thr,
                "rep_split": f"{ra}/{rb}",
                "source": src,
                "n_designs": len(m12),
                "compliant_full_ocra": both,
                "max_miss": max(miss) if miss else 0.0,
                "spearman": round(rho, 3),
                "mean_M0": round(means["M0"], 3),
                "mean_M1": round(means["M1"], 3),
                "mean_M2": round(means["M2"], 3),
                "ordering_holds": int(ordering),
            })
            print(f"rec={rec_thr} split={ra}/{rb} src={src} compliant={both}/{len(m12)} rho={rho:.3f} ordering={ordering}", flush=True)

os.makedirs("results", exist_ok=True)
with open("results/ocra_sensitivity.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    w.writeheader()
    for r in results:
        w.writerow(r)
print("wrote", len(results))
