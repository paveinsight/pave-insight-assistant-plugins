# PAVE Insight assistant plugins

Connect your assistant to the PAVE Insight data available to your account.

- [Claude](claude)
- [GitHub Copilot and VS Code](copilot)
- [Dutch RDW trailer register audit for GitHub Copilot](copilot-trailer-audit)

The plugin files are available under the [MIT License](LICENSE).

## Claude Code setup

To load the plugin in Claude Code, clone this repository and run the following command from its root.

```sh
claude --plugin-dir ./claude
```

Open `/mcp` in Claude Code, select PAVE Insight, and sign in to your PAVE Insight account. Review and approve the read-only access request. Then ask “Which PAVE Insight company am I connected to?”

[PAVE Insight product overview](https://www.paveinsight.com/data-integrations)
