"""Route landing validators' audit reads to the edition pinned by their launcher."""

from __future__ import annotations

import functools
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Iterator, Mapping

AUDIT_REL = "Plans/.audits/event-authority-2026-08-13-currentness"
CERTIFICATE_REL = "Plans/.implementation_readiness/pnc019_certification_receipt.json"
EDITION_RECEIPT = "VALIDATOR_RECEIPT.json"
INSTALL = "move that folder aside and run: python3 -B scripts/pm-land.py copy-inputs"
CHECKSUM = re.compile(r"[0-9a-f]{64}")
SNAPSHOT_CAPABILITY = "landing-readiness-snapshot-v1"
SNAPSHOT_ENV = "PM_LANDING_READINESS_SNAPSHOT"
SNAPSHOT_REPO_ENV = "PM_LANDING_READINESS_REPO"
SNAPSHOT_WALK_ENV = "PM_LANDING_READINESS_WALK"
SNAPSHOT_ENV_NAMES = (SNAPSHOT_ENV, SNAPSHOT_REPO_ENV, SNAPSHOT_WALK_ENV)


def snapshot_for(root: Path, env: Mapping[str, str] = os.environ) -> Path | None:
    # Some validators exercise an independent tree in a self-test. They must read their fixture.
    path = env.get(SNAPSHOT_ENV)
    if path and str(root) == env.get(SNAPSHOT_REPO_ENV):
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
    if state is None:
        return "missing"
    try:
        return _checksum(path, state) if path.is_file() else "not a file"
    except OSError:
        return "not readable"


def _named_edition(root: Path) -> str | None:
    try:
        named = json.loads((root / CERTIFICATE_REL).read_bytes())["source_hashes"][f"{AUDIT_REL}/{EDITION_RECEIPT}"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return named if isinstance(named, str) and CHECKSUM.fullmatch(named) else None


def other_edition(root: Path, edition: Path | None = None) -> str | None:
    folder = root / AUDIT_REL if edition is None else edition
    named = _named_edition(root)
    if named is None or not os.path.lexists(folder):
        return None
    held = _held(folder / EDITION_RECEIPT)
    if held != named:
        return (f"{folder} holds another certificate edition than this tree: its {EDITION_RECEIPT} is {held[:12]}, "
                f"{CERTIFICATE_REL} names {named[:12]}; {INSTALL}")
    listed = json.loads((folder / EDITION_RECEIPT).read_bytes()).get("artifact_hashes", {})
    wanted = {path.removeprefix(AUDIT_REL + "/"): checksum for path, checksum in listed.items()} | {EDITION_RECEIPT: named}
    there = {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_symlink() or not path.is_dir()}
    wrong = sorted(name for name in wanted.keys() | there if name not in wanted or _held(folder / name) != wanted[name])
    if wrong:
        return f"{folder} is not whole: {len(wrong)} of its files changed, are missing or do not belong to it, first {wrong[0]}; {INSTALL}"
    return None


def ask_first(root: Path) -> None:
    handed_in = snapshot_for(root)
    problem = other_edition(root) if handed_in is None else None
    if handed_in is not None and os.path.lexists(handed_in) and not (handed_in / EDITION_RECEIPT).is_file():
        problem = f"{SNAPSHOT_ENV} names {handed_in}, which holds no {EDITION_RECEIPT}"
    if problem is not None:
        raise OtherEdition(problem)


def edition_path(root: Path, path: Path) -> Path:
    ask_first(root)
    return (snapshot_for(root) or root / AUDIT_REL) / path.relative_to(root / AUDIT_REL)


def audit_input(root: Path, relative: str) -> Path:
    """Resolve an edition input while leaving canonical source reads in the repository."""
    path = root / relative
    return edition_path(root, path) if relative.startswith(AUDIT_REL + "/") else path


def logical_path(root: Path, path: Path) -> Path:
    snapshot = snapshot_for(root)
    if snapshot is not None and path.is_relative_to(snapshot):
        return root / AUDIT_REL / path.relative_to(snapshot)
    return path


def tree_paths(root: Path, start: Path) -> Iterator[Path]:
    """Walk the tree in its usual order, substituting the pinned edition at its logical location."""
    edition = root / AUDIT_REL
    if edition.is_relative_to(start):
        ask_first(root)
    snapshot = snapshot_for(root)
    if snapshot is None:
        yield from start.rglob("*")
        return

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
