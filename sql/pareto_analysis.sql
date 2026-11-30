-- name: q07_pareto_gross_profit
-- Running total of gross profit share; in_80pct_set includes the crossing product.
WITH p AS (SELECT product_name, SUM(gross_profit) AS gp FROM tx GROUP BY product_name),
     r AS (SELECT product_name, gp,
                  100 * gp / SUM(gp) OVER () AS share_pct,
                  100 * SUM(gp) OVER (ORDER BY gp DESC ROWS UNBOUNDED PRECEDING) / SUM(gp) OVER () AS cumulative_pct,
                  ROW_NUMBER() OVER (ORDER BY gp DESC) AS rnk
           FROM p)
SELECT *, COALESCE(LAG(cumulative_pct) OVER (ORDER BY rnk), 0) < 80 AS in_80pct_set
FROM r ORDER BY rnk;

-- name: q07b_pareto_revenue
WITH p AS (SELECT product_name, SUM(sales) AS rev FROM tx GROUP BY product_name),
     r AS (SELECT product_name, rev,
                  100 * SUM(rev) OVER (ORDER BY rev DESC ROWS UNBOUNDED PRECEDING) / SUM(rev) OVER () AS cumulative_pct,
                  ROW_NUMBER() OVER (ORDER BY rev DESC) AS rnk FROM p)
SELECT *, COALESCE(LAG(cumulative_pct) OVER (ORDER BY rnk), 0) < 80 AS in_80pct_set
FROM r ORDER BY rnk;

-- name: q07c_hhi
-- Herfindahl-Hirschman index on fractional product shares (0-1 scale).
WITH p AS (SELECT product_name, SUM(gross_profit) AS gp, SUM(sales) AS rev FROM tx GROUP BY product_name)
SELECT SUM(POWER(rev / (SELECT SUM(rev) FROM p), 2)) AS hhi_revenue,
       SUM(POWER(gp / (SELECT SUM(gp) FROM p), 2))   AS hhi_gross_profit
FROM p;
