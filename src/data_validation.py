"""Phase 0 / Phase 1 audit: independently verify the preliminary dataset findings.

Usage (from the project root):
    python -m src.data_validation                 # reads data/raw/Nassau Candy Distributor.csv
    python -m src.data_validation path/to/file.csv

The raw file is only read, never modified. Results are written to
outputs/validation/preliminary_verification.csv and printed to the console.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src import config


# ---------------------------------------------------------------- loading
def load_raw(path: Path | str = config.RAW_PATH) -> pd.DataFrame:
    """Read every column as text so nothing (e.g. postal-code leading zeros) is lost."""
    path = Path(path)
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(path, dtype=str, keep_default_na=False, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {path}")


def typed_view(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return a typed copy plus counts of values that failed conversion."""
    df = raw.copy()
    failures = {}
    for col in config.NUMERIC_COLUMNS:
        converted = pd.to_numeric(df[col].str.replace(",", "", regex=False).str.strip(),
                                  errors="coerce")
        failures[col] = int(converted.isna().sum() - (df[col].str.strip() == "").sum())
        df[col] = converted
    for col in config.DATE_COLUMNS:
        converted = pd.to_datetime(df[col].str.strip(), format=config.DATE_FORMAT,
                                   errors="coerce")
        failures[col] = int(converted.isna().sum())
        df[col] = converted
    df["Row ID"] = pd.to_numeric(df["Row ID"], errors="coerce")
    return df, failures


# ---------------------------------------------------------------- checks
def order_id_year(order_id: pd.Series) -> pd.Series:
    """Extract the first plausible 4-digit year (19xx/20xx) embedded in an Order ID."""
    return pd.to_numeric(order_id.str.extract(r"((?:19|20)\d{2})", expand=False),
                         errors="coerce")


def unit_economics(df: pd.DataFrame) -> pd.DataFrame:
    """Per-product spread of row-level price and cost per unit."""
    t = df.assign(price_per_unit=df["Sales"] / df["Units"],
                  cost_per_unit=df["Cost"] / df["Units"],
                  margin_pct=100 * df["Gross Profit"] / df["Sales"])
    g = t.groupby("Product ID")
    out = pd.DataFrame({
        "product_name": g["Product Name"].first(),
        "rows": g.size(),
        "price_min": g["price_per_unit"].min(), "price_max": g["price_per_unit"].max(),
        "price_std": g["price_per_unit"].std(ddof=0),
        "cost_min": g["cost_per_unit"].min(), "cost_max": g["cost_per_unit"].max(),
        "cost_std": g["cost_per_unit"].std(ddof=0),
        "margin_min_pct": g["margin_pct"].min(), "margin_max_pct": g["margin_pct"].max(),
    })
    out["price_range"] = out["price_max"] - out["price_min"]
    out["cost_range"] = out["cost_max"] - out["cost_min"]
    out["margin_range_pp"] = out["margin_max_pct"] - out["margin_min_pct"]
    return out


def run_checks(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Compute every metric needed to verify the brief's preliminary findings."""
    df, failures = typed_view(raw)
    no_rowid = [c for c in raw.columns if c != "Row ID"]
    ue = unit_economics(df)
    oid_year = order_id_year(df["Order ID"])
    delay = (df["Ship Date"] - df["Order Date"]).dt.days

    m: dict[str, object] = {
        "records": len(raw),
        "columns": raw.shape[1],
        "columns_match_spec": list(raw.columns) == config.RAW_COLUMNS,
        "unique_row_ids": raw["Row ID"].nunique(),
        "distinct_order_ids": raw["Order ID"].nunique(),
        "distinct_customers": raw["Customer ID"].nunique(),
        "unique_product_ids": raw["Product ID"].nunique(),
        "unique_product_names": raw["Product Name"].str.strip().nunique(),
        "divisions": raw["Division"].nunique(),
        "regions": raw["Region"].nunique(),
        "countries": raw["Country/Region"].nunique(),
        "country_values": "; ".join(sorted(raw["Country/Region"].unique())),
        "order_date_min": df["Order Date"].min().date().isoformat(),
        "order_date_max": df["Order Date"].max().date().isoformat(),
        "blank_cells": int((raw.apply(lambda s: s.str.strip()) == "").sum().sum()),
        "exact_duplicate_rows": int(raw.duplicated().sum()),
        "excess_duplicates_excl_row_id": int(raw.duplicated(subset=no_rowid).sum()),
        "repeated_order_id_occurrences": int(raw["Order ID"].duplicated().sum()),
        "nonpositive_sales": int((df["Sales"] <= 0).sum()),
        "nonpositive_units": int((df["Units"] <= 0).sum()),
        "nonpositive_cost": int((df["Cost"] <= 0).sum()),
        "nonpositive_gross_profit": int((df["Gross Profit"] <= 0).sum()),
        "non_integer_units": int((df["Units"] % 1 != 0).sum()),
        "reconciliation_failures": int(
            ((df["Sales"] - df["Cost"] - df["Gross Profit"]).abs()
             > config.RECONCILIATION_TOL).sum()),
        "max_reconciliation_error": float(
            (df["Sales"] - df["Cost"] - df["Gross Profit"]).abs().max()),
        "products_with_varying_price": int((ue["price_range"] > config.UNIT_ECONOMICS_TOL).sum()),
        "products_with_varying_unit_cost": int((ue["cost_range"] > config.UNIT_ECONOMICS_TOL).sum()),
        "max_within_product_margin_range_pp": float(ue["margin_range_pp"].max()),
        "product_id_to_many_names": int((raw.groupby("Product ID")["Product Name"].nunique() > 1).sum()),
        "product_name_to_many_ids": int((raw.groupby("Product Name")["Product ID"].nunique() > 1).sum()),
        "product_to_many_divisions": int((raw.groupby("Product ID")["Division"].nunique() > 1).sum()),
        "ship_date_min": df["Ship Date"].min().date().isoformat(),
        "ship_date_max": df["Ship Date"].max().date().isoformat(),
        "ship_before_order": int((delay < 0).sum()),
        "ship_delay_min_days": int(delay.min()),
        "ship_delay_max_days": int(delay.max()),
        "order_ids_without_year": int(oid_year.isna().sum()),
        "order_id_year_mismatch_rows": int((oid_year != df["Order Date"].dt.year).sum()),
        "total_sales": round(float(df["Sales"].sum()), 2),
        "total_gross_profit": round(float(df["Gross Profit"].sum()), 2),
        "total_cost": round(float(df["Cost"].sum()), 2),
        "total_units": float(df["Units"].sum()),
        "weighted_gross_margin_pct": round(100 * df["Gross Profit"].sum() / df["Sales"].sum(), 4),
        "gross_profit_per_unit": round(df["Gross Profit"].sum() / df["Units"].sum(), 4),
    }
    m.update({f"unparseable_{k.lower().replace(' ', '_')}": v for k, v in failures.items()})
    detail = {
        "unit_economics": ue,
        "division_rows": raw["Division"].value_counts(),
        "fizzy_division_in_csv": sorted(
            raw.loc[raw["Product Name"].str.strip() == "Fizzy Lifting Drinks", "Division"].unique()),
        "order_id_examples": raw["Order ID"].head(5).tolist(),
    }
    return pd.Series(m, name="observed").to_frame(), detail


# Preliminary findings stated in the project brief (to be verified, not trusted).
BRIEF_CLAIMS = {
    "records": 10194, "columns": 18, "unique_row_ids": 10194, "distinct_order_ids": 8549,
    "distinct_customers": 5044, "unique_product_ids": 15, "divisions": 3, "regions": 4,
    "countries": 2, "order_date_min": "2024-01-02", "order_date_max": "2025-12-31",
    "blank_cells": 0, "exact_duplicate_rows": 0, "excess_duplicates_excl_row_id": 313,
    "repeated_order_id_occurrences": 1645, "nonpositive_sales": 0, "nonpositive_units": 0,
    "nonpositive_cost": 0, "nonpositive_gross_profit": 0, "reconciliation_failures": 0,
    "products_with_varying_price": 0, "products_with_varying_unit_cost": 0,
    "ship_date_min": "2026-06-30", "ship_date_max": "2030-06-28",
    "ship_delay_min_days": 904, "ship_delay_max_days": 1642,
    "order_id_year_mismatch_rows": 10194, "total_sales": 141783.63,
    "total_gross_profit": 93442.80, "total_cost": 48340.83, "total_units": 38654,
    "weighted_gross_margin_pct": 65.91,
}


def compare_to_brief(observed: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for key, claimed in BRIEF_CLAIMS.items():
        obs = observed.loc[key, "observed"] if key in observed.index else None
        if isinstance(claimed, float) and obs is not None:
            ok = abs(float(obs) - claimed) <= (0.005 if key.endswith("_pct") else 0.01)
        else:
            ok = str(obs) == str(claimed) or (
                obs is not None and not isinstance(claimed, str) and float(obs) == float(claimed))
        rows.append({"metric": key, "brief_claim": claimed, "observed": obs,
                     "status": "CONFIRMED" if ok else "DIFFERS"})
    return pd.DataFrame(rows)


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else config.RAW_PATH
    if not path.exists():
        print(f"Dataset not found: {path}\nPlace the CSV at {config.RAW_PATH}")
        return 1
    raw = load_raw(path)
    observed, detail = run_checks(raw)
    comparison = compare_to_brief(observed)
    config.VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    observed.to_csv(config.VALIDATION_DIR / "observed_metrics.csv")
    comparison.to_csv(config.VALIDATION_DIR / "preliminary_verification.csv", index=False)
    detail["unit_economics"].to_csv(config.VALIDATION_DIR / "product_unit_economics_check.csv")
    pd.set_option("display.width", 160, "display.max_rows", 100)
    print(comparison.to_string(index=False))
    print("\nAdditional observations:")
    print(observed.loc[[i for i in observed.index if i not in BRIEF_CLAIMS]].to_string())
    print("\nRows by division:\n", detail["division_rows"].to_string())
    print("Fizzy Lifting Drinks division in CSV:", detail["fizzy_division_in_csv"])
    print("Order ID examples:", detail["order_id_examples"])
    n_diff = (comparison["status"] == "DIFFERS").sum()
    print(f"\n{len(comparison) - n_diff} confirmed, {n_diff} differ from the brief.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
