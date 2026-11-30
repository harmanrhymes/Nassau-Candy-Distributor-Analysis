-- name: q01_company_kpis
-- Company KPIs. Margin is a ratio of sums (revenue-weighted), never AVG(row margin).
SELECT SUM(sales)                                   AS revenue,
       SUM(cost)                                    AS cost,
       SUM(gross_profit)                            AS gross_profit,
       SUM(sales) - SUM(cost)                       AS gp_check,
       SUM(units)                                   AS units,
       100 * SUM(gross_profit) / SUM(sales)         AS gross_margin_pct,
       SUM(gross_profit) / SUM(units)               AS gross_profit_per_unit,
       SUM(sales) / SUM(units)                      AS avg_selling_price,
       SUM(cost) / SUM(units)                       AS cost_per_unit,
       100 * SUM(cost) / SUM(sales)                 AS cost_to_revenue_pct
FROM tx;

-- name: q04_monthly
-- Monthly performance with month-over-month growth via LAG (NULLIF avoids divide-by-zero).
WITH m AS (
    SELECT DATE_TRUNC('month', order_date) AS month, SUM(sales) AS revenue,
           SUM(gross_profit) AS gross_profit, SUM(units) AS units
    FROM tx GROUP BY 1)
SELECT month, revenue, gross_profit, units,
       100 * gross_profit / revenue AS gross_margin_pct,
       100 * (revenue - LAG(revenue) OVER (ORDER BY month))
           / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) AS revenue_mom_pct
FROM m ORDER BY month;

-- name: q12_year_over_year
-- Same calendar month, 2025 vs 2024 (comparable periods).
WITH m AS (
    SELECT YEAR(order_date) AS yr, MONTH(order_date) AS mon,
           SUM(sales) AS revenue, SUM(gross_profit) AS gross_profit
    FROM tx GROUP BY 1, 2)
SELECT mon,
       MAX(CASE WHEN yr = 2024 THEN revenue END) AS revenue_2024,
       MAX(CASE WHEN yr = 2025 THEN revenue END) AS revenue_2025,
       100 * (MAX(CASE WHEN yr = 2025 THEN revenue END) - MAX(CASE WHEN yr = 2024 THEN revenue END))
           / NULLIF(MAX(CASE WHEN yr = 2024 THEN revenue END), 0) AS revenue_yoy_pct,
       MAX(CASE WHEN yr = 2024 THEN gross_profit END) AS gp_2024,
       MAX(CASE WHEN yr = 2025 THEN gross_profit END) AS gp_2025
FROM m GROUP BY mon ORDER BY mon;
