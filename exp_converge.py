"""Search-quality check: does a longer budget improve M0 at n=100?"""

import pandas as pd
import albcore as A

E_CAP = 2.2
CV = 0.15
OS_LIST = (0.2, 0.4, 0.6)
REPS = 3

m = pd.read_csv("results/main.csv")
base = m[(m.model == "M0") & (m.n == 100)][["os", "seed", "C0"]]

imp = []
for _, row in base.iterrows():
    seed = int(row.seed)
    inst = A.gen_instance(100, 14, row.os, CV, seed)
    a0, wp0, _ = A.solve(inst, "M0", time_limit=2.0, seed=0)
    r0 = A.evaluate(inst, a0, wp0, 0.0)
    scale = 2.4 * A.AREF * r0["C0"] / (60.0 * r0["L_max"])
    inst.a = [v * scale for v in inst.a]
    a1, wp1, _ = A.solve(inst, "M0", time_limit=8.0, seed=0)
    r1 = A.evaluate(inst, a1, wp1, 0.0)
    d = 100.0 * (r1["C0"] - r0["C0"]) / r0["C0"]
    imp.append(d)
    print(f"seed={seed} C0(2s)={r0['C0']:7.2f} C0(8s)={r1['C0']:7.2f} "
          f"better={d:+.2f}%", flush=True)

print(f"\nmean improvement 2s -> 8s : {sum(imp)/len(imp):+.2f}%")
print(f"instances improved        : {sum(1 for d in imp if d < -1e-9)}/{len(imp)}")
