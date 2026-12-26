from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

SOURCES = "CURRENT_EVENT_SOURCE_INVENTORY.json"


def checksum(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "--no-optional-locks", "--literal-pathspecs", *args], cwd=root,
                          capture_output=True).stdout


def first_change(root: Path, path: str, recorded: str) -> dict[str, str | None]:
    changes = git(root, "log", "--first-parent", "--format=%H %cI", "HEAD", "--", path).decode("ascii")
    for change in changes.splitlines():
        commit, committed = change.split(" ")
        if hashlib.sha256(git(root, "show", f"{commit}^:{path}")).hexdigest() == recorded:
            return {"path": path, "commit": commit, "committed": committed}
    return {"path": path, "commit": None, "committed": None}


def lapse(root: Path, edition: Path, now: datetime) -> dict[str, Any] | None:
    try:
        inventory = json.loads((edition / SOURCES).read_bytes())
        recorded = {row["path"]: row["sha256"] for row in inventory["sources"]}
        recorded_at = datetime.fromisoformat(inventory["generated_at_utc"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    changed = [path for path, stored in sorted(recorded.items()) if checksum(root / path) != stored]
    if not changed:
        return None
    documents = [first_change(root, path, recorded[path]) for path in changed]
    since, commit = min(((max(recorded_at, datetime.fromisoformat(document["committed"])), document["commit"])
                         for document in documents if document["commit"]), default=(recorded_at, None))
    return {"recorded_at": inventory["generated_at_utc"], "since": since.isoformat(), "commit": commit,
            "age_days": round((now - since) / timedelta(days=1), 2), "documents": documents}


def describe_lapse(debt: dict[str, Any]) -> str:
    paths = [document["path"] for document in debt["documents"]]
    more = f" and {len(paths) - 5} more" if len(paths) > 5 else ""
    by = f", first by commit {debt['commit'][:12]}" if debt["commit"] else ""
    return (f"OPEN DEBT: the event certificate recorded {debt['recorded_at']} has lapsed for {debt['age_days']:g} days, "
            f"since {debt['since']}{by}: {len(paths)} of its sources changed: {', '.join(paths[:5])}{more}. "
            "Its renewal is the next work of its lane")
