# Plugin: `git-utils`

**Git & GitHub workflows:** Commit messages, branch walkthroughs, PR drafts, and post-merge cleanup.

Add marketplace and install this plugin (project scope):

```bash
# 1. Add Marketplace
claude plugin marketplace add michellepace/my-claude-marketplace --scope project

# 2. Install Plugin "git-utils"
claude plugin install git-utils@my-claude-marketplace --scope project
```

## What's Inside

| Run Skill | What it does |
| :-------- | :----------- |
| [`/gg-commit`](skills/gg-commit/SKILL.md) | Draft commit message for staged changes |
| [`/gg-land-branch`](skills/gg-land-branch/SKILL.md) | Walk through where this branch landed against main, ignoring commit history |
| [`/gg-pr`](skills/gg-pr/SKILL.md) | Draft a PR against main into `pr-draft.md`, open it once approved |
| [`/gg-merge-cleanup`](skills/gg-merge-cleanup/SKILL.md) | Post-merge cleanup: switch to main, pull, delete merged branch, prune |

## Usage Examples

**Commit:**

- `/gg-commit`
- `/gg-commit` "include the migration rationale"

**Branch walkthrough:**

- `/gg-land-branch`
- `/gg-land-branch` "don't diff on `*.md`, just the scripts"

**PR draft:**

- `/gg-pr`
- `/gg-pr` "flag the breaking config change in the summary"

**Merge cleanup:**

- `/gg-merge-cleanup`

## Dependencies

**gh CLI (required by gg-pr and gg-merge-cleanup)** — used for GitHub API calls (opening PRs, checking remote status).
