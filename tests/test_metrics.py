import numpy as np
import pytest

from src.metrics import (add_contribution, growth_pct, hhi, margin_volatility, safe_div,
                         summarize)


def test_weighted_margin_not_mean_of_margins(toy):
    s = summarize(toy).iloc[0]
    weighted = 100 * toy.gross_profit.sum() / toy.sales.sum()
    assert s.gross_margin_pct == pytest.approx(weighted)
    assert s.gross_margin_pct != pytest.approx(toy.gross_margin_pct.mean())


def test_profit_per_unit_uses_total_units(toy):
    s = summarize(toy).iloc[0]
    assert s.gross_profit_per_unit == pytest.approx(toy.gross_profit.sum() / toy.units.sum())


def test_identities(toy):
    s = summarize(toy, "product_id")
    assert np.allclose(s.cost_to_revenue_pct + s.gross_margin_pct, 100)
    assert np.allclose(s.avg_selling_price - s.cost_per_unit, s.gross_profit_per_unit)


def test_contribution_denominators(toy):
    t = add_contribution(summarize(toy, "product_id"))
    assert t.revenue_contribution_pct.sum() == pytest.approx(100)
    assert t.contribution_gap_pp.sum() == pytest.approx(0)
    sub = summarize(toy[toy.product_id == "P1"], "product_id")
    comp = summarize(toy).iloc[0]
    t2 = add_contribution(sub, {k: comp[k] for k in ["revenue", "gross_profit", "cost", "units"]}, "_of_company")
    assert t2.revenue_contribution_pct_of_company.iloc[0] == pytest.approx(100 * 40 / 290)


def test_zero_denominators():
    assert np.isnan(safe_div(1, 0))
    assert np.isnan(growth_pct(5, 0))
    assert np.isnan(hhi([0, 0]))


def test_hhi_bounds():
    assert hhi([1, 1, 1, 1]) == pytest.approx(0.25)
    assert hhi([5, 0, 0]) == pytest.approx(1.0)


def test_constant_margin_volatility_is_zero(toy):
    v = margin_volatility(toy, "product_id", min_periods=2)
    assert (v.margin_volatility_pp == 0).all()


def test_mix_creates_company_volatility(toy):
    v = margin_volatility(toy, None, min_periods=2).iloc[0]
    assert v.margin_volatility_pp > 0   # products constant, company moves through mix


def test_insufficient_periods(toy):
    v = margin_volatility(toy, "product_id", min_periods=6)
    assert v.margin_volatility_pp.isna().all()
    assert (v.volatility_status == "insufficient periods").all()
