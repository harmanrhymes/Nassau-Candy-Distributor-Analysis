---
title: "Product Line Profitability and Margin Performance Analysis for Nassau Candy Distributor"
subtitle: "An evidence-based study of gross margin, portfolio concentration and sales mix"
author: "Harmandeep Singh — Data Analyst, Unified Mentor industry project"
date: "November 2026"
---

# Abstract

Revenue and volume are incomplete indicators of commercial success for a confectionery distributor. This study analyses 10,194 transaction records (January 2024 – December 2025) covering 15 products in three divisions to determine which products and divisions create gross profit, how concentrated that profit is, and what drives changes in gross margin over time. A reproducible Python and SQL pipeline validated every record (all rows reconcile to Sales − Cost = Gross Profit) and documented material data-quality issues: 313 possible duplicate rows, implausible ship dates, an Order ID that encodes customer and product rather than an order, and one division-classification conflict. The company earned 93,442.80 currency units of gross profit on 141,783.63 of revenue, a revenue-weighted gross margin of 65.91%. Five Wonka Bar products generate 95.06% of gross profit, and the Chocolate division alone 95.06%; the product-level Herfindahl–Hirschman index is 0.183, equivalent to about 5.5 equally sized products. Every product has a single, constant selling price and unit cost, so within-product margin volatility is exactly zero and the entire 0.13 percentage-point margin improvement from 2024 to 2025 is a sales-mix effect. The clearest margin risk is Kazookles (7.69% gross margin); Lickable Wallpaper carries the largest margin gap value (1,250.15). Recommendations are framed as investigations — protect the chocolate core, review Kazookles' price and cost, negotiate Lickable Wallpaper's unit cost, test growth for high-margin sugar lines and reduce dependency risk — together with the operating-cost, pricing and inventory data required before any decision is implemented.

**Keywords:** gross margin; product profitability; Pareto analysis; portfolio concentration; sales-mix variance; confectionery distribution; data quality

# 1. Introduction

Nassau Candy Distributor sells a portfolio of chocolate, sugar and novelty confectionery to customers across the United States and Canada. Management's problem, as stated in the project brief, is a lack of visibility into which product lines deliver the highest gross margin, whether high-selling products are actually profitable, how profitability differs across divisions and which products represent margin risk. Without this, pricing, promotion and portfolio decisions remain reactive.

This paper answers those questions with verified evidence. Its contributions are (1) a validated, reproducible analytical dataset with an audit trail; (2) a formal KPI framework that uses revenue-weighted margins throughout; (3) product, division, factory and regional profitability results; (4) a concentration and Pareto assessment; (5) an exact decomposition of margin change into mix and rate effects; and (6) a transparent what-if model. Each numerical claim in this paper is produced by the project pipeline (`python -m src.pipeline`) and can be traced to a file in `outputs/`.

# 2. Industry background

Distributors earn the difference between selling price and the cost of the goods they supply, and they operate on product portfolios in which a few items typically dominate volume. Two well-established ideas from managerial accounting frame this study. First, profitability must be measured at the level where decisions are made: aggregate figures can hide products that consume resources disproportionately (Cooper & Kaplan, 1988). Second, price is usually the most powerful profit lever, because a price change flows almost entirely to profit while a volume change carries its own costs (Marn & Rosiello, 1992; Nagle & Müller, 2018). For confectionery in particular, portfolios combine high-volume staples with niche novelty lines, which makes concentration and mix analysis central to understanding margin.

# 3. Problem statement

The organisation cannot currently see (a) which product lines deliver the highest gross margin, (b) whether high-sales products are profitable, (c) how profitability varies across divisions, and (d) which products represent margin risk. The analytical task is to measure these using the transaction data supplied, without over-claiming what the data can support.

# 4. Research objectives and questions

The objectives are to quantify product- and division-level gross profitability, assess profit concentration, diagnose cost structure, explain margin movements over time, and provide decision-ready recommendations with stated evidence strength. Eighteen research questions (RQ1–RQ18) were set by the project brief; Table 1 maps them to the sections that answer them.

**Table 1. Research questions and where they are answered**

| RQ | Question (abridged) | Section |
|---|---|---|
| 1–3 | Highest gross profit, gross margin, gross profit per unit | 11.1 |
| 4–6 | Revenue vs profit leaders; high-sales/weak-margin; high-margin/low-volume | 11.2–11.3 |
| 7 | Disproportionate manufacturing cost | 14 |
| 8, 11 | Division strength; dependence on one division | 12 |
| 9–10 | Concentration; products for 80% of revenue and profit | 13 |
| 12–13 | Profitability over time; mix vs rate drivers | 15 |
| 14, 16 | Factory and regional profitability | 16 |
| 15 | Products for repricing, cost reduction or review | 14, 21 |
| 17 | Pricing, cost and mix scenarios | 17 |
| 18 | Additional information needed | 22 |

# 5. Literature review

**Product costing and profitability measurement.** Cooper and Kaplan (1988) argue that companies selling many products make pricing and product-mix decisions with distorted cost information when costs are averaged across products. Kaplan and Cooper (1998) extend this into integrated cost systems that link activity costs to products and customers. The present dataset records only manufacturing cost per transaction, so it supports *gross* product profitability; the literature warns that a full view requires allocating operating costs, which is identified here as a key limitation.

**Pricing as a profit lever.** Marn and Rosiello (1992) show that a small improvement in realised price can raise operating profit faster than an equivalent volume increase, and they introduce the price waterfall as a way of locating where revenue leaks. Nagle and Müller (2018) frame pricing strategy around customer value, price structure and the financial analysis of price changes, including the volume change required to keep profit constant after a price change. This study's gross-profit preservation calculation (Section 17) is a simplified form of that break-even reasoning, limited to gross profit because fixed costs are not observed.

**Sales-mix analysis.** Managerial accounting texts decompose variances in contribution or gross margin into sales-mix and sales-quantity components, isolating the effect of a change in product proportions while holding prices constant (Datar & Rajan, 2021). Section 15 applies the same logic to the gross margin percentage, splitting its change into a mix effect and a rate (within-product margin) effect that sum exactly to the observed change.

**Concentration measurement.** The Pareto principle — that a small share of causes accounts for a large share of effects — was popularised in quality management by Juran (1951). The Herfindahl–Hirschman index (HHI), the sum of squared shares, is widely used to summarise concentration (Rhoades, 1993), and U.S. competition authorities use it to screen mergers (U.S. Department of Justice & Federal Trade Commission, 2023). In this study HHI is used only as a measure of internal portfolio dependency; no competition or antitrust inference is made.

**Gap addressed.** The literature supplies the measurement principles; this study contributes a transparent application to a single distributor's transactional data, with explicit data-quality controls and evidence-strength grading.

# 6. Dataset description

The supplied file *Nassau Candy Distributor.csv* contains 10,194 rows and 18 columns: identifiers (Row ID, Order ID, Customer ID, Product ID), dates (Order Date, Ship Date), shipping method, customer geography (country, region, state/province, city, postal code), product attributes (division, product name) and financial fields (Sales, Units, Gross Profit, Cost). Orders span 2 January 2024 to 31 December 2025 and come from 59 states and provinces in the United States (97.92% of revenue) and Canada (2.08%). Two reference tables were supplied with the brief: coordinates for five factories and a mapping of the 15 products to those factories. The currency is not stated in the source; all monetary values are reported in *currency units*.

# 7. Data quality assessment

An automated audit (`src/data_validation.py`) re-derived every preliminary statistic in the project brief; all 32 were confirmed. Table 2 summarises the substantive findings.

**Table 2. Data quality findings and treatment**

| Check | Result | Treatment |
|---|---|---|
| Missing cells, unparseable values | 0 | None required |
| Sales, units or cost ≤ 0; negative gross profit | 0 rows | Rules implemented and logged (remove 0 rows) |
| Sales − Cost = Gross Profit (tolerance 0.01) | 10,194 of 10,194 rows reconcile | — |
| Exact duplicate rows | 0 | — |
| Rows identical except Row ID | 313 excess rows in 307 groups (620 rows) | Retained, flagged, sensitivity analysis |
| Unit price and unit cost per product | Constant for all 15 products | Basis of the sales-mix analysis |
| Ship Date | 904–1,642 days after Order Date; up to June 2030 | Quarantined; no logistics metrics |
| Year embedded in Order ID | Differs from Order Date on all rows (3 years behind) | Documented, not corrected |
| Order ID structure | Country-Year-CustomerID-ProductID on all rows | Treated as a customer-product key, not an order |
| Customer ID | 5,023 of 5,044 IDs have one order date | Treated as a basket key; no customer-lifetime analysis |
| US postal codes | 449 four-digit ZIPs (leading zero lost) | Padded in a separate column |
| Division vs reference mapping | Fizzy Lifting Drinks: Sugar (CSV) vs Other (mapping); ID prefix `OTH-` | CSV kept as primary; sensitivity analysis |

Two findings change how the data must be interpreted. First, the Order ID is built from the customer and product identifiers, so the 8,549 distinct Order IDs are customer-product keys, not 8,549 orders, contrary to the field description in the brief. Second, the 313 duplicate candidates cannot be classified with the information available: without line numbers or timestamps, a double-entered line is indistinguishable from a genuine repeat line for the same product on the same day. Removing them changes company revenue by 3,499.51 (to 138,284.12) and the gross margin from 65.91% to 65.86%, and changes no product's revenue or gross-profit rank. The conclusions in this paper are therefore robust to this ambiguity.

# 8. Data preprocessing methodology

The raw file is read-only; its SHA-256 hash is checked before and after every run. Processing (`src/data_cleaning.py`) proceeds in logged steps: text standardisation; the brief's validity rules (applied and logged even though they remove nothing); snake_case renaming; duplicate flagging; Order ID parsing; ship-date quarantine; postal-code repair; and a many-to-one join to the factory reference table, which is asserted not to change the row count. All flags are added as columns rather than applied as deletions. The resulting `validated_transactions.csv` keeps all 10,194 rows. A de-identified daily product–state aggregate (no customer, city or postal fields) feeds the dashboard. The same validated file is queried by DuckDB SQL; automated tests confirm that SQL and Python produce identical KPIs, ranks, Pareto counts and HHI.

# 9. Financial KPI framework

All ratios are ratios of sums, so they remain correct after any filter. Table 3 lists the core definitions; the full dictionary with edge cases is in `KPI_DICTIONARY.md`.

**Table 3. Core KPI definitions**

| KPI | Formula | Note |
|---|---|---|
| Gross margin (%) | 100 × Σ gross profit / Σ sales | Revenue-weighted; never a mean of row margins |
| Gross profit per unit | Σ gross profit / Σ units | Uses total units |
| Revenue contribution (%) | 100 × item revenue / portfolio revenue | Denominator stated (selection or company) |
| Profit contribution (%) | 100 × item gross profit / portfolio gross profit | As above |
| Contribution gap (pp) | profit contribution − revenue contribution | Positive = more profitable than its revenue weight |
| Cost-to-revenue (%) | 100 × Σ cost / Σ sales | Equals 100 − gross margin (identity) |
| Margin volatility (pp) | Standard deviation of monthly weighted margins | Months with sales only; ≥ 6 months required |
| HHI | Σ (share as a fraction)² | 1/n = perfectly even; 1 = single item |

Gross profit here is sales minus *recorded manufacturing cost*. It is not net, operating or contribution profit, because freight, warehousing, selling and overhead costs are absent.

# 10. Exploratory data analysis

## 10.1 Company performance

Over the two years the company recorded revenue of 141,783.63, manufacturing cost of 48,340.83 and gross profit of 93,442.80 on 38,654 units. The weighted gross margin is 65.91%, gross profit per unit 2.42, average selling price 3.67 and average manufacturing cost per unit 1.25.

## 10.2 Growth and timing

Revenue grew 44.64% from 2024 (57,956.20) to 2025 (83,827.43), and gross profit grew 44.93% (38,151.43 to 55,291.37). Sales build through each year: the fourth quarter held 39.05% of 2024 revenue and 37.47% of 2025 revenue, with peaks in September, November and December in both years (Figure 1). Two years of data are not enough to establish robust seasonality; the pattern is consistent across both years but should be confirmed with a longer history.

![Figure 1. Monthly revenue and gross profit, January 2024 – December 2025.](../../outputs/charts/fig01_monthly_revenue_gp.png)

The monthly gross margin stays within a narrow band, from 64.54% (March 2024) to 66.75% (January 2025) (Figure 2). Section 15 shows that this movement is entirely explained by product mix.

![Figure 2. Monthly revenue-weighted gross margin (axis zoomed).](../../outputs/charts/fig02_monthly_margin.png)

# 11. Product profitability findings

## 11.1 Rankings (RQ1–RQ3)

Table 4 ranks the 15 products. Wonka Bar – Scrumdiddlyumptious generates the most gross profit (19,357.50; 20.72% of the total). The highest gross margins belong to Everlasting Gobstopper (80.00%) and Hair Toffee (77.78%), but both have only 3 and 4 records respectively; among products with substantial evidence, Wonka Bar – Nutty Crunch Surprise leads at 71.35%. Lickable Wallpaper earns by far the most gross profit per unit (10.00) despite a below-average 50.00% margin, because it is the highest-priced item (20.00 per unit).

**Table 4. Product profitability (full company, sorted by gross profit)**

| Product | Division | Records | Revenue | Gross profit | Margin % | GP/unit | GP share % | Gap (pp) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Wonka Bar – Scrumdiddlyumptious | Chocolate | 2,064 | 27,874.80 | 19,357.50 | 69.44 | 2.50 | 20.72 | +1.06 |
| Wonka Bar – Triple Dazzle Caramel | Chocolate | 2,015 | 28,485.00 | 18,610.20 | 65.33 | 2.45 | 19.92 | −0.17 |
| Wonka Bar – Milk Chocolate | Chocolate | 2,137 | 26,867.75 | 17,443.37 | 64.92 | 2.11 | 18.67 | −0.28 |
| Wonka Bar – Nutty Crunch Surprise | Chocolate | 1,810 | 23,574.95 | 16,819.95 | 71.35 | 2.49 | 18.00 | +1.37 |
| Wonka Bar – Fudge Mallows | Chocolate | 1,818 | 24,890.40 | 16,593.60 | 66.67 | 2.40 | 17.76 | +0.20 |
| Lickable Wallpaper | Other | 94 | 7,860.00 | 3,930.00 | 50.00 | 10.00 | 4.21 | −1.34 |
| Wonka Gum | Other | 120 | 597.50 | 310.70 | 52.00 | 0.65 | 0.33 | −0.09 |
| Everlasting Gobstopper | Sugar | 3 | 130.00 | 104.00 | 80.00 | 8.00 | 0.11 | +0.02 |
| Kazookles | Other | 96 | 1,205.75 | 92.75 | 7.69 | 0.25 | 0.10 | −0.75 |
| Hair Toffee | Sugar | 4 | 76.50 | 59.50 | 77.78 | 3.50 | 0.06 | +0.01 |
| Fizzy Lifting Drinks | Sugar | 6 | 78.75 | 47.25 | 60.00 | 2.25 | 0.05 | −0.00 |
| Laffy Taffy | Sugar | 10 | 53.73 | 33.48 | 62.31 | 1.24 | 0.04 | −0.00 |
| SweeTARTS | Sugar | 10 | 61.50 | 28.70 | 46.67 | 0.70 | 0.03 | −0.01 |
| Nerds | Sugar | 4 | 15.00 | 7.00 | 46.67 | 0.70 | 0.01 | −0.00 |
| Fun Dip | Sugar | 3 | 12.00 | 4.80 | 40.00 | 0.60 | 0.01 | −0.00 |

![Figure 3. Gross profit by product, with share of company gross profit.](../../outputs/charts/fig03_product_gross_profit.png)

## 11.2 Revenue leaders versus profit leaders (RQ4–RQ5)

The revenue leader is not the profit leader. Wonka Bar – Triple Dazzle Caramel has the highest revenue (28,485.00) but ranks second in gross profit, because its 65.33% margin is below Scrumdiddlyumptious's 69.44%. Triple Dazzle Caramel and Milk Chocolate (64.92%) are the two highest-revenue products with below-average margins; their gaps are small (0.57 and 0.98 percentage points), but on large revenue they represent 162.90 and 263.88 of gross profit relative to the portfolio margin. Lickable Wallpaper (50.00%) and Kazookles (7.69%) are also above-median-revenue products with below-average margins.

## 11.3 Profitability matrix (RQ6)

Products were segmented by revenue (above or below the median of 597.50) and margin (above or below the 65.91% weighted portfolio margin) (Figure 4). Three chocolate bars are *high revenue / high margin* (protect); Triple Dazzle Caramel, Milk Chocolate, Lickable Wallpaper and Kazookles are *high revenue / low margin* (investigate pricing or cost); Everlasting Gobstopper and Hair Toffee are *low revenue / high margin* (test expansion); the remaining six are *low revenue / low margin* (strategic review). The thresholds are analytical assumptions. Re-running the segmentation with three alternative threshold pairs changes the segment of 6 of the 15 products, notably the two near-average chocolate bars. The segmentation is therefore a screening device, not a verdict.

![Figure 4. Profitability matrix: product revenue (log scale) against gross margin.](../../outputs/charts/fig04_profitability_matrix.png)

Low recorded sales must not be read as commercial failure. The dataset contains no information on distribution coverage, availability or market size, and seven Sugar products appear in only 3–10 records each.

# 12. Division performance findings (RQ8, RQ11)

Chocolate dominates every measure: 92.88% of revenue, 95.06% of gross profit and 88.68% of manufacturing cost, with a weighted margin of 67.45% (Table 5, Figure 5). Other earns 6.82% of revenue but only 4.64% of gross profit (a −2.18 pp contribution gap) at a 44.84% margin, the clearest *structural* margin issue: its margin is pulled down by Kazookles and by Lickable Wallpaper's 50% margin. Sugar's weighted margin (66.61%) is close to Chocolate's, but it rests on 40 records and 427.48 of revenue, so its evidence strength is weak.

**Table 5. Division scorecard**

| Division | Products | Records | Revenue | Gross profit | Weighted margin % | Unweighted mean margin % | Revenue share % | GP share % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chocolate | 5 | 9,844 | 131,692.90 | 88,824.62 | 67.45 | 67.54 | 92.88 | 95.06 |
| Other | 3 | 310 | 9,663.25 | 4,333.45 | 44.84 | 36.56 | 6.82 | 4.64 |
| Sugar | 7 | 40 | 427.48 | 284.73 | 66.61 | 59.06 | 0.30 | 0.30 |

The weighted and unweighted margins diverge sharply for Other (44.84% vs 36.56%) and Sugar (66.61% vs 59.06%), illustrating why the brief's "average margin by division" is computed as a revenue-weighted figure. Using the reference classification for Fizzy Lifting Drinks moves Sugar's margin to 68.10% and Other's to 44.97%; no conclusion changes.

![Figure 5. Division shares of revenue, gross profit and manufacturing cost.](../../outputs/charts/fig05_division_shares.png)

The company therefore depends heavily on one division: the division-level HHI for gross profit is 0.906 (an effective number of 1.10 divisions).

# 13. Profit concentration findings (RQ9–RQ10)

The 80/20 pattern was tested rather than assumed. Five of 15 products (33.33%) are needed to reach 80% of revenue (cumulative 92.88%) and five to reach 80% of gross profit (95.06%); four products reach only 76.26% and 77.30% respectively (Figure 6). The pattern is closer to "one-third of products, nine-tenths of profit" than to 80/20. The top product holds 20.72% of gross profit, the top three 59.30% and the top five 95.06%. The product-level HHI is 0.183 for gross profit, against 0.067 for an even split across 15 products, equivalent to about 5.5 equally sized products. In practice the five chocolate bars are similar in size, so dependence is on the *chocolate family* rather than on a single bar.

![Figure 6. Pareto of gross profit by product.](../../outputs/charts/fig06_pareto_gross_profit.png)

Concentration across other levels (Table 6) shows two factory-associated portfolios carrying 95.06% of gross profit, while customer geography is relatively diversified: three of four regions are needed to reach 80% of revenue and 16 of 59 states and provinces.

**Table 6. Concentration of gross profit by level**

| Level | Items | Items for ≥ 80% | Top-1 share % | HHI (0–1) | Effective number |
|---|---:|---:|---:|---:|---:|
| Product | 15 | 5 | 20.72 | 0.183 | 5.46 |
| Division | 3 | 1 | 95.06 | 0.906 | 1.10 |
| Factory | 5 | 2 | 56.47 | 0.470 | 2.13 |
| Region | 4 | 3 | 32.63 | 0.266 | 3.75 |
| State/province | 59 | 16 | 19.78 | 0.077 | 13.07 |

# 14. Cost structure analysis (RQ7, RQ15)

High total cost largely reflects volume, not inefficiency: the five chocolate bars account for 88.68% of manufacturing cost because they sell 96.43% of units. Unit economics separate genuine margin problems from scale (Figure 7). Kazookles sells at 3.25 per unit against a 3.00 unit cost (price-to-cost ratio 1.08), leaving 0.25 of gross profit per unit; it is the only product in the *Critical* band (< 15% margin). Lickable Wallpaper's 10.00 unit cost is the highest in the portfolio, giving a 50.00% margin; at the portfolio margin it would generate an additional 1,250.15 of gross profit, the largest margin gap value of any product.

![Figure 7. Unit manufacturing cost against selling price per unit, with equal-margin lines.](../../outputs/charts/fig07_unit_cost_vs_price.png)

Review flags were set by transparent rules: repricing review for margins below 30%; cost review where the margin is at least 5 pp below the portfolio margin and the product carries at least 1% of company cost; portfolio review for low-revenue, below-benchmark products contributing under 0.5% of gross profit; and no flag for products with fewer than 30 records. Kazookles receives repricing and cost-renegotiation flags, Lickable Wallpaper a cost-renegotiation flag and Wonka Gum a portfolio-review flag. These flags call for investigation: without external price data, a price cannot be called uncompetitive, and without supplier cost data, sourcing cannot be called inefficient.

# 15. Margin volatility and sales-mix analysis (RQ12–RQ13)

Each product has exactly one selling price and one unit cost across all 10,194 rows (verified within 10⁻⁶). Within-product margin volatility is therefore zero for all ten products with at least six active months. Nevertheless, the company margin has a monthly volatility of 0.53 pp, Chocolate 0.24 pp, Other 10.17 pp and Sugar 11.08 pp. These movements must come from changes in the *mix* of products sold.

The margin change between periods was decomposed exactly as

- Mix effect = Σ (s₁ − s₀) × m₀
- Rate effect = Σ s₁ × (m₁ − m₀)

where *s* is a product's revenue share and *m* its margin. The two components sum to the observed change, and an automated test checks that they reconcile. From 2024 (65.83%) to 2025 (65.96%) the margin rose by 0.13 pp; the mix effect is +0.13 pp and the rate effect is zero (Figure 8). The largest positive contribution came from Nutty Crunch Surprise, whose revenue share rose by 1.50 pp, and the largest negative from Milk Chocolate, whose share fell by 1.13 pp. Month to month, margin changes of up to 1.92 pp are likewise entirely mix-driven.

![Figure 8. Mix effect by product on the 2025 vs 2024 margin change.](../../outputs/charts/fig08_mix_effect.png)

The commercial implication is that, in this dataset, margin is managed through *what is sold*, not through price realisation, which never varied. Shifting volume towards higher-margin bars such as Nutty Crunch Surprise and Scrumdiddlyumptious raises the margin even with every price unchanged.

# 16. Factory and geographical analysis (RQ14, RQ16)

Using the supplied product-to-factory mapping, products associated with Lot's O' Nuts generate 52,771.05 of gross profit (56.47%) at a 69.13% margin, and Wicked Choccy's 36,053.57 (38.58%) at 65.13% (Figure 9). Secret Factory's portfolio (50.59% margin) depends on Lickable Wallpaper for 90.46% of its gross profit, and The Other Factory's portfolio has an 11.87% margin because of Kazookles. These are the gross profits of *associated products*. They do not measure factory operating efficiency, because overhead, labour, capacity and shipment-origin data are absent.

![Figure 9. Gross profit and margin of products associated with each factory.](../../outputs/charts/fig09_factory.png)

Customer regions are balanced: Pacific 32.66% of revenue, Atlantic 29.06%, Interior 22.60% and Gulf 15.69% (Figure 10). Regional margins range only from 65.47% (Atlantic) to 66.43% (Interior). Because every product carries the same price and cost in every region, these differences are entirely product mix; re-pricing each region's mix at company product margins reproduces its actual margin exactly. California (19.69%), New York (10.96%) and Texas (9.46%) are the largest states. Low recorded sales in a state are not evidence of weak demand, since distribution coverage and market size are unknown.

![Figure 10. Revenue share and gross margin by customer region.](../../outputs/charts/fig10_regions.png)

# 17. Pricing and cost scenario analysis (RQ17)

All scenarios are hypothetical arithmetic on verified baselines (Table 7). Prices never varied in the data, so no elasticity can be estimated, and volume changes are stated assumptions.

**Table 7. Illustrative scenarios (all hypothetical)**

| Scenario | Gross profit change | Scenario margin % |
|---|---:|---:|
| A: +5% selling price, all products, volume unchanged | +7,089.18 | 67.53 |
| B: −5% unit manufacturing cost, all products | +2,417.04 | 67.61 |
| C: −10% volume, all products | −9,344.28 | 65.91 |
| E: +5% price with −5% volume, all products | +2,062.58 | 67.53 |
| Kazookles +10% price | +120.58 | 65.93 |
| Kazookles −10% unit cost | +111.30 | 65.98 |

For Kazookles to reach a 30% margin, its price would need to rise 31.87% (to 4.29) or its unit cost fall 24.17% (to 2.28). Because its unit margin is so thin, a 10% price increase would preserve its baseline gross profit even if units fell by 56.5%, whereas the same increase on Triple Dazzle Caramel tolerates only a 13.3% unit decline. This *gross-profit preservation* volume is not a full break-even, which would require fixed costs.

An illustrative, constrained mix scenario moved 20% of revenue from below-benchmark products to above-benchmark products within the same division, holding total revenue, prices and costs fixed. It raises gross profit by 452.68 and the margin to 66.22%. Capacity, demand and substitutability are unknown, so this is a sizing exercise, not an achievable plan.

# 18. Statistical and sensitivity validation

Inferential statistics were deliberately limited. The unit of evidence is the product (*n* = 15), not the transaction: with fixed unit economics, thousands of rows would only repeat each product's single price–cost pair, and transaction-level hypothesis tests would give false precision. At product level, Spearman rank correlations show that revenue and gross profit move together (ρ = 0.975), which is largely mechanical (gross profit = revenue × margin). Revenue and margin are not significantly associated (ρ = 0.433, *p* = 0.107), so being large does not imply being high-margin. The correlation between gross margin and cost-to-revenue ratio is −1.000 because it is an identity, not a finding. Sensitivity analyses covered duplicates (Section 7), division classification (Section 12) and matrix thresholds (Section 11.3); none alters the headline conclusions.

# 19. Results and discussion

The evidence supports five conclusions. (1) Profit is concentrated in the chocolate core: five bars, made at two associated factories, generate 95.06% of gross profit at margins between 64.92% and 71.35%. (2) Revenue rank and profit rank diverge at the top: the revenue leader, Triple Dazzle Caramel, earns a below-average margin. (3) Margin risk is narrow and specific: Kazookles is the only critically low-margin product, and Lickable Wallpaper is the only material cost-structure question. (4) Margin movement is a mix phenomenon: with constant unit economics, every change in company, division or regional margin is explained by what was sold. (5) Much of the portfolio cannot yet be judged: seven Sugar products have 3–10 records each.

These findings are consistent with the costing literature's warning that averages hide product-level economics (Cooper & Kaplan, 1988): the company margin of 65.91% hides a spread from 7.69% to 80.00%. The price-lever argument of Marn and Rosiello (1992) is visible in Scenario A, where a 5% price increase adds 7,089.18 of gross profit compared with 2,417.04 from a 5% cost reduction. It cannot be tested empirically here, however, because no price variation was observed.

# 20. Business implications

- **Pricing:** price is the strongest gross-profit lever on paper, but without elasticity data any increase must be tested, starting with the product whose economics most need it (Kazookles).
- **Sourcing:** Lickable Wallpaper's unit cost is the clearest negotiation target; supplier-level data are needed before acting.
- **Assortment:** low-volume sugar lines with high margins merit controlled growth tests, not removal.
- **Resilience:** dependence on one product family and two factory-associated portfolios is a concentration risk that management should monitor.
- **Reporting:** margin should be reported with a mix decomposition, so that a margin decline is not mistaken for price erosion.

# 21. Strategic recommendations

Each recommendation is a proposal for investigation, graded by evidence strength (Table 8).

**Table 8. Recommendation register**

| # | Theme | Recommendation | Evidence | Indicative impact | Owner |
|---|---|---|---|---|---|
| R1 | Review | Reprice or re-cost Kazookles (7.69% margin) | Strong (96 records, 23 months) | ~702 GP at portfolio-margin parity; ~269 GP at a 30% margin | Pricing / Procurement |
| R2 | Improve | Negotiate Lickable Wallpaper's unit cost (10.00; 50% margin) | Moderate (94 records) | Up to ~1,250 GP at portfolio-margin parity | Procurement |
| R3 | Improve | Margin watch on Triple Dazzle Caramel and Milk Chocolate | Strong | ~427 GP combined at parity | Commercial finance |
| R4 | Protect | Safeguard supply and pricing of the five chocolate bars | Strong | Defensive (95.06% of GP) | Supply chain / Sales |
| R5 | Develop | Growth tests for Everlasting Gobstopper and Hair Toffee | Weak (3–4 records) | Not defensibly calculable | Marketing |
| R6 | Review | Portfolio review of Wonka Gum (52%; 0.65 GP/unit) | Moderate (120 records) | Small (0.33% of GP) | Category management |
| R7 | Diversify | Monitor family and factory dependency; build non-chocolate contribution | Strong | Risk reduction | Strategy |

Impact figures are upper-bound gross-profit sizes that assume unchanged volume. No product should be discontinued on low sales alone: fixed and variable costs, demand, complementarity, contracts and strategic role must be assessed first. A proposed 30-60-90-day plan (a proposal, not a verified strategy) is: in 30 days, validate the data issues with the data owner and review cost sheets for Kazookles and Lickable Wallpaper; in 60 days, design a Kazookles pricing test and a supplier negotiation brief; in 90 days, decide on actions and add operating-cost data so that analysis can move from gross to contribution margin.

# 22. Research limitations

- **Gross profit only.** Operating, freight, selling and overhead costs are absent, so net and contribution profitability cannot be measured.
- **No price variation, promotions, inventory, capacity or market data.** Elasticity, promotional effects and true demand cannot be inferred.
- **Data-quality ambiguities.** These are the duplicate candidates, the unreliable ship dates, the Order ID/date inconsistency, Customer ID behaving as an order key, the unconfirmed currency and the division conflict.
- **Small evidence base.** There are only 15 products, and the Sugar division has just 40 records.
- **Scope inconsistency.** The supplied project conclusion refers to shipping-route efficiency and delivery reliability. The data cannot support logistics analysis, so it was placed out of scope and is recorded in the decision log.
- **Two years of history.** This limits conclusions about seasonality.

# 23. Future research

Future work should (1) add operating-cost allocations, in the spirit of activity-based costing, to measure contribution margin; (2) collect price and promotion history to estimate elasticity; (3) obtain reliable order, shipment and customer keys, which would make basket, customer-profitability and genuine logistics analysis possible; and (4) extend the time series to test seasonality formally.

# 24. Conclusion

Nassau Candy's gross profitability is strong on average (65.91%) but highly concentrated: five chocolate bars produce 95.06% of gross profit. Margin over time is driven entirely by sales mix, because product-level prices and costs did not change. The clearest opportunities are specific and testable: Kazookles' price–cost structure, Lickable Wallpaper's unit cost and the mix between near-average and above-average chocolate bars. Acting on them responsibly requires the operating-cost, pricing and inventory data identified above.

# References

Cooper, R., & Kaplan, R. S. (1988). Measure costs right: Make the right decisions. *Harvard Business Review, 66*(5), 96–103.

Datar, S. M., & Rajan, M. V. (2021). *Horngren's cost accounting: A managerial emphasis* (17th ed.). Pearson.

Juran, J. M. (1951). *Quality control handbook*. McGraw-Hill.

Kaplan, R. S., & Cooper, R. (1998). *Cost & effect: Using integrated cost systems to drive profitability and performance*. Harvard Business School Press.

Marn, M. V., & Rosiello, R. L. (1992). Managing price, gaining profit. *Harvard Business Review, 70*(5), 84–93.

Nagle, T. T., & Müller, G. (2018). *The strategy and tactics of pricing: A guide to growing more profitably* (6th ed.). Routledge.

Rhoades, S. A. (1993). The Herfindahl–Hirschman index. *Federal Reserve Bulletin, 79*, 188–189.

U.S. Department of Justice & Federal Trade Commission. (2023). *Merger guidelines*.

# Appendix A. Reproducibility

The raw file's SHA-256 is `6ae9208e77ce410e90073b19813d29f89853ce9f3cce43d41f9643781696e94f`. Running `python -m src.pipeline`, `python -m src.sql_runner` and `pytest` regenerates every table and figure and runs 83 automated tests, including SQL–Python reconciliation. Table sources: Table 4 `outputs/tables/product_profitability.csv`; Table 5 `division_performance.csv`; Table 6 `concentration_summary.csv`; Table 7 `scenario_presets.csv`.

# Appendix B. Decision log summary

Twenty-two methodological decisions (D-01 to D-22) are documented in `DECISION_LOG.md`, including scope (logistics excluded), duplicate retention, division classification, date quarantine, currency labelling, matrix thresholds, risk bands, the volatility method, the mix/rate method, the treatment of Order ID and Customer ID, postal-code repair and the materiality rules for review flags.
