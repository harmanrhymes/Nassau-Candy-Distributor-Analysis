"""KPI library: the single source of every financial metric (KPI_DICTIONARY.md).

Rules: ratios are ratios of sums; denominators <= 0 return NaN; margins are
returned in percent (0-100) and changes in percentage points.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config

SUM_COLS = {"revenue": "sales", "cost": "cost", "gross_profit": "gross_profit", "units": "units"}


def safe_div(num, den):
    """Element-wise division returning NaN where the denominator is <= 0 or missing."""
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    return out if out.ndim else float(out)


def add_ratios(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
    t["gross_margin_pct"] = 100 * safe_div(t["gross_profit"], t["revenue"])
    t["gross_profit_per_unit"] = safe_div(t["gross_profit"], t["units"])
    t["avg_selling_price"] = safe_div(t["revenue"], t["units"])
    t["cost_per_unit"] = safe_div(t["cost"], t["units"])
    t["cost_to_revenue_pct"] = 100 * safe_div(t["cost"], t["revenue"])
    t["price_to_cost_ratio"] = safe_div(t["avg_selling_price"], t["cost_per_unit"])
    return t


def summarize(df: pd.DataFrame, by: str | list[str] | None = None) -> pd.DataFrame:
    """KPIs 1-5, 8-10 at any aggregation level (None = company total, one row)."""
    agg = {k: (v, "sum") for k, v in SUM_COLS.items()}
    # Works on transactions (one row = one record) or on the pre-aggregated
    # dashboard fact table, which carries a `records` count column.
    agg["records"] = ("records", "sum") if "records" in df else ("sales", "size")
    if by is None:
        t = pd.DataFrame({k: [df[v].sum()] for k, v in SUM_COLS.items()})
        t["records"] = df["records"].sum() if "records" in df else len(df)
    else:
        t = df.groupby(by, observed=True, dropna=False).agg(**agg).reset_index()
    return add_ratios(t)


def company_kpis(df: pd.DataFrame) -> dict:
    s = summarize(df).iloc[0].to_dict()
    s.update({
        "products": df["product_id"].nunique(),
        "order_id_keys": df["order_id"].nunique(),
        "customer_ids": df["customer_id"].nunique(),
        "gp_check_sales_minus_cost": df["sales"].sum() - df["cost"].sum(),
    })
    return s


def add_contribution(t: pd.DataFrame, denominators: dict | None = None,
                     suffix: str = "") -> pd.DataFrame:
    """KPIs 6, 7, 12. Denominators default to the totals of `t` itself (selected portfolio).
    Pass company totals in `denominators` for share-of-company columns."""
    t = t.copy()
    den = denominators or {k: t[k].sum() for k in ["revenue", "gross_profit", "cost", "units"]}
    for k in ["revenue", "gross_profit", "cost", "units"]:
        t[f"{k}_contribution_pct{suffix}"] = 100 * safe_div(t[k], den[k])
    t[f"contribution_gap_pp{suffix}"] = (t[f"gross_profit_contribution_pct{suffix}"]
                                         - t[f"revenue_contribution_pct{suffix}"])
    return t


def periodic_margins(df: pd.DataFrame, by: str | None, freq: str = "M") -> pd.DataFrame:
    """Weighted gross margin per period (only periods with sales > 0 have a margin)."""
    col = {"M": "order_month", "Q": "order_quarter", "Y": "order_year"}[freq]
    keys = [col] if by is None else [by, col]
    return summarize(df, keys)


def margin_volatility(df: pd.DataFrame, by: str | None = None, freq: str = "M",
                      min_periods: int = config.MIN_PERIODS_FOR_VOLATILITY) -> pd.DataFrame:
    """KPI 11: sample std (ddof=1) of periodic weighted margins, in percentage points.
    Values below MARGIN_TOL_PP are reported as exactly 0 (floating-point noise)."""
    pm = periodic_margins(df, by, freq)
    pm = pm[pm["revenue"] > 0]
    grp = pm.groupby(by) if by else pm.assign(_all="company").groupby("_all")
    out = grp["gross_margin_pct"].agg(periods="count", margin_mean_pct="mean",
                                      margin_min_pct="min", margin_max_pct="max",
                                      margin_volatility_pp=lambda s: s.std(ddof=1))
    out["margin_volatility_pp"] = out["margin_volatility_pp"].where(
        out["margin_volatility_pp"].abs() >= config.MARGIN_TOL_PP, 0.0)
    out["volatility_status"] = np.where(out["periods"] >= min_periods, "reported",
                                        "insufficient periods")
    out.loc[out["periods"] < min_periods, "margin_volatility_pp"] = np.nan
    return out.reset_index().rename(columns={"_all": "level"})


def hhi(values) -> float:
    """Herfindahl-Hirschman index on fractional shares (0-1 scale). Requires positive total."""
    v = np.asarray(values, dtype=float)
    total = v.sum()
    if total <= 0:
        return float("nan")
    return float(((v / total) ** 2).sum())


def growth_pct(current: float, previous: float) -> float:
    return float(100 * (current - previous) / previous) if previous > 0 else float("nan")
