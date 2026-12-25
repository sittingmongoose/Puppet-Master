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
SNAPSHOT_ENV_NAMES = (SNAPSHOT_ENV, SNAPSHOT_REPO_ENV)


class OtherEdition(ValueError):
    pass


def snapshot_for(root: Path, env: Mapping[str, str] = os.environ) -> Path | None:
    name = env.get(SNAPSHOT_ENV, "").strip()
    if not name or Path(root) != Path(env.get(SNAPSHOT_REPO_ENV) or os.devnull):
        return None
    if not Path(name).is_absolute():
        raise OtherEdition(f"{SNAPSHOT_ENV} must hold an absolute name, not {name}")
    return _handed_in(name, _state_of(Path(name, EDITION_RECEIPT)))


@functools.lru_cache(maxsize=16)
def _handed_in(name: str, state: tuple[int, ...] | None) -> Path:
    handed_in = Path(name).resolve()
    if not is_edition(handed_in):
        raise OtherEdition(f"{SNAPSHOT_ENV} names {handed_in}, which is no folder with a {EDITION_RECEIPT} that can be read")
    return handed_in


def is_edition(folder: Path) -> bool:
    return os.access(folder, os.R_OK | os.X_OK) and bool(_receipt(folder)[0])


def _receipt(folder: Path) -> tuple[bytes, str]:
    try:
        text = (folder / EDITION_RECEIPT).read_bytes()
    except OSError as problem:
        return b"", str(problem.strerror)
    return text, hashlib.sha256(text).hexdigest()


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
    receipt, held = _receipt(folder)
    if held != named:
        return (f"{folder} holds another certificate edition than this tree: its {EDITION_RECEIPT} is {held[:12]}, "
                f"{CERTIFICATE_REL} names {named[:12]}; {INSTALL}")
    listed = json.loads(receipt).get("artifact_hashes", {})
    wanted = {path.removeprefix(AUDIT_REL + "/"): checksum for path, checksum in listed.items()} | {EDITION_RECEIPT: named}
    try:
        there = {(at / name).relative_to(folder).as_posix() for at, _, files in folder.walk(on_error=_stop) for name in files}
    except OSError as problem:
        return f"{folder} cannot be read whole: {problem}; {INSTALL}"
    wrong = sorted(name for name in wanted.keys() | there if name not in wanted or _held(folder / name) != wanted[name])
    if wrong:
        return f"{folder} is not whole: {len(wrong)} of its files changed, are missing or do not belong to it, first {wrong[0]}; {INSTALL}"
    return None


def _stop(problem: OSError) -> None:
    raise problem


def ask_first(root: Path) -> Path:
    handed_in = snapshot_for(root)
    problem = other_edition(root) if handed_in is None else None
    if problem is not None:
        raise OtherEdition(problem)
    return handed_in or root / AUDIT_REL


def audit_input(root: Path, relative: str) -> Path:
    name = os.path.normpath(relative)
    if name != AUDIT_REL and not name.startswith(f"{AUDIT_REL}/"):
        return root / relative
    return ask_first(root) / Path(name).relative_to(AUDIT_REL)


def logical_path(root: Path, path: Path) -> Path:
    snapshot = snapshot_for(root)
    if snapshot is not None and path.is_relative_to(snapshot):
        return root / AUDIT_REL / path.relative_to(snapshot)
    return path


def tree_paths(root: Path, start: Path) -> Iterator[Path]:
    edition = root / AUDIT_REL
    if start.is_relative_to(edition):
        yield from audit_input(root, start.relative_to(root).as_posix()).rglob("*")
        return

    def walk(directory: Path) -> Iterator[Path]:
        try:
            children = [path for path in directory.iterdir() if path != edition]
        except OSError:
            return
        yield from children
        for path in children:
            if not path.is_symlink() and path.is_dir():
                yield from walk(path)

    yield from walk(start)
