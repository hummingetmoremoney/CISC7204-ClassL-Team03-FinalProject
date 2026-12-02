# Code — how the three scripts fit together

Three steps, Python 3.10+.

```bash
python code/01_build_dataset.py 2024   # xlsb/xlsx -> data/processed/*.csv
python code/02_analysis.py             # descriptives, models, forest plot, results memo
python code/03_figures.py              # rate by group, beds scatter, bed-tercile split
```

Run all three from the repository root. They resolve `data/raw/hud/2024/` relative to the working directory.

## 01 · Build the dataset

Reads the two workbooks in `data/raw/hud/2024/`, keeps California, writes:

- `coc_race_2024.csv` — one row per CoC × group, with sheltered and unsheltered counts (308 rows)
- `coc_2024.csv` — one row per CoC, with beds, PIT total, beds per 100 and the chronic homelessness fields (44 rows)

It also writes `outputs/qc/raw_check_2024.md`, which records the reconciliation against the published total, the seven missing CoCs and the bed-ratio distribution.

## 02 · Analysis

- Grouped binomial logistic: the response is the pair `sheltered / unsheltered`, which is equivalent to a person-level model weighted by cell size
- An odds ratio above 1 means more likely to be sheltered, at a common bed level
- Standard errors clustered on the CoC
- M1 race only / M2 adds the bed ratio / M3 adds bed × race / M4 adds the chronic homelessness share
- Writes `logit_odds_ratios.csv`, `model_fit.csv`, `sensitivity_include_sheltered_only.csv`, the forest plot and `results_memo.md`

## 03 · Figures

Three files at 300 dpi: `race_rates.png`, `coc_scatter.png`, `moderation.png`. The fourth figure — the forest plot — is produced by script 02, because it is drawn from the model output.

The tercile cut points in `moderation.png` are computed with `pd.qcut(..., retbins=True)` and written into the axis labels. **Do not replace them with hand-written intervals**: hard-coded cut points stop matching the grouping as soon as the sample changes.

## Things to know before changing anything

1. The two HUD releases name one column differently: 2024 writes `Latina/e/o`, 2025 writes `Latina/o`. `norm()` handles it — do not bypass that function.
2. The HIC header spans two rows in 2024 and one row in 2025. `read_hic()` locates it by content; do not switch to a fixed row number.
3. Both processed files carry `count_type` and `coc_name`. When merging, do not take both sides, or pandas appends `_x` / `_y` and the later key lookup raises `KeyError`.
4. The main analysis drops the seven CoCs that report sheltered counts only. Changing that decision means changing the README, every figure caption and the report together.
5. `coc_race_2024.csv` has 308 rows (44 × 7). Of those, 251 have a non-zero count and enter the models. Always write "251 non-empty cells"; never mix that number with 308.
6. `RACE_ORDER` in `race_rates.png` and `moderation.png` holds six groups — `Other` is not plotted. The caption says so, and it has to keep saying so, or a reader will assume there are only six categories.

## A note on the dropped veteran dimension

An earlier draft split each cell further by veteran status. That dimension was dropped by team decision on 2 November 2026 and no longer appears in the code, the data or the models. The reasons are in `docs/codebook.md`: the group cells became too small to support a second cross-classification, and the veteran breakdown is not published for every CoC.
