# Human-centric assembly line balancing

Code and data for the paper:

"When Productivity Conflicts with Human Sustainability: Robust Assembly Line
Balancing Under Fatigue, Skill Variation and Ergonomic Risk"

Author: Md Ibtashamur Rahman
Industrial and Production Engineering, Shahjalal University of Science and
Technology (SUST), Sylhet, Bangladesh
Email: ibtarahman@gmail.com
ORCID: https://orcid.org/0009-0008-8641-9289

## What this repository contains

Top-level files:

- `CHANGELOG.md` - change log
- `LICENSE` - MIT (code) and CC BY 4.0 (text)
- `README.md` - this file
- `albcore.py` - instance generation, evaluation, fatigue fixed point, lower bounds
- `albsolve.py` - deterministic multi-start solver with warm starts
- `benchdata.py` - Scholl benchmark reader
- `exp_bench.py` - benchmark replication on Scholl instances (Parts A/B/C)
- `exp_budget.py` - budget study
- `exp_converge.py` - convergence check
- `exp_feas20.py` - feasibility study at n = 20
- `exp_main.py` - main factorial study (M0-M3, n = 20/50/100)
- `exp_mech.py` - mechanism studies (cap stringency x dispersion; gamma sweep)
- `exp_ocra.py` - full OCRA validation (base case)
- `exp_ocra_sens.py` - OCRA sensitivity grid
- `exp_rerun.py` - rerun helper
- `exp_rerun_n.py` - rerun by n
- `exp_validate.py` - validation checks (V1, V2)
- `illustrative_instance.py` - hand-built 10-task, 3-station instance (Appendix B); writes results/illustrative_*.json
- `manuscript.md` - manuscript source
- `merge_all.py` - result merging helper
- `stats_figs.py` - aggregates and figures

Top-level folders:

- `bench/`, `bench_opt/` - benchmark instances and optima
- `docs/` - submission checklist and cover letter
- `figs/` - figures
- `results/` - result CSVs and JSON outputs
- `results_b/` - benchmark result CSVs
- `submission/` - manuscript.docx, manuscript.pdf, figures, submission zip

## How to rerun

Python 3.12 with the packages in `.venv` (python-docx, reportlab, numpy, scipy).

Run order:

    python3 exp_validate.py
    python3 exp_main.py 20 50 100
    python3 exp_mech.py
    python3 exp_bench.py A B C
    python3 stats_figs.py
    python3 exp_ocra.py
    python3 exp_ocra_sens.py

The solver is deterministic, so a single run per instance suffices. Run counts and
budgets are recorded in results/main.csv.

## Where the numbers come from

Every number reported in the manuscript is produced by the scripts above and stored
in the CSV files under results/. No external data is used. The Scholl (1993)
benchmark instances are read from bench/instances.json.

## License

Code: MIT. Manuscript text and figures: CC BY 4.0. See LICENSE.
