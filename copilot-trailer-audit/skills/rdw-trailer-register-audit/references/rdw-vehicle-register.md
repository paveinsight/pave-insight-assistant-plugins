# Dutch RDW vehicle-register exports

Use the [RDW registered vehicles dataset m9d7-ebf2](https://opendata.rdw.nl/en/Voertuigen/Open-Data-RDW-Gekentekende_voertuigen/m9d7-ebf2). In the data table, filter `Voertuigsoort` to the four trailer labels `Aanhangwagen`, `Autonome aanhangwagen`, `Middenasaanhangwagen` and `Oplegger` and export the filtered table as CSV. Save the export date with the file. When taking the next snapshot, repeat the same filter. Retain all years and categories in both exports so missing classes can be counted and changes in cohort membership can be interpreted. The audit does its own class and year selection.

The script accepts the original Dutch CSV headings or the API IDs below, in any order. It accepts UTF-8 comma-delimited CSV, including files with a byte-order mark. Extra columns are ignored.

| API field | How the audit uses it |
| --- | --- |
| `kenteken` | Matches the same public registry key across exports. Duplicate or missing keys in O3/O4 rows stop the audit. Keys are omitted from the report. |
| `voertuigsoort` | Keeps the four trailer types separate using the names recorded by RDW. A vehicle labelled `Oplegger` is a semi-trailer. Using the `Aanhangwagen` label alone leaves out the other three types. |
| `merk` | Groups by the recorded make. Blank labels remain blank and whitespace and case are normalised. |
| `europese_voertuigcategorie` | Uses the recorded EU class. O3 covers trailers above 3.5 tonnes through 10 tonnes. O4 covers trailers above 10 tonnes. Rows with another class or a blank class are counted separately. |
| `datum_eerste_toelating` | Worldwide first admission date. Compare it to the first Dutch keeper date for a date-evidence breakdown. |
| `datum_eerste_tenaamstelling_in_nederland` | First registration to a keeper in the Netherlands. This is the date used to assign the cohort year. |

[RDW dataset documentation](https://www.rdw.nl/over-rdw/dienstverlening/open-data/handleidingen) · [EU Regulation 2018/858, Article 4 and Annex I](https://eur-lex.europa.eu/eli/reg/2018/858/oj)

Keep first worldwide admission, first Dutch keeper registration, and current keeper registration distinct. Same-day dates are a separate bucket from earlier admissions. A missing or invalid admission date is unknown. A recorded worldwide admission after the first Dutch keeper date is inconsistent. Rows with no usable first Dutch keeper date or a date after the snapshot are excluded from the year cohort.

## How to read changes

- **Entered or left the cohort** counts records that met the selected year and O3/O4 criteria in just one snapshot. The net change equals entries minus exits.
- **Moved within the cohort** counts records that stayed in scope but changed make, EU class, Dutch vehicle type or admission evidence. Follow the before and after values for each transition.
- **Found outside the cohort** means both CSVs contain the record and one side falls outside the selected scope. The audit gives the recorded class, vehicle type and first Dutch keeper year for that side when available. For example, an observed O2-to-O3 change moves a record into O3/O4 without adding a record to the export.
- **Absent from an export** means the record was unmatched in the full supplied CSV. Source filters and coverage affect what each CSV contains. A changed field describes a difference between the files. The files alone cannot establish the reason it changed.
- **Coverage counts** show unknown or other categories, missing or invalid dates, dates after the export, and rows in the selected cohort. A row can appear in several coverage counts.

RDW open data reflects vehicles visible in the register at the time of export. A vehicle removed from the register can disappear from the extract. This limits comparisons to the observed records in the supplied snapshots. RDW also describes uneven coverage of open trailer data. The audit uses the recorded class and leaves blank categories unclassified. It never fills in missing coverage or estimates a market total. [RDW open vehicle data coverage](https://www.rdw.nl/over-rdw/dienstverlening/open-data/algemene-informatie) · [RDW current-register coverage](https://www.rdw.nl/over-rdw/dienstverlening/betaald-toegang-tot-ongevoelige-kentekengegevens)
