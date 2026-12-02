# Results memo — race and bed supply

Sample: 37 CoCs, 163,099 people, 251 non-empty CoC x race cells. 7 CoCs excluded (sheltered-only counts).

## Descriptive: unsheltered rate by race

| race | total | sheltered | unsheltered | unsheltered_rate |
|---|---|---|---|---|
| White | 50,195 | 14,202 | 35,993 | 0.717 |
| Black | 38,612 | 16,048 | 22,564 | 0.584 |
| Latino | 60,700 | 20,603 | 40,097 | 0.661 |
| Asian | 3,110 | 1,026 | 2,084 | 0.670 |
| Native American | 3,525 | 737 | 2,788 | 0.791 |
| Multi-Racial | 5,157 | 1,480 | 3,677 | 0.713 |
| Other | 1,800 | 572 | 1,228 | 0.682 |

## Model fit

| model | aic | deviance | mcfadden_r2 | df_model | n_cells | n_coc |
|---|---|---|---|---|---|---|
| M0 (null) | 10357.1 | 9170.8 | 0.000 | 0 | 251 | 37 |
| M1 | 8316.7 | 7118.4 | 0.198 | 6 | 251 | 37 |
| M2 | 4057.5 | 2857.1 | 0.610 | 7 | 251 | 37 |
| M3 | 4013.9 | 2801.5 | 0.615 | 13 | 251 | 37 |
| M4 | 4050.7 | 2848.4 | 0.611 | 8 | 251 | 37 |

Deviance falls from 9170.8 (null) to 7118.4 with race alone (-22.4%), then to 2857.1 after adding bed supply (-46.5% of the null deviance).

## Odds ratios (M1, race only)

| model | term | odds_ratio | ci_low | ci_high | p_value |
|---|---|---|---|---|---|
| M1 race only | race[Asian] | 1.248 | 0.995 | 1.565 | 0.056 |
| M1 race only | race[Black] | 1.802 | 1.487 | 2.186 | <0.001 |
| M1 race only | race[Latino] | 1.302 | 1.171 | 1.448 | <0.001 |
| M1 race only | race[Multi-Racial] | 1.020 | 0.625 | 1.666 | 0.937 |
| M1 race only | race[Native American] | 0.670 | 0.554 | 0.810 | <0.001 |
| M1 race only | race[Other] | 1.181 | 0.860 | 1.621 | 0.305 |

## Odds ratios (M2, reference: White)

| model | term | odds_ratio | ci_low | ci_high | p_value |
|---|---|---|---|---|---|
| M2 + bed supply | race[Asian] | 1.237 | 1.026 | 1.492 | 0.026 |
| M2 + bed supply | race[Black] | 1.999 | 1.658 | 2.410 | <0.001 |
| M2 + bed supply | race[Latino] | 1.379 | 1.240 | 1.533 | <0.001 |
| M2 + bed supply | race[Multi-Racial] | 1.028 | 0.642 | 1.648 | 0.907 |
| M2 + bed supply | race[Native American] | 0.713 | 0.593 | 0.858 | <0.001 |
| M2 + bed supply | race[Other] | 1.083 | 0.770 | 1.524 | 0.645 |
| M2 + bed supply | bedc | 1.493 | 1.406 | 1.585 | <0.001 |

## Interaction terms (M3)

| model | term | odds_ratio | ci_low | ci_high | p_value |
|---|---|---|---|---|---|
| M3 + beds x race | bedc x race[Asian] | 1.018 | 0.845 | 1.226 | 0.855 |
| M3 + beds x race | bedc x race[Black] | 0.947 | 0.824 | 1.088 | 0.439 |
| M3 + beds x race | bedc x race[Latino] | 1.044 | 0.934 | 1.165 | 0.450 |
| M3 + beds x race | bedc x race[Multi-Racial] | 1.157 | 0.799 | 1.676 | 0.441 |
| M3 + beds x race | bedc x race[Native American] | 0.933 | 0.802 | 1.087 | 0.373 |
| M3 + beds x race | bedc x race[Other] | 1.143 | 0.844 | 1.549 | 0.388 |

## Odds ratios (M4, adding chronic homelessness share)

| model | term | odds_ratio | ci_low | ci_high | p_value |
|---|---|---|---|---|---|
| M4 + chronic homelessness | race[Asian] | 1.240 | 1.026 | 1.499 | 0.026 |
| M4 + chronic homelessness | race[Black] | 2.011 | 1.655 | 2.443 | <0.001 |
| M4 + chronic homelessness | race[Latino] | 1.385 | 1.245 | 1.541 | <0.001 |
| M4 + chronic homelessness | race[Multi-Racial] | 1.030 | 0.645 | 1.647 | 0.900 |
| M4 + chronic homelessness | race[Native American] | 0.710 | 0.588 | 0.858 | <0.001 |
| M4 + chronic homelessness | race[Other] | 1.083 | 0.770 | 1.524 | 0.645 |
| M4 + chronic homelessness | bedc | 1.483 | 1.395 | 1.576 | <0.001 |
| M4 + chronic homelessness | ch_share | 0.788 | 0.390 | 1.593 | 0.507 |

## CoC-level correlations (Spearman)

| variable | unsheltered_rate | bed_per_100_unhoused | unhoused_total | ch_share |
|---|---|---|---|---|
| unsheltered_rate | 1.000 | -0.917 | 0.249 | -0.020 |
| bed_per_100_unhoused | -0.917 | 1.000 | -0.118 | -0.051 |
| unhoused_total | 0.249 | -0.118 | 1.000 | 0.330 |
| ch_share | -0.020 | -0.051 | 0.330 | 1.000 |

## Sensitivity: including the 7 sheltered-only CoCs

| model | term | odds_ratio | ci_low | ci_high | p_value |
|---|---|---|---|---|---|
| M2 with the 7 sheltered-only CoCs | race[Asian] | 1.284 | 0.984 | 1.677 | 0.066 |
| M2 with the 7 sheltered-only CoCs | race[Black] | 1.781 | 1.419 | 2.234 | <0.001 |
| M2 with the 7 sheltered-only CoCs | race[Latino] | 1.359 | 1.170 | 1.578 | <0.001 |
| M2 with the 7 sheltered-only CoCs | race[Multi-Racial] | 1.031 | 0.666 | 1.596 | 0.893 |
| M2 with the 7 sheltered-only CoCs | race[Native American] | 0.793 | 0.628 | 1.003 | 0.053 |
| M2 with the 7 sheltered-only CoCs | race[Other] | 1.028 | 0.727 | 1.452 | 0.877 |
| M2 with the 7 sheltered-only CoCs | bedc | 1.467 | 1.207 | 1.782 | <0.001 |

## Reading notes

- OR > 1 = higher odds of being sheltered. OR < 1 = more likely to be on the street.
- `bedc` is beds per 100 unhoused people, centred and divided by 10.
- Standard errors clustered on CoC. With 37 clusters the interaction test is low-powered; report it as exploratory. Six interaction tests, no multiple-comparison correction.
- The 7 excluded CoCs count sheltered people but report zero unsheltered, and only 35% of their people carry a race code. Including them flattens every unsheltered rate and pushes Asian and Native American out of significance in the sensitivity model.
- In the correlation table, `unhoused_total` is mechanically related to `unsheltered_rate` through the denominator. Do not read that row as a finding.
- Rates are weighted by the number of people in each cell, so large CoCs dominate. Los Angeles alone holds 54.8% of the Black population in the sample.
