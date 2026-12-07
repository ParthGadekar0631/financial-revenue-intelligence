"""Generate and validate a reproducible snapshot of the seven source tables."""
import argparse
import csv
import json
import tempfile
from pathlib import Path

import duckdb

from src.analysis import export_analysis
from src.warehouse import build_warehouse
from src.generation import SCHEMA, generate
from src.validation import validate


def build(root: Path, seed: int) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    destination = root / f"seed-{seed}"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp) / "raw"
        staged.mkdir()
        for name, rows in generate(seed).items():
            with (staged / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(SCHEMA[name].split())
                writer.writerows(rows)
        report = validate(staged)
        if destination.exists():
            if report != validate(destination):
                raise ValueError(f"existing snapshot differs from generated seed {seed}: {destination}")
        else:
            staged.rename(destination)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("all", "generate", "validate", "warehouse"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--root", type=Path, default=Path("data/raw"))
    parser.add_argument("--warehouse-dir", type=Path, default=Path("data/warehouse"))
    parser.add_argument("--export-dir", type=Path, help="Analysis CSV destination")
    args = parser.parse_args()
    try:
        folder = args.root / f"seed-{args.seed}"
        if args.command == "all":
            report = build(args.root, args.seed)
            database = args.warehouse_dir / f"seed-{args.seed}.duckdb"
            report["warehouse"] = build_warehouse(folder, database)
            output = args.export_dir or Path("outputs") / f"analysis_seed{args.seed}"
            export_analysis(database, output)
            report["exports"] = str(output)
        elif args.command == "generate":
            report = build(args.root, args.seed)
        elif args.command == "warehouse":
            report = build_warehouse(folder, args.warehouse_dir / f"seed-{args.seed}.duckdb")
        else:
            report = validate(folder)
        print(json.dumps({"seed": args.seed, **report}, indent=2))
    except (OSError, ValueError, csv.Error, duckdb.Error) as exc:
        parser.exit(1, f"Source check failed: {exc}\n")


if __name__ == "__main__":
    main()
