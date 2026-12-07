"""Local monthly management reporting dashboard."""
import os
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.reporting import contextual_csv, reconciliation, select_scope
from src.warehouse import SQL

DATABASE = Path(os.environ.get("REVENUE_WAREHOUSE", Path(__file__).resolve().parent / "data/warehouse/seed-42.duckdb"))
PAGES = ("Executive performance", "Budget variance", "Margin and returns", "Forecast and reporting quality")


def usd(value):
    return "—" if pd.isna(value) else f"${value:,.2f}"


def executive(db):
    total = db.sql("""
        SELECT sum(net_revenue)/100, sum(gross_profit)/100,
               CASE WHEN sum(net_revenue)>0 THEN sum(gross_profit)/sum(net_revenue) END,
               CASE WHEN NOT bool_or(missing_budget) THEN sum(revenue_variance)/100 END FROM scope
    """).fetchone()
    cols = st.columns(4)
    for col, label, value in zip(cols, ("Net revenue", "Gross profit", "Gross margin", "Revenue vs budget"),
                                 (usd(total[0]), usd(total[1]), "—" if total[2] is None else f"{total[2]:.1%}", usd(total[3]))):
        col.metric(label, value)
    trend = db.sql("""
        SELECT month, sum(net_revenue)/100 AS Revenue, sum(gross_profit)/100 AS Profit,
               CASE WHEN NOT bool_or(missing_budget) THEN sum(budget_net_revenue)/100 END AS "Revenue budget",
               CASE WHEN NOT bool_or(missing_budget) THEN sum(budget_gross_profit)/100 END AS "Profit budget"
        FROM scope GROUP BY month ORDER BY month
    """).df()
    st.plotly_chart(px.line(trend, x="month", y=list(trend.columns[1:]), markers=True,
                            labels={"value": "USD", "variable": "Measure", "month": "Month"}))
    st.dataframe(trend, hide_index=True)


def budget(db, rows):
    bridge = db.sql("""
        SELECT sum(budget_net_revenue)/100, sum(gross_sales-budget_net_revenue)/100,
               -sum(discounts)/100, -sum(refunds)/100, sum(net_revenue)/100, bool_or(missing_budget)
        FROM scope
    """).fetchone()
    if bridge[-1]:
        st.warning("The selection includes missing budgets. Narrow the selection to see a complete bridge.")
    else:
        st.plotly_chart(go.Figure(go.Waterfall(
            x=["Net revenue budget", "Gross sales less budget", "Discounts", "Refunds", "Net revenue"],
            measure=["absolute", "relative", "relative", "relative", "total"], y=bridge[:5]
        )).update_layout(yaxis_title="USD"))
    st.dataframe(rows[["month", "region", "channel", "net_revenue_usd", "revenue_budget_usd", "variance_usd",
                       "exception", "owner"]].sort_values("variance_usd"), hide_index=True)


def margin(db):
    product = st.selectbox("Product", [None] + [r[0] for r in db.sql(
        "SELECT DISTINCT product_id FROM segments ORDER BY product_id").fetchall()],
        format_func=lambda x: "All products" if x is None else f"SKU {x}")
    drivers = db.execute("""
        SELECT product_id AS SKU, sum(net_revenue)/100 AS revenue_usd, sum(gross_profit)/100 AS profit_usd,
               CASE WHEN sum(net_revenue)>0 THEN 100*sum(gross_profit)/sum(net_revenue) END AS margin_pct,
               100*sum(discounts)/nullif(sum(gross_sales),0) AS discount_pct,
               100*sum(returned_units)/nullif(sum(sold_units),0) AS returned_units_pct
        FROM segments WHERE ? IS NULL OR product_id=? GROUP BY SKU ORDER BY revenue_usd DESC
    """, [product, product]).df()
    st.dataframe(drivers, hide_index=True)
    st.subheader("Underlying postings")
    postings = db.execute("""
        SELECT l.posting_date, l.posting_type, l.source_id, l.invoice_line_id, l.product_id,
               l.net_revenue/100 AS revenue_usd, l.net_cogs/100 AS cost_usd
        FROM signed_ledger l JOIN scope USING (month,region_id,channel_id)
        WHERE ? IS NULL OR l.product_id=? ORDER BY posting_date DESC, posting_type, source_id LIMIT 100
    """, [product, product]).df()
    st.caption("Latest 100 postings in the selection.")
    st.dataframe(postings, hide_index=True)


def forecast(db):
    st.caption("Company-wide forecasts · July–December 2025 holdout · January 2026 scenarios")
    st.dataframe(db.sql("""
        SELECT 'Frozen at June close' AS evaluation, model, months, round(mae_usd,2) AS mae_usd,
               round(wape*100,2) AS wape_pct FROM fixed_holdout_scores
        UNION ALL SELECT 'Rolling monthly', model, months, round(mae_usd,2), round(wape*100,2) FROM forecast_scores
        ORDER BY evaluation, model
    """).df(), hide_index=True)
    values = db.sql("""
        SELECT month, model, prediction/100 AS prediction_usd, actual/100 AS actual_usd
        FROM forecast_predictions ORDER BY month, model
    """).df()
    fig = px.line(values, x="month", y="prediction_usd", color="model", markers=True)
    actual = values.drop_duplicates("month").dropna(subset=["actual_usd"])
    fig.add_scatter(x=actual.month, y=actual.actual_usd, name="Actual", mode="lines+markers")
    st.plotly_chart(fig.update_layout(yaxis_title="Monthly net revenue (USD)"))
    st.dataframe(values.tail(2), hide_index=True)
    differences = db.execute((SQL / "reconcile.sql").read_text()).fetchone()[0]
    st.metric("Source-to-report differences across all monthly keys", differences)


def main():
    st.set_page_config(page_title="Revenue Intelligence", layout="wide")
    st.sidebar.title("Revenue Intelligence")
    page = st.sidebar.radio("Report", PAGES)
    st.title(page)
    if not DATABASE.exists():
        st.info("Run python main.py generate --seed 42 and python main.py warehouse --seed 42 from the repository.")
        return
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        st.caption("Synthetic retailer · USD · Through December 31, 2025")
        if page == PAGES[3]:
            forecast(db)
            return
        months = [r[0] for r in db.sql("SELECT DISTINCT month FROM monthly_performance ORDER BY month").fetchall()]
        month_labels = {month.strftime("%b %Y"): month for month in months}
        labels = list(month_labels)
        first, last = st.sidebar.select_slider("Reporting months", labels, value=(labels[0], labels[-1]))
        start, end = month_labels[first], month_labels[last]
        regions = dict(db.sql("SELECT name,region_id FROM dim_region ORDER BY region_id").fetchall())
        channels = dict(db.sql("SELECT name,channel_id FROM dim_channel ORDER BY channel_id").fetchall())
        region = st.sidebar.selectbox("Region", ["All regions", *regions])
        channel = st.sidebar.selectbox("Channel", ["All channels", *channels])
        select_scope(db, start, end, regions.get(region), channels.get(channel))
        if page == PAGES[2]:
            margin(db)
            return
        rows = reconciliation(db)
        if page == PAGES[0]:
            executive(db)
        else:
            budget(db, rows)
        for label, frame, name in (("Download monthly reconciliation", rows, "reconciliation"),
                                   ("Download exceptions", rows[rows.exception != ""], "exceptions")):
            st.download_button(label, contextual_csv(frame, start, end, region, channel),
                               f"{name}_{start}_{end}_{region}_{channel}_asof_2025-12-31.csv", "text/csv")


if __name__ == "__main__":
    main()
