"""Phase 12: hypothetical what-if model (scenarios A-G). Every output is HYPOTHETICAL.

Baseline = observed product totals. No demand elasticity is estimated (no observed price
variation): volume change is always a user assumption. "Break-even" here means preserving
baseline GROSS profit, not covering fixed costs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def baseline(pt: pd.DataFrame) -> pd.DataFrame:
    b = pt[["product_id", "product_name", "division", "factory", "units", "revenue", "cost",
            "gross_profit"]].copy()
    b["price"] = b["revenue"] / b["units"]
    b["unit_cost"] = b["cost"] / b["units"]
    return b


def apply_scenario(base: pd.DataFrame, price_change: float = 0.0, cost_change: float = 0.0,
                   volume_change: float = 0.0, selected: list[str] | None = None) -> pd.DataFrame:
    """Scenarios A, B, C, E. Changes are decimals (0.05 = +5%). cost_change is the change in
    unit cost (-0.10 = 10% reduction). Applies only to `selected` product_ids (default all)."""
    if price_change <= -1 or cost_change < -1 or volume_change < -1:
        raise ValueError("Changes must be > -100% (price) and >= -100% (cost, volume)")
    s = base.copy()
    mask = s["product_id"].isin(selected) if selected else pd.Series(True, index=s.index)
    s["scn_price"] = np.where(mask, s["price"] * (1 + price_change), s["price"])
    s["scn_unit_cost"] = np.where(mask, s["unit_cost"] * (1 + cost_change), s["unit_cost"])
    s["scn_units"] = np.where(mask, s["units"] * (1 + volume_change), s["units"])
    s["scn_revenue"] = s["scn_price"] * s["scn_units"]
    s["scn_cost"] = s["scn_unit_cost"] * s["scn_units"]
    s["scn_gross_profit"] = s["scn_revenue"] - s["scn_cost"]
    s["in_scenario"] = mask
    return s


def scenario_summary(s: pd.DataFrame) -> dict:
    br, bc, bg = s["revenue"].sum(), s["cost"].sum(), s["gross_profit"].sum()
    sr, sc, sg = s["scn_revenue"].sum(), s["scn_cost"].sum(), s["scn_gross_profit"].sum()
    return {"baseline_revenue": br, "scenario_revenue": sr, "revenue_change": sr - br,
            "baseline_cost": bc, "scenario_cost": sc, "cost_savings": bc - sc,
            "baseline_gross_profit": bg, "scenario_gross_profit": sg,
            "gross_profit_change": sg - bg,
            "baseline_margin_pct": 100 * bg / br if br > 0 else np.nan,
            "scenario_margin_pct": 100 * sg / sr if sr > 0 else np.nan,
            "margin_change_pp": (100 * sg / sr if sr > 0 else np.nan) - (100 * bg / br if br > 0 else np.nan)}


def target_margin(price: float, unit_cost: float, target: float) -> dict:
    """Scenario D. target is a decimal in [0, 1)."""
    if not 0 <= target < 1:
        raise ValueError("Target gross margin must be in [0, 1)")
    req_price = unit_cost / (1 - target)
    max_cost = price * (1 - target)
    return {"required_price": req_price, "required_price_change_pct": 100 * (req_price / price - 1),
            "max_unit_cost": max_cost, "required_cost_change_pct": 100 * (max_cost / unit_cost - 1),
            "current_margin_pct": 100 * (price - unit_cost) / price, "target_margin_pct": 100 * target}


def gp_preservation_units(baseline_gp: float, new_price: float, new_unit_cost: float) -> float:
    """Scenario F: units needed to keep baseline gross profit. NaN if unit GP <= 0."""
    unit_gp = new_price - new_unit_cost
    return baseline_gp / unit_gp if unit_gp > 0 else float("nan")


def mix_shift(pt: pd.DataFrame, shift_share: float, margin_floor_pct: float,
              within: str = "division") -> tuple[pd.DataFrame, dict]:
    """Scenario G (illustrative, constrained): move `shift_share` of revenue from products
    below `margin_floor_pct` to products at/above it IN THE SAME DIVISION, pro rata to
    their current revenue. Total revenue held constant; product prices and unit costs
    unchanged; divisions with no product above the floor are left unchanged.
    Ignores capacity, demand and substitutability (none observed)."""
    if not 0 <= shift_share <= 1:
        raise ValueError("shift_share must be in [0, 1]")
    t = pt[["product_id", "product_name", within, "revenue", "gross_profit",
            "gross_margin_pct"]].copy()
    t["scn_revenue"] = t["revenue"].astype(float)
    for _, g in t.groupby(within):
        donors = g[g["gross_margin_pct"] < margin_floor_pct]
        recips = g[g["gross_margin_pct"] >= margin_floor_pct]
        if donors.empty or recips.empty:
            continue
        moved = donors["revenue"] * shift_share
        t.loc[donors.index, "scn_revenue"] -= moved
        t.loc[recips.index, "scn_revenue"] += moved.sum() * recips["revenue"] / recips["revenue"].sum()
    t["scn_gross_profit"] = t["scn_revenue"] * t["gross_margin_pct"] / 100
    summ = {"revenue": t["revenue"].sum(), "scn_revenue": t["scn_revenue"].sum(),
            "gross_profit": t["gross_profit"].sum(), "scn_gross_profit": t["scn_gross_profit"].sum()}
    summ["gross_profit_change"] = summ["scn_gross_profit"] - summ["gross_profit"]
    summ["margin_pct"] = 100 * summ["gross_profit"] / summ["revenue"]
    summ["scn_margin_pct"] = 100 * summ["scn_gross_profit"] / summ["scn_revenue"]
    return t, summ
