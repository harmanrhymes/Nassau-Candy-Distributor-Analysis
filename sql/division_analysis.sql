-- name: q03_division_margins
-- Weighted division margins next to the (labelled) unweighted mean of product margins.
WITH prod AS (SELECT division, product_id, SUM(gross_profit) / SUM(sales) AS m
              FROM tx GROUP BY division, product_id)
SELECT d.division, d.revenue, d.gross_profit, d.records, d.products,
       100 * d.gross_profit / d.revenue                AS weighted_margin_pct,
       100 * AVG(prod.m)                               AS unweighted_mean_product_margin_pct,
       100 * d.revenue / SUM(d.revenue) OVER ()        AS revenue_contribution_pct,
       100 * d.gross_profit / SUM(d.gross_profit) OVER () AS profit_contribution_pct
FROM (SELECT division, SUM(sales) AS revenue, SUM(gross_profit) AS gross_profit,
             COUNT(*) AS records, COUNT(DISTINCT product_id) AS products
      FROM tx GROUP BY division) d
JOIN prod USING (division)
GROUP BY d.division, d.revenue, d.gross_profit, d.records, d.products
ORDER BY d.gross_profit DESC;

-- name: q10_factory_profitability
-- Gross profit of products associated with each factory (JOIN to reference tables).
SELECT f.factory, f.latitude, f.longitude, COUNT(DISTINCT t.product_id) AS products,
       SUM(t.sales) AS revenue, SUM(t.gross_profit) AS gross_profit,
       100 * SUM(t.gross_profit) / SUM(t.sales) AS gross_margin_pct
FROM tx t
JOIN product_factory pf ON pf.product_name = t.product_name
JOIN factories f ON f.factory = pf.factory
GROUP BY f.factory, f.latitude, f.longitude
ORDER BY gross_profit DESC;

-- name: q11_regional_profitability
SELECT region, country_region, SUM(sales) AS revenue, SUM(gross_profit) AS gross_profit,
       100 * SUM(gross_profit) / SUM(sales) AS gross_margin_pct,
       100 * SUM(sales) / SUM(SUM(sales)) OVER () AS revenue_share_pct
FROM tx GROUP BY region, country_region ORDER BY revenue DESC;
