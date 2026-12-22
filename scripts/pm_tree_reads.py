from __future__ import annotations

import ast
import hashlib
import os
import stat
import subprocess
import time
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Generic, Iterator, TypeVar

Read = TypeVar("Read")
SETTLED_AFTER_NS = 2_000_000_000
NOT_AN_INPUT = frozenset({"__pycache__", ".git"})
LOOSE_OBJECT_NAME_LENGTH = 38
RAW_CAPTURE_LINK = "tests/agent_packet_restrictions"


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


def path_status(path: str, *, follow_symlinks: bool = True) -> os.stat_result | None:
    try:
        return os.stat(path, follow_symlinks=follow_symlinks)
    except OSError:
        return None


def names_in(folder: str) -> list[str]:
    try:
        return sorted(os.listdir(folder))
    except OSError:
        return []


def content_sha256(path: str) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def walked_files(starts: list[Path], unwalked_link: Path) -> Iterator[tuple[str, os.stat_result | None]]:
    pending = [str(start) for start in starts]
    walked: set[tuple[int, int]] = set()
    while pending:
        folder = pending.pop()
        itself = path_status(folder)
        if itself is None or (itself.st_dev, itself.st_ino) in walked:
            continue
        walked.add((itself.st_dev, itself.st_ino))
        for name in names_in(folder):
            if name in NOT_AN_INPUT:
                continue
            path = os.path.join(folder, name)
            status = path_status(path, follow_symlinks=False)
            linked = status is not None and stat.S_ISLNK(status.st_mode)
            if linked:
                yield path, status
                status = path_status(path)
            if status is None or not stat.S_ISDIR(status.st_mode):
                yield path, status
                continue
            yield path, None
            if not (linked and path == str(unwalked_link)):
                pending.append(path)


def git_read(root: Path, *args: str) -> list[str] | None:
    found = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    return found.stdout.splitlines() if found.returncode == 0 else None


def borrowed_stores(root: Path) -> list[str]:
    said = git_read(root, "-c", "core.quotePath=false", "count-objects", "-v") or []
    named = [line.removeprefix("alternate: ") for line in said if line.startswith("alternate: ")]
    return [ast.literal_eval(name) if name.startswith('"') else name for name in named]


def object_files(store: str) -> Iterator[str]:
    for name in names_in(store):
        if name == "pack" or len(name) == 2:
            folder = os.path.join(store, name)
            yield from (os.path.join(folder, found) for found in names_in(folder)
                        if found.endswith(".idx") or len(found) == LOOSE_OBJECT_NAME_LENGTH)


def user_git_files() -> list[str]:
    settings = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return [os.path.expanduser("~/.gitconfig"), os.path.join(settings, "git/config"), os.path.join(settings, "git/ignore")]


def git_files(root: Path) -> tuple[list[str], list[str]]:
    found = git_read(root, "rev-parse", "--path-format=absolute", "--git-path", "objects", "--git-path", "index",
                     "--git-path", "config", "--git-path", "info/exclude")
    if found is None:
        return user_git_files(), []
    head = git_read(root, "rev-parse", "--quiet", "--verify", "HEAD") or []
    return [*found[1:], *head, *user_git_files()], [found[0], *borrowed_stores(root)]


def input_files(root: Path, snapshot: str | Path | None,
                of_git: list[str]) -> Iterator[tuple[str, os.stat_result | None]]:
    yield from walked_files([root, *([Path(snapshot)] if snapshot else [])], root / RAW_CAPTURE_LINK)
    for path in of_git:
        yield path, path_status(path)


def tree_inputs(root: Path, snapshot: str | Path | None) -> dict[str, Any]:
    now_ns = time.time_ns()
    digest = hashlib.sha256()
    too_new_to_trust: dict[str, str | None] = {}
    of_git, stores = git_files(root)
    stored = sorted({path for store in stores for path in object_files(store)})
    for path, status in input_files(root, snapshot, of_git):
        digest.update(f"{path}\0{status and stat_identity(status)}\n".encode("utf-8", "surrogateescape"))
        if status is not None and not settled(status, now_ns):
            too_new_to_trust[path] = content_sha256(path)
    return {"files": digest.hexdigest(), "contents": too_new_to_trust, "objects": stored}


def tree_unchanged(kept: dict[str, Any], root: Path, snapshot: str | Path | None) -> bool:
    now = tree_inputs(root, snapshot)
    return (kept["files"] == now["files"] and kept["objects"] == now["objects"]
            and all(content_sha256(path) == known for path, known in kept["contents"].items()))
