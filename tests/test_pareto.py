import pandas as pd
import pytest

from src.concentration import pareto, pareto_summary


def _df(vals):
    return pd.DataFrame({"product_name": list("ABCDE")[: len(vals)], "sales": vals,
                         "gross_profit": vals, "units": vals, "cost": vals})


def test_sorted_and_cumulative():
    p = pareto(_df([10, 50, 40]), value="revenue")
    assert p["revenue"].tolist() == [50, 40, 10]
    assert p["cumulative_pct"].iloc[-1] == pytest.approx(100)
    assert p["cumulative_pct"].is_monotonic_increasing


def test_crossing_item_included():
    # 50 + 25 = 75% < 80% -> third item (crossing) must be included
    p = pareto(_df([50, 25, 15, 10]), value="revenue")
    assert p["in_threshold_set"].sum() == 3


def test_exact_threshold_stops():
    p = pareto(_df([60, 20, 20]), value="revenue")
    assert p["in_threshold_set"].sum() == 2


def test_summary_counts():
    s = pareto_summary(_df([50, 25, 15, 10])).set_index("measure")
    assert s.loc["revenue", "items_to_reach_threshold"] == 3
    assert s.loc["revenue", "pct_of_items"] == pytest.approx(75)


def test_negative_values_rejected():
    with pytest.raises(ValueError):
        pareto(_df([5, -1]), value="gross_profit")
