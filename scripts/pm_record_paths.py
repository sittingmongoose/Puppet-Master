"""The path form a record may carry: relative to a documented root, never host-absolute.

A record is read on other checkouts and other hosts. `scripts/pm_evidence_paths.py` resolves the
other direction -- a repo-side logical input name to a physical location, explicitly mapped -- and
this module names the form a record publishes:

- the repository root, which every checkout has: `scripts/pm-landing-check.py`;
- the evidence epoch root, `/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/`, which is a
  symlink to `/mnt/Cursor/archive/PuppetMaster-Evidence/event-authority-20261104/` on this host and
  which the campaign's raw evidence lives under: `drafts/PNC019/c12-dg5/...`.

A path under neither root is a working directory -- a scratch run, a temporary directory -- and not
a record location at all: `record_location` returns `None` and names the kind it found, so a writer
can record the absence instead of pinning a path that stops resolving when the run ends. Nothing
here raises, because a record that is written with an honest `None` is recoverable and one written
with a dead absolute path is not.
"""
from __future__ import annotations

from pathlib import Path

REPOSITORY = 'repository'
EVIDENCE = 'evidence'
UNRECORDED = 'unrecorded'

EVIDENCE_EPOCH = 'event-authority-20261104'
EVIDENCE_ROOTS = (
    Path('/mnt/Cursor/PuppetMaster-Evidence'),
    Path('/mnt/Cursor/archive/PuppetMaster-Evidence'),
)


def evidence_epoch_roots() -> tuple[Path, ...]:
    """Every spelling of the campaign's evidence epoch root, resolved.

    Resolved because the mount path is the symlink: a path written as `/mnt/Cursor/PuppetMaster-
    Evidence/...` resolves to `/mnt/Cursor/archive/...`, so the comparison has to be made against
    resolved roots or the shorter spelling would never match.
    """
    return tuple((base / EVIDENCE_EPOCH).resolve() for base in EVIDENCE_ROOTS)


def record_location(root: Path, path: Path | str) -> tuple[str | None, str]:
    """`path` in record form, and which root it is relative to.

    Returns `(posix path relative to that root, kind)`, kind one of REPOSITORY, EVIDENCE and
    UNRECORDED. The path is `None` for UNRECORDED.
    """
    resolved = Path(path).expanduser().resolve()
    repository = Path(root).resolve()
    if resolved.is_relative_to(repository):
        return resolved.relative_to(repository).as_posix(), REPOSITORY
    for epoch in evidence_epoch_roots():
        if resolved.is_relative_to(epoch):
            return resolved.relative_to(epoch).as_posix(), EVIDENCE
    return None, UNRECORDED

