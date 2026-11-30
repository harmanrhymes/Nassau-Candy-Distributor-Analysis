# Requirements Traceability Matrix

Source: OFFICIAL_BRIEF_UNIFIED_MENTOR.md (O-xx), the master brief (X-xx = additional professional scope).
Dashboard page numbers follow PROJECT_PLAN.md §Dashboard.
Status: Done = implemented and covered by passing tests (83 passed, 2026-11-30) · Reinterpreted = see the decision log. O-30 is done for local use; public deployment waits for data-sharing approval (D-12).

| ID | Requirement | Implementation | File(s) | Page | Validation | Status |
|---|---|---|---|---|---|---|
| O-01 | Validate cost and sales values | Row reconciliation, positivity, numeric parsing | src/data_validation.py | 10 | test_data_validation; audit: 0 failures | Done |
| O-02 | Remove zero-sales / invalid profit records | Rule implemented; removes 0 rows (D-18) | src/data_cleaning.py | 10 | test: rule removes injected bad rows | Done |
| O-03 | Handle missing unit values | Rule implemented; affects 0 rows (D-18) | src/data_cleaning.py | 10 | test with injected NaN | Done |
| O-04 | Standardise product & division labels | Whitespace normalisation, mapping join, conflict flag (D-03) | src/data_cleaning.py | 10 | 15/15 names matched; join keeps row count | Done |
| O-05 | Gross margin % per product | Weighted KPI 4 | src/metrics.py | 2 | test: equals ΣGP/ΣSales | Done |
| O-06 | Profit per unit per product | KPI 5 | src/metrics.py | 2, 4 | test | Done |
| O-07 | Total profit contribution | KPI 7 | src/metrics.py | 2, 5 | shares sum to 100% | Done |
| O-08 | Rank by gross profit and margin | Rank columns (+ revenue, units, GP/unit) | src/profitability.py | 2 | SQL vs Python ranks agree | Done |
| O-09 | Identify the 3 named segments | 2×2 revenue × margin matrix (D-06) + low-sales/low-profit | src/profitability.py | 2 | threshold sensitivity table | Done |
| O-10 | Aggregate by division | Division scorecard | src/profitability.py | 3 | sums reconcile to company | Done |
| O-11 | Average margin by division | Weighted + labelled unweighted (D-19) | src/metrics.py | 3 | test | Reinterpreted |
| O-12 | Revenue vs profit imbalance | Contribution gap KPI 12 | src/metrics.py | 3 | gaps sum to 0 | Done |
| O-13 | Efficient vs structurally weak divisions | Scorecard + sample-size caveat (Sugar n=40 rows) | src/profitability.py | 3 | — | Done |
| O-14 | % products for 80% revenue / profit | Pareto incl. crossing product | src/concentration.py | 5 | test vs hand calc | Done |
| O-15 | "Congestion-prone states or region" | Geographic concentration (D-20) | src/concentration.py | 7 | shares sum 100% | Reinterpreted |
| O-16 | Over-dependency risks | Top-n shares, HHI by product/division/factory/region | src/concentration.py | 5 | test | Done |
| O-17 | Cost vs sales scatter | Plotly scatter | src/visualizations.py | 4 | visual check | Done |
| O-18 | Cost-heavy margin-poor / pricing inefficiency | Unit-economics diagnostics | src/profitability.py | 4 | — | Done |
| O-19 | Flag repricing / renegotiation / discontinuation review | Transparent rule table (review, never "discontinue") | src/profitability.py | 4, 9 | rules unit-tested | Done |
| O-20 | KPI: Margin volatility | KPI 11 (D-08) + mix/rate decomposition (D-09) | src/sales_mix.py | 6 | constant-margin test; decomposition reconciles | Done |
| O-21 | Dashboard: Product Profitability Overview | Leaderboard, contribution charts | dashboard/views | 2 | smoke test | Done |
| O-22 | Dashboard: Division Performance | Rev vs profit, margin distribution | dashboard/views | 3 | smoke test | Done |
| O-23 | Dashboard: Cost vs Margin Diagnostics | Scatter, risk flags | dashboard/views | 4 | smoke test | Done |
| O-24 | Dashboard: Profit Concentration | Pareto, dependency indicators | dashboard/views | 5 | smoke test | Done |
| O-25 | Date range selector | Sidebar global filter | dashboard/app.py | all | filter totals = pandas | Done |
| O-26 | Division filter | Sidebar | dashboard/app.py | all | same | Done |
| O-27 | Margin threshold slider | Drives risk bands/highlighting | dashboard/app.py | 2, 4 | same | Done |
| O-28 | Product search | Searchable multiselect | dashboard/app.py | all | empty selection safe | Done |
| O-29 | Research paper | Markdown → DOCX/PDF | reports/research_paper | — | every number traced to outputs/ | Done |
| O-30 | Streamlit dashboard (live) | Runs locally; Streamlit Cloud steps in README (D-12) | dashboard/ | — | 25 AppTest tests + browser screenshots | Done (local); deploy pending approval |
| O-31 | Executive summary for government stakeholders | 1-2 pages (D-14) | reports/executive_summary | — | numbers traced | Done |
| O-32 | Factory coordinates / mapping | Reference tables + map | data/reference, src/factory_analysis.py | 7 | join keeps 10,194 rows | Done |
| O-33 | Conclusion re shipping routes | Out of scope; limitation documented (D-01) | DECISION_LOG.md | 10 | — | Reinterpreted |
| X-01 | Duplicate sensitivity | With/without 313 candidates (D-02) | src/data_validation.py | 10 | ranks/margins compared | Done |
| X-02 | Classification sensitivity | Fizzy as Sugar vs Other (D-03) | src/profitability.py | 3, 10 | — | Done |
| X-03 | SQL analytics (DuckDB) | 14 queries | sql/ | — | SQL = Python tests | Done |
| X-04 | Scenario simulator | Scenarios A-G | src/scenario_analysis.py | 8 | zero-adjustment = baseline | Done |
| X-05 | Notebooks, README, presentation, interview prep | — | notebooks/, reports/ | — | notebooks re-run clean | Done |
