"""Reporting queries and contextual CSV exports for the local dashboard."""
from datetime import date

import duckdb
import pandas as pd

from src.generation import END


def select_scope(db: duckdb.DuckDBPyConnection, start: date, end: date,
                 region: int | None, channel: int | None) -> None:
    for source, target in (("monthly_performance", "scope"), ("segment_drivers", "segments")):
        db.execute(f"""
            CREATE OR REPLACE TEMP TABLE {target} AS SELECT * FROM {source}
            WHERE month BETWEEN ? AND ? AND (? IS NULL OR region_id=?)
              AND (? IS NULL OR channel_id=?)
        """, [start, end, region, region, channel, channel])


def reconciliation(db: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    return db.sql("""
        SELECT month, r.name AS region, c.name AS channel,
               gross_sales/100 AS gross_sales_usd, discounts/100 AS discounts_usd,
               refunds/100 AS refunds_usd, net_revenue/100 AS net_revenue_usd,
               net_cogs/100 AS net_cogs_usd, gross_profit/100 AS gross_profit_usd,
               budget_net_revenue/100 AS revenue_budget_usd,
               budget_gross_profit/100 AS profit_budget_usd, revenue_variance/100 AS variance_usd,
               revenue_variance_pct, CASE WHEN missing_budget THEN 'Missing budget'
               WHEN budget_net_revenue=0 THEN 'Zero budget'
               WHEN revenue_variance <= -100000 AND revenue_variance_pct <= -0.05
               THEN 'Revenue shortfall' ELSE '' END AS exception,
               CASE WHEN missing_budget OR budget_net_revenue=0 THEN 'Finance manager'
               WHEN exception='Revenue shortfall' THEN 'Sales director' ELSE '' END AS owner
        FROM scope JOIN dim_region r USING (region_id) JOIN dim_channel c USING (channel_id)
        ORDER BY month, region, channel
    """).df()


def contextual_csv(frame: pd.DataFrame, start: date, end: date, region: str, channel: str) -> bytes:
    return frame.assign(period_from=start, period_through_month=end, region_filter=region,
                        channel_filter=channel, as_of=END, currency="USD").to_csv(
                            index=False, date_format="%Y-%m-%d").encode("utf-8-sig")
