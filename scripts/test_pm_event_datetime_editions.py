import unittest

import pm_event_datetime_inventory as inventory
import pm_event_datetime_selfcheck as checks


class ExternalPreparedEvents(unittest.TestCase):
    families = (
        "s2/approval_chat_tool_requested",
        "s2/approval_chat_tool_resolved",
        "w3h/goal_continuation_evaluated",
    )

    def setUp(self):
        self.context = checks.Context()
        self.addCleanup(self.context.close)
        self.sources = {
            f"Plans/event_payloads/{family}{version}.schema.json"
            for family in self.families for version in ("", ".v2")
        }
        self.rows = [row for row in self.context.inventory()["nodes"] if row["path"] in self.sources]

    def gate(self, rows):
        files = [(path, (self.context.root / path).read_bytes()) for path in self.sources]
        return inventory.check_inventory(checks._gate_root(self.context, rows, files))

    def test_both_editions_classify_each_storage_timestamp(self):
        result = self.gate(self.rows)
        self.assertEqual(result["failures"], [])
        self.assertEqual(result["storage_nodes"], len(self.sources))
        for row in self.rows:
            with self.subTest(path=row["path"]):
                self.assertEqual(row["classification"], "EventRecord")
                self.assertEqual(row["profile"], "storage_utc_z")
                self.assertEqual(row["fields"], ["observed_at_utc", "persisted_at_utc"])
                self.assertTrue(checks._node_check(inventory.node_key(row))(self.context))

    def test_each_storage_field_is_required_by_its_source(self):
        for row in self.rows:
            for field in ("observed_at_utc", "persisted_at_utc"):
                with self.subTest(path=row["path"], field=field):
                    changed = dict(row, fields=[name for name in row["fields"] if name != field])
                    errors = inventory.validate_inventory(checks._inventory(self.context, [changed]))
                    self.assertEqual(errors, [{
                        "error": "inventory_node_changed",
                        "node": list(inventory.node_key(row)),
                        "field": "fields",
                    }])

    def test_each_omitted_edition_leaves_one_unclassified_envelope(self):
        for family in self.families:
            path = f"Plans/event_payloads/{family}.v2.schema.json"
            with self.subTest(path=path):
                result = self.gate([row for row in self.rows if row["path"] != path])
                self.assertEqual(result["scan_failures"], 0)
                self.assertEqual(result["inventory_failures"], 1)
                failure, = result["failures"]
                self.assertEqual(failure["error"], "unclassified_schema_node")
                self.assertEqual(inventory.node_key(failure["node"]), (path, "json", "/$defs/external_prepared_event"))


if __name__ == "__main__":
    unittest.main()
