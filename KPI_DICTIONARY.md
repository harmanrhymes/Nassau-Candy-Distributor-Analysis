# KPI Dictionary (DRAFT: definitions proposed, implementations added in Phase 4)

Conventions: monetary values are in "currency units" (D-05). Percentages are shown 0-100;
inside code, margins are fractions 0-1. Every ratio is a ratio of sums, never a mean of
ratios. Any denominator ≤ 0 returns NaN and shows as "n/a", never 0 or an error.

| # | KPI | Formula | Level | Units | Edge cases / notes |
|---|---|---|---|---|---|
| 1 | Total Revenue | Σ sales | any | currency | — |
| 2 | Total Gross Profit | Σ gross_profit (check: Σ sales − Σ cost) | any | currency | Must reconcile within 0.01 × rows |
| 3 | Total Manufacturing Cost | Σ cost | any | currency | Manufacturing cost only, not total business cost |
| 4 | Weighted Gross Margin | 100 · Σ GP / Σ sales | any | % | A simple mean of product margins, where shown, is labelled "unweighted" |
| 5 | Gross Profit per Unit | Σ GP / Σ units | any | currency/unit | Units = 0 gives n/a |
| 6 | Revenue Contribution | 100 · revenue_i / revenue_denominator | product/division/factory/region | % | Denominator is either the selected portfolio or the whole company, and is labelled |
| 7 | Profit Contribution | 100 · GP_i / GP_denominator | same | % | Same; if losses occur, flag it (shares can exceed 100%) |
| 8 | Average Selling Price | Σ sales / Σ units | any | currency/unit | — |
| 9 | Manufacturing Cost per Unit | Σ cost / Σ units | any | currency/unit | — |
| 10 | Cost-to-Revenue Ratio | 100 · Σ cost / Σ sales | any | % | Always equals 100 − KPI 4 (an identity, not a finding) |
| 11 | Margin Volatility | stdev (ddof=1) of monthly KPI 4 | product/division/company | percentage points | Months with sales only; ≥ 6 months needed (D-08); tolerance 1e-6 pp counts as zero |
| 12 | Contribution Gap | KPI 7 − KPI 6 | product/division | pp | Positive means a larger share of profit than of revenue |
| 13 | Profit Concentration | Top-1/3/5 share; smallest n with cumulative share ≥ 80% | product/division | %, count | The product that crosses 80% is included |
| 14 | HHI | Σ (share as a fraction)² | product/division/factory/region | 0-1 (×10,000 also shown) | A portfolio measure, not an antitrust test; 1/n is the even-split floor |
| 15 | Price-to-Cost Ratio | avg selling price / cost per unit | product | × | This is a markup measure. GP/cost is not called ROI |
| 16 | Growth (rev/GP/units) | (current − previous) / previous | period | % | previous ≤ 0 gives n/a |
| 17 | Margin Change | margin_current − margin_previous | period | pp | Split into mix and rate effects (D-09) |
| 18 | Factory-associated Gross Margin | KPI 4 over products mapped to the factory | factory | % | Gross profit of the products, not factory operating efficiency |

Python and SQL implementations, with reconciliation tests, are added in Phase 4.
