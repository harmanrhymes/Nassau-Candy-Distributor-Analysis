-- name: q14a_validation_summary
-- Row counts, identifier uniqueness and financial reconciliation in one pass.
SELECT COUNT(*)                                             AS records,
       COUNT(DISTINCT row_id)                               AS unique_row_ids,
       COUNT(DISTINCT order_id)                             AS order_id_keys,
       COUNT(DISTINCT customer_id)                          AS customer_ids,
       COUNT(DISTINCT product_id)                           AS products,
       SUM(CASE WHEN sales <= 0 OR units <= 0 OR cost < 0 THEN 1 ELSE 0 END) AS invalid_financial_rows,
       SUM(CASE WHEN ABS(sales - cost - gross_profit) > 0.01 THEN 1 ELSE 0 END) AS reconciliation_failures,
       SUM(CASE WHEN is_duplicate_candidate THEN 1 ELSE 0 END) AS duplicate_candidates,
       SUM(CASE WHEN order_id_year <> YEAR(order_date) THEN 1 ELSE 0 END) AS order_id_year_mismatch
FROM tx;

-- name: q14b_duplicate_groups
-- Groups of rows identical on every field except Row ID (HAVING keeps only groups > 1).
SELECT order_id, order_date, product_id, units, sales, COUNT(*) AS copies,
       MIN(row_id) AS first_row_id, MAX(row_id) AS last_row_id
FROM tx
GROUP BY order_id, order_date, ship_date, ship_mode, customer_id, country_region, city,
         state_province, postal_code, division, region, product_id, product_name,
         sales, units, gross_profit, cost
HAVING COUNT(*) > 1
ORDER BY copies DESC, order_id;

-- name: q14c_unit_price_constancy
-- Each product should show exactly one price and one unit cost (rounded to 1e-6).
SELECT product_id, product_name,
       COUNT(DISTINCT ROUND(sales / units, 6)) AS distinct_prices,
       COUNT(DISTINCT ROUND(cost / units, 6))  AS distinct_unit_costs
FROM tx GROUP BY product_id, product_name ORDER BY product_id;
