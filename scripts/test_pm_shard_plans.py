import ast
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent
END = "## End of the decisions\n\nNew decisions go in before this heading.\n"
UNENDED = "last_decision_entry_without_following_heading"
ENTRY = "### DL-7: Keep the entry closed\n\n```yaml\nplan_unit_id: DL-7\n```\n"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    with mock.patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
        spec.loader.exec_module(module)
    return module


def last_error(module, log):
    unended = module.unended_decision_entry(log.splitlines())
    return unended and (unended["error"], unended["entry"])


def stretch(log, number):
    start = log.index(f"### {number}:")
    following = re.search(r"(?m)^#{1,3} ", log[log.index("\n", start) :])
    return log[start : log.index("\n", start) + following.start()] if following else log[start:]


def decision_write_statements(name, function):
    tree = ast.parse((SCRIPTS / f"{name}.py").read_text(encoding="utf-8"))
    owner = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == function)
    writes = re.compile(r"write_decision\(|write_text\((w\.)?DECISION_LOG, |\(ROOT / DL\)\.write_text\(")
    for block in (value for node in ast.walk(owner) for _, value in ast.iter_fields(node) if isinstance(value, list)):
        for index, statement in enumerate(block):
            if isinstance(statement, ast.Expr) and writes.search(ast.unparse(statement)):
                steps = [statement]
                for earlier in reversed(block[:index]):
                    builds_entry = ast.unparse(earlier).startswith("entry = ")
                    if not builds_entry and not re.search(r"\b(old_)?log\b", ast.unparse(earlier)):
                        break
                    if not builds_entry:
                        steps.insert(0, earlier)
                return compile(ast.Module(steps, []), f"{name}:{function}", "exec")
    raise AssertionError(f"{name}.{function} writes no decision")


class DecisionEntryEndTests(unittest.TestCase):
    def check_document(self, text):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            module = load_script("pm-shard-plans")
            module.ROOT = root
            (root / "Plans").mkdir()
            (root / "Plans/Log.md").write_text(text, encoding="utf-8")
            shard_index = "Plans/_shards/log/00-index.md"
            (root / "Plans/00-plans-index.md").write_text(
                f"| `Log.md` | [`{shard_index}`]({shard_index}) |\n", encoding="utf-8")
            config = root / "Plans/sharding_config.json"
            config.write_text(json.dumps({"sources": ["Plans/Log.md"]}), encoding="utf-8")
            self.assertEqual(module.generate(config, None)["failures"], [])
            return module.check(config, None)

    def test_last_entry_at_the_end_of_the_document_is_refused(self):
        report = self.check_document("# Log\n\n## Entries\n\n" + ENTRY)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["failures"], [
            {"source": "Plans/Log.md", "path": "Plans/Log.md", "error": UNENDED, "line": 5, "entry": "DL-7"}])

    def test_entry_behind_the_closing_heading_is_refused(self):
        report = self.check_document(
            "# Log\n\n" + ENTRY + "\n## End of the decisions\n\n" + ENTRY.replace("DL-7", "DL-8"))
        self.assertEqual([(row["error"], row["entry"]) for row in report["failures"]], [(UNENDED, "DL-8")])

    def test_heading_inside_a_code_block_does_not_end_the_entry(self):
        report = self.check_document("# Log\n\n" + ENTRY + "\n```text\n## End of the decisions\n```\n")
        self.assertEqual([row["error"] for row in report["failures"]], [UNENDED])

    def test_deeper_heading_does_not_end_the_entry(self):
        report = self.check_document("# Log\n\n" + ENTRY + "\n#### Detail\n")
        self.assertEqual([row["error"] for row in report["failures"]], [UNENDED])

    def test_last_entry_followed_by_a_heading_passes(self):
        report = self.check_document("# Log\n\n" + ENTRY + "\n## End of the decisions\n")
        self.assertEqual(report["status"], "pass", report["failures"])

    def test_document_without_decision_entries_passes(self):
        report = self.check_document("# Log\n\n## Entries\n\nNo decision yet.\n")
        self.assertEqual(report["status"], "pass", report["failures"])


class InsertDecisionTests(unittest.TestCase):
    log = "# Log\n\n" + ENTRY + "\n" + END
    entry = ENTRY.replace("DL-7", "DL-8")

    def setUp(self):
        self.layout = load_script("pm-shard-plans")

    def test_entry_lands_in_front_of_the_closing_heading(self):
        extended = self.layout.insert_decision(self.log, self.entry)
        self.assertEqual(extended, "# Log\n\n" + ENTRY + "\n" + self.entry + "\n" + END)
        self.assertEqual(stretch(extended, "DL-7"), stretch(self.log, "DL-7"))
        self.assertIsNone(last_error(self.layout, extended))

    def test_a_later_entry_leaves_the_inserted_stretch_unchanged(self):
        first = self.layout.insert_decision(self.log, self.entry)
        second = self.layout.insert_decision(first, ENTRY.replace("DL-7", "DL-9"))
        self.assertEqual(stretch(second, "DL-8"), stretch(first, "DL-8"))

    def test_unusable_logs_and_entries_are_refused(self):
        cases = {
            "no closing heading": ("# Log\n\n" + ENTRY + "\n", self.entry),
            "two closing headings": (self.log + "\n" + END, self.entry),
            "no empty line before the heading": ("# Log\n\n" + ENTRY + END, self.entry),
            "an entry behind the heading": (self.log + "\n" + ENTRY.replace("DL-7", "DL-6"), self.entry),
            "a heading only inside a code block": ("# Log\n\n" + ENTRY + "\n```text\n\n" + END + "```\n", self.entry),
            "an entry without its heading": (self.log, "```yaml\nplan_unit_id: DL-8\n```\n"),
        }
        for name, (log, entry) in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                self.layout.insert_decision(log, entry)


class DecisionWriterTests(unittest.TestCase):
    log = "# Log\n\n" + ENTRY + "\n" + END + "\n"
    writers = {
        "pm-ea-admission-writer": "apply_family",
        "pm-ea-registered-revision-writer": "main",
        "pm-ea-postfix-correct": "apply_one",
    }

    def write_decision_with(self, name, log):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "Plans").mkdir()
            (root / "scripts").symlink_to(SCRIPTS)
            path = root / "Plans/Decision_Log.md"
            path.write_text(log, encoding="utf-8")
            module = load_script(name)
            admission = {"pm-ea-admission-writer": lambda: module, "pm-ea-registered-revision-writer": lambda: module.w,
                         "pm-ea-postfix-correct": lambda: module.writer()}[name]()
            entry = "### DL-8: Written by the tool\n\n```yaml\nplan_unit_id: DL-8\n```\n\n"
            names = {**vars(module), "ROOT": root, "dl": "DL-8", "number": "DL-8", "entry": entry, "fam": None, "ctx": None,
                     "decision_entry": lambda *_: entry, "read": lambda ref: (root / ref).read_text(encoding="utf-8")}
            with mock.patch.object(admission, "REPO", root), mock.patch.object(admission, "PLANS", root / "Plans"):
                if name == "pm-ea-admission-writer":
                    names.update(read_raw=admission.read_raw, write_text=admission.write_text)
                exec(decision_write_statements(name, self.writers[name]), names)
            return path.read_text(encoding="utf-8")

    def test_each_writer_puts_its_decision_in_front_of_the_closing_heading(self):
        layout = load_script("pm-shard-plans")
        for name in self.writers:
            with self.subTest(name):
                written = self.write_decision_with(name, self.log)
                self.assertIsNone(last_error(layout, written))
                self.assertLess(written.index("### DL-8:"), written.index("## End of the decisions"))
                self.assertEqual(stretch(written, "DL-7"), stretch(self.log, "DL-7"))

    def test_each_writer_refuses_a_log_without_one_closing_heading(self):
        for name in self.writers:
            for log in ("# Log\n\n" + ENTRY + "\n", self.log + END + "\n"):
                with self.subTest(name, closing_headings=log.count("## End")), self.assertRaises(ValueError):
                    self.write_decision_with(name, log)


if __name__ == "__main__":
    unittest.main()
