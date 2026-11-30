# Product Line Profitability & Margin Performance: Nassau Candy Distributor

An end-to-end commercial analytics project (Unified Mentor industry project) by **Harmandeep Singh**.
It covers a validated data pipeline, a KPI library, SQL analytics, a 10-page Streamlit dashboard, a research
paper and an executive summary. Every number shown is generated, tested and traceable.

![Executive overview](screenshots/executive.png)

## Business problem
For a distributor, sales volume is misleading: some products sell well but earn little, while others
quietly carry the margin. Management lacked visibility into which product lines deliver the highest gross
margin, whether high-sales products are profitable, how divisions compare and which products are margin risks.

## Key verified insights
| | |
|---|---|
| Revenue / gross profit / margin | 141,783.63 / 93,442.80 / **65.91%** (currency not stated in the source) |
| Growth 2025 vs 2024 | Revenue +44.64%, gross profit +44.93% |
| Concentration | **5 of 15 products** (all Wonka Bars) generate **95.06%** of gross profit; product HHI 0.183 |
| Revenue ≠ profit | Revenue leader *Triple Dazzle Caramel* ranks #2 on gross profit (65.33% vs 69.44% margin) |
| Margin risk | *Kazookles* 7.69% margin (price 3.25 vs unit cost 3.00); a 30% margin needs +31.87% price or −24.17% cost |
| Largest margin gap | *Lickable Wallpaper* (50% margin, 10.00 unit cost): up to 1,250.15 of gross profit at portfolio-margin parity |
| What moves margin | Unit price and cost never change, so the 2025 margin change (+0.13 pp) is **100% product mix** |

## Data quality highlights (see [DATA_QUALITY_REPORT.md](DATA_QUALITY_REPORT.md))
- All 32 preliminary figures reproduced. Every row reconciles: Sales − Cost = Gross Profit.
- 313 rows duplicate others apart from Row ID. They are kept, flagged and sensitivity-tested (margin 65.91% → 65.86%; no rank changes).
- Ship dates fall 904–1,642 days after order dates, so they are **quarantined**: no logistics metrics are reported.
- Order ID encodes customer + product, so it is a customer-product key, not an order.
- Fizzy Lifting Drinks is Sugar in the CSV but Other in the reference mapping. It is flagged, with a sensitivity analysis.

## Tech stack
Python 3.13 · pandas · NumPy · SciPy · DuckDB (SQL) · Plotly · Streamlit · Matplotlib · pytest · Jupyter

## Repository structure
```
src/            pipeline, KPI library (metrics.py), profitability, concentration, sales_mix,
                factory_analysis, scenario_analysis, sql_runner, report_figures, number_trace
sql/            DuckDB queries (validation, KPIs, products, divisions, Pareto)
dashboard/      Streamlit app (app.py) + 10 page modules in views/
notebooks/      8 executed notebooks that import src/
tests/          83 automated tests (logic, real-data reconciliation, SQL = Python, dashboard, report tracing)
outputs/        tables/, charts/, validation/ (all generated)
reports/        research paper, executive summary, presentation, interview prep
data/reference/ factory coordinates and product-factory mapping
```
Project governance: [PROJECT_PLAN.md](PROJECT_PLAN.md) · [PROGRESS.md](PROGRESS.md) ·
[DECISION_LOG.md](DECISION_LOG.md) · [KPI_DICTIONARY.md](KPI_DICTIONARY.md) ·
[REQUIREMENTS_TRACEABILITY.md](REQUIREMENTS_TRACEABILITY.md)

## Setup (Windows)
```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
macOS / Linux: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`

Place the dataset at `data/raw/Nassau Candy Distributor.csv`. It is not included in the repository; see *Data privacy*.

## Run
```bash
python -m src.pipeline          # validate data and write every table to outputs/
python -m src.sql_runner        # run the DuckDB queries
python -m src.report_figures    # regenerate report figures
streamlit run dashboard/app.py  # launch the dashboard
python -m pytest -q             # run all tests
```

## Dashboard
Ten pages, each built around one decision: Executive Overview · Product Profitability · Division Performance ·
Cost & Margin Diagnostics · Profit Concentration · Margin Trends & Sales Mix · Factory & Regional ·
What-If Simulator · Strategic Recommendations · Methodology & Data Quality.
Global filters: date range, division, searchable product, factory, country, region, margin threshold,
risk bands, duplicate toggle and division-classification toggle. KPIs are recomputed as weighted ratios after every filter.

| Product profitability | Sales mix | What-if simulator |
|---|---|---|
| ![](screenshots/products.png) | ![](screenshots/trends.png) | ![](screenshots/scenarios.png) |

## Methodology in brief
1. **Validate**: reproduce stated figures; reconcile every row; flag, don't delete.
2. **Measure**: revenue-weighted KPIs from a single library (`src/metrics.py`).
3. **Analyse**: rankings, revenue × margin matrix, Pareto/HHI, unit economics, mix-vs-rate decomposition.
4. **Simulate**: hypothetical price, cost, volume, target-margin and mix scenarios.
5. **Verify**: SQL = Python tests, and an automatic check that every number in the reports traces to `outputs/`.

## Limitations
Gross profit only (no freight, selling or overhead costs) · currency unknown · no price variation, so no elasticity ·
no promotion, inventory or market data · Sugar division has only 40 records · two years of history ·
logistics out of scope (the brief's shipping-route conclusion is not supported by the data).

## Deployment (Streamlit Community Cloud)
1. Push the repository to GitHub. Keep it private until data-sharing permission is confirmed.
2. The dashboard needs only `data/processed/dashboard_fact.csv`, a de-identified daily product × state
   aggregate with no customer, city or postal fields, plus `outputs/`. Commit these instead of the raw CSV.
3. On share.streamlit.io choose the repository, branch `main` and file `dashboard/app.py`.

## Data privacy
The raw CSV and row-level outputs contain customer identifiers and are excluded by `.gitignore`. Publish only
de-identified aggregates, and only after Unified Mentor confirms that redistribution is allowed.

## Future improvements
Contribution margin with operating costs · price tests and elasticity · reliable order and shipment keys for
basket and logistics analysis · longer time series for seasonality testing.
