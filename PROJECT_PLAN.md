# Project Plan

Each phase ends with: tests run → PROGRESS.md updated → summary + 5 comprehension questions →
approval before the next phase. One analytics library (`src/`) serves notebooks, dashboard and SQL checks.

| Phase | Scope | Key outputs | Gate |
|---|---|---|---|
| 0 | Planning, data verification, risks, traceability | This file, DECISION_LOG, RTM, audit script | **Decisions approved** |
| 1 | Data quality assessment & cleaning | DATA_QUALITY_REPORT.md, data_quality_summary, cleaning_log, duplicate_candidates, date_anomalies, data_dictionary, validated_transactions | Tests pass; row count & totals preserved |
| 2 | Reference data | factories, product_factory_mapping, classification_conflicts | Join keeps 10,194 rows |
| 3-4 | KPI library + KPI dictionary (Python + SQL) | src/metrics.py, KPI_DICTIONARY.md | KPI unit tests |
| 5 | EDA (company, time, product, division, geography) | notebook 02, charts | Each chart: question → observation → limitation |
| 6 | Product profitability, matrix, risk flags | product table, matrix sensitivity | Rankings reproducible |
| 7 | Division performance | scorecard, sample-size view | Reconciles to company |
| 8 | Pareto & concentration (incl. geography, D-20) | Pareto tables, HHI | Hand-checked test |
| 9 | Cost structure diagnostics | unit economics, review candidates | Rules tested |
| 10 | Margin volatility & mix/rate decomposition | decomposition tables | Components reconcile exactly |
| 11 | Factory & regional analysis + map | factory table, map | Labelled "associated gross profit" |
| 12 | Scenario model A-G | src/scenario_analysis.py | Baseline identity tests |
| 13 | Statistical validation & sensitivities | duplicate / classification / threshold sensitivity | — |
| 14 | SQL (DuckDB) | sql/*.sql | SQL = Python |
| 15 | Streamlit dashboard (10 pages) | dashboard/ | Smoke tests, filter reconciliation, screenshots |
| 16 | Research paper | reports/research_paper | Number-trace check |
| 17 | Government executive summary | reports/executive_summary | Number-trace check |
| 18 | Recommendations, README, deployment, presentation, interview prep | — | Definition of Done |

## Dashboard pages
1 Executive Overview · 2 Product Profitability · 3 Division Performance · 4 Cost & Margin
Diagnostics · 5 Profit Concentration · 6 Margin Trends & Sales Mix · 7 Factory & Regional ·
8 What-If Simulator · 9 Strategic Recommendations · 10 Methodology & Data Quality.
Pages 2-5 cover the four official modules; global sidebar filters cover the four official user capabilities.

## Methodological stance (what the data can and cannot support)
- Unit price and unit cost are fixed per product across all 10,194 rows. So within-product
  margin volatility is exactly 0, and **every** change in company margin over time comes from
  sales mix. Phase 10 shows this formally rather than inventing volatility.
- No price variation means no elasticity: scenario volume changes are user assumptions.
- The unit of statistical evidence is the product (n = 15), not the transaction row.
- Sugar division = 40 rows, 7 products, 427.48 in sales (0.3% of revenue). Directional only.
