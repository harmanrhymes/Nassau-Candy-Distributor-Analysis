"""Phase 8: Pareto and concentration analysis (product, division, factory, region, state)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config
from src.metrics import hhi

VALUE_COLS = {"revenue": "sales", "gross_profit": "gross_profit", "units": "units", "cost": "cost"}


def pareto(df: pd.DataFrame, by: str = "product_name", value: str = "revenue",
           threshold: float = config.PARETO_THRESHOLD) -> pd.DataFrame:
    """Sorted contribution table. `reaches_threshold_rank` marks the product that crosses
    the threshold; `in_threshold_set` includes it. Requires all values >= 0 (if losses
    ever occur, rank on positive contributors and report losses separately)."""
    col = VALUE_COLS[value]
    t = df.groupby(by, observed=True)[col].sum().sort_values(ascending=False).reset_index()
    t.columns = [by, value]
    if (t[value] < 0).any():
        raise ValueError("Negative contributions: use positive-contributor Pareto (see docs)")
    total = t[value].sum()
    t["rank"] = np.arange(1, len(t) + 1)
    t["share_pct"] = 100 * t[value] / total if total > 0 else np.nan
    t["cumulative_pct"] = t["share_pct"].cumsum()
    prev = t["cumulative_pct"].shift(fill_value=0)
    t["in_threshold_set"] = prev < 100 * threshold - 1e-9
    return t


def pareto_summary(df: pd.DataFrame, by: str = "product_name",
                   threshold: float = config.PARETO_THRESHOLD) -> pd.DataFrame:
    rows = []
    for v in VALUE_COLS:
        p = pareto(df, by, v, threshold)
        n_req = int(p["in_threshold_set"].sum())
        rows.append({"level": by, "measure": v, "items": len(p),
                     "items_to_reach_threshold": n_req,
                     "pct_of_items": 100 * n_req / len(p),
                     "cumulative_pct_at_cutoff": float(p.loc[n_req - 1, "cumulative_pct"]),
                     "items_in_set": "; ".join(p.loc[: n_req - 1, by].astype(str)),
                     "top1_share_pct": float(p["share_pct"].iloc[0]),
                     "top3_share_pct": float(p["share_pct"].head(3).sum()),
                     "top5_share_pct": float(p["share_pct"].head(5).sum()),
                     "hhi": hhi(p[v]), "hhi_points": 10000 * hhi(p[v]),
                     "equal_share_hhi": 1 / len(p),
                     "effective_number": 1 / hhi(p[v])})
    return pd.DataFrame(rows)


def concentration_all_levels(df: pd.DataFrame) -> pd.DataFrame:
    levels = ["product_name", "division", "factory", "region", "country_region", "state_province"]
    return pd.concat([pareto_summary(df, lvl) for lvl in levels], ignore_index=True)
