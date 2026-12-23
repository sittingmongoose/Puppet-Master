#!/usr/bin/env python3

from __future__ import annotations

import bisect
import copy
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from pm_tree_reads import UnchangedReads
from pm_ea_postfix_corrections import DIRECTORY as CORRECTION_DIR, RegistryHashes, prior_states, with_row

REGISTRY = "Plans/event_family_registry.json"
DECISION_LOG = "Plans/Decision_Log.md"
RECORD_DIR = "reports/event-authority-20260911/admission-records"
FROZEN = "Plans/.audits/event-authority-2026-08-12/independent-validator/pm_event_authority_independent_validator.py"
STEP_FIELD = "registry_step_event_types"
LANDING_FIELD = "registry_landing"
KNOWN37 = "Plans/.audits/event-authority-2026-08-12/known37_event_types.json"
POST_AUGUST_RECEIPT = "reports/event-authority-20260911/step-10-post-august-admission-receipt.json"

CODES = (
    "registered_more_than_once",
    "registered_without_admission_record",
    "admission_record_not_for_family",
    "admission_record_step_unsupported",
    "registry_row_differs_from_pinned_row",
    "registry_row_differs_from_prepared_row",
    "admission_record_incomplete",
    "registry_before_mismatch",
    "registry_after_mismatch",
    "git_refused",
    "decision_entry_does_not_pin_admission",
    "admission_landing_record_missing",
    "admission_record_without_registration",
)

_FROZEN: dict = {}
_HISTORY: dict = {}
_LINEAGES: dict = {}
LINEAGES_KEPT = 6
OWNER_CORRECTIONS = "scripts/pm_ea_reviewed_owner_corrections.json"
_GIT: dict = {}
_POST_AUGUST: dict = {}


def canonical_sha256(value) -> str:
    """The DL-077 row recipe: sorted keys, compact separators, UTF-8."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def rendered(doc: dict) -> bytes:
    """The registry exactly as the admission writer writes it."""
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def load_registry(root: Path = ROOT) -> dict:
    return json.loads((Path(root) / REGISTRY).read_text(encoding="utf-8"))


class DecisionSections:
    def __init__(self, reader):
        self.reader = reader
        self.document = UnchangedReads(self.read, keep=8)

    def __call__(self, path, number, required=()):
        if required or ":" in number or "\n" in number:
            return self.reader(path, number, required)
        raw, markers, headings = self.document(Path(path))
        starts = markers.get(number.encode(), ())
        if len(starts) != 1:
            return self.reader(path, number, required)
        body_start = raw.index(b"\n", starts[0]) + 1
        following = bisect.bisect_left(headings, body_start)
        return raw[starts[0]:headings[following] if following < len(headings) else len(raw)]

    @staticmethod
    def read(path):
        raw = path.read_bytes()
        markers = {}
        for found in re.finditer(rb"(?=### ([^:\n]*):)", raw):
            markers.setdefault(found.group(1), []).append(found.start())
        return raw, markers, [found.start() for found in re.finditer(rb"(?m)^#{1,3} ", raw)]


def frozen_module(root: Path = ROOT):
    """The frozen seal check, loaded from ``root`` itself so its paths are that tree's (never edited)."""
    path = (Path(root) / FROZEN).resolve()
    if path not in _FROZEN:
        spec = importlib.util.spec_from_file_location("pm_ea_admission_mode_frozen_%d" % len(_FROZEN), path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.decision_section_bytes = DecisionSections(module.decision_section_bytes)
        _FROZEN[path] = module
    return _FROZEN[path]


def reset_caches() -> None:
    """Forget loaded frozen modules and git histories (a test that edits a tree between verdicts)."""
    _FROZEN.clear()
    _HISTORY.clear()
    _GIT.clear()
    _POST_AUGUST.clear()


def _content_sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def frozen_pass_inputs(root: Path, frozen) -> tuple:
    relatives = [KNOWN37, FROZEN, POST_AUGUST_RECEIPT]
    for name in ("MULTI_FAMILY_RECEIPT", "HOLDING_RECEIPT", "RECOUNT_CHANGE", "DL_PATTERN_CHANGE"):
        value = getattr(frozen, name, None)
        if isinstance(value, str) and value not in relatives:
            relatives.append(value)
    plans = getattr(frozen, "ROOT", None)
    if isinstance(plans, Path):
        try:
            lock = str((Path(plans) / "Spec_Lock.json").relative_to(Path(root).resolve()))
        except ValueError:
            lock = None
        if lock and lock not in relatives:
            relatives.append(lock)
    return tuple(relatives)


def _record_dir_entries(root: Path) -> tuple:
    directory = root / RECORD_DIR
    try:
        paths = sorted(directory.iterdir())
    except OSError:
        return ()
    return tuple((path.name, _content_sha256(path) if path.is_file() else None) for path in paths)


def _pinned_inputs(root: Path) -> tuple:
    pinned = {}
    for path in sorted((root / RECORD_DIR).glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for field in ("depth_assessment", LANDING_FIELD):
            pin = record.get(field) if isinstance(record, dict) else None
            relative = pin.get("path") if isinstance(pin, dict) else None
            if isinstance(relative, str) and relative not in pinned:
                pinned[relative] = _content_sha256(root / relative)
    return tuple(sorted(pinned.items()))


def frozen_pass_key(root: Path, registry: dict) -> tuple:
    root = Path(root).resolve()
    frozen = frozen_module(root)
    records = _record_dir_entries(root)
    decisions = _content_sha256(root / DECISION_LOG)
    pinned = _pinned_inputs(root)
    inputs = tuple((rel, _content_sha256(root / rel)) for rel in frozen_pass_inputs(root, frozen))
    return hashlib.sha256(rendered(registry)).hexdigest(), records, decisions, pinned, inputs


def post_august_issues(root: Path, registry: dict) -> list:
    key = frozen_pass_key(root, registry)
    if key not in _POST_AUGUST:
        frozen = frozen_module(root)
        document = json.loads((Path(root) / KNOWN37).read_text(encoding="utf-8"))
        known = document.get("event_types") if isinstance(document, dict) else document
        _POST_AUGUST[key] = list(frozen.validate_post_august_admissions(registry, known)[1])
    return _POST_AUGUST[key]


def unjudged_failures(root: Path, registry: dict) -> list:
    families = {f.get("event_type") for f in registry.get("families") or () if isinstance(f, dict)}
    try:
        issues = post_august_issues(root, registry)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return [type(exc).__name__ + ": " + str(exc)]
    return [issue for issue in issues if issue.split(": ", 1)[0] not in families]


def step_problems(root: Path, registry: dict, event_type: str, record: dict, row: dict) -> list:
    frozen = frozen_module(root)
    try:
        own = set(frozen.admission_record_problems(record, row))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        own = {"malformed: " + str(exc)}
    try:
        issues = post_august_issues(root, registry)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return ["registry_step_malformed: " + str(exc)]
    reported = [issue.split(": ", 1)[1] for issue in issues if issue.startswith(event_type + ": ")]
    return [problem for problem in reported if problem not in own]


def _refused(event_type: str, code: str, detail) -> dict:
    assert code in CODES, code
    return {"event_type": event_type, "mode": "refused", "code": code, "detail": detail}


def _git_history(root: Path) -> dict | None:
    """sha256 -> registry bytes for every registry blob reachable from HEAD; None when root is no git top level."""
    root = Path(root).resolve()
    if root in _HISTORY:
        return _HISTORY[root]
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                           "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR")}
    history = None
    try:
        top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], env=env,
                             capture_output=True, text=True, timeout=60)
        if top.returncode != 0:
            from pm_ea_postfix_corrections import git_condition, git_message
            message = git_message(top.stderr)
            _GIT[root] = (git_condition(message), message)
        if top.returncode == 0 and Path(top.stdout.strip()).resolve() == root:
            log = subprocess.run(["git", "-C", str(root), "log", "--format=", "--raw", "--no-abbrev", "--no-renames",
                                  "-m", "HEAD", "--", REGISTRY], env=env, capture_output=True, text=True, timeout=300)
            if log.returncode == 0:
                blobs = sorted({field for line in log.stdout.splitlines() if line.startswith(":")
                                for field in line.split()[2:4] if not set(field) <= {"0"}})
                batch = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], env=env,
                                       input=("\n".join(blobs) + "\n").encode(), capture_output=True, timeout=300)
                if batch.returncode == 0:
                    history, out, at = {}, batch.stdout, 0
                    while at < len(out):
                        newline = out.index(b"\n", at)
                        header = out[at:newline].split()
                        if len(header) != 3 or header[1] != b"blob":
                            history = None
                            break
                        size = int(header[2])
                        body = out[newline + 1:newline + 1 + size]
                        history[hashlib.sha256(body).hexdigest()] = body
                        at = newline + 1 + size + 1
    except (OSError, ValueError, subprocess.SubprocessError):
        history = None
    _HISTORY[root] = history
    return history


def _git_refusal(root: Path) -> dict | None:
    root = Path(root).resolve()
    known = _GIT.get(root)
    if known is None or known[0] != "refused":
        return None
    return {"route": "git", "git": known[0], "reason": known[1]}


class RegistryLineage:
    def __init__(self, registry: dict, root: Path):
        self.registry = registry
        self.hashes = RegistryHashes()
        self.states = revision_states(registry, root, self.hashes)

    def prefix_sha256(self, doc: dict, pinned: dict) -> str:
        return self.hashes.sha256(_prefix(doc, pinned["revision"], pinned["family_count"]))


def registry_lineage(doc: dict, root: Path) -> RegistryLineage:
    root = Path(root).resolve()
    written = json.dumps(doc, ensure_ascii=False)
    key = (hashlib.sha256(written.encode("utf-8")).hexdigest(),
           tuple((path.relative_to(root).as_posix(), _content_sha256(path)) for path in lineage_inputs(root)))
    if key not in _LINEAGES:
        while len(_LINEAGES) >= LINEAGES_KEPT:
            del _LINEAGES[next(iter(_LINEAGES))]
        _LINEAGES[key] = RegistryLineage(json.loads(written), root)
    return _LINEAGES[key]


def lineage_inputs(root: Path) -> list[Path]:
    return [root / OWNER_CORRECTIONS, *sorted((root / CORRECTION_DIR).glob("*.json")), *revision_record_paths(root)]


def revision_record_paths(root: Path) -> list[Path]:
    return [path for directory in sorted(root.glob(REVISION_DIR_GLOB)) for path in sorted(directory.glob("*.json"))]


def _prefix(doc: dict, revision: str, count: int) -> dict:
    return dict(doc, families=doc["families"][:count], registry_revision=revision)


def _pins_match(side: dict, doc) -> bool:
    return (isinstance(doc, dict) and doc.get("registry_revision") == side.get("revision")
            and isinstance(doc.get("families"), list) and len(doc["families"]) == side.get("family_count"))


def appended_rows(record: dict, root: Path) -> int | None:
    if STEP_FIELD not in record:
        return 1
    step = record[STEP_FIELD]
    try:
        frozen = frozen_module(root)
        if not frozen.registry_step_shape_ok(step, record.get("event_type")):
            return None
        states = frozen.registry_step_states(record)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None
    if not states:
        return None
    before, after = states
    if after[2] - before[2] != len(step):
        return None
    return len(step)


def section_at(raw: bytes, number: str) -> bytes:
    headings = list(re.finditer(rb"(?m)^### " + number.encode() + rb"\b", raw))
    if len(headings) != 1:
        raise ValueError(number + " is missing or ambiguous in the decision log of the landing")
    start = headings[0].start()
    body = raw.index(b"\n", start) + 1
    following = re.search(rb"(?m)^#{1,3} ", raw[body:])
    return raw[start:body + following.start() if following else len(raw)]


def check_recorded_landing(record: dict, root: Path, before_raw: bytes, after_raw: bytes) -> None:
    from pm_ea_postfix_corrections import git_bytes, git_output

    pin = record[LANDING_FIELD]
    raw = (Path(root) / pin["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError("the landing record differs from its pin")
    landing = json.loads(raw)
    decision = landing["decision"]
    if landing["commit"] != record["admission_landing"]["commit"] or decision["ref"] != record["decision_ref"]:
        raise ValueError("the landing record belongs to another admission")
    parents = git_output(["-C", str(root), "rev-list", "--parents", "-n", "1", landing["commit"]]).decode().split()[1:]
    if parents != [landing["parent"]]:
        raise ValueError("the landing has another parent")
    if git_bytes(root, landing["parent"], REGISTRY) != before_raw or git_bytes(root, landing["commit"], REGISTRY) != after_raw:
        raise ValueError("the landing holds other registry bytes")
    section = section_at(git_bytes(root, decision["commit"], DECISION_LOG), decision["ref"].split("#")[1])
    if hashlib.sha256(section).hexdigest() != decision["section_sha256"]:
        raise ValueError("the decision of the landing differs from its pin")
    before, after = json.loads(before_raw)["families"], json.loads(after_raw)["families"]
    if [row["event_type"] for row in after[len(before):]] != landing["appended"]:
        raise ValueError("the landing appended other rows than its record names")
    changed = [{"event_type": old["event_type"], "before_sha256": canonical_sha256(old), "after_sha256": canonical_sha256(new)}
               for old, new in zip(before, after) if old != new]
    if changed != landing["changed_rows"]:
        raise ValueError("the landing changed other rows than its record names")


def recorded_landing_problem(record: dict, root: Path, before_raw: bytes, after_raw: bytes) -> tuple[str, dict] | None:
    from pm_ea_postfix_corrections import GitUnavailable

    if LANDING_FIELD not in record:
        return "registry_before_mismatch", {"before_is_after_less_its_last_row": False}
    try:
        check_recorded_landing(record, root, before_raw, after_raw)
    except GitUnavailable as exc:
        return exc.code or "registry_before_mismatch", {"route": LANDING_FIELD, "git": exc.condition, "reason": exc.message}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return "registry_before_mismatch", {"route": LANDING_FIELD, "reason": str(exc)}
    return None


def registry_history_problem(record: dict, registry: dict, index: int, root: Path) -> tuple[str, dict] | None:
    before, after = record["registry_before"], record["registry_after"]
    appended = appended_rows(record, root)
    if appended is None:
        return "registry_after_mismatch", {"route": "frozen_step",
                                           "reason": "the frozen step size and this record's pinned counts do not agree"}
    historical_row_sha = record.get("registry_row_sha256")
    history_record = record
    if record.get("postfix_correction"):
        from pm_ea_postfix_corrections import GitUnavailable, witness
        try:
            _, history_record = witness(record, root)
        except GitUnavailable as exc:
            return exc.code or "registry_after_mismatch", {"route": "postfix_correction", "git": exc.condition,
                                                           "reason": exc.message}
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            return "registry_after_mismatch", {"route":"postfix_correction", "reason":str(exc)}
        historical_row_sha = history_record["registry_row_sha256"]
    correction = history_record.get("registry_row_correction")
    if correction is not None:
        # FIX1/T259 repairs four wrongly dispatched owner roles after admission.
        # Original append checkpoints remain historical; only these exact
        # reviewed before/after row pairs may use the old row for that proof.
        try:
            pins = json.loads((Path(__file__).with_name("pm_ea_reviewed_owner_corrections.json")).read_text())["families"]
            pin = pins[record["event_type"]]
            valid = (isinstance(correction, dict)
                     and correction.get("authority") == "MERGE2-FIX1 finding 5 / T259"
                     and correction.get("predecessor_row_sha256") == pin["predecessor_sha256"]
                     and history_record.get("registry_row_sha256") == pin["successor_sha256"]
                     and correction.get("contract_ref") == pin["contract_ref"])
        except (OSError, ValueError, KeyError, TypeError):
            valid = False
        if not valid:
            return "registry_after_mismatch", {"route": "owner_correction", "reason": "unreviewed row correction"}
        historical_row_sha = pin["predecessor_sha256"]
    # Rebuild witnesses: the registry being judged, then (when a caller judges another registry document, as the
    # lanes' synthetic witnesses do) this tree's own registry file, with the family's row at its own position.
    judged = registry_lineage(registry, root)
    witnesses = [(judged, judged.registry, index)]
    try:
        own = load_registry(root)
    except (OSError, ValueError):
        own = None
    if isinstance(own, dict) and own != registry and isinstance(own.get("families"), list):
        own_index = [i for i, f in enumerate(own["families"])
                     if isinstance(f, dict) and f.get("event_type") == record.get("event_type")]
        if len(own_index) == 1:
            kept = registry_lineage(own, root)
            witnesses.append((kept, kept.registry, own_index[0]))
    # Registry states before later in-place row revisions (S5b), each proved by its revision record's own pins.
    for lineage, _, _ in list(witnesses):
        for state in lineage.states:
            at = [i for i, f in enumerate(state["families"])
                  if isinstance(f, dict) and f.get("event_type") == record.get("event_type")]
            if len(at) == 1:
                witnesses.append((lineage, state, at[0]))
    rebuilt_before = rebuilt_after = None
    for lineage, doc, at in witnesses:
        last = after["family_count"] - 1
        if last - appended < at <= last and after["family_count"] <= len(doc["families"]):
            this_before = lineage.prefix_sha256(doc, before)
            before_proved = this_before == before["sha256"]
            if rebuilt_before is not None and not before_proved:
                continue
            this_after = lineage.prefix_sha256(doc, after)
            if before_proved and this_after == after["sha256"]:
                return None
            # Report the first witness, or the first that proves the before pin (it names the after pin's mismatch).
            if this_before != rebuilt_before:
                rebuilt_before, rebuilt_after = this_before, this_after
    history = _git_history(root)
    if history is None:
        refused = _git_refusal(root)
        if refused is not None:
            return "git_refused", refused
        # No git history here: a record whose pins predate a later registry-format change (such as one taken
        # before admission merge 1) cannot be proved in this tree and stays refused (fail-closed).
        detail = {"route": "rebuild", "git_history": "unavailable", "row_index": index,
                  "rebuilt_before_sha256": rebuilt_before, "rebuilt_after_sha256": rebuilt_after}
        if rebuilt_before is not None and rebuilt_before != before["sha256"]:
            return "registry_before_mismatch", dict(detail, pinned=before)
        return "registry_after_mismatch", dict(detail, pinned=after)
    found_after, found_before = history.get(after["sha256"]), history.get(before["sha256"])
    after_doc = json.loads(found_after.decode("utf-8")) if found_after is not None else None
    before_doc = json.loads(found_before.decode("utf-8")) if found_before is not None else None
    detail = {"route": "git_history", "registry_blobs": len(history), "appended": appended}
    if not _pins_match(before, before_doc):
        return "registry_before_mismatch", dict(detail, pinned=before, blob_found=before_doc is not None)
    tail = after_doc["families"][-appended:] if _pins_match(after, after_doc) else []
    if not (tail and all(isinstance(row, dict) for row in tail)
            and any(canonical_sha256(row) == historical_row_sha for row in tail)):
        return "registry_after_mismatch", dict(detail, pinned=after, blob_found=after_doc is not None)
    if canonical_sha256(before_doc["families"]) != canonical_sha256(after_doc["families"][:-appended]):
        landing = recorded_landing_problem(record, root, found_before, found_after)
        if landing is not None:
            return landing[0], dict(detail, pinned=before, **landing[1])
    return None


def edition_predecessor(root, registry, record, row):
    event = row["event_type"]
    depth = record["depth_assessment"]
    paths = revision_records(event, root)
    if paths != [depth["path"]]:
        raise ValueError("missing or ambiguous edition assessment")
    revision = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    manifest = revision["manifest"]
    result = revision_verdict(event, root=root, registry=registry, successor_row=row,
                              predecessor=revision["before_row"])
    if result["mode"] != "revised":
        raise ValueError(result.get("code", "unproved revision"))
    if (manifest != record["edition_manifest"] or result["decision_ref"] != record["decision_ref"]
            or result["record_sha256"] != depth["sha256"]):
        raise ValueError("edition pins differ from admission")
    entries = json.loads((root / manifest["path"]).read_text(encoding="utf-8"))["revisions"]
    item = next(entry for entry in entries if entry["event_type"] == event)
    original = item["predecessor_admission"]
    if canonical_sha256(original) != item["predecessor_admission_canonical_sha256"]:
        raise ValueError("predecessor admission digest differs")
    expected = dict(original, **{k: record[k] for k in ("decision_ref", "decision_section_sha256",
                    "registry_row_sha256", "depth_assessment", "edition_manifest")},
                    **{k: record[k] for k in (LANDING_FIELD,) if k in record})
    if record != expected or original["event_type"] != event:
        raise ValueError("edition changed original admission fields")
    problems = frozen_module(root).admission_record_problems(original, result["before_row"])
    if problems:
        raise ValueError("incomplete predecessor admission: " + str(problems))
    return original


def verdict(event_type: str, *, root: Path = ROOT, registry: dict | None = None, prepared_row: dict | None = None) -> dict:
    """The admission verdict of one family (see the module docstring for the ten steps and their codes)."""
    root = Path(root)
    registry = load_registry(root) if registry is None else registry
    families = [f for f in registry.get("families", []) if isinstance(f, dict)]
    rows = [(i, f) for i, f in enumerate(families) if f.get("event_type") == event_type]
    record_path = root / RECORD_DIR / (event_type + ".json")
    if not rows:
        if record_path.exists():
            return _refused(event_type, "admission_record_without_registration", RECORD_DIR + "/" + event_type + ".json")
        return {"event_type": event_type, "mode": "prepared"}
    # 1. One registration.
    index, row = rows[0]
    same_id = [f for f in families if f.get("family_id") == row.get("family_id")]
    if len(rows) != 1 or len(same_id) != 1:
        return _refused(event_type, "registered_more_than_once", {"rows": len(rows), "family_id_rows": len(same_id)})
    # 2. Its record.
    if not record_path.is_file():
        return _refused(event_type, "registered_without_admission_record", RECORD_DIR + "/" + event_type + ".json")
    # 3. The record is for this family, and the only one.
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return _refused(event_type, "admission_record_not_for_family", "unreadable: " + str(exc))
    if not isinstance(record, dict) or record.get("event_type") != event_type:
        return _refused(event_type, "admission_record_not_for_family",
                        {"record_event_type": record.get("event_type") if isinstance(record, dict) else None})
    claims = []
    for other in sorted((root / RECORD_DIR).glob("*.json")):
        if other.name == record_path.name:
            continue
        try:
            value = json.loads(other.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(value, dict) and value.get("event_type") == event_type:
            claims.append(other.name)
    if claims:
        return _refused(event_type, "admission_record_not_for_family", {"other_records": claims})
    if STEP_FIELD in record:
        failures = unjudged_failures(root, registry)
        if failures:
            return _refused(event_type, "admission_record_step_unsupported",
                            {"frozen_pass": "did not judge this step", "failures": failures})
        problems = step_problems(root, registry, event_type, record, row)
        if problems:
            return _refused(event_type, "admission_record_step_unsupported", problems)
    # 5. The live row is the pinned (prepared, reviewed) row.
    row_sha = canonical_sha256(row)
    if row_sha != record.get("registry_row_sha256"):
        return _refused(event_type, "registry_row_differs_from_pinned_row",
                        {"live": row_sha, "pinned": record.get("registry_row_sha256")})
    if prepared_row is not None and canonical_sha256(prepared_row) != row_sha:
        return _refused(event_type, "registry_row_differs_from_prepared_row",
                        {"prepared": canonical_sha256(prepared_row), "pinned": row_sha})
    original = record
    depth = record.get("depth_assessment")
    path = depth.get("path") if isinstance(depth, dict) else None
    if "edition_manifest" in record or (isinstance(path, str) and Path(path).match(REVISION_DIR_GLOB + "/*.json")):
        try:
            original = edition_predecessor(root, registry, record, row)
        except (OSError, KeyError, AttributeError, TypeError, ValueError, StopIteration) as exc:
            return _refused(event_type, "admission_record_incomplete", str(exc))
        if LANDING_FIELD in record:
            original = dict(original, **{LANDING_FIELD: record[LANDING_FIELD]})
    if original.get("postfix_correction"):
        from pm_ea_postfix_corrections import problem as correction_problem
        correction_failure = correction_problem(original, root)
        if correction_failure:
            return _refused(event_type, *correction_failure)
    # 6. Complete under the frozen seal check's own record predicate.
    frozen = frozen_module(root)
    try:
        problems = frozen.admission_record_problems(record, row)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        problems = ["malformed: " + str(exc)]
    if problems:
        return _refused(event_type, "admission_record_incomplete", problems)
    # 7 and 8. Both registry pins are this registry's own history.
    problem = registry_history_problem(original, registry, index, root)
    if problem is not None:
        return _refused(event_type, *problem)
    # 9. The decision entry pins this admission.
    number = record["decision_ref"].split("#", 1)[1]
    section = frozen.decision_section_bytes(root / DECISION_LOG, number)
    before, after = record["registry_before"], record["registry_after"]
    tokens = [record["registry_row_sha256"], before["revision"], before["sha256"], after["revision"], after["sha256"]]
    if LANDING_FIELD in record:
        tokens += [record[LANDING_FIELD]["path"], record[LANDING_FIELD]["sha256"]]
    missing = [token for token in tokens if token.encode("utf-8") not in section]
    if missing:
        return _refused(event_type, "decision_entry_does_not_pin_admission", {"decision": number, "missing": missing})
    # 10. The landing record.
    landing = record.get("admission_landing")
    landing_rel = landing.get("record") if isinstance(landing, dict) else None
    landing_path = root / landing_rel if isinstance(landing_rel, str) and ".." not in Path(landing_rel).parts else None
    if landing_rel == original.get("decision_ref"):
        landing_number = original["decision_ref"].split("#")[1]
        landing_bytes = frozen.decision_section_bytes(root / DECISION_LOG, landing_number)
        if hashlib.sha256(landing_bytes).hexdigest() != original.get("decision_section_sha256"):
            return _refused(event_type, "admission_landing_record_missing", landing_rel)
    else:
        landing_bytes = landing_path.read_bytes() if landing_path and landing_path.is_file() else b""
    if event_type.encode("utf-8") not in landing_bytes:
        return _refused(event_type, "admission_landing_record_missing", landing_rel)
    return {"event_type": event_type, "mode": "admitted", "family_id": row["family_id"],
            "family_revision": row.get("family_revision"), "row_index": index, "row_sha256": row_sha,
            "record": RECORD_DIR + "/" + event_type + ".json",
            "record_sha256": hashlib.sha256(record_path.read_bytes()).hexdigest(),
            "decision_ref": record["decision_ref"], "registry_before": copy.deepcopy(before),
            "registry_after": copy.deepcopy(after), "landing_record": landing_rel}


def verdicts(event_types, *, root: Path = ROOT, registry: dict | None = None, prepared_rows: dict | None = None) -> dict:
    """{event_type: verdict} over one registry read."""
    root = Path(root)
    registry = load_registry(root) if registry is None else registry
    prepared_rows = prepared_rows or {}
    return {et: verdict(et, root=root, registry=registry, prepared_row=prepared_rows.get(et))
            for et in sorted(set(event_types))}


def problem(event_type: str, **kwargs) -> str | None:
    """None when the family is prepared or admitted; otherwise the refusal code."""
    result = verdict(event_type, **kwargs)
    return result["code"] if result["mode"] == "refused" else None


def summary(results: dict) -> dict:
    """Counts by mode and the refusals, for a checker's JSON output."""
    out = {"prepared": sorted(et for et, v in results.items() if v["mode"] == "prepared"),
           "admitted": sorted(et for et, v in results.items() if v["mode"] == "admitted"),
           "refused": [{"event_type": et, "code": v["code"], "detail": v["detail"]}
                       for et, v in sorted(results.items()) if v["mode"] == "refused"]}
    out["counts"] = {mode: len(out[mode]) for mode in ("prepared", "admitted", "refused")}
    return out


def gate_failures(results: dict) -> list[str]:
    """One failure line per refused family: '<event_type>: admission mode refused: <code>'."""
    return [et + ": admission mode refused: " + v["code"] for et, v in sorted(results.items()) if v["mode"] == "refused"]


def lane_gate(event_types, root: Path = ROOT) -> tuple[dict, list[str]]:
    """(summary, failure lines) of the admission gate a lane checker adds to its own result.

    A checker whose oracles model registry membership synthetically (membership ABSENT) calls this once over its
    families: prepared and admitted families pass, and every refused family fails the run with its code.
    """
    results = verdicts(event_types, root=root)
    return summary(results), gate_failures(results)


def inputs(event_types, root: Path = ROOT) -> list[str]:
    """Repository-relative paths a disposable copy of the tree needs for these verdicts."""
    root = Path(root).resolve()
    paths = {REGISTRY, DECISION_LOG, FROZEN, POST_AUGUST_RECEIPT, KNOWN37, "scripts/pm_ea_admission_mode.py",
             "scripts/pm_ea_reviewed_owner_corrections.json", "scripts/pm_ea_postfix_corrections.py",
             "scripts/pm_ea_payload_selectors.py"}
    paths.update(str(p.relative_to(root)) for p in sorted((root / RECORD_DIR).glob("*.json")))
    try:
        frozen = frozen_module(root)
        paths.add(frozen.MULTI_FAMILY_RECEIPT)
        paths.update((frozen.HOLDING_RECEIPT, frozen.RECOUNT_CHANGE, frozen.DL_PATTERN_CHANGE,
                      str((Path(frozen.ROOT).resolve() / "Spec_Lock.json").relative_to(root))))
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    # The correction proof is portable only with its immutable witness and
    # exact selector/resource inputs. Git history remains required for admission.
    correction_dir = root / "reports/event-authority-20261116/admission-merge-3/corrections"
    for path in sorted(correction_dir.glob("*.json")):
        paths.add(str(path.relative_to(root)))
        rec = json.loads(path.read_text())
        for row in (rec.get("before_row",{}),rec.get("registry_row",{})):
            refs = [row.get("payload_schema_ref",{})]+[v.get("payload_schema_ref",{}) for v in row.get("payload_versions",[])]
            paths.update(ref["path"] for ref in refs if ref.get("path"))
    selector_inputs = ["Plans/event_authority_w3e_oracle_plan.json", "Plans/dcw_event_contract_fixtures.json",
        "Plans/dcw_blockage_event_fixtures.json", "Plans/orchestrator_event_contract_fixtures.json",
        "Plans/panel_event_contracts/manifest.json"]
    paths.update(selector_inputs)
    plan_path = root / selector_inputs[0]
    if plan_path.is_file():
        plan = json.loads(plan_path.read_text())
        paths.update(f["payload_schema"] for f in plan["families"])
    panel_path = root / selector_inputs[-1]
    if panel_path.is_file():
        panels = json.loads(panel_path.read_text())["families"]
        paths.update("Plans/panel_event_contracts/"+p["slug"]+".fixtures.json" for p in panels)
        paths.update(p["payload_schema"] for p in panels)
    # Revision records rebuild the registry states before later in-place row revisions (revision_states).
    revisions = [p for d in sorted(root.glob(REVISION_DIR_GLOB)) for p in sorted(d.glob("*.json"))]
    paths.update(str(p.relative_to(root)) for p in revisions)
    for path in revisions:
        try:
            manifest = json.loads(path.read_text(encoding="utf-8")).get("manifest")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(manifest, dict) and isinstance(manifest.get("path"), str):
            paths.add(manifest["path"])
            try:
                items = json.loads((root / manifest["path"]).read_text(encoding="utf-8"))["revisions"]
                for item in items:
                    if "predecessor_admission" in item:
                        paths.add(item["predecessor_admission"]["depth_assessment"]["path"])
            except (OSError, ValueError, TypeError, KeyError):
                continue
    for et in event_types:
        path = root / RECORD_DIR / (et + ".json")
        if not path.is_file():
            continue
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for field in ("depth_assessment", LANDING_FIELD):
            pin = record.get(field) if isinstance(record, dict) else None
            if isinstance(pin, dict) and isinstance(pin.get("path"), str):
                paths.add(pin["path"])
        landing = record.get("admission_landing") if isinstance(record, dict) else None
        if isinstance(landing, dict) and isinstance(landing.get("record"), str):
            paths.add(landing["record"])
    return sorted(p for p in paths if (root / p).exists())


def git_backed_tree(root, repo: Path = ROOT) -> str:
    root, repo = Path(root), Path(repo)
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    common = Path(subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "--path-format=absolute", "--git-common-dir"], text=True).strip())
    (root / ".git/objects/info/alternates").write_text(str(common / "objects") + "\n")
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(root), "update-ref", "HEAD", head], check=True)
    return head


# --- registered-row revisions (S5b; DL-2435..DL-2442 and later) ------------------------------------------------
#
# A family already on the registry can have its row revised in place to a lane's pinned prepared successor
# (scripts/pm-ea-registered-revision-writer.py). Such a revision has no DL-077 record; it has its own applied
# revision record, reports/event-authority-*/<merge>/revisions/<event_type>.json. ``revision_verdict`` judges one
# family against the lane's own pinned successor row and the predecessor pins the lane says it replaces:
#
# ``unrevised``  no revision record names the family and the live row is not the successor: the lane keeps
#                judging the live row as the predecessor, exactly as before the revision.
# ``revised``    the live row is byte-equal (canonical JSON) to the pinned successor and to its revision record's
#                row, and the record is complete and matches (steps below). ``before_row`` is the predecessor the
#                record proves the revision replaced; the lane judges it with its own predecessor checks.
# ``refused``    anything else; ``code`` names the first problem:
#
#  R1 exactly one registry row has the event type; no other row has its family_id    revision_family_not_registered_once
#  R2 the live row is the successor but no revision record names the family           revised_without_revision_record
#  R3 exactly one revision record names the family, it is one JSON object of the
#     revision schema, its row and its one assessment row are this family's          revision_record_not_for_family
#  R4 a record names the family while the live row is still the record's predecessor  revision_record_without_revision
#  R5 the live row equals the lane's pinned prepared successor                        registry_row_differs_from_prepared_successor
#  R6 the live row equals the record's registry_row                                   registry_row_differs_from_revision_row
#  R7 the record's before_row is this family (same family_id) with the lane's
#     predecessor family_revision and payload_schema_id, and differs from the row     revision_predecessor_mismatch
#  R8 complete: NOT_RUN, the 12 frozen criteria all PASS with Plans evidence, the
#     assessment row names the live family_id and revision, both pins well formed
#     with the count unchanged and the hash changed                                   revision_record_incomplete
#  R9 the revision manifest it pins exists with that SHA-256 and names this exact
#     predecessor hash and successor row                                              revision_manifest_mismatch
# R10 registry_before is this registry's own history: the after blob with this one
#     row replaced by before_row, at the pinned revision                             revision_registry_before_mismatch
# R11 registry_after is too, with the successor row in place                         revision_registry_after_mismatch
# R12 the decision entry names the record, its SHA-256, the row hash and both pins   revision_decision_does_not_pin
#
# R10 and R11 rebuild first (the registry judged, then this tree's own registry file); when a later revision or
# admission changed the registry, the exact blobs are read from the checkout's own git history (read-only, as for
# steps 7 and 8 above). Without git history a record that cannot be rebuilt stays refused (fail-closed).

REVISION_DIR_GLOB = "reports/event-authority-*/*/revisions"
REVISION_SCHEMA = "pm.assurance.event_authority.registered_revision_depth.v1"
REVISION_KIND = "registered_family_twelve_criteria"

REVISION_CODES = (
    "revision_family_not_registered_once",
    "revised_without_revision_record",
    "revision_record_not_for_family",
    "revision_record_without_revision",
    "registry_row_differs_from_prepared_successor",
    "registry_row_differs_from_revision_row",
    "revision_predecessor_mismatch",
    "revision_record_incomplete",
    "revision_manifest_mismatch",
    "revision_registry_before_mismatch",
    "revision_registry_after_mismatch",
    "git_refused",
    "revision_decision_does_not_pin",
)


def _revision_refused(event_type: str, code: str, detail) -> dict:
    assert code in REVISION_CODES, code
    return {"event_type": event_type, "mode": "refused", "code": code, "detail": detail}


def revision_records(event_type: str, root: Path = ROOT) -> list[str]:
    """Repository-relative revision records that name ``event_type`` (by file name or by content)."""
    root = Path(root)
    found = []
    for directory in sorted(root.glob(REVISION_DIR_GLOB)):
        for path in sorted(directory.glob("*.json")):
            named = path.name == event_type + ".json"
            if not named:
                try:
                    value = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                named = isinstance(value, dict) and (
                    value.get("event_type") == event_type
                    or (isinstance(value.get("registry_row"), dict) and value["registry_row"].get("event_type") == event_type))
            if named:
                found.append(str(path.relative_to(root)))
    return found


def _replaced(doc: dict, event_type: str, row: dict, revision: str) -> dict | None:
    """``doc`` at ``revision`` with the family's one row replaced by ``row``; None when the family is not there once."""
    at = [i for i, f in enumerate(doc["families"]) if isinstance(f, dict) and f.get("event_type") == event_type]
    if len(at) != 1:
        return None
    return with_row(doc, at[0], row, revision)


def _rewind_revisions(current, pending, states, hashes):
    while pending:
        for rec in pending:
            after, before = rec["registry_after"], rec["registry_before"]
            if before["family_count"] != after["family_count"] or len(current["families"]) < after["family_count"]:
                continue
            if hashes.sha256(_prefix(current, after["revision"], after["family_count"])) != after["sha256"]:
                continue
            prefix = dict(current, families=current["families"][:after["family_count"]])
            if [r for r in prefix["families"] if r.get("event_type") == rec["registry_row"].get("event_type")] != [rec["registry_row"]]:
                continue
            earlier = _replaced(prefix, rec["registry_row"].get("event_type"), rec["before_row"], before["revision"])
            if earlier is None or hashes.sha256(earlier) != before["sha256"]:
                continue
            current = earlier
            states.append(current)
            pending.remove(rec)
            break
        else:
            break
    return current


def revision_states(doc: dict, root: Path, hashes: RegistryHashes) -> list[dict]:
    """Registry states before each in-place row revision, newest first, rebuilt from ``doc`` without git.

    A revision record applies to a state only when that state's first N rows at the record's after revision render
    to its after SHA-256; the earlier state is that prefix with the record's row replaced by its before_row, and it
    must render to the record's before SHA-256 with the count unchanged. Every state is therefore exactly the bytes
    its pins name; a record that does not apply ends the chain there. Callers still compare every rebuilt registry
    with the pins of the record they judge, so a state is only ever a candidate witness.
    """
    root = Path(root).resolve()
    if not isinstance(doc, dict) or not isinstance(doc.get("families"), list):
        return []
    pending = []
    for path in revision_record_paths(root):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if (isinstance(rec, dict) and isinstance(rec.get("registry_row"), dict) and isinstance(rec.get("before_row"), dict)
                and all(isinstance(rec.get(s), dict) and type(rec[s].get("family_count")) is int
                        and isinstance(rec[s].get("revision"), str) and isinstance(rec[s].get("sha256"), str)
                        for s in ("registry_before", "registry_after"))):
            pending.append(rec)
    states = []
    current = _rewind_revisions(doc, pending, states, hashes)
    states.extend(prior_states(current, root, hashes))
    current = states[-1] if states else doc
    # The four FIX1 owner-role corrections follow S5b. Reconstruct that exact
    # prior registry first so earlier append proofs still work without Git.
    # Both complete registry hashes and every corrected row pair are pinned;
    # an unknown edit cannot disappear from a historical comparison.
    try:
        corrections = json.loads((root / OWNER_CORRECTIONS).read_text())
        after, before = corrections["registry_after"], corrections["registry_before"]
        if (len(current["families"]) >= after["family_count"]
                and hashes.sha256(_prefix(current, after["revision"], after["family_count"])) == after["sha256"]):
            earlier = copy.deepcopy(dict(current, families=current["families"][:after["family_count"]]))
            for event, pin in corrections["families"].items():
                at = [i for i, row in enumerate(earlier["families"]) if row.get("event_type") == event]
                if len(at) != 1 or canonical_sha256(earlier["families"][at[0]]) != pin["successor_sha256"]:
                    raise ValueError("owner correction successor not exact")
                if canonical_sha256(pin["predecessor_row"]) != pin["predecessor_sha256"]:
                    raise ValueError("owner correction predecessor not exact")
                earlier["families"][at[0]] = copy.deepcopy(pin["predecessor_row"])
            earlier["registry_revision"] = before["revision"]
            if (len(earlier["families"]) != before["family_count"]
                    or hashes.sha256(earlier) != before["sha256"]):
                raise ValueError("owner correction registry predecessor not exact")
            states.append(earlier)
            current = earlier
    except (OSError, ValueError, KeyError, TypeError):
        pass  # No witness from this path; all callers still require exact pins.
    _rewind_revisions(current, pending, states, hashes)
    return states


def revision_history_problem(record: dict, registry: dict, event_type: str, root: Path) -> tuple[str, dict] | None:
    """R10 and R11: (code, detail) when the record's pins are not this registry's own history of this revision."""
    before, after = record["registry_before"], record["registry_after"]
    lineages = [registry_lineage(registry, root)]
    try:
        own = load_registry(root)
    except (OSError, ValueError):
        own = None
    if isinstance(own, dict) and own != registry and isinstance(own.get("families"), list):
        lineages.append(registry_lineage(own, root))
    witnesses = [(lineage, lineage.registry) for lineage in lineages]
    witnesses += [(lineage, state) for lineage in lineages for state in lineage.states]
    after_proved = False
    for lineage, doc in witnesses:
        if len(doc.get("families", [])) < after["family_count"]:
            continue
        doc = dict(doc, families=doc["families"][:after["family_count"]])
        rebuilt_after = _replaced(doc, event_type, record["registry_row"], after["revision"])
        rebuilt_before = _replaced(doc, event_type, record["before_row"], before["revision"])
        if rebuilt_after is None or rebuilt_before is None or lineage.hashes.sha256(rebuilt_after) != after["sha256"]:
            continue
        if lineage.hashes.sha256(rebuilt_before) == before["sha256"]:
            return None
        after_proved = True
    history = _git_history(root)
    if history is None:
        refused = _git_refusal(root)
        if refused is not None:
            return "git_refused", refused
        detail = {"route": "rebuild", "git_history": "unavailable", "after_pin_rebuilt": after_proved}
        if after_proved:
            return "revision_registry_before_mismatch", dict(detail, pinned=before)
        return "revision_registry_after_mismatch", dict(detail, pinned=after)
    found_after, found_before = history.get(after["sha256"]), history.get(before["sha256"])
    after_doc = json.loads(found_after.decode("utf-8")) if found_after is not None else None
    before_doc = json.loads(found_before.decode("utf-8")) if found_before is not None else None
    detail = {"route": "git_history", "registry_blobs": len(history)}

    def only(doc):
        rows = [f for f in doc["families"] if isinstance(f, dict) and f.get("event_type") == event_type]
        return rows[0] if len(rows) == 1 else None

    if not (_pins_match(after, after_doc) and only(after_doc) is not None
            and canonical_sha256(only(after_doc)) == canonical_sha256(record["registry_row"])):
        return "revision_registry_after_mismatch", dict(detail, pinned=after, blob_found=after_doc is not None)
    if not (_pins_match(before, before_doc) and only(before_doc) is not None
            and canonical_sha256(only(before_doc)) == canonical_sha256(record["before_row"])):
        return "revision_registry_before_mismatch", dict(detail, pinned=before, blob_found=before_doc is not None)
    expected = [record["before_row"] if isinstance(f, dict) and f.get("event_type") == event_type else f
                for f in after_doc["families"]]
    if canonical_sha256(before_doc["families"]) != canonical_sha256(expected):
        return "revision_registry_before_mismatch", dict(detail, pinned=before, before_is_after_with_predecessor=False)
    return None


def revision_verdict(event_type: str, *, successor_row: dict, predecessor: dict, root: Path = ROOT,
                     registry: dict | None = None) -> dict:
    """The revision verdict of one registered family against a lane's pinned successor (R1-R12 above).

    ``predecessor`` is the lane's own pin of the row it replaces: ``family_revision`` and ``payload_schema_id``.
    """
    root = Path(root)
    registry = load_registry(root) if registry is None else registry
    families = [f for f in registry.get("families", []) if isinstance(f, dict)]
    rows = [f for f in families if f.get("event_type") == event_type]
    same_id = [f for f in families if rows and f.get("family_id") == rows[0].get("family_id")]
    # R1. One registration.
    if len(rows) != 1 or len(same_id) != 1:
        return _revision_refused(event_type, "revision_family_not_registered_once",
                                 {"rows": len(rows), "family_id_rows": len(same_id)})
    row = rows[0]
    row_sha = canonical_sha256(row)
    is_successor = row_sha == canonical_sha256(successor_row)
    # R2. The record.
    paths = revision_records(event_type, root)
    if not paths:
        if is_successor:
            return _revision_refused(event_type, "revised_without_revision_record", REVISION_DIR_GLOB + "/" + event_type + ".json")
        return {"event_type": event_type, "mode": "unrevised"}
    # R3. One record, for this family.
    if len(paths) != 1:
        return _revision_refused(event_type, "revision_record_not_for_family", {"records": paths})
    record_path = root / paths[0]
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return _revision_refused(event_type, "revision_record_not_for_family", "unreadable: " + str(exc))
    assessed = record.get("rows") if isinstance(record, dict) else None
    if (not isinstance(record, dict) or record.get("schema_id") != REVISION_SCHEMA
            or record_path.name != event_type + ".json"
            or not isinstance(record.get("registry_row"), dict) or record["registry_row"].get("event_type") != event_type
            or not isinstance(record.get("before_row"), dict)
            or not isinstance(assessed, list) or len(assessed) != 1 or not isinstance(assessed[0], dict)
            or assessed[0].get("event_type") != event_type):
        return _revision_refused(event_type, "revision_record_not_for_family", {"record": paths[0]})
    # R4. A record without its revision.
    if not is_successor and row_sha == canonical_sha256(record["before_row"]):
        return _revision_refused(event_type, "revision_record_without_revision", {"record": paths[0], "live": row_sha})
    # R5 and R6. The live row is the pinned successor and the record's row.
    if not is_successor:
        return _revision_refused(event_type, "registry_row_differs_from_prepared_successor",
                                 {"live": row_sha, "prepared": canonical_sha256(successor_row)})
    if row_sha != canonical_sha256(record["registry_row"]):
        return _revision_refused(event_type, "registry_row_differs_from_revision_row",
                                 {"live": row_sha, "record": canonical_sha256(record["registry_row"])})
    # R7. The predecessor the lane pins.
    before_row = record["before_row"]
    if (before_row.get("event_type") != event_type or before_row.get("family_id") != row.get("family_id")
            or before_row.get("family_revision") != predecessor.get("family_revision")
            or before_row.get("payload_schema_id") != predecessor.get("payload_schema_id")
            or canonical_sha256(before_row) == row_sha):
        return _revision_refused(event_type, "revision_predecessor_mismatch",
                                 {"before_family_revision": before_row.get("family_revision"),
                                  "before_payload_schema_id": before_row.get("payload_schema_id"),
                                  "pinned": {k: predecessor.get(k) for k in ("family_revision", "payload_schema_id")}})
    # R8. Complete.
    frozen = frozen_module(root)
    problems = []
    if record.get("native_execution") != "NOT_RUN" or record.get("assessment_kind") != REVISION_KIND:
        problems.append("assessment_kind")
    if assessed[0].get("family_id") != row.get("family_id") or assessed[0].get("family_revision") != row.get("family_revision"):
        problems.append("assessment_row")
    cells = assessed[0].get("cells")
    if not isinstance(cells, dict) or set(cells) != set(frozen.EVIDENCE_FIELDS):
        problems.append("criteria")
    else:
        for field in frozen.EVIDENCE_FIELDS:
            cell = cells[field]
            evidence = cell.get("evidence") if isinstance(cell, dict) else None
            if not isinstance(cell, dict) or cell.get("status") != "PASS":
                problems.append("not_pass:" + field)
            elif not any(isinstance(e, dict) and str(e.get("path", "")).startswith("Plans/")
                         for e in (evidence if isinstance(evidence, list) else [])):
                problems.append("pass_without_plans_evidence:" + field)
    sides = [record.get("registry_before"), record.get("registry_after")]
    if not all(isinstance(s, dict) and isinstance(s.get("revision"), str) and s["revision"]
               and isinstance(s.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", s["sha256"])
               and type(s.get("family_count")) is int for s in sides):
        problems.append("registry_pins")
    elif sides[0]["family_count"] != sides[1]["family_count"] or sides[0]["sha256"] == sides[1]["sha256"]:
        problems.append("registry_pins_not_one_row_revision")
    if problems:
        return _revision_refused(event_type, "revision_record_incomplete", problems)
    # R9. The revision manifest.
    manifest = record.get("manifest")
    manifest_rel = manifest.get("path") if isinstance(manifest, dict) else None
    manifest_path = (root / manifest_rel if isinstance(manifest_rel, str) and manifest_rel.startswith("reports/")
                     and ".." not in Path(manifest_rel).parts else None)
    entries = []
    if manifest_path is not None and manifest_path.is_file() and hashlib.sha256(manifest_path.read_bytes()).hexdigest() == manifest.get("sha256"):
        try:
            entries = [e for e in json.loads(manifest_path.read_text(encoding="utf-8")).get("revisions", [])
                       if isinstance(e, dict) and e.get("event_type") == event_type]
        except (OSError, ValueError, AttributeError):
            entries = []
    if not (len(entries) == 1 and entries[0].get("before_row_sha256") == canonical_sha256(before_row)
            and isinstance(entries[0].get("registry_row"), dict) and canonical_sha256(entries[0]["registry_row"]) == row_sha):
        return _revision_refused(event_type, "revision_manifest_mismatch", manifest_rel)
    # R10 and R11. Both registry pins are this registry's own history of this revision.
    problem = revision_history_problem(record, registry, event_type, root)
    if problem is not None:
        return _revision_refused(event_type, *problem)
    # R12. The decision entry pins this revision.
    match = re.fullmatch(r"Plans/Decision_Log\.md#(DL-[0-9]+)", str(record.get("decision_ref", "")))
    try:
        section = frozen.decision_section_bytes(root / DECISION_LOG, match.group(1)) if match else b""
    except ValueError:
        section = b""
    record_sha = hashlib.sha256(record_path.read_bytes()).hexdigest()
    before, after = record["registry_before"], record["registry_after"]
    tokens = [event_type, paths[0], record_sha, row_sha, before["revision"], before["sha256"], after["revision"], after["sha256"]]
    missing = [token for token in tokens if token.encode("utf-8") not in section]
    if not section or missing:
        return _revision_refused(event_type, "revision_decision_does_not_pin",
                                 {"decision": record.get("decision_ref"), "missing": missing})
    return {"event_type": event_type, "mode": "revised", "family_id": row["family_id"],
            "family_revision": row.get("family_revision"), "row_sha256": row_sha, "record": paths[0],
            "record_sha256": record_sha, "decision_ref": record["decision_ref"], "before_row": copy.deepcopy(before_row),
            "registry_before": copy.deepcopy(before), "registry_after": copy.deepcopy(after)}


def revised_predecessor_rows(root: Path = ROOT, registry: dict | None = None) -> list[dict]:
    """The predecessor row of every in-place revision whose applied revision record is exact and complete.

    Each record is judged by revision_verdict against its own successor row and predecessor pins (R1-R12). A reader
    that keeps the historically registered selections (births written under the replaced row, such as the S3 v2
    reader) adds exactly these rows to the live ones. A revision without its exact record adds nothing.
    """
    root = Path(root)
    registry = load_registry(root) if registry is None else registry
    rows = []
    for directory in sorted(root.glob(REVISION_DIR_GLOB)):
        for path in sorted(directory.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
                event_type, successor, before = record["registry_row"]["event_type"], record["registry_row"], record["before_row"]
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if not (isinstance(event_type, str) and isinstance(successor, dict) and isinstance(before, dict)):
                continue
            mode = revision_verdict(event_type, root=root, registry=registry, successor_row=successor, predecessor=before)
            if mode["mode"] == "revised":
                rows.append(mode["before_row"])
    return rows


STORED_REGISTRY = "Plans/storage_value_registry.json"
STORED_KIND = "storage_value_twelve_criteria"


def stored_revision_records(root: Path = ROOT) -> dict:
    found = {}
    for directory in sorted(Path(root).glob(REVISION_DIR_GLOB)):
        for path in sorted(directory.glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(record, dict) and record.get("assessment_kind") == STORED_KIND:
                found[path.stem] = str(path.relative_to(root))
    return found


def stored_registry_states(root: Path):
    from pm_ea_postfix_corrections import git_output

    yield (Path(root) / STORED_REGISTRY).read_bytes()
    log = git_output(["-C", str(root), "log", "--format=", "--raw", "--no-abbrev", "--no-renames", "-m", "HEAD", "--", STORED_REGISTRY])
    for blob in dict.fromkeys(line.split()[3] for line in log.decode().splitlines() if line.startswith(":")):
        yield git_output(["-C", str(root), "cat-file", "blob", blob])


def stored_revision_problems(path: str, root: Path = ROOT, states=None) -> list[str]:
    root = Path(root)
    raw = (root / path).read_bytes()
    record = json.loads(raw)
    family = Path(path).stem
    before, after = (record[side]["sha256"] for side in ("registry_before", "registry_after"))
    rows = {}
    for state in stored_registry_states(root) if states is None else states:
        sha256 = hashlib.sha256(state).hexdigest()
        if sha256 in (before, after) and sha256 not in rows:
            rows[sha256] = [canonical_sha256(row) for row in json.loads(state)["families"] if row["family_id"] == family]
        if len(rows) == len({before, after}):
            break
    problems = [f"{path}: {side} {sha256} is no state of {STORED_REGISTRY}"
                for side, sha256 in (("registry_before", before), ("registry_after", after)) if len(rows.get(sha256, ())) != 1]
    if problems:
        return problems
    section = section_at((root / DECISION_LOG).read_bytes(), record["decision_ref"].split("#")[1]).decode()
    named = (f"Storage registry SHA-256 changes from {before} to {after}.",
             f"{family} canonical row SHA-256 changes from {rows[before][0]} to {rows[after][0]}.",
             f"{path} (SHA-256 {hashlib.sha256(raw).hexdigest()})")
    return [f"{record['decision_ref']} does not say: {sentence}" for sentence in named if sentence not in section]


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    out = None
    if "--json" in args:
        at = args.index("--json")
        out = Path(args[at + 1])
        del args[at:at + 2]
    registry = load_registry(ROOT)
    stored = {family: path for family, path in stored_revision_records(ROOT).items() if not args or family in args}
    names = [name for name in args if name not in stored] if args else sorted({p.stem for p in (ROOT / RECORD_DIR).glob("*.json")})
    results = verdicts(names, registry=registry)
    stored_problems = [problem for path in stored.values() for problem in stored_revision_problems(path)]
    report = {"status": "pass" if not gate_failures(results) and not stored_problems else "fail",
              "registry_revision": registry["registry_revision"], "families": len(registry["families"]), **summary(results),
              "stored_revisions": sorted(stored), "stored_revision_problems": stored_problems, "native_execution": "NOT_RUN"}
    text = json.dumps(report, indent=1, ensure_ascii=False)
    if out is not None:
        out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
