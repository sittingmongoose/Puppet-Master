import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("pm-shard-plans.py")
UNENDED = "last_decision_entry_without_following_heading"
ENTRY = "### DL-7: Keep the entry closed\n\n```yaml\nplan_unit_id: DL-7\n```\n"


def load_shard_plans():
    spec = importlib.util.spec_from_file_location("pm_shard_plans", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DecisionEntryEndTests(unittest.TestCase):
    def check_document(self, text):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            module = load_shard_plans()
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


if __name__ == "__main__":
    unittest.main()
