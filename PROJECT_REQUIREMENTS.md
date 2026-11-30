# Project Requirements (condensed from the master brief)

## Mandatory deliverables (Unified Mentor)
| ID | Deliverable |
|---|---|
| M1 | Research paper: EDA, methodology, findings, recommendations |
| M2 | Fully functional interactive Streamlit dashboard |
| M3 | Executive summary for government stakeholders |

## Mandatory dashboard capabilities
Date range selector · Division filter · Gross margin threshold slider · Searchable product selector.

## Mandatory analyses (from the official problem statement)
Product-level profitability · Division performance · Cost vs margin diagnostics ·
Profit concentration (Pareto) · KPIs: gross margin %, profit per unit, revenue contribution,
profit contribution, margin volatility.

## Additional professional deliverables
Cleaned dataset · reproducible pipeline · SQL queries · notebooks · data quality report ·
KPI dictionary · automated tests · GitHub-ready repository · presentation · interview prep.

## Research questions
RQ1-RQ18 as listed in the brief, section 4 (highest GP products, margin %, GP per unit,
revenue vs profit leaders, high-sales/weak-margin, high-margin/low-volume, cost-heavy
products, division strength, concentration, 80% products, division dependence, profit over
time, mix vs rate drivers, factories, review candidates, regions, scenarios, data gaps).

## Scope
- Primary: product profitability, gross margin, divisions, cost structure, concentration,
  pricing and sourcing opportunities, portfolio optimisation.
- Secondary: factory-associated and regional gross profitability, geographic distribution.
- Out of scope: shipping routes, delivery delays, transport cost, on-time performance
  (unreliable ship dates; no routes, costs or promised dates). See DECISION_LOG D-01.

## Source documents
- Official Unified Mentor brief (verbatim): OFFICIAL_BRIEF_UNIFIED_MENTOR.md; it takes precedence for mandatory items.
- Master mentoring brief: additional professional scope.
- Conflicts in the official brief (shipping conclusion, "congestion-prone states", "Order ID = unique order", "average margin") are resolved in DECISION_LOG D-01, D-15, D-19, D-20.

## Reference data supplied with the brief
Factory coordinates (5) and product-to-factory mapping (15): `data/reference/`.
