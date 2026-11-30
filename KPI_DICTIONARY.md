# KPI Dictionary

**Conventions.** Monetary values are in *currency units*: the currency is not stated in the source (D-05).
Percentages are on a 0–100 scale, and changes are in percentage points (pp). Every ratio is a **ratio of sums**,
never a mean of row ratios. A denominator ≤ 0 returns NaN, shown as "n/a" (`safe_div`).
**Python:** `src/metrics.py` (single source; notebooks, dashboard and tests import it). **SQL:** `sql/*.sql` (DuckDB),
checked against Python in `tests/test_sql.py`.

| # | KPI | Business objective | Formula | Level | Units | Edge cases / assumptions | Python | SQL |
|---|---|---|---|---|---|---|---|---|
| 1 | Total revenue | Scale of sales | Σ sales | any | currency | none | `summarize()` → `revenue` | `q01_company_kpis` |
| 2 | Total gross profit | Profit before operating costs | Σ gross_profit; cross-check Σ sales − Σ cost | any | currency | Must reconcile within 0.01 per row | `summarize()` → `gross_profit` | `q01` (`gp_check`) |
| 3 | Total manufacturing cost | Cost of goods | Σ cost | any | currency | Manufacturing cost only, not total business cost | `summarize()` → `cost` | `q01` |
| 4 | Weighted gross margin | Profitability rate | 100 · Σ GP / Σ sales | any | % | Any simple mean of product margins is labelled "unweighted" | `add_ratios()` | `q01`, `q03` |
| 5 | Gross profit per unit | Profit per item sold | Σ GP / Σ units | any | currency/unit | units = 0 gives n/a | `add_ratios()` | `q02`, `q08` |
| 6 | Revenue contribution | Revenue dependence | 100 · revenueᵢ / revenue_denominator | product, division, factory, region | % | The denominator is the **selected portfolio** by default; `_of_company` columns use the whole company | `add_contribution()` | `q05_q06` |
| 7 | Profit contribution | Profit dependence | 100 · GPᵢ / GP_denominator | same | % | Same as KPI 6. With losses, shares can exceed 100% (flag it) | `add_contribution()` | `q05_q06` |
| 8 | Average selling price | Price level | Σ sales / Σ units | any | currency/unit | Constant within each product in this data | `add_ratios()` | `q08` |
| 9 | Manufacturing cost per unit | Unit cost level | Σ cost / Σ units | any | currency/unit | Constant within each product | `add_ratios()` | `q08` |
| 10 | Cost-to-revenue ratio | Cost intensity | 100 · Σ cost / Σ sales | any | % | Equals 100 − KPI 4. This is an identity, not a finding | `add_ratios()` | `q01` |
| 11 | Margin volatility | Margin stability | Sample std (ddof=1) of monthly weighted margins | product, division, company | pp | Uses months with sales > 0 only; needs ≥ 6 such months, otherwise "insufficient periods". Values below 1e-6 pp count as 0 | `margin_volatility()` | none |
| 12 | Contribution gap | Profit vs revenue weight | KPI 7 − KPI 6 | product, division, factory | pp | Positive: more profit share than revenue share. The gaps sum to 0 | `add_contribution()` | `q05_q06` |
| 13 | Profit concentration | Dependency risk | Top-1/3/5 share; smallest n whose cumulative share reaches the threshold (the item that crosses it is included) | product, division, factory, region, state | %, count | Threshold is configurable (default 80%). Requires values ≥ 0 | `pareto()`, `pareto_summary()` | `q07`, `q07b` |
| 14 | HHI | Portfolio concentration | Σ (share as a fraction)² | same | 0–1 (also ×10,000 points) | 1/n = even split. Effective number = 1/HHI. A portfolio measure, not an antitrust test | `hhi()` | `q07c_hhi` |
| 15 | Price-to-cost ratio | Markup | avg selling price / cost per unit | product | × | Gross profit ÷ cost is never called ROI | `add_ratios()` | `q08` |
| 16 | Growth | Momentum | (current − previous) / previous | month, quarter, year | % | previous ≤ 0 gives n/a | `growth_pct()` | `q04` (LAG), `q12` |
| 17 | Margin change: mix and rate effects | Why margin moved | Mix = Σ(s₁−s₀)m₀; Rate = Σ s₁(m₁−m₀) | period pair | pp | An entering product has m₀ := m₁. Mix + Rate equals the actual change exactly | `sales_mix.decompose()` | none |
| 18 | Margin gap value | Financial exposure | revenue × max(0, benchmark − margin) / 100 | product | currency | A hypothetical upper bound, assuming unchanged volume | `add_review_flags()` | `q09` |
| 19 | Factory-associated gross margin | Portfolio economics by factory | KPI 4 over the products mapped to each factory | factory | % | Not factory operating efficiency | `factory_table()` | `q10` |

**Risk bands (illustrative, D-07):** Critical < 15%; High risk 15–30%; Moderate 30% up to the benchmark; Strong ≥ benchmark.
The benchmark defaults to the company weighted margin. All bands are configurable in the dashboard.
