#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import contextlib
import copy
import hashlib
import importlib.util
import io
import inspect
import json
import tempfile
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
COMPILER = ROOT / "scripts/pm-worknode-compile.py"
DOCUMENT = "Plans/Selftest.md"
EDGE_PUNCTUATION = ".,;:"
DESCRIPTION = (
    "Run the WorkNode compiler's supersession, amendment and lineage handling on verbatim plan excerpts and on the "
    "constructed inputs of the compiler reviews, check the exact text each case keeps and cuts, compile a two-plan "
    "fixture to check that binding references bring their exact owner text, that heading-only, missing and over-budget "
    "named references are open gaps for the managing AI, that displaced shared-terms rules are listed without stop text, "
    "that a packet over the size flag is flagged, that lineage and retired spans cut from a unit are open gaps that name "
    "them, that the compiler writes no owner question, that check --filled runs the never-drop trace and the FORMAT "
    "checks for WorkNodes this compiler made, that an acceptance unit both built and left over passes only in a "
    "leftover entry whose what names the part left, that creative is pre-filled from the GUI flag or a screen, that the "
    "0.6.0 checks hold (leftover targets, regrouping, prerequisites, features, design_source, host names, speed runs, "
    "wake, journey owner, registers_in and --for-dispatch), that clock-scan reports real-clock calls in test code, that "
    "the 0.7.0 checks hold (the four gap checks, max_seconds on generated_inputs rows, parent modules against the base "
    "checkout, the speed bound, the runs floor with its mirror, the clock-seam stub, registers_in in both lists at "
    "dispatch, and check --list-checks), and print the verdicts as JSON. Exit 0 when every case passes, 1 otherwise.")

FIXTURES = {
    'filemanager_dl180': (
        '# FileManager\n'
        '\n'
        '## PMConcept7 Home Workspace reconciliation — 2026-08-04\n'
        '\n'
        'Superseded 2026-10-09 (DL-180): Home is one universal panel system (`Plans/FinalGUISpec.md#F3-630`). The four stable\n'
        'editor panel identities, the Open in Panel submenu with Panel 1 to Panel 4, `target_editor_panel_id` routing and the\n'
        'floating editor panels below are retired; the file tree opens files by F-090 through the opening module of\n'
        '`Plans/FinalGUISpec.md#F3-634`. F-080 is superseded by F-090. What survives: an open from the tree renders the file in the tab it opens or\n'
        'reveals, never a placeholder, and closing a panel or a tab never silently discards a shared buffer, its dirty state,\n'
        'undo history or save authority: a dirty editor tab asks first (`Plans/FinalGUISpec.md#F3-635`).\n'
        '\n'
        'Amended 2026-08-12 — `Open in Panel` must open the file, in every panel. A leaf routes\n'
        "through the canonical open path so the buffer is added to the panel's open-tab model, the\n"
        "tab strip re-renders, and the file body renders into that panel's own editor surface.\n"
        'Panels that are opened on demand carry the same internal editor structure as the default\n'
        "panels; writing a placeholder string into a panel's code surface, or activating a tab that\n"
        'was never added to the open-tab model, does not satisfy this contract. Evidence must assert\n'
        'the rendered buffer, not only a global "last opened file" marker.\n'
        '\n'
        "The File Manager/editor owner adopts the Home workspace's four stable editor panel\n"
        'identities: `editor_panel_1`, `editor_panel_2`, `editor_panel_3`, and\n'
        '`editor_panel_4`. Panel 1 and Panel 2 are open by default; Panel 3 and Panel 4\n'
        'start closed, remain addressable, and reopen with the same identity. Closing a\n'
        'panel is presentation state and is non-destructive to its shared buffers, tabs,\n'
        'dirty state, undo history, save authority, or browser/editor session references.\n'
        '\n'
        'File Manager exposes one compact body-portaled `Open in Panel` submenu directly\n'
        'above the context-menu resizer/divider; its four leaf rows are `Panel 1` through\n'
        '`Panel 4` and remain above every panel/resizer stacking context. A leaf targets the\n'
        "selected stable editor identity, reopens it if closed, resolves that panel's active\n"
        'editor group unless an explicit group was supplied, and dispatches exactly one\n'
        '`cmd.file.open`. The `OpenFile` payload carries\n'
        '`target_editor_panel_id` and optional `target_editor_group_id`. The historical\n'
        '`target_group` field is retained only as an explicitly documented compatibility\n'
        'alias during migration; `cmd.file.open_with` is not extended and does not become a\n'
        'layout command. Existing open-file, browser, and editor commands are reused where\n'
        'their owner contracts already cover the action.\n'
        '\n'
        'The panel options menu exposes close, reopen/focus, split or dock movement, and\n'
        'Browser access without replacing the shared buffer model. Moving or docking an\n'
        'editor panel changes only its Home presentation record; it never duplicates a\n'
        'buffer, browser session, tab identity, or save target. File Manager and editor\n'
        'surfaces may be docked in `home_main` or any Home edge dock, or shown as independent\n'
        'floating editor panels subject to the shared layout validator and safe off-screen\n'
        'fallback.\n'
    ),
    'storage_generation_1': (
        '# Storage\n'
        '\n'
        '#### 2.2.2 Concrete wire format\n'
        '\n'
        'The following `SeglogRecord` / `SeglogHeader` layout is design-generation-1 source-lineage only. The canonical first writer uses the later `SeglogFrameV2` owner contract in this document and never mixes frame generations in one segment. The canonical payload codec remains MessagePack; mirrors and diagnostics may expose the same envelope in JSON, but JSON is not the on-disk authority.\n'
        '\n'
        'Generation-1 source-lineage record structure:\n'
        '```text\n'
        'SeglogRecord {\n'
        '  header: SeglogHeader,\n'
        '  payload: bytes\n'
        '}\n'
        '```\n'
        '\n'
        'Generation-1 source-lineage header fields:\n'
        '```text\n'
        'SeglogHeader {\n'
        '  version: u8,\n'
        '  segment_generation: u32,\n'
        '  event_type: string,\n'
        '  sequence_id: u64,\n'
        '  source_timestamp_ns?: u64,\n'
        '  observed_timestamp_ns: u64,\n'
        '  session_id?: string,\n'
        '  project_id?: string,\n'
        '  payload_length: u32,\n'
        '  checksum_crc32: u32,\n'
        '  compression: "none" | "lz4"\n'
        '}\n'
        '```\n'
        '\n'
        'Generation-1 source-lineage wire-format rules:\n'
        '- `payload` is the encoded event payload after any payload-only compression step.\n'
        '- `checksum_crc32` is computed over the stored payload bytes.\n'
        '- readers validate `payload_length`, then checksum, then decode.\n'
        '- a single append operation produces exactly one record; record order is the canonical event order.\n'
        '- `source_timestamp_ns?` preserves upstream/authored time when the source provides it; `observed_timestamp_ns` is always populated by the seglog writer.\n'
    ),
    'finalgui_f3_464': (
        '# FinalGUISpec\n'
        '\n'
        '### F3-464 - Page Tab Sliding Ink And Directional Page Transitions\n'
        '\n'
        '```yaml\n'
        'plan_unit_id: F3-464\n'
        'unit_type: requirement\n'
        'status: accepted\n'
        'owner_doc: Plans/FinalGUISpec.md\n'
        'canonical_text: >-\n'
        '  The active page-tab chrome is a single shared ink element that springs between tabs,\n'
        '  animating position and width with spring stiffness 500 and damping 35, while the active\n'
        '  tab itself keeps only its text color and weight. Per-theme ink skins: retro renders a\n'
        '  lime slab with border, basic renders an accent slab, glass renders a step-3 frost pill\n'
        '  with inset edge, and friendly renders a mint-mix pill with glow. Page changes animate\n'
        '  directionally from tab order: the leaving page slides out 50px against the travel\n'
        '  direction with a 150ms linear fade, and the entering page slides in from 50px over 300ms\n'
        '  with a cubic-bezier(.25,1,.5,1) crossfade, with no blank gap and no full-page blur. The\n'
        '  ink resyncs with a snap and no spring on theme or motion change, window resize, and\n'
        '  fonts-ready. Under reduced motion the ink snaps and the panel animation is skipped\n'
        '  entirely. First paint never runs an enter animation; page transitions gate until after\n'
        '  boot.\n'
        "  Amended 2026-10-09 (DL-184): Glass's step-3 frost pill and Friendly's mint-mix pill become ink slabs with the look's\n"
        '  inner radius, never capsules (F3-648); the shared spring, the directional page transitions and the reduced-motion\n'
        '  rules stand.\n'
        "  Amended 2026-10-16 (DL-214, DL-215): the per-theme ink skins above are superseded by F3-652's switcher\n"
        "  in each look's material, Retro's lime slab becoming its reverse-video block and Basic's accent slab its\n"
        '  tinted chip. In NieR Mode a page change erases the leaving page and wipes the entering one in; the empty\n'
        '  beat between the erase and the wipe-in is at most 50 ms, and the wipe-in may start as the erase ends\n'
        '  (Jared, 2026-10-16). Reduced Motion still skips the page animation.\n'
        "  Amended 2026-10-17 (DL-222): the page-change hold is ACD-475's, and this unit does not keep a second\n"
        "  one. While a hold waits, in Basic, Friendly and Glass the leaving page's click fade keeps moving and\n"
        '  never stands on a still frame; the exit fade starts from the opacity that fade has reached, not from\n'
        "  full opacity. Retro steps through the same shape. NieR and Reduce Animations make no fade. NieR's\n"
        "  acknowledgement during a hold is the tab ink, and NieR's page-wipe band goes up at the release, never\n"
        '  during the hold, so the leaving page stays whole until then. The empty beat of at most 50 ms is\n'
        '  measured from the erase to the wipe-in, not from the click, and the hold does not relax it.\n'
        '```\n'
    ),
    'finalgui_predecessor_lineage': (
        '# FinalGUISpec\n'
        '\n'
        '## Settings, Product Onboarding, Guided Tour, Doctor, And Hover Presentation Reconciliation - 2026-08-31 (amended 2026-09-01)\n'
        '\n'
        'This addendum is the current Final GUI presentation authority for the Settings, Product Onboarding, Guided Tour,\n'
        'Doctor, and global hover-tag surfaces. It consumes system-owner state and commands; it does not move semantic,\n'
        'runtime, persistence, security, probe, remediation, or domain-mutation ownership into Final GUI. The strict static\n'
        'presentation sidecar is `Plans/final_gui_interaction_contracts.schema.json`, and its positive/negative examples are\n'
        '`Plans/final_gui_interaction_contract_fixtures.json`. Schema and fixture success proves only contract shape.\n'
        '\n'
        'The following predecessor clauses remain historical lineage, not current behavior:\n'
        '\n'
        "- F3-411's four-screen/provider-first order, prohibition on a full product tour, and compact-Doctor-only language\n"
        '  are superseded by F3-520 through F3-522. Its beginner-friendly, concise-copy, truthful-state, and pre-shell intent\n'
        '  remains current.\n'
        "- F3-409's provider-first onboarding choreography is superseded; its Free Models requested/effective override and\n"
        '  truthful availability presentation remain current outside the simple default onboarding path.\n'
        "- F3-513's former build-tail scope for these surfaces is predecessor lineage; F3-513 remains the whole-application\n"
        '  reference; the Settings/Doctor, Product Onboarding/Guided Tour, system-consumer, hover-tag and Home presentation\n'
        '  below refines those surfaces. The assistant-settings and Settings manager presentation\n'
        '  (USER-SETTINGS-MANAGER-REFRESH-20260908) extends that scope for the Settings manager surfaces; the earlier\n'
        "  Settings/Doctor presentation is its predecessor lineage there. Home's bounded refresh exposes the setup-wizard\n"
        '  return route under the current onboarding owner.\n'
        "- F3-517's prohibition on Settings changes does not apply to this user-authorized Settings/Doctor port. Its rule\n"
        '  against theme overlays changing functional identity remains current.\n'
        "- F3-518's no-accessibility-expansion clause is superseded for Settings, Doctor, Product Onboarding, Guided Tour, system-consumer and hover-tag surfaces. The broader bootstrap\n"
        '  boundary remains historical context, but keyboard, screen-reader, focus, tooltip, and reduced-motion acceptance\n'
        '  below is required.\n'
    ),
    'personas_tuple_form': (
        '# Personas\n'
        '\n'
        '## 10. Persona Runtime Contract Expansion (2026-03-06)\n'
        '\n'
        '`owner_hint` is advisory until resolved by the crew-role map. PM checks the active agent config `crew.roles` map, for example `{ "code-review": { provider, model, persona } }`, using exact tag matches such as `code-review`, `test-writer`, or `researcher`; partial matches are not supported in MVP. If no mapping exists, PM falls back to the current session provider/model while selecting the requested Persona behavior. If a mapping exists but the mapped provider or model is unavailable, PM returns `capability_unavailable` and does not silently fall back to a different provider/model/persona tuple.\n'
        '\n'
        'Superseded 2026-11-24 (Decision_Log DL-2602, C-FIX79): `crew.roles` maps a `role_id` to the role record `{display_name, description, required_capabilities[], default_persona_id?, allowed_persona_ids[]}`, and `role_id` is the closed set `planner`, `implementer`, `reviewer`, `tester`, `designer`, `security`, `release`, `governance`. `owner_hint` matches a `role_id` exactly; partial matches are still not supported. A matched role resolves its Persona as the requested Persona when that Persona is in `allowed_persona_ids[]`, otherwise as `default_persona_id`; when neither applies PM returns `capability_unavailable` and substitutes no other Persona. Provider and model never come from `crew.roles`: they come only from the `Plans/Models_System.md` selection order (the one model defaults list), so a role cannot pin a provider or model. With no matching role, the current session stays the owner and the requested Persona behavior applies, as before. The `{ "code-review": { provider, model, persona } }` tuple form and the example tags `code-review`, `test-writer` and `researcher` above are retired source lineage.\n'
    ),
    'bsd_command_table': (
        '# Back Seat Driver\n'
        '\n'
        '### 17.2 Command table\n'
        '\n'
        '| Command ID | Meaning | Required result boundary |\n'
        '|---|---|---|\n'
        '| `cmd.bsd.set` | Set BSD mode `Off\\|Auto\\|On` for an exact scope | Existing catalog row reused; returns `BackSeatDriverModeSetResult` with the durable effective-mode projection and revision. Mode change alone never grants a tool, permission, or authority, never starts a review, and never mutates a finding. |\n'
        '| `cmd.bsd.configure` | Update `BSDPolicy` fields under an expected revision | Returns the new policy revision and the effective resolution of every changed field. Cannot widen the read-only tool profile; a mutating tool name is rejected, never granted. |\n'
        '\n'
        'The first ten commands in this table now have central catalogue declarations; the former statement that only `cmd.bsd.set` was registered is superseded. The last two rows, `cmd.bsd.finding.dismiss` and `cmd.bsd.catch_up.release`, are added by the owner on 2026-09-27 (DL-130, BSD-037); their central catalogue rows belong to the command census, which declares them `handler_unavailable` (UCC-171, CS-085), and until central registration, Event Authority, storage and production wiring close for them a dispatch fails `command_not_registered`. The first ten reuse their existing names and sole targets; the last two use the request/result names and sole future targets of BSD-037. Dispatch still requires the actual owner, current projection, exact payload binding, permissions, and any applicable event admission. Missing registration is `command_not_registered`; missing owner/native implementation is `owner_unavailable`. Neither a catalogue row nor an isolated, explicitly labelled concept simulation proves successful product dispatch. No page-local handler or fixture may bypass those guards. The trigger evaluator, hold/reconfirmation transitions, and window/eligibility behavior remain internal service behavior; no GUI command is invented for them.\n'
    ),
    'remote_reconnect_claim': (
        '# UI Wiring Rules\n'
        '\n'
        '## Shared Runtime receipt/projection wiring addendum - 2026-08-13\n'
        '\n'
        '`cmd.remote.reconnect` never emits `remote.reconnect.requested`; it reports only through `EnvironmentConnectionCommandResult`.\n'
        '\n'
        'The compatibility tokens `cmd.lsp.server.restart`, `cmd.lsp.server.diagnose`, `cmd.debug.session.start`, `cmd.debug.session.stop`, `cmd.worktree.provision`, `cmd.worktree.release`, and `cmd.context.receipt.open` have exclusions only; their canonical targets retain their production rows. `cmd.debug.session.action` is rejected and also has no production row. `cmd.remote.reconnect` remains a production wrapper: it resolves an exact `ExecutionEnvironmentId`, calls `cmd.environment.reconnect` through `EnvironmentConnectionCommandRequest`, returns `EnvironmentConnectionCommandResult`, and owns neither a second connection lifecycle nor an event family. The former `remote.reconnect.requested` claim is retired because that family is not registered.\n'
    ),
    'mirror_bullets': (
        '# Orchestrator\n'
        '\n'
        '### Gaps and Potential Issues for Agent Coordination\n'
        '\n'
        '**Gap #29: Error handling and file corruption recovery**\n'
        '\n'
        '**Issue:** If the optional `active-agents.json` mirror becomes corrupted (invalid JSON, partial write, disk full), debug/interoperability views can be stale or unreadable.\n'
        '\n'
        'Retired 2026-10-31 (DL-270, SP-339): no `active-agents.json` mirror exists to corrupt, so the mirror regeneration, quarantine and `coordination.debug_mirror_exported` bullets below no longer apply. Two rules stay: authority is the redb projections, and a damaged projection is rebuilt from seglog replay from the last valid checkpoint, never replaced by empty state.\n'
        '\n'
        '**Mitigation:**\n'
        '- **Authority fallback:** Read canonical `coordination_snapshot_projection.v1` and specific redb projections; do not parse a corrupt mirror for authority.\n'
        '- **Mirror regeneration (retired, DL-270):** Quarantine or overwrite the mirror by replaying seglog/redb projection state from the last valid coordination checkpoint.\n'
        '- **Diagnostic event (retired, DL-270):** Emit `coordination.debug_mirror_exported` with failure metadata when mirror recovery is needed.\n'
        '- **No empty canonical state fallback:** A corrupt mirror must not create an empty canonical active-agent set or unregister agents by implication.\n'
        '- **Event family:** `coordination.debug_mirror_exported` stays unregistered, and no projection rebuild may emit it.\n'
    ),
    'manifest_order': (
        '# Media\n'
        '\n'
        '### MGAC-085 - AC-MED17 Artifact Then Manifest Durability\n'
        '\n'
        'The seglog result record references `manifest.json` only after every artifact file it names is durable.\n'
        '\n'
        'Amended 2026-10-31 (DL-270, SP-336, SP-337): the former order of artifact files before `manifest.json` is retired; a failed or partial request still must not leave a claim of success for data that was not durably written.\n'
    ),
    'pronoun_replacement': (
        '# Doc\n'
        '\n'
        '## Routing\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`, which every open must carry.\n'
    ),
    'first_element_head': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'The floating editor panels in every dock, the dock rows, the tab strip, the browser sessions and the status bar stay reachable.\n'
    ),
    'backtick_alternative': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'Set the field to `a, or b` when the floating editor panels retire. Every dock keeps its tab strip.\n'
    ),
    'dangling_separator': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'The dock rows, the tab strip, the status bar, or the floating editor panels subject to the layout validator, are used.\n'
    ),
    'negated_conjunct': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The panel list, not the fallback path, and the dock rows below are retired.\n'
        '\n'
        'Every request uses the fallback path.\n'
    ),
    'object_list_head': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'Users configure the floating editor panels, the dock rows, the tab strip, the browser sessions and the status bar from Settings.\n'
        '\n'
        'Users may dock the floating editor panels or the browser sessions in the right dock.\n'
    ),
    'colon_continuation': (
        '# Doc\n'
        '\n'
        '## Routing\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing works like this: it sends each open to the first group. It is replaced by `target_editor_group_id`.\n'
        '\n'
        'The `target_group` routing changes as follows: it is replaced by `target_editor_group_id` for every open.\n'
    ),
    'coordinated_head': (
        '# Doc\n'
        '\n'
        '## Panels\n'
        '\n'
        'The four stable editor panel identities, the Open in Panel submenu with Panel 1 to Panel 4, `target_editor_panel_id` routing and the floating editor panels below are retired.\n'
        '\n'
        'Panel 3 and Panel 4, the dock rows, the tab strip, the browser sessions and the status bar stay reachable.\n'
    ),
    'headline_replacement': (
        '# Doc\n'
        '\n'
        '## Routing\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Amended 2026-08-12 — the `target_group` routing must reach every group. Each leaf sends the open to group one. Each such open is replaced by a `target_editor_group_id` open.\n'
    ),
    'recheck7_01': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is replaced by `panel_routing_v9`, which is itself retired.\n'
    ),
    'recheck7_02': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is no longer required.\n'
    ),
    'recheck7_03': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. This remains current only for legacy imports.\n'
    ),
    'recheck7_04': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open is logged. The `target_group` routing is retired. The legacy log line `routing superseded by group two` is retired.\n'
    ),
    'recheck7_05': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`, and every leaf still writes `target_group` for the old reader.\n'
    ),
    'recheck7_06': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'The `target_group` routing changes as follows: every leaf keeps writing `target_group`, and the audit row is replaced by `audit_row_v2` on each open.\n'
    ),
    'recheck7_07': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Amended 2026-08-12 — the `target_group` routing must reach every group. Each leaf keeps a `target_group` slot, which is required.\n'
    ),
    'recheck7_08': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It replaces `target_editor_group_id` until the migration ends.\n'
    ),
    'recheck7_09': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It was replaced by `panel_routing_v9` in 2025.\n'
    ),
    'recheck7_10': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`. It governs only the legacy importer.\n'
    ),
    'recheck7_11': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. No `target_group` key is required.\n'
    ),
    'recheck7_12': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. Each leaf records the identity (the routing is replaced by `target_editor_group_id`).\n'
    ),
    'recheck7_13': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. The retired routing governs every legacy import.\n'
    ),
    'recheck7_14': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'Users may dock the floating editor panels or the tab strip is hidden by default.\n'
    ),
    'recheck7_15': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'Users configure the floating editor panels, and the tab strip is hidden by default.\n'
    ),
    'recheck7_16': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'The dock keeps the floating editor panels, the tab strip, and the browser sessions, and the status bar stays hidden.\n'
    ),
    'recheck7_17': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open is logged. The `target_group` routing is retired. The field is described as `replaced by the group id` in the legacy schema.\n'
    ),
    'recheck7_18': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open is logged. The `target_group` routing is retired. The old reader writes that key, which is required.\n'
    ),
    'recheck7_19': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open is logged. The `target_group` routing is retired. It is replaced by `target_editor_group_id`; the retired routing governs every legacy import.\n'
    ),
    'fix8_20': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It is logged as `routing superseded by group two`.\n'
    ),
    'fix8_21': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The floating editor panels below are retired.\n'
        '\n'
        'Users configure the floating editor panels in every dock, the dock rows, the tab strip, the browser sessions and the status bar from Settings.\n'
    ),
    'fix8_22': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The `target_group` routing below is retired.\n'
        '\n'
        'Every open keeps its identity. The `target_group` routing is retired. It stands only for the legacy importer.\n'
    ),
    'miscplan_sdk_gap': (
        '# MiscPlan\n'
        '\n'
        '### 9.1.17 ~~ExecutionEngine execute step is SDK fallback, not runner.execute only~~ (Resolved — SDK removed)\n'
        '\n'
        '> **Note (2026):** `execute_with_sdk_fallback` has been removed. Execution is now always CLI via `runner.execute()`. The gap described below no longer applies; §8.2.4 has been updated accordingly.\n'
        '\n'
        '- ~~**Gap:** `ExecutionEngine::execute_with_sdk_fallback` first tries `try_execute_with_sdk(request)`; only on failure does it call `runner.execute(request)`. So the "execute" step is **not** a single `runner.execute()` call--it can be SDK or runner. If we replace only `runner.execute(request).await` with `run_with_cleanup(&*runner, request, config).await`, then when the **SDK path** succeeds we would **never run prepare or cleanup** (because run_with_cleanup wouldn\'t be called).~~\n'
        '- ~~**Resolved:** Do **not** use `run_with_cleanup` inside `execute_with_sdk_fallback`. Instead, in **execute_iteration** (or the caller of `execute_with_sdk_fallback`): (1) call `prepare_working_directory(&context.working_directory, &cleanup_config)` before the platform loop; (2) call `execute_with_sdk_fallback(...)` as today; (3) after it returns, call `cleanup_after_execution(0, &context.working_directory, &cleanup_config)`. So prepare and cleanup wrap the **entire** execution (SDK or CLI). `run_with_cleanup` remains for call sites that only do `runner.execute()` (research_engine, start_chain, app). Checklist 8.2.4 updated accordingly.~~\n'
        '\n'
        '**Current state:** `execute_iteration` calls `runner.execute(request)` directly (always CLI). `prepare_working_directory` and `cleanup_after_execution` wrap it. `run_with_cleanup` is used at call sites that call `runner.execute()` (research_engine, start_chain, app). §8.2.4 updated accordingly.\n'
    ),
    'fix10_unrelated_below': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'The routing below is retired.\n'
        '\n'
        'Every open is logged and audited. The audit row is written once per open, and its checksum is stored with the row.\n'
    ),
    'fix10_nothing_below': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'Every open keeps its identity and must carry the group id.\n'
        '\n'
        'The routing below is retired.\n'
    ),
    'fix10_listed_tags_above': (
        '# Doc\n'
        '\n'
        '## Section\n'
        '\n'
        'Every request must name a tag such as `alpha`, `beta` or `gamma`, and the group id.\n'
        '\n'
        '`alpha` and `beta` above are retired source lineage.\n'
    ),
}

KEPT_GAP = '- ~~**Gap:** `ExecutionEngine::execute_with_sdk_fallback` first tries `try_execute_with_sdk(request)`; only on failure does it call `runner.execute(request)`. So the "execute" step is **not** a single `runner.execute()` call--it can be SDK or runner. If we replace only `runner.execute(request).await` with `run_with_cleanup(&*runner, request, config).await`, then when the **SDK path** succeeds we would **never run prepare or cleanup** (because run_with_cleanup wouldn\'t be called).~~'

CASES: list[dict[str, Any]] = [
    {
        "id": "storage-generation-1-wire-rules",
        "source": "sol-max-1.md finding 2 (storage-plan.md:L447-L452)",
        "fixture": "storage_generation_1",
        "passage": "Generation-1 source-lineage wire-format rules:",
        "kept": None,
        "cut": [
            "Generation-1 source-lineage wire-format rules: - `payload` is the encoded event payload after any payload-only "
            "compression step. - `checksum_crc32` is computed over the stored payload bytes. - readers validate "
            "`payload_length`, then checksum, then decode. - a single append operation produces exactly one record; record "
            "order is the canonical event order. - `source_timestamp_ns?` preserves upstream/authored time when the source "
            "provides it; `observed_timestamp_ns` is always populated by the seglog writer.",
        ],
    },
    {
        "id": "storage-generation-1-disposition-stays",
        "source": "sol-max-1.md finding 2 control (storage-plan.md:L420)",
        "fixture": "storage_generation_1",
        "passage": "The following `SeglogRecord` / `SeglogHeader` layout",
        "kept": "The following `SeglogRecord` / `SeglogHeader` layout is design-generation-1 source-lineage only. The canonical "
                "first writer uses the later `SeglogFrameV2` owner contract in this document and never mixes frame generations "
                "in one segment. The canonical payload codec remains MessagePack; mirrors and diagnostics may expose the same "
                "envelope in JSON, but JSON is not the on-disk authority.",
        "cut": [],
    },
    {
        "id": "ink-per-theme-skins",
        "source": "sol-max-1.md finding 2 (FinalGUISpec.md:L33297-L33299)",
        "fixture": "finalgui_f3_464",
        "passage": "Plans/FinalGUISpec.md canonical_text:",
        "kept": "Plans/FinalGUISpec.md canonical_text: >- The active page-tab chrome is a single shared ink element that springs "
                "between tabs, animating position and width with spring stiffness 500 and damping 35, while the active tab "
                "itself keeps only its text color and weight. Page changes animate directionally from tab order: the leaving "
                "page slides out 50px against the travel direction with a 150ms linear fade, and the entering page slides in "
                "from 50px over 300ms with a cubic-bezier(.25,1,.5,1) crossfade, with no blank gap and no full-page blur. The "
                "ink resyncs with a snap and no spring on theme or motion change, window resize, and fonts-ready. Under reduced "
                "motion the ink snaps and the panel animation is skipped entirely. First paint never runs an enter animation; "
                "page transitions gate until after boot.",
        "cut": [
            "Per-theme ink skins: retro renders a lime slab with border, basic renders an accent slab, glass renders a step-3 "
            "frost pill with inset edge, and friendly renders a mint-mix pill with glow.",
        ],
    },
    {
        "id": "ink-slab-amendment",
        "source": "sol-max-1.md finding 2 (FinalGUISpec.md:L33306-L33308)",
        "fixture": "finalgui_f3_464",
        "passage": "Amended 2026-10-09 (DL-184):",
        "kept": "Amended 2026-10-09 (DL-184): the shared spring, the directional page transitions and the reduced-motion rules "
                "stand.",
        "cut": [
            "Glass's step-3 frost pill and Friendly's mint-mix pill become ink slabs with the look's inner radius, never "
            "capsules (F3-648);",
        ],
    },
    {
        "id": "ink-supersession-note-stays",
        "source": "sol-max-1.md finding 2 control (FinalGUISpec.md:L33309-L33313)",
        "fixture": "finalgui_f3_464",
        "passage": "Amended 2026-10-16 (DL-214, DL-215):",
        "kept": "Amended 2026-10-16 (DL-214, DL-215): the per-theme ink skins above are superseded by F3-652's switcher in each "
                "look's material, Retro's lime slab becoming its reverse-video block and Basic's accent slab its tinted chip. "
                "In NieR Mode a page change erases the leaving page and wipes the entering one in; the empty beat between the "
                "erase and the wipe-in is at most 50 ms, and the wipe-in may start as the erase ends (Jared, 2026-10-16). "
                "Reduced Motion still skips the page animation.",
        "cut": [],
    },
    {
        "id": "lineage-list-whole-sentences",
        "source": "deepseek-recheck-3.md N1 (FinalGUISpec.md:L36333-L36350)",
        "fixture": "finalgui_predecessor_lineage",
        "passage": "The following predecessor clauses remain historical lineage",
        "kept": "- F3-411: Its beginner-friendly, concise-copy, truthful-state, and pre-shell intent remains current. - F3-409's "
                "provider-first onboarding choreography is superseded; its Free Models requested/effective override and "
                "truthful availability presentation remain current outside the simple default onboarding path. - F3-513's "
                "former build-tail scope for these surfaces is predecessor lineage; F3-513 remains the whole-application "
                "reference; the Settings/Doctor, Product Onboarding/Guided Tour, system-consumer, hover-tag and Home "
                "presentation below refines those surfaces. The assistant-settings and Settings manager presentation "
                "(USER-SETTINGS-MANAGER-REFRESH-20260908) extends that scope for the Settings manager surfaces; the earlier "
                "Settings/Doctor presentation is its predecessor lineage there. Home's bounded refresh exposes the "
                "setup-wizard return route under the current onboarding owner. - F3-517's prohibition on Settings changes "
                "does not apply to this user-authorized Settings/Doctor port. Its rule against theme overlays changing "
                "functional identity remains current. - F3-518: The broader bootstrap boundary remains historical context, "
                "but keyboard, screen-reader, focus, tooltip, and reduced-motion acceptance below is required.",
        "cut": [
            "The following predecessor clauses remain historical lineage, not current behavior:",
            "F3-411's four-screen/provider-first order, prohibition on a full product tour, and compact-Doctor-only language "
            "are superseded by F3-520 through F3-522.",
            "F3-518's no-accessibility-expansion clause is superseded for Settings, Doctor, Product Onboarding, Guided Tour, "
            "system-consumer and hover-tag surfaces.",
        ],
        "added": ["F3-411:", "F3-518:"],
    },
    {
        "id": "docking-keeps-live-alternative",
        "source": "deepseek-recheck-3.md N2 (FileManager.md:L5042-L5048)",
        "fixture": "filemanager_dl180",
        "passage": "The panel options menu exposes",
        "kept": "The panel options menu exposes close, reopen/focus, split or dock movement, and Browser access without "
                "replacing the shared buffer model. Moving or docking an editor panel changes only its Home presentation "
                "record; it never duplicates a buffer, browser session, tab identity, or save target. File Manager and editor "
                "surfaces may be docked in `home_main` or any Home edge dock, subject to the shared layout validator and safe "
                "off-screen fallback.",
        "cut": ["or shown as independent floating editor panels"],
    },
    {
        "id": "filemanager-retirement-note-stays",
        "source": "deepseek-recheck-4.md N1 control (FileManager.md:L5008-L5013)",
        "fixture": "filemanager_dl180",
        "passage": "Superseded 2026-10-09 (DL-180):",
        "kept": "Superseded 2026-10-09 (DL-180): Home is one universal panel system (`Plans/FinalGUISpec.md#F3-630`). The four "
                "stable editor panel identities, the Open in Panel submenu with Panel 1 to Panel 4, `target_editor_panel_id` "
                "routing and the floating editor panels below are retired; the file tree opens files by F-090 through the "
                "opening module of `Plans/FinalGUISpec.md#F3-634`. F-080 is superseded by F-090. What survives: an open from "
                "the tree renders the file in the tab it opens or reveals, never a placeholder, and closing a panel or a tab "
                "never silently discards a shared buffer, its dirty state, undo history or save authority: a dirty editor tab "
                "asks first (`Plans/FinalGUISpec.md#F3-635`).",
        "cut": [],
    },
    {
        "id": "open-in-panel-amendment",
        "source": "deepseek-recheck-4.md N1 (FileManager.md:L5015-L5021)",
        "fixture": "filemanager_dl180",
        "passage": "Amended 2026-08-12",
        "kept": None,
        "cut": [
            "Amended 2026-08-12 — `Open in Panel` must open the file, in every panel. A leaf routes through the canonical "
            "open path so the buffer is added to the panel's open-tab model, the tab strip re-renders, and the file body "
            "renders into that panel's own editor surface. Panels that are opened on demand carry the same internal editor "
            "structure as the default panels; writing a placeholder string into a panel's code surface, or activating a tab "
            "that was never added to the open-tab model, does not satisfy this contract. Evidence must assert the rendered "
            "buffer, not only a global \"last opened file\" marker.",
        ],
    },
    {
        "id": "stable-panel-identities",
        "source": "deepseek-recheck-4.md N1 (FileManager.md:L5023-L5028)",
        "fixture": "filemanager_dl180",
        "passage": "The File Manager/editor owner adopts",
        "kept": "Closing a panel is presentation state and is non-destructive to its shared buffers, tabs, dirty state, undo "
                "history, save authority, or browser/editor session references.",
        "cut": [
            "The File Manager/editor owner adopts the Home workspace's four stable editor panel identities: `editor_panel_1`, "
            "`editor_panel_2`, `editor_panel_3`, and `editor_panel_4`.",
            "Panel 1 and Panel 2 are open by default; Panel 3 and Panel 4 start closed, remain addressable, and reopen with "
            "the same identity.",
        ],
    },
    {
        "id": "open-in-panel-submenu-live-tail",
        "source": "deepseek-recheck-4.md N1 and deepseek-recheck-5.md finding 1 (FileManager.md:L5030-L5040)",
        "fixture": "filemanager_dl180",
        "passage": "File Manager exposes one compact",
        "kept": "The historical `target_group` field is retained only as an explicitly documented compatibility alias during "
                "migration; `cmd.file.open_with` is not extended and does not become a layout command. Existing open-file, "
                "browser, and editor commands are reused where their owner contracts already cover the action.",
        "cut": [
            "File Manager exposes one compact body-portaled `Open in Panel` submenu directly above the context-menu "
            "resizer/divider; its four leaf rows are `Panel 1` through `Panel 4` and remain above every panel/resizer "
            "stacking context. A leaf targets the selected stable editor identity, reopens it if closed, resolves that "
            "panel's active editor group unless an explicit group was supplied, and dispatches exactly one `cmd.file.open`. "
            "The `OpenFile` payload carries `target_editor_panel_id` and optional `target_editor_group_id`.",
        ],
    },
    {
        "id": "alternative-split-ignores-code-span",
        "source": "deepseek-recheck-4.md N2, first input",
        "fixture": "backtick_alternative",
        "passage": "Set the field to",
        "kept": "Every dock keeps its tab strip.",
        "cut": ["Set the field to `a, or b` when the floating editor panels retire."],
    },
    {
        "id": "alternative-cut-leaves-no-separator",
        "source": "deepseek-recheck-4.md N2, second input",
        "fixture": "dangling_separator",
        "passage": "The dock rows,",
        "kept": "The dock rows, the tab strip, or the status bar are used.",
        "cut": ["the floating editor panels subject to the layout validator,"],
    },
    {
        "id": "negated-element-is-not-a-subject",
        "source": "deepseek-recheck-5.md finding 2, first input",
        "fixture": "negated_conjunct",
        "passage": "Every request uses the fallback path.",
        "kept": "Every request uses the fallback path.",
        "cut": [],
    },
    {
        "id": "brace-group-is-not-a-subject",
        "source": "deepseek-recheck-5.md finding 2, second input (Personas.md:L467-L469); fix round 8: kept whole and marked "
                  "with the note; fix round 9: the passage is not an owner rule, so the compile reports the mark as a finding",
        "fixture": "personas_tuple_form",
        "passage": "`owner_hint` is advisory",
        "kept": "`owner_hint` is advisory until resolved by the crew-role map. PM checks the active agent config `crew.roles` "
                "map, for example `{ \"code-review\": { provider, model, persona } }`, using exact tag matches such as "
                "`code-review`, `test-writer`, or `researcher`; partial matches are not supported in MVP. If no mapping "
                "exists, PM falls back to the current session provider/model while selecting the requested Persona behavior. "
                "If a mapping exists but the mapped provider or model is unavailable, PM returns `capability_unavailable` and "
                "does not silently fall back to a different provider/model/persona tuple.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L7"],
    },
    {
        "id": "pronoun-continuation-marks",
        "source": "deepseek-recheck-6.md finding 1; fix round 8: kept whole and marked with the note",
        "fixture": "pronoun_replacement",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`, which every open must carry.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "retired-first-element-trims",
        "source": "deepseek-recheck-6.md finding 2",
        "fixture": "first_element_head",
        "passage": "The floating editor panels in every dock,",
        "kept": "the dock rows, the tab strip, the browser sessions and the status bar stay reachable.",
        "cut": ["The floating editor panels in every dock,"],
    },
    {
        "id": "relative-clause-name-keeps-table-row",
        "source": "fix round 6 own over-cut (Back_Seat_Driver.md:L333, cmd.bsd.set row)",
        "fixture": "bsd_command_table",
        "passage": "| Command ID | Meaning | Required result boundary | | `cmd.bsd.set`",
        "kept": "| Command ID | Meaning | Required result boundary | | `cmd.bsd.set` | Set BSD mode `Off\\|Auto\\|On` for an "
                "exact scope | Existing catalog row reused; returns `BackSeatDriverModeSetResult` with the durable "
                "effective-mode projection and revision. Mode change alone never grants a tool, permission, or authority, "
                "never starts a review, and never mutates a finding. |",
        "cut": [],
    },
    {
        "id": "claim-subject-keeps-named-family",
        "source": "fix round 6 own latent over-cut (UI_Wiring_Rules.md:L723, remote.reconnect.requested claim)",
        "fixture": "remote_reconnect_claim",
        "passage": "`cmd.remote.reconnect` never emits",
        "kept": "`cmd.remote.reconnect` never emits `remote.reconnect.requested`; it reports only through "
                "`EnvironmentConnectionCommandResult`.",
        "cut": [],
    },
    {
        "id": "bullets-subject-keeps-named-event",
        "source": "fix round 6 own latent over-cut (orchestrator-subagent-integration.md:L5090, "
                  "coordination.debug_mirror_exported bullets)",
        "fixture": "mirror_bullets",
        "passage": "- **Event family:**",
        "kept": "- **Event family:** `coordination.debug_mirror_exported` stays unregistered, and no projection rebuild may "
                "emit it.",
        "cut": [],
    },
    {
        "id": "mirror-live-bullet-stays",
        "source": "fix round 6 own latent over-cut control (orchestrator-subagent-integration.md:L5096)",
        "fixture": "mirror_bullets",
        "passage": "- **No empty canonical state fallback:**",
        "kept": "- **No empty canonical state fallback:** A corrupt mirror must not create an empty canonical active-agent set "
                "or unregister agents by implication.",
        "cut": [],
    },
    {
        "id": "mirror-retired-bullet-goes",
        "source": "fix round 6 own latent over-cut control (orchestrator-subagent-integration.md:L5095)",
        "fixture": "mirror_bullets",
        "passage": "- **Diagnostic event (retired, DL-270):**",
        "kept": None,
        "cut": [
            "- **Diagnostic event (retired, DL-270):** Emit `coordination.debug_mirror_exported` with failure metadata when "
            "mirror recovery is needed.",
        ],
    },
    {
        "id": "order-subject-keeps-named-file",
        "source": "fix round 6 own latent over-cut (Media_Generation_and_Capabilities.md:L5836, manifest.json order)",
        "fixture": "manifest_order",
        "passage": "The seglog result record references",
        "kept": "The seglog result record references `manifest.json` only after every artifact file it names is durable.",
        "cut": [],
    },
    {
        "id": "retired-object-head-marks",
        "source": "fix round 7: a retired first list element after the verb keeps the verb; fix round 8: kept whole and marked with the note"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "object_list_head",
        "passage": "Users configure",
        "kept": "Users configure the floating editor panels, the dock rows, the tab strip, the browser sessions and the status bar from Settings.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "retired-first-alternative-marks",
        "source": "fix round 7: a retired first alternative after the verb keeps the verb; fix round 8: kept whole and marked with the note"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "object_list_head",
        "passage": "Users may dock",
        "kept": "Users may dock the floating editor panels or the browser sessions in the right dock.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "retired-coordinated-head-drops-element",
        "source": "fix round 7: a first list element that coordinates the retired name is dropped, not spliced",
        "fixture": "coordinated_head",
        "passage": "Panel 3 and Panel 4,",
        "kept": "the dock rows, the tab strip, the browser sessions and the status bar stay reachable.",
        "cut": ["Panel 3 and Panel 4,"],
    },
    {
        "id": "colon-continuation-marks",
        "source": "fix round 7: deepseek-recheck-6.md finding 1, colon branch; fix round 8: kept whole and marked with the note"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "colon_continuation",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing works like this: it sends each open to the first group. It is replaced by `target_editor_group_id`.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "colon-continuation-stating-replacement-marks",
        "source": "fix round 7: deepseek-recheck-6.md finding 1, colon branch; fix round 8: kept whole and marked with the note"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "colon_continuation",
        "passage": "The `target_group` routing changes as follows:",
        "kept": "The `target_group` routing changes as follows: it is replaced by `target_editor_group_id` for every open.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "amended-headline-replacement-marks",
        "source": "fix round 7: deepseek-recheck-6.md finding 1, headline branch; fix round 8: kept whole and marked with the note",
        "fixture": "headline_replacement",
        "passage": "Amended 2026-08-12",
        "kept": "Amended 2026-08-12 — the `target_group` routing must reach every group. Each leaf sends the open to group one. Each such open is replaced by a `target_editor_group_id` open.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-01",
        "source": "deepseek-recheck-7.md break attempt 1: a kept pronoun clause would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_01",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It is replaced by `panel_routing_v9`, which is itself retired.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-02",
        "source": "deepseek-recheck-7.md break attempt 2: a non-live pronoun clause goes with the retired clause",
        "fixture": "recheck7_02",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity.",
        "cut": ["The `target_group` routing is retired.", "It is no longer required."],
    },
    {
        "id": "recheck7-break-03",
        "source": "deepseek-recheck-7.md break attempt 3: a kept pronoun clause would lose its referent",
        "fixture": "recheck7_03",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. This remains current only for legacy imports.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-04",
        "source": "deepseek-recheck-7.md break attempt 4: a self-retired clause that names a different item stays",
        "fixture": "recheck7_04",
        "passage": "Every open is logged. The",
        "kept": "Every open is logged. The legacy log line `routing superseded by group two` is retired.",
        "cut": ["The `target_group` routing is retired."],
    },
    {
        "id": "recheck7-break-05",
        "source": "deepseek-recheck-7.md break attempt 5: a kept pronoun clause would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_05",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`, and every leaf still writes `target_group` for the old reader.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-06",
        "source": "deepseek-recheck-7.md break attempt 6: a colon lead-in would leave its live continuation headless"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_06",
        "passage": "The `target_group` routing changes as",
        "kept": "The `target_group` routing changes as follows: every leaf keeps writing `target_group`, and the audit row is replaced by `audit_row_v2` on each open.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-07",
        "source": "deepseek-recheck-7.md break attempt 7: a clause that names the retired field goes, and so does the paragraph",
        "fixture": "recheck7_07",
        "passage": "Amended 2026-08-12 — the `target_group`",
        "kept": None,
        "cut": ["Amended 2026-08-12 — the `target_group` routing must reach every group. Each leaf keeps a `target_group` slot, which is required."],
    },
    {
        "id": "recheck7-break-08",
        "source": "deepseek-recheck-7.md break attempt 8: a kept pronoun clause would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_08",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It replaces `target_editor_group_id` until the migration ends.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-09",
        "source": "deepseek-recheck-7.md break attempt 9: a kept pronoun clause would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_09",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It was replaced by `panel_routing_v9` in 2025.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-10",
        "source": "deepseek-recheck-7.md break attempt 10: a kept pronoun clause would lose its referent",
        "fixture": "recheck7_10",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It is replaced by `target_editor_group_id`. It governs only the legacy importer.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-11",
        "source": "deepseek-recheck-7.md break attempt 11: a clause that names the retired field goes",
        "fixture": "recheck7_11",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity.",
        "cut": ["The `target_group` routing is retired.", "No `target_group` key is required."],
    },
    {
        "id": "recheck7-break-12",
        "source": "deepseek-recheck-7.md break attempt 12: a self-contained clause after the cut stays",
        "fixture": "recheck7_12",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. Each leaf records the identity (the routing is replaced by `target_editor_group_id`).",
        "cut": ["The `target_group` routing is retired."],
    },
    {
        "id": "recheck7-break-13",
        "source": "deepseek-recheck-7.md break attempt 13: 'the retired routing' would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_13",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. The retired routing governs every legacy import.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-14",
        "source": "deepseek-recheck-7.md break attempt 14: the cut would need a splice",
        "fixture": "recheck7_14",
        "passage": "Users may dock the floating",
        "kept": "Users may dock the floating editor panels or the tab strip is hidden by default.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-15",
        "source": "deepseek-recheck-7.md break attempt 15: the cut would need a splice",
        "fixture": "recheck7_15",
        "passage": "Users configure the floating editor",
        "kept": "Users configure the floating editor panels, and the tab strip is hidden by default.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-16",
        "source": "deepseek-recheck-7.md break attempt 16: the cut would need a splice"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_16",
        "passage": "The dock keeps the floating",
        "kept": "The dock keeps the floating editor panels, the tab strip, and the browser sessions, and the status bar stays hidden.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-17",
        "source": "deepseek-recheck-7.md break attempt 17: a bare 'The field' subject would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_17",
        "passage": "Every open is logged. The",
        "kept": "Every open is logged. The `target_group` routing is retired. The field is described as `replaced by the group id` in the legacy schema.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-18",
        "source": "deepseek-recheck-7.md break attempt 18: 'that key' would lose its referent",
        "fixture": "recheck7_18",
        "passage": "Every open is logged. The",
        "kept": "Every open is logged. The `target_group` routing is retired. The old reader writes that key, which is required.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "recheck7-break-19",
        "source": "deepseek-recheck-7.md break attempt 19: a kept pronoun clause would lose its referent"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "recheck7_19",
        "passage": "Every open is logged. The",
        "kept": "Every open is logged. The `target_group` routing is retired. It is replaced by `target_editor_group_id`; the retired routing governs every legacy import.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "code-span-is-not-a-live-continuation",
        "source": "fix round 8: deepseek-recheck-7.md finding 3, a replacement named inside a code span is not live",
        "fixture": "fix8_20",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity.",
        "cut": ["The `target_group` routing is retired.", "It is logged as `routing superseded by group two`."],
    },
    {
        "id": "verb-head-mid-element-marks",
        "source": "fix round 8: a retired name inside a verb-led first element would need a splice, so the passage is marked"
                  "; fix round 9: not an owner rule, so the compile reports the mark as a finding",
        "fixture": "fix8_21",
        "passage": "Users configure the floating editor",
        "kept": "Users configure the floating editor panels in every dock, the dock rows, the tab strip, the browser sessions and the status bar from Settings.",
        "cut": [],
        "unshown_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "stands-continuation-marks",
        "source": "fix round 8: deepseek-recheck-7.md note, the 'stands' continuation is live and its referent is gone",
        "fixture": "fix8_22",
        "passage": "Every open keeps its identity.",
        "kept": "Every open keeps its identity. The `target_group` routing is retired. It stands only for the legacy importer.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "directional-note-retiring-whole-passage-says-retired",
        "source": "fix round 9: deepseek-recheck-8.md findings 3 and 4 (MiscPlan.md:L1083-L1085), the note shares a term "
                  "with the passage below and retires all of it",
        "fixture": "miscplan_sdk_gap",
        "passage": "- ~~**Gap:**",
        "kept": KEPT_GAP,
        "cut": [],
        "retired_whole_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "directional-note-sharing-no-term-marks-nothing",
        "source": "fix round 9: deepseek-recheck-8.md finding 3, failing input",
        "fixture": "fix10_unrelated_below",
        "passage": "Every open is logged and audited.",
        "kept": "Every open is logged and audited. The audit row is written once per open, and its checksum is stored with the row.",
        "cut": [],
        "unmatched_by": ["Plans/Selftest.md:L5"],
    },
    {
        "id": "directional-note-with-nothing-in-its-direction-is-reported",
        "source": "fix round 9: deepseek-recheck-8.md finding 3, a subject-less note with no passage below it in its section",
        "fixture": "fix10_nothing_below",
        "passage": "The routing below is retired.",
        "kept": "The routing below is retired.",
        "cut": [],
        "unmatched_by": ["Plans/Selftest.md:L7"],
    },
    {
        "id": "directional-note-naming-listed-tags-says-in-part",
        "source": "fix round 9: deepseek-recheck-8.md finding 4, a subject-less note that names sub-items keeps the in-part wording",
        "fixture": "fix10_listed_tags_above",
        "passage": "Every request must name",
        "kept": "Every request must name a tag such as `alpha`, `beta` or `gamma`, and the group id.",
        "cut": [],
        "retired_by": ["Plans/Selftest.md:L7"],
    },
]


BINDING_DOCS = {
    "Plans/Alpha.md": (
        "# Alpha\n"
        "\n"
        "## 1. Ledger rules\n"
        "\n"
        "Every alpha_ledger write is serialised per workspace; a second alpha_ledger writer waits for the ledger_lock and never overwrites.\n"
        "\n"
        "## 2. Export rules\n"
        "\n"
        "Exports run nightly and compress each archive with zstd before upload to cold storage.\n"
        "\n"
        "## 3. Naming rules\n"
        "\n"
        "Workspace names are lower case, at most 40 characters, and unique per account.\n"
        "\n"
        "## 4. Telemetry rules\n"
        "\n"
        "Telemetry samples are dropped after 30 days and never leave the device.\n"
        "\n"
        "## 5. Theme rules\n"
        "\n"
        "The theme must follow the system appearance unless the person picks one.\n"
        "\n"
        "## 6. Font rules\n"
        "\n"
        "Fonts must ship inside the bundle; the app never downloads a font at run time.\n"
        "\n"
        "## 7. Locale rules\n"
        "\n"
        "Dates must render in the person's locale and never in a fixed format.\n"
        "\n"
        "## 8. Sound rules\n"
        "\n"
        "Sounds must stay muted until the person turns them on.\n"
        "\n"
        "## PlanUnits\n"
        "\n"
        "### AL-001 - Alpha writer\n"
        "\n"
        "AL-001 text placeholder.\n"
        "\n"
        "### AL-002 - Alpha mirror\n"
        "\n"
        "AL-002 text placeholder.\n"
        "\n"
        "### AL-003 - Alpha archive\n"
        "\n"
        "AL-003 text placeholder.\n"
        "\n"
        "### AL-004 - Alpha index\n"
        "\n"
        "AL-004 text placeholder.\n"
    ),
    "Plans/Beta.md": (
        "# Beta\n"
        "\n"
        "## 2. Delivery\n"
        "\n"
        "### 2.1 Retry rules\n"
        "\n"
        "A failed beta delivery retries three times with doubling delay, then parks the record in the beta_dead_letter table.\n"
        "\n"
        "## 3. Layout\n"
        "\n"
        "## 4. Ordering\n"
        "\n"
        "Records are delivered in commit order.\n"
        "\n"
        "## PlanUnits\n"
        "\n"
        "### BE-001 - Beta store contract\n"
        "\n"
        "BE-001 text placeholder.\n"
        "\n"
        "### BE-002 - Beta cold archive\n"
        "\n"
        "BE-002 text placeholder.\n"
        "\n"
        "### BE-003 - Beta warm archive\n"
        "\n"
        "BE-003 text placeholder.\n"
        "\n"
        "### BE-004 - Beta hot archive\n"
        "\n"
        "BE-004 text placeholder.\n"
        "\n"
        "## Records\n"
        "\n"
        "### 1.2 BetaRecord\n"
        "\n"
        "Every BetaRecord carries record_id and written_at.\n"
        "\n"
        "### BE-090: Beta retention decision\n"
        "\n"
        "Beta records are kept for 30 days.\n"
        "\n"
        "### Ordering Rules for replays\n"
        "\n"
        "Replays keep commit order.\n"
    ),
    "Plans/Gamma.md": "# Gamma\n\n## 1. Delivery\n\nGamma delivers each record once.\n",
    "Plans/Delta.md": "# Delta\n\n## 1. Delivery\n\nDelta delivers each record twice.\n",
    "Plans/Epsilon.md": (
        "# Epsilon\n"
        "\n"
        "## 7. Upload rules\n"
        "\n"
        "Uploads retry five times and then raise the upload_stalled alarm.\n"
        "\n"
        "## 8. Routing notes\n"
        "\n"
        "Every upload keeps its identity and must carry the batch id.\n"
        "\n"
        "The routing below is retired.\n"
        "\n"
        "## PlanUnits\n"
        "\n"
        "### EPS-001 - Epsilon uploader\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: EPS-001\n"
        "```\n"
        "\n"
        "Amended 2026-12-01: every file sent also records its upload_digest.\n"
        "\n"
        "Source lineage:\n"
        "\n"
        "| Old | New |\n"
        "|---|---|\n"
        "| ftp_drop | upload_bucket |\n"
        "\n"
        "### EPS-002 - Epsilon status screen\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: EPS-002\n"
        "```\n"
        "\n"
        "### EPS-003 - Epsilon purge\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: EPS-003\n"
        "```\n"
    ),
}
SPAN_MAP = "Plans/.plan_migration/selftest/span_map.jsonl"
SPAN_ROWS = [("Epsilon-S0001", "Epsilon", 1), ("Epsilon-S0002", "7. Upload rules", 3), ("Epsilon-S0003", "8. Routing notes", 7)]
ARCHIVE_SIZES = {"BE-002": 70000, "BE-003": 80000, "BE-004": 90000}
BINDING_UNITS = {
    "AL-001": ("Plans/Alpha.md", "Alpha writer",
               "The alpha writer appends each alpha_ledger record under the store contract of BE-001, retries as Beta.md §2.1 "
               "sets out, lays records out as Beta.md §3 requires, orders them as Beta.md §9 requires, and reports through BE-099.",
               ["The alpha writer holds the ledger_lock while it appends."]),
    "AL-002": ("Plans/Alpha.md", "Alpha mirror",
               "The alpha mirror appends each alpha_ledger record under the store contract of BE-001 and retries as "
               "Beta.md §2.1 sets out.",
               ["The alpha mirror holds the ledger_lock while it appends."]),
    "AL-004": ("Plans/Alpha.md", "Alpha index",
               "The alpha index records each entry as Beta.md#BetaRecord defines, keeps entries as BE-090 decided, follows "
               "the Beta Ordering Rules pattern, and leaves delivery owned by Plans/Gamma.md and Plans/Delta.md.",
               ["The alpha index records each entry once."]),
    "AL-003": ("Plans/Alpha.md", "Alpha archive",
               "The alpha archive keeps sealed segments as BE-002, BE-003 and BE-004 set out.",
               ["The alpha archive keeps every sealed segment readable."]),
    "BE-001": ("Plans/Beta.md", "Beta store contract",
               "Every stored beta record carries record_id, written_at and a SHA-256 checksum.",
               ["A stored beta record carries record_id, written_at and checksum.",
                "A beta record whose checksum does not match is refused on read."]),
    **{unit_id: ("Plans/Beta.md", f"Beta {tier} archive",
                 "".join(f"Segment {tier}-{number} of the beta {tier} archive stays readable for term {number}. "
                         for number in range(size // 40))[:size],
                 [f"A sealed segment in the beta {tier} archive stays readable for its retention term."])
       for (unit_id, size), tier in zip(ARCHIVE_SIZES.items(), ("cold", "warm", "hot"))},
    "EPS-001": ("Plans/Epsilon.md", "Epsilon uploader", "The Epsilon uploader sends each file to the cloud bucket.",
                ["Every file sent reaches the cloud bucket once."]),
    "EPS-002": ("Plans/Epsilon.md", "Epsilon status screen", "The Epsilon status screen shows each file's state.",
                ["The status screen lists every file with its state."]),
    "EPS-003": ("Plans/Epsilon.md", "Epsilon purge", "The Epsilon purge removes sent files after the retention term.",
                ["A purge must retry 5 times before it raises the `purge_stalled` alarm.",
                 "The purge report shows `stalled` when retries run out.", "A purge never deletes an unsent file."]),
}
UNIT_EXTRAS = {"EPS-001": {"source_lineage": [f"{SPAN_MAP}:Epsilon-S0002"]}, "EPS-002": {"gui_related": True}}
LINEAGE_CUT = ("Lineage cut: EPS-001 lost text that this packet leaves out as lineage or retired: Plans/Epsilon.md:L3-L6 "
               "(7. Upload rules: its source lineage); Plans/Epsilon.md:L23-L27 (a lineage block in its own section). "
               "Does anything in these lines still bind?")
LINEAGE_AMENDMENT = "Text of EPS-001 after its YAML block:\nAmended 2026-12-01: every file sent also records its upload_digest."
RETIREMENT_NOTE = ("Unresolved retirement note: Plans/Epsilon.md:L11 retires something below it, but no passage below it "
                   "shares its section, so nothing is marked: The routing below is retired.")
TRACE_UNNAMED = "WN-T-001: never-drop trace: acceptance unit EPS-003-A002 is left over without naming a later WorkNode id"
TRACE_MISSING = "WN-T-001: acceptance unit EPS-003-A003 has no item"
TRACE_WEAKENED = ("WN-T-001: never-drop trace: EPS-003-A001's criterion states 5, must, `purge_stalled`, which no item "
                  "tracing it carries")
FORMAT_PROBLEMS = {
    "bad": ["WN-T-001: finding F-T-gap is open_gap on a checked WorkNode; gaps are settled before the gate",
            "WN-T-001: finding F-T-decided is a managing_decision without a decision_id",
            "WN-T-001: creative is missing", "WN-T-001: kind screen needs creative gui or creative, not None"],
    "unreasoned": ["WN-T-001: creative is none where creative_prefill is creative, with no creative_reason"],
}
OVERLAP_PLAIN = "WN-T-001: acceptance unit EPS-003-A002 is both built here and left over"
OVERLAP_UNEXPLAINED = ("WN-T-001: acceptance unit EPS-003-A002 is both built here and left over in an entry with no what "
                       "naming the part left")
BINDING_GAP_LEAD = "Context incomplete: owner text the source units bind to is not in this packet. "
BINDING_HEADING_ONLY = ('1 binding reference resolves only to a heading: Plans/Beta.md §3 (3. Layout, L9-L10) '
                        '(named by AL-001 as "Beta.md §3")')
BINDING_MISSING = ('2 binding references resolve to nothing: BE-099: no such plan unit or heading (named by AL-001 as "BE-099"); '
                   'Plans/Beta.md §9: no such heading (named by AL-001 as "Beta.md §9")')
BINDING_RETRY_TEXT = ("A failed beta delivery retries three times with doubling delay, then parks the record in the "
                      "beta_dead_letter table.")
BINDING_LEDGER_RULE = "Every alpha_ledger write is serialised per workspace"
BINDING_DISPLACED = ("Context budget, for information only: 1 owner-rule passage picked by shared terms and displaced by "
                     "the owner passages the source units name: Plans/Alpha.md:L5.")
BRIEF_STOP = "## Open points the plan does not settle (stop and report; never guess)"
BRIEF_MANAGING = "## Open gaps for the managing AI (settled before the gate; not an instruction to the builder)"
BRIEF_NOT_HERE = "## Not built here (other WorkNodes build it; do not start it)"
BINDING_CASES = [
    {
        "id": "binding-direct-unit-id-includes-whole-owner-unit",
        "source": "context follow-up 2026-12-06: a unit id named in the text brings the owner unit's exact text and every "
                  "acceptance criterion, never a heading, even past the cross-plan context budget",
        "unit": "AL-001", "budget": 40000, "context_budget": 200,
        "context_has": ["### BE-001 (Beta.md, requirement, criteria real)\nBE-001 - Beta store contract\n\n"
                        "Every stored beta record carries record_id, written_at and a SHA-256 checksum.\nAcceptance criteria:\n"
                        "- A stored beta record carries record_id, written_at and checksum.\n"
                        "- A beta record whose checksum does not match is refused on read."],
        "context_lacks": ["[heading only"],
        "owner_contract_ids": ["BE-001"],
    },
    {
        "id": "binding-section-reference-includes-exact-section-text",
        "source": "context follow-up 2026-12-06: a numbered section of another plan named in the text brings that section's "
                  "exact text with its plan, lines and the words that named it",
        "unit": "AL-002", "budget": 40000,
        "context_has": ["#### Beta.md > Beta > 2. Delivery > 2.1 Retry rules [Plans/Beta.md:L5-L8] (no owning unit)\n\n"
                        'Named by AL-002 as "Beta.md §2.1".\n### 2.1 Retry rules\n\n' + BINDING_RETRY_TEXT,
                        BINDING_LEDGER_RULE],
        "gap": None, "note": None, "size_flag": False,
    },
    {
        "id": "binding-heading-only-reference-is-an-open-gap-for-the-managing-ai",
        "source": "fix round 1, ruling 1: a named section with no text under it is an open_gap finding that names it, shown "
                  "under the managing AI's heading and never as a builder's stop instruction",
        "unit": "AL-001", "budget": 40000,
        "gap": [BINDING_GAP_LEAD + BINDING_HEADING_ONLY],
        "brief_has": [f"{BRIEF_MANAGING}\n- AL-001: {BINDING_GAP_LEAD}{BINDING_HEADING_ONLY}"],
        "brief_lacks": [BRIEF_STOP],
    },
    {
        "id": "binding-missing-target-is-an-open-gap",
        "source": "context follow-up 2026-12-06 and fix round 1, ruling 1: a named unit id or section that does not exist is "
                  "an open_gap finding that names it",
        "unit": "AL-001", "budget": 40000,
        "gap": [BINDING_MISSING + "."],
    },
    {
        "id": "binding-displaced-shared-terms-rule-is-listed-without-stop-text",
        "source": "fix round 1, ruling 1: an owner rule picked by shared terms and displaced by a named passage is listed by "
                  "line under Not built here, is no gap, and never tells the builder to stop",
        "unit": "AL-002", "budget": 300,
        "context_has": [BINDING_RETRY_TEXT],
        "context_lacks": [BINDING_LEDGER_RULE],
        "gap": None, "note": [BINDING_DISPLACED],
        "brief_has": [f"{BRIEF_NOT_HERE}\n- AL-002: {BINDING_DISPLACED}"],
        "brief_lacks": [BRIEF_STOP, BRIEF_MANAGING],
    },
    {
        "id": "binding-named-passage-over-budget-is-an-open-gap-by-name",
        "source": "context follow-up 2026-12-06 and fix round 1, ruling 1: a named passage larger than the whole owner budget "
                  "is left out and named in the open_gap finding, never dropped silently",
        "unit": "AL-002", "budget": 100,
        "context_lacks": [BINDING_RETRY_TEXT],
        "gap": [BINDING_GAP_LEAD + "1 named owner passage is larger than the 100-character owner budget and left out of "
                'this packet: Plans/Beta.md:L5-L8 (named by AL-002 as "Beta.md §2.1").'],
        "brief_has": [BRIEF_MANAGING],
        "brief_lacks": [BRIEF_STOP],
    },
    {
        "id": "binding-anchor-id-heading-title-phrase-and-plan-list-resolve",
        "source": "fix round 1, ruling 3: a contract-name anchor matches a numbered heading's title, an id with a heading "
                  "but no plan unit resolves to that heading, a title phrase after a plan name resolves to its heading, "
                  "and every plan in an 'owned by X and Y' list is flagged",
        "unit": "AL-004", "budget": 40000,
        "context_has": ["Every BetaRecord carries record_id and written_at.", "Beta records are kept for 30 days.",
                        "Replays keep commit order."],
        "gap": [BINDING_GAP_LEAD + "2 binding references resolve only to a heading: Plans/Gamma.md as a whole",
                "Plans/Delta.md as a whole"],
    },
    {
        "id": "binding-packet-over-size-flag-keeps-named-units-whole-and-flags-the-size",
        "source": "fix round 1, ruling 2: a packet over 200,000 characters keeps every named unit whole and gets one "
                  "informational split_or_merge finding with its size and its three largest named sources",
        "unit": "AL-003", "budget": 40000,
        "context_has": [BINDING_UNITS[unit_id][2] for unit_id in ARCHIVE_SIZES],
        "context_lacks": ["[heading only"],
        "gap": None, "size_flag": True,
        "largest": ["BE-004", "BE-003", "BE-002"],
    },
]


TRACE_SETTINGS = ("EPS-003", 40000, 100000, "core")
RULING_CASES = [
    {
        "id": "lineage-and-retired-spans-are-flagged-for-the-managing-ai",
        "source": "fix round 2, ruling 1: a unit's source-lineage section and the lineage block in its own section stay out "
                  "of the packet, its live text after the YAML block comes in, and one open_gap finding names each cut "
                  "span by file and lines and asks whether anything in them still binds",
        "settings": [("EPS-001", 40000, 100000, "core")],
        "context_has": [LINEAGE_AMENDMENT],
        "context_lacks": ["upload_stalled", "ftp_drop", "Source lineage:"],
        "lineage": LINEAGE_CUT,
        "brief_has": [f"{BRIEF_MANAGING}\n- EPS-001: {LINEAGE_CUT}"],
        "brief_lacks": [BRIEF_STOP],
    },
    {
        "id": "compiler-writes-open-gap-never-owner-question",
        "source": "fix round 2, ruling 2: an unresolved retirement note is written as an open_gap finding, and no finding "
                  "the compiler writes is an owner_question",
        "settings": [("EPS-001", 40000, 100000, "core")],
        "retirement": RETIREMENT_NOTE,
    },
    {
        "id": "never-drop-trace-runs-in-check-filled",
        "source": "fix round 2, ruling 3: under check --filled an acceptance unit left over without a later WorkNode id is a "
                  "problem on a WorkNode this compiler made and a note on an older one, a leftover naming a later "
                  "WorkNode id passes, a missing one is a problem, and a number, must word or listed case no item "
                  "carries is a note",
        "settings": [TRACE_SETTINGS],
        "trace": True,
    },
    {
        "id": "format-checks-bind-from-this-compiler-version",
        "source": "fix round 2, ruling 4: on a WorkNode this compiler made, open gaps at checked, a managing_decision "
                  "without a decision_id, a missing creative, a creative that differs from creative_prefill without a "
                  "reason and a screen that is not gui or creative are problems; on an older WorkNode they are not",
        "settings": [TRACE_SETTINGS],
        "format": True,
    },
    {
        "id": "creative-prefill-from-the-gui-flag-or-a-screen",
        "source": "fix round 2, ruling 5: creative_prefill, and the creative the drafter confirms, is creative for a "
                  "WorkNode holding a GUI-flagged unit or a screen and none otherwise",
        "settings": [("EPS-002", 40000, 100000, "core"), ("EPS-001", 40000, 100000, "screen"),
                     ("EPS-001", 40000, 100000, "core")],
        "prefill": ["creative", "creative", "none"],
    },
    {
        "id": "built-and-left-over-passes-when-the-entry-names-the-part-left",
        "source": "fix round 2, lead's steer from format-review/fable-4.md (FORMAT 584-586): an acceptance unit an item "
                  "carries may also sit in a leftover entry whose what names the part left, and check --filled gives no "
                  "problem for it",
        "settings": [TRACE_SETTINGS],
        "overlap": "explained",
    },
    {
        "id": "built-and-left-over-is-refused-in-left-ids-or-an-entry-without-what",
        "source": "fix round 2, lead's steer from format-review/fable-4.md (FORMAT 584-586): an acceptance unit an item "
                  "carries is refused when it also sits in left_acceptance_unit_ids, or in a leftover entry with no what",
        "settings": [TRACE_SETTINGS],
        "overlap": "refused",
    },
]


def binding_root(root: Path) -> None:
    (root / "Plans/.plan_index").mkdir(parents=True)
    for path, text in BINDING_DOCS.items():
        (root / path).write_text(text, encoding="utf-8")
    units, records = [], []
    for unit_id, (doc, title, text, criteria) in BINDING_UNITS.items():
        heading_line = BINDING_DOCS[doc].split("\n").index(f"### {unit_id} - {title}") + 1
        location = {"path": doc, "heading": f"{unit_id} - {title}", "heading_level": 3, "heading_line": heading_line,
                    "line": heading_line + 2}
        units.append({"plan_unit_id": unit_id, "owner_doc": doc, "canonical_text": text, "acceptance_criteria": criteria,
                      "depends_on": [], "status": "accepted", "unit_type": "requirement", "context_scope": "selftest",
                      "reasoning_tier": "standard", "gui_related": False, "preserved_exact_tokens": [],
                      "negative_constraints": [], "validation_surfaces": [], "implementation_surfaces": [doc],
                      "source_lineage": [], "source_location": location, **UNIT_EXTRAS.get(unit_id, {})})
        records.extend({"acceptance_unit_id": f"{unit_id}-A{number:03d}", "plan_unit_id": unit_id, "criterion": criterion,
                        "criterion_index": number, "owner_doc": doc, "gui_related": False, "source_location": location}
                       for number, criterion in enumerate(criteria, 1))
    (root / "Plans/.plan_index/plan_units.jsonl").write_text("".join(json.dumps(unit) + "\n" for unit in units), encoding="utf-8")
    (root / "Plans/.plan_index/acceptance_units.jsonl").write_text(
        "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")
    (root / "Plans/deferred_acceptance_criteria_registry.json").write_text(json.dumps({"items": []}), encoding="utf-8")
    (root / SPAN_MAP).parent.mkdir(parents=True)
    (root / SPAN_MAP).write_text("".join(json.dumps({"span_id": span_id, "source_path": "Plans/Epsilon.md", "heading_text": title,
                                                     "line_start": line}) + "\n" for span_id, title, line in SPAN_ROWS),
                                 encoding="utf-8")


def binding_settings(case: dict[str, Any]) -> tuple[str, int, int, str]:
    return case["unit"], case["budget"], case.get("context_budget", 100000), "core"


def binding_compile(module: ModuleType, settings: list[tuple[str, int, int, str]]) -> dict[Any, Any]:
    compiled: dict[Any, Any] = {}
    with tempfile.TemporaryDirectory(prefix="wn-binding-") as folder:
        root = Path(folder)
        binding_root(root)
        index = module.PlanIndex(root, None)
        for number, (unit_id, budget, context_budget, kind) in enumerate(settings):
            out = root / f"out-{number}"
            scope = {"compile_id": "pc-selftest", "set": "T", "layout": {}, "owner_rules_budget_chars": budget,
                     "context_budget_chars": context_budget,
                     "parts": [{"part_id": "alpha", "kind": kind, "select": {"units": [unit_id]}, "write_folder": "src/alpha.rs"}]}
            module.compile_scope(index, scope, out)
            worknode = json.loads((out / "WN-T-001.json").read_text(encoding="utf-8"))
            context = (out / "WN-T-001.context.md").read_text(encoding="utf-8")
            compiled[(unit_id, budget, context_budget, kind)] = {
                "worknode": worknode, "context": context, "brief": module.render_brief(index, worknode, context),
                "receipt": json.loads((out / "compile-receipt.json").read_text(encoding="utf-8"))}
        if TRACE_SETTINGS in compiled:
            try:
                compiled["checks"] = check_variants(module, index, root, compiled[TRACE_SETTINGS]["worknode"])
            except (KeyError, TypeError, AttributeError) as error:
                compiled["checks"] = {"error": f"{type(error).__name__} {error}"}
    return compiled


def filled(module: ModuleType, value: Any) -> Any:
    if isinstance(value, str):
        return value.replace(module.FILL, "Filled for the never-drop self-test.")
    if isinstance(value, dict):
        return {key: filled(module, item) for key, item in value.items()}
    if isinstance(value, list):
        return [filled(module, item) for item in value]
    return value


def check_variants(module: ModuleType, index: Any, root: Path, skeleton: dict[str, Any]) -> dict[str, tuple[list[str], list[str]]]:
    (root / "Plans/plans_to_code_handoff.schema.json").write_text(json.dumps({"$defs": {"worknode_request": {}}}), encoding="utf-8")
    schema = root / "worknode.schema.json"
    schema.write_text("{}", encoding="utf-8")
    clean = filled(module, skeleton)
    trace = copy.deepcopy(clean)
    first = next(item for item in trace["acceptance_items"] if item["source_acceptance_unit_ids"] == ["EPS-003-A001"])
    first.update(action="Run a purge against a bucket whose delete call fails.",
                 result="The purge retries and then raises the alarm.",
                 second_look="Read the purge log after the alarm.", still_works="Sent files are still purged.")
    trace["acceptance_items"] = [first]
    trace["unit_parts"][0].update(coverage="part", leftover="The purge report's stalled state is built later.",
                                  left_acceptance_unit_ids=["EPS-003-A002"])
    named = copy.deepcopy(trace)
    named["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["EPS-003-A002"], "what": "the stalled report state",
                                            "worknode_id": "WN-T-002",
                                            "wake": [{"kind": "dependency_landed", "ref": "WN-T-002"}]}]
    old = copy.deepcopy(trace)
    old["provenance"]["compiler_version"] = "0.4.0"
    bad = copy.deepcopy(clean)
    bad.update(status="checked", kind="screen")
    del bad["creative"]
    bad["findings"] += [
        {"finding_id": "F-T-gap", "kind": "unsettled_detail", "plan_unit_id": "EPS-003", "text": "An open gap.",
         "disposition": "open_gap", "severity": "medium"},
        {"finding_id": "F-T-decided", "kind": "unsettled_detail", "plan_unit_id": "EPS-003", "text": "A settled gap.",
         "disposition": "managing_decision", "severity": "medium"}]
    bad_old = copy.deepcopy(bad)
    bad_old["provenance"]["compiler_version"] = "0.4.0"
    unreasoned = copy.deepcopy(clean)
    unreasoned.update(creative_prefill="creative", creative="none")
    explained = copy.deepcopy(clean)
    explained["unit_parts"][0].update(coverage="part", leftover="The stalled report's export is built later.")
    explained["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["EPS-003-A002"],
                                                "what": "the export of the stalled report state", "worknode_id": "WN-T-002",
                                                "wake": [{"kind": "dependency_landed", "ref": "WN-T-002"}]}]
    unexplained = copy.deepcopy(explained)
    del unexplained["unit_parts"][0]["leftovers"][0]["what"]
    in_left_ids = copy.deepcopy(clean)
    in_left_ids["unit_parts"][0].update(coverage="part", leftover="The stalled report's export is built later.",
                                        left_acceptance_unit_ids=["EPS-003-A002"])
    results = {}
    later = root / "later-receipt.json"
    later.write_text(json.dumps({"stage": "workgraph_construction", "coverage": {}, "worknodes": [
        {"worknode_id": "WN-T-002", "traced_acceptance_unit_ids": ["EPS-003-A002"], "leftovers": []}]}), encoding="utf-8")
    extra = {"graph": module.WorkGraph([later])} if hasattr(module, "WorkGraph") else {}
    for name, worknode in {"unnamed": trace, "named": named, "old": old, "bad": bad, "bad_old": bad_old,
                           "unreasoned": unreasoned, "clean": clean, "explained": explained, "unexplained": unexplained,
                           "in_left_ids": in_left_ids}.items():
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        path = root / f"check-{name}" / "WN-T-001.json"
        path.parent.mkdir()
        path.write_text(json.dumps(worknode), encoding="utf-8")
        notes: list[str] = []
        problems = module.check_worknodes(index, [path], schema, True, 0, notes, **extra)
        results[name] = (problems, notes)
    return results


def ruling_judge(case: dict[str, Any], compiled: dict[Any, Any]) -> list[str]:
    first = compiled[case["settings"][0]]
    worknode, context, brief = first["worknode"], first["context"], first["brief"]
    problems = [f"context lacks {text!r}" for text in case.get("context_has", []) if text not in context]
    problems += [f"context holds {text!r}" for text in case.get("context_lacks", []) if text in context]
    problems += [f"brief lacks {text!r}" for text in case.get("brief_has", []) if text not in brief]
    problems += [f"brief holds {text!r}" for text in case.get("brief_lacks", []) if text in brief]
    if "lineage" in case:
        found = [finding for finding in worknode["findings"] if finding["finding_id"].endswith("-lineage-EPS-001")]
        if [(finding["kind"], finding["disposition"], finding["text"]) for finding in found] != [
                ("unsettled_detail", "open_gap", case["lineage"])]:
            problems.append(f"lineage findings {found!r}, expected one unsettled_detail open_gap reading {case['lineage']!r}")
    if "retirement" in case:
        notes = [finding for finding in first["receipt"]["findings"] if finding["text"] == case["retirement"]]
        if [finding["disposition"] for finding in notes] != ["open_gap"]:
            problems.append(f"retirement notes {notes!r}, expected one open_gap reading {case['retirement']!r}")
        asked = [finding["finding_id"] for finding in worknode["findings"] + first["receipt"]["findings"]
                 if finding["disposition"] == "owner_question"]
        if asked:
            problems.append(f"owner_question findings written: {asked}")
    checks = compiled.get("checks", {})
    if case.get("trace"):
        unnamed_problems, unnamed_notes = checks["unnamed"]
        problems += [f"unnamed leftover: problems lack {text!r}" for text in (TRACE_UNNAMED, TRACE_MISSING)
                     if text not in unnamed_problems]
        if TRACE_WEAKENED not in unnamed_notes:
            problems.append(f"weakened criterion: notes lack {TRACE_WEAKENED!r}; notes {unnamed_notes!r}")
        if any(TRACE_UNNAMED in text for text in checks["named"][0] + checks["named"][1]):
            problems.append("a leftover naming a later WorkNode id is still reported")
        if TRACE_UNNAMED in checks["old"][0] or TRACE_UNNAMED not in checks["old"][1]:
            problems.append("on a WorkNode an older compiler made, the unnamed leftover is not a note only")
    if case.get("format"):
        for name in ("bad", "unreasoned"):
            problems += [f"{name}: problems lack {text!r}" for text in FORMAT_PROBLEMS[name] if text not in checks[name][0]]
        for name in ("bad_old", "clean"):
            problems += [f"{name}: problems hold {text!r}" for text in FORMAT_PROBLEMS["bad"] + FORMAT_PROBLEMS["unreasoned"]
                         if text in checks[name][0]]
    if case.get("overlap") == "explained":
        if checks["explained"][0] != checks["clean"][0]:
            problems.append(f"an entry whose what names the part left still adds problems: "
                            f"{sorted(set(checks['explained'][0]) - set(checks['clean'][0]))}")
    if case.get("overlap") == "refused":
        for name, text in (("unexplained", OVERLAP_UNEXPLAINED), ("in_left_ids", OVERLAP_PLAIN)):
            if text not in checks[name][0]:
                problems.append(f"{name}: problems lack {text!r}; problems {checks[name][0]!r}")
    for settings, expected in zip(case["settings"], case.get("prefill", [])):
        made = compiled[settings]["worknode"]
        if (made.get("creative_prefill"), made.get("creative")) != (expected, expected):
            problems.append(f"{settings[0]} as {settings[3]}: creative_prefill {made.get('creative_prefill')!r} and creative "
                            f"{made.get('creative')!r}, expected {expected!r}")
    return problems


def binding_finding(case: dict[str, Any], worknode: dict[str, Any], suffix: str, name: str, shape: tuple[str, str],
                    expected: list[str] | None) -> list[str]:
    found = [finding for finding in worknode["findings"] if finding["finding_id"].endswith(suffix)]
    if name not in case:
        return []
    if expected is None:
        return [f"{name} finding present, expected none: {found[0]['text']!r}"] if found else []
    if len(found) != 1:
        return [f"{len(found)} {name} findings, expected one"]
    problems = [f"{name} finding lacks {text!r}; it reads {found[0]['text']!r}" for text in expected if text not in found[0]["text"]]
    if (found[0]["kind"], found[0]["disposition"]) != shape:
        problems.append(f"{name} finding is {found[0]['kind']}/{found[0]['disposition']}, expected {shape[0]}/{shape[1]}")
    return problems


def binding_judge(case: dict[str, Any], compiled: dict[str, Any]) -> list[str]:
    worknode, context, brief = compiled["worknode"], compiled["context"], compiled["brief"]
    problems = [f"context lacks {text!r}" for text in case.get("context_has", []) if text not in context]
    problems += [f"context holds {text!r}" for text in case.get("context_lacks", []) if text in context]
    problems += binding_finding(case, worknode, "-context-incomplete", "gap", ("missing_owner_surface", "open_gap"),
                                case.get("gap"))
    problems += binding_finding(case, worknode, "-context-budget", "note", ("split_or_merge", "build_time"), case.get("note"))
    if "size_flag" in case:
        lead = f"Context packet is {len(context):,} characters, over the 200,000-character size flag"
        problems += binding_finding(case, worknode, "-context-size", "size_flag", ("split_or_merge", "build_time"),
                                    [lead] if case["size_flag"] else None)
    flags = [finding["text"] for finding in worknode["findings"] if finding["finding_id"].endswith("-context-size")]
    if case.get("largest") and flags:
        listed = flags[0].split("Largest named sources: ", 1)[-1]
        order = [listed.find(f"{unit_id} in Beta.md (") for unit_id in case["largest"]]
        if -1 in order or order != sorted(order):
            problems.append(f"largest named sources {listed!r}, expected {case['largest']!r} in that order")
    problems += [f"brief lacks {text!r}" for text in case.get("brief_has", []) if text not in brief]
    problems += [f"brief holds {text!r}" for text in case.get("brief_lacks", []) if text in brief]
    if case.get("owner_contract_ids") and worknode["context"]["owner_contract_ids"] != case["owner_contract_ids"]:
        problems.append(f"owner_contract_ids {worknode['context']['owner_contract_ids']!r}, expected {case['owner_contract_ids']!r}")
    return problems


class PlanStub:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.units: dict[str, Any] = {}
        self.section_starts: dict[str, int] = {}


ZETA_UNITS = {
    "ZE-001": ("Zeta store", "The Zeta store keeps each record once.", ["A stored record is read back unchanged."], {}),
    "ZE-002": ("Zeta reader", "The Zeta reader reads records from the Zeta store.", ["The reader returns every stored record."],
               {"depends_on": ["ZE-001"]}),
    "ZE-003": ("Zeta status screen", "The Zeta status screen shows each record's state.",
               ["The status screen lists every record with its state."], {"gui_related": True}),
    "ZE-004": ("Zeta sweep", "The Zeta sweep removes expired records.", ["Expired records are removed by the sweep."], {}),
    "ZE-005": ("Zeta purge", "The Zeta purge removes records in batches.",
               ["A purge removes every expired record.", "A purge keeps every live record.", "A purge reports its count."], {}),
}
ZETA_DOC = "Plans/Zeta.md"
ZETA_SCREEN = {"pm7_screen": "scr-zeta-status", "pm7_revision": "2c75c301ff", "source_page": "Concepts/PMConcept7.html",
               "screenshots": [], "theme": "Basic Dark", "window": "1280x720", "test_data": "fixed"}
ZETA_SHOT = {"catalogue_screen": "scr-zeta-status", "path": "shots/scr-zeta-status__basic-dark__1280x720.png", "sha256": "ab" * 32}
ZETA_INTERFACE = ["pub fn store(record: Record) -> RecordId"]
ZETA_WRITES = {"WN-P-001": "crates/zeta/src/store.rs", "WN-P-002": "crates/zeta/src/reader.rs",
               "WN-P-003": "crates/zeta/src/status.rs", "WN-P-004": "crates/zeta/src/sweep.rs",
               "WN-P-005": "crates/zeta/src/purge.rs", "WN-P-006": "crates/zeta/src/purge_report.rs"}
ZETA_LIB = "crates/zeta/src/lib.rs"
ZETA_SPEED = "zeta_store_open_speed"
REGISTRATION_HINT = "(mod x;, pub mod x; or pub(crate) mod x;, optionally after one #[cfg(test)] line)"
ROUND3 = "0.6.0"
MANAGING_RECORD = {"type": "object", "required": ["decision_id", "gap_key", "status"],
                   "properties": {"status": {"enum": ["decided", "superseded"]}}}
ZETA_GAP_KEY = "ZE-001|contract_gap|store order"
ZETA_ROWS = "fixtures/zeta_rows.json"
ZETA_BASE = ["crates/zeta/Cargo.toml", "crates/zeta/src/lib.rs", "crates/zeta/src/store.rs", "crates/zeta/src/sweep/mod.rs",
             "crates/zeta/tests/zeta/main.rs"]
PARENT_WRITES = ["crates/zeta/src/purge.rs", "crates/zeta/src/store/cache.rs", "crates/zeta/src/sweep/timer.rs",
                 "crates/zeta/src/report/mod.rs", "crates/zeta/src/report/line.rs", "crates/zeta/tests/zeta/purge_checks.rs",
                 "crates/zeta/tests/purge.rs"]
PARENT_REGISTERS = [(ZETA_LIB, "pub mod purge;"), (ZETA_LIB, "mod report;"), ("crates/zeta/src/store.rs", "mod cache;"),
                    ("crates/zeta/src/sweep/mod.rs", "mod timer;"), ("crates/zeta/tests/zeta/main.rs",
                                                                       "#[cfg(test)]\nmod purge_checks;")]
CLOCK_STUB = {"key": "stub:clock-seam", "kind": "stub", "value": "The sweep waits through the clock seam.",
              "source_ref": "FORMAT section 3"}
AT_LEAST_TEXT = "The status screen pans at 60 fps or more."
SPEED_VARIANTS = [
    ("bound_min", "min_of_repeated_runs", 20, AT_LEAST_TEXT, "at_least"),
    ("bound_p95", "p95_of_repeated_runs", 20, "Opening a store takes under 1 s at p95.", "at_most"),
    ("bound_none", "max_of_repeated_runs", 20, "Opening a store takes under 1 s.", None),
    ("bound_max", "max_of_repeated_runs", 20, AT_LEAST_TEXT, "at_least"),
    ("bound_p95_least", "p95_of_repeated_runs", 20, AT_LEAST_TEXT, "at_least"),
    ("runs_p50", "p50_of_repeated_runs", 5, "Opening a store takes under 1 s at p50.", "at_most"),
    ("runs_given", "median_of_repeated_runs", 3, "The median of 3 runs stays under 1 s.", "at_most"),
    ("runs_missing", "median_of_repeated_runs", None, "The median of 7 runs stays under 1 s.", "at_most"),
    ("runs_p50_low", "p50_of_repeated_runs", 4, "Opening a store takes under 1 s at p50.", "at_most"),
    ("runs_other_number", "median_of_repeated_runs", 3, "The median of 30 runs stays under 1.3 s.", "at_most"),
    ("mirror_p05", "p05_of_repeated_runs", 20, AT_LEAST_TEXT, "at_least"),
    ("mirror_p01", "p01_of_repeated_runs", 100, AT_LEAST_TEXT, "at_least"),
    ("mirror_p05_low", "p05_of_repeated_runs", 5, AT_LEAST_TEXT, "at_least"),
    ("mirror_p01_low", "p01_of_repeated_runs", 50, AT_LEAST_TEXT, "at_least"),
]
ROUND4_CHECKS = ("gap-reading", "gap-decision-store", "gap-any-status", "gap-key-unique", "row-max-seconds", "parent-module",
                 "speed-bound", "speed-runs", "clock-seam-stub")
CLOCK_TEST = (
    "use std::time::Instant;\n"
    "use std::thread;\n"
    "\n"
    "#[test]\n"
    "fn zeta_store_reads_back() {\n"
    "    let started = Instant::now();\n"
    "    // Instant::now() in a comment is not a call\n"
    "    let text = \"thread::sleep(x)\";\n"
    "    thread::sleep(std::time::Duration::from_millis(1));\n"
    "    assert!(started.elapsed().as_secs() < 5 && !text.is_empty());\n"
    "}\n"
    "\n"
    "#[test]\n"
    "fn zeta_store_open_speed() {\n"
    "    let started = Instant::now();\n"
    "    let wall = std::time::SystemTime::now();\n"
    "    assert!(started.elapsed().as_secs() < 5 && wall.elapsed().is_ok());\n"
    "}\n"
)
CLOCK_SOURCE = (
    "pub fn stamp() -> std::time::Instant {\n"
    "    std::time::Instant::now()\n"
    "}\n"
    "\n"
    "#[cfg(test)]\n"
    "mod tests {\n"
    "    #[test]\n"
    "    fn waits() {\n"
    "        std::thread::sleep(std::time::Duration::from_millis(1));\n"
    "        let _ = '}';\n"
    "    }\n"
    "}\n"
)
CLOCK_CLEAN = "#[test]\nfn zeta_store_counts() {\n    assert_eq!(1 + 1, 2);\n}\n"
CLOCK_TOKIO = (
    "use tokio::time::{self, Instant};\n"
    "\n"
    "#[tokio::test(start_paused = true)]\n"
    "async fn zeta_store_waits_virtually() {\n"
    "    let started = Instant::now();\n"
    "    tokio::time::sleep(std::time::Duration::from_secs(1)).await;\n"
    "    time::sleep(std::time::Duration::from_secs(1)).await;\n"
    "    let again = tokio::time::Instant::now();\n"
    "    assert!(again >= started);\n"
    "}\n"
)
CLOCK_HITS = ["crates/zeta/tests/zeta/store_checks.rs:6: Instant::now outside a speed check's test",
              "crates/zeta/tests/zeta/store_checks.rs:9: thread::sleep outside a speed check's test",
              "crates/zeta/tests/zeta/store_checks.rs:15: Instant::now outside a speed check's test",
              "crates/zeta/tests/zeta/store_checks.rs:16: SystemTime::now outside a speed check's test",
              "crates/zeta/src/store.rs:9: thread::sleep outside a speed check's test"]


def zeta_root(root: Path) -> dict[str, Path]:
    lines = ["# Zeta", "", "## PlanUnits", ""]
    for unit_id, (title, _, _, _) in ZETA_UNITS.items():
        lines += [f"### {unit_id} - {title}", "", "```yaml", f"plan_unit_id: {unit_id}", "```", ""]
    (root / ZETA_DOC).write_text("\n".join(lines), encoding="utf-8")
    units, records = [], []
    for unit_id, (title, text, criteria, extra) in ZETA_UNITS.items():
        heading_line = lines.index(f"### {unit_id} - {title}") + 1
        location = {"path": ZETA_DOC, "heading": f"{unit_id} - {title}", "heading_level": 3, "heading_line": heading_line,
                    "line": heading_line + 2}
        units.append({"plan_unit_id": unit_id, "owner_doc": ZETA_DOC, "canonical_text": text, "acceptance_criteria": criteria,
                      "depends_on": [], "status": "accepted", "unit_type": "requirement", "context_scope": "zeta",
                      "reasoning_tier": "standard", "gui_related": False, "preserved_exact_tokens": [],
                      "negative_constraints": [], "validation_surfaces": [], "implementation_surfaces": [ZETA_DOC],
                      "source_lineage": [], "source_location": location, **extra})
        records.extend({"acceptance_unit_id": f"{unit_id}-A{number:03d}", "plan_unit_id": unit_id, "criterion": criterion,
                        "criterion_index": number, "owner_doc": ZETA_DOC, "gui_related": False, "source_location": location}
                       for number, criterion in enumerate(criteria, 1))
    index_dir = root / "Plans/.plan_index"
    with (index_dir / "plan_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(unit) + "\n" for unit in units))
    with (index_dir / "acceptance_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(record) + "\n" for record in records))
    (root / "Plans/deferred_acceptance_criteria_registry.json").write_text(json.dumps({"items": [
        {"item_id": "dac-ZE-004", "plan_unit_id": "ZE-004", "state": "approved"}]}), encoding="utf-8")
    paths = {"catalogue": root / "catalogue/catalogue.json", "hosts": root / "fleet/hosts.json",
             "known_planned": root / "known/planned/WN-P-001.json", "known_landed": root / "known/landed/WN-P-001.json",
             "regroup": root / "drafted/WN-P-010.json"}
    for path in paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)
    paths["catalogue"].write_text(json.dumps({"screens": [{"screen_id": "scr-zeta-status", "shots": [
        {"look": "basic-dark", "size": "1280x720", "png": ZETA_SHOT["path"], "png_sha256": ZETA_SHOT["sha256"]}]}]}),
        encoding="utf-8")
    paths["hosts"].write_text(json.dumps({"hosts": [{"name": name} for name in ("5950X", "1070ti", "Nas1", "WINBOX-7")]}),
                              encoding="utf-8")
    base = {"worknode_id": "WN-P-001", "request": {"write_set_candidates": [ZETA_WRITES["WN-P-001"]]}}
    paths["known_planned"].write_text(json.dumps(dict(base, status="checked", interface=ZETA_INTERFACE)), encoding="utf-8")
    paths["known_landed"].write_text(json.dumps(dict(base, status="landed", interface=ZETA_INTERFACE)), encoding="utf-8")
    paths["regroup"].write_text(json.dumps({"worknode_id": "WN-P-010", "status": "landed", "findings": [], "unit_parts": [
        {"plan_unit_id": "ZE-009", "leftovers": [
            {"acceptance_unit_ids": ["ZE-002-A001"], "what": "the reader's full read", "worknode_id": "WN-P-001",
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-001"}]},
            {"acceptance_unit_ids": ["ZE-099-A001"], "what": "a retired read", "worknode_id": "WN-P-001",
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-001"}]}]}]}), encoding="utf-8")
    return paths


def zeta_scope() -> dict[str, Any]:
    parts = [{"part_id": f"z{number}", "kind": "screen" if unit_id == "ZE-003" else "core", "one_group": True,
              "select": {"units": [unit_id]}} for number, unit_id in enumerate(ZETA_UNITS, 1)]
    parts[2]["screen"] = ZETA_SCREEN
    return {"compile_id": "pc-zeta", "set": "P", "layout": {}, "limits": {"max_items": 2}, "parts": parts}


def zeta_check(module: ModuleType, index: Any, root: Path, name: str, worknodes: list[dict[str, Any]],
               **options: Any) -> tuple[list[str], list[str]]:
    folder = root / "checks" / name
    folder.mkdir(parents=True)
    for relative, content in options.pop("extra", {}).items():
        (folder / relative).parent.mkdir(parents=True, exist_ok=True)
        (folder / relative).write_text(content, encoding="utf-8")
    paths = []
    for worknode in worknodes:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        path = folder / f"{worknode['worknode_id']}.json"
        path.write_text(json.dumps(worknode), encoding="utf-8")
        paths.append(path)
    notes: list[str] = []
    accepted = inspect.signature(module.check_worknodes).parameters
    problems = module.check_worknodes(index, paths, root / "worknode.schema.json", True, 0, notes,
                                      **{key: value for key, value in options.items() if key in accepted})
    return problems, notes


def zeta_fixture(module: ModuleType) -> dict[str, Any]:
    found: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="wn-zeta-") as folder:
        root = Path(folder)
        binding_root(root)
        paths = zeta_root(root)
        (root / "Plans/plans_to_code_handoff.schema.json").write_text(json.dumps({"$defs": {"worknode_request": {}}}),
                                                                       encoding="utf-8")
        (root / "worknode.schema.json").write_text(json.dumps({"$defs": {"managing_decision_record": MANAGING_RECORD}}),
                                                   encoding="utf-8")
        index = module.PlanIndex(root, None)
        hosts = module.HostNames(paths["hosts"])
        found["receipt_a"] = module.compile_scope(index, zeta_scope(), root / "a", catalogue=module.ScreenCatalogue(
            paths["catalogue"]), known_paths=[paths["known_planned"]], update_paths=[paths["regroup"]], hosts=hosts)
        switch = {"skip_registers_in": True} if "skip_registers_in" in inspect.signature(module.compile_scope).parameters else {}
        found["receipt_b"] = module.compile_scope(index, zeta_scope(), root / "b", known_paths=[paths["known_landed"]],
                                                  **switch)
        found["regrouped"] = json.loads(paths["regroup"].read_text(encoding="utf-8"))
        graph = module.WorkGraph([root / "a/compile-receipt.json"])
        found["regroup_targets"] = module.leftover_target_problems(found["regrouped"], {}, graph)
        made = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((root / "a").glob("WN-*.json"))}
        found["a"] = made
        found["b"] = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((root / "b").glob("WN-*.json"))}
        found["context_a_002"] = (root / "a/WN-P-002.context.md").read_text(encoding="utf-8")

        def fresh(worknode_id: str, source: str = "a") -> dict[str, Any]:
            worknode = filled(module, copy.deepcopy(found[source][worknode_id]))
            worknode["request"]["write_set_candidates"] = [ZETA_WRITES[worknode_id]]
            return worknode

        checks: dict[str, tuple[list[str], list[str]]] = {}
        checks["target_graph"] = zeta_check(module, index, root, "target_graph", [fresh("WN-P-005")], graph=graph)
        checks["target_set"] = zeta_check(module, index, root, "target_set", [fresh("WN-P-005"), fresh("WN-P-006")])
        checks["target_absent"] = zeta_check(module, index, root, "target_absent", [fresh("WN-P-005")])
        itself = fresh("WN-P-005")
        itself["unit_parts"][0]["leftovers"][0]["worknode_id"] = "WN-P-005"
        checks["target_self"] = zeta_check(module, index, root, "target_self", [itself, fresh("WN-P-006")])
        elsewhere = fresh("WN-P-005")
        elsewhere["unit_parts"][0]["leftovers"][0]["worknode_id"] = "WN-P-001"
        checks["target_not_held"] = zeta_check(module, index, root, "target_not_held", [elsewhere, fresh("WN-P-001")])
        back = fresh("WN-P-006")
        back["acceptance_items"] = []
        back["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["ZE-005-A001", "ZE-005-A002", "ZE-005-A003"],
                                               "what": "the whole purge", "worknode_id": "WN-P-005",
                                               "wake": [{"kind": "dependency_landed", "ref": "WN-P-005"}]}]
        checks["target_cycle"] = zeta_check(module, index, root, "target_cycle", [fresh("WN-P-005"), back])
        provider = fresh("WN-P-001")
        provider["interface"] = ZETA_INTERFACE
        checks["prereq_pass"] = zeta_check(module, index, root, "prereq_pass", [provider, fresh("WN-P-002")])
        bare = fresh("WN-P-002")
        bare["prerequisites"] = []
        checks["prereq_missing"] = zeta_check(module, index, root, "prereq_missing", [copy.deepcopy(provider), bare])
        stale = fresh("WN-P-002")
        stale["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": []}]
        checks["prereq_stale"] = zeta_check(module, index, root, "prereq_stale", [copy.deepcopy(provider), stale])
        featured = fresh("WN-P-001")
        featured.update(status="checked", features=[{"id": "feat-zeta-store", "name": "Zeta store", "journeys": [],
                                                     "source": "hand"}])
        checks["features_pass"] = zeta_check(module, index, root, "features_pass", [featured])
        unfeatured = fresh("WN-P-001")
        unfeatured["status"] = "checked"
        checks["features_missing"] = zeta_check(module, index, root, "features_missing", [unfeatured])
        checks["design_pass"] = zeta_check(module, index, root, "design_pass", [fresh("WN-P-003")])
        copied = fresh("WN-P-003", "b")
        copied["creative"] = "gui"
        copied["creative_reason"] = "a faithful copy"
        checks["design_gui_bare"] = zeta_check(module, index, root, "design_gui_bare", [copied])
        wrong = fresh("WN-P-003")
        wrong["design_source"] = dict(ZETA_SHOT, catalogue_screen="scr-other")
        checks["design_wrong_screen"] = zeta_check(module, index, root, "design_wrong_screen", [wrong])
        quiet = fresh("WN-P-001")
        quiet["acceptance_items"][0]["still_works"] = "The Nas10 mirror keeps its copy."
        quiet["state_history"] = [{"state": "draft", "at": "2026-12-05T00:00:00Z", "generation": 0, "reason": "built on nas1"}]
        quiet["provenance"]["runs"][0]["account"] = "Nas1"
        checks["hosts_pass"] = zeta_check(module, index, root, "hosts_pass", [quiet], hosts=hosts)
        loud = fresh("WN-P-001")
        loud["acceptance_items"][0]["check"]["completion_command"] = "ssh NAS1 cargo test -p zeta"
        checks["hosts_named"] = zeta_check(module, index, root, "hosts_named", [loud], hosts=hosts)
        checks["hosts_unreadable"] = zeta_check(module, index, root, "hosts_unreadable", [fresh("WN-P-001")],
                                                hosts=module.HostNames(root / "fleet/missing.json"))

        def timed(method: str, runs: int | None, text: str, bound: str | None = None,
                  version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-001")
            check = worknode["acceptance_items"][0]["check"]
            check["check_id"] = ZETA_SPEED
            check["speed"] = {"value": 1, "unit": "s", "source": {"ref": "ZE-001", "text": text}, "method": method,
                              "host_class": "quiet"}
            if bound is not None:
                check["speed"]["bound"] = bound
            if runs is not None:
                check["speed"]["runs"] = runs
            if version is not None:
                worknode["provenance"]["compiler_version"] = version
            return worknode

        checks["speed_pass"] = zeta_check(module, index, root, "speed_pass", [
            timed("p95_of_repeated_runs", 20, "Opening a store takes under 1 s.", version=ROUND3)])
        checks["speed_counted"] = zeta_check(module, index, root, "speed_counted", [
            timed("median_of_repeated_runs", None, "The median of 7 runs stays under 1 s.", version=ROUND3)])
        checks["speed_few"] = zeta_check(module, index, root, "speed_few", [
            timed("p99_of_repeated_runs", 50, "Opening a store takes under 1 s at p99.", version=ROUND3)])
        checks["speed_none"] = zeta_check(module, index, root, "speed_none", [
            timed("median_of_repeated_runs", None, "Opening a store takes under 1 s.", version=ROUND3)])
        for name, method, runs, text, bound in SPEED_VARIANTS:
            checks[name] = zeta_check(module, index, root, name, [timed(method, runs, text, bound)])
        checks["wake_pass"] = zeta_check(module, index, root, "wake_pass", [fresh("WN-P-004")])
        unwoken = fresh("WN-P-004")
        unwoken.pop("state_history", None)
        checks["wake_missing"] = zeta_check(module, index, root, "wake_missing", [unwoken])
        undeferred = fresh("WN-P-004")
        undeferred["state_history"] = [{"state": "blocked", "at": "2026-12-05T00:00:00Z", "generation": 0,
                                        "reason": "blocked at compile", "wake": [{"kind": "decision_record", "ref": "F-ZE-004"}]}]
        checks["wake_no_dac"] = zeta_check(module, index, root, "wake_no_dac", [undeferred])
        journey = {"journey_id": "J-zeta", "worknode_ids": ["WN-P-002"], "action": "Store then read a record.",
                   "result": "The read record equals the stored one.", "second_look": "Read it again from a new reader.",
                   "check": copy.deepcopy(fresh("WN-P-001")["acceptance_items"][0]["check"])}
        owner = fresh("WN-P-001")
        owner["journeys"] = [journey]
        checks["journey_pass"] = zeta_check(module, index, root, "journey_pass", [owner])
        selfish = fresh("WN-P-001")
        selfish["journeys"] = [dict(journey, worknode_ids=["WN-P-001", "WN-P-002"])]
        checks["journey_self"] = zeta_check(module, index, root, "journey_self", [selfish])

        def registering(worknode_id: str, line: str, file: str = ZETA_LIB) -> dict[str, Any]:
            worknode = fresh(worknode_id)
            worknode["registers_in"] = [{"file": file, "line": line}]
            return worknode

        checks["registers_ordered"] = zeta_check(module, index, root, "registers_ordered", [
            registering("WN-P-001", "pub mod store;"), registering("WN-P-002", "#[cfg(test)]\nmod reader_tests;")])
        checks["registers_skipped"] = zeta_check(module, index, root, "registers_skipped", [
            registering("WN-P-001", "pub mod store;"), registering("WN-P-003", "pub(crate) mod status;")],
            skip_registers_in=True)
        checks["registers_unordered"] = zeta_check(module, index, root, "registers_unordered", [
            registering("WN-P-001", "pub mod store;"), registering("WN-P-003", "pub(crate) mod status;")])
        checks["registers_form"] = zeta_check(module, index, root, "registers_form", [
            registering("WN-P-001", "pub use store::Store;")])
        checks["registers_written"] = zeta_check(module, index, root, "registers_written", [
            registering("WN-P-001", "pub mod store;", ZETA_WRITES["WN-P-001"])])

        def older(worknode: dict[str, Any]) -> dict[str, Any]:
            worknode["provenance"]["compiler_version"] = "0.3.0"
            return worknode

        checks["dispatch_pass"] = zeta_check(module, index, root, "dispatch_pass", [
            older(fresh("WN-P-005")), older(fresh("WN-P-006"))], for_dispatch=True)
        stuck = older(fresh("WN-P-004"))
        stuck.pop("state_history", None)
        unnamed = older(fresh("WN-P-005"))
        del unnamed["unit_parts"][0]["leftovers"]
        unnamed["unit_parts"][0]["left_acceptance_unit_ids"] = ["ZE-005-A003"]
        checks["dispatch_plain"] = zeta_check(module, index, root, "dispatch_plain", [copy.deepcopy(stuck),
                                                                                      copy.deepcopy(unnamed)])
        checks["dispatch_refused"] = zeta_check(module, index, root, "dispatch_refused", [stuck, unnamed],
                                                for_dispatch=True)
        round4_variants(module, index, root, fresh, older, graph, checks)
        found["checks"] = checks
        found["listing"] = cli_runs(module, [["check", "--list-checks"]])[0]
        found["usage"] = cli_runs(module, [["check"], ["check", "--schema", str(root / "worknode.schema.json")]])
        found["clock"] = clock_runs(module, root, found["a"]["WN-P-001"])
    return found


def decision(decision_id: str, gap_key: str, status: str = "decided") -> dict[str, Any]:
    return {"decision_id": decision_id, "gap_key": gap_key, "plan_unit_ids": ["ZE-001"], "question": "Which order?",
            "answer": "Arrival order.", "tier": "safest_reading", "evidence": [{"ref": ZETA_DOC, "text": "The store keeps records."}],
            "status": status, "decided_by": [{"model": "opus", "run_id": "run-1"}], "decided_at": "2026-12-05T00:00:00Z",
            "supersedes": None}


def rows_fixture(bare: bool) -> str:
    rows = [{"id": f"wide-{number}", "bytes": 1024, "sha256": "cd" * 32, "fnv1a64": "0" * 16, "max_seconds": 30}
            for number in (1, 2)]
    if bare:
        del rows[1]["max_seconds"]
    return json.dumps({"fixture_id": "zeta-rows", "cases": [], "generated_inputs": rows})


def cli_runs(module: ModuleType, calls: list[list[str]]) -> list[tuple[Any, list[str]]]:
    runs = []
    for argv in calls:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            try:
                code: Any = module.main(argv)
            except SystemExit as stop:
                code = stop.code
        runs.append((code, output.getvalue().splitlines()))
    return runs


def round4_variants(module: ModuleType, index: Any, root: Path, fresh: Any, older: Any, graph: Any,
                    checks: dict[str, tuple[list[str], list[str]]]) -> None:
    stores = root / "stores"
    stores.mkdir()
    (stores / "good.jsonl").write_text("".join(json.dumps(record) + "\n" for record in (
        decision("MD-ZE-000", ZETA_GAP_KEY, "superseded"), decision("MD-ZE-001", ZETA_GAP_KEY))), encoding="utf-8")
    (stores / "twice.jsonl").write_text("".join(json.dumps(record) + "\n" for record in (
        decision("MD-ZE-001", ZETA_GAP_KEY), decision("MD-ZE-002", ZETA_GAP_KEY))), encoding="utf-8")

    def settled(worknode_id: str, source_ref: str = "MD-ZE-001", decision_id: str = "MD-ZE-001") -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["decision_records"].append({"decision_id": "MD-ZE-001", "source": "managing_decision",
                                             "plan_unit_ids": ["ZE-001"], "overrides_text": False, "tier": "safest_reading",
                                             "evidence": [{"ref": ZETA_DOC, "text": "The store keeps records."}]})
        worknode["assumptions"].append({"key": "reading:store-order", "kind": "reading", "value": "Arrival order.",
                                        "source_ref": source_ref})
        worknode["findings"].append({"finding_id": "F-ZE-001-order", "kind": "contract_gap", "plan_unit_id": "ZE-001",
                                     "text": "The store order is unstated.", "disposition": "managing_decision",
                                     "decision_id": decision_id, "severity": "medium"})
        return worknode

    good, twice = stores / "good.jsonl", stores / "twice.jsonl"
    checks["gap_pass"] = zeta_check(module, index, root, "gap_pass", [settled("WN-P-004")], decision_store=good)
    checks["gap_reading"] = zeta_check(module, index, root, "gap_reading", [settled("WN-P-001", source_ref="ZE-001")],
                                       decision_store=good)
    checks["gap_unknown"] = zeta_check(module, index, root, "gap_unknown", [settled("WN-P-001", decision_id="MD-ZE-404")],
                                       decision_store=good)
    gapped = settled("WN-P-004")
    gapped["findings"].append({"finding_id": "F-ZE-004-open", "kind": "contract_gap", "plan_unit_id": "ZE-004",
                               "text": "The sweep interval is unstated.", "disposition": "open_gap", "severity": "medium"})
    checks["gap_blocked"] = zeta_check(module, index, root, "gap_blocked", [gapped], decision_store=good)
    checks["gap_keys"] = zeta_check(module, index, root, "gap_keys", [settled("WN-P-001")], decision_store=twice)

    def rowed(worknode: dict[str, Any], bare: bool) -> tuple[dict[str, Any], dict[str, str]]:
        content = rows_fixture(bare)
        worknode["acceptance_items"][0]["check"]["fixtures"] = [
            {"path": ZETA_ROWS, "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()}]
        return worknode, {ZETA_ROWS: content}

    for name, worknode, bare, dispatch in (("rows_pass", fresh("WN-P-001"), False, False),
                                           ("rows_older_plain", older(fresh("WN-P-001")), True, False),
                                           ("rows_bare", fresh("WN-P-001"), True, False),
                                           ("rows_older_dispatch", older(fresh("WN-P-001")), True, True)):
        made, extra = rowed(worknode, bare)
        checks[name] = zeta_check(module, index, root, name, [made], extra=extra, for_dispatch=dispatch)

    base = root / "base"
    for relative in ZETA_BASE:
        (base / relative).parent.mkdir(parents=True, exist_ok=True)
        (base / relative).write_text("", encoding="utf-8")

    def parented(writes: list[str], registers: list[tuple[str, str]]) -> dict[str, Any]:
        worknode = older(fresh("WN-P-005"))
        worknode["request"]["write_set_candidates"] = writes
        worknode["registers_in"] = [{"file": file, "line": line} for file, line in registers]
        return worknode

    checks["parents_pass"] = zeta_check(module, index, root, "parents_pass", [parented(PARENT_WRITES, PARENT_REGISTERS)],
                                        graph=graph, for_dispatch=True, base_root=base)
    checks["parents_refused"] = zeta_check(module, index, root, "parents_refused", [parented(
        ["crates/zeta/src/purge.rs", "crates/zeta/src/store/cache.rs", "crates/zeta/src/report/line.rs"],
        [("crates/zeta/src/store/mod.rs", "mod cache;")])], graph=graph, for_dispatch=True, base_root=base)
    checks["parents_unbased"] = zeta_check(module, index, root, "parents_unbased", [parented(
        PARENT_WRITES, PARENT_REGISTERS)], graph=graph, for_dispatch=True)
    both = [("crates/zeta/src/lib.rs", "pub mod purge;")]
    checks["both_plain"] = zeta_check(module, index, root, "both_plain", [parented(
        ["crates/zeta/src/purge.rs", ZETA_LIB], both)], graph=graph)
    checks["both_dispatch"] = zeta_check(module, index, root, "both_dispatch", [parented(
        ["crates/zeta/src/purge.rs", ZETA_LIB], both)], graph=graph, for_dispatch=True, base_root=base)

    stubbed = fresh("WN-P-001")
    stubbed["assumptions"].append(dict(CLOCK_STUB))
    checks["stub_plain"] = zeta_check(module, index, root, "stub_plain", [stubbed])
    held = older(fresh("WN-P-005"))
    held["assumptions"].append(dict(CLOCK_STUB))
    checks["stub_dispatch"] = zeta_check(module, index, root, "stub_dispatch", [held], graph=graph, for_dispatch=True)


def skip_recorded(found: dict[str, Any]) -> list[str]:
    states = (found["receipt_a"].get("skip_registers_in"), found["receipt_b"].get("skip_registers_in"))
    return [] if states == (False, True) else [f"compile receipts record skip_registers_in {states!r}, expected (False, True)"]


def listing_complete(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name in ROUND4_CHECKS:
        if not any(line.split()[:1] == ["0.7.0"] and name in line.split() for line in lines):
            problems.append(f"check --list-checks has no 0.7.0 line for {name}")
    for version, name in (("0.5.0", "managing-decision-id"), ("0.6.0", "leftover-target"), ("any", "envelope")):
        if not any(line.split()[:1] == [version] and name in line.split() for line in lines):
            problems.append(f"check --list-checks has no {version} line for {name}")
    if not lines or lines[-1].split(";")[0] != "compiler 0.7.0":
        problems.append(f"check --list-checks ends {lines[-1:]!r}, not with compiler 0.7.0")
    return problems


def usage_refused(found: dict[str, Any]) -> list[str]:
    return [f"check {argv} exits {code!r}, not 2" for argv, (code, _) in zip(("with no paths", "with --schema and no paths"),
                                                                              found["usage"]) if code != 2]


def clock_runs(module: ModuleType, root: Path, skeleton: dict[str, Any]) -> dict[str, tuple[int, list[str]]]:
    import contextlib
    import io
    runs: dict[str, tuple[int, list[str]]] = {}
    layouts = {
        "hit": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_TEST.replace("fn zeta_store_open_speed", "fn zeta_store_other"),
                "crates/zeta/src/store.rs": CLOCK_SOURCE},
        "clean": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_CLEAN, "crates/zeta/src/store.rs": "pub fn store() {}\n"},
        "speed": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_TEST.split("#[test]\nfn zeta_store_reads_back")[0]
                  + CLOCK_TEST.split("}\n\n", 1)[1]},
        "tokio": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_TOKIO},
    }
    for name, files in layouts.items():
        checkout = root / "checkouts" / name
        for relative, text in files.items():
            (checkout / relative).parent.mkdir(parents=True, exist_ok=True)
            (checkout / relative).write_text(text, encoding="utf-8")
        worknode = copy.deepcopy(skeleton)
        worknode["request"]["write_set_candidates"] = ["crates/zeta/tests/zeta", "crates/zeta/src/store.rs"]
        check = worknode["acceptance_items"][0]["check"]
        check.update(check_id=ZETA_SPEED, speed={"value": 1, "unit": "s", "source": {"ref": "ZE-001", "text": "under 1 s"},
                                                 "method": "max_of_repeated_runs", "runs": 20, "host_class": "quiet"})
        path = checkout / "WN-P-001.json"
        path.write_text(json.dumps(worknode), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = module.main(["clock-scan", str(path), "--checkout", str(checkout)])
        runs[name] = (code, output.getvalue().splitlines())
    return runs


def has(lines: list[str], text: str) -> bool:
    return text in lines


def lacks_any(lines: list[str], fragment: str) -> bool:
    return not any(fragment in line for line in lines)


def amendment_judge(case: dict[str, Any], found: dict[str, Any]) -> list[str]:
    checks = found["checks"]
    problems: list[str] = []
    for name, wanted in case.get("problems_have", []):
        if wanted not in checks[name][0]:
            problems.append(f"{name}: problems lack {wanted!r}; problems {checks[name][0]!r}")
    for name, wanted in case.get("notes_have", []):
        if wanted not in checks[name][1]:
            problems.append(f"{name}: notes lack {wanted!r}; notes {checks[name][1]!r}")
    for name, fragment in case.get("problems_lack", []):
        if not lacks_any(checks[name][0], fragment):
            problems.append(f"{name}: problems hold {fragment!r}: {[line for line in checks[name][0] if fragment in line]!r}")
    for name, fragment in case.get("problems_hold", []):
        if lacks_any(checks[name][0], fragment):
            problems.append(f"{name}: no problem holds {fragment!r}; problems {checks[name][0]!r}")
    for name, fragment in case.get("problems_lack_notes", []):
        if not lacks_any(checks[name][0] + checks[name][1], fragment):
            problems.append(f"{name}: problems or notes hold {fragment!r}")
    if "compiled" in case:
        problems += case["compiled"](found)
    if "clock" in case:
        name, code, lines = case["clock"]
        got_code, got_lines = found["clock"][name]
        if got_code != code or [line for line in got_lines if line.startswith("crates/")] != lines:
            problems.append(f"clock scan {name}: exit {got_code} with {got_lines!r}, expected exit {code} with {lines!r}")
    return problems


def regroup_pass(found: dict[str, Any]) -> list[str]:
    entries = found["regrouped"]["unit_parts"][0]["leftovers"]
    moved = [entry for entry in entries if entry["acceptance_unit_ids"] == ["ZE-002-A001"]]
    problems = []
    if [(entry["worknode_id"], entry["wake"]) for entry in moved] != [("WN-P-002", [{"kind": "dependency_landed",
                                                                                      "ref": "WN-P-002"}])]:
        problems.append(f"the leftover entry for ZE-002-A001 was not moved to WN-P-002: {moved!r}")
    if found["regrouped"].get("generation") != 1:
        problems.append(f"the landed file's generation is {found['regrouped'].get('generation')!r}, not 1")
    if [(update["acceptance_unit_ids"], update["from"], update["to"]) for update in found["receipt_a"]["leftover_updates"]] != [
            (["ZE-002-A001"], "WN-P-001", "WN-P-002")]:
        problems.append(f"receipt leftover_updates {found['receipt_a']['leftover_updates']!r}")
    return problems


def regroup_refused(found: dict[str, Any]) -> list[str]:
    problems = []
    kept = [entry for entry in found["regrouped"]["unit_parts"][0]["leftovers"] if entry["acceptance_unit_ids"] == ["ZE-099-A001"]]
    if [entry["worknode_id"] for entry in kept] != ["WN-P-001"]:
        problems.append(f"the entry for ZE-099-A001 changed: {kept!r}")
    if [(entry["acceptance_unit_id"], entry["names"]) for entry in found["receipt_a"]["leftover_unresolved"]] != [
            ("ZE-099-A001", "WN-P-001")]:
        problems.append(f"receipt leftover_unresolved {found['receipt_a']['leftover_unresolved']!r}")
    wanted = ("leftover ZE-099-A001 goes WN-P-010 -> WN-P-001, and WN-P-001 holds it neither in an item nor in a leftover "
              "entry of its own")
    if wanted not in found["regroup_targets"]:
        problems.append(f"leftover-target check gives {found['regroup_targets']!r}")
    return problems


def prerequisites_written(found: dict[str, Any]) -> list[str]:
    problems = []
    planned = found["a"]["WN-P-002"].get("prerequisites")
    landed = found["b"]["WN-P-002"].get("prerequisites")
    if planned != [{"worknode_id": "WN-P-001", "state": "planned", "provides": ZETA_INTERFACE}]:
        problems.append(f"planned prerequisites {planned!r}")
    if landed != [{"worknode_id": "WN-P-001", "state": "landed", "provides": [ZETA_WRITES["WN-P-001"]]}]:
        problems.append(f"landed prerequisites {landed!r}")
    if f"- WN-P-001 (planned; its interface: {ZETA_INTERFACE[0]})" not in found["context_a_002"]:
        problems.append("the drafter's packet does not show what WN-P-001 provides")
    if found["a"]["WN-P-001"].get("prerequisites") != []:
        problems.append(f"WN-P-001 prerequisites {found['a']['WN-P-001'].get('prerequisites')!r}, expected none")
    return problems


def design_written(found: dict[str, Any]) -> list[str]:
    with_map, without = found["a"]["WN-P-003"], found["b"]["WN-P-003"]
    problems = []
    if (with_map.get("creative_prefill"), with_map.get("design_source")) != ("gui", ZETA_SHOT):
        problems.append(f"with the catalogue: {with_map.get('creative_prefill')!r}, {with_map.get('design_source')!r}")
    if (without.get("creative_prefill"), "design_source" in without) != ("creative", False):
        problems.append(f"without the catalogue: {without.get('creative_prefill')!r}, {without.get('design_source')!r}")
    return problems


def wake_written(found: dict[str, Any]) -> list[str]:
    deferred = found["a"]["WN-P-004"]
    last = (deferred.get("state_history") or [{}])[-1]
    if deferred["status"] != "blocked" or last.get("state") != "blocked" or {"kind": "deferred_criteria",
                                                                            "ref": "dac-ZE-004"} not in last.get("wake", []):
        return [f"deferred skeleton status {deferred['status']!r}, last state {last!r}"]
    return []


def hosts_recorded(found: dict[str, Any]) -> list[str]:
    problems = []
    if found["receipt_b"].get("host_table") != "builtin":
        problems.append(f"receipt without a table: host_table {found['receipt_b'].get('host_table')!r}")
    table = found["receipt_a"].get("host_table")
    if not isinstance(table, str) or len(table) != 64:
        problems.append(f"receipt with a table: host_table {table!r}")
    return problems


TARGET_ABSENT = ("WN-P-005: leftover ZE-005-A003 goes WN-P-005 -> WN-P-006, and WN-P-006 is in neither the checked set nor "
                 "the WorkGraph")
TARGET_SELF = "WN-P-005: leftover entry for ZE-005-A003 names the WorkNode itself"
TARGET_NOT_HELD = ("WN-P-005: leftover ZE-005-A003 goes WN-P-005 -> WN-P-001, and WN-P-001 holds it neither in an item nor "
                   "in a leftover entry of its own")
TARGET_CYCLE = "WN-P-005: leftover ZE-005-A003 goes WN-P-005 -> WN-P-006 -> WN-P-005, a cycle that never reaches a check"
PREREQ_MISSING = ("WN-P-002: prerequisites [] differ from the WorkGraph's order and context.depends_outside_ids, which give "
                  "['WN-P-001']")
PREREQ_STALE = (f"WN-P-002: prerequisite WN-P-001 is recorded planned providing [], but its file gives planned providing "
                f"{ZETA_INTERFACE!r}")
WAKE_MISSING = "WN-P-004: is blocked, but its last state_history entry is not that blocked entry with its wake"
UNNAMED_P005 = "WN-P-005: never-drop trace: acceptance unit ZE-005-A003 is left over without naming a later WorkNode id"
AMENDMENT_CASES = [
    {"id": "leftover-target-in-the-set-or-workgraph-holding-the-id-passes",
     "source": "fix round 3, item 1: a leftover entry naming a WorkNode in the checked set or in the WorkGraph (the compile "
               "receipt) that holds the id in an item's check passes",
     "problems_lack": [("target_graph", "leftover ZE-005"), ("target_set", "leftover ZE-005")]},
    {"id": "leftover-target-absent-self-unheld-or-cyclic-is-refused",
     "source": "fix round 3, item 1: a leftover entry naming a WorkNode outside the set and the WorkGraph, the WorkNode "
               "itself, a WorkNode that does not hold the id, or a chain that cycles is refused",
     "problems_have": [("target_absent", TARGET_ABSENT), ("target_self", TARGET_SELF), ("target_not_held", TARGET_NOT_HELD),
                       ("target_cycle", TARGET_CYCLE)]},
    {"id": "regrouping-updates-leftover-entries-naming-a-regrouped-worknode",
     "source": "fix round 3, item 2: when a compile regroups a WorkNode, a leftover entry naming it is moved to the "
               "WorkNode that now carries the id, its wake follows, and a landed file's generation goes up by one",
     "compiled": regroup_pass},
    {"id": "regrouping-leaves-an-uncarried-id-named-and-reported",
     "source": "fix round 3, item 2: a leftover entry for an id no WorkNode of the compile carries is left as it is, "
               "listed as unresolved in the receipt, and refused by the leftover-target check",
     "compiled": regroup_refused},
    {"id": "prerequisites-are-written-shown-and-match-their-sources",
     "source": "fix round 3, item 3: the compiler writes prerequisites from depends_outside_ids and the WorkGraph's order, "
               "providing the planned interface or the landed paths, the packet shows them, and the free check passes",
     "compiled": prerequisites_written, "problems_lack": [("prereq_pass", "prerequisite")]},
    {"id": "prerequisites-that-differ-from-their-sources-are-refused",
     "source": "fix round 3, item 3: prerequisites missing a WorkGraph predecessor, or recording what a prerequisite "
               "provides differently from its file, are refused",
     "problems_have": [("prereq_missing", PREREQ_MISSING), ("prereq_stale", PREREQ_STALE)]},
    {"id": "features-present-on-a-checked-pilot-worknode-passes",
     "source": "fix round 3, item 4: a checked set P WorkNode with features passes",
     "problems_lack": [("features_pass", "features is missing")]},
    {"id": "features-missing-on-a-checked-pilot-worknode-is-refused",
     "source": "fix round 3, item 4: a checked set P WorkNode without features is refused",
     "problems_have": [("features_missing", "WN-P-001: features is missing on a checked set P WorkNode")]},
    {"id": "design-source-and-gui-only-from-a-catalogue-mapping",
     "source": "fix round 3, item 5: a screen the catalogue maps to a pinned shot gets design_source and the gui pre-fill, "
               "one without a mapping is creative, and a matching design_source passes the free check",
     "compiled": design_written, "problems_lack": [("design_pass", "design_source"), ("design_pass", "creative is gui")]},
    {"id": "gui-without-design-source-or-a-wrong-screen-is-refused",
     "source": "fix round 3, item 5: gui without design_source, and a design_source whose catalogue_screen differs from "
               "context.screen.pm7_screen, are refused",
     "problems_have": [("design_gui_bare", "WN-P-003: creative is gui without design_source; only a faithful copy of a pinned "
                                          "design is gui, so this WorkNode is creative"),
                       ("design_wrong_screen", "WN-P-003: design_source.catalogue_screen scr-other differs from "
                                              "context.screen.pm7_screen scr-zeta-status")]},
    {"id": "host-names-only-whole-words-outside-history-and-runs",
     "source": "fix round 3, item 6, and the lead's steer point 3: a word that only contains a host name, and host names in "
               "state_history or provenance.runs, pass; the receipt holds the table's sha256, or builtin without one",
     "problems_lack": [("hosts_pass", "names host")], "compiled": hosts_recorded},
    {"id": "a-host-name-or-an-unreadable-table-is-refused",
     "source": "fix round 3, item 6: a host name in any letter case in a field the drafter writes is refused, and a host "
               "table that cannot be read fails the check",
     "problems_have": [("hosts_named", "WN-P-001: names host NAS1 in acceptance_items/0/check/completion_command")],
     "compiled": lambda found: [] if any("host table" in line and "cannot be read" in line
                                         for line in found["checks"]["hosts_unreadable"][0]) else ["no unreadable-table problem"]},
    {"id": "speed-runs-meeting-the-minimum-or-counted-by-the-source-pass",
     "source": "fix round 3, item 7: a p95 speed check with 20 runs passes, and one whose quoted source gives the count "
               "needs no minimum",
     "problems_lack": [("speed_pass", "speed check"), ("speed_counted", "speed check")]},
    {"id": "speed-runs-under-the-minimum-or-missing-are-refused",
     "source": "fix round 3, item 7: a p99 speed check with 50 runs, and a median one with no runs and no count in its "
               "source, are refused",
     "problems_have": [("speed_few", f"WN-P-001: WN-P-001-I01 speed check {ZETA_SPEED} has 50 runs, under the 100 that "
                                    "p99_of_repeated_runs needs"),
                       ("speed_none", f"WN-P-001: WN-P-001-I01 speed check {ZETA_SPEED} has no runs, and its quoted source "
                                     "gives no count")]},
    {"id": "deferred-skeleton-is-written-blocked-with-its-deferred-criteria-wake",
     "source": "fix round 3, item 8: the compiler writes a deferred skeleton's blocked entry with a deferred_criteria wake "
               "naming its dac- id, and the free check passes it",
     "compiled": wake_written, "problems_lack": [("wake_pass", "is blocked")]},
    {"id": "blocked-without-its-wake-is-refused",
     "source": "fix round 3, item 8: a blocked WorkNode whose last state_history entry is not that blocked entry with its "
               "wake, or with no deferred_criteria wake for its dac- blocker, is refused",
     "problems_have": [("wake_missing", WAKE_MISSING),
                       ("wake_no_dac", "WN-P-004: is blocked on dac-ZE-004 with no deferred_criteria wake naming it")]},
    {"id": "journey-listing-other-worknodes-passes",
     "source": "fix round 3, item 9: a journey whose worknode_ids leave out its owner passes",
     "problems_lack": [("journey_pass", "lists its owner")]},
    {"id": "journey-listing-its-owner-is-refused",
     "source": "fix round 3, item 9: a journey that lists its owner in worknode_ids is refused",
     "problems_have": [("journey_self", "WN-P-001: journey J-zeta lists its owner WN-P-001 in worknode_ids")]},
    {"id": "registers-in-ordered-or-skipped-passes",
     "source": "fix round 3, item 10, and the lead's steer point 1: registration lines in the accepted forms in a file two "
               "ordered WorkNodes share pass, and with the landing-tool switch on an unordered share passes",
     "problems_lack": [("registers_ordered", "register"), ("registers_skipped", "register")]},
    {"id": "registers-in-unordered-wrong-form-or-in-the-write-set-is-refused",
     "source": "fix round 3, item 10, and the lead's steer point 1: two unordered WorkNodes registering in one file, a line "
               "in another form, and a file also in write_set_candidates are refused",
     "problems_have": [("registers_unordered", f"WN-P-001 and WN-P-003 write or register in ['{ZETA_LIB}'] with no order "
                                              "between them; registers_in counts as the write set until the landing tool "
                                              "writes registration lines"),
                       ("registers_form", f"WN-P-001: registers_in {ZETA_LIB}: 'pub use store::Store;' is not a registration "
                                          f"line {REGISTRATION_HINT}"),
                       ("registers_written", f"WN-P-001: registers_in {ZETA_WRITES['WN-P-001']} is also in "
                                             "write_set_candidates")]},
    {"id": "for-dispatch-passes-an-older-worknode-that-meets-the-rules",
     "source": "fix round 3, item 11: check --for-dispatch passes an older WorkNode whose trace, leftover targets and wake "
               "hold",
     "problems_lack": [("dispatch_pass", "leftover"), ("dispatch_pass", "never-drop"), ("dispatch_pass", "is blocked")]},
    {"id": "for-dispatch-refuses-what-an-older-worknode-only-notes",
     "source": "fix round 3, item 11: on an older WorkNode the trace and wake failures are notes in a plain check and "
               "problems under --for-dispatch",
     "notes_have": [("dispatch_plain", WAKE_MISSING), ("dispatch_plain", UNNAMED_P005)],
     "problems_have": [("dispatch_refused", WAKE_MISSING), ("dispatch_refused", UNNAMED_P005)]},
    {"id": "clock-scan-reports-a-real-clock-call",
     "source": "fix round 3, lead's steer point 2: clock-scan reports Instant::now, SystemTime::now and thread::sleep in "
               "test files under tests/, in #[cfg(test)] modules and in a test no speed check names, skipping comments, "
               "strings and code outside test modules, and exits 2",
     "clock": ("hit", 2, CLOCK_HITS)},
    {"id": "clock-scan-passes-a-clean-file",
     "source": "fix round 3, lead's steer point 2: clock-scan exits 0 on test code with no real-clock call",
     "clock": ("clean", 0, [])},
    {"id": "clock-scan-passes-calls-inside-the-speed-check-test",
     "source": "fix round 3, lead's steer point 2: Instant::now and SystemTime::now inside the test function named by a "
               "speed check's id are not reported",
     "clock": ("speed", 0, [])},
    {"id": "clock-scan-passes-tokio-time",
     "source": "fix round 3, lead's steer point 2: tokio::time calls, by path, by a use of tokio::time or of its Instant, "
               "are not reported",
     "clock": ("tokio", 0, [])},
]

SPEED_OWNER = f"WN-P-001: WN-P-001-I01 speed check {ZETA_SPEED}"
ROWS_BARE = f"WN-P-001: fixture {ZETA_ROWS}: 1 of 2 generated_inputs rows carry no max_seconds (wide-2)"
BOTH_LISTS = f"WN-P-005: registers_in {ZETA_LIB} is also in write_set_candidates"
ROUND4_CASES = [
    {"id": "gap-checks-settled-reading-and-finding-pass",
     "source": "fix round 4, item 1: a blocked WorkNode handed to the gate whose reading names a listed managing decision "
               "and whose managing_decision finding names a record in the store, with no gap disposition, against a store "
               "whose decided gap keys are unique (a superseded record may share one), passes",
     "problems_lack": [("gap_pass", "managing decision"), ("gap_pass", "handed to the gate"), ("gap_pass", "gap_key")]},
    {"id": "gap-checks-unsettled-reading-unknown-decision-open-gap-and-shared-key-are-refused",
     "source": "fix round 4, item 1: a reading naming a unit id, a managing_decision finding whose decision_id is in no "
               "store and no list, an open_gap on a blocked WorkNode handed to the gate, and two decided records with one "
               "gap key are refused",
     "problems_have": [("gap_reading", "WN-P-001: assumption reading:store-order names no managing decision listed in "
                                       "decision_records in its source_ref ('ZE-001')"),
                       ("gap_blocked", "WN-P-004: finding F-ZE-004-open is open_gap on a blocked WorkNode handed to the "
                                       "gate; gaps are settled before the gate, whatever its status")],
     "problems_hold": [("gap_unknown", "WN-P-001: finding F-ZE-001-order names managing decision MD-ZE-404, which is not "
                                       "in the store "),
                       ("gap_unknown", "WN-P-001: finding F-ZE-001-order names managing decision MD-ZE-404, which "
                                       "decision_records does not list with source managing_decision"),
                       ("gap_keys", f"gap_key '{ZETA_GAP_KEY}' is held by 2 decided records (MD-ZE-001, MD-ZE-002); gap "
                                    "keys are unique among decided records")]},
    {"id": "row-limits-on-every-row-pass-and-an-older-bare-row-is-a-note",
     "source": "fix round 4, item 2: a fixture whose generated_inputs rows all carry max_seconds passes, and a bare row "
               "on an older WorkNode is a note in a plain check",
     "problems_lack": [("rows_pass", "max_seconds"), ("rows_older_plain", "max_seconds")],
     "notes_have": [("rows_older_plain", ROWS_BARE)]},
    {"id": "row-without-max-seconds-is-refused-from-0-7-0-and-at-dispatch",
     "source": "fix round 4, item 2: a generated_inputs row without max_seconds is refused from 0.7.0, and under "
               "--for-dispatch whatever version compiled the WorkNode",
     "problems_have": [("rows_bare", ROWS_BARE), ("rows_older_dispatch", ROWS_BARE)]},
    {"id": "parent-modules-named-in-the-base-style-pass-and-the-receipt-records-the-switch",
     "source": "fix round 4, item 3: under --for-dispatch with --base-root, new files whose parents (lib.rs, a <dir>.rs "
               "and a <dir>/mod.rs the base uses, a new folder's own mod.rs in the write set, a test program's main.rs) "
               "sit in registers_in or the write set pass, a test root needs none, and each compile receipt records "
               "--skip-registers-in",
     "problems_lack": [("parents_pass", "not in the base"), ("parents_pass", "base-root"),
                       ("parents_pass", "write_set_candidates")], "compiled": skip_recorded},
    {"id": "parent-modules-missing-wrong-style-new-folder-or-no-base-are-refused",
     "source": "fix round 4, item 3: a new file whose parent is in neither list, one that names <dir>/mod.rs where the "
               "base uses <dir>.rs, a file in a new folder without its module file in the write set, and --for-dispatch "
               "without --base-root are refused",
     "problems_have": [("parents_refused", "WN-P-005: crates/zeta/src/purge.rs is not in the base, and its parent module "
                                           "crates/zeta/src/lib.rs is in neither registers_in nor the write set"),
                       ("parents_refused", "WN-P-005: crates/zeta/src/store/cache.rs is not in the base, and its parent "
                                           "module crates/zeta/src/store.rs is in neither registers_in nor the write set"),
                       ("parents_refused", "WN-P-005: crates/zeta/src/report/line.rs is not in the base, and its folder "
                                           "crates/zeta/src/report is new, so its module file (crates/zeta/src/report/mod.rs "
                                           "or crates/zeta/src/report.rs) must be in the write set"),
                       ("parents_unbased", "WN-P-005: --for-dispatch has no --base-root, so the parent-module check of the "
                                           ".rs files in their write sets could not run")]},
    {"id": "registers-in-also-in-the-write-set-is-a-note-on-an-older-worknode-in-a-plain-check",
     "source": "lead's round 4 steer point 2: without --for-dispatch, an older WorkNode with a registers_in file also in "
               "write_set_candidates keeps it as a note",
     "notes_have": [("both_plain", BOTH_LISTS)], "problems_lack": [("both_plain", "also in write_set_candidates")]},
    {"id": "registers-in-also-in-the-write-set-is-refused-at-dispatch-whatever-the-version",
     "source": "lead's round 4 steer point 2: under --for-dispatch, a registers_in file also in write_set_candidates is "
               "refused whatever version compiled the WorkNode",
     "problems_have": [("both_dispatch", BOTH_LISTS)]},
    {"id": "speed-bound-present-with-a-matching-statistic-passes",
     "source": "fix round 4, item 4: an at_least check with min_of_repeated_runs (the method pattern accepts min) and an "
               "at_most check with p95 pass",
     "problems_lack": [("bound_min", "speed check"), ("bound_p95", "speed check")]},
    {"id": "speed-bound-missing-or-at-least-with-max-or-a-high-percentile-is-refused",
     "source": "fix round 4, item 4: a speed check with no bound, and an at_least check with max or p95, are refused",
     "problems_have": [("bound_none", f"{SPEED_OWNER} has no bound (at_most or at_least)"),
                       ("bound_max", f"{SPEED_OWNER} is at_least with max_of_repeated_runs, its best run; an at-least "
                                     "budget takes min, or a pN with N at most 50, mirrored (p05 for 95% of runs)"),
                       ("bound_p95_least", f"{SPEED_OWNER} is at_least with p95_of_repeated_runs; an at-least percentile "
                                           "is mirrored, N at most 50 (p05 for 95% of runs)")]},
    {"id": "speed-runs-at-the-floor-or-given-by-the-source-pass",
     "source": "fix round 4, item 5: p50 with 5 runs (the floor of 5 over 100 / (100 - N)), and a median with 3 runs whose "
               "source.text gives 3, pass",
     "problems_lack": [("runs_p50", "speed check"), ("runs_given", "speed check")]},
    {"id": "speed-runs-missing-under-the-floor-or-not-in-the-source-are-refused",
     "source": "fix round 4, item 5: runs missing though the source gives a count, p50 with 4 runs, and a median with 3 "
               "runs whose source gives 30 and 1.3 but not 3, are refused",
     "problems_have": [("runs_missing", f"{SPEED_OWNER} has no runs"),
                       ("runs_p50_low", f"{SPEED_OWNER} has 4 runs, under the 5 that p50_of_repeated_runs needs, and its "
                                        "quoted source does not give 4"),
                       ("runs_other_number", f"{SPEED_OWNER} has 3 runs, under the 5 that median_of_repeated_runs needs, "
                                             "and its quoted source does not give 3")]},
    {"id": "speed-runs-at-the-mirrored-floor-pass",
     "source": "lead's round 4 steer point 1: an at_least p05 check with 20 runs and an at_least p01 check with 100 runs "
               "meet the floor of their mirrors p95 and p99",
     "problems_lack": [("mirror_p05", "speed check"), ("mirror_p01", "speed check")]},
    {"id": "speed-runs-under-the-mirrored-floor-are-refused",
     "source": "lead's round 4 steer point 1: an at_least p05 check with 5 runs and an at_least p01 check with 50 runs "
               "are under the floor of their mirrors",
     "problems_have": [("mirror_p05_low", f"{SPEED_OWNER} has 5 runs, under the 20 that p05_of_repeated_runs needs, and "
                                          "its quoted source does not give 5"),
                       ("mirror_p01_low", f"{SPEED_OWNER} has 50 runs, under the 100 that p01_of_repeated_runs needs, and "
                                          "its quoted source does not give 50")]},
    {"id": "clock-seam-stub-passes-outside-dispatch-and-dispatch-passes-without-it",
     "source": "fix round 4, item 6: a stub:clock-seam assumption passes a plain check, and --for-dispatch passes a "
               "WorkNode without one",
     "problems_lack": [("stub_plain", "stub:clock-seam"), ("dispatch_pass", "stub:clock-seam")]},
    {"id": "clock-seam-stub-is-refused-at-dispatch-whatever-the-version",
     "source": "fix round 4, item 6: --for-dispatch refuses an older WorkNode that still holds a stub:clock-seam assumption",
     "problems_have": [("stub_dispatch", "WN-P-005: holds a stub:clock-seam assumption; the seam's uses entry replaces it "
                                         "before dispatch")]},
    {"id": "list-checks-prints-every-check-with-its-cut-off",
     "source": "fix round 4, item 7: check --list-checks exits 0 and prints the 0.7.0 checks, the 0.5.0 and 0.6.0 ones and "
               "the ones at any version, each with its cut-off, ending with the compiler version",
     "compiled": listing_complete},
    {"id": "check-without-list-checks-still-needs-paths-and-a-schema",
     "source": "fix round 4, item 7: with --list-checks optional, check with no paths, or with --schema and no paths, is "
               "still refused with a usage error (exit 2)",
     "compiled": usage_refused},
]


def load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("pm_worknode_compile_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def handled(module: ModuleType, markdown: str) -> list[tuple[str, str | None, list[str], str, list[dict[str, Any]]]]:
    marks = getattr(module, "retirement_lines", lambda passage: [])
    with tempfile.TemporaryDirectory(prefix="wn-supersession-") as folder:
        root = Path(folder)
        (root / "Plans").mkdir()
        (root / DOCUMENT).write_text(markdown, encoding="utf-8")
        rules = module.OwnerRules(PlanStub(root))
        found = rules.segment(DOCUMENT)
        raw = [" ".join(passage["text"].split()) for passage in found]
        rules.mark_stale(found)
        compiled = module.OwnerRules(PlanStub(root))
        shown = {passage["start"] for passage in compiled.passages(DOCUMENT)}
        findings = getattr(compiled, "retirement_findings", lambda doc: [])(DOCUMENT)
    results = []
    for text, passage in zip(raw, found):
        ref = f"{DOCUMENT}:L{passage['start']}" + (f"-L{passage['end']}" if passage["end"] > passage["start"] else "")
        results.append((text, None if passage.get("stale") else " ".join(passage["text"].split()),
                        marks(passage) if passage["start"] in shown else [], ref,
                        [finding for finding in findings if (finding.get("passage") or finding.get("note")) == ref]))
    return results


def words(text: str | None) -> collections.Counter[str]:
    return collections.Counter(word.strip(EDGE_PUNCTUATION) for word in (text or "").split()
                               if word.strip(EDGE_PUNCTUATION))


def expected_findings(case: dict[str, Any], ref: str, notes: dict[str, str]) -> list[str]:
    unshown = [f"Unresolved retirement note: {note} marks {ref} as retired, but no brief can show that passage, so the "
               f"retirement reaches no builder: {notes.get(note)}" for note in case.get("unshown_by", [])]
    unmatched = []
    for note in case.get("unmatched_by", []):
        direction = "below" if " below " in f" {notes.get(note)} " else "above"
        unmatched.append(f"Unresolved retirement note: {note} retires something {direction} it, but "
                         + (f"no passage {direction} it shares its section" if note == ref else
                            f"the nearest passage {ref} shares no term with it")
                         + f", so nothing is marked: {notes.get(note)}")
    return unshown + unmatched


def judge(case: dict[str, Any], results: list[tuple[str, str | None, list[str], str, list[dict[str, Any]]]]) -> list[str]:
    matches = [(raw, kept, marks, ref, found) for raw, kept, marks, ref, found in results if raw.startswith(case["passage"])]
    if len(matches) != 1:
        return [f"{len(matches)} passages start with {case['passage']!r}"]
    raw, kept, marks, ref, found = matches[0]
    notes = {where: text for text, _, _, where, _ in results}
    expected_marks = [f"This passage is retired in part by {note}: {notes.get(note)}" for note in case.get("retired_by", [])] + [
        f"This passage is retired by {note}: {notes.get(note)}" for note in case.get("retired_whole_by", [])]
    expected_texts = expected_findings(case, ref, notes)
    problems = []
    if kept != case["kept"]:
        problems.append(f"kept {kept!r}, expected {case['kept']!r}")
    if marks != expected_marks:
        problems.append(f"marked {marks!r}, expected {expected_marks!r}")
    if [finding.get("text") for finding in found] != expected_texts:
        problems.append(f"compile findings {[finding.get('text') for finding in found]!r}, expected {expected_texts!r}")
    problems.extend(f"cut text is not in the passage: {fragment!r}" for fragment in case["cut"] if fragment not in raw)
    expected_cut = sum((words(fragment) for fragment in case["cut"]), collections.Counter())
    expected_added = sum((words(fragment) for fragment in case.get("added", [])), collections.Counter())
    cut = words(raw) - words(kept)
    added = words(kept) - words(raw)
    if cut != expected_cut:
        problems.append(f"cut words {sorted(cut.elements())}, expected {sorted(expected_cut.elements())}")
    if added != expected_added:
        problems.append(f"added words {sorted(added.elements())}, expected {sorted(expected_added.elements())}")
    return problems


def run(compiler: Path) -> dict[str, Any]:
    module = load(compiler)
    results = {name: handled(module, markdown) for name, markdown in FIXTURES.items()}
    verdicts = []
    for case in CASES:
        problems = judge(case, results[case["fixture"]])
        verdicts.append({"id": case["id"], "source": case["source"], "status": "fail" if problems else "pass",
                         "problems": problems})
    compiled = binding_compile(module, sorted({binding_settings(case) for case in BINDING_CASES} | {
        settings for case in RULING_CASES for settings in case["settings"]}))
    for case in BINDING_CASES:
        problems = binding_judge(case, compiled[binding_settings(case)])
        verdicts.append({"id": case["id"], "source": case["source"], "status": "fail" if problems else "pass",
                         "problems": problems})
    for case in RULING_CASES:
        try:
            problems = ruling_judge(case, compiled)
        except (KeyError, TypeError, AttributeError, StopIteration) as error:
            problems = [f"compiler lacks what this case needs: {type(error).__name__} {error}"]
        verdicts.append({"id": case["id"], "source": case["source"], "status": "fail" if problems else "pass",
                         "problems": problems})
    try:
        found = zeta_fixture(module)
    except (KeyError, TypeError, AttributeError, StopIteration, IndexError, ValueError) as error:
        found = {"error": f"{type(error).__name__} {error}"}
    for case in AMENDMENT_CASES + ROUND4_CASES:
        try:
            problems = amendment_judge(case, found)
        except (KeyError, TypeError, AttributeError, StopIteration, IndexError) as error:
            problems = [f"compiler lacks what this case needs: {type(error).__name__} {error}; {found.get('error', '')}"]
        verdicts.append({"id": case["id"], "source": case["source"], "status": "fail" if problems else "pass",
                         "problems": problems})
    failed = [verdict["id"] for verdict in verdicts if verdict["status"] == "fail"]
    return {"status": "fail" if failed else "pass", "compiler": str(compiler), "cases": len(verdicts),
            "passed": len(verdicts) - len(failed), "failed": failed, "verdicts": verdicts}


def main() -> int:
    parser = argparse.ArgumentParser(description=DESCRIPTION, allow_abbrev=False)
    parser.add_argument("--compiler", type=Path, default=COMPILER,
                        help="compiler script to test (default: scripts/pm-worknode-compile.py of this checkout)")
    result = run(parser.parse_args().compiler)
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
