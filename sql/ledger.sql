CREATE TABLE signed_ledger AS
WITH postings AS (
    SELECT 'invoice' AS posting_type, invoice_line_id AS source_id, invoice_line_id,
           invoice_date AS posting_date, product_id, region_id, channel_id,
           qty AS units_sold, 0 AS units_returned, qty * list_price AS gross_sales,
           discount_amount AS discounts, 0 AS refunds, qty * unit_cost AS invoice_cogs,
           0 AS cost_reversal
    FROM invoice_line
    UNION ALL
    SELECT 'refund', r.refund_id, i.invoice_line_id, r.refund_date,
           i.product_id, i.region_id, i.channel_id, 0, r.returned_qty, 0, 0,
           r.refund_amount, 0, r.resalable_qty * i.unit_cost
    FROM refund_line r JOIN invoice_line i USING (invoice_line_id)
)
SELECT *, date_trunc('month', posting_date)::DATE AS month,
       gross_sales - discounts - refunds AS net_revenue,
       invoice_cogs - cost_reversal AS net_cogs, net_revenue - net_cogs AS gross_profit
FROM postings;
