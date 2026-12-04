CREATE TABLE monthly_actuals AS
SELECT month, region_id, channel_id, SUM(gross_sales) AS gross_sales,
       SUM(discounts) AS discounts, SUM(refunds) AS refunds, SUM(net_revenue) AS net_revenue,
       SUM(net_cogs) AS net_cogs, SUM(gross_profit) AS gross_profit
FROM signed_ledger
GROUP BY month, region_id, channel_id;

CREATE TABLE monthly_performance AS
SELECT month, region_id, channel_id, COALESCE(a.gross_sales, 0) AS gross_sales,
       COALESCE(a.discounts, 0) AS discounts, COALESCE(a.refunds, 0) AS refunds,
       COALESCE(a.net_revenue, 0) AS net_revenue, COALESCE(a.net_cogs, 0) AS net_cogs,
       COALESCE(a.gross_profit, 0) AS gross_profit,
       CASE WHEN a.net_revenue > 0 THEN a.gross_profit / a.net_revenue END AS gross_margin,
       b.budget_net_revenue, b.budget_gross_profit, b.month IS NULL AS missing_budget,
       COALESCE(a.net_revenue, 0) - b.budget_net_revenue AS revenue_variance,
       CASE WHEN b.budget_net_revenue > 0 THEN revenue_variance / b.budget_net_revenue END AS revenue_variance_pct,
       COALESCE(a.gross_profit, 0) - b.budget_gross_profit AS gross_profit_variance
FROM monthly_actuals a FULL OUTER JOIN budget_month b USING (month, region_id, channel_id);
