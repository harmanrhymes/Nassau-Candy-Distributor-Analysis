"""SQL (DuckDB) results must agree with the Python pipeline."""
import numpy as np
import pytest

from src import config
from src.concentration import pareto_summary
from src.metrics import summarize
from src.profitability import division_table, product_table


@pytest.fixture(scope="module")
def sql(real):
    if not (config.PROCESSED_DIR / "validated_transactions.csv").exists():
        pytest.skip("run python -m src.pipeline first")
    from src.sql_runner import run_all
    return run_all()


def test_company_kpis_match(sql, real):
    s, p = sql["q01_company_kpis"].iloc[0], summarize(real).iloc[0]
    for k in ["revenue", "cost", "gross_profit", "units", "gross_margin_pct", "gross_profit_per_unit"]:
        assert s[k] == pytest.approx(p[k])


def test_product_ranks_match(sql, real):
    s = sql["q02_product_rankings"].set_index("product_id")
    p = product_table(real).set_index("product_id")
    for c in ["revenue_rank", "gross_profit_rank", "gross_margin_rank"]:
        assert (s[c].astype(int) == p.loc[s.index, c]).all()
    assert np.allclose(s["gross_margin_pct"], p.loc[s.index, "gross_margin_pct"])


def test_division_margins_match(sql, real):
    s = sql["q03_division_margins"].set_index("division")
    d = division_table(real).set_index("division")
    assert np.allclose(s["weighted_margin_pct"], d.loc[s.index, "gross_margin_pct"])
    assert np.allclose(s["unweighted_mean_product_margin_pct"], d.loc[s.index, "unweighted_mean_product_margin_pct"])


def test_pareto_and_hhi_match(sql, real):
    ps = pareto_summary(real).set_index("measure")
    assert sql["q07_pareto_gross_profit"]["in_80pct_set"].sum() == ps.loc["gross_profit", "items_to_reach_threshold"]
    assert sql["q07b_pareto_revenue"]["in_80pct_set"].sum() == ps.loc["revenue", "items_to_reach_threshold"]
    assert sql["q07c_hhi"]["hhi_revenue"].iloc[0] == pytest.approx(ps.loc["revenue", "hhi"])


def test_validation_counts(sql):
    v = sql["q14a_validation_summary"].iloc[0]
    assert v.records == 10194 and v.unique_row_ids == 10194
    assert v.reconciliation_failures == 0 and v.duplicate_candidates == 313
    assert len(sql["q14b_duplicate_groups"]) == 307
    c = sql["q14c_unit_price_constancy"]
    assert (c.distinct_prices == 1).all() and (c.distinct_unit_costs == 1).all()


def test_factory_join_no_duplication(sql, real):
    assert sql["q10_factory_profitability"]["revenue"].sum() == pytest.approx(real.sales.sum())
