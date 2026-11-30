"""Phase 10: unit-economics constancy check and mix/rate decomposition of margin change.

Company margin M = sum_i s_i * m_i, where s_i = product revenue share and m_i = product
margin (both fractions). Between periods 0 and 1 (D-09):
    Mix  = sum_i (s1_i - s0_i) * m0_i
    Rate = sum_i s1_i * (m1_i - m0_i)
    Mix + Rate = M1 - M0 exactly.
Entering product (s0 = 0): m0 := m1 (rate 0, all mix). Leaving product (s1 = 0): its m1 is
irrelevant because its rate term is s1 * (...) = 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config
from src.metrics import summarize


def price_cost_constancy(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["product_id", "product_name"])
    t = g.agg(rows=("row_id", "size"), price_min=("price_per_unit", "min"),
              price_max=("price_per_unit", "max"), price_std=("price_per_unit", "std"),
              unit_cost_min=("cost_per_unit", "min"), unit_cost_max=("cost_per_unit", "max"),
              unit_cost_std=("cost_per_unit", "std"), margin_min_pct=("gross_margin_pct", "min"),
              margin_max_pct=("gross_margin_pct", "max")).reset_index()
    tol = config.UNIT_ECONOMICS_TOL
    t["price_constant"] = (t["price_max"] - t["price_min"]) <= tol
    t["unit_cost_constant"] = (t["unit_cost_max"] - t["unit_cost_min"]) <= tol
    t["margin_range_pp"] = t["margin_max_pct"] - t["margin_min_pct"]
    return t


def _shares_margins(df: pd.DataFrame, key: str) -> pd.DataFrame:
    t = summarize(df, key).set_index(key)
    t["share"] = t["revenue"] / t["revenue"].sum()
    t["margin"] = t["gross_profit"] / t["revenue"]
    return t[["revenue", "gross_profit", "share", "margin"]]


def decompose(df0: pd.DataFrame, df1: pd.DataFrame, key: str = "product_name") -> tuple[pd.DataFrame, dict]:
    a, b = _shares_margins(df0, key), _shares_margins(df1, key)
    t = a.add_suffix("_0").join(b.add_suffix("_1"), how="outer")
    t[["share_0", "share_1"]] = t[["share_0", "share_1"]].fillna(0.0)
    t["margin_0"] = t["margin_0"].fillna(t["margin_1"])      # entering products
    t["margin_1"] = t["margin_1"].fillna(t["margin_0"])      # leaving (term multiplied by 0)
    t["mix_effect_pp"] = 100 * (t["share_1"] - t["share_0"]) * t["margin_0"]
    t["rate_effect_pp"] = 100 * t["share_1"] * (t["margin_1"] - t["margin_0"])
    t["total_effect_pp"] = t["mix_effect_pp"] + t["rate_effect_pp"]
    t["share_change_pp"] = 100 * (t["share_1"] - t["share_0"])
    m0 = df0["gross_profit"].sum() / df0["sales"].sum()
    m1 = df1["gross_profit"].sum() / df1["sales"].sum()
    s = {"margin_0_pct": 100 * m0, "margin_1_pct": 100 * m1,
         "actual_change_pp": 100 * (m1 - m0), "mix_effect_pp": t["mix_effect_pp"].sum(),
         "rate_effect_pp": t["rate_effect_pp"].sum()}
    s["reconciliation_error_pp"] = s["mix_effect_pp"] + s["rate_effect_pp"] - s["actual_change_pp"]
    return t.reset_index(), s


def monthly_decomposition(df: pd.DataFrame, key: str = "product_name") -> pd.DataFrame:
    months = sorted(df["order_month"].unique())
    rows = []
    for p, c in zip(months[:-1], months[1:]):
        _, s = decompose(df[df["order_month"] == p], df[df["order_month"] == c], key)
        rows.append({"month": c, "previous_month": p, **s})
    return pd.DataFrame(rows)


def monthly_mix(df: pd.DataFrame, key: str = "division") -> pd.DataFrame:
    t = summarize(df, ["order_month", key])
    t["revenue_share_pct"] = 100 * t["revenue"] / t.groupby("order_month")["revenue"].transform("sum")
    return t
