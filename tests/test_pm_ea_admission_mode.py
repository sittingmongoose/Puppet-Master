"""Standing negatives for scripts/pm_ea_admission_mode.py (admission-aware mode of the EA lane checkers; T222/T225).

Each scenario copies the helper's own inputs (pm_ea_admission_mode.inputs) from this checkout into a disposable
directory, applies one defect and asks for one family's verdict. The directory is not a git work tree, so the
git-history route of steps 7 and 8 is never taken here; merge-1 records are proved by the live-registry rebuild.

``run_scenarios(module, repo)`` is also the oracle of the helper's mutation proof: a mutant is killed only when a
scenario returns a verdict other than its expected one (an exception is reported, never counted as a kill).
"""

import copy
import hashlib
import json
import os
import shutil
import site
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
sys.path.insert(0, str(REPO / "scripts"))

import pm_ea_admission_mode as admission_mode  # noqa: E402

CORRECTED = "config.migrated"          # post-landing correction; its witness reads Git
ADMITTED = "scheduler.pass"            # merge 1, DX, DL-549
OTHER = "subagent.context_rehydrated"  # merge 1, DM, DL-550
PREPARED = "fixture.prepared"          # synthetic unregistered family; remains prepared after Usage admission
RECORDS = admission_mode.RECORD_DIR
REGISTRY = admission_mode.REGISTRY
STEP_MEMBERS = (ADMITTED, "alert.dismissed", "alert.rule_muted")
STEP_WITHOUT_RECORD = "goal.blocked"
TEMP_ROOT_ENV = "PM_KIT_TEMP_ROOT"
TEMP_ROOT_DEFAULT = Path.home() / ".cache" / "pm-worknode-temp"
TEMP_TREES_BYTES = 1024 ** 3


def temp_root(needed=TEMP_TREES_BYTES):
    root = Path(os.environ.get(TEMP_ROOT_ENV) or TEMP_ROOT_DEFAULT)
    root.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(root).free
    if free < needed:
        raise RuntimeError("%s has %d bytes free but these lanes build about %d bytes of trees; set %s to a "
                           "folder on local disk" % (root, free, needed, TEMP_ROOT_ENV))
    return root


TRUST_KEYS = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0")
_SAVED_TRUST = {}


def setUpModule():
    for key in TRUST_KEYS:
        _SAVED_TRUST[key] = os.environ.get(key)
    os.environ["GIT_CONFIG_COUNT"] = "1"
    os.environ["GIT_CONFIG_KEY_0"] = "safe.directory"
    os.environ["GIT_CONFIG_VALUE_0"] = str(REPO)


def tearDownModule():
    for key, value in _SAVED_TRUST.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value




def _read(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))


def _write(root, rel, value):
    (root / rel).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _registry_edit(root, change):
    doc = _read(root, REGISTRY)
    change(doc)
    (root / REGISTRY).write_bytes(admission_mode.rendered(doc))


def _row(root, event_type):
    return next(f for f in _read(root, REGISTRY)["families"] if f["event_type"] == event_type)


def _record_edit(change, event_type=ADMITTED):
    def apply(root):
        rel = RECORDS + "/" + event_type + ".json"
        record = _read(root, rel)
        change(record)
        _write(root, rel, record)
    return apply


def _set(path, value):
    def change(record):
        target = record
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return change


def _flip(hex64):
    return ("0" if hex64[0] != "0" else "1") + hex64[1:]


def _remove_record(root):
    (root / RECORDS / (ADMITTED + ".json")).unlink()


def _register_prepared(root):
    row = copy.deepcopy(_row(root, ADMITTED))
    row["event_type"], row["family_id"] = PREPARED, "event-family-fixture-prepared"
    _registry_edit(root, lambda doc: doc["families"].append(row))


def _duplicate_row(root):
    row = copy.deepcopy(_row(root, ADMITTED))
    _registry_edit(root, lambda doc: doc["families"].append(row))


def _shared_family_id(root):
    row = copy.deepcopy(_row(root, ADMITTED))
    row["event_type"] = PREPARED
    _registry_edit(root, lambda doc: doc["families"].append(row))


def _second_record(root):
    record = _read(root, RECORDS + "/" + ADMITTED + ".json")
    _write(root, RECORDS + "/zz-copy-of-scheduler-pass.json", record)


def _unreadable_record(root):
    (root / RECORDS / (ADMITTED + ".json")).write_text("{", encoding="utf-8")


def _live_row_differs(root):
    def change(doc):
        row = next(f for f in doc["families"] if f["event_type"] == ADMITTED)
        row["family_revision"] = "1.0.1"
    _registry_edit(root, change)


def _depth_cell_fails(root):
    record = _read(root, RECORDS + "/" + ADMITTED + ".json")
    depth = _read(root, record["depth_assessment"]["path"])
    depth["rows"][0]["cells"]["retention"]["status"] = "FAIL"
    _write(root, record["depth_assessment"]["path"], depth)


def _decision_without_row_pin(root):
    rel = RECORDS + "/" + ADMITTED + ".json"
    record = _read(root, rel)
    number = record["decision_ref"].split("#", 1)[1]
    log = (root / admission_mode.DECISION_LOG).read_bytes()
    section = admission_mode.frozen_module(root).decision_section_bytes(root / admission_mode.DECISION_LOG, number)
    edited = section.replace(record["registry_row_sha256"].encode(), b"<row hash withdrawn>")
    assert edited != section
    (root / admission_mode.DECISION_LOG).write_bytes(log.replace(section, edited))
    record["decision_section_sha256"] = hashlib.sha256(edited).hexdigest()
    _write(root, rel, record)


def _unregister(root):
    _registry_edit(root, lambda doc: doc.__setitem__(
        "families", [f for f in doc["families"] if f["event_type"] != ADMITTED]))


def _landing_not_naming(root):
    rel = RECORDS + "/" + ADMITTED + ".json"
    landing = _read(root, rel)["admission_landing"]["record"]
    text = (root / landing).read_bytes()
    (root / landing).write_bytes(text.replace(ADMITTED.encode(), b"scheduler-pass-withdrawn"))


def _counts_shifted(record):
    record["registry_before"]["family_count"] += 1
    record["registry_after"]["family_count"] += 1


def _without_receipt_chain(root):
    frozen = admission_mode.frozen_module(root)
    for rel in (frozen.HOLDING_RECEIPT, frozen.RECOUNT_CHANGE, frozen.DL_PATTERN_CHANGE):
        (root / rel).unlink(missing_ok=True)
    (frozen.ROOT / "Spec_Lock.json").unlink(missing_ok=True)


def _then(first, second):
    def apply(root):
        first(root)
        second(root)
    return apply


def _step_tree(step, carrying):
    step = tuple(sorted(step))

    def apply(root):
        doc = _read(root, REGISTRY)
        moved = [copy.deepcopy(f) for f in doc["families"] if f["event_type"] in step]
        assert len(moved) == len(step)
        doc["families"] = [f for f in doc["families"] if f["event_type"] not in set(step)] + moved
        after = {"revision": doc["registry_revision"], "family_count": len(doc["families"]),
                 "sha256": hashlib.sha256(admission_mode.rendered(doc)).hexdigest()}
        cut = dict(doc)
        cut["families"] = doc["families"][:len(doc["families"]) - len(step)]
        before = {"revision": doc["registry_revision"], "family_count": len(cut["families"]),
                  "sha256": hashlib.sha256(admission_mode.rendered(cut)).hexdigest()}
        (root / REGISTRY).write_bytes(admission_mode.rendered(doc))
        receipt = hashlib.sha256((root / admission_mode.frozen_module(root).MULTI_FAMILY_RECEIPT).read_bytes()).hexdigest()
        for name in carrying:
            rel = RECORDS + "/" + name + ".json"
            record = _read(root, rel)
            record[admission_mode.STEP_FIELD] = list(step)
            record["implementation_receipt_sha256"] = receipt
            record["registry_before"], record["registry_after"] = dict(before), dict(after)
            _write(root, rel, record)
    return apply


# (name, defect, family, call (None, prepared_row 'same'/'differs', registry 'synthetic'/'synthetic_changed'),
#  expected mode, expected code)
SCENARIOS = [
    ("admitted_control", None, ADMITTED, None, "admitted", None),
    ("prepared_control", None, PREPARED, None, "prepared", None),
    ("other_admitted_control", None, OTHER, None, "admitted", None),
    ("prepared_row_control", None, ADMITTED, "same", "admitted", None),
    ("a_registered_without_record", _remove_record, ADMITTED, None, "refused", "registered_without_admission_record"),
    ("d_prepared_family_registered", _register_prepared, PREPARED, None, "refused", "registered_without_admission_record"),
    ("registered_twice", _duplicate_row, ADMITTED, None, "refused", "registered_more_than_once"),
    ("family_id_on_two_rows", _shared_family_id, ADMITTED, None, "refused", "registered_more_than_once"),
    ("record_names_other_family", _record_edit(_set(["event_type"], OTHER)), ADMITTED, None, "refused",
     "admission_record_not_for_family"),
    ("record_unreadable", _unreadable_record, ADMITTED, None, "refused", "admission_record_not_for_family"),
    ("second_record_claims_family", _second_record, ADMITTED, None, "refused", "admission_record_not_for_family"),
    ("step_record_valid_three_row", _step_tree(STEP_MEMBERS, STEP_MEMBERS), ADMITTED, None,
     "refused", "decision_entry_does_not_pin_admission"),
    ("step_shape_is_one_family", _record_edit(_set([admission_mode.STEP_FIELD], [ADMITTED])), ADMITTED, None,
     "refused", "admission_record_incomplete"),
    ("step_names_a_family_without_its_own_record",
     _step_tree(STEP_MEMBERS[:2] + (STEP_WITHOUT_RECORD,), STEP_MEMBERS[:2]), ADMITTED, None,
     "refused", "admission_record_step_unsupported"),
    ("step_names_a_family_without_a_step_record",
     _step_tree((ADMITTED, "alert.dismissed", OTHER), (ADMITTED, "alert.dismissed")), ADMITTED, None,
     "refused", "admission_record_step_unsupported"),
    ("step_record_without_the_frozen_receipt_chain",
     _then(_step_tree(STEP_MEMBERS, STEP_MEMBERS), _without_receipt_chain), ADMITTED, None,
     "refused", "admission_record_step_unsupported"),
    ("c_live_row_differs_from_pinned", _live_row_differs, ADMITTED, None, "refused",
     "registry_row_differs_from_pinned_row"),
    ("record_pins_other_row", _record_edit(lambda r: r.__setitem__("registry_row_sha256", _flip(r["registry_row_sha256"]))),
     ADMITTED, None, "refused", "registry_row_differs_from_pinned_row"),
    ("lane_prepared_row_differs", None, ADMITTED, "differs", "refused", "registry_row_differs_from_prepared_row"),
    ("record_depth_not_complete", _depth_cell_fails, ADMITTED, None, "refused", "admission_record_incomplete"),
    ("record_cites_other_decision", _record_edit(_set(["decision_ref"], "Plans/Decision_Log.md#DL-550")), ADMITTED, None,
     "refused", "admission_record_incomplete"),
    ("record_other_receipt", _record_edit(lambda r: r.__setitem__(
        "implementation_receipt_sha256", _flip(r["implementation_receipt_sha256"]))), ADMITTED, None, "refused",
     "admission_record_incomplete"),
    ("b_record_after_revision", _record_edit(lambda r: r["registry_after"].__setitem__("revision", "2026-11-15.999")),
     ADMITTED, None, "refused", "registry_after_mismatch"),
    ("b_record_after_sha256", _record_edit(lambda r: r["registry_after"].__setitem__("sha256", _flip(r["registry_after"]["sha256"]))),
     ADMITTED, None, "refused", "registry_after_mismatch"),
    ("b_record_before_sha256", _record_edit(lambda r: r["registry_before"].__setitem__("sha256", _flip(r["registry_before"]["sha256"]))),
     ADMITTED, None, "refused", "registry_before_mismatch"),
    ("b_record_before_revision", _record_edit(lambda r: r["registry_before"].__setitem__("revision", "2026-11-15.998")),
     ADMITTED, None, "refused", "registry_before_mismatch"),
    ("b_record_counts_shifted", _record_edit(_counts_shifted), ADMITTED, None, "refused", "registry_after_mismatch"),
    ("decision_entry_drops_row_pin", _decision_without_row_pin, ADMITTED, None, "refused",
     "decision_entry_does_not_pin_admission"),
    ("landing_record_missing", _record_edit(_set(["admission_landing", "record"], "reports/no-such-landing.md")), ADMITTED,
     None, "refused", "admission_landing_record_missing"),
    ("landing_record_not_naming_family", _landing_not_naming, ADMITTED, None, "refused", "admission_landing_record_missing"),
    ("record_without_registration", _unregister, ADMITTED, None, "refused", "admission_record_without_registration"),
    # A lane witness judging a synthetic registry document (the family's row moved, other families removed): the
    # tree's own registry file still proves the record's pins without git; a wrong pin is still refused.
    ("synthetic_registry_control", None, ADMITTED, "synthetic", "admitted", None),
    ("synthetic_registry_record_after_revision", _record_edit(lambda r: r["registry_after"].__setitem__("revision", "2026-11-15.999")),
     ADMITTED, "synthetic", "refused", "registry_after_mismatch"),
    ("synthetic_registry_row_differs", None, ADMITTED, "synthetic_changed", "refused", "registry_row_differs_from_pinned_row"),
]


def git_refused_code():
    with tempfile.TemporaryDirectory(prefix="pm-ea-git-untrusted-") as scratch:
        empty = Path(scratch) / "gitconfig"
        empty.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG_")}
        env.update({"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"})
        with mock.patch.dict(os.environ, env, clear=True):
            admission_mode.reset_caches()
            try:
                return admission_mode.verdict(CORRECTED, root=REPO).get("code")
            finally:
                admission_mode.reset_caches()


def revision_git_refused_code():
    with tempfile.TemporaryDirectory(prefix="pm-ea-revision-refused-") as scratch:
        root = Path(scratch) / "case"
        for rel in admission_mode.inputs([REVISED], REPO) + [PREPARED_ROWS]:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, root / rel)
        rel = REVISION_DIR + "/" + REVISED + ".json"
        record = _read(root, rel)
        record["registry_after"]["sha256"] = _flip(record["registry_after"]["sha256"])
        _write(root, rel, record)
        entry = _prepared_entry(root)
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        empty = Path(scratch) / "gitconfig"
        empty.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG_")}
        env.update({"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"})
        with mock.patch.dict(os.environ, env, clear=True):
            admission_mode.reset_caches()
            try:
                return admission_mode.revision_verdict(
                    REVISED, root=root, successor_row=entry["registry_row"],
                    predecessor=dict(entry["replaces"])).get("code")
            finally:
                admission_mode.reset_caches()


def base_tree(repo: Path, target: Path) -> Path:
    families = [ADMITTED, OTHER, PREPARED, *STEP_MEMBERS, STEP_WITHOUT_RECORD]
    for rel in admission_mode.inputs(families, repo):
        (target / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / rel, target / rel)
    return target


def run_scenarios(module, repo: Path = REPO, names=None) -> list[dict]:
    """Each scenario's expected and observed verdict, through `module` (the helper or a mutant of it)."""
    results = []
    with tempfile.TemporaryDirectory(prefix="pm-ea-admission-mode-") as scratch:
        base = base_tree(repo, Path(scratch) / "base")
        for name, defect, family, prepared, mode, code in SCENARIOS:
            if names is not None and name not in names:
                continue
            root = Path(scratch) / name
            shutil.copytree(base, root)
            if defect is not None:
                defect(root)
            module.reset_caches()
            row = registry = None
            if prepared in ("same", "differs"):
                row = copy.deepcopy(_row(root, family))
                if prepared == "differs":
                    row["source_refs"] = list(row.get("source_refs", [])) + ["Plans/Decision_Log.md#DL-077"]
            elif prepared in ("synthetic", "synthetic_changed"):
                registry = _read(root, REGISTRY)
                moved = copy.deepcopy(_row(root, family))
                if prepared == "synthetic_changed":
                    moved["family_revision"] += "-changed"
                registry["families"] = [f for f in registry["families"][:40]] + [moved]
            try:
                got = module.verdict(family, root=root, prepared_row=row, registry=registry)
                observed = {"mode": got.get("mode"), "code": got.get("code")}
                error = None
            except Exception as exc:  # reported, never a kill
                observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
            results.append({"scenario": name, "family": family, "expected": {"mode": mode, "code": code},
                            "observed": observed, "error": error,
                            "ok": observed == {"mode": mode, "code": code}})
            shutil.rmtree(root)
    return results


# --- registered-row revisions (S5b, revision_verdict) -------------------------------------------------------------
# goal_run.stopped (DL-2437) is judged against the S3 lane's own pinned prepared row; with later revisions applied its
# pins are proved by the hash-checked pre-revision states (revision_states), never by git here.
REVISED = "goal_run.stopped"
PREPARED_ROWS = "Plans/goal_run_stop_block_contracts/prepared-registry-rows.json"
REVISION_DIR = "reports/event-authority-20261116/admission-merge-2/revisions"


def _prepared_entry(root, event_type=REVISED):
    return copy.deepcopy(next(r for r in _read(root, PREPARED_ROWS)["rows"] if r["event_type"] == event_type))


def _revision_edit(change, event_type=REVISED):
    def apply(root):
        rel = REVISION_DIR + "/" + event_type + ".json"
        record = _read(root, rel)
        change(record)
        _write(root, rel, record)
    return apply


def _live_edit(change, event_type=REVISED):
    def apply(root):
        def edit(doc):
            row = next(f for f in doc["families"] if f["event_type"] == event_type)
            change(row)
        _registry_edit(root, edit)
    return apply


def _revision_removed(root):
    (root / REVISION_DIR / (REVISED + ".json")).unlink()


def _revision_copied(root):
    other = root / "reports/event-authority-29991231/zz-copy/revisions"
    other.mkdir(parents=True)
    shutil.copyfile(root / REVISION_DIR / (REVISED + ".json"), other / (REVISED + ".json"))


def _unrevised_row_with_record(root):
    before = _read(root, REVISION_DIR + "/" + REVISED + ".json")["before_row"]
    _registry_edit(root, lambda doc: doc.__setitem__(
        "families", [copy.deepcopy(before) if f["event_type"] == REVISED else f for f in doc["families"]]))


def _successor_without_revision(root):
    """d: an unrevised (pre-revision) tree whose row is wrongly replaced by the prepared successor, with no record."""
    _unrevised_row_with_record(root)
    _revision_removed(root)
    successor = _prepared_entry(root)["registry_row"]
    _registry_edit(root, lambda doc: doc.__setitem__(
        "families", [copy.deepcopy(successor) if f["event_type"] == REVISED else f for f in doc["families"]]))


def _unrevised_tree(root):
    """pre: the family's row is still its predecessor and no revision record names it."""
    _unrevised_row_with_record(root)
    _revision_removed(root)


def _duplicate_revised(root):
    row = copy.deepcopy(_row(root, REVISED))
    _registry_edit(root, lambda doc: doc["families"].append(row))


def _cell_fails(record):
    record["rows"][0]["cells"]["retention"]["status"] = "FAIL"


# (name, defect, call ('lane' = the S3 prepared row and its replaces pin; 'other_predecessor'), expected mode, code)
REVISION_SCENARIOS = [
    ("rev_admitted_tree_revised", None, "lane", "revised", None),
    ("rev_pre_revision_tree_unrevised", _unrevised_tree, "lane", "unrevised", None),
    ("rev_registered_twice", _duplicate_revised, "lane", "refused", "revision_family_not_registered_once"),
    ("rev_a_record_deleted", _revision_removed, "lane", "refused", "revised_without_revision_record"),
    ("rev_d_unrevised_row_marked_successor", _successor_without_revision, "lane", "refused", "revised_without_revision_record"),
    ("rev_second_record", _revision_copied, "lane", "refused", "revision_record_not_for_family"),
    ("rev_record_other_schema", _revision_edit(_set(["schema_id"], "pm.other.v1")), "lane", "refused", "revision_record_not_for_family"),
    ("rev_record_without_revision", _unrevised_row_with_record, "lane", "refused", "revision_record_without_revision"),
    ("rev_c_live_row_differs_from_prepared", _live_edit(lambda r: r["source_refs"].append("Plans/Decision_Log.md#DL-2437")),
     "lane", "refused", "registry_row_differs_from_prepared_successor"),
    ("rev_c_any_v3_row", _live_edit(lambda r: r.__setitem__("semantic_owner_doc", "Plans/Goal_Runtime_System.md#GRS-201")),
     "lane", "refused", "registry_row_differs_from_prepared_successor"),
    ("rev_record_row_differs", _revision_edit(lambda r: r["registry_row"]["source_refs"].append("x")), "lane", "refused",
     "registry_row_differs_from_revision_row"),
    ("rev_predecessor_pin_differs", None, "other_predecessor", "refused", "revision_predecessor_mismatch"),
    ("rev_record_cell_fails", _revision_edit(_cell_fails), "lane", "refused", "revision_record_incomplete"),
    ("rev_record_native_claimed", _revision_edit(_set(["native_execution"], "PASS")), "lane", "refused", "revision_record_incomplete"),
    ("rev_manifest_sha256", _revision_edit(lambda r: r["manifest"].__setitem__("sha256", _flip(r["manifest"]["sha256"]))),
     "lane", "refused", "revision_manifest_mismatch"),
    ("rev_b_record_before_revision", _revision_edit(lambda r: r["registry_before"].__setitem__("revision", "2026-11-16.999")),
     "lane", "refused", "revision_registry_before_mismatch"),
    ("rev_b_record_after_revision", _revision_edit(lambda r: r["registry_after"].__setitem__("revision", "2026-11-16.998")),
     "lane", "refused", "revision_registry_after_mismatch"),
    ("rev_b_record_after_sha256", _revision_edit(lambda r: r["registry_after"].__setitem__("sha256", _flip(r["registry_after"]["sha256"]))),
     "lane", "refused", "revision_registry_after_mismatch"),
    ("rev_decision_other_entry", _revision_edit(_set(["decision_ref"], "Plans/Decision_Log.md#DL-2436")), "lane", "refused",
     "revision_decision_does_not_pin"),
]


def run_revision_scenarios(module, repo: Path = REPO, names=None) -> list[dict]:
    """Each revision scenario's expected and observed verdict through `module` (the helper or a mutant)."""
    results = []
    with tempfile.TemporaryDirectory(prefix="pm-ea-revision-mode-") as scratch:
        base = Path(scratch) / "base"
        for rel in admission_mode.inputs([REVISED], repo) + [PREPARED_ROWS]:
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(repo / rel, base / rel)
        for name, defect, call, mode, code in REVISION_SCENARIOS:
            if names is not None and name not in names:
                continue
            root = Path(scratch) / name
            shutil.copytree(base, root)
            if defect is not None:
                defect(root)
            module.reset_caches()
            entry = _prepared_entry(root)
            predecessor = dict(entry["replaces"])
            if call == "other_predecessor":
                predecessor["family_revision"] = "1.0.0"
            try:
                got = module.revision_verdict(REVISED, root=root, successor_row=entry["registry_row"], predecessor=predecessor)
                observed, error = {"mode": got.get("mode"), "code": got.get("code")}, None
            except Exception as exc:  # reported, never a kill
                observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
            results.append({"scenario": name, "family": REVISED, "expected": {"mode": mode, "code": code},
                            "observed": observed, "error": error, "ok": observed == {"mode": mode, "code": code}})
            shutil.rmtree(root)
    return results


# --- merge-2 lane checkers (ADMIT-MODE2): each lane's own admission function, read from its checker source ---------
# The function is compiled alone (ast), with ROOT bound to a disposable tree, so no checker module is imported.
# Each lane case: (lane, checker, function, family, adapter(fn, family, root, registry) -> True when accepted).
import ast  # noqa: E402
import json as _json  # noqa: E402


def lane_function(checker: str, name: str, root: Path, extra: dict | None = None):
    source = (REPO / checker).read_text(encoding="utf-8")
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    namespace = {"ROOT": root, "json": _json, "copy": copy, "Path": Path, "Any": object, **(extra or {})}
    exec(compile(ast.Module(body=[node], type_ignores=[]), checker, "exec"), namespace)
    return namespace[name]


def _dc_extra(root):
    return {"REGISTRY_PATH": REGISTRY, "LEDGER_PATH": "Plans/collaboration_event_admission.json",
            "load": lambda path, where=root: _read(Path(where), path)}


LANE_CASES = [
    ("DMEM", "scripts/pm_memory_maintenance_events.py", "unadmitted_registrations", "memory.dedup_sweep.completed",
     lambda fn, et, root, reg: fn({f["event_type"] for f in reg["families"]}, [et]) == {}, None),
    ("DT", "scripts/pm-dt-event-contracts.py", "registration_refusal", "approval.denied",
     lambda fn, et, root, reg: fn(et, {f["event_type"] for f in reg["families"]}) is None, None),
    ("DO", "scripts/pm-orchestrator-event-contracts.py", "registration_refusal", "config.validation.failed",
     lambda fn, et, root, reg: fn(et, {f["event_type"] for f in reg["families"]}) is None, None),
    ("DCH", "scripts/pm_dch_events.py", "registration_refusal", "chat.message",
     lambda fn, et, root, reg: fn(et, reg) is None, None),
    ("DCH-stop", "scripts/pm_dch_stop.py", "registration_refusal", "chat.response_stop_requested",
     lambda fn, et, root, reg: fn(et, reg) is None, None),
    ("DG6A-alert", "scripts/pm-alert-event-contracts-check.py", "registration_refusal", "alert.acknowledged",
     lambda fn, et, root, reg: fn(et, {f["event_type"] for f in reg["families"]}) is None, None),
    ("DG6A-concern", "scripts/pm-concern-created-contracts-check.py", "registration_refusal", "concern.created",
     lambda fn, et, root, reg: fn(et, {f["event_type"] for f in reg["families"]}) is None, None),
    ("DG6A-panel", "scripts/pm-panel-event-contracts-check.py", "registration_refusal", "panel.redocked",
     lambda fn, et, root, reg: fn(et, {f["event_type"] for f in reg["families"]}) is None, None),
    ("DG6B", "scripts/pm-dg6b-event-contracts.py", "unadmitted_registrations", "auth.github.authenticated",
     lambda fn, et, root, reg: fn({et}, reg) == [], None),
    ("DS15", "scripts/pm-ds15-event-contracts.py", "admission_text_refusal", "dev.session.started",
     lambda fn, et, root, reg: fn(et, reg) is None, None),
    ("DS15-deck2", "scripts/pm-ds15-deck2-contracts.py", "registration_refusal", "browser.context_shared",
     lambda fn, et, root, reg: fn(et, reg) is None, None),
    ("DF", "scripts/pm_filesafe_event_authority.py", "unadmitted_matches", "safe_point.created",
     lambda fn, et, root, reg: fn(et, reg) == 0, None),
    ("DCW", "scripts/pm_dcw_event_oracles.py", "admission_report", "wizard.blocked",
     lambda fn, et, root, reg: _accepts(fn, [et]), None),
    ("DMEM-report", "scripts/pm_memory_maintenance_events.py", "admission_report", "memory.dedup_sweep.completed",
     lambda fn, et, root, reg: _accepts(fn, [et]), None),
    ("DG6A-alert-report", "scripts/pm-alert-event-contracts-check.py", "admission_report", "alert.acknowledged",
     lambda fn, et, root, reg: _accepts(fn, [et]), None),
    ("DG6A-concern-report", "scripts/pm-concern-created-contracts-check.py", "admission_report", "concern.created",
     lambda fn, et, root, reg: _accepts(fn, [et]), None),
    ("DG6A-panel-report", "scripts/pm-panel-event-contracts-check.py", "admission_report", "panel.redocked",
     lambda fn, et, root, reg: _accepts(fn, [et]), None),
    ("DG6A-card5", "scripts/pm-card5-event-contracts-check.py", "admission_label", "bundle.note_created",
     lambda fn, et, root, reg: _accepts(fn, et), None),
    ("DR", "scripts/pm-runtime-artifact-event-drafts.py", "admission_report", "runtime_artifact.screenshot",
     lambda fn, et, root, reg: (lambda failures: (fn([et], failures), failures)[1] == [])([]), None),
    ("DC", "scripts/pm_collaboration_events.py", "admission_mode_failures", "collaboration.created",
     lambda fn, et, root, reg: fn(root, [et] if any(f["event_type"] == et for f in reg["families"]) else []) == [], _dc_extra),
]


# T252: every family selected by DF's contract main goes through the same record gate.
DF_CONTRACT_FAMILIES = tuple(r["event_type"] for r in _read(REPO, "Plans/filesafe_event_contract_fixtures.json")["families"])
LANE_CASES.extend(
    ("DF-contracts:" + family, "scripts/pm_filesafe_event_contracts.py", "admission_report", family,
     lambda fn, et, root, reg: (lambda failures: (fn([et], failures), failures)[1] == [])([]), None)
    for family in DF_CONTRACT_FAMILIES
)


# Missing-record sweep: all twelve FileManager families need the same record gate.
DFM_CONTRACT_FAMILIES = tuple(r["event_type"] for r in _read(REPO, "Plans/filemanager_event_contract_fixtures.json")["rows"])
LANE_CASES.extend(
    ("DFM:" + family, "scripts/pm-filemanager-event-contracts.py", "admission_report", family,
     lambda fn, et, root, reg: _accepts(fn, [et]), None)
    for family in DFM_CONTRACT_FAMILIES
)


# Real missing-record false passes: both W3D entrypoints, all W3E and all W3I families.
for _lane, _checker, _families in [
    ("W3D-direct", "scripts/pm_w3d_bsd_events.py", [r["event_type"] for r in _read(REPO, "Plans/bsd_event_oracle_plan.json")["families"]]),
    ("W3D-wrapper", "scripts/pm-w3d-event-contracts.py", [r["event_type"] for r in _read(REPO, "Plans/bsd_event_oracle_plan.json")["families"]]),
    ("W3E", "scripts/pm_w3e_event_oracles.py", [r["event_type"] for r in _read(REPO, "Plans/event_authority_w3e_oracle_plan.json")["families"]]),
    ("W3I", "scripts/pm_w3i_continuity_oracles.py", ["continuity.actor_identified", "continuity.provenance_recorded", "continuity.redaction_applied", "continuity.replay_checkpointed"]),
]:
    LANE_CASES.extend(
        (_lane + ":" + family, _checker, "admission_failures", family,
         lambda fn, et, root, reg: fn([et]) == [], None)
        for family in _families
    )

REVISION_LANE_CASES = [
    ("S3-own_b", "scripts/pm_goal_own_b_oracles.py", "goal.blocked"),
    ("S3-own_b", "scripts/pm_goal_own_b_oracles.py", "goal.completed"),
    ("S3-replan", "scripts/pm_goal_run_replan_oracles.py", "goal_run.replanned"),
]


LANE_SCRATCHES = []


def run_revision_lane_scenarios(module, repo: Path = REPO):
    """Six actual registry/record states through each new revision lane's own function."""
    results = []
    sys.modules["pm_ea_admission_mode"] = module
    try:
        with tempfile.TemporaryDirectory(prefix="pm-ea-revision-lanes-", dir=temp_root()) as scratch:
            LANE_SCRATCHES.append(Path(scratch))
            base = Path(scratch) / "base"
            for rel in admission_mode.inputs([c[2] for c in REVISION_LANE_CASES], repo):
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(repo / rel, base / rel)
            for lane, checker, family in REVISION_LANE_CASES:
                for scenario, accepted in [("admitted_tree", True), ("a_record_deleted", False),
                        ("b_record_does_not_match", False), ("c_live_row_differs_from_pinned", False),
                        ("d_prepared_successor_registered", False), ("pre_revision_tree", True)]:
                    root = Path(scratch) / (family + "-" + scenario)
                    shutil.copytree(base, root)
                    rel = REVISION_DIR + "/" + family + ".json"
                    record = _read(root, rel)
                    if scenario in ("a_record_deleted", "d_prepared_successor_registered", "pre_revision_tree"):
                        (root / rel).unlink()
                    if scenario == "b_record_does_not_match":
                        record["registry_after"]["revision"] = "2026-11-16.997"
                        _write(root, rel, record)
                    if scenario == "c_live_row_differs_from_pinned":
                        _registry_edit(root, lambda doc: next(r for r in doc["families"] if r["event_type"] == family).__setitem__("family_revision", "9.9.9"))
                    if scenario == "pre_revision_tree":
                        _registry_edit(root, lambda doc: doc.__setitem__("families", [copy.deepcopy(record["before_row"]) if r["event_type"] == family else r for r in doc["families"]]))
                    module.reset_caches()
                    try:
                        fn = lane_function(checker, "revision_admission_failures", root)
                        observed, error = fn([family]) == [], None
                    except Exception as exc:
                        observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
                    results.append(dict(lane=lane, family=family, scenario=scenario, expected_accepted=accepted,
                                        observed_accepted=observed, error=error, ok=observed is accepted))
                    shutil.rmtree(root)
    finally:
        sys.modules["pm_ea_admission_mode"] = admission_mode
    return results


def _accepts(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return False
    return True


def _lane_record_removed(et):
    return lambda root: (root / RECORDS / (et + ".json")).unlink()


def _lane_record_after_revision(et):
    return _record_edit(lambda r: r["registry_after"].__setitem__("revision", "2026-11-16.997"), et)


def _lane_live_row_differs(et):
    def apply(root):
        def edit(doc):
            next(f for f in doc["families"] if f["event_type"] == et)["family_revision"] = "9.9.9"
        _registry_edit(root, edit)
    return apply


def _lane_unregistered(et):
    """pre: the family's row and record withdrawn (the pre-admission state of this family)."""
    def apply(root):
        _registry_edit(root, lambda doc: doc.__setitem__("families", [f for f in doc["families"] if f["event_type"] != et]))
        (root / RECORDS / (et + ".json")).unlink()
    return apply


def _lane_prepared_registered(et):
    """d: on that pre-admission state, the prepared family wrongly registered (its own row, no record)."""
    def apply(root):
        row = copy.deepcopy(_row(root, et))
        _lane_unregistered(et)(root)
        _registry_edit(root, lambda doc: doc["families"].append(row))
    return apply


LANE_DEFECTS = [
    ("admitted_tree", None, True),
    ("a_record_deleted", _lane_record_removed, False),
    ("b_record_does_not_match", _lane_record_after_revision, False),
    ("c_live_row_differs_from_pinned", _lane_live_row_differs, False),
    ("d_prepared_family_registered", _lane_prepared_registered, False),
    ("pre_admission_tree", _lane_unregistered, True),
]


def attach_correction_history(root, repo, family):
    record = _read(repo, RECORDS+'/'+family+'.json')
    if not record.get('postfix_correction'):
        return False
    admission_mode.git_backed_tree(root, repo)
    return True


class CorrectionHistoryContext(unittest.TestCase):
    def test_corrected_control_requires_its_own_git_history(self):
        candidates = sorted((REPO / 'reports/event-authority-20261116/admission-merge-3/corrections').glob('*.json'))
        if not candidates:
            self.skipTest('No post-landing corrections in this edition')
        family = json.loads(candidates[0].read_text())['event_type']
        with tempfile.TemporaryDirectory(prefix='pm-ea-correction-context-') as scratch:
            root = Path(scratch) / 'case'
            for rel in admission_mode.inputs([family], REPO):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(REPO / rel, root / rel)
            admission_mode.reset_caches()
            without_history = admission_mode.verdict(family, root=root)
            self.assertEqual('refused', without_history['mode'])
            self.assertEqual('registry_after_mismatch', without_history['code'])
            self.assertTrue(attach_correction_history(root, REPO, family))
            admission_mode.reset_caches()
            with_history = admission_mode.verdict(family, root=root)
            self.assertEqual('admitted', with_history['mode'], with_history)


def run_lane_scenarios(module, repo: Path = REPO, lanes=None) -> list[dict]:
    """Each lane case under each defect: accepted or refused through the lane's own function and `module`."""
    results = []
    sys.modules["pm_ea_admission_mode"] = module
    try:
        with tempfile.TemporaryDirectory(prefix="pm-ea-lane-mode-") as scratch:
            base = Path(scratch) / "base"
            families = [case[3] for case in LANE_CASES]
            for rel in admission_mode.inputs(families, repo) + ["Plans/collaboration_event_admission.json"]:
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(repo / rel, base / rel)
            for lane, checker, name, family, adapter, extra in LANE_CASES:
                if lanes is not None and lane not in lanes:
                    continue
                for defect_name, defect, accepted in LANE_DEFECTS:
                    root = Path(scratch) / (lane + "-" + defect_name)
                    shutil.copytree(base, root)
                    attach_correction_history(root,repo,family)
                    if defect is not None:
                        defect(family)(root)
                    module.reset_caches()
                    try:
                        fn = lane_function(checker, name, root, extra(root) if extra else None)
                        observed, error = adapter(fn, family, root, _read(root, REGISTRY)), None
                    except Exception as exc:  # reported, never a kill
                        observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
                    results.append({"lane": lane, "family": family, "scenario": defect_name, "expected_accepted": accepted,
                                    "observed_accepted": observed, "error": error, "ok": observed is accepted})
                    shutil.rmtree(root)
    finally:
        sys.modules["pm_ea_admission_mode"] = admission_mode
    return results


GOAL_CASES = [  # S3: pm_goal_own_a_oracles.replaces_or_selected over the revision defects (True = prepared/identity holds)
    ("rev_admitted_tree_revised", True), ("rev_pre_revision_tree_unrevised", True), ("rev_a_record_deleted", False),
    ("rev_b_record_after_revision", False), ("rev_c_any_v3_row", False), ("rev_d_unrevised_row_marked_successor", False),
]


def run_goal_scenarios(module, repo: Path = REPO) -> list[dict]:
    results = []
    defects = {name: defect for name, defect, *_ in REVISION_SCENARIOS}
    sys.modules["pm_ea_admission_mode"] = module
    try:
        with tempfile.TemporaryDirectory(prefix="pm-ea-goal-mode-") as scratch:
            base = Path(scratch) / "base"
            for rel in admission_mode.inputs([REVISED], repo) + [PREPARED_ROWS]:
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(repo / rel, base / rel)
            for name, accepted in GOAL_CASES:
                root = Path(scratch) / name
                shutil.copytree(base, root)
                if defects[name] is not None:
                    defects[name](root)
                module.reset_caches()
                try:
                    ok_fn = lane_function("scripts/pm_goal_own_a_oracles.py", "prepared_replaces_ok", root)
                    fn = lane_function("scripts/pm_goal_own_a_oracles.py", "replaces_or_selected", root,
                                       {"prepared_replaces_ok": ok_fn})
                    observed, error = fn(_prepared_entry(root), _row(root, REVISED)), None
                except Exception as exc:  # reported, never a kill
                    observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
                results.append({"lane": "S3", "family": REVISED, "scenario": name, "expected_accepted": accepted,
                                "observed_accepted": observed, "error": error, "ok": observed is accepted})
                shutil.rmtree(root)
    finally:
        sys.modules["pm_ea_admission_mode"] = admission_mode
    return results


# revised_predecessor_rows: the S3 historical reader keeps goal_run.stopped's v2 selection only while its revision
# is record-bound ('refused' = the v2 predecessor is withheld, the protective outcome).
PREDECESSOR_CASES = [
    ("rev_admitted_tree_revised", "admitted"), ("rev_a_record_deleted", "refused"), ("rev_b_record_after_revision", "refused"),
    ("rev_c_any_v3_row", "refused"), ("rev_record_without_revision", "refused"), ("rev_pre_revision_tree_unrevised", "refused"),
]


def run_predecessor_scenarios(module, repo: Path = REPO) -> list[dict]:
    results = []
    defects = {name: defect for name, defect, *_ in REVISION_SCENARIOS}
    with tempfile.TemporaryDirectory(prefix="pm-ea-predecessor-") as scratch:
        base = Path(scratch) / "base"
        for rel in admission_mode.inputs([REVISED], repo) + [PREPARED_ROWS]:
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(repo / rel, base / rel)
        before = _read(base, REVISION_DIR + "/" + REVISED + ".json")["before_row"]
        for name, expected in PREDECESSOR_CASES:
            root = Path(scratch) / name
            shutil.copytree(base, root)
            if defects[name] is not None:
                defects[name](root)
            module.reset_caches()
            try:
                rows = module.revised_predecessor_rows(root)
                kept = any(admission_mode.canonical_sha256(r) == admission_mode.canonical_sha256(before) for r in rows)
                observed, error = {"mode": "admitted" if kept else "refused", "code": None}, None
            except Exception as exc:  # reported, never a kill
                observed, error = None, type(exc).__name__ + ": " + str(exc)[:300]
            results.append({"scenario": "predecessor:" + name, "family": REVISED, "expected": {"mode": expected, "code": None},
                            "observed": observed, "error": error, "ok": observed == {"mode": expected, "code": None}})
            shutil.rmtree(root)
    return results


class EditionHistory(unittest.TestCase):
    def landing_case(self, change=lambda landing: None, pinned=True, before=None, after=None, event="approval.chat_tool_requested"):
        from pm_ea_postfix_corrections import git_bytes

        record = _read(REPO, RECORDS + "/" + event + ".json")
        path = record[admission_mode.LANDING_FIELD]["path"]
        landing = _read(REPO, path)
        raws = [git_bytes(REPO, landing[side], REGISTRY) for side in ("parent", "commit")]
        change(landing)
        raw = json.dumps(landing).encode()
        original = dict(record, decision_ref=record["admission_landing"]["record"])
        original[admission_mode.LANDING_FIELD] = {"path": path, "sha256": hashlib.sha256(raw).hexdigest()}
        if not pinned:
            original[admission_mode.LANDING_FIELD]["sha256"] = "0" * 64
        read_bytes = Path.read_bytes
        with mock.patch.object(Path, "read_bytes", lambda candidate: raw if candidate == REPO / path else read_bytes(candidate)):
            return admission_mode.recorded_landing_problem(original, REPO, before or raws[0], after or raws[1])

    def test_a_landing_is_accepted_exactly_as_its_record_names_it(self):
        self.assertIsNone(self.landing_case())
        self.assertIsNone(self.landing_case(event="approval.chat_tool_resolved"))

        def one_name_less(landing):
            landing["changed_rows"].pop()

        def one_name_more(landing):
            landing["changed_rows"].append({"event_type": "goal.paused", "before_sha256": "1" * 64, "after_sha256": "1" * 64})

        def one_hash_off(landing):
            landing["changed_rows"][0]["after_sha256"] = "0" * 64

        def appended_differs(landing):
            landing["appended"].pop()

        def other_decision(landing):
            landing["decision"]["section_sha256"] = "0" * 64

        changed_rows, appended = "the landing changed other rows than its record names", "the landing appended other rows than its record names"
        for change, reason in ((one_name_less, changed_rows), (one_name_more, changed_rows), (one_hash_off, changed_rows),
                               (appended_differs, appended), (other_decision, "the decision of the landing differs from its pin")):
            with self.subTest(change.__name__):
                code, detail = self.landing_case(change)
                self.assertEqual((code, detail["reason"]), ("registry_before_mismatch", reason))

    def test_a_landing_record_counts_only_with_its_pin_and_its_own_bytes(self):
        code, detail = self.landing_case(pinned=False)
        self.assertEqual((code, detail["reason"]), ("registry_before_mismatch", "the landing record differs from its pin"))
        code, detail = self.landing_case(after=b"{}")
        self.assertEqual((code, detail["reason"]), ("registry_before_mismatch", "the landing holds other registry bytes"))

    def test_a_stored_record_names_the_real_states_of_its_registry(self):
        found = admission_mode.stored_revision_records(REPO)
        self.assertEqual(sorted(found), ["recovery_anchor_record", "recovery_unavailable_resolution_receipt"])
        read_bytes, log = Path.read_bytes, REPO / admission_mode.DECISION_LOG
        for family, path in found.items():
            self.assertEqual(admission_mode.stored_revision_problems(path, REPO), [])
            pins = [_read(REPO, path)[side]["sha256"] for side in ("registry_before", "registry_after")]
            states = {}
            for raw in admission_mode.stored_registry_states(REPO):
                states[hashlib.sha256(raw).hexdigest()] = raw
                if states.keys() >= set(pins):
                    break
            for pin in pins:
                wrong = ("0" if pin[0] != "0" else "1") + pin[1:]
                for changed, reason in ((log, "does not say: Storage registry SHA-256 changes from"), (REPO / path, "is no state of " + admission_mode.STORED_REGISTRY)):
                    with self.subTest(family=family, pin=pin[:8], changed=changed.name):
                        with mock.patch.object(Path, "read_bytes", lambda candidate: read_bytes(candidate).replace(pin.encode(), wrong.encode()) if candidate == changed else read_bytes(candidate)):
                            problem, = admission_mode.stored_revision_problems(path, REPO, states.values())
                        self.assertIn(reason, problem)

    def test_a_landing_record_counts_only_when_its_decision_pins_it(self):
        read_text, read_bytes = Path.read_text, Path.read_bytes
        for event in ("approval.chat_tool_requested", "approval.chat_tool_resolved"):
            record_path = REPO / RECORDS / (event + ".json")
            record = json.loads(record_path.read_text())
            pin = record[admission_mode.LANDING_FIELD]
            raw = (REPO / pin["path"]).read_bytes()
            other_path = str(Path(pin["path"]).with_name("no-decision-names-this.json"))
            for path, held, missing in ((pin["path"], raw, None), (other_path, raw, other_path), (pin["path"], raw + b"\n", "its hash")):
                sha256 = hashlib.sha256(held).hexdigest()
                text = json.dumps(dict(record, **{admission_mode.LANDING_FIELD: {"path": path, "sha256": sha256}}))
                with self.subTest(event=event, missing=missing), \
                        mock.patch.object(Path, "read_text", lambda candidate, *args, **kwargs: text if candidate == record_path else read_text(candidate, *args, **kwargs)), \
                        mock.patch.object(Path, "read_bytes", lambda candidate: held if candidate == REPO / path else read_bytes(candidate)):
                    result = admission_mode.verdict(event)
                    if missing is None:
                        self.assertEqual(result["mode"], "admitted", result)
                    else:
                        self.assertEqual(result["code"], "decision_entry_does_not_pin_admission", result)
                        self.assertEqual(result["detail"]["missing"], [other_path if missing == other_path else sha256])

    def test_a_landing_without_git_is_never_accepted(self):
        import pm_ea_postfix_corrections as corrections

        for condition, code in (("refused", "git_refused"), ("missing_revision", "registry_before_mismatch")):
            with self.subTest(condition), mock.patch.object(corrections, "git_output", side_effect=corrections.GitUnavailable(condition, "no history")):
                corrections.git_bytes.cache_clear()
                record = _read(REPO, RECORDS + "/approval.chat_tool_requested.json")
                original = dict(record, decision_ref=record["admission_landing"]["record"])
                found, detail = admission_mode.recorded_landing_problem(original, REPO, b"", b"")
                self.assertEqual((found, detail["git"]), (code, condition))
        corrections.git_bytes.cache_clear()

    def test_the_landing_record_admits_only_the_families_that_pin_it(self):
        for event in ("approval.chat_tool_requested", "approval.chat_tool_resolved"):
            self.assertEqual(admission_mode.verdict(event)["mode"], "admitted", event)
        self.assertNotIn(admission_mode.LANDING_FIELD, _read(REPO, RECORDS + "/settings.layer.changed.json"))
        self.assertEqual(admission_mode.verdict("settings.layer.changed")["code"], "registry_before_mismatch")

    def test_edition_admission_needs_the_exact_revision_manifest(self):
        family = "goal.continuation_evaluated"
        path = REPO / RECORDS / (family + ".json")
        record = json.loads(path.read_text())
        self.assertEqual(admission_mode.verdict(family)["mode"], "admitted")
        record["edition_manifest"]["sha256"] = "0" * 64
        read_text = Path.read_text

        def changed(candidate, *args, **kwargs):
            if candidate == path:
                return json.dumps(record)
            return read_text(candidate, *args, **kwargs)

        with mock.patch.object(Path, "read_text", changed):
            result = admission_mode.verdict(family)
        self.assertEqual(result["code"], "admission_record_incomplete")
        self.assertEqual(result["detail"], "edition pins differ from admission")

    def test_revision_reveals_only_the_exact_preceding_correction(self):
        from pm_ea_postfix_corrections import DIRECTORY, pin

        def registry(revision):
            return dict(registry_revision=str(revision), families=[
                dict(event_type="one", family_revision=str(revision)), dict(event_type="two")])

        with tempfile.TemporaryDirectory(prefix="pm-ea-history-") as scratch:
            root = Path(scratch)
            for step, directory in enumerate((DIRECTORY, REVISION_DIR), 1):
                before, after = registry(step), registry(step + 1)
                record = dict(event_type="one", registry_row=after["families"][0], before_row=before["families"][0],
                              registry_before=pin(admission_mode.rendered(before)),
                              registry_after=pin(admission_mode.rendered(after)))
                (root / directory).mkdir(parents=True)
                (root / directory / "one.json").write_text(json.dumps(record))
            self.assertEqual(admission_mode.revision_states(registry(3), root), [registry(2), registry(1)])
            changed = registry(3)
            changed["families"][1]["event_type"] = "other"
            self.assertEqual(admission_mode.revision_states(changed, root), [])


class AdmissionModeStandingNegatives(unittest.TestCase):
    def test_every_scenario_has_its_expected_verdict(self):
        results = run_scenarios(admission_mode)
        self.assertEqual(len(results), len(SCENARIOS))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_every_refusal_code_is_reached(self):
        reached = {code for *_, mode, code in SCENARIOS if mode == "refused"}
        reached.add(git_refused_code())
        self.assertEqual(reached, set(admission_mode.CODES))


class LaneAdmissionFunctions(unittest.TestCase):
    def test_every_lane_function_accepts_only_the_record_bound_admission(self):
        results = run_lane_scenarios(admission_mode)
        self.assertEqual(len(results), len(LANE_CASES) * len(LANE_DEFECTS))
        for result in results:
            with self.subTest(result["lane"] + ":" + result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)


    def test_output_metadata_names_record_bound_and_prepared_states(self):
        for lane, checker, name, family, _, _ in LANE_CASES:
            if lane not in ('DMEM-report', 'DG6A-alert-report', 'DG6A-concern-report', 'DG6A-panel-report'):
                continue
            with self.subTest(lane):
                fn = lane_function(checker, name, REPO)
                row = _row(REPO, family)
                ref = row['retention_policy_ref']
                policy = 'RECORD_BOUND:' + ref['policy_id'] + '@' + ref['policy_version']
                self.assertEqual(fn([family]), dict(admission='RECORD_BOUND', retention={family: policy},
                                                    admission_counts=dict(prepared=0, admitted=1, refused=0)))
                self.assertEqual(fn([PREPARED]), dict(admission='ABSENT', retention={PREPARED: 'PENDING_RETENTION_DECISION'},
                                                      admission_counts=dict(prepared=1, admitted=0, refused=0)))
                mixed = fn([family, PREPARED])
                self.assertEqual(mixed['admission'], 'ABSENT_AND_RECORD_BOUND')
                self.assertEqual(mixed['retention'], {family: policy, PREPARED: 'PENDING_RETENTION_DECISION'})


    def test_new_revision_lane_gates_keep_only_the_exact_record_bound_successor(self):
        results = run_revision_lane_scenarios(admission_mode)
        self.assertEqual(len(results), len(REVISION_LANE_CASES) * 6)
        for result in results:
            with self.subTest(result["lane"] + ":" + result["family"] + ":" + result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)


class RevisionModeStandingNegatives(unittest.TestCase):
    def test_every_revision_scenario_has_its_expected_verdict(self):
        results = run_revision_scenarios(admission_mode)
        self.assertEqual(len(results), len(REVISION_SCENARIOS))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_goal_prepared_identity_accepts_only_the_exact_selected_successor(self):
        results = run_goal_scenarios(admission_mode)
        self.assertEqual(len(results), len(GOAL_CASES))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_predecessor_rows_only_through_the_exact_revision_record(self):
        results = run_predecessor_scenarios(admission_mode)
        self.assertEqual(len(results), len(PREDECESSOR_CASES))
        for result in results:
            with self.subTest(result["scenario"]):
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"], result)

    def test_every_revision_refusal_code_is_reached(self):
        reached = {code for *_, mode, code in REVISION_SCENARIOS if mode == "refused"}
        reached.add(revision_git_refused_code())
        self.assertEqual(reached, set(admission_mode.REVISION_CODES))



class Merge2Fix1EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("fix1_writer", REPO / "scripts/pm-ea-admission-writer.py")
        cls.writer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.writer)

    def test_real_filesafe_historical_retention_member_is_bounded(self):
        w = self.writer
        commit = '10ba97e699d51287673d6f1db4d994f54c59b4ed'
        path = 'reports/event-authority-20261116/admission-merge-2/depth/filesafe.policy_degraded.json'
        assessment = json.loads(subprocess.check_output(['git', '-C', str(REPO), 'show', commit+':'+path]))
        received = assessment['rows'][0]['cells']['retention']['evidence'][1]
        source = copy.deepcopy(received)
        source.update(commit=commit,received_unit=source['unit'],unit='#/retention_policy_ref',
                      json_pointer='#/retention_policy_ref',subject_event_type='filesafe.policy_degraded')
        fixed = w.rederive_source_citation(source)
        self.assertEqual((fixed['line_start'],fixed['line_end']),(134,134))
        self.assertEqual(fixed['received_unit'],'CV-556')
        self.assertEqual(w.source_citation_problems(fixed),[])
        for defect in (
            dict(unit='#/producer',json_pointer='#/producer'),
            dict(subject_event_type='filesafe.path_denied'),
            dict(unit='CV-556'),
            dict(unit='#',json_pointer='#'),
            dict(file_sha256='0'*64),
        ):
            with self.subTest(defect):
                with self.assertRaises((w.Gap,ValueError)):
                    w.rederive_source_citation(dict(source,**defect))

    def test_real_correction_decision_editions_survive_yaml_wrapping(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('owner_sweep_decision_test',REPO/'scripts/pm-ea-owner-sweep.py')
        sweep = importlib.util.module_from_spec(spec);spec.loader.exec_module(sweep)
        checked = 0
        for row in _read(REPO,REGISTRY)['families']:
            path = REPO/RECORDS/(row['event_type']+'.json')
            if not path.exists():continue
            record = json.loads(path.read_text())
            if not record.get('postfix_correction') or len(sweep.scope_policies(row))<2:continue
            text = sweep.decision_binding_text(record['decision_ref'])
            for scope,policy in sweep.scope_policies(row).items():
                with self.subTest(row['event_type'],scope=scope):
                    self.assertTrue(sweep.decision_binding_matches(text,scope,policy))
                    self.assertFalse(sweep.decision_binding_matches(text,'wrong_'+scope,policy))
                    wrong = (dict(policy,policy_version='999.0.0') if policy.get('policy_id') else
                             dict(policy,setting_key=policy['setting_key']+'.wrong'))
                    self.assertFalse(sweep.decision_binding_matches(text,scope,wrong))
                checked += 1
        self.assertGreater(checked,0)

    def test_real_panel_owner_generation_covers_testing_and_storage(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('panel_summary_driver',REPO/'scripts/pm-ea-postfix-correct.py')
        driver=importlib.util.module_from_spec(spec);spec.loader.exec_module(driver)
        spec=importlib.util.spec_from_file_location('panel_summary_sweep',REPO/'scripts/pm-ea-owner-sweep.py')
        sweep=importlib.util.module_from_spec(spec);spec.loader.exec_module(sweep)
        commit='10ba97e699d51287673d6f1db4d994f54c59b4ed'
        policies={p['policy_id']:p for p in _read(REPO,'Plans/storage_value_registry.json')['retention_policies']}
        for family in _read(REPO,'Plans/panel_event_contracts/manifest.json')['families']:
            event=family['event_type'];row=_row(REPO,event);assignment=sweep.scope_assignment(row,policies)
            refs=[row['semantic_owner_doc'],row['payload_owner_doc'],'Plans/storage-plan.md#'+family['sp'],
                  'Plans/Automated_Testing_System.md#'+family['ats']]
            for ref in refs:
                with self.subTest(event,ref=ref):
                    path,unit=ref.split('#',1)
                    text=subprocess.check_output(['git','-C',str(REPO),'show',commit+':'+path]).decode()
                    first,last=self.writer.unit_span(text,unit);body='\n'.join(text.splitlines()[first-1:last])
                    policy='RP-AUTHORITY-INDEFINITE@1.0.0' if unit==family['sp'] else None
                    fixed=driver.owner_summary(body,event,assignment,[1,3],policy)
                    self.assertNotEqual(fixed,body)
                    self.assertIn(event+'@2.0.0 is registered for application_or_project',fixed)
                    self.assertIn(assignment,fixed)
                    admission=_read(REPO,RECORDS+'/'+event+'.json')
                    self.assertIn('as recorded by '+admission['decision_ref']+'.',fixed)
                    self.assertIn('Historical original admission: '+admission['original_admission_decision_ref']+' (project_only);',fixed)
                    self.assertEqual(driver.owner_summary(fixed,event,assignment,[1,3],policy),fixed)
                    if policy:
                        self.assertIn('Application = `'+policy+'`, Project = `'+policy+'`',fixed)
                    if unit==family['ats']:
                        sibling='panel.undocked' if event=='panel.redocked' else 'panel.redocked'
                        self.assertIn(sibling+'@2.0.0 is registered for project_only',fixed)

    def test_real_collaboration_span_digest_and_historical_location(self):
        w = self.writer
        doc = _read(REPO, "reports/event-authority-20261116/admission-merge-2/depth/collaboration.failed.json")
        item = doc["rows"][0]["cells"]["scope_identity"]["evidence"][0]
        current = w.refresh_evidence(item)
        lines = (REPO / current["path"]).read_text().splitlines()
        excerpt = "\n".join(lines[current["line_start"] - 1:current["line_end"]])
        self.assertEqual(current["excerpt_sha256"], hashlib.sha256(excerpt.encode()).hexdigest())
        self.assertIn(current["quote"], excerpt)
        self.assertEqual(current["source_citation"].get("excerpt_sha256"), item.get("source_citation", item).get("excerpt_sha256"))

    def test_literal_quote_digest_is_not_replaced_by_line_digest(self):
        w = self.writer
        path = "Plans/storage-plan.md"
        text = (REPO / path).read_text()
        unit = "SP-638"; span = w.unit_span(text, unit)
        line = next((i, line) for i,line in enumerate(text.splitlines()[span[0]-1:span[1]], span[0]) if len(line)>80)
        item = dict(path=path,unit=unit,line_start=line[0],line_end=line[0],quote=line[1][:40],excerpt_sha256="0"*64)
        current = w.refresh_evidence(item, digest_convention="literal_quote")
        self.assertEqual(current["excerpt_sha256"], hashlib.sha256(item["quote"].encode()).hexdigest())
        self.assertNotEqual(current["excerpt_sha256"], hashlib.sha256(line[1].encode()).hexdigest())

    def test_real_do_bare_heading_relocates_with_separate_source(self):
        w = self.writer
        delta = _read(REPO, "reports/event-authority-20261114/C12-DO.self-grade.json")
        family = next(x for x in delta["families"] if x["event_type"]=="subagent.completed")
        item = dict(family["evidence"][0], unit=family["owner_unit"])
        current = w.refresh_evidence(item,source_commit=delta["implementation_commit"])
        self.assertEqual(current["source_citation"]["line"], item["line"])
        self.assertNotEqual(current["line"], item["line"])
        self.assertEqual((REPO / current["path"]).read_text().splitlines()[current["line"]-1],current["quote"])
        with self.assertRaises(w.Gap):
            w.refresh_evidence(dict(item,sha256="0"*64), source_commit=delta["implementation_commit"])
        with self.assertRaises(w.Gap):
            w.refresh_evidence(item)

    def test_card1b_owners_follow_roles(self):
        import pm_ea_admission_rows as rows
        rows.SELF_GRADES["DMEM"]="reports/event-authority-20261116/admission-merge-2/readiness-list.json"
        parent = _read(REPO, "Plans/memory_maintenance_contracts.json")
        ref = parent["card1b_prepared_contracts_ref"]
        for original in _read(REPO,ref)["families"]:
            contract = rows.lane_contract("DMEM", original["event_type"])
            self.assertEqual(contract["owners"], {k:original[k+"_owner"] for k in ("semantic","payload","storage")})
            self.assertTrue(contract["contract_ref"].startswith(ref+"#/families/"))

    def test_merge2_retention_citation_is_its_depth_projection(self):
        w = self.writer
        folder = "reports/event-authority-20261116/admission-merge-2"
        names = {item["event_type"] for item in _read(REPO, folder + "/readiness-list.json")["ready"]}
        ledger = (REPO / w.LEDGER).read_text(encoding="utf-8").splitlines()
        stale = []
        for event_type in [json.loads(line)["event_type"] for line in ledger if json.loads(line).get("event_type") in names]:
            depth = _read(REPO, w.admission_record(event_type)["depth_assessment"]["path"])
            row = _read(REPO, "Plans/.audits/event-authority-2026-08-12/individual-disposition/rows/ROW_" + event_type + ".json")
            if w.ledger_cell(depth["rows"][0]["cells"]["retention"], event_type) != row["evidence"]["retention"]:
                stale.append((event_type, row["evidence"]["retention"]["citation"]))
        self.assertEqual(stale, [])


class LaneTempRoot(unittest.TestCase):
    def test_the_revision_lane_trees_land_under_the_configured_root(self):
        with tempfile.TemporaryDirectory(prefix="pm-ea-temp-root-") as scratch:
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: scratch}):
                self.assertEqual(Path(scratch), temp_root(needed=1))

    def test_the_lane_trees_themselves_land_under_the_configured_root(self):
        seen = []

        def probe(checker, name, root, extra=None):
            seen.append(Path(root))
            raise RuntimeError("probe")

        with tempfile.TemporaryDirectory(prefix="pm-ea-temp-root-") as chosen:
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: chosen}):
                with mock.patch.object(sys.modules[__name__], "lane_function", probe):
                    results = run_revision_lane_scenarios(admission_mode)
                self.assertTrue(seen)
                self.assertEqual({Path(chosen)}, {root.parent.parent for root in seen})
                self.assertEqual({Path(chosen)}, {path.parent for path in LANE_SCRATCHES[-1:]})
                self.assertTrue(LANE_SCRATCHES[-1].name.startswith("pm-ea-revision-lanes-"))
        self.assertEqual(len(results), len(REVISION_LANE_CASES) * 6)
        self.assertTrue(all(not result["ok"] for result in results))


class SuiteGitTrust(unittest.TestCase):
    def test_the_suite_sets_the_git_trust_its_git_calls_need(self):
        self.assertEqual(("1", "safe.directory", str(REPO)), tuple(os.environ.get(key) for key in TRUST_KEYS))


class RevisionGitRefusal(unittest.TestCase):
    def test_a_refused_tree_reports_the_revision_git_refusal(self):
        self.assertEqual("git_refused", revision_git_refused_code())


class FrozenPassKeyInputs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root / "Plans").mkdir()
        (self.root / "reports").mkdir()
        self.write(admission_mode.DECISION_LOG, b"## DL-077\n")
        self.write(admission_mode.POST_AUGUST_RECEIPT, b"receipt\n")
        self.write("reports/depth.json", b'{"rows": []}')
        self.write(admission_mode.RECORD_DIR + "/scheduler.pass.json", json.dumps(
            {"event_type": "scheduler.pass",
             "depth_assessment": {"path": "reports/depth.json", "sha256": "0" * 64}}).encode())
        self.write(admission_mode.RECORD_DIR + "/notes.txt", b"note\n")
        self.frozen = mock.Mock(ROOT=self.root / "Plans", MULTI_FAMILY_RECEIPT="reports/multi.json",
                                HOLDING_RECEIPT="reports/holding.json", RECOUNT_CHANGE="reports/recount.json",
                                DL_PATTERN_CHANGE="reports/dl-pattern.json")

    def write(self, relative, raw):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def key(self):
        with mock.patch.object(admission_mode, "frozen_module", lambda root: self.frozen):
            return admission_mode.frozen_pass_key(self.root, {"families": []})

    def test_decision_log_edit_changes_the_key(self):
        before = self.key()
        self.write(admission_mode.DECISION_LOG, b"## DL-077\namended\n")
        self.assertNotEqual(self.key(), before)

    def test_depth_assessment_edit_changes_the_key(self):
        before = self.key()
        self.write("reports/depth.json", b'{"rows": [{"event_type": "scheduler.pass"}]}')
        self.assertNotEqual(self.key(), before)

    def test_non_json_record_dir_entry_edit_changes_the_key(self):
        before = self.key()
        self.write(admission_mode.RECORD_DIR + "/notes.txt", b"changed note\n")
        self.assertNotEqual(self.key(), before)

    def test_an_input_the_validation_never_reads_leaves_the_key_equal(self):
        before = self.key()
        self.write("Plans/unrelated.md", b"unrelated\n")
        self.assertEqual(self.key(), before)


class AdmissionInputsRoot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        real = Path(self.tmp.name).resolve()
        self.root = real / "linked"
        self.root.symlink_to(real)
        for name in ("Plans", "reports"):
            (real / name).mkdir()
        (real / "Plans/Spec_Lock.json").write_bytes(b"{}\n")
        for relative in (admission_mode.DECISION_LOG, admission_mode.FROZEN, admission_mode.POST_AUGUST_RECEIPT,
                         "reports/multi.json", "reports/holding.json", "reports/recount.json",
                         "reports/dl-pattern.json"):
            path = real / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"{}\n")
        self.frozen = mock.Mock(ROOT=real / "Plans", MULTI_FAMILY_RECEIPT="reports/multi.json",
                                HOLDING_RECEIPT="reports/holding.json", RECOUNT_CHANGE="reports/recount.json",
                                DL_PATTERN_CHANGE="reports/dl-pattern.json")

    def inputs(self):
        with mock.patch.object(admission_mode, "frozen_module", lambda root: self.frozen):
            return admission_mode.inputs([], self.root)

    def test_a_symlinked_root_still_lists_the_spec_lock_and_the_frozen_receipts(self):
        listed = self.inputs()
        self.assertIn("Plans/Spec_Lock.json", listed)
        for relative in ("reports/multi.json", "reports/holding.json", "reports/recount.json",
                         "reports/dl-pattern.json"):
            self.assertIn(relative, listed)

    def test_every_listed_path_is_relative_and_present(self):
        for relative in self.inputs():
            self.assertFalse(Path(relative).is_absolute(), relative)
            self.assertTrue((self.root / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
