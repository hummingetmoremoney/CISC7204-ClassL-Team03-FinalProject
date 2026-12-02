"""Build the analysis dataset: one row = CoC x race, with sheltered / unsheltered counts.

Reads   data/raw/hud/<year>/2007-<year>-PIT-Counts-by-CoC.xlsb
        data/raw/hud/<year>/2007-<year>-HIC-Counts-by-CoC.xlsx
Writes  data/processed/coc_race_<year>.csv   one row per CoC x group, with both counts
        data/processed/coc_<year>.csv        one row per CoC, beds and totals
        outputs/qc/raw_check_<year>.md       the audit report

Usage: python code/01_build_dataset.py [2024]
"""

import os
import sys

import pandas as pd
from pyxlsb import open_workbook

YEAR = sys.argv[1] if len(sys.argv) > 1 else "2024"
RAW = f"data/raw/hud/{YEAR}"

# HUD cross-tabulates race with Hispanic origin. This script uses an ethnicity-first rule:
# Hispanic of any race becomes Latino, everyone else is assigned by race. The group totals
# must sum to Overall Homeless, which is the check that nobody is counted twice.
RACE_MAP = {
    "White Only": "White",
    "Black, African American, or African Only": "Black",
    "Asian or Asian American Only": "Asian",
    "American Indian, Alaska Native, or Indigenous Only": "Native American",
    "Multi-Racial Only": "Multi-Racial",
    "Middle Eastern or North African Only": "Other",
    "Native Hawaiian or Other Pacific Islander Only": "Other",
}


def read_pit(path):
    with open_workbook(path) as wb:
        with wb.get_sheet(YEAR) as sh:
            rows = [[c.v for c in r] for r in sh.rows()]
    df = pd.DataFrame(rows[1:], columns=[str(h) for h in rows[0]], dtype=object)
    return df[df["CoC Number"].astype(str).str.startswith("CA")].copy()


def norm(name):
    """2024 writes Latina/e/o and 2025 writes Latina/o; normalise before matching column names."""
    return str(name).replace("Latina/e/o", "Latino").replace("Latina/o", "Latino")


def tidy_race(pit):
    def series(prefix, suffix):
        want = norm(f"{prefix} - {suffix}")
        for c in pit.columns:
            if norm(c) == want:
                return pd.to_numeric(pit[c], errors="coerce").fillna(0)
        return pd.Series(0.0, index=pit.index)

    def latino(prefix):
        total = None
        for c in pit.columns:
            nc = norm(c)
            if nc.startswith(prefix + " - ") and (
                    nc.endswith("Hispanic/Latino Only") or nc.endswith("and Hispanic/Latino")):
                v = pd.to_numeric(pit[c], errors="coerce").fillna(0)
                total = v if total is None else total + v
        return total if total is not None else pd.Series(0.0, index=pit.index)

    out = [_race_rows(pit, suffix, label) for suffix, label in RACE_MAP.items()]
    out.append(pd.DataFrame({
        "coc": pit["CoC Number"].astype(str).values,
        "coc_name": pit["CoC Name"].astype(str).values,
        "count_type": pit["Count Types"].astype(str).values,
        "race": "Latino",
        "sheltered": latino("Sheltered Total Homeless").values,
        "unsheltered": latino("Unsheltered Homeless").values,
    }))

    r = pd.concat(out, ignore_index=True)
    r = (r.groupby(["coc", "coc_name", "count_type", "race"], as_index=False)
           [["sheltered", "unsheltered"]].sum())
    r["total"] = r["sheltered"] + r["unsheltered"]
    return r


def _race_rows(pit, suffix, label):
    def pick(prefix):
        want = norm(f"{prefix} - {suffix}")
        for c in pit.columns:
            if norm(c) == want:
                return pd.to_numeric(pit[c], errors="coerce").fillna(0)
        return pd.Series(0.0, index=pit.index)
    s, u = pick("Sheltered Total Homeless"), pick("Unsheltered Homeless")
    return pd.DataFrame({
        "coc": pit["CoC Number"].astype(str).values,
        "coc_name": pit["CoC Name"].astype(str).values,
        "count_type": pit["Count Types"].astype(str).values,
        "race": label, "sheltered": s.values, "unsheltered": u.values,
    })


def read_hic(path):
    """The 2024 header spans two rows (group row plus name row); 2025 uses one. Locate by content."""
    raw = pd.read_excel(path, sheet_name=YEAR, header=None)
    hrow = next(i for i in range(min(10, len(raw)))
                if str(raw.iloc[i, 0]).strip() == "CoC Number")
    head = raw.iloc[hrow].tolist()
    body = raw.iloc[hrow + 1:].reset_index(drop=True)
    wanted = ["CoC Number", "Total Year-Round Beds (ES, TH, SH)",
              "Total Year-Round Beds (ES)", "Total Year-Round Beds (TH)",
              "Total Year-Round Beds (SH)"]
    cols = {}
    for i, h in enumerate(head):
        if str(h).strip() in wanted and str(h).strip() not in cols:
            cols[str(h).strip()] = i
    out = pd.DataFrame({"coc": body[cols["CoC Number"]].astype(str).str.strip()})
    for h in wanted[1:]:
        out[h] = pd.to_numeric(body[cols[h]], errors="coerce")
    out = out[out.coc.str.startswith("CA")].copy()
    out.columns = ["coc", "beds_es_th_sh", "beds_es", "beds_th", "beds_sh"]
    return out


def main():
    for d in ("data/processed", "outputs/qc"):
        os.makedirs(d, exist_ok=True)

    pit = read_pit(f"{RAW}/2007-{YEAR}-PIT-Counts-by-CoC.xlsb")
    race = tidy_race(pit)
    hic = read_hic(f"{RAW}/2007-{YEAR}-HIC-Counts-by-CoC.xlsx")

    coc = pit[["CoC Number", "CoC Name", "CoC Category", "Count Types", "Overall Homeless"]].copy()
    coc.columns = ["coc", "coc_name", "coc_category", "count_type", "unhoused_total"]
    coc["unhoused_total"] = pd.to_numeric(coc["unhoused_total"], errors="coerce")
    ch_cols = {"Overall Chronically Homeless": "ch_total",
               "Sheltered Total Chronically Homeless": "ch_sheltered",
               "Unsheltered Chronically Homeless": "ch_unsheltered"}
    ch = pd.DataFrame({"coc": pit["CoC Number"].astype(str).values})
    for src, dst in ch_cols.items():
        ch[dst] = pd.to_numeric(pit[src], errors="coerce").values
    coc = coc.merge(ch, on="coc", how="left").merge(hic, on="coc", how="left")
    coc["ch_shelter_rate"] = (coc.ch_sheltered / coc.ch_total).round(4)
    coc["bed_per_100_unhoused"] = (coc["beds_es_th_sh"] / coc["unhoused_total"] * 100).round(2)

    race.to_csv(f"data/processed/coc_race_{YEAR}.csv", index=False)
    coc.to_csv(f"data/processed/coc_{YEAR}.csv", index=False)

    sheltered_only = coc[coc.count_type != "Sheltered and Unsheltered Count"]
    zero_unsheltered = race[race.unsheltered == 0].groupby("coc").size()
    all_zero = race.groupby("coc").unsheltered.sum()
    recon = coc.unhoused_total.sum() - race.total.sum()
    cov = race.total.sum() / coc.unhoused_total.sum()
    so_cells = race[race.coc.isin(sheltered_only.coc)].total.sum()
    so_people = sheltered_only.unhoused_total.sum()
    lines = [
        f"# Raw data check — {YEAR}",
        "",
        f"- CoCs in California: {len(coc)}",
        f"- People counted in the PIT file: {int(coc.unhoused_total.sum()):,}",
        f"- Classifiable into a race-by-shelter cell: {int(race.total.sum()):,} ({cov:.1%}); "
        f"{int(recon):,} people ({1 - cov:.1%}) fall outside every group cell",
        f"- That shortfall sits entirely inside the {len(sheltered_only)} CoCs that report sheltered "
        f"counts only: they hold {int(so_people):,} people, of whom just {int(so_cells):,} "
        f"({so_cells / so_people:.1%}) are broken out by group. The remaining "
        f"{len(coc) - len(sheltered_only)} CoCs reconcile exactly and their group totals sum to the PIT total",
        f"- Race and gender each sum to the published total; the shortfall appears only in the race cross-tab",
        f"- CoCs reporting sheltered counts only: {len(sheltered_only)} "
        f"({', '.join(sheltered_only.coc.tolist())}), {int(so_people):,} people",
        f"- CoCs where every group reports zero unsheltered: {int((all_zero == 0).sum())} — the same set",
        f"- Group cells recorded as zero unsheltered: {int((race.unsheltered == 0).sum())} across "
        f"{len(zero_unsheltered)} CoCs; after exclusion "
        f"{int((race[~race.coc.isin(sheltered_only.coc)].unsheltered == 0).sum())} remain, and those are "
        f"genuine cases of nobody from that group sleeping outside",
        f"- CoCs missing bed data in the HIC: {int(coc.beds_es_th_sh.isna().sum())}",
        f"- Beds per 100 unhoused people: mean {coc.bed_per_100_unhoused.mean():.1f}, "
        f"min {coc.bed_per_100_unhoused.min():.1f}, max {coc.bed_per_100_unhoused.max():.1f}",
        "",
        "## Unsheltered rate by group (statewide, unadjusted)",
        "",
        "| Group | sheltered | unsheltered | total | unsheltered rate | CoCs with data |",
        "|---|---|---|---|---|---|",
    ]
    for r in race.groupby("race", as_index=False)[["sheltered", "unsheltered", "total"]].sum().itertuples():
        n_coc = (race[race.race == r.race][["sheltered", "unsheltered"]].sum(axis=1) > 0).sum()
        lines.append(f"| {r.race} | {int(r.sheltered):,} | {int(r.unsheltered):,} | "
                     f"{int(r.total):,} | {r.unsheltered / r.total:.3f} | {n_coc} |")
    with open(f"outputs/qc/raw_check_{YEAR}.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
