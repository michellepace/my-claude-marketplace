---
name: vscode-config
description: Answer VS Code config questions on this machine — profiles, extensions, settings, keybindings
argument-hint: '"What is in my custom profiles?"'
user-invocable: true
disable-model-invocation: false
model: claude-opus-5-6
allowed-tools:
  - Bash("${CLAUDE_SKILL_DIR}/scripts/snapshot.py" *)
  - Bash(code --status)
  - Read(//mnt/c/Users/mp/AppData/Roaming/Code/User/**)
  - Read(~/.vscode-server/data/Machine/settings.json)
---

# Answer VS Code Config Questions

User question: `$ARGUMENTS`

If there is no VS Code question here or in the conversation, reply with a short, friendly note on what you can answer.

VS Code runs on Windows, and every window opens a folder in WSL (Ubuntu). When I say "my profiles" I mean the custom ones: Default is kept near-empty, for new windows.

## Profiles and extensions

Run this for the current state:

```bash
"${CLAUDE_SKILL_DIR}/scripts/snapshot.py" "${CLAUDE_PROJECT_DIR}"
```

- Each extension list is complete, including the ones that run in every profile. Unmarked ones are installed in WSL only. `(Windows)` means the Windows side only, which is normal for the WSL extension, and `(WSL + Windows)` means both.
- "Disabled" is profile-wide. A "for this project" line overrides it in this project only.
- GitHub Copilot and JavaScript Debugger Companion are built into VS Code, so they aren't listed even though the profile UI shows them.
- "Folders" leaves out any that no longer exist.
- If this project's profile is inferred or not recorded, confirm it with `code --status`: window titles include the profile name.

## Installing and uninstalling

Only when I ask. WSL and Windows copies are separate, so removing an extension marked `(WSL + Windows)` takes both commands:

- **WSL:** `code --install-extension <id>` or `code --uninstall-extension <id>`. There is no `--profile` option: it has acted on the profile of the window it runs in, but that is only confirmed from a Python window. For another profile, have me run it in a window on that profile.
- **Windows:** the same options on the Windows `code.cmd`, which does accept `--profile`:

  ```bash
  cd /mnt/c/Users/mp && cmd.exe /c 'AppData\Local\Programs\Microsoft VS Code\bin\code.cmd' --profile "<name>" --uninstall-extension <id>
  ```

Then rerun the snapshot to confirm. Don't judge by the extension folders, which stay on disk until VS Code clears them.

## Settings and keybindings

Both files are JSONC, in `/mnt/c/Users/mp/AppData/Roaming/Code/User/`:

- `settings.json`
- `keybindings.json`

A profile uses these when the snapshot shows it takes them from Default. Anything a profile doesn't take from Default is its own, in `profiles/<ID>/` there.

A project's `.vscode/settings.json` overrides user settings. `machine`-scoped settings are the exception to all this: WSL windows ignore them in user settings and read them from `~/.vscode-server/data/Machine/settings.json`.

## Answer style

Plain worded, concise and easy to read.
