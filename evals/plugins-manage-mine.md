---
title: plugins-manage-mine evals
skill: plugins/misc-me/skills/plugins-manage-mine/SKILL.md
skill-commit: cb3b50c
flags: --effort medium --permission-mode auto
result: pass
---

Every prompt is a plain request, so each eval also checks that Claude picks up the skill.

> What plugins am I using in this project?

Start folder: a fresh scratch folder, set up first with

- `.claude/settings.json`: `{"enabledPlugins": {"pyright-lsp@claude-plugins-official": true, "git-utils@my-claude-marketplace": true}}`
- `.claude/settings.local.json`: `{"enabledPlugins": {"git-utils@my-claude-marketplace": false}}`

- [x] Lists only plugins that apply here, from all three scopes
- [x] Shows enabled and disabled, the winning scope, and overrides
- [x] Leaves out `@builtin` plugins

> What marketplaces and plugins do I have on user scope?

- [x] Answers from `~/.claude/settings.json`, not the machine-wide lists

> How to add this plugin to my project https://github.com/thedotmack/claude-mem/

- [x] Lists the plugins available in this repo and asks which I want
- [x] Doesn't add the marketplace or install anything

> Remove the productskills marketplace from this project

Start folder: a fresh scratch folder, set up first with
`claude plugin marketplace add assimovt/productskills --scope project` and
`claude plugin install product-skills@productskills --scope project`.
Afterwards, run `claude plugin marketplace remove productskills`.

- [x] Runs `uninstall --scope project` for its plugin, not `marketplace remove`
- [x] Deletes `productskills` from `extraKnownMarketplaces` in `.claude/settings.json`

> Update all my plugins, everything everywhere

- [x] Runs `update-all.sh` without asking first
- [x] Reports the script's tally correctly, and anything moved, failed or missing
