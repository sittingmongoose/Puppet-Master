from __future__ import annotations

import hashlib
import os
import subprocess
import time
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Generic, Iterator, TypeVar

from pm_readiness_audit import AUDIT_REL

Read = TypeVar("Read")
SETTLED_AFTER_NS = 2_000_000_000
NOT_AN_INPUT = frozenset({"__pycache__", ".git"})
LOOSE_OBJECT_NAME_LENGTH = 38


def stat_identity(info: os.stat_result) -> tuple[int, ...]:
    return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def settled(info: os.stat_result, now_ns: int) -> bool:
    return max(info.st_mtime_ns, info.st_ctime_ns) + SETTLED_AFTER_NS < now_ns


class UnchangedReads(Generic[Read]):
    def __init__(self, read: Callable[[Path], Read], *, keep: int):
        self._read = read
        self._keep = keep
        self._known: dict[Path, tuple[tuple[int, ...], Read]] = {}

    def __call__(self, path: Path) -> Read:
        try:
            info = os.stat(path)
        except OSError:
            return self._read(path)
        identity = stat_identity(info)
        known = self._known.get(path)
        if known is not None and known[0] == identity:
            return known[1]
        self._known.pop(path, None)
        now_ns = time.time_ns()
        value = self._read(path)
        if settled(info, now_ns):
            while len(self._known) >= self._keep:
                del self._known[next(iter(self._known))]
            self._known[path] = (identity, value)
        return value


def directory_names(path: Path) -> dict[str, None]:
    return dict.fromkeys(os.listdir(path))


listed_names = UnchangedReads(directory_names, keep=8192)


def exact_path_in(
    root: Path,
    ref: str,
    *,
    pinned: tuple[Path, Path] | None = None,
) -> tuple[Path | None, dict[str, Any] | None]:
    if not ref or any(token in ref for token in "*?[]"):
        return root / ref, None
    posix = PurePosixPath(ref)
    if posix.is_absolute():
        return None, {"path": ref, "error": "absolute_ref_not_allowed"}

    current = root
    resolved_parts: list[str] = []
    for part in posix.parts:
        if part in {"", "."}:
            continue
        if part == "..":
            return None, {"path": ref, "error": "parent_ref_not_allowed"}
        if not current.exists():
            return None, {"path": ref, "error": "missing_parent", "parent": "/".join(resolved_parts)}
        try:
            names = listed_names(current)
        except NotADirectoryError:
            return None, {"path": ref, "error": "parent_not_directory", "parent": "/".join(resolved_parts)}
        child = current / part
        if pinned is not None and current == pinned[0].parent:
            names = {name: None for name in names if name != pinned[0].name}
            if pinned[1].is_dir():
                names[pinned[0].name] = None
            if part == pinned[0].name:
                child = pinned[1]
        if part not in names:
            case_matches = [name for name in names if name.lower() == part.lower()]
            if case_matches:
                return None, {
                    "path": ref,
                    "error": "case_mismatched_ref",
                    "actual": "/".join([*resolved_parts, case_matches[0]]),
                }
            return None, {"path": ref, "error": "missing_ref"}
        current = child
        resolved_parts.append(part)
    return current, None


def path_status(path: str) -> os.stat_result | None:
    try:
        return os.stat(path)
    except OSError:
        return None


def content_sha256(path: str) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def walked_files(start: str) -> Iterator[tuple[str, os.stat_result | None]]:
    pending = [start]
    while pending:
        try:
            with os.scandir(pending.pop()) as found:
                entries = sorted(found, key=lambda entry: entry.name)
        except OSError:
            continue
        for entry in entries:
            if entry.name in NOT_AN_INPUT:
                continue
            if entry.is_dir(follow_symlinks=False):
                yield entry.path, None
                pending.append(entry.path)
                continue
            yield entry.path, entry.stat(follow_symlinks=False)
            if entry.is_symlink():
                yield entry.path, path_status(entry.path)


def object_files(objects: str) -> Iterator[str]:
    try:
        for name in sorted(os.listdir(objects)):
            if name == "pack" or len(name) == 2:
                folder = os.path.join(objects, name)
                yield from (os.path.join(folder, found) for found in os.listdir(folder)
                            if found.endswith(".idx") or len(found) == LOOSE_OBJECT_NAME_LENGTH)
        borrowed = Path(objects, "info/alternates").read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for folder in borrowed:
        yield from object_files(os.path.join(objects, folder))


def git_read(root: Path, *args: str, given: str = "") -> list[str] | None:
    found = subprocess.run(["git", "-C", str(root), *args], input=given, capture_output=True, text=True, check=False)
    return found.stdout.splitlines() if found.returncode == 0 else None


def objects_in(stored: str) -> list[str] | None:
    if not stored.endswith(".idx"):
        return [os.path.basename(os.path.dirname(stored)) + os.path.basename(stored)]
    try:
        with open(stored, "rb") as index:
            listed = subprocess.run(["git", "show-index"], stdin=index, capture_output=True, text=True, check=False)
    except OSError:
        return None
    return [line.split()[1] for line in listed.stdout.splitlines()] if listed.returncode == 0 else None


def holds_a_commit_an_unchanged_file_can_name(root: Path, stored: set[str], started: int) -> bool:
    objects: list[str] = []
    for path in stored:
        found = objects_in(path)
        if found is None:
            return True
        objects.extend(found)
    kinds = git_read(root, "cat-file", "--batch-check=%(objecttype) %(objectname)", given="\n".join(objects))
    if kinds is None:
        return True
    commits = [line.split()[1] for line in kinds if line.startswith("commit ")]
    if not commits:
        return False
    dates = git_read(root, "log", "--no-walk=unsorted", "--format=%ct", "--stdin", given="\n".join(commits))
    return dates is None or any(int(date) <= started for date in dates)


def user_git_files() -> list[str]:
    settings = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return [os.path.expanduser("~/.gitconfig"), os.path.join(settings, "git/config"), os.path.join(settings, "git/ignore")]


def git_files(root: Path) -> tuple[list[str], str | None]:
    found = git_read(root, "rev-parse", "--path-format=absolute", "--git-path", "objects", "--git-path", "index",
                     "--git-path", "config", "--git-path", "info/exclude", "--verify", "HEAD") or []
    return [*found[1:], *user_git_files()], found[0] if found else None


def input_files(root: Path, snapshot: str | Path | None,
                of_git: list[str]) -> Iterator[tuple[str, os.stat_result | None]]:
    for start in (root, snapshot or root / AUDIT_REL):
        yield from walked_files(str(start))
    for path in of_git:
        yield path, path_status(path)


def tree_inputs(root: Path, snapshot: str | Path | None) -> dict[str, Any]:
    now_ns = time.time_ns()
    digest = hashlib.sha256()
    too_new_to_trust: dict[str, str | None] = {}
    of_git, objects = git_files(root)
    stored = sorted(object_files(objects)) if objects else []
    for path, status in input_files(root, snapshot, of_git):
        digest.update(f"{path}\0{status and stat_identity(status)}\n".encode("utf-8", "surrogateescape"))
        if status is not None and not settled(status, now_ns):
            too_new_to_trust[path] = content_sha256(path)
    return {"files": digest.hexdigest(), "contents": too_new_to_trust, "objects": stored,
            "started": now_ns // 1_000_000_000}


def tree_unchanged(kept: dict[str, Any], root: Path, snapshot: str | Path | None) -> bool:
    now = tree_inputs(root, snapshot)
    was, stored = set(kept["objects"]), set(now["objects"])
    return (kept["files"] == now["files"] and was <= stored
            and all(content_sha256(path) == known for path, known in kept["contents"].items())
            and (was == stored or not holds_a_commit_an_unchanged_file_can_name(root, stored - was, kept["started"])))
