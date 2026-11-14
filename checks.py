"""Consistency checks on the supplementary patient dataset; most need no generator.
Prints numbered observations that the README quotes. NumPy only."""
import csv
import itertools
import math
from collections import Counter
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "BMJ-Public-Health-2026-PMC13289362-10.1136--bmjph-2025-004235-hypertension-diabetes-tigray-patients.csv", encoding="utf-8")))
N = len(rows)
col = lambda c: [r[c] for r in rows]
num = lambda c: np.array([float(r[c]) for r in rows])
NUMERIC = ["age", "weight_kg", "bmi", "systolic_bp", "diastolic_bp", "fbg_mmol_l", "visit_frequency"]
CATEG = ["sex", "residence", "education", "marital_status", "smoking", "khat_chewing", "alcohol_use",
         "physical_activity", "meat_consumption", "vegetable_consumption", "family_history", "income_category"]

print(f"1. Dataset: {N} rows x {len(rows[0])} columns, one row per patient (no patient ID, no per-visit values).")

# 2. same data in both supplementary files (needs the downloads in sources/ and openpyxl)
x = HERE / "sources" / "bmjph-4-3-s001.xlsx"
c = HERE / "sources" / "bmjph-4-3-s002.csv"
try:
    import openpyxl
    if x.exists() and c.exists():
        ws = openpyxl.load_workbook(x, read_only=True).worksheets[0]
        xl = [list(r) for r in ws.iter_rows(values_only=True)]
        cs = list(csv.reader(open(c, encoding="utf-8")))
        same = len(xl) == len(cs) and all(
            all((str(a) == b) or (isinstance(a, (int, float)) and float(b) == float(a)) for a, b in zip(r1, r2))
            for r1, r2 in zip(xl, cs))
        print(f"2. bmjph-4-3-s001.xlsx (Sheet1, {len(xl)-1} data rows) and bmjph-4-3-s002.csv hold the same cells: {same}.")
    else:
        print("2. (sources/ not present: xlsx vs csv comparison skipped)")
except ImportError:
    print("2. (openpyxl not installed: xlsx vs csv comparison skipped)")

# 3. summaries against the text
print("3. Column summaries vs the text (Results, 'Participant characteristics'):")
for cname in NUMERIC:
    v = num(cname)
    print(f"   {cname:16s} mean {v.mean():8.3f}  sd {v.std(ddof=1):7.3f}  min {v.min():g}  max {v.max():g}")
print("   Text: 'mean age of participants was 49 years, with a mean weight of 64 kg and a mean BMI of 27.2';"
      f" 'mean baseline blood pressure was 148/106 mm Hg'. Data: SBP {num('systolic_bp').mean():.1f}, "
      f"DBP {num('diastolic_bp').mean():.1f}.")

# 4. Table 1 counts vs dataset
TABLE1 = {
    "sex": {"Female": 614, "Male": 410},
    "residence": {"Urban": 839, "Rural": 185},
    "education": {"Illiterate": 56, "Primary": 822, "Secondary_plus": 146},
    "marital_status": {"With_partner": 818, "Without_partner": 206},
    "smoking": {"Yes": 555, "No": 469},
    "khat_chewing": {"Yes": 345, "No": 679},
    "alcohol_use": {"Yes": 466, "No": 558},
    "physical_activity": {"Never": 476, "Rarely": 272, "Frequently": 276},
    "meat_consumption": {"Never": 244, "Rarely": 439, "Frequently": 341},
    "vegetable_consumption": {"Never": 54, "Rarely": 527, "Frequently": 443},
    "family_history": {"Yes": 540, "No": 484},
    "income_category": {"<1000": 83, "1001-5000": 414, ">=5000": 527},
}
ok = sum(dict(Counter(col(k))) == v for k, v in TABLE1.items())
print(f"4. Table 1 category counts (transcribed above) equal the dataset's counts for {ok} of {len(TABLE1)} categorical columns.")

# 5. clipping: cells sitting on a column's minimum or maximum
print("5. Cells equal to the column's smallest / largest printed value:")
for cname in NUMERIC[:6]:
    v = num(cname)
    print(f"   {cname:14s} min {v.min():g} x{int((v == v.min()).sum()):2d}   max {v.max():g} x{int((v == v.max()).sum()):2d}")

# 6. correlations and implied height
v = {c: num(c) for c in NUMERIC}
r = np.corrcoef([v[c] for c in NUMERIC])
off = np.abs(r[np.triu_indices(len(NUMERIC), 1)])
print(f"6. Correlations between the 7 numeric columns: largest |r| = {off.max():.3f}; weight_kg vs bmi r = "
      f"{np.corrcoef(v['weight_kg'], v['bmi'])[0, 1]:.3f}; age vs systolic_bp r = {np.corrcoef(v['age'], v['systolic_bp'])[0, 1]:.3f}.")
h = np.sqrt(v["weight_kg"] / v["bmi"])
print(f"   Height implied by weight_kg / bmi (m): min {h.min():.2f}, max {h.max():.2f}; "
      f"{int((h < 1.4).sum())} rows below 1.40 m, {int((h > 2.0).sum())} above 2.00 m.")
cc = np.corrcoef(
    [(np.array(col(k)) == sorted(set(col(k)))[0]).astype(float) for k in CATEG])
offc = np.abs(cc[np.triu_indices(len(CATEG), 1)])
print(f"   Largest |r| between the 12 categorical columns (first category as 0/1): {offc.max():.3f}.")

# 7. visit_frequency
cnt = Counter(num("visit_frequency").astype(int))
exp = N / 7
chi2 = sum((cnt[k] - exp) ** 2 / exp for k in range(3, 10))
print(f"7. visit_frequency counts {{k: int(n_) for k, n_ in sorted(cnt.items())}}; chi-square against equal counts {chi2:.2f} on 6 df "
      f"(5% critical value 12.59). The text reports no mean number of visits.")

# 8. the categorical columns against the stream of seed 42
print("8. Categorical columns against RandomState(42), first 50 rows of each:")
W = np.random.RandomState(42).randint(0, 2**32, size=120000, dtype=np.uint32).astype(np.uint64)
D = ((W[:-1] >> 5) * 67108864.0 + (W[1:] >> 6)) / 9007199254740992.0     # a double starting at every word
n = 50
K = len(D) - 2 * n
U = np.stack([D[2 * j:2 * j + K] for j in range(n)])                    # U[j, k] = j-th double from word k


def separable(U, v):
    cats = sorted(set(v))
    hits = 0
    for perm in itertools.permutations(cats):
        okk = np.ones(U.shape[1], bool)
        for a, b in zip(perm, perm[1:]):
            okk &= U[[x == a for x in v]].max(0) < U[[x == b for x in v]].min(0)
        hits += int(okk.sum())
    return hits


tot = 0
for cname in CATEG:
    h_ = separable(U, col(cname)[:n])
    tot += h_
    print(f"   {cname:22s} start offsets (0..{K}) where a column of uniform doubles, cut at fixed points, gives it: {h_}")
print(f"   total {tot}")
