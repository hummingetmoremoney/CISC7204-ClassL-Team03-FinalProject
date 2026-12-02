# Codebook — California 2024 Point-in-Time and Housing Inventory Counts

CISC7204 Team 03 · Class L. This codebook explains every variable used in the analysis, the decisions behind the derived fields, and the three accounting problems a reader should know about before trusting any number.

Source: U.S. Department of Housing and Urban Development, 2024 Annual Homeless Assessment Report Part 1 (Point-in-Time count taken in January 2024) and the 2024 Housing Inventory Count. Public domain.

Raw files, stored as downloaded:

- `data/raw/hud/2024/2007-2024-PIT-Counts-by-CoC.xlsb`
- `data/raw/hud/2024/2007-2024-HIC-Counts-by-CoC.xlsx`

---

## Unit of analysis

**One row = one Continuum of Care × one racial or ethnic group.** Every value is a headcount, not a person record.

HUD does not publish individual-level records for the Point-in-Time count. That single fact determines the method: instead of a person-level logistic regression, the models use a **grouped binomial** specification, where the response is the pair (sheltered count, unsheltered count) for each cell. This is the same likelihood as a person-level logit weighted by cell size, so the coefficients retain the usual odds-ratio interpretation — but the unit of inference is the cell, and standard errors are clustered on the CoC because cells inside one CoC share the same shelter system and the same count.

The veteran dimension present in our earlier draft was dropped by team decision on 2 November and does not appear in any file here.

---

## File 1 · `data/processed/coc_race_2024.csv`

308 rows = 44 CoCs × 7 groups. 251 of those cells have a non-zero count and enter the models.

| Field | Meaning | Values / range |
|---|---|---|
| `coc` | Continuum of Care code, the native HUD key | `CA-500` … `CA-614`, 44 in California |
| `coc_name` | CoC name as published | text |
| `count_type` | How the CoC conducted its count | `Sheltered and Unsheltered Count` / `Sheltered-Only Count` |
| `race` | Racial or ethnic group | White, Black, Latino, Asian, Native American, Multi-Racial, Other |
| `sheltered` | People in emergency shelter, transitional housing or safe haven | count |
| `unsheltered` | People in a place not meant for habitation | count |
| `total` | `sheltered + unsheltered` | count |

### How race was harmonised

HUD cross-tabulates race with Hispanic origin, so the same person can appear in "White Only" and in "Hispanic/Latino". Summing the "X Only" columns alone would lose every person who is both.

This analysis uses an **ethnicity-first rule**: anyone reported as Hispanic or Latino — of any race — is assigned to `Latino`; everyone else is assigned by race. The mapped source columns are:

| Source column in the PIT file | Assigned group |
|---|---|
| `White Only` | White |
| `Black, African American, or African Only` | Black |
| `Asian or Asian American Only` | Asian |
| `American Indian, Alaska Native, or Indigenous Only` | Native American |
| `Multi-Racial Only` | Multi-Racial |
| `Middle Eastern or North African Only` | Other |
| `Native Hawaiian or Other Pacific Islander Only` | Other |
| `… - Hispanic/Latino Only` and `… - and Hispanic/Latino` (summed across the race rows) | Latino |

`Other` merges Middle Eastern/North African with Native Hawaiian/Pacific Islander. The combined group is 1,800 people, 1.1% of the sample, and is not plotted in Figure 1 for that reason; it remains in the models.

The sum of the seven groups equals the published `Overall Homeless` total for every CoC that reports both sheltered and unsheltered counts. That identity is the check that the mapping is not double-counting.

### The 8.3% that cannot be classified

Statewide, 187,084 people were counted. 171,541 of them (91.7%) fall into one of the seven group cells. The remaining 15,543 (8.3%) are not missing at random: they are all inside the seven CoCs that reported sheltered counts only. Those seven CoCs account for 23,985 people, of whom only 8,442 (35.2%) were broken out by group.

So "8.3% unclassifiable" and "seven CoCs lack an unsheltered count" are the same problem described twice. After excluding those seven CoCs, the remaining 37 reconcile exactly and the group totals sum to 163,099 — the number used throughout the report, the figures and the slides.

---

## File 2 · `data/processed/coc_2024.csv`

44 rows = 44 CoCs, one row per CoC. This is where the CoC-level variables live, because they do not vary by group.

| Field | Meaning | Notes |
|---|---|---|
| `coc`, `coc_name`, `coc_category`, `count_type` | CoC identifiers and count method | as above |
| `unhoused_total` | PIT total for the CoC | denominator for the bed ratio |
| `ch_total`, `ch_sheltered`, `ch_unsheltered` | Chronically homeless counts | HUD definition requires a disabling condition; used as a robustness variable, never crossed with race |
| `ch_shelter_rate` | `ch_sheltered / ch_total` | rounded to 4 dp; missing where `ch_total = 0` |
| `beds_es_th_sh` | Year-round beds: ES + TH + SH | from the HIC |
| `beds_es`, `beds_th`, `beds_sh` | Component bed counts | kept for descriptive use |
| `bed_per_100_unhoused` | `beds_es_th_sh / unhoused_total × 100` | rounded to 2 dp |

### The bed ratio problem

`bed_per_100_unhoused` divides by `unhoused_total`, which is also the denominator of the outcome (`unsheltered / total`). A CoC with more beds per person mechanically has fewer people outside, so part of the strong negative slope in Figure 2 is arithmetic rather than behaviour.

The variable is retained because shelter capacity is the policy lever the project is about, and dropping it would dodge the research question. The caveat is written into the figure caption, the results memo and the report. No causal sentence is drawn from it.

---

## Three things worth knowing before quoting a number

1. **The CoC is not a county.** California has 58 counties but 44 CoCs; several counties contain more than one CoC, and some CoCs cross county lines. Any county-level merge would silently drop or double-count people, which is why the county plan from the proposal was abandoned.
2. **A zero is not always a zero.** For the seven sheltered-only CoCs, the unsheltered field is zero by construction, not because nobody slept outside. Eleven further group cells are genuinely zero after exclusion — those mean "no one from that group was counted outside in that CoC", which is a real value.
3. **The health dimension is thinner than the proposal promised.** The PIT file has no mental health or substance use fields anywhere in its 1,308 columns. Chronic homelessness is the closest available proxy, and it exists only at CoC level, so it cannot be crossed with race. This is a data limitation, not an analytical choice.

---

## Where each derived number comes from

| Number | Produced by | Appears in |
|---|---|---|
| 44 CoCs, 187,084 people, 91.7% classifiable | `code/01_build_dataset.py` | `outputs/qc/raw_check_2024.md`, README |
| 37 CoCs, 251 cells, 163,099 people | `code/02_analysis.py` | odds-ratio table, all figures |
| Odds ratios and 95% intervals (M1–M4) | `code/02_analysis.py` | `outputs/tables/logit_odds_ratios.csv`, Figure 4 |
| Spearman ρ = −0.92 | `code/02_analysis.py` | `outputs/tables/correlations_coc.csv`, Figure 2 |
| Interaction terms 0.93–1.16, all non-significant | `code/02_analysis.py` | `outputs/tables/logit_odds_ratios.csv`, Figure 3 |
| Sensitivity run with the seven CoCs reinstated | `code/02_analysis.py` | `outputs/tables/sensitivity_include_sheltered_only.csv` |

`analysis_pipeline.ipynb` runs all three scripts in order and prints these outputs inline, so any figure above can be traced back to the line that produced it.
