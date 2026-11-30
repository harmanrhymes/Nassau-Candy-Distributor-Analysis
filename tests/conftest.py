import pandas as pd
import pytest

from src import config


@pytest.fixture
def toy():
    """Small synthetic transaction set (NOT Nassau data). Two products, two months."""
    rows = [  # product, division, month, units, price, unit_cost
        ("P1", "A", "2024-01-01", 10, 2.0, 1.0),
        ("P1", "A", "2024-02-01", 10, 2.0, 1.0),
        ("P2", "B", "2024-01-01", 5, 10.0, 8.0),
        ("P2", "B", "2024-02-01", 20, 10.0, 8.0),
    ]
    df = pd.DataFrame(rows, columns=["product_id", "division", "order_month", "units", "p", "c"])
    df["order_month"] = pd.to_datetime(df["order_month"])
    df["sales"] = df["units"] * df["p"]
    df["cost"] = df["units"] * df["c"]
    df["gross_profit"] = df["sales"] - df["cost"]
    df["row_id"] = range(1, len(df) + 1)
    df["product_name"] = df["product_id"] + " name"
    df["factory"] = df["division"].map({"A": "F1", "B": "F2"})
    df["order_id"] = "K" + df["row_id"].astype(str)
    df["customer_id"] = "C" + df["row_id"].astype(str)
    df["price_per_unit"] = df["p"]
    df["cost_per_unit"] = df["c"]
    df["gross_margin_pct"] = 100 * df["gross_profit"] / df["sales"]
    df["order_quarter"] = "2024Q1"
    df["order_year"] = 2024
    return df.drop(columns=["p", "c"])


@pytest.fixture(scope="session")
def real():
    """Validated real dataset; tests using it are skipped if the raw CSV is absent."""
    if not config.RAW_PATH.exists():
        pytest.skip("raw dataset not available")
    from src.data_cleaning import build_validated
    return build_validated()[0]
