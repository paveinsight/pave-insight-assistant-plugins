---
name: pave-trailer-market-share
description: Reconcile O3 and O4 commercial trailer registrations against observed market totals by country and year. Use for a manufacturer's trailer market share or to audit the denominator using local CSVs. Works without a PAVE Insight account.
---

# Trailer registration market share

Use this workflow when a manufacturer wants to check its share of new commercial trailer registrations. It combines a local registration export with a market totals export and produces a breakdown showing which comparisons are usable.

1. Ask for the manufacturer's registration CSV and a market totals CSV, or use both bundled fictional files if the user requests the example. Keep the input data local to this workflow. Use the [CSV format and trailer coverage notes](references/trailer-registration-inputs.md) to help the user map their exports. If the user only has sales, shipments, or orders, ask for registered units before calculating a share.
2. Run `python3 scripts/trailer_market_share.py OWN_CSV MARKET_CSV` with the two actual paths. Resolve the script and example files relative to this skill. If the script reports invalid input, explain which file and row need attention and ask about ambiguous mappings.
3. Report each country, year, and trailer class separately. Show the manufacturer's count, the market total, the share and the market source for comparable rows. For other rows, report the reason the share is unavailable. If the input is fictional, label the results as fictional.
4. If the user explicitly asks for PAVE market data, use the PAVE market brief skill to find the matching registration totals covered by their account. Request only the country, year and class totals needed, then run the same local comparison. Keep the manufacturer's CSV and counts out of those tool calls. Use the returned source name and confirmed evidence type for each total.

## Run the example

From this skill's directory:

```sh
python3 scripts/trailer_market_share.py examples/own-registrations.csv examples/market-totals.csv
```

The example returns a 10.00% share for German O4 trailers and 5.00% for German O3 trailers. It also shows why an estimate or a missing market total cannot support an observed share.
