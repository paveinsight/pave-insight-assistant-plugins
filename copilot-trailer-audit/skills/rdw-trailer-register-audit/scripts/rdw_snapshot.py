"""Read the Dutch RDW public vehicle register's CSV export."""

import csv
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

SOURCE_URL = "https://opendata.rdw.nl/en/Voertuigen/Open-Data-RDW-Gekentekende_voertuigen/m9d7-ebf2"
HEAVY_TRAILER_CLASSES = ("O3", "O4")
RDW_TRAILER_TYPES = {
    "aanhangwagen": "Aanhangwagen",
    "autonome aanhangwagen": "Autonome aanhangwagen",
    "middenasaanhangwagen": "Middenasaanhangwagen",
    "oplegger": "Oplegger",
}
REQUIRED_FIELDS = (
    "kenteken",
    "voertuigsoort",
    "merk",
    "europese_voertuigcategorie",
    "datum_eerste_toelating",
    "datum_eerste_tenaamstelling_in_nederland",
)


@dataclass(frozen=True)
class Trailer:
    category: str
    vehicle_type: str
    make: str
    first_admission: date | None
    first_dutch_keeper_date: date | None


def read_date(value: str, field: str, coverage: Counter) -> date | None:
    if not value:
        coverage[f"missing_{field}"] += 1
        return None
    try:
        if len(value) == 8 and value.isascii() and value.isdigit():
            return date(int(value[:4]), int(value[4:6]), int(value[6:]))
        if len(value) == 10 and value[4] == value[7] == "-":
            return date.fromisoformat(value)
    except ValueError:
        pass
    coverage[f"invalid_{field}"] += 1
    return None


def read_snapshot(
    path: Path, *, vehicle_keys: set[str] | None = None
) -> tuple[dict[str, Trailer], Counter]:
    """Read the heavy-trailer snapshot, or find selected keys across all rows."""
    trailers = {}
    coverage = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        headers = ["_".join(value.lower().split()) for value in next(reader, [])]
        if len(headers) != len(set(headers)):
            raise ValueError(f"{path.name}: duplicate CSV column names")
        missing = [field for field in REQUIRED_FIELDS if field not in headers]
        if missing:
            raise ValueError(f"{path.name}: missing RDW columns: {', '.join(missing)}")
        columns = [headers.index(field) for field in REQUIRED_FIELDS]
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise ValueError(f"{path.name}: wrong column count at line {reader.line_num}")
            plate, kind, make, category, first_admission, first_dutch_keeper_date = (
                row[column].strip() for column in columns
            )
            kind = " ".join(kind.split())
            vehicle_type = RDW_TRAILER_TYPES.get(kind.casefold())
            category = category.upper()
            plate = plate.replace("-", "").replace(" ", "").upper()
            if vehicle_keys is None:
                if vehicle_type is None:
                    coverage["rows_outside_rdw_trailer_vehicle_types"] += 1
                    if category in HEAVY_TRAILER_CLASSES:
                        coverage["o3_o4_rows_with_unrecognised_vehicle_type"] += 1
                    continue
                if category not in HEAVY_TRAILER_CLASSES:
                    field = "trailer_rows_with_other_class" if category else "trailer_rows_without_class"
                    coverage[field] += 1
                    continue
            elif plate not in vehicle_keys:
                continue
            if not plate or plate in trailers:
                raise ValueError(f"{path.name}: missing or duplicate trailer key at line {reader.line_num}")
            trailers[plate] = Trailer(
                category,
                vehicle_type or kind,
                " ".join(make.upper().split()),
                read_date(first_admission, "first_admission", coverage),
                read_date(first_dutch_keeper_date, "first_dutch_keeper_date", coverage),
            )
    if vehicle_keys is None:
        coverage["o3_o4_rows"] = len(trailers)
    return trailers, coverage
