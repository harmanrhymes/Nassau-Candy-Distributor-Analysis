# Progress Tracker

Last updated 2026-11-30. All phases are implemented. **Tests: 83 passed** (`python -m pytest -q`).

| Phase | Status | Main outputs |
|---|---|---|
| 0 Planning and verification | Done | DECISION_LOG (D-01 to D-22), REQUIREMENTS_TRACEABILITY, 32/32 brief claims confirmed |
| 1–2 Data quality, cleaning, reference data | Done | DATA_QUALITY_REPORT.md, outputs/validation/*, data/reference/* |
| 3–4 EDA and KPI library | Done | src/metrics.py, KPI_DICTIONARY.md, notebooks 01–02 |
| 5–7 Product and division profitability | Done | product_profitability.csv, division_performance.csv, matrix sensitivity |
| 8 Pareto and concentration | Done | pareto_*.csv, concentration_summary.csv |
| 9 Cost diagnostics | Done | product_unit_economics.csv, review flags (D-22) |
| 10 Volatility and mix/rate | Done | margin_volatility.csv, mix_rate_*.csv |
| 11 Factory and regional | Done | factory_performance.csv, geography_*.csv, region_mix_effect.csv |
| 12 Scenarios | Done | src/scenario_analysis.py, scenario_*.csv |
| 13 Statistics and sensitivity | Done | statistical_checks.csv, duplicate and classification sensitivity |
| 14 SQL (DuckDB) | Done | sql/*.sql, src/sql_runner.py, tests/test_sql.py (SQL = Python) |
| 15 Streamlit dashboard | Done (local) | dashboard/ (10 pages); 25 AppTest tests; browser-checked |
| 16 Research paper | Done | reports/research_paper/ (.md, .docx, .pdf, 19 pages) |
| 17 Government executive summary | Done | reports/executive_summary/ (.md, .docx, .pdf, 2 pages) |
| 18 Repository, presentation, interview prep | Done | README.md, reports/presentation/ (10-slide PDF), INTERVIEW_PREP.md |

## Verification performed
- Raw file hash is unchanged after every run; 10,194 rows are preserved; all reconciliation checks pass (`outputs/validation/reconciliation_checks.csv`).
- SQL and Python agree on KPIs, ranks, division margins, Pareto counts, HHI and the duplicate-group count.
- Every number in the paper, executive summary, data quality report, presentation and README traces to pipeline outputs (`src/number_trace.py`, tested).
- Dashboard: every page renders on the full data and on a small (Sugar-only) selection; empty selections show a warning; KPIs match the pipeline; the division filter and duplicate toggle recompute correctly.

## Open items (need someone outside this project)
1. **Assignment owner:** confirm the division for Fizzy Lifting Drinks, the currency, and whether the 313 duplicate candidates are errors.
2. **Unified Mentor:** confirm whether the dataset or de-identified aggregates may be published, before any public GitHub repository or Streamlit Cloud deployment (D-12).
3. The factory map needs internet access to cdn.plot.ly. It could not be rendered in the build container; an offline coordinate view is provided.
