import csv, os, sys, time, math
import albcore as A
import albsolve as S
import exp_main as EM
import exp_bench as EB

E_CAP = 2.2
GAMMA = 2.0
CV = 0.15
TARGET_E = 2.4
OS_LIST = (0.2, 0.4, 0.6)
REPS = {20: 5, 50: 5, 100: 3}

rows = []

def synth():
    for n in [20, 50, 100]:
        m = max(3, int(round(n / 7.0)))
        for os_t in OS_LIST:
            for rep in range(REPS[n]):
                seed = 1000 * n + int(os_t * 100) + rep
                inst = A.gen_instance(n, m, os_t, CV, seed)
                lb = A.lower_bounds(inst, e_cap=E_CAP)
                t0 = time.time()
                a0, wp0, st0 = S.solve(inst, "M0", n_starts=3, seed=rep, iter_k=120)
                r0 = A.evaluate(inst, a0, wp0, 0.0)
                scale = TARGET_E * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
                inst.a = [v * scale for v in inst.a]
                r0 = A.evaluate(inst, a0, wp0, 0.0)
                f_bar = r0["F_max"]

                out = {}
                out["M0"] = (a0, wp0, r0, True, st0)
                # M1
                for model in ("M1", "M2"):
                    ecap = E_CAP
                    fcap = f_bar if model == "M2" else None
                    g = 0.0
                    warm = [(a0, wp0)] if model == "M1" else ([(out["M1"][0], out["M1"][1]), (a0, wp0)] if "M1" in out else [(a0, wp0)])
                    ns_ = 3 if model == "M1" else 4
                    ik = 120 if model == "M1" else 30
                    a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=g,
                                        n_starts=ns_, seed=rep, warm=warm, iter_k=ik)
                    r = A.evaluate(inst, a, wp, g)
                    feas = (r["empty"] == 0 and r["E_max"] <= E_CAP + 1e-6 and
                            (fcap is None or r["F_max"] <= fcap + 1e-6))
                    ocra_max, ocra_vals = A.evaluate_ocra(inst, a, wp)
                    out[model] = (a, wp, r, feas, st)
                    rows.append({
                        "source": "synthetic", "id": f"n{n}_os{os_t}_rep{rep}",
                        "n": n, "model": model,
                        "E_max": r["E_max"], "ocra_max": ocra_max,
                        "feasible_simplified": int(feas),
                        "feasible_full_ocra": int(ocra_max <= E_CAP + 1e-9),
                        "miss": max(0.0, ocra_max - E_CAP),
                    })
                # also M0
                r = r0
                ocra_max, _ = A.evaluate_ocra(inst, a0, wp0)
                rows.append({
                    "source": "synthetic", "id": f"n{n}_os{os_t}_rep{rep}",
                    "n": n, "model": "M0",
                    "E_max": r["E_max"], "ocra_max": ocra_max,
                    "feasible_simplified": 0,
                    "feasible_full_ocra": int(ocra_max <= E_CAP + 1e-9),
                    "miss": max(0.0, ocra_max - E_CAP),
                })
                print(f"n={n} os={os_t} rep={rep} done", flush=True)

def bench():
    recs = EB.load()
    names = ['arcus1', 'buxey', 'gunther', 'hahn', 'heskia', 'kilbridge',
             'lutz1', 'lutz3', 'mitchell', 'mukherje', 'roszieg', 'wee-mag']
    for nm in names:
        rec, seed = recs[nm], EB.PLAN[nm]
        m = EB.pick_m(rec)
        inst = EB.build(rec, m, CV, seed)
        a0, wp0, r0, st0 = EB.calibrate(inst, seed)
        f_bar = r0["F_max"]
        out = {}
        out["M0"] = (a0, wp0, r0, True, st0)
        for model in ("M0", "M1", "M2"):
            if model == "M0":
                a, wp, st = a0, wp0, st0
                r = r0
            else:
                ecap = E_CAP
                fcap = f_bar if model == "M2" else None
                g = 0.0
                warm = [(a0, wp0)] if model == "M1" else ([(out["M1"][0], out["M1"][1])] if "M1" in out else [])
                a, wp, st = S.solve(inst, model, e_cap=ecap, f_cap=fcap, gamma=g,
                                    n_starts=2, seed=seed, warm=warm)
                r = A.evaluate(inst, a, wp, g)
            feas = (r["empty"] == 0 and (model == "M0" or r["E_max"] <= E_CAP + 1e-6) and
                    (model != "M2" or r["F_max"] <= f_bar + 1e-6))
            ocra_max, _ = A.evaluate_ocra(inst, a, wp)
            out[model] = (a, wp, r, feas, st)
            rows.append({
                "source": "benchmark", "id": nm,
                "n": rec["n"], "model": model,
                "E_max": r["E_max"], "ocra_max": ocra_max,
                "feasible_simplified": int(feas if model != "M0" else 0),
                "feasible_full_ocra": int(ocra_max <= E_CAP + 1e-9),
                "miss": max(0.0, ocra_max - E_CAP),
            })
        print(f"bench {nm} done", flush=True)

if __name__ == "__main__":
    synth()
    bench()
    os.makedirs("results", exist_ok=True)
    path = "results/ocra_detail.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source","id","n","model","E_max","ocra_max","feasible_simplified","feasible_full_ocra","miss"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print("wrote", path, len(rows))
