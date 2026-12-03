import csv
import shutil

import pytest

from main import build
from src.validation import validate


@pytest.fixture(scope="module")
def snapshot(tmp_path_factory):
    root = tmp_path_factory.mktemp("sources")
    report = build(root, 42)
    return root / "seed-42", report


def test_reproducible(snapshot, tmp_path):
    _, report = snapshot
    assert build(tmp_path, 42) == report
    assert build(tmp_path, 43)["sha256"]["invoice_line"] != report["sha256"]["invoice_line"]
    assert report["cross_month_refund_lines"] > 0
    assert report["partial_refund_lines"] > 0
    assert report["refund_lines_with_nonresalable_units"] > 0


@pytest.mark.parametrize("table,field,value,error", [
    ("invoice_line", "product_id", "999", "unknown dimension"),
    ("invoice_line", "list_price", "4.5", "invalid nonnegative integer"),
    ("refund_line", "returned_qty", "999", "return quantity"),
    ("refund_line", "refund_amount", "99999999", "excess refund cents"),
    ("refund_line", "refund_date", "2024-01-01", "precedes invoice"),
    ("budget_month", "month", "2024-01-02", "budget coverage"),
])
def test_reject_bad_record(snapshot, tmp_path, table, field, value, error):
    folder, _ = snapshot
    target = tmp_path / "invalid"
    shutil.copytree(folder, target)
    path = target / f"{table}.csv"
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    rows[0][field] = value
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match=error):
        validate(target)
