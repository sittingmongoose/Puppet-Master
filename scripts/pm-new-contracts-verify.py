#!/usr/bin/env python3
"""Fail-closed static validator for the current contract owner wave.

This gate proves only schema/fixture consistency.  It is not runtime, native
Slint, browser, WAN, recovery, security, performance, or readiness evidence.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from pm_full_thread_semantics import full_thread_semantic_failures
from pm_quiet_memory import check as quiet_memory_check
from pm_named_plan_semantics import named_plan_owner_join_failures
from pm_azure_setup_semantics import validate_azure_setup_pairs
from pm_git_adapter_commands import apply_case as git_apply_case, semantic_problems as git_semantic_problems, run_checks as git_command_checks
from pm_backup_verify_depth import check as backup_depth_check
from pm_forge_command_followup import check_all as forge_followup_check
from pm_restore_semantics import restore_semantic_failures
from pm_browser_program_semantics import browser_program_semantic_failures
from pm_onboarding_semantics import onboarding_semantic_failures, settings_draft_semantic_failures
from pm_evidence_command_semantics import evidence_command_semantic_failures
from pm_forge_packet_semantics import validate_forge_counterexamples
from pm_packet_integration_semantics import (
    COMMANDS_MAIN_FIXTURE_REL,
    COMMANDS_SCHEMA_REL,
    FORGE_MAIN_FIXTURE_REL,
    FORGE_SCHEMA_REL,
    ONBOARDING_MAIN_FIXTURE_REL,
    ONBOARDING_SCHEMA_REL,
    PROJECT_MAIN_FIXTURE_REL,
    PROJECT_ROUND_TRIP_DEF,
    PROJECT_ROUND_TRIP_SCHEMA_ID,
    PROJECT_SCHEMA_REL,
    commands_semantic_failures,
    forge_semantic_failures,
    project_round_trip_comparison_failures,
    validate_commands_main_pack,
    validate_forge_main_pack,
    validate_onboarding_recovery_pairs,
)

# Authored and intentionally closed.  Adding a contract pair is a reviewed gate
# change, not an ambient glob that silently changes the validation denominator.
CONTRACT_PAIRS = (
    ("Plans/azure_devops_setup_contracts.schema.json", "Plans/azure_devops_setup_contract_fixtures.json"),
    ("Plans/git_adapter_command_contracts.schema.json", "Plans/git_adapter_command_contract_fixtures.json"),
    ("Plans/wsl_execution_contracts.schema.json", "Plans/wsl_execution_contract_fixtures.json"),
    ("Plans/backup_restore_system_contracts.schema.json", "Plans/backup_restore_system_contract_fixtures.json"),
    ("Plans/doctor_contracts.schema.json", "Plans/doctor_contract_fixtures.json"),
    ("Plans/egolite_retained_requirement_contracts.schema.json", "Plans/egolite_retained_requirement_contract_fixtures.json"),
    ("Plans/external_research_contracts.schema.json", "Plans/external_research_contract_fixtures.json"),
    ("Plans/final_gui_interaction_contracts.schema.json", "Plans/final_gui_interaction_contract_fixtures.json"),
    ("Plans/forge_integration_contracts.schema.json", "Plans/forge_integration_contract_fixtures.json"),
    ("Plans/forge_integration_contracts.schema.json", "Plans/gitlab_integration_fixtures.json"),
    ("Plans/forge_integration_contracts.schema.json", "Plans/azure_devops_integration_fixtures.json"),
    ("Plans/forge_integration_contracts.schema.json", "Plans/bitbucket_integration_fixtures.json"),
    ("Plans/full_thread_runtime_contracts.schema.json", "Plans/full_thread_runtime_contract_fixtures.json"),
    ("Plans/guided_tour_contracts.schema.json", "Plans/guided_tour_contract_fixtures.json"),
    ("Plans/jujutsu_integration_contracts.schema.json", "Plans/jujutsu_integration_contract_fixtures.json"),
    ("Plans/named_plan_system_contracts.schema.json", "Plans/named_plan_system_contract_fixtures.json"),
    ("Plans/plugin_package_contracts.schema.json", "Plans/plugin_package_contract_fixtures.json"),
    ("Plans/product_onboarding_contracts.schema.json", "Plans/product_onboarding_contract_fixtures.json"),
    ("Plans/project_system_contracts.schema.json", "Plans/project_system_contract_fixtures.json"),
    ("Plans/protected_auth_browser_contracts.schema.json", "Plans/protected_auth_browser_contract_fixtures.json"),
    ("Plans/release_update_contracts.schema.json", "Plans/release_update_contract_fixtures.json"),
    ("Plans/remote_access_system_contracts.schema.json", "Plans/remote_access_system_contract_fixtures.json"),
    ("Plans/section15_browser_program_contracts.schema.json", "Plans/section15_browser_program_contract_fixtures.json"),
    ("Plans/server_system_contracts.schema.json", "Plans/server_system_contract_fixtures.json"),
    ("Plans/settings_system_contracts.schema.json", "Plans/settings_system_contract_fixtures.json"),
    ("Plans/shared_runtime_command_contracts.schema.json", "Plans/shared_runtime_command_contract_fixtures.json"),
    ("Plans/source_control_contracts.schema.json", "Plans/source_control_contract_fixtures.json"),
    ("Plans/test_capture_motion_evidence_contracts.schema.json", "Plans/test_capture_motion_evidence_contract_fixtures.json"),
    ("Plans/plugin_contracts.schema.json", "Plans/plugin_contract_fixtures.json"),
    ("Plans/shared_integration_runtime.schema.json", "Plans/shared_integration_runtime_fixtures.json"),
    ("Plans/multi_account_contracts.schema.json", "Plans/multi_account_contract_fixtures.json"),
    ("Plans/testing_session_command_contracts.schema.json", "Plans/testing_session_command_contract_fixtures.json"),
    ("Plans/artifact_recording_command_contracts.schema.json", "Plans/artifact_recording_command_contract_fixtures.json"),
    ("Plans/commands_shortcuts_contracts.schema.json", "Plans/commands_shortcuts_contract_fixtures.json"),
    # 2026-09-27 wand-modules companion (ledger pldg-20260927-002-wand-back-seat-driver): the BSD
    # finding weight/dismissal fields and the DL-130 dismiss/catch-up-release request/result shapes
    # (Back_Seat_Driver.md sections 16 and 18, BSD-031, BSD-037; Commands_System.md CS-085).
    ("Plans/back_seat_driver_contracts.schema.json", "Plans/back_seat_driver_contract_fixtures.json"),
    # 2026-09-27 wand-modules companion (ledger pldg-20260927-004-wand-memory-plan-usage): the
    # cmd.chat.memory.export request and payload with pointer-only evidence and the three stored
    # verification states, and the included_teaching_ids reply fragment (assistant-memory-subsystem.md
    # AMS-051, AMS-052; Commands_System.md CS-085); the UF-104 pre-start run estimate (usage-feature.md).
    ("Plans/assistant_memory_contracts.schema.json", "Plans/assistant_memory_contract_fixtures.json"),
    ("Plans/usage_run_estimate_contracts.schema.json", "Plans/usage_run_estimate_contract_fixtures.json"),
    # 2026-09-27 wand-modules companion (ledger pldg-20260927-003-wand-scheduling, register B-SQR-09):
    # the owner schema Commands_System.md names for Scheduling_and_Quota_Resume.md, with the request/result
    # pairs of the six commands the scheduling sheets, card, manager and Plan card dispatch (SQR-013,
    # SQR-015, SQR-017). Window-create and quota-consent definitions are not authored yet.
    ("Plans/scheduling_and_quota_resume_contracts.schema.json", "Plans/scheduling_and_quota_resume_contract_fixtures.json"),
    # 2026-09-27 wand-modules companion (ledger pldg-20260927-001-wand-collab-workflows, register B-CW-29):
    # the owner schema Commands_System.md names for Collaborative_Workflows.md, with the section 12 records,
    # the completion and participant activity projections, and the request/result pairs of every
    # collaborative command, including cmd.chat_room.end and cmd.brainstorm.research_lead (CWR-018..CWR-039).
    ("Plans/collaborative_workflows_contracts.schema.json", "Plans/collaborative_workflows_contract_fixtures.json"),
    # 2026-09-27 wand-modules companion (ledgers pldg-20260927-005 and -006, DL-126): the owner schema
    # Commands_System.md names for assistant-chat-design.md, with the request/result pairs of
    # cmd.chat.goal.open_editor, cmd.chat.composer.destination.set/.clear, cmd.chat.thread.regenerate_title
    # (ACD-462, ACD-479), cmd.chat.eli5.set with on|off|inherit (UCC-175, ACD-484) and
    # cmd.chat.eli5.explain_reply (UCC-174, CS-087, ACD-484).
    ("Plans/assistant_chat_contracts.schema.json", "Plans/assistant_chat_contract_fixtures.json"),
)

# 35 -> 36 on 2026-09-27: the Back Seat Driver pair above.
# 36 -> 38 on 2026-09-27: the assistant memory and usage run estimate pairs above.
# 38 -> 39 on 2026-09-27: the scheduling and quota resume pair above.
# 39 -> 40 on 2026-09-27: the collaborative workflows pair above.
# 40 -> 41 on 2026-09-27: the assistant chat pair above.
EXPECTED_CONTRACT_PAIR_COUNT = 40

EXPANSION_SCHEMA_REL = "Plans/shared_integration_runtime_expansion_contracts.schema.json"
EXPANSION_FIXTURE_REL = "Plans/shared_integration_runtime_expansion_fixtures.json"
EGOLITE_SCHEMA_REL = "Plans/egolite_retained_requirement_contracts.schema.json"
SOURCE_CONTROL_SCHEMA_REL = "Plans/source_control_contracts.schema.json"
SOURCE_GRAPH_SCHEMA_ID = "pm.source_control.source_graph_projection.v1"
JUJUTSU_SCHEMA_REL = "Plans/jujutsu_integration_contracts.schema.json"

# JJI-008 names the layouts and the pointer chain each one implies.  The
# closure and the drill both resolve the same chain, so the requirement is a
# property of the layout, not of which record carries it.
JUJUTSU_LAYOUT_REQUIRED_POINTER_KINDS = {
    "colocated": frozenset({"jj_repo_pointer", "store_git_target", "git_commondir"}),
    "non_colocated": frozenset({"jj_repo_pointer", "store_git_target"}),
    "shared_multi_workspace": frozenset(
        {"jj_repo_pointer", "store_git_target", "git_commondir", "workspace_gitdir_link"}
    ),
}

# JJI-008: dependency objects are persisted before any referring head is
# published, and activation markers are written last.
JUJUTSU_DEPENDENCY_MATERIALIZATION_STEPS = frozenset({"dependency_objects", "workspace_files"})
JUJUTSU_HEAD_MATERIALIZATION_STEPS = frozenset({"operation_heads", "activation_markers"})

# These reviewed pairs use a command-oriented fixture protocol.  Support is
# deliberately path-bound; another pack cannot opt in by imitating field names.
AUTHORED_COMMAND_PAIR_CONTRACTS = {
    "Plans/testing_session_command_contracts.schema.json": {
        "fixture": "Plans/testing_session_command_contract_fixtures.json",
        "request_mode": "template_patch",
        "implicit_runtime_schema_id_policy": None,
    },
    "Plans/artifact_recording_command_contracts.schema.json": {
        "fixture": "Plans/artifact_recording_command_contract_fixtures.json",
        "request_mode": "template_patch",
        "implicit_runtime_schema_id_policy": None,
    },
    "Plans/plugin_contracts.schema.json": {
        "fixture": "Plans/plugin_contract_fixtures.json",
        "request_mode": "inline_instance",
        "implicit_runtime_schema_id_policy": "aggregate_plus_record_kind",
    },
    "Plans/shared_integration_runtime.schema.json": {
        "fixture": "Plans/shared_integration_runtime_fixtures.json",
        "request_mode": "inline_instance",
        "implicit_runtime_schema_id_policy": "aggregate_plus_record_kind",
    },
    "Plans/multi_account_contracts.schema.json": {
        "fixture": "Plans/multi_account_contract_fixtures.json",
        "request_mode": "template_patch",
        "implicit_runtime_schema_id_policy": None,
    },
}

ALLOWED_SCHEMA_HOST = "puppetmaster.local"
FIXTURE_LIST_KEYS = {"valid", "positive", "valid_cases", "invalid", "negative", "negative_cases", "pairwise_invalid", "negative_mutations"}
IDENTITY_STOPWORDS = {
    "action", "command", "contract", "context", "decision", "descriptor", "envelope",
    "integration", "operation", "projection", "record", "request", "result", "runtime",
    "schema", "state", "system",
}

SERVER_REMOTE_OWNER_CHECKS = {
    "Plans/server_system_contracts.schema.json": {
        "fixture": "Plans/server_system_contract_fixtures.json",
        "owner_doc": "Plans/Server_System.md",
        "command_prefix": "cmd.server.",
        "primary_count": 26,
        "retired_schema": "Plans/server_contracts.schema.json",
        "retired_fixture": "Plans/server_contract_fixtures.json",
    },
    "Plans/remote_access_system_contracts.schema.json": {
        "fixture": "Plans/remote_access_system_contract_fixtures.json",
        "owner_doc": "Plans/Remote_Access_System.md",
        "command_prefix": "cmd.remote_access.",
        "primary_count": 44,
        "retired_schema": "Plans/remote_access_contracts.schema.json",
        "retired_fixture": "Plans/remote_access_contract_fixtures.json",
        # DL-259 exercises both owner roles and generated Caddy configuration
        # without replacing any of the 44 required primary-command cases.
        "additional_payload_cases": {
            "DL259.native_client.setup_request": "cmd.remote_access.tailscale.setup.start",
            "DL259.Caddy.cmd.remote_access.proxy.preview": "cmd.remote_access.proxy.preview",
            "DL259.Caddy.cmd.remote_access.proxy.generate": "cmd.remote_access.proxy.generate",
        },
    },
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def pointer_set(document: Any, pointer: str, replacement: Any) -> Any:
    result = copy.deepcopy(document)
    if pointer == "":
        return copy.deepcopy(replacement)
    if not pointer.startswith("/"):
        raise ValueError("json_pointer_must_start_with_slash")
    parts = [part.replace("~1", "/").replace("~0", "~") for part in pointer[1:].split("/")]
    current = result
    for part in parts[:-1]:
        current = current[int(part)] if isinstance(current, list) else current[part]
    leaf = parts[-1]
    if isinstance(current, list):
        current[int(leaf)] = copy.deepcopy(replacement)
    else:
        current[leaf] = copy.deepcopy(replacement)
    return result


def dotted_patch(document: Any, patch: dict[str, Any], *, require_existing: bool = False) -> Any:
    result = copy.deepcopy(document)
    for dotted, replacement in patch.items():
        if not isinstance(dotted, str) or not dotted or any(not part for part in dotted.split(".")):
            raise ValueError("invalid_dotted_patch_path")
        parts = dotted.split(".")
        current = result
        for part in parts[:-1]:
            current = current[int(part)] if isinstance(current, list) else current[part]
        leaf = parts[-1]
        if isinstance(current, list):
            index = int(leaf)
            if require_existing and not 0 <= index < len(current):
                raise IndexError(index)
            current[index] = copy.deepcopy(replacement)
        else:
            if require_existing and leaf not in current:
                raise KeyError(leaf)
            current[leaf] = copy.deepcopy(replacement)
    return result


def remove_paths(document: Any, paths: list[str]) -> Any:
    result = copy.deepcopy(document)
    for dotted in paths:
        parts = dotted.split(".")
        current = result
        for part in parts[:-1]:
            current = current[int(part)] if isinstance(current, list) else current[part]
        leaf = parts[-1]
        if isinstance(current, list):
            del current[int(leaf)]
        else:
            current.pop(leaf, None)
    return result


def root_definition_names(schema: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for branch in schema.get("oneOf", []):
        ref = branch.get("$ref") if isinstance(branch, dict) else None
        if isinstance(ref, str) and ref.startswith("#/$defs/"):
            names.append(ref.removeprefix("#/$defs/"))
    return names


def const_fingerprint(definition: dict[str, Any]) -> dict[str, Any]:
    props = definition.get("properties", {}) if isinstance(definition, dict) else {}
    # action_id consts discriminate closed local-action request/response
    # families that share one schema_id/record_kind (Commands & Shortcuts).
    discriminator_keys = {"schema_id", "record_kind", "manifest_kind", "kind", "type", "action_id"}
    return {
        key: value["const"]
        for key, value in props.items()
        if key in discriminator_keys and isinstance(value, dict) and "const" in value
    }


def select_definition(schema: dict[str, Any], case: dict[str, Any], value: Any, *, require_valid: bool) -> tuple[str, dict[str, Any]]:
    defs = schema.get("$defs", {})
    explicit = case.get("definition")
    schema_ref = case.get("schema_ref")
    if explicit is None and isinstance(schema_ref, str) and schema_ref.startswith("#/$defs/"):
        explicit = schema_ref.removeprefix("#/$defs/")
    if explicit is not None:
        if explicit == "<root>" and not root_definition_names(schema):
            return "<root>", schema
        if explicit not in defs:
            raise ValueError(f"unknown_definition:{explicit}")
        return explicit, {"$ref": f"#/$defs/{explicit}"}

    if case.get("expected_failure") == "no_matching_closed_record":
        return "<root>", schema

    candidates = root_definition_names(schema)
    if not candidates:
        return "<root>", schema
    validators = [(name, Draft202012Validator({**schema, "$ref": f"#/$defs/{name}"})) for name in candidates]
    passing = [name for name, validator in validators if validator.is_valid(value)]
    if require_valid:
        if len(passing) != 1:
            raise ValueError(f"positive_definition_match_count:{len(passing)}:{','.join(passing)}")
        return passing[0], {"$ref": f"#/$defs/{passing[0]}"}

    # Invalid instances ordinarily match zero complete definitions.  Select the
    # intended closed record from its discriminator constants, then required-key
    # overlap.  A tie is an ambiguity and fails rather than guessing.
    scored: list[tuple[int, int, str]] = []
    value_keys = set(value) if isinstance(value, dict) else set()
    for name in candidates:
        definition = defs.get(name, {})
        fingerprint = const_fingerprint(definition)
        discriminator_matches = sum(1 for key, expected in fingerprint.items() if isinstance(value, dict) and value.get(key) == expected)
        discriminator_conflicts = sum(1 for key, expected in fingerprint.items() if isinstance(value, dict) and key in value and value[key] != expected)
        required_overlap = len(set(definition.get("required", [])) & value_keys)
        scored.append((discriminator_matches * 1000 - discriminator_conflicts * 1000 + required_overlap, discriminator_matches, name))
    scored.sort(reverse=True)
    if not scored or (len(scored) > 1 and scored[0][:2] == scored[1][:2]):
        raise ValueError("negative_definition_ambiguous")
    return scored[0][2], {"$ref": f"#/$defs/{scored[0][2]}"}


def select_negative_definition(
    schema: dict[str, Any],
    case: dict[str, Any],
    value: Any,
    selected_by_name: dict[str, str],
) -> tuple[str, dict[str, Any]]:
    if "definition" not in case and "schema_ref" not in case:
        base_name = case.get("base_valid", case.get("left_valid"))
        if base_name in selected_by_name:
            case = {**case, "definition": selected_by_name[base_name]}
    return select_definition(schema, case, value, require_valid=False)


def validator_for(
    schema: dict[str, Any],
    selected: dict[str, Any],
    registry: Registry,
) -> Draft202012Validator:
    if selected is schema:
        return Draft202012Validator(schema, registry=registry)
    # Keep the definitions and schema identity for local-reference resolution,
    # but replace (rather than combine with) the aggregate root applicators.
    definition_schema = {
        key: value
        for key, value in schema.items()
        if key not in {"oneOf", "anyOf", "allOf", "type", "properties", "required", "additionalProperties"}
    }
    definition_schema.update(selected)
    return Draft202012Validator(definition_schema, registry=registry)


def offline_schema_registry() -> Registry:
    """Register every closed-manifest schema by $id; never retrieve remotely."""

    # The refresh adds exact app sibling/source and path-URI references. The
    # shared corpus resolves those resources offline without promoting nested
    # historical banks or widening this gate's authored fixture denominator.
    from pm_projects_refresh_contracts import Corpus
    registry = Corpus(ROOT).registry
    for schema_rel, _ in CONTRACT_PAIRS:
        schema = load_json(ROOT / schema_rel)
        schema_uri = schema.get("$id")
        if isinstance(schema_uri, str) and schema_uri:
            registry = registry.with_resource(schema_uri, Resource.from_contents(schema))
    expansion_schema = load_json(ROOT / EXPANSION_SCHEMA_REL)
    expansion_uri = expansion_schema.get("$id")
    if not isinstance(expansion_uri, str) or not expansion_uri:
        raise ValueError("shared integration expansion schema has no canonical $id")
    registry = registry.with_resource(expansion_uri, Resource.from_contents(expansion_schema))
    return registry


def validate_project_policy_saves(
    spec: dict[str, Any], command: dict[str, Any], schema: dict[str, Any], registry: Registry,
) -> tuple[list[dict[str, Any]], Counter[str]]:
    from pm_projects_refresh_contracts import allowed_computers_after_confirmation

    validators = {
        field: validator_for(schema, {"$ref": f"#/$defs/{command[f'{field}_schema_def']}"}, registry)
        for field in ("request", "result", "error", "permission")
    }

    def settles_request(field: str, settlement: dict[str, Any], request: dict[str, Any]) -> bool:
        return (validators[field].is_valid(settlement)
                and settlement["command_id"] == request["command_id"]
                and settlement["request_id"] == request["request_id"]
                and settlement["return_settlement"]["return_context_ref"] == request["return_context_ref"])

    def check_cross_command_control(
        case: dict[str, Any], field: str, settlement: dict[str, Any], request: dict[str, Any],
    ) -> None:
        if "cross_command_patch" not in case:
            return
        patch = case["cross_command_patch"]
        if patch.keys() != {"command_id", "action", "sole_handler_target"}:
            raise ValueError("the cross-command control must replace only the command identity")
        control = dotted_patch(settlement, patch, require_existing=True)
        if not validators[field].is_valid(control) or settles_request(field, control, request):
            raise ValueError(f"the schema-valid cross-command {field} must be refused")
        cross_command_controls[field] += 1

    placement = load_json(ROOT / "Plans/work_placement_policy_fixtures.json")
    placement_cases = {case["case_id"]: case for case in placement["projects_refresh_cases"]}
    binding = spec["current_binding"]
    findings: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    refusals: Counter[str] = Counter()
    cross_command_controls: Counter[str] = Counter()
    choices: list[str] = []
    starting_ids: set[tuple[str, ...]] = set()
    effective_refs: set[str] = set()
    for case in spec["cases"]:
        counts["project_policy_save_cases_checked"] += 1
        try:
            request = remove_paths(
                dotted_patch(command["request"], case.get("request_patch", {})),
                case.get("request_remove", []),
            )
            refusal = None
            if not validators["request"].is_valid(request) or request["command_id"] != command["command_id"]:
                refusal = "invalid_request"
            elif (request["target_refs"]["project_topology_ref"] != binding["project_topology_ref"]
                  or request["project_policy"]["project_id"] != binding["project_id"]):
                refusal = "identity_mismatch"
            elif (request["expected_owner_generation"] != binding["policy_generation"]
                  or request["expected_topology_generation"] != binding["topology_generation"]):
                refusal = "stale_generation"
            else:
                permission = dotted_patch(command["permission"], case.get("permission_patch", {}), require_existing=True)
                if (not validators["permission"].is_valid(permission)
                        or permission["decision"] != "admitted"
                        or permission["command_id"] != request["command_id"]
                        or permission["permission_snapshot_ref"] != request["permission_snapshot_ref"]
                        or permission["required_scopes"] != ["scope:project_topology:execution_policy_set"]):
                    refusal = "permission_denied"

            if "error_patch" in case:
                error = dotted_patch(command["error"], case["error_patch"], require_existing=True)
                if (not settles_request("error", error, request) or error["code"] != refusal
                        or error["effect_state"] != "known_not_applied"):
                    raise ValueError("refusal did not settle the exact request without effects")
                check_cross_command_control(case, "error", error, request)
                refusals[case["id"]] += 1
                counts["project_policy_save_refusals_verified"] += 1
                continue

            if refusal is not None:
                raise ValueError(f"expected a settled save, got {refusal}")
            result = dotted_patch(command["result"], case.get("result_patch", {}), require_existing=True)
            readback = case["readback"]
            if (not settles_request("result", result, request) or result["outcome"] != "succeeded"
                    or result["operation_generation"] != result["observed_operation_generation"]
                    or result["invocation_id"] != request["invocation_id"]
                    or result["requested_state"] != case["requested_state_ref"]
                    or result["effective_state"] != readback["state_ref"]
                    or result["owner_generation"] != readback["policy_generation"]
                    or result["topology_generation"] != readback["topology_generation"]
                    or readback["policy_generation"] <= binding["policy_generation"]
                    or readback["topology_generation"] < binding["topology_generation"]):
                raise ValueError("settlement did not identify the reviewed request and committed revision")
            check_cross_command_control(case, "result", result, request)

            placement_case = placement_cases[readback["placement_case_id"]]
            saved = placement_case["record"]
            if saved != request["project_policy"]:
                raise ValueError("the policy read back differs from the exact reviewed value")
            later_computer = placement_case["later_computer"]
            if (not later_computer["verified_confirmation_with_current_authority"]
                    or later_computer["id"] in saved["allowed_computers"]
                    or allowed_computers_after_confirmation(saved, later_computer)
                    != case["expected_allowed_after_confirmation"]):
                raise ValueError("verified later Computer membership differs from the expected result")
            choices.append(saved["allowed_computers_policy"])
            starting_ids.add(tuple(saved["allowed_computers"]))
            effective_refs.add(readback["state_ref"])
            counts["project_policy_save_readbacks_verified"] += 1
        except (KeyError, TypeError, ValueError) as exc:
            findings.append({"code": "project_policy_save_fixture_failed", "case": case.get("id"), "detail": str(exc)})

    if (sorted(choices) != ["all_my_computers", "explicit"] or len(effective_refs) != 2
            or len(starting_ids) != 1 or len(next(iter(starting_ids))) != 2):
        findings.append({"code": "project_policy_save_choice_pair_missing"})
    required_refusals = Counter((
        "project_policy_permission_denied_refused",
        "project_policy_missing_value_refused",
        "project_policy_missing_computers_choice_refused",
        "project_policy_unknown_computers_choice_refused",
        "project_policy_generic_computers_choice_refused",
        "project_policy_wrong_project_refused",
        "project_policy_stale_policy_generation_refused",
        "project_policy_stale_topology_generation_refused",
    ))
    if refusals != required_refusals:
        findings.append({
            "code": "project_policy_save_refusal_coverage",
            "missing": dict(required_refusals - refusals),
            "extra": dict(refusals - required_refusals),
        })
    if cross_command_controls != {"result": 1, "error": 1}:
        findings.append({"code": "project_policy_save_cross_command_coverage", "actual": dict(cross_command_controls)})
    counts["project_policy_cross_command_controls_verified"] = cross_command_controls.total()
    return findings, counts


def validate_expansion_fixture_pack(registry: Registry) -> tuple[list[dict[str, Any]], Counter[str]]:
    """Validate the DRY expansion owner and every owner-local compatibility ref."""

    findings: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    try:
        schema = load_json(ROOT / EXPANSION_SCHEMA_REL)
        fixtures = load_json(ROOT / EXPANSION_FIXTURE_REL)
        Draft202012Validator.check_schema(schema)
    except (OSError, json.JSONDecodeError, SchemaError, ValueError) as exc:
        return ([{"code": "expansion_pack_unreadable", "detail": str(exc)}], counts)

    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        findings.append({"code": "expansion_wrong_or_missing_metaschema", "schema": EXPANSION_SCHEMA_REL})
    if fixtures.get("contract_schema_id") != schema.get("x-schema-id"):
        findings.append({
            "code": "expansion_fixture_schema_id_mismatch",
            "expected": schema.get("x-schema-id"),
            "actual": fixtures.get("contract_schema_id"),
        })

    command_cases = fixtures.get("command_cases")
    local_cases = fixtures.get("local_action_cases")
    alias_cases = fixtures.get("alias_cases")
    negative_cases = fixtures.get("negative_fixtures")
    lists = {
        "command_cases": command_cases,
        "local_action_cases": local_cases,
        "alias_cases": alias_cases,
        "negative_fixtures": negative_cases,
    }
    for name, value in lists.items():
        if not isinstance(value, list):
            findings.append({"code": "expansion_fixture_list_missing", "list": name})
    if findings:
        return findings, counts

    assert isinstance(command_cases, list)
    assert isinstance(local_cases, list)
    assert isinstance(alias_cases, list)
    assert isinstance(negative_cases, list)
    expected_lengths = {"command_cases": 44, "local_action_cases": 14, "alias_cases": 36}
    for name, expected in expected_lengths.items():
        actual = len(lists[name])
        if actual != expected:
            findings.append({"code": "expansion_fixture_cardinality", "list": name, "expected": expected, "actual": actual})
    expected_count_fields = {
        "new_commands": 44,
        "typed_local_ui_actions": 14,
        "approved_aliases": 36,
        "total_rows": 94,
        "command_disabled_reason_records": 44,
    }
    for field, expected in expected_count_fields.items():
        if fixtures.get("counts", {}).get(field) != expected:
            findings.append({"code": "expansion_fixture_count_metadata", "field": field, "expected": expected, "actual": fixtures.get("counts", {}).get(field)})
    for field, expected in (("x-command-count", 44), ("x-local-action-count", 14), ("x-alias-count", 36)):
        if schema.get(field) != expected:
            findings.append({"code": "expansion_schema_count_metadata", "field": field, "expected": expected, "actual": schema.get(field)})

    owner_schemas: dict[str, dict[str, Any]] = {}
    for owner_rel in (
        "Plans/protected_auth_browser_contracts.schema.json",
        "Plans/shared_integration_runtime.schema.json",
        "Plans/shared_runtime_command_contracts.schema.json",
    ):
        owner_schemas[owner_rel] = load_json(ROOT / owner_rel)

    def accepts(target_schema: dict[str, Any], definition_name: str, instance: Any) -> bool:
        if definition_name not in target_schema.get("$defs", {}):
            return False
        selected = {"$ref": f"#/$defs/{definition_name}"}
        return validator_for(target_schema, selected, registry).is_valid(instance)

    family_defs = {
        "integration_credential": "IntegrationCredential",
        "execution_topology": "ExecutionTopology",
        "installation_ownership": "InstallationOwnership",
        "project_topology": "ProjectTopology",
    }
    family_owners = {
        "integration_credential": "Plans/shared_integration_runtime.schema.json",
        "execution_topology": "Plans/shared_runtime_command_contracts.schema.json",
        "project_topology": "Plans/shared_runtime_command_contracts.schema.json",
    }
    command_ids: list[str] = []
    command_rows: list[int] = []
    record_fields = (
        ("request", "CommandRequest"),
        ("result", "CommandResult"),
        ("error", "CommandError"),
        ("availability", "CommandAvailability"),
        ("disabled_reason", "CommandDisabledReason"),
        ("permission", "PermissionDecision"),
    )
    for case in command_cases:
        if not isinstance(case, dict):
            findings.append({"code": "expansion_command_case_not_object"})
            continue
        family = case.get("schema_family")
        prefix = family_defs.get(str(family))
        command_id = case.get("command_id")
        row_index = case.get("row_index")
        if not isinstance(prefix, str):
            findings.append({"code": "expansion_unknown_command_family", "family": family, "command_id": command_id})
            continue
        if isinstance(command_id, str):
            command_ids.append(command_id)
        if isinstance(row_index, int):
            command_rows.append(row_index)
        for record_field, suffix in record_fields:
            definition_name = prefix + suffix
            metadata_field = (
                "permission_schema_def" if record_field == "permission" else f"{record_field}_schema_def"
            )
            if case.get(metadata_field) != definition_name:
                findings.append({"code": "expansion_command_definition_metadata", "command_id": command_id, "field": metadata_field, "expected": definition_name, "actual": case.get(metadata_field)})
            instance = case.get(record_field)
            counts["expansion_command_records_checked"] += 1
            if accepts(schema, definition_name, instance):
                counts["expansion_command_records_valid"] += 1
            else:
                findings.append({"code": "expansion_command_record_invalid", "command_id": command_id, "definition": definition_name})
            owner_rel = family_owners.get(str(family))
            if owner_rel is not None:
                counts["owner_compat_command_records_checked"] += 1
                if accepts(owner_schemas[owner_rel], definition_name, instance):
                    counts["owner_compat_command_records_valid"] += 1
                else:
                    findings.append({"code": "owner_compat_command_record_invalid", "owner_schema": owner_rel, "command_id": command_id, "definition": definition_name})

        if command_id == "cmd.project.execution_policy.set":
            try:
                policy_findings, policy_counts = validate_project_policy_saves(
                    fixtures["project_policy_save_cases"], case, schema, registry,
                )
            except (KeyError, OSError, TypeError, ValueError) as exc:
                policy_findings, policy_counts = [{"code": "project_policy_save_fixtures_invalid", "detail": str(exc)}], Counter()
            findings.extend(policy_findings)
            counts.update(policy_counts)

    if len(command_ids) != len(set(command_ids)):
        findings.append({"code": "expansion_duplicate_command_ids"})
    if len(command_rows) != len(set(command_rows)):
        findings.append({"code": "expansion_duplicate_command_row_indices"})
    schema_command_ids: set[str] = set()
    for prefix in family_defs.values():
        schema_command_ids.update(schema["$defs"][prefix + "CommandIdentity"]["properties"]["command_id"]["enum"])
    if set(command_ids) != schema_command_ids:
        findings.append({"code": "expansion_command_inventory_mismatch", "missing": sorted(schema_command_ids - set(command_ids)), "extra": sorted(set(command_ids) - schema_command_ids)})

    def local_owner(action_id: str) -> tuple[str, str] | None:
        if action_id.startswith("ui.auth_session."):
            return "Plans/protected_auth_browser_contracts.schema.json", "ProtectedAuthLocalAction"
        if action_id.startswith("ui.credential_"):
            return "Plans/shared_integration_runtime.schema.json", "IntegrationCredentialLocalAction"
        if action_id.startswith("ui.execution_"):
            return "Plans/shared_runtime_command_contracts.schema.json", "ExecutionTopologyLocalAction"
        if action_id.startswith("ui.project."):
            return "Plans/shared_runtime_command_contracts.schema.json", "ProjectTopologyLocalAction"
        if action_id.startswith("ui.installation.") or action_id.startswith("ui.tool_package."):
            return "Plans/shared_runtime_command_contracts.schema.json", "InstallationLocalAction"
        return None

    local_action_ids: list[str] = []
    local_packet_tokens: list[str] = []
    local_rows: list[int] = []
    for case in local_cases:
        if not isinstance(case, dict):
            findings.append({"code": "expansion_local_case_not_object"})
            continue
        action_id = case.get("action_id")
        packet_token = case.get("packet_token")
        row_index = case.get("row_index")
        if isinstance(action_id, str):
            local_action_ids.append(action_id)
        if isinstance(packet_token, str):
            local_packet_tokens.append(packet_token)
        if isinstance(row_index, int):
            local_rows.append(row_index)
        mapping = local_owner(str(action_id))
        if mapping is None:
            findings.append({"code": "expansion_local_owner_missing", "action_id": action_id})
            continue
        owner_rel, owner_prefix = mapping
        for record_field, source_definition, owner_suffix in (
            ("request", "SIRLocalActionRequest", "Request"),
            ("result", "SIRLocalActionResult", "Result"),
        ):
            instance = case.get(record_field)
            counts["expansion_local_records_checked"] += 1
            if accepts(schema, source_definition, instance):
                counts["expansion_local_records_valid"] += 1
            else:
                findings.append({"code": "expansion_local_record_invalid", "action_id": action_id, "definition": source_definition})
            owner_definition = owner_prefix + owner_suffix
            counts["owner_local_records_checked"] += 1
            if accepts(owner_schemas[owner_rel], owner_definition, instance):
                counts["owner_local_records_valid"] += 1
            else:
                findings.append({"code": "owner_local_record_invalid", "owner_schema": owner_rel, "action_id": action_id, "definition": owner_definition})

    if len(local_action_ids) != len(set(local_action_ids)) or len(local_packet_tokens) != len(set(local_packet_tokens)):
        findings.append({"code": "expansion_duplicate_local_identity"})
    if len(local_rows) != len(set(local_rows)):
        findings.append({"code": "expansion_duplicate_local_row_indices"})
    local_base = schema["$defs"]["SIRLocalActionRequest"]["allOf"][0]["properties"]
    if set(local_action_ids) != set(local_base["action_id"]["enum"]):
        findings.append({"code": "expansion_local_action_inventory_mismatch"})
    if set(local_packet_tokens) != set(local_base["packet_token"]["enum"]):
        findings.append({"code": "expansion_local_packet_inventory_mismatch"})

    alias_inputs: list[str] = []
    for case in alias_cases:
        if not isinstance(case, dict):
            findings.append({"code": "expansion_alias_case_not_object"})
            continue
        instance = case.get("normalization")
        if isinstance(instance, dict) and isinstance(instance.get("packet_alias"), str):
            alias_inputs.append(instance["packet_alias"])
        counts["expansion_alias_records_checked"] += 1
        if accepts(schema, "SIRAliasNormalization", instance):
            counts["expansion_alias_records_valid"] += 1
        else:
            findings.append({"code": "expansion_alias_record_invalid", "row_index": case.get("row_index")})
    alias_base = schema["$defs"]["SIRAliasNormalization"]["allOf"][0]["properties"]["packet_alias"]["enum"]
    if len(alias_inputs) != len(set(alias_inputs)) or set(alias_inputs) != set(alias_base):
        findings.append({"code": "expansion_alias_inventory_mismatch"})

    for case in negative_cases:
        if not isinstance(case, dict):
            findings.append({"code": "expansion_negative_case_not_object"})
            continue
        owner_rel = case.get("owner_schema")
        target_schema = owner_schemas.get(owner_rel, schema)
        definition_name = case.get("schema_def")
        counts["expansion_negative_records_checked"] += 1
        if not isinstance(definition_name, str) or accepts(target_schema, definition_name, case.get("record")):
            findings.append({"code": "expansion_negative_record_accepted", "case": case.get("id"), "definition": definition_name, "owner_schema": owner_rel or EXPANSION_SCHEMA_REL})
        else:
            counts["expansion_negative_records_rejected"] += 1

    counts["expansion_fixture_packs"] = 1
    counts["expansion_metaschemas_valid"] = 1
    return findings, counts


def fixture_pack_id(fixtures: dict[str, Any]) -> str | None:
    for key in ("fixture_id", "schema_id"):
        value = fixtures.get(key)
        if isinstance(value, str) and ("fixture" in value or "fixtures" in value):
            return value
    return None


def legacy_positive_cases(fixtures: dict[str, Any]) -> list[dict[str, Any]]:
    positives: list[dict[str, Any]] = []
    positives.extend(fixtures.get("valid", []))
    positives.extend(fixtures.get("positive", []))
    positives.extend(fixtures.get("valid_cases", []))
    if "positive_instance" in fixtures:
        positives.append({"name": "positive_instance", "instance": fixtures["positive_instance"]})
    return positives


def ensure_unique_case_names(cases: list[dict[str, Any]], *, label: str) -> None:
    names = [str(case.get("name", case.get("case_id", "unnamed"))) for case in cases]
    duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate_{label}_case_names:{','.join(duplicates)}")


def normalize_authored_case(case: dict[str, Any], value: Any, *, group: str) -> dict[str, Any]:
    target_def = case.get("target_def")
    if not isinstance(target_def, str) or not target_def:
        raise ValueError(f"{group}_target_def_missing")
    name = case.get("name", case.get("case_id"))
    if not isinstance(name, str) or not name:
        raise ValueError(f"{group}_case_name_missing")
    normalized = copy.deepcopy(case)
    normalized["definition"] = target_def
    normalized["instance"] = copy.deepcopy(value)
    normalized["_fixture_group"] = group
    return normalized


def authored_positive_cases(fixtures: dict[str, Any], *, request_mode: str) -> list[dict[str, Any]]:
    request_cases = fixtures.get("request_cases")
    other_positive_cases = fixtures.get("other_positive_cases")
    negative_cases = fixtures.get("negative_cases")
    coverage = fixtures.get("coverage")
    ignored_legacy_lists = sorted(
        (set(fixtures) & (FIXTURE_LIST_KEYS | {"positive_instance"})) - {"negative_cases"}
    )
    if ignored_legacy_lists:
        raise ValueError(f"authored_envelope_contains_ignored_legacy_lists:{','.join(ignored_legacy_lists)}")
    if not isinstance(request_cases, list) or not isinstance(other_positive_cases, list):
        raise ValueError("authored_positive_case_lists_missing")
    if not isinstance(negative_cases, list) or not isinstance(coverage, dict):
        raise ValueError("authored_negative_or_coverage_envelope_missing")

    template = fixtures.get("request_template")
    if request_mode == "template_patch":
        if not isinstance(template, dict) or not isinstance(fixtures.get("fixture_format"), str):
            raise ValueError("template_patch_envelope_missing")
    elif request_mode == "inline_instance":
        if "request_template" in fixtures:
            raise ValueError("inline_instance_envelope_has_template")
    else:
        raise ValueError(f"unknown_authored_request_mode:{request_mode}")

    positives: list[dict[str, Any]] = []
    for case in request_cases:
        if not isinstance(case, dict):
            raise ValueError("request_case_not_object")
        if request_mode == "inline_instance":
            if "instance" not in case or any(
                key in case for key in ("patch", "base_positive_case", "base_valid", "remove", "record", "value")
            ):
                raise ValueError("inline_request_case_recipe_invalid")
            value = case["instance"]
        else:
            patch = case.get("patch")
            if not isinstance(patch, dict) or any(
                key in case for key in ("instance", "base_positive_case", "base_valid", "remove", "record", "value")
            ):
                raise ValueError("template_request_case_recipe_invalid")
            value = dotted_patch(template, patch, require_existing=True)
        positives.append(normalize_authored_case(case, value, group="request_cases"))

    for case in other_positive_cases:
        if not isinstance(case, dict) or "instance" not in case or any(
            key in case for key in ("patch", "base_positive_case", "base_valid", "remove", "record", "value")
        ):
            raise ValueError("other_positive_case_recipe_invalid")
        positives.append(normalize_authored_case(case, case["instance"], group="other_positive_cases"))

    ensure_unique_case_names(positives, label="positive")
    return positives


def authored_invalid_cases(fixtures: dict[str, Any]) -> list[dict[str, Any]]:
    raw_cases = fixtures.get("negative_cases")
    if not isinstance(raw_cases, list):
        raise ValueError("authored_negative_cases_missing")
    invalids: list[dict[str, Any]] = []
    for case in raw_cases:
        if not isinstance(case, dict):
            raise ValueError("negative_case_not_object")
        has_instance = "instance" in case
        has_base = "base_positive_case" in case
        if has_instance == has_base:
            raise ValueError("negative_case_recipe_must_be_exactly_one_of_instance_or_base_positive_case")
        if has_instance and any(key in case for key in ("patch", "remove", "base_valid", "record", "value")):
            raise ValueError("negative_inline_case_recipe_invalid")
        if has_base and not isinstance(case.get("patch"), dict) and not isinstance(case.get("remove"), list):
            raise ValueError("negative_base_case_requires_patch_or_remove")
        if has_base and (not isinstance(case["base_positive_case"], str) or not case["base_positive_case"]):
            raise ValueError("negative_base_positive_case_name_invalid")
        if has_base and any(key in case for key in ("base_valid", "record", "value")):
            raise ValueError("negative_base_case_recipe_invalid")
        if "remove" in case and (
            not isinstance(case["remove"], list)
            or any(not isinstance(path, str) or not path for path in case["remove"])
        ):
            raise ValueError("negative_remove_paths_invalid")
        normalized = copy.deepcopy(case)
        normalized["definition"] = case.get("target_def")
        if not isinstance(normalized["definition"], str) or not normalized["definition"]:
            raise ValueError("negative_target_def_missing")
        if has_base:
            normalized["base_valid"] = case["base_positive_case"]
        invalids.append(normalized)
    ensure_unique_case_names(invalids, label="negative")
    return invalids


def effective_runtime_schema_id_policy(schema_rel: str, schema: dict[str, Any]) -> str | None:
    declared = schema.get("x-runtime-schema-id-policy")
    if declared is not None:
        return declared
    config = AUTHORED_COMMAND_PAIR_CONTRACTS.get(schema_rel, {})
    return config.get("implicit_runtime_schema_id_policy")



def closed_action_family_is_disjoint(schema: dict[str, Any], members: list[tuple[str, str | None]]) -> bool:
    """Explicit action-family policy; expand closed discriminators and reject overlap."""
    if schema.get("x-runtime-schema-id-policy") != "aggregate_plus_record_kind_and_action_id":
        return False
    seen = set()
    defs = schema.get("$defs", {})
    for name, kind in members:
        definition = defs.get(name, {})
        if not isinstance(kind, str) or not kind or not {"schema_id", "record_kind", "action_id"}.issubset(definition.get("required", [])):
            return False
        node = definition.get("properties", {}).get("action_id", {})
        visited = set()
        while isinstance(node, dict) and "$ref" in node:
            ref = node["$ref"]
            if not isinstance(ref, str) or not ref.startswith("#/$defs/") or ref in visited:
                return False
            visited.add(ref)
            node = defs.get(ref.removeprefix("#/$defs/"))
        if not isinstance(node, dict):
            return False
        actions = [node["const"]] if "const" in node else node.get("enum")
        if not isinstance(actions, list) or not actions or any(not isinstance(a, str) or not a for a in actions):
            return False
        for action in actions:
            key = (kind, action)
            if key in seen:
                return False
            seen.add(key)
    return True

def command_ids_from_request_definitions(schema: dict[str, Any]) -> set[str]:
    defs = schema.get("$defs", {})
    command_ids: set[str] = set()
    for name in root_definition_names(schema):
        if not name.endswith("CommandRequest"):
            continue
        node = defs.get(name, {}).get("properties", {}).get("command_id", {})
        if isinstance(node, dict) and isinstance(node.get("$ref"), str) and node["$ref"].startswith("#/$defs/"):
            node = defs.get(node["$ref"].removeprefix("#/$defs/"), {})
        if isinstance(node, dict) and isinstance(node.get("const"), str):
            command_ids.add(node["const"])
        if isinstance(node, dict) and isinstance(node.get("enum"), list):
            command_ids.update(value for value in node["enum"] if isinstance(value, str))
    return command_ids


def validate_authored_command_coverage(
    schema_rel: str,
    fixture_rel: str,
    schema: dict[str, Any],
    fixtures: dict[str, Any],
    positives: list[dict[str, Any]],
    invalids: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    coverage = fixtures.get("coverage", {})
    expected = coverage.get("exact_command_ids")
    if not isinstance(expected, list) or not expected or any(not isinstance(value, str) for value in expected):
        return [{"code": "authored_exact_command_inventory_missing", "fixture": fixture_rel}]
    if len(expected) != len(set(expected)):
        findings.append({"code": "authored_exact_command_inventory_duplicate", "fixture": fixture_rel})
    expected_set = set(expected)
    schema_ids = command_ids_from_request_definitions(schema)
    if schema_ids != expected_set:
        findings.append({"code": "authored_schema_command_inventory_mismatch", "schema": schema_rel, "missing": sorted(expected_set - schema_ids), "extra": sorted(schema_ids - expected_set)})

    primary_requests = [case for case in positives if case.get("_fixture_group") == "request_cases"]
    request_ids = Counter(
        case.get("instance", {}).get("command_id")
        for case in primary_requests
        if isinstance(case.get("instance"), dict)
    )
    results = [
        case for case in positives
        if isinstance(case.get("definition"), str) and case["definition"].endswith("CommandResult")
    ]
    result_ids = Counter(
        case.get("instance", {}).get("command_id")
        for case in results
        if isinstance(case.get("instance"), dict)
    )
    expected_counter = Counter({command_id: 1 for command_id in expected})
    if request_ids != expected_counter:
        findings.append({"code": "authored_request_coverage_mismatch", "fixture": fixture_rel, "expected": dict(expected_counter), "actual": dict(request_ids)})
    if result_ids != expected_counter:
        findings.append({"code": "authored_result_coverage_mismatch", "fixture": fixture_rel, "expected": dict(expected_counter), "actual": dict(result_ids)})
    if coverage.get("request_case_count") != len(primary_requests):
        findings.append({"code": "authored_request_count_metadata_mismatch", "fixture": fixture_rel, "expected": len(primary_requests), "actual": coverage.get("request_case_count")})
    if coverage.get("positive_result_case_count") != len(results):
        findings.append({"code": "authored_result_count_metadata_mismatch", "fixture": fixture_rel, "expected": len(results), "actual": coverage.get("positive_result_case_count")})
    if coverage.get("negative_case_count") != len(invalids):
        findings.append({"code": "authored_negative_count_metadata_mismatch", "fixture": fixture_rel, "expected": len(invalids), "actual": coverage.get("negative_case_count")})
    if coverage.get("all_commands_have_positive_request_and_result") is not True:
        findings.append({"code": "authored_complete_command_coverage_flag_missing", "fixture": fixture_rel})
    return findings


def walk_values(value: Any, path: str = "$"):
    yield path, value
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk_values(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_values(child, f"{path}[{index}]")


def primary_identity(definition_name: str, definition: dict[str, Any], value: Any) -> tuple[str, str] | None:
    if not isinstance(value, dict):
        return None
    if (definition_name == "QuestionBank"
            and definition.get("properties", {}).get("schema_id", {}).get("const")
            == "pm.brainstorm.question_bank.v1"):
        # Shape and alias agreement are validated before indexing. Both the
        # canonical key and the BrainStorm compatibility key name one bank.
        identity = value.get("collaboration_run_id", value.get("brainstorm_run_id"))
        return ("collaboration_run_id", identity) if isinstance(identity, str) and identity else None
    required = set(definition.get("required", []))
    declared = definition.get("x-primary-identity-fields")
    if declared is not None:
        if (not isinstance(declared, list) or not declared
                or any(not isinstance(field, str) or field not in required for field in declared)
                or len(set(declared)) != len(declared)
                or any(not isinstance(value.get(field), str) or not value[field] for field in declared)):
            raise ValueError("invalid_declared_primary_identity")
        return ("declared", json.dumps([[field, value[field]] for field in declared], ensure_ascii=False, separators=(",", ":")))
    # action_id names the action type shared by every record of that action,
    # never the record instance, so it can never serve as record identity.
    candidates = [key for key in value if key in required and key.endswith("_id") and key not in {"schema_id", "command_id", "action_id"}]
    if not candidates:
        return None
    def_tokens = set(re.split(r"[^a-z0-9]+", definition_name.lower())) - IDENTITY_STOPWORDS

    def score(key: str) -> tuple[int, int]:
        key_tokens = set(key[:-3].split("_")) - IDENTITY_STOPWORDS
        return (len(def_tokens & key_tokens), -candidates.index(key))

    key = max(candidates, key=score)
    identity = value.get(key)
    return (key, identity) if isinstance(identity, str) and identity else None


def materialize_invalid(case: dict[str, Any], positives_by_name: dict[str, Any]) -> Any:
    if "value" in case:
        return copy.deepcopy(case["value"])
    if "record" in case:
        return copy.deepcopy(case["record"])
    if "instance" in case:
        return copy.deepcopy(case["instance"])
    if "base_valid" in case:
        base_name = case["base_valid"]
        if base_name not in positives_by_name:
            raise ValueError(f"unknown_base_valid:{base_name}")
        value = copy.deepcopy(positives_by_name[base_name])
        if "patch" in case:
            value = dotted_patch(value, case["patch"])
        if "remove" in case:
            value = remove_paths(value, case["remove"])
        return value
    if "left_valid" in case:
        base_name = case["left_valid"]
        if base_name not in positives_by_name:
            raise ValueError(f"unknown_left_valid:{base_name}")
        return dotted_patch(positives_by_name[base_name], case.get("right_patch", {}))
    raise ValueError("invalid_case_has_no_instance_recipe")


def duplicate_runtime_id_findings(
    runtime_id_locations: dict[tuple[str, str, str], list[str]],
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for (schema_rel, definition_name, identity), locations in sorted(runtime_id_locations.items()):
        if len(locations) > 1:
            findings.append({
                "code": "duplicate_runtime_record_id",
                "schema": schema_rel,
                "definition": definition_name,
                "identity": identity,
                "locations": locations,
            })
    return findings


def run_internal_self_tests() -> tuple[int, list[dict[str, Any]]]:
    failures: list[dict[str, Any]] = []
    tests = 0

    def check(name: str, operation) -> None:
        nonlocal tests
        tests += 1
        try:
            operation()
        except Exception as exc:  # self-test terminalizes any unexpected shape
            failures.append({"code": "internal_self_test_failed", "test": name, "detail": str(exc)})

    def expect(condition: bool, detail: str) -> None:
        if not condition:
            raise AssertionError(detail)

    def expect_raises(operation, expected: type[BaseException]) -> None:
        try:
            operation()
        except expected:
            return
        raise AssertionError(f"expected_{expected.__name__}")

    check("legacy_positive_protocol", lambda: expect(
        [case["name"] for case in legacy_positive_cases({"valid": [{"name": "legacy", "instance": {"id": "one"}}]})] == ["legacy"],
        "legacy_positive_not_preserved",
    ))
    check("aggregate_root_selector_round_trip", lambda: expect(
        select_definition(
            {"type": "object", "properties": {"schema_id": {"const": "pm.sample.aggregate.v1"}}, "required": ["schema_id"], "$defs": {"helper": {"type": "string"}}},
            {"definition": "<root>"},
            {"schema_id": "pm.sample.aggregate.v1"},
            require_valid=False,
        )[0] == "<root>",
        "aggregate_root_selector_not_preserved",
    ))

    inline_pack = {
        "request_cases": [{"name": "inline", "target_def": "Request", "instance": {"value": 1}}],
        "other_positive_cases": [{"name": "inline_result", "target_def": "Result", "instance": {"value": 2}}],
        "negative_cases": [],
        "coverage": {},
    }
    check("authored_inline_protocol", lambda: expect(
        [case["definition"] for case in authored_positive_cases(inline_pack, request_mode="inline_instance")] == ["Request", "Result"],
        "inline_protocol_not_normalized",
    ))

    template_pack = {
        "fixture_format": "template patch",
        "request_template": {"nested": {"value": 1}},
        "request_cases": [{"name": "templated", "target_def": "Request", "patch": {"nested.value": 2}}],
        "other_positive_cases": [],
        "negative_cases": [],
        "coverage": {},
    }
    check("authored_template_patch_protocol", lambda: expect(
        authored_positive_cases(template_pack, request_mode="template_patch")[0]["instance"]["nested"]["value"] == 2,
        "template_patch_not_materialized",
    ))

    negative_pack = {
        "negative_cases": [{"name": "negative", "target_def": "Request", "base_positive_case": "base", "patch": {"nested.value": 3}}]
    }
    check("authored_base_positive_protocol", lambda: expect(
        materialize_invalid(authored_invalid_cases(negative_pack)[0], {"base": {"nested": {"value": 2}}})["nested"]["value"] == 3,
        "base_positive_case_not_materialized",
    ))

    check("duplicate_case_names_fail_closed", lambda: expect_raises(
        lambda: ensure_unique_case_names([{"name": "duplicate"}, {"name": "duplicate"}], label="positive"),
        ValueError,
    ))
    check("duplicate_runtime_ids_fail_closed", lambda: expect(
        len(duplicate_runtime_id_findings({("schema", "Request", "id=duplicate"): ["one", "two"]})) == 1,
        "duplicate_runtime_id_not_detected",
    ))

    def check_question_bank_identity() -> None:
        schema_rel = "Plans/collaborative_workflows_contracts.schema.json"
        schema = load_json(ROOT / schema_rel)
        definition = schema["$defs"]["QuestionBank"]
        fixtures = load_json(ROOT / "Plans/collaborative_workflows_contract_fixtures.json")
        cases = {case["name"]: case["value"] for case in fixtures["valid"]}
        canonical = copy.deepcopy(cases["question_bank_grill_me"])
        legacy = copy.deepcopy(cases["question_bank_legacy_brainstorm_key"])
        canonical["collaboration_run_id"] = legacy["brainstorm_run_id"] = "crun-self-test-bank"
        validator = validator_for(schema, definition, Registry())
        for record in [canonical, legacy]:
            expect(validator.is_valid(record), "question_bank_identity_control_invalid")
            expect(not contract_semantic_failures(schema_rel, "QuestionBank", record),
                   "question_bank_identity_control_semantically_invalid")
        for records in [(canonical, canonical), (legacy, legacy), (canonical, legacy)]:
            locations: defaultdict[tuple[str, str, str], list[str]] = defaultdict(list)
            for label, record in zip(("original", "duplicate"), records):
                identity = primary_identity("QuestionBank", definition, record)
                expect(identity == ("collaboration_run_id", "crun-self-test-bank"),
                       "question_bank_identity_not_normalized")
                key, value = identity
                locations[(schema_rel, "QuestionBank", f"{key}={value}")].append(label)
            duplicates = duplicate_runtime_id_findings(locations)
            expect(len(duplicates) == 1
                   and duplicates[0]["code"] == "duplicate_runtime_record_id"
                   and duplicates[0]["locations"] == ["original", "duplicate"],
                   "duplicate_question_bank_identity_not_detected")
        for name in ["crew_question_bank_grill_me", "chat_room_question_bank_grill_me"]:
            record = cases[name]
            expect(validator.is_valid(record), "question_bank_identity_control_invalid")
            expect(primary_identity("QuestionBank", definition, record)
                   == ("collaboration_run_id", record["collaboration_run_id"]),
                   "question_bank_kind_lost_normalized_identity")

    check("question_bank_normalized_run_identity_fails_closed", check_question_bank_identity)
    check("malformed_template_patch_fails_closed", lambda: expect_raises(
        lambda: dotted_patch({"nested": {}}, {"nested.missing": 1}, require_existing=True),
        KeyError,
    ))
    check("malformed_authored_envelope_fails_closed", lambda: expect_raises(
        lambda: authored_positive_cases({"request_cases": [{}], "other_positive_cases": [], "negative_cases": [], "coverage": {}}, request_mode="inline_instance"),
        ValueError,
    ))
    mixed_protocol_pack = copy.deepcopy(inline_pack)
    mixed_protocol_pack["valid"] = [{"name": "silently_ignored_without_guard", "instance": {"value": 3}}]
    check("mixed_fixture_protocol_fails_closed", lambda: expect_raises(
        lambda: authored_positive_cases(mixed_protocol_pack, request_mode="inline_instance"),
        ValueError,
    ))
    coverage_schema = {
        "oneOf": [{"$ref": "#/$defs/SampleCommandRequest"}],
        "$defs": {
            "SampleCommandId": {"enum": ["cmd.sample.one"]},
            "SampleCommandRequest": {"properties": {"command_id": {"$ref": "#/$defs/SampleCommandId"}}},
        },
    }
    coverage_fixture = {"coverage": {"exact_command_ids": ["cmd.sample.one"], "request_case_count": 1, "positive_result_case_count": 1, "negative_case_count": 0, "all_commands_have_positive_request_and_result": True}}
    coverage_positives = [
        {"name": "request", "definition": "SampleCommandRequest", "instance": {"command_id": "cmd.sample.one"}, "_fixture_group": "request_cases"},
        {"name": "result", "definition": "SampleCommandResult", "instance": {"command_id": "cmd.sample.one"}, "_fixture_group": "other_positive_cases"},
    ]
    check("authored_request_result_coverage_passes", lambda: expect(
        validate_authored_command_coverage("schema", "fixture", coverage_schema, coverage_fixture, coverage_positives, []) == [],
        "complete_request_result_coverage_rejected",
    ))
    check("authored_request_result_gap_fails_closed", lambda: expect(
        any(
            finding["code"] == "authored_result_coverage_mismatch"
            for finding in validate_authored_command_coverage("schema", "fixture", coverage_schema, coverage_fixture, coverage_positives[:1], [])
        ),
        "missing_result_coverage_not_detected",
    ))
    return tests, failures


def pairwise_invariant_is_violated(left: Any, right: Any) -> bool:
    """Recognize the two authored cross-record replay/idempotency negatives."""
    if not isinstance(left, dict) or not isinstance(right, dict):
        return False
    left_idem, right_idem = left.get("idempotency"), right.get("idempotency")
    if isinstance(left_idem, dict) and isinstance(right_idem, dict):
        if (
            left_idem.get("idempotency_key") == right_idem.get("idempotency_key")
            and left_idem.get("binding_sha256") != right_idem.get("binding_sha256")
        ):
            return True
    return bool(
        right.get("replayed") is True
        and isinstance(right.get("operation_id"), str)
        and isinstance(right.get("original_operation_id"), str)
        and right["operation_id"] != right["original_operation_id"]
    )


def server_remote_semantic_failures(definition_name: str, value: Any) -> list[str]:
    """Evaluate return-context and DL-259 connector-owner identity joins."""

    if not isinstance(value, dict):
        return []
    failures: list[str] = []
    if value.get("connector_owner") == "native_client":
        owner = value.get("owner_client_id")
        # A local native connector belongs to this installation. The Server
        # command path still permits a distinct initiating remote Client.
        if "client_id" in value and owner != value["client_id"]:
            failures.append("native_connector_client_owner_mismatch")
        for field in ("initiating_client_id", "authorized_client_id"):
            if value.get(field) is not None and value[field] != owner:
                failures.append("native_connector_client_owner_mismatch")
    if definition_name == "command_result":
        output = value.get("output")
        if not isinstance(output, dict) or value.get("command_id") != output.get("action"):
            failures.append("command_action_parity")
    elif definition_name == "command_round_trip":
        request, result = value.get("request"), value.get("result")
        if not isinstance(request, dict) or not isinstance(result, dict):
            failures.append("exact_return_context")
        else:
            exact_fields = ("command_id", "command_instance_id", "correlation_id", "return_context")
            if any(request.get(field) != result.get(field) for field in exact_fields):
                failures.append("exact_return_context")
            if (request.get("connector_owner", "server") != result.get("connector_owner", "server")
                    or any(request.get(field) != result.get(field)
                           for field in ("owner_client_id", "native_installation_ref", "server_id"))):
                failures.append("exact_connector_owner_context")
            output = result.get("output")
            if not isinstance(output, dict) or result.get("command_id") != output.get("action"):
                failures.append("command_action_parity")
    return failures


def parse_aware_datetime(value: Any) -> datetime | None:
    """Parse an offset-bearing ISO timestamp and normalize it for comparison."""

    if not isinstance(value, str):
        return None
    normalized = f"{value[:-1]}+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def egolite_semantic_failures(definition_name: str, value: Any) -> list[str]:
    """Evaluate the IRT-011 lifetime law that JSON Schema cannot express."""

    if not isinstance(value, dict):
        return []
    if definition_name == "irt_011":
        contracts: list[Any] = [value]
    elif definition_name == "<root>":
        candidate_contracts = value.get("contracts")
        contracts = candidate_contracts if isinstance(candidate_contracts, list) else []
    else:
        return []

    failures: list[str] = []
    for contract in contracts:
        if not isinstance(contract, dict) or contract.get("requirement_id") != "IRT-011":
            continue
        issued_at = parse_aware_datetime(contract.get("issued_at"))
        expires_at = parse_aware_datetime(contract.get("expires_at"))
        if issued_at is None or expires_at is None:
            failures.append("credential_attachment_timestamp_invalid_or_naive")
        elif expires_at <= issued_at:
            failures.append("credential_attachment_lifetime_not_positive")
    return sorted(set(failures))


def source_control_semantic_failures(definition_name: str, value: Any) -> list[str]:
    """Evaluate the SCS-017 page relations JSON Schema cannot express.

    Both rules are within-page relations between sibling fields, so no ambient
    file, network, or runtime state is consulted.  A page that satisfies every
    per-field bound can still be internally inconsistent; that is what this
    checks and all that it claims.
    """

    if not isinstance(value, dict):
        return []
    if definition_name != "source_graph_projection" and value.get("schema_id") != SOURCE_GRAPH_SCHEMA_ID:
        return []

    failures: list[str] = []
    nodes = value.get("nodes")
    page = value.get("page")
    if not isinstance(nodes, list):
        return []

    if isinstance(page, dict):
        returned_count = page.get("returned_count")
        page_size = page.get("page_size")
        if isinstance(returned_count, int) and not isinstance(returned_count, bool):
            # The emitted node count is the page's own claim about itself.
            if returned_count != len(nodes):
                failures.append("source_graph_returned_count_not_equal_to_emitted_nodes")
            if (
                isinstance(page_size, int)
                and not isinstance(page_size, bool)
                and returned_count > page_size
            ):
                failures.append("source_graph_returned_count_exceeds_page_size")

    # SCS-017: node_ref is unique within one page.  Two rows that share a
    # node_ref break stable node identity and selection anchoring whether or
    # not they agree on revision_ref, so an exact duplicate row is rejected on
    # the same rule as a conflicting one.
    seen_node_refs: set[str] = set()
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_ref = node.get("node_ref")
        if not isinstance(node_ref, str):
            continue
        if node_ref in seen_node_refs:
            failures.append("source_graph_duplicate_node_ref_in_page")
        seen_node_refs.add(node_ref)

    return sorted(set(failures))


@lru_cache(maxsize=1)
def jujutsu_admitted_action_ids() -> frozenset[str]:
    """The identifiers a Jujutsu availability record may offer as recovery.

    Read from the owner schema itself rather than restated here: the canonical
    command enum plus the owner routes JJI-008 already declares.  A floor that
    offered an identifier outside both would point at a command that does not
    exist.
    """

    schema = load_json(ROOT / JUJUTSU_SCHEMA_REL)
    defs = schema.get("$defs")
    admitted: set[str] = set()
    if isinstance(defs, dict):
        command_id = defs.get("command_id")
        if isinstance(command_id, dict):
            enum = command_id.get("enum")
            if isinstance(enum, list):
                admitted.update(value for value in enum if isinstance(value, str))
        for definition in defs.values():
            if not isinstance(definition, dict):
                continue
            routes = definition.get("x-puppet-master-owner-routes")
            if not isinstance(routes, dict):
                continue
            for route_ids in routes.values():
                if isinstance(route_ids, list):
                    admitted.update(value for value in route_ids if isinstance(value, str))
    return frozenset(admitted)


def jujutsu_semantic_failures(definition_name: str, value: Any) -> list[str]:
    """Evaluate the four JJI-008 and JJI-006 relations JSON Schema cannot express.

    Every rule is a relation between sibling fields of one record, so no
    ambient file, network, or runtime state is consulted beyond the owner
    schema's own closed vocabularies.  A record that satisfies every per-field
    bound can still be internally inconsistent; that is what this checks and
    all that it claims.  Authorized for exactly these four rules.
    """

    if not isinstance(value, dict):
        return []

    failures: list[str] = []

    # JJI-008: the pointer chain a layout implies is resolved in full, and each
    # kind's hops are a complete 0..n-1 sequence.  A chain that stops early
    # resolves against whatever the process inherited.
    if definition_name in {"backup_jj_closure_record", "backup_jj_restore_verification_receipt"}:
        resolutions = value.get("pointer_resolutions")
        layout = value.get("layout_profile")
        if isinstance(resolutions, list) and isinstance(layout, str):
            required = JUJUTSU_LAYOUT_REQUIRED_POINTER_KINDS.get(layout)
            hops: dict[str, list[int]] = {}
            present: set[str] = set()
            for resolution in resolutions:
                if not isinstance(resolution, dict):
                    continue
                kind = resolution.get("pointer_kind")
                if not isinstance(kind, str):
                    continue
                present.add(kind)
                index = resolution.get("hop_index")
                if isinstance(index, int) and not isinstance(index, bool):
                    hops.setdefault(kind, []).append(index)
            if required is not None and not required.issubset(present):
                failures.append("jujutsu_pointer_resolution_incomplete_for_layout")
            for kind, indices in hops.items():
                if sorted(indices) != list(range(len(indices))):
                    failures.append("jujutsu_pointer_resolution_incomplete_for_layout")
                    break

    # JJI-008: a read-only verification observes the operation heads it was
    # given and authors none, so the two recorded sets are equal.
    if definition_name == "backup_jj_restore_verification_receipt":
        before_refs = value.get("operation_head_refs")
        after_refs = value.get("operation_heads_after_refs")
        if isinstance(before_refs, list) and isinstance(after_refs, list):
            before_set = {ref for ref in before_refs if isinstance(ref, str)}
            after_set = {ref for ref in after_refs if isinstance(ref, str)}
            if before_set != after_set:
                failures.append("jujutsu_operation_heads_changed_during_read_only_verification")

    # JJI-008: dependency objects are persisted before any referring head is
    # published, and activation markers are last.
    if definition_name == "backup_jj_closure_record":
        expansion = value.get("closure_expansion")
        if isinstance(expansion, dict):
            order = expansion.get("materialization_order")
            if isinstance(order, list):
                steps = [step for step in order if isinstance(step, str)]
                head_positions = [
                    position
                    for position, step in enumerate(steps)
                    if step in JUJUTSU_HEAD_MATERIALIZATION_STEPS
                ]
                dependency_positions = [
                    position
                    for position, step in enumerate(steps)
                    if step in JUJUTSU_DEPENDENCY_MATERIALIZATION_STEPS
                ]
                if head_positions and dependency_positions and min(head_positions) < max(dependency_positions):
                    failures.append("jujutsu_closure_publishes_a_head_before_its_dependencies")
                elif "activation_markers" in steps and steps[-1] != "activation_markers":
                    failures.append("jujutsu_closure_publishes_a_head_before_its_dependencies")

    # JJI-006: a recovery floor points at commands that exist.  The admitted set
    # is the owner schema's own canonical enum plus its declared owner routes.
    if definition_name == "command_availability":
        availability = value.get("availability")
        if isinstance(availability, dict):
            action_ids = availability.get("allowed_action_ids")
            if isinstance(action_ids, list):
                admitted = jujutsu_admitted_action_ids()
                for action_id in action_ids:
                    if isinstance(action_id, str) and action_id not in admitted:
                        failures.append("jujutsu_recovery_action_not_in_canonical_inventory")
                        break

    return sorted(set(failures))


def version_order(version: str) -> tuple[Any, ...] | None:
    parts = re.fullmatch(r"(\d+(?:\.\d+)*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?", version)
    if parts is None:
        return None
    test_marks = [(not mark.isdecimal(), int(mark) if mark.isdecimal() else 0, mark) for mark in (parts[2] or "").split(".")]
    return tuple(int(number) for number in parts[1].split(".")), parts[2] is None, tuple(test_marks)


def offered_update_failures(newer_versions: list[dict[str, Any]]) -> list[str]:
    clean = [row for row in newer_versions if row["known_problem"] is None]
    comparable = [(place, row["offered"]) for row in clean if (place := version_order(row["version"])) is not None]
    if len(clean) > 1 and len(comparable) < len(clean):
        return ["update_versions_cannot_be_compared"]
    offered = [place for place, is_offered in comparable if is_offered]
    return ["update_offers_an_older_version"] if offered and offered[0] != max(place for place, _ in comparable) else []


def contract_semantic_failures(
    schema_rel: str, definition_name: str, value: Any, *, context: Any = None,
) -> list[str]:
    if schema_rel == "Plans/collaborative_workflows_contracts.schema.json" and definition_name == "ChatRoomRoundRequest":
        # DL-231: the envelope names a run, not a copy of its configuration.
        # Join fixture-only owner state; this proves admission predicates only,
        # never runtime progression, dispatch, or persistence.
        if not isinstance(context, dict):
            return ["chat_room_round_context_required"]
        if context.get("collaboration_run_id") != value.get("collaboration_run_id"):
            return ["chat_room_round_context_invalid"]
        completed = context.get("completed_rounds")
        maximum = context.get("configured_max_rounds")
        admitted = (
            context.get("kind") == "chat_room"
            and context.get("state") == "waiting"
            and context.get("waiting_between_rounds") is True
            and context.get("pause_between_rounds", False) is True
            and type(completed) is int and type(maximum) is int
            and 1 <= completed < maximum
            and context.get("stop_condition_met") is False
            and context.get("turn_policy") in {"moderated", "round_robin", "free_discussion"}
        )
        return [] if admitted else ["run_state_invalid"]
    if (schema_rel == "Plans/collaborative_workflows_contracts.schema.json"
            and definition_name == "CollaborationReconfigureRequest"
            and any(change.get("change_kind") == "set_pause_between_rounds"
                    for change in value.get("changes", []))):
        if not isinstance(context, dict):
            return ["pause_between_rounds_context_required"]
        if context.get("collaboration_run_id") != value.get("collaboration_run_id"):
            return ["pause_between_rounds_context_invalid"]
        if context.get("kind") != "chat_room":
            return ["pause_between_rounds_chat_room_only"]
        return [] if context.get("state") in {"waiting", "running", "blocked", "paused"} else ["run_state_invalid"]
    if schema_rel == "Plans/collaborative_workflows_contracts.schema.json" and definition_name == "QuestionBank":
        failures = []
        if value["effective_limit"] != value["baseline_limit"] + value["grill_extension"]:
            failures.append("question_bank_limit_arithmetic_mismatch")
        if ("brainstorm_run_id" in value and "collaboration_run_id" in value
                and value["brainstorm_run_id"] != value["collaboration_run_id"]):
            failures.append("question_bank_legacy_id_mismatch")
        return failures
    if schema_rel == "Plans/collaborative_workflows_contracts.schema.json" and definition_name == "BrainstormVote":
        # DL-218: the vote record intentionally has no copied role field. The
        # fixture-only roster join proves eligibility, including abstain votes.
        # Runtime admission must resolve the actual current participant attempt.
        if not isinstance(context, dict) or not isinstance(context.get("participant_specs"), list):
            return ["vote_roster_context_required"]
        specs = context["participant_specs"]
        owner_schema = load_json(ROOT / schema_rel)
        spec_validator = Draft202012Validator({**owner_schema, "$ref": "#/$defs/ParticipantSpec"})
        if any(not spec_validator.is_valid(spec) for spec in specs):
            return ["vote_roster_context_invalid"]
        matches = [spec for spec in specs if spec["participant_slot_id"] == value.get("participant_id")]
        if len(matches) != 1:
            return ["vote_participant_not_in_roster"]
        return ["wonderer_cannot_vote"] if matches[0]["additive_role_kind"] == "wonderer" else []
    if schema_rel == "Plans/git_adapter_command_contracts.schema.json":
        return git_semantic_problems(definition_name, value) if isinstance(value, dict) else ["git_record_not_object"]
    if schema_rel == "Plans/named_plan_system_contracts.schema.json":
        return named_plan_owner_join_failures(definition_name, value)
    if schema_rel in {"Plans/testing_session_command_contracts.schema.json", "Plans/artifact_recording_command_contracts.schema.json"}:
        return evidence_command_semantic_failures(definition_name, value)
    if schema_rel == "Plans/product_onboarding_contracts.schema.json":
        return onboarding_semantic_failures(definition_name, value)
    if schema_rel == "Plans/settings_system_contracts.schema.json":
        return settings_draft_semantic_failures(definition_name, value)
    if schema_rel == "Plans/release_update_contracts.schema.json" and definition_name == "ApplicationUpdateCommandResult":
        return offered_update_failures(value["output"].get("newer_versions", []))
    if schema_rel == "Plans/section15_browser_program_contracts.schema.json":
        # The explicit non-runtime validation input binds actual serialized result
        # bytes to a producing program/schema/context. A standalone result fails
        # closed in the helper. No ambient schema or network resolution is used.
        if definition_name == "browser_program_result_validation" or (
            isinstance(value, dict) and value.get("record_kind") == "browser_program_result_validation"
        ):
            return browser_program_semantic_failures(
                definition_name, value, owner_schema=load_json(ROOT / schema_rel),
            )
        return browser_program_semantic_failures(definition_name, value)
    if schema_rel == "Plans/backup_restore_system_contracts.schema.json":
        return restore_semantic_failures(definition_name, value)
    if schema_rel == "Plans/full_thread_runtime_contracts.schema.json":
        if definition_name == "<root>" and isinstance(value, dict):
            definition_name = {
                "command_outcome": "CommandOutcomeRecord",
                "observable_work": "ObservableWorkRecord",
                "full_thread_projection": "FullThreadProjectionRecord",
                "continuity": "ContinuityRecord",
            }.get(value.get("record_kind"), definition_name)
        return full_thread_semantic_failures(definition_name, value)
    if schema_rel in SERVER_REMOTE_OWNER_CHECKS:
        return server_remote_semantic_failures(definition_name, value)
    if schema_rel == EGOLITE_SCHEMA_REL:
        return egolite_semantic_failures(definition_name, value)
    if schema_rel == SOURCE_CONTROL_SCHEMA_REL:
        return source_control_semantic_failures(definition_name, value)
    if schema_rel == JUJUTSU_SCHEMA_REL:
        return jujutsu_semantic_failures(definition_name, value)
    if schema_rel == PROJECT_SCHEMA_REL and (
        definition_name == PROJECT_ROUND_TRIP_DEF
        or (isinstance(value, dict) and value.get("schema_id") == PROJECT_ROUND_TRIP_SCHEMA_ID)
    ):
        # Round trips are structurally valid by construction; acceptance is
        # recomputed failure codes compared against the expected outcome.
        return project_round_trip_comparison_failures(value)
    if schema_rel == FORGE_SCHEMA_REL:
        return forge_semantic_failures(definition_name, value)
    if schema_rel == COMMANDS_SCHEMA_REL:
        return commands_semantic_failures(definition_name, value)
    return []


def owner_doc_command_ids(owner_doc: Path, command_prefix: str) -> list[str]:
    text = owner_doc.read_text(encoding="utf-8")
    try:
        section = text.split("### 4.1 Canonical command family requiring central integration", 1)[1]
        section = section.split("### 4.2", 1)[0]
    except IndexError as exc:
        raise ValueError("owner_command_inventory_section_missing") from exc
    ordered: list[str] = []
    for command_id in re.findall(r"`(cmd\.[a-z0-9_.]+)`", section):
        if command_id.startswith(command_prefix) and command_id not in ordered:
            ordered.append(command_id)
    return ordered


def validate_server_remote_inventory(
    schema_rel: str,
    fixture_rel: str,
    schema: dict[str, Any],
    fixtures: dict[str, Any],
    positives: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    check = SERVER_REMOTE_OWNER_CHECKS[schema_rel]
    findings: list[dict[str, Any]] = []
    if fixture_rel != check["fixture"]:
        findings.append({"code": "server_remote_fixture_route_mismatch", "schema": schema_rel, "expected": check["fixture"], "actual": fixture_rel})

    primary_ids = schema.get("x-primary-command-ids")
    command_contracts = schema.get("x-command-contracts")
    if not isinstance(primary_ids, list) or any(not isinstance(value, str) for value in primary_ids):
        findings.append({"code": "server_remote_primary_inventory_missing", "schema": schema_rel})
        return findings
    if len(primary_ids) != check["primary_count"] or len(set(primary_ids)) != len(primary_ids):
        findings.append({"code": "server_remote_primary_inventory_cardinality", "schema": schema_rel, "expected": check["primary_count"], "actual": len(primary_ids)})
    if schema.get("x-primary-command-count") != len(primary_ids):
        findings.append({"code": "server_remote_primary_count_metadata_mismatch", "schema": schema_rel, "expected": len(primary_ids), "actual": schema.get("x-primary-command-count")})
    if not isinstance(command_contracts, dict) or set(command_contracts) != set(primary_ids):
        findings.append({"code": "server_remote_command_contract_inventory_mismatch", "schema": schema_rel, "missing": sorted(set(primary_ids) - set(command_contracts or {})), "extra": sorted(set(command_contracts or {}) - set(primary_ids))})

    coverage = fixtures.get("coverage", {})
    fixture_ids = coverage.get("primary_command_ids")
    if fixture_ids != primary_ids or coverage.get("primary_command_count") != len(primary_ids):
        findings.append({"code": "server_remote_fixture_inventory_mismatch", "fixture": fixture_rel, "expected": primary_ids, "actual": fixture_ids})
    payload_case_names = {
        str(case.get("name", case.get("case_id", "")))
        for case in positives
        if case.get("definition") == "command_payload"
    }
    additional_payloads = check.get("additional_payload_cases", {})
    expected_payload_names = {f"positive.payload.{command_id}" for command_id in primary_ids} | set(additional_payloads)
    if payload_case_names != expected_payload_names:
        findings.append({"code": "server_remote_payload_coverage_mismatch", "fixture": fixture_rel, "missing": sorted(expected_payload_names - payload_case_names), "extra": sorted(payload_case_names - expected_payload_names)})
    payloads_by_name = {case.get("name", case.get("case_id")): case for case in positives if case.get("definition") == "command_payload"}
    for name, command_id in additional_payloads.items():
        case = payloads_by_name.get(name, {})
        value = case.get("value", case.get("record", case.get("instance")))
        if command_id not in primary_ids or not isinstance(value, dict) or value.get("command_id") != command_id:
            findings.append({"code": "server_remote_additional_payload_command_mismatch", "fixture": fixture_rel, "case": name, "expected": command_id, "actual": value.get("command_id") if isinstance(value, dict) else None})
    if coverage.get("payload_positive_case_count") != len(expected_payload_names):
        findings.append({"code": "server_remote_payload_count_metadata_mismatch", "fixture": fixture_rel, "expected": len(expected_payload_names), "actual": coverage.get("payload_positive_case_count")})

    aliases = schema.get("x-compatibility-aliases", [])
    alias_inputs = [entry.get("input_id") for entry in aliases if isinstance(entry, dict)]
    if schema.get("x-compatibility-alias-count", 0) != len(alias_inputs) or len(set(alias_inputs)) != len(alias_inputs):
        findings.append({"code": "server_remote_alias_inventory_cardinality", "schema": schema_rel, "aliases": alias_inputs})
    fixture_aliases = coverage.get("compatibility_aliases", [])
    fixture_alias_inputs = [entry.get("input_id") for entry in fixture_aliases if isinstance(entry, dict)]
    if coverage.get("compatibility_alias_count", 0) != len(alias_inputs) or fixture_alias_inputs != alias_inputs:
        findings.append({"code": "server_remote_fixture_alias_inventory_mismatch", "fixture": fixture_rel, "expected": alias_inputs, "actual": fixture_alias_inputs})
    alias_case_names = {
        str(case.get("name", case.get("case_id", "")))
        for case in positives
        if case.get("definition") == "compatibility_alias"
    }
    expected_alias_names = {f"positive.alias.{command_id}" for command_id in alias_inputs}
    if alias_case_names != expected_alias_names:
        findings.append({"code": "server_remote_alias_coverage_mismatch", "fixture": fixture_rel, "missing": sorted(expected_alias_names - alias_case_names), "extra": sorted(alias_case_names - expected_alias_names)})

    owner_doc = ROOT / check["owner_doc"]
    try:
        doc_ids = owner_doc_command_ids(owner_doc, check["command_prefix"])
    except (OSError, ValueError) as exc:
        findings.append({"code": "server_remote_owner_inventory_unreadable", "owner_doc": check["owner_doc"], "detail": str(exc)})
    else:
        doc_primary = [command_id for command_id in doc_ids if command_id not in alias_inputs]
        if doc_primary != primary_ids:
            findings.append({"code": "server_remote_owner_primary_inventory_mismatch", "owner_doc": check["owner_doc"], "expected": primary_ids, "actual": doc_primary})
        actual_doc_aliases = [command_id for command_id in doc_ids if command_id in alias_inputs]
        if actual_doc_aliases != alias_inputs:
            findings.append({"code": "server_remote_owner_alias_inventory_mismatch", "owner_doc": check["owner_doc"], "expected": alias_inputs, "actual": actual_doc_aliases})
        owner_text = owner_doc.read_text(encoding="utf-8")
        if schema_rel not in owner_text or fixture_rel not in owner_text:
            findings.append({"code": "server_remote_owner_missing_canonical_pair", "owner_doc": check["owner_doc"], "schema": schema_rel, "fixture": fixture_rel})
        if check["retired_schema"] in owner_text or check["retired_fixture"] in owner_text:
            findings.append({"code": "server_remote_owner_retains_retired_pair", "owner_doc": check["owner_doc"], "retired_schema": check["retired_schema"], "retired_fixture": check["retired_fixture"]})
    return findings


def validate_onboarding_storage_contract() -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Check the existing family's offline owner bundle, not native persistence."""
    try:
        spec = importlib.util.spec_from_file_location("onboarding_storage_contract", ROOT / "scripts/pm-onboarding-contracts.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        failures = module.validate(load_json(ROOT / "Plans/storage_value_registry.json"))
    except (OSError, ValueError, KeyError, TypeError, SchemaError) as exc:
        return [{"code": "onboarding_storage_contract_unreadable", "detail": str(exc)}], {"onboarding_storage_contracts_checked": 1}
    return ([{"code": code, "path": "Plans/storage_value_registry.json"} for code in failures],
            {"onboarding_storage_contracts_checked": 1, "onboarding_storage_contracts_valid": int(not failures)})


def validate_update_schedule_storage_contract() -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Check the exact Release schema/key/census stored by SP-322."""
    try:
        spec = importlib.util.spec_from_file_location("update_schedule_storage", ROOT / "scripts/pm-update-schedule-storage.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        failures = module.validate(load_json(ROOT / "Plans/storage_value_registry.json"))
    except (OSError, ValueError, KeyError, TypeError, SchemaError) as exc:
        return [{"code": "update_schedule_storage_unreadable", "detail": str(exc)}], {"update_schedule_storage_checks": 1}
    return ([{"code": code, "path": "Plans/storage_value_registry.json"} for code in failures],
            {"update_schedule_storage_checks": 1, "update_schedule_storage_checks_passed": int(not failures)})


def validate_platform_execution_policy() -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Run the same owner policy predicates as the focused platform checker."""
    try:
        spec = importlib.util.spec_from_file_location("platform_execution_policy", ROOT / "scripts/pm-platform-execution-policy-verify.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        failures = module.check_all()
    except (OSError, ValueError, KeyError, TypeError, SchemaError) as exc:
        return [{"code": "platform_execution_policy_unreadable", "detail": str(exc)}], {"platform_policy_checks": 1}
    return ([{"code": "platform_execution_policy_failure", "detail": failure} for failure in failures],
            {"platform_policy_checks": 1, "platform_policy_checks_passed": int(not failures)})


def main() -> int:
    findings: list[dict[str, Any]] = []
    counts = Counter()
    schema_hosts: defaultdict[str, list[str]] = defaultdict(list)
    schema_uri_locations: defaultdict[str, list[str]] = defaultdict(list)
    runtime_id_locations: defaultdict[tuple[str, str, str], list[str]] = defaultdict(list)

    if len(CONTRACT_PAIRS) != EXPECTED_CONTRACT_PAIR_COUNT or len(set(CONTRACT_PAIRS)) != EXPECTED_CONTRACT_PAIR_COUNT:
        findings.append({"code": "authored_manifest_cardinality_or_uniqueness_failure", "expected": EXPECTED_CONTRACT_PAIR_COUNT, "actual": len(CONTRACT_PAIRS)})

    quiet_findings, quiet_counts = quiet_memory_check(ROOT)
    findings.extend(quiet_findings)
    counts.update(quiet_counts)

    self_test_count, self_test_failures = run_internal_self_tests()
    counts["internal_self_tests"] = self_test_count
    counts["internal_self_tests_passed"] = self_test_count - len(self_test_failures)
    findings.extend(self_test_failures)

    update_storage_findings, update_storage_counts = validate_update_schedule_storage_contract()
    findings.extend(update_storage_findings)
    counts.update(update_storage_counts)

    platform_findings, platform_counts = validate_platform_execution_policy()
    findings.extend(platform_findings)
    counts.update(platform_counts)

    storage_findings, storage_counts = validate_onboarding_storage_contract()
    findings.extend(storage_findings)
    counts.update(storage_counts)

    try:
        schema_registry = offline_schema_registry()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        findings.append({"code": "offline_schema_registry_build_failed", "detail": str(exc)})
        schema_registry = Registry(retrieve=lambda uri: (_ for _ in ()).throw(ValueError(f"unregistered schema URI: {uri}")))

    expansion_findings, expansion_counts = validate_expansion_fixture_pack(schema_registry)
    findings.extend(expansion_findings)
    counts.update(expansion_counts)

    for schema_rel, fixture_rel in CONTRACT_PAIRS:
        schema_path, fixture_path = ROOT / schema_rel, ROOT / fixture_rel
        authored_config = AUTHORED_COMMAND_PAIR_CONTRACTS.get(schema_rel)
        counts["contract_pairs"] += 1
        try:
            schema, fixtures = load_json(schema_path), load_json(fixture_path)
        except (OSError, json.JSONDecodeError) as exc:
            findings.append({"code": "contract_input_unreadable", "path": str(getattr(exc, "filename", None) or schema_rel), "detail": str(exc)})
            continue

        try:
            Draft202012Validator.check_schema(schema)
            counts["metaschemas_valid"] += 1
        except SchemaError as exc:
            findings.append({"code": "draft_2020_12_metaschema_failure", "schema": schema_rel, "detail": exc.message})
            continue
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            findings.append({"code": "wrong_or_missing_metaschema", "schema": schema_rel, "actual": schema.get("$schema")})

        schema_uri = schema.get("$id")
        if isinstance(schema_uri, str):
            # Several reviewed fixture packs may consume the same owner schema.
            # A collision is two source paths claiming one URI, not two visits
            # to one path; distinct-source and runtime-record checks stay intact.
            if schema_rel not in schema_uri_locations[schema_uri]:
                schema_uri_locations[schema_uri].append(schema_rel)
            match = re.match(r"^https://([^/]+)/", schema_uri)
            if match:
                schema_hosts[match.group(1)].append(schema_rel)

        expected_owner = fixture_rel.replace("_fixtures.json", "s.schema.json")
        if authored_config is not None and fixture_rel != authored_config["fixture"]:
            findings.append({"code": "authored_command_fixture_route_mismatch", "schema": schema_rel, "expected": authored_config["fixture"], "actual": fixture_rel})
        if "owner_schema" in fixtures and fixtures["owner_schema"] != schema_rel:
            findings.append({"code": "stale_owner_schema_path", "fixture": fixture_rel, "expected": schema_rel, "actual": fixtures["owner_schema"]})
        if "schema_ref" in fixtures and fixtures["schema_ref"] != schema_rel:
            findings.append({"code": "stale_schema_ref", "fixture": fixture_rel, "expected": schema_rel, "actual": fixtures["schema_ref"]})
        if authored_config is not None and "contract_schema" in fixtures and fixtures["contract_schema"] != schema_rel:
            findings.append({"code": "stale_contract_schema_path", "fixture": fixture_rel, "expected": schema_rel, "actual": fixtures["contract_schema"]})
        if authored_config is not None and "owner_schema" not in fixtures and "contract_schema" not in fixtures:
            findings.append({"code": "authored_command_owner_schema_path_missing", "fixture": fixture_rel})
        if "contract_schema_id" in fixtures and fixtures["contract_schema_id"] != schema.get("x-schema-id"):
            findings.append({"code": "stale_aggregate_owner_id", "fixture": fixture_rel, "expected": schema.get("x-schema-id"), "actual": fixtures["contract_schema_id"]})

        defs = schema.get("$defs", {})
        runtime_schema_id_policy = effective_runtime_schema_id_policy(schema_rel, schema)
        if runtime_schema_id_policy == "aggregate_plus_record_kind":
            owner_id = schema.get("x-schema-id")
            branch_kinds = [
                const_fingerprint(defs.get(name, {})).get("record_kind")
                for name in root_definition_names(schema)
            ]
            if (
                not isinstance(owner_id, str)
                or not owner_id
                or any(not isinstance(kind, str) for kind in branch_kinds)
                or len(set(branch_kinds)) != len(branch_kinds)
            ):
                findings.append({
                    "code": "invalid_aggregate_plus_record_kind_declaration",
                    "schema": schema_rel,
                    "x_schema_id": owner_id,
                    "record_kinds": branch_kinds,
                })
        aggregate_ids: defaultdict[str, list[tuple[str, str | None]]] = defaultdict(list)
        for definition_name in root_definition_names(schema):
            fingerprint = const_fingerprint(defs.get(definition_name, {}))
            runtime_schema_id = fingerprint.get("schema_id")
            if isinstance(runtime_schema_id, str):
                aggregate_ids[runtime_schema_id].append((definition_name, fingerprint.get("record_kind")))
        for runtime_schema_id, members in aggregate_ids.items():
            if len(members) < 2:
                continue
            record_kinds = [record_kind for _, record_kind in members]
            if runtime_schema_id_policy == "aggregate_plus_record_kind_and_action_id":
                if not closed_action_family_is_disjoint(schema, members):
                    findings.append({"code": "invalid_closed_action_schema_identity", "schema": schema_rel, "runtime_schema_id": runtime_schema_id, "definitions": [name for name, _ in members]})
                continue
            if (
                runtime_schema_id_policy != "aggregate_plus_record_kind"
                or schema.get("x-schema-id") != runtime_schema_id
                or any(not isinstance(record_kind, str) for record_kind in record_kinds)
                or len(set(record_kinds)) != len(record_kinds)
            ):
                findings.append({
                    "code": "undocumented_or_stale_aggregate_owner_id",
                    "schema": schema_rel,
                    "runtime_schema_id": runtime_schema_id,
                    "x_schema_id": schema.get("x-schema-id"),
                    "policy": runtime_schema_id_policy,
                    "definitions": [{"definition": name, "record_kind": kind} for name, kind in members],
                })
        pack_id = fixture_pack_id(fixtures)
        try:
            if authored_config is not None:
                positives = authored_positive_cases(fixtures, request_mode=authored_config["request_mode"])
                invalids = authored_invalid_cases(fixtures)
                findings.extend(validate_authored_command_coverage(schema_rel, fixture_rel, schema, fixtures, positives, invalids))
            else:
                positives = legacy_positive_cases(fixtures)
                invalids = []
                invalids.extend(fixtures.get("invalid", []))
                invalids.extend(fixtures.get("negative", []))
                invalids.extend(fixtures.get("negative_cases", []))
                invalids.extend(fixtures.get("pairwise_invalid", []))
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            findings.append({"code": "fixture_envelope_or_materialization_failure", "fixture": fixture_rel, "detail": str(exc)})
            continue
        positive_by_name: dict[str, Any] = {}
        selected_by_name: dict[str, str] = {}
        fully_valid_by_name: dict[str, Any] = {}

        for case in positives:
            counts["positive_cases"] += 1
            name = str(case.get("name", case.get("case_id", "unnamed")))
            value = case.get("value", case.get("record", case.get("instance")))
            positive_by_name[name] = value
            try:
                definition_name, selected = select_definition(schema, case, value, require_valid=True)
                selected_by_name[name] = definition_name
                errors = list(validator_for(schema, selected, schema_registry).iter_errors(value))
                if errors:
                    findings.append({"code": "positive_fixture_rejected", "fixture": fixture_rel, "case": name, "definition": definition_name, "detail": errors[0].message})
                    continue
                # A selected definition can pass while the published aggregate
                # rejects it. Check every positive admitted by a root branch;
                # definitions-only libraries intentionally have no such root.
                if definition_name in root_definition_names(schema):
                    counts["root_positive_cases_checked"] += 1
                    root_errors = list(validator_for(schema, schema, schema_registry).iter_errors(value))
                    if root_errors:
                        findings.append({"code": "positive_root_fixture_rejected", "fixture": fixture_rel, "case": name, "definition": definition_name, "detail": root_errors[0].message})
                        continue
                    counts["root_positive_cases_valid"] += 1
                semantic_failures = contract_semantic_failures(schema_rel, definition_name, value, context=case.get("context"))
                if semantic_failures:
                    findings.append({"code": "positive_semantic_invariant_failure", "fixture": fixture_rel, "case": name, "definition": definition_name, "semantic_failures": semantic_failures})
                    continue
                counts["positive_cases_valid"] += 1
                fully_valid_by_name[name] = value
                definition = defs.get(definition_name, schema)
                identity = primary_identity(definition_name, definition, value)
                if identity:
                    key, identity_value = identity
                    runtime_id_locations[(schema_rel, definition_name, f"{key}={identity_value}")].append(f"{fixture_rel}:{name}")
            except ValueError as exc:
                findings.append({"code": "positive_definition_selection_failed", "fixture": fixture_rel, "case": name, "detail": str(exc)})

            if pack_id is not None:
                for path, nested in walk_values(value):
                    if nested == pack_id:
                        findings.append({"code": "fixture_pack_id_used_as_runtime_value", "fixture": fixture_rel, "case": name, "path": path, "value": pack_id})

            if isinstance(value, dict) and isinstance(value.get("schema_id"), str) and value.get("schema_id") == schema.get("x-schema-id"):
                policy = runtime_schema_id_policy
                record_kind = value.get("record_kind")
                definition = defs.get(selected_by_name.get(name, ""), {})
                kind_const = const_fingerprint(definition).get("record_kind")
                if policy != "aggregate_plus_record_kind" or not isinstance(record_kind, str) or record_kind != kind_const:
                    findings.append({"code": "undocumented_aggregate_runtime_schema_id", "schema": schema_rel, "case": name, "schema_id": value.get("schema_id"), "required_policy": "aggregate_plus_record_kind"})

        if schema_rel in SERVER_REMOTE_OWNER_CHECKS:
            findings.extend(validate_server_remote_inventory(schema_rel, fixture_rel, schema, fixtures, positives))

        # Packet-integration pack checks, scoped by exact pair. Sibling Forge
        # packs sharing the Forge schema never receive main-pack census.
        if (schema_rel, fixture_rel) == ("Plans/azure_devops_setup_contracts.schema.json", "Plans/azure_devops_setup_contract_fixtures.json"):
            findings.extend(validate_azure_setup_pairs(fixtures))
        if (schema_rel, fixture_rel) == ("Plans/git_adapter_command_contracts.schema.json", "Plans/git_adapter_command_contract_fixtures.json"):
            findings.extend({"code": "git_adapter_contract_failure", "fixture": fixture_rel, "detail": problem}
                            for problem in git_command_checks()["problems"])
        if (schema_rel, fixture_rel) == ("Plans/backup_restore_system_contracts.schema.json", "Plans/backup_restore_system_contract_fixtures.json"):
            findings.extend({"code": "backup_verify_depth_failure", "fixture": fixture_rel, "detail": problem}
                            for problem in backup_depth_check(fixtures, schema))
        if (schema_rel, fixture_rel) == (FORGE_SCHEMA_REL, FORGE_MAIN_FIXTURE_REL):
            findings.extend(validate_forge_main_pack(positive_by_name, set(fully_valid_by_name)))
            findings.extend(validate_forge_counterexamples(schema, fixtures, registry=schema_registry))
            findings.extend({"code": "forge_producer_join_failure", "fixture": fixture_rel, "detail": problem}
                            for problem in forge_followup_check())
        if (schema_rel, fixture_rel) == (COMMANDS_SCHEMA_REL, COMMANDS_MAIN_FIXTURE_REL):
            findings.extend(validate_commands_main_pack(schema, fixtures, positive_by_name, set(fully_valid_by_name)))
        if (schema_rel, fixture_rel) == (ONBOARDING_SCHEMA_REL, ONBOARDING_MAIN_FIXTURE_REL):
            try:
                project_fixtures = load_json(ROOT / PROJECT_MAIN_FIXTURE_REL)
            except (OSError, json.JSONDecodeError) as exc:
                findings.append({"code": "onboarding_recovery_project_fixtures_unreadable", "detail": str(exc)})
            else:
                findings.extend(validate_onboarding_recovery_pairs(fixtures, project_fixtures, fully_valid_by_name))

        for case in invalids:
            counts["negative_cases"] += 1
            name = str(case.get("name", case.get("case_id", "unnamed")))
            try:
                is_git_pair = (schema_rel, fixture_rel) == ("Plans/git_adapter_command_contracts.schema.json", "Plans/git_adapter_command_contract_fixtures.json")
                value = git_apply_case(positive_by_name[case["base_valid"]], case) if is_git_pair else materialize_invalid(case, positive_by_name)
                definition_name, selected = select_negative_definition(schema, case, value, selected_by_name)
                accepted = validator_for(schema, selected, schema_registry).is_valid(value)
                semantic_rule = case.get("semantic_rule")
                if is_git_pair and case.get("rejection_layer") == "semantic":
                    semantic_failures = contract_semantic_failures(schema_rel, definition_name, value, context=case.get("context"))
                    if not accepted:
                        findings.append({"code": "semantic_negative_not_structurally_valid", "fixture": fixture_rel, "case": name, "definition": definition_name})
                    elif not semantic_failures:
                        findings.append({"code": "semantic_negative_not_proven", "fixture": fixture_rel, "case": name, "definition": definition_name})
                    else:
                        counts["negative_cases_rejected"] += 1
                elif semantic_rule is not None:
                    semantic_failures = contract_semantic_failures(schema_rel, definition_name, value, context=case.get("context"))
                    if not accepted:
                        findings.append({"code": "semantic_negative_not_structurally_valid", "fixture": fixture_rel, "case": name, "definition": definition_name, "semantic_rule": semantic_rule})
                    elif semantic_rule not in semantic_failures:
                        findings.append({"code": "semantic_negative_not_proven", "fixture": fixture_rel, "case": name, "definition": definition_name, "semantic_rule": semantic_rule, "semantic_failures": semantic_failures})
                    else:
                        counts["negative_cases_rejected"] += 1
                elif case in fixtures.get("pairwise_invalid", []):
                    left = positive_by_name.get(case.get("left_valid"))
                    # Both records must remain structurally valid; rejection is
                    # the authored relation invariant, not a malformed record.
                    if not accepted or not pairwise_invariant_is_violated(left, value):
                        findings.append({"code": "pairwise_negative_not_proven", "fixture": fixture_rel, "case": name, "definition": definition_name})
                    else:
                        counts["negative_cases_rejected"] += 1
                elif accepted:
                    findings.append({"code": "expected_negative_accepted", "fixture": fixture_rel, "case": name, "definition": definition_name})
                else:
                    counts["negative_cases_rejected"] += 1
            except (KeyError, IndexError, TypeError, ValueError) as exc:
                findings.append({"code": "negative_definition_selection_failed", "fixture": fixture_rel, "case": name, "detail": str(exc)})

        if "negative_mutations" in fixtures:
            base = fixtures.get("positive_instance")
            for case in fixtures["negative_mutations"]:
                counts["negative_cases"] += 1
                name = str(case.get("case_id", "unnamed"))
                try:
                    value = pointer_set(base, case["json_pointer"], case.get("replacement"))
                    if validator_for(schema, schema, schema_registry).is_valid(value):
                        findings.append({"code": "expected_negative_accepted", "fixture": fixture_rel, "case": name, "definition": "<root>"})
                    else:
                        counts["negative_cases_rejected"] += 1
                except (KeyError, IndexError, ValueError, TypeError) as exc:
                    findings.append({"code": "negative_mutation_invalid", "fixture": fixture_rel, "case": name, "detail": str(exc)})

    if len(schema_hosts) > 1:
        findings.append({"code": "mixed_schema_hosts", "hosts": {host: paths for host, paths in sorted(schema_hosts.items())}})
    for host, paths in sorted(schema_hosts.items()):
        if host != ALLOWED_SCHEMA_HOST:
            findings.append({"code": "noncanonical_schema_host", "host": host, "schemas": paths})
    for schema_uri, paths in sorted(schema_uri_locations.items()):
        if len(paths) > 1:
            findings.append({"code": "duplicate_full_schema_id", "schema_id": schema_uri, "schemas": paths})
    findings.extend(duplicate_runtime_id_findings(runtime_id_locations))

    report = {
        "check": "validate-new-contracts",
        "status": "pass" if not findings else "fail",
        "claim_boundary": "static_schema_and_fixture_consistency_only",
        "inputs": [{"schema": schema, "fixtures": fixtures} for schema, fixtures in CONTRACT_PAIRS],
        "counts": dict(sorted(counts.items())),
        "findings": findings,
        "failures": findings,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
