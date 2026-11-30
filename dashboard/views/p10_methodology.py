import streamlit as st

from dashboard.common import load_key_figures, load_table, page_header
from src import config


def render(ctx):
    page_header("Methodology & Data Quality", "Can these numbers be trusted, and what are their limits?")
    kf = load_key_figures()
    st.markdown("""
**Dataset.** 10,194 transaction rows, 18 fields, 15 products, 3 divisions, orders 2 Jan 2024 – 31 Dec 2025,
United States and Canada. The raw file is read-only (SHA-256 recorded) and every figure is produced by
`python -m src.pipeline`; SQL (DuckDB) results are cross-checked against Python by automated tests.
""")
    tabs = st.tabs(["Validation results", "Cleaning log", "KPI definitions", "Key decisions", "Sensitivity", "Limitations"])
    with tabs[0]:
        st.dataframe(load_table("data_quality_summary", "validation"), hide_index=True, use_container_width=True)
        st.dataframe(load_table("reconciliation_checks", "validation"), hide_index=True, use_container_width=True)
    with tabs[1]:
        st.dataframe(load_table("cleaning_log", "validation"), hide_index=True, use_container_width=True)
        st.markdown("""
- **Duplicates:** 313 rows are exact copies of another row except Row ID (307 groups). Nothing in the data
  separates double entry from a genuine repeat line, so they are **kept and flagged**; the sidebar toggle shows
  the sensitivity (margin moves 65.91% → 65.86%; no product rank changes).
- **Dates:** Ship Date is 904–1,642 days after Order Date (many in the future) → **quarantined**; no logistics
  metrics are reported. The year embedded in Order ID is 3 years behind Order Date on every row → documented, not corrected.
- **Order ID** = Country-Year-CustomerID-ProductID: it is a customer-product key, not an order number.
- **Postal codes:** 449 US ZIPs lost their leading zero (New England, NJ) → padded in a separate column.
- **Division conflict:** Fizzy Lifting Drinks is Sugar in the CSV, Other in the reference mapping (its ID prefix is OTH-).
""")
    with tabs[2]:
        st.markdown((config.ROOT / "KPI_DICTIONARY.md").read_text())
    with tabs[3]:
        st.markdown((config.ROOT / "DECISION_LOG.md").read_text())
    with tabs[4]:
        st.markdown("**Profitability-matrix threshold sensitivity**")
        st.dataframe(load_table("matrix_threshold_sensitivity"), hide_index=True, use_container_width=True)
        st.markdown("**Duplicate sensitivity (company)**")
        st.dataframe(load_table("duplicate_sensitivity_company"), hide_index=True, use_container_width=True)
        st.markdown("**Division classification sensitivity (reference mapping)**")
        st.dataframe(load_table("division_performance_reference_mapping"), hide_index=True, use_container_width=True)
    with tabs[5]:
        st.markdown("""
- **Gross profit only.** Cost = recorded manufacturing cost. No freight, selling, overhead or tax → no net,
  operating or contribution profit.
- **Currency not stated** → values shown as *currency units*.
- **No price variation** → no elasticity; scenario volume effects are user assumptions.
- **No promotion, inventory, capacity or market data** → low sales ≠ low demand; no promotional conclusions.
- **Small evidence base for Sugar** (40 rows) and **n = 15 products** for any product-level statistic.
- **Customer ID behaves like an order number** → no customer lifetime/retention analysis.
- **Logistics out of scope** (the brief's shipping-route conclusion is not supported by the data).
- **Two years of data** → recurring Q4 peaks are observed, not proof of seasonality.
""")
