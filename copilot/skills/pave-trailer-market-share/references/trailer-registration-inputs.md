# Trailer registration inputs

PAVE Insight's European trailer views cover new registrations, vehicles in operation (parc) and forecasts. Brand and O3/O4 class detail depend on the view. Check coverage separately for each country, year and class. A parc total measures vehicles in use, while a registration total counts additions during the period. Use observed new registrations for the historical share calculation. [PAVE trailer data coverage](https://www.paveinsight.com/product/trailer-registrations-and-parc)

Both files use full calendar years, a two-letter country code and either O3 or O4. Supply one row per country, year and class in each file. Confirm that both series cover the same registration population, including the same trailer class definition and period. Aggregate verified, non-overlapping rows before using the calculator.

## Manufacturer registrations

```csv
country,year,vehicle_class,own_registrations
DE,2024,O4,800
```

Use the manufacturer's new registrations. Counts are whole numbers of trailers.

## Market totals

```csv
country,year,vehicle_class,market_units,measure,basis,source
DE,2024,O4,8000,registrations,observed,Fictional example
```

Use the total for all brands in the same population. Set `measure` to `registrations` or `parc`. Set `basis` to `observed`, `estimated`, `forecast` or `unknown` based on the source metadata. Provide the source name. Add a URL, release or table identifier to the source string if available. Document the source's published evidence type when mapping the export.
