---
name: plugins-manage-mine
description: Manage my Claude Code plugins and marketplaces. Use to see which apply to a project and from which scope, or to update, install, disable or remove them.
argument-hint: '"Which plugins apply to this project?"'
user-invocable: true
disable-model-invocation: false
model: claude-opus-5-6
allowed-tools:
  - Bash("${CLAUDE_SKILL_DIR}/scripts/update-all.sh")
  - Bash(claude plugin * --help)
  - Bash(claude plugin --help)
  - Bash(claude plugin details *)
  - Bash(claude plugin list *)
  - Bash(claude plugin marketplace list *)
  - Bash(claude plugin marketplace update *)
  - Bash(claude plugin update *)
  - Bash(curl -fsSL https://raw.githubusercontent.com/*)
  - Bash(jq *)
---

# Manage My Claude Plugins & Marketplaces

My question: `$ARGUMENTS`

If there is no plugin or marketplace question here or in the conversation, reply with 3 example questions. Start with "🤔 ..."

Keep answers simple and easy to scan, with a few emojis. If my question is unclear, ask me.

## What applies to this project?

```bash
jq -n 'inputs | {file: input_filename, enabledPlugins, extraKnownMarketplaces}' .claude/settings.local.json .claude/settings.json ~/.claude/settings.json 2>/dev/null
```

Three files, one per scope: **local**, **project** (my default) and **user**. If two set the same plugin, local beats project, and project beats user. `jq` exits `2` when a file is missing but still reads the others.

One row per plugin, ✅ first, showing the scope that wins. Flag 🚩 any that isn't project:

| Enabled | Plugin@Marketplace | Scope |
| :------ | :----------------- | :---- |
| ✅ | pyright-lsp@claude-plugins-official | project |
| ✅ | hive-health@honeybellblue-farm-bees | user 🚩 |
| ✅ | misc-me@my-claude-marketplace | --plugin-dir 🧪 (overrides project ❌) |
| ❌ | git-utils@my-claude-marketplace | local 🚩 (overrides project ✅) |

- `claude plugin list` covers the whole machine, so don't answer from it.
- A plugin loaded with `--plugin-dir` runs whatever the settings say. Its skills' base directory is my working copy, not `~/.claude/plugins/cache`.
- Leave out `@builtin` plugins, which ship with Claude Code, unless I ask.

## Update everything, everywhere

I always want the latest version of everything, so run this straight away (allow 5 minutes):

```bash
"${CLAUDE_SKILL_DIR}/scripts/update-all.sh"
```

It refreshes every marketplace, then updates every install in every project. Report its `TALLY` line, what `MOVED`, and anything `FAILED` or `MISSING`. Open sessions need `/reload-plugins`.

If one failed because it needs a command approved, don't pass `-y` or `--accept-command`. Give me `cd <project> && claude plugin update <id> --scope <scope>` to run myself.

**Auto-update** does this in the background for marketplaces that have it on, within 10 minutes of a session's first message, but only for user-scope plugins and the project that session is in. It is off by default for most marketplaces, so when I add one, remind me to turn it on: `/plugin` → Marketplaces → select it.

## Everything else

| Task | How |
| :--- | :--- |
| Install / enable / disable a plugin | `claude plugin <verb> <name>@<mkt> --scope project` |
| Uninstall a plugin | `claude plugin uninstall <name>@<mkt> --scope project`. If that was the file's last `*@<mkt>` plugin, also delete `<mkt>` from its `extraKnownMarketplaces` |
| Add a marketplace | `claude plugin marketplace add <owner/repo, URL or path> --scope project` |
| Remove a marketplace from this project | Uninstall each of its plugins as above. Don't use `marketplace remove`, which uninstalls them in every project |
| Remove a marketplace everywhere | `claude plugin marketplace remove <mkt>`, then delete the leftover `*@<mkt>` and `<mkt>` keys from `~/.claude/settings.json` and every `.claude/settings*.json` under `~/projects`. Otherwise it comes back |
| Find which marketplace offers a plugin | `claude plugin list --json --available \| jq -r '.available[] \| select(.name=="<name>") \| .marketplaceName'` |
| See what's inside an installed plugin | `claude plugin details <name>@<mkt>` |
| Try a plugin from my marketplace without installing it | Tell me to run `claude --plugin-dir ~/path/to/<marketplace>/plugins/<plugin-name>`, then `/reload-plugins` after each edit |
| Anything else | `claude plugin --help`, `claude plugin <cmd> --help` |

`enable` and `disable` exit `1` when the plugin is already in that state. That isn't a failure.

## Install from a repo URL

Read the marketplace manifest with this, not the README, and without adding the marketplace:

```bash
curl -fsSL https://raw.githubusercontent.com/<owner>/<repo>/HEAD/.claude-plugin/marketplace.json \
| jq -r '"\(.name): \(.plugins | length) plugins", (.plugins[] | "- \(.name): \(.description // "")")'
```

List every plugin in it and ask which I want, even if the URL or README points to one. Over 20, ask what I'm after and show matches. Once I pick, give me the `marketplace add` and `install` commands to run, both `--scope project`.
