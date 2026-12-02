# Data

Two HUD workbooks go in, two analysis files come out. Nothing here is hand-edited — `code/01_build_dataset.py` regenerates the whole `processed/` folder from `raw/`.

## `raw/hud/2024/` — as downloaded

| File | Size | What it is |
|---|---|---|
| `2007-2024-PIT-Counts-by-CoC.xlsb` | 9.9 MB | Point-in-Time counts by Continuum of Care, 2024 sheet. Sheltered and unsheltered counts split by race and ethnicity, gender and age. 1,308 columns. |
| `2007-2024-HIC-Counts-by-CoC.xlsx` | 2.4 MB | Housing Inventory Count by CoC, 2024 sheet. Year-round beds for emergency shelter (ES), transitional housing (TH) and safe haven (SH). |

Source: <https://www.hudexchange.info/programs/hdx/pit-hic/> — 2024 AHAR Part 1 release. Both files are public domain and are stored byte-for-byte as downloaded, so anyone can re-download and diff them.

The `.xlsb` format is a binary workbook; reading it needs `pyxlsb`, which is in `code/requirements.txt`.

## `processed/` — produced by script 01

| File | Rows | Grain | Used for |
|---|---|---|---|
| `coc_race_2024.csv` | 308 | one CoC × one racial group | the models and Figure 1 |
| `coc_2024.csv` | 44 | one CoC | bed ratio, chronic homelessness share, Figure 2 |

`coc_race_2024.csv` covers 44 CoCs × 7 groups. Of those 308 cells, 251 have a non-zero count and enter the models. `coc_2024.csv` carries the CoC-level variables that get merged onto the group-level rows: `unhoused_total`, `beds_es_th_sh`, `bed_per_100_unhoused`, `ch_total`, `ch_sheltered`, `ch_unsheltered`, `ch_shelter_rate`.

Field-by-field definitions, the race harmonisation rule, and the accounting for the 8.3% that cannot be classified are in [`docs/codebook.md`](../docs/codebook.md).

## Why two files instead of one

The outcome (`sheltered`, `unsheltered`) exists at the CoC × group level. Bed supply, chronic homelessness and the PIT total exist only at the CoC level. Keeping them separate makes the merge explicit and stops anyone from accidentally treating a CoC-level variable as if it varied within a CoC.

## Reproducing

From the repository root:

```bash
python code/01_build_dataset.py
```

This rewrites both CSVs and `outputs/qc/raw_check_2024.md`, which is the audit trail: CoC counts, the classifiable share, the seven sheltered-only CoCs and the reconciliation against the published state total. If the numbers in that report do not match the ones quoted in the README, something is wrong upstream.
