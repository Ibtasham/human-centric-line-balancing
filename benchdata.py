"""Read the Scholl (1993) benchmark set into a plain JSON file.

Source: https://assembly-line-balancing.de/salbp/benchmark-data-sets-1993
  bench/salbp/precedence graphs/*.IN2   task times and direct precedence
  bench/salbp/SALBP data sets.xlsx      published SALBP-2 optima (m -> c*)

Output: bench/instances.json
  [{name, n, m, cstar, p: [...], succ: [[...], ...], topo: [...]}]

The SALBP-2 optimum c* is the value published in the workbook. Rows marked
as open in the workbook are flagged and are never used as an optimality
reference.
"""

import json
import os
import re

import openpyxl

GRAPHS = "bench/salbp/precedence graphs"


def read_in2(path):
    raw = re.split(r"[\s,]+", open(path, encoding="latin-1").read().strip())
    n = int(raw[0])
    p = [float(raw[1 + i]) for i in range(n)]
    succ = [set() for _ in range(n)]
    k = 1 + n
    while k < len(raw):
        i, j = int(raw[k]), int(raw[k + 1])
        k += 2
        if i == -1:
            break
        succ[i - 1].add(j - 1)
    return p, [sorted(s) for s in succ]


def topo_order(succ):
    n = len(succ)
    indeg = [0] * n
    for i in range(n):
        for j in succ[i]:
            indeg[j] += 1
    order, stack = [], [i for i in range(n) if indeg[i] == 0]
    while stack:
        i = stack.pop()
        order.append(i)
        for j in succ[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                stack.append(j)
    if len(order) != n:
        raise ValueError("cycle in precedence graph")
    return order


def read_optima():
    wb = openpyxl.load_workbook("bench/salbp/SALBP data sets.xlsx", data_only=True)
    ws = wb["SALBP-2 data sets"]
    out = {}
    for row in ws.iter_rows(min_row=11, values_only=True):
        name, m, c = row[0], row[1], row[2]
        if not name or not isinstance(m, (int, float)) or not isinstance(c, (int, float)):
            continue
        name = str(name).strip()
        out[(name.lower(), int(m))] = dict(cstar=float(c), open=bool(row[3]))
    return out


def main():
    opt = read_optima()
    files = [f for f in os.listdir(GRAPHS) if f.upper().endswith(".IN2")]
    records = []
    for fn in sorted(files):
        p, succ = read_in2(os.path.join(GRAPHS, fn))
        name = re.sub(r"\.in2$", "", fn, flags=re.I).lower()
        name = {"arc83": "arcus1", "arc111": "arcus2", "sawyer30": "sawyer",
                "tonge70": "tonge", "kilbrid": "kilbridge"}.get(name, name)
        n = len(p)
        rows = [(m, v["cstar"], v["open"]) for (nm, m), v in opt.items() if nm == name]
        rows.sort()
        records.append(dict(name=name, n=n, p=p, succ=succ,
                            topo=topo_order(succ),
                            optima=[dict(m=m, cstar=c, open=o) for m, c, o in rows]))
    with open("bench/instances.json", "w") as f:
        json.dump(records, f)
    for r in records:
        closed = [o for o in r["optima"] if not o["open"]]
        print(f"{r['name']:10s} n={r['n']:4d} pairs={len(r['optima']):3d} "
              f"closed={len(closed):3d} "
              f"c*={min([o['cstar'] for o in closed], default=float('nan')):.0f}"
              f"..{max([o['cstar'] for o in closed], default=float('nan')):.0f}")


if __name__ == "__main__":
    main()
