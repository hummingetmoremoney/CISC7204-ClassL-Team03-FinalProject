# Racial Disparities in Sheltered vs. Unsheltered Status across California Continuums of Care

CISC7204 Data Science and Data Visualization · Class L · Team 03
University of Macau · 2026–2027 Semester 1

---

## The question

On a single night in January 2024, California counted 187,084 people experiencing homelessness. Two thirds of them were unsheltered — roughly twice the national share. This project asks three things about that number:

1. Do sheltered and unsheltered proportions differ across racial and ethnic groups?
2. Is local shelter bed availability associated with the chance of being sheltered?
3. Does that association differ across groups — does adding capacity change the size of the gap?

All three share one outcome: the sheltered and unsheltered counts inside one Continuum of Care (CoC) and one racial or ethnic group. We never observe a person; we observe counts.

---

## Team

| Name | ID | Role |
|---|---|---|
| Xu Yiting | MC652844 | Reporter & Tracker |
| Luo Yawen | MC656094 | Quality Reviewer |
| Peng Longrui | MC649641 | Team Liaison |
| Cui Hengming | MC651144 | Project Analyst |
| Lin Hongkai | MC642646 | Coordinator |
| Zhou Rongdi | MC653141 | Scribe & Developer |

The Project Analyst owns the chain from the raw workbook to the number on the slide: dataset construction, the four models, the four figures, and the rerun path.

---

## Data

Two public downloads from the U.S. Department of Housing and Urban Development, both stored untouched in `data/raw/hud/2024/`:

| File | What it gives us |
|---|---|
| `2007-2024-PIT-Counts-by-CoC.xlsb` | Point-in-Time counts by CoC: sheltered and unsheltered, split by race and ethnicity, gender, age |
| `2007-2024-HIC-Counts-by-CoC.xlsx` | Housing Inventory Count: year-round beds by CoC (emergency shelter, transitional housing, safe haven) |

Source: <https://www.hudexchange.info/programs/hdx/pit-hic/> (2024 release).

Three things about this data shape the whole design:

1. **HUD publishes no individual-level records.** Everything is aggregated to the CoC, so the unit of analysis is the CoC × group cell, not the person. California has 44 CoCs, not 58 counties — the county merge we first planned was abandoned for this reason.
2. **Seven CoCs report sheltered counts only** (CA-500, CA-514, CA-516, CA-519, CA-524, CA-527, CA-608). Their unsheltered field is zero by construction, not because nobody slept outside. They hold 23,985 people, 12.8% of the state total. The main analysis excludes them and declares it; the sensitivity run puts them back.
3. **There are no mental health or substance use fields** anywhere in the 1,308 columns. The health dimension in our original proposal could not be built, so the scope narrowed to shelter status.

After exclusion: **37 CoCs, 251 CoC × group cells, 163,099 people.**

Full field definitions, the race harmonisation rule and the accounting behind the 8.3% are in **[`docs/codebook.md`](docs/codebook.md)**. File-level description and download sizes are in **[`data/README.md`](data/README.md)**.

---

## What is in this submission

| Item the brief asks for | Where it is |
|---|---|
| README with installation guide | this file |
| Full data sets with a short description | `data/raw/hud/2024/` (two untouched HUD downloads) + `data/README.md` |
| Jupyter notebooks | `analysis_pipeline.ipynb` — the whole pipeline, executed, with figures inline |
| Codebook | `docs/codebook.md` |
| Visuals | `outputs/figures/` — four PNGs at 300 dpi, also shown inline in the notebook |
| Code | `code/01_build_dataset.py`, `02_analysis.py`, `03_figures.py` |
| Public GitHub repository | <https://github.com/hummingetmoremoney/CISC7204-ClassL-Team03-FinalProject> |

The repository address is also saved as plain text in `GITHUB_URL.txt` at the root of this archive, in case the link in this table is ever hard to copy.

Cairo's five questions are answered in the notebook, in markdown cells, once per figure — brief items 01 to 05.

---

## Repository layout

```
code/           three scripts, run in order
data/raw/       the two HUD downloads, untouched
data/processed/ analysis files produced by script 01
docs/           codebook
outputs/figures four figures
outputs/tables  odds ratios, descriptives, model fit, sensitivity
outputs/qc/     the audit report produced by script 01
analysis_pipeline.ipynb   the whole pipeline as one runnable notebook
```

---

## Installation

Tested on Python 3.11.15, Windows 11, with the versions pinned in `code/requirements.txt`:

```
pandas>=2.2
numpy>=1.26
scipy>=1.11
statsmodels>=0.14
matplotlib>=3.8
patsy>=0.5
pyxlsb>=1.0          # needed to read the .xlsb Point-in-Time workbook
openpyxl>=3.1        # needed to read the .xlsx Housing Inventory Count
```

```bash
# 1. create an environment (any name will do)
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 2. install
pip install -r code/requirements.txt
```

`pyxlsb` is not optional: without it, reading `2007-2024-PIT-Counts-by-CoC.xlsb` fails with `Missing optional dependency 'pyxlsb'`.

---

## Test run

Run from the **repository root**, not from inside `code/`. All three scripts resolve `data/raw/hud/2024/` relative to the working directory.

```bash
python code/01_build_dataset.py      # ~3 s
python code/02_analysis.py           # ~3 s
python code/03_figures.py            # ~2 s
```

**Expected output.** Script 01 prints an audit report and writes `data/processed/*.csv` plus `outputs/qc/raw_check_2024.md`; the first lines should read 44 CoCs and 187,084 people. Script 02 prints the group descriptives and the odds-ratio table, and writes `outputs/figures/forest_plot.png`. Script 03 prints `CoCs=37  people=163,099` and `scatter rho=-0.917`, and writes the other three figures.

**Or run the notebook:** open `analysis_pipeline.ipynb` and choose *Run All*. It calls the same three scripts and displays the figures and tables inline. The committed version already contains the outputs, so it can also be read without running anything.

**If something breaks:**

| Symptom | Cause | Fix |
|---|---|---|
| `FileNotFoundError: data/raw/...` | launched from inside `code/` | run from the repository root |
| `Missing optional dependency 'pyxlsb'` | package not installed | `pip install pyxlsb` |
| `ModuleNotFoundError: statsmodels` | wrong interpreter active | check `pip -V` points at your venv |

---

## What the numbers say

**Group differences are large.** Pooled across the 37 CoCs, 79.1% of Native American people counted were unsheltered, against 58.4% of Black people — a 20.7 point spread. Black people are the lowest group on this raw measure, which is the opposite of what the team expected going in.

**Beds are strongly associated with shelter.** Spearman's rho between beds per hundred unhoused people and the unsheltered share is −0.92 across 37 CoCs. In the model, ten more beds per hundred people goes with an odds ratio of 1.49 (95% CI 1.41–1.59).

**But the gaps do not close.** Adding the bed × race interaction (M3) gives six terms between 0.93 and 1.16, none significant. There is no detectable evidence that bed supply either widens or narrows the gap.

**Two findings worth noting.** Once beds enter the model, the Black odds ratio rises from 1.80 to 2.00 — bed supply masks part of the gap rather than creating it. And the headline depends on one exclusion decision: putting the seven sheltered-only CoCs back moves Asian to 1.28 (p = 0.066) and Native American to 0.79 (p = 0.053), both losing significance. That is reported, not hidden.

---

## What this design cannot say

- That beds **cause** shelter. This is observational; there is no policy variation to exploit.
- That any group **chooses** the street. No preferences are observed.
- That the pattern extends to **mental health**. Those fields do not exist in this dataset.
- That it holds for **every CoC**. 12.8% of the counted population sits outside the sample by construction.
- Anything about **who applied, who was refused, or who waited**. There are no placement records.

The bed ratio itself is partly mechanical: it divides by the same count that defines the outcome, so a negative slope is built into the definition to some degree. We keep the variable because capacity is the policy lever, and write the caveat into every caption.

---

## Figures

| Figure | File | What it answers |
|---|---|---|
| Unsheltered share by group | `outputs/figures/race_rates.png` | Do groups differ? |
| Beds versus unsheltered share | `outputs/figures/coc_scatter.png` | Is capacity associated with shelter? |
| Split by bed supply tercile | `outputs/figures/moderation.png` | Does supply change the gap? |
| Forest plot of M2 | `outputs/figures/forest_plot.png` | Every estimate with its interval |

Each figure is judged against Alberto Cairo's five tests — design, truthfulness, functionality, beauty, insight — and that assessment appears in the notebook, the report, the slides and the video.

---

## Acknowledgements

Data: U.S. Department of Housing and Urban Development, 2024 Annual Homeless Assessment Report Part 1 and the 2024 Housing Inventory Count. Both are public domain.
