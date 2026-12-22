import ast
import copy
import importlib.util
import json
import os
import re
import shutil
import site
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
SCRIPTS = REPO / "scripts"
FAMILY = "bundle.selection_forward_blocked"
REGISTERED = "registered checkpoint exactly equals selected schema"
TABLE_PHASES = "declared phases differ from table modules"
INVENTORY_NAME = "event_datetime_inventory.json"
EXCLUSIONS_NAME = "pm_event_datetime_exclusions.json"
INVENTORY_REL = "Plans/" + INVENTORY_NAME
EXCLUSIONS_REL = "scripts/" + EXCLUSIONS_NAME
FIXTURES = "dch_event_contract_fixtures.json"
REGISTRY = "storage_value_registry.json"
PIN = "bfbe9bc8faa2b8c5f50325742f6d2b7ee593b6d160a0a85ff05801102ecd05f0"
BASE = "9f741f9de39447a11b2cc2a13ea3fef5a4dde463"
BATCH_PIN = "bfbe9bc8"
BATCH = "2a082f1f5e"
ORIGINAL = "pm_dch_events_original.py"
REQUIRES = "requires a date-time validator"
TEMP_ROOT_ENV = "PM_KIT_TEMP_ROOT"
TEMP_ROOT_DEFAULT = Path.home() / ".cache" / "pm-worknode-temp"
TEMP_TREES_BYTES = 9 * 1024 ** 3
CHECKOUT_WORKERS = min(16, os.cpu_count() or 1)


def pinned_commit(ref):
    if type(ref) is not str or re.fullmatch(r"[0-9a-f]{7,40}", ref) is None:
        raise ValueError("a tree is built from a commit object name of 7 to 40 lowercase hex digits, not %r: a "
                         "moving ref such as origin/main, main or HEAD would build whatever it points at when the "
                         "call runs" % (ref,))
    return ref


def temp_root(needed=TEMP_TREES_BYTES):
    root = Path(os.environ.get(TEMP_ROOT_ENV) or TEMP_ROOT_DEFAULT)
    root.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(root).free
    if free < needed:
        raise RuntimeError("%s has %d bytes free but this suite builds about %d bytes of trees; set %s to a "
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


SECTIONS = [
    "payload validator " + REQUIRES,
    "shared: envelope and fixture checks require a date-time validator",
    ": checkpoint positive: " + REQUIRES,
    ": captured prior writer selection unchanged: " + REQUIRES,
    ": strict-v4 original checkpoint readable: " + REQUIRES,
    "round 5 oracles " + REQUIRES,
    "round 8 oracles " + REQUIRES,
    "shared: number corpus " + REQUIRES,
    "criterion-12 CH2 checks " + REQUIRES,
]


def _check_names(output):
    try:
        return json.loads(output)["failures"]
    except Exception:
        return []


class DchInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = Path(tempfile.mkdtemp(prefix="dch-inv-", dir=temp_root()))
        cls.addClassCleanup(shutil.rmtree, cls.scratch, ignore_errors=True)
        cls.root = cls._checkout("tree", BASE)
        cls.stale_bytes = {rel: (cls.root / rel).read_bytes() for rel in (INVENTORY_REL, EXCLUSIONS_REL)}
        cls.fresh_state = False
        cls._refresh_fresh()

    @classmethod
    def _fresh_root(cls):
        if not cls.fresh_state:
            cls.fresh_inventory_errors = cls._refresh(cls.root, PIN)
            cls.fresh_state = True
        return cls.root

    def _stale_root(self):
        for rel, data in self.stale_bytes.items():
            (self.root / rel).write_bytes(data)
        type(self).fresh_state = False
        self.addCleanup(setattr, type(self), "fresh_state", False)
        return self.root

    @classmethod
    def _inventory_module(cls, root):
        scripts = str(root / "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        spec = importlib.util.spec_from_file_location(
            "pm_event_datetime_inventory", root / "scripts" / "pm_event_datetime_inventory.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["pm_event_datetime_inventory"] = module
        spec.loader.exec_module(module)
        return module

    @classmethod
    def _refresh(cls, root, prefix):
        module = cls._inventory_module(root)
        inventory_path = root / "Plans" / INVENTORY_NAME
        inventory = json.loads(inventory_path.read_text())
        projected = module.source_inventory_projection(inventory, root)
        inventory_path.write_text(json.dumps(projected, indent=2) + "\n")
        pin = module.derived_inventory_pin(projected, root)
        assert pin.startswith(prefix), pin
        exclusions_path = root / "scripts" / EXCLUSIONS_NAME
        exclusions = json.loads(exclusions_path.read_text())
        for row in exclusions:
            if row.get("path") == "Plans/" + INVENTORY_NAME and row.get("origin") == "json":
                row["sha256"] = pin
        exclusions_path.write_text(json.dumps(exclusions, indent=2) + "\n")
        return module.validate_inventory(projected, root)

    @classmethod
    def _refresh_fresh(cls):
        cls.fresh_inventory_errors = cls._refresh(cls.root, PIN)
        cls.fresh_state = True

    @classmethod
    def _batch(cls):
        if getattr(cls, "batch", None) is None:
            cls.batch = cls._checkout("batch", BATCH)
            cls.batch_inventory_errors = cls._refresh(cls.batch, BATCH_PIN)
        return cls.batch

    def _assert_fresh_inventory_valid(self, root=None):
        root = root or self._fresh_root()
        self.assertEqual(self.fresh_inventory_errors, [])
        inventory = json.loads((root / "Plans" / INVENTORY_NAME).read_text())
        module = self._inventory_module(root)
        self.assertEqual(module.validate_inventory(inventory, root), [])

    @classmethod
    def _checkout_argv(cls, name, ref):
        ref = pinned_commit(ref)
        return ["git", "-c", "safe.directory=" + str(REPO), "-c", "checkout.workers=" + str(CHECKOUT_WORKERS),
                "-C", str(REPO), "worktree", "add", "--detach", str(cls.scratch / name), ref]

    @classmethod
    def _checkout(cls, name, ref=None):
        ref = pinned_commit(ref)
        argv = cls._checkout_argv(name, ref)
        cls.checkout_names = getattr(cls, "checkout_names", [])
        cls.checkout_names.append(name)
        cls.checkout_argvs = getattr(cls, "checkout_argvs", {})
        cls.checkout_argvs[name] = ref
        cls.git_argv = argv
        cls.git_argvs = getattr(cls, "git_argvs", {})
        cls.git_argvs[name] = argv
        dest = cls.scratch / name
        subprocess.run(argv, check=True, capture_output=True, text=True, timeout=600)
        cls.addClassCleanup(subprocess.run, ["git", "-c", "safe.directory=" + str(REPO), "-C", str(REPO),
                                             "worktree", "remove", "--force", str(dest)],
                            capture_output=True, timeout=300)
        shutil.copy2(dest / "scripts" / "pm_dch_events.py", dest / "scripts" / ORIGINAL)
        shutil.copy2(SCRIPTS / "pm_dch_events.py", dest / "scripts" / "pm_dch_events.py")
        return dest

    @staticmethod
    def _original(root):
        return root / "scripts" / ORIGINAL

    def _run(self, root, script=None):
        env = dict(os.environ)
        env["TMPDIR"] = str(self.scratch)
        env["GIT_CONFIG_COUNT"] = "1"
        env["GIT_CONFIG_KEY_0"] = "safe.directory"
        env["GIT_CONFIG_VALUE_0"] = "*"
        proc = subprocess.run([sys.executable, "-B", str(script or root / "scripts" / "pm_dch_events.py"),
                               "--family", FAMILY],
                              cwd=root, capture_output=True, text=True, timeout=1800, env=env)
        return proc.returncode, proc.stdout, proc.stderr

    def _parity(self, root):
        return self._run(root), self._run(root, self._original(root))

    def _mutate_inventory(self, root, mutate):
        path = root / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        inv = json.loads(saved)
        mutate(inv)
        path.write_text(json.dumps(inv))
        self.addCleanup(path.write_bytes, saved)

    def _mutate_json(self, root, name, mutate):
        path = root / "Plans" / name
        saved = path.read_bytes()
        data = json.loads(saved)
        mutate(data)
        path.write_text(json.dumps(data))
        self.addCleanup(path.write_bytes, saved)

    def _assert_named_checkpoint_failure(self, root):
        self._mutate_json(root, REGISTRY, lambda data: next(
            family for family in data["families"]
            if family["value_schema_id"] == "pm.storage_value.dch_" + FAMILY.replace(".", "_") + "_checkpoint.v1"
        ).update(schema_version="9.9.9-planted"))
        code, out, err = self._run(root)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any("date-time inventory" in failure for failure in failures), failures)
        self.assertTrue(any(REGISTERED in failure for failure in failures), failures)

    def test_stale_inventory_runs_registered_check(self):
        self._assert_named_checkpoint_failure(self._stale_root())

    def test_inventory_malformed_json(self):
        path = self._stale_root() / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.write_text("{not json")
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self._stale_root())
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)

    def test_inventory_missing_file(self):
        path = self._stale_root() / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.unlink()
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self._stale_root())
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)

    def test_inventory_changed_node_digest(self):
        self._assert_fresh_inventory_valid()
        self._mutate_inventory(self._fresh_root(), lambda inv: inv["nodes"][0].update(node_sha256="0" * 64))
        code, out, err = self._run(self._fresh_root())
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        named = [f for f in failures if "date-time inventory" in f and "inventory_node_changed" in f]
        self.assertTrue(named, failures)
        self.assertIn('"field": "node_sha256"', named[0])
        self.assertNotIn('"field": "resource_sha256"', named[0])

    def test_inventory_changed_resource_digest_only(self):
        self._assert_fresh_inventory_valid()
        self._mutate_inventory(self._fresh_root(), lambda inv: inv["nodes"][0].update(resource_sha256="0" * 64))
        code, out, err = self._run(self._fresh_root())
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        named = [f for f in failures if "date-time inventory" in f and "inventory_node_changed" in f]
        self.assertTrue(named, failures)
        self.assertIn('"field": "resource_sha256"', named[0])
        self.assertNotIn('"field": "node_sha256"', named[0])

    def test_fresh_duplicate_inventory_row(self):
        self._assert_fresh_inventory_valid()
        self._mutate_inventory(self._fresh_root(), lambda inv: inv.update(nodes=inv["nodes"][:1] + inv["nodes"]))
        code, out, err = self._run(self._fresh_root())
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        failures = _check_names(out)
        self.assertTrue(any(f.startswith("shared: date-time inventory") and "duplicate_inventory_node" in f
                            for f in failures), failures)

    def test_stale_validator_sections_named(self):
        code, out, err = self._run(self._stale_root())
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        failures = _check_names(out)
        for section in SECTIONS:
            self.assertTrue(any(section in failure for failure in failures), (section, failures))

    def test_stale_changed_fixture_instance(self):
        def mutate(data):
            for case in data:
                if case["event_type"] == FAMILY and case["edition"] == "application":
                    case["storage_instance_id"] = "00000000-0000-4000-8000-000000000002"
        self._mutate_json(self._stale_root(), FIXTURES, mutate)
        code, out, err = self._run(self._stale_root())
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any(f == FAMILY + ": actual Storage fixture instance" for f in failures), failures)

    def test_base_is_an_immutable_commit(self):
        kind = subprocess.run(["git", "-c", "safe.directory=" + str(REPO), "-C", str(REPO), "cat-file", "-t", BASE],
                              check=True, capture_output=True, text=True, timeout=120).stdout.strip()
        self.assertEqual(kind, "commit")
        self.assertEqual(len(BASE), 40)

    def test_planted_projection_change_moves_the_derived_pin(self):
        module = self._inventory_module(self._fresh_root())
        inventory = json.loads((self._fresh_root() / "Plans" / INVENTORY_NAME).read_text())
        row = inventory["nodes"][0]
        single = dict(inventory, nodes=[row])
        before = module.derived_inventory_pin(single, self._fresh_root())
        path = self._fresh_root() / row["path"]
        saved = path.read_bytes()
        self.addCleanup(path.write_bytes, saved)
        document = json.loads(saved)
        module.at(document, row["resource_pointer"])["title"] = "planted projection change"
        path.write_text(json.dumps(document, indent=2) + "\n")
        projected = module.source_inventory_projection(single, self._fresh_root())["nodes"][0]
        self.assertNotEqual(projected["resource_sha256"], row["resource_sha256"])
        self.assertEqual(projected["role_evidence"]["resource_title"], "planted projection change")
        self.assertNotEqual(module.derived_inventory_pin(single, self._fresh_root()), before)
        self.assertFalse(module.derived_inventory_pin(single, self._fresh_root()).startswith(before))

    def test_fresh_parity_with_original(self):
        (code, out, err), (original_code, original_out, original_err) = self._parity(self._fresh_root())
        self.assertEqual(original_code, 0, original_err[-2000:])
        self.assertEqual((code, out), (original_code, original_out), err[-2000:])
        self.assertEqual(_check_names(out), [])

    def test_fresh_undeclared_table_module(self):
        module = self._fresh_root() / "scripts" / "pm_dch_table_sd_complete.py"
        copy_path = self._fresh_root() / "scripts" / "pm_dch_table_review_unregistered.py"
        shutil.copy2(module, copy_path)
        self.addCleanup(copy_path.unlink)
        (code, out, err), (original_code, original_out, original_err) = self._parity(self._fresh_root())
        self.assertEqual(code, 1, err)
        self.assertEqual((code, out), (original_code, original_out), original_err[-2000:])
        self.assertTrue(any(TABLE_PHASES in failure for failure in _check_names(out)), out)

    def test_fresh_planted_registered_break(self):
        self._assert_fresh_inventory_valid()
        self._mutate_json(self._fresh_root(), REGISTRY, lambda data: next(
            family for family in data["families"]
            if family["value_schema_id"] == "pm.storage_value.dch_" + FAMILY.replace(".", "_") + "_checkpoint.v1"
        ).update(schema_version="9.9.9-planted"))
        code, out, err = self._run(self._fresh_root())
        self.assertEqual(code, 1, err)
        self.assertEqual(_check_names(out), [FAMILY + ": " + REGISTERED])

    def test_fresh_batch2_registered_break_parity(self):
        batch = self._batch()
        self.assertEqual(self.batch_inventory_errors, [])
        (code, out, err), (original_code, original_out, original_err) = self._parity(batch)
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)
        self.assertEqual((code, out), (original_code, original_out), original_err[-2000:])
        self.assertEqual(_check_names(out), [FAMILY + ": " + REGISTERED])

    def test_scratch_is_under_the_configured_temp_root(self):
        self.assertEqual(temp_root(), Path(self.scratch).parent)

    def test_the_suite_builds_one_base_tree_per_run(self):
        self.assertEqual(["tree"], [name for name in self.checkout_names if name != "batch"])

    @staticmethod
    def _head(root):
        return subprocess.run(["git", "-c", "safe.directory=" + str(root), "-C", str(root), "rev-parse", "HEAD"],
                              check=True, capture_output=True, text=True, timeout=120).stdout.strip()

    def test_a_bare_checkout_refuses_at_once(self):
        names, argvs = list(self.checkout_names), dict(self.checkout_argvs)
        try:
            with self.assertRaises(ValueError) as caught:
                self._checkout("bare")
            self.assertIn("commit object name", str(caught.exception))
            self.assertEqual(names, self.checkout_names)
            self.assertEqual(argvs, self.checkout_argvs)
            self.assertFalse((self.scratch / "bare").exists())
        finally:
            type(self).checkout_names, type(self).checkout_argvs = names, argvs

    def test_a_moving_ref_is_refused_not_built(self):
        names = list(self.checkout_names)
        for ref in ("origin/main", "main", "HEAD", "HEAD~1", "@", "", "0f9c7f57^{commit}"):
            with self.assertRaises(ValueError, msg=ref):
                self._checkout("moving", ref)
            self.assertEqual(names, self.checkout_names, ref)
            self.assertFalse((self.scratch / "moving").exists(), ref)

    def test_a_commit_still_builds_the_tree(self):
        self.assertEqual(BASE, self.checkout_argvs["tree"])
        self.assertEqual(BASE, self._head(self.root))

    def test_the_tree_checkout_asks_for_parallel_workers(self):
        self.assertIn("checkout.workers=" + str(min(16, os.cpu_count() or 1)), self.git_argvs["tree"])
        self.assertEqual(CHECKOUT_WORKERS, min(16, os.cpu_count() or 1))
        self.assertLessEqual(CHECKOUT_WORKERS, 16)
        self.assertLessEqual(CHECKOUT_WORKERS, os.cpu_count() or 1)

    def test_every_tree_this_suite_builds_asks_for_parallel_workers(self):
        for name, ref in (("batch", BATCH), ("tree", BASE), ("second", BASE)):
            argv = self._checkout_argv(name, ref)
            self.assertIn("checkout.workers=" + str(CHECKOUT_WORKERS), argv, name)
            self.assertEqual(str(REPO), argv[argv.index("-C") + 1], name)
            self.assertEqual(str(self.scratch / name), argv[argv.index("--detach") + 1], name)
            self.assertEqual(ref, argv[-1], name)

    def test_the_argv_builder_refuses_a_moving_ref_without_building(self):
        for ref in ("main", "origin/main", "", "HEAD~1", "@"):
            with self.assertRaises(ValueError, msg=ref):
                self._checkout_argv("moving", ref)
            self.assertFalse((self.scratch / "moving").exists(), ref)


class SuiteTreeWorkers(unittest.TestCase):
    SUITES = sorted(SCRIPTS.glob("test_pm_dch_*.py")) + sorted((REPO / "tests").glob("test_pm_ea_admission_*.py"))

    @staticmethod
    def _tree_argvs(path):
        found = []
        for node in ast.walk(ast.parse(path.read_text())):
            if not isinstance(node, ast.List):
                continue
            strings = [n.value for element in node.elts for n in ast.walk(element)
                       if isinstance(n, ast.Constant) and type(n.value) is str]
            if "git" in strings and "worktree" in strings and "add" in strings:
                names = [n.id for element in node.elts for n in ast.walk(element) if isinstance(n, ast.Name)]
                found.append((strings, names))
        return found

    @staticmethod
    def _workers_constant(path):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "CHECKOUT_WORKERS"
                                                    for target in node.targets):
                return ast.unparse(node.value)
        return None

    def test_every_suite_tree_build_asks_for_parallel_workers(self):
        suites = {path.name: path for path in self.SUITES}
        found = {name: self._tree_argvs(path) for name, path in suites.items()}
        self.assertTrue(found["test_pm_dch_events_inventory.py"])
        self.assertTrue(found["test_pm_dch_checkpoint_physical_first.py"])
        for name, argvs in found.items():
            if not argvs:
                continue
            self.assertEqual("min(16, os.cpu_count() or 1)", self._workers_constant(suites[name]), name)
            for strings, names in argvs:
                self.assertTrue(any(s.startswith("checkout.workers=") for s in strings), (name, strings))
                self.assertIn("CHECKOUT_WORKERS", names, (name, strings))


def landing_inventory():
    spec = importlib.util.spec_from_file_location("pm_event_datetime_inventory_landing",
                                                  SCRIPTS / "pm_event_datetime_inventory.py")
    module = importlib.util.module_from_spec(spec)
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(module)
    return module


class SnapshotHistoryTrust(unittest.TestCase):
    def test_the_history_environment_keeps_trust_and_drops_repository_pointers(self):
        module = landing_inventory()
        env = {"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": "*",
               "GIT_CONFIG_KEY_1": "safe.directory", "GIT_CONFIG_VALUE_1": "/somewhere",
               "GIT_DIR": "/elsewhere", "GIT_WORK_TREE": "/elsewhere", "GIT_INDEX_FILE": "/elsewhere/index",
               "GIT_OBJECT_DIRECTORY": "/elsewhere/objects", "GIT_COMMON_DIR": "/elsewhere/common",
               "DCH_INV_TRUST_NOTE": "kept"}
        with mock.patch.dict(os.environ, env):
            history = module.SnapshotHistory(REPO)
        self.assertEqual(("2", "safe.directory", "*", "safe.directory", "/somewhere"),
                         tuple(history.env[key] for key in ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0",
                                                            "GIT_CONFIG_VALUE_0", "GIT_CONFIG_KEY_1",
                                                            "GIT_CONFIG_VALUE_1")))
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR"):
            self.assertNotIn(key, history.env)
        self.assertEqual("kept", history.env["DCH_INV_TRUST_NOTE"])

    def test_the_trust_reaches_the_history_git_calls(self):
        module = landing_inventory()
        with tempfile.TemporaryDirectory(prefix="dch-inv-trust-") as scratch:
            root = Path(scratch) / "tree"
            (root / "Plans").mkdir(parents=True)
            (root / "Plans" / "note.json").write_text("{}\n")
            subprocess.run(["git", "init", "--quiet", str(root)], check=True, capture_output=True)
            bindir = Path(scratch) / "bin"
            bindir.mkdir()
            wrapper = bindir / "git"
            wrapper.write_text("#!/bin/sh\n"
                               'if [ "$GIT_CONFIG_KEY_0" != "safe.directory" ] || [ -z "$GIT_CONFIG_VALUE_0" ]; then\n'
                               '  printf "fatal: detected dubious ownership in repository at \'%s\'\\n" "$PWD" >&2\n'
                               "  exit 128\n"
                               "fi\n"
                               'exec ' + str(shutil.which("git")) + ' "$@"\n')
            wrapper.chmod(0o755)
            base = {"PATH": str(bindir) + os.pathsep + os.environ.get("PATH", "")}
            trust = dict(base, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="safe.directory", GIT_CONFIG_VALUE_0="*")
            with mock.patch.dict(os.environ, trust):
                self.assertTrue(module.SnapshotHistory(root)._in_repository())
            untrusted = {key: value for key, value in os.environ.items() if not key.startswith("GIT_CONFIG_")}
            with mock.patch.dict(os.environ, dict(untrusted, **base), clear=True):
                self.assertFalse(module.SnapshotHistory(root)._in_repository())


class TempRoot(unittest.TestCase):
    def test_the_setting_chooses_the_root(self):
        with tempfile.TemporaryDirectory(prefix="dch-inv-setting-") as scratch:
            chosen = Path(scratch) / "trees"
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: str(chosen)}):
                root = temp_root(needed=1)
                made = Path(tempfile.mkdtemp(prefix="dch-inv-probe-", dir=root))
                self.addCleanup(shutil.rmtree, made, ignore_errors=True)
            self.assertEqual(chosen, root)
            self.assertEqual(chosen, made.parent)

    def test_the_default_root_is_the_local_disk_folder(self):
        env = {key: value for key, value in os.environ.items() if key != TEMP_ROOT_ENV}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(TEMP_ROOT_DEFAULT, temp_root(needed=1))
        self.assertEqual(Path.home() / ".cache" / "pm-worknode-temp", TEMP_ROOT_DEFAULT)

    def test_a_root_without_the_space_refuses_with_a_message(self):
        with tempfile.TemporaryDirectory(prefix="dch-inv-quota-") as scratch:
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: scratch}), \
                    mock.patch("shutil.disk_usage", return_value=SimpleNamespace(total=4, used=3, free=1024)):
                with self.assertRaises(RuntimeError) as caught:
                    temp_root(needed=10 * 1024 ** 3)
        self.assertIn(TEMP_ROOT_ENV, str(caught.exception))
        self.assertIn("1024", str(caught.exception))


class SuiteGitTrust(unittest.TestCase):
    def test_the_suite_sets_the_trust_its_git_calls_need(self):
        self.assertEqual(("1", "safe.directory", str(REPO)), tuple(os.environ.get(key) for key in TRUST_KEYS))
