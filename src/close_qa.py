"""Independently reproduce monthly metrics from source CSVs for the seed-42 close."""
import csv
from collections import defaultdict
from pathlib import Path

import duckdb


def audit(raw: Path, warehouse: Path, output: Path) -> None:
    def read(name):
        with (raw / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    # Accumulate source cents for each month, region and channel.
    posted = defaultdict(lambda: [0, 0, 0, 0])
    invoices = {}
    for line in read("invoice_line"):
        region, channel = int(line["region_id"]), int(line["channel_id"])
        key = (line["invoice_date"][:7], region, channel)
        qty, cost = int(line["qty"]), int(line["unit_cost"])
        bucket = posted[key]
        bucket[0] += qty * int(line["list_price"])
        bucket[1] += int(line["discount_amount"])
        bucket[3] += qty * cost
        invoices[line["invoice_line_id"]] = (region, channel, cost)
    for refund in read("refund_line"):
        region, channel, cost = invoices[refund["invoice_line_id"]]
        bucket = posted[refund["refund_date"][:7], region, channel]
        bucket[2] += int(refund["refund_amount"])
        bucket[3] -= cost * int(refund["resalable_qty"])
    expected = {}
    for budget in read("budget_month"):
        key = (budget["month"][:7], int(budget["region_id"]), int(budget["channel_id"]))
        gross, discounts, refunds, cost = posted[key]
        revenue = gross - discounts - refunds
        target = int(budget["budget_net_revenue"])
        expected[key] = (gross, discounts, refunds, revenue, cost, revenue-cost, target,
                         int(budget["budget_gross_profit"]), revenue-target)
    with duckdb.connect(str(warehouse), read_only=True) as db:
        rows = db.sql("""
            SELECT strftime(month,'%Y-%m'), region_id, channel_id, gross_sales, discounts, refunds,
                   net_revenue, net_cogs, gross_profit, budget_net_revenue, budget_gross_profit,
                   revenue_variance FROM monthly_performance
        """).fetchall()
    actual = {r[:3]: r[3:] for r in rows}
    if actual != expected or len(rows) != len(expected) or set(posted) != set(expected):
        raise ValueError("Raw source and mart reconciliation failed")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("month", "region_id", "channel_id", "gross_sales_cents", "discounts_cents",
                         "refunds_cents", "net_revenue_cents", "net_cogs_cents", "gross_profit_cents",
                         "revenue_budget_cents", "profit_budget_cents", "variance_cents"))
        for key in (("2024-06", 3, 1), ("2025-12", 4, 2)):
            writer.writerow((*key, *expected[key]))
    print(f"{len(rows)} monthly keys matched across nine measures; wrote {output}")


if __name__ == "__main__":
    audit(Path("data/raw/seed-42"), Path("data/warehouse/seed-42.duckdb"), Path("outputs/qa_selected_periods.csv"))
