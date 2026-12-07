# Scope decisions

- Start December 2, 2026. Apply the seven numbered milestones and their effort budgets over seven consecutive days. Schedule subsequent runs at 10 a.m. Eastern. The 22 hours are estimates.
- Use seed 42, January 2024 through December 2025 inclusive, and a December 31, 2025 cutoff. Dates represent retailer-local business dates. Exclude postings after cutoff.
- The source provides net revenue and gross profit budgets. Bridge from net revenue budget to actual gross sales, then deduct actual discounts and refunds. Label the first component “gross sales less net revenue budget.” Discount and refund targets are unavailable.
- Keep the repository private. Generate large synthetic files locally and publish only small fixtures and selected evidence.

- Seeded invoice demand peaks in November and December. Web has a higher return probability. West web orders have an additional discount from July 2025. Three SKUs leave and three enter at the year boundary. One category incurs a second-year cost increase.
- Budgets use a fixed seasonal plan, channel weights and annual growth independent of realized invoices. Refund eligibility ends at the reporting cutoff. Refund cents are prorated from the paid line amount and rounded half up. Historical invoice unit cost is preserved.

- Decompose 2024 to 2025 gross invoice sales. For SKUs sold in both years, apply current total volume to the base-year weighted price, then current SKU mix at base SKU prices, then current prices. Round intermediate portfolio values to cents before differencing. New and discontinued SKUs contribute their signed gross sales separately. Discounts and posting-date refunds enter the net-revenue bridge separately.
- Forecast total monthly net revenue one month ahead. Start with January 2024–June 2025 as history, then roll forward through the six July–December 2025 targets. For each target use the same month one year earlier or the preceding three completed months. Round predictions to cents. January 2026 uses all available history and is excluded from scoring.

- The release also evaluates six July–December 2025 targets issued from a single June close. Seasonal-naive uses each target’s prior-year month. The trailing baseline holds the April–June mean constant for all six targets. Actuals enter only the scoring step. January 2026 remains a separate, one-month forecast issued after the December close.
