"""Check persisted CSVs independently of generation and summarize evidence."""
import csv
import hashlib
from collections import Counter
from datetime import date
from itertools import product
from pathlib import Path

from src.generation import END, START, SCHEMA, dates


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(folder: Path) -> dict:
    tables = {}
    hashes = {}
    for name, fields in SCHEMA.items():
        path = folder / f"{name}.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            require(reader.fieldnames == fields.split(), f"{name}: incorrect columns")
            records = []
            seen = set()
            for number, row in enumerate(reader, 2):
                try:
                    require(None not in row and all(row.values()), "missing or unexpected field")
                    for field, value in row.items():
                        if field in {"name", "category"}:
                            require(bool(value.strip()), "empty label")
                        elif field in {"month", "month_start", "date", "invoice_date", "refund_date"}:
                            day = date.fromisoformat(value)
                            require(day.isoformat() == value and START <= day <= END, "invalid business date")
                            row[field] = day
                        else:
                            require(value.isascii() and value.isdecimal(), f"invalid nonnegative integer {field}")
                            row[field] = int(value)
                    key = (row["month"], row["region_id"], row["channel_id"]) if name == "budget_month" else row[reader.fieldnames[0]]
                    require(key not in seen, "duplicate primary key")
                    seen.add(key)
                    records.append(row)
                except ValueError as exc:
                    raise ValueError(f"{name} row {number}: {exc}") from exc
            tables[name] = records
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()

    days = set(dates())
    require({r["date"] for r in tables["calendar"]} == days, "calendar coverage")
    for r in tables["calendar"]:
        day = r["date"]
        require((r["month_start"], r["quarter"], r["year"]) ==
                (day.replace(day=1), (day.month - 1) // 3 + 1, day.year), "calendar attributes")
    dimensions = {}
    for entity, count in (("product", 60), ("region", 4), ("channel", 3)):
        ids = {r[f"{entity}_id"] for r in tables[f"dim_{entity}"]}
        require(len(ids) == count, f"{entity} count")
        dimensions[entity] = ids
    months = {day for day in days if day.day == 1}
    expected = set(product(months, dimensions["region"], dimensions["channel"]))
    require({(r["month"], r["region_id"], r["channel_id"]) for r in tables["budget_month"]} == expected,
            "budget coverage or grain")
    invoices = {}
    for r in tables["invoice_line"]:
        key = r["invoice_line_id"]
        require(all(r[f"{dim}_id"] in ids for dim, ids in dimensions.items()), f"invoice {key}: unknown dimension")
        require(r["qty"] > 0 and r["discount_amount"] <= r["qty"] * r["list_price"], f"invoice {key}: quantity or discount")
        invoices[key] = r
    require(len(invoices) == 20_000, "invoice count")
    units, cents = Counter(), Counter()
    cross_month = partial = nonresalable = 0
    for r in tables["refund_line"]:
        key = r["invoice_line_id"]
        require(key in invoices, f"refund: unknown invoice {key}")
        original = invoices[key]
        qty = r["returned_qty"]
        units[key] += qty
        cents[key] += r["refund_amount"]
        require(r["refund_date"] >= original["invoice_date"], f"refund precedes invoice {key}")
        require(0 < qty and r["resalable_qty"] <= qty and units[key] <= original["qty"], f"return quantity on invoice {key}")
        require(cents[key] <= original["qty"] * original["list_price"] - original["discount_amount"],
                f"excess refund cents on invoice {key}")
        cross_month += r["refund_date"].replace(day=1) != original["invoice_date"].replace(day=1)
        partial += qty < original["qty"]
        nonresalable += qty > r["resalable_qty"]
    return {"as_of": END.isoformat(), "rows": {k: len(v) for k, v in tables.items()},
            "partial_refund_lines": partial, "cross_month_refund_lines": cross_month,
            "refund_lines_with_nonresalable_units": nonresalable, "sha256": hashes}
