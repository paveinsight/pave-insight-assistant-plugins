# PAVE Trailer Register Audit for GitHub Copilot

Explain why a count of Dutch O3/O4 trailers changed between RDW vehicle-register exports. The audit follows each record across two snapshots and groups changes by EU class, Dutch vehicle type, make and first-registration dates. It also shows how missing or inconsistent dates limit the comparison.

It runs locally with Python 3.10 or later, using public RDW CSV exports. A single export is enough to profile one registration cohort. Two exports reveal which records entered, left, or moved between groups. The report distinguishes records that changed to or from classes outside O3/O4 from records that were absent from one export. The script reports aggregate results and omits vehicle keys.

## Try it in Copilot CLI

From this repository, start Copilot with the plugin directory.

```sh
copilot --plugin-dir ./copilot-trailer-audit
```

Ask Copilot to run `/pave-trailer-register-audit:rdw-trailer-register-audit` on the bundled fictional exports and explain why the 2025 cohort changed from 5 to 7. The example covers an O3-to-O4 and vehicle type change, a corrected date, and records that appear in only one export.

For your own data, use the [RDW export instructions](skills/rdw-trailer-register-audit/references/rdw-vehicle-register.md) and supply the CSV paths, snapshot dates, and year to audit. The workflow describes the trailers visible in those snapshots. For the command-line example, see the [skill](skills/rdw-trailer-register-audit/SKILL.md).
