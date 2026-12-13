import copy
import importlib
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
PIN = "9f741f9de39447a11b2cc2a13ea3fef5a4dde463"
FAMILY = "bundle.selection_forward_blocked"
INVENTORY = "event_datetime_inventory.json"
EXCLUSIONS = "pm_event_datetime_exclusions.json"
TEMP_ROOT_ENV = "PM_KIT_TEMP_ROOT"
TEMP_ROOT_DEFAULT = Path.home() / ".cache" / "pm-worknode-temp"
TEMP_TREES_BYTES = 6 * 1024 ** 3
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
        raise RuntimeError("%s has %d bytes free but these classes build about %d bytes of trees; set %s to a "
                           "folder on local disk" % (root, free, needed, TEMP_ROOT_ENV))
    return root


class DchCheckpointPhysicalFirstTests(unittest.TestCase):
    pinned_ref = PIN

    @classmethod
    def setUpClass(cls):
        cls.scratch = Path(tempfile.mkdtemp(prefix="dch-physical-", dir=temp_root()))
        cls.addClassCleanup(shutil.rmtree, cls.scratch, ignore_errors=True)
        cls.saved_modules, cls.saved_paths = dict(sys.modules), list(sys.path)
        cls.addClassCleanup(cls._restore_modules)
        cls.root = cls._checkout()
        cls.events = cls._events()

    @classmethod
    def _restore_modules(cls):
        for name in [key for key in sys.modules if key not in cls.saved_modules]:
            del sys.modules[name]
        sys.modules.update(cls.saved_modules)
        sys.path[:] = cls.saved_paths

    @classmethod
    def _reload_scratch(cls):
        scripts = str(cls.root / "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        for name in ("pm_event_datetime_inventory", "pm_dch_events"):
            sys.modules.pop(name, None)
        return importlib.import_module("pm_dch_events")

    @classmethod
    def _checkout(cls, name="tree", repo=None, ref=None):
        repo = REPO if repo is None else Path(repo)
        ref = pinned_commit(cls.pinned_ref if ref is None else ref)
        dest = cls.scratch / name
        argv = ["git", "-c", "safe.directory=" + str(repo), "-c", "checkout.workers=" + str(CHECKOUT_WORKERS),
                "-C", str(repo), "worktree", "add", "--detach", str(dest), ref]
        cls.git_argv = argv
        cls.git_argvs = getattr(cls, "git_argvs", {})
        cls.git_argvs[name] = argv
        subprocess.run(argv, check=True, capture_output=True, text=True, timeout=600)
        cls.addClassCleanup(subprocess.run, ["git", "-c", "safe.directory=" + str(repo), "-C", str(repo),
                                             "worktree", "remove", "--force", str(dest)],
                            capture_output=True, timeout=300)
        (dest / "scripts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / "scripts" / "pm_dch_events.py", dest / "scripts" / "pm_dch_events.py")
        return dest

    @classmethod
    def _events(cls):
        scripts = str(cls.root / "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        for name in ("pm_event_datetime_inventory", "pm_dch_events"):
            sys.modules.pop(name, None)
        inventory = importlib.import_module("pm_event_datetime_inventory")
        path = cls.root / "Plans" / INVENTORY
        projected = inventory.source_inventory_projection(json.loads(path.read_text()), cls.root)
        path.write_text(json.dumps(projected, indent=2) + "\n")
        exclusions_path = cls.root / "scripts" / EXCLUSIONS
        exclusions = json.loads(exclusions_path.read_text())
        for row in exclusions:
            if row.get("path") == "Plans/" + INVENTORY and row.get("origin") == "json":
                row["sha256"] = inventory.derived_inventory_pin(projected, cls.root)
        exclusions_path.write_text(json.dumps(exclusions, indent=2) + "\n")
        errors = inventory.validate_inventory(json.loads(path.read_text()), cls.root)
        assert errors == [], errors
        return importlib.import_module("pm_dch_events")

    def _fixture(self):
        contracts = json.loads((self.root / "Plans" / "dch_event_contracts.json").read_text())["rows"]
        row = next(r for r in contracts if r["event_type"] == FAMILY)
        cases = json.loads((self.root / "Plans" / "dch_checkpoint_fixtures.json").read_text())
        case = next(c for c in cases if c["event_type"] == FAMILY)
        return row, case

    def _physical(self, authorized):
        events, (row, case) = self.events, self._fixture()
        value = copy.deepcopy(case["valid"])
        value["state"] = "bogus"
        parts = events.payload_reference(value).split(":")
        ref = {"payload_ref": "payload:v1:" + parts[2] + ":" + parts[3] + ":application/msgpack"}
        pack = {"key": "payload:v1:" + parts[2], "byte_size": int(parts[3]), "media_type": "application/msgpack",
                "storage_instance_id": case["source"]["storage_instance_id"], "domain_key": case["key"],
                "scope_partition": value["scope_partition"], "event_type": FAMILY, "body": value,
                "authorized": authorized, "hold_access_allowed": True, "bytes_durable": True,
                "index_durable": True, "readback_verified": True, "deleted": False}
        source = {**case["source"], "checkpoint_storage": {"pointer": ref, "pack": pack}}
        return value, source, row, case["key"]

    def _phases(self, value, source, row, key):
        events = self.events
        events.RECORDER = []
        self.addCleanup(setattr, events, "RECORDER", None)
        with self.assertRaises(events.TableRefusal) as caught:
            events._checkpoint_joins(value, source, row, key)
        return caught.exception, [phase for phase, _, _ in events.RECORDER]

    def test_unauthorized_pack_stops_before_any_logical_join(self):
        refusal, phases = self._phases(*self._physical(authorized=False))
        self.assertEqual((refusal.phase, refusal.row), ("cs_pack_b", "CS16_pack_authorized"))
        self.assertEqual(phases[-1], "cs_pack_b")
        self.assertEqual([phase for phase in phases if phase.startswith("cp_")], [])

    def test_authorized_pack_reaches_the_logical_schema_refusal(self):
        refusal, phases = self._phases(*self._physical(authorized=True))
        self.assertEqual((refusal.phase, refusal.row), ("cp_schema", "CP01_checkpoint_schema"))
        self.assertLess(phases.index("cs_pack_b"), phases.index("cp_schema"))

    def test_valid_checkpoint_still_joins(self):
        row, case = self._fixture()
        self.assertTrue(self.events.checkpoint_joins(case["valid"], case["source"], row, case["key"]))

    def test_the_tree_is_under_the_configured_temp_root(self):
        self.assertTrue(Path(self.scratch).is_dir())
        self.assertEqual(temp_root(), Path(self.scratch).parent)

    def test_the_class_hands_the_landing_modules_back(self):
        root = self.root.resolve()
        self.assertIs(self.events, sys.modules.get("pm_dch_events"))
        self.assertIn(str(self.root / "scripts"), sys.path)
        type(self)._restore_modules()
        leaked = sorted(name for name, module in sys.modules.items()
                        if (getattr(module, "__file__", None) or "") and
                        Path(module.__file__).resolve().is_relative_to(root))
        self.assertEqual([], leaked)
        self.assertEqual([], [entry for entry in sys.path
                              if entry and Path(entry).resolve().is_relative_to(root)])
        type(self).events = type(self)._reload_scratch()
        self.assertIs(type(self).events, sys.modules.get("pm_dch_events"))
        self.assertTrue(Path(type(self).events.__file__).resolve().is_relative_to(root))

    @staticmethod
    def _git(root, *args):
        return subprocess.run(["git", "-c", "safe.directory=" + str(root), "-C", str(root)] + list(args),
                              check=True, capture_output=True, text=True, timeout=300).stdout.strip()

    def test_tree_is_the_pinned_commit(self):
        self.assertEqual(PIN, self._git(self.root, "rev-parse", "HEAD"))
        self.assertIn(PIN, self.git_argvs["tree"])
        self.assertNotIn("origin/main", self.git_argvs["tree"])

    def test_the_default_ref_is_a_commit_not_a_branch(self):
        self.assertRegex(type(self).pinned_ref, r"\A[0-9a-f]{40}\Z")
        self.assertEqual(PIN, type(self).pinned_ref)

    def test_a_moving_ref_is_refused_not_built(self):
        for ref in ("origin/main", "main", "HEAD", "HEAD~1", "@", ""):
            with self.assertRaises(ValueError, msg=ref):
                self._checkout("moving", ref=ref)
            self.assertNotIn("moving", self.git_argvs, ref)
        self.assertFalse((self.scratch / "moving").exists())

    def test_the_checkout_asks_for_parallel_workers(self):
        self.assertIn("checkout.workers=" + str(CHECKOUT_WORKERS), self.git_argvs["tree"])
        self.assertEqual(CHECKOUT_WORKERS, min(16, os.cpu_count() or 1))
        self.assertLessEqual(CHECKOUT_WORKERS, 16)
        self.assertLessEqual(CHECKOUT_WORKERS, os.cpu_count() or 1)

    def test_a_second_tree_is_the_whole_pin_on_its_own_files(self):
        tree = self._checkout("second")
        self.assertIn("checkout.workers=" + str(CHECKOUT_WORKERS), self.git_argvs["second"])
        self.assertEqual(PIN, self._git(tree, "rev-parse", "HEAD"))
        self.assertNotEqual(self._git(self.root, "rev-parse", "--git-dir"),
                            self._git(tree, "rev-parse", "--git-dir"))
        self.assertEqual(len(self._git(self.root, "ls-files").splitlines()),
                         len(self._git(tree, "ls-files").splitlines()))
        dirty = [line for line in self._git(tree, "status", "--porcelain").splitlines()
                 if not line.endswith("scripts/pm_dch_events.py")]
        self.assertEqual([], dirty)
        rel = Path("scripts") / "pm_dch_events.py"
        self.assertNotEqual((self.root / rel).stat().st_ino, (tree / rel).stat().st_ino)

    def test_a_moved_main_does_not_change_the_built_tree(self):
        fake = Path(self.scratch) / "moving-main"
        (fake / "scripts").mkdir(parents=True)
        (fake / "scripts" / "note.txt").write_text("one\n")
        identity = ["-c", "user.email=pm@example.invalid", "-c", "user.name=pm"]
        self._git(fake, "init", "--quiet")
        self._git(fake, *identity, "add", "--all")
        self._git(fake, *identity, "commit", "--quiet", "-m", "one")
        first = self._git(fake, "rev-parse", "HEAD")
        (fake / "scripts" / "note.txt").write_text("two\n")
        self._git(fake, *identity, "add", "--all")
        self._git(fake, *identity, "commit", "--quiet", "-m", "two")
        moved = self._git(fake, "rev-parse", "HEAD")
        self._git(fake, "update-ref", "refs/remotes/origin/main", moved)
        with mock.patch.object(type(self), "pinned_ref", first):
            built = self._checkout("moved-main-tree", repo=fake)
        self.assertEqual(first, self.git_argvs["moved-main-tree"][-1])
        self.assertNotIn("origin/main", self.git_argvs["moved-main-tree"])
        self.assertEqual((first, moved), (self._git(built, "rev-parse", "HEAD"),
                                          self._git(fake, "rev-parse", "origin/main")))


LANDER_ORDER = ("test_pm_dch_case_expectations.CaseExpectations",
                "test_pm_dch_checkpoint_physical_first.DchCheckpointPhysicalFirstTests."
                "test_authorized_pack_reaches_the_logical_schema_refusal",
                "test_pm_dch_git_refusal")


class SharedProcessCheckout(unittest.TestCase):
    def _scratch(self):
        scratch = Path(tempfile.mkdtemp(prefix="dch-physical-shared-", dir=temp_root()))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        return scratch

    def test_the_shared_scratch_is_under_the_configured_temp_root(self):
        self.assertEqual(temp_root(), self._scratch().parent)

    def test_the_lander_order_passes_in_one_process(self):
        scratch = self._scratch()
        env = dict(os.environ)
        env.update({"TMPDIR": str(scratch), "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory",
                    "GIT_CONFIG_VALUE_0": "*"})
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", *LANDER_ORDER],
                              cwd=str(REPO / "scripts"), capture_output=True, text=True, timeout=7200, env=env)
        self.assertEqual(0, proc.returncode, proc.stderr[-6000:])


class TempRoot(unittest.TestCase):
    def test_the_setting_chooses_the_root(self):
        with tempfile.TemporaryDirectory(prefix="dch-physical-setting-") as scratch:
            chosen = Path(scratch) / "trees"
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: str(chosen)}):
                root = temp_root(needed=1)
                made = Path(tempfile.mkdtemp(prefix="dch-physical-probe-", dir=root))
                self.addCleanup(shutil.rmtree, made, ignore_errors=True)
            self.assertEqual(chosen, root)
            self.assertEqual(chosen, made.parent)

    def test_the_default_root_is_the_local_disk_folder(self):
        env = {key: value for key, value in os.environ.items() if key != TEMP_ROOT_ENV}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(TEMP_ROOT_DEFAULT, temp_root(needed=1))
        self.assertEqual(Path.home() / ".cache" / "pm-worknode-temp", TEMP_ROOT_DEFAULT)

    def test_a_root_without_the_space_refuses_with_a_message(self):
        with tempfile.TemporaryDirectory(prefix="dch-physical-quota-") as scratch:
            with mock.patch.dict(os.environ, {TEMP_ROOT_ENV: scratch}), \
                    mock.patch("shutil.disk_usage", return_value=SimpleNamespace(total=4, used=3, free=1024)):
                with self.assertRaises(RuntimeError) as caught:
                    temp_root(needed=10 * 1024 ** 3)
        self.assertIn(TEMP_ROOT_ENV, str(caught.exception))
        self.assertIn("1024", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
