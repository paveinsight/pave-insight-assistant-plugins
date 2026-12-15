---
name: pave-market-brief
description: Build a sourced automotive market brief from PAVE Insight. Use for registration trends, vehicle parc, segment or powertrain shares, and vehicle-market comparisons by geography and period.
---

# PAVE market brief

Turn a vehicle-market question into a brief grounded in the PAVE Insight data available to the connected account.

1. Establish the market, period, vehicle population, and measure. For example, compare new passenger car registrations for two full calendar years. Clarify an ambiguity only when it changes the result and the user’s intent and the available data cannot resolve it.
2. Call `get_data_guide` and `list_data_sources`. Use the guide to choose the correct record type and find a permitted source. Call `describe_data_source` to verify the fields, units, coverage, and definitions for the requested population. If the user’s question concerns their connected company, call `get_company_context` before researching that company.
3. Use `query` for bounded aggregates from the verified source. Apply the same geography, population, and time grain to each period in a comparison. For a share, identify the numerator and denominator explicitly and align their scopes. Distinguish unit change, percentage change, and percentage-point change. Use completed periods for like-for-like comparisons, or label incomplete periods and compare matching intervals.
4. Write the brief with a direct finding, a compact results table when it helps, and a source note with the PAVE source name, period, units, and methodology or coverage caveats that affect the finding. Identify observed, modelled, or forecast values when the source distinguishes them. Show the data version when the tools return it.
5. If the PAVE connection, permission, or coverage is missing, report the specific limitation. Ask the user to connect PAVE Insight with read-only access if needed. Give a narrower answer only when the returned data supports it and the narrower scope is clear.

## Example request

Compare Germany’s battery-electric passenger car registrations and their share of all new passenger car registrations in 2023 and 2024. Cite the PAVE Insight source and show how the share changed.
