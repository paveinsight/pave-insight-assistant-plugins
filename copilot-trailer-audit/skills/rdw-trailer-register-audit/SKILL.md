---
name: rdw-trailer-register-audit
description: Explain why O3 and O4 trailer counts changed between Dutch RDW vehicle-register exports. Reconcile first Dutch keeper registration cohorts, explain make and category changes, and flag records with unusable dates. Use with local RDW CSVs or the fictional example.
---

# Audit Dutch RDW trailer exports

1. Ask for the downloaded RDW vehicle-register CSV, its export date and the first Dutch keeper registration year to audit. For change analysis, ask for an earlier export made with the same filters and its date. Read the [RDW export and interpretation notes](references/rdw-vehicle-register.md) before drawing conclusions. If the user asks for a demo, use the two bundled fictional exports.
2. Find the absolute path to the directory containing this SKILL.md. Change to that directory in the same shell call that runs the script. Use absolute paths to the user's CSV files and their actual export dates. Only the script should read the CSV contents. Use its aggregate JSON for the answer. Do not open, search or quote CSV rows, including the examples. If asked for an exact date or vehicle key, explain that the report gives aggregate transitions.

```sh
python3 scripts/rdw_trailer_audit.py current.csv --as-of 2026-02-01 --year 2025 \
  --before earlier.csv --before-as-of 2026-01-01
```

3. Give the snapshot dates, year and O3/O4 counts first. Then explain the largest transitions by EU class, Dutch vehicle type, make or admission-date evidence. Use the reported entry and exit totals to reconcile the change. Read each transition's own `from`, `to` and `reason` together. A record outside the cohort may still have a recorded EU class or keeper year in the other export. Use `earlier_record_outside_cohort` or `later_record_outside_cohort` to explain a change across the cohort boundary. Describe absence from an export only when the recorded reason says it was absent. `first_admission` means worldwide first admission. `first_dutch_keeper_date` means first registration to a keeper in the Netherlands. Name only date fields listed in that transition's reason. Call out missing or inconsistent dates and incomplete-year coverage when present.
4. Describe the result as counts of records present in those exports. An absent row describes the supplied export and may reflect register coverage. A class change applies when both exports contain the record and show different classes. Treat make names as registry labels. The date comparison alone cannot prove an import, a sale, or a new registration event. If the user needs historic market totals, ask for a registration-event series that covers the population and period.
5. If the script reports invalid input, use the error to identify the file or row to fix. Ask for a new export if the fields or filter scope cannot be confirmed.

## Run the fictional example

Replace the placeholder with this skill's actual installed directory. Run the directory change and the script together:

```sh
cd "/absolute/path/to/skills/rdw-trailer-register-audit" && \
python3 scripts/rdw_trailer_audit.py examples/later.csv --as-of 2026-02-01 --year 2025 \
  --before examples/earlier.csv --before-as-of 2026-01-01
```

The cohort rises from 5 to 7 trailers. Three records enter the cohort, one leaves it and one moves between groups. One record stays in the cohort and moves from O3 Middenasaanhangwagen to O4 Oplegger. Its worldwide admission date changes. A separate O4 Oplegger record enters after its first Dutch keeper date moves from 2026 to 2025. The records and counts are fictional.
