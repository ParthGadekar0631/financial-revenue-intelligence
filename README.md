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

Planned architecture: seeded CSV sources → DuckDB SQL ledger and marts → Streamlit/Plotly → monthly CSV exports. Release commands after dependency installation are `python main.py all --seed 42`, `python -m pytest -q` and `streamlit run app.py`. Day 1 delivers the contract. Executable components follow on the dates above.
