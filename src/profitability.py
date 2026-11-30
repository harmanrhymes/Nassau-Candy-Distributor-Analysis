"""Phases 5-7 and 9: product and division profitability, matrix, risk flags, review rules.

All thresholds are analytical assumptions (DECISION_LOG D-06, D-07), not company policy.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config
from src.metrics import add_contribution, margin_volatility, summarize

PRODUCT_KEYS = ["product_id", "product_name", "division", "factory"]


def risk_band(margin_pct, benchmark_pct: float, critical: float = 15.0, high: float = 30.0):
    m = np.asarray(margin_pct, dtype=float)
    return np.select([np.isnan(m), m < critical, m < high, m < benchmark_pct],
                     ["n/a", "Critical", "High risk", "Moderate"], "Strong")


def product_table(df: pd.DataFrame, company: pd.DataFrame | None = None,
                  benchmark_pct: float | None = None, critical: float = 15.0,
                  high: float = 30.0, revenue_threshold: str | float = "median",
                  margin_threshold: float | None = None) -> pd.DataFrame:
    """Consolidated product profitability table.

    df       : transactions in the selected portfolio (after filters)
    company  : complete-company transactions for share-of-company columns (default df)
    benchmark: weighted margin of the selected portfolio unless given
    """
    company = df if company is None else company
    t = summarize(df, PRODUCT_KEYS)
    if "order_id" in df:
        t["order_id_keys"] = t["product_id"].map(df.groupby("product_id")["order_id"].nunique())
    t = add_contribution(t)  # share of selected portfolio
    comp_tot = summarize(company).iloc[0]
    t = add_contribution(t, {k: comp_tot[k] for k in ["revenue", "gross_profit", "cost", "units"]},
                         suffix="_of_company")
    bench = (100 * df["gross_profit"].sum() / df["sales"].sum()) if benchmark_pct is None else benchmark_pct
    for col, name in [("revenue", "revenue_rank"), ("units", "units_rank"),
                      ("gross_profit", "gross_profit_rank"), ("gross_margin_pct", "gross_margin_rank"),
                      ("gross_profit_per_unit", "gp_per_unit_rank")]:
        t[name] = t[col].rank(ascending=False, method="min").astype(int)
    vol = margin_volatility(df, "product_id")
    t = t.merge(vol[["product_id", "periods", "margin_volatility_pp", "volatility_status"]],
                on="product_id", how="left").rename(columns={"periods": "active_months"})
    t["margin_risk"] = risk_band(t["gross_margin_pct"], bench, critical, high)
    t = add_matrix(t, revenue_threshold, bench if margin_threshold is None else margin_threshold)
    t = add_review_flags(t, bench)
    return t.sort_values("gross_profit", ascending=False).reset_index(drop=True)


def add_matrix(t: pd.DataFrame, revenue_threshold: str | float = "median",
               margin_threshold: float = 0.0) -> pd.DataFrame:
    """2x2 revenue x margin segmentation. 'High revenue' = strictly above the threshold."""
    t = t.copy()
    rt = {"median": t["revenue"].median(), "mean": t["revenue"].mean()}.get(
        revenue_threshold, revenue_threshold)
    hi_r = t["revenue"] > rt
    hi_m = t["gross_margin_pct"] >= margin_threshold
    t["matrix_segment"] = np.select(
        [hi_r & hi_m, hi_r & ~hi_m, ~hi_r & hi_m], ["High revenue / high margin",
         "High revenue / low margin", "Low revenue / high margin"], "Low revenue / low margin")
    t["matrix_action"] = t["matrix_segment"].map({
        "High revenue / high margin": "Protect and prioritise",
        "High revenue / low margin": "Investigate pricing or cost efficiency",
        "Low revenue / high margin": "Test expansion opportunities",
        "Low revenue / low margin": "Strategic portfolio review"})
    t.attrs.update(revenue_threshold=float(rt), margin_threshold=float(margin_threshold))
    return t


def add_review_flags(t: pd.DataFrame, benchmark_pct: float,
                     gap_pp: float = config.MATERIAL_MARGIN_GAP_PP,
                     min_records: int = config.MIN_RECORDS_FOR_REVIEW) -> pd.DataFrame:
    """Transparent review rules (D-22). A flag means 'investigate', never 'act'."""
    t = t.copy()
    t["margin_gap_to_benchmark_pp"] = t["gross_margin_pct"] - benchmark_pct
    # GP the product would add if it earned the benchmark margin on its current revenue
    t["margin_gap_value"] = (t["revenue"] * (benchmark_pct - t["gross_margin_pct"]) / 100).clip(lower=0)
    enough = t["records"] >= min_records
    t["evidence"] = np.where(enough, "Sufficient", "Insufficient (<%d rows)" % min_records)
    t["flag_repricing_review"] = enough & t["margin_risk"].isin(["Critical", "High risk"])
    t["flag_cost_review"] = enough & (t["margin_gap_to_benchmark_pp"] <= -gap_pp) & (
        t["cost_contribution_pct_of_company"] >= 1.0)
    t["flag_portfolio_review"] = (enough & t["matrix_segment"].str.startswith("Low revenue")
                                  & (t["gross_margin_pct"] < benchmark_pct)
                                  & (t["gross_profit_contribution_pct_of_company"] < 0.5))
    def cat(r):
        out = [n for f, n in [("flag_repricing_review", "Repricing review"),
                              ("flag_cost_review", "Cost renegotiation review"),
                              ("flag_portfolio_review", "Portfolio review")] if r[f]]
        if out:
            return "; ".join(out)
        return "Insufficient evidence - monitor" if r["evidence"] != "Sufficient" else "Monitor"
    t["recommended_review"] = t.apply(cat, axis=1)
    return t


def matrix_sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    """Re-classify products under alternative thresholds (D-06)."""
    base = product_table(df)
    bench = 100 * df["gross_profit"].sum() / df["sales"].sum()
    variants = {
        "median revenue / weighted margin (primary)": ("median", bench),
        "mean revenue / weighted margin": ("mean", bench),
        "median revenue / median product margin": ("median", base["gross_margin_pct"].median()),
        "mean revenue / unweighted mean margin": ("mean", base["gross_margin_pct"].mean()),
    }
    out = base[["product_id", "product_name", "revenue", "gross_margin_pct"]].copy()
    for name, (rt, mt) in variants.items():
        out[name] = add_matrix(base, rt, mt)["matrix_segment"].values
    cols = list(variants)
    out["classification_changes"] = out[cols].nunique(axis=1) > 1
    return out


def division_table(df: pd.DataFrame, division_col: str = "division") -> pd.DataFrame:
    t = summarize(df, division_col)
    t["products"] = t[division_col].map(df.groupby(division_col)["product_id"].nunique())
    t["active_months"] = t[division_col].map(df.groupby(division_col)["order_month"].nunique())
    t = add_contribution(t)
    pt = summarize(df, [division_col, "product_id"])
    unweighted = pt.groupby(division_col)["gross_margin_pct"].agg(
        unweighted_mean_product_margin_pct="mean", min_product_margin_pct="min",
        max_product_margin_pct="max")
    top = (pt.sort_values("gross_profit", ascending=False).groupby(division_col).head(1)
             .set_index(division_col))
    t = t.merge(unweighted, left_on=division_col, right_index=True)
    t["top_product_share_of_division_gp_pct"] = t[division_col].map(
        top["gross_profit"]) / t["gross_profit"] * 100
    vol = margin_volatility(df, division_col)
    t = t.merge(vol[[division_col, "margin_volatility_pp", "volatility_status"]], on=division_col)
    t["evidence_strength"] = np.select([t["records"] >= 1000, t["records"] >= 100],
                                       ["Strong", "Moderate"], "Weak (directional only)")
    return t.sort_values("gross_profit", ascending=False).reset_index(drop=True)


def unit_economics(pt: pd.DataFrame) -> pd.DataFrame:
    """Waterfall-ready per-unit economics: price = cost + gross profit per unit."""
    u = pt[["product_id", "product_name", "division", "avg_selling_price", "cost_per_unit",
            "gross_profit_per_unit", "gross_margin_pct", "price_to_cost_ratio",
            "cost_to_revenue_pct", "units", "cost", "cost_contribution_pct"]].copy()
    u["identity_check"] = (u["avg_selling_price"] - u["cost_per_unit"]
                           - u["gross_profit_per_unit"]).abs() < 1e-9
    return u.sort_values("gross_profit_per_unit", ascending=False)


def duplicate_sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    """Compare key results with and without the duplicate candidates (D-02)."""
    a = product_table(df)
    b = product_table(df[~df["is_duplicate_candidate"]])
    m = a[["product_id", "product_name", "revenue", "gross_profit", "gross_margin_pct",
           "gross_profit_rank", "revenue_rank"]].merge(
        b[["product_id", "revenue", "gross_profit", "gross_margin_pct", "gross_profit_rank",
           "revenue_rank"]], on="product_id", suffixes=("_all", "_excl_dup"))
    m["revenue_change_pct"] = 100 * (m["revenue_excl_dup"] / m["revenue_all"] - 1)
    m["gp_rank_changed"] = m["gross_profit_rank_all"] != m["gross_profit_rank_excl_dup"]
    m["revenue_rank_changed"] = m["revenue_rank_all"] != m["revenue_rank_excl_dup"]
    return m
