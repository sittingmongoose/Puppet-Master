#!/usr/bin/env python3
"""Fail-closed validation for the canonical resolved Touch Closure Matrix.

Discovery is pointer-scoped: command-looking provenance text inside an owner
schema is never promoted into the actionable inventory. Optional path arguments
support isolated fixture testing without weakening canonical defaults.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import unquote

from jsonschema import Draft202012Validator
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_wiring_inventory import RETIRED_PROJECTS_REFRESH_COMMANDS, projects_refresh_action_inventory


def find_repository_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "Plans" / "00-plans-index.md").is_file():
            return candidate
    raise RuntimeError(f"cannot locate PuppetMaster repository root from {start}")


ROOT = find_repository_root(Path(__file__).resolve().parent)
REGISTRY_PATH = ROOT / "Plans" / "touch_closure.json"
ACTION_SOURCES_PATH = ROOT / "Plans" / "touch_closure_action_sources.json"
SCHEMA_PATH = ROOT / "Plans" / "touch_closure.schema.json"
ADJUDICATION_PATH = (
    ROOT
    / "Plans"
    / "server_command_gap_adjudication.json"
)
PRODUCTION_WIRING_PATH: Path | None = ROOT / "Plans" / "Wiring_Matrix.production.json"
CENTRAL_MAP_PATH = (
    ROOT
    / "scratchpad"
    / "approval-gated-touch-closure-packet-custody-20260831-001"
    / "central-contract-map"
    / "central-contract-map.json"
)
COMMANDS_LOCAL_ACTIONS = frozenset({
    "commands.create",
    "commands.update",
    "commands.delete",
    "commands.preview",
    "commands.import_preview",
    "commands.import_commit",
    "commands.export",
    "commands.reset_all",
})
COMMANDSC_SETTINGS_ACTIONS = frozenset({
    "settings.commands_shortcuts.shortcut_bind",
    "settings.commands_shortcuts.shortcut_remove",
    "settings.commands_shortcuts.shortcuts_reset",
    "settings.commands_shortcuts.shortcuts_backup",
    "settings.commands_shortcuts.hints_toggle",
    "settings.commands_shortcuts.layout_select",
    "settings.commands_shortcuts.palette_toggle",
    "settings.commands_shortcuts.presentation",
})
ACTION_RE = re.compile(
    r"^(?:(?:cmd|ui|settings)\.[a-z0-9_.-]+"
    r"|commands\.(?:create|update|delete|preview|import_preview|import_commit|export|reset_all)"
    r"|projects\.(?:list|status|search|read_file|read_chat|read_plans)"
    r"|computer\.(?:screen|pointer|keys))$"
)
# TOKEN_RE stays narrow on purpose: commands.* local IDs are admitted only via
# the exact census enum below, never by promoting ambient prose mentions.
TOKEN_RE = re.compile(r"\b(?:cmd|ui|settings)\.[a-z0-9_.-]+")
STALE_CENTRAL_UI_ACTIONS = {
    "ui.onboarding.choose_project",
    "ui.onboarding.choose_provider",
    "ui.onboarding.choose_server_branch",
    "ui.guided_tour.keep_layout",
    "ui.guided_tour.restore_layout",
}
REJECTED_COMMAND_CANDIDATES = {
    "cmd.authentication.sign_in",
    "cmd.back_seat_driver.mode.set",
    "cmd.settings.category.reset",
    "cmd.settings.open_notifications",
    "cmd.settings.suggestion.dismiss",
}
RETIRED_PACKET_COMMANDS = {"cmd.settings.bloom.open"}
REPOSITORY_LOCAL_PACKET_TOKENS = {
    "cmd.repository_automation.binding.select",
    "cmd.source_control.backup_history.open",
}
CONNECTION_DRAFT_LOCAL_PACKET_TOKENS = {"cmd.connection.draft.open_details"}
# 2026-11-04: P2-01 aligns Settings Transfer and Saved setups consumer labels; packet identity is unchanged.
ADJUDICATION_SHA256 = "d33aef98ef2c440bbc93ca72c9a81f6508ff0fb5010037a0cb59c7923d72fa6d"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    start_at = text.find(start)
    if start_at < 0:
        raise ValueError(f"missing start marker {start!r}")
    end_at = text.find(end, start_at + len(start))
    if end_at < 0:
        raise ValueError(f"missing end marker {end!r} after {start!r}")
    return text[start_at:end_at]


def tokens(text: str) -> set[str]:
    return {match.group(0).rstrip(".") for match in TOKEN_RE.finditer(text)}


def schema_enum_actions(path: str, *pointers: str) -> set[str]:
    """Extract actions only from exact, named JSON-Pointer enum locations."""

    document = load_json(ROOT / path)
    found: set[str] = set()
    for pointer in pointers:
        node = resolve_json_pointer(document, pointer)
        if not isinstance(node, list):
            raise ValueError(f"{path}#{pointer}: action enum pointer does not resolve to an array")
        for action in node:
            if not isinstance(action, str) or not ACTION_RE.fullmatch(action):
                raise ValueError(f"{path}#{pointer}: non-action enum value {action!r}")
            found.add(action)
    return found


def settings_ui_actions() -> set[str]:
    data = load_json(ROOT / "Plans" / "settings_system_contract_fixtures.json")
    found: set[str] = set(data.get("ui_action_contracts", {}).keys())

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            action = value.get("ui_action_id")
            if isinstance(action, str) and action.startswith("settings."):
                found.add(action)
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(data)
    return found


def plans_action_sources() -> dict[str, set[str]]:
    """Read independent owner lists, never concept generators or resolved Touch rows.

    The lists preserve the bounded product census after the illustrative concept
    controllers retire. They confer no command, handler or runtime authority.
    """

    document = load_json(ACTION_SOURCES_PATH)
    if not isinstance(document, dict) or set(document) != {"version", "owner_doc", "scope", "sources"}:
        raise ValueError("Touch action sources: invalid document fields")
    if type(document["version"]) is not int or document["version"] != 1:
        raise ValueError("Touch action sources: unsupported version")
    if document["owner_doc"] != "Plans/UI_Wiring_Rules.md":
        raise ValueError("Touch action sources: invalid owner document")
    if not isinstance(document["scope"], str) or not document["scope"].strip():
        raise ValueError("Touch action sources: missing scope")
    sources = document["sources"]
    if not isinstance(sources, dict) or set(sources) != {
        "systems_local", "guided_tour", "home_layout", "projects_refresh_commands",
        "projects_refresh_local", "projects_refresh_tools",
    }:
        raise ValueError("Touch action sources: invalid source groups")
    found: dict[str, set[str]] = {}
    for name, source in sources.items():
        if not isinstance(source, dict) or set(source) != {"owner_refs", "actions"}:
            raise ValueError(f"Touch action sources {name}: invalid source fields")
        refs = source["owner_refs"]
        if (not isinstance(refs, list) or not refs
                or any(not isinstance(ref, str) for ref in refs) or len(set(refs)) != len(refs)):
            raise ValueError(f"Touch action sources {name}: invalid owner references")
        for ref in refs:
            path_ref, separator, fragment = ref.partition("#")
            path = Path(path_ref)
            if (path.parent != Path("Plans") or path.suffix not in {".md", ".json"}
                    or path.suffix == '.md' and (not separator or not fragment)):
                raise ValueError(f"Touch action sources {name}: invalid owner reference {ref!r}")
            failure = validate_repository_ref(ref)
            if failure:
                raise ValueError(f"Touch action sources {name}: {failure}")
            if path.suffix == ".md" and not re.search(
                r"^plan_unit_id: " + re.escape(fragment) + r"$", read(path_ref), re.MULTILINE,
            ):
                raise ValueError(f"Touch action sources {name}: unresolved owner unit {ref}")
        actions = source["actions"]
        if (not isinstance(actions, list) or not actions
                or any(not isinstance(action, str) or not ACTION_RE.fullmatch(action) for action in actions)
                or len(set(actions)) != len(actions)):
            raise ValueError(f"Touch action sources {name}: invalid or duplicate actions")
        found[name] = set(actions)
    return found


def gap_repair_inventory() -> dict[str, tuple[str, str, str]]:
    """Read only the explicitly admitted WM-056 command/profile/owner table."""
    source = read("Plans/Wiring_Matrix.md")
    start = "<!-- gap-repair-touch-inventory-20260910:start -->"
    end = "<!-- gap-repair-touch-inventory-20260910:end -->"
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError("gap-repair inventory requires one exact bounded table")
    body = between(source, start, end).splitlines()[1:]
    result = {}
    profiles = set()
    for line in body:
        if not line.strip() or line in {
            "| Canonical command | Touch profile | Canonical owner PlanUnit |",
            "|---|---|---|",
        }:
            continue
        match = re.fullmatch(
            r"\| `(cmd\.[a-z0-9_.]+)` \| `(TCP-GAP-[0-9]{3})` \| `(Plans/[^`#]+\.md)#([A-Z][A-Z0-9]*-[0-9]{3})` \|",
            line,
        )
        if match is None:
            raise ValueError(f"invalid gap-repair inventory row: {line}")
        command, profile, owner, unit = match.groups()
        if command in result or profile in profiles:
            raise ValueError("duplicate gap-repair command or profile")
        result[command] = (profile, owner, unit)
        profiles.add(profile)
    if len(result) != 38:
        raise ValueError(f"gap-repair inventory must contain its exact 38 commands, found {len(result)}")
    catalog = read("Plans/UI_Command_Catalog.md")
    missing = [command for command in result
               if not re.search(r"^\| `" + re.escape(command) + r"` \|", catalog, re.M)]
    if missing:
        raise ValueError(f"gap-repair commands absent from primary catalog declarations: {missing}")
    return result


def expected_inventory() -> tuple[dict[str, tuple[str, str, str]], list[str]]:
    """Build the independent expected action -> (profile, kind, disposition) map."""

    expected: dict[str, tuple[str, str, str]] = {}
    inventory_failures: list[str] = []
    action_sources = plans_action_sources()

    def add(profile: str, kind: str, actions: Iterable[str], disposition: str = "partial") -> None:
        for action in actions:
            if not ACTION_RE.fullmatch(action):
                raise ValueError(f"non-action token in expected inventory: {action}")
            prior = expected.get(action)
            value = (profile, kind, disposition)
            if prior is not None and prior != value:
                raise ValueError(f"conflicting expected owner/profile for {action}: {prior} vs {value}")
            expected[action] = value

    add(
        "TCP-SET-CMD",
        "command",
        {
            "cmd.settings.open",
            "cmd.settings.transaction.preview",
            "cmd.settings.transaction.apply",
            "cmd.settings.transaction.rollback",
            "cmd.settings.export",
        },
    )
    settings_ui = settings_ui_actions()
    route_actions = {
        "settings.onboarding.open",
        "settings.onboarding.run_again",
        "settings.guided_tour.resume",
        "settings.guided_tour.replay",
        "settings.doctor.open",
        "settings.doctor.remediation.open",
    }
    add("TCP-SET-ROUTE", "ui_action", route_actions)
    add("TCP-SET-UI", "ui_action", settings_ui - route_actions)
    project = schema_enum_actions(
        "Plans/project_system_contracts.schema.json",
        "/$defs/project_action_id/enum",
    )
    add("TCP-PROJECT", "command", {item for item in project if item.startswith("cmd.")})
    add("TCP-PROJECT", "ui_action", {item for item in project if item.startswith("ui.")})
    project_schema = load_json(ROOT / "Plans" / "project_system_contracts.schema.json")
    export_action = resolve_json_pointer(
        project_schema, "/$defs/project_plan_package_export_request/properties/command_id/const"
    )
    if not isinstance(export_action, str):
        raise ValueError("Project Plan Package export request command_id must be a string constant")
    add("TCP-PROJECT-PLAN-PACKAGE-EXPORT", "command", [export_action])
    add(
        "TCP-PROJECT-COMPOSITION",
        "command",
        schema_enum_actions(
            "Plans/project_system_contracts.schema.json",
            "/$defs/ProjectCompositionCommandId/enum",
        ),
    )
    add(
        "TCP-PROJECT-COMPOSITION-LOCAL",
        "ui_action",
        schema_enum_actions(
            "Plans/project_system_contracts.schema.json",
            "/$defs/ProjectCompositionLocalActionId/enum",
        ),
    )
    add(
        "TCP-NAMED",
        "command",
        schema_enum_actions(
            "Plans/named_plan_system_contracts.schema.json",
            "/$defs/named_plan_command_id/enum",
        ),
    )

    server_text = read("Plans/Server_System.md")
    server = tokens(between(server_text, "### 4.1 Canonical command family requiring central integration", "### 4.3 UI projection grammar"))
    server_rejected = {"cmd.server.reconnect", "cmd.server.resume"}
    server_supplemental = {
        "cmd.server.bootstrap.start",
        "cmd.client.pair.start",
        "cmd.client.pair.approve",
        "cmd.client.pair.reject",
        "cmd.client.pair.cancel",
        "cmd.client.revoke",
    }
    server_actions = {
        item
        for item in server
        if item.startswith(("cmd.server.", "cmd.client."))
        and item not in server_rejected
    }
    add(
        "TCP-SERVER",
        "command",
        server_actions - server_supplemental,
    )
    add("TCP-SERVER-SUPPLEMENTAL", "command", server_supplemental)

    remote_text = read("Plans/Remote_Access_System.md")
    remote = tokens(between(remote_text, "### 4.1 Canonical command family requiring central integration", "### 4.2 Settings and status projection"))
    remote_aliases = {
        "cmd.remote_access.open_details",
        "cmd.remote_access.tailscale.check",
        "cmd.remote_access.tailscale.configure",
        "cmd.remote_access.tailscale.component.check",
        "cmd.remote_access.tailscale.serve.disable",
        "cmd.remote_access.tailscale.serve.enable",
        "cmd.remote_access.tailscale.serve.test",
    }
    remote_link_aliases = {"cmd.remote_access.remote_link.test"}
    add(
        "TCP-REMOTE",
        "command",
        {item for item in remote if item.startswith("cmd.remote_access.")}
        - remote_aliases
        - remote_link_aliases,
    )
    add("TCP-REMOTE-ALIAS", "command_alias", remote_aliases)
    add("TCP-REMOTE-LINK-ALIAS", "command_alias", remote_link_aliases)

    backup_text = read("Plans/Backup_Restore_System.md")
    backup = tokens(between(backup_text, "### 4.1 Canonical command families requiring central integration", "### 4.2 Normal and advanced UI"))
    add("TCP-BACKUP", "command", {item for item in backup if item.startswith(("cmd.backup.", "cmd.restore."))})

    browser_text = read("Plans/Section15_MVP_Promoted_Features_Spec.md")
    browser_contract = between(browser_text, "Required command-catalog rows are:", "Command and event lists here")
    browser_aliases = {"cmd.browser.run_code", "cmd.browser.evaluate"}
    auth_browser = {"cmd.authentication.start", "cmd.authentication.cancel", "cmd.authentication.resume"}
    browser = {
        item
        for item in tokens(browser_contract)
        if item.startswith("cmd.browser.")
        and item not in browser_aliases
        and item not in {"cmd.browser.auth"}
    }
    add("TCP-BROWSER", "command", browser)
    add("TCP-BROWSER-ALIAS", "command_alias", browser_aliases)
    add("TCP-AUTH-BROWSER", "command", auth_browser)

    capture_text = read("Plans/Test_Capture_and_Motion_Evidence.md")
    capture = tokens(between(capture_text, "Required command-catalog rows are:", "Browser recording aliases"))
    testing_consumers = {"cmd.testing.session.open", "cmd.testing.session.watch", "cmd.testing.session.background", "cmd.testing.session.redaction.inspect", "cmd.testing.export_bundle"}
    artifact_consumers = {"cmd.artifacts.play_recording", "cmd.artifacts.watch_recording"}
    add("TCP-TESTING-EVIDENCE", "command", capture & testing_consumers)
    add("TCP-ARTIFACT-RECORDING", "command", capture & artifact_consumers)
    add("TCP-CAPTURE", "command", {item for item in capture if item.startswith(("cmd.testing.", "cmd.artifacts."))} - testing_consumers - artifact_consumers)

    scm_text = read("Plans/Source_Control_System.md")
    scm = tokens(between(scm_text, "The command owner must register the following exact primary identities:", "### 3.2 Canonical events"))
    scm_alias = {"cmd.source_control.select_worktree"}
    add("TCP-SCM", "command", {item for item in scm if item.startswith("cmd.source_control.")} - scm_alias)
    add("TCP-SCM-ALIAS", "command_alias", scm_alias)
    git_adapter_commands = schema_enum_actions(
        "Plans/git_adapter_command_contracts.schema.json",
        "/$defs/git_adapter_command_id/enum",
    )
    stop_tracking = {"cmd.source_control.stop_tracking_managed_plans"}
    add("TCP-GIT-ADAPTER", "command", git_adapter_commands - stop_tracking)
    add("TCP-GIT-ADAPTER-STOP-TRACKING", "command", git_adapter_commands & stop_tracking)

    jj_text = read("Plans/Jujutsu_Integration.md")
    jj = tokens(between(jj_text, "### 3.1 Canonical command inventory", "### 3.2 JJ receipt extension"))
    add("TCP-JJ", "command", {item for item in jj if item.startswith("cmd.jujutsu.") and item != "cmd.jujutsu"})

    forge_text = read("Plans/Forge_Integrations.md")
    forge = tokens(between(forge_text, "### 3.1 Canonical commands", "Setup reuses shared runtime commands:"))
    add("TCP-FORGE", "command", {item for item in forge if item.startswith("cmd.forge.")})
    add(
        "TCP-REPOSITORY-LOCAL",
        "ui_action",
        schema_enum_actions(
            "Plans/final_gui_interaction_contracts.schema.json",
            "/$defs/local_action_common_request/properties/action_id/enum",
        ),
    )
    add(
        "TCP-INTEGRATION-CONNECTION",
        "command",
        {f"cmd.integration.connection.{suffix}" for suffix in ("add", "activate", "update", "test", "remove", "open_details")},
    )
    add(
        "TCP-CONNECTION-DRAFT-ALIAS",
        "command_alias",
        {
            "cmd.connection.draft.create",
            "cmd.connection.activate",
            "cmd.connection.update",
            "cmd.connection.test",
            "cmd.connection.remove",
            "cmd.connection.open_details",
        },
    )
    add(
        "TCP-CONNECTION-DRAFT-LOCAL",
        "ui_action",
        {"ui.integration.connection.draft.open_details"},
    )
    add(
        "TCP-AUTH-PROFILE",
        "command",
        {f"cmd.auth_profile.{suffix}" for suffix in ("sign_in", "sign_out", "verify", "cancel", "retry", "submit_code", "open_official_page", "select")},
    )
    add(
        "TCP-INSTALL",
        "command",
        {f"cmd.installation.{suffix}" for suffix in ("install", "select", "verify", "repair", "rollback")},
    )
    add("TCP-GITHUB-PR", "command_alias", {"cmd.github.pr.create"})
    add("TCP-FORGE-PR-COMPAT", "command_alias", {"cmd.source_control.pr.create", "cmd.source_control.pr.merge"})
    add(
        "TCP-SIR-POST-AUTH-ALIAS",
        "command_alias",
        {"cmd.auth_session.resume", "cmd.auth_session.submit_code", "cmd.credential.add"},
    )

    add(
        "TCP-ONBOARD",
        "ui_action",
        schema_enum_actions(
            "Plans/product_onboarding_contracts.schema.json",
            "/$defs/onboarding_action_request/properties/action_id/enum",
        ),
    )
    guided_local_actions = schema_enum_actions(
        "Plans/guided_tour_contracts.schema.json",
        "/$defs/guided_tour_action_request/properties/action_id/enum",
    )
    exact_guided_local_actions = {
        "ui.guided_tour.start",
        "ui.guided_tour.next",
        "ui.guided_tour.show_me",
        "ui.guided_tour.back",
        "ui.guided_tour.pause",
        "ui.guided_tour.resume",
        "ui.guided_tour.skip",
        "ui.guided_tour.focus_route",
        "ui.guided_tour.toggle_eli5",
        "ui.guided_tour.finish",
        "ui.guided_tour.replay",
    }
    if guided_local_actions != exact_guided_local_actions:
        raise ValueError(
            "Guided Tour exact eleven-action inventory drift: missing=%s extra=%s"
            % (
                sorted(exact_guided_local_actions - guided_local_actions),
                sorted(guided_local_actions - exact_guided_local_actions),
            )
        )
    guided_focus_action = "ui.guided_tour.focus_route"
    if guided_focus_action not in guided_local_actions:
        raise ValueError(f"Guided Tour typed local focus action missing from schema: {guided_focus_action}")
    add("TCP-TOUR", "ui_action", guided_local_actions - {guided_focus_action})
    doctor_actions = schema_enum_actions(
        "Plans/doctor_contracts.schema.json",
        "/$defs/doctor_action_request/properties/action_id/enum",
    )
    add("TCP-DOCTOR", "ui_action", doctor_actions - {"ui.doctor.copy_diagnostics"})
    add("TCP-DOCTOR-GAP-LOCAL", "ui_action", {"ui.doctor.copy_diagnostics"})

    plugin_text = read("Plans/Plugins_System.md")
    plugin_section = between(
        plugin_text,
        "### Command, event, receipt, and wiring disposition",
        "### GUI and reverse coverage",
    )
    plugin = {item for item in tokens(plugin_section) if item.startswith("cmd.agent_plugin.")}
    exact_plugin_commands = {
        f"cmd.agent_plugin.{suffix}"
        for suffix in (
            "scan",
            "install",
            "update",
            "enable",
            "disable",
            "reload",
            "remove",
            "validate",
            "review_changes",
            "rollback",
            "open_details",
            "open_logs",
        )
    }
    if plugin != exact_plugin_commands:
        raise ValueError(
            "Plugins System exact command inventory drift: missing=%s extra=%s"
            % (sorted(exact_plugin_commands - plugin), sorted(plugin - exact_plugin_commands))
        )
    add("TCP-PLUGIN", "command", plugin)
    add("TCP-PERF", "command", {"cmd.environment.connect", "cmd.environment.reconnect", "cmd.environment.disconnect"})
    add("TCP-BSD", "command", {"cmd.bsd.set"})
    for action, (profile, _owner, _unit) in gap_repair_inventory().items():
        add(profile, "command", {action})
    add("TCP-USAGE", "command", {"cmd.nav.open_usage_subject"})

    system_locals = action_sources["systems_local"]
    local_profiles = {
        "TCP-SET-LOCAL": {
            "ui.settings.browser_scm_tab.select",
            "ui.settings.server_tab.select",
            "ui.settings.route.open",
        },
        "TCP-CAPTURE-LOCAL": {"ui.capture.policy.inspect"},
        "TCP-NAMED-LOCAL": {"ui.named_plan.inspect"},
        "TCP-PERF-LOCAL": {"ui.performance.evidence.inspect"},
        "TCP-PLANNING-LOCAL": {"ui.planning_wizard.open"},
        "TCP-PROJECT-SYNC-LOCAL": {
            "ui.settings.project_sync.client.inspect",
            "ui.settings.project_sync.clients.preview_manage",
            "ui.settings.project_sync.conflict.preview_policy",
            "ui.settings.project_sync.conflict.preview_simulation",
            "ui.settings.project_sync.continuity.preview",
            "ui.settings.project_sync.continuity.preview_edit",
            "ui.settings.project_sync.diagnostic.inspect",
            "ui.settings.project_sync.diagnostics.preview_export",
            "ui.settings.project_sync.diagnostics.preview_run",
            "ui.settings.project_sync.location.preview_add",
            "ui.settings.project_sync.location.preview_edit",
            "ui.settings.project_sync.project.preview_copy",
            "ui.settings.project_sync.project.preview_move",
            "ui.settings.project_sync.remote.preview_add",
            "ui.settings.project_sync.remote.preview_edit",
            "ui.settings.project_sync.remote.preview_import",
            "ui.settings.project_sync.remote.preview_remove",
            "ui.settings.project_sync.remote.preview_test",
            "ui.settings.project_sync.remote.preview_toggle",
            "ui.settings.project_sync_tab.select",
        },
    }
    expected_system_locals = set().union(*local_profiles.values())
    for profile, actions in local_profiles.items():
        add(profile, "ui_action", actions)
    # DL-153 (lead rulings R2, R4): the NieR Mode editor's open, close and replay and the sound
    # library's look filter and takes disclosure are Settings-owned typed local presentation
    # actions under the same profile. Their owners are SSYS-043 and F3-599 and their concept is
    # a separate owner surface, so they are outside the systems-local census below.
    add(
        "TCP-SET-LOCAL",
        "ui_action",
        {
            "ui.settings.nier_editor.open",
            "ui.settings.nier_editor.close",
            "ui.settings.nier_editor.replay",
            "ui.settings.pip_editor.open",
            "ui.settings.pip_editor.close",
            "ui.settings.pip_editor.replay",
            "ui.settings.sound_library.look.select",
            "ui.settings.sound_library.takes.toggle",
        },
    )
    if expected_system_locals != system_locals:
        raise ValueError(
            "Touch system local owner action inventory drift: missing=%s extra=%s"
            % (sorted(expected_system_locals - system_locals), sorted(system_locals - expected_system_locals))
        )

    guided_tokens = action_sources["guided_tour"]
    effective_guided_actions = {item for item in guided_tokens if ACTION_RE.fullmatch(item)}
    effective_guided_local_actions = {
        item for item in effective_guided_actions if item.startswith("ui.guided_tour.")
    }
    if effective_guided_local_actions != guided_local_actions:
        inventory_failures.append(
            "Guided Tour owner/schema action inventory drift: "
            f"schema_missing={sorted(effective_guided_local_actions - guided_local_actions)}, "
            f"owner_missing={sorted(guided_local_actions - effective_guided_local_actions)}"
        )
    add("TCP-GUIDED-NAV", "ui_action", {guided_focus_action})
    # Reuse domain owners, not the predecessor concept-local Chat spellings.
    # This closed projection admits only these four already catalogued routes;
    # it must not turn the entire ambient catalog into a new Touch denominator.
    # DL-126: the tour shows the example answer in simple words only through
    # Explain this reply simply (one extra reply); the quick ELI5 switch changes
    # later replies only. cmd.chat.eli5.explain_reply is catalogued (UCC-174) but
    # not admitted to production wiring (Wiring_Matrix.production.exclusions.json,
    # candidate_not_registered), so its Touch row stays blocked until admission.
    guided_domain_actions = {
        "TCP-TOUR-PERSONA": {"cmd.persona.select"},
        "TCP-TOUR-CHAT": {"cmd.chat.send", "cmd.chat.eli5.set", "cmd.chat.eli5.explain_reply"},
    }
    guided_non_admitted = {"cmd.chat.eli5.explain_reply"}
    catalog_tokens = tokens(read("Plans/UI_Command_Catalog.md"))
    for profile, actions in guided_domain_actions.items():
        if not actions <= catalog_tokens:
            raise ValueError(f"Guided Tour domain routes absent from canonical catalog: {sorted(actions - catalog_tokens)}")
        if not actions <= effective_guided_actions:
            inventory_failures.append(f"Guided Tour reused domain routes missing from owner census: {sorted(actions - effective_guided_actions)}")
        add(profile, "command", actions - guided_non_admitted)
        add(profile, "command", actions & guided_non_admitted, "blocked")
    add("TCP-PANEL", "command", {"cmd.panel.switch", "cmd.panel.undock", "cmd.panel.redock"})
    add("TCP-WIDGET", "command", {"cmd.widget.add", "cmd.widget.remove", "cmd.widget.configure"})
    add("TCP-WIDGET-MOTION", "command", {"cmd.widget.move", "cmd.widget.resize"})
    add(
        "TCP-HOME-LAYOUT",
        "command",
        {
            "cmd.workspace_layout.move_surface",
            "cmd.workspace_layout.resize_surface",
            "cmd.workspace_layout.set_collapsed",
            "cmd.workspace_layout.reset",
        },
    )
    if "cmd.nav.focus_route" in guided_tokens:
        raise ValueError("Guided Tour must use typed local ui.guided_tour.focus_route, not the optional command alias")
    required_home_layout = {"cmd.workspace_layout.set_collapsed", "cmd.workspace_layout.reset"}
    home_tokens = action_sources["home_layout"]
    if not required_home_layout <= home_tokens:
        raise ValueError(f"Home required layout commands missing from owner census: {sorted(required_home_layout - home_tokens)}")

    add("TCP-HOVER", "presentation", {"ui.hover_tag.show", "ui.hover_tag.hide", "ui.hover_tag.dismiss", "ui.hover_tag.reposition"})
    add("TCP-TOOL-DISCOVERY", "command", {"cmd.tool.discover"})
    # CS-081 Commands & Shortcuts census: eight Commands-owned local file
    # actions from the exact owner enum plus eight Settings-owned transaction
    # bindings/view rows. All sixteen are ui_action partials under TCP-CMDSC;
    # no catalog primary or production row is minted here.
    census_commands_actions = schema_enum_actions(
        "Plans/commands_shortcuts_contracts.schema.json",
        "/$defs/census_action_id/enum",
    )
    if census_commands_actions != set(COMMANDS_LOCAL_ACTIONS):
        raise ValueError(
            "Commands census exact eight-action inventory drift: missing=%s extra=%s"
            % (
                sorted(set(COMMANDS_LOCAL_ACTIONS) - census_commands_actions),
                sorted(census_commands_actions - set(COMMANDS_LOCAL_ACTIONS)),
            )
        )
    add("TCP-CMDSC", "ui_action", census_commands_actions)
    add("TCP-CMDSC", "ui_action", set(COMMANDSC_SETTINGS_ACTIONS))
    # PM7 DL-235..256: exact owner/schema action enums, never ambient prose or Touch rows.
    for profile, kind, definition in [
        ("TCP-PM7-PROJECT", "command", "project_command_id"),
        ("TCP-PM7-WORK", "command", "work_command_id"),
        ("TCP-PM7-LOCAL", "ui_action", "project_local_action_id"),
        ("TCP-PM7-LOCAL", "ui_action", "work_local_action_id"),
        ("TCP-PM7-LOCAL", "ui_action", "activity_local_action_id"),
        ("TCP-SET-LOCAL", "ui_action", "pip_local_action_id"),
    ]:
        add(profile, kind, schema_enum_actions(
            "Plans/pm7_build_contracts.schema.json", "/$defs/" + definition + "/enum"))
    # DL-272: one Models route command, sourced from its closed owner enum.
    add("TCP-FREE-MODELS-ROUTE-DISABLE", "command", schema_enum_actions(
        "Plans/free_models_route_contracts.schema.json", "/$defs/route_command_id/enum"))
    reused_owner_profiles = {
        "cmd.browser.open_workspace_preview": "TCP-PM7-BROWSER-OPEN",
        "cmd.chat.schedule_message.cancel": "TCP-PM7-SCHEDULE-CANCEL",
        "cmd.terminal.rerun": "TCP-PM7-TERMINAL-RERUN",
    }
    if schema_enum_actions("Plans/pm7_build_contracts.schema.json", "/$defs/reused_work_command_id/enum") != set(reused_owner_profiles):
        inventory_failures.append("Reused Work command/profile inventory differs")
    for command, profile in reused_owner_profiles.items():
        add(profile, "command", {command})
    uncovered_guided_actions = sorted(effective_guided_actions - set(expected))
    if uncovered_guided_actions:
        inventory_failures.append(
            "Guided Tour effective emitted actions lack retained owner/concept inventory entries: "
            f"{uncovered_guided_actions}"
        )
    # The finite companion supplies revised per-action contracts. Its census
    # is checked against independent typed/local/Tools owners, never Touch data.
    expected.update(projects_refresh_action_inventory(ROOT, action_sources))
    return expected, inventory_failures


def repository_path(ref: str) -> Path | None:
    if not ref.startswith(("Plans/", "Concepts/", "scripts/")):
        return None
    relative = ref.split("#", 1)[0].split(":", 1)[0]
    return ROOT / relative


def resolve_json_pointer(document: Any, fragment: str) -> Any:
    """Resolve one URI-fragment JSON Pointer, failing on prose-style anchors."""

    pointer = unquote(fragment)
    if pointer == "":
        return document
    if not pointer.startswith("/"):
        raise ValueError("fragment is not an exact JSON Pointer")
    current = document
    for encoded in pointer[1:].split("/"):
        token = encoded.replace("~1", "/").replace("~0", "~")
        if isinstance(current, list):
            if not token.isdigit():
                raise ValueError(f"list index is not an unsigned integer: {token!r}")
            index = int(token)
            if index >= len(current):
                raise ValueError(f"list index out of range: {index}")
            current = current[index]
        elif isinstance(current, dict):
            if token not in current:
                raise ValueError(f"object member does not exist: {token!r}")
            current = current[token]
        else:
            raise ValueError(f"cannot traverse through {type(current).__name__}")
    return current


def external_disposition_inventory(
    descriptor: dict[str, Any],
) -> tuple[dict[str, tuple[str, str]], set[str], list[str], dict[str, Any]]:
    """Project one hash-bound Settings disposition registry into required Touch rows.

    Returns supplemental action -> (kind, disposition), non-actionable source
    tokens, validation failures, and registry statistics. The packet spellings are
    never copied into the matrix as commands or aliases: only their admitted
    canonical targets, typed local actions, manager-owner commands, and named
    presentation projections become required rows.
    """

    failures: list[str] = []
    supplemental: dict[str, tuple[str, str]] = {}
    non_actionable: set[str] = set()
    registry_id = descriptor.get("registry_id", "<missing-registry-id>")
    source_path = descriptor.get("source_path", "")
    path = ROOT / source_path
    if not path.is_file():
        return supplemental, non_actionable, [f"{registry_id}: disposition registry source is missing: {source_path}"], {}

    source_bytes = path.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    if source_sha256 != descriptor.get("source_sha256"):
        failures.append(
            f"{registry_id}: disposition registry hash drift: "
            f"expected {descriptor.get('source_sha256')}, found {source_sha256}"
        )
    try:
        document = json.loads(source_bytes)
        records = resolve_json_pointer(document, descriptor.get("json_pointer", ""))
    except (json.JSONDecodeError, ValueError) as error:
        return supplemental, non_actionable, failures + [f"{registry_id}: registry resolution failed: {error}"], {}
    if not isinstance(records, dict):
        return supplemental, non_actionable, failures + [f"{registry_id}: resolved registry is not an object"], {}

    allowed_dispositions = {
        "reuse_canonical_command",
        "superseded_by_typed_local_ui_action",
        "retired_bakeoff_only",
        "rejected_with_reason",
    }
    disposition_counts: Counter[str] = Counter()
    canonical_targets: set[str] = set()
    typed_local_actions: set[str] = set()
    for source_token, record in records.items():
        if not isinstance(source_token, str) or not source_token.startswith("cmd.") or not ACTION_RE.fullmatch(source_token):
            failures.append(f"{registry_id}: invalid packet command token {source_token!r}")
            continue
        if not isinstance(record, dict):
            failures.append(f"{registry_id}: {source_token} disposition record is not an object")
            continue
        disposition = record.get("disposition")
        if disposition not in allowed_dispositions:
            failures.append(f"{registry_id}: {source_token} has unsupported disposition {disposition!r}")
            continue
        disposition_counts[disposition] += 1
        replacements = record.get("replacement_command_ids")
        typed_local = record.get("typed_local_ui_action_id")
        typed_schema = record.get("typed_local_payload_schema_ref")
        reason = record.get("reason")
        native_claim = record.get("native_handler_claim")
        if not isinstance(replacements, list) or any(
            not isinstance(item, str) or not item.startswith("cmd.") or not ACTION_RE.fullmatch(item)
            for item in replacements
        ):
            failures.append(f"{registry_id}: {source_token} replacement_command_ids are invalid")
            replacements = []
        if not isinstance(reason, str) or not reason.strip():
            failures.append(f"{registry_id}: {source_token} has no disposition reason")
        if native_claim is not False:
            failures.append(f"{registry_id}: {source_token} must not claim a native handler")

        if disposition == "reuse_canonical_command":
            if not replacements:
                failures.append(f"{registry_id}: {source_token} reuse has no canonical target")
            if typed_local is not None or typed_schema is not None:
                failures.append(f"{registry_id}: {source_token} reuse also declares a local action")
            canonical_targets.update(replacements)
            if source_token not in replacements:
                non_actionable.add(source_token)
        elif disposition == "superseded_by_typed_local_ui_action":
            if replacements:
                failures.append(f"{registry_id}: {source_token} local-action supersession also declares replacements")
            if not isinstance(typed_local, str) or not typed_local.startswith("settings.") or not ACTION_RE.fullmatch(typed_local):
                failures.append(f"{registry_id}: {source_token} has an invalid typed local action")
            else:
                typed_local_actions.add(typed_local)
            if not isinstance(typed_schema, str) or not typed_schema.startswith("#/"):
                failures.append(f"{registry_id}: {source_token} has no exact typed-local payload schema ref")
            non_actionable.add(source_token)
        else:
            if replacements or typed_local is not None or typed_schema is not None:
                failures.append(f"{registry_id}: {source_token} retired/rejected record admits an action")
            non_actionable.add(source_token)

    expected_counts = descriptor.get("expected_disposition_counts", {})
    if dict(disposition_counts) != expected_counts:
        failures.append(
            f"{registry_id}: disposition partition drift: expected {expected_counts}, "
            f"found {dict(sorted(disposition_counts.items()))}"
        )
    if len(records) != descriptor.get("expected_token_count"):
        failures.append(
            f"{registry_id}: token denominator drift: expected {descriptor.get('expected_token_count')}, found {len(records)}"
        )
    if len(canonical_targets) != descriptor.get("canonical_target_count"):
        failures.append(
            f"{registry_id}: canonical-target denominator drift: expected "
            f"{descriptor.get('canonical_target_count')}, found {len(canonical_targets)}"
        )
    if len(typed_local_actions) != descriptor.get("typed_local_ui_action_count"):
        failures.append(
            f"{registry_id}: typed-local denominator drift: expected "
            f"{descriptor.get('typed_local_ui_action_count')}, found {len(typed_local_actions)}"
        )

    manager_registry = document.get("manager_registry", {})
    named_projections = document.get("named_visible_state_projections", {})
    if not isinstance(manager_registry, dict):
        failures.append(f"{registry_id}: manager_registry is not an object")
        manager_registry = {}
    if not isinstance(named_projections, dict):
        failures.append(f"{registry_id}: named_visible_state_projections is not an object")
        named_projections = {}
    if len(manager_registry) != descriptor.get("manager_registry_count"):
        failures.append(
            f"{registry_id}: manager denominator drift: expected {descriptor.get('manager_registry_count')}, "
            f"found {len(manager_registry)}"
        )
    if len(named_projections) != descriptor.get("named_projection_count"):
        failures.append(
            f"{registry_id}: named-projection denominator drift: expected {descriptor.get('named_projection_count')}, "
            f"found {len(named_projections)}"
        )

    manager_actions: set[str] = set()
    for manager_key, manager in manager_registry.items():
        if not isinstance(manager, dict):
            failures.append(f"{registry_id}: manager {manager_key!r} is not an object")
            continue
        owner_actions = manager.get("owner_action_ids", [])
        if not isinstance(owner_actions, list):
            failures.append(f"{registry_id}: manager {manager_key!r} owner_action_ids is not an array")
            continue
        for action in owner_actions:
            if not isinstance(action, str) or not action.startswith("cmd.") or not ACTION_RE.fullmatch(action):
                failures.append(f"{registry_id}: manager {manager_key!r} has invalid owner action {action!r}")
            else:
                manager_actions.add(action)

    named_actions = {f"settings.manager.{key}" for key in named_projections}
    for action in canonical_targets | manager_actions:
        supplemental[action] = ("command", "blocked" if action == "cmd.artifacts.open_panel" else "partial")
    for action in typed_local_actions:
        supplemental[action] = ("ui_action", "partial")
    for action in named_actions:
        supplemental[action] = ("presentation", "partial")

    stats = {
        "registry_id": registry_id,
        "source_sha256": source_sha256,
        "token_count": len(records),
        "disposition_counts": dict(sorted(disposition_counts.items())),
        "canonical_target_count": len(canonical_targets),
        "typed_local_ui_action_count": len(typed_local_actions),
        "manager_registry_count": len(manager_registry),
        "manager_owner_action_count": len(manager_actions),
        "named_projection_count": len(named_actions),
        "required_touch_action_count": len(supplemental),
        "non_actionable_source_count": len(non_actionable),
    }
    return supplemental, non_actionable, failures, stats


def adjudication_inventory() -> tuple[
    dict[str, tuple[str, str]],
    dict[str, str],
    set[str],
    list[str],
    dict[str, Any],
]:
    """Extract the exact 171-row server-gap partition without prose scanning.

    New commands and alias source spellings become required Touch actions.
    Typed-local predecessor spellings and explicit rejections become required
    exclusions, while only each typed ``ui.*`` target becomes actionable.
    """

    failures: list[str] = []
    supplemental: dict[str, tuple[str, str]] = {}
    alias_targets: dict[str, str] = {}
    excluded_sources: set[str] = set()
    if not ADJUDICATION_PATH.is_file():
        return supplemental, alias_targets, excluded_sources, [
            f"server-gap adjudication is missing: {ADJUDICATION_PATH}"
        ], {}
    source_bytes = ADJUDICATION_PATH.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    if source_sha256 != ADJUDICATION_SHA256:
        failures.append(
            "server-gap adjudication hash drift: "
            f"expected {ADJUDICATION_SHA256}, found {source_sha256}"
        )
    try:
        document = json.loads(source_bytes)
    except json.JSONDecodeError as error:
        return supplemental, alias_targets, excluded_sources, failures + [
            f"server-gap adjudication JSON load failed: {error}"
        ], {}
    rows = document.get("rows", [])
    if not isinstance(rows, list):
        return supplemental, alias_targets, excluded_sources, failures + [
            "server-gap adjudication rows is not an array"
        ], {}

    disposition_counts: Counter[str] = Counter()
    sir_disposition_counts: Counter[str] = Counter()
    seen_tokens: set[str] = set()
    allowed = {
        "new_canonical_required",
        "approved_alias_to_exact",
        "typed_local_ui_action",
        "rejected_with_reason",
    }
    for position, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            failures.append(f"server-gap row {position} is not an object")
            continue
        token = row.get("token")
        target = row.get("proposed_exact_target")
        disposition = row.get("disposition")
        if not isinstance(token, str) or not token.startswith("cmd.") or not ACTION_RE.fullmatch(token):
            failures.append(f"server-gap row {position} has invalid command token {token!r}")
            continue
        if token in seen_tokens:
            failures.append(f"server-gap duplicate source token {token}")
        seen_tokens.add(token)
        if disposition not in allowed:
            failures.append(f"server-gap {token} has unsupported disposition {disposition!r}")
            continue
        disposition_counts[disposition] += 1
        if row.get("canonical_owner") == "Plans/Shared_Integration_Runtime.md":
            sir_disposition_counts[disposition] += 1

        if disposition == "new_canonical_required":
            if target != token:
                failures.append(f"server-gap {token}: new canonical target must equal its source token")
            supplemental[token] = ("command", "partial")
        elif disposition == "approved_alias_to_exact":
            if not isinstance(target, str) or not target.startswith("cmd.") or not ACTION_RE.fullmatch(target):
                failures.append(f"server-gap {token}: alias target is invalid: {target!r}")
                continue
            if target == token:
                failures.append(f"server-gap {token}: alias must not target itself")
            supplemental[token] = ("command_alias", "partial")
            alias_targets[token] = target
        elif disposition == "typed_local_ui_action":
            if not isinstance(target, str) or not target.startswith("ui.") or not ACTION_RE.fullmatch(target):
                failures.append(f"server-gap {token}: typed-local target is invalid: {target!r}")
                continue
            supplemental[target] = ("ui_action", "partial")
            excluded_sources.add(token)
        else:
            if not isinstance(row.get("disposition_reason"), str) or not row["disposition_reason"].strip():
                failures.append(f"server-gap {token}: rejected row has no exact reason")
            excluded_sources.add(token)

    exact_counts = {
        "approved_alias_to_exact": 43,
        "new_canonical_required": 87,
        "rejected_with_reason": 3,
        "typed_local_ui_action": 38,
    }
    exact_sir_counts = {
        "approved_alias_to_exact": 33,
        "new_canonical_required": 44,
        "typed_local_ui_action": 14,
    }
    if len(rows) != 171 or len(seen_tokens) != 171:
        failures.append(
            f"server-gap denominator drift: rows={len(rows)}, unique_tokens={len(seen_tokens)}, expected=171"
        )
    if dict(sorted(disposition_counts.items())) != exact_counts:
        failures.append(
            "server-gap disposition drift: "
            f"expected {exact_counts}, found {dict(sorted(disposition_counts.items()))}"
        )
    if dict(sorted(sir_disposition_counts.items())) != exact_sir_counts:
        failures.append(
            "SIR 44/14/33 extraction drift: "
            f"expected {exact_sir_counts}, found {dict(sorted(sir_disposition_counts.items()))}"
        )
    if len(set(alias_targets.values())) != 19:
        failures.append(
            f"server-gap alias target denominator drift: expected 19, found {len(set(alias_targets.values()))}"
        )
    if len(excluded_sources) != 41:
        failures.append(
            "server-gap typed-local/reject exclusion drift: "
            f"expected 41 (38+3), found {len(excluded_sources)}"
        )
    stats = {
        "source_sha256": source_sha256,
        "row_count": len(rows),
        "unique_token_count": len(seen_tokens),
        "disposition_counts": dict(sorted(disposition_counts.items())),
        "sir_disposition_counts": dict(sorted(sir_disposition_counts.items())),
        "alias_source_count": len(alias_targets),
        "alias_target_count": len(set(alias_targets.values())),
        "required_excluded_source_count": len(excluded_sources),
    }
    return supplemental, alias_targets, excluded_sources, failures, stats


def validate_repository_ref(ref: str) -> str | None:
    """Return a failure detail for a missing path or unresolved JSON fragment."""

    path = repository_path(ref)
    if path is None:
        return None
    if not path.exists():
        return f"references missing path {ref}"
    if path.suffix != ".json" or "#" not in ref:
        return None
    fragment = ref.split("#", 1)[1]
    try:
        resolve_json_pointer(load_json(path), fragment)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        return f"has unresolved JSON contract reference {ref}: {error}"
    return None


def dry_guard_consumer_failures(
    registry: dict[str, Any], settings_document: dict[str, Any], production_actions: set[str]
) -> list[str]:
    """Check DL-041's static consumer boundary, not native execution or admission."""

    failures: list[str] = []
    retired = "cmd.settings.agent_rules.dry_method_default_guard.set"
    owner_key = "app.agent_rules.dry_method_default_guard"

    def require(condition: bool, detail: str) -> None:
        if not condition:
            failures.append(f"DL-041 DRY guard: {detail}")

    def object_value(container: Any, key: str) -> dict[str, Any]:
        value = container.get(key) if isinstance(container, dict) else None
        return value if isinstance(value, dict) else {}

    def list_value(container: Any, key: str) -> list[Any]:
        value = container.get(key) if isinstance(container, dict) else None
        return value if isinstance(value, list) else []

    rows = [row for row in list_value(registry, "rows") if isinstance(row, list) and len(row) == 6]
    retained = [row for row in rows if row[0] == "TOUCH-SETPROJ-003"]
    require(len(retained) == 1, "expected one retained Settings presentation obligation")
    require(sum(row[3] == "settings.manager.dry-method" for row in rows) == 1,
            "guard presentation must not be omitted or duplicated")
    require(not any(row[0] == "TOUCH-DRY-001" or row[3] == retired for row in rows),
            "retired dedicated command/row must not re-enter the actionable inventory")
    for row in retained:
        require(row[:5] == ["TOUCH-SETPROJ-003", "TCP-DRY-METHOD", "presentation",
                            "settings.manager.dry-method", "partial"],
                "retained obligation must use the partial DRY-specific presentation profile")
        require(isinstance(row[5], str) and all(token in row[5] for token in (
            owner_key, "owner_contract_missing", "zero mutation dispatch", "zero setting writes")),
            "retained residual must preserve exact guard identity and the zero-mutation boundary")

    profiles = [profile for profile in list_value(registry, "profiles")
                if isinstance(profile, dict) and profile.get("profile_id") == "TCP-DRY-METHOD"]
    require(len(profiles) == 1, "expected one DRY guard profile")
    profile = profiles[0] if profiles else {}
    schema_prefix = "Plans/settings_system_contracts.schema.json#/$defs/"
    for field, expected in {
        "owner_plan": "Plans/Settings_System.md",
        "plan_unit": "SSYS-023",
        "dry_contract_ref": "Plans/DRY_Rules.md#DR-040",
        "payload_schema_ref": schema_prefix + "settings_owner_projection",
        "result_schema_ref": schema_prefix + "settings_named_visible_state_projection",
        "error_schema_ref": schema_prefix + "disabled_reason",
        "handler_status": "absent",
        "wiring_status": "absent",
        "event_refs": [],
    }.items():
        require(profile.get(field) == expected, f"profile {field} must remain {expected!r}")
    for ref in (
        "Plans/Decision_Log.md#DL-041", "Plans/UI_Command_Catalog.md#UCC-104",
        "Plans/Wiring_Matrix.md#WM-040", "Plans/DRY_Rules.md#DR-040",
        "Plans/Settings_System.md#SSYS-018", "Plans/Settings_System.md#SSYS-023",
    ):
        require(ref in list_value(profile, "requirement_refs"), f"missing owner requirement {ref}")
    availability = profile.get("availability_rule")
    require(isinstance(availability, str) and all(token in availability for token in (
        owner_key, "enabled", "disabled_by_user", "default enabled", "owner_contract_missing",
        "zero mutation dispatch", "zero setting writes")),
        "availability must preserve exact identity, values/default and missing-writer boundary")

    excluded = [item for item in list_value(registry, "excluded_tokens")
                if isinstance(item, dict) and item.get("token") == retired]
    require(len(excluded) == 1 and excluded[0].get("classification") == "forbidden"
            and excluded[0].get("replacement") == "",
            "retired command requires exactly one forbidden exclusion without a replacement")
    aliases = object_value(registry, "alias_bindings")
    require(retired not in aliases and not any(
        isinstance(binding, dict) and binding.get("exact_target") == retired
        for binding in aliases.values()), "retired command cannot be an alias source or target")
    require(retired not in production_actions, "retired command cannot have production wiring")

    descriptor = object_value(object_value(settings_document, "manager_registry"), "dry-method")
    require(descriptor.get("owner_action_ids") == [
        "cmd.settings.transaction.preview", "cmd.settings.transaction.apply"],
        "only existing common transaction preview/apply may be intended future targets")
    gap = descriptor.get("owner_gap_reason")
    require(isinstance(gap, str) and all(token in gap for token in (
        "owner_contract_missing", "no mutation dispatch", "setting write")),
        "manager must retain the unresolved writer/key boundary, not authorize mutation")
    projection = object_value(object_value(settings_document, "named_visible_state_projections"), "dry-method")
    for field in (
        "requested_default_guard", "effective_default_guard", "origin", "scope", "availability",
        "disabled_reason", "owner_evidence", "exceptions", "consequence_disclosure",
    ):
        require(field in list_value(projection, "visible_state_fields"), f"missing visible guard field {field}")
    require(projection.get("owner_action_policy") == "owner_admitted_command_or_typed_route_only",
            "projection cannot grant independent mutation authority")
    require(projection.get("settings_is_runtime_owner") is False,
            "Settings projection must not become the runtime owner")
    require(projection.get("raw_logs_included") is False, "projection must not expose raw logs")
    for constraint in (
        "do_not_weaken_instructions_or_safety",
        "do_not_weaken_secrets_source_authority_governance_permissions_or_source_control",
        "do_not_present_the_default_guard_as_a_universal_runtime_override",
    ):
        require(constraint in list_value(projection, "negative_constraints"),
                f"missing safety boundary {constraint}")
    return failures


def retired_projects_refresh_failures(registry: dict[str, Any], production_actions: set[str]) -> list[str]:
    """DL-335: a retired projects-refresh command keeps one blocked Touch row and nothing else."""

    try:
        bindings = load_json(ROOT / "Plans/projects_refresh_command_bindings.json")
        exclusions = load_json(ROOT / "Plans/Wiring_Matrix.production.exclusions.json")
    except (OSError, json.JSONDecodeError) as error:
        return [f"retired projects-refresh command check failed to load: {error}"]
    failures: list[str] = []
    rows = [row for row in registry.get("rows", []) if isinstance(row, list) and len(row) == 6]
    profiles = {
        profile.get("profile_id"): profile
        for profile in registry.get("profiles", [])
        if isinstance(profile, dict)
    }
    aliases = registry.get("alias_bindings", {})
    aliases = aliases if isinstance(aliases, dict) else {}
    bound = {row.get("command_id") for row in bindings.get("commands", []) if isinstance(row, dict)}
    excluded = set(exclusions.get("excluded_tokens", [])) if isinstance(exclusions, dict) else set()
    for command, touch_id in sorted(RETIRED_PROJECTS_REFRESH_COMMANDS.items()):
        def require(condition: bool, detail: str) -> None:
            if not condition:
                failures.append(f"retired projects-refresh command {command}: {detail}")

        matching = [row for row in rows if row[3] == command]
        require(len(matching) == 1 and matching[0][1:5] == [touch_id, "command", command, "blocked"],
                f"must keep exactly one blocked Touch row under {touch_id}")
        profile = profiles.get(touch_id, {})
        require(profile.get("command_ids") == [command]
                and profile.get("handler_status") == "absent"
                and profile.get("wiring_status") == "absent",
                f"{touch_id} must name only this command, with absent handler and wiring")
        require(command not in bound, "must have no projects-refresh binding row")
        require(command not in production_actions, "must have no production wiring")
        require(command in excluded, "must be listed in Wiring_Matrix.production.exclusions.json")
        require(command not in aliases and not any(
            isinstance(binding, dict) and binding.get("exact_target") == command
            for binding in aliases.values()), "cannot be an alias source or target")
    return failures


def forge_review_alias_failures(
    registry: dict[str, Any], production_actions: set[str]
) -> list[str]:
    """Check DL-044's static alias consumer, not executed payload normalization."""

    failures: list[str] = []
    alias = "cmd.github.pr.create"
    target = "cmd.forge.review.create"

    def require(condition: bool, detail: str) -> None:
        if not condition:
            failures.append(f"DL-044 Forge review alias: {detail}")

    def list_value(container: Any, key: str) -> list[Any]:
        value = container.get(key) if isinstance(container, dict) else None
        return value if isinstance(value, list) else []

    rows = [row for row in list_value(registry, "rows") if isinstance(row, list) and len(row) == 6]
    retained = [row for row in rows if row[0] == "TOUCH-GHPR-001"]
    require(len(retained) == 1, "expected one retained GitHub create obligation")
    require(sum(row[3] == alias for row in rows) == 1, "alias must not be omitted or duplicated")
    for row in retained:
        require(row[:5] == ["TOUCH-GHPR-001", "TCP-GITHUB-PR", "command_alias", alias, "partial"],
                "retained obligation must remain a partial compatibility alias")
    profiles = [profile for profile in list_value(registry, "profiles")
                if isinstance(profile, dict) and profile.get("profile_id") == "TCP-GITHUB-PR"]
    require(len(profiles) == 1, "expected one compatibility profile")
    profile = profiles[0] if profiles else {}
    schema_prefix = "Plans/forge_integration_contracts.schema.json#/$defs/"
    for field, expected in {
        "owner_plan": "Plans/Forge_Integrations.md", "plan_unit": "FGI-008",
        "dry_contract_ref": "Plans/Forge_Integrations.md#FGI-008",
        "payload_schema_ref": schema_prefix + "command_request",
        "result_schema_ref": schema_prefix + "command_receipt",
        "error_schema_ref": schema_prefix + "command_error_record",
        "handler_status": "specified", "wiring_status": "specified", "event_refs": [],
    }.items():
        require(profile.get(field) == expected, f"profile {field} must remain {expected!r}")
    for ref in (
        "Plans/Decision_Log.md#DL-044", "Plans/UI_Command_Catalog.md#UCC-122",
        "Plans/UI_Command_Catalog.md#UCC-132", "Plans/Forge_Integrations.md#FGI-008",
    ):
        require(ref in list_value(profile, "requirement_refs"), f"missing owner requirement {ref}")
    availability = profile.get("availability_rule")
    require(isinstance(availability, str) and all(token in availability for token in (
        alias, target, "provider: github", "before availability, permission, telemetry, receipt, and dispatch",
        "forge_capability_current && auth_valid && repository_current")),
        "availability must preserve provider normalization before every canonical target gate")
    profile_text = json.dumps(profile)
    for token in ("git.create_pr", "cmd.chat.worktree.pr", "cmd.chat.worktree.merge"):
        require(token in profile_text, f"missing retirement lineage or separate thread scope {token}")
    aliases = registry.get("alias_bindings", {})
    binding = aliases.get(alias, {}) if isinstance(aliases, dict) else {}
    binding = binding if isinstance(binding, dict) else {}
    for field, expected in {
        "exact_target": target, "availability_source": target, "handler_dispatch_token": target,
        "canonical_handler_id": "handlers::forge::review_create",
        "normalization_phase": "before_permission_and_dispatch",
        "source_receipt_identity": "preserve_invoked_alias_as_compatibility_source_only",
    }.items():
        require(binding.get(field) == expected, f"alias {field} must remain {expected!r}")
    for field in ("source_registered", "independent_handler_allowed",
                  "independent_wiring_allowed", "domain_event_emitted_by_alias"):
        require(binding.get(field) is False, f"alias {field} must remain false")
    require(alias not in production_actions, "alias cannot have peer primary production wiring")
    require(target in production_actions, "canonical target must retain primary production wiring")
    return failures


def permissions_rule_reference_failures(registry: dict[str, Any]) -> list[str]:
    """Keep the five rule controls bound to their existing semantic owners.

    PS-065 identifies the editor, not the complete validation/persistence contract:
    the exact command/error and TOML sections must remain explicit references.
    PS-130 is an approval-lease unit and cannot substitute for those contracts.
    """
    failures: list[str] = []

    if registry.get('schema_version') == '2.2.0':
        profile_list = registry.get('profiles', [])
        profiles = {p['profile_id']: p for p in profile_list}
        actions = ['cmd.permissions.' + action for action in
                   ('create_project_rule', 'update_rule', 'reorder_rule', 'delete_rule', 'validate_rule')]
        refs = {'Plans/Permissions_System.md#' + anchor for anchor in
                ('PS-065', 'PS-072', 'Permissions-UI-Commands-And-Error-States',
                 'TOML-Persistence-Failure-And-Atomicity-Rules')}
        refs |= {'Plans/UI_Command_Catalog.md#UCC-113', 'Plans/Settings_System.md#SSYS-023'}
        for number, action in enumerate(actions, 1):
            rows = [r for r in registry['rows'] if r[3] == action]
            if len(rows) != 1 or rows[0][0] != f'TOUCH-PERM-{number:03d}' or rows[0][2:5] != ['command', action, 'partial']:
                failures.append('Permissions rule references: missing/duplicate partial obligation ' + action)
                continue
            profile = profiles.get(rows[0][1], {})
            required_refs = refs | {'Plans/Permissions_System.md#PS-144',
                                    'Plans/UI_Command_Catalog.md#UCC-217', 'Plans/Wiring_Matrix.md#WM-103'}
            if (profile.get('owner_plan') != 'Plans/Permissions_System.md'
                    or profile.get('plan_unit') != 'PS-144'
                    or profile.get('dry_contract_ref') != 'Plans/DRY_Rules.md#DR-090'
                    or profile.get('handler_status') != 'specified'
                    or profile.get('wiring_status') != 'specified'
                    or profile.get('handler_owner') != 'handlers::permissions::' + action.rsplit('.', 1)[1]
                    or not required_refs <= set(profile.get('requirement_refs', []))
                    or len([p for p in profile_list if p['profile_id'] == rows[0][1]]) != 1
                    or not rows[0][5].strip()
                    or not any(w in profile.get('production_or_simulation', '').lower() for w in ('static', 'specified'))
                    or 'static' not in ' '.join(profile.get('evidence_refs', [])).lower()):
                failures.append('Permissions rule references: per-action owner/semantic contract mismatch ' + action)
        return failures

    def require(condition: bool, detail: str) -> None:
        if not condition:
            failures.append(f"Permissions rule references: {detail}")

    profiles = registry.get("profiles", [])
    profiles = profiles if isinstance(profiles, list) else []
    selected = [profile for profile in profiles if isinstance(profile, dict)
                and profile.get("profile_id") == "TCP-PERMISSIONS"]
    require(len(selected) == 1, "expected one TCP-PERMISSIONS profile")
    profile = selected[0] if selected else {}
    owner = "Plans/Permissions_System.md"
    for field, expected in {
        "owner_plan": owner,
        "plan_unit": "PS-065",
        "dry_contract_ref": owner + "#Permissions-UI-Commands-And-Error-States",
        "handler_status": "specified",
        "wiring_status": "specified",
        "production_or_simulation": "Static owner/catalog and production-intent wiring only.",
        "evidence_refs": ["static_owner_catalog_and_wiring_only"],
    }.items():
        require(profile.get(field) == expected, f"profile {field} must remain {expected!r}")
    refs = profile.get("requirement_refs", [])
    refs = refs if isinstance(refs, list) else []
    for ref in (
        owner + "#PS-065", owner + "#PS-072",
        owner + "#Permissions-UI-Commands-And-Error-States",
        owner + "#TOML-Persistence-Failure-And-Atomicity-Rules",
        "Plans/UI_Command_Catalog.md#UCC-113", "Plans/Settings_System.md#SSYS-023",
    ):
        require(ref in refs, f"missing semantic owner reference {ref}")
    rows = registry.get("rows", [])
    rows = rows if isinstance(rows, list) else []
    selected_rows = [row for row in rows if isinstance(row, list) and len(row) == 6
                     and row[1] == "TCP-PERMISSIONS"]
    expected_rows = [
        [f"TOUCH-PERM-{number:03d}", "TCP-PERMISSIONS", "command",
         "cmd.permissions." + action, "partial"]
        for number, action in enumerate(
            ("create_project_rule", "update_rule", "reorder_rule", "delete_rule", "validate_rule"), 1
        )
    ]
    require(sorted(row[:5] for row in selected_rows) == sorted(expected_rows),
            "retain exactly the five partial Permissions command obligations")
    require(all(isinstance(row[5], str) and row[5].strip() for row in selected_rows),
            "partial obligations must retain their runtime residuals")
    return failures


def central_ui_reference_failures(
    map_ui: set[str], registry: dict[str, Any], production_entries: dict[str, Any]
) -> list[str]:
    """Reconcile only the owner-approved archived-Project adapter conditionally."""
    failures: list[str] = []
    rows = registry.get("rows", [])
    rows = rows if isinstance(rows, list) else []
    rows = [row for row in rows if isinstance(row, list) and len(row) == 6]
    matrix_ui = {row[3] for row in rows if row[2] == "ui_action"}
    reconciled: set[str] = set()
    adapter = "ui.project.restore_archived"
    target = "cmd.project.unarchive"
    if adapter in map_ui:
        # PJCT-002/003, UCC-151 and WM-050 supersede the extraction's local
        # classification. This is not a stale-token exemption: require its exact
        # current successor, sole planned route, and no resurrected local peer.
        def require(condition: bool, detail: str) -> None:
            if not condition:
                failures.append(f"central archived-Project adapter: {detail}")

        target_rows = [row for row in rows if row[3] == target]
        refresh = registry.get('schema_version') == '2.2.0'
        expected_profile = 'TCP-FB-372' if refresh else 'TCP-PROJECT'
        require(len(target_rows) == 1 and target_rows[0][:5] == [
            "TOUCH-PJCT-010", expected_profile, "command", target, "partial"
        ], "expected the one partial TCP-PROJECT unarchive command obligation")
        profiles = registry.get("profiles", [])
        profiles = profiles if isinstance(profiles, list) else []
        selected = [profile for profile in profiles if isinstance(profile, dict)
                    and profile.get("profile_id") == expected_profile]
        require(len(selected) == 1, "expected one TCP-PROJECT owner profile")
        profile = selected[0] if selected else {}
        for field, expected in {
            "owner_plan": "Plans/Project_System.md", "plan_unit": "PJCT-012" if refresh else "PJCT-002",
            "handler_status": "specified", "wiring_status": "specified",
        }.items():
            require(profile.get(field) == expected, f"successor {field} must remain {expected!r}")
        entries = [entry for entry in production_entries.values() if isinstance(entry, dict)]
        target_entries = [entry for entry in entries if entry.get("ui_command_id") == target]
        require(len(target_entries) == 1, "expected exactly one unarchive production-intent row")
        entry = target_entries[0] if target_entries else {}
        for field, expected in {
            "handler_location": "handlers::project::unarchive",
            "request_schema_ref": "Plans/project_system_contracts.schema.json#/$defs/project_action_request" + ('_v2' if refresh else ''),
            "result_schema_ref": "Plans/project_system_contracts.schema.json#/$defs/project_action_result" + ('_v2' if refresh else ''),
        }.items():
            require(entry.get(field) == expected, f"successor production {field} must remain {expected!r}")
        require(not any(row[3] == adapter for row in rows), "adapter cannot have a peer Touch row")
        require(not any(entry.get("ui_command_id") == adapter for entry in entries),
                "adapter cannot have peer production wiring")
        if not failures:
            reconciled.add(adapter)
    missing_map_ui = sorted(map_ui - matrix_ui - STALE_CENTRAL_UI_ACTIONS - reconciled)
    if missing_map_ui:
        failures.append(f"central extraction typed UI actions lack rows: {missing_map_ui}")
    return failures


def verify() -> tuple[list[str], dict[str, Any]]:
    failures: list[str] = []
    try:
        schema = load_json(SCHEMA_PATH)
        registry = load_json(REGISTRY_PATH)
    except (OSError, json.JSONDecodeError) as error:
        return [f"JSON load failed: {error}"], {}

    try:
        Draft202012Validator.check_schema(schema)
    except Exception as error:  # noqa: BLE001 - preserve validator detail.
        return [f"schema is invalid: {error}"], {}
    validator = Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(registry), key=lambda item: list(item.absolute_path)):
        pointer = "$" + "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in error.absolute_path)
        failures.append(f"schema validation {pointer}: {error.message}")

    supplemental_expected: dict[str, tuple[str, str]] = {}
    non_actionable_sources: set[str] = set()
    external_registry_stats: list[dict[str, Any]] = []
    external_descriptors = registry.get("external_disposition_registries", [])
    external_ids = [
        item.get("registry_id") for item in external_descriptors if isinstance(item, dict)
    ]
    if len(external_ids) != len(set(external_ids)):
        failures.append("duplicate external disposition registry IDs")
    for descriptor in external_descriptors:
        if not isinstance(descriptor, dict):
            continue
        owner_path = repository_path(descriptor.get("owner_plan", ""))
        if owner_path is None or not owner_path.is_file():
            failures.append(
                f"{descriptor.get('registry_id')}: owner plan does not exist: {descriptor.get('owner_plan')}"
            )
        elif descriptor.get("plan_unit") not in owner_path.read_text(encoding="utf-8"):
            failures.append(
                f"{descriptor.get('registry_id')}: stale owner PlanUnit {descriptor.get('plan_unit')}"
            )
        projected, non_actionable, registry_failures, registry_stats = external_disposition_inventory(descriptor)
        failures.extend(registry_failures)
        non_actionable_sources.update(non_actionable)
        if registry_stats:
            external_registry_stats.append(registry_stats)
        for action, expectation in projected.items():
            prior = supplemental_expected.get(action)
            if prior is not None and prior != expectation:
                failures.append(
                    f"external disposition registries conflict for {action}: {prior} vs {expectation}"
                )
            supplemental_expected[action] = expectation

    (
        adjudicated_expected,
        adjudicated_alias_targets,
        adjudicated_excluded_sources,
        adjudication_failures,
        adjudication_stats,
    ) = adjudication_inventory()
    failures.extend(adjudication_failures)
    for action, expectation in adjudicated_expected.items():
        prior = supplemental_expected.get(action)
        if prior is not None and prior != expectation:
            failures.append(
                f"server-gap adjudication conflicts with external disposition inventory for {action}: "
                f"{prior} vs {expectation}"
            )
        supplemental_expected[action] = expectation

    profiles_list = registry.get("profiles", [])
    rows = registry.get("rows", [])
    profiles = {item.get("profile_id"): item for item in profiles_list if isinstance(item, dict)}
    profile_ids = [item.get("profile_id") for item in profiles_list if isinstance(item, dict)]
    if len(profile_ids) != len(set(profile_ids)):
        failures.append("duplicate profile_id values")

    touch_ids = [row[0] for row in rows if isinstance(row, list) and len(row) == 6]
    action_ids = [row[3] for row in rows if isinstance(row, list) and len(row) == 6]
    if len(touch_ids) != len(set(touch_ids)):
        failures.append("duplicate touch_id values")
    if len(action_ids) != len(set(action_ids)):
        failures.append("duplicate action_id values or competing owners")

    row_by_action = {row[3]: row for row in rows if isinstance(row, list) and len(row) == 6}
    alias_row_actions = {
        row[3] for row in rows if isinstance(row, list) and len(row) == 6 and row[2] == "command_alias"
    }
    command_row_actions = {
        row[3] for row in rows if isinstance(row, list) and len(row) == 6 and row[2] == "command"
    }
    alias_bindings = registry.get("alias_bindings", {})
    if not isinstance(alias_bindings, dict):
        failures.append("alias_bindings must be an object")
        alias_bindings = {}
    if set(alias_bindings) != alias_row_actions:
        failures.append(
            "alias_bindings/action-row coverage drift: "
            f"missing={sorted(alias_row_actions - set(alias_bindings))}, "
            f"unexpected={sorted(set(alias_bindings) - alias_row_actions)}"
        )
    if len(alias_bindings) != 65:
        failures.append(f"alias binding denominator drift: expected 65, found {len(alias_bindings)}")
    for source, binding in alias_bindings.items():
        if not isinstance(binding, dict):
            failures.append(f"{source}: alias binding is not an object")
            continue
        target = binding.get("exact_target")
        if target not in command_row_actions:
            failures.append(f"{source}: alias exact target lacks a primary command row: {target!r}")
        if source == target:
            failures.append(f"{source}: alias must not target itself")
        exact_values = {
            "availability_source": target,
            "handler_dispatch_token": target,
            "normalization_phase": "before_permission_and_dispatch",
            "source_receipt_identity": "preserve_invoked_alias_as_compatibility_source_only",
            "source_registered": False,
            "independent_handler_allowed": False,
            "independent_wiring_allowed": False,
            "domain_event_emitted_by_alias": False,
        }
        for field, expected_value in exact_values.items():
            if binding.get(field) != expected_value:
                failures.append(
                    f"{source}: alias {field} must be {expected_value!r}, found {binding.get(field)!r}"
                )
        if not isinstance(binding.get("canonical_handler_id"), str) or not binding["canonical_handler_id"].strip():
            failures.append(f"{source}: alias canonical_handler_id is empty")
    for source, target in adjudicated_alias_targets.items():
        binding = alias_bindings.get(source)
        if not isinstance(binding, dict) or binding.get("exact_target") != target:
            failures.append(
                f"{source}: adjudicated alias target must be {target}, found "
                f"{binding.get('exact_target') if isinstance(binding, dict) else None}"
            )

    production_actions: set[str] = set()
    production_handlers_by_action: dict[str, set[str]] = defaultdict(set)
    production_entry_count = 0
    production_entries: dict[str, Any] = {}
    if PRODUCTION_WIRING_PATH is not None:
        if not PRODUCTION_WIRING_PATH.is_file():
            failures.append(f"production wiring cross-check is missing: {PRODUCTION_WIRING_PATH}")
        else:
            try:
                production = load_json(PRODUCTION_WIRING_PATH)
                production_entries = production.get("entries", {})
                if not isinstance(production_entries, dict):
                    failures.append("production wiring entries is not an object")
                    production_entries = {}
                else:
                    production_entry_count = len(production_entries)
                    production_actions = {
                        entry.get("ui_command_id")
                        for entry in production_entries.values()
                        if isinstance(entry, dict) and isinstance(entry.get("ui_command_id"), str)
                    }
                    for entry in production_entries.values():
                        if not isinstance(entry, dict):
                            continue
                        command_id = entry.get("ui_command_id")
                        handler = entry.get("handler_location")
                        if isinstance(command_id, str) and isinstance(handler, str) and handler:
                            production_handlers_by_action[command_id].add(handler)
            except (OSError, json.JSONDecodeError) as error:
                failures.append(f"production wiring cross-check failed to load: {error}")
    try:
        settings_document = load_json(ROOT / "Plans/settings_system_contract_fixtures.json")
    except (OSError, json.JSONDecodeError) as error:
        failures.append(f"DRY guard Settings fixture failed to load: {error}")
        settings_document = {}
    failures.extend(dry_guard_consumer_failures(registry, settings_document, production_actions))
    failures.extend(retired_projects_refresh_failures(registry, production_actions))
    failures.extend(forge_review_alias_failures(registry, production_actions))
    failures.extend(permissions_rule_reference_failures(registry))
    alias_sources_with_peer_wiring = sorted(alias_row_actions & production_actions)
    if alias_sources_with_peer_wiring:
        failures.append(
            f"aliases have forbidden peer production wiring: {alias_sources_with_peer_wiring}"
        )
    alias_targets_without_wiring = sorted(
        set(adjudicated_alias_targets.values())
        - production_actions
    )
    if PRODUCTION_WIRING_PATH is not None and alias_targets_without_wiring:
        failures.append(
            f"alias exact targets lack primary production wiring: {alias_targets_without_wiring}"
        )
    blocked_command_actions = {
        row[3]
        for row in rows
        if isinstance(row, list) and len(row) == 6 and row[2] == "command" and row[4] == "blocked"
    }
    actionable_command_actions = command_row_actions - blocked_command_actions
    actionable_commands_without_wiring = sorted(actionable_command_actions - production_actions)
    if PRODUCTION_WIRING_PATH is not None and actionable_commands_without_wiring:
        failures.append(
            "actionable Touch primary commands lack production wiring: "
            f"{actionable_commands_without_wiring}"
        )
    blocked_commands_with_wiring = sorted(blocked_command_actions & production_actions)
    if blocked_commands_with_wiring:
        failures.append(
            "blocked/non-admitted Touch commands have forbidden production wiring: "
            f"{blocked_commands_with_wiring}"
        )
    competing_touch_handlers = {
        command_id: sorted(production_handlers_by_action.get(command_id, set()))
        for command_id in sorted(actionable_command_actions)
        if len(production_handlers_by_action.get(command_id, set())) != 1
    }
    if PRODUCTION_WIRING_PATH is not None and competing_touch_handlers:
        failures.append(
            "actionable Touch commands do not resolve to exactly one handler identity: "
            f"{competing_touch_handlers}"
        )
    actionable_commands_with_absent_profile_wiring = sorted(
        row[3]
        for row in rows
        if isinstance(row, list)
        and len(row) == 6
        and row[2] == "command"
        and row[4] != "blocked"
        and row[1] in profiles
        and profiles[row[1]].get("wiring_status") == "absent"
    )
    if actionable_commands_with_absent_profile_wiring:
        failures.append(
            "actionable Touch commands retain absent profile wiring status: "
            f"{actionable_commands_with_absent_profile_wiring}"
        )
    used_profiles = {row[1] for row in rows if isinstance(row, list) and len(row) == 6}
    missing_profiles = sorted(used_profiles - set(profiles))
    unused_profiles = sorted(set(profiles) - used_profiles)
    if missing_profiles:
        failures.append(f"rows reference missing profiles: {missing_profiles}")
    if unused_profiles:
        failures.append(f"handler/closure profiles without an action row: {unused_profiles}")

    try:
        expected, expected_inventory_failures = expected_inventory()
        failures.extend(expected_inventory_failures)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        failures.append(f"expected inventory extraction failed: {error}")
        expected = {}
    required_actions = set(expected) | set(supplemental_expected)
    missing_actions = sorted(required_actions - set(row_by_action))
    orphan_actions = sorted(set(row_by_action) - required_actions)
    if missing_actions:
        failures.append(f"canonical controls/commands without Touch Closure rows: {missing_actions}")
    if orphan_actions:
        failures.append(f"orphan Touch Closure actions not found in the retained owner/concept inventories: {orphan_actions}")
    for action, (expected_profile, expected_kind, expected_disposition) in expected.items():
        row = row_by_action.get(action)
        if row is None:
            continue
        if row[1] != expected_profile:
            failures.append(f"{action}: profile must be {expected_profile}, found {row[1]}")
        if row[2] != expected_kind:
            failures.append(f"{action}: action_kind must be {expected_kind}, found {row[2]}")
        if row[4] != expected_disposition:
            failures.append(f"{action}: disposition must be {expected_disposition}, found {row[4]}")
    for action, (expected_kind, expected_disposition) in supplemental_expected.items():
        row = row_by_action.get(action)
        if row is None:
            continue
        if row[2] != expected_kind:
            failures.append(f"{action}: transitive action_kind must be {expected_kind}, found {row[2]}")
        if row[4] != expected_disposition:
            failures.append(
                f"{action}: transitive disposition must be {expected_disposition}, found {row[4]}"
            )
    try:
        for action, (profile_id, owner, unit) in gap_repair_inventory().items():
            if expected.get(action, ('',))[0].startswith('TCP-FB-'):
                # The refresh retains this obligation with its current exact
                # owner unit; the WM-056 table remains historical lineage.
                profile_id = expected[action][0]
                row = next(r for r in load_json(ROOT / 'Plans/projects_refresh_command_bindings.json')['commands'] if r['command_id'] == action)
                owner, unit = row['owner_ref'].split('#', 1)
            profile = profiles.get(profile_id, {})
            if profile.get("owner_plan") != owner or profile.get("plan_unit") != unit:
                failures.append(f"{action}: gap-repair owner/profile must match the WM-056 table")
    except ValueError as error:
        failures.append(str(error))
    actionable_noncanonical_sources = sorted(non_actionable_sources & set(row_by_action))
    if actionable_noncanonical_sources:
        failures.append(
            "retired, rejected, superseded, or replaced packet spellings became actionable: "
            f"{actionable_noncanonical_sources}"
        )

    for profile_id, profile in profiles.items():
        owner_ref = profile.get("owner_plan", "")
        owner_path = repository_path(owner_ref)
        if owner_path is None or not owner_path.is_file():
            failures.append(f"{profile_id}: owner_plan does not exist: {owner_ref}")
            continue
        plan_unit = profile.get("plan_unit", "")
        if plan_unit not in owner_path.read_text(encoding="utf-8"):
            failures.append(f"{profile_id}: stale PlanUnit {plan_unit} is not present in {owner_ref}")
        for field in (
            "requirement_refs",
            "reverse_consumers",
            "event_refs",
            "receipt_refs",
            "observable_work",
            "persistence_refs",
            "migration_refs",
            "test_refs",
            "evidence_refs",
        ):
            for ref in profile.get(field, []):
                detail = validate_repository_ref(ref)
                if detail is not None:
                    failures.append(f"{profile_id}: {field} {detail}")
        for field in ("dry_contract_ref", "payload_schema_ref", "result_schema_ref", "error_schema_ref"):
            ref = profile.get(field, "")
            detail = validate_repository_ref(ref)
            if detail is not None:
                failures.append(f"{profile_id}: {field} {detail}")

    for row in rows:
        if not isinstance(row, list) or len(row) != 6:
            continue
        touch_id, profile_id, kind, action, disposition, residual = row
        declared = profiles.get(profile_id, {}).get("command_ids")
        if declared is not None and action not in declared:
            failures.append(f"{touch_id}: action outside its profile command_ids fence")
        tool_ids = profiles.get(profile_id, {}).get("tool_ids")
        if kind == 'tool' and (not isinstance(tool_ids, list) or action not in tool_ids):
            failures.append(f"{touch_id}: tool outside its profile tool_ids fence")
        profile = profiles.get(profile_id, {})
        if not residual.strip():
            failures.append(f"{touch_id}: residual risk is empty")
        handler_status = profile.get("handler_status")
        wiring_status = profile.get("wiring_status")
        if kind == "command" and handler_status == "absent" and disposition not in {"blocked", "missing", "superseded"}:
            failures.append(f"{touch_id}: command without a handler route must be blocked, missing, or superseded")
        if disposition in {"implemented", "already_current_with_evidence"}:
            if handler_status not in {"implemented", "verified"}:
                failures.append(f"{touch_id}: {disposition} requires an implemented or verified handler")
            if wiring_status != "verified":
                failures.append(f"{touch_id}: {disposition} requires verified production wiring")
            evidence = " ".join(profile.get("evidence_refs", [])).lower()
            if not evidence or any(marker in evidence for marker in ("static", "concept", "only")):
                failures.append(f"{touch_id}: {disposition} requires admitted non-static runtime evidence")
        if wiring_status == "concept_simulated" and disposition in {"implemented", "already_current_with_evidence"}:
            failures.append(f"{touch_id}: concept simulation cannot be promoted to {disposition}")
        if kind == "command_alias" and disposition not in {"blocked", "superseded"}:
            handler_text = profile.get("handler_owner", "").lower()
            if not any(term in handler_text for term in ("no second handler", "normalize", "alias")):
                failures.append(f"{touch_id}: compatibility alias lacks explicit no-second-handler normalization")
        if not profile.get("reverse_consumers"):
            failures.append(f"{touch_id}: reverse wiring has no intended GUI/consumer")

    excluded = registry.get("excluded_tokens", [])
    excluded_tokens = [item.get("token") for item in excluded if isinstance(item, dict)]
    if len(excluded_tokens) != len(set(excluded_tokens)):
        failures.append("duplicate excluded token adjudications")
    expected_excluded = {
        "cmd.agent_plugin",
        "cmd.backup",
        "cmd.remote_access",
        "cmd.restore",
        "cmd.server",
        "cmd.installation.uninstall",
        "cmd.origin.review.create",
        "cmd.settings.agent_rules.dry_method_default_guard.set",
        *RETIRED_PACKET_COMMANDS,
        *REJECTED_COMMAND_CANDIDATES,
        *REPOSITORY_LOCAL_PACKET_TOKENS,
        *CONNECTION_DRAFT_LOCAL_PACKET_TOKENS,
        *adjudicated_excluded_sources,
        "cmd.theme.preview",  # SSYS-010 / DL-200: retired visible theme preview
    }
    if set(excluded_tokens) != expected_excluded:
        failures.append(
            "excluded token adjudications drifted: "
            f"missing={sorted(expected_excluded - set(excluded_tokens))}, "
            f"unexpected={sorted(set(excluded_tokens) - expected_excluded)}"
        )
    overlap = sorted(set(excluded_tokens) & set(row_by_action))
    if overlap:
        failures.append(f"excluded/negative tokens also appear as actionable rows: {overlap}")
    for item in excluded:
        token = item.get("token")
        if token in adjudicated_excluded_sources:
            adjudicated_row = next(
                (
                    row
                    for row in load_json(ADJUDICATION_PATH).get("rows", [])
                    if isinstance(row, dict) and row.get("token") == token
                ),
                {},
            )
            disposition = adjudicated_row.get("disposition")
            expected_classification = (
                "superseded_by_typed_local_ui_action"
                if disposition == "typed_local_ui_action"
                else "forbidden"
            )
            if item.get("classification") != expected_classification:
                failures.append(
                    f"excluded token {token}: {disposition} must use {expected_classification}, "
                    f"found {item.get('classification')!r}"
                )
        if item.get("token") in RETIRED_PACKET_COMMANDS and item.get("classification") != "retired_bakeoff_only":
            failures.append(
                f"excluded token {item.get('token')}: retired packet spelling must use retired_bakeoff_only"
            )
        for ref in item.get("source_refs", []):
            path = repository_path(ref)
            if path is not None and not path.exists():
                failures.append(f"excluded token {item.get('token')}: missing source path {ref}")

    if CENTRAL_MAP_PATH.is_file():
        central = load_json(CENTRAL_MAP_PATH).get("registration_candidates", {})
        map_commands = set(central.get("commands", []))
        uncovered_map_commands = sorted(map_commands - set(row_by_action) - set(excluded_tokens))
        if uncovered_map_commands:
            failures.append(f"central extraction command candidates lack row/adjudication: {uncovered_map_commands}")
        map_ui = set(central.get("typed_local_ui_actions", []))
        failures.extend(central_ui_reference_failures(map_ui, registry, production_entries))

    kind_counts = Counter(row[2] for row in rows if isinstance(row, list) and len(row) == 6)
    disposition_counts = Counter(row[4] for row in rows if isinstance(row, list) and len(row) == 6)
    handler_counts = Counter(profiles[row[1]]["handler_status"] for row in rows if row[1] in profiles)
    wiring_counts = Counter(profiles[row[1]]["wiring_status"] for row in rows if row[1] in profiles)
    # PM7 review reconciliation: +1 editor appearance entry and -1 retired
    # cmd.theme.preview producer leave 1257 entries (UCC-204, SSYS-010, DL-200).
    # Retire its sole Touch obligation/profile (682->681, 135->134) and retain
    # the packet token as an explicit non-actionable exclusion (58->59).
    # production_wiring_entry_count moved 1066 -> 1155 for the Assistant redesign
    # wave (2026-09-03), a reviewed and deliberate +89: 41 redesign command rows
    # plus the 48 catalog commands that previously had no production wiring row at
    # all. The rationale and the row-by-row disposition are in
    # Plans/UI_Wiring_Rules.md. Additive Correction v4 (2026-09-04) added NO further
    # rows -- it revised 27 existing entries and recorded five deliberately
    # unregistered command tokens in Plans/Wiring_Matrix.production.exclusions.json,
    # neither of which changes this count. 1155 -> 1154 on 2026-09-04: the duplicate
# cmd.bsd.set row (assistant.redesign.w_036.bsd_set) was merged into
# catalog.bsd_set because the shared-runtime command contract requires exactly
# one production row per governed command. A pin is only useful while it is moved
    # for a stated reason; do not raise it to make an unexplained diff pass.
    # 2026-09-07: +4 rows (Show Me and three reused domain commands),
    # +2 owner profiles (Personas and Assistant Chat). No new production wiring,
    # aliases, exclusions, native handlers, or closure promotion is admitted.
    # WM-056 (September 10): +38 partial rows and action-specific profiles:
    # nine BSD, seven Lens, twenty-two owner-reference/sole-handler repairs.
    # The standard wiring repair removes exactly eleven forbidden peer rows:
    # cmd.actions.pin/unpin, seven cmd.github_actions compatibility spellings,
    # retired cmd.chat.delete_message, and the file-only cmd.chat.add_file_reference
    # alias whose target remains cmd.chat.attachment.add. Source cases are retained.
    # USER-PROJECT-UNARCHIVE-REGISTRY-20260911 changes one existing Touch UI row
    # to its Project-owner command, removes its command exclusion, and adds one
    # production-intent row. No Touch row/profile, native proof or event is added.
    # DL-041 (September 11) forbids the dedicated guard command and its production
    # row. Consolidate TOUCH-DRY-001 into the existing Settings presentation row:
    # 644 -> 643 obligations, 57 -> 58 exclusions, 1144 -> 1143 production rows.
    # Preserve the full guard obligation and its profile; do not invent an alias.
    # DL-044 retains the GitHub create obligation/profile as a Forge alias:
    # 64 -> 65 aliases, 1143 -> 1142 production rows; no new Touch row or proof.
    # 2026-09-26 packet-integration +7 batch: TOUCH-PJCT-011 plus
    # TOUCH-FGI-047..052 reuse TCP-PROJECT/TCP-FORGE with one production row
    # each (rows 643->650, production 1142->1149, profiles unchanged).
    # CS-081 Commands & Shortcuts census: +16 partial ui_action rows under new
    # TCP-CMDSC (eight commands.* file actions, eight
    # settings.commands_shortcuts.* bindings/view), zero catalog primaries and
    # zero production rows (rows 650->666, profiles 133->134). Exclusions and
    # aliases unchanged at 58/65.
    # 2026-09-27 packet repair: seven Git adapter primaries and one Forge review
    # edit primary; seven Git rows use TCP-GIT-ADAPTER and one Forge row uses
    # TCP-FORGE. Five new production-intent entries plus three reused entries.
    # 2026-09-27 chat busy sends (DL-108, UCC-168): +1 production-intent entry,
    # catalog.chat_queue_send_now for cmd.chat.queue.send_now (1154 -> 1155).
    # Like cmd.chat.queue.remove it has no Touch row; no row, profile, alias,
    # exclusion, native handler or proof is added.
    # 2026-09-29 tour re-point (DL-126, ledger pldg-20260927-005 q-018): one
    # blocked TCP-TOUR-CHAT row for cmd.chat.eli5.explain_reply (674 -> 675); it
    # stays out of production wiring, so no entry, exclusion or alias changes.
    # 2026-10-09 Settings route-only resume action (SSYS-019, UIW-014, CS-069): one
    # partial TCP-SET-ROUTE ui_action row, TOUCH-SET-016 (675 -> 676); no profile,
    # exclusion, alias, production-intent entry or native proof is added.
    # 2026-10-09 DL-153 wiring rulings: +6 partial ui_action rows, TOUCH-ONB-014
    # (ui.onboarding.choose_look, TCP-ONBOARD from the owner schema enum) and
    # TOUCH-SETLOC-004..008 (the NieR Mode editor's open/close/replay and the sound
    # library's look filter and takes toggle, TCP-SET-LOCAL) (676 -> 682). No profile,
    # production row, exclusion, alias, handler or proof is added.
    # 2026-10-09 Open exact Plan · Vn (DL-157, UCC-176, WM-065): +1 production-intent
    # entry, assistant.redesign.cmd.chat_plan_open_version for cmd.chat.plan.open_version
    # (1155 -> 1156). Like cmd.chat.queue.send_now it has no Touch row; no row,
    # profile, alias, exclusion, native handler or proof is added.
    # 2026-10-09 universal panels and terminal tab (DL-180, DL-181; WM-090, WM-091,
    # UIW-040..042): +139 production-intent entries for the new Home and terminal
    # controls (the "+" menu and launcher rows, panel and tab menus, keys, the terminal
    # header, More, context and mark menus, the agent row) and -59 retired home.* and
    # terminal section/workgroup/pane rows (1156 -> 1236). No Touch row, profile,
    # alias, handler or proof is added; the catalog tokens the retired rows leave are
    # listed in Plans/Wiring_Matrix.production.exclusions.json.
    # 2026-10-10 Jared's answers on dashboards, the Debug Console and the terminal
    # (DL-186, DL-187; WM-090, UIW-040): +20 production-intent home.* entries: the
    # "+" menu's SSH hosts row and New dashboard (4), the empty-panel launcher's
    # sub-row links (6) and the dashboard tab's command-bearing controls (10:
    # Add widget, a dashboard and New dashboard in its Board menu, Start from,
    # Start from this preset, Tidy, Reset widgets, Rename dashboard..., Delete
    # dashboard... and an Agents card) (1236 -> 1256). Every one dispatches an
    # existing catalog command with its existing handler; no command, Touch row,
    # profile, alias, exclusion, handler or proof is added. The typed local
    # actions the answers add (range and scope, presets, the terminal's mute, the
    # chat's narrow-window pin) have no entry.
    # 2026-10-10 lead ruling on the Undo after Start from (UCC-200, WM-090,
    # UIW-040): +1 production-intent home.* entry,
    # home.dashboard_tab.undo_start_from for cmd.widget.reset_layout with
    # restore_revision (1256 -> 1257). It dispatches an existing catalog command
    # with its existing handler; no command, Touch row, profile, alias,
    # exclusion, handler or proof is added.
    # 2026-10-14 PM7 editor Customize (UCC-204, WM-093, UIW-043):
    # +1 production-intent editor.appearance.field for cmd.editor.appearance.set
    # (1257 -> 1258). This is the typed This editor writer; All editors reuses
    # the Settings transaction pair. No Touch row/profile, alias, native handler
    # evidence or closure promotion is added.
    # 2026-10-17 PM7 week sweep (DL-228, UCC-200, CV-361, PWIZ-035): +1
    # production-intent entry, tour.layout_restore for the newly registered
    # cmd.workspace_layout.restore (the Guided Tour's Back, Skip and Finish put the
    # captured layout back in one command) (1257 -> 1258; the 2026-10-14 editor
    # row above had already been netted against the retired theme-preview
    # producer). No Touch row/profile, alias, exclusion, native handler or proof
    # is added.
    # 2026-10-31 storage review (DL-270; WM-098, UIW-046, UCC-212, CS-107): +1
    # production-intent entry, assistant.chat.history.load_older for the newly
    # registered cmd.chat.load_older (1258 -> 1259). Reclaim space reuses
    # cmd.storage.compaction.request and the inspector reuses cmd.storage.open_value.
    # No Touch row, profile, alias, exclusion, native handler or proof is added.
    # PM7 adds eleven production entries over main's 1259: the merged denominator
    # is 1270; PM7's existing 715 Touch rows and 140 profiles remain unchanged.
    # 2026-11-30 thin-spec TS-Q6 (Jared, card TS-Q6 option A): +1 Backup/Restore
    # route, cmd.backup.history.complete, with its exact sole future handler
    # handlers::backup_restore::backup_history_complete, one Touch row TOUCH-BRS-042
    # under the new TCP-BACKUP profile, and its production-intent row
    # (1338 -> 1339). So row_count 1044 -> 1045 and profile_count 656 -> 657.
    # No alias, exclusion, native handler or proof is added.
    exact_resolved_denominators = {
        "row_count": 1047,
        # ATS-048 / RAP-056 split seven existing consumers out of capture's
        # ten-ID schema. No row, command, handler or evidence promotion added.
        "profile_count": 659,
        "excluded_token_count": 59,
        "alias_binding_count": 65,
        # 2026-11-05 Q5 resolution 9b (DL-333, UCC-100..102, UCC-230): +32 production-intent
        # entries for the minted History, Vision bridge and Teacher guided GUI commands (1300 ->
        # 1332). No Touch row, profile, alias, exclusion, native handler or proof is added.
        # 2026-11-05 Q5 resolution 4 (DL-335, UCC-058): -1 production row,
        # catalog.chat_worktree_bind_existing (1332 -> 1331). UCC-058 forbids exposing
        # cmd.chat.worktree.bind_existing, so it is retired as a non-alias. Its Touch row
        # TOUCH-FB-162 stays under TCP-FB-259, now blocked, so row and profile counts and
        # every TCP-FB number are unchanged; Touch exclusions and aliases are unchanged.
        # Q5c / DL-471 Q-ID6/Q-ID7b: +2 production-intent rows (1331 -> 1333):
        # existing-topology shell_view and Repair unavailable until its operation is defined.
        # No Touch row, profile, alias, exclusion, native handler or proof is added.
        # Settings batch 2 / DL-475 (quiet Memory, packet row 1): +2 production-intent rows
        # (1333 -> 1335): catalog.chat_memory_add and catalog.chat_memory_delete, the Memory
        # page's real Add and Delete beside the existing Edit. No Touch row, profile, alias,
        # exclusion, native handler or proof is added.
        # C-FIX79 / DL-2602 answer 7: +1 production-intent row (1335 -> 1336):
        # catalog.prd_builder_revision_resubmit for the minted cmd.prd_builder.revision.resubmit
        # (PRDB-014 targeted revision pass). No Touch row, profile, alias, exclusion, native
        # handler or proof is added.
        # C-FIX79 fix round K5-r1 (registry line 1536), 2026-11-25: +1 production-intent row
        # (1336 -> 1337): catalog.chat_open_investigation_target for the minted
        # cmd.chat.open_investigation_target (Investigation Context Open target, ACD-100). No Touch
        # row, profile, alias, exclusion, native handler or proof is added.
        # C-FIX79 round 4 (registry line 1345): +1 production-intent row
        # (1337 -> 1338) for the exact Settings generated-media route Verify action.
        # 2026-11-30 thin-spec TS-Q6: +1 production-intent row (1338 -> 1339),
        # catalog.backup_history_complete for the minted cmd.backup.history.complete.
        "production_wiring_entry_count": 1341,
    }
    observed_resolved_denominators = {
        "row_count": len(rows),
        "profile_count": len(profiles),
        "excluded_token_count": len(excluded_tokens),
        "alias_binding_count": len(alias_bindings),
        "production_wiring_entry_count": production_entry_count,
    }
    if observed_resolved_denominators != exact_resolved_denominators:
        failures.append(
            "resolved server/Egolite closure denominator drift: "
            f"expected {exact_resolved_denominators}, found {observed_resolved_denominators}"
        )
    stats = {
        "row_count": len(rows),
        "profile_count": len(profiles),
        "excluded_token_count": len(excluded_tokens),
        "action_kind_counts": dict(sorted(kind_counts.items())),
        "disposition_counts": dict(sorted(disposition_counts.items())),
        "resolved_handler_status_counts": dict(sorted(handler_counts.items())),
        "resolved_wiring_status_counts": dict(sorted(wiring_counts.items())),
        "open_residual_count": sum(disposition_counts.get(item, 0) for item in ("partial", "blocked", "missing")),
        "external_disposition_registries": external_registry_stats,
        "server_gap_adjudication": adjudication_stats,
        "alias_binding_count": len(alias_bindings),
        "alias_target_count": len(
            {binding.get("exact_target") for binding in alias_bindings.values() if isinstance(binding, dict)}
        ),
        "alias_peer_production_wiring_count": len(alias_sources_with_peer_wiring),
        "actionable_primary_command_count": len(actionable_command_actions),
        "blocked_primary_command_count": len(blocked_command_actions),
        "actionable_primary_commands_with_production_wiring": len(actionable_command_actions & production_actions),
        "actionable_primary_commands_with_one_handler_identity": sum(
            1 for command_id in actionable_command_actions if len(production_handlers_by_action.get(command_id, set())) == 1
        ),
        "resolved_denominators": observed_resolved_denominators,
        "central_map_crosscheck": "pass" if CENTRAL_MAP_PATH.is_file() and not failures else ("not_present" if not CENTRAL_MAP_PATH.is_file() else "fail"),
    }
    return failures, stats


def main() -> int:
    global REGISTRY_PATH, SCHEMA_PATH, ADJUDICATION_PATH, PRODUCTION_WIRING_PATH, CENTRAL_MAP_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit a machine-readable result")
    parser.add_argument("--output", type=Path, help="also write the machine-readable result to this path")
    parser.add_argument("--registry", type=Path, default=REGISTRY_PATH, help="Touch Closure registry to validate")
    parser.add_argument("--schema", type=Path, default=SCHEMA_PATH, help="Touch Closure schema")
    parser.add_argument(
        "--adjudication",
        type=Path,
        default=ADJUDICATION_PATH,
        help="exact 171-row server command-gap adjudication",
    )
    parser.add_argument(
        "--production-wiring",
        type=Path,
        default=PRODUCTION_WIRING_PATH,
        help="production wiring candidate used for alias no-peer/target cross-checks",
    )
    parser.add_argument("--central-map", type=Path, default=CENTRAL_MAP_PATH)
    args = parser.parse_args()
    REGISTRY_PATH = args.registry.resolve()
    SCHEMA_PATH = args.schema.resolve()
    ADJUDICATION_PATH = args.adjudication.resolve()
    PRODUCTION_WIRING_PATH = args.production_wiring.resolve()
    CENTRAL_MAP_PATH = args.central_map.resolve()
    failures, stats = verify()
    result = {
        "schema_id": "pm.touch_closure.validation_result.v3",
        "registry_path": str(REGISTRY_PATH),
        "schema_path": str(SCHEMA_PATH),
        "adjudication_path": str(ADJUDICATION_PATH),
        "production_wiring_path": str(PRODUCTION_WIRING_PATH),
        "valid": not failures,
        "failure_count": len(failures),
        "failures": failures,
        **stats,
    }
    if args.output is not None:
        args.output.resolve().write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    elif failures:
        for failure in failures:
            print(f"ERROR: {failure}", file=sys.stderr)
    else:
        print(
            f"PASS: {REGISTRY_PATH} resolves {stats['row_count']} structurally populated rows "
            f"across {stats['profile_count']} DRY closure profiles; open residuals={stats['open_residual_count']}"
        )
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
