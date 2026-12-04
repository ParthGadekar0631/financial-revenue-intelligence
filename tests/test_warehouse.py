from pathlib import Path

import duckdb
import pytest

from src.warehouse import load_source, transform


@pytest.fixture
def db():
    with duckdb.connect() as con:
        for table in ("invoice_line", "refund_line", "budget_month"):
            load_source(con, Path(__file__).parent / "fixtures", table)
        yield con


def test_cross_month_balances_and_budget_coverage(db):
    report = transform(db)
    assert (report["net_revenue_cents"], report["net_cogs_cents"], report["gross_profit_cents"]) == (9000, 5000, 4000)
    assert db.sql("""
        SELECT net_revenue, net_cogs, gross_profit, missing_budget, revenue_variance, revenue_variance_pct
        FROM monthly_performance ORDER BY month
    """).fetchall() == [(18000, 10000, 8000, False, -2000, -0.1),
                        (-9000, -5000, -4000, True, None, None),
                        (0, 0, 0, False, 0, None)]


def test_nonresalable_cost_and_repeated_budget_key(db):
    db.execute("UPDATE refund_line SET resalable_qty = 0")
    db.execute("INSERT INTO invoice_line SELECT * REPLACE (2 AS invoice_line_id) FROM invoice_line")
    transform(db)
    assert db.sql("SELECT sum(budget_net_revenue), sum(net_cogs) FROM monthly_performance").fetchone() == (20000, 20000)
    assert db.sql("SELECT gross_margin FROM monthly_performance WHERE net_revenue < 0").fetchone() == (None,)
