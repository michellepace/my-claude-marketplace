#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = []
# ///

import json
import sqlite3
import sys
import time
from pathlib import Path
from typing import NamedTuple, NotRequired, TypedDict
from urllib.parse import unquote

WINDOWS_HOME = Path("/mnt/c/Users/mp")
WINDOWS_USER_CONFIG = WINDOWS_HOME / "AppData/Roaming/Code/User"
WSL_SERVER = Path.home() / ".vscode-server"
WSL_URI = "vscode-remote://wsl+ubuntu"
DEFAULT_PROFILE_ID = "__default__profile__"
READ_RETRIES = 10
READ_RETRY_SECONDS = 0.2


class _Profile(TypedDict):
    """A VS Code profile, as recorded in storage.json."""

    name: str
    useDefaultFlags: NotRequired[dict[str, bool]]


class _ExtensionLists(NamedTuple):
    enabled: list[str]
    disabled: list[str]


def _app_scoped_by_extension_id(extensions_json: Path) -> dict[str, bool]:
    if not extensions_json.exists():
        return {}
    return {
        ext["identifier"]["id"].lower(): bool(
            ext.get("metadata", {}).get("isApplicationScoped")
        )
        for ext in json.loads(extensions_json.read_text())
    }


def _query_value(state_db: Path, key: str) -> str | None:
    connection = sqlite3.connect(f"{state_db.as_uri()}?mode=ro", uri=True)
    try:
        row = connection.execute(
            "SELECT value FROM ItemTable WHERE key = ?", (key,)
        ).fetchone()
    finally:
        connection.close()
    return row[0] if row else None


def _extension_ids_marked(mark: str, state_db: Path) -> set[str]:
    if not state_db.exists():
        return set()
    key = f"extensionsIdentifiers/{mark}"
    for _ in range(READ_RETRIES):
        try:
            value = _query_value(state_db, key)
            break
        except sqlite3.OperationalError:  # VS Code is mid-write
            time.sleep(READ_RETRY_SECONDS)
    else:
        value = _query_value(state_db, key)
    return {ext["id"].lower() for ext in json.loads(value)} if value else set()


def _find_state_db_for_folder(folder: str) -> Path | None:
    for workspace_json in WINDOWS_USER_CONFIG.glob("workspaceStorage/*/workspace.json"):
        uri = json.loads(workspace_json.read_text()).get("folder", "")
        if unquote(uri) == WSL_URI + folder:
            return workspace_json.with_name("state.vscdb")
    return None


def _list_enabled_and_disabled_extensions(profile_id: str) -> _ExtensionLists:
    default_app_scoped_by_id = _app_scoped_by_extension_id(
        WSL_SERVER / "extensions/extensions.json"
    )
    if profile_id == DEFAULT_PROFILE_ID:
        installed_in_wsl = set(default_app_scoped_by_id)
        installed_on_windows = set(
            _app_scoped_by_extension_id(
                WINDOWS_HOME / ".vscode/extensions/extensions.json"
            )
        )
        state_db = WINDOWS_USER_CONFIG / "globalStorage/state.vscdb"
    else:
        own_extensions_json = (
            WSL_SERVER / "data/User/profiles" / profile_id / "extensions.json"
        )
        runs_in_every_profile = {
            ext for ext, app_scoped in default_app_scoped_by_id.items() if app_scoped
        }
        installed_in_wsl = (
            set(_app_scoped_by_extension_id(own_extensions_json))
            | runs_in_every_profile
        )
        profile_dir = WINDOWS_USER_CONFIG / "profiles" / profile_id
        installed_on_windows = set(
            _app_scoped_by_extension_id(profile_dir / "extensions.json")
        )
        state_db = profile_dir / "globalStorage/state.vscdb"

    disabled_ids = _extension_ids_marked("disabled", state_db)
    labels = {ext: ext for ext in installed_in_wsl}
    for ext in installed_on_windows:
        where = "WSL + Windows" if ext in installed_in_wsl else "Windows"
        labels[ext] = f"{ext} ({where})"
    enabled = [
        label for ext, label in sorted(labels.items()) if ext not in disabled_ids
    ]
    disabled = [label for ext, label in sorted(labels.items()) if ext in disabled_ids]
    return _ExtensionLists(enabled=enabled, disabled=disabled)


def main() -> None:
    """Print the current project's profile, then every profile."""
    project_dir = Path(sys.argv[1])
    registry = json.loads(
        (WINDOWS_USER_CONFIG / "globalStorage/storage.json").read_text()
    )
    profiles: dict[str, _Profile] = {DEFAULT_PROFILE_ID: _Profile(name="Default")} | {
        profile["location"]: profile for profile in registry["userDataProfiles"]
    }
    profile_id_by_folder = {
        unquote(uri).removeprefix(WSL_URI): profile_id
        for uri, profile_id in registry["profileAssociations"]["workspaces"].items()
    }

    recorded_folder = next(
        (
            str(p)
            for p in (project_dir, *project_dir.parents)
            if str(p) in profile_id_by_folder
        ),
        None,
    )
    print(f"Project: {project_dir}")
    if recorded_folder is None:
        print("Profile: not recorded")
    else:
        name = profiles.get(
            profile_id_by_folder[recorded_folder], profiles[DEFAULT_PROFILE_ID]
        )["name"]
        inferred = (
            ""
            if recorded_folder == str(project_dir)
            else f" (inferred from {recorded_folder})"
        )
        print(f"Profile: {name}{inferred}")
        if project_state_db := _find_state_db_for_folder(recorded_folder):
            for mark in ("disabled", "enabled"):
                if ids := _extension_ids_marked(mark, project_state_db):
                    print(f"{mark.title()} for this project: {', '.join(sorted(ids))}")

    for profile_id, profile in profiles.items():
        extensions = _list_enabled_and_disabled_extensions(profile_id)
        existing_folders = sorted(
            folder
            for folder, folder_profile_id in profile_id_by_folder.items()
            if folder_profile_id == profile_id and Path(folder).is_dir()
        )
        print(f"\n## {profile['name']}")
        if profile_id != DEFAULT_PROFILE_ID:
            taken_from_default = sorted(
                k for k, v in profile.get("useDefaultFlags", {}).items() if v
            )
            print(f"ID: {profile_id}")
            print(f"Taken from Default: {', '.join(taken_from_default) or 'nothing'}")
        print(f"Extensions: {', '.join(extensions.enabled) or 'none'}")
        print(f"Disabled: {', '.join(extensions.disabled) or 'none'}")
        print(f"Folders: {', '.join(existing_folders) or 'none'}")


if __name__ == "__main__":
    main()
