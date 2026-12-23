"""Statistics and figures. Run with: .venv/bin/python stats_figs.py"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

os.makedirs("figs", exist_ok=True)
os.makedirs("results", exist_ok=True)
OUT = []


def p(s=""):
    print(s)
    OUT.append(str(s))


def cliff_delta(x, y):
    gt = lt = 0
    for a in x:
        for b in y:
            if a > b:
                gt += 1
            elif a < b:
                lt += 1
    n = gt + lt
    return 0.0 if n == 0 else (gt - lt) / n


def main():
    m = pd.read_csv("results/main.csv")

    p("=" * 88)
    p("TABLE 1  aggregate results (mean over instances)")
    p("=" * 88)
    agg = m.groupby(["n", "model"]).agg(
        C0=("C0", "mean"), C_real=("C_real", "mean"), C_wc=("C_wc", "mean"),
        E_max=("E_max", "mean"), F_max=("F_max", "mean"),
        feas=("feasible", "mean"), moved=("tasks_moved", "mean"),
        crew=("crew_changed", "mean"), gapLB=("gap_pct", "mean"),
        secs=("secs", "mean")).round(3)
    p(agg.to_string())
    agg.to_csv("results/table1_agg.csv")

    idx = ["n", "os", "seed"]
    w = m.pivot_table(index=idx, columns="model",
                      values=["C0", "C_real", "C_wc", "F_max", "E_max"])
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.reset_index()
    w["C0_best"] = w[["C0_M0", "C0_M1", "C0_M2", "C0_M3"]].min(axis=1)
    w["Creal_best"] = w[["C_real_M0", "C_real_M1", "C_real_M2",
                         "C_real_M3"]].min(axis=1)
    w["ergo_cost"] = 100 * (w.C0_M1 / w.C0_best - 1)
    w["fatigue_cost"] = 100 * (w.C_real_M2 / w.Creal_best - 1)
    w["robust_prem"] = 100 * (w.C_wc_M3 / w.C0_M3 - 1)
    w["dF"] = w.F_max_M1 - w.F_max_M0
    w["M0_not_best"] = (w.C0_M0 > w.C0_best + 1e-9).astype(int)

    p("")
    p("=" * 88)
    p("TABLE 2  paired effects, relative to the best nominal value found on the")
    p("         same instance (valid baseline: any M1-M3 design is feasible for M0)")
    p("=" * 88)
    rows = []
    for n in sorted(m.n.unique()):
        d = w[w.n == n]
        rows.append({
            "n": n,
            "ergo_cost_%": d.ergo_cost.mean(),
            "fatigue_cost_%": d.fatigue_cost.mean(),
            "robust_premium_%": d.robust_prem.mean(),
            "dF(M1-M0)": d.dF.mean(),
            "share dF>0 %": 100 * (d.dF > 1e-6).mean(),
            "tasks moved %": 100 * m[(m.n == n) & (m.model != "M0")].tasks_moved.mean(),
            "crew changed %": 100 * m[(m.n == n) & (m.model != "M0")].crew_changed.mean(),
            "feasible %": 100 * m[m.n == n].feasible.mean(),
            "M0 not best": f"{d.M0_not_best.sum()}/{len(d)}",
        })
    t2 = pd.DataFrame(rows).round(2)
    p(t2.to_string(index=False))
    t2.to_csv("results/table2_paired.csv", index=False)

    p("")
    p("Wilcoxon signed-rank (paired, all instances):")
    for lab, a, b in (
            ("M1 vs M0 nominal cycle time", w.C0_M1, w.C0_best),
            ("M2 vs M1 realised cycle time", w.C_real_M2, w.C_real_M1),
            ("M3 vs M2 worst case", w.C_wc_M3, w.C_wc_M2)):
        st, pv = stats.wilcoxon(a, b)
        p(f"  {lab:32s} W={st:6.1f} p={pv:.2e} "
          f"median {100*((a/b).median()-1):+5.2f}% "
          f"delta={cliff_delta(list(a), list(b)):+.3f}")
    p(f"  fatigue change M1 vs M0          : "
      f"median {w.dF.median():+.4f}, share positive "
      f"{100*(w.dF>1e-6).mean():.0f}%")

    # ---------------- mechanism
    me = pd.read_csv("results/mech.csv")
    p("")
    p("=" * 88)
    p("TABLE 3  burden shifting by cap stringency and skill dispersion")
    p("=" * 88)
    g = me.groupby(["target", "cv"]).agg(
        F0=("F_M0", "mean"), F1=("F_M1", "mean"), shift=("shift", "mean"),
        pace=("pace_share", "mean"), load=("load_share", "mean"),
        loH=("low_on_heavy", "mean"),
        corr=("corr_comp_load", "mean")).round(4)
    g["positive%"] = (100 * me.groupby(["target", "cv"])["shift"]
                      .apply(lambda s: (s > 1e-6).mean())).round(0)
    g["pace%"] = (100 * g["pace"]).round(1)
    g["load%"] = (100 * g["load"]).round(1)
    g["loH%"] = (100 * g["loH"]).round(0)
    p(g[["F0", "F1", "shift", "positive%", "pace%", "load%",
         "loH%", "corr"]].to_string())
    g.to_csv("results/table3_mech.csv")

    tight = me[me.target > 2.2]
    p("")
    p("Binding-cap regime (target 2.6): skill dispersion vs fatigue shift")
    r, pv = stats.spearmanr(tight.cv, tight["shift"])
    p(f"  Spearman rho={r:+.3f} p={pv:.2e} n={len(tight)}")
    lo = tight[tight.cv == 0]["shift"]
    hi = tight[tight.cv == 0.30]["shift"]
    p(f"  mean shift CV=0    : {lo.mean():+.4f}")
    p(f"  mean shift CV=0.30 : {hi.mean():+.4f}")
    st, pv = stats.mannwhitneyu(hi, lo, alternative="greater")
    p(f"  Mann-Whitney hi>lo : U={st:.1f} p={pv:.3f} "
      f"delta={cliff_delta(list(hi), list(lo)):+.3f}")

    rb = pd.read_csv("results/robust.csv")
    p("")
    p("=" * 88)
    p("TABLE 4  price of robustness")
    p("=" * 88)
    g4 = rb.groupby("gamma").agg(premium=("price", "mean")).round(2)
    p(g4.to_string())
    g4.to_csv("results/table4_robust.csv")

    # ---------------- figures
    plt.rcParams.update({"font.size": 9, "axes.grid": True,
                         "grid.alpha": 0.3, "figure.dpi": 170})

    fig, ax = plt.subplots(figsize=(5.4, 3.3))
    ns = sorted(t2.n.unique())
    xs = range(len(ns))
    wd = 0.26
    for i, (col, lab, c) in enumerate(
            [("ergo_cost_%", "ergonomic cap", "#4477aa"),
             ("fatigue_cost_%", "joint fatigue cap", "#ee6677"),
             ("robust_premium_%", "robustness premium", "#228833")]):
        ax.bar([x + (i - 1) * wd for x in xs], t2[col], width=wd,
               label=lab, color=c)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"n={n}" for n in ns])
    ax.set_ylabel("increase over reference (%)")
    ax.set_title("Marginal cost of each human-centric constraint")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/fig1_costs.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.4, 3.3))
    for tgt, lab in ((2.0, "cap slack (target E = 2.0)"),
                     (2.6, "cap binding (target E = 2.6)")):
        sub = me[me.target == tgt].groupby("cv")["shift"].mean()
        ax.plot(sub.index, sub.values, marker="o", label=lab)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel("skill dispersion CV(e)")
    ax.set_ylabel("change in maximum fatigue")
    ax.set_title("Burden shifting under the ergonomic cap")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/fig2_shift.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.4, 3.3))
    ax.plot(g4.index, g4.premium, marker="s", color="#aa3377")
    ax.set_xlabel("uncertainty budget $\\Gamma$")
    ax.set_ylabel("worst-case cycle time increase (%)")
    ax.set_title("Price of robustness")
    fig.tight_layout()
    fig.savefig("figs/fig3_robust.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.4, 3.3))
    for model, c in (("M0", "#999999"), ("M1", "#4477aa"),
                     ("M2", "#ee6677"), ("M3", "#228833")):
        d = m[m.model == model]
        ax.scatter(d.E_max, d.C_real, s=14, alpha=0.75, label=model, color=c)
    ax.axvline(2.2, ls="--", color="k", lw=0.9)
    ax.set_xlabel("maximum exposure index $E$")
    ax.set_ylabel("realised cycle time (s)")
    ax.set_title("Exposure versus realised throughput")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig("figs/fig4_frontier.png")
    plt.close(fig)

    with open("results/summary.txt", "w") as fh:
        fh.write("\n".join(OUT) + "\n")
    p("\nfigures written to figs/")


if __name__ == "__main__":
    main()
