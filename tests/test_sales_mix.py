import pandas as pd
import pytest

from src.sales_mix import decompose, monthly_decomposition


def test_decomposition_reconciles_and_is_all_mix(toy):
    jan, feb = toy[toy.order_month.dt.month == 1], toy[toy.order_month.dt.month == 2]
    t, s = decompose(jan, feb, "product_id")
    assert s["mix_effect_pp"] + s["rate_effect_pp"] == pytest.approx(s["actual_change_pp"])
    assert s["rate_effect_pp"] == pytest.approx(0, abs=1e-12)


def test_rate_effect_detected_when_price_changes(toy):
    t2 = toy.copy()
    m = (t2.order_month.dt.month == 2) & (t2.product_id == "P1")
    t2.loc[m, "sales"] *= 1.5
    t2["gross_profit"] = t2["sales"] - t2["cost"]
    _, s = decompose(t2[t2.order_month.dt.month == 1], t2[t2.order_month.dt.month == 2], "product_id")
    assert s["rate_effect_pp"] > 0
    assert s["reconciliation_error_pp"] == pytest.approx(0, abs=1e-12)


def test_entering_and_leaving_products(toy):
    jan = toy[(toy.order_month.dt.month == 1) & (toy.product_id == "P1")]
    feb = toy[toy.order_month.dt.month == 2]
    _, s = decompose(jan, feb, "product_id")        # P2 enters
    assert s["reconciliation_error_pp"] == pytest.approx(0, abs=1e-12)
    _, s = decompose(feb, jan, "product_id")        # P2 leaves
    assert s["reconciliation_error_pp"] == pytest.approx(0, abs=1e-12)


def test_monthly_series(toy):
    m = monthly_decomposition(toy, "product_id")
    assert len(m) == 1 and (m.reconciliation_error_pp.abs() < 1e-12).all()
