"""Regenerate the numeric columns of the supplementary patient dataset of
"Joint progression and determinants of hypertension and type 2 diabetes among adults in
post-conflict Tigray, Ethiopia" (BMJ Public Health 2026) with NumPy's legacy generator, seed 42.

Plain NumPy, no other dependency. Writes compare.csv (published, generated, diff for each
column) and exits non-zero unless every numeric cell is reproduced at its printed precision.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "BMJ-Public-Health-2026-PMC13289362-10.1136--bmjph-2025-004235-hypertension-diabetes-tigray-patients.csv"
N = 1024

# column, mean, sd, lower bound, upper bound, printed decimals
NORMAL_COLUMNS = [
    ("age",          49.0, 12, 18.0, 85.0, 1),
    ("weight_kg",    64.0, 10, 40.0, None, 1),
    ("bmi",          27.2,  4, 18.0, None, 1),
    ("systolic_bp", 148.0, 15, None, None, 1),
    ("diastolic_bp", 96.0, 10, None, None, 1),
    ("fbg_mmol_l",    7.8,  2,  3.5, None, 2),
]

# The 1,024 ages start 17,019 32-bit words into the stream of seed 42. What the program drew
# before that point is not identified (see README, "Not explained"); the words are skipped.
SKIP_WORDS = 17019

rs = np.random.RandomState(42)
rs.randint(0, 2**32, size=SKIP_WORDS, dtype=np.uint32)     # one word per element

gen, clipped = {}, {}
for col, mean, sd, lo, hi, dec in NORMAL_COLUMNS:           # six consecutive blocks, in column order
    x = raw = rs.normal(mean, sd, N)
    if lo is not None:
        x = np.maximum(x, lo)                               # floor at the lower bound
    if hi is not None:
        x = np.minimum(x, hi)                               # cap at the upper bound
    gen[col] = x
    clipped[col] = int((x != raw).sum())                    # draws moved onto a bound
gen["visit_frequency"] = rs.randint(3, 10, N)               # integers 3..9, drawn right after the six blocks

DECIMALS = {c: d for c, _, _, _, _, d in NORMAL_COLUMNS}
DECIMALS["visit_frequency"] = 0

rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
assert len(rows) == N, len(rows)

out, tally = [], {c: 0 for c in gen}
for i, r in enumerate(rows):
    rec = {"row": i + 1}
    for col, vals in gen.items():
        pub = float(r[col])
        g = float(vals[i])
        d = pub - g
        ok = abs(round(g, DECIMALS[col]) - pub) < 1e-9
        tally[col] += ok
        rec[f"{col}_published"] = r[col]
        rec[f"{col}_generated"] = repr(int(g)) if col == "visit_frequency" else repr(g)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col, k in tally.items():
    extra = f" ({clipped[col]} draws held at a bound)" if clipped.get(col) else ""
    print(f"{col}: {k} of {N}{extra}")
ok, n = sum(tally.values()), N * len(tally)
print(f"\n{ok} of {n} numeric cells reproduced (6 normal columns at their printed precision, "
      f"plus visit_frequency).")
sys.exit(0 if ok == n else 1)
