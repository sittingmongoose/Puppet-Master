"""The action census must inspect owner lists, never retired concept controllers."""

from __future__ import annotations

import importlib.util
import argparse
import copy
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validator = load_module("touch_closure", ROOT / "scripts/pm-touch-closure-verify.py")


class OwnerActionSourceTests(unittest.TestCase):
    def test_current_tour_inventory_preserves_domain_owners_and_open_status(self) -> None:
        expected, failures = validator.expected_inventory()
        self.assertFalse([item for item in failures if "Guided Tour" in item], failures)
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text(encoding="utf-8"))
        rows = {row[3]: row for row in registry["rows"]}
        profiles = {profile["profile_id"]: profile for profile in registry["profiles"]}
        targets = {
            "ui.guided_tour.show_me": ("TCP-TOUR", "ui_action", "Plans/Planning_Wizard.md"),
            "cmd.persona.select": ("TCP-FB-367", "command", "Plans/Personas.md"),
            "cmd.chat.send": ("TCP-FB-244", "command", "Plans/assistant-chat-design.md"),
            "cmd.chat.eli5.set": ("TCP-FB-106", "command", "Plans/assistant-chat-design.md"),
        }
        for action, (profile, kind, owner) in targets.items():
            with self.subTest(action=action):
                self.assertEqual(expected[action], (profile, kind, "partial"))
                self.assertEqual(rows[action][1:5], [profile, kind, action, "partial"])
                self.assertEqual(profiles[profile]["owner_plan"], owner)
                self.assertEqual(profiles[profile]["handler_status"], "specified")
                self.assertEqual(profiles[profile]["wiring_status"], "concept_simulated" if kind == 'ui_action' else 'specified')

    def test_extra_tour_action_cannot_expand_the_closed_inventory(self) -> None:
        actual = validator.schema_enum_actions

        def changed(path, pointer):
            result = actual(path, pointer)
            return result | {"ui.guided_tour.private_send"} if "guided_tour" in path else result

        with mock.patch.object(validator, "schema_enum_actions", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "eleven-action inventory drift"):
                validator.expected_inventory()

    def test_missing_reused_domain_catalog_command_fails_closed(self) -> None:
        actual = validator.read

        def changed(path):
            value = actual(path)
            return value.replace("cmd.chat.eli5.set", "retired.eli5") if path == "Plans/UI_Command_Catalog.md" else value

        with mock.patch.object(validator, "read", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "domain routes absent from canonical catalog"):
                validator.expected_inventory()

    def changed_sources(self, mutate):
        actual = validator.load_json
        document = copy.deepcopy(actual(validator.ACTION_SOURCES_PATH))
        mutate(document)

        def changed(path):
            return document if path == validator.ACTION_SOURCES_PATH else actual(path)

        return mock.patch.object(validator, "load_json", side_effect=changed)

    def test_inventory_reads_no_concept_source(self) -> None:
        actual_read = validator.read
        actual_load = validator.load_json

        def read(path):
            self.assertNotIn("Concepts/", path)
            return actual_read(path)

        def load(path):
            self.assertNotIn("Concepts/", str(path))
            return actual_load(path)

        with mock.patch.object(validator, "read", side_effect=read), \
                mock.patch.object(validator, "load_json", side_effect=load):
            expected, failures = validator.expected_inventory()
        self.assertEqual(failures, [])
        # TS-Q6: the minted cmd.backup.history.complete route adds one more expected entry.
        self.assertEqual(len(expected), 902)
        self.assertNotIn("ui.guided_tour.keep_layout", expected)
        self.assertNotIn("ui.guided_tour.restore_layout", expected)

    def test_source_groups_and_owner_references_fail_closed(self) -> None:
        invalid = [
            lambda d: d.update(version=True),
            lambda d: d.update(version=2),
            lambda d: d.update(owner_doc="Plans/Commands_System.md"),
            lambda d: d.update(scope=""),
            lambda d: d.update(extra=[]),
            lambda d: d["sources"].update(extra={}),
            lambda d: d["sources"].pop("home_layout"),
            lambda d: d["sources"]["home_layout"].update(extra=[]),
            lambda d: d["sources"]["home_layout"].update(actions=[]),
            lambda d: d["sources"]["home_layout"]["actions"].append("cmd.workspace_layout.reset"),
            lambda d: d["sources"]["home_layout"]["actions"].append("ambient prose"),
            lambda d: d["sources"]["home_layout"].update(owner_refs=[]),
            lambda d: d["sources"]["home_layout"].update(owner_refs=[None]),
            lambda d: d["sources"]["home_layout"].update(owner_refs=["Concepts/PMConcept7.html#layout"]),
            lambda d: d["sources"]["home_layout"].update(owner_refs=["Plans/../Concepts/PMConcept7.html#layout"]),
            lambda d: d["sources"]["home_layout"].update(owner_refs=["Plans/UI_Command_Catalog.md#UCC-MISSING"]),
            lambda d: d["sources"]["home_layout"].update(owner_refs=["Plans/guided_tour_contracts.schema.json#/$defs/missing"]),
        ]
        for mutate in invalid:
            with self.subTest(mutation=invalid.index(mutate)), self.changed_sources(mutate):
                with self.assertRaisesRegex(ValueError, "Touch action sources"):
                    validator.plans_action_sources()

    def test_missing_or_extra_system_action_cannot_change_the_census(self) -> None:
        for mutate in (
            lambda d: d["sources"]["systems_local"]["actions"].remove("ui.named_plan.inspect"),
            lambda d: d["sources"]["systems_local"]["actions"].append("ui.named_plan.synthetic"),
        ):
            with self.changed_sources(mutate):
                with self.assertRaisesRegex(ValueError, "system local owner action inventory drift"):
                    validator.expected_inventory()

    def test_missing_tour_action_cannot_disappear_from_owner_schema_comparison(self) -> None:
        with self.changed_sources(lambda d: d["sources"]["guided_tour"]["actions"].remove("ui.guided_tour.show_me")):
            expected, failures = validator.expected_inventory()
        self.assertIn("ui.guided_tour.show_me", expected)
        self.assertTrue(any("Guided Tour owner/schema action inventory drift" in error for error in failures))

    def test_missing_reused_domain_owner_action_stays_a_failure(self) -> None:
        with self.changed_sources(lambda d: d["sources"]["guided_tour"]["actions"].remove("cmd.chat.send")):
            expected, failures = validator.expected_inventory()
        self.assertIn("cmd.chat.send", expected)
        self.assertTrue(any("reused domain routes missing from owner census" in error for error in failures))

    def test_optional_navigation_alias_cannot_replace_local_tour_focus(self) -> None:
        with self.changed_sources(lambda d: d["sources"]["guided_tour"]["actions"].append("cmd.nav.focus_route")):
            with self.assertRaisesRegex(ValueError, "must use typed local"):
                validator.expected_inventory()

    def test_required_home_layout_actions_cannot_disappear(self) -> None:
        with self.changed_sources(lambda d: d["sources"]["home_layout"]["actions"].remove("cmd.workspace_layout.reset")):
            with self.assertRaisesRegex(ValueError, "Home required layout commands missing from owner census"):
                validator.expected_inventory()


class WholeCommandAccountingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inspection = load_module("whole_command_inspection", ROOT / "scripts/pm-assistant-contract-check.py")

    def test_every_wiring_row_is_accounted_without_expanding_touch(self):
        rows = {
            "surface.one": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::alpha::one"},
            "surface.two": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::alpha::one"},
            "surface.three": {"ui_command_id": "cmd.beta.two", "handler_location": "handlers::beta::two"},
        }
        catalogue = '| `cmd.alpha.one` | one |\nLegacy `cmd.beta.two` is not a primary registration.\n'
        touch = [{"action_id": "cmd.alpha.one", "touch_id": "T-ONE"}]
        report = self.inspection.whole_wiring_inventory(ROOT, catalogue, rows, touch)
        self.assertEqual(report["command_count"], 2)
        self.assertEqual(report["wiring_row_count"], 3)
        self.assertEqual(report["commands_in_packet_touch"], 1)
        self.assertEqual(report["commands_without_packet_touch"], 1)
        self.assertEqual(report["rows_with_request_and_result_pointers"], 0)
        self.assertEqual(sum(len(c["wiring_rows"]) for c in report["commands"]), 3)
        self.assertEqual(report["commands"][1]["catalogue_occurrences"][0]["kind"], "prose_or_planunit")
        self.assertEqual(touch, [{"action_id": "cmd.alpha.one", "touch_id": "T-ONE"}])
        self.assertTrue(all(c["semantic_review_status"] == "not_run" and not c["native_runtime_proven"] for c in report["commands"]))

    def test_duplicate_handler_targets_and_missing_owner_are_real_gaps(self):
        rows = {
            "a": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::alpha::one"},
            "b": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::other::one",
                  "evidence_required": "Plans/nonexistent_synthetic_test_owner_20260910.md"},
        }
        report = self.inspection.whole_wiring_inventory(ROOT, '`cmd.alpha.one`', rows, [])
        self.assertEqual({e["code"] for e in report["errors"]}, {"whole_command_handler_conflict", "whole_wiring_missing_owner_reference"})

    def test_catalogue_alias_target_column_does_not_claim_primary_registration(self):
        rows = {"a": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::alpha::one"}}
        report = self.inspection.whole_wiring_inventory(ROOT, '| `cmd.old.one` | `cmd.alpha.one` | alias target |', rows, [])
        self.assertEqual(report["commands"][0]["catalogue_occurrences"], [{"line": 1, "kind": "other_table_column"}])
        self.assertEqual(report["errors"], [])

    def test_machine_pointer_is_checked_instead_of_trusting_named_prose(self):
        rows = {"a": {"ui_command_id": "cmd.alpha.one", "handler_location": "handlers::alpha::one",
                      "request_schema_ref": "Plans/shared_runtime_command_contracts.schema.json#/$defs/missing_synthetic_20260910"}}
        report = self.inspection.whole_wiring_inventory(ROOT, '`cmd.alpha.one`', rows, [])
        self.assertEqual(report["errors"][0]["code"], "whole_wiring_invalid_contract_reference")
        self.assertEqual(report["commands"][0]["wiring_rows"][0]["missing_machine_contract_fields"], ["result_schema_ref"])

    def test_exact_and_wildcard_exclusions_cannot_reappear_as_peer_rows(self):
        rows = {"a": {"ui_command_id": "cmd.legacy.one", "handler_location": "handlers::legacy::one"}}
        for excluded in (["cmd.legacy.one"], ["cmd.legacy.*"]):
            report = self.inspection.whole_wiring_inventory(ROOT, '`cmd.legacy.one`', rows, [], excluded)
            self.assertEqual(report["errors"][0]["code"], "whole_wiring_excluded_command_has_peer_row")
        self.assertFalse(self.inspection.wiring_command_excluded("cmd.legacy.one", ["cmd.legacy"]))

    def test_standard_gate_rejects_peer_alias_and_competing_revert_handler(self):
        gate = load_module("whole_wiring_standard_gate", ROOT / "scripts/pm-plans-verify.py")
        matrix_path = ROOT / "Plans/Wiring_Matrix.production.json"
        original_load = gate.load_json
        baseline = original_load(matrix_path)
        mutations = [("cmd.actions.pin", "excluded_command_has_peer_production_wiring"),
                     ("cmd.chat.add_file_reference", "excluded_command_has_peer_production_wiring"),
                     ("cmd.chat.revert", "command_has_no_sole_handler_identity")]
        for cid, expected_error in mutations:
            altered = copy.deepcopy(baseline)
            row = copy.deepcopy(altered["entries"]["catalog.chat_revert"])
            row.update(ui_element_id="synthetic.peer", ui_command_id=cid, handler_location="handlers::synthetic::peer")
            altered["entries"]["synthetic.peer"] = row
            def fixture_load(path):
                return altered if Path(path) == matrix_path else original_load(path)
            with self.subTest(command=cid), mock.patch.object(gate, "load_json", side_effect=fixture_load):
                result = gate.cmd_validate_wiring_matrix(argparse.Namespace())
            self.assertEqual(result["status"], "fail")
            self.assertTrue(any(item.get("error") == expected_error for item in result["failures"]))

    def test_live_wiring_has_resolved_owners_one_handler_and_no_excluded_peers(self):
        matrix = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())
        exclusions = json.loads((ROOT / "Plans/Wiring_Matrix.production.exclusions.json").read_text())
        report = self.inspection.whole_wiring_inventory(
            ROOT, (ROOT / "Plans/UI_Command_Catalog.md").read_text(), matrix["entries"], [], exclusions["excluded_tokens"])
        self.assertEqual(report["errors"], [])
        revert = next(c for c in report["commands"] if c["command_id"] == "cmd.chat.revert")
        self.assertEqual(revert["sole_declared_handlers"], ["handlers::chat::revert"])
        self.assertEqual(report["wiring_row_count"], sum(len(c["wiring_rows"]) for c in report["commands"]))


class DryGuardConsumerTests(unittest.TestCase):
    """Static Touch accounting only; these checks do not execute a native guard."""

    RETIRED = "cmd.settings.agent_rules.dry_method_default_guard.set"
    OWNER_KEY = "app.agent_rules.dry_method_default_guard"
    INTENDED_ACTIONS = ["cmd.settings.transaction.preview", "cmd.settings.transaction.apply"]

    def setUp(self):
        self.registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        self.settings = json.loads((ROOT / "Plans/settings_system_contract_fixtures.json").read_text())
        matrix = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())
        self.production_actions = {row["ui_command_id"] for row in matrix["entries"].values()}

    def check(self, registry=None, settings=None, production_actions=None):
        return validator.dry_guard_consumer_failures(
            self.registry if registry is None else registry,
            self.settings if settings is None else settings,
            self.production_actions if production_actions is None else production_actions)

    def retained_row(self, registry):
        return next(row for row in registry["rows"] if row[0] == "TOUCH-SETPROJ-003")

    def profile(self, registry):
        return next(profile for profile in registry["profiles"]
                    if profile["profile_id"] == "TCP-DRY-METHOD")

    def test_corrected_consumer_keeps_one_full_guard_obligation(self):
        self.assertEqual(self.check(), [])
        row = self.retained_row(self.registry)
        self.assertEqual(row[:5], ["TOUCH-SETPROJ-003", "TCP-DRY-METHOD",
                                  "presentation", "settings.manager.dry-method", "partial"])
        self.assertEqual(sum(r[3] == "settings.manager.dry-method" for r in self.registry["rows"]), 1)
        self.assertFalse(any(r[0] == "TOUCH-DRY-001" or r[3] == self.RETIRED
                             for r in self.registry["rows"]))
        profile = self.profile(self.registry)
        self.assertEqual((profile["owner_plan"], profile["plan_unit"]),
                         ("Plans/Settings_System.md", "SSYS-023"))
        self.assertEqual(profile["result_schema_ref"],
                         "Plans/settings_system_contracts.schema.json#/$defs/settings_named_visible_state_projection")
        self.assertEqual(profile["error_schema_ref"],
                         "Plans/settings_system_contracts.schema.json#/$defs/disabled_reason")
        for ref in ("Plans/Decision_Log.md#DL-041", "Plans/UI_Command_Catalog.md#UCC-104",
                    "Plans/Wiring_Matrix.md#WM-040", "Plans/Settings_System.md#SSYS-018",
                    "Plans/Settings_System.md#SSYS-023", "Plans/DRY_Rules.md#DR-040"):
            self.assertIn(ref, profile["requirement_refs"])
        self.assertEqual((profile["handler_status"], profile["wiring_status"]), ("absent", "absent"))
        self.assertEqual(profile["event_refs"], [])

    def test_generic_profile_or_synthetic_action_sequence_is_rejected(self):
        for field, value in ((1, "TCP-SET-NAMED-PROJECTION"),
                             (2, "command"), (3, "ui.settings.dry_guard.sequence"),
                             (4, "implemented")):
            registry = copy.deepcopy(self.registry)
            self.retained_row(registry)[field] = value
            with self.subTest(field=field, value=value):
                self.assertTrue(self.check(registry=registry))
        registry = copy.deepcopy(self.registry)
        duplicate = copy.deepcopy(self.retained_row(registry))
        duplicate[0] = "TOUCH-DRY-001"
        registry["rows"].append(duplicate)
        self.assertTrue(self.check(registry=registry))

    def test_premature_handler_wiring_or_event_claims_are_rejected(self):
        for field, value in (("handler_status", "specified"), ("handler_status", "implemented"),
                             ("wiring_status", "specified"), ("wiring_status", "verified"),
                             ("event_refs", ["settings.updated"])):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = value
            with self.subTest(field=field, value=value):
                self.assertTrue(self.check(registry=registry))

    def test_owner_and_schema_routes_cannot_be_replaced(self):
        for field, value in (("owner_plan", "Plans/UI_Command_Catalog.md"),
                             ("plan_unit", "UCC-104"),
                             ("result_schema_ref", "synthetic requested/effective success"),
                             ("error_schema_ref", "synthetic error")):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = value
            with self.subTest(field=field):
                self.assertTrue(self.check(registry=registry))
        for ref in ("Plans/Decision_Log.md#DL-041", "Plans/UI_Command_Catalog.md#UCC-104",
                    "Plans/Wiring_Matrix.md#WM-040", "Plans/Settings_System.md#SSYS-018",
                    "Plans/Settings_System.md#SSYS-023", "Plans/DRY_Rules.md#DR-040"):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)["requirement_refs"].remove(ref)
            with self.subTest(missing_ref=ref):
                self.assertTrue(self.check(registry=registry))

    def test_retired_token_stays_forbidden_without_replacement_or_alias(self):
        exclusions = [row for row in self.registry["excluded_tokens"] if row["token"] == self.RETIRED]
        self.assertEqual(len(exclusions), 1)
        self.assertEqual((exclusions[0]["classification"], exclusions[0]["replacement"]), ("forbidden", ""))
        self.assertNotIn(self.RETIRED, self.registry["alias_bindings"])
        self.assertFalse(any(row["exact_target"] == self.RETIRED
                             for row in self.registry["alias_bindings"].values()))
        self.assertNotIn(self.RETIRED, self.production_actions)
        for field, value in (("classification", "documentation_family"),
                             ("replacement", self.INTENDED_ACTIONS[0])):
            registry = copy.deepcopy(self.registry)
            next(row for row in registry["excluded_tokens"] if row["token"] == self.RETIRED)[field] = value
            with self.subTest(field=field):
                self.assertTrue(self.check(registry=registry))
        registry = copy.deepcopy(self.registry)
        registry["excluded_tokens"].append(copy.deepcopy(exclusions[0]))
        self.assertTrue(self.check(registry=registry))

    def test_retired_alias_or_production_resurrection_is_rejected(self):
        existing_alias = next(iter(self.registry["alias_bindings"].values()))
        for alias_source, target in ((self.RETIRED, self.INTENDED_ACTIONS[0]),
                                     ("cmd.synthetic.dry_guard.alias", self.RETIRED)):
            registry = copy.deepcopy(self.registry)
            alias = copy.deepcopy(existing_alias)
            alias["exact_target"] = target
            registry["alias_bindings"][alias_source] = alias
            with self.subTest(source=alias_source, target=target):
                self.assertTrue(self.check(registry=registry))
        self.assertTrue(self.check(production_actions=self.production_actions | {self.RETIRED}))

    def test_settings_intended_targets_do_not_authorize_guard_mutation(self):
        descriptor = self.settings["manager_registry"]["dry-method"]
        self.assertEqual(descriptor["owner_action_ids"], self.INTENDED_ACTIONS)
        self.assertIn("owner_contract_missing", descriptor["owner_gap_reason"])
        self.assertIn("no mutation dispatch", descriptor["owner_gap_reason"])
        self.assertIn("setting write", descriptor["owner_gap_reason"])
        for actions in ([self.RETIRED], ["cmd.synthetic.dry_guard.set"], self.INTENDED_ACTIONS[:1]):
            settings = copy.deepcopy(self.settings)
            settings["manager_registry"]["dry-method"]["owner_action_ids"] = actions
            with self.subTest(actions=actions):
                self.assertTrue(self.check(settings=settings))
        settings = copy.deepcopy(self.settings)
        settings["manager_registry"]["dry-method"]["owner_gap_reason"] = "Mutation is available."
        self.assertTrue(self.check(settings=settings))

    def test_named_projection_preserves_guard_fields_and_safety(self):
        projection = self.settings["named_visible_state_projections"]["dry-method"]
        required_fields = {"requested_default_guard", "effective_default_guard", "origin", "scope",
                           "availability", "disabled_reason", "owner_evidence", "exceptions",
                           "consequence_disclosure"}
        self.assertTrue(required_fields <= set(projection["visible_state_fields"]))
        self.assertEqual(projection["owner_action_policy"], "owner_admitted_command_or_typed_route_only")
        self.assertIs(projection["settings_is_runtime_owner"], False)
        self.assertIs(projection["raw_logs_included"], False)
        required_negatives = {
            "do_not_weaken_instructions_or_safety",
            "do_not_weaken_secrets_source_authority_governance_permissions_or_source_control",
            "do_not_present_the_default_guard_as_a_universal_runtime_override",
        }
        self.assertTrue(required_negatives <= set(projection["negative_constraints"]))
        for field in required_fields:
            settings = copy.deepcopy(self.settings)
            settings["named_visible_state_projections"]["dry-method"]["visible_state_fields"].remove(field)
            with self.subTest(missing_field=field):
                self.assertTrue(self.check(settings=settings))
        for constraint in required_negatives:
            settings = copy.deepcopy(self.settings)
            settings["named_visible_state_projections"]["dry-method"]["negative_constraints"].remove(constraint)
            with self.subTest(missing_constraint=constraint):
                self.assertTrue(self.check(settings=settings))

    def test_static_obligation_keeps_exact_key_and_disabled_boundary(self):
        profile = self.profile(self.registry)
        text = json.dumps(profile) + " " + self.retained_row(self.registry)[5]
        for token in (self.OWNER_KEY, "enabled", "disabled_by_user", "owner_contract_missing"):
            self.assertIn(token, text)
        self.assertRegex(text.lower(), r"default.{0,40}enabled|enabled.{0,40}default")
        # Substituting an unrelated setting key must never invent the missing owner mapping.
        registry = json.loads(json.dumps(self.registry).replace(self.OWNER_KEY, "memory.assembly"))
        self.assertTrue(self.check(registry=registry))

    def test_verify_composes_the_dry_guard_consumer_check(self):
        sentinel = "DL-041 DRY guard: synthetic integration sentinel"
        with mock.patch.object(validator, "dry_guard_consumer_failures",
                               return_value=[sentinel]) as check:
            failures, _ = validator.verify()
        check.assert_called_once()
        self.assertIn(sentinel, failures)


class BoundedGapRepairInventoryTests(unittest.TestCase):
    def test_exact_owner_table_adds_only_38_partial_commands(self):
        admitted = validator.gap_repair_inventory()
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        profiles = {p["profile_id"]: p for p in registry["profiles"]}
        rows = {r[3]: r for r in registry["rows"]}
        self.assertEqual(len(admitted), 38)
        self.assertEqual(sum(c.startswith("cmd.bsd.") for c in admitted), 9)
        self.assertEqual(sum(c.startswith("cmd.chat.context_lens.") for c in admitted), 7)
        self.assertNotIn("cmd.bsd.set", admitted)
        # TS-Q6: cmd.backup.history.complete adds TOUCH-BRS-042 and its TCP-BACKUP profile.
        self.assertEqual(len(rows), 1049)
        self.assertEqual(len(profiles), 659)
        refresh = {r['command_id']: r for r in json.loads((ROOT / 'Plans/projects_refresh_command_bindings.json').read_text())['commands']}
        for command, (profile_id, owner, unit) in admitted.items():
            with self.subTest(command=command):
                if command in refresh:
                    profile_id = rows[command][1]
                    owner, unit = refresh[command]['owner_ref'].split('#', 1)
                self.assertEqual(rows[command][1:5], [profile_id, "command", command, "partial"])
                profile = profiles[profile_id]
                self.assertEqual((profile["owner_plan"], profile["plan_unit"]), (owner, unit))
                self.assertEqual(profile["handler_status"], "specified")
                self.assertEqual(profile["wiring_status"], "specified")
                if command in refresh:
                    self.assertEqual(profile['payload_schema_ref'], refresh[command]['request_schema_ref'])
                    self.assertEqual(profile['result_schema_ref'], refresh[command]['result_schema_ref'])
                    self.assertIn('evidence remains unproved', profile['production_or_simulation'])
                else:
                    self.assertIn("Machine request/result/error schema materialization", profile["production_or_simulation"])
                    self.assertTrue(all(profile[field].endswith("#" + unit)
                                        for field in ("dry_contract_ref", "payload_schema_ref", "result_schema_ref", "error_schema_ref")))

    def test_unrelated_catalog_or_prose_cannot_expand_the_gap_roster(self):
        expected = validator.gap_repair_inventory()
        original = validator.read
        def changed(path):
            value = original(path)
            return value + "\n| `cmd.unrelated.synthetic` | unrelated |\n" if path in {
                "Plans/Wiring_Matrix.md", "Plans/UI_Command_Catalog.md"} else value
        with mock.patch.object(validator, "read", side_effect=changed):
            self.assertEqual(validator.gap_repair_inventory(), expected)

    def test_duplicate_or_omitted_inventory_rows_fail_closed(self):
        original = validator.read
        text = original("Plans/Wiring_Matrix.md")
        row = next(line for line in text.splitlines() if line.startswith("| `cmd.bsd.configure` | `TCP-GAP-"))
        for replacement in ("", row + "\n" + row, row.replace("TCP-GAP-001", "invalid-profile")):
            changed = text.replace(row, replacement)
            with self.subTest(replacement=replacement), mock.patch.object(
                    validator, "read", side_effect=lambda path: changed if path == "Plans/Wiring_Matrix.md" else original(path)):
                with self.assertRaises(ValueError):
                    validator.gap_repair_inventory()

    def test_missing_primary_command_cannot_be_replaced_by_prose(self):
        original = validator.read
        def changed(path):
            value = original(path)
            if path == "Plans/UI_Command_Catalog.md":
                value = "\n".join(line for line in value.splitlines()
                                  if not line.startswith("| `cmd.bsd.configure` |"))
            return value
        with mock.patch.object(validator, "read", side_effect=changed), self.assertRaisesRegex(ValueError, "primary catalog"):
            validator.gap_repair_inventory()

    def test_bsd_mode_reuses_existing_machine_contract_refs(self):
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        profile = next(p for p in registry["profiles"] if p["profile_id"] == "TCP-BSD")
        self.assertEqual(sum(r[3] == "cmd.bsd.set" for r in registry["rows"]), 1)
        for field, name in (("payload_schema_ref", "back_seat_driver_mode_set_request"),
                            ("result_schema_ref", "back_seat_driver_mode_set_result"),
                            ("error_schema_ref", "command_error")):
            self.assertEqual(profile[field], "Plans/shared_runtime_command_contracts.schema.json#/$defs/" + name)
            self.assertIsNone(validator.validate_repository_ref(profile[field]))


class PacketCommandTouchCoverageTests(unittest.TestCase):
    """The packet commands and runner producers must retain owner-to-touch joins."""

    GIT_HANDLERS = {
        "cmd.git.stage": "handlers::git::stage_files",
        "cmd.git.unstage": "handlers::git::unstage_files",
        "cmd.source_control.remote.update": "handlers::source_control::remote_update",
        "cmd.source_control.stash.create": "handlers::source_control::stash_create",
        "cmd.source_control.stash.apply": "handlers::source_control::stash_apply",
        "cmd.source_control.branch.create": "handlers::source_control::branch_create",
        "cmd.source_control.branch.delete": "handlers::source_control::branch_delete",
        "cmd.source_control.branch.rename": "handlers::source_control::branch_rename",
        "cmd.source_control.branch.merge": "handlers::source_control::branch_merge",
        "cmd.source_control.stop_tracking_managed_plans": "handlers::source_control::stop_tracking_managed_plans",
    }

    def test_git_adapter_touch_rows_match_owner_schema_and_production_wiring(self):
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        schema = json.loads((ROOT / "Plans/git_adapter_command_contracts.schema.json").read_text())
        wiring = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())["entries"]
        expected, failures = validator.expected_inventory()
        self.assertFalse([failure for failure in failures if "Git" in failure], failures)
        profiles = {item["profile_id"]: item for item in registry["profiles"]}
        profile = profiles["TCP-GIT-ADAPTER"]
        self.assertEqual((profile["owner_plan"], profile["plan_unit"]),
                         ("Plans/Source_Control_System.md", "SCS-024"))
        self.assertEqual(profile["payload_schema_ref"],
                         "Plans/git_adapter_command_contracts.schema.json#/$defs/git_command_request")
        self.assertEqual(profile["result_schema_ref"],
                         "Plans/git_adapter_command_contracts.schema.json#/$defs/git_command_result")
        self.assertIn("scripts/pm_git_adapter_commands.py", profile["test_refs"])
        self.assertEqual(set(schema["$defs"]["git_adapter_command_id"]["enum"]), set(self.GIT_HANDLERS))
        rows = {row[3]: row for row in registry["rows"]}
        refreshed_profiles = {
            "cmd.source_control.remote.update": "TCP-FB-484",
            "cmd.source_control.stash.create": "TCP-FB-450",
            "cmd.source_control.stash.apply": "TCP-FB-449",
            "cmd.source_control.branch.create": "TCP-FB-419",
            "cmd.source_control.branch.delete": "TCP-FB-485",
        }
        for profile_id in refreshed_profiles.values():
            self.assertEqual(profiles[profile_id]["payload_schema_ref"], profile["payload_schema_ref"])
            self.assertEqual(profiles[profile_id]["result_schema_ref"], profile["result_schema_ref"])
        command_profiles = {
            **refreshed_profiles,
            "cmd.source_control.stop_tracking_managed_plans": "TCP-GIT-ADAPTER-STOP-TRACKING",
        }
        for command, handler in self.GIT_HANDLERS.items():
            with self.subTest(command=command):
                profile_id = command_profiles.get(command, "TCP-GIT-ADAPTER")
                self.assertEqual(expected[command], (profile_id, "command", "partial"))
                self.assertEqual(rows[command][1:5],
                                 [profile_id, "command", command, "partial"])
                self.assertIn('native', rows[command][5].lower())
                entry = wiring["catalog." + command.removeprefix("cmd.").replace(".", "_")]
                self.assertEqual((entry["ui_command_id"], entry["handler_location"]),
                                 (command, handler))
                command_profile = profiles[rows[command][1]]
                self.assertEqual(entry["request_schema_ref"], command_profile["payload_schema_ref"])
                self.assertEqual(entry["result_schema_ref"], command_profile["result_schema_ref"])

    def test_a11_commands_have_exact_touch_and_production_pointers(self):
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        wiring = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())["entries"]
        expected, failures = validator.expected_inventory()
        self.assertEqual(failures, [])
        profiles = {profile["profile_id"]: profile for profile in registry["profiles"]}
        cases = (
            ("cmd.source_control.stop_tracking_managed_plans", "TCP-GIT-ADAPTER-STOP-TRACKING",
             "git_adapter_command_contracts", "stop_tracking_managed_plans",
             "handlers::source_control::stop_tracking_managed_plans"),
            ("cmd.project.plan_package.export", "TCP-PROJECT-PLAN-PACKAGE-EXPORT",
             "project_system_contracts", "project_plan_package_export",
             "handlers::project_artifacts::export_plan_package"),
        )
        for action, profile_id, schema, definition, handler in cases:
            with self.subTest(action=action):
                rows = [row for row in registry["rows"] if row[3] == action]
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0][1:5], [profile_id, "command", action, "partial"])
                self.assertEqual(expected[action], (profile_id, "command", "partial"))
                prefix = f"Plans/{schema}.schema.json#/$defs/{definition}"
                profile = profiles[profile_id]
                entry = wiring["catalog." + action.removeprefix("cmd.").replace(".", "_")]
                self.assertEqual(entry["handler_location"], handler)
                self.assertEqual(profile["payload_schema_ref"], prefix + "_request")
                self.assertEqual(profile["result_schema_ref"], prefix + "_result")
                self.assertEqual(entry["request_schema_ref"], prefix + "_request")
                self.assertEqual(entry["result_schema_ref"], prefix + "_result")

    def test_stop_tracking_refusal_validates_through_touch_and_production(self):
        schema_path = "Plans/git_adapter_command_contracts.schema.json"
        schema = json.loads((ROOT / schema_path).read_text())
        fixtures = json.loads((ROOT / "Plans/git_adapter_command_contract_fixtures.json").read_text())
        fixture = next(case for case in fixtures["valid"] if case["name"] == "result_stop_tracking_diverged_path")
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        wiring = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())["entries"]
        row = next(row for row in registry["rows"] if row[0] == "TOUCH-GITADAPTER-008")
        profile = next(item for item in registry["profiles"] if item["profile_id"] == row[1])
        self.assertEqual(profile["payload_schema_ref"], schema_path + "#/$defs/stop_tracking_managed_plans_request")
        entry = wiring["catalog.source_control_stop_tracking_managed_plans"]
        git_checker = load_module("git_adapter_commands", ROOT / "scripts/pm_git_adapter_commands.py")
        result_pointers = {"Touch": profile["result_schema_ref"], "production": entry["result_schema_ref"]}
        for source, pointer in result_pointers.items():
            with self.subTest(source=source):
                path, _, definition = pointer.partition("#/$defs/")
                self.assertEqual(path, schema_path)
                self.assertFalse(git_checker.subschema_errors(schema, definition, fixture["value"]))
                self.assertEqual(definition, fixture["definition"])

    def test_forge_review_touch_row_retains_runner_producer_evidence(self):
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        schema = json.loads((ROOT / "Plans/forge_integration_contracts.schema.json").read_text())
        fixtures = json.loads((ROOT / "Plans/forge_integration_contract_fixtures.json").read_text())
        wiring = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())["entries"]
        profile = next(item for item in registry["profiles"] if item["profile_id"] == "TCP-FB-486")
        row = next(row for row in registry["rows"] if row[3] == "cmd.forge.review.edit")
        self.assertEqual(row[1:5], ["TCP-FB-486", "command", "cmd.forge.review.edit", "partial"])
        self.assertIn("Plans/Forge_Integrations.md#FGI-023", profile["requirement_refs"])
        self.assertEqual(profile['payload_schema_ref'], 'Plans/forge_integration_contracts.schema.json#/$defs/command_request_v2')
        self.assertIn("scripts/pm-projects-refresh-contracts.py", profile["test_refs"])
        self.assertIn("runner.list_projection", (ROOT / "Plans/Forge_Integrations.md").read_text())
        for definition in ("runner_list_request", "runner_list_projection",
                           "runner_registration_preview_request", "runner_registration_preview_record",
                           "runner_registration_preview_result"):
            self.assertIn(definition, schema["$defs"])
        self.assertEqual({case["kind"] for case in fixtures["packet_contract_bundles"]},
                         {"runner_list", "preview_apply"})
        entry = wiring["catalog.forge_review_edit"]
        self.assertEqual((entry["ui_command_id"], entry["handler_location"]),
                         ("cmd.forge.review.edit", "handlers::forge::review_edit"))
        forge_checker = load_module("forge_command_followup", ROOT / "scripts/pm_forge_command_followup.py")
        self.assertEqual(forge_checker.check_all(), [])


class ForgeReviewAliasConsumerTests(unittest.TestCase):
    """Static DL-044 consumer checks, not executed payload normalization proof."""

    ALIAS = "cmd.github.pr.create"
    TARGET = "cmd.forge.review.create"
    REFS = ("Plans/Decision_Log.md#DL-044", "Plans/UI_Command_Catalog.md#UCC-122",
            "Plans/UI_Command_Catalog.md#UCC-132", "Plans/Forge_Integrations.md#FGI-008")
    SCHEMA = "Plans/forge_integration_contracts.schema.json#/$defs/"

    def setUp(self):
        self.registry = json.loads((ROOT / "Plans/touch_closure.json").read_text())
        matrix = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text())
        self.actions = {entry["ui_command_id"] for entry in matrix["entries"].values()}

    def check(self, registry=None, actions=None):
        return validator.forge_review_alias_failures(
            self.registry if registry is None else registry,
            self.actions if actions is None else actions)

    def row(self, registry):
        return next(row for row in registry["rows"] if row[0] == "TOUCH-GHPR-001")

    def profile(self, registry):
        return next(profile for profile in registry["profiles"]
                    if profile["profile_id"] == "TCP-GITHUB-PR")

    def test_exact_alias_preserves_existing_touch_obligation(self):
        self.assertEqual(self.check(), [])
        self.assertEqual(self.row(self.registry)[:5],
                         ["TOUCH-GHPR-001", "TCP-GITHUB-PR", "command_alias", self.ALIAS, "partial"])
        self.assertEqual(sum(row[3] == self.ALIAS for row in self.registry["rows"]), 1)
        # TS-Q6: cmd.backup.history.complete raises both pinned counts by one.
        self.assertEqual((len(self.registry["rows"]), len(self.registry["profiles"])), (1049, 659))
        binding = self.registry["alias_bindings"][self.ALIAS]
        for field in ("exact_target", "availability_source", "handler_dispatch_token"):
            self.assertEqual(binding[field], self.TARGET)
        self.assertEqual(binding["canonical_handler_id"], "handlers::forge::review_create")
        self.assertEqual(binding["normalization_phase"], "before_permission_and_dispatch")
        self.assertEqual(binding["source_receipt_identity"],
                         "preserve_invoked_alias_as_compatibility_source_only")
        for field in ("source_registered", "independent_handler_allowed",
                      "independent_wiring_allowed", "domain_event_emitted_by_alias"):
            self.assertIs(binding[field], False)
        self.assertNotIn(self.ALIAS, self.actions)

    def test_primary_resurrection_and_missing_or_duplicate_alias_fail(self):
        for field, value in ((2, "command"), (3, self.TARGET), (4, "implemented")):
            registry = copy.deepcopy(self.registry)
            self.row(registry)[field] = value
            with self.subTest(field=field):
                self.assertTrue(self.check(registry))
        registry = copy.deepcopy(self.registry)
        registry["alias_bindings"].pop(self.ALIAS)
        self.assertTrue(self.check(registry))
        registry = copy.deepcopy(self.registry)
        duplicate = copy.deepcopy(self.row(registry))
        duplicate[0] = "TOUCH-GHPR-002"
        registry["rows"].append(duplicate)
        self.assertTrue(self.check(registry))

    def test_wrong_target_and_peer_production_fail(self):
        for field, value in (("exact_target", "cmd.forge.review.merge"),
                             ("availability_source", "cmd.forge.review.merge"),
                             ("handler_dispatch_token", self.ALIAS),
                             ("canonical_handler_id", "handlers::github::pr_create")):
            registry = copy.deepcopy(self.registry)
            registry["alias_bindings"][self.ALIAS][field] = value
            with self.subTest(field=field):
                self.assertTrue(self.check(registry))
        self.assertTrue(self.check(actions=self.actions | {self.ALIAS}))

    def test_independent_authority_or_event_flags_fail(self):
        for field in ("source_registered", "independent_handler_allowed",
                      "independent_wiring_allowed", "domain_event_emitted_by_alias"):
            registry = copy.deepcopy(self.registry)
            registry["alias_bindings"][self.ALIAS][field] = True
            with self.subTest(field=field):
                self.assertTrue(self.check(registry))
        registry = copy.deepcopy(self.registry)
        self.profile(registry)["event_refs"] = ["github.pr.created"]
        self.assertTrue(self.check(registry))

    def test_provider_gate_order_and_retirement_lineage_remain_explicit(self):
        profile = self.profile(self.registry)
        # The alias schema has no fixed-provider field. These are static owner
        # constraints, not evidence that a dispatcher normalizes actual payloads.
        text = json.dumps(profile)
        for token in ("provider: github", "before", "availability", "permission", "telemetry",
                      "receipt", "dispatch", "git.create_pr", "cmd.chat.worktree.pr",
                      "cmd.chat.worktree.merge"):
            self.assertIn(token, text)
        for token in ("provider: github", "git.create_pr", "cmd.chat.worktree.pr",
                      "cmd.chat.worktree.merge"):
            registry = copy.deepcopy(self.registry)
            replacement = json.loads(json.dumps(self.profile(registry)).replace(token, "omitted"))
            self.profile(registry).update(replacement)
            with self.subTest(missing=token):
                self.assertTrue(self.check(registry))

    def test_owner_schema_and_required_refs_cannot_drift(self):
        profile = self.profile(self.registry)
        expected = {"owner_plan": "Plans/Forge_Integrations.md", "plan_unit": "FGI-008",
                    "payload_schema_ref": self.SCHEMA + "command_request",
                    "result_schema_ref": self.SCHEMA + "command_receipt",
                    "error_schema_ref": self.SCHEMA + "command_error_record"}
        for field, value in expected.items():
            self.assertEqual(profile[field], value)
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = "wrong_owner_or_schema"
            with self.subTest(field=field):
                self.assertTrue(self.check(registry))
        for ref in self.REFS:
            self.assertIn(ref, profile["requirement_refs"])
            registry = copy.deepcopy(self.registry)
            self.profile(registry)["requirement_refs"].remove(ref)
            with self.subTest(missing_ref=ref):
                self.assertTrue(self.check(registry))

    def test_planned_normalizer_cannot_be_promoted_to_runtime_proof(self):
        profile = self.profile(self.registry)
        self.assertEqual((profile["handler_status"], profile["wiring_status"]), ("specified", "specified"))
        self.assertEqual(profile["event_refs"], [])
        for field, value in (("handler_status", "implemented"), ("handler_status", "verified"),
                             ("wiring_status", "verified")):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = value
            with self.subTest(field=field, value=value):
                self.assertTrue(self.check(registry))

    def test_verify_composes_forge_alias_check_once(self):
        sentinel = "DL-044 Forge review alias: synthetic integration sentinel"
        with mock.patch.object(validator, "forge_review_alias_failures", return_value=[sentinel]) as check:
            failures, _ = validator.verify()
        check.assert_called_once()
        self.assertIn(sentinel, failures)


class PermissionsRuleReferenceTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "Plans/touch_closure.json").read_text(encoding="utf-8"))

    def profile(self, registry):
        row = next(row for row in registry['rows'] if row[3] == 'cmd.permissions.create_project_rule')
        return next(profile for profile in registry["profiles"]
                    if profile["profile_id"] == row[1])

    def test_editor_and_precise_contracts_cover_all_five_partial_rows(self):
        self.assertEqual(validator.permissions_rule_reference_failures(self.registry), [])
        rows = [row for row in self.registry["rows"] if row[0].startswith('TOUCH-PERM-')]
        self.assertEqual([row[3] for row in rows], [
            "cmd.permissions.create_project_rule", "cmd.permissions.update_rule",
            "cmd.permissions.reorder_rule", "cmd.permissions.delete_rule",
            "cmd.permissions.validate_rule",
        ])
        self.assertTrue(all(row[4] == "partial" and "native" in row[5] for row in rows))
        self.assertEqual(self.profile(self.registry)["plan_unit"], "PS-144")

    def test_approval_lease_unit_and_owner_swap_are_rejected(self):
        for field, value in (("plan_unit", "PS-130"),
                             ("owner_plan", "Plans/UI_Command_Catalog.md"),
                             ("dry_contract_ref", "Plans/Permissions_System.md#PS-065")):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = value
            with self.subTest(field=field):
                self.assertTrue(validator.permissions_rule_reference_failures(registry))

    def test_editor_unit_cannot_replace_precise_owner_anchors(self):
        for ref in self.profile(self.registry)["requirement_refs"]:
            registry = copy.deepcopy(self.registry)
            self.profile(registry)["requirement_refs"].remove(ref)
            with self.subTest(missing_ref=ref):
                self.assertTrue(validator.permissions_rule_reference_failures(registry))

    def test_partial_rows_and_native_proof_boundary_cannot_be_promoted(self):
        for field, value in (("handler_status", "implemented"), ("wiring_status", "verified"),
                             ("production_or_simulation", "native verified"),
                             ("evidence_refs", ["runtime_verified"])):
            registry = copy.deepcopy(self.registry)
            self.profile(registry)[field] = value
            with self.subTest(field=field):
                self.assertTrue(validator.permissions_rule_reference_failures(registry))
        for position, value in ((1, "TCP-OTHER"), (3, "cmd.permissions.synthetic"),
                                (4, "implemented"), (5, "")):
            registry = copy.deepcopy(self.registry)
            next(row for row in registry["rows"] if row[0] == "TOUCH-PERM-005")[position] = value
            with self.subTest(position=position):
                self.assertTrue(validator.permissions_rule_reference_failures(registry))

    def test_missing_or_duplicate_profile_or_obligation_is_rejected(self):
        for collection, identity in (("profiles", self.profile(self.registry)['profile_id']), ("rows", "TOUCH-PERM-004")):
            for duplicate in (False, True):
                registry = copy.deepcopy(self.registry)
                item = next(item for item in registry[collection]
                            if (item.get("profile_id") if isinstance(item, dict) else item[0]) == identity)
                if duplicate:
                    registry[collection].append(copy.deepcopy(item))
                else:
                    registry[collection].remove(item)
                with self.subTest(collection=collection, duplicate=duplicate):
                    self.assertTrue(validator.permissions_rule_reference_failures(registry))

    def test_verify_composes_permissions_reference_check_once(self):
        sentinel = "Permissions rule references: synthetic integration sentinel"
        with mock.patch.object(validator, "permissions_rule_reference_failures", return_value=[sentinel]) as check:
            failures, _ = validator.verify()
        check.assert_called_once()
        self.assertIn(sentinel, failures)


class CentralArchivedProjectAdapterTests(unittest.TestCase):
    ADAPTER = "ui.project.restore_archived"
    TARGET = "cmd.project.unarchive"

    def setUp(self):
        self.registry = json.loads((ROOT / "Plans/touch_closure.json").read_text(encoding="utf-8"))
        self.entries = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text(encoding="utf-8"))["entries"]

    def check(self, registry=None, entries=None, map_ui=None):
        return validator.central_ui_reference_failures(
            {self.ADAPTER} if map_ui is None else map_ui,
            self.registry if registry is None else registry,
            self.entries if entries is None else entries,
        )

    def test_legacy_local_classification_resolves_only_to_current_successor(self):
        self.assertEqual(self.check(), [])
        self.assertNotIn(self.ADAPTER, validator.STALE_CENTRAL_UI_ACTIONS)
        self.assertFalse(any(row[3] == self.ADAPTER for row in self.registry["rows"]))

    def test_missing_wrong_or_duplicate_successor_cannot_exempt_adapter(self):
        for change in ("missing", "duplicate", "wrong_profile", "local_kind", "ready"):
            registry = copy.deepcopy(self.registry)
            row = next(row for row in registry["rows"] if row[3] == self.TARGET)
            if change == "missing":
                registry["rows"].remove(row)
            elif change == "duplicate":
                registry["rows"].append(copy.deepcopy(row))
            else:
                index, value = {"wrong_profile": (1, "TCP-OTHER"), "local_kind": (2, "ui_action"),
                                "ready": (4, "implemented")}[change]
                row[index] = value
            with self.subTest(change=change):
                self.assertTrue(self.check(registry=registry))

    def test_wrong_owner_or_unit_cannot_exempt_adapter(self):
        for field, value in (("owner_plan", "Plans/UI_Command_Catalog.md"), ("plan_unit", "PJCT-003"),
                             ("handler_status", "implemented")):
            registry = copy.deepcopy(self.registry)
            row = next(r for r in registry['rows'] if r[3] == self.TARGET)
            next(p for p in registry["profiles"] if p["profile_id"] == row[1])[field] = value
            with self.subTest(field=field):
                self.assertTrue(self.check(registry=registry))

    def test_missing_duplicate_or_wrong_production_route_is_rejected(self):
        for change in ("missing", "duplicate", "handler_location", "request_schema_ref", "result_schema_ref"):
            entries = copy.deepcopy(self.entries)
            key = next(k for k, e in entries.items() if e["ui_command_id"] == self.TARGET)
            if change == "missing":
                del entries[key]
            elif change == "duplicate":
                entries["duplicate"] = copy.deepcopy(entries[key])
            else:
                entries[key][change] = "wrong_successor_route"
            with self.subTest(change=change):
                self.assertTrue(self.check(entries=entries))

    def test_resurrected_touch_or_production_peer_is_rejected(self):
        registry = copy.deepcopy(self.registry)
        registry["rows"].append(["TOUCH-LEGACY-001", "TCP-PROJECT", "ui_action",
                                 self.ADAPTER, "partial", "legacy local peer"])
        self.assertTrue(self.check(registry=registry))
        entries = copy.deepcopy(self.entries)
        entries["legacy_peer"] = {"ui_command_id": self.ADAPTER}
        self.assertTrue(self.check(entries=entries))

    def test_unknown_central_ui_is_not_exempted(self):
        unknown = "ui.project.unknown_local_action"
        failures = self.check(map_ui={self.ADAPTER, unknown})
        self.assertTrue(any(unknown in failure for failure in failures), failures)

    def test_verify_reconciles_optional_legacy_map(self):
        fixture_path = Path(__file__).resolve()
        original = validator.load_json

        def load(path):
            if path == fixture_path:
                return {"registration_candidates": {"commands": [], "typed_local_ui_actions": [self.ADAPTER]}}
            return original(path)

        with mock.patch.object(validator, "CENTRAL_MAP_PATH", fixture_path), \
                mock.patch.object(validator, "load_json", side_effect=load), \
                mock.patch.object(validator, "central_ui_reference_failures", wraps=validator.central_ui_reference_failures) as check:
            failures, result = validator.verify()
        check.assert_called_once()
        self.assertEqual(failures, [])
        self.assertEqual(result["central_map_crosscheck"], "pass")


class CommandsShortcutsCensusTests(unittest.TestCase):
    """CS-081 census: sixteen local ui_action partials, zero new primaries."""

    COMMANDS = (
        "commands.create",
        "commands.update",
        "commands.delete",
        "commands.preview",
        "commands.import_preview",
        "commands.import_commit",
        "commands.export",
        "commands.reset_all",
    )
    SETTINGS = (
        "settings.commands_shortcuts.shortcut_bind",
        "settings.commands_shortcuts.shortcut_remove",
        "settings.commands_shortcuts.shortcuts_reset",
        "settings.commands_shortcuts.shortcuts_backup",
        "settings.commands_shortcuts.hints_toggle",
        "settings.commands_shortcuts.layout_select",
        "settings.commands_shortcuts.palette_toggle",
        "settings.commands_shortcuts.presentation",
    )
    ALL = COMMANDS + SETTINGS
    UNKNOWN = ("commands.save_draft", "commands.synthetic", "commands.create.extra", "commands.bind")

    def test_local_rows_map_to_cmdsc_partial_ui_actions(self) -> None:
        expected, failures = validator.expected_inventory()
        self.assertFalse([item for item in failures if "Commands" in item], failures)
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text(encoding="utf-8"))
        rows = {row[3]: row for row in registry["rows"]}
        profile = next(p for p in registry["profiles"] if p["profile_id"] == "TCP-CMDSC")
        self.assertEqual((profile["owner_plan"], profile["plan_unit"]),
                         ("Plans/Commands_System.md", "CS-081"))
        self.assertEqual((profile["handler_status"], profile["wiring_status"]), ("specified", "specified"))
        for action in self.ALL:
            with self.subTest(action=action):
                self.assertEqual(expected[action], ("TCP-CMDSC", "ui_action", "partial"))
                self.assertEqual(rows[action][1:5], ["TCP-CMDSC", "ui_action", action, "partial"])
                self.assertTrue(rows[action][5].strip())
        self.assertEqual(sum(row[1] == "TCP-CMDSC" for row in registry["rows"]), 16)
        # TS-Q6: cmd.backup.history.complete moves rows and profiles; exclusions and aliases are unchanged.
        self.assertEqual((len(registry["rows"]), len(registry["profiles"]),
                          len(registry["excluded_tokens"]), len(registry["alias_bindings"])),
                         (1049, 659, 59, 65))

    def test_unknown_commands_ids_are_rejected(self) -> None:
        for unknown in self.UNKNOWN:
            with self.subTest(action=unknown):
                self.assertIsNone(validator.ACTION_RE.fullmatch(unknown))
        for known in self.COMMANDS:
            with self.subTest(action=known):
                self.assertIsNotNone(validator.ACTION_RE.fullmatch(known))
        actual = validator.schema_enum_actions

        def changed(path, pointer):
            result = actual(path, pointer)
            return result | {"commands.synthetic"} if "commands_shortcuts" in path else result

        with mock.patch.object(validator, "schema_enum_actions", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "eight-action inventory drift"):
                validator.expected_inventory()

    def test_no_primary_command_catalog_or_production_row_is_minted(self) -> None:
        catalog = (ROOT / "Plans/UI_Command_Catalog.md").read_text(encoding="utf-8")
        matrix = json.loads((ROOT / "Plans/Wiring_Matrix.production.json").read_text(encoding="utf-8"))
        production_actions = {entry["ui_command_id"] for entry in matrix["entries"].values()}
        registry = json.loads((ROOT / "Plans/touch_closure.json").read_text(encoding="utf-8"))
        kinds = {row[3]: row[2] for row in registry["rows"]}
        self.assertEqual(len(matrix["entries"]), 1379)
        for action in self.ALL:
            with self.subTest(action=action):
                self.assertEqual(kinds[action], "ui_action")
                self.assertNotIn(action, production_actions)
                self.assertIsNone(re.search(r"^\| `" + re.escape(action) + r"` \|", catalog, re.M))


class ProjectsRefreshActionSourceTests(unittest.TestCase):
    """Mutations in the new source lists must not self-certify Touch closure."""
    changed_sources = OwnerActionSourceTests.changed_sources

    def test_deleted_or_invented_tool_fails_against_owner_census(self):
        for mutate in (
            lambda d: d['sources']['projects_refresh_tools']['actions'].remove('computer.screen'),
            lambda d: d['sources']['projects_refresh_tools']['actions'].append('computer.stop'),
            lambda d: d['sources']['projects_refresh_tools']['actions'].append('projects.write_file'),
        ):
            with self.changed_sources(mutate):
                with self.assertRaises(ValueError):
                    validator.expected_inventory()

    def test_deleted_local_action_cannot_remove_a_typed_obligation(self):
        with self.changed_sources(lambda d: d['sources']['projects_refresh_local']['actions'].pop()):
            with self.assertRaisesRegex(ValueError, 'independent source inventory drift'):
                validator.expected_inventory()

    def test_bounded_tools_have_their_exact_kind_and_partial_status(self):
        expected, errors = validator.expected_inventory()
        self.assertEqual(errors, [])
        for tool in ('projects.read_file', 'computer.screen', 'computer.pointer', 'computer.keys'):
            self.assertEqual(expected[tool][1:], ('tool', 'partial'))
        for alias in ('computer.stop', 'cmd.projects.read_file', 'projects.write_file'):
            self.assertNotIn(alias, expected)


git_adapter_checker = load_module("git_adapter_merge_samples", ROOT / "scripts/pm_git_adapter_commands.py")


class GitAdapterMergeSampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(git_adapter_checker.SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixtures = json.loads(git_adapter_checker.FIXTURES_PATH.read_text(encoding="utf-8"))

    def problems(self, schema=None, fixtures=None) -> list:
        with tempfile.TemporaryDirectory() as folder:
            paths = {}
            for name, value in {"SCHEMA_PATH": schema or self.schema, "FIXTURES_PATH": fixtures or self.fixtures}.items():
                paths[name] = Path(folder) / f"{name}.json"
                paths[name].write_text(json.dumps(value), encoding="utf-8")
            with mock.patch.multiple(git_adapter_checker, **paths):
                return git_adapter_checker.run_checks()["problems"]

    def test_present_family_has_no_problems(self) -> None:
        self.assertEqual(self.problems(), [])

    def test_schema_root_has_to_admit_the_merge_preview(self) -> None:
        name = "branch_merge_preview"
        roots = [branch for branch in self.schema["oneOf"] if branch["$ref"] != f"#/$defs/{name}"]
        self.assertEqual(len(roots), len(self.schema["oneOf"]) - 1)
        self.assertIn(f"schema root does not admit {name}", self.problems(schema={**self.schema, "oneOf": roots}))

    def test_merge_preview_guards_each_have_a_sample(self) -> None:
        for name in ["join_branch_merge_other_branch", "join_branch_merge_branch_gone"]:
            with self.subTest(name):
                joins = [join for join in self.fixtures["preview_joins"] if join["name"] != name]
                self.assertEqual(len(joins), len(self.fixtures["preview_joins"]) - 1)
                self.assertNotEqual(self.problems(fixtures={**self.fixtures, "preview_joins": joins}), [])

    def test_refused_rename_and_late_call_off_change_nothing(self) -> None:
        errors = {(case["value"]["scope"]["command_id"], case["value"]["error_code"]): case["value"]["effect_state"]
                  for case in self.fixtures["valid"] if case["definition"] == "git_command_error"}
        self.assertEqual(errors[("cmd.source_control.branch.rename", "branch_exists")], "no_effect")
        self.assertEqual(errors[("cmd.source_control.branch.merge", "merge_not_open")], "no_effect")

    def test_preview_names_plan_files_only_when_the_branch_has_them(self) -> None:
        named = {case["name"]: case["value"]["managed_plan_paths"] for case in self.fixtures["valid"] if case["definition"] == "branch_merge_preview"}
        self.assertEqual(named["preview_branch_merge_with_plan_file"], [".puppet-master/project/plan.md"])
        self.assertEqual(named["preview_branch_merge_current"], [])

    def test_preview_shows_the_result_of_the_answer_about_plan_files(self) -> None:
        shown = {case["value"]["plan_files_answer"]: case["value"] for case in self.fixtures["valid"] if case["definition"] == "branch_merge_preview"}
        kept, left_out = shown["keep_as_own"], shown["leave_out"]
        self.assertEqual((kept["commit_count"], kept["managed_plan_paths"]), (4, [".puppet-master/project/plan.md"]))
        self.assertEqual((left_out["commit_count"], left_out["managed_plan_paths"]), (3, []))
        self.assertEqual(kept["expected_branch_head"], left_out["expected_branch_head"])
        self.assertNotEqual(left_out["rebuilt_branch_head"], left_out["expected_branch_head"])

if __name__ == "__main__":
    unittest.main()
