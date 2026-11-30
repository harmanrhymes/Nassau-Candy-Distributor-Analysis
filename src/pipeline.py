"""Reproducible end-to-end pipeline: raw CSV -> validated data -> every analytical table.

Run from the project root:  python -m src.pipeline
Every number in the reports and dashboard traces back to files written here.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.concentration import concentration_all_levels, pareto, pareto_summary
from src.data_cleaning import (build_validated, classification_conflicts, data_dictionary,
                               date_anomalies, duplicate_candidates, product_factory_resolved)
from src.data_validation import load_raw
from src.factory_analysis import factory_table, geography_table, region_mix_effect
from src.metrics import company_kpis, growth_pct, margin_volatility, summarize
from src.profitability import (division_table, duplicate_sensitivity, matrix_sensitivity,
                               product_table, unit_economics)
from src.sales_mix import decompose, monthly_decomposition, monthly_mix, price_cost_constancy
from src.scenario_analysis import (apply_scenario, baseline, gp_preservation_units, mix_shift,
                                   scenario_summary, target_margin)

TABLES = config.OUTPUTS_DIR / "tables"
VALID = config.VALIDATION_DIR


def sha256(path) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def statistical_checks(pt: pd.DataFrame) -> pd.DataFrame:
    """Product-level (n=15) rank correlations. Identities are labelled, not 'discovered'."""
    pairs = [("revenue", "gross_profit", "Partly mechanical: GP = revenue x margin"),
             ("units", "gross_profit", "Volume vs profit"),
             ("revenue", "gross_margin_pct", "Does scale go with margin?"),
             ("units", "gross_margin_pct", "Volume vs margin"),
             ("avg_selling_price", "cost_per_unit", "Price vs unit cost"),
             ("cost_per_unit", "gross_margin_pct", "Unit cost vs margin"),
             ("cost_to_revenue_pct", "gross_margin_pct", "IDENTITY: margin = 100 - cost ratio")]
    rows = []
    for x, y, note in pairs:
        rho, p = stats.spearmanr(pt[x], pt[y])
        r, pr = stats.pearsonr(pt[x], pt[y])
        rows.append({"x": x, "y": y, "n_products": len(pt), "spearman_rho": rho,
                     "spearman_p": p, "pearson_r": r, "pearson_p": pr, "note": note})
    return pd.DataFrame(rows)


def run() -> dict:
    for d in (TABLES, VALID, config.PROCESSED_DIR):
        d.mkdir(parents=True, exist_ok=True)
    raw_hash_before = sha256(config.RAW_PATH)
    raw = load_raw()
    df, log = build_validated(raw)

    # ---------- Phase 1-2 outputs
    df.to_csv(config.PROCESSED_DIR / "validated_transactions.csv", index=False)
    log.to_csv(VALID / "cleaning_log.csv", index=False)
    duplicate_candidates(df).to_csv(VALID / "duplicate_candidates.csv", index=False)
    date_anomalies(df).to_csv(VALID / "date_anomalies.csv", index=False)
    data_dictionary(df).to_csv(VALID / "data_dictionary.csv", index=False)
    classification_conflicts(df).to_csv(VALID / "classification_conflicts.csv", index=False)
    product_factory_resolved(df).to_csv(config.REFERENCE_DIR / "product_factory_resolved.csv", index=False)
    from src.data_validation import compare_to_brief, run_checks
    observed, _ = run_checks(raw)
    dq = compare_to_brief(observed).merge(observed, left_on="metric", right_index=True,
                                          how="outer", suffixes=("", "_full"))
    dq["observed"] = dq["observed"].fillna(dq["observed_full"])
    dq.drop(columns="observed_full").to_csv(VALID / "data_quality_summary.csv", index=False)
    # De-identified fact table for the dashboard (D-12): no customer, city or postal code
    fact_keys = ["order_date", "order_month", "order_year", "product_id", "product_name",
                 "division", "reference_division", "factory", "latitude", "longitude",
                 "region", "country_region", "state_province", "is_duplicate_candidate"]
    fact = (df.groupby(fact_keys, dropna=False)
              .agg(sales=("sales", "sum"), cost=("cost", "sum"), gross_profit=("gross_profit", "sum"),
                   units=("units", "sum"), records=("row_id", "size")).reset_index())
    fact.to_csv(config.PROCESSED_DIR / "dashboard_fact.csv", index=False)

    # ---------- Phase 3-4: company, time
    kpi = company_kpis(df)
    monthly = summarize(df, "order_month")
    quarterly = summarize(df, "order_quarter")
    yearly = summarize(df, "order_year")
    for t in (monthly, quarterly):
        for c in ["revenue", "gross_profit", "units"]:
            t[f"{c}_growth_pct"] = [np.nan] + [growth_pct(a, b) for a, b in
                                               zip(t[c].iloc[1:], t[c].iloc[:-1])]
        t["margin_change_pp"] = t["gross_margin_pct"].diff()
    quarterly["share_of_year_revenue_pct"] = 100 * quarterly["revenue"] / quarterly.groupby(
        quarterly["order_quarter"].str[:4])["revenue"].transform("sum")
    monthly["month_of_year"] = monthly["order_month"].dt.month
    yoy_month = monthly.pivot_table(index="month_of_year", columns=monthly["order_month"].dt.year,
                                    values=["revenue", "gross_profit"])
    yoy_month.columns = [f"{a}_{b}" for a, b in yoy_month.columns]
    yoy_month["revenue_yoy_pct"] = [growth_pct(a, b) for a, b in
                                    zip(yoy_month["revenue_2025"], yoy_month["revenue_2024"])]
    monthly.to_csv(TABLES / "monthly_performance.csv", index=False)
    quarterly.to_csv(TABLES / "quarterly_performance.csv", index=False)
    yearly.to_csv(TABLES / "yearly_performance.csv", index=False)
    yoy_month.reset_index().to_csv(TABLES / "month_of_year_yoy.csv", index=False)

    # ---------- Phase 5-7: product, division
    pt = product_table(df)
    pt.to_csv(TABLES / "product_profitability.csv", index=False)
    matrix_sensitivity(df).to_csv(TABLES / "matrix_threshold_sensitivity.csv", index=False)
    unit_economics(pt).to_csv(TABLES / "product_unit_economics.csv", index=False)
    dt = division_table(df)
    dt.to_csv(TABLES / "division_performance.csv", index=False)
    dt_ref = division_table(df, "reference_division")
    dt_ref.to_csv(TABLES / "division_performance_reference_mapping.csv", index=False)
    summarize(df, ["order_month", "division"]).to_csv(TABLES / "division_monthly.csv", index=False)
    dsens = duplicate_sensitivity(df)
    dsens.to_csv(TABLES / "duplicate_sensitivity_products.csv", index=False)
    excl = df[~df["is_duplicate_candidate"]]
    dup_company = pd.DataFrame([{"basis": "All validated rows", **summarize(df).iloc[0].to_dict()},
                                {"basis": "Excluding 313 duplicate candidates", **summarize(excl).iloc[0].to_dict()}])
    dup_company.to_csv(TABLES / "duplicate_sensitivity_company.csv", index=False)

    # ---------- Phase 8: concentration
    conc = concentration_all_levels(df)
    conc.to_csv(TABLES / "concentration_summary.csv", index=False)
    for v in ["revenue", "gross_profit", "units", "cost"]:
        pareto(df, "product_name", v).to_csv(TABLES / f"pareto_{v}.csv", index=False)
    pareto_summary(excl).to_csv(TABLES / "concentration_excl_duplicates.csv", index=False)

    # ---------- Phase 10: volatility and mix
    const = price_cost_constancy(df)
    const.to_csv(TABLES / "price_cost_constancy.csv", index=False)
    vol = pd.concat([margin_volatility(df).assign(level="company"),
                     margin_volatility(df, "division").rename(columns={"division": "item"}).assign(level="division"),
                     margin_volatility(df, "product_name").rename(columns={"product_name": "item"}).assign(level="product")],
                    ignore_index=True)
    vol.to_csv(TABLES / "margin_volatility.csv", index=False)
    dec, dec_s = decompose(df[df.order_year == 2024], df[df.order_year == 2025])
    dec.to_csv(TABLES / "mix_rate_2025_vs_2024_products.csv", index=False)
    mdec = monthly_decomposition(df)
    mdec.to_csv(TABLES / "mix_rate_monthly.csv", index=False)
    monthly_mix(df, "division").to_csv(TABLES / "monthly_division_mix.csv", index=False)
    monthly_mix(df, "product_name").to_csv(TABLES / "monthly_product_mix.csv", index=False)

    # ---------- Phase 11: factory and geography
    ft = factory_table(df)
    ft.to_csv(TABLES / "factory_performance.csv", index=False)
    for lvl in ["region", "country_region", "state_province"]:
        geography_table(df, lvl).to_csv(TABLES / f"geography_{lvl}.csv", index=False)
    rmix = region_mix_effect(df)
    rmix.to_csv(TABLES / "region_mix_effect.csv", index=False)
    summarize(df, ["region", "division"]).to_csv(TABLES / "region_division_mix.csv", index=False)
    cust = summarize(df, "customer_id").sort_values("gross_profit", ascending=False)
    cust["cum_gp_pct"] = 100 * cust["gross_profit"].cumsum() / cust["gross_profit"].sum()
    basket = {"customer_ids": len(cust), "top10pct_ids_gp_share_pct":
              float(cust.head(int(np.ceil(len(cust) * 0.1)))["gross_profit"].sum() / cust["gross_profit"].sum() * 100),
              "ids_for_80pct_gp": int((cust["cum_gp_pct"].shift(fill_value=0) < 80).sum())}

    # ---------- Phase 12: scenarios (illustrative presets)
    base = baseline(pt)
    presets = {"A: +5% price, all products": dict(price_change=0.05),
               "B: -5% unit cost, all products": dict(cost_change=-0.05),
               "C: -10% volume, all products": dict(volume_change=-0.10),
               "E: +5% price, -5% volume, all": dict(price_change=0.05, volume_change=-0.05),
               "Kazookles +10% price": dict(price_change=0.10, selected=["OTH-KAZ-38000"]),
               "Kazookles -10% unit cost": dict(cost_change=-0.10, selected=["OTH-KAZ-38000"])}
    scn = pd.DataFrame([{"scenario": k, **scenario_summary(apply_scenario(base, **v))}
                        for k, v in presets.items()])
    scn.to_csv(TABLES / "scenario_presets.csv", index=False)
    tm = pd.DataFrame([{"product_name": r.product_name, "target_margin_pct": tgt * 100,
                        **target_margin(r.price, r.unit_cost, tgt)}
                       for r in base.itertuples() for tgt in (0.30, 0.50, round(kpi["gross_margin_pct"] / 100, 4))])
    tm.to_csv(TABLES / "scenario_target_margin.csv", index=False)
    pres = pd.DataFrame([{"product_name": r.product_name, "price_change_pct": pc * 100,
                          "baseline_units": r.units,
                          "units_to_preserve_gp": gp_preservation_units(r.gross_profit, r.price * (1 + pc), r.unit_cost)}
                         for r in base.itertuples() for pc in (-0.05, 0.05, 0.10)])
    pres["units_change_pct"] = 100 * (pres["units_to_preserve_gp"] / pres["baseline_units"] - 1)
    pres.to_csv(TABLES / "scenario_gp_preservation.csv", index=False)
    _, mix_s = mix_shift(pt, 0.20, kpi["gross_margin_pct"])
    pd.DataFrame([mix_s]).to_csv(TABLES / "scenario_mix_shift_20pct.csv", index=False)

    # ---------- Phase 13: statistics
    statistical_checks(pt).to_csv(TABLES / "statistical_checks.csv", index=False)

    # ---------- Reconciliation checks
    checks = {
        "raw_file_unchanged": sha256(config.RAW_PATH) == raw_hash_before,
        "row_count_preserved": len(df) == len(raw),
        "row_ids_unique": df["row_id"].is_unique,
        "gp_equals_sales_minus_cost": abs(kpi["gross_profit"] - kpi["gp_check_sales_minus_cost"]) < 0.01,
        "products_reconcile": np.isclose(pt["revenue"].sum(), kpi["revenue"]) and np.isclose(pt["gross_profit"].sum(), kpi["gross_profit"]),
        "divisions_reconcile": np.isclose(dt["gross_profit"].sum(), kpi["gross_profit"]),
        "factories_reconcile": np.isclose(ft["gross_profit"].sum(), kpi["gross_profit"]),
        "fact_table_reconciles": np.isclose(fact["sales"].sum(), kpi["revenue"]) and fact["records"].sum() == len(df),
        "mix_rate_reconciles": abs(dec_s["reconciliation_error_pp"]) < 1e-9,
        "monthly_mix_rate_reconciles": bool((mdec["reconciliation_error_pp"].abs() < 1e-9).all()),
        "all_prices_constant": bool(const["price_constant"].all()),
        "all_unit_costs_constant": bool(const["unit_cost_constant"].all()),
    }
    checks = {k: bool(v) for k, v in checks.items()}
    pd.Series(checks, name="passed").to_csv(VALID / "reconciliation_checks.csv")
    assert all(checks.values()), {k: v for k, v in checks.items() if not v}

    # ---------- Key figures (single source for paper, summary and dashboard text)
    conc_p = conc[conc.level == "product_name"].set_index("measure")
    kf = {
        "raw_sha256": raw_hash_before, "company": kpi, "yearly": yearly.to_dict("records"),
        "mix_rate_2025_vs_2024": dec_s, "concentration_products": conc_p.to_dict("index"),
        "basket": basket, "checks": checks,
        "yoy_2025_vs_2024": {c: growth_pct(yearly.loc[1, c], yearly.loc[0, c]) for c in ["revenue", "gross_profit", "units", "cost"]},
        "yoy_margin_change_pp": float(yearly.loc[1, "gross_margin_pct"] - yearly.loc[0, "gross_margin_pct"]),
        "monthly_max_abs_margin_change_pp": float(mdec["actual_change_pp"].abs().max()),
        "monthly_max_abs_rate_effect_pp": float(mdec["rate_effect_pp"].abs().max()),
        "duplicates": {"excess_rows": int(df["is_duplicate_candidate"].sum()),
                       "rows_in_groups": int((df["duplicate_group_size"] > 1).sum()),
                       "excess_sales": float(df.loc[df.is_duplicate_candidate, "sales"].sum()),
                       "excess_gp": float(df.loc[df.is_duplicate_candidate, "gross_profit"].sum()),
                       "gp_rank_changes": int(dsens["gp_rank_changed"].sum()),
                       "revenue_rank_changes": int(dsens["revenue_rank_changed"].sum()),
                       "margin_excl_pct": float(dup_company.iloc[1]["gross_margin_pct"])},
        "mix_shift_20pct": mix_s,
        "data_quality": {"ship_delay_min_days": int(df["ship_delay_days"].min()),
                         "ship_delay_max_days": int(df["ship_delay_days"].max()),
                         "customer_ids_single_order_date": int((df.groupby("customer_id")["order_date"].nunique() == 1).sum()),
                         "postal_codes_repaired": int(df["postal_code_repaired"].sum()),
                         "order_id_keys": int(df["order_id"].nunique())},
    }
    (TABLES / "key_figures.json").write_text(json.dumps(kf, indent=2, default=str))
    return kf


if __name__ == "__main__":
    kf = run()
    print(json.dumps({k: kf[k] for k in ["company", "checks", "mix_rate_2025_vs_2024", "duplicates", "basket"]},
                     indent=1, default=str))
