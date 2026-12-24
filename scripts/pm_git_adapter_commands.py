#!/usr/bin/env python3
"""Fail-closed static validator for the Git adapter command family.

Validates Plans/git_adapter_command_contract_fixtures.json positive fixtures
against Plans/git_adapter_command_contracts.schema.json, proves every encoded
negative fixture is rejected at its declared layer (schema or semantic),
enforces relational currentness/substitution invariants JSON Schema cannot
express, and pins per-command positive/negative coverage for the SCS-024
commands.

Static schema/fixture evidence only: this validator never executes runtime
behavior and never certifies native handlers, central catalog rows,
production wiring, Event Authority admission, or readiness.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "Plans" / "git_adapter_command_contracts.schema.json"
FIXTURES_PATH = ROOT / "Plans" / "git_adapter_command_contract_fixtures.json"
NEUTRAL_SCHEMA_PATH = ROOT / "Plans" / "source_control_contracts.schema.json"

EXPECTED_FIXTURE_SCHEMA_ID = "pm.git_adapter.contract_fixtures.v1"
EXPECTED_OWNER_SCHEMA = "Plans/git_adapter_command_contracts.schema.json"
EXPECTED_OWNER_UNIT = "SCS-024"
RENAME_COMMAND = "cmd.source_control.branch.rename"
MERGE_COMMAND = "cmd.source_control.branch.merge"
MERGE_PREVIEW = "branch_merge_preview"
STOP_TRACKING_COMMAND = "cmd.source_control.stop_tracking_managed_plans"
STOP_TRACKING_REQUEST = "stop_tracking_managed_plans_request"
STOP_TRACKING_PREVIEW = "stop_tracking_managed_plans_preview"
STOP_TRACKING_RESULT = "stop_tracking_managed_plans_result"
ADMISSION_RECORD = "managed_path_admission_record"
ADMISSION_REF_PREFIX = "pm.w096.admission/"
FINALIZATION_RECEIPT = "source_control_finalization_receipt"
PROMOTION_RECEIPT = "merge_or_promotion_receipt"
HANDOFF_RECEIPTS = {FINALIZATION_RECEIPT, PROMOTION_RECEIPT}
EXPECTED_ADMISSION_BOUNDARIES = {
    "finalization_admitted", "promotion_admitted", "promotion_blocked",
    "finalization_recovered", "promotion_kept", "finalization_skipped",
    "promotion_not_applicable", "branch_merge_recovered", "promotion_range_recovered",
    "promotion_missing_credentials", "standalone_push", "standalone_push_blocked",
    "assistant_squash", "assistant_merge_commit", "assistant_rebase_ff",
    "project_worktree_merge", "remote_sync", "remote_publish", "assistant_pr_auto_push",
    "assistant_pr_create", "forge_review_create", "forge_review_merge_admitted",
    "forge_review_merge_blocked", "forge_review_merge_refused_unpinned_head",
    "standalone_commit", "reviewed_removal_commit", "reviewed_removal_push",
    "existing_branch_interview_shard", "source_control_merge_commit",
    "source_control_merge_forward", "source_control_merge_left_out", "source_control_merge_conflicts_open", "source_control_merge_blocked",
    "source_control_merge_left_out_conflicts_open", "source_control_merge_result_unknown",
}
EXPECTED_ADMISSION_NEGATIVES = {
    "missing_admission_record": "admission_ref_unresolved",
    "duplicate_admission_ref": "admission_ref_count",
    "bound_to_another_receipt": "admission_ref_bound_to_another_result",
    "completed_finalization_with_prospective_tree": "completed_finalization_requires_commit_identity",
    "promoted_with_blocked_record": "result_status_conflicts_with_admission",
    "admitted_with_carried_paths": "invalid_admission_shape",
    "kept_without_consent": "invalid_admission_shape",
    "kept_with_none_needed": "invalid_admission_shape",
    "kept_with_unanswered": "invalid_admission_shape",
    "recovered_finalization_commits_carrying_candidate": "result_commit_does_not_match_admission",
    "recovered_finalization_without_commit_identity": "invalid_admission_shape",
    "recovery_retains_candidate": "recovery_retains_inspected_identity",
    "recovered_branch_merge_commits_carrying_candidate": "result_commit_does_not_match_admission",
    "recovered_promotion_empty_head": "result_commit_does_not_match_admission",
    "opposite_recovery_decision": "invalid_admission_shape",
    "removal_changes_blob": "invalid_admission_shape",
    "removal_wrong_prior_blob": "tracking_removal_receipt_mismatch",
    "removal_wrong_range": "tracking_removal_receipt_mismatch",
    "removal_commit_missing_stop_tracking_result": "tracking_removal_receipt_unresolved",
    "removal_push_missing_stop_tracking_result": "tracking_removal_receipt_unresolved",
    "removal_commit_unrelated_stop_tracking_result": "tracking_removal_receipt_mismatch",
    "removal_push_unrelated_stop_tracking_result": "tracking_removal_receipt_mismatch",
    "removal_commit_refused_stop_tracking_result": "tracking_removal_receipt_not_completed",
    "removal_push_refused_stop_tracking_result": "tracking_removal_receipt_not_completed",
    "forge_merge_admitted_with_carried_paths": "invalid_admission_shape",
    "forge_merge_bound_as_pr_create": "result_command_does_not_match_boundary_kind",
    "assistant_merge_foreign_field": "invalid_boundary_result_shape",
    "worktree_merge_foreign_field": "invalid_boundary_result_shape",
    "assistant_pr_foreign_field": "invalid_boundary_result_shape",
    "standalone_push_missing_required_property": "invalid_boundary_result_shape",
    "assistant_merge_unresolved_merge_ref": "referenced_record_unresolved",
    "worktree_merge_unresolved_receipt_ref": "referenced_record_unresolved",
    "assistant_pr_unresolved_receipt_ref": "referenced_record_unresolved",
    "worktree_merge_denied_receipt_with_admitted_record": "result_status_conflicts_with_admission",
    "assistant_merge_failed_payload_with_admitted_record": "result_status_conflicts_with_admission",
    "assistant_pr_failed_receipt_with_admitted_record": "result_status_conflicts_with_admission",
    "assistant_auto_push_and_pr_same_record": "shared_admission_record_across_boundaries",
    "assistant_pr_bound_as_push_rejected": "invalid_admission_shape",
    "forge_merge_wrong_expected_head": "forge_merge_expected_head_mismatch",
    "source_control_merge_other_commit": "result_commit_does_not_match_admission",
    "source_control_merge_left_out_brings_the_branch": "result_commit_does_not_match_admission",
    "source_control_merge_left_out_names_the_branch": "result_commit_does_not_match_admission",
    "source_control_merge_left_out_conflicts_name_the_branch": "result_commit_does_not_match_admission",
    "source_control_merge_forward_names_a_foreign_commit": "result_commit_does_not_match_admission",
    "source_control_merge_despite_block": "result_status_conflicts_with_admission",
    "source_control_merge_other_target": "result_target_does_not_match_admission",
    "source_control_merge_bound_as_commit": "invalid_admission_shape",
    "rename_receipt_bound_as_merge": "invalid_boundary_result_shape",
    "source_control_merge_prospective_tree": "invalid_admission_shape",
}
COMMAND_BOUNDARY_KINDS = {
    "cmd.forge.review.create": {"pr_create_or_update"},
    "cmd.forge.review.merge": {"forge_review_merge"},
    "cmd.source_control.remote.sync": {"remote_sync"},
    "cmd.source_control.remote.publish": {"push"},
}
KNOWN_BOUNDARY_RESULT_KINDS = {
    FINALIZATION_RECEIPT,
    PROMOTION_RECEIPT,
    "source_control_operation_receipt",
    "ChatWorktreeMergeResultV1",
    "ChatWorktreePrResultV1",
    "WorktreeMergeResultV1",
    "source_control_command_result_v2",
    "GitRemotePublicationResultV2",
    "forge_command_result",
    "git_command_receipt",
}
ASSISTANT_MERGE_STRATEGIES = {
    "assistant_squash": "squash",
    "assistant_merge_commit": "merge",
    "assistant_rebase_ff": "rebase",
}
COMPLETED_RESULT_STATUSES = {"promoted", "complete", "completed", "finalized", "merged", "succeeded"}
DENIED_RESULT_STATUSES = {"blocked", "refused", "unsupported", "failed_before_effect", "failed", "rejected", "cancelled"}
_ADMISSION_VALIDATORS_CACHE: dict[str, Any] | None = None

COMMANDS = (
    "cmd.git.stage",
    "cmd.git.unstage",
    "cmd.source_control.remote.update",
    "cmd.source_control.stash.create",
    "cmd.source_control.stash.apply",
    "cmd.source_control.branch.create",
    "cmd.source_control.branch.delete",
    RENAME_COMMAND,
    MERGE_COMMAND,
    STOP_TRACKING_COMMAND,
)

PERMISSION_CLASS_FOR_COMMAND = {
    "cmd.git.stage": "git.stage",
    "cmd.git.unstage": "git.unstage",
    "cmd.source_control.remote.update": "source_control.remote.update",
    "cmd.source_control.stash.create": "source_control.stash.create",
    "cmd.source_control.stash.apply": "source_control.stash.apply",
    "cmd.source_control.branch.create": "source_control.branch.create",
    "cmd.source_control.branch.delete": "source_control.branch.delete",
    RENAME_COMMAND: "source_control.branch.rename",
    MERGE_COMMAND: "source_control.branch.merge",
    STOP_TRACKING_COMMAND: "source_control.stop_tracking_managed_plans",
}

HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
HEX64_ANY = re.compile(r"^[0-9a-fA-F]{64}$")

# Fail-closed fixture inventory: a validator that accepts an emptied or
# shuffled negative corpus proves nothing. These pins make coverage loss a
# validation failure.
EXPECTED_NEGATIVE_IDS = {
    "neg_stage_absolute_path",
    "neg_stage_traversal_path",
    "neg_stage_hunk_payload_rejected",
    "neg_stage_missing_untracked_flag",
    "neg_unstage_forbids_untracked_flag",
    "neg_unstage_wrong_backend",
    "neg_remote_fetch_url_with_userinfo",
    "neg_remote_push_url_with_credentials",
    "neg_remote_missing_push_urls",
    "neg_stash_create_message_too_long",
    "neg_stash_apply_missing_preview",
    "neg_branch_create_invalid_ref",
    "neg_branch_delete_missing_confirmation",
    "neg_branch_delete_confirmation_false",
    "neg_git_stash_spelling_not_primary",
    "neg_git_branch_spelling_not_primary",
    "neg_accepted_result_carries_receipt",
    "neg_succeeded_result_claims_unknown_effect",
    "neg_unknown_error_allows_retry",
    "neg_identity_substitution_missing_repo",
    "neg_stage_untracked_without_admission",
    "neg_stage_declared_untracked_outside_paths",
    "neg_remote_update_stale_config_generation",
    "neg_permission_class_command_mismatch",
    "neg_receipt_index_generation_regresses",
    "neg_stage_path_with_control_byte",
    "neg_stage_path_with_trailing_space",
    "neg_stop_tracking_missing_currentness_sha256",
    "neg_stop_tracking_available_added_then_edited",
    "neg_stop_tracking_available_staged_then_deleted",
    "neg_stop_tracking_available_untracked",
    "neg_stop_tracking_path_refusal_without_path",
    "neg_stop_tracking_repo_refusal_with_path",
    "neg_branch_rename_missing_new_name",
    "neg_branch_rename_invalid_new_name",
    "neg_branch_rename_same_name",
    "neg_branch_rename_carries_merge_target",
    "neg_branch_merge_missing_preview",
    "neg_branch_merge_into_itself",
    "neg_branch_merge_call_off_without_confirmation",
    "neg_branch_merge_call_off_without_its_merge",
    "neg_branch_merge_receipt_conflicts_without_paths",
    "neg_branch_merge_receipt_conflicts_moved_head",
    "neg_branch_merge_receipt_head_unmoved",
    "neg_branch_merge_called_off_moved_head",
    "neg_branch_rename_receipt_moved_head",
    "neg_branch_merge_preview_forward_with_conflict",
    "neg_branch_merge_preview_forward_from_elsewhere",
    "neg_branch_merge_preview_more_conflicts_than_files",
    "neg_branch_merge_preview_without_commits",
    "neg_branch_merge_preview_without_plan_files",
    "neg_branch_merge_preview_without_plan_files_answer",
    "neg_branch_merge_preview_without_rebuilt_head",
    "neg_branch_merge_preview_plan_file_needs_no_answer",
    "neg_branch_merge_preview_keeps_no_plan_file",
    "neg_branch_merge_preview_left_out_still_named",
    "neg_branch_merge_preview_left_out_not_rebuilt",
    "neg_branch_merge_preview_nothing_left_but_rebuilt",
    "neg_branch_merge_preview_kept_but_rebuilt",
    "neg_branch_merge_preview_left_out_same_head",
    "neg_branch_merge_carries_new_name",
    "neg_branch_merge_missing_step",
    "neg_branch_rename_receipt_without_remotes",
    "neg_branch_merge_receipt_without_branches",
}

EXPECTED_JOIN_VERDICTS = {
    "join_stash_apply_admitted": "admitted",
    "join_branch_delete_admitted": "admitted",
    "join_stash_apply_stale_fence": "stale",
    "join_stash_apply_wrong_target": "substitution",
    "join_branch_delete_expired": "expired",
    "join_branch_delete_guarded_protected": "guarded",
    "join_branch_delete_wrong_branch": "substitution",
    "join_stop_tracking_admitted": "admitted",
    "join_stop_tracking_other_worktree": "substitution",
    "join_stop_tracking_moved_index": "stale",
    "join_stop_tracking_diverged_path": "guarded",
    "join_stop_tracking_cross_preview": "substitution",
    "join_branch_merge_with_conflicts_admitted": "admitted",
    "join_branch_merge_into_protected_admitted": "admitted",
    "join_branch_merge_protected_without_approval": "guarded",
    "join_branch_merge_current_branch_moved": "stale",
    "join_branch_merge_source_branch_moved": "substitution",
    "join_branch_merge_other_target": "substitution",
    "join_branch_merge_other_branch": "substitution",
    "join_branch_merge_branch_gone": "stale",
    "join_branch_merge_uncommitted_work": "guarded",
    "join_branch_merge_nothing_new": "guarded",
    "join_branch_merge_unrelated_history": "guarded",
    "join_branch_merge_already_running": "guarded",
    "join_branch_merge_plan_file_unanswered": "guarded",
    "join_branch_merge_plan_file_kept": "admitted",
    "join_branch_merge_plan_file_left_out": "admitted",
    "join_branch_merge_left_out_then_branch_moved": "substitution",
    "join_branch_merge_only_plan_files_left_out": "guarded",
    "join_branch_merge_call_off_is_no_start": "substitution",
}

EXPECTED_STOP_TRACKING_REFUSALS = {
    "join_stop_tracking_other_worktree": "preview names a different workspace_id",
    "join_stop_tracking_moved_index": "revision fence moved since the preview was produced",
    "join_stop_tracking_diverged_path": "diverged_head_index_disk: .puppet-master/project/plan.md",
    "join_stop_tracking_cross_preview": "confirmation names a different preview_id",
}

EXPECTED_STOP_TRACKING_CONFIRMATIONS = {
    "confirmation:stop-tracking:5": "preview:stop-tracking:5",
    "confirmation:stop-tracking:6": "preview:stop-tracking:6",
}
EXPECTED_STOP_TRACKING_PREVIEWS = {
    "preview_stop_tracking_added_then_edited", "preview_stop_tracking_staged_then_deleted",
    "preview_stop_tracking_matches_surviving_version", "preview_stop_tracking_untracked",
    "preview_stop_tracking_colocated_jujutsu", "preview_stop_tracking_headless_denied",
}

PREVIEW_DEFINITION_FOR_COMMAND = {
    "cmd.source_control.stash.apply": "stash_apply_preview",
    "cmd.source_control.branch.delete": "branch_delete_preview",
    MERGE_COMMAND: MERGE_PREVIEW,
    STOP_TRACKING_COMMAND: STOP_TRACKING_PREVIEW,
}

EXPECTED_SEMANTIC_NEGATIVES = {
    "neg_stop_tracking_available_added_then_edited",
    "neg_stop_tracking_available_staged_then_deleted",
    "neg_stop_tracking_available_untracked",
    "neg_stage_untracked_without_admission",
    "neg_stage_declared_untracked_outside_paths",
    "neg_remote_update_stale_config_generation",
    "neg_permission_class_command_mismatch",
    "neg_receipt_index_generation_regresses",
    "neg_branch_rename_same_name",
    "neg_branch_merge_into_itself",
    "neg_branch_merge_receipt_conflicts_moved_head",
    "neg_branch_merge_receipt_head_unmoved",
    "neg_branch_merge_called_off_moved_head",
    "neg_branch_rename_receipt_moved_head",
    "neg_branch_merge_preview_forward_with_conflict",
    "neg_branch_merge_preview_forward_from_elsewhere",
    "neg_branch_merge_preview_more_conflicts_than_files",
    "neg_branch_merge_preview_left_out_same_head",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_path(path: str) -> list[str | int]:
    tokens: list[str | int] = []
    for segment in path.split("."):
        head, *brackets = segment.split("[")
        if head:
            tokens.append(head)
        for bracket in brackets:
            tokens.append(int(bracket.rstrip("]")))
    return tokens


def _expand_patch_value(value: Any) -> Any:
    if isinstance(value, dict) and set(value.keys()) == {"$repeat"}:
        char, count = value["$repeat"]
        return char * int(count)
    return copy.deepcopy(value)


def apply_case(base_value: Any, case: dict[str, Any], *, require_existing: bool = False) -> Any:
    mutated = copy.deepcopy(base_value)
    for raw_path, raw_value in (case.get("patch") or {}).items():
        tokens = _parse_path(raw_path)
        target: Any = mutated
        for token in tokens[:-1]:
            target = target[token]
        if require_existing and isinstance(target, dict) and tokens[-1] not in target:
            raise KeyError(raw_path)
        target[tokens[-1]] = _expand_patch_value(raw_value)
    for raw_path in case.get("remove") or []:
        tokens = _parse_path(raw_path)
        target: Any = mutated
        for token in tokens[:-1]:
            target = target[token]
        del target[tokens[-1]]
    return mutated


def subschema_errors(schema: dict[str, Any], definition: str, value: Any) -> list[str]:
    """Validate a bare object against one $defs entry, keeping the shared
    $defs reference environment so $ref-bearing subschemas resolve."""
    try:
        import jsonschema
    except ImportError:
        return ["environment_error: jsonschema library unavailable"]
    wrapper = {
        "$schema": schema.get("$schema", "https://json-schema.org/draft/2020-12/schema"),
        "$defs": schema.get("$defs", {}),
        "$ref": f"#/$defs/{definition}",
    }
    validator = jsonschema.Draft202012Validator(wrapper)
    return [error.message for error in sorted(validator.iter_errors(value), key=str)]


def iter_scopes(definition: str, value: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    found: list[tuple[str, dict[str, Any]]] = []
    if definition in {
        "git_command_request",
        "git_command_result",
        "git_command_error",
        "git_command_availability",
        "git_command_disabled_reason",
        "git_permission_decision",
    } and isinstance(value.get("scope"), dict):
        found.append(("scope", value["scope"]))
    disabled = value.get("disabled_reason")
    if definition == "git_command_availability" and isinstance(disabled, dict):
        if isinstance(disabled.get("scope"), dict):
            found.append(("disabled_reason.scope", disabled["scope"]))
    return found


def _is_oid(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX40_RE.match(value) or HEX64_RE.match(value))


def short_branch(branch: Any) -> Any:
    return branch.removeprefix("refs/heads/") if isinstance(branch, str) else branch


def strict_branch_problems(branch: Any) -> list[str]:
    if not isinstance(branch, str):
        return ["branch is not a string"]
    problems: list[str] = []
    short = branch[len("refs/heads/"):] if branch.startswith("refs/heads/") else branch
    if short != branch and short == "":
        problems.append("branch has an empty short name after refs/heads/")
    if branch.startswith("/") or branch.endswith("/") or branch.endswith(".") or branch.endswith(".lock"):
        problems.append(f"branch {branch!r} has a forbidden leading/trailing component")
    if "//" in branch or ".." in branch or "@{" in branch:
        problems.append(f"branch {branch!r} contains a forbidden sequence")
    for char in branch:
        if char.isspace() or char in "~^:?*[\\" or ord(char) < 0x20 or ord(char) == 0x7F:
            problems.append(f"branch {branch!r} contains a forbidden character")
            break
    for component in short.split("/"):
        if component in {"", ".", ".."} or component.startswith(".") or component.endswith(".lock"):
            problems.append(f"branch {branch!r} has a forbidden path component")
            break
    return problems


def strict_path_problems(path: Any) -> list[str]:
    if not isinstance(path, str) or not path:
        return ["path is not a non-empty string"]
    problems: list[str] = []
    if path.startswith("/") or path.startswith("\\") or "\\" in path:
        problems.append(f"path {path!r} is absolute or contains a backslash")
    if path.endswith("/"):
        problems.append(f"path {path!r} has a trailing slash")
    if any(segment == ".." for segment in path.split("/")):
        problems.append(f"path {path!r} escapes the repository")
    if path.startswith(" ") or path.endswith(" "):
        problems.append(f"path {path!r} has a leading or trailing space")
    for segment in path.split("/"):
        if segment.startswith(" ") or segment.endswith(" "):
            problems.append(f"path {path!r} has a segment with a leading or trailing space")
            break
    for char in path:
        if char != " " and (char.isspace() or ord(char) < 0x20 or ord(char) == 0x7F):
            problems.append(f"path {path!r} contains a control byte or non-space whitespace")
            break
    return problems


def scope_semantic_problems(label: str, scope: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    command = scope.get("command_id")
    if scope.get("scm_backend") != "git":
        problems.append(f"{label}: scm_backend must be exactly git")
    state = scope.get("expected_git_state")
    if isinstance(state, dict):
        if state.get("kind") != "git":
            problems.append(f"{label}: expected_git_state.kind must be git")
        head = state.get("head_oid")
        if not _is_oid(head):
            problems.append(f"{label}: expected_git_state.head_oid is not a git OID")
        elif state.get("object_format") == "sha1" and not HEX40_RE.match(head):
            problems.append(f"{label}: sha1 head_oid must be 40 hex chars")
        elif state.get("object_format") == "sha256" and not HEX64_RE.match(head):
            problems.append(f"{label}: sha256 head_oid must be 64 hex chars")
        for gen_key in ("index_generation", "config_generation"):
            gen = state.get(gen_key)
            if not isinstance(gen, int) or gen < 0:
                problems.append(f"{label}: expected_git_state.{gen_key} must be an integer >= 0")
    else:
        problems.append(f"{label}: expected_git_state is missing")
    sha = scope.get("currentness_sha256")
    if not isinstance(sha, str) or not HEX64_ANY.match(sha):
        problems.append(f"{label}: currentness_sha256 must be 64 hex chars")
    for path in scope.get("paths") or []:
        problems.extend(f"{label}: {problem}" for problem in strict_path_problems(path))
    if command == "cmd.git.stage":
        declared = scope.get("untracked_paths_declared") or []
        staged = scope.get("paths") or []
        for path in declared:
            problems.extend(f"{label}: {problem}" for problem in strict_path_problems(path))
            if path not in staged:
                problems.append(f"{label}: declared untracked path {path!r} is outside paths[]")
        if scope.get("include_untracked") is not True and len(declared) > 0:
            problems.append(
                f"{label}: declared untracked paths require include_untracked=true"
            )
    if command == "cmd.git.unstage":
        if "include_untracked" in scope or "untracked_paths_declared" in scope:
            problems.append(f"{label}: unstage must not carry untracked admission fields")
    if command == "cmd.source_control.remote.update":
        if isinstance(state, dict) and scope.get("expected_config_generation") != state.get("config_generation"):
            problems.append(
                f"{label}: expected_config_generation must equal the fenced config generation"
            )
        urls = [scope.get("fetch_url"), *(scope.get("push_urls") or [])]
        for url in urls:
            if isinstance(url, str) and "@" in url:
                problems.append(f"{label}: remote URL {url!r} carries userinfo/credentials")
    if command in {"cmd.source_control.branch.create", "cmd.source_control.branch.delete"}:
        problems.extend(f"{label}: {problem}" for problem in strict_branch_problems(scope.get("branch")))
    if command == "cmd.source_control.branch.create":
        if not _is_oid(scope.get("base_oid")):
            problems.append(f"{label}: base_oid is not a git OID")
    if command == "cmd.source_control.branch.delete":
        if not _is_oid(scope.get("expected_branch_head")):
            problems.append(f"{label}: expected_branch_head is not a git OID")
        if scope.get("dangerous_confirmation") is not True:
            problems.append(f"{label}: branch.delete requires dangerous_confirmation=true")
        if scope.get("irreversibility_disclosed") is not True:
            problems.append(f"{label}: branch.delete requires irreversibility_disclosed=true")
        if not scope.get("preview_ref"):
            problems.append(f"{label}: branch.delete requires an immutable branch/head preview_ref")
    second_branch = {RENAME_COMMAND: "new_branch", MERGE_COMMAND: "into_branch"}.get(command)
    if second_branch is not None and short_branch(scope.get(second_branch)) == short_branch(scope.get("branch")):
        problems.append(f"{label}: {second_branch} must differ from branch")
    if command == "cmd.source_control.stash.apply" and not scope.get("preview_ref"):
        problems.append(f"{label}: stash.apply requires a current preview_ref")
    return problems


def _parse_utc(value: Any) -> Any:
    from datetime import datetime

    if not isinstance(value, str):
        return None
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def preview_semantic_problems(label: str, definition: str, preview: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    if preview.get("scm_backend") != "git":
        problems.append(f"{label}: scm_backend must be exactly git")
    state = preview.get("expected_git_state")
    if isinstance(state, dict):
        head = state.get("head_oid")
        if not _is_oid(head):
            problems.append(f"{label}: expected_git_state.head_oid is not a git OID")
        elif state.get("object_format") == "sha1" and not HEX40_RE.match(head):
            problems.append(f"{label}: sha1 head_oid must be 40 hex chars")
        elif state.get("object_format") == "sha256" and not HEX64_RE.match(head):
            problems.append(f"{label}: sha256 head_oid must be 64 hex chars")
    else:
        problems.append(f"{label}: expected_git_state is missing")
    sha = preview.get("currentness_sha256")
    if not isinstance(sha, str) or not HEX64_ANY.match(sha):
        problems.append(f"{label}: currentness_sha256 must be 64 hex chars")
    produced = _parse_utc(preview.get("produced_at_utc"))
    expires = _parse_utc(preview.get("expires_at_utc"))
    if produced is None or expires is None:
        problems.append(f"{label}: produced/expires timestamps must parse as UTC")
    elif expires <= produced:
        problems.append(f"{label}: expires_at_utc must be after produced_at_utc")
    if definition == "stash_apply_preview":
        for path in preview.get("conflicting_paths") or []:
            problems.extend(f"{label}: {problem}" for problem in strict_path_problems(path))
    if definition == "branch_delete_preview":
        problems.extend(
            f"{label}: {problem}" for problem in strict_branch_problems(preview.get("branch"))
        )
        if not _is_oid(preview.get("expected_branch_head")):
            problems.append(f"{label}: expected_branch_head is not a git OID")
    if definition == MERGE_PREVIEW:
        conflicts = preview["conflicting_paths"]
        if len(conflicts) > preview["changed_file_count"]:
            problems.append(f"{label}: more conflicting paths than changed files")
        if preview["fast_forward"]:
            if conflicts:
                problems.append(f"{label}: a fast-forward cannot conflict")
            if preview["merge_base_oid"] != (state or {}).get("head_oid"):
                problems.append(f"{label}: a fast-forward starts at the current head")
        if preview.get("rebuilt_branch_head") == preview["expected_branch_head"]:
            problems.append(f"{label}: the commits made again without plan files are not those of the branch")
    if definition == STOP_TRACKING_PREVIEW:
        selected = preview["selected_paths"]
        paths = [entry["path"] for entry in selected]
        if len(paths) != len(set(paths)):
            problems.append(f"{label}: selected_paths repeats a path")
        diverged = set()
        for entry in selected:
            path = entry["path"]
            problems.extend(f"{label}: {problem}" for problem in strict_path_problems(path))
            index_blob = entry["index_blob_oid"]
            if index_blob is None:
                if preview["availability"] == "available":
                    problems.append(f"{label}: selected path has no index entry: {path}")
            elif index_blob not in (entry["head_blob_oid"], entry["disk_identity"]["blob_oid"]):
                diverged.add(path)
        refusal = preview.get("refusal", {})
        refusal_path = refusal.get("path")
        if refusal_path is not None and refusal_path not in paths:
            problems.append(f"{label}: refusal must name a selected path")
        if refusal.get("reason_code") == "diverged_head_index_disk" and refusal_path not in diverged:
            problems.append(f"{label}: divergent-version refusal lacks a staged-only version")
        if diverged and preview["availability"] == "available":
            for path in sorted(diverged):
                problems.append(f"{label}: staged-only version requires a path-specific refusal: {path}")
    return problems


def preview_join_verdict(
    request_value: dict[str, Any], preview_definition: str, preview_value: dict[str, Any],
    confirmations: dict[str, str],
) -> tuple[str, str]:
    """Execute the exact request-to-preview revalidation join.

    Returns (verdict, detail) with verdict one of admitted, substitution,
    expired, stale, or guarded. Substitution (wrong record, repository,
    workspace, or target) is checked before expiry, staleness (moved
    revision fence, currentness, permission, FileSafe, or vanished target),
    and guard findings (conflicts, dirty worktree, protected, checked-out,
    or attached).
    """
    scope = request_value.get("scope") or {}
    command = scope.get("command_id")
    if preview_definition != PREVIEW_DEFINITION_FOR_COMMAND.get(command):
        return ("substitution", "preview kind does not match the requested command")
    if preview_value.get("preview_id") != scope.get("preview_ref"):
        return ("substitution", "preview_id does not equal the requested preview_ref")
    if preview_value.get("repo_id") != scope.get("repo_id"):
        return ("substitution", "preview names a different repo_id")
    if preview_value.get("workspace_id") != scope.get("workspace_id"):
        return ("substitution", "preview names a different workspace_id")
    if command == "cmd.source_control.stash.apply":
        if preview_value.get("stash_id") != scope.get("stash_id"):
            return ("substitution", "preview names a different stash_id")
    if command == "cmd.source_control.branch.delete":
        if preview_value.get("branch") != scope.get("branch"):
            return ("substitution", "preview names a different branch")
        if preview_value.get("expected_branch_head") != scope.get("expected_branch_head"):
            return ("substitution", "preview names a different expected branch head")
    if command == MERGE_COMMAND:
        if preview_value.get("branch") != scope.get("branch"):
            return ("substitution", "preview names a different branch")
        if preview_value.get("expected_branch_head") != scope.get("expected_branch_head"):
            return ("substitution", "preview names a different expected branch head")
        if preview_value.get("into_branch") != scope.get("into_branch"):
            return ("substitution", "preview names a different current branch")
    if command == STOP_TRACKING_COMMAND:
        if preview_value.get("repository_context_ref") != scope.get("repository_context_ref"):
            return ("substitution", "preview names a different repository context")
        if preview_value.get("index_identity_ref") != scope.get("index_identity_ref"):
            return ("substitution", "preview names a different worktree index")
        if {entry["path"] for entry in preview_value["selected_paths"]} != set(scope["paths"]):
            return ("substitution", "preview names a different path selection")
        confirmed_preview = confirmations.get(scope.get("confirmation_ref"))
        if confirmed_preview is None:
            return ("guarded", "confirmation_required")
        if confirmed_preview != preview_value["preview_id"]:
            return ("substitution", "confirmation names a different preview_id")
    requested_at = _parse_utc(request_value.get("requested_at_utc"))
    expires_at = _parse_utc(preview_value.get("expires_at_utc"))
    if requested_at is None or expires_at is None:
        return ("stale", "join timestamps do not parse")
    if expires_at <= requested_at:
        return ("expired", "preview expired before the request was made")
    if preview_value.get("expected_git_state") != scope.get("expected_git_state"):
        return ("stale", "revision fence moved since the preview was produced")
    if preview_value.get("currentness_generation") != scope.get("currentness_generation"):
        return ("stale", "currentness generation moved since the preview was produced")
    if preview_value.get("currentness_sha256") != scope.get("currentness_sha256"):
        return ("stale", "currentness hash moved since the preview was produced")
    if preview_value.get("permission_snapshot_ref") != scope.get("permission_snapshot_ref"):
        return ("stale", "permission snapshot moved since the preview was produced")
    if preview_value.get("file_safe_decision_ref") != scope.get("file_safe_decision_ref"):
        return ("stale", "FileSafe decision moved since the preview was produced")
    if command == STOP_TRACKING_COMMAND:
        if preview_value.get("currentness_ref") != scope.get("currentness_ref"):
            return ("stale", "currentness reference moved since the preview was produced")
        if preview_value["availability"] == "refused":
            refusal = preview_value["refusal"]
            path = refusal.get("path")
            return ("guarded", f"{refusal['reason_code']}: {path}" if path is not None else refusal["reason_code"])
    if command == "cmd.source_control.stash.apply":
        if preview_value.get("stash_exists") is not True:
            return ("stale", "preview reports the stash no longer exists")
        if preview_value.get("worktree_clean") is not True:
            return ("guarded", "preview reports a dirty worktree")
        if preview_value.get("conflicting_paths"):
            return ("guarded", "preview reports conflicting paths")
    if command == "cmd.source_control.branch.delete":
        if preview_value.get("branch_exists") is not True:
            return ("stale", "preview reports the branch no longer exists")
        if preview_value.get("protected") is True:
            return ("guarded", "preview reports a protected branch")
        if preview_value.get("checked_out") is True:
            return ("guarded", "preview reports a checked-out branch")
        if preview_value.get("attached_worktree_refs"):
            return ("guarded", "preview reports attached worktrees")
    if command == MERGE_COMMAND:
        if preview_value.get("branch_exists") is not True:
            return ("stale", "preview reports the branch no longer exists")
        if preview_value["merge_in_progress"]:
            return ("guarded", "preview reports a merge in progress")
        if preview_value["merge_base_oid"] is None:
            return ("guarded", "preview reports no common history")
        if preview_value["commit_count"] == 0:
            return ("guarded", "preview reports nothing to merge")
        if preview_value["plan_files_answer"] == "unanswered":
            return ("guarded", "preview names plan files that nobody has answered for")
        if preview_value["uncommitted_paths_in_the_way"]:
            return ("guarded", f"preview reports uncommitted work in the way: {', '.join(preview_value['uncommitted_paths_in_the_way'])}")
        if preview_value["into_protected"] and not scope.get("protected_branch_approval_ref"):
            return ("guarded", "preview reports a protected current branch and the request carries no approval")
    return ("admitted", "request matches the preview on identity, fence, findings, and expiry")


def semantic_problems(definition: str, value: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    for label, scope in iter_scopes(definition, value):
        problems.extend(scope_semantic_problems(label, scope))
    if definition in PREVIEW_DEFINITION_FOR_COMMAND.values():
        problems.extend(preview_semantic_problems("preview", definition, value))
    if definition == "git_command_request" and value.get("scope", {}).get("command_id") == STOP_TRACKING_COMMAND:
        for key in ("permission_snapshot_ref", "file_safe_decision_ref"):
            if value.get(key) != value["scope"].get(key):
                problems.append(f"{key} must match the scope decision")
    if definition == "git_permission_decision":
        scope = value.get("scope") or {}
        expected = PERMISSION_CLASS_FOR_COMMAND.get(scope.get("command_id"))
        if expected is not None and value.get("permission_class") != expected:
            problems.append(
                f"permission_class {value.get('permission_class')!r} does not name {scope.get('command_id')!r}"
            )
        if value.get("authority_widening") is not False:
            problems.append("authority_widening must be false")
        if value.get("secret_material_exposed") is not False:
            problems.append("secret_material_exposed must be false")
    if definition == "git_command_receipt":
        if value.get("reconciled") is True and value.get("effect_state") != "effects_reconciled":
            problems.append("a reconciled receipt must carry effect_state=effects_reconciled")
        if value.get("effect_state") == "effects_reconciled" and value.get("reconciled") is not True:
            problems.append("effects_reconciled requires reconciled=true")
        command, outcome, effect = value.get("scope_command_id"), value.get("outcome"), value.get("effect_summary") or {}
        if command in {RENAME_COMMAND, MERGE_COMMAND} and value.get("after_head_oid") is not None:
            moved = value["after_head_oid"] != value.get("before_head_oid")
            finished_merge = command == MERGE_COMMAND and outcome == "succeeded" and "merged_branch" in effect
            if moved != finished_merge:
                problems.append(f"{command} moves the current branch exactly when a merge finished")
        for key in ("after_head_oid", "after_index_generation", "after_config_generation"):
            before = value.get(key.replace("after_", "before_"))
            after = value.get(key)
            if value.get("effect_state") == "effect_unknown" and after is not None:
                problems.append(f"{key} must stay null while the effect is unknown")
            if key != "after_head_oid" and isinstance(before, int) and isinstance(after, int) and after < before:
                problems.append(f"{key} regresses below its before-generation")
    if definition == "git_command_result":
        if value.get("outcome") == "accepted":
            if not value.get("observable_work_id"):
                problems.append("an accepted result must name its ObservableWork")
            if "operation_receipt_ref" in value:
                problems.append("an accepted result must not carry a terminal receipt")
        if value.get("outcome") != "accepted" and not value.get("operation_receipt_ref"):
            problems.append("a terminal result must carry an operation receipt")
    if definition == "git_command_error":
        if value.get("effect_state") == "effect_unknown":
            if value.get("retry_allowed") is not False:
                problems.append("effect_unknown keeps retry_allowed=false")
            actions = value.get("safe_next_actions") or []
            if "reconcile_effects" not in actions or "retry" in actions:
                problems.append("effect_unknown offers reconciliation-only next actions")
    return problems


def check_neutral_family_separation() -> list[str]:
    """This family is separate: none of its command IDs may appear in the
    nineteen neutral command enum. Reads the neutral schema; never modifies it."""
    problems: list[str] = []
    try:
        neutral = load_json(NEUTRAL_SCHEMA_PATH)
    except (OSError, ValueError) as exc:
        return [f"neutral schema unreadable: {exc}"]
    try:
        neutral_ids = neutral["$defs"]["source_control_command_id"]["enum"]
    except KeyError:
        return ["neutral command enum not found where expected"]
    overlap = [command for command in COMMANDS if command in neutral_ids]
    if overlap:
        problems.append(f"adapter commands leaked into the neutral family: {sorted(overlap)}")
    return problems


def _build_admission_validators(schema: dict[str, Any]) -> dict[str, Any]:
    global _ADMISSION_VALIDATORS_CACHE
    if _ADMISSION_VALIDATORS_CACHE is not None:
        return _ADMISSION_VALIDATORS_CACHE
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    plans = ROOT / "Plans"
    schema_files = [
        "automation_authority_contracts.schema.json",
        "shared_integration_runtime.schema.json",
        "source_control_contracts.schema.json",
        "forge_integration_contracts.schema.json",
        "cross_project_access_contracts.schema.json",
        "ui_command_response.schema.json",
        "full_thread_runtime_contracts.schema.json",
        "shared_runtime_command_contracts.schema.json",
        "application_workflow_contracts.schema.json",
        "project_system_contracts.schema.json",
        "settings_system_contracts.schema.json",
        "shared_integration_runtime_expansion_contracts.schema.json",
        "dch_event_payloads/chat_thread_worktree_merged.schema.json",
        "dch_event_payloads/chat_thread_worktree_merge_failed.schema.json",
        "dch_event_payloads/chat_thread_worktree_pr_created.schema.json",
        "dch_event_payloads/chat_thread_worktree_pr_failed.schema.json",
    ]
    loaded: dict[str, dict[str, Any]] = {"git_adapter_command_contracts.schema.json": schema}
    resources: list[tuple[str, Resource[Any]]] = []
    for rel in schema_files:
        file_path = plans / rel
        if file_path.is_file():
            loaded[rel] = load_json(file_path)
    for rel, contents in loaded.items():
        resource = Resource.from_contents(contents)
        schema_id = contents.get("$id")
        if isinstance(schema_id, str) and schema_id:
            resources.append((schema_id, resource))
        resources.append((f"https://puppetmaster.local/Plans/{rel}", resource))
    registry = Registry().with_resources(resources)

    def make_def_validator(rel: str, def_name: str | None) -> Draft202012Validator:
        doc = loaded[rel]
        if def_name is None:
            return Draft202012Validator(doc, registry=registry)
        wrapper = {
            "$schema": doc.get("$schema", "https://json-schema.org/draft/2020-12/schema"),
            "$defs": doc.get("$defs", {}),
            "$ref": f"#/$defs/{def_name}",
        }
        return Draft202012Validator(wrapper, registry=registry)

    _ADMISSION_VALIDATORS_CACHE = {
        "GitRemotePublicationResultV2": make_def_validator("git_adapter_command_contracts.schema.json", "GitRemotePublicationResultV2"),
        "source_control_command_result_v2": make_def_validator("source_control_contracts.schema.json", "source_control_command_result_v2"),
        "git_command_receipt": make_def_validator("git_adapter_command_contracts.schema.json", "git_command_receipt"),
        "source_control_operation_receipt": make_def_validator("source_control_contracts.schema.json", "operation_receipt"),
        "forge_command_result": make_def_validator("forge_integration_contracts.schema.json", "command_result_v2"),
        "forge_command_request": make_def_validator("forge_integration_contracts.schema.json", "command_request"),
        "forge_review_revision": make_def_validator("forge_integration_contracts.schema.json", "review_revision"),
        "ui_command_response": make_def_validator("ui_command_response.schema.json", None),
        "chat_thread_worktree_merged": make_def_validator("dch_event_payloads/chat_thread_worktree_merged.schema.json", None),
        "chat_thread_worktree_merge_failed": make_def_validator("dch_event_payloads/chat_thread_worktree_merge_failed.schema.json", None),
        "chat_thread_worktree_pr_created": make_def_validator("dch_event_payloads/chat_thread_worktree_pr_created.schema.json", None),
        "chat_thread_worktree_pr_failed": make_def_validator("dch_event_payloads/chat_thread_worktree_pr_failed.schema.json", None),
        "plans_to_code_handoff": Draft202012Validator(load_json(plans / "plans_to_code_handoff.schema.json")),
    }
    return _ADMISSION_VALIDATORS_CACHE


def _is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and len(value) > 0


def admission_result_shape_valid(kind: str, result: Any, validators: dict[str, Any]) -> bool:
    if not isinstance(result, dict):
        return False
    if kind in HANDOFF_RECEIPTS:
        envelope = {"schema_id": "pm.plans_to_code_handoff.v1", "artifact_kind": kind, "payload": result}
        return bool(validators["plans_to_code_handoff"].is_valid(envelope))
    if kind in {"GitRemotePublicationResultV2", "source_control_command_result_v2", "forge_command_result", "source_control_operation_receipt"}:
        return bool(validators[kind].is_valid(result))
    if kind == "git_command_receipt":
        return bool(validators[kind].is_valid(result)) and result["scope_command_id"] == MERGE_COMMAND and not semantic_problems(kind, result)
    if kind == "ChatWorktreeMergeResultV1":
        return set(result.keys()) == {"merge_ref", "receipt_ref"} and _is_non_empty_str(result.get("merge_ref")) and _is_non_empty_str(result.get("receipt_ref"))
    if kind == "ChatWorktreePrResultV1":
        keys = set(result.keys())
        return {"receipt_ref"} <= keys <= {"receipt_ref", "pr_ref"} and all(_is_non_empty_str(result.get(k)) for k in keys)
    if kind == "WorktreeMergeResultV1":
        return set(result.keys()) == {"receipt_ref"} and _is_non_empty_str(result.get("receipt_ref"))
    return False


def admission_result_identity(kind: str, result: dict[str, Any]) -> str | None:
    if kind in HANDOFF_RECEIPTS or kind == "source_control_operation_receipt":
        val = result.get("receipt_id")
    elif kind in {"GitRemotePublicationResultV2", "source_control_command_result_v2", "forge_command_result"}:
        val = result.get("operation_id")
    elif kind == "git_command_receipt":
        val = result.get("command_instance_id")
    elif kind in {"ChatWorktreeMergeResultV1", "ChatWorktreePrResultV1", "WorktreeMergeResultV1"}:
        val = result.get("receipt_ref")
    else:
        return None
    return val if _is_non_empty_str(val) else None


def admission_identity_head(identity: Any) -> str | None:
    if not isinstance(identity, dict):
        return None
    return identity.get("commit_oid") or identity.get("head_oid")


def _ui_response_status(response: dict[str, Any]) -> str | None:
    if response.get("ack_status") == "rejected":
        return "rejected"
    val = response.get("result_status")
    return val if isinstance(val, str) else None


def _resolve_boundary_facts(
    kind: str,
    boundary_kind: str,
    result: dict[str, Any],
    referenced: dict[str, dict[str, Any]],
    validators: dict[str, Any],
) -> tuple[str | None, str | None, str | None, str | None, bool]:
    if kind == FINALIZATION_RECEIPT:
        ctx = result.get("source_control_context")
        commit = ctx.get("head_commit_oid") if isinstance(ctx, dict) else None
        return None, result.get("final_status"), result.get("branch_ref"), commit, True
    if kind == PROMOTION_RECEIPT:
        ctx = result.get("source_control_context")
        commit = ctx.get("head_commit_oid") if isinstance(ctx, dict) else None
        return None, result.get("status"), result.get("destination_ref"), commit, True
    if kind == "GitRemotePublicationResultV2":
        return None, result.get("outcome"), None, None, False
    if kind == "source_control_command_result_v2":
        return None, result.get("status"), None, None, False
    if kind == "forge_command_result":
        return None, result.get("outcome"), None, None, False
    if kind == "source_control_operation_receipt":
        status = result.get("outcome")
        after = result.get("after_revision")
        target = after.get("ref_name") if isinstance(after, dict) else None
        commit = after.get("commit_oid") if isinstance(after, dict) else None
        return None, status, target, commit, status == "succeeded"
    if kind == "git_command_receipt":
        status, target = result["outcome"], result["effect_summary"].get("merged_into_branch")
        target = f"refs/heads/{short_branch(target)}" if target else None
        return None, status, target, result["after_head_oid"], status == "succeeded"
    if kind == "WorktreeMergeResultV1":
        entry = referenced.get(result["receipt_ref"])
        if not isinstance(entry, dict):
            return "referenced_record_unresolved", None, None, None, False
        if entry.get("owner_kind") != "source_control_operation_receipt":
            return "invalid_referenced_record_shape", None, None, None, False
        op_receipt = entry.get("value")
        if not isinstance(op_receipt, dict) or not validators["source_control_operation_receipt"].is_valid(op_receipt):
            return "invalid_referenced_record_shape", None, None, None, False
        if op_receipt.get("receipt_id") != result["receipt_ref"]:
            return "referenced_record_identity_mismatch", None, None, None, False
        status = op_receipt.get("outcome")
        after = op_receipt.get("after_revision")
        target = after.get("ref_name") if isinstance(after, dict) else None
        commit = after.get("commit_oid") if isinstance(after, dict) else None
        return None, status, target, commit, status == "succeeded"
    if kind == "ChatWorktreeMergeResultV1":
        receipt_entry = referenced.get(result["receipt_ref"])
        merge_entry = referenced.get(result["merge_ref"])
        if not isinstance(receipt_entry, dict) or not isinstance(merge_entry, dict):
            return "referenced_record_unresolved", None, None, None, False
        if receipt_entry.get("owner_kind") != "ui_command_response":
            return "invalid_referenced_record_shape", None, None, None, False
        receipt_val = receipt_entry.get("value")
        if not isinstance(receipt_val, dict) or not validators["ui_command_response"].is_valid(receipt_val):
            return "invalid_referenced_record_shape", None, None, None, False
        if receipt_val.get("command_id") != "cmd.chat.worktree.merge" or receipt_val.get("receipt_ref") != result["receipt_ref"]:
            return "referenced_record_identity_mismatch", None, None, None, False
        merge_kind = merge_entry.get("owner_kind")
        if merge_kind not in {"chat_thread_worktree_merged", "chat_thread_worktree_merge_failed"}:
            return "invalid_referenced_record_shape", None, None, None, False
        merge_val = merge_entry.get("value")
        if not isinstance(merge_val, dict) or not validators[merge_kind].is_valid(merge_val):
            return "invalid_referenced_record_shape", None, None, None, False
        expected_strategy = ASSISTANT_MERGE_STRATEGIES.get(boundary_kind)
        if expected_strategy is not None and merge_val.get("strategy") != expected_strategy:
            return "referenced_record_identity_mismatch", None, None, None, False
        receipt_status = _ui_response_status(receipt_val)
        merge_status = "merged" if merge_kind == "chat_thread_worktree_merged" else "failed"
        target_branch = merge_val.get("target_branch")
        target = f"refs/heads/{target_branch}" if _is_non_empty_str(target_branch) else None
        if merge_status == "failed" or receipt_status in DENIED_RESULT_STATUSES:
            return None, "failed", target, None, False
        commit = merge_val.get("result_commit_sha")
        return None, "merged", target, commit, True
    if kind == "ChatWorktreePrResultV1":
        receipt_entry = referenced.get(result["receipt_ref"])
        if not isinstance(receipt_entry, dict):
            return "referenced_record_unresolved", None, None, None, False
        if receipt_entry.get("owner_kind") != "ui_command_response":
            return "invalid_referenced_record_shape", None, None, None, False
        receipt_val = receipt_entry.get("value")
        if not isinstance(receipt_val, dict) or not validators["ui_command_response"].is_valid(receipt_val):
            return "invalid_referenced_record_shape", None, None, None, False
        if receipt_val.get("command_id") != "cmd.chat.worktree.pr" or receipt_val.get("receipt_ref") != result["receipt_ref"]:
            return "referenced_record_identity_mismatch", None, None, None, False
        receipt_status = _ui_response_status(receipt_val)
        target: str | None = None
        if "pr_ref" in result:
            pr_entry = referenced.get(result["pr_ref"])
            if not isinstance(pr_entry, dict):
                return "referenced_record_unresolved", None, None, None, False
            pr_kind = pr_entry.get("owner_kind")
            if pr_kind not in {"chat_thread_worktree_pr_created", "chat_thread_worktree_pr_failed"}:
                return "invalid_referenced_record_shape", None, None, None, False
            pr_val = pr_entry.get("value")
            if not isinstance(pr_val, dict) or not validators[pr_kind].is_valid(pr_val):
                return "invalid_referenced_record_shape", None, None, None, False
            if pr_kind == "chat_thread_worktree_pr_failed":
                return None, "failed", None, None, False
            if receipt_status in DENIED_RESULT_STATUSES:
                return "result_status_conflicts_with_admission", None, None, None, False
            target_branch = pr_val.get("target_branch")
            target = f"refs/heads/{target_branch}" if _is_non_empty_str(target_branch) else None
        return None, receipt_status, target, None, False
    return "unknown_boundary_result_kind", None, None, None, False


def stop_tracking_result_problems(
    result: dict[str, Any],
    previews_by_id: dict[str, dict[str, Any]],
) -> list[str]:
    problems: list[str] = []
    if result.get("outcome") != "succeeded":
        return problems
    removed_paths = result.get("removed_paths") or []
    removed_entries = result.get("removed_entries") or []
    entry_paths = [entry["path"] for entry in removed_entries]
    if len(entry_paths) != len(set(entry_paths)) or set(entry_paths) != set(removed_paths):
        problems.append("removed_entries paths must equal removed_paths one to one")
    preview = previews_by_id.get(result.get("preview_ref", ""))
    if preview is None:
        problems.append(f"preview_ref {result.get('preview_ref')!r} does not resolve to a committed preview")
        return problems
    if preview.get("availability") != "available":
        problems.append("succeeded stop-tracking result cannot bind to a refused preview")
    if preview.get("workspace_id") != result.get("workspace_id"):
        problems.append("stop-tracking result workspace_id differs from its bound preview")
    expected_state = preview.get("expected_git_state") or {}
    if expected_state.get("head_oid") != result.get("head_oid"):
        problems.append("stop-tracking result head_oid differs from its bound preview")
    index_generation = expected_state.get("index_generation")
    if isinstance(index_generation, int) and result.get("post_index_generation", -1) <= index_generation:
        problems.append("stop-tracking result post_index_generation must advance past its bound preview")
    preview_entries = {
        (entry["path"], entry["index_blob_oid"]) for entry in preview.get("selected_paths") or []
    }
    result_entries = {(entry["path"], entry["prior_blob_oid"]) for entry in removed_entries}
    if result_entries != preview_entries:
        problems.append("stop-tracking result removed_entries must equal the bound preview selected_paths")
    return problems


def admission_join_error(
    schema: dict[str, Any],
    boundary: dict[str, Any],
    result: dict[str, Any],
    records: list[dict[str, Any]],
    stop_tracking_results: list[dict[str, Any]],
    referenced_records: dict[str, dict[str, Any]] | None = None,
    validators: dict[str, Any] | None = None,
) -> tuple[str | None, str | None]:
    if not isinstance(boundary, dict) or not isinstance(result, dict):
        return "invalid_boundary_result_shape", None
    kind = boundary.get("kind")
    boundary_kind = boundary.get("boundary_kind")
    if not isinstance(kind, str) or kind not in KNOWN_BOUNDARY_RESULT_KINDS:
        return "unknown_boundary_result_kind", None
    if not isinstance(boundary_kind, str):
        return "invalid_admission_shape", None
    active_validators = validators if validators is not None else _build_admission_validators(schema)
    if not admission_result_shape_valid(kind, result, active_validators):
        return "invalid_boundary_result_shape", None
    result_id = admission_result_identity(kind, result)
    if result_id is None:
        return "invalid_boundary_result_shape", None
    identity = {"kind": kind, "id": result_id}
    bound = [
        record for record in records
        if isinstance(record, dict)
        and record.get("boundary_result") == identity
        and record.get("boundary_kind") == boundary_kind
    ]
    raw_refs = result.get("evidence_refs")
    references = [ref for ref in (raw_refs if isinstance(raw_refs, list) else []) if isinstance(ref, str) and ref.startswith(ADMISSION_REF_PREFIX)]
    referenced = referenced_records if isinstance(referenced_records, dict) else {}
    resolve_err, status, target, commit, expects_commit = _resolve_boundary_facts(
        kind, boundary_kind, result, referenced, active_validators
    )
    if resolve_err is None and ((kind == FINALIZATION_RECEIPT and status == "skipped") or (
        kind == PROMOTION_RECEIPT and result.get("promotion_type") == "not_applicable"
    )):
        return ("unexpected_admission_for_unattempted_boundary" if references or bound else None), None
    if kind in HANDOFF_RECEIPTS:
        if len(references) != 1:
            return "admission_ref_count", None
        ref_pattern = schema["$defs"]["managed_path_admission_ref"]["pattern"]
        if not re.fullmatch(ref_pattern, references[0]):
            return "invalid_admission_ref", None
        record_id = references[0].removeprefix(ADMISSION_REF_PREFIX)
        matches = [record for record in records if isinstance(record, dict) and record.get("record_id") == record_id]
        if len(matches) != 1:
            return "admission_ref_unresolved", None
        if matches[0] not in bound:
            return "admission_ref_bound_to_another_result", None
    if len(bound) != 1:
        return "admission_result_binding_count", None
    record = bound[0]
    record_id = record.get("record_id")
    if not isinstance(record_id, str):
        return "invalid_admission_shape", None
    if subschema_errors(schema, ADMISSION_RECORD, record):
        return "invalid_admission_shape", record_id
    command_id = result.get("command_id")
    if command_id in COMMAND_BOUNDARY_KINDS and boundary_kind not in COMMAND_BOUNDARY_KINDS[command_id]:
        return "result_command_does_not_match_boundary_kind", record_id
    if resolve_err is not None:
        return resolve_err, record_id
    if not isinstance(status, str):
        return "invalid_boundary_result_shape", record_id
    if not set(record["carried_paths"]).issubset(record["managed_paths_inspected"]):
        return "carried_path_outside_inspection", record_id
    if "packaged_path_inspection" in boundary:
        projection = boundary.get("packaged_path_inspection")
        if not isinstance(projection, dict):
            return "packaged_paths_do_not_match_carried_paths", record_id
        logical_paths = projection.get("managed_logical_paths")
        changed_paths = projection.get("changed_paths")
        if not isinstance(logical_paths, list) or not isinstance(changed_paths, list):
            return "packaged_paths_do_not_match_carried_paths", record_id
        docsets = tuple(f"{path}.docset/" for path in logical_paths if isinstance(path, str) and Path(path).suffix in {".md", ".txt"})
        carried = {path for path in changed_paths if isinstance(path, str) and (path in logical_paths or path.startswith(docsets))}
        if carried != set(record["carried_paths"]):
            return "packaged_paths_do_not_match_carried_paths", record_id
    if target is not None and record["target_ref"] != target:
        return "result_target_does_not_match_admission", record_id
    inspected = record.get("inspected") or {}
    if inspected.get("kind") == "outgoing_range" and inspected.get("base_oid") != record.get("pinned_destination_oid", inspected.get("base_oid")):
        return "range_base_does_not_match_destination_pin", record_id

    outcome = record["outcome"]
    completed = status in COMPLETED_RESULT_STATUSES
    denies_effect = outcome in {"blocked", "refused", "refused_before_inspection"}
    if (completed and denies_effect) or (status in DENIED_RESULT_STATUSES and not denies_effect):
        return "result_status_conflicts_with_admission", record_id
    if boundary_kind == "forge_review_merge" and not denies_effect:
        req_ref = boundary.get("forge_merge_request_ref")
        req_entry = referenced.get(req_ref) if isinstance(req_ref, str) else None
        if not isinstance(req_entry, dict) or req_entry.get("owner_kind") != "forge_command_request":
            return "forge_merge_expected_head_mismatch", record_id
        req_val = req_entry.get("value")
        if not isinstance(req_val, dict) or not active_validators["forge_command_request"].is_valid(req_val):
            return "forge_merge_expected_head_mismatch", record_id
        if req_val.get("command_id") != "cmd.forge.review.merge":
            return "forge_merge_expected_head_mismatch", record_id
        rev_ref = (req_val.get("target") or {}).get("review_revision_ref")
        rev_entry = referenced.get(rev_ref) if isinstance(rev_ref, str) else None
        if not isinstance(rev_entry, dict) or rev_entry.get("owner_kind") != "forge_review_revision":
            return "forge_merge_expected_head_mismatch", record_id
        rev_val = rev_entry.get("value")
        if not isinstance(rev_val, dict) or not active_validators["forge_review_revision"].is_valid(rev_val):
            return "forge_merge_expected_head_mismatch", record_id
        expected_rev = (req_val.get("confirmation") or {}).get("expected_revision_ref")
        rev_head = rev_val.get("head_revision")
        rev_base = rev_val.get("base_revision")
        if (
            not isinstance(expected_rev, str)
            or not isinstance(rev_head, str)
            or not isinstance(rev_base, str)
            or expected_rev != rev_head
            or rev_head.removeprefix("git-oid:") != inspected.get("head_oid")
            or rev_base.removeprefix("git-oid:") != inspected.get("base_oid")
        ):
            return "forge_merge_expected_head_mismatch", record_id
    effective_identity = inspected
    if outcome == "recovered":
        effective_identity = record["recovered"]
        before_head = admission_identity_head(inspected)
        if effective_identity == inspected or (before_head is not None and admission_identity_head(effective_identity) == before_head):
            return "recovery_retains_inspected_identity", record_id
        if effective_identity.get("kind") == "outgoing_range" and effective_identity.get("base_oid") != inspected.get("base_oid"):
            return "recovered_range_changes_destination_pin", record_id
    merged_tip = result["effect_summary"].get("merged_branch_tip_oid") if kind == "git_command_receipt" else None
    if merged_tip is not None and effective_identity.get("kind") == "outgoing_range" and merged_tip != effective_identity["head_oid"]:
        return "result_commit_does_not_match_admission", record_id
    if completed:
        expected_commit = admission_identity_head(effective_identity)
        if kind == FINALIZATION_RECEIPT:
            if effective_identity.get("kind") != "candidate_commit" or not expected_commit:
                return "completed_finalization_requires_commit_identity", record_id
            if result.get("commit_ref") != f"oid:{expected_commit}":
                return "result_commit_does_not_match_admission", record_id
        if expected_commit and expects_commit and (commit or "").removeprefix("oid:") != expected_commit:
            return "result_commit_does_not_match_admission", record_id
    if record["decision"] == "reviewed_tracking_removal":
        changes = record["tracking_removals"]
        if len(changes) != len(record["carried_paths"]) or {change["path"] for change in changes} != set(record["carried_paths"]):
            return "tracking_removal_paths_do_not_match_carried_paths", record_id
        consent_ref = record.get("consent_ref")
        st_matches = [
            item for item in stop_tracking_results
            if isinstance(item, dict) and item.get("operation_receipt_ref") == consent_ref
        ]
        if len(st_matches) != 1:
            return "tracking_removal_receipt_unresolved", record_id
        st_result = st_matches[0]
        if st_result.get("outcome") != "succeeded":
            return "tracking_removal_receipt_not_completed", record_id
        result_entries = {
            (entry["path"], entry["prior_blob_oid"])
            for entry in st_result.get("removed_entries") or []
            if isinstance(entry, dict) and "path" in entry and "prior_blob_oid" in entry
        }
        result_paths = set(st_result.get("removed_paths") or [])
        if len(result_entries) != len(result_paths) or {path for path, _ in result_entries} != result_paths:
            return "tracking_removal_receipt_mismatch", record_id
        record_entries = {(change["path"], change["prior_blob_oid"]) for change in changes}
        if record_entries != result_entries:
            return "tracking_removal_receipt_mismatch", record_id
        st_head = st_result.get("head_oid")
        if boundary_kind == "pm_commit":
            if inspected.get("kind") != "candidate_commit":
                return "tracking_removal_receipt_mismatch", record_id
            if st_head is not None and (
                record.get("pinned_destination_oid") != st_head
                or inspected.get("commit_oid") == st_head
            ):
                return "tracking_removal_receipt_mismatch", record_id
            if kind == "source_control_operation_receipt" and st_head is not None:
                before_rev = result.get("before_revision")
                if not isinstance(before_rev, dict) or before_rev.get("commit_oid") != st_head:
                    return "tracking_removal_receipt_mismatch", record_id
        elif boundary_kind == "push":
            if inspected.get("kind") != "outgoing_range":
                return "tracking_removal_receipt_mismatch", record_id
            if st_head is not None and inspected.get("base_oid") != st_head:
                return "tracking_removal_receipt_mismatch", record_id
            commit_matches = [
                other for other in records
                if isinstance(other, dict)
                and other.get("boundary_kind") == "pm_commit"
                and other.get("decision") == "reviewed_tracking_removal"
                and other.get("outcome") == "tracking_removal_published"
                and other.get("consent_ref") == consent_ref
                and other.get("target_ref") == record.get("target_ref")
                and other.get("tracking_removals") == changes
                and other.get("pinned_destination_oid") == inspected.get("base_oid")
                and (other.get("inspected") or {}).get("kind") == "candidate_commit"
                and (other.get("inspected") or {}).get("commit_oid") == inspected.get("head_oid")
            ]
            if len(commit_matches) != 1:
                return "tracking_removal_receipt_mismatch", record_id
    return None, record_id


def admission_pair_error(
    schema: dict[str, Any],
    first_boundary: dict[str, Any],
    first_result: dict[str, Any],
    second_boundary: dict[str, Any],
    second_result: dict[str, Any],
    records: list[dict[str, Any]],
    stop_tracking_results: list[dict[str, Any]],
    referenced_records: dict[str, dict[str, Any]] | None = None,
    validators: dict[str, Any] | None = None,
) -> str | None:
    err1, rec1 = admission_join_error(
        schema, first_boundary, first_result, records, stop_tracking_results, referenced_records, validators
    )
    if err1 is not None:
        return err1
    err2, rec2 = admission_join_error(
        schema, second_boundary, second_result, records, stop_tracking_results, referenced_records, validators
    )
    if err2 is not None:
        return err2
    if rec1 is not None and rec1 == rec2:
        return "shared_admission_record_across_boundaries"
    return None


def apply_admission_case(base_value: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    mutated = apply_case(base_value, case, require_existing=True)
    for field, value in case.get("add", {}).items():
        if field in mutated:
            raise ValueError(f"field already present: {field}")
        mutated[field] = _expand_patch_value(value)
    return mutated


def check_admission_fixtures(schema: dict[str, Any], fixtures: dict[str, Any], report: dict[str, Any]) -> None:
    problems = report["problems"]
    plans = ROOT / "Plans"
    handoff = load_json(plans / "goal_handoff_contract_fixtures.json")["w096_handoff_receipts"]
    handoff_values = {case["name"]: case for case in handoff}
    validators = _build_admission_validators(schema)
    boundaries = fixtures["admission_boundaries"]
    records = fixtures["admission_records"]
    negatives = fixtures["admission_negatives"]
    referenced_list = fixtures.get("admission_referenced_records", [])
    if "reviewed_tracking_removal_receipts" in fixtures:
        problems.append("free-standing reviewed_tracking_removal_receipts list must not supply consent receipts")
    referenced_map: dict[str, dict[str, Any]] = {}
    for entry in referenced_list:
        ref = entry.get("ref")
        owner_kind = entry.get("owner_kind")
        value = entry.get("value")
        if not _is_non_empty_str(ref) or ref in referenced_map:
            problems.append(f"admission referenced record duplicate or invalid ref: {ref!r}")
            continue
        if owner_kind not in validators:
            problems.append(f"admission referenced record {ref}: unknown owner_kind {owner_kind!r}")
            continue
        if not validators[owner_kind].is_valid(value):
            problems.append(f"admission referenced record {ref}: invalid {owner_kind} shape")
            continue
        referenced_map[ref] = entry
    stop_tracking_results = [
        case["value"] for case in fixtures.get("valid", [])
        if case.get("definition") == STOP_TRACKING_RESULT and isinstance(case.get("value"), dict)
    ]
    st_receipt_refs = [item.get("operation_receipt_ref") for item in stop_tracking_results]
    if len(st_receipt_refs) != len(set(st_receipt_refs)):
        problems.append("duplicate stop-tracking operation_receipt_ref in valid fixtures")
    boundary_map = {boundary["name"]: boundary for boundary in boundaries}
    if len(boundary_map) != len(boundaries) or set(boundary_map) != EXPECTED_ADMISSION_BOUNDARIES:
        problems.append("admission boundary inventory mismatch")
    if not boundary_map.get("existing_branch_interview_shard", {}).get("packaged_path_inspection"):
        problems.append("existing-branch interview shard fixture lacks path inspection")
    expected_handoff = {boundary.get("handoff_fixture") for boundary in boundaries if boundary.get("kind") in HANDOFF_RECEIPTS}
    if len(handoff_values) != len(handoff) or set(handoff_values) != expected_handoff:
        problems.append("W-096 handoff fixture inventory mismatch")
    if {case["name"]: case["expect"] for case in negatives} != EXPECTED_ADMISSION_NEGATIVES or len(negatives) != len(EXPECTED_ADMISSION_NEGATIVES):
        problems.append("admission negative inventory mismatch")
    record_indices = {record["record_id"]: i for i, record in enumerate(records)}
    if len(record_indices) != len(records):
        problems.append("duplicate admission record id")
    receipt_values: dict[str, Any] = {}
    joined: list[str] = []
    for name, boundary in boundary_map.items():
        kind = boundary.get("kind")
        if kind in HANDOFF_RECEIPTS:
            case = handoff_values.get(boundary.get("handoff_fixture"))
            if case is None:
                problems.append(f"admission/{name}: missing handoff receipt")
                continue
            result = case["value"]
            if case["definition"] != kind or not admission_result_shape_valid(kind, result, validators):
                problems.append(f"admission/{name}: invalid handoff receipt")
        else:
            result = boundary.get("value")
        receipt_values[name] = result
        error, record_id = admission_join_error(
            schema, boundary, result, records, stop_tracking_results, referenced_map, validators
        )
        if error is not None:
            problems.append(f"admission/{name}: {error}")
        if record_id is not None:
            joined.append(record_id)
    if len(set(joined)) != len(joined) or set(joined) != record_indices.keys():
        problems.append("admission records must each bind to exactly one attempted fixture boundary")
    for case in negatives:
        try:
            name = case["boundary"]
            required = {case[key] for key in ("boundary", "pair_boundary", "pair_receipt_from_boundary") if key in case}
            if missing := required - boundary_map.keys():
                problems.append(f"admission/{case['name']}: missing boundary: {sorted(missing)}")
                continue
            mutated_boundary = apply_admission_case(boundary_map[name], case.get("boundary_patch") or {})
            mutated_result = apply_admission_case(receipt_values[name], case.get("receipt") or {})
            mutated_records = records
            if "record" in case:
                index = record_indices[name]
                mutated_records = records.copy()
                mutated_records[index] = apply_admission_case(records[index], case["record"])
            mutated_referenced = referenced_map
            if "referenced_record" in case:
                ref_spec = case["referenced_record"]
                target_ref = ref_spec["ref"]
                entry = referenced_map[target_ref]
                mutated_referenced = dict(referenced_map)
                mutated_referenced[target_ref] = {**entry, "value": apply_admission_case(entry["value"], ref_spec)}
            if "pair_boundary" in case:
                pair_name = case["pair_boundary"]
                pair_boundary = apply_admission_case(boundary_map[pair_name], case.get("pair_boundary_patch") or {})
                pair_source = case.get("pair_receipt_from_boundary", pair_name)
                pair_result = apply_admission_case(receipt_values[pair_source], case.get("pair_receipt") or {})
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            problems.append(f"admission/{case['name']}: unusable fixture or patch path: {exc}")
            continue
        if "pair_boundary" in case:
            error = admission_pair_error(
                schema,
                mutated_boundary,
                mutated_result,
                pair_boundary,
                pair_result,
                mutated_records,
                stop_tracking_results,
                mutated_referenced,
                validators,
            )
        else:
            error, _ = admission_join_error(
                schema, mutated_boundary, mutated_result, mutated_records, stop_tracking_results, mutated_referenced, validators
            )
        if error != case["expect"]:
            problems.append(f"admission/{case['name']}: {error!r} != {case['expect']!r}")
    report["counts"].update(
        admission_records=len(records),
        admission_boundaries=len(boundaries),
        admission_referenced_records=len(referenced_map),
        admission_negatives=len(negatives),
    )


def run_checks() -> dict[str, Any]:
    report: dict[str, Any] = {"problems": [], "counts": {}}
    problems: list[str] = report["problems"]
    try:
        schema = load_json(SCHEMA_PATH)
    except (OSError, ValueError) as exc:
        problems.append(f"schema unreadable: {exc}")
        return report
    try:
        fixtures = load_json(FIXTURES_PATH)
    except (OSError, ValueError) as exc:
        problems.append(f"fixtures unreadable: {exc}")
        return report

    if fixtures.get("schema_id") != EXPECTED_FIXTURE_SCHEMA_ID:
        problems.append("fixture envelope schema_id mismatch")
    if fixtures.get("owner_schema") != EXPECTED_OWNER_SCHEMA:
        problems.append("fixture envelope owner_schema mismatch")
    if fixtures.get("owner_unit") != EXPECTED_OWNER_UNIT:
        problems.append("fixture envelope owner_unit mismatch")
    ids = schema.get("$defs", {}).get("git_adapter_command_id", {}).get("enum", [])
    if ids != list(COMMANDS) or schema.get("x-git-adapter-commands") != list(COMMANDS):
        problems.append("schema command inventory differs from the SCS-024 commands")
    root_refs = {branch.get("$ref") for branch in schema.get("oneOf", [])}
    for definition in ("git_command_request", MERGE_PREVIEW, STOP_TRACKING_PREVIEW, STOP_TRACKING_RESULT, ADMISSION_RECORD):
        if f"#/$defs/{definition}" not in root_refs:
            problems.append(f"schema root does not admit {definition}")

    valid = fixtures.get("valid", [])
    invalid = fixtures.get("invalid", [])
    by_name = {case["name"]: case for case in valid}
    report["counts"] = {"valid": len(valid), "invalid": len(invalid)}
    if not EXPECTED_STOP_TRACKING_PREVIEWS.issubset(by_name):
        problems.append("stop-tracking preview inventory is incomplete")
    confirmations = fixtures.get("stop_tracking_confirmations", [])
    confirmation_ids = {item["confirmation_ref"]: item["preview_id"] for item in confirmations}
    if confirmation_ids != EXPECTED_STOP_TRACKING_CONFIRMATIONS or len(confirmation_ids) != len(confirmations):
        problems.append("stop-tracking confirmation inventory mismatch")

    problems.extend(check_neutral_family_separation())

    stop_tracking_previews_by_id = {
        case["value"]["preview_id"]: case["value"]
        for case in valid
        if case.get("definition") == STOP_TRACKING_PREVIEW
        and isinstance(case.get("value"), dict)
        and isinstance(case["value"].get("preview_id"), str)
    }
    request_commands: set[str] = set()
    for case in valid:
        name = case.get("name", "<unnamed>")
        definition = case.get("definition")
        value = case.get("value")
        if definition not in schema.get("$defs", {}):
            problems.append(f"valid/{name}: unknown definition {definition!r}")
            continue
        schema_messages = subschema_errors(schema, definition, value)
        for message in schema_messages:
            problems.append(f"valid/{name}: schema: {message}")
        if isinstance(value, dict):
            if definition != STOP_TRACKING_PREVIEW or not schema_messages:
                for problem in semantic_problems(definition, value):
                    problems.append(f"valid/{name}: semantic: {problem}")
            if definition == STOP_TRACKING_RESULT and not schema_messages:
                for problem in stop_tracking_result_problems(value, stop_tracking_previews_by_id):
                    problems.append(f"valid/{name}: semantic: {problem}")
            if definition == "git_command_request" and isinstance(value.get("scope"), dict):
                command = value["scope"].get("command_id")
                request_commands.add(command)
                if command == STOP_TRACKING_COMMAND:
                    for message in subschema_errors(schema, STOP_TRACKING_REQUEST, value):
                        problems.append(f"valid/{name}: stop-tracking request pointer: {message}")

    for command in COMMANDS:
        if command not in request_commands:
            problems.append(f"coverage: {command} has no positive request fixture")

    actual_negatives = {case.get("name") for case in invalid}
    if actual_negatives != EXPECTED_NEGATIVE_IDS:
        missing = sorted(EXPECTED_NEGATIVE_IDS - actual_negatives)
        extra = sorted(actual_negatives - EXPECTED_NEGATIVE_IDS)
        if missing:
            problems.append(f"negative inventory missing: {missing}")
        if extra:
            problems.append(f"negative inventory has unpinned cases: {extra}")

    negative_commands: set[str] = set()
    for case in invalid:
        name = case.get("name", "<unnamed>")
        definition = case.get("definition")
        base_name = case.get("base_valid")
        layer = case.get("rejection_layer")
        negative_commands.add(case.get("command"))
        base = by_name.get(base_name)
        if base is None:
            problems.append(f"invalid/{name}: unknown base_valid {base_name!r}")
            continue
        if definition != base.get("definition"):
            problems.append(f"invalid/{name}: definition {definition!r} differs from base")
            continue
        if layer not in {"schema", "semantic"}:
            problems.append(f"invalid/{name}: rejection_layer must be schema or semantic")
            continue
        if (name in EXPECTED_SEMANTIC_NEGATIVES) != (layer == "semantic"):
            problems.append(f"invalid/{name}: rejection_layer does not match its pin")
            continue
        try:
            mutated = apply_case(base["value"], case)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            problems.append(f"invalid/{name}: unusable patch/remove: {exc}")
            continue
        schema_messages = subschema_errors(schema, definition, mutated)
        semantic_messages = semantic_problems(definition, mutated) if isinstance(mutated, dict) else []
        if layer == "schema":
            if not schema_messages:
                problems.append(f"invalid/{name}: schema unexpectedly accepted the mutation")
        else:
            if schema_messages:
                problems.append(f"invalid/{name}: schema rejected a semantic-layer case: {schema_messages[0]}")
            if not semantic_messages:
                problems.append(f"invalid/{name}: semantics unexpectedly accepted the mutation")

    for command in COMMANDS:
        if command not in negative_commands:
            problems.append(f"coverage: {command} has no negative fixture")

    joins = fixtures.get("preview_joins", [])
    report["counts"]["preview_joins"] = len(joins)
    actual_joins = {join.get("name") for join in joins}
    if set(actual_joins) != set(EXPECTED_JOIN_VERDICTS):
        missing = sorted(set(EXPECTED_JOIN_VERDICTS) - set(actual_joins))
        extra = sorted(set(actual_joins) - set(EXPECTED_JOIN_VERDICTS))
        if missing:
            problems.append(f"join inventory missing: {missing}")
        if extra:
            problems.append(f"join inventory has unpinned cases: {extra}")
    preview_ids = [case["value"].get("preview_id") for case in valid if case.get("definition") in PREVIEW_DEFINITION_FOR_COMMAND.values()]
    if len(preview_ids) != len(set(preview_ids)):
        problems.append("valid preview census reuses a physical preview_id")
    for join in joins:
        name = join.get("name", "<unnamed>")
        request_case = by_name.get(join.get("request"))
        preview_case = by_name.get(join.get("preview"))
        if request_case is None or request_case.get("definition") != "git_command_request":
            problems.append(f"join/{name}: request does not name a valid request fixture")
            continue
        if preview_case is None or preview_case.get("definition") not in PREVIEW_DEFINITION_FOR_COMMAND.values():
            problems.append(f"join/{name}: preview does not name a valid preview fixture")
            continue
        preview_value = preview_case["value"]
        if preview_case["definition"] == STOP_TRACKING_PREVIEW and subschema_errors(schema, STOP_TRACKING_PREVIEW, preview_value):
            problems.append(f"join/{name}: stop-tracking preview is structurally invalid")
            continue
        if "patch" in join:
            if not isinstance(join["patch"], dict) or not join["patch"]:
                problems.append(f"join/{name}: counterfactual patch is empty")
                continue
            try:
                preview_value = apply_case(preview_value, join)
            except (KeyError, IndexError, TypeError, ValueError) as exc:
                problems.append(f"join/{name}: unusable counterfactual patch: {exc}")
                continue
            schema_messages = subschema_errors(schema, preview_case["definition"], preview_value)
            semantic_messages = (
                semantic_problems(preview_case["definition"], preview_value)
                if preview_case["definition"] != STOP_TRACKING_PREVIEW or not schema_messages else []
            )
            if schema_messages or semantic_messages:
                problems.append(f"join/{name}: counterfactual preview must remain individually valid: {schema_messages or semantic_messages}")
                continue
            if preview_value.get("preview_id") != preview_case["value"].get("preview_id"):
                problems.append(f"join/{name}: counterfactual preview changed identity, masking the named join")
                continue
        verdict, detail = preview_join_verdict(
            request_case["value"], preview_case["definition"], preview_value, confirmation_ids
        )
        expected = EXPECTED_JOIN_VERDICTS.get(name)
        if join.get("expect") != expected:
            problems.append(f"join/{name}: declared expect does not match its pin")
        if verdict != expected:
            problems.append(f"join/{name}: verdict {verdict} ({detail}) != pinned {expected}")
        expected_detail = EXPECTED_STOP_TRACKING_REFUSALS.get(name, join.get("expect_detail"))
        if name in EXPECTED_STOP_TRACKING_REFUSALS or "expect_detail" in join:
            if join.get("expect_detail") != expected_detail or detail != expected_detail:
                problems.append(f"join/{name}: detail {detail!r} != pinned {expected_detail!r}")

    report["counts"]["request_commands"] = sorted(request_commands)
    report["counts"]["negative_commands"] = sorted(c for c in negative_commands if c)
    try:
        check_admission_fixtures(schema, fixtures, report)
    except (ImportError, OSError, IndexError, ValueError, TypeError, KeyError) as exc:
        problems.append(f"admission fixtures unreadable: {exc}")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the Git adapter command contract family.")
    parser.add_argument("--json", action="store_true", help="Emit a machine-readable report.")
    args = parser.parse_args(argv)
    report = run_checks()
    problems = report["problems"]
    if args.json:
        print(json.dumps({"ok": not problems, **report}, indent=2, sort_keys=True))
    else:
        counts = report["counts"]
        print(f"schema:    {SCHEMA_PATH}")
        print(f"fixtures:  {FIXTURES_PATH}")
        print(f"valid:     {counts.get('valid')}  invalid: {counts.get('invalid')}  joins: {counts.get('preview_joins')}")
        if problems:
            print(f"FAIL: {len(problems)} problem(s)")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print("PASS: git adapter command family is internally consistent")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
