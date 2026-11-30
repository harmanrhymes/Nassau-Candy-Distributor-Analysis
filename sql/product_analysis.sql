-- name: q02_product_rankings
-- Product profitability with independent rankings (window functions).
WITH p AS (
    SELECT product_id, product_name, division, SUM(sales) AS revenue, SUM(cost) AS cost,
           SUM(gross_profit) AS gross_profit, SUM(units) AS units, COUNT(*) AS records
    FROM tx GROUP BY product_id, product_name, division)
SELECT *,
       100 * gross_profit / revenue                              AS gross_margin_pct,
       gross_profit / units                                      AS gross_profit_per_unit,
       RANK() OVER (ORDER BY revenue DESC)                       AS revenue_rank,
       RANK() OVER (ORDER BY gross_profit DESC)                  AS gross_profit_rank,
       RANK() OVER (ORDER BY gross_profit / revenue DESC)        AS gross_margin_rank,
       DENSE_RANK() OVER (ORDER BY gross_profit / units DESC)    AS gp_per_unit_dense_rank
FROM p ORDER BY gross_profit DESC;

-- name: q05_q06_contribution
-- Revenue and profit contribution and the contribution gap (percentage points).
WITH p AS (SELECT product_name, SUM(sales) AS revenue, SUM(gross_profit) AS gross_profit
           FROM tx GROUP BY product_name)
SELECT product_name, revenue, gross_profit,
       100 * revenue / SUM(revenue) OVER ()                  AS revenue_contribution_pct,
       100 * gross_profit / SUM(gross_profit) OVER ()        AS profit_contribution_pct,
       100 * gross_profit / SUM(gross_profit) OVER ()
         - 100 * revenue / SUM(revenue) OVER ()              AS contribution_gap_pp
FROM p ORDER BY revenue DESC;

-- name: q08_unit_economics
-- Price, unit cost and unit gross profit; price-to-cost ratio is a markup, not ROI.
SELECT product_name, SUM(sales) / SUM(units) AS avg_selling_price,
       SUM(cost) / SUM(units) AS cost_per_unit,
       SUM(gross_profit) / SUM(units) AS gross_profit_per_unit,
       (SUM(sales) / SUM(units)) / (SUM(cost) / SUM(units)) AS price_to_cost_ratio
FROM tx GROUP BY product_name ORDER BY gross_profit_per_unit DESC;

-- name: q09_high_revenue_low_margin
-- Products above median product revenue but below the company weighted margin.
WITH p AS (SELECT product_name, SUM(sales) AS revenue, 100 * SUM(gross_profit) / SUM(sales) AS margin
           FROM tx GROUP BY product_name),
     t AS (SELECT MEDIAN(revenue) AS med_rev, (SELECT 100 * SUM(gross_profit) / SUM(sales) FROM tx) AS bench FROM p)
SELECT p.product_name, p.revenue, p.margin, t.bench AS benchmark_margin,
       p.revenue * (t.bench - p.margin) / 100 AS margin_gap_value
FROM p, t
WHERE p.revenue > t.med_rev AND p.margin < t.bench
ORDER BY margin_gap_value DESC;

-- name: q13_customer_key_contribution
-- Gross profit by Customer ID. NOTE: Customer ID behaves like an order number (D-16).
WITH c AS (SELECT customer_id, SUM(gross_profit) AS gross_profit FROM tx GROUP BY customer_id)
SELECT COUNT(*) AS customer_ids,
       SUM(gross_profit) AS gross_profit,
       MAX(gross_profit) AS max_gp_per_id,
       MEDIAN(gross_profit) AS median_gp_per_id
FROM c;
