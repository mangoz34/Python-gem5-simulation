import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gem5_results.results import BEGIN, END, cache_organization, read_run, read_stats

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "result"


class ArchivedResultsTests(unittest.TestCase):
    def test_l3_presence_comes_from_config(self):
        baseline = read_run(ARCHIVE / "basic_build")
        self.assertEqual(baseline.sim_ticks, 77_407_500)
        self.assertIsNone(baseline.l3_assoc)
        self.assertIsNone(baseline.l3_miss_rate)

        l3 = read_run(ARCHIVE / "enable_l3")
        self.assertEqual(l3.l3_size_bytes, 16 * 1024**2)
        self.assertEqual(l3.l3_assoc, 16)
        self.assertEqual(l3.l3_replacement, "LRURP")
        self.assertEqual(l3.l3_miss_rate, 1.0)

    def test_associativity_is_not_inferred_from_folder_label(self):
        run = read_run(ARCHIVE / "quicksort fullway with lfu")
        self.assertEqual(run.l3_assoc, 1)
        self.assertEqual(run.l3_organization, "direct-mapped")
        self.assertEqual(run.l3_replacement, "LFURP")
        self.assertEqual(run.l3_miss_rate, 0.519553)

    def test_csv_exports_all_six_runs(self):
        response = subprocess.run(
            [sys.executable, "-m", "gem5_results", "--format", "csv"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        rows = list(csv.DictReader(io.StringIO(response.stdout)))
        self.assertEqual(len(rows), 6)
        throughput = next(row for row in rows if row["name"] == "4way write through")
        self.assertEqual(throughput["sim_ticks"], "6000778434000")
        self.assertEqual(throughput["l3_assoc"], "4")

    def test_bad_path_returns_clear_error_without_partial_csv(self):
        response = subprocess.run(
            [
                sys.executable,
                "-m",
                "gem5_results",
                "--format",
                "csv",
                "result/basic_build",
                "missing-run",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(response.returncode, 1)
        self.assertEqual(response.stdout, "")
        self.assertIn("missing-run", response.stderr)


class ParsingTests(unittest.TestCase):
    def test_final_complete_dump_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.txt"
            path.write_text(
                f"{BEGIN}\nsim_ticks 10\n{END}\n{BEGIN}\nsim_ticks 20 # ticks\n"
                f"{END}\n{BEGIN}\nsim_ticks 30\n",
                encoding="utf-8",
            )
            self.assertEqual(read_stats(path), {"sim_ticks": "20"})

    def test_incomplete_dump_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stats.txt"
            path.write_text(f"{BEGIN}\nsim_ticks 10\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no complete statistics dump"):
                read_stats(path)

    def test_cache_organization_is_derived_from_geometry(self):
        self.assertEqual(cache_organization(1024, 16, 64), "fully-associative")
        self.assertEqual(cache_organization(1024, 2, 64), "set-associative")
        with self.assertRaisesRegex(ValueError, "whole sets"):
            cache_organization(1024, 3, 64)
