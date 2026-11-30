"""Phase 1-2: build the validated analytical dataset from the raw CSV.

Principles: the raw file is never modified, no valid financial row is removed
silently, every rule is logged in a cleaning log (including rules that affect
0 rows), and every flag is added as a column rather than applied as a deletion.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config
from src.data_validation import load_raw, order_id_year, typed_view

NON_ROW_ID = [c for c in config.RAW_COLUMNS if c != "Row ID"]


def load_reference() -> tuple[pd.DataFrame, pd.DataFrame]:
    factories = pd.read_csv(config.REFERENCE_DIR / "factories.csv")
    mapping = pd.read_csv(config.REFERENCE_DIR / "product_factory_mapping.csv")
    mapping["product_name"] = mapping["product_name"].str.strip()
    return factories, mapping


def _log(log: list, step: str, rule: str, before: int, affected: int, action: str):
    log.append({"step": len(log) + 1, "stage": step, "rule": rule, "rows_before": before,
                "rows_affected": int(affected), "rows_after": before - (int(affected)
                if action == "removed" else 0), "action": action})


def build_validated(raw: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (validated_transactions, cleaning_log)."""
    raw = load_raw() if raw is None else raw
    log: list[dict] = []
    df, _ = typed_view(raw)
    n = len(df)

    # 1. Text standardisation (product/division labels, identifiers)
    text_cols = ["Order ID", "Ship Mode", "Customer ID", "Country/Region", "City",
                 "State/Province", "Postal Code", "Division", "Region", "Product ID",
                 "Product Name"]
    changed = 0
    for c in text_cols:
        cleaned = df[c].str.strip().str.replace(r"\s+", " ", regex=True)
        changed += int((cleaned != df[c]).sum())
        df[c] = cleaned
    _log(log, "standardise", "Trim and collapse whitespace in text fields", n, changed, "modified")

    # 2. Official brief rules: remove invalid financial records (logged even when 0)
    rules = {
        "Sales missing or <= 0": df["Sales"].isna() | (df["Sales"] <= 0),
        "Units missing or <= 0": df["Units"].isna() | (df["Units"] <= 0),
        "Cost missing or < 0": df["Cost"].isna() | (df["Cost"] < 0),
        "Gross Profit missing": df["Gross Profit"].isna(),
        f"|Sales - Cost - Gross Profit| > {config.RECONCILIATION_TOL}":
            (df["Sales"] - df["Cost"] - df["Gross Profit"]).abs() > config.RECONCILIATION_TOL,
        "Order Date missing/unparseable": df["Order Date"].isna(),
    }
    for rule, mask in rules.items():
        _log(log, "financial validity", rule, len(df), mask.sum(), "removed")
        df = df.loc[~mask].copy()
    # Negative gross profit is NOT removed (genuine loss-making sales are information).
    _log(log, "financial validity", "Negative gross profit (retained, flagged)",
         len(df), (df["Gross Profit"] < 0).sum(), "flagged")

    # 3. snake_case analytical names
    df = df.rename(columns=config.COLUMN_RENAME)

    # 4. Duplicate candidates (identical except Row ID): retained + flagged (D-02)
    raw_cols = [config.COLUMN_RENAME[c] for c in NON_ROW_ID]
    df["duplicate_group_size"] = df.groupby(raw_cols, dropna=False)["row_id"].transform("size")
    df["is_duplicate_candidate"] = df.duplicated(subset=raw_cols, keep="first")
    _log(log, "duplicates", "Rows identical to an earlier row except Row ID (excess copies)",
         len(df), df["is_duplicate_candidate"].sum(), "flagged")

    # 5. Order ID structure (D-15) and year inconsistency (D-21)
    parts = df["order_id"].str.extract(r"^(?P<cc>[A-Z]+)-(?P<yr>\d{4})-(?P<num>\d+)-(?P<pid>.+)$")
    df["order_id_country_code"] = parts["cc"]
    df["order_id_year"] = order_id_year(df["order_id"]).astype("Int64")
    df["order_id_number"] = parts["num"]
    df["order_id_embeds_customer_product"] = (parts["num"] == df["customer_id"]) & (
        parts["pid"] == df["product_id"])
    df["order_id_year_mismatch"] = df["order_id_year"] != df["order_date"].dt.year
    _log(log, "dates", "Order ID year differs from Order Date year (not corrected)", len(df),
         df["order_id_year_mismatch"].sum(), "flagged")

    # 6. Ship date quarantine (D-01, D-04)
    df["ship_delay_days"] = (df["ship_date"] - df["order_date"]).dt.days
    df["ship_date_quarantined"] = True
    _log(log, "dates", "Ship Date quarantined from all analysis (delays 904-1,642 days)",
         len(df), len(df), "flagged")

    # 7. Postal codes (D-17): text, pad 4-digit US ZIPs that lost a leading zero
    us4 = (df["country_region"] == "United States") & df["postal_code"].str.fullmatch(r"\d{4}")
    df["postal_code_clean"] = df["postal_code"].where(~us4, df["postal_code"].str.zfill(5))
    df["postal_code_repaired"] = us4
    _log(log, "geography", "US 4-digit ZIP left-padded to 5 digits (raw value kept)",
         len(df), us4.sum(), "modified")

    # 8. Reference mapping: factory + reference division (D-03)
    factories, mapping = load_reference()
    before = len(df)
    df = df.merge(mapping.rename(columns={"product_name": "product_name"}),
                  on="product_name", how="left", validate="many_to_one")
    df = df.merge(factories, on="factory", how="left", validate="many_to_one")
    assert len(df) == before, "Reference join changed the row count"
    _log(log, "reference", "Rows without a factory mapping", len(df),
         df["factory"].isna().sum(), "flagged")
    df["division_conflict"] = df["division"] != df["reference_division"]
    _log(log, "reference", "Division differs from reference mapping (CSV division kept)",
         len(df), df["division_conflict"].sum(), "flagged")

    # 9. Derived fields
    df["price_per_unit"] = df["sales"] / df["units"]
    df["cost_per_unit"] = df["cost"] / df["units"]
    df["gross_margin_pct"] = 100 * df["gross_profit"] / df["sales"]
    df["order_year"] = df["order_date"].dt.year
    df["order_quarter"] = df["order_date"].dt.to_period("Q").astype(str)
    df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    df["units"] = df["units"].astype(int)
    df["row_id"] = df["row_id"].astype(int)
    df = df.sort_values("row_id").reset_index(drop=True)
    return df, pd.DataFrame(log)


def data_dictionary(df: pd.DataFrame) -> pd.DataFrame:
    desc = {
        "row_id": "Unique row identifier (raw: Row ID)",
        "order_id": "Customer-product key Country-Year-CustomerID-ProductID; NOT a unique order (D-15)",
        "order_date": "Order date, parsed DD-MM-YYYY; basis of all time analysis",
        "ship_date": "Ship date, QUARANTINED: 904-1,642 days after order (D-04)",
        "ship_mode": "Shipping method (descriptive only)",
        "customer_id": "Customer identifier; behaves like an order/basket number (D-16). Personal identifier, not for publication",
        "country_region": "Customer country", "city": "Customer city",
        "state_province": "Customer state/province",
        "postal_code": "Raw postal code as text (leading zeros may be lost)",
        "division": "Product division as recorded in the CSV (primary, D-03)",
        "region": "Customer sales region", "product_id": "Product identifier (primary key)",
        "product_name": "Product name (whitespace standardised)",
        "sales": "Recorded sales revenue (currency units, D-05)", "units": "Quantity sold",
        "gross_profit": "Sales minus recorded manufacturing cost", "cost": "Recorded manufacturing cost",
        "duplicate_group_size": "Rows sharing every field except Row ID",
        "is_duplicate_candidate": "True for the 2nd+ copy in a duplicate group (D-02)",
        "order_id_country_code": "Country code embedded in Order ID",
        "order_id_year": "Year embedded in Order ID (inconsistent, D-21)",
        "order_id_number": "Numeric segment of Order ID (equals Customer ID)",
        "order_id_embeds_customer_product": "Order ID segments equal Customer ID and Product ID",
        "order_id_year_mismatch": "Order ID year differs from Order Date year",
        "ship_delay_days": "Ship Date minus Order Date (quarantined)",
        "ship_date_quarantined": "Always True: ship date excluded from analysis",
        "postal_code_clean": "Postal code with 4-digit US ZIPs left-padded (D-17)",
        "postal_code_repaired": "True where padding was applied",
        "reference_division": "Division from the supplied product-factory mapping",
        "factory": "Associated factory from the supplied mapping",
        "latitude": "Factory latitude", "longitude": "Factory longitude",
        "division_conflict": "CSV division differs from reference division",
        "price_per_unit": "sales / units", "cost_per_unit": "cost / units",
        "gross_margin_pct": "Row-level 100 x gross_profit / sales (never averaged)",
        "order_year": "Calendar year of order_date", "order_quarter": "Calendar quarter of order_date",
        "order_month": "First day of order_date month",
    }
    return pd.DataFrame({"column": df.columns, "dtype": [str(t) for t in df.dtypes],
                         "non_null": df.notna().sum().values, "distinct": df.nunique().values,
                         "description": [desc.get(c, "") for c in df.columns]})


def duplicate_candidates(df: pd.DataFrame) -> pd.DataFrame:
    d = df[df["duplicate_group_size"] > 1].copy()
    key = [config.COLUMN_RENAME[c] for c in NON_ROW_ID]
    d["duplicate_group_id"] = d.groupby(key, dropna=False).ngroup() + 1
    d["row_id_span"] = d.groupby("duplicate_group_id")["row_id"].transform(lambda s: s.max() - s.min())
    return d[["duplicate_group_id", "row_id", "is_duplicate_candidate", "duplicate_group_size",
              "row_id_span", "order_id", "order_date", "product_id", "product_name", "units",
              "sales", "cost", "gross_profit"]].sort_values(["duplicate_group_id", "row_id"])


def date_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    return df[["row_id", "order_id", "order_date", "order_id_year", "order_id_year_mismatch",
               "ship_date", "ship_delay_days", "ship_date_quarantined"]]


def classification_conflicts(df: pd.DataFrame) -> pd.DataFrame:
    c = df[df["division_conflict"]]
    return (c.groupby(["product_id", "product_name", "division", "reference_division", "factory"])
             .agg(rows=("row_id", "size"), sales=("sales", "sum"), gross_profit=("gross_profit", "sum"))
             .reset_index()
             .assign(product_id_prefix=lambda x: x["product_id"].str[:3],
                     resolution="CSV division retained as primary; reference used in sensitivity (D-03)"))


def product_factory_resolved(df: pd.DataFrame) -> pd.DataFrame:
    m = (df.groupby(["product_id", "product_name", "division", "reference_division", "factory"])
           .size().rename("rows").reset_index())
    assert m["product_id"].is_unique, "A product maps to more than one factory"
    return m
