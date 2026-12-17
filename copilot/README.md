# PAVE Insight for GitHub Copilot

Check a trailer manufacturer's market share from local CSVs, or build a sourced market brief using data available to your PAVE Insight account. The trailer workflow runs with Python 3 and works without a PAVE subscription.

Install the plugin with GitHub Copilot CLI.

```sh
copilot plugin install paveinsight/pave-insight-assistant-plugins:copilot
```

VS Code also discovers plugins installed with GitHub Copilot CLI. To install from VS Code, clone this repository, open **Agent Customizations**, choose **Install Plugin From Source**, and select the `copilot` folder. [VS Code plugin installation guide](https://code.visualstudio.com/docs/agent-customization/agent-plugins#_use-local-plugins)

## Check trailer market share from CSVs

1. In Copilot, run `/pave-insight:pave-trailer-market-share` and ask it to run the bundled fictional example. You can also [run the calculator directly](skills/pave-trailer-market-share/SKILL.md).
2. Use the [CSV format](skills/pave-trailer-market-share/references/trailer-registration-inputs.md) to supply your own registrations and market totals.
3. Review the shares by country, year and O3/O4 class. The report flags missing totals, parc figures and estimates before they can be used as observed registration totals.

## Run a connected market brief

1. In Copilot, run `/pave-insight:pave-market-brief`. When prompted, sign in to PAVE Insight and approve read-only access.
2. Try “Compare Germany’s battery-electric passenger car registrations and their share of all new passenger car registrations in 2023 and 2024.”
3. Check that the brief identifies the source and the denominator for market share, or explains any coverage or access limit.

[PAVE Insight product overview](https://www.paveinsight.com/data-integrations)
