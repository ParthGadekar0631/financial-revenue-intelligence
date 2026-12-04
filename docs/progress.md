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
