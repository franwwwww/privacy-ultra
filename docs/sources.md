# Sources

Privacy skills and tools for Claude found on GitHub in December 2026 and consulted before writing this one, mostly through their skill files and READMEs. The wording and the code here are new.

| Project | License | What it does | Idea taken into account |
|---|---|---|---|
| [redacting-sensitive-data](https://github.com/Claude-Booster/redacting-sensitive-data) | MIT | Redaction workflow with a report | Typed, stable placeholders; never repeat a found value; mark files that were not fully read |
| [tons-of-skills-marketplace](https://github.com/jeremylongshore/tons-of-skills-marketplace) (openrouter-data-privacy, scanning-for-data-privacy-issues, cursor-privacy-settings) | MIT | Data-handling guides for many services | Placeholders before a call, sensitivity levels, checking settings instead of assuming them |
| [claude-code-privacy-guard](https://github.com/datumbrain/claude-code-privacy-guard) | MIT | Hooks that check prompts, tool calls and output | Covering all three paths, not only what the user types |
| [claude-secret-guard](https://github.com/jeffreyruoss/claude-secret-guard) | MIT | Hooks that redact secrets | Naming the kind of secret and never its value |
| [hushout](https://github.com/Slayerp1/hushout) | MIT | Redacts tool output | Stating what hooks cannot see |
| [secretgate](https://github.com/maxgfr/secretgate) | MIT | Masks secrets for several agents | Leaving persistent changes to the user's decision |
| [piifence](https://github.com/sandiiarov/piifence) | MITNC-1.0 | Local proxy that redacts requests | None used. Listed as an alternative; check its license |

If you mainly need secret detection in code, the dedicated tools above know many more formats than the guard in this plugin. privacy-ultra covers the wider conversation: searches, connectors, files, memory and the people you mention.

Facts about retention and settings come from Anthropic's [data usage page](https://code.claude.com/docs/en/data-usage) and [retention article](https://privacy.anthropic.com/en/articles/10023548-how-long-do-you-store-my-data), checked on 29 December 2026. Hook behavior follows the [hooks reference](https://code.claude.com/docs/en/hooks).
