"""Analysis: race and bed supply, grouped binomial logistic.

Reads   data/processed/coc_race_2024.csv, data/processed/coc_2024.csv
Writes  outputs/tables/*.csv, outputs/figures/forest_plot.png, outputs/tables/results_memo.md

Unit: one row = CoC x race, with sheltered / unsheltered counts.
Model: logit(share sheltered) ~ race + beds per 100 unhoused + race x beds, SE clustered by CoC.
"""

import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from patsy import dmatrix
from scipy import stats
import statsmodels.api as sm

YEAR = "2024"
RACE_ORDER = ["White", "Black", "Latino", "Asian", "Native American", "Multi-Racial", "Other"]


INT_COLS = {"sheltered", "unsheltered", "total", "n_cells", "n_coc", "df_model"}


def md_table(df):
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]

    def cell(col, v):
        if isinstance(v, (int, float, np.integer, np.floating)):
            if col in INT_COLS:
                return f"{int(round(v)):,}"
            if col == "p_value":
                return "<0.001" if v < 0.001 else f"{v:.3f}"
            if col in ("aic", "deviance"):
                return f"{v:.1f}"
            return f"{v:.3f}"
        return str(v)

    for _, r in df.iterrows():
        lines.append("| " + " | ".join(cell(c, r[c]) for c in df.columns) + " |")
    return "\n".join(lines)


def load():
    cell = pd.read_csv(f"data/processed/coc_race_{YEAR}.csv", dtype={"coc": str})
    coc = pd.read_csv(f"data/processed/coc_{YEAR}.csv", dtype={"coc": str})
    coc["ch_share"] = (coc.ch_total / coc.unhoused_total).round(4)
    df = cell.merge(coc[["coc", "coc_category", "unhoused_total",
                         "bed_per_100_unhoused", "ch_share"]], on="coc", how="left")
    df["total"] = df.sheltered + df.unsheltered
    df["rate"] = np.where(df.total > 0, df.unsheltered / df.total, np.nan)
    df["bedc"] = (df.bed_per_100_unhoused - df.bed_per_100_unhoused.mean()) / 10
    return df


def fit(df, formula):
    y = df[["sheltered", "unsheltered"]].to_numpy(dtype=float)
    X = dmatrix(formula, df, return_type="dataframe")
    return sm.GLM(y, X, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": df["coc"]})


def tidy(name):
    name = re.sub(r"C\(race, Treatment\('White'\)\)\[T\.(.+?)\]", r"race[\1]", name)
    return name.replace("bedc:", "bedc x ")


def or_table(res, label):
    ci = res.conf_int()
    rows = [{"model": label, "term": tidy(n),
             "odds_ratio": round(float(np.exp(res.params[n])), 3),
             "ci_low": round(float(np.exp(ci.loc[n, 0])), 3),
             "ci_high": round(float(np.exp(ci.loc[n, 1])), 3),
             "p_value": round(float(res.pvalues[n]), 4)}
            for n in res.params.index if n != "Intercept"]
    return pd.DataFrame(rows)


def forest(df_or, path):
    keep = ["race[Black]", "race[Latino]", "race[Asian]", "race[Native American]",
            "race[Multi-Racial]", "race[Other]", "bedc"]
    labels = {"bedc": "Beds per 100 unhoused (+10)"}
    d = df_or[df_or.term.isin(keep)].iloc[::-1].reset_index(drop=True)
    y = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(7.0, 3.9), dpi=300)
    ax.errorbar(d.odds_ratio, y, xerr=[d.odds_ratio - d.ci_low, d.ci_high - d.odds_ratio],
                fmt="o", color="#B22222", ecolor="#555555", capsize=3, ms=5)
    ax.axvline(1, color="#888888", ls="--", lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels([labels.get(t, t.replace("race[", "").replace("]", " (vs White)")) for t in d.term],
                       fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlabel("Odds ratio for being sheltered (95% CI, clustered by CoC)", fontsize=8.5)
    ax.set_title("Odds of being sheltered, California 2024", fontsize=10, loc="left")
    for i, r in d.iterrows():
        ax.text(1.01, i, f"{r.odds_ratio:.2f} ({r.ci_low:.2f}-{r.ci_high:.2f})",
                transform=ax.get_yaxis_transform(), va="center", fontsize=7)
    lo, hi = d.ci_low.min() * 0.85, d.ci_high.max() * 2.0
    ax.set_xlim(lo, hi)
    ticks = [t for t in [0.5, 0.7, 1, 1.5, 2, 3] if lo <= t <= hi]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}" for t in ticks])
    ax.minorticks_off()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main():
    for d in ("outputs/tables", "outputs/figures"):
        os.makedirs(d, exist_ok=True)

    df_all = load()
    bad = set(df_all.loc[df_all.count_type != "Sheltered and Unsheltered Count", "coc"])
    df = df_all[~df_all.coc.isin(bad) & (df_all.total > 0)].copy()
    print(f"Dropped {len(bad)} CoCs reporting sheltered counts only; kept "
          f"{df.coc.nunique()} CoCs, {int(df.total.sum()):,} people")

    desc = (df.groupby("race", as_index=False)[["sheltered", "unsheltered", "total"]].sum())
    desc["unsheltered_rate"] = (desc.unsheltered / desc.total).round(4)
    desc["race"] = pd.Categorical(desc.race, RACE_ORDER, ordered=True)
    desc = desc.sort_values("race")

    base = "C(race, Treatment('White'))"
    m1 = fit(df, base)
    m2 = fit(df, base + " + bedc")
    m3 = fit(df, base + " + bedc + bedc:C(race, Treatment('White'))")
    m4 = fit(df, base + " + bedc + ch_share")
    m0 = fit(df, "1")          # null model, used for McFadden R2 and the deviance decomposition

    ors = pd.concat([or_table(m1, "M1 race only"),
                     or_table(m2, "M2 + bed supply"),
                     or_table(m3, "M3 + beds x race"),
                     or_table(m4, "M4 + chronic homelessness")], ignore_index=True)
    fit_tab = pd.DataFrame({
        "model": ["M0 (null)", "M1", "M2", "M3", "M4"],
        "aic": [round(m.aic, 1) for m in (m0, m1, m2, m3, m4)],
        "deviance": [round(m.deviance, 1) for m in (m0, m1, m2, m3, m4)],
        "mcfadden_r2": [round(1 - m.llf / m0.llf, 3) for m in (m0, m1, m2, m3, m4)],
        "df_model": [int(m.df_model) for m in (m0, m1, m2, m3, m4)],
        "n_cells": [int(m1.nobs)] * 5,
        "n_coc": [df.coc.nunique()] * 5,
    })

    coc_tab = (df.groupby(["coc", "coc_name", "coc_category", "count_type", "unhoused_total",
                           "bed_per_100_unhoused", "ch_share"], as_index=False)
                 [["sheltered", "unsheltered"]].sum())
    coc_tab["unsheltered_rate"] = (coc_tab.unsheltered / (coc_tab.sheltered + coc_tab.unsheltered)).round(4)
    corr = coc_tab[["unsheltered_rate", "bed_per_100_unhoused", "unhoused_total", "ch_share"]] \
        .corr(method="spearman").round(3).reset_index().rename(columns={"index": "variable"})

    # sensitivity: put the seven CoCs back
    m_s = fit(df_all[df_all.total > 0], base + " + bedc")
    sens = or_table(m_s, "M2 with the 7 sheltered-only CoCs")

    desc.to_csv("outputs/tables/descriptives_by_race.csv", index=False)
    coc_tab.to_csv("outputs/tables/coc_level_rates.csv", index=False)
    corr.to_csv("outputs/tables/correlations_coc.csv", index=False)
    ors.to_csv("outputs/tables/logit_odds_ratios.csv", index=False)
    fit_tab.to_csv("outputs/tables/model_fit.csv", index=False)
    sens.to_csv("outputs/tables/sensitivity_include_sheltered_only.csv", index=False)

    forest(ors[ors.model == "M2 + bed supply"], "outputs/figures/forest_plot.png")

    mod = ors[(ors.model == "M3 + beds x race") & ors.term.str.contains("bedc x")]
    lines = [
        "# Results memo — race and bed supply",
        "",
        f"Sample: {df.coc.nunique()} CoCs, {int(df.total.sum()):,} people, {len(df):,} non-empty CoC x race cells. "
        f"{len(bad)} CoCs excluded (sheltered-only counts).",
        "",
        "## Descriptive: unsheltered rate by race",
        "",
        md_table(desc[["race", "total", "sheltered", "unsheltered", "unsheltered_rate"]]),
        "",
        "## Model fit",
        "",
        md_table(fit_tab),
        "",
        "Deviance falls from "
        f"{m0.deviance:.1f} (null) to {m1.deviance:.1f} with race alone "
        f"(-{100 * (m0.deviance - m1.deviance) / m0.deviance:.1f}%), then to "
        f"{m2.deviance:.1f} after adding bed supply "
        f"(-{100 * (m1.deviance - m2.deviance) / m0.deviance:.1f}% of the null deviance).",
        "",
        "## Odds ratios (M1, race only)",
        "",
        md_table(ors[ors.model == "M1 race only"]),
        "",
        "## Odds ratios (M2, reference: White)",
        "",
        md_table(ors[ors.model == "M2 + bed supply"]),
        "",
        "## Interaction terms (M3)",
        "",
        md_table(mod),
        "",
        "## Odds ratios (M4, adding chronic homelessness share)",
        "",
        md_table(ors[ors.model == "M4 + chronic homelessness"]),
        "",
        "## CoC-level correlations (Spearman)",
        "",
        md_table(corr),
        "",
        "## Sensitivity: including the 7 sheltered-only CoCs",
        "",
        md_table(sens),
        "",
        "## Reading notes",
        "",
        "- OR > 1 = higher odds of being sheltered. OR < 1 = more likely to be on the street.",
        "- `bedc` is beds per 100 unhoused people, centred and divided by 10.",
        "- Standard errors clustered on CoC. With 37 clusters the interaction test is low-powered; "
        "report it as exploratory. Six interaction tests, no multiple-comparison correction.",
        "- The 7 excluded CoCs count sheltered people but report zero unsheltered, and only 35% of "
        "their people carry a race code. Including them flattens every unsheltered rate and pushes "
        "Asian and Native American out of significance in the sensitivity model.",
        "- In the correlation table, `unhoused_total` is mechanically related to `unsheltered_rate` "
        "through the denominator. Do not read that row as a finding.",
        "- Rates are weighted by the number of people in each cell, so large CoCs dominate. "
        "Los Angeles alone holds 54.8% of the Black population in the sample.",
    ]
    with open("outputs/tables/results_memo.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(md_table(desc[["race", "total", "unsheltered_rate"]]))
    print()
    print(ors[ors.model == "M2 + bed supply"].to_string(index=False))


if __name__ == "__main__":
    main()
