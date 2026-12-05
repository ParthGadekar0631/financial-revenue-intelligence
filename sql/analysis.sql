CREATE VIEW variance_bridge AS
SELECT month, region_id, channel_id, missing_budget, budget_net_revenue,
       gross_sales - budget_net_revenue AS gross_sales_less_budget,
       -discounts AS discount_effect, -refunds AS refund_effect, net_revenue, revenue_variance
FROM monthly_performance;

CREATE VIEW segment_drivers AS
SELECT month, region_id, channel_id, product_id, sum(gross_sales) AS gross_sales,
       sum(discounts) AS discounts, sum(refunds) AS refunds, sum(net_revenue) AS net_revenue,
       sum(net_cogs) AS net_cogs, sum(gross_profit) AS gross_profit,
       sum(units_sold) AS sold_units, sum(units_returned) AS returned_units
FROM signed_ledger GROUP BY ALL;

-- Annual gross-sales comparison, including entry and exit at the SKU grain.
CREATE VIEW price_volume_mix AS
WITH sku AS (
    SELECT product_id,
           coalesce(sum(units_sold) FILTER (WHERE year(month)=2024),0) AS q0,
           coalesce(sum(units_sold) FILTER (WHERE year(month)=2025),0) AS q1,
           coalesce(sum(gross_sales) FILTER (WHERE year(month)=2024),0) AS s0,
           coalesce(sum(gross_sales) FILTER (WHERE year(month)=2025),0) AS s1
    FROM signed_ledger GROUP BY product_id
), matched AS (
    SELECT sum(s0) AS base, sum(s1) AS current_sales,
           round(sum(s0) * sum(q1) / nullif(sum(q0),0))::BIGINT AS at_base_mix,
           round(sum(q1 * s0 / q0))::BIGINT AS at_base_prices
    FROM sku WHERE q0>0 AND q1>0
), scope AS (
    SELECT sum(s1-s0) AS gross_sales_change,
           coalesce(sum(s1) FILTER (WHERE q0=0),0) AS new_sku,
           -coalesce(sum(s0) FILTER (WHERE q1=0),0) AS discontinued_sku
    FROM sku
)
SELECT gross_sales_change, coalesce(at_base_mix-base,0) AS volume_effect,
       coalesce(at_base_prices-at_base_mix,0) AS mix_effect,
       coalesce(current_sales-at_base_prices,0) AS price_effect, new_sku, discontinued_sku
FROM matched CROSS JOIN scope;
