import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "copilot-trailer-audit/skills/rdw-trailer-register-audit"
SCRIPT = SKILL / "scripts/rdw_trailer_audit.py"
EARLIER = SKILL / "examples/earlier.csv"
LATER = SKILL / "examples/later.csv"


class TrailerAuditTest(unittest.TestCase):
    def audit(self, current, *extra):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(current), "--as-of", "2026-02-01", "--year", "2025", *extra],
            env=dict(os.environ, PYTHONUTF8="1"),
            text=True,
            capture_output=True,
            check=False,
        )

    def write_rows(self, path, *rows):
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(EARLIER.read_text().splitlines()[0].split(","))
            writer.writerows(rows)

    def test_reconciles_registry_changes_and_omits_keys(self):
        result = self.audit(LATER, "--before", str(EARLIER), "--before-as-of", "2026-01-01")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("ZTEST", result.stdout)
        report = json.loads(result.stdout)
        before = report["earlier"]["coverage"]
        after = report["current"]["coverage"]
        self.assertEqual(before["rows_in_requested_cohort"], 5)
        self.assertEqual(after["rows_in_requested_cohort"], 7)
        changes = report["changes"]
        self.assertEqual(changes["entered_cohort"], 3)
        self.assertEqual(changes["left_cohort"], 1)
        self.assertEqual(changes["moved_within_cohort"], 1)
        self.assertEqual(changes["net_change"], 2)
        reasons = [row["reason"] for row in changes["transitions"]]
        self.assertIn(["category", "vehicle_type", "first_admission"], reasons)
        self.assertIn(["first_admission", "first_dutch_keeper_date"], reasons)
        self.assertIn(["absent_from_later_export"], reasons)
        self.assertIn(["absent_from_earlier_export"], reasons)
        self.assertEqual(report["earlier"]["cohort_by_class"], {"O3": 2, "O4": 3})
        self.assertEqual(report["current"]["cohort_by_class"], {"O3": 3, "O4": 4})
        added_from_lower_class = next(
            row for row in changes["transitions"] if row["reason"] == ["category"]
        )
        self.assertIsNone(added_from_lower_class["from"])
        self.assertEqual(added_from_lower_class["earlier_record_outside_cohort"]["category"], "O2")
        added_from_another_year = next(
            row for row in changes["transitions"] if row["reason"] == ["first_admission", "first_dutch_keeper_date"]
        )
        self.assertEqual(added_from_another_year["earlier_record_outside_cohort"]["first_dutch_keeper_year"], 2026)

    def test_distinguishes_reclassification_out_of_scope_from_a_missing_record(self):
        with tempfile.TemporaryDirectory() as temp:
            before = Path(temp, "before.csv")
            current = Path(temp, "current.csv")
            self.write_rows(
                before,
                ["CLASSCHANGE", "Oplegger", "Example", "O4", "20250101", "20250101"],
                ["ABSENT", "Oplegger", "Example", "O4", "20250101", "20250101"],
            )
            self.write_rows(
                current,
                ["CLASSCHANGE", "Oplegger", "Example", "O2", "20250101", "20250101"],
            )
            result = self.audit(current, "--before", str(before), "--before-as-of", "2026-01-01")
        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)["changes"]
        self.assertEqual(changes["left_cohort"], 2)
        self.assertEqual(changes["net_change"], -2)
        by_reason = {tuple(row["reason"]): row for row in changes["transitions"]}
        self.assertEqual(by_reason[("category",)]["later_record_outside_cohort"]["category"], "O2")
        self.assertIsNone(by_reason[("absent_from_later_export",)]["later_record_outside_cohort"])
        self.assertNotIn("CLASSCHANGE", result.stdout)
        self.assertNotIn("ABSENT", result.stdout)

    def test_counts_missing_categories_and_admission_evidence(self):
        result = self.audit(LATER)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)["current"]
        evidence = {row["cohort"]["admission_evidence"] for row in report["cohorts"]}
        self.assertEqual(evidence, {
            "same_day_first_admission",
            "admission_before_dutch_keeper_date",
            "unknown_first_admission",
            "inconsistent_admission_after_dutch_keeper_date",
        })
        self.assertEqual(report["coverage"]["trailer_rows_without_class"], 1)
        self.assertEqual(report["coverage"]["missing_first_dutch_keeper_date"], 1)
        self.assertEqual(report["coverage"]["missing_first_admission"], 2)

    def test_flags_future_and_invalid_dates_and_filters_non_trailers(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, "snapshot.csv")
            self.write_rows(
                path,
                ["EXAMPLE1", "Aanhangwagen", "", "O4", "20250230", "2025-02-27"],
                ["EXAMPLE2", "Aanhangwagen", "", "O4", "20270228", "20270228"],
                ["EXAMPLE3", "Aanhangwagen", "", "O3", "20250227", "20250431"],
                ["EXAMPLE4", "Bedrijfsauto", "", "O4", "20250101", "20250101"],
            )
            result = self.audit(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        coverage = json.loads(result.stdout)["current"]["coverage"]
        self.assertEqual(coverage["rows_in_requested_cohort"], 1)
        self.assertEqual(coverage["invalid_first_admission"], 1)
        self.assertEqual(coverage["invalid_first_dutch_keeper_date"], 1)
        self.assertEqual(coverage["dutch_keeper_dates_after_snapshot"], 1)
        self.assertEqual(coverage["rows_outside_rdw_trailer_vehicle_types"], 1)
        self.assertEqual(coverage["o3_o4_rows_with_unrecognised_vehicle_type"], 1)

    def test_rejects_duplicate_vehicle_keys_without_reporting_key(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, "snapshot.csv")
            self.write_rows(
                path,
                ["EX-AM-PLE", "Aanhangwagen", "", "O3", "20250101", "20250101"],
                ["example", "Aanhangwagen", "", "O4", "20250101", "20250101"],
            )
            result = self.audit(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing or duplicate trailer key at line 3", result.stderr)
        self.assertNotIn("EX-AM-PLE", result.stderr)
        self.assertFalse(result.stdout)

    def test_rejects_incomparable_input_arguments(self):
        result = self.audit(LATER, "--before", str(EARLIER))
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be supplied together", result.stderr)
        result = self.audit(LATER, "--before", str(EARLIER), "--before-as-of", "2026-02-01")
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be earlier", result.stderr)


if __name__ == "__main__":
    unittest.main()
