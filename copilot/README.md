# PAVE Insight for GitHub Copilot

Build sourced automotive market briefs in GitHub Copilot using data available to your PAVE Insight account. The bundled PAVE market brief skill checks source coverage, queries comparable figures, and reports the result with source and methodology notes.

You need a PAVE Insight subscription. The plugin can read the data your account can access.

Install the plugin with GitHub Copilot CLI.

```sh
copilot plugin install paveinsight/pave-insight-assistant-plugins:copilot
```

VS Code also discovers plugins installed with GitHub Copilot CLI. To install from VS Code, clone this repository, open **Agent Customizations**, choose **Install Plugin From Source**, and select the `copilot` folder. [VS Code plugin installation guide](https://code.visualstudio.com/docs/agent-customization/agent-plugins#_use-local-plugins)

## Run a market brief

1. Start a Copilot chat and run `/pave-insight:pave-market-brief`. When prompted, sign in to your PAVE Insight account and approve read-only access.
2. Try “Compare Germany’s battery-electric passenger car registrations and their share of all new passenger car registrations in 2023 and 2024.”
3. Check that the brief identifies the source and the denominator for market share, or explains any coverage or access limit.

[PAVE Insight product overview](https://www.paveinsight.com/data-integrations)
