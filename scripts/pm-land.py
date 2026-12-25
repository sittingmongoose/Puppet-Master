#!/usr/bin/env python3
"""Check a published Puppet Master topic remotely and verify its receipt."""

from __future__ import annotations

import argparse
import ast
import contextlib
import datetime as datetime_module
import errno
import fcntl
import importlib.util
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import socket
import stat
import subprocess
import sys
import time
from typing import Any, Collection, NamedTuple, Optional, Sequence
import uuid

SHARED = Path("/mnt/Cursor/PuppetMaster")
EVIDENCE = SHARED.with_name("PuppetMaster-Evidence")
RUNS = EVIDENCE / "scratch/landing-remote"
CLONE = Path.home() / "src/PuppetMaster"
HOSTS = {"1070ti": "1070ti", "nas1": "nas1-agent"}
MACHINES = {"1070ti": "1070ti", "nas1": "ubuntu-agent-nas1"}
DEFAULT_HOST = "nas1"
SSH_FAILURE_LIMIT = 3
RAW_LINK = "tests/agent_packet_restrictions"
RAW_MANIFEST = "tests/fixtures/governance/raw_evidence_capture_modes.json"
READINESS = "Plans/.audits/event-authority-2026-08-13-currentness"
MAIN_REF = "refs/heads/main"
ORIGIN_MAIN = "refs/remotes/origin/main"
TIMEOUT = 1800
EXIT_LABELS = {0: "clear", 1: "findings to read", 2: "landing blocked", 3: "check could not run"}
# The rule's lock and batch state. holder.txt is the record: the batch lines are additive to it.
LOCK_DIR = EVIDENCE / "scratch/landing-lock"
LEASE_DIR = EVIDENCE / "scratch/landing-lease"
LEASE_SCHEMA = "pm.land.publish_lease.v1"
HAND_RULE_SECONDS = 90 * 60
LOCK_COMMAND = "pm-land.py lock"
START_REPAIR = (f"`{LOCK_COMMAND} renew --line 'batch-start: <full SHA>'` sets it to main's commit before this batch's "
                "first landing")
ROW_REPAIR = f"`{LOCK_COMMAND} renew --line 'batch-landing: <branch> <main SHA it pushed> <record.json>'`"
FIRST_PUSH_REPAIR = f"`{LOCK_COMMAND} renew --line 'batch-first-push: <the real one, as YYYY-MM-DDTHH:MM:SSZ>'`"
GATE_WAIT_SECONDS = 60
GATE_LEFT_SECONDS = 5 * 60
BATCH_MAX_LANDINGS = 4
BATCH_MAX_SECONDS = 2 * 60 * 60
# pm-landing-check.py, rule 2: the baseline counts as current while it is at most seven days older than the base.
BASELINE_FILE = "reports/landing-checks/baseline.json"
BASELINE_LIMIT_SECONDS = 7 * 24 * 60 * 60
BASELINE_MARGIN_SECONDS = 2 * 60 * 60  # a batch's base stays behind origin/main for up to its two hours
CHECK = ("python3", "-B", "scripts/pm-landing-check.py")
PATH_LINT = ("python3", "-B", "scripts/pm-plans-verify.py", "lint-path-refs")
CONCEPTS_ONLY = "concepts-only"
CONCEPTS_REPORT_SCHEMA = "pm.land.concepts_check.v1"
SHARD = ("python3", "-B", "scripts/pm-shard-plans.py", "--check", "--config",
         "Plans/sharding_config.json")
# Roots used by the aggregates, the separate migration check, and the PM7 build check.
# json-syntax gets its ordinary inputs from Git, with raw captures selected by the manifest.
IGNORED_INPUT_ROOTS = ("Plans", "reports", "scripts", "Concepts", "tests", ".puppet-master/project")
GUI_POLICY = "scripts/pm-gui-asset-policy.py"
PLAN_INPUT_EXTENSIONS = {".md", ".json", ".jsonl", ".yaml", ".yml", ".schema", ".py"}
FIXTURE_INPUT_EXTENSIONS = PLAN_INPUT_EXTENSIONS | {".txt", ".csv", ".tsv", ".html", ".css", ".js", ".svg"}
CONCEPT_ASSET_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".otf", ".png", ".ttf", ".webp", ".woff", ".woff2"}
PM7_SOURCE = "Concepts/onboarding/opus-5.5/src"
CGROUP_FS_ROOT = Path("/sys/fs/cgroup")
CLEANUP_DRAIN_SECONDS = 2.0
CLEANUP_DRAIN_POLL = 0.1
PR_SET_CHILD_SUBREAPER = 36
PR_GET_CHILD_SUBREAPER = 37
ALIVE_SYSTEMD_STATES = frozenset({"active", "activating", "deactivating", "reloading", "refreshing"})
# One landing check per host (TOOLS-LANDCHECK-ONE-PER-HOST): two overlapping checks on Nas1 need about 24 GB on
# a 19 GB host. The remote job itself holds an exclusive flock on a file on the check host's own disk for its
# whole life, and the kernel drops it when the job's process ends, however it ends. `check` probes that lock
# over ssh and waits while it is held; a job that finds it held when it starts does nothing and says so.
HOST_LOCK_SCHEMA = "pm.land.host_lock.v1"
HOST_LOCK_DIR_ENV = "PM_LAND_HOST_LOCK_DIR"
HOST_LOCK_NAME = "landing-check.lock"
HOST_LOCK_HOLDER = "landing-check.holder.json"
HOST_BUSY_FILE = "host-busy.json"
HOST_REFUSAL_FILE = "host-refusal.json"
LOCK_HOLDER_ONLY_HOSTS = ("nas1",)
LANDER_FILE = "lander.json"
HOST_LOCK_TRY_SECONDS = 2.0  # a job retries this long before it counts the host as busy: a probe holds it for microseconds
HOST_LOCK_TRY_POLL = 0.05
HOST_WAIT_MINUTES = 30
HOST_LEASE_POLL_SECONDS = 30
HOST_LEASE_NOTICE_SECONDS = 5 * 60


class Refusal(RuntimeError):
    """The landing preconditions could not be established."""


class TransportFailure(Refusal):
    """The remote job may still be active, so preserve its worktree and evidence."""


class HostBusy(Refusal):
    """Another landing check held the host for the whole wait: an infrastructure result, exit 3."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def say(message: str) -> None:
    print(message, flush=True)


def command(argv, *, capture=True, check=True, input_text=None, env=None):
    result = subprocess.run(argv, check=False, text=True,
                            stdout=subprocess.PIPE if capture else None,
                            stderr=subprocess.PIPE if capture else None,
                            encoding="utf-8", errors="surrogateescape", input=input_text, env=env)
    if check and result.returncode:
        raise Refusal(f"{shlex.join(map(str, argv))} exited {result.returncode}"
                      + (f": {result.stderr.strip()}" if result.stderr else ""))
    return result


def git(root, *args, check=True, env=None):
    return command(["git", "--no-optional-locks", "-C", str(root), *args], check=check, env=env)


def revision(root, ref):
    return git(root, "rev-parse", "--verify", ref).stdout.strip()


def sha(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
        raise Refusal(f"{label} must be a full 40-character commit or tree SHA: {value!r}")
    return value


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def write_json(path, value):
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def safe_relative(name, prefix):
    path = PurePosixPath(name)
    if not name.startswith(prefix + "/") or ".." in path.parts or path.as_posix() != name:
        raise Refusal(f"unexpected input path in {prefix}: {name}")
    return name


def raw_paths(worktree, tracked, commit):
    manifest = json.loads(tracked_text(worktree, RAW_MANIFEST, tracked, commit))
    return {safe_relative(row["path"], RAW_LINK) for row in manifest["entries"]}


def within(name, root):
    return name == root or name.startswith(root + "/")


def selected_ignored_input(name):
    """Union of filesystem scans, fixture reads and typed reference targets."""
    path = PurePosixPath(name)
    suffix = path.suffix.lower()
    if within(name, READINESS):
        return True
    if within(name, "scripts") or within(name, PM7_SOURCE):
        # The landing checker digests its validator tree, and the PM7 build lints its sources.
        return "__pycache__" not in path.parts
    if within(name, "tests/fixtures/usage_gui") or path.parent.as_posix() == "tests/fixtures/pm7_shared":
        # The PM7 fixture gate counts these paths before loading their JSON.
        return True
    if within(name, "Plans"):
        # plan_text_files, active_usage_source_confidence_paths, web capability and
        # migration each select a different subset. Also retain file targets admitted
        # by contract references and the audit/currentness validators.
        return suffix in PLAN_INPUT_EXTENSIONS | {".txt", ".tsv"} or ".schema." in path.name.lower()
    if within(name, "Concepts"):
        return suffix in FIXTURE_INPUT_EXTENSIONS | CONCEPT_ASSET_EXTENSIONS
    return suffix in FIXTURE_INPUT_EXTENSIONS or ".schema." in path.name.lower()


def tracked_text(worktree, name, tracked, commit):
    if name not in tracked:
        return ""
    if commit:
        return git(worktree, "show", f"{commit}:{name}").stdout
    return (worktree / name).read_text(encoding="utf-8", errors="surrogateescape")


def declared_refs(text):
    try:
        content = json.loads(text)
    except (ValueError, UnicodeError):
        # The validator reports malformed bytes from the bound input itself.
        return {}
    return content if isinstance(content, dict) else {}


def closure_inputs_legacy(text):
    refs = set()
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        hashes = row.get("hashes")
        if isinstance(hashes, dict):
            for key in ("owner_evidence_hashes", "closure_evidence_hashes"):
                group = hashes.get(key)
                if isinstance(group, dict):
                    refs.update(group)
        evidence = row.get("closure_evidence")
        if isinstance(evidence, list):
            refs.update(ref for ref in evidence if isinstance(ref, str))
    return {ref.split("#", 1)[0].split(":", 1)[0] for ref in refs}


def closure_inputs(text):
    """The registry names decision inputs through whole-file and anchored references."""
    refs = set()
    for line in text.split("\n"):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        hashes = row.get("hashes")
        if isinstance(hashes, dict):
            for key in ("owner_evidence_hashes", "closure_evidence_hashes"):
                group = hashes.get(key)
                if isinstance(group, dict):
                    refs.update(group)
        evidence = row.get("closure_evidence")
        if isinstance(evidence, list):
            refs.update(ref for ref in evidence if isinstance(ref, str))
    return {ref.split("#", 1)[0].split(":", 1)[0] for ref in refs}


def declared_input_paths(root, worktree, ignored, tracked, commit):
    """Find exact hash targets, including artifacts whose extension is not scanned."""
    targets = set()

    def declaration(name):
        path = root / name
        if name in ignored or name == f"{READINESS}/VALIDATOR_RECEIPT.json":
            return path.read_text(encoding="utf-8", errors="surrogateescape") if path.is_file() else ""
        return tracked_text(worktree, name, tracked, commit)

    readiness = declared_refs(declaration(f"{READINESS}/VALIDATOR_RECEIPT.json")).get("artifact_hashes")
    if isinstance(readiness, dict):
        targets.update(readiness)

    lock = declared_refs(declaration("Plans/Spec_Lock.json")).get("canonical_ssot_hashes")
    if isinstance(lock, dict) and isinstance(lock.get("files"), list):
        targets.update(row["path"] for row in lock["files"]
                       if isinstance(row, dict) and isinstance(row.get("path"), str))

    legacy = declared_refs(declaration("Plans/.audits/_legacy_format_inventory.json")).get("directories")
    if isinstance(legacy, dict):
        for name, entry in legacy.items():
            if isinstance(entry, dict) and isinstance(entry.get("files"), dict):
                targets.update(f"Plans/.audits/{name}/{filename}" for filename in entry["files"])

    targets.update(closure_inputs(declaration("Plans/.audits/_semantic_closure_registry.jsonl")))
    evidence = (name for name in tracked | ignored
                if within(name, "Plans/.evidence") and PurePosixPath(name).name == "evidence.json")
    for name in evidence:
        artifacts = declared_refs(declaration(name)).get("artifacts")
        if isinstance(artifacts, list):
            targets.update(row["path"] for row in artifacts if isinstance(row, dict)
                           and isinstance(row.get("path"), str) and row.get("sha256"))
    return {name for name in targets - tracked
            if name and not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
            and PurePosixPath(name).as_posix() == name and not within(name, RAW_LINK)
            and (root / name).is_file()}


def ignored_reference_paths(root, refs):
    if not refs:
        return set()
    result = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "check-ignore", "-z", "--stdin"],
                            input=os.fsencode("\0".join(sorted(refs)) + "\0"), capture_output=True, check=False)
    if result.returncode not in (0, 1):
        raise Refusal(f"cannot classify ignored artifact paths in {root}: {os.fsdecode(result.stderr).strip()}")
    return set(os.fsdecode(result.stdout).split("\0")) - {""}


def gui_policy_rules(worktree, tracked, commit):
    """The checked GUI validator's literal path rules, read without executing that tree."""
    source = tracked_text(worktree, GUI_POLICY, tracked, commit)
    if not source:
        return None
    names = {"SOURCE_ROOTS", "SOURCE_EXTENSIONS", "EXCLUDED_DIRS"}
    return {target.id: ast.literal_eval(row.value) for row in ast.parse(source).body
            if isinstance(row, ast.Assign) for target in row.targets
            if isinstance(target, ast.Name) and target.id in names}


def gui_selected(name, rules):
    path = PurePosixPath(name)
    if path.suffix.lower() not in rules["SOURCE_EXTENSIONS"]:
        return False
    for root in rules["SOURCE_ROOTS"]:
        prefix = PurePosixPath(root).parts
        if path.parts[:len(prefix)] == prefix and not rules["EXCLUDED_DIRS"].intersection(path.parts[len(prefix):]):
            return True
    return False


def copies(root, worktree, tracked, commit):
    gui_rules = gui_policy_rules(worktree, tracked, commit)
    roots = [*IGNORED_INPUT_ROOTS, *(gui_rules["SOURCE_ROOTS"] if gui_rules else [])]
    found = git(root, "ls-files", "--others", "--ignored", "--exclude-standard",
                "-z", "--", *roots).stdout
    ignored = set(found.split("\0")) - {""} - tracked
    selected = {name for name in ignored if
                any(within(name, input_root) for input_root in IGNORED_INPUT_ROOTS)
                and (not within(name, "tests") or within(name, "tests/fixtures")) and selected_ignored_input(name)}
    if gui_rules:
        selected.update(name for name in ignored if gui_selected(name, gui_rules))
    references = declared_input_paths(root, worktree, ignored, tracked, commit)
    selected.update(ignored_reference_paths(root, references))
    return selected


def regular_hash(root, name, *, through_raw_link=False):
    path = root / name
    for parent in path.parents:
        if parent == root:
            break
        if through_raw_link and parent == root / RAW_LINK:
            continue
        if parent.is_symlink():
            raise Refusal(f"unexpected symlink in ignored input path: {parent}")
    if not path.is_file() or path.is_symlink():
        raise Refusal(f"missing or non-regular ignored input: {path}")
    return file_hash(path)


def tracklist(worktree, commit=None):
    args = ("ls-tree", "-r", "--name-only", "-z", commit) if commit else ("ls-files", "-z")
    paths = git(worktree, *args).stdout
    return set(paths.split("\0")) - {""}


def input_stat(path):
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    return info.st_size, info.st_mtime_ns, info.st_ino


def input_manifest(root, worktree, tracked, commit=None, *, before_hash=None):
    def remember(name):
        if before_hash is not None:
            before_hash[name] = input_stat(root / name)

    manifest = {}
    for name in sorted(copies(root, worktree, tracked, commit)):
        remember(name)
        manifest[name] = regular_hash(root, name)
    link = root / RAW_LINK
    remember(RAW_LINK)
    if not link.is_symlink() or not link.is_dir():
        raise Refusal(f"missing or invalid raw evidence link: {link}")
    target = link.resolve(strict=True)
    if not target.is_relative_to(EVIDENCE.resolve(strict=True)):
        raise Refusal(f"raw evidence link leaves the evidence share: {link} -> {target}")
    manifest[RAW_LINK] = f"symlink:{target}"
    for name in sorted(raw_paths(worktree, tracked, commit)):
        remember(name)
        manifest[name] = regular_hash(root, name, through_raw_link=True)
    return manifest


def guarded_input_manifest(root, candidate):
    tracked = tracklist(root, candidate)
    for attempt in range(2):
        before_hash = {}
        try:
            manifest = input_manifest(root, root, tracked, candidate, before_hash=before_hash)
        except (OSError, Refusal):
            if attempt == 0 and any(input_stat(root / name) != saved for name, saved in before_hash.items()):
                continue
            raise
        # Revisit earlier files too: a writer can replace one after it was hashed.
        changed = sorted(name for name, saved in before_hash.items() if input_stat(root / name) != saved)
        if not changed:
            return manifest
    raise Refusal("shared publication ignored inputs changed during the re-scan: " + ", ".join(changed))


def lf_only_input_names(root, worktree, tracked, commit):
    text = tracked_text(worktree, "Plans/.audits/_semantic_closure_registry.jsonl", tracked, commit)
    refs = closure_inputs(text) - closure_inputs_legacy(text)
    refs = {name for name in refs if name and not PurePosixPath(name).is_absolute()
            and ".." not in PurePosixPath(name).parts and PurePosixPath(name).as_posix() == name
            and (root / name).is_file()}
    return ignored_reference_paths(root, refs)


def require_same_inputs(expected, actual, label, *, lf_only_inputs=()):
    changed = [name for name in sorted(expected.keys() | actual.keys())
               if expected.get(name) != actual.get(name)]
    if changed:
        added = set(actual) - set(expected)
        if added and added <= set(lf_only_inputs) and set(changed) == added:
            raise Refusal(f"{label} ignored input mismatch: " + ", ".join(changed) +
                          "; the receipt predates the LF-only closure-registry input binding and needs a new check")
        raise Refusal(f"{label} ignored input mismatch: " + ", ".join(changed))


def symlinked_ancestor(worktree, name):
    """The first ancestor of worktree/name, below worktree, that is a symlink or not a directory."""
    current = worktree
    for part in PurePosixPath(name).parts[:-1]:
        current = current / part
        if current.is_symlink() or (current.exists() and not current.is_dir()):
            return current
    return None


def raw_link_resolves(worktree, target):
    """The raw-evidence link resolves, from worktree itself, to target."""
    link = worktree / RAW_LINK
    try:
        return link.is_symlink() and link.is_dir() and link.resolve(strict=True) == target
    except (OSError, RuntimeError):
        return False


def exclusive_copy(source, destination):
    """copy2 that never replaces a file created after the pre-scan."""
    with source.open("rb") as reader, destination.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    shutil.copystat(source, destination)


def copy_inputs(shared, worktree, *, keep_present=False):
    """Copy every ignored input the checks read from the shared checkout into worktree.

    A remote checkout is fresh, so any existing path is refused. With keep_present (the
    copy-inputs command, for a local worktree that may already hold some of them), a path that
    already holds the shared checkout's exact bytes, or a raw-evidence link that resolves to the
    same evidence directory, is kept; a raw-evidence link that does not resolve from the worktree
    (such as a verbatim copy of the shared checkout's relative link) is recreated as an absolute
    link; any other input that is a link is replaced by a regular copy (the link itself is removed,
    its target is never written); anything else that differs is refused without changing anything.
    Every destination's ancestors are checked before the first write, so nothing is written through
    a symlinked folder.
    """
    tracked = tracklist(worktree)
    expected = input_manifest(shared, worktree, tracked)
    raw_target = (shared / RAW_LINK).resolve(strict=True)
    pending, differing, dangling, relink = [], [], False, []
    for name in expected:
        if name.startswith(RAW_LINK + "/"):
            continue
        destination = worktree / name
        ancestor = symlinked_ancestor(worktree, name)
        if ancestor is not None:
            differing.append(f"{name} (its folder {ancestor.relative_to(worktree)} is a symlink or a file)")
        elif keep_present and name != RAW_LINK and destination.is_symlink():
            relink.append(name)  # a linked input is never a real file of this tree: replace the link
        elif not (destination.exists() or destination.is_symlink()):
            pending.append(name)
        elif not keep_present:
            raise Refusal(f"refusing to overwrite an existing checkout path: {destination}")
        elif name == RAW_LINK:
            if raw_link_resolves(worktree, raw_target):
                continue
            if destination.is_symlink() and not destination.exists():
                dangling = True  # a link that leads nowhere holds nothing to keep
                pending.append(name)
            else:
                differing.append(name)
        elif destination.is_symlink() or not destination.is_file() or file_hash(destination) != expected[name]:
            differing.append(name)
    if differing:
        raise Refusal("refusing to overwrite checkout paths that differ from the shared checkout's "
                      f"(move them aside first; nothing was copied): {', '.join(differing)}")
    for name in relink:
        destination = worktree / name
        if destination.is_symlink():
            destination.unlink()  # removes the link only; its target is untouched
        exclusive_copy(shared / name, destination)  # O_EXCL: never follows a link recreated meanwhile
    for name in pending:
        destination = worktree / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if name == RAW_LINK:
            if dangling:
                destination.unlink()
            destination.symlink_to(raw_target, target_is_directory=True)
        else:
            exclusive_copy(shared / name, destination)
    if not raw_link_resolves(worktree, raw_target):
        raise Refusal(f"the raw-evidence link {worktree / RAW_LINK} does not resolve to {raw_target} after the copy")
    if keep_present:
        # The worktree may hold other ignored files of its own; compare only what was expected.
        copied = {name: (f"symlink:{(worktree / name).resolve(strict=True)}" if name == RAW_LINK
                         else regular_hash(worktree, name, through_raw_link=within(name, RAW_LINK)))
                  for name in expected}
        require_same_inputs(expected, copied, "copied")
    else:
        require_same_inputs(expected, input_manifest(worktree, worktree, tracked), "copied")
    return expected


# The guard pm-plan-index.py generate and pm-landing-check.py --record-baseline run before they
# write anything: the same selection copy_inputs copies, so the two can never disagree on the list.
COPY_INPUTS_COMMAND = "python3 -B scripts/pm-land.py copy-inputs"
COLLAPSE_DEPTH = 3  # name a whole directory such as Plans/.audits/<audit>/ when all of it is missing


def missing_ignored_inputs(worktree, shared=None, *, prefixes=None, exclude=()):
    """Return (selected, missing): the ignored inputs the shared checkout holds that copy_inputs
    would copy, limited to prefixes and less exclude, and those of them absent from worktree.

    The raw-evidence link counts as one input; the captures behind it live on the evidence share.
    """
    worktree, shared = Path(worktree).resolve(), Path(SHARED if shared is None else shared)
    if not (shared / ".git").exists():
        raise Refusal(f"cannot read the shared checkout {shared}, so the ignored inputs this tree "
                      "needs are unknown")
    if worktree == shared.resolve():
        return [], []
    tracked = tracklist(worktree)

    def wanted(name):
        return ((prefixes is None or any(within(name, prefix) for prefix in prefixes))
                and not any(within(name, prefix) for prefix in exclude))

    selected = sorted(name for name in copies(shared, worktree, tracked, None) if wanted(name))
    # Every input but the raw-evidence link must be a regular file reached through real folders:
    # a validator that resolves a linked input can land outside the tree (the widget audit report
    # linked to its archived copy made the web validator crash; Astra r2 deep review).
    missing = [name for name in selected if input_link(worktree, name) is not None
               or not (worktree / name).is_file()]
    if wanted(RAW_LINK) and (shared / RAW_LINK).is_symlink():
        # The link counts only when it resolves, from this tree, to the evidence share, and every
        # capture the tracked manifest names is a file behind it. A verbatim copy of the shared
        # checkout's relative link dangles here and hides all of them (Astra deep review, r0).
        # A capture counts only when json_syntax itself would read it: the verifier's own rule,
        # which also refuses a nested link anywhere below the capture link (Astra r1 deep review).
        captures = sorted(raw_paths(worktree, tracked, None))
        selected.extend([RAW_LINK, *captures])
        verifier = raw_capture_verifier()
        evidence = verifier.RAW_EVIDENCE_DIRECTORY
        if not verifier.raw_capture_link_admitted(worktree, evidence):
            missing.extend([RAW_LINK, *captures])
        else:
            readable = {path.relative_to(worktree).as_posix()
                        for path in verifier.admitted_raw_captures(worktree, captures, evidence)}
            missing.extend(name for name in captures if name not in readable)
    return selected, missing


def input_link(worktree, name):
    """The link that stands in for this input in worktree: the input itself, or a folder above it
    (a file where a folder belongs counts too); None when the path is reached without links."""
    ancestor = symlinked_ancestor(worktree, name)
    if ancestor is not None:
        return ancestor.relative_to(worktree).as_posix()
    return name if (worktree / name).is_symlink() else None


_VERIFIER = []


def raw_capture_verifier():
    """scripts/pm-plans-verify.py beside this script: the json_syntax reader whose capture rule
    the guard applies, loaded once."""
    if not _VERIFIER:
        path = Path(__file__).resolve().with_name("pm-plans-verify.py")
        spec = importlib.util.spec_from_file_location("pm_plans_verify_raw_captures", path)
        if spec is None or spec.loader is None:
            raise Refusal(f"cannot load the json_syntax verifier {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name in ("raw_capture_link_admitted", "admitted_raw_captures", "RAW_EVIDENCE_DIRECTORY"):
            if not hasattr(module, name):
                raise Refusal(f"the json_syntax verifier {path} has no {name}")
        _VERIFIER.append(module)
    return _VERIFIER[0]


def describe_missing(selected, missing, links=None):
    """One line per missing input, naming a directory once when every input below it is missing.

    links maps an input that is present only through a link to that link (input_link)."""
    links = links or {}
    lines = []
    for name in missing:
        link = links.get(name)
        if link is None:
            continue
        line = (f"{name} is a link; run {COPY_INPUTS_COMMAND} to replace links with real files" if link == name
                else f"{link}/ is a linked folder (or a file where a folder belongs); move it aside, then run "
                     f"{COPY_INPUTS_COMMAND}")
        if line not in lines:
            lines.append(line)
    missing = [name for name in missing if name not in links]
    totals, absent = Counter(), Counter()
    for counter, names in ((totals, selected), (absent, missing)):
        for name in names:
            parts = PurePosixPath(name).parts
            for depth in range(COLLAPSE_DEPTH, len(parts)):
                counter["/".join(parts[:depth])] += 1
    if RAW_LINK in missing:
        captures = sum(within(name, RAW_LINK) and name != RAW_LINK for name in missing)
        lines.append(f"{RAW_LINK} (missing, or a link that does not resolve from this tree to the evidence "
                     f"share; all {captures} captures behind it)")
    else:
        # Each capture by name: json_syntax cannot read it (absent, or behind a nested link).
        lines.extend(f"{name} (json_syntax cannot read it: absent, or behind a nested link)"
                     for name in missing if within(name, RAW_LINK))
    missing = [name for name in missing if not within(name, RAW_LINK)]
    for name in missing:
        parts = PurePosixPath(name).parts
        directory = next(("/".join(parts[:depth]) for depth in range(COLLAPSE_DEPTH, len(parts))
                          if absent["/".join(parts[:depth])] == totals["/".join(parts[:depth])]), None)
        line = f"{directory}/ (all {totals[directory]} inputs in it)" if directory else name
        if line not in lines:
            lines.append(line)
    return lines


def ignored_input_guard(tool, action, worktree, *, allow_missing, prefixes=None, exclude=(),
                        shared=None, stream=None, extra_hint=None):
    """Refuse with exit 2 (return 2) when ignored inputs are missing, unless allow_missing.

    Returns None when the tool may go on, after a loud warning if it goes on without inputs.
    """
    stream = stream or sys.stderr
    shared = SHARED if shared is None else shared
    try:
        selected, missing = missing_ignored_inputs(worktree, shared, prefixes=prefixes, exclude=exclude)
    except (Refusal, OSError, ValueError, KeyError) as exc:
        if not allow_missing:
            print(f"{tool}: refusing to {action}: {exc}.", file=stream)
            print(f"{tool}: run it where the shared checkout is mounted, or pass --allow-missing-inputs "
                  "to go on without knowing.", file=stream)
            return 2
        print(f"{tool}: WARNING: --allow-missing-inputs: {exc}; going on without checking the ignored "
              "inputs. The output may not match one built in the shared checkout.", file=stream)
        return None
    if not missing:
        return None
    links = {name: link for name in missing if not within(name, RAW_LINK)
             for link in [input_link(Path(worktree).resolve(), name)] if link is not None}
    lines = describe_missing(selected, missing, links)
    if not allow_missing:
        print(f"{tool}: refusing to {action}: {len(missing)} gitignored input(s) that the shared checkout "
              f"{shared} has are missing from {worktree}, or reach it only through a link, so the result "
              "would differ from one built with them:", file=stream)
        for line in lines:
            print(f"  {line}", file=stream)
        print(f"{tool}: copy them in from this worktree with: {COPY_INPUTS_COMMAND}", file=stream)
        if extra_hint:
            print(f"{tool}: {extra_hint}", file=stream)
        print(f"{tool}: or pass --allow-missing-inputs to {action} without them (never for a landing).",
              file=stream)
        return 2
    banner = "!" * 78
    print(banner, file=stream)
    print(f"{tool}: WARNING: --allow-missing-inputs: going on to {action} WITHOUT {len(missing)} "
          f"gitignored input(s) the shared checkout {shared} has. The result is NOT what the shared "
          "checkout produces; never land it:", file=stream)
    for line in lines:
        print(f"  {line}", file=stream)
    print(f"{tool}: to build with them instead: {COPY_INPUTS_COMMAND}", file=stream)
    print(banner, file=stream)
    return None


def copy_inputs_command(worktree):
    worktree = Path(worktree).resolve()
    top = git(worktree, "rev-parse", "--show-toplevel", check=False)
    if top.returncode or Path(top.stdout.strip()).resolve() != worktree:
        named = f"; its worktree root is {top.stdout.strip()}" if not top.returncode else ""
        raise Refusal(f"--worktree must name a worktree's root, not {worktree}{named}")
    if worktree == SHARED.resolve():
        raise Refusal("this is the shared checkout; it already holds its own inputs")
    manifest = copy_inputs(SHARED, worktree, keep_present=True)
    say(f"pm-land: {len(manifest)} ignored inputs match the shared checkout's in {worktree}")
    return 0


def require_clean_full(worktree, commit, tree):
    head = revision(worktree, "HEAD^{commit}")
    if head != commit:
        raise Refusal(f"remote HEAD is {head}; expected {commit}")
    actual_tree = revision(worktree, "HEAD^{tree}")
    if actual_tree != tree:
        raise Refusal(f"remote tree is {actual_tree}; expected {tree}")
    sparse = git(worktree, "config", "--type=bool", "--get", "core.sparseCheckout", check=False)
    if sparse.returncode not in (0, 1) or sparse.stdout.strip() == "true":
        raise Refusal(f"remote worktree is sparse or sparse status is unreadable: {worktree}")
    if git(worktree, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        raise Refusal(f"remote git history is shallow: {worktree}")
    # A full checkout should have neither skip-worktree nor assume-unchanged entries.
    flags = git(worktree, "ls-files", "-v", "-z").stdout.split("\0")
    hidden = [entry[2:] for entry in flags if entry and (entry[0] == "S" or entry[0].islower())]
    if hidden:
        raise Refusal(f"remote index has hidden entries: {', '.join(hidden[:20])}")
    dirty = git(worktree, "status", "--porcelain", "--untracked-files=all").stdout
    if dirty:
        raise Refusal(f"remote worktree is dirty:\n{dirty.rstrip()}")


def validate_check_report(path, head, base, code):
    if type(code) is not int or code not in (0, 1, 2, 3):
        raise Refusal(f"landing check exited unexpectedly: {code!r}")
    if code == 3:
        return None
    report = read_json(path)
    if not isinstance(report, dict):
        raise Refusal(f"landing check report is not a JSON object: {path}")
    for key, expected in {
        "schema_id": "pm.landing_check.report.v1", "commit": head, "base": base,
        "subcheck_timeout_seconds": TIMEOUT,
    }.items():
        if report.get(key) != expected:
            raise Refusal(f"landing check report {key} is {report.get(key)!r}; expected {expected!r}")
    if code in (0, 1) and report.get("blocking", 0) != 0:
        raise Refusal(f"landing check exit {code} disagrees with the reported blockers")
    return report


def capture(argv, cwd, stdout, stderr):
    start = time.monotonic()
    with stdout.open("wb") as out, stderr.open("wb") as err:
        code = subprocess.run(argv, cwd=cwd, stdout=out, stderr=err, check=False,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).returncode
    return code, round(time.monotonic() - start, 2)


def ssh(host, *argv, capture_output=True, check=True, input_text=None):
    return command(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
                    "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=3", HOSTS[host],
                    shlex.join(map(str, argv))], capture=capture_output, check=check, input_text=input_text)


def new_run(branch, commit):
    RUNS.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9_.-]", "-", branch.lower())
    digest = hashlib.sha256(os.fsencode(branch)).hexdigest()[:8]
    label = f"{slug[:17]}-{digest}"
    folder = RUNS / f"{label}-{commit[:12]}-{uuid.uuid4().hex[:12]}"
    folder.mkdir(mode=0o700)
    shutil.copyfile(Path(__file__).resolve(), folder / "worker.py")
    return folder


def full_main(root):
    return sha(revision(root, ORIGIN_MAIN + "^{commit}"), "fetched origin/main")


def check_ref(branch):
    if branch == "HEAD" or branch.startswith("-"):
        raise Refusal(f"expected a branch name: {branch}")
    result = command(["git", "check-ref-format", f"refs/heads/{branch}"], check=False)
    if result.returncode:
        raise Refusal(f"invalid branch name: {branch}")
    return f"refs/heads/{branch}"


def changed_paths(root, base, head):
    return set(git(root, "diff", "--no-ext-diff", "--no-renames", "--ignore-submodules=none",
                   "--name-only", "-z", base, head, "--").stdout.rstrip("\0").split("\0")) - {""}


def require_concepts_diff(root, main, head):
    if not is_ancestor(root, main, head):
        raise Refusal(f"Concepts-only check requires a fast-forward from origin/main {main}: rebase and check again")
    outside = sorted(path for path in changed_paths(root, main, head) if not path.startswith("Concepts/"))
    if outside:
        raise Refusal("Concepts-only check found paths outside Concepts/: " + ", ".join(outside[:20]))


def require_concepts_scope(root, record, main, head):
    if record.get("kind") == CONCEPTS_ONLY:
        require_concepts_diff(root, main, head)
        if record.get("concepts_base") != main:
            raise Refusal(f"Concepts-only receipt was checked against origin/main {record.get('concepts_base')}, "
                          f"which differs from the publication base {main}; check again")


def status_paths(root):
    fields = iter(git(root, "status", "--porcelain=v1", "-z", "--ignore-submodules=none",
                      "--untracked-files=all").stdout.split("\0"))
    tracked, untracked = set(), set()
    for entry in fields:
        if entry:
            paths = untracked if entry.startswith("?? ") else tracked
            paths.add(entry[3:].rstrip("/"))
            if any(flag in "RC" for flag in entry[:2]):
                paths.add(next(fields).rstrip("/"))
    return tracked, untracked


def overlaps(changed, touched):
    touched_parents = {str(parent) for name in touched for parent in PurePosixPath(name).parents}
    return sorted(name for name in changed if name in touched or name in touched_parents or any(
        str(parent) in touched for parent in PurePosixPath(name).parents))


def affects_shared_check(name, gui_rules=None):
    # The aggregates also parse tracked and visible JSON/JSONL outside these roots, and the
    # GUI validator scans its own source roots, including visible untracked files there.
    return (any(within(name, root) for root in IGNORED_INPUT_ROOTS)
            or PurePosixPath(name).suffix.lower() in {".json", ".jsonl"}
            or name in {".gitignore", ".gitattributes", "AGENTS.md"}
            or (gui_rules is not None and gui_selected(name, gui_rules)))


def hidden_index_paths(root):
    return {entry[2:] for entry in git(root, "ls-files", "-v", "-z").stdout.split("\0")
            if entry and (entry[0] == "S" or entry[0].islower())}


def require_clean_shared_tracked(root):
    hidden = hidden_index_paths(root)
    tracked, _ = status_paths(root)
    dirty = sorted(tracked | hidden)
    if dirty:
        raise Refusal("shared checkout has uncommitted changes or hidden index flags: " + ", ".join(dirty))


def require_clean_shared_checkout(root, touched, gui_rules=None):
    hidden = hidden_index_paths(root)
    tracked, untracked = status_paths(root)
    untracked_inputs = {name for name in untracked if affects_shared_check(name, gui_rules)}
    dirty = sorted(tracked | hidden | untracked_inputs | set(overlaps(untracked, touched)))
    if dirty:
        raise Refusal("shared checkout has uncommitted changes or hidden index flags: " + ", ".join(dirty))


def require_clean_shared_index(root):
    # reset --keep can discard staged bytes even outside the rollback paths.
    output = git(root, "diff", "--cached", "--name-only", "--no-renames", "--no-ext-diff",
                 "--ignore-submodules=none", "--ita-visible-in-index", "-z", "HEAD", "--").stdout
    staged = sorted(set(output.split("\0")) - {""})
    if staged:
        tracked, _ = status_paths(root)
        extras = sorted((tracked | hidden_index_paths(root)) - set(staged))
        detail = f"; uncommitted changes or hidden index flags: {', '.join(extras)}" if extras else ""
        raise Refusal("shared checkout has staged changes: " + ", ".join(staged) + detail)


def added_paths(root, before, after):
    output = git(root, "diff", "--name-only", "--no-renames", "--diff-filter=A", "-z",
                 "--ignore-submodules=none", before, after, "--").stdout
    return set(output.split("\0")) - {""}


def publication_preflight(root, base, candidate, expected_inputs):
    """Re-read shared checker inputs at the guarded publication boundary."""
    require_clean_shared_index(root)
    touched = changed_paths(root, base, candidate)
    head = revision(root, "HEAD^{commit}")
    if head not in (base, candidate):
        # A shared checkout behind the checked base also fast-forwards through these paths.
        touched |= changed_paths(root, head, base)
    gui_rules = gui_policy_rules(root, tracklist(root, candidate), candidate)
    require_clean_shared_checkout(root, touched, gui_rules)
    if head != candidate:
        present = set()
        for name in added_paths(root, head, candidate):
            path = PurePosixPath(name)
            if os.path.lexists(root / path):
                present.add(name)
            present.update(str(parent) for parent in path.parents if
                           (root / parent).is_symlink() or (root / parent).is_file())
        if present:
            collisions = git(root, "--literal-pathspecs", "ls-files", "--others", "--ignored", "--exclude-standard",
                             "-z", "--", *sorted(present)).stdout.split("\0")
            if any(collisions):
                raise Refusal("candidate would overwrite ignored files: " + ", ".join(sorted(filter(None, collisions))))
    require_same_inputs(expected_inputs, guarded_input_manifest(root, candidate), "shared publication",
                        lf_only_inputs=lf_only_input_names(root, root, tracklist(root, candidate), candidate))
    require_clean_shared_index(root)
    require_clean_shared_checkout(root, touched, gui_rules)


def verify_rollback(candidate, target):
    """Protect local files before a hand lander resets to the fetched primary tip."""
    entry_hold = hold_identity(LOCK_DIR, require_held_lock(LOCK_DIR, "verify --rollback-check"))
    candidate = sha(candidate, "unpublished candidate")
    target = sha(target, "fetched rollback target")
    root = SHARED
    if git(root, "symbolic-ref", "--quiet", "HEAD", check=False).stdout.strip() != MAIN_REF:
        raise Refusal("shared checkout must be on main")
    if revision(root, "HEAD^{commit}") != candidate:
        raise Refusal(f"shared HEAD is not the rollback candidate {candidate}")
    if full_main(root) != target:
        raise Refusal(f"fetched origin/main is not the rollback target {target}")
    if is_ancestor(root, candidate, target):
        raise Refusal(f"candidate {candidate} is already in fetched origin/main")

    require_clean_shared_index(root)
    require_clean_shared_tracked(root)
    tracked = tracklist(root, candidate)
    collisions = set()
    for name in added_paths(root, candidate, target):
        path = PurePosixPath(name)
        for part in (*reversed(path.parents), path):
            try:
                mode = (root / part).lstat().st_mode
            except FileNotFoundError:
                break
            if part == path or not stat.S_ISDIR(mode):
                if str(part) not in tracked:
                    collisions.add(str(part))
                break
    if collisions:
        raise Refusal("rollback would overwrite local paths: " + ", ".join(sorted(collisions)))
    require_clean_shared_index(root)
    require_clean_shared_tracked(root)
    require_same_hold_at(LOCK_DIR, "verify --rollback-check", "the rollback is reported safe",
                         entry_hold)
    say(f"Verified rollback paths from {candidate} to {target}.")
    return 0


def push_targets(root: Path) -> list[tuple[list[str], str]]:
    """List each push URL once with the names of all remotes that use it.

    Git lists remote names alphabetically and resolves each remote's push URLs in order.
    Shared URLs need only one push and verification.
    """
    by_url: dict[str, list[str]] = {}
    for name in git(root, "remote").stdout.split():
        urls = git(root, "remote", "get-url", "--push", "--all", name).stdout.splitlines()
        for url in dict.fromkeys(urls):
            by_url.setdefault(url, []).append(name)
    return [(names, url) for url, names in by_url.items()]


def require_literal_push_target(root: Path, probe: str, url: str) -> None:
    """Check how Git will interpret an already resolved URL when passed as a destination."""
    if git(root, "remote", "get-url", "--", url, check=False).returncode == 0:
        raise Refusal(f"push target {url!r} also names a Git remote; use an unambiguous URL")
    fetch_url = git(root, "ls-remote", "--get-url", "--", url).stdout.splitlines()
    # Older Git does not clear configured URLs with empty overrides. A fresh remote
    # exposes the push rewrite for this URL without contacting the remote.
    rows = git(root, "-c", f"remote.{probe}.url={url}", "remote", "-v",
               env={**os.environ, "LC_ALL": "C"}).stdout.splitlines()
    prefix, suffix = f"{probe}\t", " (push)"
    push_urls = [row.removeprefix(prefix).removesuffix(suffix)
                 for row in rows if row.startswith(prefix) and row.endswith(suffix)]
    if push_urls != [url] or fetch_url != [url]:
        raise Refusal(f"Git would rewrite push target {url!r} when publishing by URL "
                      f"(push: {push_urls!r}, readback: {fetch_url!r}); check the URL rewrite rules")


def pushed_main(root: Path, url: str) -> Optional[str]:
    """The published main at one push target, read without updating any local ref; None when it has none."""
    for line in git(root, "ls-remote", "--refs", "--", url, MAIN_REF).stdout.splitlines():
        value, _, ref = line.partition("\t")
        if ref == MAIN_REF:
            return sha(value, f"main on {url}")
    return None


def update_publish_tracking_refs(root: Path, names: Collection[str], verified_urls: Collection[str],
                                 commit: str) -> None:
    """Advance tracking refs for verified fetch endpoints without overwriting concurrent updates."""
    for name in sorted(names):
        fetch = git(root, "remote", "get-url", "--", name, check=False)
        if fetch.returncode or fetch.stdout.rstrip("\n") not in verified_urls:
            say(f"fetch {name} before the next verify")
            continue
        ref = f"refs/remotes/{name}/main"
        previous = git(root, "rev-parse", "--verify", "--quiet", ref, check=False).stdout.strip()
        if previous == commit:
            continue
        if previous and not is_ancestor(root, previous, commit):
            raise Refusal(f"{ref} at {previous} cannot fast-forward to {commit}; inspect the tracking ref")
        git(root, "update-ref", "--no-deref", ref, commit, previous or "0" * len(commit))


def behind_publish_target(root: Path, url: str, tip: Optional[str], lease: str) -> Optional[str]:
    """Suggest a manual fast-forward only when the failed target is provably behind the lease."""
    try:
        if tip is None or tip == lease or not is_ancestor(root, tip, lease):
            return None
    except Refusal:
        # A tip whose commit is unknown locally cannot be classified as behind.
        return None
    repair = shlex.join(["git", "-C", str(root.resolve()), "push", "--no-follow-tags",
                         f"--force-with-lease={MAIN_REF}:{tip}",
                         "--", url, f"{lease}^{{commit}}:{MAIN_REF}"])
    return f"main at {tip} is behind publication lease {lease}. One-time catch-up:\n{repair}"


def publish_main(root: Path, lease: str, commit: str, *, receipt=None) -> int:
    """Push the landed SHA to every configured push target under the verify lease, and verify each.

    The hand-push workflow only verified origin's fetch URL. Read main at every push target
    before reporting publication complete.
    """
    held = require_held_lock(LOCK_DIR, "publish")
    for label, value in (("publication lease", lease), ("landed commit", commit)):
        sha(value, label)
        result = git(root, "--no-replace-objects", "cat-file", "-t", value, check=False)
        if result.returncode or result.stdout.strip() != "commit":
            raise Refusal(f"{label} is not a commit in {root}: {value!r}")
    expected_hold = require_lease_record(lease, commit)["identity"]
    require_lease_hold(LOCK_DIR, held, expected_hold, "publish")
    if not is_ancestor(root, lease, commit):
        raise Refusal(f"publication lease {lease} is not an ancestor of landed commit {commit}: rebase on "
                      "the pinned main and check again, so the push is a fast-forward")
    local_main = revision(root, MAIN_REF)
    if commit != local_main:
        raise Refusal(f"landed commit {commit} differs from {MAIN_REF} at {local_main} in {root}")
    targets = push_targets(root)
    if not targets:
        raise Refusal(f"no push targets are configured for {root}: add a remote before publishing")
    remote_names = {name for names, _ in targets for name in names}
    probe = "pm-land-push-probe"
    while probe in remote_names:
        probe += "-"
    for _, url in targets:
        require_literal_push_target(root, probe, url)
    if receipt is not None:
        verify_concepts_publication(root, lease, commit, receipt)
    destinations = [(f"remote {', '.join(names)} ({url})", url) for names, url in targets]
    say("Push targets:\n" + "\n".join(f"  {label}" for label, _ in destinations))
    push_errors: dict[str, str] = {}
    blocked: Optional[str] = None
    for label, url in destinations:
        try:
            require_same_hold_at(LOCK_DIR, "publish", f"main is pushed to {label}", expected_hold)
        except Refusal as refusal:
            blocked = str(refusal)
            break
        # The commit expression keeps a ref named after the object ID from shadowing it.
        result = git(root, "push", "--no-follow-tags", f"--force-with-lease={MAIN_REF}:{lease}",
                     "--", url, f"{commit}^{{commit}}:{MAIN_REF}", check=False)
        if result.returncode:
            push_errors[url] = (f"{label}: push exited {result.returncode}"
                                + (f": {result.stderr.strip()}" if result.stderr.strip() else ""))

    failures: list[str] = []
    if blocked:
        failures.append(blocked)
    warnings: list[str] = []
    verified: dict[str, str] = {}
    for label, url in destinations:
        push_error = push_errors.get(url)
        try:
            tip = pushed_main(root, url)
        except Refusal as exc:
            if push_error:
                failures.append(push_error)
            failures.append(f"{label}: could not verify main: {exc}")
            continue
        if tip == commit:
            verified[url] = f"Published {tip} to {label}: main verified"
            if push_error:
                warnings.append(f"Warning, main verified despite a push error: {push_error}")
            continue
        if push_error:
            failures.append(push_error)
        failures.append(f"{label}: main is {tip or 'missing'}; expected {commit}")
        if push_error and (repair := behind_publish_target(root, url, tip, lease)):
            failures.append(f"{label}: {repair}")
    if not failures:
        try:
            update_publish_tracking_refs(root, remote_names, verified, commit)
        except Refusal as exc:
            failures.append(f"could not update local tracking refs: {exc}")
    if failures:
        report = ["publishing the landed commit to every push target failed:", *failures, *warnings]
        if verified:
            retry = ["python3", "-B", str(Path(__file__).resolve()), "publish"]
            if Path(root).resolve() != Path(SHARED).resolve():
                retry.extend(["--repo", str(Path(root).resolve())])
            retry.extend(["--lease", lease, "--commit", commit])
            if receipt is not None:
                retry.extend(["--receipt", str(receipt)])
            report.extend(["Verified targets:", *verified.values(),
                           "the landed targets are published; fix the failing one and rerun publish "
                           "with the same arguments (landed targets report up to date):",
                           shlex.join(retry)])
        raise Refusal("\n".join(report))
    for warning in warnings:
        print(warning, file=sys.stderr)
    for line in verified.values():
        say(line)
    return 0


def on_main(shared: Path, commit: str, main: str) -> bool:
    return git(shared, "merge-base", "--is-ancestor", commit, main, check=False).returncode == 0


def is_ancestor(root, earlier, later):
    result = git(root, "merge-base", "--is-ancestor", earlier, later, check=False)
    if result.returncode not in (0, 1):
        raise Refusal(f"cannot compare Git commits {earlier} and {later}: {result.stderr.strip()}")
    return result.returncode == 0


def origin_refs(root, *refs):
    """Read the published tips without updating any local refs."""
    expected = set(refs)
    tips = {}
    for line in git(root, "ls-remote", "--refs", "origin", *sorted(expected)).stdout.splitlines():
        value, _, ref = line.partition("\t")
        if ref not in expected or ref in tips:
            raise Refusal(f"unexpected origin ref in listing: {line}")
        tips[ref] = sha(value, ref)
    if missing := expected - tips.keys():
        raise Refusal("origin did not publish: " + ", ".join(sorted(missing)))
    return tips


def worktree_path(folder):
    return Path.home() / "pm-worktrees" / f"landing-remote-{folder.name}"


def owner_file(worktree):
    git_dir = revision_metadata(worktree, "--git-dir")
    return git_dir / "pm-land-check-owner"


def proc_file(worktree):
    return revision_metadata(worktree, "--git-dir") / "pm-land-check-proc.json"


def long_job_state_root():
    if os.environ.get("LONG_JOB_HOME"):
        return Path(os.environ["LONG_JOB_HOME"]).expanduser()
    if os.environ.get("XDG_STATE_HOME"):
        return Path(os.environ["XDG_STATE_HOME"]) / "long-job"
    return Path.home() / ".local" / "state" / "long-job"


def read_proc_stat(pid):
    try:
        text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
        fields = text.rsplit(")", 1)[1].split()
        return {"state": fields[0], "ppid": int(fields[1]), "pgid": int(fields[2]),
                "sid": int(fields[3]), "start": fields[19]}
    except (OSError, IndexError, ValueError):
        return None


def proc_alive_as(pid, start):
    if type(pid) is not int or pid <= 0 or not isinstance(start, str) or not start.isdigit():
        return False
    info = read_proc_stat(pid)
    return info is not None and info["start"] == start and info["state"] not in ("Z", "X")


def current_cgroup():
    try:
        lines = Path("/proc/self/cgroup").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    fallback = ""
    for line in lines:
        parts = line.split(":", 2)
        if len(parts) != 3:
            continue
        if parts[0] == "0" and parts[1] == "":
            return parts[2]
        if parts[1] == "name=systemd" and not fallback:
            fallback = parts[2]
    return fallback


def enable_child_subreaper():
    if sys.platform != "linux":
        return False
    try:
        import ctypes
        libc = ctypes.CDLL("libc.so.6", use_errno=True)
        if libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) != 0:
            return False
        value = ctypes.c_int(0)
        if libc.prctl(PR_GET_CHILD_SUBREAPER, ctypes.byref(value), 0, 0, 0) != 0:
            return False
        return value.value == 1
    except (OSError, AttributeError):
        return False


def reap_children():
    reaped = 0
    while True:
        try:
            pid, _ = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            break
        if pid <= 0:
            break
        reaped += 1
    return reaped


def worker_live_children():
    task_dir = Path("/proc/self/task")
    if not task_dir.is_dir():
        return None, "cannot read /proc/self/task"
    my_pid = os.getpid()
    alive = []
    for _ in range(10):
        reaped = reap_children()
        child_pids = set()
        read_any = False
        try:
            task_entries = list(task_dir.iterdir())
        except OSError as exc:
            return None, f"cannot list /proc/self/task: {exc}"
        for entry in task_entries:
            children_path = entry / "children"
            try:
                text = children_path.read_text(encoding="utf-8")
            except FileNotFoundError:
                continue
            except OSError as exc:
                return None, f"cannot read {children_path}: {exc}"
            read_any = True
            for token in text.split():
                if token.isdigit():
                    child_pids.add(int(token))
        if not read_any:
            return None, "no readable /proc/self/task/*/children files"
        try:
            proc_entries = os.listdir("/proc")
        except OSError as exc:
            return None, f"cannot list /proc: {exc}"
        for name in proc_entries:
            if name.isdigit():
                info = read_proc_stat(int(name))
                if info is not None and info["ppid"] == my_pid and info["state"] not in ("Z", "X"):
                    child_pids.add(int(name))
        alive = []
        for pid in sorted(child_pids):
            info = read_proc_stat(pid)
            if info is None:
                continue
            if info["state"] in ("Z", "X"):
                reaped += reap_children()
                continue
            alive.append({"pid": pid, "start": info["start"]})
        if alive or reaped == 0:
            return alive, None
    return alive, None


def revision_metadata(root, option):
    return Path(git(root, "rev-parse", "--path-format=absolute", option).stdout.strip())


def receipt_witness(folder):
    # This belongs to the checking host's clone and survives disposal of the temporary checkout.
    return revision_metadata(CLONE, "--git-common-dir") / "pm-land-check-receipts" / f"{folder.name}.sha256"


def cleanup_receipt(folder):
    return folder / "cleanup-receipt.json"


def prepare_remote(folder, ref, head, tree, base, main=None, *, concepts_only=False):
    branch = ref.removeprefix("refs/heads/")
    if check_ref(branch) != ref:
        raise Refusal(f"invalid pinned topic ref: {ref}")
    sha(head, "target commit")
    sha(tree, "target tree")
    sha(base, "checked base")
    main = base if main is None else sha(main, "fetched origin/main")
    refs = tuple(dict.fromkeys((MAIN_REF, ref)))
    git(CLONE, "fetch", "--no-tags", "--no-write-fetch-head", "--refmap=", "origin", *refs)
    tips = origin_refs(CLONE, *refs)
    if tips[ref] != head:
        raise Refusal(f"published topic {ref} moved before remote checkout: {head} -> {tips[ref]}")
    if tips[MAIN_REF] != main:
        raise Refusal(f"origin/main moved before remote checkout: {main} -> {tips[MAIN_REF]}")
    if not is_ancestor(CLONE, base, main):
        raise Refusal(f"checked base {base} is not on origin/main {main}")
    git(CLONE, "merge-base", "--is-ancestor", base, head)
    if concepts_only:
        require_concepts_diff(CLONE, main, head)
    root = worktree_path(folder)
    root.parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(root):
        raise Refusal(f"remote worktree path is already in use: {root}")
    git(CLONE, "worktree", "add", "--detach", str(root), head)
    owner_file(root).write_text(folder.name + "\n", encoding="ascii")
    require_clean_full(root, head, tree)
    manifest = copy_inputs(SHARED, root)
    require_clean_full(root, head, tree)
    return root, manifest


def concepts_exit(shard, lint):
    if shard not in (0, 1) or lint not in (0, 1):
        return 3
    return 2 if shard or lint else 0


def run_concepts_check(folder, root, head, main, shard, shard_seconds):
    lint, lint_seconds = capture(PATH_LINT, root, folder / "path-refs.json", folder / "path-refs.stderr")
    path = folder / "concepts-check.json"
    code = concepts_exit(shard, lint)
    write_json(path, {"schema_id": CONCEPTS_REPORT_SCHEMA, "commit": head, "base": main,
                      "shard_exit_code": shard, "path_ref_exit_code": lint, "exit_code": code,
                      "path_ref_report_sha256": file_hash(folder / "path-refs.json")})
    return {"argv": list(PATH_LINT), "exit_code": code, "report": str(path), "report_sha256": file_hash(path),
            "check_seconds": round(shard_seconds + lint_seconds, 2)}


def validate_concepts_report(folder, result, head, main, shard):
    path = folder / "concepts-check.json"
    if result.get("report") != str(path):
        raise Refusal(f"Concepts-only report path changed: {path}")
    report = json.loads(receipt_report(result, "Concepts-only receipt"))
    if not isinstance(report, dict):
        raise Refusal(f"Concepts-only report is not a JSON object: {path}")
    lint = report.get("path_ref_exit_code")
    if type(lint) is not int:
        raise Refusal(f"Concepts-only report has no path-reference lint exit: {path}")
    code = concepts_exit(shard, lint)
    for key, expected in {"schema_id": CONCEPTS_REPORT_SCHEMA, "commit": head, "base": main,
                          "shard_exit_code": shard, "exit_code": code,
                          "path_ref_report_sha256": file_hash(folder / "path-refs.json")}.items():
        if report.get(key) != expected:
            raise Refusal(f"Concepts-only report {key} disagrees with the receipt or lint output: {path}")
    if type(result.get("exit_code")) is not int or result["exit_code"] != code:
        raise Refusal("Concepts-only receipt exit disagrees with the shard check and path-reference lint")


def light_only(record):
    return record.get("kind") == CONCEPTS_ONLY and "concepts_comparison" not in record


def remote_check(folder, host, ref, head, tree, base, main=None, rows=False, *,
                 concepts_only=False, compare_full=False, drift_standing=False):
    subreaper = enable_child_subreaper()
    main = base if main is None else main
    root, inputs = prepare_remote(folder, ref, head, tree, base, main, concepts_only=concepts_only)
    my_stat = read_proc_stat(os.getpid())
    proc_meta = {
        "folder": folder.name,
        "worktree": os.path.realpath(root),
        "worker_pid": os.getpid(),
        "worker_start": my_stat["start"] if my_stat else None,
        "pgid": os.getpgid(0),
        "sid": os.getsid(0),
        "uid": os.getuid(),
        "cgroup": current_cgroup(),
        "long_job_dir": os.environ.get("LONG_JOB_DIR"),
        "long_job_attempt": os.environ.get("LONG_JOB_ATTEMPT"),
        "subreaper": subreaper,
        "descendants_proven_ended": False,
        "surviving_descendants": [],
    }
    write_json(proc_file(root), proc_meta)
    previous_run_id = os.environ.get("PM_LAND_RUN_ID")
    os.environ["PM_LAND_RUN_ID"] = folder.name
    started = now()
    row_report, row_digest = None, None
    mode_fields = {}
    try:
        shard, shard_seconds = capture(SHARD, root, folder / "shards.json", folder / "shards.stderr")
        if concepts_only:
            mode_fields = {"kind": CONCEPTS_ONLY, "concepts_base": main}
            concepts = run_concepts_check(folder, root, head, main, shard, shard_seconds)
            if compare_full:
                mode_fields["concepts_comparison"] = concepts
        if concepts_only and not compare_full:
            result = concepts
        else:
            report = folder / "landing-check.json"
            args = [*CHECK, "--base", base, "--subcheck-timeout-seconds", str(TIMEOUT), "--json",
                    "--readiness-audit-root", str(root / READINESS),
                    "--keep-check-reports", str(folder / "subchecks")]
            if rows:
                args += ["--row-report", str(folder / "rows.json")]
            code, seconds = capture(args, root, report, folder / "landing-check.stderr")
            result = {"argv": args, "exit_code": code, "report": str(report), "report_sha256": file_hash(report),
                      "check_seconds": seconds}
            if rows and code in (0, 1):
                row_report = folder / "rows.json"
                if not row_report.is_file():
                    raise Refusal(f"the landing check was asked for a row report and wrote none: {row_report}")
                row_digest = file_hash(row_report)
                if not read_row_report(row_report):
                    raise Refusal(f"the landing check's row report is not the schema a batch reads: {row_report}")
    finally:
        if previous_run_id is None:
            os.environ.pop("PM_LAND_RUN_ID", None)
        else:
            os.environ["PM_LAND_RUN_ID"] = previous_run_id
    ended = now()
    require_clean_full(root, head, tree)
    require_same_inputs(inputs, guarded_input_manifest(root, head), "remote checkout after the check",
                        lf_only_inputs=lf_only_input_names(root, root, tracklist(root, head), head))
    require_clean_full(root, head, tree)

    path = folder / "record.json"
    record = {"schema": 2, "host": host, "machine": socket.gethostname(), "topic": ref,
              "head": head, "tree": tree, "base": base, "worktree": str(root),
              "full": True, "clean": True, "drift_standing": bool(drift_standing),
              "job": job_name(folder), **result, **mode_fields, "export_reports": bound_export_reports(folder),
              "started_utc": started, "ended_utc": ended,
              "cleanup_receipt": str(cleanup_receipt(folder)),
              "row_report": str(row_report) if row_report else None, "row_report_sha256": row_digest,
              "shard_exit_code": shard, "shard_seconds": shard_seconds, "ignored_inputs": inputs}
    verify_record(folder, record, host, ref, head, tree, base)
    write_json(path, record)
    witness = receipt_witness(folder)
    witness.parent.mkdir(mode=0o700, exist_ok=True)
    with witness.open("x", encoding="ascii") as stream:
        stream.write(file_hash(path) + "\n")

    alive, check_err = worker_live_children()
    proc_meta["surviving_descendants"] = alive or []
    if check_err:
        proc_meta["descendant_check_error"] = check_err
    proc_meta["descendants_proven_ended"] = bool(subreaper and check_err is None and alive == [])
    write_json(proc_file(root), proc_meta)


def bound_export_reports(folder):
    exports = Path(folder) / "subchecks" / "exports"
    if not exports.is_dir():
        return []
    try:
        report = json.loads((Path(folder) / "landing-check.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    rows = ((report.get("exports") or {}).get("subchecks") or []) if isinstance(report, dict) else []
    commands = {row.get("command") for row in rows
                if isinstance(row, dict) and row.get("keyed") is True and isinstance(row.get("command"), str)}
    bound = []
    for path in sorted(exports.glob("*.json")):
        if path.is_symlink():
            continue
        stem = path.stem
        matched = any(
            stem == command or (stem.startswith(command + "-") and re.fullmatch(r"[0-9a-f]{8}", stem[len(command) + 1:]))
            for command in commands
        )
        if not matched:
            continue
        try:
            doc = json.loads(path.read_bytes())
        except (OSError, ValueError):
            continue
        if (not isinstance(doc, dict) or doc.get("timed_out") is True or doc.get("error") is not None
                or not isinstance((doc.get("report") or {}).get("failures"), list)):
            continue
        bound.append({"path": str(path), "sha256": file_hash(path)})
    return bound


EXPORT_SUBDIRS = ("subchecks", "exports")


def contained_export_bytes(path: str, receipt_folder: Path, label: str) -> bytes:
    folder = Path(receipt_folder)
    expected_dir = folder.joinpath(*EXPORT_SUBDIRS)
    export_path = Path(path)
    if export_path.parent != expected_dir or export_path.suffix != ".json" or export_path.name in ("", ".", ".."):
        raise Refusal(f"the {label}'s bound export {path} is outside {expected_dir}")
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    directory = getattr(os, "O_DIRECTORY", 0)
    opened: list[int] = []
    try:
        try:
            opened.append(os.open(folder, os.O_RDONLY | directory))
        except OSError as exc:
            raise Refusal(f"cannot open the {label}'s receipt folder {folder}: {exc}") from exc
        current = folder
        for part in (*EXPORT_SUBDIRS, export_path.name):
            current = current / part
            try:
                info = os.stat(part, dir_fd=opened[-1], follow_symlinks=False)
            except OSError as exc:
                raise Refusal(f"cannot read the {label}'s bound export {path}: {exc}") from exc
            if stat.S_ISLNK(info.st_mode):
                raise Refusal(f"the {label}'s bound export {path} is reached through a symlink at {current}")
            last = part == export_path.name and current == export_path
            try:
                opened.append(os.open(part, os.O_RDONLY | nofollow | (0 if last else directory), dir_fd=opened[-1]))
            except OSError as exc:
                raise Refusal(f"cannot read the {label}'s bound export {path} without following a link: {exc}") from exc
        if not stat.S_ISREG(os.fstat(opened[-1]).st_mode):
            raise Refusal(f"the {label}'s bound export {path} is not a regular file")
        try:
            resolved = export_path.resolve(strict=True)
            resolved_folder = folder.resolve(strict=True)
        except OSError as exc:
            raise Refusal(f"cannot resolve the {label}'s bound export {path}: {exc}") from exc
        if resolved_folder not in resolved.parents:
            raise Refusal(f"the {label}'s bound export {path} resolves to {resolved}, outside its receipt folder "
                          f"{resolved_folder}")
        chunks = []
        while True:
            chunk = os.read(opened[-1], 1 << 20)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        for descriptor in reversed(opened):
            os.close(descriptor)


def receipt_exports(record: dict[str, Any], label: str, receipt_folder: Path) -> list[dict[str, Any]]:
    entries = record.get("export_reports")
    if entries is None:
        return []
    if not isinstance(entries, list):
        raise Refusal(f"the {label} export bindings are not a list")
    bound = []
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not isinstance(entry.get("sha256"), str):
            raise Refusal(f"the {label} has a malformed export binding")
        path = entry["path"]
        if path in seen:
            raise Refusal(f"the {label} binds export {path} twice")
        seen.add(path)
        raw = contained_export_bytes(path, receipt_folder, label)
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise Refusal(f"the {label}'s bound export {path} no longer matches the SHA-256 its receipt records")
        try:
            document = json.loads(raw)
        except ValueError as exc:
            raise Refusal(f"the {label}'s bound export {path} is not JSON: {exc}") from exc
        if not isinstance(document, dict):
            raise Refusal(f"the {label}'s bound export {path} is not a JSON object")
        bound.append({"path": path, "sha256": entry["sha256"], "document": document})
    return bound


def verify_record(folder, record, host, ref, head, tree, base):
    if not isinstance(record, dict):
        raise Refusal("receipt is not a JSON object")
    for key, expected in {"schema": 2, "host": host, "machine": MACHINES[host], "topic": ref,
                          "head": head, "tree": tree, "base": base, "job": job_name(folder)}.items():
        if record.get(key) != expected:
            raise Refusal(f"receipt {key} is {record.get(key)!r}; expected {expected!r}")
    for key, label in (("head", "commit"), ("tree", "tree"), ("base", "checked base")):
        sha(record.get(key), label)
    if record.get("full") is not True or record.get("clean") is not True:
        raise Refusal("receipt does not attest to a clean full remote worktree")
    if type(record.get("shard_exit_code")) is not int:
        raise Refusal("receipt has no recorded shard check exit")
    if not isinstance(record.get("ignored_inputs"), dict):
        raise Refusal("receipt has no ignored input inventory")
    if "drift_standing" in record and type(record.get("drift_standing")) is not bool:
        raise Refusal("receipt drift_standing is not a boolean")
    kind = record.get("kind")
    if kind not in (None, CONCEPTS_ONLY):
        raise Refusal(f"unknown landing receipt kind: {kind!r}")
    if kind == CONCEPTS_ONLY:
        main = sha(record.get("concepts_base"), "Concepts-only base")
        result = record if light_only(record) else record["concepts_comparison"]
        if not isinstance(result, dict):
            raise Refusal("Concepts-only comparison is not a JSON object")
        validate_concepts_report(folder, result, head, main, record["shard_exit_code"])
    if not light_only(record):
        report = folder / "landing-check.json"
        if record.get("report") != str(report) or file_hash(report) != record.get("report_sha256"):
            raise Refusal(f"landing check report path or SHA-256 changed: {report}")
        validate_check_report(report, head, base, record.get("exit_code"))
    recorded_rows = record.get("row_report")
    if recorded_rows is not None:
        rows = folder / "rows.json"
        if recorded_rows != str(rows) or not rows.is_file() or file_hash(rows) != record.get("row_report_sha256"):
            raise Refusal(f"landing check row report path or SHA-256 changed: {recorded_rows}")
    start = datetime.fromisoformat(record["started_utc"])
    end = datetime.fromisoformat(record["ended_utc"])
    if start.utcoffset() is None or end.utcoffset() is None or end < start:
        raise Refusal("receipt check times are missing their offset or out of order")


def require_owned_worktree(root, folder):
    if root.is_symlink() or not root.is_dir() or owner_file(root).read_text(encoding="ascii").strip() != folder.name:
        raise Refusal(f"cannot establish ownership of remote worktree: {root}")


def remote_verify(folder, digest):
    """Check the host's independent witness and inspect a worktree that still exists."""
    raw = (folder / "record.json").read_bytes()
    if digest != hashlib.sha256(raw).hexdigest() or digest != receipt_witness(folder).read_text().strip():
        raise Refusal(f"remote receipt SHA-256 changed or its witness disagrees: {folder / 'record.json'}")
    record = json.loads(raw)
    root = worktree_path(folder)
    if record.get("worktree") != str(root):
        raise Refusal(f"receipt identifies a different remote worktree: {record.get('worktree')}")
    if os.path.lexists(root):
        require_owned_worktree(root, folder)
        require_clean_full(root, record["head"], record["tree"])
        require_same_inputs(record["ignored_inputs"], guarded_input_manifest(root, record["head"]), "remote checkout",
                            lf_only_inputs=lf_only_input_names(root, root, tracklist(root, record["head"]), record["head"]))
        require_clean_full(root, record["head"], record["tree"])


def preserve_remote_copy(folder, host, state, reason=None):
    root = worktree_path(folder)
    name = job_name(folder)
    notice = f"preserved remote copy: {host}:{root} (job {name}, state {state})"
    remote_command = shlex.join(["git", "-C", str(CLONE), "worktree", "remove", "--force", str(root)])
    removal = shlex.join(["ssh", HOSTS[host], remote_command])
    path = cleanup_receipt(folder)
    say(notice)
    if reason:
        say(f"Reason: {reason}")
    say(f"Remove by hand once nothing uses it: {removal}")
    payload = {"host": host, "worktree": str(root), "job": name, "state": state,
               "preserved_remote_copy": notice, "remove_by_hand": removal}
    if reason:
        payload["reason"] = reason
    try:
        # A job can fail before producing a checker receipt. Keep this separate from its witnessed bytes.
        write_json(path, payload)
    except OSError as exc:
        say(f"Could not write cleanup receipt {path}: {exc}")
    else:
        say(f"Cleanup receipt: {path}")


def remote_job_status(name):
    result = command(["long-job", "status", name, "--json"], check=False)
    if result.returncode:
        return {}
    try:
        info = json.loads(result.stdout)
    except ValueError:
        return {}
    if (not isinstance(info, list) or len(info) != 1 or not isinstance(info[0], dict)
            or info[0].get("name") != name):
        return {}
    return info[0]


def cgroup_procs_in(cgroup_path):
    if not isinstance(cgroup_path, str) or not cgroup_path.startswith("/"):
        return None, f"invalid cgroup path: {cgroup_path!r}"
    posix = PurePosixPath(cgroup_path)
    if ".." in posix.parts or cgroup_path == "/":
        return None, f"unsafe cgroup path: {cgroup_path!r}"
    base = CGROUP_FS_ROOT / cgroup_path.lstrip("/")
    if not base.exists() and not (CGROUP_FS_ROOT / "cgroup.controllers").exists():
        legacy = CGROUP_FS_ROOT / "systemd" / cgroup_path.lstrip("/")
        if legacy.exists():
            base = legacy
    if not base.exists():
        return [], None
    pids = set()
    try:
        for dirpath, _, filenames in os.walk(base):
            if "cgroup.procs" not in filenames:
                continue
            procs_path = Path(dirpath) / "cgroup.procs"
            try:
                content = procs_path.read_text(encoding="utf-8")
            except FileNotFoundError:
                continue
            except OSError as exc:
                return None, f"cannot read {procs_path}: {exc}"
            for line in content.splitlines():
                token = line.strip()
                if token.isdigit():
                    pids.add(int(token))
    except FileNotFoundError:
        return [], None
    except OSError as exc:
        return None, f"cannot walk cgroup {base}: {exc}"
    return sorted(pids), None


def systemd_unit_ended(unit, recorded_cgroup=""):
    if not isinstance(unit, str) or not unit or unit.startswith("-"):
        return False, False, "unverified-processes", "missing systemd unit name"
    result = command(["systemctl", "--user", "show", unit,
                      "-p", "LoadState", "-p", "ActiveState", "-p", "SubState", "-p", "ControlGroup"],
                     check=False)
    if result.returncode != 0:
        return False, False, "unverified-processes", f"systemctl show {unit} exited {result.returncode}"
    props = {}
    for line in result.stdout.splitlines():
        key, sep, value = line.partition("=")
        if sep:
            props[key.strip()] = value.strip()
    load = props.get("LoadState")
    active = props.get("ActiveState")
    sub = props.get("SubState")
    cg = props.get("ControlGroup", "")
    if not load or not active or not sub:
        return False, False, "unverified-processes", f"incomplete systemctl output for {unit}"
    if active in ALIVE_SYSTEMD_STATES:
        return False, True, "active-processes", f"systemd unit {unit} is {active}/{sub}"
    if active != "inactive" or sub != "dead":
        return False, False, "unverified-processes", f"systemd unit {unit} ended in {active}/{sub}"
    cgroups_to_check = []
    if cg:
        cgroups_to_check.append(cg)
    if (recorded_cgroup and recorded_cgroup not in cgroups_to_check
            and (recorded_cgroup.endswith(f"/{unit}.service") or recorded_cgroup.endswith(f"/{unit}"))):
        cgroups_to_check.append(recorded_cgroup)
    for cg_path in cgroups_to_check:
        pids, err = cgroup_procs_in(cg_path)
        if err:
            return False, False, "unverified-processes", err
        if pids:
            return False, True, "active-processes", f"systemd cgroup {cg_path} still has live pids: {pids}"
    if load in ("not-found", "loaded"):
        return True, False, None, None
    return False, False, "unverified-processes", f"unexpected systemd LoadState={load} for {unit}"


def self_ancestor_pids():
    ancestors = {os.getpid()}
    pid = os.getpid()
    for _ in range(64):
        info = read_proc_stat(pid)
        if info is None or info["ppid"] <= 1 or info["ppid"] in ancestors:
            break
        pid = info["ppid"]
        ancestors.add(pid)
    return ancestors


def path_within_worktree(target, real_root):
    cleaned = target[:-10] if target.endswith(" (deleted)") else target
    return cleaned == real_root or cleaned.startswith(real_root + "/")


def spawned_by_root_daemon(ppid):
    if ppid <= 1:
        return False
    try:
        return os.stat(f"/proc/{ppid}").st_uid == 0
    except OSError:
        return False


def setsid_job_ended(folder, root, job):
    if not os.path.isdir("/proc/self"):
        return False, False, "unverified-processes", "cannot inspect /proc on this host"
    meta_path = proc_file(root)
    try:
        meta = read_json(meta_path)
    except (OSError, ValueError):
        return False, False, "unverified-processes", f"missing or unreadable worker process metadata: {meta_path}"
    real_root = os.path.realpath(root)
    if (not isinstance(meta, dict) or meta.get("folder") != folder.name
            or meta.get("worktree") != real_root):
        return False, False, "unverified-processes", "worker process metadata does not match this run"
    if meta.get("subreaper") is not True or meta.get("descendants_proven_ended") is not True:
        surviving = meta.get("surviving_descendants") or []
        state = "active-processes" if surviving else "unverified-processes"
        return False, False, state, (f"setsid worker did not prove all descendants ended "
                                     f"(subreaper={meta.get('subreaper')}, surviving={surviving})")
    if meta.get("surviving_descendants"):
        return False, False, "active-processes", f"descendants survived worker exit: {meta['surviving_descendants']}"

    name = job_name(folder)
    lj_dir_raw = meta.get("long_job_dir")
    job_dir_path = Path(lj_dir_raw) if isinstance(lj_dir_raw, str) and lj_dir_raw else long_job_state_root() / "jobs" / name
    if job_dir_path.name != name:
        return False, False, "unverified-processes", f"unexpected long-job directory: {job_dir_path}"
    try:
        job_json = read_json(job_dir_path / "job.json")
        run_json = read_json(job_dir_path / "run.json")
    except (OSError, ValueError) as exc:
        return False, False, "unverified-processes", f"cannot read long-job metadata in {job_dir_path}: {exc}"
    attempt = job.get("attempt")
    if (not isinstance(job_json, dict) or not isinstance(run_json, dict)
            or job_json.get("via") != "setsid"
            or job_json.get("attempt") != attempt or run_json.get("attempt") != attempt):
        return False, False, "unverified-processes", "long-job setsid metadata does not match the finished attempt"

    runner_pid = run_json.get("runner_pid") or job_json.get("runner_pid")
    runner_start = run_json.get("runner_start") or job_json.get("runner_start")
    pgid = run_json.get("pgid") or runner_pid
    worker_pid = meta.get("worker_pid")
    worker_start = meta.get("worker_start")
    worker_pgid = meta.get("pgid")
    worker_sid = meta.get("sid")
    if (type(runner_pid) is not int or runner_pid <= 0
            or not isinstance(runner_start, str) or not runner_start.isdigit()
            or type(pgid) is not int or pgid <= 0
            or type(worker_pid) is not int or worker_pid <= 0
            or not isinstance(worker_start, str) or not worker_start.isdigit()):
        return False, False, "unverified-processes", "incomplete setsid runner or worker identity"

    if proc_alive_as(worker_pid, worker_start):
        return False, True, "active-processes", f"worker pid {worker_pid} is still alive"
    if proc_alive_as(runner_pid, runner_start):
        return False, True, "active-processes", f"long-job runner pid {runner_pid} is still alive"

    min_start = min(int(runner_start), int(worker_start))
    my_uid = os.getuid()
    ancestors = self_ancestor_pids()
    target_pgids = {p for p in (pgid, worker_pgid) if type(p) is int and p > 0}
    target_sids = {s for s in (runner_pid, worker_sid) if type(s) is int and s > 0}
    job_dir_token = f"LONG_JOB_DIR={job_dir_path}".encode()
    attempt_token = f"LONG_JOB_ATTEMPT={attempt}".encode()
    run_id_token = f"PM_LAND_RUN_ID={folder.name}".encode()

    try:
        proc_entries = os.listdir("/proc")
    except OSError as exc:
        return False, False, "unverified-processes", f"cannot list /proc: {exc}"
    for entry in proc_entries:
        if not entry.isdigit():
            continue
        pid = int(entry)
        if pid in ancestors:
            continue
        info = read_proc_stat(pid)
        if info is None or info["state"] in ("Z", "X"):
            continue
        if not info["start"].isdigit():
            continue
        start_val = int(info["start"])
        if info["pgid"] in target_pgids or info["sid"] in target_sids:
            if start_val >= min_start and pid not in target_pgids and pid not in target_sids:
                return False, True, "active-processes", f"pid {pid} is still in job process group/session"
        try:
            pstat = os.stat(f"/proc/{pid}")
        except FileNotFoundError:
            continue
        except OSError as exc:
            return False, False, "unverified-processes", f"cannot stat /proc/{pid}: {exc}"
        if pstat.st_uid != my_uid or start_val < min_start:
            continue
        try:
            env_vars = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError as exc:
            if spawned_by_root_daemon(info["ppid"]):
                continue
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/environ: {exc}"
        except OSError as exc:
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/environ: {exc}"
        if (job_dir_token in env_vars and attempt_token in env_vars) or run_id_token in env_vars:
            return False, False, "active-processes", f"pid {pid} still carries job environment"
        try:
            cwd_target = os.readlink(f"/proc/{pid}/cwd")
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError as exc:
            if spawned_by_root_daemon(info["ppid"]):
                continue
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/cwd: {exc}"
        except OSError as exc:
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/cwd: {exc}"
        if path_within_worktree(cwd_target, real_root):
            return False, False, "active-processes", f"pid {pid} still has cwd inside worktree: {cwd_target}"
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError as exc:
            if spawned_by_root_daemon(info["ppid"]):
                continue
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/fd: {exc}"
        except OSError as exc:
            return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/fd: {exc}"
        for fd in fds:
            try:
                fd_target = os.readlink(f"/proc/{pid}/fd/{fd}")
            except (FileNotFoundError, ProcessLookupError):
                continue
            except PermissionError as exc:
                if spawned_by_root_daemon(info["ppid"]):
                    continue
                return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/fd/{fd}: {exc}"
            except OSError as exc:
                return False, False, "unverified-processes", f"cannot inspect /proc/{pid}/fd/{fd}: {exc}"
            if path_within_worktree(fd_target, real_root):
                return False, False, "active-processes", f"pid {pid} still holds open fd in worktree: {fd_target}"
    return True, False, None, None


def remote_job_processes_ended(folder, root, job):
    via = job.get("via")
    if via not in ("systemd", "setsid"):
        return False, "unverified-processes", f"unknown long-job isolation mode: {via!r}"
    recorded_cgroup = ""
    if via == "systemd":
        try:
            meta = read_json(proc_file(root))
            if isinstance(meta, dict) and isinstance(meta.get("cgroup"), str):
                recorded_cgroup = meta["cgroup"]
        except (OSError, ValueError):
            recorded_cgroup = ""
    deadline = time.monotonic() + max(0.0, CLEANUP_DRAIN_SECONDS)
    while True:
        if via == "systemd":
            ended, retryable, state, reason = systemd_unit_ended(job.get("unit"), recorded_cgroup)
        else:
            ended, retryable, state, reason = setsid_job_ended(folder, root, job)
        if ended:
            return True, None, None
        if not retryable or time.monotonic() >= deadline:
            return False, state or "unverified-processes", reason
        time.sleep(CLEANUP_DRAIN_POLL)


def check_receipt_allows_cleanup(folder, root):
    record_path = folder / "record.json"
    if record_path.is_symlink() or not record_path.is_file():
        return False, "missing-receipt", f"checker receipt is missing: {record_path}"
    try:
        record = read_json(record_path)
    except (OSError, ValueError) as exc:
        return False, "missing-receipt", f"cannot read checker receipt {record_path}: {exc}"
    if not isinstance(record, dict):
        return False, "missing-receipt", f"checker receipt is not a JSON object: {record_path}"
    if record.get("job") != job_name(folder) or record.get("worktree") != str(root):
        return False, "failed", "checker receipt does not match this job or worktree"
    exit_code = record.get("exit_code")
    if type(exit_code) is not int or exit_code not in (0, 1, 2):
        state = f"checker-exit-{exit_code}" if type(exit_code) is int else "failed"
        return False, state, f"landing check did not complete normally (exit_code={exit_code!r})"
    shard_exit = record.get("shard_exit_code")
    if type(shard_exit) is not int or shard_exit < 0:
        return False, "failed", f"shard check did not complete normally (shard_exit_code={shard_exit!r})"
    return True, None, None


def remote_cleanup(folder, host):
    root = worktree_path(folder)
    if not os.path.lexists(root):
        return
    job = remote_job_status(job_name(folder))
    state, code = job.get("state"), job.get("code")
    if state != "done" or type(code) is not int or code != 0 or not job.get("ended") or job.get("signal"):
        preserve_remote_copy(folder, host, state if isinstance(state, str) and state else "unknown")
        return
    ok, fail_state, fail_reason = check_receipt_allows_cleanup(folder, root)
    if not ok:
        preserve_remote_copy(folder, host, fail_state, fail_reason)
        return
    require_owned_worktree(root, folder)
    ended, proc_state, proc_reason = remote_job_processes_ended(folder, root, job)
    if not ended:
        preserve_remote_copy(folder, host, proc_state, proc_reason)
        return
    if git(root, "symbolic-ref", "--quiet", "HEAD", check=False).returncode != 1:
        raise Refusal(f"preserving {root}: could not establish that the temporary worktree is detached")
    git(CLONE, "worktree", "remove", "--force", str(root))
    say(f"Removed temporary remote worktree {root}")


def job_name(folder):
    return "pm-check-" + hashlib.sha256(os.fsencode(folder.name)).hexdigest()[:20]


def helper(folder, host, mode, *args):
    # The copied worker has its own protocol. The installed CLI exposes check and verify only.
    return ["python3", "-B", str(folder / "worker.py"), mode, host, *args]


def transport_failure(folder, host):
    fallback = next(other for other in HOSTS if other != host)
    preserve_remote_copy(folder, host, "unknown")
    write_json(folder / "transport-failure.json",
               {"host": host, "job": job_name(folder), "failed_utc": now(), "fallback_host": fallback})
    return TransportFailure(f"Lost SSH to {host}. "
                            f"Evidence: {folder}. Check the job on reconnect or retry with --on {fallback}.")


def start_remote_job(folder, host, ref, head, tree, base, main=None, rows=False, *,
                     concepts_only=False, compare_full=False, drift_standing=False):
    name = job_name(folder)
    tail = [base if main is None else main] + (["rows"] if rows else [])
    if concepts_only:
        tail.append("--concepts-only")
    if compare_full:
        tail.append("--compare-full")
    if drift_standing:
        tail.append("--drift-standing")
    launch = ssh(host, "long-job", "start", name, "--log", folder / "check.log", "--",
                 *helper(folder, host, "check", ref, head, tree, base, *tail),
                 capture_output=False, check=False)
    failures = int(launch.returncode == 255)
    if failures:
        say(f"SSH disconnected while starting {name}. Checking the same job on reconnect.")
    elif launch.returncode:
        raise Refusal(f"could not start {host} long-job {name} (exit {launch.returncode})")
    say(f"Waiting for {host} long-job {name}. Evidence: {folder}")
    while True:
        wait = ssh(host, "long-job", "wait", name, "--timeout", "1500",
                   capture_output=False, check=False)
        if wait.returncode == 255:
            failures += 1
            if failures >= SSH_FAILURE_LIMIT:
                raise transport_failure(folder, host)
            time.sleep(15)
            continue
        failures = 0
        if wait.returncode == 124:
            continue
        if wait.returncode:
            raise Refusal(f"remote job {name} failed or could not be located. See {folder / 'check.log'}")
        return


def cleanup_after_check(folder, host):
    try:
        result = ssh(host, *helper(folder, host, "cleanup"), check=False)
        if result.returncode:
            raise Refusal(result.stderr.strip() or f"cleanup exited {result.returncode}")
    except (Refusal, OSError) as exc:
        say(f"Could not confirm remote cleanup: {exc}")
        preserve_remote_copy(folder, host, "unknown")
    else:
        if result.stdout:
            say(result.stdout.strip())


# ----------------------------------------------------------------------------------- host locks
# The lock is <state>/pm-land/landing-check.lock on the check host's local disk, held with flock(LOCK_EX) by
# the remote worker from before its checkout until it exits. flock, not lockf: a POSIX lockf lock is dropped
# when the process closes any other descriptor of the file. The lock file is never removed, so every job locks
# the same inode. landing-check.holder.json beside it says which check holds it, for the waiting message only;
# nothing is decided from it. Taking the lock is the job's first step, so starting two jobs at once is safe:
# the one that does not get the lock writes host-busy.json into its run folder and ends without checking.

def lease_clock():
    return time.monotonic()


def lease_sleep(seconds):
    time.sleep(seconds)


def host_lock_dir():
    override = os.environ.get(HOST_LOCK_DIR_ENV)
    if override:
        return Path(override)
    state = os.environ.get("XDG_STATE_HOME")
    return (Path(state) if state else Path.home() / ".local" / "state") / "pm-land"


def try_lock(descriptor):
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def read_lock_holder(directory):
    try:
        holder = read_json(directory / HOST_LOCK_HOLDER)
    except (OSError, ValueError):
        return None
    return holder if isinstance(holder, dict) else None


def host_lock_state(directory=None):
    """{"free": bool, "holder": the display record or None}, read on the check host. A free lock is taken and
    dropped again at once."""
    directory = directory or host_lock_dir()
    directory.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(directory / HOST_LOCK_NAME, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o666)
    try:
        free = try_lock(descriptor)
    finally:
        os.close(descriptor)
    return {"free": free, "holder": None if free else read_lock_holder(directory)}


class HostLock:
    """The lock the remote worker holds for the life of its process."""

    def __init__(self, directory, descriptor):
        self.directory = directory
        self.descriptor = descriptor

    def release(self):
        if self.descriptor is None:
            return
        try:
            (self.directory / HOST_LOCK_HOLDER).unlink()
        except OSError:
            pass
        os.close(self.descriptor)  # closing the only descriptor drops the flock
        self.descriptor = None


def write_host_refusal(folder, host, message):
    write_json(folder / HOST_REFUSAL_FILE, {"schema": "pm.land.host_refusal.v1", "host": host,
                                            "found_utc": iso(), "message": message})


def hold_host_lock(folder, host, ref, head):
    """Take the host's lock for this job, or write host-busy.json into the run folder and return None."""
    branch = ref.removeprefix("refs/heads/")
    directory = host_lock_dir()
    directory.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(directory / HOST_LOCK_NAME, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o666)
    deadline = time.monotonic() + HOST_LOCK_TRY_SECONDS
    while not try_lock(descriptor):
        if time.monotonic() >= deadline:
            os.close(descriptor)
            write_json(folder / HOST_BUSY_FILE, {"schema": HOST_LOCK_SCHEMA, "host": host, "found_utc": iso(),
                                                 "holder": read_lock_holder(directory)})
            return None
        time.sleep(HOST_LOCK_TRY_POLL)
    try:
        lander = read_json(folder / LANDER_FILE)
    except (OSError, ValueError):
        lander = {}
    worker_lander = lander.get("lander") if isinstance(lander, dict) else None
    try:
        host_check_admission(branch, host, worker_lander)
    except Refusal as exc:
        os.close(descriptor)
        write_host_refusal(folder, host, str(exc))
        return None
    holder = {"schema": HOST_LOCK_SCHEMA, "host": host, "machine": socket.gethostname(), "topic": ref,
              "commit": head, "job": job_name(folder), "run_folder": str(folder), "started_utc": iso(),
              "worker_pid": os.getpid(), "lander": lander.get("lander") if isinstance(lander, dict) else None,
              "lander_machine": lander.get("lander_machine") if isinstance(lander, dict) else None}
    try:
        write_json(directory / HOST_LOCK_HOLDER, holder)
    except OSError:
        pass
    return HostLock(directory, descriptor)


def probe_worker(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("host", choices=HOSTS)
    args = parser.parse_args(argv)
    require_host(args.host)
    print(json.dumps(host_lock_state(), sort_keys=True))
    return 0


def probe_host_lock(host):
    """The check host's lock state over ssh, or None when it could not be read (the job then decides)."""
    try:
        result = ssh(host, "python3", "-B", "-", "probe-host-lock", host,
                     input_text=Path(__file__).read_text(encoding="utf-8"), check=False)
    except (Refusal, OSError):
        return None
    if result.returncode:
        return None
    try:
        state = json.loads(result.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    if not isinstance(state, dict) or not isinstance(state.get("free"), bool):
        return None
    return state


def describe_holder(holder):
    if not isinstance(holder, dict):
        return "a check that has not written its holder file yet"
    who = holder.get("lander") or holder.get("lander_machine") or "a lander"
    topic = str(holder.get("topic") or "").removeprefix("refs/heads/")
    commit = str(holder.get("commit") or "")
    job = f", job {holder['job']}" if holder.get("job") else ""
    return f"{who} for {topic} {commit[:12]}{job} since {holder.get('started_utc')}"


class HostWait:
    """The lander's side: wait while the host's lock is held, up to the one deadline every attempt shares."""

    def __init__(self, host, wait_minutes):
        self.host = host
        self.wait_minutes = wait_minutes
        self.deadline = lease_clock() + max(0.0, wait_minutes) * 60
        self.waited = False
        self.last_notice = None

    def until_free(self):
        while True:
            state = probe_host_lock(self.host)
            if state is None or state["free"]:
                if self.waited:
                    say(f"{self.host} is free. Starting the check.")
                return
            self.busy(describe_holder(state.get("holder")))

    def busy(self, notice):
        remaining = self.deadline - lease_clock()
        if remaining <= 0:
            raise HostBusy(f"{self.host} stayed busy for {self.wait_minutes:g} minutes: its landing-check lock is held "
                           f"by {notice}. No check ran; retry later.")
        moment = lease_clock()
        if (self.last_notice is None or notice != self.last_notice[0]
                or moment - self.last_notice[1] >= HOST_LEASE_NOTICE_SECONDS):
            say(f"{self.host} is busy: landing-check lock held by {notice}. "
                f"Waiting up to {max(0, round(remaining / 60))} more minutes.")
            self.last_notice = (notice, moment)
        self.waited = True
        lease_sleep(min(HOST_LEASE_POLL_SECONDS, remaining))

    def lost_race(self, folder):
        try:
            holder = read_json(folder / HOST_BUSY_FILE).get("holder")
        except (OSError, ValueError, AttributeError):
            holder = None
        say(f"{self.host} was taken by another check as this one started; nothing ran. Evidence: {folder}")
        self.busy(describe_holder(holder))


def current_lander():
    return os.environ.get("PM_LAND_LANDER") or os.environ.get("PM_MAIL_AS")


def host_check_admission(branch, host, lander):
    try:
        os.stat(LOCK_DIR / "held")
    except FileNotFoundError:
        return {"held": False, "broken": None, "fields": {}, "belongs": False}
    except OSError as exc:
        if host in LOCK_HOLDER_ONLY_HOSTS:
            raise Refusal(f"{host} runs only the landing-lock holder's checks while its lock state is unknown: "
                          f"could not stat {LOCK_DIR / 'held'}: {exc}. Run the pre-check with --on 1070ti or "
                          "after the lock is free.")
        return {"held": None, "broken": str(exc), "fields": {}, "belongs": False}
    text = read_holder_text(LOCK_DIR)
    broken = holder_broken(text)
    fields = {} if broken else parse_holder(text or "")
    belongs = not broken and ((bool(branch) and fields.get("branch") == branch) or (bool(lander) and fields.get("agent") == lander))
    if host in LOCK_HOLDER_ONLY_HOSTS and not belongs:
        if broken:
            raise Refusal(f"{host} runs only the landing-lock holder's checks while {LOCK_DIR / 'held'} exists, "
                          f"but {broken}. Run the pre-check with --on 1070ti or after the lock is free.")
        agent = fields.get("agent") or "an unnamed agent"
        holder_branch = fields.get("branch") or "an unnamed branch"
        raise Refusal(f"{host} runs only the landing-lock holder's checks while the lock is held by {agent} "
                      f"for {holder_branch}; this check for {branch} is not the holder. Run the pre-check with "
                      "--on 1070ti or after the lock is free.")
    return {"held": True, "broken": broken, "fields": fields, "belongs": belongs}


def check_topic(root, branch, host, base=None, *, host_wait_minutes=HOST_WAIT_MINUTES,
                concepts_only=False, compare_full=False, drift_standing=False):
    ref = check_ref(branch)
    head = sha(revision(root, ref + "^{commit}"), "topic tip")
    lander = current_lander()
    host_check_admission(branch, host, lander)
    options = {}
    if drift_standing:
        options["drift_standing"] = True
    if concepts_only:
        # Reject an ineligible branch before waiting for a check slot, then recheck the pin after waiting.
        require_concepts_diff(root, origin_refs(root, MAIN_REF)[MAIN_REF], head)
        options.update(concepts_only=True, compare_full=compare_full)
    # The wait comes before the pins, so waiting for a busy host cannot leave the pinned main behind.
    waiter = HostWait(host, host_wait_minutes)
    while True:
        waiter.until_free()
        folder = pinned_check(root, branch, host, base, ref, head,
                              before_start=lambda: host_check_admission(branch, host, lander), **options)
        if folder is None:
            return 0
        waiter.lost_race(folder)


def pinned_check(root, branch, host, base, ref, head, before_start=None, **options):
    """Run one check. None when it ran; the run folder when its job found the host's lock held and did nothing."""
    tips = origin_refs(root, MAIN_REF, ref)
    main = tips[MAIN_REF]
    if base is None:
        checked_base = main
    else:
        # A batch member is checked against its batch-start, which is behind main once the first member pushed.
        checked_base = commit_or_refuse(root, base, "checked base")
        if not is_ancestor(root, checked_base, main):
            raise Refusal(f"checked base {checked_base} is not on the fetched origin/main {main}; inside a batch pass "
                          "its full batch-start SHA")
    if tips[ref] != head:
        raise Refusal(f"local topic {ref} is {head}; origin is {tips[ref]}. Push the exact checked topic first.")
    if revision(root, ref + "^{commit}") != head:
        raise Refusal(f"local topic {ref} changed during pinning: {head}")
    if options.get("concepts_only"):
        require_concepts_diff(root, main, head)
    tree = revision(root, head + "^{tree}")
    git(root, "merge-base", "--is-ancestor", checked_base, head)
    folder = new_run(branch, head)
    path = folder / "record.json"
    # A batch member's report is compared with the next member's, so its check is asked for the row report
    # when the check at that commit prints one. Without those lines no batch runs, and batch-check says so.
    full = not options.get("concepts_only") or options.get("compare_full")
    rows = full and base is not None and check_can_batch(
        git(root, "show", f"{head}:scripts/pm-landing-check.py", check=False).stdout)
    write_json(folder / LANDER_FILE, {"lander": os.environ.get("PM_LAND_LANDER") or os.environ.get("PM_MAIL_AS"),
                                      "lander_machine": socket.gethostname()})
    launched = False
    try:
        if before_start is not None:
            before_start()
        try:
            (folder / HOST_REFUSAL_FILE).unlink()
        except FileNotFoundError:
            pass
        launched = True
        start_remote_job(folder, host, ref, head, tree, checked_base, main, rows, **options)
        refusal_path = folder / HOST_REFUSAL_FILE
        if refusal_path.exists():
            launched = False
            try:
                message = read_json(refusal_path).get("message")
            except (OSError, ValueError, AttributeError):
                message = None
            raise Refusal(message or f"{host} refused this landing check")
        if (folder / HOST_BUSY_FILE).exists() and not path.exists():
            return folder
        record = read_json(path)
        verify_record(folder, record, host, ref, head, tree, checked_base)
        if (record.get("kind") == CONCEPTS_ONLY) != bool(options.get("concepts_only")) or (
                "concepts_comparison" in record) != bool(options.get("compare_full")):
            raise Refusal("remote receipt kind does not match the requested check")
        if (record.get("drift_standing") is True) != bool(options.get("drift_standing")):
            raise Refusal("remote receipt drift_standing does not match the requested check")
        require_concepts_scope(root, record, main, head)
    except TransportFailure:
        raise
    except (Refusal, OSError, ValueError, KeyError, TypeError):
        if launched:
            cleanup_after_check(folder, host)
        raise
    cleanup_after_check(folder, host)
    code = record["exit_code"]
    say(f"Receipt: {path}")
    label = "Concepts-only checker" if light_only(record) else "Landing checker"
    say(f"{label} exit {code} ({EXIT_LABELS[code]}). Shard check exit {record['shard_exit_code']}."
        f" Report: {record['report']}")
    if "concepts_comparison" in record:
        comparison = record["concepts_comparison"]
        say(f"Concepts-only comparison exit {comparison['exit_code']}. Report: {comparison['report']}")
    return None


# --------------------------------------------------------------------------------- batch landings
# Read-only, for the rule's "Land in batches": holder.txt is the record of the open batch, and two
# landing-check reports say what moved between two of its members. Nothing here takes the lock,
# moves main, pushes or writes anything.

REPORT_SCHEMA = "pm.landing_check.report.v1"


def read_json_report(doc: dict[str, Any]) -> dict[str, Any]:
    """The digest of the report `pm-landing-check.py --json` writes, which `check` binds into its receipt.

    It carries the comparison lines the strict rule reads, with no print cap: the gone ids, subcheck totals and
    bucket counts are complete. An older JSON report without `subcheck_totals` or `bucket_counts` reads as one
    without those lines: no batch compares with it. `pairs` is its `validator_pairs` mapping: a bucket the report
    left out because a run-gates copy was judged by its audit-governance twin is not an observed zero.
    """
    totals = doc.get("subcheck_totals")
    counts = doc.get("bucket_counts")
    resolved = doc.get("resolved_buckets")
    totals = {name: None if value is None else int(value) for name, value in totals.items()} \
        if isinstance(totals, dict) else None
    counts = {name: int(value) for name, value in counts.items()} if isinstance(counts, dict) else None
    gone_ids = [str(name) for name in resolved] if isinstance(resolved, list) else None
    pairs: dict[tuple[str, str], tuple[str, str]] = {}
    for row in doc.get("validator_pairs") or []:
        if isinstance(row, dict) and row.get("paired") and row.get("run_gates") and row.get("audit_governance"):
            pairs[("run-gates", str(row["run_gates"]))] = ("audit-governance", str(row["audit_governance"]))
    # A subcheck compared by its total only is left out of `bucket_counts` too: its missing bucket is not a zero.
    # The empty subcheck name is `-` here, as `subcheck_totals` writes it, so a name from either side matches.
    partial: set[tuple[str, str]] = set()
    for name in doc.get("subchecks_compared_by_total_only") or []:
        check, _, subcheck = str(name).partition("/")
        if check:
            partial.add((check, subcheck or "-"))
    # And `exports.subchecks` says why each of them is a sample. Only a `no_export` whose producer names the command,
    # and whose export block lists that command in `no_complete_export`, is a permanent sample: that producer decided
    # no complete export exists for it, so its total is the whole comparison. A `no_export` with no command is
    # ambiguous, and one naming a command the producer did not list as writing no complete export is unaudited
    # (`command_unread`): both read as unknown (reviews ASTRA A2-1, R7-B2).
    # `baseline_sample` is NOT permanent either: it means the batch-start baseline missed its export, and the next
    # follow-up's baseline can key it, so its counts are unknown here and the landing is judged alone (R5-B1). Any
    # other case means an export was attempted and did not key its rows (`export_timeout`, `export_unreadable`,
    # `total_mismatch`, `rows_mismatch`), and then its counts are not known, only its total. A paired run-gates
    # copy is judged by its audit-governance twin's rows, so an export of its own is not read here.
    exports = doc.get("exports") if isinstance(doc.get("exports"), dict) else {}
    rows_read = exports.get("subchecks")
    rows_read = rows_read if isinstance(rows_read, list) else None
    named_samplers = exports.get("no_complete_export")
    named_samplers = named_samplers if isinstance(named_samplers, dict) else {}
    export_failed: set[tuple[str, str]] = set()
    permanent: set[tuple[str, str]] = set()
    samples: dict[tuple[str, str], tuple[Any, Any]] = {}
    for row in rows_read or []:
        if not isinstance(row, dict):
            continue
        key = (str(row.get("check")), str(row.get("subcheck") or "-"))
        if row.get("reported") is not None and row.get("sampled") is not None:
            samples[key] = (row["reported"], row["sampled"])
        if key in pairs:
            continue
        if row.get("keyed"):
            continue
        if (row.get("case") == "no_export" and isinstance(row.get("command"), str) and row["command"].strip()
                and row["command"] in named_samplers):
            # Only a producer that names the validator, and lists it as writing no complete export, proves the sample
            # is permanent. A `no_export` with no command is the producer saying it could not read what runs; one
            # naming a command absent from `no_complete_export` is unaudited. Reading either as permanence is the
            # false pass of reviews ASTRA A2-1 and R7-B2.
            permanent.add(key)
        elif row.get("case") not in (None, "baseline_sample", "no_export", "command_unread"):
            export_failed.add(key)
        # `no_export` without a listed command, and `command_unread`, are neither: their status is unknown, so no
        # sample they leave is compared by total. A subcheck compared by its total only with no row here is likewise
        # unknown: nothing said why its export is missing (review ASTRA A2-1).
    return {
        "infrastructure": len(doc.get("infrastructure") or []),
        "crashed": False,
        "compare": int(doc.get("changed_on_branch") or 0),
        "gone": len(gone_ids) if gone_ids is not None else None,
        "gone_ids": gone_ids,
        "totals": totals,
        "bucket_counts": counts,
        # A JSON report has no print cap and no text to truncate; without totals there is nothing to compare,
        # which `shows_what_changed` says.
        "ids_unread": totals is not None and gone_ids is None,
        "pairs": pairs,
        "partial": partial,
        # What the report says about the samples it compared by their totals only: the permanent ones, and the
        # ones an export was attempted for and failed (review R4-B1). A field a report does not carry reads as
        # an empty set, which makes no sample permanent: unknown, never known.
        "permanent": permanent,
        "export_failed": export_failed,
        # How each subcheck was sampled, where the export block says: a permanent sample is the same comparison only
        # when both reports sampled it the same way.
        "samples": samples,
    }


def batch_report(text: str) -> Optional[dict[str, Any]]:
    """The JSON report `check` wrote, or None when these bytes are not one.

    A batch compares JSON only. The text report names a row by its clipped display fields and JSON by its key;
    treating those as one identity turns an unchanged row into a changed one (review ASTRA F9).
    """
    try:
        doc = json.loads(text)
    except ValueError:
        return None
    if not isinstance(doc, dict) or doc.get("schema_id") != REPORT_SCHEMA:
        return None
    return read_json_report(doc)


ROW_REPORT_SCHEMA = "pm.landing_check.rows.v1"
# What a batch reads from the landing check, in the check's own source.
BATCH_CHECK_MARKS = ("--row-report", "grown_stale", "Subcheck totals this run", "Bucket counts this run")


def check_can_batch(source: str) -> bool:
    """Whether this landing check prints what a batch compares. An older one does not, and no batch runs on it."""
    return all(mark in source for mark in BATCH_CHECK_MARKS)


def shows_what_changed(report: dict[str, Any], earlier: Sequence[Optional[dict[str, Any]]]) -> bool:
    """Whether this report and every earlier one on record print the lines that say what moved between them.

    All of them: the gone ids, the subcheck totals and the bucket counts. A report cut off before one of those
    sections prints nothing that stands in for it, so the batch closes rather than comparing what is left.
    """
    return (report.get("totals") is not None and report.get("bucket_counts") is not None
            and all(row is None or (row.get("totals") is not None and row.get("bucket_counts") is not None)
                    for row in earlier))


def read_row_report(path: Any) -> Optional[dict[str, Any]]:
    """What pm-landing-check.py --row-report wrote, or None."""
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None
    return doc if isinstance(doc, dict) and doc.get("schema_id") == ROW_REPORT_SCHEMA else None


def subcheck_of(bucket: str) -> str:
    """`check/subcheck` of a bucket id, `check|subcheck|error|path`."""
    check, _, rest = bucket.partition("|")
    return f"{check}/{rest.partition('|')[0] or '-'}"


# The strict batch rule (review ASTRA A2-1..A2-5, round 5). A member after the first stays only when its report is
# the previous member's: same totals, same bucket counts, same row keys wherever both row reports are complete, same
# known/sampled status. The one allowed difference is governance staleness in buckets that name a file this member's
# own branch touched, fully printed. A false pass is the danger; a false stop only means the landing goes alone.

def member_place(index: int, total: int) -> str:
    """A report's place in its batch, named: `this landing's report`, `the previous member's report`, or member N."""
    if index == total - 1:
        return "this landing's report"
    if index == total - 2:
        return f"the previous member's report (member {index + 1} of {total})"
    return f"member {index + 1}'s report (of {total})"


def row_entry(rows: Optional[dict[str, Any]], name: str) -> Optional[dict[str, Any]]:
    """One subcheck's entry in a --row-report document, or None when it has none.

    Every subcheck `subcheck_totals` names has an entry there, so a missing one is a report the rule cannot read.
    """
    entry = ((rows or {}).get("subchecks") or {}).get(name)
    return entry if isinstance(entry, dict) else None


def row_keys(entry: dict[str, Any]) -> Counter:
    """A complete subcheck's rows by key, with multiplicity: the identity a batch compares."""
    return Counter(row.get("key") for row in entry.get("rows") or []
                   if isinstance(row, dict) and isinstance(row.get("key"), str))


def rows_matching(entry: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Every row of this entry with that key, in report order.

    A scrubbed key can repeat: `names` reads the unscrubbed row while the key scrubs measured values, so two rows
    can share a key and differ in what they name. Every one of them is inspected (review R7-N2).
    """
    return [row for row in entry.get("rows") or [] if isinstance(row, dict) and row.get("key") == key]


def excused_row(entry: dict[str, Any], key: str, own: Collection[str]) -> bool:
    """Whether every row with this key is the rule's own fully printed staleness: not only the first (R7-N2)."""
    rows = rows_matching(entry, key)
    return bool(rows) and all(own_staleness(row, own) for row in rows)


def own_staleness(row: Optional[dict[str, Any]], own: Collection[str]) -> bool:
    """Whether this row is governance staleness the rule may excuse: this member's own files, seen in full.

    `kind_stale` is the landing check's own classification by error kind, which no sample or missing baseline can
    make uncertain; `grown_stale` is its whole-bucket classification, the only evidence for a renamed-shard or
    audit-closure row. A row stale by its detail text alone is neither (review ASTRA A2-5), and a row naming any file
    of the batch but this member's is not this member's to excuse.
    """
    if not isinstance(row, dict) or not row.get("stale"):
        return False
    if not (row.get("kind_stale") or row.get("grown_stale")):
        return False
    names = row.get("names") or []
    own_set = own if isinstance(own, (set, frozenset)) else set(own)
    return bool(names) and set(names) <= own_set


def rows_by_key(entry: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in entry.get("rows") or []:
        if isinstance(row, dict) and isinstance(row.get("key"), str):
            grouped.setdefault(row["key"], []).append(row)
    return grouped


def excused_key_rows(rows: Optional[list[dict[str, Any]]], own: Collection[str]) -> bool:
    return bool(rows) and all(own_staleness(row, own) for row in rows)


def bucket_totals(keys: Counter) -> dict[str, int]:
    totals: dict[str, int] = {}
    for key, count in keys.items():
        bucket = bucket_of_key(key)
        totals[bucket] = totals.get(bucket, 0) + count
    return totals


def bucket_of_key(key: str) -> str:
    """`check|subcheck|error|path` of a row key."""
    return key.rpartition("|")[0]


DRIFT_STANDING_ERRORS = frozenset({
    "event_authority_closure_token_ledger_stale",
    "event_authority_closure_frozen_pin_stale",
})


def error_of_bucket(bucket: str) -> str:
    parts = bucket.split("|", 3)
    return parts[2] if len(parts) >= 3 else ""


def drift_standing_bucket(bucket: str) -> bool:
    return error_of_bucket(bucket) in DRIFT_STANDING_ERRORS


def drift_standing_key(key: str) -> bool:
    return drift_standing_bucket(bucket_of_key(key))


def excused_batch_row(rows: Optional[list[dict[str, Any]]], key: str, own: Collection[str], drift_standing: bool) -> bool:
    return excused_key_rows(rows, own) or (drift_standing and drift_standing_key(key))


CLOSURE_REGISTRY = "Plans/.audits/_semantic_closure_registry.jsonl"
PNC019_RECEIPT = "Plans/.implementation_readiness/pnc019_certification_receipt.json"
CURRENT_RUN_POINTER = "Plans/.plan_migration/current_run.json"
CLOSURE_STALE_EXPORT_RE = re.compile(
    r"^Plans/\.audits/_semantic_closure_registry\.jsonl:(?P<line>\d+): "
    r"(?P<group>owner_evidence_hashes|closure_evidence_hashes|split_anchor_hashes) "
    r"for (?P<ref>.+) is stale \(stored [0-9a-f]{64}, current [0-9a-f]{64}\)\Z")
SNAPSHOT_EXACT_RE = re.compile(r"^current_snapshot_.+_exact_mismatch$")
SNAPSHOT_EXACT_ARTIFACTS = {
    f"current_snapshot_{name.lower().replace('.', '_')}_exact_mismatch": name
    for name in ("inventory.json", "original_hashes.json", "span_map.jsonl", "coverage_map.jsonl",
                 "anchor_aliases.json", "pilot_report.json", "batch_report.jsonl", "final_validation_summary.json",
                 "COMPLETE.md")
}
CLOSURE_SUBCHECKS = frozenset({
    ("audit-governance", "audit_closure"),
    ("run-gates", "validate_audit_closure"),
})
EXPORT_KEY_HASH_RE = re.compile(r"\b[0-9a-f]{32,}\b")
EXPORT_KEY_TIME_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?")
EXPORT_KEY_VALUE_FIELDS = frozenset({"actual", "expected", "actual_count", "expected_count"})
EXPORT_KEY_VOLATILE_FIELDS = frozenset({"generated_at_utc", "timestamp", "elapsed_seconds", "duration_seconds"})
HISTORICAL_SNAPSHOT_SUBCHECKS = frozenset({
    ("audit-governance", "plan_migration"),
    ("run-gates", "validate_plan_migration"),
})
OPEN_CLOSURE_STATUSES = frozenset({"reopened", "blocked_requires_user_decision"})
_AUDIT_CLOSURE_MODULE: Any = False


def git_bytes_at(root: Path, commit: str, path: str) -> Optional[bytes]:
    result = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "show", f"{commit}:{path}"],
                            capture_output=True, check=False)
    return result.stdout if result.returncode == 0 else None


def git_json_at(root: Path, commit: str, path: str) -> Optional[Any]:
    raw = git_bytes_at(root, commit, path)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


def export_value_tag(value: Any) -> str:
    if value is None:
        return "<null>"
    if isinstance(value, bool):
        return "<bool>"
    if isinstance(value, (int, float)):
        return "<number>"
    if isinstance(value, str):
        return "<string>"
    if isinstance(value, list):
        return "<list>"
    if isinstance(value, dict):
        return "<object>"
    return "<value>"


def export_scrub(value: Any) -> Any:
    if isinstance(value, str):
        return EXPORT_KEY_TIME_RE.sub("<time>", EXPORT_KEY_HASH_RE.sub("<hash>", value))
    if isinstance(value, list):
        return [export_scrub(item) for item in value]
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for name in sorted(value):
            if name in EXPORT_KEY_VOLATILE_FIELDS or name.endswith("_at_utc"):
                continue
            out[name] = export_value_tag(value[name]) if name in EXPORT_KEY_VALUE_FIELDS else export_scrub(value[name])
        return out
    return value


def export_failure_key(check: str, subcheck: str, failure: Any) -> str:
    raw = failure if isinstance(failure, dict) else {"error": str(failure)}
    scrubbed = export_scrub(raw)
    error = str(scrubbed.get("error", "")) if not isinstance(scrubbed.get("error"), (dict, list)) else "<structured>"
    path = str(scrubbed.get("path", "")) if not isinstance(scrubbed.get("path"), (dict, list)) else ""
    rest = {name: value for name, value in scrubbed.items() if name not in {"error", "path"}}
    fingerprint = (hashlib.sha256(json.dumps(rest, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
                                  .encode("utf-8")).hexdigest()[:12] if rest else "-")
    return f"{check}|{subcheck}|{error}|{path}|{fingerprint}"


def evidence_file_path(ref: Any) -> str:
    return str(ref).split("#", 1)[0] if isinstance(ref, str) else ""


def split_batch_key(key: str) -> Optional[tuple[str, str, str, str]]:
    bucket, sep, _fingerprint = key.rpartition("|")
    if not sep:
        return None
    parts = bucket.split("|", 3)
    return tuple(parts) if len(parts) == 4 else None


def export_document_command(entry: dict[str, Any]) -> str:
    document = entry.get("document") or {}
    argv = document.get("argv")
    if isinstance(argv, list) and argv and isinstance(argv[0], str):
        return argv[0]
    return Path(entry.get("path") or "").stem


MIGRATION_EXPORT_COMMAND = "validate-plan-migration"
MIGRATION_VALIDATION_REPORT_SCHEMA = "pm.plan_migration.validation_report.v1"
MIGRATION_HISTORICAL_TERMINAL_ERROR = "historical_successor_terminal_current_snapshot_invalid"


def strict_migration_export_failures(document: Any) -> Optional[list[dict[str, Any]]]:
    if not isinstance(document, dict):
        return None
    argv = document.get("argv")
    if (not isinstance(argv, list) or len(argv) != 5
            or argv[0] != MIGRATION_EXPORT_COMMAND or argv[1] != "--run-dir"
            or argv[3] != "--subcheck-timeout-seconds"
            or any(not isinstance(arg, str) or not arg for arg in argv)):
        return None
    if document.get("timed_out") is not False:
        return None
    if "error" not in document or document.get("error") is not None:
        return None
    elapsed = document.get("elapsed_seconds")
    if isinstance(elapsed, bool) or not isinstance(elapsed, (int, float)):
        return None
    report = document.get("report")
    if not isinstance(report, dict):
        return None
    if report.get("schema_id") != MIGRATION_VALIDATION_REPORT_SCHEMA:
        return None
    status = report.get("status")
    if not isinstance(status, str) or status not in {"pass", "fail"}:
        return None
    failures = report.get("failures")
    if not isinstance(failures, list):
        return None
    if (status == "pass") != (not failures):
        return None
    has_run_id = "run_id" in report
    has_checks = "checks" in report
    if has_run_id != has_checks:
        return None
    if has_checks and not isinstance(report.get("checks"), dict):
        return None
    for row in failures:
        if not isinstance(row, dict):
            return None
        error = row.get("error")
        path = row.get("path")
        if not isinstance(error, str) or not error:
            return None
        if not isinstance(path, str) or not path:
            return None
        if SNAPSHOT_EXACT_RE.match(error) and set(row) != {"path", "error"}:
            return None
        if error != MIGRATION_HISTORICAL_TERMINAL_ERROR:
            continue
        terminal_run = row.get("terminal_run_id")
        historical_run = row.get("historical_run_id")
        terminal_count = row.get("terminal_failure_count")
        terminal_errors = row.get("terminal_failure_errors")
        if not isinstance(historical_run, str) or not historical_run:
            return None
        if not isinstance(terminal_run, str) or not terminal_run:
            return None
        if type(terminal_count) is not int or terminal_count < 0:
            return None
        if (not isinstance(terminal_errors, list)
                or any(not isinstance(item, str) or not item for item in terminal_errors)
                or terminal_errors != sorted(set(terminal_errors))):
            return None
    if not has_run_id:
        if not failures or any(row.get("error") != "missing_required_artifact" for row in failures):
            return None
    return failures


def export_entry_binds_command(entry: dict[str, Any], command: str) -> bool:
    stem = Path(entry.get("path") or "").stem
    if stem == command or (stem.startswith(command + "-") and re.fullmatch(r"[0-9a-f]{8}", stem[len(command) + 1:])):
        return True
    return export_document_command(entry) == command


def fallback_plain_json(value):
    if value is None or isinstance(value, (bool, str, int)):
        return value
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            raise ValueError("non-finite number")
        return value
    if isinstance(value, (datetime_module.date, datetime_module.datetime)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [fallback_plain_json(item) for item in value]
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"non-string mapping key {key!r}")
            out[key] = fallback_plain_json(item)
        return out
    raise ValueError(f"unsupported value type {type(value).__name__}")


def fallback_canonical_json(value):
    return json.dumps(fallback_plain_json(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def fallback_sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fallback_reaudit_record_sha256(record):
    return fallback_sha256_text(json.dumps(fallback_plain_json(record), sort_keys=True, separators=(",", ":"),
                                           ensure_ascii=False))


def fallback_is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def fallback_str_list(value):
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def fallback_reaudit_record_shape_problems(record):
    if not isinstance(record, dict):
        return ["a re-audit record must be an object"]
    out = []
    for field in ("schema_id", "reaudit_id", "closure_id", "row_sha256", "recheck_commit", "verdict", "claim", "rationale"):
        if not isinstance(record.get(field), str):
            out.append(f"record.{field} must be a string")
    if not fallback_is_int(record.get("line")):
        out.append("record.line must be an integer")
    for field in ("status_now", "later_closure_id"):
        if record.get(field) is not None and not isinstance(record.get(field), str):
            out.append(f"record.{field} must be a string or null")
    fix = record.get("fix")
    if fix is not None and (not isinstance(fix, dict) or ("description" in fix and not isinstance(fix["description"], str))):
        out.append("record.fix must be null or an object whose description is a string")
    dependencies = record.get("dependencies")
    if (not fallback_str_list(dependencies) or not dependencies
            or len(set(dependencies)) != len(dependencies)):
        out.append("record.dependencies must be a non-empty list of distinct strings")
    snapshot = record.get("dependency_hashes_at_recheck")
    if not isinstance(snapshot, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in snapshot.items()):
        out.append("record.dependency_hashes_at_recheck must map strings to strings")
    evidence = record.get("evidence")
    if not isinstance(evidence, list) or not all(
        isinstance(item, dict) and isinstance(item.get("ref"), str)
        and (("quote" in item) != ("absent" in item))
        and all(isinstance(item[k], str) for k in ("quote", "absent") if k in item)
        for item in evidence
    ):
        out.append("record.evidence must be a list of objects with a string ref and exactly one string quote or absent")
    stale = record.get("stale_hashes_at_recheck")
    if not isinstance(stale, list) or not all(
        isinstance(item, dict) and all(isinstance(item.get(k), str) for k in ("group", "ref", "stored")) for item in stale
    ):
        out.append("record.stale_hashes_at_recheck must be a list of objects with string group, ref and stored")
    dispositions = record.get("stale_ref_dispositions")
    if not isinstance(dispositions, list) or not all(
        isinstance(item, dict) and isinstance(item.get("ref"), str) and isinstance(item.get("disposition"), str)
        and ("anchors" not in item or fallback_str_list(item["anchors"]))
        and ("note" not in item or isinstance(item["note"], str))
        for item in dispositions
    ):
        out.append("record.stale_ref_dispositions must be a list of objects with string ref, disposition, note and string-list anchors")
    reviews = record.get("reviews")
    if not isinstance(reviews, dict) or not all(
        isinstance(review, dict) and all(isinstance(v, str) for v in review.values())
        for review in reviews.values()
    ):
        out.append("record.reviews must map reviewers to objects of strings")
    if "owner_decision" in record:
        decision = record["owner_decision"]
        owner_decision_files = ("card", "answer", "key")
        owner_decision_fields = ("rule", "card_id", "choice") + tuple(
            f"{kind}_{field}" for kind in owner_decision_files for field in ("path", "sha256")
        )
        if not isinstance(decision, dict) or set(decision) != set(owner_decision_fields) or not all(
            isinstance(value, str) and value.strip() for value in decision.values()
        ):
            out.append("record.owner_decision must contain exactly the rule, card_id, choice and three file paths and SHA-256 values")
    return out


def fallback_reject_duplicate_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON object key {key!r}")
        out[key] = value
    return out


def fallback_reject_json_constant(name):
    raise ValueError(f"{name} is not JSON (non-finite numbers are a Python extension)")


def fallback_strict_json_loads(text):
    return json.loads(text, object_pairs_hook=fallback_reject_duplicate_pairs,
                      parse_constant=fallback_reject_json_constant)


def fallback_canonical_rel_path(value):
    if not isinstance(value, str) or not value or value.startswith("/") or "\\" in value:
        raise ValueError(f"path {value!r} must be repository-relative")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value):
        raise ValueError(f"path {value!r} must not contain control characters")
    if any(part in {"", ".", ".."} for part in value.split("/")):
        raise ValueError(f"path {value!r} must not contain empty, '.' or '..' segments")
    return value


class FallbackReceiptLedger:
    CHUNK = 200

    def __init__(self, root: Path, at: str) -> None:
        self.root = root
        self.at = at
        self._info: dict[str, dict[str, Any]] = {}
        self._ancestor: dict[tuple[str, str], bool] = {}

    def _git(self, *args: str, stdin: Optional[bytes] = None) -> Optional[bytes]:
        proc = subprocess.run(["git", "--no-optional-locks", "-C", str(self.root), *args],
                              capture_output=True, input=stdin, check=False)
        return proc.stdout if proc.returncode == 0 else None

    def prefetch(self, paths: Any) -> None:
        todo = []
        for path in sorted({path for path in paths if isinstance(path, str) and path not in self._info}):
            try:
                fallback_canonical_rel_path(path)
                todo.append(path)
            except ValueError:
                self._info[path] = {"head_blob": None, "adders": [], "added_blob": None, "unsafe": True}
        if not todo:
            return
        if not valid_full_sha(self.at):
            for path in todo:
                self._info[path] = {"head_blob": None, "adders": [], "added_blob": None}
            return
        head = self._git("rev-parse", "--verify", "-q", f"{self.at}^{{commit}}")
        for start in range(0, len(todo), self.CHUNK):
            chunk = todo[start:start + self.CHUNK]
            blobs: dict[str, str] = {}
            adders: dict[str, list[str]] = {path: [] for path in chunk}
            added_blob: dict[str, Optional[str]] = {}
            if head:
                for entry in (self._git("ls-tree", "-z", self.at, "--", *chunk) or b"").split(b"\0"):
                    if b"\t" not in entry:
                        continue
                    meta, name = entry.split(b"\t", 1)
                    mode, kind, obj = meta.split(b" ")
                    if kind == b"blob" and mode != b"120000":
                        blobs[name.decode()] = obj.decode()
                log = self._git("log", self.at, "--full-history", "--no-renames", "--diff-filter=A",
                                "--format=%x01%H", "--name-only", "-z", "--", *chunk) or b""
                for part in log.split(b"\x01"):
                    fields = part.split(b"\0")
                    commit_sha = fields[0].decode().strip()
                    for name in fields[1:]:
                        name_s = name.decode().lstrip("\n")
                        if name_s in adders:
                            adders[name_s].append(commit_sha)
                queries = [(path, found[0]) for path, found in adders.items() if len(found) == 1]
                if queries:
                    out = self._git("cat-file", "--batch-check=%(objectname) %(objecttype)",
                                    stdin="".join(f"{c}:{p}\n" for p, c in queries).encode()) or b""
                    answers = out.decode().splitlines()
                    if len(answers) == len(queries):
                        for (path, _), line in zip(queries, answers):
                            obj, _, kind = line.partition(" ")
                            added_blob[path] = obj if kind == "blob" else None
            for path in chunk:
                self._info[path] = {"head_blob": blobs.get(path), "adders": adders[path],
                                    "added_blob": added_blob.get(path)}

    def is_strict_ancestor(self, older: str, newer: str) -> bool:
        key = (older, newer)
        if key not in self._ancestor:
            self._ancestor[key] = (
                valid_full_sha(older) and valid_full_sha(newer) and older != newer
                and self._git("cat-file", "-e", f"{older}^{{commit}}") is not None
                and self._git("merge-base", "--is-ancestor", older, newer) is not None
            )
        return self._ancestor[key]

    def added(self, path: str) -> tuple[Optional[str], Optional[str]]:
        self.prefetch([path])
        info = self._info[path]
        if info.get("unsafe"):
            return None, f"receipt path {path!r} is not a safe repository-relative path"
        blob = info["head_blob"]
        if blob is None:
            return None, f"receipt {path} is missing at {self.at[:12]}"
        if len(info["adders"]) != 1:
            return None, f"receipt {path} must be added by exactly one ordinary commit ({len(info['adders'])} add it)"
        adding = info["adders"][0]
        if info["added_blob"] != blob:
            return adding, f"receipt {path} was changed after it was first committed"
        return adding, None

    def check(self, path: str, recheck_commit: str) -> tuple[Optional[str], Optional[str]]:
        adding, problem = self.added(path)
        if adding is None or problem:
            return adding, problem
        if not self.is_strict_ancestor(recheck_commit, adding):
            return adding, f"receipt {path} was committed at or before the recheck commit {recheck_commit[:12]}"
        return adding, None


FALLBACK_ANCHOR_REF_RE = re.compile(r"^(?P<path>[^#\s]+)#(?P<kind>unit|section|json|jsonlset|jsonl|pydef)=(?P<value>.+)$")
FALLBACK_LEGACY_LINE_REF_RE = re.compile(r":\d+(?:-\d+)?$")
FALLBACK_PLAN_UNIT_FENCE_RE = re.compile(r"```yaml\n(.*?)\n```", re.DOTALL)
FALLBACK_DERIVED_ANCHOR_PREFIXES = ("Plans/.plan_index/", "Plans/_shards/", "Plans/.evidence/")
FALLBACK_WHOLE_FILE_ANCHOR_PREFIXES = ("Plans/.audits/",)
_FALLBACK_YAML_LOADER = None
_FALLBACK_MARKDOWN_HEADINGS: dict[str, list[dict[str, Any]]] = {}


def fallback_parse_anchor_ref(ref):
    if not isinstance(ref, str) or not ref.strip() or ref != ref.strip():
        raise ValueError(f"anchored ref must be a non-blank string without surrounding space: {ref!r}")
    match = FALLBACK_ANCHOR_REF_RE.match(ref)
    if match:
        return match.group("path"), match.group("kind"), match.group("value")
    if "#" in ref:
        raise ValueError(f"unknown anchor in {ref!r}")
    if FALLBACK_LEGACY_LINE_REF_RE.search(ref):
        raise ValueError(f"line-number ref {ref!r} is not allowed in anchor.v1 rows")
    return ref, None, None


def fallback_anchor_ref_problem(ref):
    try:
        path, kind, _value = fallback_parse_anchor_ref(ref)
        fallback_canonical_rel_path(path)
    except ValueError as exc:
        return str(exc)
    if path.startswith(FALLBACK_DERIVED_ANCHOR_PREFIXES):
        return f"{ref} is a derived artifact; anchor the owner source it is generated from"
    if kind is None and not path.startswith(FALLBACK_WHOLE_FILE_ANCHOR_PREFIXES):
        return f"{ref} hashes a whole file; anchor.v1 rows hash a unit, section, pointer, row or definition"
    return None


def fallback_normalized_lines(data):
    text = data.decode("utf-8")
    if "\r" in text:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return text, lines


def fallback_unique_yaml_loader():
    global _FALLBACK_YAML_LOADER
    if _FALLBACK_YAML_LOADER is not None:
        return _FALLBACK_YAML_LOADER
    import yaml

    class UniqueKeySafeLoader(yaml.SafeLoader):
        pass

    def construct_mapping(loader, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark, f"found duplicate key: {key}", key_node.start_mark)
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    UniqueKeySafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    _FALLBACK_YAML_LOADER = UniqueKeySafeLoader
    return _FALLBACK_YAML_LOADER


def fallback_markdown_headings(lines):
    try:
        from markdown_it import MarkdownIt
    except ImportError as exc:
        raise ValueError("section anchors need markdown-it-py") from exc
    source = "\n".join(lines) + "\n"
    if source not in _FALLBACK_MARKDOWN_HEADINGS:
        tokens = MarkdownIt("commonmark").parse(source)
        headings = []
        for position, token in enumerate(tokens):
            if token.type == "heading_open" and token.level == 0 and token.map and token.markup.startswith("#"):
                title = tokens[position + 1].content.strip() if position + 1 < len(tokens) else ""
                headings.append({"index": token.map[0], "level": int(token.tag[1]), "title": title})
        _FALLBACK_MARKDOWN_HEADINGS[source] = headings
    return _FALLBACK_MARKDOWN_HEADINGS[source]


def fallback_json_pointer(doc, pointer, ref):
    if not pointer.startswith("/"):
        raise ValueError(f"{ref}: a JSON pointer starts with '/'")
    node = doc
    for raw in pointer[1:].split("/"):
        if re.search(r"~(?![01])", raw):
            raise ValueError(f"{ref}: invalid '~' escape in pointer segment {raw!r}")
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict):
            if token not in node:
                raise ValueError(f"{ref}: JSON pointer segment {token!r} does not resolve")
            node = node[token]
        elif isinstance(node, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", token) or int(token) >= len(node):
                raise ValueError(f"{ref}: array index {token!r} is not a valid index")
            node = node[int(token)]
        else:
            raise ValueError(f"{ref}: JSON pointer segment {token!r} does not resolve")
    return node


class FallbackCommitAnchorResolver:
    def __init__(self, root: Path, commit: str) -> None:
        self.root = root
        self.commit = commit
        self._blobs: dict[str, bytes] = {}
        self._text: dict[str, tuple[str, list[str]]] = {}
        self._units: dict[str, dict[str, list[Any]]] = {}
        self._json: dict[str, Any] = {}
        self._jsonl: dict[str, list[dict[str, Any]]] = {}
        self._headings: dict[str, list[dict[str, Any]]] = {}

    def available(self):
        return subprocess.run(["git", "--no-optional-locks", "-C", str(self.root), "cat-file", "-e",
                               f"{self.commit}^{{commit}}"], capture_output=True, check=False).returncode == 0

    def read_bytes(self, rel_path: str) -> bytes:
        fallback_canonical_rel_path(rel_path)
        if rel_path not in self._blobs:
            listing = subprocess.run(["git", "--no-optional-locks", "-C", str(self.root),
                                      "ls-tree", "-z", self.commit, "--", rel_path],
                                     capture_output=True, check=False).stdout.split(b"\0")
            entry = next((item for item in listing if item.endswith(b"\t" + rel_path.encode())), None)
            if entry is None:
                raise ValueError(f"{rel_path} does not exist at {self.commit[:12]}")
            mode, kind, obj = entry.split(b"\t", 1)[0].split(b" ")
            if kind != b"blob" or mode == b"120000":
                raise ValueError(f"{rel_path} at {self.commit[:12]} is not a regular file")
            proc = subprocess.run(["git", "--no-optional-locks", "-C", str(self.root),
                                   "cat-file", "blob", obj.decode()], capture_output=True, check=False)
            if proc.returncode != 0:
                raise ValueError(f"{rel_path} cannot be read at {self.commit[:12]}")
            self._blobs[rel_path] = proc.stdout
        return self._blobs[rel_path]

    def text_lines(self, rel_path: str) -> tuple[str, list[str]]:
        if rel_path not in self._text:
            self._text[rel_path] = fallback_normalized_lines(self.read_bytes(rel_path))
        return self._text[rel_path]

    def text(self, rel_path: str) -> str:
        return self.text_lines(rel_path)[0]

    def units(self, rel_path: str) -> dict[str, list[Any]]:
        if rel_path not in self._units:
            import yaml
            found = {}
            for match in FALLBACK_PLAN_UNIT_FENCE_RE.finditer(self.text(rel_path)):
                block = match.group(1)
                if "plan_unit_id:" not in block:
                    continue
                data = yaml.load(block, Loader=fallback_unique_yaml_loader())
                if isinstance(data, dict) and data.get("plan_unit_id"):
                    found.setdefault(str(data["plan_unit_id"]), []).append(data)
            self._units[rel_path] = found
        return self._units[rel_path]

    def json_doc(self, rel_path: str):
        if rel_path not in self._json:
            self._json[rel_path] = fallback_strict_json_loads(self.text(rel_path))
        return self._json[rel_path]

    def jsonl_rows(self, rel_path: str) -> list[dict[str, Any]]:
        if rel_path not in self._jsonl:
            rows = []
            for line in self.text_lines(rel_path)[1]:
                if not line.strip():
                    continue
                row = fallback_strict_json_loads(line)
                if isinstance(row, dict):
                    rows.append(row)
            self._jsonl[rel_path] = rows
        return self._jsonl[rel_path]

    def section(self, ref: str, rel_path: str, value: str) -> str:
        lines = self.text_lines(rel_path)[1]
        if rel_path not in self._headings:
            self._headings[rel_path] = fallback_markdown_headings(lines)
        headings = self._headings[rel_path]
        path_titles = [part.strip() for part in value.split(" > ")]
        if any(not part for part in path_titles):
            raise ValueError(f"{ref}: blank heading title in section path")
        candidates = list(range(len(headings)))
        lower, upper = 0, len(lines)
        chosen = None
        for depth, title in enumerate(path_titles):
            hits = [pos for pos in candidates
                    if headings[pos]["title"] == title and lower <= headings[pos]["index"] < upper
                    and (chosen is None or headings[pos]["level"] > headings[chosen]["level"])]
            if len(hits) != 1:
                raise ValueError(f"{ref}: heading {title!r} occurs {len(hits)} times in {rel_path}; expected exactly 1")
            chosen = hits[0]
            lower = headings[chosen]["index"]
            level = headings[chosen]["level"]
            upper = next((later["index"] for later in headings[chosen + 1:] if later["level"] <= level), len(lines))
        block = list(lines[lower:upper])
        while block and not block[-1].strip():
            block.pop()
        return "\n".join(block)

    def content(self, ref: str) -> str:
        rel_path, kind, value = fallback_parse_anchor_ref(ref)
        if kind is None:
            data = self.read_bytes(rel_path)
            try:
                return data.decode("utf-8")
            except UnicodeDecodeError:
                return ""
        if kind == "unit":
            matches = self.units(rel_path).get(value, [])
            if len(matches) != 1:
                raise ValueError(f"{ref}: PlanUnit {value} occurs {len(matches)} times in {rel_path}; expected exactly 1")
            return fallback_canonical_json(matches[0])
        if kind == "section":
            return self.section(ref, rel_path, value)
        if kind == "json":
            return fallback_canonical_json(fallback_json_pointer(self.json_doc(rel_path), value, ref))
        if kind == "jsonl":
            field, sep, wanted = value.partition("=")
            if not sep or not field:
                raise ValueError(f"{ref}: jsonl anchors read jsonl=<field>=<value>")
            hits = [row for row in self.jsonl_rows(rel_path) if field in row and str(row[field]) == wanted]
            if len(hits) != 1:
                raise ValueError(f"{ref}: {len(hits)} rows of {rel_path} have {field}={wanted}; expected exactly 1")
            return fallback_canonical_json(hits[0])
        if kind == "jsonlset":
            field, sep, wanted = value.partition("=")
            if not sep or not field:
                raise ValueError(f"{ref}: jsonlset anchors read jsonlset=<field>=<value>")
            hits = []
            for row in self.jsonl_rows(rel_path):
                got = row.get(field)
                if ((isinstance(got, list) and wanted in [str(item) for item in got])
                        or (field in row and not isinstance(got, (list, dict)) and str(got) == wanted)):
                    hits.append(fallback_canonical_json(row))
            hits.sort()
            return "[" + ",".join(hits) + "]"
        raise ValueError(f"{ref}: pydef anchors need pm-audit-closure.py")

    def sha256(self, ref: str) -> str:
        rel_path, kind, _value = fallback_parse_anchor_ref(ref)
        if kind is None:
            return hashlib.sha256(self.read_bytes(rel_path)).hexdigest()
        return fallback_sha256_text(self.content(ref))


def fallback_audit_closure_module():
    module = type("FallbackAuditClosure", (), {})()
    module.ANCHOR_SCOPE = "anchor.v1"
    module.OPEN_STATUSES = {"blocked_requires_user_decision", "reopened"}
    module.ALLOWED_STATUSES = {"repaired", "false_positive", "explicitly_deferred", "source_lineage_only",
                               "not_for_plan", "stale_retired", "blocked_requires_user_decision", "reopened"}
    module.REAUDIT_RECORD_SCHEMA = "pm.audit_closure.reaudit_record.v1"
    module.REAUDIT_VERDICTS = {"supported", "resolved_differently", "superseded_by_later_closure", "not_supported"}
    module.REGISTRY_SELF_ANCHOR_SCOPE = "exclude_self.v1"
    module.sha256_text = fallback_sha256_text
    module.reaudit_record_sha256 = fallback_reaudit_record_sha256
    module.reaudit_record_shape_problems = fallback_reaudit_record_shape_problems
    module.strict_json_loads = fallback_strict_json_loads
    module.canonical_rel_path = fallback_canonical_rel_path
    module.ReceiptLedger = FallbackReceiptLedger
    return module


def load_audit_closure_module() -> Optional[Any]:
    global _AUDIT_CLOSURE_MODULE
    if _AUDIT_CLOSURE_MODULE is not False:
        return _AUDIT_CLOSURE_MODULE
    path = Path(__file__).with_name("pm-audit-closure.py")
    if not path.is_file():
        _AUDIT_CLOSURE_MODULE = fallback_audit_closure_module()
        return _AUDIT_CLOSURE_MODULE
    spec = importlib.util.spec_from_file_location("pm_audit_closure_for_land", path)
    if spec is None or spec.loader is None:
        _AUDIT_CLOSURE_MODULE = None
        return None
    module = importlib.util.module_from_spec(spec)
    saved_path, saved_bytecode = list(sys.path), sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    except Exception:
        _AUDIT_CLOSURE_MODULE = None
        return None
    finally:
        sys.path[:] = saved_path
        sys.dont_write_bytecode = saved_bytecode
    _AUDIT_CLOSURE_MODULE = module
    return module


def git_anchor_resolver(root: Path, commit: str) -> Optional[Any]:
    module = load_audit_closure_module()
    if module is None or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        return None
    if not hasattr(module, "CommitResolver"):
        return FallbackCommitAnchorResolver(root, commit)

    class GitAnchorResolver(module.CommitResolver):
        def __init__(self) -> None:
            super().__init__(root, commit)

    return GitAnchorResolver()


class BatchEvidence:
    def __init__(self, shared: Path, head: str, batch_start: str, own: Collection[str],
                 exports: Sequence[dict[str, Any]], previous_exports: Sequence[dict[str, Any]],
                 predecessor: Optional[str] = None):
        self.shared = shared
        self.head = head
        self.batch_start = batch_start
        self.predecessor = predecessor or batch_start
        self.own = frozenset(own)
        self.exports = list(exports or [])
        self.previous_exports = list(previous_exports or [])
        self._cache: dict[str, Any] = {}

    def export_report(self, command: str, previous: bool = False) -> Optional[dict[str, Any]]:
        matches = []
        for entry in (self.previous_exports if previous else self.exports):
            if export_entry_binds_command(entry, command):
                matches.append(entry.get("document") or {})
        if len(matches) != 1:
            return None
        document = matches[0]
        if document.get("timed_out") is True or document.get("error") is not None:
            return None
        if command == MIGRATION_EXPORT_COMMAND and strict_migration_export_failures(document) is None:
            return None
        report = document.get("report")
        return report if isinstance(report, dict) else None

    def export_failures(self, command: str, previous: bool = False) -> Optional[list[dict[str, Any]]]:
        key = ("export", command, previous)
        if key in self._cache:
            return self._cache[key]
        report = self.export_report(command, previous)
        failures = None
        if report is not None and isinstance(report.get("failures"), list):
            failures = [row for row in report["failures"] if isinstance(row, dict)]
        self._cache[key] = failures
        return failures

    def migration_export_failures(self, run: str, previous: bool = False) -> Optional[list[dict[str, Any]]]:
        key = ("migration_export", run, previous)
        if key in self._cache:
            return self._cache[key]
        report = self.export_report(MIGRATION_EXPORT_COMMAND, previous=previous)
        raw = report.get("failures") if report is not None else None
        failures = raw if isinstance(raw, list) else None
        self._cache[key] = failures
        return failures

    def registry_raw_lines(self, commit: str) -> dict[int, str]:
        key = ("registry_raw", commit)
        if key not in self._cache:
            raw = git_bytes_at(self.shared, commit, CLOSURE_REGISTRY)
            self._cache[key] = ({} if raw is None else
                                dict(enumerate(raw.decode("utf-8", errors="replace").split("\n"), 1)))
        return self._cache[key]

    def reaudit_record(self, commit: str, record_ref: str, closure_id: str, module: Any) -> Optional[dict[str, Any]]:
        key = ("reaudit_records", commit, record_ref)
        if key not in self._cache:
            raw = git_bytes_at(self.shared, commit, record_ref)
            records: Optional[dict[str, list[Any]]] = None
            if raw is not None:
                records = {}
                for text in raw.decode("utf-8", errors="replace").split("\n"):
                    if not text.strip():
                        continue
                    try:
                        record = module.strict_json_loads(text)
                    except Exception:
                        records = None
                        break
                    if not isinstance(record, dict):
                        records = None
                        break
                    records.setdefault(str(record.get("closure_id", "")), []).append(record)
            self._cache[key] = records
        records = self._cache[key]
        found = (records or {}).get(closure_id) or []
        return found[0] if len(found) == 1 else None

    def receipt_ledger(self, module: Any) -> Optional[Any]:
        if not valid_full_sha(self.head):
            return None
        key = ("receipt_ledger", self.head)
        if key not in self._cache:
            ledger_cls = getattr(module, "ReceiptLedger", None)
            self._cache[key] = ledger_cls(self.shared, at=self.head) if ledger_cls is not None else None
        return self._cache[key]

    def reaudit_dependency_snapshot_verified(self, successor: dict[str, Any], record: dict[str, Any],
                                             commit: str, module: Any) -> bool:
        deps = record.get("dependencies")
        snapshot = record.get("dependency_hashes_at_recheck")
        if (not isinstance(deps, list) or not deps or not all(isinstance(ref, str) for ref in deps)
                or len(set(deps)) != len(deps) or not isinstance(snapshot, dict)
                or set(snapshot) != set(deps)
                or not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
                           for value in snapshot.values())):
            return False
        hashes = successor.get("hashes") if isinstance(successor.get("hashes"), dict) else {}
        covered = set()
        for group in ("owner_evidence_hashes", "closure_evidence_hashes"):
            group_hashes = hashes.get(group)
            if group_hashes is None:
                continue
            if not isinstance(group_hashes, dict):
                return False
            for ref, value in group_hashes.items():
                if not isinstance(ref, str) or not isinstance(value, str) or snapshot.get(ref) != value:
                    return False
                covered.add(ref)
        if covered != set(snapshot):
            return False
        resolver_key = ("reaudit_anchor_resolver", commit)
        if resolver_key not in self._cache:
            self._cache[resolver_key] = git_anchor_resolver(self.shared, commit)
        resolver = self._cache[resolver_key]
        if resolver is None or not resolver.available():
            return False
        anchor_problem = getattr(module, "anchor_ref_problem", None)
        for ref in deps:
            problem = anchor_problem(ref) if callable(anchor_problem) else fallback_anchor_ref_problem(ref)
            if problem:
                return False
            try:
                current = resolver.sha256(ref)
            except Exception:
                return False
            if current != snapshot[ref]:
                return False
        return True

    def supersession_edge_verified(self, successor: dict[str, Any], target: dict[str, Any]) -> bool:
        module = load_audit_closure_module()
        if module is None:
            return False
        supersedes, reaudit = successor.get("supersedes"), successor.get("reaudit")
        if not isinstance(supersedes, dict) or not isinstance(reaudit, dict):
            return False
        line = supersedes.get("line")
        if type(line) is not int or line != target.get("_line") or line >= successor.get("_line", 0):
            return False
        if target.get("closure_id") != supersedes.get("closure_id") or target.get("finding_key") != successor.get("finding_key"):
            return False
        raw_line = self.registry_raw_lines(self.head).get(line)
        if raw_line is None or module.sha256_text(raw_line) != supersedes.get("row_sha256"):
            return False
        reaudit_id = reaudit.get("reaudit_id")
        if not reaudit_id or successor.get("closed_by_audit_id") != reaudit_id:
            return False
        hashes = successor.get("hashes") if isinstance(successor.get("hashes"), dict) else {}
        if hashes.get("hash_scope") != module.ANCHOR_SCOPE:
            return False
        record_ref = reaudit.get("record")
        if not isinstance(record_ref, str) or not record_ref.startswith("Plans/.audits/"):
            return False
        record = self.reaudit_record(self.head, record_ref, str(supersedes.get("closure_id")), module)
        if record is None:
            return False
        try:
            if module.reaudit_record_sha256(record) != reaudit.get("record_sha256"):
                return False
        except Exception:
            return False
        if module.reaudit_record_shape_problems(record):
            return False
        verdict = record.get("verdict")
        commit = record.get("recheck_commit")
        if (not isinstance(supersedes.get("closure_id"), str)
                or record.get("schema_id") != module.REAUDIT_RECORD_SCHEMA
                or record.get("reaudit_id") != reaudit_id
                or type(record.get("line")) is not int or record.get("line") != line
                or record.get("row_sha256") != supersedes.get("row_sha256")
                or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit)
                or reaudit.get("recheck_commit") != commit
                or verdict not in module.REAUDIT_VERDICTS or reaudit.get("outcome") != verdict):
            return False
        if subprocess.run(["git", "--no-optional-locks", "-C", str(self.shared), "cat-file", "-e",
                           f"{commit}^{{commit}}"], capture_output=True, check=False).returncode != 0:
            return False
        ledger = self.receipt_ledger(module)
        if ledger is None:
            return False
        adding, problem = ledger.check(record_ref, commit)
        if adding is None or problem is not None:
            return False
        if not self.reaudit_dependency_snapshot_verified(successor, record, commit, module):
            return False
        status, old_status = successor.get("closure_status"), target.get("closure_status")
        if verdict == "supported":
            return status == old_status
        if verdict == "resolved_differently":
            return (status == record.get("status_now") and status not in module.OPEN_STATUSES
                    and status != old_status and status in module.ALLOWED_STATUSES)
        if verdict == "not_supported":
            return status == "reopened"
        return False

    def verified_successor_leaf(self, row: dict[str, Any]) -> Optional[dict[str, Any]]:
        rows = self.registry_rows(self.head)
        current = row
        seen = {row.get("_line")}
        while True:
            claims = [candidate for candidate in rows
                      if isinstance(candidate.get("supersedes"), dict)
                      and candidate["supersedes"].get("line") == current.get("_line")
                      and type(candidate["supersedes"].get("line")) is int]
            verified = [candidate for candidate in claims if self.supersession_edge_verified(candidate, current)]
            if len(verified) != 1 or verified[0].get("_line") in seen:
                break
            current = verified[0]
            seen.add(current.get("_line"))
        return current if current is not row else None

    def aggregate_registry_problem(self, rows: dict[tuple[str, str], dict[str, Any]], previous: bool) -> Optional[str]:
        commit = self.predecessor if previous else self.head
        side = "the predecessor's" if previous else "this member's"
        by_line = {row["_line"]: row for row in self.registry_rows(commit)}
        for (closure_id, finding_key), row in sorted(rows.items()):
            line = row.get("line")
            registry_row = by_line.get(line) if type(line) is int else None
            if (registry_row is None or registry_row.get("closure_id") != closure_id
                    or registry_row.get("finding_key") != finding_key
                    or registry_match(self.registry_rows(commit), row) is not registry_row):
                return (f"{side} bound closure export puts reopened row {closure_id} {finding_key} at a different "
                        f"registry line ({line!r}) than the registry committed at {commit[:12]} holds it at")
        return None

    def pnc_stale_pins(self) -> frozenset[str]:
        if "pnc_stale" not in self._cache:
            doc = git_json_at(self.shared, self.head, PNC019_RECEIPT)
            hashes = doc.get("source_hashes") if isinstance(doc, dict) else None
            stale = set()
            if isinstance(hashes, dict):
                for path, recorded in hashes.items():
                    if not isinstance(path, str) or not isinstance(recorded, str):
                        continue
                    blob = git_bytes_at(self.shared, self.head, path)
                    if blob is not None and hashlib.sha256(blob).hexdigest().lower() != recorded.lower():
                        stale.add(path)
            self._cache["pnc_stale"] = frozenset(stale)
        return self._cache["pnc_stale"]

    def registry_rows(self, commit: str) -> list[dict[str, Any]]:
        key = ("registry", commit)
        if key not in self._cache:
            raw = git_bytes_at(self.shared, commit, CLOSURE_REGISTRY)
            rows = []
            if raw is not None:
                for line, text in enumerate(raw.decode("utf-8", errors="replace").split("\n"), 1):
                    if not text.strip():
                        continue
                    try:
                        row = json.loads(text)
                    except ValueError:
                        continue
                    if isinstance(row, dict):
                        row["_line"] = line
                        rows.append(row)
            self._cache[key] = rows
        return self._cache[key]

    def closure_stale_refs(self) -> dict[int, set[tuple[str, str]]]:
        if "stale_refs" not in self._cache:
            refs: dict[int, set[tuple[str, str]]] = {}
            for failure in self.export_failures("validate-audit-closure") or []:
                detail = failure.get("detail")
                if failure.get("error") != "audit_closure_validator_error" or not isinstance(detail, str):
                    continue
                match = CLOSURE_STALE_EXPORT_RE.match(detail)
                if match:
                    refs.setdefault(int(match.group("line")), set()).add((match.group("group"), match.group("ref")))
            self._cache["stale_refs"] = refs
        return self._cache["stale_refs"]

    def row_stale_refs(self, row: dict[str, Any]) -> set[str]:
        line = row.get("_line")
        if type(line) is not int:
            return set()
        hashes = row.get("hashes") if isinstance(row.get("hashes"), dict) else {}
        borrowed = set()
        for group, ref in self.closure_stale_refs().get(line, set()):
            pinned = hashes.get(group)
            if isinstance(pinned, dict) and ref in pinned:
                borrowed.add(evidence_file_path(ref))
        return borrowed

    def current_run_id(self) -> Optional[str]:
        if "current_run" not in self._cache:
            doc = git_json_at(self.shared, self.head, CURRENT_RUN_POINTER)
            run = doc.get("run_id") if isinstance(doc, dict) else None
            usable = isinstance(run, str) and bool(run) and "/" not in run and run not in {".", ".."}
            run_path = doc.get("run_path") if isinstance(doc, dict) else None
            consistent = usable and isinstance(run_path, str) and run_path == f"Plans/.plan_migration/{run}"
            self._cache["current_run"] = run if consistent else None
        return self._cache["current_run"]

    def touches_snapshot_doc(self) -> bool:
        if "snapshot_docs" not in self._cache:
            covered = set()
            run = self.current_run_id()
            if run:
                inventory = git_json_at(self.shared, self.head,
                                        f"Plans/.plan_migration/{run}/inventory.json")
                docs = inventory.get("docs") if isinstance(inventory, dict) else None
                if isinstance(docs, list):
                    covered = {row.get("path") for row in docs
                               if isinstance(row, dict) and isinstance(row.get("path"), str)
                               and row["path"].startswith("Plans/")}
            self._cache["snapshot_docs"] = bool(self.own & covered)
        return self._cache["snapshot_docs"]

    def closure_aggregate_bound(self, key: str, previous: bool = False) -> bool:
        parsed = split_batch_key(key)
        if parsed is None or (parsed[0], parsed[1]) not in CLOSURE_SUBCHECKS:
            return False
        if parsed[2] != "audit_closure_reopened_rows_present":
            return False
        failures = self.export_failures("validate-audit-closure", previous=previous)
        if failures is None:
            return False
        matches = [row for row in failures if row.get("error") == "audit_closure_reopened_rows_present"]
        return len(matches) == 1 and export_failure_key(parsed[0], parsed[1], matches[0]) == key

    def closure_aggregate_key(self, check: str, subcheck: str, previous: bool = False) -> Optional[str]:
        failures = self.export_failures("validate-audit-closure", previous=previous)
        if failures is None:
            return None
        hits = [row for row in failures if row.get("error") == "audit_closure_reopened_rows_present"]
        return export_failure_key(check, subcheck, hits[0]) if len(hits) == 1 else None

    def closure_comparison(self) -> tuple[str, list[str]]:
        if "closure_comparison" in self._cache:
            return self._cache["closure_comparison"]
        now_failures = self.export_failures("validate-audit-closure")
        old_failures = self.export_failures("validate-audit-closure", previous=True)
        if now_failures is None or old_failures is None:
            result = ("unbound", [])
            self._cache["closure_comparison"] = result
            return result
        now_rows, now_err = reopened_export_rows(now_failures, "this member's")
        old_rows, old_err = reopened_export_rows(old_failures, "the predecessor's")
        if now_err is not None or old_err is not None:
            reasons = [err for err in (old_err, now_err) if err is not None]
            result = ("invalid", reasons)
            self._cache["closure_comparison"] = result
            return result
        if now_rows is None or old_rows is None:
            result = ("unbound", [])
            self._cache["closure_comparison"] = result
            return result
        registry_reasons = [why for why in (self.aggregate_registry_problem(old_rows, previous=True),
                                            self.aggregate_registry_problem(now_rows, previous=False))
                            if why is not None]
        if registry_reasons:
            result = ("invalid", registry_reasons)
            self._cache["closure_comparison"] = result
            return result
        reasons = []
        rule_counts = Counter()
        for key in sorted(set(old_rows) - set(now_rows)):
            row = old_rows[key]
            reasons.append("a reopened closure row present in the predecessor's bound export is gone from this member's "
                           f"bound export: {row.get('closure_id')} {row.get('finding_key')}")
        for key in sorted(set(now_rows) - set(old_rows)):
            row = now_rows[key]
            ok, why = self.reopened_row_excused(row)
            if ok:
                rule_counts[why] += 1
            else:
                reasons.append(why)
        self._cache["closure_rule_counts"] = dict(rule_counts)
        result = ("invalid" if reasons else "excused", reasons)
        self._cache["closure_comparison"] = result
        return result

    def closure_excuse_summary(self) -> str:
        counts = self._cache.get("closure_rule_counts") or {}
        parts = []
        if counts.get("pnc019"):
            parts.append(f"{counts['pnc019']} PNC-019")
        if counts.get("own-edit staleness"):
            parts.append(f"{counts['own-edit staleness']} own-edit staleness")
        return f" ({', '.join(parts)})" if parts else ""

    def reopened_row_excused(self, export_row: dict[str, Any]) -> tuple[bool, str]:
        member_row = registry_match(self.registry_rows(self.head), export_row)
        if member_row is None:
            return False, ("a newly reopened closure row has no matching row in this member's registry: "
                           f"{export_row.get('closure_id')} {export_row.get('finding_key')}")
        exported_line = export_row.get("line")
        if type(exported_line) is not int or exported_line != member_row.get("_line"):
            return False, ("a newly reopened closure row sits at a different registry line in the bound export "
                           f"({exported_line!r}) than in this member's registry ({member_row.get('_line')!r}): "
                           f"{export_row.get('closure_id')} {export_row.get('finding_key')}")
        leaf = self.verified_successor_leaf(member_row)
        if isinstance(leaf, dict) and leaf.get("closure_status") in OPEN_CLOSURE_STATUSES:
            leaf = None
        trace_rows = [leaf] if isinstance(leaf, dict) else [member_row]
        refs = set()
        export_stale_refs = set()
        reported_rows = []
        for row in trace_rows:
            refs.update(registry_reference_paths(row))
            borrowed = self.row_stale_refs(row)
            export_stale_refs.update(borrowed)
            if borrowed:
                reported_rows.append(row)
        refs.update(export_stale_refs)
        pnc_hits = sorted(ref for ref in refs if ref in self.own and ref in self.pnc_stale_pins())
        if pnc_hits:
            return True, "pnc019"
        batch_start_row = registry_match(self.registry_rows(self.batch_start), export_row)
        already = isinstance(batch_start_row, dict) and batch_start_row.get("closure_status") == "reopened"
        if not already:
            return False, ("a newly reopened closure row has no PNC-019 trace to a file this landing touched: "
                           f"{export_row.get('closure_id')} {export_row.get('finding_key')}")
        stale_hits = sorted(ref for ref in export_stale_refs if ref in self.own)
        if not stale_hits:
            unreported = [row for row in trace_rows if not any(row is seen for seen in reported_rows)]
            if unreported:
                stale_hits = self.registry_staleness_hits(unreported)
        if stale_hits:
            return True, "own-edit staleness"
        return False, ("a closure row already reopened at the batch-start is stale on no file this landing touched: "
                       f"{export_row.get('closure_id')} {export_row.get('finding_key')}")

    def committed_tree_entries(self, commit: str, paths: Collection[str]) -> Optional[dict[str, tuple[str, str]]]:
        if not valid_full_sha(commit):
            return None
        by_depth: dict[int, set[str]] = {}
        for path in paths:
            parts = path.split("/")
            for end in range(1, len(parts) + 1):
                prefix = "/".join(parts[:end])
                by_depth.setdefault(end - 1, set()).add(prefix)
        entries: dict[str, tuple[str, str]] = {}
        for depth in sorted(by_depth):
            ordered = sorted(by_depth[depth])
            for start in range(0, len(ordered), 200):
                chunk = ordered[start:start + 200]
                proc = subprocess.run(["git", "--no-optional-locks", "-C", str(self.shared),
                                       "ls-tree", "-z", commit, "--", *chunk], capture_output=True, check=False)
                if proc.returncode != 0:
                    return None
                for item in proc.stdout.split(b"\0"):
                    if b"\t" not in item:
                        continue
                    meta, name = item.split(b"\t", 1)
                    parts = meta.split(b" ")
                    if len(parts) >= 2:
                        entries[name.decode()] = (parts[0].decode(), parts[1].decode())
        return entries

    def reaudit_records_free_of_registry_semantics(self, record_ref: str,
                                                   module: Any) -> Optional[dict[str, dict[str, Any]]]:
        key = ("reaudit_registry_free_records", self.head, record_ref)
        if key in self._cache:
            return self._cache[key]
        result: Optional[dict[str, dict[str, Any]]] = None
        ledger = self.receipt_ledger(module)
        if ledger is not None:
            adding, problem = ledger.added(record_ref)
            if adding is not None and problem is None and valid_full_sha(adding):
                raw = git_bytes_at(self.shared, adding, record_ref)
                if raw is not None:
                    try:
                        text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
                    except UnicodeDecodeError:
                        text = None
                    if text is not None:
                        records: dict[str, dict[str, Any]] = {}
                        dep_paths: set[str] = {CLOSURE_REGISTRY}
                        ok = True
                        for line in text.split("\n"):
                            if not line.strip():
                                continue
                            try:
                                record = module.strict_json_loads(line)
                            except Exception:
                                ok = False
                                break
                            if not isinstance(record, dict):
                                ok = False
                                break
                            closure_id = str(record.get("closure_id", ""))
                            if closure_id in records:
                                ok = False
                                break
                            records[closure_id] = record
                            deps = record.get("dependencies")
                            snap = record.get("dependency_hashes_at_recheck")
                            if (not isinstance(deps, list) or not all(isinstance(item, str) for item in deps)
                                    or not isinstance(snap, dict)
                                    or not all(isinstance(k, str) and isinstance(v, str) for k, v in snap.items())):
                                ok = False
                                break
                            for ref in (*deps, *snap.keys()):
                                dep_path = evidence_file_path(ref)
                                try:
                                    module.canonical_rel_path(dep_path)
                                except Exception:
                                    ok = False
                                    break
                                if dep_path == CLOSURE_REGISTRY or re.search(r":\d+(?:-\d+)?$", dep_path):
                                    ok = False
                                    break
                                dep_paths.add(dep_path)
                            if not ok:
                                break
                            if "owner_decision" not in record:
                                reviews = record.get("reviews")
                                if not isinstance(reviews, dict):
                                    ok = False
                                    break
                                for who in ("sol", "astra"):
                                    review = reviews.get(who)
                                    if review is not None and (
                                            not isinstance(review, dict)
                                            or bool({"split_packet_path", "split_packet_sha256"} & set(review))):
                                        ok = False
                                        break
                                if not ok:
                                    break
                        if ok:
                            head_entries = self.committed_tree_entries(self.head, dep_paths)
                            adding_entries = (head_entries if adding == self.head
                                              else self.committed_tree_entries(adding, dep_paths))
                            reg_entry = (head_entries or {}).get(CLOSURE_REGISTRY)
                            if (head_entries is not None and adding_entries is not None
                                    and reg_entry is not None and reg_entry[0] != "120000" and reg_entry[1] == "blob"
                                    and all(mode != "120000" for mode, _ in head_entries.values())
                                    and all(mode != "120000" for mode, _ in adding_entries.values())):
                                result = records
        self._cache[key] = result
        return result

    def reaudit_free_of_registry_semantics(self, row: dict[str, Any], module: Any) -> bool:
        if module is None or not valid_full_sha(self.head):
            return False
        reaudit = row.get("reaudit")
        supersedes = row.get("supersedes")
        if not isinstance(reaudit, dict) or not isinstance(supersedes, dict):
            return False
        record_ref = reaudit.get("record")
        target_id = supersedes.get("closure_id")
        if (not isinstance(record_ref, str) or not record_ref.startswith("Plans/.audits/")
                or not isinstance(target_id, str)):
            return False
        try:
            module.canonical_rel_path(record_ref)
        except Exception:
            return False
        hashes = row.get("hashes") if isinstance(row.get("hashes"), dict) else {}
        for group in ("owner_evidence_hashes", "closure_evidence_hashes"):
            values = hashes.get(group)
            if isinstance(values, dict) and any(evidence_file_path(ref) == CLOSURE_REGISTRY for ref in values):
                return False
        records = self.reaudit_records_free_of_registry_semantics(record_ref, module)
        if records is None:
            return False
        record = records.get(target_id)
        if record is None:
            return False
        try:
            return module.reaudit_record_sha256(record) == reaudit.get("record_sha256")
        except Exception:
            return False

    def registry_staleness_hits(self, rows: Sequence[dict[str, Any]]) -> list[str]:
        hits = set()
        resolver = None
        resolver_ready = False
        module = load_audit_closure_module()
        anchor_scope = getattr(module, "ANCHOR_SCOPE", "anchor.v1")
        for row in rows:
            hashes = row.get("hashes") if isinstance(row.get("hashes"), dict) else {}
            scope = hashes.get("hash_scope")
            if scope not in (None, anchor_scope):
                continue
            if "registry_self_anchor" in hashes or "registry_batch_anchor" in hashes:
                continue
            if ("reaudit" in row or "supersedes" in row) and not self.reaudit_free_of_registry_semantics(row, module):
                continue
            for group in ("owner_evidence_hashes", "closure_evidence_hashes"):
                values = hashes.get(group)
                if not isinstance(values, dict):
                    continue
                for ref, recorded in values.items():
                    if not isinstance(ref, str) or not isinstance(recorded, str):
                        continue
                    path = evidence_file_path(ref)
                    if path not in self.own or path == CLOSURE_REGISTRY:
                        continue
                    if scope == anchor_scope and "#" not in ref and re.search(r":\d+(?:-\d+)?$", ref):
                        continue
                    if scope is None or "#" not in ref:
                        entries = self.committed_tree_entries(self.head, [path])
                        entry = (entries or {}).get(path)
                        if (entries is None or entry is None or entry[1] != "blob"
                                or any(mode == "120000" for mode, _ in entries.values())):
                            continue
                        blob = git_bytes_at(self.shared, self.head, path)
                        if blob is not None and hashlib.sha256(blob).hexdigest() != recorded:
                            hits.add(path)
                        continue
                    if not resolver_ready:
                        resolver = git_anchor_resolver(self.shared, self.head)
                        resolver_ready = True
                    if resolver is None:
                        continue
                    try:
                        current = resolver.sha256(ref)
                    except Exception:
                        continue
                    if current != recorded:
                        hits.add(path)
        return sorted(hits)

    def has_export_command(self, command: str, previous: bool = False) -> bool:
        return any(export_entry_binds_command(entry, command)
                   for entry in (self.previous_exports if previous else self.exports))

    def snapshot_key_export_state(self, key: str, previous: bool = False) -> str:
        parsed = split_batch_key(key)
        if parsed is None or CURRENT_RUN_POINTER in self.own or not self.touches_snapshot_doc():
            return "ambiguous"
        check, subcheck, error, path = parsed
        run = self.current_run_id()
        if not run:
            return "ambiguous"
        failures = self.migration_export_failures(run, previous=previous)
        if failures is None:
            return "ambiguous"
        if error == "historical_successor_terminal_current_snapshot_invalid":
            if (check, subcheck) not in HISTORICAL_SNAPSHOT_SUBCHECKS:
                return "ambiguous"
            matches = [row for row in failures if export_failure_key(check, subcheck, row) == key]
            if not matches:
                return "absent"
            if len(matches) == 1 and matches[0].get("terminal_run_id") == run:
                return "present"
            return "ambiguous"
        if SNAPSHOT_EXACT_RE.match(error or ""):
            if check != "plan-migration-validate" or subcheck != "":
                return "ambiguous"
            artifact = SNAPSHOT_EXACT_ARTIFACTS.get(error)
            if artifact is None or path != f"Plans/.plan_migration/{run}/{artifact}":
                return "ambiguous"
            direct = [row for row in failures if row.get("error") == error]
            if (key.rpartition("|")[2] != "-"
                    or any(set(row) != {"path", "error"} or row.get("path") != path for row in direct)):
                return "ambiguous"
            terminal = sum(row["terminal_failure_errors"].count(error) for row in failures
                           if row.get("error") == "historical_successor_terminal_current_snapshot_invalid"
                           and row.get("terminal_run_id") == run
                           and isinstance(row.get("terminal_failure_errors"), list))
            if len(direct) > 1 or terminal > 1:
                return "ambiguous"
            by_direct = len(direct) == 1 and export_failure_key(check, subcheck, direct[0]) == key
            by_terminal = terminal == 1 and key.rpartition("|")[2] == "-"
            return "present" if (by_direct or by_terminal) else "absent"
        return "ambiguous"

    def snapshot_key_excused(self, key: str, previous: bool = False) -> bool:
        if self.export_failures("validate-plan-migration", previous=False) is None:
            return False
        if self.snapshot_key_export_state(key, previous=previous) != "present":
            return False
        if (self.has_export_command("validate-plan-migration", previous=not previous)
                and self.snapshot_key_export_state(key, previous=not previous) != "absent"):
            return False
        parsed = split_batch_key(key)
        if parsed is not None and SNAPSHOT_EXACT_RE.match(parsed[2] or ""):
            claimed = self._cache.setdefault(("snapshot_exact_claimed", previous), {})
            return claimed.setdefault((parsed[2], parsed[3]), key) == key
        return True


def reopened_export_rows(failures: list[dict[str, Any]],
                         label: str = "bound") -> tuple[Optional[dict[tuple[str, str], dict[str, Any]]], Optional[str]]:
    hits = [row for row in failures if row.get("error") == "audit_closure_reopened_rows_present"]
    if not hits:
        return {}, None
    if len(hits) != 1 or not isinstance(hits[0].get("rows"), list):
        return None, None
    hit = hits[0]
    if "row_count" in hit:
        row_count = hit.get("row_count")
        if type(row_count) is not int or row_count != len(hit["rows"]):
            return None, (f"{label} bound closure export truncated audit_closure_reopened_rows_present "
                          f"({len(hit['rows'])} of {row_count} rows listed)")
    if not hit["rows"]:
        return None, f"{label} bound closure export has an audit_closure_reopened_rows_present aggregate with no rows"
    if hit.get("path") != CLOSURE_REGISTRY or not set(hit) <= {"error", "path", "rows", "row_count"}:
        return None, (f"{label} bound closure export has an audit_closure_reopened_rows_present aggregate that is not "
                      f"the registry's ({hit.get('path')!r}, fields {sorted(hit)})")
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for row in hit["rows"]:
        if not isinstance(row, dict) or not isinstance(row.get("closure_id"), str) or not isinstance(row.get("finding_key"), str):
            return None, None
        key = (row["closure_id"], row["finding_key"])
        if key in rows:
            return None, None
        rows[key] = row
    return rows, None


def registry_match(rows: Sequence[dict[str, Any]], export_row: dict[str, Any]) -> Optional[dict[str, Any]]:
    matches = [row for row in rows
               if row.get("closure_id") == export_row.get("closure_id")
               and row.get("finding_key") == export_row.get("finding_key")]
    return matches[0] if len(matches) == 1 else None


def registry_reference_paths(row: Optional[dict[str, Any]]) -> set[str]:
    if not isinstance(row, dict):
        return set()
    refs = set()
    for field in ("owner_docs", "closure_evidence"):
        values = row.get(field)
        if isinstance(values, list):
            refs.update(evidence_file_path(value) for value in values)
    hashes = row.get("hashes") if isinstance(row.get("hashes"), dict) else {}
    for group in ("owner_evidence_hashes", "closure_evidence_hashes"):
        values = hashes.get(group)
        if isinstance(values, dict):
            refs.update(evidence_file_path(value) for value in values)
    refs.discard("")
    return refs


def report_buckets(report: dict[str, Any]) -> dict[str, int]:
    """Every bucket this report counted or held gone, minus the run-gates copies a complete twin judged.

    A gone bucket is a count of zero. A copy the report paired with an audit-governance twin is left to the twin,
    exactly as `pm-landing-check.py` leaves it out of its own bucket counts.
    """
    pairs = report.get("pairs") or {}
    counts: dict[str, int] = {}
    for bucket, count in (report.get("bucket_counts") or {}).items():
        pieces = bucket.split("|", 2)
        if len(pieces) >= 2 and (pieces[0], pieces[1] or "-") in pairs:
            continue
        counts[bucket] = int(count)
    for bucket in report.get("gone_ids") or []:
        pieces = bucket.split("|", 2)
        if len(pieces) >= 2 and (pieces[0], pieces[1] or "-") in pairs:
            continue
        counts.setdefault(bucket, 0)
    return counts


DIFFERENCE_PRINT_CAP = 50


def excused_count_line(counts: Counter) -> str:
    parts = []
    if counts.get("own-file staleness"):
        buckets = counts.get("own-file staleness buckets", 0)
        parts.append(f"{counts['own-file staleness']} own-file staleness in {buckets} "
                     f"bucket{'s' if buckets != 1 else ''}")
    for rule in EXCUSE_RULES[1:]:
        if counts.get(rule):
            parts.append(f"{counts[rule]} {rule}")
    return "excused rows: " + (", ".join(parts) if parts else "none")


def extra_difference_lines(differences: Sequence[tuple[str, str]]) -> list[str]:
    if len(differences) <= 1:
        return []
    lines = [f"{len(differences)} differences; the first decides"]
    for code, message in differences[1:DIFFERENCE_PRINT_CAP]:
        lines.append(f"TRIGGER {code}: {message}.")
    hidden = len(differences) - DIFFERENCE_PRINT_CAP
    if hidden > 0:
        lines.append(f"{hidden} more difference{'s' if hidden != 1 else ''}")
    return lines


def strict_difference(report: dict[str, Any], rows: Optional[dict[str, Any]], previous: dict[str, Any],
                      previous_rows: Optional[dict[str, Any]], own: Collection[str],
                      total: int, drift_standing: bool = False,
                      batch_evidence: Optional[BatchEvidence] = None) -> Optional[tuple[str, str]]:
    """Why this member's report is not the previous member's: the first difference, or None when it is.

    For member N of `total`, N >= 2: the two JSON reports must agree in every subcheck total, every bucket count,
    every row key wherever both row reports are complete, and every subcheck's known/sampled status. The one allowed
    difference is governance staleness in buckets that name a file this member's own branch touched, fully printed in
    this member's report. A subcheck that is a permanent sample is compared on its total only, and only when the
    producer positively identified a validator without a complete export, it is sampled the same way in both reports,
    and its total is unchanged. Anything else judges this landing alone.
    """
    differences = strict_differences(report, rows, previous, previous_rows, own, total, drift_standing,
                                   batch_evidence)
    return differences[0] if differences else None


def strict_differences(report: dict[str, Any], rows: Optional[dict[str, Any]], previous: dict[str, Any],
                       previous_rows: Optional[dict[str, Any]], own: Collection[str],
                       total: int, drift_standing: bool = False,
                       batch_evidence: Optional[BatchEvidence] = None,
                       excused_lines: Optional[list[str]] = None,
                       excused_counts: Optional[Counter] = None) -> list[tuple[str, str]]:
    where = member_place(total - 2, total)
    if excused_counts is None:
        excused_counts = Counter()
    now_totals, old_totals = report.get("totals") or {}, previous.get("totals") or {}
    if report.get("ids_unread") or previous.get("ids_unread"):
        return [("batch_counts_unknown", "the gone ids, subcheck totals or bucket counts of one of the two reports do "
                                         "not add up, so what moved cannot be told")]
    if (report.get("pairs") or {}) != (previous.get("pairs") or {}):
        return [("batch_mapping_unreadable", "the two reports pair different validators, so which rows are compared "
                                             "is not known")]
    differences: list[tuple[str, str]] = []
    closure_reasons_emitted = False
    own_set = frozenset(own)
    now_buckets, old_buckets = report_buckets(report), report_buckets(previous)
    buckets_by_subcheck: dict[str, set[str]] = {}
    for bucket in now_buckets:
        buckets_by_subcheck.setdefault(subcheck_of(bucket), set()).add(bucket)
    for bucket in old_buckets:
        buckets_by_subcheck.setdefault(subcheck_of(bucket), set()).add(bucket)
    for name in sorted(set(now_totals) | set(old_totals)):
        check, _, subcheck = name.partition("/")
        if name not in now_totals:
            differences.append(("batch_status_differs", f"{name} is in {where} and not in this landing's report"))
            continue
        if name not in old_totals:
            differences.append(("batch_status_differs", f"{name} is in this landing's report and not in {where}"))
            continue
        if now_totals[name] is None or old_totals[name] is None:
            side = "this landing's report" if now_totals[name] is None else where
            differences.append(("batch_counts_unknown", f"{name} timed out in {side}, so its count is not known"))
            continue
        if (check, subcheck) in (report.get("pairs") or {}):
            # A run-gates copy judged by its complete audit-governance twin is compared under the twin's name.
            continue
        # An export that failed leaves what the check could key unknown, whatever the row report says (R4-B1).
        export_failed = False
        for side, doc in (("this landing's report", report), (where, previous)):
            if (check, subcheck) in (doc.get("export_failed") or set()):
                differences.append(("batch_counts_unknown",
                                    f"{name}'s export did not complete in {side}, or what it runs could "
                                    "not be read, so its counts are not known"))
                export_failed = True
                break
        if export_failed:
            continue
        entry_now, entry_old = row_entry(rows, name), row_entry(previous_rows, name)
        if entry_now is None or entry_old is None:
            side = "this landing's report" if entry_now is None else where
            differences.append(("batch_status_differs",
                                f"{name} has no row report entry in {side}, so its rows cannot be read"))
            continue
        complete_now, complete_old = bool(entry_now.get("complete")), bool(entry_old.get("complete"))
        if complete_now != complete_old:
            full, sampled = (("this landing's report", where) if complete_now
                             else (where, "this landing's report"))
            differences.append(("batch_status_differs",
                                f"{name} printed every row in {full} and only a sample in {sampled}, so "
                                "its rows are not the same set"))
            continue
        if not complete_now:
            not_permanent = False
            for side, doc in (("this landing's report", report), (where, previous)):
                if (check, subcheck) not in (doc.get("permanent") or set()):
                    differences.append(("batch_counts_unknown",
                                        f"{name} is compared by its total only in {side}, and no producer named a validator that "
                                        "writes no complete export, so its counts are not known"))
                    not_permanent = True
                    break
            if not_permanent:
                continue
            now_sample = (report.get("samples") or {}).get((check, subcheck))
            old_sample = (previous.get("samples") or {}).get((check, subcheck))
            if now_sample != old_sample:
                differences.append(("batch_status_differs",
                                    f"{name} was sampled differently in {where} ({old_sample}) and this "
                                    f"landing's report ({now_sample}), so its total is not the same "
                                    "comparison"))
                continue
            if now_totals[name] != old_totals[name]:
                differences.append(("batch_totals_differ",
                                    f"{name}'s total changed from {old_totals[name]} to {now_totals[name]} "
                                    f"between {where} and this landing's report, and it is compared by its "
                                    "total only"))
            continue
        now_keys, old_keys = row_keys(entry_now), row_keys(entry_old)
        if sum(now_keys.values()) != now_totals[name] or sum(old_keys.values()) != old_totals[name]:
            # `write_row_report` writes `complete: true` only with one row per counted failure, so a row report that
            # does not add up is corrupt: its rows are not known, never a comparison (review R7-N2).
            differences.append(("batch_counts_unknown",
                                f"{name}'s row report does not add up to its total in this landing's report "
                                f"({sum(now_keys.values())} rows of {now_totals[name]}) or in {where} "
                                f"({sum(old_keys.values())} rows of {old_totals[name]}), so its rows are not known"))
            continue
        gone, added = old_keys - now_keys, now_keys - old_keys
        old_rows, now_rows = rows_by_key(entry_old), rows_by_key(entry_now)
        excused_gone, excused_added = set(), set()
        reported_gone, reported_added = set(), set()
        closure_consistent = True
        if batch_evidence is not None and (check, subcheck) in CLOSURE_SUBCHECKS:
            closure_error = "audit_closure_reopened_rows_present"
            changed_closure = {a_key for a_key in set(gone) | set(added)
                               if (split_batch_key(a_key) or (None, None, "", None))[2] == closure_error}
            exports_bound = (batch_evidence.export_failures("validate-audit-closure", previous=True) is not None
                             and batch_evidence.export_failures("validate-audit-closure", previous=False) is not None)
            if changed_closure:
                old_export_key = batch_evidence.closure_aggregate_key(check, subcheck, previous=True)
                now_export_key = batch_evidence.closure_aggregate_key(check, subcheck, previous=False)
                old_closure = Counter({a_key: count for a_key, count in old_keys.items()
                                       if (split_batch_key(a_key) or (None, None, "", None))[2] == closure_error})
                now_closure = Counter({a_key: count for a_key, count in now_keys.items()
                                       if (split_batch_key(a_key) or (None, None, "", None))[2] == closure_error})
                closure_consistent = (not exports_bound or (old_export_key is None and now_export_key is None)
                                      or (old_export_key != now_export_key
                                      and old_closure == (Counter({old_export_key: 1}) if old_export_key else Counter())
                                      and now_closure == (Counter({now_export_key: 1}) if now_export_key else Counter())))
                if not closure_consistent:
                    differences.append(("batch_rows_differ",
                                        f"{name}'s row report contradicts the bound validate-audit-closure export: "
                                        f"the predecessor export aggregate key is {old_export_key or 'absent'} and this "
                                        f"member's is {now_export_key or 'absent'}"))
        if batch_evidence is not None:
            closure_keys = {a_key for a_key in set(gone) | set(added)
                            if (split_batch_key(a_key) or (None, None, "", None))[2] == "audit_closure_reopened_rows_present"}
            closure_keys = ({a_key for a_key in closure_keys & set(added) if batch_evidence.closure_aggregate_bound(a_key)}
                            | {a_key for a_key in closure_keys & set(gone)
                               if batch_evidence.closure_aggregate_bound(a_key, previous=True)})
            if closure_keys and closure_consistent:
                closure_state, closure_reasons = batch_evidence.closure_comparison()
                closure_single = all(old_keys[a_key] <= 1 and now_keys[a_key] <= 1 for a_key in closure_keys)
                if closure_state == "excused" and closure_single:
                    excused_gone.update(closure_keys & set(gone))
                    excused_added.update(closure_keys & set(added))
                    summary = batch_evidence.closure_excuse_summary()
                    for a_key in sorted(closure_keys & (set(gone) | set(added))):
                        excused_counts["reopened closure-row"] += 1
                        if excused_lines is not None:
                            excused_lines.append(f"excused by the reopened closure-row rule{summary}: {a_key}")
                elif closure_state == "invalid":
                    reported_gone.update(closure_keys & set(gone))
                    reported_added.update(closure_keys & set(added))
                    if not closure_reasons_emitted:
                        for reason in closure_reasons:
                            differences.append(("batch_rows_differ", reason))
                        closure_reasons_emitted = True
            for a_key in sorted(added):
                if now_keys[a_key] <= 1 and batch_evidence.snapshot_key_excused(a_key):
                    excused_added.add(a_key)
                    excused_counts["snapshot-lag"] += 1
                    if excused_lines is not None:
                        excused_lines.append(f"excused by the snapshot-lag rule: {a_key}")
            for a_key in sorted(gone):
                if old_keys[a_key] <= 1 and batch_evidence.snapshot_key_excused(a_key, previous=True):
                    excused_gone.add(a_key)
                    excused_counts["snapshot-lag"] += 1
                    if excused_lines is not None:
                        excused_lines.append(f"excused by the snapshot-lag rule: {a_key}")
        own_file_buckets: dict[str, tuple[int, set[str]]] = {}
        for changed, side_rows, excused_side, reported_side, gone_side in (
                (gone, old_rows, excused_gone, reported_gone, True), (added, now_rows, excused_added, reported_added, False)):
            for a_row in sorted(changed):
                if a_row in excused_side or a_row in reported_side:
                    continue
                occurrences = changed[a_row]
                if excused_key_rows(side_rows.get(a_row), own_set):
                    count, names = own_file_buckets.get(bucket_of_key(a_row), (0, set()))
                    named = {named_path for row in side_rows.get(a_row) or [] for named_path in row.get("names") or []
                             if isinstance(named_path, str)}
                    own_file_buckets[bucket_of_key(a_row)] = (count + occurrences, names | named)
                    excused_counts["own-file staleness"] += occurrences
                    continue
                if drift_standing and drift_standing_key(a_row):
                    excused_counts["DRIFT-STANDING"] += occurrences
                    if excused_lines is not None:
                        excused_lines.extend([f"excused by the DRIFT-STANDING rule: {a_row}"] * occurrences)
                    continue
                if gone_side:
                    differences.append(("batch_rows_differ",
                                        f"a row {where} has is gone here, and it is not governance staleness on a "
                                        f"file this landing touched: {a_row}"))
                else:
                    differences.append(("batch_rows_differ",
                                        f"a new row is not governance staleness on a file this landing touched: "
                                        f"{a_row}"))
        excused_counts["own-file staleness buckets"] += len(own_file_buckets)
        if excused_lines is not None:
            for bucket, (count, names) in sorted(own_file_buckets.items()):
                excused_lines.append(f"excused by the own-file staleness rule: {name} bucket {bucket}: {count} "
                                     f"row{'s' if count != 1 else ''} naming {', '.join(sorted(names))}")
        now_total_only = (check, subcheck) in (report.get("partial") or set())
        old_total_only = (check, subcheck) in (previous.get("partial") or set())
        seen_buckets = set(buckets_by_subcheck.get(name, ()))
        seen_buckets |= {bucket_of_key(a_row) for a_row in set(now_keys) | set(old_keys)}
        expected = old_totals[name] + sum(added.values()) - sum(gone.values())
        if now_totals[name] != expected:
            differences.append(("batch_totals_differ",
                                f"{name}'s total is {now_totals[name]} but the rows {where} and this report "
                                f"show {expected}"))
        # A subcheck the batch-start baseline sampled is compared by its total only, so `pm-landing-check.py` counts
        # no buckets for it while this run's row report can still print every row: the keys above are the comparison
        # there, never the absent counts (round-6 case; review ASTRA A2-2). It must be the same status in both
        # reports: one report comparing by total while the other prints every row is a status difference (R7-N1).
        if now_total_only != old_total_only:
            side = "this landing's report" if now_total_only else where
            differences.append(("batch_status_differs",
                                f"{name} is compared by its total only in {side} and by every row in the "
                                "other, so its known status is not the same"))
            continue
        if now_total_only:
            continue
        # Every bucket count must be the previous report's, moved only by the rows this rule just excused: a count
        # that changed for another reason is a difference the row keys alone would hide (review ASTRA A2-2).
        went_by_bucket = bucket_totals(gone)
        came_by_bucket = bucket_totals(added)
        for bucket in sorted(seen_buckets):
            expected = old_buckets.get(bucket, 0) + came_by_bucket.get(bucket, 0) - went_by_bucket.get(bucket, 0)
            if now_buckets.get(bucket, 0) != expected:
                differences.append(("batch_buckets_differ",
                                    f"bucket {bucket} is counted as {now_buckets.get(bucket, 0)} here and "
                                    f"{old_buckets.get(bucket, 0)} in {where}, and the rows added or gone do not account for the "
                                    "difference"))
    return differences


HOLDER_LINE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_-]*)\s*:\s*(.*?)\s*$")
HOLDER_TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
HOLDER_CLOCK_KEYS = frozenset({"time", "utc", "updated", "renewed", "timestamp", "heartbeat"})
HOLDER_PROGRESS_KEYS = HOLDER_CLOCK_KEYS | {"batch-landing", "batch-first-push"}
HOLDER_OWNER_KEYS = ("agent", "branch")
HOLDER_OWNER_PROGRESS_KEYS = frozenset({"phase"})
HOLDER_RENEWAL_TIMESTAMP = re.compile(
    r"\b(?:"
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]00:?00)"
    r"|\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})? UTC"
    r"|(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r" +\d{1,2} \d{2}:\d{2}:\d{2}(?: [AP]M)? UTC \d{4}"
    r")\b"
)


def parse_holder(text: str) -> dict[str, Any]:
    fields: dict[str, Any] = {"batch-landing": []}
    for line in text.splitlines():
        match = HOLDER_LINE.match(line)
        if not match:
            continue
        key, val = match.group(1).lower(), match.group(2)
        if key == "batch-landing":
            fields["batch-landing"].append(val)
        elif key in ("batch-start", "batch-first-push") and fields.get(key) not in (None, val):
            # A rewritten holder.txt can leave the old line behind: two different batch-starts, or two first
            # pushes, are not a choice to make silently, so the readers refuse instead of taking the first. For
            # `batch-first-push` that matters: a newer line above the real one would pass a batch past its two
            # hours (review OPUS N3).
            fields[f"{key}-conflict"] = f"{fields[key]} and {val}"
        else:
            fields.setdefault(key, val)
    return fields


def held_state(lock_dir: Path) -> tuple[str, Optional[str]]:
    held = lock_dir / "held"
    try:
        if not stat.S_ISDIR(os.lstat(held).st_mode):
            return "damaged", None
    except FileNotFoundError:
        if not lock_dir.is_dir():
            raise Refusal(f"{lock_dir} is not there on this computer, so nothing here says whether the landing lock is "
                          "free or who holds it. Mount the Cursor share, or give the right --lock-dir") from None
        return "free", None
    try:
        return "hold", (held / "holder.txt").read_text(encoding="utf-8", errors="replace")
    except (IsADirectoryError, NotADirectoryError, PermissionError):
        return "damaged", None
    except OSError:
        return "unwritten", None


def read_holder_text(lock_dir: Path) -> Optional[str]:
    state, text = held_state(lock_dir)
    if state == "damaged":
        raise Refusal(f"{lock_dir / 'held'} is damaged: it is not a folder whose holder.txt can be read as a file, so "
                      "nothing says who holds the landing lock and no command can take, renew or release it. Have "
                      "Jared look at it")
    return text


def holder_broken(text: Optional[str]) -> Optional[str]:
    if text is None:
        return "holder.txt cannot be read"
    if not text.strip():
        return "holder.txt is empty"
    if not any(HOLDER_LINE.match(line) for line in text.splitlines()):
        return "holder.txt has no `key: value` line"
    for line in text.splitlines():
        match = HOLDER_LINE.match(line)
        if match and match.group(1).lower() == "batch-start" and not match.group(2).strip():
            return f"holder.txt has an empty `batch-start:` line ({START_REPAIR})"
    return None


def holder_rule_age(lock_dir: Path, text: Optional[str]) -> float:
    """Seconds since the holder last said anything, the 90-minute rule's clock.

    The rule counts from the latest time in holder.txt (a batch rewrites it), so this takes the latest of
    every timestamp written there and the file's and folder's own times: never earlier than the rule says.
    """
    latest = 0.0
    now = time.time()
    for path in (lock_dir / "held" / "holder.txt", lock_dir / "held"):
        try:
            latest = max(latest, path.stat().st_mtime)
        except OSError:
            pass
    for found in HOLDER_TIMESTAMP.findall(text or ""):
        moment = parse_iso(found)
        if moment is not None and moment.timestamp() <= now + 300:
            latest = max(latest, moment.timestamp())
    return now - latest if latest else 0.0


def now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(moment: Optional[datetime] = None) -> str:
    return (moment or now_utc()).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(text: Any) -> Optional[datetime]:
    if not isinstance(text, str):
        return None
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def age_seconds(text: Any) -> Optional[float]:
    moment = parse_iso(text)
    return None if moment is None else (now_utc() - moment).total_seconds()


def valid_full_sha(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None


def commit_or_refuse(root: Path, value: Any, label: str) -> str:
    """A full commit SHA for an argument that may be a name: a moving name is refused rather than pinned silently."""
    if not valid_full_sha(value):
        raise Refusal(f"{label} must be a full 40-character commit SHA, never a moving name or a short one: {value!r}")
    result = git(root, "rev-parse", "--verify", value + "^{commit}", check=False)
    if result.returncode:
        raise Refusal(f"{label} is not a commit in {root}: {value!r}")
    return sha(result.stdout.strip(), label)


def holder_verdict(lock_dir: Path) -> dict[str, Any]:
    """Is held/ taken, and is its holder dead? Only the 90-minute rule decides, with a local pid as extra evidence."""
    if held_state(lock_dir)[0] == "free":
        return {"held": False, "dead": False, "reason": "the landing lock is free"}
    text = read_holder_text(lock_dir)
    broken = holder_broken(text)
    if broken:
        raise Refusal(f"the landing lock is held at {lock_dir / 'held'}, but {broken}: the holder is being written "
                      f"or is broken; wait and rerun. {takeover_time(holder_rule_age(lock_dir, text))}")
    fields = parse_holder(text)
    age = holder_rule_age(lock_dir, text)
    expired = age > HAND_RULE_SECONDS
    alive = False
    if fields.get("host") == socket.gethostname() and str(fields.get("pid", "")).isdigit():
        alive = proc_alive_as(int(fields["pid"]), fields.get("pid-start", ""))
    minutes = int(age // 60)
    if expired:
        reason = f"the 90-minute rule: nothing written for {minutes} min"
    elif alive:
        reason = f"pid {fields['pid']} still runs here; {minutes} min of 90 used"
    else:
        reason = f"written by hand or stopped; {minutes} min of 90 used"
    return {"held": True, "dead": expired, "fields": fields, "text": text, "age_seconds": int(age),
            "kind": "tool" if fields.get("tool") else "hand", "reason": reason}


def require_held_lock(lock_dir: Path, route: str) -> dict[str, Any]:
    creation = hold_creation(lock_dir)
    holder = holder_verdict(lock_dir)
    if not holder["held"]:
        raise Refusal(f"{route} runs only while the landing lock is held: {lock_dir / 'held' / 'holder.txt'} "
                      "cannot be read, so this would run with no holder. Take the lock first with "
                      f"`{LOCK_COMMAND} take`, as `batch-check` and `--batch-close` already require")
    if holder["dead"]:
        raise Refusal(f"{route} runs only while the landing lock is held: {holder['reason']} at "
                      f"{lock_dir / 'held'}. If this hold is yours, renew it with `{LOCK_COMMAND} renew`; otherwise "
                      f"take it over with `{LOCK_COMMAND} take`, and rerun")
    if not creation or hold_creation(lock_dir) != creation:
        raise Refusal(f"{route}: the landing lock directory changed or could not be read while reading holder.txt; "
                      "confirm who holds it and rerun")
    holder["creation"] = creation
    return holder


def require_hold_at(lock_dir: Path, route: str, boundary: str) -> dict[str, Any]:
    try:
        return require_held_lock(lock_dir, route)
    except Refusal as refusal:
        raise Refusal(f"the landing lock's hold ended before {boundary}: {refusal}") from None


def hold_birth_token(info: Any) -> Optional[str]:
    exact = getattr(info, "st_birthtime_ns", None)
    if exact is not None:
        return str(int(exact))
    seconds = getattr(info, "st_birthtime", None)
    if seconds is not None:
        return str(int(round(float(seconds) * 1_000_000_000)))
    return None


def hold_creation(lock_dir: Path) -> Optional[str]:
    held = lock_dir / "held"
    try:
        info = os.stat(held)
    except OSError:
        return None
    birth = hold_birth_token(info)
    if birth is None:
        result = command(["stat", "--printf", "%w", "--", str(held)],
                         env={**os.environ, "TZ": "UTC0"}, check=False)
        birth = result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else "unknown"
    return f"{info.st_dev}:{info.st_ino}:{birth}"


def holder_identity_lines(text: str) -> list[str]:
    owner = any(match.group(1).lower() in HOLDER_OWNER_KEYS
                for match in (HOLDER_LINE.match(line) for line in text.splitlines()) if match)
    lines = []
    for line in text.splitlines():
        match = HOLDER_LINE.match(line)
        if match:
            key, value = match.group(1).lower(), match.group(2)
            if key in HOLDER_PROGRESS_KEYS or (owner and key in HOLDER_OWNER_PROGRESS_KEYS):
                continue
            lines.append(f"{key}: {value}")
        elif not owner:
            stable_text = HOLDER_RENEWAL_TIMESTAMP.sub("", line).strip()
            if stable_text:
                lines.append(stable_text)
    return lines


def hold_identity(lock_dir: Path, holder: dict[str, Any]) -> dict[str, Any]:
    fields = holder["fields"]
    creation = holder.get("creation")
    if not creation:
        raise Refusal(f"cannot identify the landing lock directory at {lock_dir / 'held'}")
    identity = {
        "agent": str(fields.get("agent", "")),
        "branch": str(fields.get("branch", "")),
        "commit": str(fields.get("commit", "")),
        "batch": str(fields.get("batch-start", "")),
        "held": creation,
    }
    bound = {**identity, "lines": holder_identity_lines(holder["text"])}
    identity["digest"] = hashlib.sha256(json.dumps(bound, sort_keys=True).encode("utf-8")).hexdigest()
    return identity


def describe_hold_identity(identity: dict[str, Any]) -> str:
    agent = identity.get("agent") or "(no agent line)"
    branch = identity.get("branch") or "(no branch line)"
    commit = identity.get("commit")
    return f"agent {agent} on branch {branch}" + (f" at {commit}" if commit else "")


def require_lease_hold(lock_dir: Path, holder: dict[str, Any], expected: dict[str, Any],
                       where: str) -> dict[str, Any]:
    current = hold_identity(lock_dir, holder)
    if current["digest"] != expected["digest"]:
        raise Refusal(f"{where} runs only under the hold its lease came from: the landing lock names "
                      f"{describe_hold_identity(current)}, and the lease was issued to "
                      f"{describe_hold_identity(expected)}. The hold was released, taken over or re-created since; "
                      "stop and hand off to the current holder, who runs `verify` under their own hold for a "
                      "lease of their own")
    return holder


def require_same_hold_at(lock_dir: Path, route: str, boundary: str,
                         expected: dict[str, Any]) -> dict[str, Any]:
    holder = require_hold_at(lock_dir, route, boundary)
    require_lease_hold(lock_dir, holder, expected, f"{route} before {boundary}")
    return holder


def lease_record_path(lease: str, commit: str) -> Path:
    return LEASE_DIR / f"{lease}-{commit}.json"


def record_publish_lease(lock_dir: Path, lease: str, commit: str, identity: dict[str, Any]) -> dict[str, Any]:
    doc = {"schema": LEASE_SCHEMA, "lease": lease, "commit": commit, "issued_utc": iso(),
           "lock_dir": str(lock_dir), "identity": identity}
    LEASE_DIR.mkdir(parents=True, exist_ok=True)
    write_json(lease_record_path(lease, commit), doc)
    return doc


def read_publish_lease(lease: str, commit: str) -> Optional[dict[str, Any]]:
    try:
        doc = read_json(lease_record_path(lease, commit))
    except (OSError, ValueError):
        return None
    if not isinstance(doc, dict) or doc.get("schema") != LEASE_SCHEMA:
        return None
    if doc.get("lease") != lease or doc.get("commit") != commit:
        return None
    identity = doc.get("identity")
    if not isinstance(identity, dict) or not isinstance(identity.get("digest"), str):
        return None
    return doc


def require_lease_record(lease: str, commit: str) -> dict[str, Any]:
    doc = read_publish_lease(lease, commit)
    if doc is None:
        raise Refusal(f"no `verify` recorded publication of {commit} under lease {lease}: publish runs under the "
                      "hold that issued the lease, and that record is what it compares this hold with. Run "
                      "`verify` immediately before publishing (it prints PUBLISH_LEASE and records the holder "
                      f"there) and pass the lease it printed, or, for a retry, the command `publish` printed; "
                      f"{lease_record_path(lease, commit)} does not hold that record")
    return doc


def batch_rows(fields: dict[str, Any]) -> tuple[list[dict[str, str]], list[str]]:
    """`batch-landing: <branch> <sha> <receipt>` rows, and the rows that are not that: refused, never dropped.

    The receipt path is the record.json `check` printed for that landing. A row without it is not a batch row:
    the next member's receipt can only be compared with one whose report and row report are bound.
    """
    rows: list[dict[str, str]] = []
    malformed: list[str] = []
    for row in fields.get("batch-landing") or []:
        parts = row.split()
        if (len(parts) in (3, 4) and valid_full_sha(parts[1]) and parts[2].strip()
                and (len(parts) == 3 or parts[3] == "drift-standing")):
            rows.append({"branch": parts[0], "sha": parts[1], "receipt": parts[2].strip(),
                         "drift_standing": len(parts) == 4, "text": row})
        else:
            malformed.append(row)
    return rows, malformed


def landing_argument(text: str) -> str:
    return shlex.quote(f"batch-landing: {text}")


def late_start_or_wrong_row(row: dict[str, str]) -> str:
    return (f"If this batch landed it, the batch-start is too late, and {START_REPAIR}. If not, `{LOCK_COMMAND} renew "
            f"--drop {landing_argument(row['text'])}` removes the row")


def unread_rows(malformed: Sequence[str]) -> str:
    return ("holder.txt has batch-landing rows this check cannot read: " + "; ".join(repr(row) for row in malformed)
            + f". `{LOCK_COMMAND} renew " + " ".join(f"--drop {landing_argument(row)}" for row in malformed)
            + f"` removes them, and {ROW_REPAIR} adds each landing's right line")


def commit_time(shared: Path, value: str) -> Optional[float]:
    out = git(shared, "show", "-s", "--format=%ct", f"{value}^{{commit}}", check=False).stdout.strip()
    return float(out) if out.isdigit() else None


def baseline_age(shared: Path, rev: str) -> Optional[float]:
    """How old the baseline is by committer time when the landing check measures from `rev`.

    The check compares the baseline's commit with its base's commit times (`baseline_currency`), so this is
    `rev`'s commit time minus the baseline's: measured from the batch-start, it is the age every member's check sees.
    None when rule 2 is off anyway (no recorded commit, or one not on `rev`'s history).
    """
    shown = git(shared, "show", f"{rev}:{BASELINE_FILE}", check=False)
    try:
        recorded = json.loads(shown.stdout).get("commit") if shown.returncode == 0 else None
    except (ValueError, AttributeError):
        recorded = None
    if not isinstance(recorded, str) or not recorded:
        return None
    when, base = commit_time(shared, recorded), commit_time(shared, rev)
    if when is None or base is None or not is_ancestor(shared, recorded, rev):
        return None
    return base - when


def batch_limits(shared: Path, start: str, fields: dict[str, Any], rows: Sequence[dict[str, str]],
                 holder: dict[str, Any]) -> list[dict[str, Any]]:
    """The rule's four limits, read-only: whether this landing is within each, and the sentence batch-status prints.

    The same rows decide `batch-check` and `verify --batch-start`: something batch-status shows as a `[stop]` must
    refuse a member, never land it. `start` is the batch-start, which is what every member's check measures the
    baseline's age from.
    """
    out: list[dict[str, Any]] = []
    landings = len(rows)
    full = landings >= BATCH_MAX_LANDINGS
    out.append({"name": "landings", "within": not full,
                "text": f"landings: {landings} of {BATCH_MAX_LANDINGS}"
                        + (" (full: the next landing is judged alone)" if full else "")})
    first_push = fields.get("batch-first-push")
    conflict = fields.get("batch-first-push-conflict")
    if conflict:
        # Two lines: taking the first silently would let a newer one pass a batch past its two hours (OPUS N3).
        out.append({"name": "first push", "within": False,
                    "text": f"first push: holder.txt names two batch-first-push lines ({conflict}): "
                            f"{FIRST_PUSH_REPAIR} keeps one"})
    else:
        from_row = False
        if not first_push and rows:
            when = commit_time(shared, rows[0]["sha"])
            if when is not None:
                first_push = iso(datetime.fromtimestamp(when, timezone.utc))
                from_row = True
        where = " (from the first row's commit time: no batch-first-push line)" if from_row else ""
        if not first_push:
            out.append({"name": "two hours", "within": True, "text": "first push: none yet; the two hours start at the "
                                                                      "first push of main"})
        else:
            age = age_seconds(first_push)
            if age is None:
                out.append({"name": "two hours", "within": False,
                            "text": f"first push: {first_push} is not a time in the rule's format: "
                                    f"{FIRST_PUSH_REPAIR} sets it"})
            else:
                past = age > BATCH_MAX_SECONDS
                out.append({"name": "two hours", "within": not past,
                            "text": f"first push: {first_push}, {int(age // 60)} min of the "
                                    f"{BATCH_MAX_SECONDS // 3600} h ago{where}"
                                    + (" (past the two hours: the next landing is judged alone)" if past else "")})
    out.append({"name": "holder", "within": not holder["dead"],
                "text": f"holder: {holder['reason']}"
                        + (" (the holder is dead: whoever takes the lock over closes the batch before another landing)"
                           if holder["dead"] else "")})
    age = baseline_age(shared, start)
    if age is None:
        out.append({"name": "baseline", "within": True,
                    "text": "baseline: no recorded commit on the batch-start's history, so rule 2 is off and nothing "
                            "here depends on its age"})
    else:
        past = age > BASELINE_LIMIT_SECONDS
        near = not past and age > BASELINE_LIMIT_SECONDS - BASELINE_MARGIN_SECONDS
        edge = (", past its seven-day edge: this landing is judged alone" if past else
                ", within 2 h of its seven-day edge: this landing is judged alone" if near else "")
        out.append({"name": "baseline", "within": not (past or near),
                    "text": f"baseline: {age / 86400:.2f} days old at batch-start of the 7 rule 2 allows" + edge})
    return out


def require_batch_limits(shared: Path, start: str, fields: dict[str, Any], rows: Sequence[dict[str, str]],
                         holder: dict[str, Any]) -> None:
    """Refuse a landing the open batch may not take: the four landings, the two hours, a dead holder, the baseline."""
    for limit in batch_limits(shared, start, fields, rows, holder):
        if not limit["within"]:
            raise Refusal(f"the batch cannot take this landing ({limit['text']}). Close it with its follow-up at the "
                          "current main, then land this one alone")


def batch_state(shared: Path, lock_dir: Path) -> dict[str, Any]:
    """Everything the rule's record says about the open batch, read-only: no fetch, no lock, no write."""
    holder = holder_verdict(lock_dir)
    shown = git(shared, "rev-parse", ORIGIN_MAIN + "^{commit}", check=False)
    if shown.returncode:
        raise Refusal(f"cannot read the fetched origin/main in {shared}; fetch it first")
    main = sha(shown.stdout.strip(), "fetched origin/main")
    state: dict[str, Any] = {"holder": holder, "main": main, "batch": None}
    if not holder["held"]:
        return state
    fields = holder["fields"]
    start = fields.get("batch-start")
    if not start:
        return state
    rows, malformed = batch_rows(fields)
    batch: dict[str, Any] = {"start": start, "rows": rows, "malformed": malformed, "on_main": False,
                             "owed": None, "unlisted": []}
    if fields.get("batch-start-conflict"):
        batch["why"] = ("holder.txt names two batch-starts: " + fields["batch-start-conflict"]
                        + "; " + START_REPAIR)
        state["batch"] = batch
        return state
    if not valid_full_sha(start):
        batch["why"] = f"batch-start is not a full 40-character SHA: {start!r}; {START_REPAIR}"
        state["batch"] = batch
        return state
    batch["on_main"] = on_main(shared, start, main)
    if not batch["on_main"]:
        batch["why"] = f"batch-start {start} is not on the fetched origin/main {main}; {START_REPAIR}"
        state["batch"] = batch
        return state
    batch["landed_commits"] = git(shared, "rev-list", f"{start}..{main}").stdout.split()
    batch["unlisted"], why = batch_chain(shared, start, rows, main)
    if why:
        batch["why"] = why
    batch["limits"] = batch_limits(shared, start, fields, rows, holder)
    batch["owed"] = owed_follow_up(shared, main)
    state["batch"] = batch
    return state


def close_lines(start: str) -> list[str]:
    return [f"close it under the lock at the current main: one follow-up commit for its Plans paths, if it has any, then "
            f"release the lock (reports/landing-checks/README.md, \"Landing by hand\"). Its batch-start is {start}."]


def batch_status(shared: Path, lock_dir: Path) -> int:
    state = batch_state(shared, lock_dir)
    holder = state["holder"]
    if not holder["held"]:
        say("lock: free; no batch is open")
        return 0
    fields = holder["fields"]
    say(f"lock: HELD by {fields.get('agent') or '(unnamed)'} on {fields.get('branch') or '?'}; {holder['reason']}"
        + ("; PROVEN DEAD" if holder["dead"] else ""))
    if holder["kind"] == "hand":
        say("holder: written by hand (the 90-minute rule), or a stopped tool landing")
    batch = state["batch"]
    if batch is None:
        say("batch: none; holder.txt names no batch-start")
        return 0
    say(f"batch: open at batch-start {batch['start']}")
    if batch.get("why"):
        say(f"  cannot judge it: {batch['why']}")
        return 0
    say(f"  main: {state['main'][:12]}, with {len(batch['landed_commits'])} commit(s) since batch-start")
    for row in batch["rows"]:
        try:
            Path(row["receipt"]).read_bytes()
            note = ""
        except OSError:
            note = "  (receipt unreadable: the next member cannot compare with it)"
        say(f"  [landing] {row['branch']} {row['sha']}  {row['receipt']}{note}")
    for row in batch["malformed"]:
        say(f"  [unreadable] batch-landing row not `<branch> <sha> <receipt>`: {row!r}; the counts below cannot be "
            "trusted")
    if batch["unlisted"]:
        say(f"  [missing] {len(batch['unlisted'])} commit(s) on main since batch-start have no `batch-landing` row: "
            + ", ".join(name[:12] for name in batch["unlisted"][:10]))
    if not batch["landed_commits"] and not batch["rows"]:
        say("  no landing yet: this member opens the batch")
    for limit in batch["limits"]:
        say(("  [ok] " if limit["within"] else "  [stop] ") + limit["text"])
    if batch["owed"]:
        say(f"  Plans/: {batch['owed']}, so the batch owes one snapshot and baseline follow-up at close")
    else:
        say("  Plans/: as the last closing follow-up left it, so the batch needs no follow-up")
    if holder["dead"]:
        say(f"  take it over with `{LOCK_COMMAND} take`; the batch goes with it:")
        for line in close_lines(batch["start"]):
            say("  " + line)
    return 0


AGENT_LINES = ("batch-start", "batch-first-push", "batch-landing", "branch", "commit", "phase")


def line_key(line: str) -> str:
    match = HOLDER_LINE.match(line)
    return match.group(1).lower() if match else ""


def batch_lines(text: Optional[str]) -> list[str]:
    return [line for line in (text or "").splitlines() if line_key(line).startswith("batch-")]


def takeover_time(age: float) -> str:
    left = HAND_RULE_SECONDS - age
    if left < 0:
        return f"Its 90 minutes are over, so `{LOCK_COMMAND} take` takes it over"
    until = iso(datetime.fromtimestamp(time.time() + left, timezone.utc))
    return f"Unless it is renewed, `{LOCK_COMMAND} take` can take it over after {until}"


def gate_state(gate: Path, now: float) -> tuple[bool, str]:
    try:
        age = now - os.lstat(gate).st_mtime
    except OSError:
        age = 0.0
    try:
        owner = parse_holder(next(gate.glob("*/owner.txt")).read_text(encoding="utf-8", errors="replace"))
    except (OSError, StopIteration):
        owner = {}
    command = (f"`lock {owner['act']}` by {owner.get('agent')}, process {owner.get('pid')} on computer "
               f"{owner.get('host')}" if owner.get("act") else "a command that left no name")
    living = (owner.get("host") == socket.gethostname() and owner.get("pid", "").isdigit()
              and proc_alive_as(int(owner["pid"]), owner.get("pid-start")))
    if living or age <= GATE_LEFT_SECONDS:
        return False, f"the landing lock is being changed by {command} ({gate}); run this again"
    return True, (f"{gate} is {int(age // 60)} minutes old and belongs to {command}, which stopped halfway or hangs. "
                  "Nobody can take, renew or release the lock until it is gone: have Jared check there that it no "
                  "longer runs and remove that folder")


@contextlib.contextmanager
def own_folder_beside(lock_dir: Path, token: str, act: str, agent: str):
    folder = lock_dir / f"entering-{token}"
    process = read_proc_stat(os.getpid()) or {}
    folder.mkdir()
    try:
        (folder / token).mkdir()
        (folder / token / "owner.txt").write_text(
            f"act: {act}\nagent: {agent}\nhost: {socket.gethostname()}\npid: {os.getpid()}\n"
            f"pid-start: {process.get('start', '')}\n", encoding="utf-8")
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def enter_gate(lock_dir: Path, token: str, act: str, agent: str) -> Path:
    gate = lock_dir / "gate"
    deadline = time.monotonic() + GATE_WAIT_SECONDS
    while True:
        with own_folder_beside(lock_dir, token, act, agent) as folder:
            try:
                os.rename(folder, gate)
                return gate / token
            except OSError as closed:
                if closed.errno not in (errno.ENOTEMPTY, errno.EEXIST, errno.ENOTDIR):
                    raise
                left, text = gate_state(gate, folder.stat().st_mtime)
        if left or time.monotonic() >= deadline:
            raise Refusal(text)
        time.sleep(0.25)


@contextlib.contextmanager
def lock_gate(lock_dir: Path, act: str, agent: str):
    own = enter_gate(lock_dir, uuid.uuid4().hex, act, agent)
    try:
        yield own
    except FileNotFoundError:
        if own.is_dir():
            raise Refusal(f"{lock_dir / 'held'} was removed while `lock {act}` was changing it; run this again") from None
        raise Refusal(f"{own.parent} was removed while `lock {act}` was still running, so it changed nothing; run this "
                      "again") from None
    finally:
        left = lock_dir / f"left-{own.name}"
        with contextlib.suppress(FileNotFoundError):
            os.rename(own, left)
        try:
            os.rmdir(own.parent)
        except OSError as kept:
            if kept.errno not in (errno.ENOENT, errno.ENOTEMPTY, errno.EEXIST):
                raise
        shutil.rmtree(left, ignore_errors=True)


def one_line(label: str, value: str) -> str:
    if not value.strip() or len(value.splitlines()) != 1:
        raise Refusal(f"{label} must be one line of text: {value!r}")
    return value.strip()


def hold_lines(agent: str, branch: str) -> tuple[str, list[str]]:
    token = uuid.uuid4().hex
    return token, [f"agent: {one_line('the agent', agent)}", f"branch: {one_line('the branch', branch)}",
                   f"hold: {token}"]


def write_ready_holder(own: Path, lines: Sequence[str]) -> Path:
    ready = own / "holder.txt"
    ready.write_text("\n".join([*lines, f"time: {iso()}"]) + "\n", encoding="utf-8")
    return ready


def expired_hold_text(lock_dir: Path) -> Optional[str]:
    text = read_holder_text(lock_dir)
    age = holder_rule_age(lock_dir, text)
    if age > HAND_RULE_SECONDS:
        return text
    fields = parse_holder(text or "")
    who = (f"held by {fields.get('agent') or '(unnamed)'} on {fields.get('branch') or '(no branch)'}"
           if text else "held by an agent that has not written holder.txt")
    raise Refusal(f"the landing lock is {who}, last written {int(age // 60)} min ago. {takeover_time(age)}")


def take_lock(shared: Path, lock_dir: Path, agent: str, branch: str) -> int:
    token, lines = hold_lines(agent, branch)
    held = lock_dir / "held"
    previous = held / f"previous-{token}.txt"
    with lock_gate(lock_dir, "take", agent) as own:
        ready = write_ready_holder(own, lines)
        try:
            os.mkdir(held)
            taken_over, before = False, None
        except FileExistsError:
            taken_over, before = True, expired_hold_text(lock_dir)
            ready = write_ready_holder(own, lines + batch_lines(before))
            if before is not None:
                (own / previous.name).write_text(before, encoding="utf-8")
            if expired_hold_text(lock_dir) != before:
                raise Refusal("the old hold changed while it was being taken over; run this again") from None
        try:
            os.replace(ready, held / "holder.txt")
        except FileNotFoundError:
            if not taken_over:
                with contextlib.suppress(OSError):
                    os.rmdir(held)
            raise
        if before is not None:
            try:
                os.replace(own / previous.name, previous)
            except FileNotFoundError:
                previous.write_text(before, encoding="utf-8")
    say("the landing lock is yours" + (", taken over from a hold whose 90 minutes were over" if taken_over else ""))
    say(f"HOLD={token}")
    if batch_lines(before):
        say(f"This hold takes over an open batch. Close it before you land anything else (its old holder.txt is "
            f"{previous}):")
        for line in batch_lines(before):
            say("  " + line)
        try:
            require_batch_closed(shared, before or "")
        except Refusal as refusal:
            say(f"Before anything else: {refusal}")
        say(f"`{LOCK_COMMAND} release` compares it with main on every push target and says what is still owed")
    return 0


def own_hold_text(lock_dir: Path, agent: str, token: str) -> str:
    text = read_holder_text(lock_dir)
    fields = parse_holder(text or "")
    if text is None or fields.get("hold") != token or fields.get("agent") != agent:
        now = (f"it is held by {fields.get('agent') or '(unnamed)'} on {fields.get('branch') or '(no branch)'}"
               if text else f"{lock_dir / 'held' / 'holder.txt'} cannot be read")
        raise Refusal(f"this is not your hold any more: you gave agent {agent} and hold {token}, and {now}. "
                      "Nothing was changed; stop landing and hand off to the current holder")
    return text


def checked_line(line: str) -> str:
    line = one_line("--line", line)
    key, _, value = line.partition(":")
    key, value = key.strip().lower(), value.strip()
    if not value or key not in AGENT_LINES:
        raise Refusal(f"--line takes `key: value` with one of these keys, the others are the tool's own: "
                      f"{', '.join(AGENT_LINES)}; not {line!r}")
    if key == "batch-start" and not valid_full_sha(value):
        raise Refusal(f"batch-start is not a full 40-character SHA: {value!r}")
    if key == "batch-first-push" and parse_iso(value) is None:
        raise Refusal(f"batch-first-push is not a time as YYYY-MM-DDTHH:MM:SSZ: {value!r}")
    if key == "batch-landing" and batch_rows({key: [value]})[1]:
        raise Refusal(f"batch-landing is not `<branch> <main SHA> <record.json>`: {value!r}")
    return f"{key}: {value}"


def landed_after(shared: Path, line: str, commit: str) -> bool:
    rows, _malformed = batch_rows(parse_holder(line))
    return bool(rows) and rows[0]["sha"] != commit and on_main(shared, commit, rows[0]["sha"])


def changed_hold_lines(shared: Path, text: str, additions: Sequence[str], removals: Sequence[str]) -> list[str]:
    lines = [line for line in text.splitlines() if line_key(line) not in HOLDER_CLOCK_KEYS]
    for removal in removals:
        rows = parse_holder(removal)["batch-landing"]
        named = [line for line in lines if rows and parse_holder(line)["batch-landing"] == rows]
        if not named:
            raise Refusal(f"--drop takes one whole `batch-landing:` line of this hold: {removal!r}")
        lines.remove(named[0])
    for line in map(checked_line, additions):
        key = line_key(line)
        if key != "batch-landing":
            lines = [old for old in lines if line_key(old) not in (key, f"{key}-conflict")]
        elif line not in lines:
            commit = batch_rows(parse_holder(line))[0][0]["sha"]
            later = (place for place, old in enumerate(lines) if landed_after(shared, old, commit))
            lines.insert(next(later, len(lines)), line)
            continue
        if line not in lines:
            lines.append(line)
    return lines


def renew_lock(shared: Path, lock_dir: Path, agent: str, token: str, additions: Sequence[str],
               removals: Sequence[str], hand_to: Optional[str]) -> int:
    def changed() -> list[str]:
        return changed_hold_lines(shared, own_hold_text(lock_dir, agent, token), additions, removals)

    judged = changed()
    if any(line_key(line) == "batch-start" for line in additions):
        require_real_start(shared, parse_holder("\n".join(judged)))
    with lock_gate(lock_dir, "renew", agent) as own:
        lines = changed()
        if batch_lines("\n".join(lines)) != batch_lines("\n".join(judged)):
            raise Refusal("the batch changed while it was being judged; run this again")
        if hand_to is not None:
            branch = parse_holder("\n".join(lines)).get("branch", "")
            token, named = hold_lines(hand_to, branch)
            lines = named + [line for line in lines if line_key(line) not in {"agent", "branch", "hold"}]
        os.replace(write_ready_holder(own, lines), lock_dir / "held" / "holder.txt")
    if hand_to is None:
        say("renewed; the 90 minutes start again now")
    else:
        say(f"the landing lock is now {hand_to}'s; send them this line, yours is over:\nHOLD={token}")
    return 0


def published_main(shared: Path) -> str:
    targets = push_targets(shared)
    if not targets:
        raise Refusal(f"no push targets are configured for {shared}")
    tips = {url: pushed_main(shared, url) for _, url in targets}
    main = next(iter(tips.values()))
    if main is None or len(set(tips.values())) != 1:
        raise Refusal("main is not the same on every push target, so a landing is only half published: "
                      + ", ".join(f"{url} is at {tip or 'nothing'}" for url, tip in tips.items()))
    if git(shared, "cat-file", "-e", main + "^{commit}", check=False).returncode:
        git(shared, "fetch", "--no-tags", "--no-write-fetch-head", "--", targets[0][1], MAIN_REF)
    return main


class OwedFollowUp(NamedTuple):
    refreshed: str
    covered: str
    changed: list[str]

    def __str__(self) -> str:
        more = f" and {len(self.changed) - 10} more" if len(self.changed) > 10 else ""
        return (f"{self.refreshed} was last refreshed for Plans/ as of {self.covered}, which has changed since: "
                + ", ".join(self.changed[:10]) + more)


def covered_by_refresh(shared: Path, commit: str, refreshed: str) -> str:
    content = git(shared, "rev-parse", "--verify", "--quiet", f"{commit}:{refreshed}", check=False).stdout.strip()
    writers = git(shared, "log", "--reverse", "--format=%H", f"--find-object={content}", commit, "--",
                  refreshed).stdout.split() if content else []
    if not writers:
        return git(shared, "rev-list", "--max-parents=0", commit).stdout.split()[-1]
    before = git(shared, "rev-parse", "--verify", "--quiet", f"{writers[0]}^", check=False).stdout.strip()
    if before and batch_close_outside(changed_paths(shared, before, writers[0])):
        return before
    return writers[0]


def owed_follow_up(shared: Path, commit: str) -> Optional[OwedFollowUp]:
    for refreshed in (CURRENT_RUN_POINTER, BASELINE_FILE):
        covered = covered_by_refresh(shared, commit, refreshed)
        changed = sorted(name for name in changed_paths(shared, covered, commit) if name.startswith("Plans/"))
        if changed:
            return OwedFollowUp(refreshed, covered, changed)
    return None


def require_real_start(shared: Path, fields: dict[str, Any]) -> str:
    start = fields.get("batch-start")
    if fields.get("batch-start-conflict") or not valid_full_sha(start):
        raise Refusal("this hold has batch lines without one full batch-start, so nothing can say what the batch "
                      f"landed; {START_REPAIR}")
    main = published_main(shared)
    if not on_main(shared, start, main):
        raise Refusal(f"batch-start {start} is not on main on every push target, {main}: it was mistyped or never "
                      f"pushed; {START_REPAIR}")
    owed = owed_follow_up(shared, start)
    if owed:
        raise Refusal(f"batch-start {start} is too late: main owed a closing follow-up there, which this batch has to "
                      f"bring ({owed}). `{LOCK_COMMAND} renew --line 'batch-start: {owed.covered}'` sets the start "
                      "before that")
    for row in batch_rows(fields)[0]:
        if on_main(shared, row["sha"], start):
            raise Refusal(f"batch-start {start} already contains the listed landing {row['sha']}. "
                          + late_start_or_wrong_row(row))
    return main


def landed_before_close(shared: Path, start: str, main: str) -> str:
    for commit in git(shared, "rev-list", "--first-parent", f"{start}..{main}").stdout.split():
        changed = changed_paths(shared, f"{commit}^", commit)
        if not changed or batch_close_outside(changed):
            return commit
    return start


def require_batch_closed(shared: Path, text: str) -> None:
    fields = parse_holder(text)
    main = require_real_start(shared, fields)
    start = fields["batch-start"]
    rows, malformed = batch_rows(fields)
    if malformed:
        raise Refusal(unread_rows(malformed))
    _unlisted, why = batch_chain(shared, start, rows, main, "main on every push target,")
    if why:
        raise Refusal(why + ". Repair the holder, then rerun")
    owed = owed_follow_up(shared, main)
    landed = landed_before_close(shared, start, main)
    last = rows[-1]["sha"] if rows else start
    if not is_ancestor(shared, landed, last):
        missing = f"main has landed {landed} since {last}, and holder.txt does not list it"
        listing = f"`{LOCK_COMMAND} renew --line 'batch-landing: <branch> {landed} <record.json>'` adds it"
        if owed:
            raise Refusal(f"{missing}; {listing}")
        raise Refusal(f"{missing}. If this batch landed it, {listing}. If not, the batch-start is too early, and "
                      f"{START_REPAIR}")
    if owed:
        raise Refusal(f"main does not end with its closing follow-up: {owed}. Run snapshot-current, then record the "
                      "baseline, and " + close_lines(start)[0])


def release_lock(shared: Path, lock_dir: Path, agent: str, token: str) -> int:
    judged = own_hold_text(lock_dir, agent, token)
    if batch_lines(judged):
        try:
            require_batch_closed(shared, judged)
        except Refusal as refusal:
            raise Refusal(f"the landing lock stays yours, because its batch is still open: {refusal}") from None
    with lock_gate(lock_dir, "release", agent) as own:
        if batch_lines(own_hold_text(lock_dir, agent, token)) != batch_lines(judged):
            raise Refusal("the batch changed while it was being judged; run this again")
        os.rename(lock_dir / "held", own / "held")
    say("the landing lock is free")
    return 0


def lock_status(shared: Path, lock_dir: Path) -> int:
    gate = lock_dir / "gate"
    with contextlib.ExitStack() as own:
        try:
            now = own.enter_context(own_folder_beside(lock_dir, uuid.uuid4().hex, "status", "status")).stat().st_mtime
        except OSError as kept_out:
            now = time.time()
            if lock_dir.is_dir():
                say(f"note: this computer cannot write in {lock_dir} ({kept_out.strerror}), so it may be shown a state "
                    "that is up to a minute old")
        try:
            closed = any(gate.iterdir())
        except FileNotFoundError:
            closed = False
        except NotADirectoryError:
            closed = True
        if closed:
            say(f"gate: {gate_state(gate, now)[1]}")
        return batch_status(shared, lock_dir)


def batch_check_lines(report: dict[str, Any]) -> list[str]:
    """The comparison lines the report printed, re-emitted so the lander sees what the tool read."""
    lines = []
    for name in report.get("gone_ids") or []:
        lines.append(f"  [gone] {name}")
    for name, total in (report.get("totals") or {}).items():
        lines.append(f"  [total] {name}  {'timed out' if total is None else total}")
    for name, count in sorted((report.get("bucket_counts") or {}).items()):
        lines.append(f"  [count] {name}  {count}")
    return lines


EXCUSE_RULES = ("own-file staleness", "DRIFT-STANDING", "reopened closure-row", "snapshot-lag")


def no_trigger_line(excused_lines: Sequence[str]) -> str:
    used = [rule for rule in EXCUSE_RULES
            if any(line.startswith(f"excused by the {rule} rule") for line in excused_lines)]
    if not used:
        return "no trigger: this report is the previous member's, so this landing may stay."
    names = used[0] if len(used) == 1 else ", ".join(used[:-1]) + " and " + used[-1]
    return (f"no trigger: this report is the previous member's apart from the rows printed above as excused by the "
            f"{names} rule{'s' if len(used) > 1 else ''}, so this landing may stay.")


def judge_batch_member(shared: Path, start: str, code: int, report: Optional[dict[str, Any]],
                       rows: Optional[dict[str, Any]], rows_unread: Sequence[str],
                       earlier: Sequence[dict[str, Any]], earlier_unread: Sequence[str],
                       own_base: Optional[str], head: str,
                       check_source: Optional[str], total: int,
                       drift_standing: bool = False,
                       export_context: Optional[tuple[Sequence[dict[str, Any]], Sequence[dict[str, Any]]]] = None) -> tuple[int, list[str], list[tuple[str, str]]]:
    """One member's report against its predecessor's bound receipt: (exit code, lines, the difference or None).

    `earlier` is the predecessor's member, read from the holder's last row: the strict rule compares a member with
    the one before it, and the earlier landings are enforced when each of them landed. `total` is this member's place
    in the batch (the holder's rows plus this one), so member 3 and 4 name the predecessor as "member 2 of 3" and
    "member 3 of 4" rather than as the second of two. The exit code is the tool's own: 0 judged, no difference; 1 a
    difference or a judgement owed first (the lines say which). The difference is None when none was found, so
    `verify --batch-start` can refuse on it alone and leave an owed judgement to the lander, exactly as a single
    landing is judged.
    """
    lines: list[str] = []
    difference: Optional[tuple[str, str]] = None
    if check_source is None:
        shown = git(shared, "show", f"{head}:scripts/pm-landing-check.py", check=False)
        if shown.returncode:
            raise Refusal(f"cannot read scripts/pm-landing-check.py at {head} in {shared}; pass --check-source")
        check_source = shown.stdout
    can_batch = check_can_batch(check_source)
    later = bool(earlier) or bool(earlier_unread)
    if not can_batch:
        lines.append("no batch: the landing check at this commit does not print the lines a batch compares "
                     "(--row-report, gone ids, subcheck totals, bucket counts).")
        if later:
            lines.append("this landing is judged alone: close the batch with its follow-up at the current main, then "
                         "rebase on the new origin/main and run its check alone.")
        else:
            lines.append("land it alone: no batch opens on a landing check that does not print those lines.")
        return 1, lines, [("batch_check_too_old", "the landing check at this commit does not print the lines a batch "
                                                  "compares")]
    if report is None:
        lines.append("no batch: the receipt's report is not the JSON `pm-landing-check.py --json` writes, so the "
                     "comparison lines a batch reads are not there. Land it alone (the batch stays closed).")
        return 1, lines, [("batch_report_unreadable", "the receipt's report is not the JSON the landing check writes")]
    lines.append("comparison lines this report printed:")
    lines.extend(batch_check_lines(report))
    if report["crashed"] or (code == 1 and report["infrastructure"] is None):
        lines.append("the landing check did not finish judging (" + ("a traceback" if report["crashed"] else "no Infrastructure line")
                     + " in its report), so nothing excuses it: close the batch, fix the cause, and run the check alone.")
        return 1, lines, [("batch_report_unreadable", "the landing check did not finish judging")]
    if code not in (0, 1):
        lines.append(f"the landing check exited {code}: that alone decides this landing, and a member may only stay on exit 0 "
                     "or 1. Close the batch and treat the landing by the report.")
        return 1, lines, [("batch_exit", f"the landing check exited {code}")]
    owed = []
    if code == 1 and report["infrastructure"]:
        owed.append(f"{report['infrastructure']} subcheck(s) did not finish (timed out or were killed). "
                    "Rerun each on its own and judge what it reports")
    if code == 1 and report["compare"]:
        owed.append(f"{report['compare']} pre-existing failure(s) changed content on files this branch touched: compare those "
                    "with the baseline's rows")
    # A report or receipt the batch needs and cannot read is a difference, never silence, and it is decided before
    # any success: the first member's corrupt row report is as unreadable as the second member's (review SOL F6).
    if rows_unread:
        difference = ("batch_row_report_unreadable", "a row report this batch needs could not be read ("
                      + "; ".join(rows_unread) + "), so the rows are not known")
    elif earlier_unread:
        difference = ("batch_earlier_receipt_unreadable", "the previous member's receipt cannot be read ("
                      + "; ".join(earlier_unread) + "), so the report this landing is compared with is not bound to its "
                      "commit")
    if difference:
        lines.append(f"TRIGGER {difference[0]}: {difference[1]}.")
        lines.append("this landing is judged alone: close the batch with its follow-up at the current main, then rebase on "
                     "the new origin/main, rerun the check alone and judge it as usual.")
        return 1, lines, [difference]
    if report["totals"] is None or report["bucket_counts"] is None:
        lines.append("no batch: this report does not print the subcheck totals and bucket counts a comparison reads, "
                     "so no later member could compare with it. Land it alone (the batch stays closed).")
        return 1, lines, [("batch_check_too_old", "this report does not print the subcheck totals and bucket counts a "
                                                  "comparison reads")]
    if not later:
        if report["ids_unread"]:
            lines.append("no batch: this report's gone ids do not add up, so no later member could compare with it. "
                         "Land it alone (the batch stays closed).")
            return 1, lines, [("batch_check_too_old", "this report's gone ids do not add up")]
        lines.append("no trigger applies: this is the first member of the batch, with no earlier report to compare with. "
                     "It may stay.")
        for what in owed:
            lines.append(f"judge first: {what}; then it may stay.")
        return (1 if owed else 0), lines, []
    previous = earlier[-1]
    own = sorted(changed_paths(shared, own_base, head)) if own_base else []
    evidence = None
    if own_base and export_context is not None:
        evidence = BatchEvidence(shared, head, start, own, export_context[0], export_context[1], own_base)
    excused_lines: list[str] = []
    excused_counts: Counter = Counter()
    differences = strict_differences(report, rows, previous["report"], previous["rows"], own, total, drift_standing,
                                     evidence, excused_lines, excused_counts)
    lines.extend(excused_lines)
    if not differences and own_base:
        reverted = sorted(changed_paths(shared, own_base, head) - changed_paths(shared, start, head))
        if reverted:
            differences = [("batch_reverted_path", "this landing put back what an earlier member of the batch changed, so "
                                                   "the check, measuring from batch-start, does not read it as touched: "
                            + ", ".join(reverted[:10]))]
    if differences:
        lines.extend(extra_difference_lines(differences))
        lines.append(excused_count_line(excused_counts))
        lines.append(f"TRIGGER {differences[0][0]}: {differences[0][1]}.")
        lines.append("this landing is judged alone: close the batch with its follow-up at the current main, then rebase on "
                     "the new origin/main, rerun the check alone and judge it as usual.")
        return 1, lines, differences
    lines.append(no_trigger_line(excused_lines))
    for what in owed:
        lines.append(f"judge first: {what}; then it may stay.")
    return (1 if owed else 0), lines, []


def batch_receipt(path: Path) -> dict[str, Any]:
    """What a batch judges a member by, read from the record.json `check` printed.

    There is no checkout to fall back on: the receipt names the checked commit, the batch-start it was measured
    against, the report and row report it binds and the landing check's own exit, so a lander cannot leave any of
    them to another checkout's HEAD.
    """
    try:
        record = json.loads(path.read_bytes())
    except OSError as exc:
        raise Refusal(f"cannot read the receipt {path}: {exc}") from exc
    except ValueError as exc:
        raise Refusal(f"the receipt {path} is not JSON: {exc}") from exc
    if not isinstance(record, dict):
        raise Refusal(f"the receipt {path} is not a JSON object")
    for key in ("head", "base", "exit_code", "report"):
        if key not in record:
            raise Refusal(f"the receipt {path} records no {key}: it is not the record.json pm-land.py check prints")
    for key, label in (("head", "target commit"), ("base", "checked base")):
        if not valid_full_sha(record[key]):
            raise Refusal(f"receipt {label} must be a full 40-character SHA, never a moving name: {record[key]!r}")
    if record["exit_code"] not in (0, 1, 2, 3):
        raise Refusal(f"receipt exit_code is not a landing check exit: {record['exit_code']!r}")
    if "drift_standing" in record and type(record.get("drift_standing")) is not bool:
        raise Refusal(f"receipt drift_standing is not a boolean: {record['drift_standing']!r}")
    return record


def receipt_report(record: dict[str, Any], label: str) -> str:
    """The report a receipt binds, refused when it is missing, has no recorded digest, or is no longer those bytes.

    A receipt without a `report_sha256` binds nothing: skipping the check would let a report for another run be read
    as this member's (review R3-N1).
    """
    path = record.get("report")
    if not isinstance(path, str) or not path:
        raise Refusal(f"the {label} records no landing check report")
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise Refusal(f"cannot read the {label}'s report {path}: {exc}") from exc
    recorded = record.get("report_sha256")
    if not isinstance(recorded, str):
        raise Refusal(f"the {label} records no SHA-256 for its report {path}, so the report is not bound to this receipt")
    if hashlib.sha256(raw).hexdigest() != recorded:
        raise Refusal(f"the {label}'s report {path} no longer matches the SHA-256 its receipt records")
    return raw.decode("utf-8", errors="replace")


def receipt_rows(record: dict[str, Any]) -> tuple[Optional[dict[str, Any]], bool]:
    """The row report a receipt binds, and whether the check was asked for one.

    None with `asked` true is a row report the batch cannot read: missing, corrupt, not the schema, or no longer the
    bytes the receipt recorded. The caller makes that a trigger, never silence, because a rise the row reports alone
    can show would otherwise pass unseen.
    """
    path = record.get("row_report")
    argv = record.get("argv") if isinstance(record.get("argv"), list) else []
    asked = isinstance(path, str) or "--row-report" in argv
    if not isinstance(path, str):
        return None, asked
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return None, asked
    recorded = record.get("row_report_sha256")
    if not isinstance(recorded, str) or hashlib.sha256(raw).hexdigest() != recorded:
        # No digest binds nothing, exactly as a wrong one binds the wrong bytes: unreadable, never a clear (R3-N1).
        return None, asked
    try:
        doc = json.loads(raw)
    except ValueError:
        return None, asked
    return (doc if isinstance(doc, dict) and doc.get("schema_id") == ROW_REPORT_SCHEMA else None), asked


def receipt_drift_standing(record: dict[str, Any], who: str) -> bool:
    if "drift_standing" not in record:
        return False
    value = record["drift_standing"]
    if type(value) is not bool:
        raise Refusal(f"{who}: its receipt's drift_standing is {value!r}, not a JSON Boolean. repair the holder, "
                      "then rerun")
    return value


def require_marker_agreement(row: dict[str, Any], record: dict[str, Any]) -> None:
    flag = receipt_drift_standing(record, f"batch-landing row {row['text']!r}")
    if flag != bool(row.get("drift_standing")):
        raise Refusal(f"batch-landing row {row['text']!r} and its receipt disagree about drift-standing: "
                      f"the row marker is {bool(row.get('drift_standing'))}, the receipt's drift_standing is "
                      f"{flag}. repair the holder, then rerun")


def older_marker_problems(rows: Sequence[dict[str, Any]]) -> list[str]:
    problems = []
    for row in rows:
        who = f"{row['branch']} {row['sha'][:12]}"
        try:
            record = json.loads(Path(row["receipt"]).read_bytes())
        except (OSError, ValueError) as exc:
            problems.append(f"{who}: its receipt {row['receipt']} cannot be read to check its drift-standing marker: {exc}")
            continue
        if not isinstance(record, dict):
            problems.append(f"{who}: its receipt {row['receipt']} is not a JSON object")
            continue
        if record.get("head") != row["sha"]:
            problems.append(f"{who}: its receipt names commit {record.get('head')!r}, not the row's {row['sha']}")
            continue
        require_marker_agreement(row, record)
    return problems


def earlier_member(row: dict[str, str], start: str) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    """One earlier landing's receipt, report and row report, read from its `batch-landing` row.

    Every binding is re-hashed here: the receipt names the row's commit and the batch-start, and the receipt's
    SHA-256 binds the report and row report. A swapped, edited or wrong-member file is (None, why), which
    `batch-check` turns into a trigger, never into silence (review SOL D2, ASTRA F4).
    """
    path = Path(row["receipt"])
    who = f"{row['branch']} {row['sha'][:12]}"
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return None, f"{who}: cannot read its receipt {path}: {exc}"
    try:
        record = json.loads(raw)
    except ValueError as exc:
        return None, f"{who}: its receipt {path} is not JSON: {exc}"
    if not isinstance(record, dict):
        return None, f"{who}: its receipt {path} is not a JSON object"
    if light_only(record):
        return None, f"{who}: its Concepts-only receipt has no full report to compare"
    if record.get("head") != row["sha"]:
        return None, f"{who}: its receipt names commit {record.get('head')!r}, not the row's {row['sha']}"
    if record.get("base") != start:
        return None, (f"{who}: its receipt was measured against {record.get('base')!r}, "
                      f"not the batch-start {start}")
    if record.get("exit_code") not in (0, 1):
        return None, (f"{who}: its receipt records landing checker exit {record.get('exit_code')!r}, so it did not "
                      "land as a batch member")
    require_marker_agreement(row, record)
    try:
        report_text = receipt_report(record, f"{who}'s receipt")
    except Refusal as exc:
        return None, str(exc)
    report = batch_report(report_text)
    if report is None:
        return None, f"{who}: its report is not the JSON the landing check writes"
    written = json.loads(report_text)
    if written.get("commit") != row["sha"] or written.get("base") != start:
        return None, (f"{who}: its report was written for commit {written.get('commit')!r} against "
                      f"{written.get('base')!r}, not for the row's {row['sha']} against {start}")
    if not shows_what_changed(report, []):
        return None, f"{who}: its report does not print the comparison lines a batch needs"
    rows, asked = receipt_rows(record)
    if rows is None:
        return None, f"{who}: its receipt " + ("records a row report that cannot be read" if asked
                                               else "records no row report")
    if rows.get("base") != start:
        return None, f"{who}: its row report was written against {rows.get('base')!r}, not the batch-start {start}"
    exports = receipt_exports(record, f"{who}'s receipt", path.absolute().parent)
    return {"row": row, "report": report, "rows": rows, "exports": exports}, None


def require_concepts_batch(shared, start, head, predecessor, record, rows):
    require_concepts_scope(shared, record, predecessor, head)
    validate_concepts_report(Path(record["report"]).parent, record, head, predecessor, record["shard_exit_code"])
    if record["exit_code"] != 0:
        raise Refusal(f"the Concepts-only checker exited {record['exit_code']}; the batch member must pass both checks")
    if rows:
        prior = rows[-1]
        prior_record = batch_receipt(Path(prior["receipt"]))
        if not light_only(prior_record):
            raise Refusal("the previous member has a full landing report; use --compare-full to compare full reports")
        prior_base = rows[-2]["sha"] if len(rows) > 1 else start
        if prior_record["head"] != predecessor or prior_record["base"] != start or prior_record["exit_code"] != 0:
            raise Refusal("the previous Concepts-only receipt does not bind passing checks to the previous member")
        require_concepts_scope(shared, prior_record, prior_base, predecessor)
        validate_concepts_report(Path(prior["receipt"]).parent, prior_record, predecessor, prior_base,
                                 prior_record["shard_exit_code"])
        reverted = changed_paths(shared, predecessor, head) - changed_paths(shared, start, head)
        if reverted:
            raise Refusal("this landing puts back paths changed earlier in the batch: " + ", ".join(sorted(reverted)))


def batch_check(shared: Path, lock_dir: Path, receipt_path: Path, check_source: Optional[Path]) -> int:
    record = batch_receipt(receipt_path)
    start, head, code = record["base"], record["head"], record["exit_code"]
    shown = git(shared, "rev-parse", ORIGIN_MAIN + "^{commit}", check=False)
    if shown.returncode:
        raise Refusal(f"cannot read the fetched origin/main in {shared}; fetch it first")
    main = sha(shown.stdout.strip(), "fetched origin/main")
    if not is_ancestor(shared, start, main):
        raise Refusal(f"the receipt's batch-start {start} is not on the fetched origin/main {main}")
    holder = holder_verdict(lock_dir)
    if not holder["held"]:
        raise Refusal(f"no batch is open: the landing lock is free, so there is nothing for this landing to stay in")
    fields = holder["fields"]
    if fields.get("batch-start-conflict"):
        raise Refusal("holder.txt names two batch-starts: " + fields["batch-start-conflict"]
                      + "; " + START_REPAIR)
    if fields.get("batch-start") != start:
        raise Refusal(f"the receipt's base {start} is not the open batch's batch-start "
                      f"({fields.get('batch-start') or 'none'} in holder.txt)")
    earlier_rows, malformed = batch_rows(fields)
    if malformed:
        raise Refusal(unread_rows(malformed) + ". Repair the holder, then rerun")
    # The chain from the batch-start to current main is the record of what has landed: check it before numbering
    # this member, so a pushed landing missing from the holder is a refusal to repair, never a silent first member
    # (review ASTRA F3).
    unlisted, why = batch_chain(shared, start, earlier_rows, main)
    if why:
        raise Refusal(why + ". Repair the holder, then rerun")
    if unlisted:
        raise Refusal(f"{len(unlisted)} commit(s) on the fetched origin/main since batch-start {start} have no "
                      "`batch-landing` row: " + ", ".join(name[:12] for name in unlisted[:10])
                      + f". {ROW_REPAIR} adds one line per landing; repair the holder, then rerun")
    require_batch_limits(shared, start, fields, earlier_rows, holder)
    own_base = earlier_rows[-1]["sha"] if earlier_rows else None
    predecessor = own_base or start
    resolved_head = commit_or_refuse(shared, head, "the receipt's commit")
    if not is_ancestor(shared, start, resolved_head):
        raise Refusal(f"the receipt's commit {resolved_head} is not a descendant of its batch-start {start}:"
                      " a batch member is rebased on the batch-start")
    if is_ancestor(shared, resolved_head, main):
        raise Refusal(f"the receipt's commit {resolved_head} is already on the fetched origin/main {main}: a member's "
                      "receipt names the commit it is about to push, so run check on the new commit")
    if not is_ancestor(shared, predecessor, resolved_head):
        raise Refusal(f"the receipt's commit {resolved_head} is not a descendant of the batch's current main "
                      f"{predecessor}: the push would not be a fast-forward")
    require_concepts_scope(shared, record, predecessor, resolved_head)
    marker_problems = older_marker_problems(earlier_rows)
    if light_only(record):
        try:
            if marker_problems:
                raise Refusal("; ".join(marker_problems))
            require_concepts_batch(shared, start, resolved_head, predecessor, record, earlier_rows)
        except Refusal as exc:
            say(f"This landing cannot stay in the batch: {exc}")
            return 1
        say("Both Concepts-only checks passed. This landing may stay in the batch.")
        return 0
    report_text = receipt_report(record, "receipt")
    report = batch_report(report_text)
    if report is not None:
        written = json.loads(report_text)
        if written.get("commit") != head or written.get("base") != start:
            raise Refusal(f"the receipt names commit {head} against batch-start {start}, but its report was written "
                          f"for commit {written.get('commit')!r} against {written.get('base')!r}: the receipt does not "
                          "bind this report, so rerun check on this commit")
    rows, rows_asked = receipt_rows(record)
    rows_unread: list[str] = []
    if rows is None:
        rows_unread.append("this member's, which its receipt " + ("records and cannot be read" if rows_asked else
                                                                 "does not record: check with --base <batch-start> so "
                                                                 "it writes one"))
    elif rows.get("base") != start:
        rows_unread.append(f"this member's, which was written against {rows.get('base') or 'no base'}")
        rows = None
    # The strict rule compares a member with the one before it, so only the last row's receipt is read: the earlier
    # ones were each enforced when they landed, and re-hashing one the comparison does not read adds nothing.
    earlier: list[dict[str, Any]] = []
    earlier_unread: list[str] = older_marker_problems(earlier_rows[:-1])
    if earlier_rows:
        member, why = earlier_member(earlier_rows[-1], start)
        if member is None:
            earlier_unread.append(why)
        else:
            earlier.append(member)
    source_text = None
    if check_source is not None:
        try:
            source_text = check_source.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            raise Refusal(f"cannot read --check-source {check_source}: {exc}") from exc
    export_context = (receipt_exports(record, "receipt", receipt_path.absolute().parent),
                      earlier[-1].get("exports", []) if earlier else [])
    code_out, lines, _difference = judge_batch_member(shared, start, code, report, rows, rows_unread, earlier,
                                                      earlier_unread, own_base, resolved_head, source_text,
                                                      len(earlier_rows) + 1,
                                                      record.get("drift_standing") is True, export_context)
    for line in lines:
        say(line)
    return code_out


def batch_chain(shared: Path, start: str, rows: Sequence[dict[str, str]], main: str,
                main_name: str = "the fetched origin/main") -> tuple[list[str], Optional[str]]:
    """Whether the `batch-landing` rows read as a chain of landings from the batch-start to main.

    A row names one landing: its branch and the main SHA it pushed, which covers every commit that fast-forward
    brought in, however many there are. So the rows climb from the batch-start, each an ancestor of the next, and
    the last must be the current main: main commits above it, or a row off the chain, mean the record and main
    disagree. Returns the main commits no row covers, and why the rows are not such a chain (None when they are).
    """
    if not on_main(shared, start, main):
        return [], f"batch-start {start} is not on {main_name} {main}; {START_REPAIR}"
    last = {"sha": start, "text": ""}
    for row in rows:
        named = f"{row['sha'][:12]} ({row['branch']})"
        if not on_main(shared, row["sha"], main):
            return [], (f"the `batch-landing` row {named} is not on {main_name} {main}: it was mistyped or never pushed. "
                        f"`{LOCK_COMMAND} renew --drop {landing_argument(row['text'])}` removes it, and {ROW_REPAIR} "
                        "adds the right one")
        if not is_ancestor(shared, last["sha"], row["sha"]):
            broken = (f"the `batch-landing` rows are not a chain from the batch-start: {named} does not descend from "
                      f"{last['sha'][:12]}")
            if not last["text"]:
                return [], f"{broken}, the batch-start. " + late_start_or_wrong_row(row)
            if is_ancestor(shared, row["sha"], last["sha"]):
                moved = landing_argument(row["text"])
                return [], f"{broken}. `{LOCK_COMMAND} renew --drop {moved} --line {moved}` puts the rows in order"
            return [], (f"{broken}, and one of the two was never main's own commit. `{LOCK_COMMAND} renew --drop "
                        f"{landing_argument(row['text'])}` or `--drop {landing_argument(last['text'])}` removes it")
        last = row
    return git(shared, "rev-list", f"{last['sha']}..{main}").stdout.split(), None


def require_open_batch(shared: Path, start: str, main: str,
                       holder: Optional[dict[str, Any]] = None) -> list[dict[str, str]]:
    """A batch member's base is accepted only while holder.txt still opens that batch and lists every landing since.

    Returns the validated rows. Review R7-B1: the caller hands these to `require_batch_judgment`, so nothing reads
    `holder.txt` a second time and judges a different batch from the one this accepted.
    """
    if holder is None:
        holder = holder_verdict(LOCK_DIR)
    if not holder["held"]:
        raise Refusal(f"no open batch: {LOCK_DIR / 'held/holder.txt'} cannot be read, and a member's receipt is verified "
                      "against its batch-start only inside the batch")
    fields = holder["fields"]
    if fields.get("batch-start-conflict"):
        raise Refusal("holder.txt names two batch-starts: " + fields["batch-start-conflict"]
                      + "; " + START_REPAIR)
    named = fields.get("batch-start")
    if named != start:
        raise Refusal(f"batch-start {start} is not the open batch's batch-start ({named or 'none'} in holder.txt)")
    rows, malformed = batch_rows(fields)
    if malformed:
        raise Refusal(unread_rows(malformed))
    unlisted, why = batch_chain(shared, start, rows, main)
    if why:
        raise Refusal(why + ". Repair the holder, then rerun")
    if unlisted:
        raise Refusal(f"{len(unlisted)} commit(s) on origin/main since batch-start {start} are not listed as a "
                      "`batch-landing: <branch> <sha> <receipt>` row in holder.txt whose chain ends at the current "
                      "main: " + ", ".join(name[:12] for name in unlisted[:10])
                      + f". {ROW_REPAIR} adds one. Repair the holder, then rerun")
    require_batch_limits(shared, start, fields, rows, holder)
    return rows


CLOSE_PATHS = ("Plans/.plan_migration/",)


def batch_close_outside(changed: Sequence[str]) -> list[str]:
    """Paths a batch's closing follow-up may not change: the snapshot and the baseline are its own."""
    return sorted(name for name in changed
                  if name != BASELINE_FILE and not name.startswith(CLOSE_PATHS))


def require_closing_follow_up(shared: Path, pinned: str, head: str) -> None:
    changed = changed_paths(shared, pinned, head)
    if not changed:
        raise Refusal("a batch's closing follow-up changes the plan-migration snapshot and "
                      f"{BASELINE_FILE}; this commit changes nothing, so there is no follow-up to verify")
    outside = batch_close_outside(changed)
    if outside:
        raise Refusal("a batch's closing follow-up changes only the plan-migration snapshot and "
                      f"{BASELINE_FILE}; this commit also changes " + ", ".join(outside[:10])
                      + ". Land that as its own landing outside the batch, or reduce this one to the snapshot and the "
                        "baseline")
    if BASELINE_FILE not in changed:
        raise Refusal(f"a batch's closing follow-up must include {BASELINE_FILE}, the baseline its landings are judged "
                      "against; this commit changes only the snapshot")
    owed = owed_follow_up(shared, head)
    if owed:
        raise Refusal(f"a batch that changed Plans/ closes with snapshot-current: after this follow-up {owed}. "
                      "Run snapshot-current at the batch's final main, then record the baseline and check again")


def require_batch_close(shared: Path, pinned: str, head: str,
                        holder: Optional[dict[str, Any]] = None) -> str:
    """The open batch's closing follow-up, bound to its last landing, or a refusal.

    Review OPUS A1: the ordinary `verify` must not be a way past the batch judgment, so the one landing the rule
    needs after a batch's last member has its own route: `holder.txt` must still open the batch, `origin/main` must
    be its last `batch-landing` row, and the commit may change only the plan-migration snapshot and the baseline.
    """
    if holder is None:
        holder = holder_verdict(LOCK_DIR)
    if not holder["held"]:
        raise Refusal("--batch-close closes an open batch, and the landing lock is free: there is no batch to close")
    fields = holder["fields"]
    if fields.get("batch-start-conflict"):
        raise Refusal("holder.txt names two batch-starts: " + fields["batch-start-conflict"]
                      + "; " + START_REPAIR)
    start = fields.get("batch-start")
    if not start:
        raise Refusal("--batch-close closes an open batch, and holder.txt names no batch-start")
    if not valid_full_sha(start):
        raise Refusal(f"batch-start is not a full 40-character SHA: {start!r}")
    if not is_ancestor(shared, start, pinned):
        raise Refusal(f"batch-start {start} is not on the fetched origin/main {pinned}")
    rows, malformed = batch_rows(fields)
    if malformed:
        raise Refusal(unread_rows(malformed))
    if not rows:
        raise Refusal(f"the open batch lists no landing, and origin/main is its batch-start {start}: there is nothing to "
                      "close, so release the lock instead")
    unlisted, why = batch_chain(shared, start, rows, pinned)
    if why:
        raise Refusal(why + ". Repair the holder, then rerun")
    if rows[-1]["sha"] != pinned:
        raise Refusal(f"origin/main is {pinned}, but the batch's last landing is {rows[-1]['sha']}: a closing follow-up "
                      "is verified against the main its last landing pushed, so fetch and verify again")
    require_closing_follow_up(shared, pinned, head)
    return start


def require_record_bytes(path: Path, raw: bytes, record: dict[str, Any], batch: bool, *,
                         exports: bool = False) -> None:
    """The bytes verification read are still the bytes on disk: the receipt, and in batch mode its report and rows."""
    if path.read_bytes() != raw:
        raise Refusal(f"receipt changed during verification: {path}")
    if not batch:
        return
    if record.get("kind") == CONCEPTS_ONLY:
        result = record if light_only(record) else record["concepts_comparison"]
        validate_concepts_report(path.parent, result, record["head"], record["concepts_base"],
                                 record["shard_exit_code"])
    for key, digest, label in (("report", "report_sha256", "report"),
                               ("row_report", "row_report_sha256", "row report")):
        name = record.get(key)
        if not isinstance(name, str) or not name:
            continue
        try:
            current = Path(name).read_bytes()
        except OSError as exc:
            raise Refusal(f"the {label} {name} changed during verification: {exc}") from exc
        recorded = record.get(digest)
        if not isinstance(recorded, str) or hashlib.sha256(current).hexdigest() != recorded:
            raise Refusal(f"the {label} {name} no longer matches the SHA-256 its receipt records: it changed during "
                          "verification")
    if not exports:
        return
    for entry in record.get("export_reports") or []:
        name = entry.get("path") if isinstance(entry, dict) else None
        if not isinstance(name, str):
            raise Refusal("the receipt has a malformed export binding")
        try:
            current = contained_export_bytes(name, path.parent, "receipt")
        except Refusal as exc:
            raise Refusal(f"the export {name} changed during verification: {exc}") from exc
        recorded = entry.get("sha256")
        if not isinstance(recorded, str) or hashlib.sha256(current).hexdigest() != recorded:
            raise Refusal(f"the export {name} no longer matches the SHA-256 its receipt records: it changed during "
                          "verification")


def require_batch_judgment(shared: Path, start: str, head: str, predecessor: str,
                           record: dict[str, Any], rows: Sequence[dict[str, str]], total: int,
                           *, receipt_folder: Path, emit: bool = True) -> None:
    """The strict rule, judged here and now under the lock: an earlier `batch-check` result is never enough.

    Review ASTRA A2-4: `batch-check` runs before the lock, and a landing can hand over between it and the push, so a
    candidate admitted as the first member can become a second member whose report is not the new one's. `verify`
    therefore judges the receipt it is about to verify against the pinned `predecessor` it publishes on, reading the
    previous member's receipt from the rows `require_open_batch` just validated.

    Review R7-B1: those rows, never a second read of `holder.txt`. A read after the validation could see a cleared,
    edited or malformed holder and fall back to "first member"; here an empty row list is only a first member when
    the pinned predecessor is the batch-start, and anything else refuses.
    """
    if rows:
        if rows[-1]["sha"] != predecessor:
            raise Refusal(f"the batch's last landing is {rows[-1]['sha']}, but this verification pins origin/main at "
                          f"{predecessor}: the judgment and the publication would not be about the same predecessor")
    elif predecessor != start:
        # The row list require_open_batch validated is empty, but origin/main is past the batch-start: the holder no
        # longer names the landing this verification publishes on. Fail closed (review R7-B1).
        raise Refusal(f"this verification pins origin/main at {predecessor}, but holder.txt lists no `batch-landing` "
                      f"row and its batch-start is {start}: the record of what landed inside the batch is gone. Repair "
                      "the holder with every landing, then rerun")
    marker_problems = older_marker_problems(rows)
    if light_only(record):
        if marker_problems:
            raise Refusal("this landing cannot stay in the batch: " + "; ".join(marker_problems))
        require_concepts_batch(shared, start, head, predecessor, record, rows)
        return
    earlier: list[dict[str, Any]] = []
    earlier_unread: list[str] = older_marker_problems(rows[:-1])
    if rows:
        member, why = earlier_member(rows[-1], start)
        if member is None:
            earlier_unread.append(why)
        else:
            earlier.append(member)
    report = batch_report(receipt_report(record, "receipt"))
    rows_doc, rows_asked = receipt_rows(record)
    rows_unread: list[str] = []
    if rows_doc is None:
        rows_unread.append("this member's, which its receipt "
                           + ("records and cannot be read" if rows_asked else "does not record"))
    elif rows_doc.get("base") != start:
        rows_unread.append(f"this member's, which was written against {rows_doc.get('base') or 'no base'}")
        rows_doc = None
    export_context = (receipt_exports(record, "receipt", receipt_folder),
                      earlier[-1].get("exports", []) if earlier else [])
    _code, lines, differences = judge_batch_member(shared, start, record["exit_code"], report, rows_doc, rows_unread,
                                                   earlier, earlier_unread, predecessor if rows else None, head, None,
                                                   total, record.get("drift_standing") is True, export_context)
    if differences:
        summary = [f"{len(differences)} differences; the first decides"] if len(differences) > 1 else []
        summary.extend([line for line in lines if line.startswith("excused rows: ")][-1:])
        raise Refusal("\n".join([
            *summary,
            f"this landing cannot stay in the batch: {differences[0][1]}. Close the batch with its follow-up at the "
            "current main, then rebase on the new origin/main, rerun the check alone and judge it as usual",
        ]))
    if emit:
        for line in lines:
            if line.startswith(("excused by the ", "no trigger", "judge first: ")):
                say(line)


def read_landing_receipt(path):
    path = path.absolute()
    folder = require_run_folder(path.parent)
    if path.name != "record.json" or path.is_symlink():
        raise Refusal("use the record.json receipt printed by pm-land.py check")
    raw = path.read_bytes()
    record = json.loads(raw)
    if not isinstance(record, dict):
        raise Refusal("receipt is not a JSON object")
    host = record["host"]
    if host not in HOSTS:
        raise Refusal(f"unknown checking host in receipt: {host}")
    return path, folder, raw, record


def verify_witness(folder, host, raw):
    digest = hashlib.sha256(raw).hexdigest()
    verifier = Path(__file__).read_text(encoding="utf-8")
    for attempt in range(SSH_FAILURE_LIMIT):
        result = ssh(host, "python3", "-B", "-", str(folder), host, digest, input_text=verifier, check=False)
        if result.returncode != 255 or attempt + 1 == SSH_FAILURE_LIMIT:
            break
        time.sleep(15)
    if result.returncode:
        raise Refusal(f"could not verify the receipt witness on {host} (exit {result.returncode}):"
                      f" {result.stderr.strip()}")


def require_single_landing(pinned: str, holder: Optional[dict[str, Any]] = None) -> Optional[str]:
    # Review OPUS A1: the single-landing route must not skip a batch's judgment. An open batch whose
    # batch-start is behind origin/main has landed at least one member, so nothing ordinary lands until it
    # closes; a batch with nothing landed yet is still at its batch-start and passes, as its first member
    # is judged exactly as a single landing.
    if holder is None:
        holder = holder_verdict(LOCK_DIR)
    fields = holder["fields"] if holder["held"] else {}
    if fields.get("batch-start-conflict"):
        raise Refusal("holder.txt names two batch-starts: " + fields["batch-start-conflict"]
                      + "; " + START_REPAIR)
    malformed = batch_rows(fields)[1]
    if malformed:
        raise Refusal(unread_rows(malformed))
    start = fields.get("batch-start")
    if not start and (fields.get("batch-landing") or fields.get("batch-first-push")
                      or fields.get("batch-first-push-conflict")):
        raise Refusal("holder.txt carries batch landing/push lines without a `batch-start:` line; "
                      + START_REPAIR)
    if start and not valid_full_sha(start):
        raise Refusal(f"holder.txt names a batch-start that is not a full 40-character SHA: {start!r}; "
                      + START_REPAIR)
    if start and pinned != start:
        raise Refusal(f"holder.txt names an open batch at batch-start {start}, and origin/main {pinned} has "
                      "moved past it: a landing inside the batch is verified with --batch-start <that SHA>, and "
                      "the batch's closing follow-up with --batch-close. Nothing else lands until it closes")
    return start


def require_verified_batch_member(shared, start, pinned, head, record, holder=None, *, receipt_folder: Path,
                                  emit: bool = True):
    rows = require_open_batch(shared, start, pinned, holder)
    if record["exit_code"] not in (0, 1):
        raise Refusal(f"the receipt records landing checker exit {record['exit_code']}: a batch member may only "
                      "stay on exit 0 or 1, so this landing is judged by its report, not as a batch member")
    if not light_only(record) and not record.get("row_report"):
        raise Refusal("the receipt records no row report: inside a batch, check with --base <full batch-start> on "
                      "a landing check that prints --row-report, so the next member has what it compares with")
    if not is_ancestor(shared, pinned, head):
        raise Refusal(f"origin/main {pinned} is not an ancestor of the checked commit {head}: rebase on the current "
                      "origin/main and check again, so the push is a fast-forward")
    # The strict rule, judged under the lock against the pinned predecessor: an earlier batch-check is never
    # enough, because the handoff can change which member this receipt is (review ASTRA A2-4). It reads the
    # rows validated just above, never `holder.txt` again (review R7-B1).
    require_batch_judgment(shared, start, head, pinned, record, rows, len(rows) + 1,
                           receipt_folder=receipt_folder, emit=emit)


def verify_concepts_publication(root, lease, head, receipt):
    # The lease is also the input scope. Keep it usable if one push target already published this commit.
    path, folder, raw, record = read_landing_receipt(receipt)
    if record.get("kind") != CONCEPTS_ONLY:
        raise Refusal("publish --receipt expects a Concepts-only receipt")
    require_concepts_scope(root, record, lease, head)
    base = sha(record["base"], "checked base")
    if not is_ancestor(root, base, lease):
        raise Refusal("Concepts-only receipt base must be on the publication lease")
    tree = revision(root, head + "^{tree}")
    verify_record(folder, record, record["host"], record["topic"], head, tree, base)
    if record["exit_code"] not in (0, 1):
        raise Refusal(f"receipt checker exit {record['exit_code']} blocks publication")
    if record["shard_exit_code"] != 0:
        raise Refusal(f"receipt shard check exit {record['shard_exit_code']} blocks publication")
    verify_witness(folder, record["host"], raw)
    publication_preflight(root, base, head, record["ignored_inputs"])
    require_record_bytes(path, raw, record, True)
    ref = record["topic"]
    tips = origin_refs(root, MAIN_REF, ref)
    if tips[ref] != head:
        raise Refusal(f"published topic {ref} changed from checked commit {head} to {tips[ref]}")
    if tips[MAIN_REF] not in (lease, head):
        raise Refusal(f"published origin/main {tips[MAIN_REF]} differs from publication lease {lease}")
    if revision(root, MAIN_REF) != head:
        raise Refusal("local main changed during receipt verification")
    # Even if a push target already has head, judge the same predecessor and batch rows as the first push.
    start = require_single_landing(lease) if base == lease else base
    if start is not None:
        require_verified_batch_member(root, start, lease, head, record, receipt_folder=folder)


def verify_receipt(path, commit=None, base=None, batch_start=None, batch_close=False):
    route = "verify"
    if batch_close:
        route = "verify --batch-close"
    elif batch_start is not None:
        route = "verify --batch-start"
    entry = require_held_lock(LOCK_DIR, route)
    entry_hold = hold_identity(LOCK_DIR, entry)
    path, folder, raw, record = read_landing_receipt(path)
    host = record["host"]
    head = sha(record["head"] if commit is None else commit, "target commit")
    checked_base = sha(record["base"] if base is None else base, "checked base")
    ref = record["topic"]
    if check_ref(ref.removeprefix("refs/heads/")) != ref:
        raise Refusal(f"invalid topic ref in receipt: {ref}")
    tree = revision(SHARED, head + "^{tree}")
    verify_record(folder, record, host, ref, head, tree, checked_base)
    # One publication tip, read once and pinned: every later read must still be this commit, and the hand push
    # leases on exactly the value printed at the end (review SOL D1, ASTRA F1/F2).
    pinned = full_main(SHARED)
    require_concepts_scope(SHARED, record, pinned, head)
    if batch_close and record.get("kind") == CONCEPTS_ONLY:
        raise Refusal("a batch closing follow-up requires a full landing receipt")
    closing = None
    if batch_start is None:
        if pinned != checked_base:
            raise Refusal(f"shared origin/main differs from the receipt base {checked_base}; fetch and check again")
        if batch_close:
            closing = require_batch_close(SHARED, pinned, head, entry)
        else:
            require_single_landing(pinned, entry)
    else:
        # Batch mode: the receipt's base is the batch-start, which is behind main once the first member pushed.
        # The rule's own record must still open exactly that batch, and every commit main has landed since it
        # must be one of its listed landings: a receipt never covers a commit the batch does not name.
        checked_batch = sha(batch_start, "batch-start")
        if checked_base != checked_batch:
            raise Refusal(f"a batch member's receipt base is {checked_base}, but --batch-start is {checked_batch}. Inside "
                          "a batch, check with --base <full batch-start> so the receipt is judged against the batch.")
        require_verified_batch_member(SHARED, checked_batch, pinned, head, record, entry, receipt_folder=folder,
                                      emit=False)
    if git(SHARED, "symbolic-ref", "--quiet", "HEAD", check=False).stdout.strip() != MAIN_REF:
        raise Refusal("shared checkout must be on main")
    shared_head = revision(SHARED, "HEAD^{commit}")
    behind = (lambda base: shared_head != head and not is_ancestor(SHARED, shared_head, base))
    if batch_start is not None:
        consistent = not behind(pinned) and is_ancestor(SHARED, checked_base, head)
    else:
        consistent = not behind(checked_base) and is_ancestor(SHARED, checked_base, head)
    if not consistent:
        raise Refusal(f"shared HEAD {shared_head} or candidate {head} is inconsistent with base {checked_base}")
    verify_witness(folder, host, raw)
    tips = origin_refs(SHARED, MAIN_REF, ref)
    if tips[MAIN_REF] != pinned:
        raise Refusal(f"origin/main moved from {pinned} to {tips[MAIN_REF]} during verification")
    if batch_start is not None:
        # Re-read the rule's record after the witness: an open batch, every landing named, no unlisted commit.
        require_open_batch(SHARED, checked_base, pinned)
    if closing is not None:
        # R8-N3: the witness runs for a while and the holder can be rewritten under it; the close is bound to the
        # batch it read, so a holder that no longer opens it refuses here rather than after publication.
        closing = require_batch_close(SHARED, pinned, head)
    if tips[ref] != head:
        raise Refusal(f"published topic {ref} changed from checked commit {head} to {tips[ref]}")
    publication_preflight(SHARED, checked_base, head, record["ignored_inputs"])
    require_record_bytes(path, raw, record, batch_start is not None or record.get("kind") == CONCEPTS_ONLY,
                         exports=batch_start is not None)
    moved = full_main(SHARED)
    if moved != pinned:
        raise Refusal(f"origin/main moved from {pinned} to {moved} during verification")
    holder = require_hold_at(LOCK_DIR, route, "the lease is printed")
    if batch_start is not None or batch_close:
        require_lease_hold(LOCK_DIR, holder, entry_hold, f"{route} before the lease is issued")
    if batch_start is not None:
        require_verified_batch_member(SHARED, checked_base, pinned, head, record, holder, receipt_folder=folder)
        against = f"batch-start {checked_base} on {host}"
    elif batch_close:
        closing = require_batch_close(SHARED, pinned, head, holder)
        against = f"{checked_base} on {host} as the closing follow-up of the batch at {closing}"
    else:
        require_single_landing(pinned, holder)
        against = f"{checked_base} on {host}"
    require_same_hold_at(LOCK_DIR, route, "the lease is issued", entry_hold)
    record_publish_lease(LOCK_DIR, pinned, head, entry_hold)
    say(f"Verified {head} against {against}. Landing checker exit {record['exit_code']}.")
    say(f"PUBLISH_LEASE={pinned}")
    if record.get("kind") == CONCEPTS_ONLY:
        say(f"Pass --receipt {shlex.quote(str(path))} to publish this Concepts-only landing.")
    return 0


def require_run_folder(folder):
    if folder.is_symlink() or folder.parent != RUNS or folder.resolve(strict=True).parent != RUNS.resolve(strict=True):
        raise Refusal(f"receipt folder is outside the landing evidence directory: {folder}")
    return folder


def require_host(host):
    if socket.gethostname() != MACHINES[host]:
        raise Refusal(f"SSH reached {socket.gethostname()}, expected {MACHINES[host]}")


def verify_worker(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("host", choices=HOSTS)
    parser.add_argument("receipt_sha256")
    args = parser.parse_args(argv)
    require_host(args.host)
    remote_verify(require_run_folder(args.folder), args.receipt_sha256)
    return 0


def worker_main(argv):
    parser = argparse.ArgumentParser()
    jobs = parser.add_subparsers(dest="mode", required=True)
    check = jobs.add_parser("check")
    check.add_argument("host", choices=HOSTS)
    check.add_argument("ref")
    check.add_argument("head")
    check.add_argument("tree")
    check.add_argument("base")
    check.add_argument("main", nargs="?", default=None)
    check.add_argument("rows", nargs="?", default="")
    check.add_argument("--concepts-only", action="store_true")
    check.add_argument("--compare-full", action="store_true")
    check.add_argument("--drift-standing", action="store_true")
    cleanup = jobs.add_parser("cleanup")
    cleanup.add_argument("host", choices=HOSTS)
    args = parser.parse_args(argv)
    folder = require_run_folder(Path(__file__).absolute().parent)
    require_host(args.host)
    if args.mode == "check":
        if args.compare_full and not args.concepts_only:
            check.error("--compare-full requires --concepts-only")
        lock = hold_host_lock(folder, args.host, args.ref, args.head)
        if lock is None:
            if not (folder / HOST_REFUSAL_FILE).exists():
                print(f"{args.host} is held by another landing check; this job did nothing.", flush=True)
            return 0
        try:
            options = {"concepts_only": True, "compare_full": args.compare_full} if args.concepts_only else {}
            if args.drift_standing:
                options["drift_standing"] = True
            remote_check(folder, args.host, args.ref, args.head, args.tree, args.base, args.main, args.rows == "rows",
                         **options)
        finally:
            lock.release()
    else:
        remote_cleanup(folder, args.host)
    return 0


def main(argv=None):
    try:
        if __file__ == "<stdin>":
            stdin_args = sys.argv[1:] if argv is None else list(argv)
            if stdin_args[:1] == ["probe-host-lock"]:
                return probe_worker(stdin_args[1:])
            return verify_worker(argv)
        if Path(__file__).name == "worker.py":
            return worker_main(argv)
        parser = argparse.ArgumentParser(description=__doc__)
        commands = parser.add_subparsers(dest="command", required=True)
        check = commands.add_parser("check", help="run remote landing checks on a pushed branch")
        check.add_argument("branch")
        check.add_argument("--on", choices=HOSTS, default=DEFAULT_HOST)
        check.add_argument("--host-wait-minutes", type=float, default=HOST_WAIT_MINUTES,
                           help="how long to wait while another landing check holds the host's lease before giving "
                                f"up with exit 3 (default: {HOST_WAIT_MINUTES})")
        check.add_argument("--base", help="the commit this branch is measured against: the fetched origin/main by "
                                          "default; inside a batch, its full batch-start SHA")
        check.add_argument("--concepts-only", action="store_true",
                           help="check shards and path references on a Concepts-only change")
        check.add_argument("--compare-full", action="store_true",
                           help="also run the full landing check and use its exit for the landing")
        check.add_argument("--drift-standing", action="store_true",
                           help="record stream E's DRIFT-STANDING OK for this branch (pm-ea-lead or DG5, "
                                "codex-ea-c12-dg5, for a named round that ends in P's re-install) in the receipt; "
                                "the holder row carries the same approval as its fourth token, drift-standing")
        verify = commands.add_parser("verify", help="read-only verification under the hand lander's lock")
        mode = verify.add_mutually_exclusive_group(required=True)
        mode.add_argument("--receipt", type=Path)
        mode.add_argument("--rollback-check", action="store_true", help="check paths before a hand rollback")
        verify.add_argument("--commit")
        verify.add_argument("--base")
        verify.add_argument("--batch-start", metavar="SHA", help="verify a batch member: the receipt's base must be this "
                                                                 "full batch-start, still open in holder.txt with every "
                                                                 "commit main landed since it listed there")
        verify.add_argument("--batch-close", action="store_true",
                            help="verify a batch's closing follow-up: holder.txt must still open the batch, origin/main "
                                 "must be its last batch-landing row, and the commit may change only the plan-migration "
                                 "snapshot and reports/landing-checks/baseline.json")
        verify.add_argument("--from", dest="rollback_from")
        verify.add_argument("--to", dest="rollback_to")
        status = commands.add_parser("batch-status", help="read the rule's batch record in holder.txt, writing nothing")
        status.add_argument("--shared", type=Path, default=SHARED)
        status.add_argument("--lock-dir", type=Path, default=LOCK_DIR)
        lock = commands.add_parser("lock", help="take, renew, release or show the landing lock")
        acts = lock.add_subparsers(dest="act", required=True)
        for act, text in (("take", "take the free lock, or take over a hold whose 90 minutes are over; prints HOLD="),
                          ("renew", "start the 90 minutes of your own hold again and change its lines"),
                          ("release", "free your own hold once its batch, if it has one, is closed"),
                          ("status", "show who holds the lock, its open batch and a command that stopped halfway")):
            one = acts.add_parser(act, help=text, description=text)
            one.add_argument("--shared", type=Path, default=SHARED)
            one.add_argument("--lock-dir", type=Path, default=LOCK_DIR)
            if act != "status":
                one.add_argument("--agent", required=True)
            if act == "take":
                one.add_argument("--branch", required=True)
            if act in ("renew", "release"):
                one.add_argument("--hold", required=True, help="what `lock take` printed after HOLD=")
            if act == "renew":
                one.add_argument("--line", action="append", default=[], metavar="'KEY: VALUE'",
                                 help="set this line of holder.txt; `batch-landing:` lines add up")
                one.add_argument("--drop", action="append", default=[], metavar="'batch-landing: ...'",
                                 help="remove a wrong `batch-landing:` line")
                one.add_argument("--hand-to", metavar="AGENT", help="make this agent the holder; prints its HOLD=")
        member = commands.add_parser("batch-check", help="judge one batch member's report against the previous one's")
        member.add_argument("--receipt", type=Path, required=True,
                            help="the record.json pm-land.py check printed for this member: its commit, batch-start, "
                                 "report, row report and the landing check's exit. The previous member's receipt comes "
                                 "from the last batch-landing row in holder.txt")
        member.add_argument("--repo", type=Path, default=None,
                            help="checkout the receipt's commit and the check's source are read from (default: this worktree)")
        member.add_argument("--lock-dir", type=Path, default=LOCK_DIR, help="the rule's lock directory (default: the landing lock)")
        member.add_argument("--check-source", type=Path, help="the landing check's source at the receipt's commit "
                                                              "(default: scripts/pm-landing-check.py at that commit in --repo)")
        publish = commands.add_parser("publish",
                                      help="push the landed SHA to every configured push target with the lease "
                                           "and verify each")
        publish.add_argument("--repo", type=Path, default=None,
                             help="checkout the landed commit and the remotes are read from (default: this worktree)")
        publish.add_argument("--lease", required=True, help="the PUBLISH_LEASE verify printed: the main every "
                                                            "target must still be at")
        publish.add_argument("--receipt", type=Path, help="the verified Concepts-only record.json from check")
        publish.add_argument("--commit", required=True,
                             help="the landed full SHA, which must match refs/heads/main in --repo")
        copy = commands.add_parser("copy-inputs",
                                   help="copy the gitignored inputs the checks and the plan index read from the "
                                        "shared checkout into a local worktree, keeping the ones already there")
        copy.add_argument("--worktree", type=Path, default=None, help="the worktree to fill (default: this one)")
        args = parser.parse_args(argv)
        if args.command == "copy-inputs":
            return copy_inputs_command(args.worktree or Path(git(Path.cwd(), "rev-parse", "--show-toplevel")
                                                             .stdout.strip()))
        if args.command == "check":
            root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.strip())
            if not (math.isfinite(args.host_wait_minutes) and args.host_wait_minutes >= 0):
                check.error("--host-wait-minutes must be a finite number, 0 or more")
            if args.compare_full and not args.concepts_only:
                check.error("--compare-full requires --concepts-only")
            options = {"host_wait_minutes": args.host_wait_minutes}
            if args.drift_standing:
                options["drift_standing"] = True
            if args.base is not None:
                options["base"] = args.base
            if args.concepts_only:
                options.update(concepts_only=True, compare_full=args.compare_full)
            return check_topic(root, args.branch, args.on, **options)
        if args.command == "lock":
            if args.act == "take":
                return take_lock(args.shared, args.lock_dir, args.agent, args.branch)
            if args.act == "renew":
                return renew_lock(args.shared, args.lock_dir, args.agent, args.hold, args.line, args.drop, args.hand_to)
            if args.act == "release":
                return release_lock(args.shared, args.lock_dir, args.agent, args.hold)
            return lock_status(args.shared, args.lock_dir)
        if args.command == "batch-status":
            return batch_status(args.shared, args.lock_dir)
        if args.command == "batch-check":
            repo = args.repo or Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.strip())
            return batch_check(repo, args.lock_dir, args.receipt, args.check_source)
        if args.command == "publish":
            repo = args.repo or Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.strip())
            return publish_main(repo, args.lease, args.commit, receipt=args.receipt)
        if args.rollback_check:
            if args.batch_start is not None or args.batch_close:
                verify.error("--batch-start and --batch-close verify a receipt and do not go with --rollback-check")
            if not (args.rollback_from and args.rollback_to) or args.commit is not None or args.base is not None:
                verify.error("--rollback-check requires --from and --to and does not take --commit or --base")
            return verify_rollback(args.rollback_from, args.rollback_to)
        if args.rollback_from is not None or args.rollback_to is not None:
            verify.error("--from and --to require --rollback-check")
        if args.batch_close and args.batch_start is not None:
            verify.error("--batch-close and --batch-start do not go together: a closing follow-up is one landing at "
                         "the batch's current main, not a batch member")
        if args.batch_close and args.base is not None:
            verify.error("--batch-close takes no --base: its base is the origin/main the batch's last landing pushed")
        return verify_receipt(args.receipt, args.commit, args.base, args.batch_start, args.batch_close)
    except (Refusal, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"pm-land: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
