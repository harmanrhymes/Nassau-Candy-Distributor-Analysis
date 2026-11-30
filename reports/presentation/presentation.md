# Product Line Profitability & Margin Performance
## Nassau Candy Distributor
Harmandeep Singh · Unified Mentor industry project · November 2026

---

# The business question

- Revenue and volume can hide weak economics
- Management lacks visibility into:
    - which product lines deliver the highest gross margin
    - whether high-sales products are actually profitable
    - how profitability differs by division
    - which products are margin risks
- Goal: replace intuition with verified, reproducible evidence

---

# Data and how it was validated

- 10,194 transaction rows · 15 products · 3 divisions · Jan 2024 – Dec 2025
- All 32 preliminary figures reproduced. Every row reconciles: Sales − Cost = Gross Profit
- Issues found and handled, not hidden:
    - 313 possible duplicate rows → kept, flagged, sensitivity-tested (margin 65.91% → 65.86%)
    - Ship dates 904–1,642 days after order → quarantined (no logistics claims)
    - Order ID = customer + product key, not an order
    - Fizzy Lifting Drinks: Sugar (CSV) vs Other (mapping)
- Python pipeline, DuckDB SQL cross-check, 83 automated tests

---

# Headline numbers

| Revenue | Gross profit | Gross margin | GP per unit |
|---:|---:|---:|---:|
| 141,783.63 | 93,442.80 | 65.91% | 2.42 |

- Revenue +44.64% and gross profit +44.93% (2025 vs 2024)
- Values in *currency units*: the currency is not stated in the data
- Gross profit = sales − manufacturing cost (not net profit)

---

# Who makes the profit?

![](../../outputs/charts/fig03_product_gross_profit.png)

Five Wonka Bars = 95.06% of gross profit. Revenue leader Triple Dazzle Caramel ranks only #2 on profit.

---

# Profitability matrix

![](../../outputs/charts/fig04_profitability_matrix.png)

Kazookles: 7.69% margin (critical). Lickable Wallpaper: 50% margin on the highest unit cost.

---

# Concentration: tested, not assumed

![](../../outputs/charts/fig06_pareto_gross_profit.png)

5 of 15 products reach 80% of profit (95.06%). HHI 0.183 ≈ 5.5 equal products. Chocolate = 95.06%.

---

# Why does margin move? Mix, not price

![](../../outputs/charts/fig08_mix_effect.png)

Prices and unit costs never change → product volatility = 0. The +0.13 pp change in 2025 is 100% mix.

---

# Recommendations (proposals for investigation)

| Theme | Action | Evidence |
|---|---|---|
| Protect | Safeguard supply and pricing of the 5 chocolate bars | Strong |
| Review | Reprice or re-cost Kazookles (30% margin needs +31.87% price or −24.17% cost) | Strong |
| Improve | Negotiate Lickable Wallpaper's unit cost (up to ~1,250 GP) | Moderate |
| Develop | Growth tests for high-margin sugar lines | Weak |
| Diversify | Monitor dependence on one family and two factories | Strong |

---

# Limits and next steps

- Gross profit only: no freight, selling or overhead costs
- No price variation or promotion data → no elasticity claims
- Low sales ≠ low demand (coverage and inventory unknown)
- Next: operating costs → contribution margin; price tests; reliable order and shipment keys
- Dashboard: 10 pages, filters, what-if simulator: `streamlit run dashboard/app.py`
