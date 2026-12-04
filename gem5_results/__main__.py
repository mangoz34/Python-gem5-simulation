"""Summarize gem5 result directories as a table or CSV."""

import argparse
import csv
import sys
from dataclasses import asdict, fields
from pathlib import Path

from .results import Run, read_run


def print_table(runs):
    rows = [
        (
            "Run",
            "Workload",
            "Sim ticks",
            "CPU cycles",
            "L3 ways",
            "L3 policy",
            "L3 miss rate",
        )
    ]
    for run in runs:
        rows.append(
            (
                run.name,
                Path(run.workload).name,
                f"{run.sim_ticks:,}",
                f"{run.cpu_cycles:,}",
                str(run.l3_assoc) if run.l3_assoc is not None else "—",
                run.l3_replacement or "—",
                f"{run.l3_miss_rate:.2%}" if run.l3_miss_rate is not None else "—",
            )
        )
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print(
            "  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip()
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "runs", type=Path, nargs="*", help="Directories with config.ini and stats.txt."
    )
    parser.add_argument("--format", choices=("table", "csv"), default="table")
    args = parser.parse_args(argv)

    directories = args.runs
    try:
        if not directories:
            archive = Path(__file__).resolve().parent.parent / "result"
            directories = sorted(path for path in archive.iterdir() if path.is_dir())
        if not directories:
            parser.error("No result directories found.")
        runs = [read_run(directory) for directory in directories]
    except (OSError, ValueError) as exc:
        parser.exit(1, f"gem5-results: {exc}\n")

    if args.format == "csv":
        writer = csv.DictWriter(
            sys.stdout, fieldnames=[field.name for field in fields(Run)]
        )
        writer.writeheader()
        writer.writerows(asdict(run) for run in runs)
    else:
        print_table(runs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
