# Monthly reporting requirements

The finance manager reviews a close package by the fifth business day after month end. The dashboard is a read-only local prototype. The roles, thresholds and sign-off route below are proposed for business review.

| ID | Rule and evidence required |
|---|---|
| FI-01 | Post invoices on invoice date and refunds on refund date. A resalable return reverses original unit cost. Reject cumulative excess units or refunds before publishing. Reconcile the resulting signed ledger to raw-source totals. |
| FI-02 | Finance supplies one approved budget per month/region/channel. Only finance may authorize a revised baseline. Preserve its version and rerun the close in the proposed workflow. Dashboard readers have no budget-edit control. Show null percentages for zero budgets and suppress aggregated budget comparisons for incomplete coverage. |
| FI-03 | Trace a variance from budget to gross sales, discounts, refunds and actuals. Rank filtered products by revenue and show margin, discount share and returned units as a share of sold units. Invoice and refund postings retain source IDs. Product selection applies only to actuals. |
| FI-04 | Label the six held-out months and compare seasonal-naive and trailing-average error. Keep the January 2026 scenarios separate from realized months. Forecast scope is the whole company. |
| FI-05 | At monthly region/channel grain, flag an unfavorable revenue variance of at least $1,000 and at least 5% below budget. Sales investigates these shortfalls. Finance reviews every missing or zero budget. A validation or reconciliation failure blocks publication. The BA records the exception key, assigned owner, cause, action, evidence, disposition and approval date in the proposed close log. |
| FI-06 | Period boundaries are inclusive calendar months. Filter executive, variance and actual-product views by region and channel. CSVs retain reporting months, scope, data cutoff, currency and monthly keys. Exception exports carry the owning role. Reconcile displayed revenue, cost and profit to the selected postings. |

## Proposed reporting calendar

| Business day after close | Role | Exit evidence |
|---|---|---|
| 1 | Finance manager | Dated budget baseline and cutoff |
| 2 | Data analyst | Valid source snapshot and source-to-report reconciliation |
| 3 | Sales director and finance manager | Exception cause, proposed action and owner |
| 4 | Business analyst | Review pack, open items, UAT and decision log |
| 5 | Finance manager | Dated release approval or documented hold with corrective action |

The prototype implements the queries, checks, flags and downloads. Sign-off, role assignment and document retention are proposed manual controls. Stakeholder approval remains pending.
