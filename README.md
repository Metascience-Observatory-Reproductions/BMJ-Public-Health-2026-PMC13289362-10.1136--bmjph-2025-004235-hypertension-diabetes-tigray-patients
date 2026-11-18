# Reproducing data in "Joint progression and determinants of hypertension and type 2 diabetes among adults in post-conflict Tigray, Ethiopia: implications for chronic disease care in fragile health systems" with a random number generator

**Summary**

- The supplementary patient dataset (1,024 rows, `bmjph-4-3-s001.xlsx` and the identical `bmjph-4-3-s002.csv`) has seven numeric columns. **All 7,168 cells** are reproduced by one seeded stream of NumPy's legacy generator, seed 42: six normal columns (age, weight, BMI, systolic and diastolic blood pressure, fasting glucose) and `visit_frequency`, drawn in that order, one after the other.
- Each normal column is `normal(mean, sd, 1024)` with round-number parameters (for example age 49 ± 12, weight 64 ± 10, BMI 27.2 ± 4) whose means equal the means the paper reports, rounded to the printed precision. 38 draws that fall outside a floor or cap are held at it.
- The paper presents these as "Medical records of 1024 adults" and states that "The dataset used for the present study is available as online supplemental file 1". It does not say that any values were simulated.
- The 12 categorical columns of the same dataset equal the counts in Table 1, but they do not reproduce from this generator (see *Not explained*). The mixed-model results (Tables 2–4) and Figure 1 cannot be recomputed from the files.

## Paper

Mohammed A. N., Debesay E. A., Woldearegawi A. Z. "Joint progression and determinants of hypertension and type 2 diabetes among adults in post-conflict Tigray, Ethiopia: implications for chronic disease care in fragile health systems." *BMJ Public Health* 2026; 4(Suppl 1): e004235.
[doi:10.1136/bmjph-2025-004235](https://doi.org/10.1136/bmjph-2025-004235) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13289362).

## Dataset

Abstract and Methods: "Medical records of 1024 adults (≥18 years) with hypertension and/or T2DM and at least three follow-up visits (December 2022–April 2024) were reviewed." The study is a retrospective cohort at Ayder Comprehensive Specialized Hospital, Mekelle. Table 1 is "Baseline characteristics of participants (n=1024)".

Methods, data collection: "Data were extracted from both paper-based and electronic medical records using a standardised and pretested data extraction form" and "The dataset used for the present study is available as online supplemental file 1 and online supplemental file 2." Variables: "All variables were recorded during standard chronic disease care." Data availability: "The dataset used and analysed in this study is available as online supplemental file 1."

The only random-number sentences are about sampling: "From a total of 3148 eligible patients, 1024 participants were selected using stratified random sampling based on residence (urban and rural)" and "Within each stratum, participants were selected using computer-generated random numbers." The Methods name SAS V.9.4 as the analysis software.

`BMJ-Public-Health-2026-PMC13289362-10.1136--bmjph-2025-004235-hypertension-diabetes-tigray-patients.csv` is the supplementary CSV (19 columns, one row per patient, no patient ID, one value per patient and variable). The xlsx and the CSV hold the same cells (`checks.py`, item 2).

## Finding

```python
import numpy as np
rs = np.random.RandomState(42)                       # np.random.seed(42)
rs.randint(0, 2**32, size=17019, dtype=np.uint32)    # 17,019 words consumed first (not identified)
age       = np.round(np.clip(rs.normal(49, 12, 1024), 18, 85), 1)
weight_kg = np.round(np.maximum(rs.normal(64, 10, 1024), 40), 1)
bmi       = np.round(np.maximum(rs.normal(27.2, 4, 1024), 18), 1)
systolic  = np.round(rs.normal(148, 15, 1024), 1)
diastolic = np.round(rs.normal(96, 10, 1024), 1)
fbg       = np.round(np.maximum(rs.normal(7.8, 2, 1024), 3.5), 2)
visits    = rs.randint(3, 10, 1024)                  # integers 3..9
```

- **Seven columns, 1,024 cells each, 7,168 in all.** The six normal columns are consecutive blocks of the same stream, in spreadsheet column order. `visit_frequency` follows immediately after the fasting-glucose block.
- **Means and SDs.** The generating means and SDs are round numbers (49 ± 12, 64 ± 10, 27.2 ± 4, 148 ± 15, 96 ± 10, 7.8 ± 2). The paper reports the means for age (49), weight (64), BMI (27.2) and systolic pressure (148), and they equal the generating means; it reports no SDs. The data's sample means are 49.05, 63.70, 27.18, 147.79, 95.80 and 7.77 (`checks.py`, item 3).
- **Bounds.** 38 draws are held at a bound: age 18 (6 cells) and 85 (3), weight 40 (9), BMI 18 (7), glucose 3.5 (13). Each of these cells equals the bound exactly. The two blood-pressure columns have no bound that binds. Only the bounds that were reached are known; a cap that no draw reached would not show.
- **Rounding.** Age, weight, BMI and blood pressure are rounded to one decimal, glucose to two decimals.
- **Disclosure.** The paper does not say that any of the values were simulated.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and exits non-zero on any mismatch. The last line is:

    7168 of 7168 numeric cells reproduced (6 normal columns at their printed precision, plus visit_frequency).

## Published vs generated values

First rows, two rows with a held draw (†), and the last rows; generated values are rounded as printed. All 1,024 rows are in `compare.csv`, with the exact generated values.

<table>
<tr><th rowspan="2">row</th><th colspan="2">age</th><th colspan="2">weight_kg</th><th colspan="2">bmi</th><th colspan="2">systolic_bp</th><th colspan="2">diastolic_bp</th><th colspan="2">fbg_mmol_l</th><th colspan="2">visit_frequency</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>62.6</td><td>62.6</td><td>72.2</td><td>72.2</td><td>25.7</td><td>25.7</td><td>146.6</td><td>146.6</td><td>85.4</td><td>85.4</td><td>5.33</td><td>5.33</td><td>8</td><td>8</td></tr>
<tr><td>2</td><td>47.2</td><td>47.2</td><td>51.7</td><td>51.7</td><td>32.1</td><td>32.1</td><td>140.0</td><td>140.0</td><td>93.8</td><td>93.8</td><td>9.14</td><td>9.14</td><td>8</td><td>8</td></tr>
<tr><td>3</td><td>43.0</td><td>43.0</td><td>70.8</td><td>70.8</td><td>32.9</td><td>32.9</td><td>169.7</td><td>169.7</td><td>84.9</td><td>84.9</td><td>7.45</td><td>7.45</td><td>7</td><td>7</td></tr>
<tr><td>4</td><td>18.0</td><td>18.0†</td><td>60.3</td><td>60.3</td><td>22.0</td><td>22.0</td><td>145.1</td><td>145.1</td><td>93.3</td><td>93.3</td><td>9.35</td><td>9.35</td><td>7</td><td>7</td></tr>
<tr><td>31</td><td>25.3</td><td>25.3</td><td>47.2</td><td>47.2</td><td>29.4</td><td>29.4</td><td>140.8</td><td>140.8</td><td>88.0</td><td>88.0</td><td>3.5</td><td>3.50†</td><td>4</td><td>4</td></tr>
<tr><td>1023</td><td>46.3</td><td>46.3</td><td>51.7</td><td>51.7</td><td>32.1</td><td>32.1</td><td>142.0</td><td>142.0</td><td>84.7</td><td>84.7</td><td>6.87</td><td>6.87</td><td>9</td><td>9</td></tr>
<tr><td>1024</td><td>49.5</td><td>49.5</td><td>61.1</td><td>61.1</td><td>28.4</td><td>28.4</td><td>143.1</td><td>143.1</td><td>86.8</td><td>86.8</td><td>9.52</td><td>9.52</td><td>6</td><td>6</td></tr>
</table>

† the raw draw falls below the lower bound (row 4: 17.90 for age; row 31: 3.25 for glucose) and the published value is the bound.

## Supporting observations (`python checks.py`)

1. **One row per patient.** There is no patient ID and no per-visit value, only baseline-like single values and `visit_frequency`. The files cannot be used to recompute Tables 2–4 or Figure 1.
2. **Table 1 equals the dataset.** All 12 categorical columns have exactly the category counts printed in Table 1 (12 of 12), so the dataset and Table 1 are consistent with each other.
3. **Text vs data.** The Results text gives a "mean baseline blood pressure" of "148/106 mm Hg". The data's mean is 147.8 for systolic and 95.8 for diastolic pressure; the 106 is not found in the data.
4. **Floors at round numbers.** Cells sit on a column's minimum: age 18 ×6, weight 40 ×9, BMI 18 ×7, glucose 3.5 ×13. Age 85 appears 3 times as the maximum.
5. **Columns are uncorrelated.** The largest |r| among the seven numeric columns is 0.062. Weight and BMI correlate at −0.042; the height implied by weight/BMI ranges from 1.09 m to 2.22 m (224 rows below 1.40 m). Age and systolic pressure correlate at −0.019. The largest |r| between categorical columns is 0.088.
6. **`visit_frequency`.** Counts for 3–9 are 144, 154, 146, 163, 119, 147 and 151, equal-count chi-square 7.60 on 6 df. The Methods say the descriptive statistics include "the mean number of follow-up visits", but no mean number is reported.

## Not explained

- **The 12 categorical columns.** Their counts equal Table 1, but no values reproduce. `checks.py` item 8 tests the first 50 rows of each column against every start offset (0 to 119,899 words) of the seed-42 stream, as a column of uniform doubles cut at fixed points (the pattern of `choice(..., p=...)`): no start fits any column. The stream positions imply that 17,019 words are consumed before the age block (about 8,509 uniform doubles), which is fewer than 12 columns × 1,024 doubles would need; what consumed them is not identified. The categorical columns may come from a different generator, a different seed, or another route.
- **Bounds not reached.** If weight, BMI, glucose or the blood pressures have an upper cap or a lower floor that no draw reached, the data do not show it.
- **Table 2–4 and Figure 1 values.** Not recomputable (item 1 above). Figure 1 is described as a decline from about 150 to 135 mm Hg (systolic) and "around 120 mm Hg to nearly 110 mm Hg" (diastolic), against a diastolic mean of 95.8 in the dataset. Tables 3 and 4 give effects in mg/dL, the Methods give glucose in mmol/L.

## Open checks

- Whether the 17,019 words before the age block belong to the categorical columns (and which routine produced them), or to something else.
- Whether any earlier version (a thesis or preprint by the authors) contains the same table. None was searched for in the open-access material at hand.
- Whether Figure 1 was plotted from per-visit data, which these files do not contain.

## Technical notes

- NumPy's legacy `RandomState(42)` uses MT19937 with a 53-bit double built from two 32-bit words. `normal()` uses the polar method, with a cached second value; each block of 1,024 normals is an even count, so no value is cached between blocks.
- The age block starts at word 17,019. The screen reports it as position 6,688 of the normal stream after one 32-bit word and one uniform double (`odd:w1`): one word, plus one double (two words), plus 6,688 normals ending at word 17,019. The replay skips the words directly.
- `randint(3, 10)` takes one 32-bit word per draw (range 7, mask 7) and rejects the value 7. One rejected word lies between the glucose block and the first visit count.
- The generated-values kit below (`rngdetect_replay_kit/`) claims 6,106 of the 6,144 normal cells per file: it sets aside the 38 held cells and does not cover `visit_frequency`. `replay.py` above covers all 7,168.
- The screen found each of the six normal blocks twice, once in the xlsx and once in the CSV; these are the same cells.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | bmjph-4-3-s001.xlsx [Sheet1], column 'diastolic_bp' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(96, 10, 11808)` | — | 10784–11807 | 1024 of 1024 |
| F1B2 | bmjph-4-3-s001.xlsx [Sheet1], column 'systolic_bp' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(148, 15, 10784)` | — | 9760–10783 | 1024 of 1024 |
| F1B3 | bmjph-4-3-s001.xlsx [Sheet1], column 'bmi' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(27.2, 4, 9760)` | — | 8736–9759 | 1017 of 1017 |
| F1B4 | bmjph-4-3-s001.xlsx [Sheet1], column 'age' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(49, 12, 7712)` | — | 6688–7711 | 1015 of 1015 |
| F1B5 | bmjph-4-3-s001.xlsx [Sheet1], column 'weight_kg' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(64, 10, 8736)` | — | 7712–8735 | 1015 of 1015 |
| F1B6 | bmjph-4-3-s001.xlsx [Sheet1], column 'fbg_mmol_l' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(7.8, 2, 12832)` | — | 11808–12831 | 1011 of 1011 |
| F2B1 | , column 'diastolic_bp' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(96, 10, 11808)` | — | 10784–11807 | 1024 of 1024 |
| F2B2 | , column 'systolic_bp' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(148, 15, 10784)` | — | 9760–10783 | 1024 of 1024 |
| F2B3 | , column 'bmi' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(27.2, 4, 9760)` | — | 8736–9759 | 1017 of 1017 |
| F2B4 | , column 'age' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(49, 12, 7712)` | — | 6688–7711 | 1015 of 1015 |
| F2B5 | , column 'weight_kg' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(64, 10, 8736)` | — | 7712–8735 | 1015 of 1015 |
| F2B6 | , column 'fbg_mmol_l' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(7.8, 2, 12832)` | — | 11808–12831 | 1011 of 1011 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `BMJ-Public-Health-2026-PMC13289362-10.1136--bmjph-2025-004235-hypertension-diabetes-tigray-patients.csv` | the supplementary dataset (1,024 rows, 19 columns) |
| `replay.py` | regenerates the seven numeric columns with NumPy; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every numeric cell |
| `checks.py` | consistency checks (summaries, Table 1 counts, correlations, search for the categorical columns) |
| `requirements.txt` | `numpy` (`openpyxl` optional, for the xlsx comparison) |
| `sources/` | local copies of the supplementary files; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The authors have not declared a specific grant for this research from any funding agency in the public, commercial or not-for-profit sectors."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
