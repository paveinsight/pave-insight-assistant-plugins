"""Compare commercial trailer registrations with like-for-like market totals."""

import argparse
import csv
import json
import re
import sys
from decimal import Decimal
from pathlib import Path


SCOPE_COLUMNS = ("country", "year", "vehicle_class")
MARKET_COLUMNS = ("measure", "basis", "source")


def read_registrations(path, count_column, *, market=False):
    fields = (*SCOPE_COLUMNS, count_column, *(MARKET_COLUMNS if market else ()))
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        try:
            if sorted(reader.fieldnames or []) != sorted(fields):
                raise ValueError(f"expected columns: {', '.join(fields)}")
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError("row has the wrong number of columns")
                values = {field: row[field].strip() for field in fields}
                country = values["country"].upper()
                year = values["year"]
                vehicle_class = values["vehicle_class"].upper()
                if not re.fullmatch(r"[A-Z]{2}", country):
                    raise ValueError("country must be a two-letter code")
                if not re.fullmatch(r"[1-9][0-9]{3}", year):
                    raise ValueError("year must be a four-digit calendar year")
                if vehicle_class not in {"O3", "O4"}:
                    raise ValueError("vehicle_class must be O3 or O4")
                key = (country, int(year), vehicle_class)
                if key in rows:
                    raise ValueError(f"duplicate scope: {country} {year} {vehicle_class}")
                count = values[count_column]
                if not re.fullmatch(r"[0-9]+", count):
                    raise ValueError(f"{count_column} must be a nonnegative whole number")
                values[count_column] = int(count)
                if market:
                    if values["measure"] not in {"registrations", "parc"}:
                        raise ValueError("measure must be registrations or parc")
                    if values["basis"] not in {"observed", "estimated", "forecast", "unknown"}:
                        raise ValueError("basis must be observed, estimated, forecast or unknown")
                    if not values["source"]:
                        raise ValueError("source is required")
                rows[key] = values
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{path}:{reader.line_num}: {error}") from error
    return rows


def compare_registrations(own_rows, market_rows):
    for (country, year, vehicle_class), own in sorted(own_rows.items()):
        result = {
            "country": country,
            "year": year,
            "vehicle_class": vehicle_class,
            "own_registrations": own["own_registrations"],
            "market_units": None,
            "market_measure": None,
            "market_basis": None,
            "market_source": None,
            "share_percent": None,
        }
        market = market_rows.get((country, year, vehicle_class))
        if market is None:
            result["status"] = "market_total_missing"
        else:
            total = market["market_units"]
            result.update(
                market_units=total,
                market_measure=market["measure"],
                market_basis=market["basis"],
                market_source=market["source"],
            )
            if market["measure"] != "registrations":
                result["status"] = "market_measure_is_parc"
            elif market["basis"] != "observed":
                result["status"] = "market_total_is_not_observed"
            elif total == 0:
                result["status"] = "market_total_is_zero"
            elif own["own_registrations"] > total:
                result["status"] = "own_registrations_exceed_market_total"
            else:
                share = Decimal(own["own_registrations"]) * 100 / total
                result["share_percent"] = f"{share:.2f}"
                result["status"] = "comparable"
        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("own_csv", type=Path, help="Manufacturer registration CSV")
    parser.add_argument("market_csv", type=Path, help="Market totals CSV")
    args = parser.parse_args()
    try:
        own = read_registrations(args.own_csv, "own_registrations")
        market = read_registrations(args.market_csv, "market_units", market=True)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
    json.dump(list(compare_registrations(own, market)), sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
