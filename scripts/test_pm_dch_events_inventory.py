import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
FAMILY = "bundle.selection_forward_blocked"
REGISTERED = "registered checkpoint exactly equals selected schema"
INVENTORY_NAME = "event_datetime_inventory.json"


def _check_names(output):
    try:
        return json.loads(output)["failures"]
    except Exception:
        return []


class DchInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = Path(tempfile.mkdtemp(prefix="dch-inv-"))
        cls.addClassCleanup(shutil.rmtree, cls.scratch, ignore_errors=True)
        cls.base = cls._checkout("base")
        cls.fresh = cls._checkout("fresh")

    @classmethod
    def _checkout(cls, name):
        dest = cls.scratch / name
        subprocess.run(["git", "-c", "safe.directory=" + str(REPO), "-C", str(REPO),
                        "worktree", "add", "--detach", str(dest), "origin/main"],
                       check=True, capture_output=True, text=True, timeout=600)
        cls.addClassCleanup(subprocess.run, ["git", "-c", "safe.directory=" + str(REPO), "-C", str(REPO),
                                             "worktree", "remove", "--force", str(dest)],
                            capture_output=True, timeout=300)
        shutil.copy2(SCRIPTS / "pm_dch_events.py", dest / "scripts" / "pm_dch_events.py")
        return dest

    def _run(self, root, script=None):
        env = dict(os.environ)
        env["TMPDIR"] = str(self.scratch)
        proc = subprocess.run([sys.executable, "-B", str(script or root / "scripts" / "pm_dch_events.py"),
                               "--family", FAMILY],
                              cwd=root, capture_output=True, text=True, timeout=900, env=env)
        return proc.returncode, proc.stdout, proc.stderr

    def _mutate_inventory(self, root, mutate):
        path = root / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        inv = json.loads(saved)
        mutate(inv)
        path.write_text(json.dumps(inv))
        self.addCleanup(path.write_bytes, saved)

    def test_stale_inventory_runs_registered_check(self):
        code, out, err = self._run(self.base)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any("date-time inventory" in f and "inventory_node_changed" in f for f in failures), failures)
        self.assertFalse(any(REGISTERED in f for f in failures), failures)

    def test_inventory_malformed_json(self):
        path = self.base / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.write_text("{not json")
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self.base)
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)

    def test_inventory_missing_file(self):
        path = self.base / "Plans" / INVENTORY_NAME
        saved = path.read_bytes()
        path.unlink()
        self.addCleanup(path.write_bytes, saved)
        code, out, err = self._run(self.base)
        self.assertEqual(code, 1, err)
        self.assertTrue(any("date-time inventory" in f for f in _check_names(out)), out)

    def test_inventory_changed_node_digest(self):
        def mutate(inv):
            inv["nodes"][0]["node_sha256"] = "0" * 64
        self._mutate_inventory(self.base, mutate)
        code, out, err = self._run(self.base)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any("date-time inventory" in f and "inventory_node_changed" in f for f in failures), failures)

    def test_inventory_changed_resource_digest_only(self):
        def mutate(inv):
            inv["nodes"][0]["resource_sha256"] = "0" * 64
        self._mutate_inventory(self.base, mutate)
        code, out, err = self._run(self.base)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any("date-time inventory" in f and "inventory_node_changed" in f for f in failures), failures)

    def test_fresh_inventory_passing_tree(self):
        code, out, err = self._run(self.fresh)
        failures = _check_names(out)
        self.assertEqual(code, 0, (err[-3000:], failures))
        self.assertFalse(any(REGISTERED in f for f in failures), failures)

    def test_fresh_inventory_planted_registered_break(self):
        registry = self.fresh / "Plans" / "storage_value_registry.json"
        saved = registry.read_bytes()
        data = json.loads(saved)
        fam = next(f for f in data["families"] if f["value_schema_id"] == "pm.storage_value.dch_bundle_selection_forward_blocked_checkpoint.v1")
        registry.write_text(json.dumps(data))
        self.addCleanup(registry.write_bytes, saved)
        code, out, err = self._run(self.fresh)
        self.assertEqual(code, 1, err)
        failures = _check_names(out)
        self.assertTrue(any(REGISTERED in f for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
