"""Route landing validators' audit reads to the edition pinned by their launcher."""

from __future__ import annotations

import functools
import hashlib
import json
import os
from pathlib import Path
from typing import Iterator, Mapping

AUDIT_REL = "Plans/.audits/event-authority-2026-08-13-currentness"
CERTIFICATE_REL = "Plans/.implementation_readiness/pnc019_certification_receipt.json"
EDITION_RECEIPT = "VALIDATOR_RECEIPT.json"
INSTALL = "move that folder aside and run: python3 -B scripts/pm-land.py copy-inputs"
SNAPSHOT_CAPABILITY = "landing-readiness-snapshot-v1"
SNAPSHOT_ENV = "PM_LANDING_READINESS_SNAPSHOT"
SNAPSHOT_REPO_ENV = "PM_LANDING_READINESS_REPO"
SNAPSHOT_WALK_ENV = "PM_LANDING_READINESS_WALK"
SNAPSHOT_ENV_NAMES = (SNAPSHOT_ENV, SNAPSHOT_REPO_ENV, SNAPSHOT_WALK_ENV)


def snapshot_for(root: Path, env: Mapping[str, str] = os.environ) -> Path | None:
    # Some validators exercise an independent tree in a self-test. They must read their fixture.
    path = env.get(SNAPSHOT_ENV)
    if path is not None and str(root) == env.get(SNAPSHOT_REPO_ENV):
        return Path(path)
    return None


class OtherEdition(ValueError):
    pass


def _state_of(path: Path) -> tuple[int, ...] | None:
    try:
        seen = path.stat()
    except OSError:
        return None
    return seen.st_dev, seen.st_ino, seen.st_size, seen.st_mtime_ns, seen.st_ctime_ns


@functools.lru_cache(maxsize=256)
def _checksum(path: Path, state: tuple[int, ...]) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _held(path: Path) -> str:
    state = _state_of(path)
    return "missing" if state is None or not path.is_file() else _checksum(path, state)


def other_edition(root: Path, edition: Path | None = None) -> str | None:
    folder = root / AUDIT_REL if edition is None else edition
    try:
        named = json.loads((root / CERTIFICATE_REL).read_bytes())["source_hashes"][f"{AUDIT_REL}/{EDITION_RECEIPT}"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    held = _held(folder / EDITION_RECEIPT)
    if held == "missing":
        return None
    if held != named:
        return (f"{folder} holds another certificate edition than this tree: its {EDITION_RECEIPT} is {held[:8]}, "
                f"{CERTIFICATE_REL} names {str(named)[:8]}; {INSTALL}")
    parts = json.loads((folder / EDITION_RECEIPT).read_bytes()).get("artifact_hashes", {})
    changed = sorted(path.removeprefix(AUDIT_REL + "/") for path, wanted in parts.items()
                     if _held(folder / path.removeprefix(AUDIT_REL + "/")) != wanted)
    if changed:
        return f"{folder} is not whole: {len(changed)} of its files changed or are missing, first {changed[0]}; {INSTALL}"
    return None


def ask_first(root: Path) -> None:
    problem = None if snapshot_for(root) else other_edition(root)
    if problem is not None:
        raise OtherEdition(problem)


def audit_input(root: Path, relative: str) -> Path:
    """Resolve an edition input while leaving canonical source reads in the repository."""
    if relative.startswith(AUDIT_REL + "/"):
        snapshot = snapshot_for(root)
        if snapshot is not None:
            return snapshot / relative.removeprefix(AUDIT_REL + "/")
        ask_first(root)
    return root / relative


def logical_path(root: Path, path: Path) -> Path:
    snapshot = snapshot_for(root)
    if snapshot is not None and path.is_relative_to(snapshot):
        return root / AUDIT_REL / path.relative_to(snapshot)
    return path


def tree_paths(root: Path, start: Path) -> Iterator[Path]:
    """Walk the tree in its usual order, substituting the pinned edition at its logical location."""
    snapshot = snapshot_for(root)
    if snapshot is None:
        yield from start.rglob("*")
        return

    edition = root / AUDIT_REL
    walk_edition = os.environ.get(SNAPSHOT_WALK_ENV) == "1"

    def walk(directory: Path) -> Iterator[Path]:
        try:
            children = list(directory.iterdir())
        except OSError:
            return
        if directory == edition.parent and edition not in children and walk_edition:
            children.append(edition)
        for path in children:
            yield path
        for path in children:
            if path == edition:
                if walk_edition:
                    yield from snapshot.rglob("*")
            elif not path.is_symlink() and path.is_dir():
                yield from walk(path)

    if start.is_dir():
        yield from walk(start)
