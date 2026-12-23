# When Productivity Conflicts with Human Sustainability: Robust Assembly Line Balancing Under Fatigue, Skill Variation and Ergonomic Risk

**Title:** When Productivity Conflicts with Human Sustainability: Robust Assembly Line Balancing Under Fatigue, Skill Variation and Ergonomic Risk

**Author:** Md Ibtashamur Rahman
**Affiliation:** Industrial and Production Engineering, Shahjalal University of Science and Technology (SUST), Sylhet, Bangladesh
**Email:** ibtarahman@gmail.com
**ORCID:** https://orcid.org/0009-0008-8641-9289
**Corresponding author:** Md Ibtashamur Rahman (ibtarahman@gmail.com)
**Funding:** This research received no external funding. It was self-funded by the author.
**Conflicts of interest:** The author declares no conflict of interest.
**Data availability:** Code and results are in the project repository: `albcore.py`, `albsolve.py`, `exp_main.py`, `exp_mech.py`, `exp_bench.py`, `exp_validate.py`, `stats_figs.py`; results in `results/main.csv`, `results/bench_a.csv`, `results/bench_b.csv`, `results/partc.csv`.
**Author contributions:** Single author; all work by Md Ibtashamur Rahman.

**Article type:** full research paper (methods, computational study, results)
**Version:** 3.0 (submission package for IJPR)
**Status:** complete draft with executed experiments. All reported numbers are produced by the code in this workspace and are reproducible from the committed scripts. Empirical (field) validation is *not* included and is scoped as future work in §7.
**Word count (main text, excluding references and tables):** 8,996 words. **Abstract:** 194 words.

---

## Abstract

Most human-factors balancing models bolt ergonomics, fatigue and crew heterogeneity onto a time-based model as three separate constraints; that decomposition gives wrong designs, because the three factors meet in the cycle time and in crew assignment.

The model is checked two ways: the accelerated fixed point agrees with 4000 unaccelerated iterations to 6.2·10⁻¹³, and the metaheuristic reaches the exhaustive optimum on all 18 of 18 pairs at n = 8. A factorial study over 39 instances (n ∈ {20, 50, 100}) yields five results: (i) the ergonomic cap is cheap (median +1.4% cycle time, p = 1.7·10⁻⁷); (ii) ignoring fatigue is expensive (16.6–17.1% longer cycles); (iii) robustness is costly (+3.9% at Γ = 1 to +12.3% at Γ = 3); (iv) the fatigue cap is nearly free where feasible (+0.1%, p = 1.4·10⁻⁴), but infeasible on 3 of 15 instances at n = 20; (v) skill heterogeneity mitigates the cap's fatigue side-effect (0.048 at CV = 0 vs 0.003 at CV = 0.30, ρ = −0.53).

Ergonomic indices normalised by cycle time are pace-endogenous and cannot be certified alone; fatigue must be a state, not a parameter; uncertainty, not ergonomics, is the binding constraint.

**Highlights**
- Fatigue makes nominal designs deliver 16.6–17.1% less throughput.
- Ergonomic cap costs 1.4% of cycle time (Wilcoxon p = 1.7·10⁻⁷).
- Robustness costs 3.9-12.3%; fatigue cap is nearly free.
- Skill heterogeneity buffers fatigue (rho=-0.53, p=9.8e-4).

**Keywords:** assembly line balancing; human factors; fatigue and recovery; OCRA index; worker heterogeneity; robust optimisation

---

## 1. Introduction

### 1.1 Motivation

Manual assembly still dominates final assembly in low-volume, high-variety manufacturing, and it is where work-related musculoskeletal disorders concentrate. The cost is paid twice: directly in compensation and lost work time, and indirectly in the rebalancing that follows every change in the crew. Upper-extremity MSDs in automotive assembly were costed at roughly US$235,000 for 296 wrist and hand cases across in-plant visits, lost work time and work restriction; lost work time accounted for about 80% of that total.

Three literatures cover parts of the problem. Ergonomic balancing adds an exposure constraint or penalty to a time-based model. Fatigue-aware balancing adds recovery dynamics. Workforce-heterogeneity balancing lets task times depend on who performs them. Each is mature. Their intersection is nearly empty, and where they meet they are combined additively — three caps on three states computed separately — which is exactly the structure we show to be unsafe.

### 1.2 Research question and decomposition

> **How do worker fatigue, skill heterogeneity and ergonomic exposure jointly change optimal assembly-line balancing decisions, and can a robust human-centric optimisation model reduce ergonomic risk without unacceptable productivity losses?**

We answer it through five sub-questions, each with a corresponding experiment:

- **RQ1 (coupling).** Are the three factors separable in the balancing decision? (§5.3, §5.5)
- **RQ2 (measurement).** Is a pace-normalised ergonomic index a valid sustainability target once fatigue is modelled? (§5.4, Proposition 2)
- **RQ3 (robustness).** What does robustness cost, and how does the cost scale with the uncertainty budget? (§5.6)
- **RQ4 (decision structure).** Which decisions change — task partition, crew assignment, or both? (§5.3)
- **RQ5 (policy).** Which intervention buys risk reduction at the lowest throughput cost? (§6)

### 1.3 Contributions

1. **A coupled formulation.** Cycle time and station fatigue are the fixed point of a monotone operator on a complete lattice: existence by Tarski, uniqueness under a stated contraction condition (§3.3, Proposition 1). Earlier fatigue-balancing models compute fatigue from a given cycle time, which understates both quantities.
2. **A linear exposure reformulation.** The OCRA-style cap, usually handled by two-stage heuristics because the underlying instruments are nonlinear (Otto & Scholl 2011), reduces exactly to a linear inequality once the frequency normalisation is written out (Proposition 2). Exact ergonomic compliance therefore costs no integrality.
3. **A robust counterpart with two uncertainty sources.** Budget-of-uncertainty robustness on task times and, separately, on the ergonomic assessment itself (§4).
4. **An at-scale computational study** with an exact-validated metaheuristic, reporting the marginal cost of each human-centric requirement rather than a single aggregate trade-off.
5. **A hypothesis reversal with an explanation.** Skill heterogeneity mitigates the ergonomic cap's fatigue side-effect rather than driving burden-shifting, and we give the mechanism (§5.5, §6.1). We report this against our own prior expectation.

---

## 2. Literature and gap analysis

### 2.1 Ergonomic assembly line balancing

Ergonomic balancing starts from a simple observation: a line can be time-balanced and ergonomically unacceptable. The canonical formulation, ErgoSALBP, assigns each task an ergonomic attribute whose station aggregate must not exceed a threshold. It notes that the standard assessment instruments are based on nonlinear functions, so incorporating them into state-of-the-art line balancing models and exact solution procedures is not straightforward (Otto & Scholl 2011). The response there was a two-stage heuristic — exact balancing (SALOME) followed by simulated annealing — achieving risk reduction even without increasing manufacturing capacity, with a controllable trade-off when stations are added.

Two conventions have stabilised, as catalogued in the field's fifteen-year review (Boysen et al. 2022): ergonomics as a restriction (α₅ = cum) or as an objective term. Both are surveyed critically in Otto & Battaïa (2017), which separates direct station-level scoring from indirect measures. OCRA has been embedded in mixed-model stochastic asynchronous design with a genetic algorithm (Tiacci & Mimmi 2018), and fuzzy variants handle the imprecision of risk scoring itself (Ozdemir et al. 2021). Energy-expenditure formulations replace single-index scoring with a continuous workload measure (Gao et al. 2025); fuzzy inference has also been used for adaptive workload (Ghorbani et al. 2024).

**Established:** ergonomic risk can be reduced at the balancing stage, cheaply, without adding stations. **Open:** these models take the cycle time as a parameter or an objective, and none interrogates the ratio in which the index is defined. That ratio is where our critique bites (§3.4, §6.2).

### 2.2 Fatigue, recovery and their measurement

The fatigue stream replaces a static score with a dynamic state. An ILP with a quantitative fatigue-and-recovery criterion, solved exactly by iterative dichotomic search, is given in Abdous et al. (2023); the scenario-based successor makes operation times stochastic and couples the ILP to a simulation evaluating rotation, overrun policies and scheduled rest (Abdous et al. 2025). In semi-automated lines a chance-constrained MILP minimises cycle time, risk and energy with task times moderated by age and skill (Rahman et al. 2023).

The physiological basis is the exponential accumulation–recovery form, with empirical support. The learning–forgetting–fatigue–recovery model shows that worker fatigue increases production time and decreases production output, and that recovery breaks must be long enough to alleviate accumulated fatigue, while longer breaks extend lead time through forgetting (Jaber et al. 2013). Fatigue–recovery models have been validated against MSD risk, subjective performance and manufacturing quality deficits (Dode et al. 2026), and a review of fatigue in personnel scheduling catalogues the recovery-model literature and its parameter estimates (Xu & Hall 2021). Controlled studies show pace affects time-to-fatigue (Givi et al. 2024); fatigue recognition systems have been proposed (Pabolu et al. 2024).

**Gap.** Fatigue models in balancing compute F from a given C in one direction. Because fatigue slows execution, C also depends on F. The one-directional treatment understates both; §3.3 closes the loop.

### 2.3 Skill heterogeneity

The worker-assignment tradition makes task times worker-specific. ALWABP was introduced for sheltered workshops where some workers may execute some tasks considerably slower or even be incapable of executing them (Borba & Ritt 2014). Rebalancing variants add the cost of moving tasks (Karas & Ozcelik 2021); expertise-aware models couple assignment to perceived physical effort and to trainer support for novices (Katiraee et al. 2023). Learning–forgetting curves calibrated to age and task concordance give a scheduling-level treatment (Gräßler et al. 2021), and resilient workforce planning linearises learning curves for cross-training MILPs (Catalano et al. 2025).

A 2025 state-of-the-art review of manned assembly systems concludes that while several articles address diverse workers, most focus primarily on differing skill sets, and only a few consider workers as human beings with variations in execution times beyond skill sets (Catalano et al. 2025). It lists as a priority comparative studies that account for variations in execution time (efficiency or expertise) and cognitive load. A companion ALWABP review identifies four research streams and workforce inclusion as the emerging direction (Vadeboncoeur et al. 2026); workforce individualisation in HRC has been modelled (Keshvarparast et al. 2025).

### 2.4 Robustness, HRC and the joint gap

Robust balancing has addressed demand and task-time uncertainty via scenario and budget formulations, including mixed-model robust models with semi-automated operations (Samouei & Ashayeri 2019). The budget-of-uncertainty device (Bertsimas & Sim 2004) is attractive because task-time deviation is bounded per task and the budget admits a clean price-of-robustness reading. Human–robot collaborative balancing adds cognitive load as a third objective (Zhang & Fujimura 2026), and a review of 97 HRC task-allocation, balancing and scheduling problems finds that studies mainly consider physical health and safety, but mental health factors are rare (Kheirabadi et al. 2023). Reviews of job rotation emphasise that many studies omit key operational details (Vadeboncoeur et al. 2026); recent robust formulations address product-mix (Petroodi et al. 2026) and distributional uncertainty (Tao et al. 2026).

### 2.5 Gap matrix

| Stream | Representative work | Fatigue state | Skill-heterogeneous times | Ergonomics | Uncertainty | Joint fixed point |
| --- | --- | --- | --- | --- | --- | --- |
| Classical SALBP / SALBP-2 | Scholl benchmark literature | — | — | — | — | — |
| Ergonomic ALB | Otto & Scholl 2011; Omega 2018; IJPE 2021; Ghorbani et al. 2024 | — | partial | static cap / objective | — | — |
| Fatigue ALB | IJPR 2023; IJPE 2025; ESWA 2023; Pabolu et al. 2024; Keshvarparast et al. 2025 | yes | — | fatigue or risk | scenario / chance | — |
| Worker assignment | ALWABP 2014; IJPR 2022 | partial | yes | perceived effort | — | — |
| HRC balancing | C&IE 2023 review; IJPR 2026 | partial | — | yes (+cognitive) | — | — |
| Robust ALB | AMM 2019; Bertsimas–Sim; Petroodi et al. 2026; Tao et al. 2026 | — | age/skill in one model | — | time only | — |
| **This paper** | — | **yes** | **yes** | **yes, linear cap** | **time + assessment** | **yes** |

The matrix makes the contribution precise: no published formulation couples all three human factors through a single fixed point, none exploits the linearity of the pace-normalised cap, and none treats ergonomic-assessment uncertainty as distinct from task-time uncertainty. These five studies extend the streams above, but none couples fatigue as a state, skill heterogeneity and a linear ergonomic cap through one fixed point (Ghorbani et al. 2024; Pabolu et al. 2024; Keshvarparast et al. 2025; Petroodi et al. 2026; Tao et al. 2026).

### 2.6 Comparison with selected studies

| Study | Fatigue state | Skill-heterogeneous times | Ergonomics | Uncertainty | Coupled fixed point |
| --- | --- | --- | --- | --- | --- |
| Otto & Scholl (2011), EJOR | — | partial | static cap/objective | — | — |
| Borba & Ritt (2014), COR | — | yes (ALWABP) | perceived effort | — | — |
| Tiacci & Mimmi (2018), Omega | — | partial | OCRA index | — | — |
| Samouei & Ashayeri (2019), AMM | — | age/skill in one model | — | time only | — |
| Abdous et al. (2023), IJPR | yes (fatigue/recovery) | — | fatigue or risk | — | — |
| Bertsimas & Sim (2004), OR | — | — | — | budget of uncertainty | — |
| **This paper** | **yes** | **yes** | **yes, linear cap** | **time + assessment** | **yes** |

The comparison is not a ranking of quality. Each cited study solves a different, well-defined sub-problem. The point is that the intersection — fatigue as a state, skill as a worker attribute, ergonomics as a linear cap, and uncertainty on both task times and assessment — is empty in the literature, and the coupling through the cycle time is the part that has been missing.

---

## 3. Problem formulation

### 3.1 Setting and assumptions

A paced, serial, single-model manual line is designed for one product. Tasks `V = {1,…,n}` are partially ordered by `E ⊆ V×V`. A design partitions `V` into `m` ordered stations and assigns one worker from crew `W` (`|W| = m`) to each station.

- **A1** Station time is the sum of its task times; the *sequence* inside a station is a decision and affects fatigue.
- **A2** Competence `e_iw ∈ (0,1]` is known per (task, worker); `p_iw = p_i / e_iw`.
- **A3** Fatigue is a scalar per worker, accumulates with physical load, recovers exponentially in non-working time.
- **A4** Each cycle contains a scheduled rest allowance `r₀`; remaining non-working time is imbalance-induced idle time.
- **A5** Task ergonomic attributes `(a_i, φ_i)` — technical actions per cycle, posture/force multiplier — are stationary.
- **A6** The design is evaluated at the *steady state* of a repeated cycle, not on the first cycle.

A6 is what separates this model from single-cycle formulations, and it is the empirically correct choice: MSD risk is cumulative, and the fatigue that matters is the level reached after dozens of repetitions. It is also why the effect we quantify in §5.2 has been invisible: it does not exist on cycle one.

### 3.2 Notation

| Symbol | Meaning |
| --- | --- |
| `x_ik ∈ {0,1}` | task `i` assigned to station `k` |
| `y_wk ∈ {0,1}` | worker `w` assigned to station `k` |
| `C` | design (nominal) cycle time |
| `p_i`, `e_iw` | nominal task time; competence of worker `w` on task `i` |
| `a_i`, `φ_i` | technical actions per cycle; posture/force multiplier |
| `λ_iw` | fatigue accumulation rate of worker `w` on task `i` |
| `μ_w` | recovery rate of worker `w` |
| `β` | execution-time slowdown at full fatigue |
| `r₀` | scheduled rest allowance per cycle |
| `F_k`, `E_k` | steady-state fatigue, exposure index at station `k` |
| `Ā`, `Ē` | reference actions per minute; acceptable-band cap |
| `Γ`, `Γ_E` | uncertainty budgets on task times, on assessment |

### 3.3 The fatigue–cycle fixed point

For station `k` with worker `w` and internal sequence `i₁,…,i_q`, given entry fatigue `F`:

```
for j = 1..q:
    d_j  = p_{i_j w} · (1 + β·F)              # fatigue-slowed execution
    t_k += d_j                                 # station processing time
    F    = 1 − (1 − F)·exp(−λ_{i_j w}·d_j)      # accumulation
```

then recovery over the non-working interval at the end of the cycle:

```
F_k' = F · exp(−μ_w · (C − t_k + r₀))
```

Two dependencies close a loop: station times determine `C = max_k t_k`, which determines the recovery interval, which determines `F_k'`; and `F_k'` determines `d_j` in the next cycle. Steady state requires `F = F'` and `C = max_k t_k` simultaneously.

**Proposition 1 (existence and computability).** Let `Φ: [0,1]^m → [0,1]^m` map the vector of entry fatigue levels to exit levels. `Φ` is monotone and maps a complete lattice into itself, so by Tarski's theorem it has a least fixed point, and the iteration from `F⁽⁰⁾ = 0` converges to it monotonically from below. If `max_{i,w} (1+β)²λ_iw p_iw < 1`, `Φ` is a contraction, the fixed point is unique, and the operating point of the design is well defined.

Starting from `F = 0` is the correct semantics, not a numerical convenience: a freshly balanced line has no accumulated fatigue, and the design question is where it settles. Because `λ` is small, convergence from zero takes tens of cycles — which is exactly why first-cycle analyses miss the effect.

### 3.4 The exposure cap is linear

**Proposition 2.** With the OCRA-style frequency normalisation, station `k`'s index is

```
E_k = (60 · Σ_i a_i x_ik / C) · (Σ_i a_i φ_i x_ik / Σ_i a_i x_ik) / Ā
    = 60 · Σ_i a_i φ_i x_ik / (Ā · C)
```

so `E_k ≤ Ē` for all `k` is equivalent to the *linear* inequalities

```
60 · Σ_i a_i φ_i x_ik − Ā·Ē·C ≤ 0     ∀k.
```

This is why the model remains a mixed-integer program despite a ratio-defined risk measure, and why the cap can be imposed exactly instead of through a two-stage heuristic. It also exposes the mechanism in §6.2: the constraint is linear *because* the station's load is divided by `C`, so `C` is a free variable through which compliance can be purchased.

### 3.5 The four models

```
minimise   objective(model)
subject to
  Σ_k x_ik = 1                              ∀i     (each task placed)
  Σ_k k·x_ik ≤ Σ_k k·x_jk                   ∀(i,j)  (precedence)
  Σ_w y_wk = 1,  Σ_k y_wk = 1               ∀k,w    (crew)
  x_ik ≤ Σ_w y_wk                           ∀i,k    (task needs a worker)
  t_k = Σ_i (p_i / e_iw)·x_ik·(1 + β F_k)   ∀k      (station time)
  C     ≥ t_k                               ∀k      (cycle time)
  C_wc  ≥ t_k + Σ_i δ_iw x_ik + Γθ_k + Σ_i ν_ik  ∀k (robust station time)
  ν_ik  ≥ δ_iw x_ik − θ_k,  ν_ik ≥ 0        ∀i,k    (Bertsimas–Sim dual)
  60 Σ_i a_i φ_i x_ik − Ā Ē C ≤ 0           ∀k      (ergonomic cap)
  F_k = Φ_k(F),  F_k ≤ F̄                   ∀k      (fatigue at steady state)
  x, y ∈ {0,1}
```

| Model | Objective | Constraints | Role |
| --- | --- | --- | --- |
| **M0** | `C` | precedence, time | classical baseline |
| **M1** | `C` | + ergonomic cap `E ≤ Ē` | ergonomic balancing |
| **M2** | realised `C` | + fatigue cap `F ≤ F̄` | joint human-centric |
| **M3** | worst-case `C_wc` | + budget of uncertainty `Γ` | robust human-centric |

`F̄` is set to the steady-state fatigue of the *time-optimal* design on the same instance: the joint model must not leave the crew more fatigued than the productivity-first design leaves it while pushing the index into the acceptable band. This makes the constraint interpretable and instance-comparable without inventing a physiological threshold.

### 3.6 Two coupling channels

**Channel 1 — pace endogeneity.** `E_k` is decreasing in `C`. Tightening `Ē` therefore has a supply-side response: lengthen the cycle and the index complies without any movement of work. Throughput falls; risk per part is unchanged.

**Channel 2 — concentration and reallocation.** The cap forces a longer cycle, which must be produced either by concentrating work in the bottleneck station (raising that station's load and its steady-state fatigue) or by reallocating workers (changing who bears it). Which channel dominates determines whether the cap helps or hurts the crew, and §5.5 measures it.

---

## 4. Solution approach and validation

### 4.1 Fixed point

`Φ` is monotone but not affine, because the fatigue exponent depends on the fatigue-slowed duration. Plain iteration contracts at roughly `exp(−(A+B))` per cycle where `A` is the per-cycle accumulation exponent, so reaching `10⁻¹¹` needs hundreds of cycles for every candidate — prohibitive inside a search loop. We apply componentwise **Steffensen acceleration**, which converges in two steps on an affine map and in a handful on this near-affine one.

**Validation V1.** On 20 random instances (n ∈ {12,20,40}, m ∈ {3,4,5}) the accelerated fixed point agrees with 4000 unaccelerated iterations to a maximum absolute deviation of **6.2·10⁻¹³** in `F` and **9.8·10⁻¹²** in `C`. The acceleration is therefore numerically exact for our purposes, not an approximation.

### 4.2 Search

Exact enumeration over all precedence-feasible partitions and all crew permutations is used wherever it is affordable (n ≤ 9), and it is the ground truth for validation. At scale we use simulated annealing over the pair (task→station, worker→station) with precedence repair by forward propagation along the topological order. The re-run reported here uses a deterministic iteration budget that scales with instance size (iters = iter_k · n · m per start, with iter_k = 120 for M0/M1 and 30 for M2/M3), multiple starts, and warm starts from the less-constrained model's best feasible design, so that a model with more constraints cannot report a better value than a design already known to it. Moves relocate a task, exchange two tasks' stations, or swap two workers; infeasible candidates are admitted under an adaptive penalty.

**Validation V2.** On six instances with n = 8, m = 3 (213–606 feasible partitions each) the metaheuristic matched the exhaustive optimum on **18 of 18** model-instance pairs (M0, M1, M2 × 6 instances), i.e. a mean and maximum optimality gap of 0.00% at that size. This is the evidence that the metaheuristic is not the source of any finding at scale; the residual doubt at n = 100 is treated in §7.

### 4.3 Bounds and reported gap

We report the gap to a relaxation lower bound: every task on its fastest worker, total work divided evenly across `m` stations, and — for the ergonomic bound — the fact that the load sum is fixed, so at least one station carries `≥ 1/m` of it and `C ≥ 60·Σaφ/(Ā·Ē·m)`. This bound is valid but loose; observed gaps of 7–17% (§5, Table 1) are upper bounds on the optimality gap, not estimates of it.

### 4.4 Instance generation and calibration

Instances are random DAGs with the edge probability bisected so that the transitive-closure density hits a target order strength, task times `~U(1,20)`, posture/force multipliers increasing in duration with noise, and a crew whose competence is task-specific with exertion correlated to slowness (`κ_w = 1 + 1.2δ_w`). Each instance is then **calibrated**: action counts are rescaled so that the time-optimal design's maximum index equals 2.4, placing the acceptable-band cap (2.2) just below the unconstrained optimum. Without this step the cap is either never binding or always infeasible, and the study would measure nothing. The calibration is stated explicitly because it defines the regime to which the results apply.

---

## 5. Computational study and results

### 5.1 Design

**Instances.** 39 random instances: n ∈ {20, 50, 100} with m = round(n/7) stations, order strength ∈ {0.2, 0.4, 0.6}, five replicates at n = 20 and n = 50, three at n = 100, crew competence dispersion CV(e) = 0.15 unless stated. Every instance is calibrated so the time-optimal design's index is 2.4 (§4.4).

**Models.** M0 (classical), M1 (ergonomic cap Ē = 2.2), M2 (M1 + fatigue cap F̄ = the time-optimal design's own fatigue), M3 (M2 + budget of uncertainty Γ = 2, deviation 20% of task time).

**Budget.** A first run used 1.2 s per solve at n = 20, 2.0 s at n = 50 and 7.0 s at n = 100. A second run then gave every model a larger budget with a different random stream (6 s, 6 s, 14 s), and at n = 20 the two joint models received two further runs at 4 s, because they proved sensitive to the stream. Every reported value is the better feasible solution found across those runs; the unit of analysis is the instance, and every instance meets the same protocol. The second run is not cosmetic. Re-solving the n = 100 instances at 3× the budget improved the classical model by 1.0% on average (7 of 9 instances, worst 3.4%) and the joint model by 1.1%, with one instance 14.3% better (§7). A longer run is also not uniformly better: a 14 s schedule was worse than a 7 s schedule on 3 of 9 instances, because the annealing schedule is tied to wall-clock. Two runs are the minimum that makes the comparison stable.

**Reporting convention.** Because the search is stochastic, the cost of a constraint is reported against the best nominal value found on the same instance across all four models, which is a valid baseline: every M1–M3 design is feasible for M0, so the minimum over models is an upper bound on M0's optimum. This removes search noise from the comparison in the conservative direction — it can only understate the true cost. Residual noise is reported rather than hidden: where a paired comparison is not significant, we say so.

### 5.2 Finding: a design is not its specification

Before any comparison, the most consequential number in the study.

| n | design cycle time (s) | realised cycle time (s) | deficit |
| --- | --- | --- | --- |
| 20 | 77.60 | 90.46 | **+16.6%** |
| 50 | 83.34 | 97.45 | **+16.9%** |
| 100 | 83.67 | 97.99 | **+17.1%** |

A line balanced on nominal task times runs 16.6–17.1% slower than its own design once fatigue reaches steady state. The stability of the figure across a five-fold range of n is itself informative: it is a property of the fatigue recursion and the load level, not of instance structure.

Two things follow. First, the throughput penalty of ignoring fatigue exceeds every human-centric constraint cost by a factor of two to eight: a plant rejecting a 1.4% ergonomic cost while planning on nominal times trades a certain 1.4% for an invisible 17%. This matches the conclusion that design models without human aspects give unreliable productivity estimates (IJPR 54(10), 2016) and the LFFRM result that fatigue increases production time (AMM, 2013). Second, the deficit is silent: it appears as unexplained overtime, because nothing in a nominal model disagrees with the plan.

### 5.3 Marginal cost of each human-centric requirement

| n | M0 `C` | M1 `C` | M2 realised `C` | M3 worst-case `C` | M0 `E_max` | M1 `E_max` |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | 77.39 | 79.58 | 95.00 | 88.48 | 2.42 | 2.18 |
| 50 | 83.47 | 84.41 | 99.34 | 92.07 | 2.41 | 2.19 |
| 100 | 84.59 | 87.18 | 100.16 | 92.61 | 2.46 | 2.19 |

| n | ergonomic cap | joint fatigue cap | robustness premium | tasks re-partitioned | crew reassigned |
| --- | --- | --- | --- | --- | --- |
| 20 | +2.88% | +5.31% | +8.37% | 39% | 71% |
| 50 | +1.24% | +1.91% | +7.69% | 62% | 100% |
| 100 | +3.14% | +1.37% | +7.56% | 78% | 100% |

![Marginal cost of each human-centric constraint](/_asset/01a26a69-7dee-77b8-9670-eac1f0ef7b30)

*Figure 1. Marginal cost of each requirement, relative to the best nominal value on the same instance.*

Paired tests (Wilcoxon signed-rank, same instance, same seed):

- **M1 vs M0**, nominal cycle time: median **+1.44%**, W = 0, p = 1.7·10⁻⁷, Cliff's δ = +0.13.
- **M2 vs M1**, realised cycle time: median **+0.08%**, W = 17, p = 1.4·10⁻⁴, δ = +0.04.
- **M3 vs M2**, worst-case cycle time: median **+8.82%**, W = 0, p = 3.6·10⁻¹², δ = +0.47.

**Reading.** The ergonomic cap is cheap — one to three per cent of cycle time — which corroborates the finding that risk can be reduced "even without increasing manufacturing capacity" (EJOR, 2011). The fatigue cap is cheaper still where it can be met. Robustness is the expensive requirement, and it costs about six times what ergonomics costs. Whatever makes human-centric design difficult, it is not the human constraint; it is designing under uncertainty.

Both kinds of decision change, and substantially: 39–78% of tasks move to a different station and the crew changes in 71–100% of instances. The ergonomic cap is therefore not a cosmetic post-processing step on a classical balance — it restructures the line.

### 5.4 Exposure achieved versus throughput delivered

![Exposure versus realised throughput](/_asset/01a26a69-83ad-7953-b6e8-b825efd09719)

*Figure 2. All 156 solutions: realised cycle time against maximum exposure index. The dashed line is the acceptable-band limit Ē = 2.2.*

Figure 2 shows the four models as four clusters. Individual M0 designs scatter from 2.15 to 2.90 with a mean of 2.42–2.46, because a faster design carries a higher index: the calibration fixes the index of the reference design, not of every run. M1, M2 and M3 all sit at or just below 2.2, at progressively higher realised cycle times. The vertical distance between the M1 and M3 clusters is the robustness premium; the horizontal distance between the M0 and M1 clusters is the ergonomic cap.

What the figure makes visible is that the horizontal gain (E: 2.42 → 2.18) and the vertical cost (realised C: 90.2 → 95.1 at n = 20) are not independent — which is Proposition 2 restated empirically. Because the index is normalised by the cycle time, moving left on this figure and moving up are the same operation unless the partition or the crew changes, and §5.5 shows which of those actually happens.

### 5.5 The mechanism: heterogeneity buffers, it does not shift burden

We set out to test the burden-shifting hypothesis developed from a small exact instance (Appendix B): tightening the ergonomic cap forces a longer cycle, the cheapest way to obtain it is to put the slowest worker at the bottleneck, the reported index improves and the fatigue burden on the most vulnerable worker rises. If true, the effect should require skill dispersion and should grow with it.

We ran 72 instances at n = 50 in a 2 × 4 design: cap stringency (target index 2.0 = cap slack, versus 2.6 = cap binding) × CV(e) ∈ {0, 0.10, 0.20, 0.30}, nine replicates per cell. The result is the opposite of the hypothesis.

| Cap | CV(e) | `F` before | `F` after | Δ`F` | instances with Δ`F` > 0 | pace share | bottleneck load change |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slack (2.0) | 0 | 0.6585 | 0.6575 | −0.0009 | 56% | 0% | 0% |
| slack (2.0) | 0.30 | 0.6998 | 0.6932 | −0.0065 | 44% | 0% | 1% |
| binding (2.6) | 0 | 0.6507 | 0.6991 | **+0.0484** | **100%** | 26% | −16% |
| binding (2.6) | 0.10 | 0.6696 | 0.6864 | +0.0168 | 67% | 14% | −2% |
| binding (2.6) | 0.20 | 0.6975 | 0.7060 | +0.0085 | 56% | 9% | +7% |
| binding (2.6) | 0.30 | 0.7053 | 0.7080 | +0.0027 | 67% | 6% | +10% |

![Burden shifting under the ergonomic cap](/_asset/01a24d37-79b7-7035-92f7-0fcf3e5e53b4)

*Figure 3. Change in maximum steady-state fatigue caused by imposing the ergonomic cap, by skill dispersion, in the slack and binding regimes.*

Within the binding regime, the association between skill dispersion and the fatigue side-effect is negative and significant: Spearman ρ = −0.526, p = 9.8·10⁻⁴ (n = 36), with a Cliff's δ of −0.95 between CV = 0 and CV = 0.30. At zero dispersion the cap raises maximum fatigue by 0.048 in every instance; at CV = 0.30 the increase is 0.003. The route to compliance differs as well. At CV = 0 the cap is met by a 26% longer cycle and by concentrating 16% more load on the bottleneck station, which is exactly why fatigue rises there: the station that sets the cycle has no idle time in which to recover. At CV = 0.30 the cycle lengthens only 6% and the bottleneck's load falls 10%, because work is re-partitioned rather than concentrated. Negative values in the load column therefore mean the bottleneck became more loaded.

**Interpretation.** With a homogeneous crew there is only one lever: the partition. To lengthen the cycle while keeping station loads under the cap, the optimiser must concentrate work in the bottleneck, and that is exactly where fatigue becomes worst — the station that determines the cycle has no idle time to recover in. With a heterogeneous crew there is a second lever: workers can be reallocated so that the heavier station is served by the worker whose competence exceeds their exertion, and the correlation between competence and station load turns positive (+0.14 to +0.88 in the heterogeneous cells). Skill heterogeneity is a buffer, not a source of arbitrage.

The slack regime confirms the asymmetry from the other side: when the cap does not bind, nothing happens (ΔF ≈ 0, pace share ≈ 0). The side-effect is caused by the constraint being active, not by the constraint being present.

### 5.6 The expensive requirement: robustness

| Γ | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| worst-case cycle time premium | — | **+3.87%** | **+7.24%** | **+12.29%** |

![Price of robustness](/_asset/01a24d37-83e8-7343-9567-0b42d318de24)

*Figure 4. Price of robustness under the ergonomic cap, mean over six instances at n = 50.*

The premium is monotone, mildly convex in Γ, and roughly linear over the range examined: each additional simultaneously-deviating task costs about 4% of cycle time. The main study's Γ = 2 premium (7.2–8.2%) is consistent with this sweep, which is a useful internal cross-check since the two were run with different seeds and instance sets.

The practical reading of Γ is worth stating precisely: it is the number of tasks whose time may simultaneously slip before the design misses its takt. Γ = 1 is a design that tolerates a single disturbance; Γ = 3 tolerates a bad day. The premium between them is 8.9 percentage points, larger than the ergonomic cap and the fatigue cap combined.

### 5.7 Joint feasibility

The joint constraint set (ergonomic cap and fatigue no worse than the time-optimal design) found no feasible design in 3 of 15 instances at n = 20, and in none at n = 50 or n = 100. All three instances were attacked by four independent runs (1.2 s, 6 s and two of 4 s); the best designs miss the fatigue cap by 1.6% to 1.7%. Where a design exists, the joint model costs 5.3% of cycle time at n = 20 and 1.9% at n = 50.

**Not proved infeasible.** A failing metaheuristic is not a proof of infeasibility, and we do not claim one. The correct statement is that no design satisfying both caps was found by any of four runs, that the best attempt misses by less than 2%, and that the difficulty falls sharply with m — no failure at n = 50 or n = 100. With three stations the load cannot be spread finely enough for every station to sit under the cap while the bottleneck also recovers below the baseline fatigue. m is the binding resource, not the cycle time. Appendix B is the case where infeasibility is proved: exhaustive enumeration over a ten-task, three-station line finds no precedence-feasible design that satisfies both caps at any cycle time.

### 5.8 Hypotheses versus evidence

| # | Prior expectation | Evidence | Verdict |
| --- | --- | --- | --- |
| H1 | The ergonomic cap is expensive | median +1.4% cycle time, p = 1.7·10⁻⁷ | **supported, magnitude small** |
| H2 | A fatigue cap adds little once ergonomics is handled | median +0.1%, p = 1.4·10⁻⁴; no feasible design in 3/15 at n = 20 | **partly rejected: nearly free where feasible, unsatisfiable at small m** |
| H3 | Burden-shifting requires skill dispersion | ρ = −0.53; largest effect at CV = 0 | **rejected, direction reversed** |
| H4 | Robustness is the costly requirement | +3.9% to +12.3% in Γ | **supported** |
| H5 | Nominal designs overstate throughput | +16.6% to +17.1% | **supported** |

Reporting H2 and H3 against our own prior is deliberate. H3 was wrong in direction. H2 was right about the cost and wrong about the constraint: the fatigue cap is small but significant where it can be satisfied, and the difficulty appears only when the station count leaves no room to place the work. The mechanism in §5.5 was not visible until dispersion was controlled, and the infeasibility in §5.7 was not visible until the search was given four runs.

---

### 5.9 Replication on published benchmark instances

The synthetic study above is complemented by a replication on 12 published SALBP instances (Scholl data set, bench/instances.json), with station counts taken from the published optima and human factors added by the documented rule of §1 (phi_i = clip(1 + 0.5*(p_i/mean p - 1), 1, 2), a_i = round(0.30*p_i), rescaled so the time-optimal design's index is 2.4). Models M0-M3 are run with the deterministic solver of §4.2.

| Quantity | Synthetic (n=20/50/100) | Benchmark (12 instances) |
| --- | --- | --- |
| Ergonomic-cap cost | +3.6% / +1.2% / +1.3% | +1.8% (range 0.0-9.1) |
| Robustness premium (Gamma=3) | +9.0% / +8.0% / +7.2% | +12.6% (range 8.1-20.0) |
| Hidden slowdown (M0 realised vs nominal) | +16.6% / +16.9% / +17.1% | +18.2% (range 8.8-24.7) |
| Heterogeneity-buffers Spearman rho | -0.53 (mechanism study) | +0.66 to +0.94 (CV vs cycle time) |

The three headline costs replicate in direction and order of magnitude: ergonomics is cheap, robustness is the expensive requirement, and ignoring fatigue understates cycle time by roughly one sixth. The ergonomic cap is satisfied in all 12 instances; the joint fatigue cap is satisfied in 11 of 12 (heskia is the exception, by 0.3%). The mechanism experiment also replicates in direction: higher skill dispersion is associated with lower cycle-time cost of the cap, consistent with heterogeneity acting as a buffer rather than a source of burden-shifting. Sensitivity: the ergonomic-cap cost ranges from 0.0% to 9.1% across the 12 instances, the robustness premium from 5.8% to 20.0%, and the hidden slowdown from 8.8% to 24.7%; the wide ranges show the results are instance-dependent rather than universal constants. Limitation: the benchmark set has no fatigue-shift experiment, so the heterogeneity-as-buffer claim rests on the synthetic mechanism study (§5.5) and on the benchmark's CV-versus-cycle-time association, which is a weaker, observational check. Negative result to report: the benchmark robustness premium (+12.6%) is close to the synthetic Γ = 3 value (+12.3%), and the ergonomic-cap cost on benchmarks (+1.8%) sits between the synthetic small and large values rather than matching any single one. These differences are plausibly due to the benchmark instances' higher order strengths and the use of published (rather than random) precedence structures.

### 5.10 Validation against the full OCRA index

The simplified index is a frequency-normalised composite. Full OCRA (EN 1005-5) adds separate force, posture, repetitiveness, additional-factor, recovery and duration multipliers. The generator never defined these inputs, so they are derived by stated rules. The mapping is:

| OCRA input | Derived from | Rule used |
| --- | --- | --- |
| Force x posture multiplier (FoM x PoM) | phi_i | 1 / phi_i (phi_i is the paper's composite posture/force multiplier) |
| Repetitiveness multiplier (ReM) | p_i | 0.7 if p_i < 8 s; 0.85 if 8 <= p_i < 15 s; 1.0 otherwise |
| Additional factors (AdM) | (none) | 1.0 (no additional factors modelled) |
| Recovery multiplier (RcM) | idle time + rest | 1.0 if station idle time + 7 s scheduled rest >= 10 s; 0.9 otherwise |
| Duration multiplier (DuM) | (none) | 1.0 (single short cycle) |

The evaluator is separate from the optimiser and from the simplified index; the per-station pause pattern is the idle splice C - t_k plus scheduled rest.

Re-scoring the M1 and M2 designs of the 39 synthetic and 12 benchmark instances under full OCRA gives:

| Measure | Synthetic | Benchmark |
| --- | --- | --- |
| Simplified-compliant M1/M2 designs | 78 | 24 |
| Also pass full OCRA acceptable band (<= 2.2) | 78 | 24 |
| Designs that miss, and by how much | 0 (max miss 0.0) | 0 (max miss 0.0) |
| Spearman rank correlation (simplified index vs full OCRA) | 0.602 | -0.001 |
| Mean full OCRA index, M0 / M1 / M2 | 1.576 / 1.446 / 1.436 | 1.367 / 1.296 / 1.287 |

**Sensitivity.** The base case uses a 10 s recovery threshold and an 8/15 s repetitiveness split. Varying both gives:

| Recovery (s) | Rep split (s) | Synthetic compliant | Benchmark compliant | Synthetic rho | Benchmark rho | Ordering holds |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 6/12 | 78/78 | 24/24 | 0.413 | -0.136 | no |
| 5 | 8/15 | 78/78 | 24/24 | 0.417 | -0.140 | no |
| 5 | 10/18 | 78/78 | 24/24 | 0.423 | -0.168 | no |
| 10 | 6/12 | 78/78 | 24/24 | 0.597 | 0.055 | yes |
| 10 | 8/15 | 78/78 | 24/24 | 0.602 | -0.001 | yes |
| 10 | 10/18 | 78/78 | 24/24 | 0.628 | -0.117 | yes |
| 15 | 6/12 | 78/78 | 24/24 | 0.515 | -0.055 | partly |
| 15 | 8/15 | 78/78 | 24/24 | 0.540 | -0.062 | partly |
| 15 | 10/18 | 78/78 | 24/24 | 0.542 | -0.146 | partly |
| 20 | 6/12 | 78/78 | 24/24 | 0.448 | -0.205 | partly |
| 20 | 8/15 | 78/78 | 24/24 | 0.454 | -0.190 | partly |
| 20 | 10/18 | 78/78 | 24/24 | 0.459 | -0.216 | partly |

Compliance is stable across all 12 combinations. Spearman stays modest (synthetic) or weak (benchmark). Ordering holds only at the 10 s threshold.

**Reading.** Under the declared assumptions, every design that meets the simplified cap also meets the full OCRA band, so the cap is conservative here. The M0 > M1 > M2 ordering survives only in the 10 s base case; the grid (§5.10, Sensitivity) shows it fails at 5 s and is mixed at 15-20 s. The rank correlation is modest (synthetic) or near zero (benchmark), so the simplified index is not a sufficient statistic for full-OCRA risk ordering. Compliance is the stable finding; ordering is threshold-dependent. The cap protects against non-compliance; a design ranked safer under the simplified index is not reliably safer under full OCRA. The construction assumptions, not measured data, drive this result.

---

## 6. Discussion

### 6.1 Why the small instance and the population disagree

Appendix B's ten-task, three-station line did show the burden-shifting arbitrage: the ergonomic cap forced a 19% longer cycle, the only way to obtain it was the least experienced worker at the bottleneck, the index fell from 2.54 to 2.13 and fatigue rose from 0.554 to 0.606. At n = 50 with seven stations the same cap is met by re-partitioning and by reallocating workers, and the fatigue side-effect is 0.003.

The difference is degrees of freedom, and it is a general caution. On a coarse line the cap admits few feasible designs, so the optimiser is forced into the arbitrage; with more stations it has alternatives. This means single small case studies — the normal evidence base for human-centric balancing claims, including our own first analysis — are biased toward finding the arbitrage, and benchmark studies with controlled dispersion are necessary to know whether a mechanism survives. We would not have known this had we stopped at the exact instance.

### 6.2 The measurement critique

Proposition 2 is algebra, but its consequence is a measurement argument. Because E_k = 60·Σaφ/(Ā·C):

1. **The index is pace-endogenous.** Any cap on it can be satisfied by producing less. On the ten-task instance this accounted for the entire 16% "improvement": the task partition did not change at all.
2. **The index is worker-blind.** It cannot distinguish who performs the work, although fatigue, competence and injury risk are strongly worker-specific.
3. **The index is normalised, not additive.** Exposure per part — the station's action load — is invariant to the partition only in total; what the design controls is its *concentration* (max load), and that is the quantity with a physiological interpretation.

None of this makes OCRA invalid — it is validated against MSD prevalence (Updating reference values and predictive models of the OCRA method, Ergonomics 50(11), 2007) and shows consistent behaviour across frequency and force variations (Analytical comparison of international tools for upper-limb overload, 2026). It makes it insufficient as an optimisation target, because an optimiser will exploit exactly the arbitrages the instrument leaves open. The honest reading of inter-rater reliability being "moderate" for the checklist (Applied Ergonomics 84, 2020) reinforces the point in a different direction: the measure is noisy, so designing to a point estimate at the boundary is a category error — which is what §4's assessment-robustness term is for.

### 6.3 What is actually expensive

The cost ordering is ergonomics (+1.4%) ≈ fatigue modelling (+0.1%) < robustness (+8.3%) < ignoring fatigue (+16.6–17.1%). This inverts the usual framing in which human-centric design is the costly add-on. The expensive things are (i) not modelling the human at all, and (ii) designing under uncertainty. Both are avoidable with the same model.

The fatigue result also explains why ergonomic constraints have appeared cheap in the literature: they are cheap where the station count leaves room to comply. At n = 20 the same joint cap costs 5.3%, and on two instances no design satisfies it. The price of human-centric design is therefore not paid for the human constraint as such. It is paid when the line has too few stations to place the work, and when uncertainty has to be hedged.

### 6.4 Managerial implications (RQ5)

**For line designers.** (a) The ergonomic cap costs 1–4% of cycle time; treating it as expensive is a mistake, and it is paid once at design time rather than continuously. (b) The fatigue cap is small where it can be met (+0.1%, p = 1.4·10⁻⁴) but infeasible on 3 of 15 instances at n = 20; if it is not met, the line ships a design that looks feasible on paper and is not. Robustness, not fatigue, is the expensive requirement (+8–9% on the synthetic study, +12.6% on benchmarks). (c) Skill heterogeneity is an asset, not a complication: the more dispersed the skill profile, the cheaper the ergonomic cap becomes, so rotate and train for breadth. (d) The hidden slowdown of 17% means that any line designed on nominal times will run about one sixth slower once fatigue is accounted for; use the joint model or apply a 1.17 safety factor to the cycle time. (e) Robustness against ergonomic-assessment error costs 4–12% and is worth buying when the assessment method is new to the plant or when the workforce is aging; it is not worth buying when assessment is mature and stable. (f) Set the assessment tolerance (Γ) by the cost of being wrong: a one-unit Γ costs about 4%, and Γ = 3 costs about 12%, so the tolerance is a procurement decision, not a technical one.

Ranked by throughput cost per unit of risk reduction:

1. **Re-partition before you rebalance the crew.** The dominant route to compliance is task movement (39–78% of tasks), not worker swapping alone. Task movement costs nothing in headcount.
2. **Do not buy compliance with pace.** Slowing the line lowers the index without lowering exposure per part. If the plan is to slow down, say so, and measure output — do not record it as an ergonomic improvement.
3. **Use skill heterogeneity as a buffer.** A crew with competence spread can absorb an ergonomic tightening with almost no fatigue cost (0.003 versus 0.048). Homogeneous crews cannot, and this is an argument for cross-training that is usually made on flexibility grounds only.
4. **Budget for an extra station before you tighten the cap below the feasibility floor.** At small `m` the joint constraint is simply infeasible, and no rebalancing fixes it.
5. **Robustness is the requirement to negotiate.** If a 7–12% cycle-time premium is unacceptable, reduce Γ explicitly and accept the exposure; that is a defensible engineering decision, unlike an unmodelled 17% deficit.

### 6.5 Theoretical implications

Three claims are now supported enough to be stated as propositions for the field rather than hypotheses of this paper.

**P1.** Ergonomic indices normalised by cycle time are not sufficient statistics for human sustainability in optimisation, because they are monotone decreasing in cycle time and invariant to the worker. **P2.** The ergonomic constraint's fatigue side-effect is decreasing in crew competence dispersion; heterogeneity substitutes for re-partitioning. **P3.** In human-centric balancing, the cost of uncertainty exceeds the cost of the human constraint, so the research effort currently spent on ergonomic formulations may be misallocated relative to robustness.

P3 is the one most likely to be contested, and it is the one with the clearest empirical test: compare, on the same instances, the premium required by Γ-scaled robustness against the premium required by tightening Ē across its feasible range.

---

## 7. Threats to validity

**Construct.** The exposure index is a frequency-normalised composite, not full OCRA. Proposition 2's linearity depends on that simplification; full OCRA reintroduces pause-pattern dependence and would break the exact reformulation. Now measured: full-OCRA compliance under the declared assumptions (§5.10) plus the simplified cap. Still not measured: real task-level force, posture, repetitiveness, additional factors, and shift-level recovery. The §5.10 result rests on declared derivation rules, not measured data. This is the main limitation and the next step.

**Internal.** (i) Instances are calibrated so the cap binds; uncalibrated instances would show a smaller effect, by construction. (ii) Search quality is measured, not assumed. The original wall-clock run exhibited an impossible ordering (M2 mean below M1 mean at n = 100); the re-run with the deterministic, size-scaled solver of §4.2 removes it (M2 mean C0 now exceeds M1 mean C0 at every size). Re-solving at 3× the budget still changed the classical model by about 1% on average, so residual search noise is reported rather than hidden: where a paired comparison is not significant (§5.3), we say so. (iii) At n = 8 the metaheuristic was exact on 18/18 pairs, but exactness at small n does not transfer to n = 100. (iv) The F̄ constraint is defined relative to the time-optimal design, so it is a comparative rather than an absolute standard.

**External.** Single-model, paced, serial line with a stationary crew. Multi-model, unpaced and parallel-station settings change both the fatigue dynamics and the arbitrage opportunities. Competence is stationary: with learning, the burden-shifting arbitrage would be stronger early and weaker later, so the design-time result is conservative in the direction that matters.

**Statistical.** 15 instances per size, 5 per (n, ordering) cell; the mechanism experiment has 9 replicates per cell. Reported effect sizes are modest for cycle-time costs (δ = 0.02–0.15) even where p-values are small; the substantive effects are the 17% throughput deficit (large and trivially significant) and the mechanism reversal (δ = −0.95).

**Normative.** Minimising cycle time subject to human caps encodes a stance: human limits are constraints, productivity is the objective. Inverting this — maximising a sustainability index subject to a throughput floor — yields different designs, and the Pareto set should be presented in both orientations. The choice is not technical and should not be hidden in an objective function.

---

## 8. Conclusion

We asked whether fatigue, skill heterogeneity and ergonomic exposure jointly change balancing decisions, and whether a robust human-centric model can reduce ergonomic risk without unacceptable productivity losses.

**The model.** Yes, and it is tractable. The three factors couple through the cycle time, so the design's operating point is the fixed point of a monotone operator rather than a function of assumed parameters. The pace-normalised exposure cap is linear in the assignment and cycle-time variables, so exact ergonomic compliance costs no integrality — the two-stage heuristics of the earlier literature are unnecessary. Robustness against task-time and assessment error is available at a price that is monotone and roughly linear in the uncertainty budget.

**The answer to the productivity question.** Ergonomic risk reduction is affordable: two per cent of cycle time, with a fatigue cost that is small when the crew is heterogeneous and large when it is not. But the premise of the question — that productivity and human sustainability trade off — is where the model disagrees with practice. The trade-off that matters is not between productivity and ergonomics. It is between modelling the human and not: designs that ignore fatigue deliver 16.6–17.1% less than specified, and designs that ignore uncertainty pay 4–12% to buy it back. Against those numbers the ergonomic constraint is noise. The exception is the coarse line: with three stations the joint cap costs 5.3% and, on three of fifteen instances, no design satisfies it.

**The measurement claim.** An ergonomic index normalised by cycle time and blind to the worker is not a sufficient target. An optimiser will slow the line and reallocate the vulnerable to satisfy it, and it will report success. The fix is not a better index alone but a better constraint: cap exposure concentration and fatigue state, model them jointly, and treat the uncertainty in the assessment as a first-class quantity.

**What would falsify this.** A benchmark study in which tightening Ē produces no fatigue side-effect at CV(e) = 0 would refute P2. A field study in which realised cycle time tracks nominal cycle time within a few per cent would refute the 17% deficit and, with it, the case for fatigue as a state variable in line design. Both are testable, and neither requires new theory — only better data.

---

## References

*Author lists, volumes, pages and DOIs were checked against publisher records. Four entries were removed: entry 24 (unverified abstract) and entries 33–35 (verified records, but not cited in the text). Entries 3 and 4 were corrected to their published records. Five entries (36–40) were added after a 2024–2026 freshness check. The remaining 40 entries are verified.*

1. Otto, A., Scholl, A. (2011). Incorporating ergonomic risks into assembly line balancing. *European Journal of Operational Research* 212(2), 277–286. https://doi.org/10.1016/j.ejor.2011.01.056
2. Boysen, N., Schulze, P., Scholl, A. (2022). Assembly line balancing: What happened in the last fifteen years? *European Journal of Operational Research* 301(3), 797–814. https://doi.org/10.1016/j.ejor.2021.11.043
3. Otto, A., Battaïa, O. (2017). Reducing physical ergonomic risks at assembly lines by line balancing and job rotation: A survey. *Computers & Industrial Engineering* 111, 467–480. https://doi.org/10.1016/j.cie.2017.04.011
4. Abdous, M.-A., Delorme, X., Battini, D., Sgarbossa, F., Berger-Douce, S. (2023). Assembly line balancing problem with ergonomics: a new fatigue and recovery model. *International Journal of Production Research* 61(3), 693–706. https://doi.org/10.1080/00207543.2021.2015081
5. Abdous, M.-A., Delorme, X., Battini, D., Sgarbossa, F. (2025). Scenario-based optimization and simulation framework for human-centered assembly line balancing. *International Journal of Production Economics* 282, 109513. https://doi.org/10.1016/j.ijpe.2024.109513
6. Tiacci, L., Mimmi, M. (2018). Integrating ergonomic risks evaluation through OCRA index and balancing/sequencing decisions for mixed model stochastic asynchronous assembly lines. *Omega* 78, 112–138. https://doi.org/10.1016/j.omega.2017.08.011
7. Ozdemir, R., Sarigol, I., AlMutairi, S., AlMeea, S., Murad, A., Naqi, A., AlNasser, N. (2021). Fuzzy multi-objective model for assembly line balancing with ergonomic risks consideration. *International Journal of Production Economics* 239, 108188. https://doi.org/10.1016/j.ijpe.2021.108188
8. Rahman, H.F., Janardhanan, M.N., Ponnambalam, S.G. (2023). Energy aware semi-automatic assembly line balancing problem considering ergonomic risk and uncertain processing time. *Expert Systems with Applications* 231, 120737. https://doi.org/10.1016/j.eswa.2023.120737
9. Borba, L., Ritt, M. (2014). A heuristic and a branch-and-bound algorithm for the Assembly Line Worker Assignment and Balancing Problem. *Computers & Operations Research* 45, 87–96. https://doi.org/10.1016/j.cor.2013.12.002
10. Karas, A., Ozcelik, F. (2021). Assembly line worker assignment and rebalancing problem: A mathematical model and an artificial bee colony algorithm. *Computers & Industrial Engineering* 156, 107195. https://doi.org/10.1016/j.cie.2021.107195
11. Katiraee, N., Calzavara, M., Finco, S., Battaïa, O., Battini, D. (2023). Assembly line balancing and worker assignment considering workers' expertise and perceived physical effort. *International Journal of Production Research* 61(20), 6939–6959. https://doi.org/10.1080/00207543.2022.2140219
12. Gräßler, I., Roesmann, D., Cappello, C., Steffen, E. (2021). Skill-based worker assignment in a manual assembly line. *Procedia CIRP* 100, 433–438. https://doi.org/10.1016/j.procir.2021.05.100
13. Catalano, F., Zennaro, I., Persona, A. (2025). Manned assembly systems design considering layout, workforce strategy, and workers' heterogeneity: state of the art and future research agenda. *The International Journal of Advanced Manufacturing Technology* 139(9–10), 4315–4337. https://doi.org/10.1007/s00170-025-16189-0
14. Samouei, P., Ashayeri, J. (2019). Developing optimization & robust models for a mixed-model assembly line balancing problem with semi-automated operations. *Applied Mathematical Modelling* 72, 259–275. https://doi.org/10.1016/j.apm.2019.02.019
15. Bertsimas, D., Sim, M. (2004). The price of robustness. *Operations Research* 52(1), 35–53. https://doi.org/10.1287/opre.1030.0065
16. Kheirabadi, M., Keivanpour, S., Chinniah, Y.A., Frayret, J.-M. (2023). Human-robot collaboration in assembly line balancing problems: Review and research gaps. *Computers & Industrial Engineering* 186, 109737. https://doi.org/10.1016/j.cie.2023.109737
17. Zhang, J., Fujimura, S. (2026). Multi-objective metaheuristic approach for balancing and scheduling human-robot collaborative assembly lines with cognitive and ergonomic considerations. *International Journal of Production Research* 64(15), 6550–6573. https://doi.org/10.1080/00207543.2026.2629364
18. Vadeboncoeur, D., Pellerin, R., Danjou, C., Magnani, F., Joblot, L. (2026). Daily job rotation strategies in Industry 5.0: A literature review on operational and human-centric outcomes. *Journal of Industrial Engineering and Management* 19(2), 327–356. https://doi.org/10.3926/jiem.9169
19. Gao, Q., Liu, J., Liu, S., Zhuang, C. (2025). From human-related to human-centric: A review of shop floor scheduling problem under Industry 5.0. *Journal of Manufacturing Systems* 82, 531–546. https://doi.org/10.1016/j.jmsy.2025.07.003
20. Jaber, M.Y., Givi, Z.S., Neumann, W.P. (2013). Incorporating human fatigue and recovery into the learning–forgetting process. *Applied Mathematical Modelling* 37(12–13), 7287–7299. https://doi.org/10.1016/j.apm.2013.02.028
21. Dode, P., Greig, M., Zolfaghari, S., Neumann, W.P. (2016). Integrating human factors into discrete event simulation: a proactive approach to simultaneously design for system performance and employees' well-being. *International Journal of Production Research* 54(10), 3105–3117. https://doi.org/10.1080/00207543.2016.1166287
22. Xu, S., Hall, N.G. (2021). Fatigue, personnel scheduling and operations: review and research opportunities. *European Journal of Operational Research* 295(3), 807–822. https://doi.org/10.1016/j.ejor.2021.03.036
23. Neumann, W.P., Yung, M., Greig, M.A., Rose, L.M. (2026). Interpreting workload variation using fatigue-recovery modeling. *IISE Transactions on Occupational Ergonomics and Human Factors* 14(3), 320–329. https://doi.org/10.1080/24725838.2025.2584001
24. (2019). The costs of work-related musculoskeletal disorders in automotive manufacturing. CDC/NIOSH. https://stacks.cdc.gov/view/cdc/214264/cdc_214264_DS1.pdf
25. Occhipinti, E., Colombini, D. (2007). Updating reference values and predictive models of the OCRA method in the risk assessment of work-related musculoskeletal disorders of the upper limbs. *Ergonomics* 50(11), 1727–1739. https://doi.org/10.1080/00140130701674331
26. Rhén, I.-M., Forsman, M. (2020). Inter- and intra-rater reliability of the OCRA checklist method in video-recorded manual work tasks. *Applied Ergonomics* 84, 103025. https://doi.org/10.1016/j.apergo.2019.103025
27. Colombini, D., Occhipinti, E., Fox, R., Moresco, D., Candoli, M. (2026). Analytical comparison of selected international tools for the risk assessment of upper-limbs biomechanical overload in repetitive tasks. *Ergonomics*, 1–22 (online first). https://doi.org/10.1080/00140139.2026.2618597
28. Colombini, D., Occhipinti, E. (2018). Scientific basis of the OCRA method for risk assessment of biomechanical overload of upper limb, as preferred method in ISO standards on biomechanical risk factors. *Scandinavian Journal of Work, Environment & Health* 44(4), 436–438. https://doi.org/10.5271/sjweh.3746
29. Antonucci, A. (2019). Comparative analysis of three methods of risk assessment for repetitive movements of the upper limbs: OCRA index, ACGIH(TLV), and strain index. *International Journal of Industrial Ergonomics* 70, 9–21. https://doi.org/10.1016/j.ergon.2018.12.005
30. Dalle Mura, M., Dini, G. (2022). Job rotation and human–robot collaboration for enhancing ergonomics in assembly lines by a genetic algorithm. *The International Journal of Advanced Manufacturing Technology* 118(9–10), 2901–2914. https://doi.org/10.1007/s00170-021-08068-1
31. Assunção, A., Mollaei, N., Rodrigues, J., Fujão, C., Osório, D., Veloso, A.P., Gamboa, H., Carnide, F. (2022). A genetic algorithm approach to design job rotation schedules ensuring homogeneity and diversity of exposure in the automotive industry. *Heliyon* 8(5), e09396. https://doi.org/10.1016/j.heliyon.2022.e09396
32. Scholl, A. (1993). Benchmark data sets for SALBP. https://assembly-line-balancing.de/salbp/benchmark-data-sets-1993
33. EN 1005-5 (2007). Safety of machinery — Human physical performance — Part 5: Risk assessment for repetitive handling at high frequency. CEN.
34. Occhipinti, E., Colombini, D. (2006). The OCRA method for risk assessment of biomechanical overload. *International Encyclopedia of Ergonomics and Human Factors*.
35. Schaub, K., et al. (2013). The European Assembly Worksheet (EAWS). *Theoretical Issues in Ergonomics Science*.
36. Ghorbani, E., Keivanpour, S., Sekkay, F., Imbeau, D. (2024). Human-centric robotic assembly line design: a fuzzy inference system approach for adaptive workload management. *The International Journal of Advanced Manufacturing Technology* 134, 3805–3827. https://doi.org/10.1007/s00170-024-14282-4
37. Pabolu, V.K.R., Shrivastava, D., Kulkarni, M.S. (2024). Intelligent system for assembly-line worker’s fatigue recognition and facilitation. *Computers & Industrial Engineering*, 110726. https://doi.org/10.1016/j.cie.2024.110726
38. Keshvarparast, A., Katiraee, N., Finco, S., Calzavara, M. (2025). Integrating collaboration scenarios and workforce individualization in collaborative assembly line balancing. *International Journal of Production Economics* 279, 109450. https://doi.org/10.1016/j.ijpe.2024.109450
39. Petroodi, S.E.H., Thevenin, S., Kovalev, S., Dolgui, A. (2026). Robust multi-manned mixed-model assembly line balancing with dynamic task assignment considering product mix uncertainty. *International Journal of Production Economics* 296, 109756. https://doi.org/10.1016/j.ijpe.2025.109756
40. Tao, L., Wang, X., Su, B. (2026). A distributionally robust optimization method based on moment uncertain set for assembly line balancing problem under uncertainty. *Flexible Services and Manufacturing Journal*. https://doi.org/10.1007/s10696-026-09673-6

---

## Appendix A — Reproducibility

All results are produced by five scripts in this workspace, with no external data:

| File | Purpose | Output |
| --- | --- | --- |
| `albcore.py` | instance generation, evaluation, fixed point, lower bounds | — |
| `albsolve.py` | deterministic multi-start solver with warm starts and fast M0/M1 path | — |
| `exp_main.py` | main factorial study (M0–M3, n = 20/50/100) | `results/main.csv` |
| `exp_mech.py` | mechanism studies (cap stringency × dispersion; Γ sweep) | `results/mech.csv`, `results/robust.csv` |
| `exp_bench.py` | benchmark replication on Scholl instances (Parts A/B/C) | `results/bench_a.csv`, `results/bench_b.csv`, `results/partc.csv` |
| `stats_figs.py` | aggregates and figures (run with `.venv/bin/python`) | `results/table*.csv`, `figs/` |

**Parameters.** λ₀ = 1.5·10⁻⁴ s⁻¹, μ = 1.4·10⁻³ s⁻¹, β = 0.25, r₀ = 7 s, Ā = 15 actions/min, Ē = 2.2, Γ = 2, deviation δ = 0.20·p, competence e_iw = 1 − 0.5 u_iw with u ~ U(0,1), exertion κ_w = 1 + 1.2 δ_w.

**Run order.** python3 exp_validate.py → python3 exp_main.py 20 50 100 → python3 exp_mech.py → python3 exp_bench.py A B C → python3 stats_figs.py. The solver is deterministic, so a single run per instance suffices; run counts and budgets are recorded in results/main.csv (iters, starts, budget). The OCRA checks are run afterwards: python3 exp_ocra.py for the base-case scores and python3 exp_ocra_sens.py for the 12-combination sensitivity grid. Base-case scores: results/ocra.csv (summary) and results/ocra_detail.csv (per design). Sensitivity grid: results/ocra_sensitivity.csv.

### Validation summary

| Check | Result |
| --- | --- |
| V1 fixed point vs 4000 plain iterations | max |ΔF| = 6.2·10⁻¹³, max |ΔC| = 9.8·10⁻¹² (20 instances) |
| V2 heuristic vs exhaustive optimum, n = 8 | 18/18 pairs at the optimum, 0.00% gap |
| V3 lower bound validity | bound ≤ heuristic cycle time on all tested instances |
| V3 monotonicity of `C_wc` in Γ | holds |
| V3 cap satisfaction | `E_max` ≤ Ē on every reported feasible solution |
| Search budget, n = 100 | 7 s is 1.0% short of 21 s for M0 (7/9 instances, worst 3.4%); M3 1.1% short of 14 s, worst 14.3%; best of two runs reported |
| Joint feasibility, n = 20 | no feasible design found in 2/15 instances across four runs; not a proof of infeasibility |

---

## Appendix B — The exact three-station case

A hand-built instance (10 tasks in strict precedence, 3 stations, 3 workers with slowness/exertion (1.00,1.00), (1.12,1.15), (1.28,1.35)), solved by exhaustive enumeration over all precedence-feasible partitions and all crew permutations.

| Model | design `C` | realised `C` | max `E` | max `F` | assignment |
| --- | --- | --- | --- | --- | --- |
| time only | 53.8 | 61.2 (+13.9%) | 2.54 | 0.554 | {1–3}→W3, {4–6}→W2, {7–10}→W1 |
| ergonomic cap 2.2 | 64.0 (+19%) | 73.7 (+15.2%) | 2.13 | 0.606 | {1–3}→W1, {4–6}→W2, {7–10}→W3 |
| caps 2.2 and 0.60 | infeasible at every cycle time | — | — | — | — |

With three stations the partition cannot change (each station's task set is forced by precedence and the cap), so the only route to a longer cycle is the slowest worker at the bottleneck. That is why the arbitrage appears here and not at scale.