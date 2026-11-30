"""Phase 11: factory-associated and geographic gross profitability.

"Factory profitability" = gross profit of products mapped to that factory in the supplied
reference table. It is NOT factory operating efficiency (no overhead, labour, capacity,
utilisation or shipment-origin data exist).
"""
from __future__ import annotations

import pandas as pd

from src.metrics import add_contribution, hhi, summarize


def factory_table(df: pd.DataFrame) -> pd.DataFrame:
    t = summarize(df, ["factory", "latitude", "longitude"])
    t["products"] = t["factory"].map(df.groupby("factory")["product_id"].nunique())
    t = add_contribution(t)
    pt = summarize(df, ["factory", "product_name"])
    top = pt.sort_values("gross_profit", ascending=False).groupby("factory").head(1).set_index("factory")
    t["top_product"] = t["factory"].map(top["product_name"])
    t["top_product_share_of_factory_gp_pct"] = 100 * t["factory"].map(top["gross_profit"]) / t["gross_profit"]
    t["product_hhi"] = t["factory"].map(pt.groupby("factory")["gross_profit"].apply(hhi))
    return t.sort_values("gross_profit", ascending=False).reset_index(drop=True)


def geography_table(df: pd.DataFrame, level: str = "region") -> pd.DataFrame:
    t = add_contribution(summarize(df, level))
    if "customer_id" in df:
        t["customer_ids"] = t[level].map(df.groupby(level)["customer_id"].nunique())
    choc = df[df["division"] == "Chocolate"].groupby(level)["sales"].sum()
    t["chocolate_revenue_share_pct"] = 100 * t[level].map(choc).fillna(0) / t["revenue"]
    return t.sort_values("revenue", ascending=False).reset_index(drop=True)


def region_mix_effect(df: pd.DataFrame) -> pd.DataFrame:
    """Explain regional margin differences: actual margin vs the margin the region would
    have at company product mix (rate is identical for every product, so any gap = mix)."""
    comp = summarize(df, "product_id").set_index("product_id")
    comp_margin = comp["gross_profit"] / comp["revenue"]
    rows = []
    for r, g in df.groupby("region"):
        pr = summarize(g, "product_id").set_index("product_id")
        share = pr["revenue"] / pr["revenue"].sum()
        rows.append({"region": r,
                     "actual_margin_pct": 100 * g["gross_profit"].sum() / g["sales"].sum(),
                     "margin_at_own_mix_company_rates_pct": 100 * (share * comp_margin[share.index]).sum()})
    t = pd.DataFrame(rows)
    t["company_margin_pct"] = 100 * df["gross_profit"].sum() / df["sales"].sum()
    t["gap_vs_company_pp"] = t["actual_margin_pct"] - t["company_margin_pct"]
    t["mix_component_pp"] = t["margin_at_own_mix_company_rates_pct"] - t["company_margin_pct"]
    t["rate_component_pp"] = t["actual_margin_pct"] - t["margin_at_own_mix_company_rates_pct"]
    return t
