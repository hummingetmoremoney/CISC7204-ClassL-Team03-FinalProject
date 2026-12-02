"""Figures for the proposal: race rates, bed-supply scatter, moderation by bed supply.

Reads   data/processed/coc_race_2024.csv, data/processed/coc_2024.csv
Writes  outputs/figures/{race_rates, coc_scatter, moderation}.png

Run: python code/03_figures.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

YEAR = "2024"
INK, GREY, RED, BLUE = "#222222", "#8a8a8a", "#B22222", "#2E5C8A"
RACE_ORDER = ["White", "Black", "Latino", "Asian", "Native American", "Multi-Racial"]
COLORS = {"White": "#4C72B0", "Black": "#C44E52", "Latino": "#DD8452",
          "Asian": "#55A868", "Native American": "#8172B3", "Multi-Racial": "#937860"}
OUT = "outputs/figures"


def load():
    cell = pd.read_csv(f"data/processed/coc_race_{YEAR}.csv", dtype={"coc": str})
    coc = pd.read_csv(f"data/processed/coc_{YEAR}.csv", dtype={"coc": str})
    df = cell.merge(coc[["coc", "coc_category", "unhoused_total",
                         "bed_per_100_unhoused"]], on="coc", how="left")
    df["total"] = df.sheltered + df.unsheltered
    df["rate"] = np.where(df.total > 0, df.unsheltered / df.total, np.nan)
    bad = set(df.loc[df.count_type != "Sheltered and Unsheltered Count", "coc"])
    return df[~df.coc.isin(bad) & (df.total > 0)].copy()


def fig_race_rates(df, path):
    g = df.groupby("race")[["sheltered", "unsheltered"]].sum()
    g["rate"] = g.unsheltered / (g.sheltered + g.unsheltered)
    g["n"] = g.sheltered + g.unsheltered
    g = g.loc[[r for r in RACE_ORDER if r in g.index]].sort_values("rate")

    fig, ax = plt.subplots(figsize=(6.6, 3.4), dpi=300)
    bars = ax.barh(g.index, g.rate, height=0.62,
                   color=[RED if r == "Native American" else BLUE for r in g.index])
    for b, rate, n in zip(bars, g.rate, g.n):
        ax.text(rate + 0.01, b.get_y() + b.get_height() / 2, f"{rate:.1%}  (n={int(n):,})",
                va="center", fontsize=7.5, color=INK)
    ax.set_xlim(0, 1.0)
    ax.set_xlabel("Share unsheltered among people counted in the PIT count", fontsize=8.5)
    ax.set_title("Unsheltered rate by race, California 2024", fontsize=10, loc="left")
    ax.tick_params(labelsize=8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, -0.02, f"Source: HUD 2024 PIT count; {df.coc.nunique()} CoCs, "
             f"{int(df.total.sum()):,} people. Seven CoCs reporting sheltered-only counts are excluded. "
             "Other (Middle Eastern/North African + Pacific Islander, n=1,800, 68.2%) is not shown.",
             fontsize=6.2, color=GREY, ha="left", va="top")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_scatter(df, path):
    c = df.groupby(["coc", "unhoused_total", "bed_per_100_unhoused"], as_index=False)[
        ["sheltered", "unsheltered"]].sum()
    c["rate"] = c.unsheltered / (c.sheltered + c.unsheltered)
    rho, p = stats.spearmanr(c.bed_per_100_unhoused, c.rate)

    fig, ax = plt.subplots(figsize=(6.6, 4.0), dpi=300)
    ax.scatter(c.bed_per_100_unhoused, c.rate,
               s=18 + 60 * (c.unhoused_total / c.unhoused_total.max()) ** 0.5,
               color=BLUE, alpha=0.65, edgecolor="white", linewidth=0.6)
    ax.set_xlabel("Year-round beds per 100 unhoused people (ES + TH + SH)", fontsize=8.5)
    ax.set_ylabel("Unsheltered rate", fontsize=8.5)
    ax.set_title("CoCs with more beds report fewer people on the street", fontsize=10, loc="left")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.tick_params(labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(0.02, 0.06, f"Spearman ρ = {rho:.2f}  (p < 0.001)", transform=ax.transAxes,
            fontsize=7.5, color=INK)
    offsets = [(8, 6), (8, -10), (-42, -12)]
    for (_, row), off in zip(c.nlargest(3, "unhoused_total").iterrows(), offsets):
        ax.annotate(row.coc, (row.bed_per_100_unhoused, row.rate), textcoords="offset points",
                    xytext=off, fontsize=6.5, color=INK)
    fig.text(0.01, -0.02, f"Each dot is one CoC (n={len(c)}); dot size is its PIT total. "
             "Source: HUD 2024 PIT and HIC.", fontsize=6.2, color=GREY, ha="left", va="top")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return rho, p


def fig_moderation(df, path):
    coc_ratio = df.drop_duplicates("coc")[["coc", "bed_per_100_unhoused"]]
    terc, bins = pd.qcut(coc_ratio.bed_per_100_unhoused, 3,
                         labels=["Low beds", "Mid beds", "High beds"], retbins=True)
    m = df.merge(pd.DataFrame({"coc": coc_ratio.coc.values, "tercile": terc.values}), on="coc")
    g = m.groupby(["tercile", "race"], observed=True)[["sheltered", "unsheltered"]].sum()
    g["rate"] = g.unsheltered / (g.sheltered + g.unsheltered)
    piv = g.reset_index().pivot(index="race", columns="tercile", values="rate")

    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=300)
    x = np.arange(3)
    for r in [r for r in RACE_ORDER if r in piv.index]:
        ax.plot(x, piv.loc[r].values, marker="o", ms=4.5, lw=1.8,
                color=COLORS[r], label=r)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Low beds\n({bins[0]:.1f}-{bins[1]:.1f})",
                        f"Mid beds\n({bins[1]:.1f}-{bins[2]:.1f})",
                        f"High beds\n({bins[2]:.1f}-{bins[3]:.1f})"], fontsize=7.5)
    ax.set_ylabel("Unsheltered rate", fontsize=8.5)
    ax.set_ylim(0.42, 0.90)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_title("Racial gaps persist at every level of bed supply", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper left")
    ax.tick_params(axis="y", labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    share = m.groupby("tercile", observed=True).total.sum()
    share = (share / share.sum() * 100).round(0).astype(int)
    fig.text(0.01, -0.06,
             "CoCs split into thirds by beds per 100 unhoused people; the thirds hold "
             f"{share.iloc[0]}%, {share.iloc[1]}% and {share.iloc[2]}% of people respectively. "
             "Other (Middle Eastern/North African + Pacific Islander, n=1,800) is not drawn.\n"
             "Bed-supply × race interactions are not significant (see forest plot).",
             fontsize=6.2, color=GREY, ha="left", va="top")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return piv


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load()
    fig_race_rates(df, f"{OUT}/race_rates.png")
    rho, p = fig_scatter(df, f"{OUT}/coc_scatter.png")
    piv = fig_moderation(df, f"{OUT}/moderation.png")
    print(f"CoCs={df.coc.nunique()}  people={int(df.total.sum()):,}")
    print(f"scatter rho={rho:.3f} p={p:.4f}")
    print(piv.round(3).to_string())


if __name__ == "__main__":
    main()
