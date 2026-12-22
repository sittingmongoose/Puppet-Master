from __future__ import annotations

import ast
import hashlib
import os
import stat
import subprocess
import time
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from itertools import chain
from pathlib import Path, PurePosixPath
from typing import Any, Generic, NamedTuple, TypeVar

Read = TypeVar("Read")
SETTLED_AFTER_NS = 2_000_000_000
NOT_AN_INPUT = frozenset({"__pycache__", ".git"})
LOOSE_OBJECT_NAME_LENGTH = 38
RAW_CAPTURE_LINK = "tests/agent_packet_restrictions"
CAPTURE_WALK_THREADS = 16
LANDING_BASE_ENV = "PM_LANDING_CHECK_BASE"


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


class Entry(NamedTuple):
    path: str
    link: os.stat_result | None
    target: os.stat_result | None


def folder_entries(folder: str) -> list[Entry]:
    entries = []
    for name in names_in(folder):
        if name in NOT_AN_INPUT:
            continue
        path = os.path.join(folder, name)
        itself = path_status(path, follow_symlinks=False)
        if itself is not None and stat.S_ISLNK(itself.st_mode):
            entries.append(Entry(path, link=itself, target=path_status(path)))
        else:
            entries.append(Entry(path, link=None, target=itself))
    return entries


def is_folder(status: os.stat_result | None) -> bool:
    return status is not None and stat.S_ISDIR(status.st_mode)


def walked_files(starts: Iterable[Path], left_out: Path | None = None,
                 each: Callable[..., Iterable[list[Entry]]] = map) -> Iterator[tuple[str, list[os.stat_result]]]:
    walked: set[tuple[int, int]] = set()
    reached = [(str(start), path_status(str(start))) for start in starts]
    while reached:
        folders: dict[tuple[int, int], str] = {}
        for path, status in reached:
            if status is not None and (status.st_dev, status.st_ino) not in walked:
                folders.setdefault((status.st_dev, status.st_ino), path)
        walked.update(folders)
        reached = []
        for path, link, target in chain.from_iterable(each(folder_entries, folders.values())):
            folder = is_folder(target)
            yield path, [status for status in (link, None if folder else target) if status is not None]
            if folder and not (link is not None and path == str(left_out)):
                reached.append((path, target))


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
    return [*found[1:], *user_git_files()], [found[0], *borrowed_stores(root)]


class Reach(NamedTuple):
    root: Path
    snapshot: Path | None = None
    base: str | None = None
    command: tuple[str, ...] = ()


def revisions(reach: Reach) -> dict[str, list[str] | None]:
    return {name: git_read(reach.root, "rev-parse", "--quiet", "--verify", name) for name in ("HEAD", reach.base) if name}


def input_files(reach: Reach, of_git: list[str]) -> Iterator[tuple[str, list[os.stat_result]]]:
    named = [reach.root / argument for argument in reach.command]
    pinned = [] if reach.snapshot is None else [reach.snapshot]
    yield from walked_files([reach.root, *pinned, *named], reach.root / RAW_CAPTURE_LINK)
    for path in (*map(str, named), *of_git):
        status = path_status(path)
        yield path, [] if status is None else [status]


def identities(statuses: list[os.stat_result]) -> str:
    return repr([stat_identity(status) for status in statuses])


def too_new_to_trust(statuses: list[os.stat_result], now_ns: int) -> bool:
    return not all(settled(status, now_ns) for status in statuses)


def tree_inputs(reach: Reach) -> dict[str, Any]:
    now_ns = time.time_ns()
    digest = hashlib.sha256()
    contents: dict[str, str | None] = {}
    of_git, stores = git_files(reach.root)
    stored = sorted({path for store in stores for path in object_files(store)})
    for path, statuses in input_files(reach, of_git):
        digest.update(f"{path}\0{identities(statuses)}\n".encode("utf-8", "surrogateescape"))
        if too_new_to_trust(statuses, now_ns):
            contents[path] = content_sha256(path)
    return {"files": digest.hexdigest(), "contents": contents, "objects": stored, "revisions": revisions(reach)}


def tree_unchanged(kept: dict[str, Any], reach: Reach) -> bool:
    now = tree_inputs(reach)
    return all(kept[part] == now[part] for part in ("files", "objects", "revisions")) and all(
        content_sha256(path) == known for path, known in kept["contents"].items())


def raw_captures(root: Path) -> Iterator[tuple[str, list[os.stat_result]]]:
    link = root / RAW_CAPTURE_LINK
    with ThreadPoolExecutor(CAPTURE_WALK_THREADS) as pool:
        yield from walked_files([link] if link.is_symlink() else [], each=pool.map)


def identity_digest(statuses: list[os.stat_result]) -> bytes:
    return hashlib.blake2b(identities(statuses).encode(), digest_size=16).digest()


def raw_capture_inputs(root: Path) -> dict[str, dict[str, Any]]:
    now_ns = time.time_ns()
    files: dict[str, bytes] = {}
    contents: dict[str, str | None] = {}
    for path, statuses in raw_captures(root):
        files[path] = identity_digest(statuses)
        if too_new_to_trust(statuses, now_ns):
            contents[path] = content_sha256(path)
    return {"files": files, "contents": contents}


def changed_raw_captures(before: dict[str, dict[str, Any]], root: Path) -> list[str]:
    unseen = dict(before["files"])
    changed = {path for path, statuses in raw_captures(root) if unseen.pop(path, None) != identity_digest(statuses)}
    rewritten = (path for path, known in before["contents"].items() if content_sha256(path) != known)
    return sorted(changed.union(unseen, rewritten))
