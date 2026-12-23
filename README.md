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

- `albcore.py` - instance generation, evaluation, fatigue fixed point, lower bounds
- `albsolve.py` - deterministic multi-start solver with warm starts
- `exp_main.py` - main factorial study (M0-M3, n = 20/50/100)
- `exp_mech.py` - mechanism studies (cap stringency x dispersion; gamma sweep)
- `exp_bench.py` - benchmark replication on Scholl instances (Parts A/B/C)
- `exp_validate.py` - validation checks (V1, V2)
- `exp_ocra.py` - full OCRA validation (base case)
- `exp_ocra_sens.py` - OCRA sensitivity grid
- `stats_figs.py` - aggregates and figures
- `illustrative_instance.py` - hand-built 10-task, 3-station instance (Appendix B)
- `benchdata.py` - Scholl benchmark reader
- `merge_all.py` - result merging helper
- `manuscript.md` - manuscript source
- `docs/` - submission checklist and cover letter
- `submission/` - manuscript.docx, manuscript.pdf, figures, submission zip
- `results/` - result CSVs
- `bench/`, `bench_opt/` - benchmark instances and optima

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
