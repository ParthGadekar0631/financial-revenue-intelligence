from datetime import date

import duckdb
import pytest

from src.warehouse import SQL


def test_bridge_and_ordered_price_volume_mix():
    with duckdb.connect() as db:
        db.execute("""
            CREATE TABLE monthly_performance AS SELECT DATE '2025-01-01' AS month, 1 AS region_id,
            1 AS channel_id, false AS missing_budget, 80 AS budget_net_revenue, 120 AS gross_sales,
            20 AS discounts, 10 AS refunds, 90 AS net_revenue, 10 AS revenue_variance;
            CREATE TABLE signed_ledger AS SELECT month, 1 AS region_id, 1 AS channel_id,
            product_id, units_sold, gross_sales, 0 AS discounts, 0 AS refunds, gross_sales AS net_revenue,
            0 AS net_cogs, gross_sales AS gross_profit, 0 AS units_returned FROM (VALUES
              (DATE '2024-01-01',1,1,100),(DATE '2024-01-01',2,1,200),(DATE '2024-01-01',3,1,50),
              (DATE '2025-01-01',1,3,330),(DATE '2025-01-01',2,1,200),(DATE '2025-01-01',4,1,70)
            ) t(month,product_id,units_sold,gross_sales)
        """)
        db.execute((SQL / "analysis.sql").read_text())
        assert db.sql("FROM price_volume_mix").fetchone() == (250, 300, -100, 30, 70, -50)
        assert db.sql("""
            SELECT gross_sales_less_budget, discount_effect, refund_effect, revenue_variance FROM variance_bridge
        """).fetchone() == (40, -20, -10, 10)


def test_forecast_cutoff_scores_and_zero_denominator():
    with duckdb.connect() as db:
        db.execute("""
            CREATE TABLE monthly_performance AS SELECT
            (DATE '2024-01-01' + i * INTERVAL '1 month')::DATE AS month, 100*i AS net_revenue
            FROM range(24) t(i)
        """)
        db.execute((SQL / "forecast.sql").read_text())
        july = "SELECT model,prediction FROM forecast_predictions WHERE month='2025-07-01' ORDER BY model"
        assert db.sql(july).fetchall() == [("seasonal_naive",600),("trailing_mean",1600)]
        assert db.sql("SELECT months,mae_usd,wape FROM forecast_scores WHERE model='seasonal_naive'").fetchone() == pytest.approx((6,12,7200/12300))
        predictions = "SELECT month, model, prediction FROM fixed_holdout_predictions ORDER BY month, model"
        frozen = db.sql(predictions).fetchall()
        assert len(frozen) == 12
        assert {v for _, model, v in frozen if model == "trailing_mean"} == {1600}
        assert [v for _, model, v in frozen if model == "seasonal_naive"] == list(range(600, 1200, 100))
        db.execute("UPDATE monthly_performance SET net_revenue=0 WHERE month>='2025-07-01'")
        assert db.sql(july).fetchall() == [("seasonal_naive",600),("trailing_mean",1600)]
        assert db.sql(predictions).fetchall() == frozen
        assert db.sql("SELECT count(*) FROM fixed_holdout_scores WHERE wape IS NULL").fetchone() == (2,)
        assert db.sql("SELECT count(*) FROM forecast_scores WHERE wape IS NULL").fetchone() == (2,)
        assert db.sql("SELECT DISTINCT month,history_through FROM forecast_predictions WHERE actual IS NULL").fetchone() == (date(2026,1,1),date(2025,12,1))
