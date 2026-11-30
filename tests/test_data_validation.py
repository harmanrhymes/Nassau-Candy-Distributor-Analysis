"""Logic tests for the audit module using a tiny hand-made fixture.

The fixture is synthetic test data that exercises the checks. It is NOT
Nassau Candy data and must never be used for findings.
"""
import pandas as pd
import pytest

from src import config
from src.data_validation import compare_to_brief, order_id_year, run_checks


@pytest.fixture
def raw():
    base = dict(zip(config.RAW_COLUMNS, [
        "1", "US-2021-100001", "02-01-2024", "30-06-2026", "Standard Class", "C1",
        "United States", "Town", "State", "01234", "Chocolate", "East", "P1",
        "Bar A", "10.00", "2", "6.00", "4.00"]))
    rows = [base.copy() for _ in range(4)]
    rows[1].update({"Row ID": "2"})                       # duplicate except Row ID
    rows[2].update({"Row ID": "3", "Order ID": "US-2021-100002", "Sales": "15.00",
                    "Units": "3", "Gross Profit": "9.00", "Cost": "6.00"})
    rows[3].update({"Row ID": "4", "Order ID": "CA-2022-100003", "Product ID": "P2",
                    "Product Name": "Taffy", "Division": "Sugar", "Country/Region": "Canada",
                    "Postal Code": "K1A 0B1", "Sales": "8.00", "Units": "4",
                    "Gross Profit": "2.00", "Cost": "6.00", "Order Date": "31-12-2025"})
    return pd.DataFrame(rows, dtype=str)


def test_counts_and_duplicates(raw):
    m = run_checks(raw)[0]["observed"]
    assert m["records"] == 4
    assert m["exact_duplicate_rows"] == 0
    assert m["excess_duplicates_excl_row_id"] == 1
    assert m["repeated_order_id_occurrences"] == 1


def test_financial_reconciliation_and_totals(raw):
    m = run_checks(raw)[0]["observed"]
    assert m["reconciliation_failures"] == 0
    assert m["total_sales"] == 43.0
    # weighted margin = 23 / 43, not the mean of row margins
    assert m["weighted_gross_margin_pct"] == pytest.approx(100 * 23 / 43, abs=1e-4)


def test_reconciliation_failure_detected(raw):
    raw.loc[0, "Gross Profit"] = "7.00"
    assert run_checks(raw)[0]["observed"]["reconciliation_failures"] == 1


def test_constant_unit_economics(raw):
    m = run_checks(raw)[0]["observed"]
    assert m["products_with_varying_price"] == 0
    raw.loc[2, "Sales"], raw.loc[2, "Gross Profit"] = "16.00", "10.00"
    assert run_checks(raw)[0]["observed"]["products_with_varying_price"] == 1


def test_dates_and_order_id_year(raw):
    m = run_checks(raw)[0]["observed"]
    assert m["order_date_min"] == "2024-01-02"          # parsed day-first
    assert m["order_id_year_mismatch_rows"] == 4
    assert order_id_year(pd.Series(["US-2021-1", "X"])).isna().tolist() == [False, True]


def test_postal_codes_preserved_as_text(raw):
    assert raw["Postal Code"].tolist()[0] == "01234"


def test_compare_flags_differences(raw):
    cmp = compare_to_brief(run_checks(raw)[0])
    assert (cmp.loc[cmp.metric == "records", "status"] == "DIFFERS").all()
