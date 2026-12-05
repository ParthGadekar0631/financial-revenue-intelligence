"""Build and reconcile the warehouse before publishing its database file."""
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from src.generation import SCHEMA
from src.validation import validate

SQL = Path(__file__).resolve().parents[1] / "sql"


def transform(db: duckdb.DuckDBPyConnection) -> dict:
    for name in ("ledger", "marts", "analysis", "forecast"):
        db.execute((SQL / f"{name}.sql").read_text(encoding="utf-8"))
    mismatches = db.execute((SQL / "reconcile.sql").read_text(encoding="utf-8")).fetchone()[0]
    if mismatches:
        raise ValueError(f"Monthly reconciliation failed with {mismatches} differing rows")
    totals = db.execute("""
        SELECT count(*) AS monthly_keys, sum(net_revenue) AS net_revenue_cents,
               sum(net_cogs) AS net_cogs_cents, sum(gross_profit) AS gross_profit_cents
        FROM monthly_performance
    """)
    report = dict(zip([c[0] for c in totals.description], totals.fetchone()))
    report["postings"] = db.execute("SELECT count(*) FROM signed_ledger").fetchone()[0]
    report["reconciliation_differences"] = mismatches
    return report


def load_source(db: duckdb.DuckDBPyConnection, folder: Path, table: str) -> None:
    columns = {}
    for field in SCHEMA[table].split():
        if field in {"name", "category"}:
            columns[field] = "VARCHAR"
        elif field.endswith("_date") or field in {"date", "month", "month_start"}:
            columns[field] = "DATE"
        else:
            columns[field] = "BIGINT"
    db.read_csv(str(folder / f"{table}.csv"), header=True, columns=columns).create(table)


def build_warehouse(folder: Path, target: Path) -> dict:
    validate(folder)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / "reporting.duckdb"
        with duckdb.connect(str(staged)) as db:
            for table in SCHEMA:
                load_source(db, folder, table)
            report = transform(db)
        staged.replace(target)
    return report
