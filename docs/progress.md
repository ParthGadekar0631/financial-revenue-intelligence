# Delivery log

## Day 1 · December 2, 2026

Delivered the BRD, six acceptance criteria, ledger and KPI contract, source dictionary, scaffold and dated calendar. Local contract checks cover README links, requirement IDs, source names, expected budget/calendar cardinality and the worked fixture arithmetic. The application test suite starts with implementation.

Review checklist: confirm refund-date recognition, cost reversal eligibility and the approved budget grain. No stakeholder approval has been recorded.

Next checkpoint: generate the seven source tables, validate keys, dates, cents and return limits, and publish measured counts on December 3.

## Day 2 · December 3, 2026

Implemented the seven CSV sources, independent persisted-record validation and seed-specific snapshots. Ran the following with Python 3.11:

- `python main.py generate --seed 42` produced 20,000 invoice lines, 1,426 refund lines and 288 budget records across 24 months.
- `python main.py validate --seed 42` passed on the saved CSVs. See [measured counts and hashes](../outputs/source_quality_seed42.json).
- `python -m pytest -q` passed all seven tests, including a second independent seed-42 build and rejection of malformed money, orphaned products, invalid dates, excess returns and incorrect budget grain.

Human review: inspect an invoice and its later-month refund, then compare one monthly budget key with the dictionary. Next checkpoint is the signed ledger, monthly SQL marts and hand-authored reconciliation fixture on December 4.

## Day 3 · December 4, 2026

Built the signed ledger, monthly actuals and monthly budget comparisons in DuckDB. Refunds post on their own dates and reverse original invoice cost for resalable units. Source validation runs before the database is published.

- Ran `python main.py warehouse --seed 42` twice. The 21,426 postings across January 2024–December 2025 yielded $2,485,836.25 net revenue, $1,641,160.24 net COGS and $844,676.01 gross profit. An independent SQL reconstruction from source tables matched all 288 month/region/channel rows, including both budgets. [Measured evidence](../outputs/warehouse_seed42.json)
- Ran `python -m pytest -q` with Python 3.11 and DuckDB 1.4.3. All 10 tests passed. The hand-authored January invoice and February refund yielded $90 net revenue, $50 net COGS and $40 gross profit. Cases covered cumulative excess returns, non-resalable units, budget-only months, missing and zero budgets, and multiple invoice lines sharing a budget key.

Human review: trace invoice 1 and refund 1 in the fixture, inspect February's missing budget flag, and confirm the March zero-budget percentage is null. Next checkpoint on December 5 covers variance, margin drivers, price-volume-mix and forecast evaluation.

## Day 4 · December 5, 2026

Built SQL views for the monthly variance bridge, segment drivers, annual SKU decomposition and one-month-ahead forecasts. Ran `python main.py warehouse --seed 42`, `python -m src.analysis` and `python -m pytest -q`. All 12 tests passed. Independently checked all 288 bridge keys, the annual decomposition and all 14 predictions against monthly source totals from the reconciled mart. [Analysis evidence](../outputs/analysis_seed42)

- Gross sales rose $185,038.93 from 2024 to 2025. New SKUs contributed $142,291.11, discontinued SKUs −$17,131.48, matched volume $24,190.88, mix $3,461.67 and price $32,226.75. The residual was zero cents.
- Across both years, Web had the lowest gross margin (33.12%), the largest discount share of gross sales (8.36%) and the highest returned-unit share of units sold (8.71%) among the three synthetic channels.
- On July–December 2025 net revenue, the trailing three-month mean had $13,723.51 MAE and 11.37% WAPE. Seasonal-naive had $15,945.43 MAE and 13.21% WAPE. Their January 2026 scenarios diverge at $134,878.54 and $83,961.78 respectively. Six evaluated months provide limited evidence about performance across a whole year.

Human review: sum the five SKU effects, trace July's trailing prediction to April–June, and compare the two January scenarios before using either for planning. The December 6 checkpoint covers dashboard views, exports and reporting controls.

## Day 5 · December 6, 2026

Delivered four Streamlit views, period/region/channel filters, an actuals-only SKU drill, contextual reconciliation and exception CSVs, and the FRD, close calendar, backlog and process maps. The forecast and reconciliation check use company-wide scope. The proposed material shortfall threshold is at least $1,000 and at least 5% below revenue budget.

- Started the dashboard on loopback with Streamlit 1.50.0. Its health endpoint returned HTTP 200. Exercised all four pages with Streamlit AppTest, including West/Web filters and SKU 1. Fixed a month-slider serialization issue found on the first test run.
- Ran `python -m pytest -q` on Python 3.11. All 15 tests passed, including a fresh seed-42 database, filtered displayed totals, raw invoice/refund reconciliation, export context, inclusive exception boundaries and proposed owners.
- The [December 2025 West/Web exception](../outputs/dec2025_west_web_exception.csv) shows $9,024.67 net revenue against $18,316.48 budget, a $9,291.81 shortfall (50.73%). The assigned role is Sales director. This is a synthetic example. No stakeholder approval has been recorded.

Human review: select December 2025, West and Web on Budget variance. Download exceptions and compare the amount and owner above. Open Margin and returns to trace individual postings. December 7 covers the RTM, UAT, findings and executive decision memo.

## Day 6 · December 7, 2026

Ran `python -m pytest -q -rA` with 15 passes and `python -m src.close_qa` with exact agreement on nine measures across all 288 monthly region/channel keys. The independent check read invoice, refund and budget CSVs and compared them to the reporting mart. Saved June 2024 East/Store and December 2025 West/Web as reproducible examples.

Delivered the [requirements matrix](RTM.csv), [acceptance results](UAT.md), [three findings](findings.md), [executive brief](executive_brief.md) and [test evidence](../outputs/test_summary.txt). All six technical acceptance cases passed. Human sign-off remains open.

Human review: reproduce the $9,291.81 December West/Web miss, inspect two underlying records per important KPI, and review the proposed actions with the memo. December 8 is the clean-checkout build, screenshots, demo script and verified release tag.

## Release · December 7, 2026

Completed the scheduled December 8 release work early at the requester’s direction. Built implementation revision 23ebc12 from a separate local clone with a fresh Python 3.11 environment and dependencies installed from requirements.txt. Ran `python main.py all --seed 42`, `python -m src.close_qa` and `python -m pytest -q -rA`. All eight analysis CSVs were generated, the 21,426 postings reconciled across all 288 reporting groups, and all 15 tests passed. The frozen-holdout test changes every holdout actual and confirms all twelve predictions stay unchanged.

Captured the four running dashboard pages in Edge with Playwright and inspected the screenshots. The [demo](demo.md) includes signed transaction examples, a budget spot-check and reproducible forecast inputs. The [test transcript](../outputs/test_summary.txt) records the clean run. The remaining human portfolio review is H01 in UAT.

## December 8 · Final project diagnostics

Verified GitHub release v1.0.0 (896f8af) in a fresh checkout of the remote tag. A new Python 3.11 environment passed dependency checks for all 42 installed packages. The full seed-42 build and all 15 tests passed.

| Area | Independent evidence |
|---|---|
| Source scope | All seven raw file hashes matched the published manifest. The build produced 20,000 invoice lines, 1,426 refunds, 60 products, four regions, three channels, 731 dates and 288 budget keys. |
| Accounting and exports | Nine raw-source measures matched the reporting mart across all 288 keys. All eight regenerated analysis CSVs and both selected-period reconciliation rows matched the release. |
| Analysis | Recomputed 24 monthly variance bridges, the annual SKU bridge tie-out, 26 model/target predictions and four MAE/WAPE pairs from exported values. All matched. |
| Interface | Opened the fresh build in Edge. All four views rendered. Downloaded both actual dashboard CSVs. Reconciliation had 288 rows, $2,485,836.25 revenue and $844,676.01 gross profit. The exception download exactly matched its 266 flagged rows. Currency and cutoff were correct. |
| Handoff | Local documentation links resolved. Technical acceptance is complete. Human portfolio review H01 remains pending. |

The synthetic scenario triggers exceptions for 266 of 288 month/region/channel combinations. This is 92.4% of the two-year sample and would produce a large review queue. The proposed thresholds and budget assumptions merit human review before reuse with business data.
