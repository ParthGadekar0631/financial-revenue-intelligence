import csv
import io
from datetime import date
from pathlib import Path

import duckdb
import pytest
from streamlit.testing.v1 import AppTest

from main import build
from src.reporting import contextual_csv, reconciliation, select_scope
from src.warehouse import build_warehouse


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    root = tmp_path_factory.mktemp("dashboard")
    build(root, 42)
    path = root / "warehouse.duckdb"
    build_warehouse(root / "seed-42", path)
    return path


def test_filtered_download_and_raw_postings(database):
    start = end = date(2025, 12, 1)
    with duckdb.connect(str(database), read_only=True) as db:
        select_scope(db, start, end, 4, 2)
        rows = reconciliation(db)
        sale = db.sql("""
            SELECT sum(qty*list_price-discount_amount) FROM invoice_line
            WHERE year(invoice_date)=2025 AND month(invoice_date)=12 AND region_id=4 AND channel_id=2
        """).fetchone()[0]
        refunds = db.sql("""
            SELECT sum(refund_amount) FROM refund_line JOIN invoice_line USING (invoice_line_id)
            WHERE year(refund_date)=2025 AND month(refund_date)=12 AND region_id=4 AND channel_id=2
        """).fetchone()[0]
    records = list(csv.DictReader(io.StringIO(contextual_csv(rows, start, end, "West", "Web").decode("utf-8-sig"))))
    assert len(records) == 1
    row = records[0]
    assert round(float(row["net_revenue_usd"])*100) == sale-refunds == 902467
    assert (row["exception"], row["owner"]) == ("Revenue shortfall", "Sales director")
    assert (row["region_filter"], row["channel_filter"], row["as_of"]) == ("West", "Web", "2025-12-31")


def test_four_pages_and_filters(database, monkeypatch):
    monkeypatch.setenv("REVENUE_WAREHOUSE", str(database))
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()
    assert not app.exception
    assert app.metric[0].value == "$2,485,836.25"
    app.sidebar.selectbox[0].select("West")
    app.sidebar.selectbox[1].select("Web")
    app.run()
    assert not app.exception
    filtered_revenue = app.metric[0].value
    with duckdb.connect(str(database), read_only=True) as db:
        expected = db.sql("SELECT sum(net_revenue)/100 FROM signed_ledger WHERE region_id=4 AND channel_id=2").fetchone()[0]
    assert filtered_revenue == f"${expected:,.2f}"
    for page in ("Budget variance", "Margin and returns", "Forecast and reporting quality"):
        app.radio[0].set_value(page).run()
        assert not app.exception
        if page == "Margin and returns":
            app.main.selectbox[0].select(1).run()
            assert not app.exception
            assert set(app.dataframe[0].value.SKU) == {1}
    assert app.metric[0].value == "0"


def test_exception_boundary_and_owners(database):
    with duckdb.connect(str(database), read_only=True) as db:
        select_scope(db, date(2025, 1, 1), date(2025, 1, 1), 1, 1)
        db.execute("UPDATE scope SET revenue_variance=-100000, revenue_variance_pct=-0.05")
        row = reconciliation(db).iloc[0]
        assert (row.exception, row.owner) == ("Revenue shortfall", "Sales director")
        db.execute("UPDATE scope SET revenue_variance=-99999")
        assert reconciliation(db).iloc[0].exception == ""
        db.execute("UPDATE scope SET missing_budget=true")
        row = reconciliation(db).iloc[0]
        assert (row.exception, row.owner) == ("Missing budget", "Finance manager")
