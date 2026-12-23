---
name: gg-commit
description: "Draft a commit message for staged changes"
argument-hint: "[guidance]"
user-invocable: true
disable-model-invocation: true
model: claude-opus-5-6
---

# Draft a commit message for staged changes

Months from now I'll ask Claude "why did we do it like this?", and it will only have the code and `git log`. The diff shows what changed; the message must preserve why.

My guidance (may be empty): $ARGUMENTS

```bash
git status --short --branch && git diff --staged --compact-summary && git diff --staged --diff-filter=d
```

If the changes are unrelated, suggest a split and wait.

If you don't know why the change was made, ask; don't guess.

## Commit format

- **Subject:** `type: summary`, imperative, max 55 characters. Name what changed, so it stands alone in `git log --oneline`.
- **Body:** the problem or why, plus any alternative we rejected. Keep it to what's useful to you in the future, read alongside the diffs.
  - Skip it only if the reason is obvious, like a typo fix
  - Wrap at 72 chars
  - Paragraphs with bullets are acceptable

<type>

For `type`, pick the commit's dominant purpose. Files that instruct Claude (`CLAUDE.md`, skills, etc.) are typed like code.

- `docs:` READMEs, docs, code comments; not instructions Claude follows
- `test:` adding or updating tests
- `ci:` CI/CD pipelines
- `build:` build system, packaging
- `perf:` performance improvement
- `style:` formatting and linting; no functional change
- `refactor:` restructures or rewords; behaviour unchanged
- `fix:` corrects wrong behaviour
- `chore:` config (`settings.json`), dependencies, tooling
- `feat:` new capability

</type>

## Review, then Present

**Review:** For each sentence in the draft: would I misunderstand or wrongly undo this change without it? If not, cut it. Can what's left be shorter and still clear?

Then reply with the message in a fenced code block. Do not commit.
