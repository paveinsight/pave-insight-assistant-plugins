#!/usr/bin/env python3
"""Reconcile O3/O4 first Dutch keeper cohorts in one or two RDW exports."""

import argparse
import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path
from typing import NamedTuple

from rdw_snapshot import HEAVY_TRAILER_CLASSES, SOURCE_URL, Trailer, read_snapshot


class Cohort(NamedTuple):
    category: str
    vehicle_type: str
    make: str
    admission_evidence: str


class OutsideCohort(NamedTuple):
    category: str
    vehicle_type: str
    first_dutch_keeper_year: int | None


def outside_cohort(record: Trailer | None) -> OutsideCohort | None:
    if record is None:
        return None
    keeper_date = record.first_dutch_keeper_date
    return OutsideCohort(record.category, record.vehicle_type, keeper_date.year if keeper_date else None)


def build_cohorts(
    records: dict[str, Trailer], coverage: Counter, year: int, as_of: date
) -> dict[str, Cohort]:
    cohorts = {}
    for key, trailer in records.items():
        keeper = trailer.first_dutch_keeper_date
        if keeper is None:
            continue
        if keeper > as_of:
            coverage["dutch_keeper_dates_after_snapshot"] += 1
            continue
        if keeper.year != year:
            continue
        admission = trailer.first_admission
        if admission is None:
            evidence = "unknown_first_admission"
        elif admission < keeper:
            evidence = "admission_before_dutch_keeper_date"
        elif admission == keeper:
            evidence = "same_day_first_admission"
        else:
            evidence = "inconsistent_admission_after_dutch_keeper_date"
        cohorts[key] = Cohort(trailer.category, trailer.vehicle_type, trailer.make, evidence)
    coverage["rows_in_requested_cohort"] = len(cohorts)
    return cohorts


def snapshot_report(cohorts: dict[str, Cohort], coverage: Counter, as_of: date) -> dict:
    counts = Counter(cohorts.values())
    class_counts = Counter(cohort.category for cohort in cohorts.values())
    return {
        "snapshot_date": as_of.isoformat(),
        "coverage": dict(sorted(coverage.items())),
        "cohort_by_class": {category: class_counts[category] for category in HEAVY_TRAILER_CLASSES},
        "cohorts": [{"cohort": cohort._asdict(), "units": counts[cohort]} for cohort in sorted(counts)],
    }


def reconcile(
    before: dict[str, Cohort],
    after: dict[str, Cohort],
    first_records: dict[str, Trailer],
    last_records: dict[str, Trailer],
) -> dict:
    transitions = Counter()
    for key in before.keys() | after.keys():
        previous, current = before.get(key), after.get(key)
        if previous == current:
            continue
        first, last = first_records.get(key), last_records.get(key)
        if first is None:
            reason = ("absent_from_earlier_export",)
        elif last is None:
            reason = ("absent_from_later_export",)
        else:
            reason = tuple(field for field in (
                "category", "vehicle_type", "make", "first_admission", "first_dutch_keeper_date"
            ) if getattr(first, field) != getattr(last, field))
            if not reason:
                reason = ("dutch_keeper_date_reached_snapshot_date",)
        earlier_outside = outside_cohort(first) if previous is None else None
        later_outside = outside_cohort(last) if current is None else None
        transitions[(reason, previous, current, earlier_outside, later_outside)] += 1

    changes = [
        {
            "reason": list(reason),
            "from": previous._asdict() if previous else None,
            "to": current._asdict() if current else None,
            "earlier_record_outside_cohort": earlier_outside._asdict() if earlier_outside else None,
            "later_record_outside_cohort": later_outside._asdict() if later_outside else None,
            "units": units,
        }
        for (reason, previous, current, earlier_outside, later_outside), units in transitions.items()
    ]
    changes.sort(key=lambda change: json.dumps(change, sort_keys=True))
    entered = sum(change["units"] for change in changes if change["from"] is None)
    left = sum(change["units"] for change in changes if change["to"] is None)
    return {
        "entered_cohort": entered,
        "left_cohort": left,
        "moved_within_cohort": sum(
            change["units"] for change in changes if change["from"] and change["to"]
        ),
        "net_change": entered - left,
        "transitions": changes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current", type=Path, help="later or only RDW CSV export")
    parser.add_argument("--as-of", required=True, type=date.fromisoformat, help="date of current export")
    parser.add_argument("--year", required=True, type=int, help="year of first Dutch keeper registration")
    parser.add_argument("--before", type=Path, help="earlier RDW CSV export with identical filters")
    parser.add_argument("--before-as-of", type=date.fromisoformat, help="date of earlier export")
    args = parser.parse_args()
    if bool(args.before) != bool(args.before_as_of):
        parser.error("--before and --before-as-of must be supplied together")
    if args.before_as_of and args.before_as_of >= args.as_of:
        parser.error("--before-as-of must be earlier than --as-of")
    earliest = args.before_as_of or args.as_of
    if not 1 <= args.year <= earliest.year:
        parser.error("--year must be a positive year no later than either snapshot")

    try:
        current, coverage = read_snapshot(args.current)
        after = build_cohorts(current, coverage, args.year, args.as_of)
        report = {
            "source": SOURCE_URL,
            "population": "O3 and O4 trailers present in each RDW export",
            "cohort_year": args.year,
            "cohort_basis": "first Dutch keeper registration",
            "calendar_year_in_progress_at_earliest_snapshot": earliest.year == args.year,
            "current": snapshot_report(after, coverage, args.as_of),
        }
        if args.before:
            earlier, earlier_coverage = read_snapshot(args.before)
            before = build_cohorts(earlier, earlier_coverage, args.year, args.before_as_of)
            report["earlier"] = snapshot_report(before, earlier_coverage, args.before_as_of)
            # A cohort key absent from the heavy rows may still be present in the
            # supplied export. Resolve that before labelling a record as absent.
            earlier_lookup = after.keys() - earlier.keys()
            later_lookup = before.keys() - current.keys()
            if earlier_lookup:
                counterparts, _ = read_snapshot(args.before, vehicle_keys=earlier_lookup)
                earlier.update(counterparts)
            if later_lookup:
                counterparts, _ = read_snapshot(args.current, vehicle_keys=later_lookup)
                current.update(counterparts)
            report["changes"] = reconcile(before, after, earlier, current)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not read RDW snapshot: {error}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
