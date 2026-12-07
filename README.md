# Enterprise Financial & Revenue Intelligence

A synthetic retail finance portfolio project. Finance and sales will use the dashboard to explain budget misses and trace gross profit back to invoice and refund postings. Start with the [business requirements](docs/BRD.md), [ledger contract](docs/data_dictionary.md), [decisions](docs/decisions.md) and [progress log](docs/progress.md).

| December 2026, Eastern | Planned effort | Deliverable |
|---|---:|---|
| Wed 2 | 2h | Reporting contract and scope |
| Thu 3 | 2h | Synthetic sources, schema and quality report |
| Fri 4 | 2h | Signed ledger, SQL marts and fixture tests |
| Sat 5 | 2h | Variance bridge, margin drivers, price-volume-mix and forecast evaluation |
| Sun 6 | 5h | Four dashboard views, exports, FRD and process maps |
| Mon 7 | 5h | UAT, RTM, exception reconciliation and executive brief |
| Tue 8 | 4h | Clean-checkout verification, screenshots, demo and tagged MVP |

Architecture: seeded CSV sources → DuckDB SQL ledger and marts → Streamlit/Plotly → monthly CSV exports. Release commands after dependency installation are `python main.py all --seed 42`, `python -m pytest -q` and `streamlit run app.py`. The all command generates and validates sources, builds and reconciles the database, and exports eight analytical CSVs.

## Run the source checkpoint

Use Python 3.11. From the project folder, create a virtual environment and activate it. On Windows PowerShell run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py all --seed 42
python -m pytest -q
```

The seven CSVs are written under `data/raw/seed-42/`. Generation compares an existing snapshot before reuse. The [source quality report](outputs/source_quality_seed42.json) records table counts, return characteristics and file hashes.

## Build the reporting tables

After generating the sources, run `python main.py warehouse --seed 42`. The command validates the snapshot, reconciles revenue, costs and budgets for every monthly region/channel combination, then publishes `data/warehouse/seed-42.duckdb`. Query `signed_ledger` for individual postings, `monthly_actuals` for activity and `monthly_performance` for budget comparisons. All monetary columns are USD cents. For broader filters, recompute ratios from summed amounts and suppress budget comparisons when any selected row has a missing budget. [Seed-42 reconciliation](outputs/warehouse_seed42.json)

## Reproduce the analysis

Run `python main.py warehouse --seed 42` followed by `python -m src.analysis` to produce [eight analysis CSVs](outputs/analysis_seed42). Monetary columns use USD cents except `mae_usd`. Rates are fractions. The bridge covers each reporting month, channel and product rankings cover the full 24 months, and price-volume-mix compares 2025 gross sales with 2024. Forecast evidence includes both six-month holdout scores and the January 2026 scenarios.

## Open the dashboard

After building the seed-42 warehouse, run `streamlit run app.py` in the activated environment. Select **Executive performance** for monthly revenue and profit against budget. Under **Budget variance**, narrow the months, region and channel to trace a shortfall and download the reconciliation or assigned exceptions. **Margin and returns** drills into product results and the latest 100 matching postings. **Forecast and reporting quality** uses the full company history and runs the source-to-report check.

The [functional requirements](docs/FRD.md) define proposed thresholds, sign-off roles and the close calendar. The [workflow diagrams](docs/process_maps.md) show how a failed reconciliation returns to the analyst.

## Review the close

The [executive brief](docs/executive_brief.md) summarizes the December West/Web shortfall, Web returns and the January forecast decision. Review the [acceptance results](docs/UAT.md) and [requirements matrix](docs/RTM.csv). Run `python -m src.close_qa` after building seed 42 to reproduce the independent monthly checks.

## Portfolio demonstration

Start with the [2–3 minute walkthrough](docs/demo.md), then open the [KPI definitions](docs/data_dictionary.md). All figures describe a fictional retailer in USD. Gross profit excludes operating expenses and taxes. Holdout scores cover six months, and both January scenarios are estimates.

![Executive dashboard](outputs/screenshots/executive.png)

[Budget variance](outputs/screenshots/budget.png) · [Margin and returns](outputs/screenshots/margin.png) · [Forecast and quality](outputs/screenshots/forecast.png)
