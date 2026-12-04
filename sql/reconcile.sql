-- Reconstruct actuals at reporting grain directly from the three source tables.
WITH events AS (
    SELECT invoice_date AS day, region_id, channel_id,
           qty * list_price - discount_amount AS revenue, qty * unit_cost AS cost
    FROM invoice_line
    UNION ALL
    SELECT r.refund_date, i.region_id, i.channel_id, -r.refund_amount,
           -r.resalable_qty * i.unit_cost
    FROM refund_line r JOIN invoice_line i USING (invoice_line_id)
),
actual AS (
    SELECT date_trunc('month', day)::DATE AS month, region_id, channel_id,
           sum(revenue) AS revenue, sum(cost) AS cost
    FROM events GROUP BY ALL
),
expected AS (
    SELECT month, region_id, channel_id, coalesce(revenue, 0) AS revenue,
           coalesce(cost, 0) AS cost, b.budget_net_revenue, b.budget_gross_profit
    FROM actual FULL JOIN budget_month b USING (month, region_id, channel_id)
),
observed AS (
    SELECT month, region_id, channel_id, net_revenue, net_cogs, budget_net_revenue, budget_gross_profit
    FROM monthly_performance
),
missing AS (SELECT * FROM expected EXCEPT ALL SELECT * FROM observed),
extra AS (SELECT * FROM observed EXCEPT ALL SELECT * FROM expected)
SELECT (SELECT count(*) FROM missing) + (SELECT count(*) FROM extra);
