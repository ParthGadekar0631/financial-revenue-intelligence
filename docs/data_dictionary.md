# Sources and reporting contract

| Entity and expected count | Primary key | Required fields and checks |
|---|---|---|
| dim_product (60) | product_id | category, standard_cost |
| dim_region (4) | region_id | name |
| dim_channel (3) | channel_id | name |
| invoice_line (~20,000) | invoice_line_id | invoice_date, product_id, region_id, channel_id, qty, list_price, discount_amount, unit_cost. Positive integer quantity. Discount cannot exceed gross line sales. |
| refund_line (variable) | refund_id | invoice_line_id, refund_date, returned_qty, refund_amount, resalable_qty. Post on or after invoice. Cumulative returned units and refunded cents cannot exceed original units and paid amount. Resalable units range from zero to returned_qty. |
| budget_month (288) | month, region_id, channel_id | budget_net_revenue, budget_gross_profit. Month uses its first calendar date. |
| calendar (731) | date | month_start, quarter, year. Include all dates, including idle days. |

Keys must be unique at stated grain, references must resolve and required fields cannot be null. Represent source money in integer USD cents, converting decimal amounts once with half-up rounding. Calendar dates use ISO business dates.

## Signed postings and KPI definitions

Invoice gross sales = qty × list_price. Deduct the line discount once. Invoice COGS = qty × unit_cost. Each refund inherits original product, region, channel and historical unit cost. Deduct refund_amount on refund_date. Reverse resalable_qty × original unit_cost on that same date. Preserve source key and posting type.

Net revenue = gross sales − discounts − posted refunds. Net COGS = invoice COGS − cost reversals. Gross profit = net revenue − net COGS. Gross margin = summed gross profit / summed net revenue, null when net revenue ≤ 0.

Aggregate actuals by month/region/channel before joining budgets. Budget-only periods carry zero actuals. Flag missing budgets and suppress incomplete comparisons. Revenue variance = actual net revenue − budget_net_revenue. Variance percent = variance / budget when budget > 0, otherwise null. Gross profit variance uses budget_gross_profit. Product drill supports actual measures only.

Forecast MAE = mean absolute error in currency units. WAPE = total absolute error / sum of absolute actuals, null for zero denominator. Score held-out months only.

## Known-value example

A January invoice for two $100 units with $20 total discount and $50 unit cost posts $180 revenue and $100 COGS. A February $90 one-unit refund with one resalable unit posts −$90 revenue and −$50 COGS. Across both months revenue is $90, net COGS $50 and gross profit $40.

## Measured seed-42 snapshot

Through December 31, 2025, validation counted 60 products, four regions, three channels, 731 calendar days, 288 monthly budget keys, 20,000 invoice lines and 1,426 refund lines. Of the refunds, 698 cover a partial invoice quantity, 947 post in a later month, and 382 include non-resalable units. These categories can overlap.
