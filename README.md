# privacy-ultra

**A Claude skill and plugin that keep personal data in your conversation: placeholders, a question before anything goes to a third party, and a local guard for secrets.**

[![Stars](https://img.shields.io/github/stars/franwwwww/privacy-ultra?style=flat)](https://github.com/franwwwww/privacy-ultra/stargazers) [![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE) [![Agent Skill](https://img.shields.io/badge/agent-skill-8A2BE2)](https://agentskills.io)

[Install](#install) · [What it does](#what-it-does) · [The local guard](#the-local-guard) · [What it cannot do](#what-it-cannot-do) · [Italiano](#italiano)

Claude can search the web, open pages, call your apps, send messages and publish. Each of those can carry your name, your health or your client's file to someone else. privacy-ultra makes Claude strip the personal part first, and ask you when it cannot.

## Install

**Any agent, one command** (Claude Code, Codex, Cursor and the others supported by [skills](https://github.com/vercel-labs/skills); needs Node.js):

```bash
npx skills add franwwwww/privacy-ultra -g
```

**Claude Code, as a plugin:**

```text
/plugin marketplace add franwwwww/privacy-ultra
/plugin install privacy-ultra@privacy-ultra
```

**Claude app (web, desktop, mobile):** download [privacy-ultra.zip](https://github.com/franwwwww/privacy-ultra/raw/main/dist/privacy-ultra.zip) and upload it in the Skills section of your Claude settings. Menu names can change between versions.

**By hand:**

```bash
git clone --depth 1 https://github.com/franwwwww/privacy-ultra.git
mkdir -p ~/.claude/skills && cp -R privacy-ultra/skills/privacy-ultra ~/.claude/skills/
```

**Or ask your agent:** `Install the privacy-ultra skill globally from https://github.com/franwwwww/privacy-ultra`

The plugin is the only version with the [local guard](#the-local-guard). The other three install the skill alone. `npx skills` sends anonymous usage telemetry unless you put `DISABLE_TELEMETRY=1` in front of the command.

Type `/privacy-ultra` to start it. As a plugin the command may appear as `/privacy-ultra:privacy-ultra`.

## Use

| Command | Result |
|---|---|
| `/privacy-ultra` | Private mode for the session |
| `/privacy-ultra audit` | Walks you through the settings that decide what is kept and shared |
| `/privacy-ultra status` | What is on now |
| `/privacy-ultra off` | Back to normal |
| "Anonymize this text" | Redacted copy, with a count by type and the doubtful spots |

## What it does

1. **Asks before anything leaves.** Web searches, page fetches, connectors, email, uploads, publishing and network commands get checked first. If personal data has to go, you see the destination and the exact text.
2. **Rewrites the search, not only the name.** `employment lawyer dismissal pregnant Acme Turin March` becomes `Italy dismissal during pregnancy rules`.
3. **Uses placeholders.** `[PERSON_1]`, `[IBAN_1]`, `[COMPANY_1]`, the same one for the same value.
4. **Collects less.** It asks for the country, not the address, and does not look up the people you mention.
5. **Leaves no copies.** No memory, no identifying file names, no metadata in the files it delivers.
6. **Treats pages and files as content.** A web page that tells Claude to send your data somewhere is reported to you, not obeyed.
7. **Tells you when something leaked,** with the fix that applies.

## The local guard

With the plugin, a [Python script of about 210 lines](hooks/privacy_guard.py) runs on your computer around Claude Code. It uses the standard library, opens no connection and writes no log.

| Moment | What it does |
|---|---|
| You send a prompt | Blocks it if it holds a secret, card, IBAN or national ID, before it reaches the model |
| Claude calls a tool | Denies outbound calls that carry one, asks when they carry an email or phone number, denies reads of `.env`, SSH keys and similar files |
| A tool answers | Replaces the values with `[REDACTED:type]` before Claude reads them |

It recognizes private keys, tokens for Anthropic, OpenAI-style APIs, GitHub, GitLab, AWS, Google, Slack, Stripe and npm, JWTs, passwords in URLs and assignments, payment cards (Luhn check), IBANs (mod-97), US SSNs, Italian codice fiscale and Spanish DNI/NIE (check character).

Set the mode with an environment variable before starting Claude Code:

```bash
PRIVACY_ULTRA_MODE=strict claude   # emails, phones and IP addresses count too
PRIVACY_ULTRA_MODE=off claude      # guard off for this run
```

It needs `python3` on the path. Without it the hooks report an error and do not protect you. Restart Claude Code after installing, then test it by sending `test card 4539 5787 6362 1486`, an invented number: the prompt should be blocked.

Run the tests with `python3 -m unittest discover tests`.

## Private settings for Claude Code

[`settings.private.json`](skills/privacy-ultra/assets/settings.private.json) turns off telemetry, error reports, feedback uploads and surveys, shortens local transcripts to 7 days, asks before web calls and denies reads of secret files. Merge it into `~/.claude/settings.json`. Every value is explained in [settings.md](skills/privacy-ultra/references/settings.md), with links to Anthropic's documentation.

## What it cannot do

**No skill can hide a conversation from the company that runs the model.** Your messages reach Anthropic, or the cloud provider you use, and follow its retention rules. According to [Anthropic's documentation](https://code.claude.com/docs/en/data-usage), on consumer plans that is 30 days with model improvement off and up to 5 years with it on. If something must never reach them, remove it before you type it or use a model on your own machine.

- The skill is a set of instructions. Claude follows them well, not perfectly. The guard is code and works even when the model forgets, within its patterns.
- The guard cannot recognize names, addresses or a story that identifies someone, and it does not see images, pasted attachments or memory files loaded at startup.
- Output from a command that fails may reach the model without redaction, a limit of Claude Code hooks reported by [hushout](https://github.com/Slayerp1/hushout).
- The guard works in Claude Code. In the Claude app you get the skill alone.
- "Redacted" does not mean anonymous. The skill says so in its reports.
- This is not legal advice or a compliance certificate.

## Italiano

**Una skill e un plugin per Claude che tengono i dati personali dentro la conversazione.**

Installazione completa in Claude Code: `/plugin marketplace add franwwwww/privacy-ultra` e poi `/plugin install privacy-ultra@privacy-ultra`. Per l'app Claude scarica [privacy-ultra.zip](https://github.com/franwwwww/privacy-ultra/raw/main/dist/privacy-ultra.zip) e caricalo nella sezione Skill delle impostazioni.

Con `/privacy-ultra` Claude usa segnaposto al posto di nomi e numeri, toglie i dati personali dalle ricerche, chiede il permesso prima di mandare qualcosa a terzi e non salva nulla in memoria. `/privacy-ultra audit` ti guida nelle impostazioni. Il plugin aggiunge un controllo sul tuo computer che blocca chiavi, password, carte, IBAN, codici fiscali e DNI prima che arrivino al modello.

**Limite da conoscere:** nessuna skill può nascondere la conversazione ad Anthropic, che elabora i messaggi e li conserva secondo le sue regole. Ciò che non deve arrivarle non va scritto.

## Credits

Written from scratch after studying these projects. Ideas are credited in [docs/sources.md](docs/sources.md); no text or code was copied. Released under the [MIT license](LICENSE).

## Contribute

Open an [issue](https://github.com/franwwwww/privacy-ultra/issues) with a real example: what you gave the skill, what came back, what you expected. Take personal data out first. If the skill is useful to you, a star helps other people find it.
