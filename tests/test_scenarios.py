import numpy as np
import pandas as pd
import pytest

from src.metrics import summarize
from src.scenario_analysis import (apply_scenario, baseline, gp_preservation_units, mix_shift,
                                   scenario_summary, target_margin)


@pytest.fixture
def base(toy):
    pt = summarize(toy, ["product_id", "product_name", "division", "factory"])
    return baseline(pt), pt


def test_zero_adjustment_equals_baseline(base):
    s = scenario_summary(apply_scenario(base[0]))
    assert s["scenario_revenue"] == pytest.approx(s["baseline_revenue"])
    assert s["gross_profit_change"] == pytest.approx(0)


def test_price_increase(base):
    s = scenario_summary(apply_scenario(base[0], price_change=0.10))
    assert s["revenue_change"] == pytest.approx(0.10 * s["baseline_revenue"])
    assert s["gross_profit_change"] == pytest.approx(s["revenue_change"])


def test_cost_reduction(base):
    s = scenario_summary(apply_scenario(base[0], cost_change=-0.10))
    assert s["cost_savings"] == pytest.approx(0.10 * s["baseline_cost"])


def test_volume_change_keeps_margin(base):
    s = scenario_summary(apply_scenario(base[0], volume_change=-0.2))
    assert s["scenario_margin_pct"] == pytest.approx(s["baseline_margin_pct"])


def test_selected_products_only(base):
    s = apply_scenario(base[0], price_change=0.5, selected=["P1"])
    assert (s.loc[s.product_id == "P2", "scn_revenue"] == s.loc[s.product_id == "P2", "revenue"]).all()


def test_target_margin():
    r = target_margin(price=10, unit_cost=8, target=0.5)
    assert r["required_price"] == pytest.approx(16)
    assert r["max_unit_cost"] == pytest.approx(5)
    for bad in (1.0, 1.2, -0.1):
        with pytest.raises(ValueError):
            target_margin(10, 8, bad)


def test_gp_preservation():
    assert gp_preservation_units(100, 3, 1) == pytest.approx(50)
    assert np.isnan(gp_preservation_units(100, 1, 1))


def test_invalid_changes_rejected(base):
    with pytest.raises(ValueError):
        apply_scenario(base[0], price_change=-1.0)


def test_mix_shift_holds_revenue(base):
    pt = base[1].copy()
    pt["division"] = "A"                       # same division so a shift is possible
    t, s = mix_shift(pt, 0.5, 30.0)
    assert s["scn_revenue"] == pytest.approx(s["revenue"])
    assert s["gross_profit_change"] > 0
    assert mix_shift(pt, 0.0, 30.0)[1]["gross_profit_change"] == pytest.approx(0)
