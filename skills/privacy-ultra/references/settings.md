# Settings that change what is kept and shared

Checked against Anthropic's public documentation on 29 December 2026. Menus and policies change, so open the linked pages before relying on a detail.

- Consumer retention: https://privacy.anthropic.com/en/articles/10023548-how-long-do-you-store-my-data
- Claude Code data usage: https://code.claude.com/docs/en/data-usage

## Claude app (Free, Pro, Max and Ultra)

| Setting | What it changes |
|---|---|
| Privacy settings, model-improvement switch, off | With it on, new and resumed chats can be used for training and kept for up to 5 years. With it off, the standard period is 30 days. |
| Incognito chat | Not saved to history or memory, and not used for training. It is still kept on the provider's servers for a limited time. |
| Memory, off | Claude stops building a profile from past chats. |
| Connectors, only those in use | Each connected app is one more place data can go to or come from. |
| Web search, off for sensitive chats | Search queries leave the chat. |
| Thumbs up or down | Feedback can send the conversation to Anthropic. Skip it in sensitive chats. |
| Shared links and published pages | Review and remove the ones no longer needed. |
| Delete the chat when finished | It leaves the history at once and back-end storage within 30 days. |

Team, Enterprise and API data is not used for training by default. On a work account the organization sets retention and may be able to export chats. Tell the user that a work account is not private from their employer.

## Claude Code

`assets/settings.private.json` in this skill holds these values. Merge them into `~/.claude/settings.json`, keep what is already there, and show the change before writing it.

| Setting | Effect |
|---|---|
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` | turns off non-essential traffic at once; also turns off feature flags, so Remote Control may stop working |
| `DISABLE_TELEMETRY=1` | no usage metrics |
| `DISABLE_ERROR_REPORTING=1` | no error reports to the third-party tracker |
| `DISABLE_FEEDBACK_COMMAND=1` | no `/feedback` uploads, which are kept for 5 years |
| `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1` | no session survey |
| `cleanupPeriodDays: 7` | local transcripts, stored in plain text under `~/.claude/projects/`, are removed after 7 days instead of 30 |
| `permissions.ask` for WebFetch and WebSearch | a question before each web call |
| `permissions.deny` for secret files | Claude's Read tool cannot open them; shell commands need the guard hook as well |

One call stays on: before a page fetch, Claude Code sends the host name to `api.anthropic.com` for a safety check. `skipWebFetchPreflight: true` stops it, at the cost of that check. Leave it on unless the user asks.

## Stronger isolation

For data that must not reach a model provider, a skill is the wrong tool. Options: remove the data before typing it, use an organization account with zero data retention, or run an open model on the user's own machine.
