"""Reconciliation tests on the real validated dataset (skipped without the raw CSV)."""
import numpy as np
import pytest

from src import config
from src.concentration import pareto_summary
from src.data_validation import load_raw
from src.metrics import summarize
from src.profitability import division_table, product_table
from src.sales_mix import decompose, price_cost_constancy


def test_rows_and_ids_preserved(real):
    assert len(real) == len(load_raw()) == 10194
    assert real.row_id.is_unique


def test_company_totals(real):
    s = summarize(real).iloc[0]
    assert round(s.revenue, 2) == 141783.63 and round(s.gross_profit, 2) == 93442.80
    assert round(s.cost, 2) == 48340.83 and s.units == 38654
    assert abs(s.revenue - s.cost - s.gross_profit) < 0.01


def test_product_and_division_reconcile(real):
    pt, dt = product_table(real), division_table(real)
    assert np.isclose(pt.revenue.sum(), real.sales.sum())
    assert np.isclose(dt.gross_profit.sum(), real.gross_profit.sum())
    assert pt.revenue_contribution_pct.sum() == pytest.approx(100)


def test_duplicate_flags(real):
    assert real.is_duplicate_candidate.sum() == 313
    assert (real.duplicate_group_size > 1).sum() == 620


def test_constant_unit_economics(real):
    c = price_cost_constancy(real)
    assert c.price_constant.all() and c.unit_cost_constant.all()


def test_yoy_change_is_pure_mix(real):
    _, s = decompose(real[real.order_year == 2024], real[real.order_year == 2025])
    assert abs(s["rate_effect_pp"]) < 1e-9
    assert abs(s["reconciliation_error_pp"]) < 1e-9


def test_pareto_five_products(real):
    s = pareto_summary(real).set_index("measure")
    assert s.loc["revenue", "items_to_reach_threshold"] == 5
    assert s.loc["gross_profit", "items_to_reach_threshold"] == 5


def test_postal_repair(real):
    r = real[real.postal_code_repaired]
    assert len(r) == 449 and r.postal_code_clean.str.len().eq(5).all()
    assert r.postal_code_clean.str.startswith("0").all()


def test_order_id_structure(real):
    assert real.order_id_embeds_customer_product.all()
    assert real.order_id_year_mismatch.all()
