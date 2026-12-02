# Monthly management reporting

A fictional multichannel retailer tracks sales, product costs, returns and budgets in separate spreadsheets. Finance needs a reconciled monthly view and sales needs to explain which regions, channels and products drive changes.

Scope covers 24 months of synthetic USD transactions, about 20,000 invoice lines plus refunds, 60 products, four regions and three channels. Gross profit excludes taxes, operating expenses and FX. External accounting and audited P&L are outside scope.

| Must-have | Acceptance and rationale | Proposed owner |
|---|---|---|
| FI-01 | Reconcile profitability to invoices and refunds. Known fixture yields $90 revenue, $50 net COGS and $40 gross profit. Reject cumulative excess returns. | Finance manager |
| FI-02 | Report attainment at approved month/region/channel grain. Increasing invoice rows cannot multiply budget. Zero budget yields null variance percent. | Finance manager |
| FI-03 | Explain deviations. Bridge ties to selected total, cross-month refund uses posting date. Analyze return-heavy and discount-heavy segments and matched-SKU price/volume/mix with separate new/discontinued effects. | Sales director |
| FI-04 | Compare seasonal-naive and trailing-average baselines on the same held-out months, using only prior observations. Report MAE and WAPE. | Data analyst |
| FI-05 | Document monthly controls, approval roles, exception handling and traceability through BRD, FRD, workflow, RTM and UAT. | Business analyst |
| FI-06 | Support drill-down and export. Independent SQL must match displayed totals. Export carries period, filters and as-of date. | Data analyst |

The analyst reconciles sources and supplies exceptions. Sales investigates commercial drivers. Finance owns the budget and KPI policies and reviews the monthly release. The business analyst records disposition and approval evidence. These are proposed roles in a portfolio exercise.
