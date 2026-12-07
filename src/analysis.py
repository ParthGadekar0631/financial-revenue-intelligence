"""Export small analytical exhibits from a completed warehouse."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

EXHIBITS = {
    "fixed_holdout_predictions": "SELECT * FROM fixed_holdout_predictions ORDER BY month, model",
    "fixed_holdout_scores": "SELECT * FROM fixed_holdout_scores ORDER BY model",
    "forecast_scores": "SELECT * FROM forecast_scores ORDER BY model",
    "forecast_predictions": "SELECT * FROM forecast_predictions ORDER BY month, model",
    "price_volume_mix": "SELECT * FROM price_volume_mix",
    "monthly_bridge": """
        SELECT month, CASE WHEN NOT bool_or(missing_budget) THEN sum(budget_net_revenue) END AS budget,
               CASE WHEN NOT bool_or(missing_budget) THEN sum(gross_sales_less_budget) END AS gross_sales_less_budget,
               sum(discount_effect) AS discount_effect, sum(refund_effect) AS refund_effect,
               sum(net_revenue) AS actual,
               CASE WHEN NOT bool_or(missing_budget) THEN sum(revenue_variance) END AS variance
        FROM variance_bridge GROUP BY month ORDER BY month
    """,
}


def export_analysis(database: Path, output: Path) -> None:
    queries = EXHIBITS.copy()
    for dimension in ("product_id", "channel_id"):
        queries[f"drivers_{dimension}"] = f"""
            WITH totals AS (
                SELECT {dimension}, sum(net_revenue) AS revenue, sum(gross_profit) AS profit,
                       CASE WHEN sum(net_revenue)>0 THEN sum(gross_profit)/sum(net_revenue) END AS margin,
                       sum(discounts)/nullif(sum(gross_sales),0) AS discount_rate,
                       sum(returned_units)/nullif(sum(sold_units),0) AS unit_return_rate
                FROM segment_drivers GROUP BY {dimension}
            )
            SELECT *, rank() OVER (ORDER BY revenue DESC) AS revenue_rank,
                   rank() OVER (ORDER BY margin DESC NULLS LAST) AS margin_rank
            FROM totals ORDER BY revenue_rank, {dimension}
        """
    output.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database), read_only=True) as db, TemporaryDirectory(dir=output) as tmp:
        for name, sql in queries.items():
            result = db.execute(sql)
            with (Path(tmp) / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow([col[0] for col in result.description])
                writer.writerows(result.fetchall())
        for path in Path(tmp).iterdir():
            path.replace(output / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path("data/warehouse/seed-42.duckdb"))
    parser.add_argument("--output", type=Path, default=Path("outputs/analysis_seed42"))
    args = parser.parse_args()
    export_analysis(args.database, args.output)
