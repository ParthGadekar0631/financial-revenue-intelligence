# Close acceptance record

Executed December 7, 2026 by the implementation agent on Python 3.11. The cases below record technical acceptance. Finance and sales sign-off remains pending.

| Case | Preconditions and inputs | Expected result | Observed result | Status |
|---|---|---|---|---|
| U01 · FI-01 | Load the hand-authored January invoice and February resalable refund. Separately duplicate a full return in the source validator. | Combined revenue $90, cost $50, profit $40. Excess units rejected. | January posted $180 revenue and February −$90. Combined balances matched and excess units raised a validation error. | Pass |
| U02 · FI-02 | Use the fixture with a missing February budget and zero March budget. Add a second January invoice and mark the return non-resalable. | Missing budget flagged, zero-budget percentage null, budget total $200, combined cost $200. | All four conditions matched. February’s negative-revenue margin was null. | Pass |
| U03 · FI-03 | Use the hand-built sales bridge and two-year matched/new/discontinued SKU fixture. | Bridge 40 − 20 − 10 = 10 cents. Gross change 250 cents. | Volume 300, mix −100, price 30, new 70 and discontinued −50 cents summed to 250. Bridge matched. | Pass |
| U04 · FI-04 | Use sequential monthly values in cents. Set July 2025 and all subsequent actuals to zero after computing July forecasts. | July predictions stay at 600 and 1,600 cents. Both WAPE values become null on zero actuals. | Forecasts stayed fixed, six holdout months were scored and both zero-denominator cases returned null. | Pass |
| U05 · FI-05 | Read the FRD and workflow. Apply shortfalls of $1,000 at 5% and $999.99 at 5%, then flag a missing budget. | First routes to Sales, second stays unflagged, missing budget routes to Finance. Document who can release or hold the close. | Threshold and owner checks passed. FRD assigns the finance manager the day-five decision and the process map routes a hold back to exception review. | Pass |
| U06 · FI-06 | Open four views in Streamlit AppTest. Select West/Web, drill to SKU 1 and reproduce the December 2025 export from invoice/refund sources. | All pages render, displayed West/Web revenue matches ledger, selected SKU only, scoped CSV ties to $9,024.67. | All checks passed. CSV names West, Web, December 2025, USD, cutoff December 31 and Sales director as owner. | Pass |
| H01 · Human review | Human reviewer opens the app, inspects two underlying records per important KPI, independently reproduces a metric and reviews requirements. | Recorded reviewer decision before portfolio use. | Awaiting human review. | Not run |

Reproduce with `python -m pytest -q -rA` and `python -m src.close_qa` after generating seed 42 and building its warehouse. [Test transcript](../outputs/test_summary.txt) · [Independent source totals](../outputs/qa_selected_periods.csv)

Release check for U04: issued all 12 model/target predictions from the June cutoff, then changed every holdout actual to zero. The fixed predictions stayed identical and both WAPE values became null. The rolling check continues to test the one-month operating scenario.
