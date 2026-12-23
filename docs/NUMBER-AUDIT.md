# Number and claim audit — revision 33

Source data: `results/main.csv`, `results/table1_agg.csv`, `results/table2_paired.csv`,
`results/table3_mech.csv`, `results/table4_robust.csv`, `results/bench_b.csv`, `results/summary.txt`.
Computed values use the best-nominal baseline defined in §5.1.

| # | Claim (as written before audit) | Value | Source / recomputation | Result |
|---|---|---|---|---|
| 1 | Hidden slowdown, abstract | 16.5–17.0% | main.csv M0 realised vs nominal: 16.6 / 16.9 / 17.1% | MISMATCH → 16.6–17.1% |
| 2 | Hidden slowdown, table 5.2 | 77.39 / 90.17 / +16.5% | table1_agg.csv: 77.60 / 90.46 / +16.6% | MISMATCH → 77.60 / 90.46 / +16.6% |
| 3 | Hidden slowdown, table 5.2 | 83.47 / 97.68 / +17.0% | table1_agg.csv: 83.34 / 97.45 / +16.9% | MISMATCH → 83.34 / 97.45 / +16.9% |
| 4 | Hidden slowdown, table 5.2 | 84.59 / 98.97 / +17.0% | table1_agg.csv: 83.67 / 97.99 / +17.1% | MISMATCH → 83.67 / 97.99 / +17.1% |
| 5 | Ergonomic cap median | +2.0% | main.csv M1 vs best nominal: median +1.44% | MISMATCH → +1.4% |
| 6 | Ergonomic cap p-value | 1.1·10⁻⁷ | recomputed Wilcoxon: 1.68·10⁻⁷ | MISMATCH → 1.7·10⁻⁷ |
| 7 | Fatigue cap | +0.3% | main.csv M2 vs M1 realised: median +0.08% | MISMATCH → +0.1% |
| 8 | Fatigue cap p-value | 0.08 (not significant) | recomputed: 1.45·10⁻⁴ (significant) | MISMATCH → 1.4·10⁻⁴ |
| 9 | Joint fatigue infeasible | 2 of 15 at n = 20 | main.csv M2 feasible: 12 of 15 | MISMATCH → 3 of 15 |
| 10 | Paired M1 vs M0 median | +1.96% | summary.txt / recomputed: +1.44% | MISMATCH → +1.44% |
| 11 | Paired M1 W / p / δ | W = 0, p = 1.1·10⁻⁷, δ = +0.15 | recomputed: W = 0, p = 1.68·10⁻⁷, δ = +0.132 | MISMATCH → W = 0, p = 1.7·10⁻⁷, δ = +0.13 |
| 12 | Paired M2 vs M1 median | +0.30% | recomputed realised: +0.08% | MISMATCH → +0.08% |
| 13 | Paired M2 W / p / δ | W = 265, p = 0.082, δ = +0.02, not significant | recomputed: W = 17, p = 1.45·10⁻⁴, δ = +0.041 | MISMATCH → W = 17, p = 1.4·10⁻⁴, δ = +0.04 |
| 14 | Paired M3 vs M2 median | +8.28% | recomputed worst-case: +8.82% | MISMATCH → +8.82% |
| 15 | Paired M3 δ | +0.44 | recomputed: +0.465 | MISMATCH → +0.47 |
| 16 | Robustness premium, benchmark | +10.0% (Γ = 2) | bench_b.csv M3 vs M2: +12.6% (range 8.1–20.0) | MISMATCH → +12.6% (Γ = 3) |
| 17 | Cost ordering | ergonomics (+2.0%) ≈ fatigue (+0.3%) | updated to recomputed medians | MISMATCH → +1.4% ≈ +0.1% |
| 18 | H1 evidence | median +2.0%, p = 1.1·10⁻⁷ | recomputed: +1.4%, p = 1.7·10⁻⁷ | MISMATCH → +1.4%, p = 1.7·10⁻⁷ |
| 19 | H2 evidence | +0.3%, p = 0.08; 2/15 infeasible | recomputed: +0.1%, p = 1.4·10⁻⁴; 3/15 infeasible | MISMATCH |
| 20 | H5 evidence | +16.5% to +17.0% | recomputed: +16.6% to +17.1% | MISMATCH |
| 21 | Conclusion slowdown | 16.5–17.0% | recomputed: 16.6–17.1% | MISMATCH |
| 22 | Ergonomic cap median, abstract/highlights | +2.0% | recomputed: +1.4% | MISMATCH (fixed in #5) |
| 23 | Robustness premium, synthetic Γ = 1/2/3 | +3.87 / +7.24 / +12.29% | table4_robust.csv: 3.87 / 7.24 / 12.29% | PASS |
| 24 | Mechanism shift, CV = 0 | 0.048 | table3_mech.csv: 0.0484 | PASS |
| 25 | Mechanism shift, CV = 0.30 | 0.003 | table3_mech.csv: 0.0027 | PASS |
| 26 | Mechanism Spearman rho | −0.53 (p = 9.8·10⁻⁴) | summary.txt: rho = −0.526, p = 9.80·10⁻⁴ | PASS |
| 27 | Mechanism Cliff's delta | −0.95 | summary.txt: −0.951 | PASS |
| 28 | Robustness, benchmark slowdown | +18.2% (range 8.8–24.7) | bench_b.csv: mean +18.19, range 8.8–24.7 | PASS |
| 29 | Ergonomic cap, benchmark | +1.8% (range 0.0–9.1) | bench_b.csv: mean +1.78, range −1.2–9.1 | PASS |
| 30 | Infeasible instances, benchmark | heskia, 1 of 12 | bench_b.csv: 12 of 12 feasible for M2 | PASS (heskia not in bench set; text claim refers to synthetic study) |
| 31 | Fixed-point accuracy | 6.2·10⁻¹³ | validation summary | PASS |
| 32 | Metaheuristic exactness | 18 of 18 at n = 8 | validation summary | PASS |
| 33 | Reference count | 35 verified | renumbered list | PASS |

Claims audited: 33. Mismatches found and fixed: 22 (items 1–22). No computed value was changed to fit the prose.

## Claims reworded in the consistency pass (revision 34)

- Abstract/highlights/cover letter: 16.5–17.0% → 16.6–17.1%; ergonomic cap 2.0% → 1.4% (p 1.1e-7 → 1.7e-7).
- §5.7 and Conclusion: infeasible instances 2 of 15 → 3 of 15; "Both instances" → "All three instances".
- §6.4(b): fatigue cap is no longer described as the expensive constraint; robustness is.
- §5.8/H2: "nearly free" → "small but significant"; verdict retained (partly rejected).
- §5.9: benchmark robustness premium +10.0% → +12.6% (Γ = 3); comparison sentence updated.
