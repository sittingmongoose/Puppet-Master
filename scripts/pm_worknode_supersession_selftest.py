#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import contextlib
import copy
import difflib
import hashlib
import importlib.util
import io
import inspect
import json
import os
import re
import shutil
import subprocess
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
    "dispatch, and check --list-checks), that the 0.8.0 rules hold (check --for-gate, the dispatch additions and its "
    "receipt, registers_in out of the disjoint check, registers-in-base, the parent rule with target roots, shared test "
    "files and prerequisites, setup, recompile, the builder's brief, the t3_refs check, backport-check, the at-most speed "
    "refusals, unique assumption keys, the mod.rs refusal, setup's same bytes on every run, amend-6's t3_refs pre-fill, "
    "landing-live base files, --for-gate's base, the test program root and entries tied to files, and the runs column "
    "of --list-checks), and print the "
    "verdicts as JSON. Exit 0 when every case passes, 1 otherwise.")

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
        "\n"
        "## Checksum rules\n"
        "\n"
        "A stored beta record must keep its record_id, written_at and checksum unchanged once it is written.\n"
        "\n"
        "## Quota rules\n"
        "\n"
        "A beta account must stay under its storage quota.\n"
        "\n"
        "## Region rules\n"
        "\n"
        "Beta data must stay in the account's home region.\n"
        "\n"
        "## Audit rules\n"
        "\n"
        "Every beta deletion must be audited.\n"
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
    "Plans/Kappa.md": (
        "# Kappa\n"
        "\n"
        "## Lease events\n"
        "\n"
        '<a id="kappa-lease-granted"></a>\n'
        "### Lease granted\n"
        "\n"
        "A granted lease commits the holder, generation and epoch.\n"
        "\n"
        '<a id="kappa-lease-renewed"></a>\n'
        "### Lease renewed\n"
        "\n"
        "A renewed lease keeps the holder and bumps the generation.\n"
        "\n"
        '<a id="kappa-lease-lost"></a>\n'
        "\n"
        '<a id="kappa-lease-lost-alias"></a>\n'
        "### Lease lost\n"
        "\n"
        "A lost lease fences the old holder.\n"
        "\n"
        "## PlanUnits\n"
        "\n"
        "### KA-001 - Kappa lease keeper\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: KA-001\n"
        "```\n"
        "\n"
        "Amended 2026-12-02: a lease keeper also records the lease epoch.\n"
        "\n"
        '<a id="kappa-lease-reader"></a>\n'
        "### KA-002 - Kappa lease reader\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: KA-002\n"
        "```\n"
    ),
    "Plans/Lambda.md": (
        "# Lambda\n"
        "\n"
        '<a id="lambda-writers-only-renew-held-leases"></a>\n'
        "- A lambda writer renews a lease it holds and must refuse one it does not.\n"
        "\n"
        '<a id="lambda-epoch-precedence"></a>\n'
        "A lambda epoch never goes backwards.\n"
        "\n"
        '<a id="lambda-default-lease-term-required"></a>\n'
        "\n"
        "A lambda lease term is set by the writer.\n"
        "\n"
        '<a id="lambda-lease-rules-must-hold"></a>\n'
        "## Lambda lease rules\n"
        "\n"
        "A lambda writer must hold the lease before it writes.\n"
        "\n"
        "## PlanUnits\n"
        "\n"
        "### LA-001 - Lambda lease writer\n"
        "\n"
        "```yaml\n"
        "plan_unit_id: LA-001\n"
        "```\n"
    ),
}
KAPPA_RENEWED = ('#### Kappa.md > Kappa > Lease events > Lease renewed [Plans/Kappa.md:L11-L14] (no owning unit)\n\n'
                 'Named by KA-001 as "Kappa.md#kappa-lease-renewed".\n### Lease renewed\n\n'
                 'A renewed lease keeps the holder and bumps the generation.')
KAPPA_LOST = ('#### Kappa.md > Kappa > Lease events > Lease lost [Plans/Kappa.md:L18-L21] (no owning unit)\n\n'
              'Named by KA-001 as "#kappa-lease-lost-alias".\n### Lease lost\n\nA lost lease fences the old holder.')
KAPPA_PROSE = "Text of KA-001 after its YAML block:\nAmended 2026-12-02: a lease keeper also records the lease epoch."
LAMBDA_ITEM = ('<a id="lambda-writers-only-renew-held-leases"></a>\n'
               "- A lambda writer renews a lease it holds and must refuse one it does not. [L3]")
LAMBDA_PARAGRAPH = '<a id="lambda-epoch-precedence"></a>\nA lambda epoch never goes backwards. [L6]'
SPAN_MAP ="Plans/.plan_migration/selftest/span_map.jsonl"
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
    "KA-001": ("Plans/Kappa.md", "Kappa lease keeper",
               "The Kappa lease keeper renews a lease as Kappa.md#kappa-lease-renewed sets out and fences it as "
               "`#kappa-lease-lost-alias` requires.",
               ["A lease keeper renews only a lease it holds."]),
    "KA-002": ("Plans/Kappa.md", "Kappa lease reader", "The Kappa lease reader reads the current lease holder.",
               ["The lease reader returns the current holder."]),
    "LA-001": ("Plans/Lambda.md", "Lambda lease writer", "The Lambda lease writer writes a lease only while it holds it.",
               ["A lease writer refuses a lease it does not hold."]),
}
UNIT_EXTRAS = {"EPS-001": {"source_lineage": [f"{SPAN_MAP}:Epsilon-S0002"]}, "EPS-002": {"gui_related": True}}
LINEAGE_CUT = ("Lineage cut: EPS-001 lost text that this packet leaves out as lineage or retired: Plans/Epsilon.md:L3-L6 "
               "(7. Upload rules: its source lineage); Plans/Epsilon.md:L23-L27 (a lineage block in its own section). "
               "Does anything in these lines still bind?")
LINEAGE_AMENDMENT = "Text of EPS-001 after its YAML block:\nAmended 2026-12-01: every file sent also records its upload_digest."
RETIREMENT_NOTE = ("Unresolved retirement note: Plans/Epsilon.md:L11 retires something below it, but no passage below it "
                   "shares its section, so nothing is marked: The routing below is retired.")
TRACE_UNNAMED = "WN-T-001: never-drop trace: acceptance unit EPS-003-A002 is left over without naming a later WorkNode id"
TRACE_MISSING = "WN-T-001: acceptance unit EPS-003-A003 has no item or journey"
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
BINDING_DISPLACED = ("Context budget, for information only: 1 owner-rule passage picked by shared terms and left out by the "
                     "250-character plan-wide rules budget, shared fairly across the source owners: Plans/Beta.md:L49.")
BINDING_CHECKSUM_RULE = "A stored beta record must keep its record_id"
BRIEF_STOP = "## Open points the plan does not settle (stop and report; never guess)"
BRIEF_MANAGING = "## Open gaps for the managing AI (settled before the gate; not an instruction to the builder)"
BRIEF_NOT_HERE = "## Not built here (other WorkNodes build it; do not start it)"
BINDING_CASES = [
    {
        "id": "binding-direct-unit-id-includes-whole-owner-unit",
        "source": "context follow-up 2026-12-06: a unit id named in the text brings the owner unit's exact text and every "
                  "acceptance criterion, never a heading, even past the cross-plan context budget",
        "unit": "AL-001", "budget": 40000, "context_budget": 200,
        "context_has": ["### BE-001 (Beta.md, requirement, criteria real) [buildable: no WorkNode yet]\n"
                        "BE-001 - Beta store contract\n\n"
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
        "source": "fix round 1, ruling 1, and round 6, M1: an owner rule picked by shared terms and left out by the plan-wide "
                  "rules budget is listed by line under Not built here, is no gap, and never tells the builder to stop",
        "unit": "AL-002+BE-001", "budget": 250,
        "context_has": [BINDING_RETRY_TEXT, BINDING_LEDGER_RULE],
        "context_lacks": [BINDING_CHECKSUM_RULE],
        "gap": None, "note": [BINDING_DISPLACED],
        "brief_has": [f"{BRIEF_NOT_HERE}\n- AL-002: {BINDING_DISPLACED}"],
        "brief_lacks": [BRIEF_STOP, BRIEF_MANAGING],
    },
    {
        "id": "binding-named-passage-over-budget-is-carried-whole",
        "source": "round 6, M1 (refused before): a named passage larger than the whole owner-rules budget is binding text, "
                  "carried whole, with no gap and no budget cut",
        "unit": "AL-002", "budget": 100,
        "context_has": [BINDING_RETRY_TEXT],
        "gap": None,
        "brief_lacks": [BRIEF_STOP],
    },
    {
        "id": "binding-named-passage-never-spends-the-rules-budget",
        "source": "round 6, M1: plan-wide rules get their own budget, so a named passage displaces no rule that fits it",
        "unit": "AL-002", "budget": 300,
        "context_has": [BINDING_RETRY_TEXT, BINDING_LEDGER_RULE],
        "gap": None, "note": None,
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
    {
        "id": "binding-anchor-line-before-a-heading-names-that-heading",
        "source": "anchor fix 1 (2026-12-07): an anchor line with only blank or anchor lines before the next heading "
                  "names that heading's section, and the section before it ends above the anchor line, for named "
                  "passages and for the lines a unit owns",
        "unit": "KA-001", "budget": 40000,
        "context_has": [KAPPA_RENEWED, KAPPA_LOST, KAPPA_PROSE],
        "context_lacks": ["A granted lease commits", '<a id="kappa-lease-reader"></a>'],
    },
    {
        "id": "binding-bare-anchor-line-forms-no-owner-rule-passage",
        "source": "anchor fix 2 (2026-12-07): an anchor line never forms an owner-rule passage of its own, so an id "
                  "holding rule words is never picked alone; an anchor leading a heading goes with that heading's "
                  "section, one followed by a blank line leads no passage, and one directly above a list item or a "
                  "paragraph stays with the text it leads",
        "unit": "LA-001", "budget": 40000,
        "context_has": [LAMBDA_ITEM, LAMBDA_PARAGRAPH],
        "context_lacks": ["</a> [L", "lambda-default-lease-term-required", "A lambda lease term is set",
                          "lambda-lease-rules-must-hold"],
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
                     "parts": [{"part_id": "alpha", "kind": kind, "one_group": True, "select": {"units": unit_id.split("+")},
                                "write_folder": "src/alpha.rs"}]}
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


FILLED_CHECK_ID = "filled_for_the_never_drop_self_test"


def filled(module: ModuleType, value: Any) -> Any:
    if isinstance(value, str):
        return value.replace(module.FILL, "Filled for the never-drop self-test.")
    if isinstance(value, dict):
        return {key: FILLED_CHECK_ID if key == "check_id" and item == module.FILL else filled(module, item)
                for key, item in value.items()}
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
    named["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["EPS-003-A002"], "share_ids": ["EPS-003-A002#1"],
                                            "what": "the stalled report state", "worknode_id": "WN-T-002",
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
    explained["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["EPS-003-A002"], "share_ids": ["EPS-003-A002#1"],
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
        {"worknode_id": "WN-T-002", "traced_acceptance_unit_ids": ["EPS-003-A002"], "traced_share_ids": ["EPS-003-A002#1"],
         "leftovers": []}]}), encoding="utf-8")
    extra = {"graph": module.WorkGraph([later])} if hasattr(module, "WorkGraph") else {}
    trace["provenance"]["compiler_version"] = "0.9.0"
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
               "screenshots": [], "theme": "Basic Dark", "look": "basic-dark", "window": "1280x720", "test_data": "fixed"}
ZETA_SHOT = {"catalogue_screen": "scr-zeta-status", "path": "shots/scr-zeta-status__basic-dark__1280x720.png", "sha256": "ab" * 32}
ZETA_INTERFACE = ["pub fn store(record: Record) -> RecordId"]
ZETA_WRITES = {"WN-P-001": "crates/zeta/src/store.rs", "WN-P-002": "crates/zeta/src/reader.rs",
               "WN-P-003": "crates/zeta/src/status.rs", "WN-P-004": "crates/zeta/src/sweep.rs",
               "WN-P-005": "crates/zeta/src/purge.rs", "WN-P-006": "crates/zeta/src/purge_report.rs"}
ZETA_LIB = "crates/zeta/src/lib.rs"
ZETA_SPEED = "zeta_store_open_speed"
REGISTRATION_HINT = "(mod x;, pub mod x; or pub(crate) mod x;, optionally after one #[cfg(test)] line)"
ROUND3 = "0.6.0"
ROUND4 = "0.7.0"
MANAGING_RECORD = {"type": "object", "required": ["decision_id", "gap_key", "status"],
                   "properties": {"status": {"enum": ["decided", "superseded"]}}}
ZETA_GAP_KEY = "ZE-001|contract_gap|store order"
ZETA_ROWS = "fixtures/zeta_rows.json"
ZETA_BASE = ["crates/zeta/Cargo.toml", "crates/zeta/src/lib.rs", "crates/zeta/src/store.rs", "crates/zeta/src/sweep.rs",
             "crates/zeta/tests/zeta/main.rs"]
PARENT_WRITES = ["crates/zeta/src/purge.rs", "crates/zeta/src/store/cache.rs", "crates/zeta/src/sweep/timer.rs",
                 "crates/zeta/src/report/line.rs", "crates/zeta/tests/zeta/purge_checks.rs", "crates/zeta/tests/purge.rs"]
PARENT_REGISTERS = [(ZETA_LIB, "pub mod purge;"), ("crates/zeta/src/report.rs", "mod line;"),
                    ("crates/zeta/src/store.rs", "mod cache;"),
                    ("crates/zeta/src/sweep.rs", "mod timer;"), ("crates/zeta/tests/zeta/main.rs",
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
T3_TAGS = {"rule": "made up for the self-test", "source": {"screenedContractOnly": ["ZE-004"]}, "states": {}, "areas": {},
           "parts": {}, "units": {
               "ZE-001": {"areas": ["agent-runtime"], "judged": True, "reason": "made up", "state": "gated"},
               "ZE-002": {"areas": ["agent-runtime", "storage"], "judged": True, "reason": "made up",
                          "state": "contract-candidate"},
               "ZE-004": {"areas": ["sweep"], "judged": True, "reason": "made up", "state": "contract-only"}}}
SEAM = "zeta_clock::Clock"
SEAM_USE = {"name": "Clock", "from": "zeta_clock", "why": "time through the clock seam"}
FLEET = "pm-fleet build"
SHARED_WRITE = "crates/zeta/src/shared.rs"
MOD_RS_STYLE = ("the workspace names a folder's module file <dir>.rs beside the folder and denies mod.rs files (clippy's "
                "mod_module_files), and shared test code is a sibling module of tests/<program>/main.rs, registered there")
CHECKS_MAIN = "crates/zeta/tests/checks/main.rs"
SETUP_BASE = {"crates/zeta/Cargo.toml": '[package]\nname = "zeta"\nversion = "0.1.0"\nedition = "2021"\n\n[workspace]\n',
              ZETA_LIB: "#![forbid(unsafe_code)]\n\npub mod store;\npub mod sweep;\n",
              "crates/zeta/src/store.rs": "pub fn store() {}\n", "crates/zeta/src/sweep.rs": "pub fn sweep() {}\n",
              CHECKS_MAIN: "#[test]\nfn zeta_root() {}\n"}
REPRO_BASE = dict(SETUP_BASE, **{"crates/zeta/src/store.rs": "pub fn store() {}\r\n",
                                 CHECKS_MAIN: "#[test]\nfn zeta_root() {}"})
REPRO_WRITTEN = {"crates/zeta/src/store.rs": "mod cache;\r\npub fn store() {}\r\n",
                 CHECKS_MAIN: "#[cfg(test)]\nmod purge_checks;\n#[test]\nfn zeta_root() {}",
                 "crates/zeta/src/report.rs": "pub(crate) mod line;\n#[cfg(test)]\nmod line_tests;\n"}
SETUP_WRITTEN = {
    ZETA_LIB: "#![forbid(unsafe_code)]\n\npub mod feed;\npub mod purge;\npub(crate) mod report;\npub mod store;\npub mod sweep;\n",
    "crates/zeta/src/report.rs": "pub(crate) mod line;\n#[cfg(test)]\nmod line_tests;\n",
    "crates/zeta/src/feed.rs": "pub mod parts;\n", "crates/zeta/src/feed/parts.rs": "pub mod slot;\n",
    "crates/zeta/src/sweep.rs": "mod timer;\npub fn sweep() {}\n",
    CHECKS_MAIN: "#[cfg(test)]\nmod purge_checks;\n#[test]\nfn zeta_root() {}\n",
    "crates/zeta/src/purge.rs": "", "crates/zeta/src/report/line.rs": "", "crates/zeta/src/report/line_tests.rs": "",
    "crates/zeta/src/feed/parts/slot.rs": "", "crates/zeta/src/sweep/timer.rs": "",
    "crates/zeta/tests/checks/purge_checks.rs": "", "crates/zeta/tests/fresh/main.rs": "mod sweep_checks;\n",
    "crates/zeta/tests/fresh/sweep_checks.rs": ""}
ROUND4_LISTED = {"gap-reading": "any", "gap-any-status": "any", "gap-key-unique": "any", "parent-module": "any",
                 "clock-seam-stub": "any"}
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


ETA_DOC = "Plans/Eta.md"
ETA_UNITS = {
    "ET-001": ("Eta panel", "The Eta panel opens on a click and follows the Eta panel payload.",
               ["The Eta panel opens on a click."], {"depends_on": ["ET-002"]}),
    "ET-002": ("Eta panel payload", "The Eta panel payload fixes what a click does.",
               ["A second click on the Eta panel does nothing."], {"node_compile_hint": {"mode": "payload_definition"}}),
    "ET-003": ("Eta export", "The Eta export writes one file per run.",
               ["Historical preparation snapshot (2026-10-01): exports were queued for a nightly job.",
                "An Eta export writes one file."], {}),
}
COLUMN_DOC = ("# Doc\n\n## Routes\n\n| Command | Meaning | Route |\n|---|---|---|\n"
              "| `cmd.chat.open` | Open must show the chat | `route.open.v2` |\n\n## Commands\n\n"
              "| Command | Meaning | Old route |\n|---|---|---|\n"
              "| `cmd.chat.stop` | Stop must cancel the run | `route.stop.v1` |\n"
              "| `cmd.chat.send` | Send must queue the draft | `route.send.v1` |\n\n"
              "Per DL-333, the Old route column above is history; routes come from the router table.\n")
AMENDED_DOC = ("# Doc\n\n## Rules\n\n- The drawer must keep one draft per thread.\n"
               "- The drawer must route every alert through the legacy toast queue before it shows a banner.\n\n"
               "Amended 2026-10-02 (DL-410) — the legacy toast queue no longer routes alerts; the banner row shows them "
               "directly.\n")
CLOCK_GLOB = "use std::thread::*;\n\n#[test]\nfn zeta_store_waits() {\n    sleep(std::time::Duration::ZERO);\n}\n"
CLOCK_SHADOW = "use std::thread::*;\n\nfn sleep(_: u32) {}\n\n#[test]\nfn zeta_store_counts() {\n    sleep(1);\n}\n"
CLOCK_LEAF = ("use std::time::Instant;\n\n#[test]\nfn zeta_store_open_speed() {\n    let started = Instant::now();\n"
              "    assert!(started.elapsed().as_secs() < 5);\n}\n\nmod other {\n    #[test]\n    fn zeta_store_open_speed() {\n"
              "        let started = std::time::Instant::now();\n        assert!(started.elapsed().as_secs() < 5);\n    }\n}\n")
CLOCK_UNPAUSED = ("#[tokio::test]\nasync fn zeta_store_waits_for_real() {\n"
                  "    tokio::time::sleep(std::time::Duration::from_millis(1)).await;\n}\n")
FABLE_FOLDER = {"failure-cases.md": "F1: a second account never reads the first account token\n",
                "reference.md": "T3 nightly 2026-12-05, commit 0123abc\nHow T3 keeps accounts apart.\n"}
FABLE_DIGEST = "ea3da91ec5ad3a47a9792b535fda2daf4963e8dbc5e780b82e433748ed08411c"
PENDING_TAGS = dict(T3_TAGS, units=dict(T3_TAGS["units"], **{
    "ZE-003": {"areas": ["screens"], "judged": False, "reason": "made up", "state": "pending"}}))
THETA_DOC = "Plans/Theta.md"
THETA_UNITS = {
    "TH-001": ("Theta rows", "The Theta row checker covers the Theta rows through scripts/pm-theta-rows-check.py. The Theta rows "
               "wait for producer adoption. Native Theta row handling is required and NOT_RUN; static models do not prove it.",
               ["The Theta rows hold one entry per key."],
               {"node_compile_hint": {"mode": "payload_definition"},
                "validation_surfaces": ["python3 scripts/pm-theta-rows-check.py"]}),
    "TH-002": ("Theta exports", "The Theta exports wait for producer adoption. Native Theta export handling is required and "
               "NOT_RUN.", ["A Theta export holds one file."],
               {"node_compile_hint": {"mode": "payload_definition"},
                "validation_surfaces": ["python3 scripts/pm-theta-exports-check.py"]}),
}
LAMBDA_DOC = "Plans/Lambda.md"
LAMBDA_UNITS = {
    "LA-001": ("Lambda census", "The Lambda panel keeps one command per control.\n\n**Retired Lambda mapping**\n\n"
               "Every row below preserves historical command vocabulary only.\n\n| Old control | Old command |\n|---|---|\n"
               "| Open | `cmd.lambda.open_old` |\n| Close | `cmd.lambda.close_old` |",
               ["Each Lambda control has one command."], {}),
    "LA-002": ("Lambda controls", "The Lambda panel maps its controls.\n\n| Control | Command |\n|---|---|\n"
               "| Open | `cmd.lambda.open` |\n| Close | `cmd.lambda.close` |",
               ["Each Lambda control opens its command."], {}),
}
KAPPA_DOC = "Plans/Kappa.md"
KAPPA_UNITS = {"KA-001": ("Kappa panel", "The Kappa panel stops with `cmd.kappa.stop` and sends with `cmd.kappa.send`.",
                          ["A Kappa stop cancels the run."], {})}
KAPPA_DESIGN_DOC = "Plans/Kappa_Design.md"
KAPPA_DESIGN_UNITS = {"KA-002": ("Kappa routes", "The router table owns each Kappa route.", ["Each Kappa route has one owner."],
                                 {"preserved_exact_tokens": ["`cmd.kappa.stop`"]})}
KAPPA_DESIGN_ENTRY = "\n- `cmd.kappa.stop`:\n  Stop routes to `route.stop.v2` and cancels the run.\n"
KAPPA_CATALOG = ("# Kappa_Catalog\n\n## Commands\n\n| Command | Meaning | Old route |\n|---|---|---|\n"
                 "| `cmd.kappa.stop` | Stop must cancel the run | `route.stop.v1` |\n"
                 "| `cmd.kappa.send` | Send must queue the draft | `route.send.v1` |\n\n"
                 "Per KA-002, the Old route column above is history; routes come from the router table.\n")


def plan_root(root: Path, doc: str, table: dict[str, tuple[str, str, list[str], dict[str, Any]]]) -> None:
    lines = [f"# {Path(doc).stem}", "", "## PlanUnits", ""]
    for unit_id, (title, text, criteria, _) in table.items():
        lines += [f"### {unit_id} - {title}", "", text, "", "```yaml", f"plan_unit_id: {unit_id}",
                  "acceptance_criteria:" + ("".join(f"\n  - {json.dumps(item)}" for item in criteria) if criteria else " []"),
                  "```", ""]
    (root / doc).write_text("\n".join(lines), encoding="utf-8")
    units, records = [], []
    for unit_id, (title, text, criteria, extra) in table.items():
        heading_line = lines.index(f"### {unit_id} - {title}") + 1
        location = {"path": doc, "heading": f"{unit_id} - {title}", "heading_level": 3, "heading_line": heading_line,
                    "line": heading_line + 2}
        units.append({"plan_unit_id": unit_id, "owner_doc": doc, "canonical_text": text, "acceptance_criteria": criteria,
                      "depends_on": [], "status": "accepted", "unit_type": "requirement", "context_scope": "eta",
                      "reasoning_tier": "standard", "gui_related": False, "preserved_exact_tokens": [],
                      "negative_constraints": [], "validation_surfaces": [], "implementation_surfaces": [doc],
                      "source_lineage": [], "source_location": location, **extra})
        records.extend({"acceptance_unit_id": f"{unit_id}-A{number:03d}", "plan_unit_id": unit_id, "criterion": criterion,
                        "criterion_index": number, "owner_doc": doc, "gui_related": False, "source_location": location}
                       for number, criterion in enumerate(criteria, 1))
    with (root / "Plans/.plan_index/plan_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(unit) + "\n" for unit in units))
    with (root / "Plans/.plan_index/acceptance_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(record) + "\n" for record in records))


def body_plan_root(root: Path, doc: str, table: dict[str, tuple[str, str, list[str], dict[str, Any]]]) -> None:
    lines = [f"# {Path(doc).stem}", "", "## PlanUnits", ""]
    places = {}
    for unit_id, (title, text, criteria, _) in table.items():
        heading = len(lines) + 1
        lines += [f"### {unit_id} - {title}", "", *text.split("\n"), ""]
        places[unit_id] = (heading, len(lines) + 1)
        lines += (["```yaml", f"plan_unit_id: {unit_id}", "acceptance_criteria:"]
                  + [f"  - {json.dumps(item)}" for item in criteria] + ["```", ""])
    (root / doc).write_text("\n".join(lines), encoding="utf-8")
    units, records = [], []
    for unit_id, (title, text, criteria, extra) in table.items():
        heading, fence = places[unit_id]
        location = {"path": doc, "heading": f"{unit_id} - {title}", "heading_level": 3, "heading_line": heading, "line": fence}
        units.append({"plan_unit_id": unit_id, "owner_doc": doc, "canonical_text": text.split("\n")[0],
                      "acceptance_criteria": criteria, "depends_on": [], "status": "accepted", "unit_type": "requirement",
                      "context_scope": "eta", "reasoning_tier": "standard", "gui_related": False,
                      "preserved_exact_tokens": [], "negative_constraints": [], "validation_surfaces": [],
                      "implementation_surfaces": [doc], "source_lineage": [], "source_location": location, **extra})
        records.extend({"acceptance_unit_id": f"{unit_id}-A{number:03d}", "plan_unit_id": unit_id, "criterion": criterion,
                        "criterion_index": number, "owner_doc": doc, "gui_related": False, "source_location": location}
                       for number, criterion in enumerate(criteria, 1))
    with (root / "Plans/.plan_index/plan_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(unit) + "\n" for unit in units))
    with (root / "Plans/.plan_index/acceptance_units.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(record) + "\n" for record in records))


def eta_scope(units: list[str]) -> dict[str, Any]:
    return {"compile_id": "pc-eta", "set": "E", "layout": {}, "limits": {"max_items": 2},
            "parts": [{"part_id": f"e{number}", "kind": "core", "one_group": True, "select": {"units": [unit_id]}}
                      for number, unit_id in enumerate(units, 1)]}


def reference_folder(root: Path, areas: dict[str, dict[str, str]]) -> Path:
    for area, files in areas.items():
        for relative, text in files.items():
            (root / "t3refs" / area / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / "t3refs" / area / relative).write_bytes(text.encode("utf-8"))
    return root


def zeta_root(root: Path) -> dict[str, Path]:
    lines = ["# Zeta", "", "## PlanUnits", ""]
    for unit_id, (title, _, _, _) in ZETA_UNITS.items():
        criteria = ZETA_UNITS[unit_id][2]
        lines += [f"### {unit_id} - {title}", "", "```yaml", f"plan_unit_id: {unit_id}",
                  "acceptance_criteria:" + ("".join(f"\n  - {json.dumps(text)}" for text in criteria) if criteria else " []"),
                  "```", ""]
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
    (root / ZETA_BINDINGS).write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS}), encoding="utf-8")
    (root / ZETA_MATRIX).write_text(json.dumps({"entries": ZETA_MATRIX_ENTRIES}), encoding="utf-8")
    paths = {"catalogue": root / "catalogue/catalogue.json", "hosts": root / "fleet/hosts.json",
             "known_planned": root / "known/planned/WN-P-001.json", "known_landed": root / "known/landed/WN-P-001.json",
             "regroup": root / "drafted/WN-P-010.json", "old_graph": root / "old/compile-receipt.json"}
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
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-001"}]},
            {"acceptance_unit_ids": ["ZE-003-A001"], "what": "the status list", "worknode_id": "WN-C-030",
             "wake": [{"kind": "dependency_landed", "ref": "WN-C-030"}]},
            {"acceptance_unit_ids": ["ZE-005-A001"], "what": "the purge count", "worknode_id": "WN-P-777",
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-777"}]}]}]}), encoding="utf-8")
    paths["old_graph"].write_text(json.dumps({"stage": "workgraph_construction", "coverage": {}, "worknodes": [
        {"worknode_id": "WN-P-001", "unit_ids": ["ZE-001", "ZE-002"]},
        {"worknode_id": "WN-C-030", "unit_ids": ["ZE-003"]}]}), encoding="utf-8")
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
    keep = options.pop("keep_criteria", False)
    keep_binding = options.pop("keep_binding", False)
    for worknode in worknodes:
        if not keep:
            worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        if not keep_binding and hasattr(module, "render_test_binding"):
            worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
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
        (root / "Plans/plans_to_code_handoff.schema.json").write_text(json.dumps({"$defs": {
            "worknode_request": {}, "build_phase": {"enum": BUILD_PHASES}}}), encoding="utf-8")
        (root / "worknode.schema.json").write_text(json.dumps({"$defs": {"managing_decision_record": MANAGING_RECORD}}),
                                                   encoding="utf-8")
        index = module.PlanIndex(root, None)
        hosts = module.HostNames(paths["hosts"])
        found["compiler_version"] = module.COMPILER_VERSION
        found["receipt_a"] = module.compile_scope(index, zeta_scope(), root / "a", catalogue=module.ScreenCatalogue(
            paths["catalogue"]), known_paths=[paths["known_planned"]], update_paths=[paths["regroup"]], hosts=hosts,
            graph=module.WorkGraph([paths["old_graph"]]))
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

        def shareless(worknode: dict[str, Any]) -> dict[str, Any]:
            worknode["provenance"]["compiler_version"] = R7_VERSION
            for part in worknode["unit_parts"]:
                for entry in part.get("leftovers") or []:
                    entry.pop("share_ids", None)
            for item in worknode["acceptance_items"]:
                item.pop("share_ids", None)
            return worknode

        checks: dict[str, tuple[list[str], list[str]]] = {}
        checks["target_graph"] = zeta_check(module, index, root, "target_graph", [fresh("WN-P-005")], graph=graph)
        checks["target_set"] = zeta_check(module, index, root, "target_set", [fresh("WN-P-005"), fresh("WN-P-006")])
        checks["target_absent"] = zeta_check(module, index, root, "target_absent", [shareless(fresh("WN-P-005"))])
        itself = fresh("WN-P-005")
        itself["unit_parts"][0]["leftovers"][0]["worknode_id"] = "WN-P-005"
        checks["target_self"] = zeta_check(module, index, root, "target_self", [itself, fresh("WN-P-006")])
        elsewhere = shareless(fresh("WN-P-005"))
        elsewhere["unit_parts"][0]["leftovers"][0]["worknode_id"] = "WN-P-001"
        checks["target_not_held"] = zeta_check(module, index, root, "target_not_held", [elsewhere,
                                                                                         shareless(fresh("WN-P-001"))])
        back = shareless(fresh("WN-P-006"))
        back["acceptance_items"] = []
        back["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["ZE-005-A001", "ZE-005-A002", "ZE-005-A003"],
                                               "what": "the whole purge", "worknode_id": "WN-P-005",
                                               "wake": [{"kind": "dependency_landed", "ref": "WN-P-005"}]}]
        checks["target_cycle"] = zeta_check(module, index, root, "target_cycle", [shareless(fresh("WN-P-005")), back])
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
        copied["context"]["screen"]["window"] = "800x600"
        checks["design_gui_bare"] = zeta_check(module, index, root, "design_gui_bare", [copied],
                                               catalogue=module.ScreenCatalogue(paths["catalogue"]))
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

        def registering(worknode_id: str, line: str, file: str = ZETA_LIB, version: str | None = None) -> dict[str, Any]:
            worknode = fresh(worknode_id)
            worknode["registers_in"] = [{"file": file, "line": line}]
            if version is not None:
                worknode["provenance"]["compiler_version"] = version
            return worknode

        checks["registers_ordered"] = zeta_check(module, index, root, "registers_ordered", [
            registering("WN-P-001", "pub mod store;", version=ROUND4),
            registering("WN-P-002", "#[cfg(test)]\nmod reader_tests;", version=ROUND4)])
        checks["registers_skipped"] = zeta_check(module, index, root, "registers_skipped", [
            registering("WN-P-001", "pub mod store;", version=ROUND4),
            registering("WN-P-003", "pub(crate) mod status;", version=ROUND4)], skip_registers_in=True)
        checks["registers_unordered"] = zeta_check(module, index, root, "registers_unordered", [
            registering("WN-P-001", "pub mod store;", version=ROUND4),
            registering("WN-P-003", "pub(crate) mod status;", version=ROUND4)])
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
        try:
            round5_variants(module, index, root, paths, fresh, older, timed, graph, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round5_error"] = f"{type(error).__name__} {error}"
        try:
            round6_variants(module, index, root, paths, fresh, timed, graph, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round6_error"] = f"{type(error).__name__} {error}"
        try:
            round7_variants(module, index, root, paths, fresh, timed, graph, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round7_error"] = f"{type(error).__name__} {error}"
        try:
            round8_variants(module, index, root, paths, fresh, timed, graph, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round8_error"] = f"{found.get('round8_error', '')} {type(error).__name__} {error}"
        try:
            r9_unblock_section(module, root, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round9_error"] = f"{type(error).__name__} {error}"
        try:
            round10_variants(module, index, root, paths, fresh, graph, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} {type(error).__name__} {error}"
        try:
            r10_unblock_section(module, root, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} unblock: {type(error).__name__} {error}"
        try:
            r10b_unblock_section(module, root, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} unblock 10b: {type(error).__name__} {error}"
        try:
            r10c_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} third follow-up: {type(error).__name__} {error}"
        try:
            r10d_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} fourth follow-up: {type(error).__name__} {error}"
        try:
            r10e_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} fifth follow-up: {type(error).__name__} {error}"
        try:
            r10f_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10f_error"] = f"{found.get('round10f_error', '')} {type(error).__name__} {error}"
        try:
            r10g_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10g_error"] = f"{found.get('round10g_error', '')} {type(error).__name__} {error}"
        try:
            r10h_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10h_error"] = f"{found.get('round10h_error', '')} {type(error).__name__} {error}"
        try:
            r10l_section(module, root, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round10l_error"] = f"{type(error).__name__} {error}"
        try:
            r10m_section(module, root, index, fresh, checks, found)
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round10m_error"] = f"{type(error).__name__} {error}"
        found["checks"] = checks
        found["listing"] = cli_runs(module, [["check", "--list-checks"]])[0]
        found["usage"] = cli_runs(module, [["check"], ["check", "--schema", str(root / "worknode.schema.json")]])
        found["clock"] = clock_runs(module, root, found["a"]["WN-P-001"])
    return found


def r10e_gate_argv(argv: list[str]) -> list[str]:
    at = argv.index("--landed")
    return argv[:at] + argv[at + 2:]


def r10c_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    tags = module.T3Tags(root / "t3/t3-tags.json")
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": module.T3Refs(root / "refs-full"),
            "base_root": root / "base_targets"}
    for relative, document in R10C_ZETA_SCHEMAS.items():
        (root / relative).write_text(json.dumps(document), encoding="utf-8")

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def entry(contract: str, via: list[str], side: str, *keys: str) -> dict[str, Any]:
        return {"contract_unit_id": contract, "via": via, "side": side,
                "rules": [{"rule": key, "check_ids": ["OWN_CHECK"]} for key in keys]}

    def reaching(worknode: dict[str, Any], sources: list[str] | None, *entries: dict[str, Any]) -> dict[str, Any]:
        check = worknode["acceptance_items"][0]["check"]
        check["loop_kind"] = "stays"
        if sources is not None:
            worknode["request"]["source_plan_unit_ids"] = list(sources)
            worknode["acceptance_items"][0]["source_acceptance_unit_ids"] = sorted({
                record["acceptance_unit_id"] for unit_id in sources for record in index.real_acceptance(unit_id)})
        worknode["reaches"] = [json.loads(json.dumps(item).replace("OWN_CHECK", check["check_id"])) for item in entries]
        return worknode

    keys = {**R10C_KEYS_PASS, **{name: key for name, (key, _) in R10C_KEYS_REFUSED.items()}}
    for name, key in keys.items():
        checks[f"r10c_key_{name}"] = zeta_check(module, index, root, f"r10c_key_{name}", [
            reaching(fresh("WN-P-001"), None, entry("ZE-001", ["ZE-001"], "held", key))])
    old = stamped(fresh("WN-P-002"), ROUND9)
    old["reaches"] = [{"contract_unit_id": "ZE-001", "via": ["ZE-009"], "not_reached": "named only as a heading"}]
    checks["r10c_reach_old_gate"] = zeta_check(module, index, root, "r10c_reach_old_gate", [old, fresh("WN-P-001")],
                                               **gate)

    sentence = fresh("WN-P-001")
    sentence["interface"] = [R10C_INTERFACE_REFUSED[1]]
    checks["r10c_interface_new"] = zeta_check(module, index, root, "r10c_interface_new", [copy.deepcopy(sentence)])
    checks["r10c_interface_old"] = zeta_check(module, index, root, "r10c_interface_old", [
        stamped(copy.deepcopy(sentence), ROUND9)])
    checks["r10c_interface_old_gate"] = zeta_check(module, index, root, "r10c_interface_old_gate", [
        stamped(copy.deepcopy(sentence), ROUND9)], **gate)

    nu = root / "r10c"
    binding_root(nu)
    plan_root(nu, NU_DOC, NU_UNITS)
    plan_root(nu, NU_GLOSSARY_DOC, NU_GLOSSARY)
    (nu / "Plans/plans_to_code_handoff.schema.json").write_text(json.dumps({"$defs": {
        "worknode_request": {}, "build_phase": {"enum": BUILD_PHASES}}}), encoding="utf-8")
    (nu / "worknode.schema.json").write_text(json.dumps({
        "$defs": dict(R10C_REACH_DEFS, managing_decision_record=MANAGING_RECORD),
        "properties": {"reaches": {"type": "array", "items": {"$ref": "#/$defs/reach"}}}}), encoding="utf-8")
    nu_index = module.PlanIndex(nu, None)
    receipt = module.compile_scope(nu_index, NU_SCOPE, nu / "n")
    made = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((nu / "n").glob("WN-*.json"))}

    def old_render(worknode_id: str) -> str:
        worknode = stamped(copy.deepcopy(made[worknode_id]), ROUND9)
        group = worknode["request"]["source_plan_unit_ids"]
        return module.render_context(nu_index, worknode, receipt["coverage"], 100000,
                                     module.context_for(nu_index, group, 40)["binding"])[0]

    graph = module.WorkGraph([nu / "n/compile-receipt.json"])

    def nu_node(worknode_id: str, *entries: dict[str, Any]) -> dict[str, Any]:
        worknode = filled(module, copy.deepcopy(made[worknode_id]))
        check = worknode["acceptance_items"][0]["check"]
        check["loop_kind"] = "stays"
        worknode["reaches"] = [json.loads(json.dumps(item).replace("OWN_CHECK", check["check_id"])) for item in entries]
        return worknode

    def nu_check(name: str, worknodes: list[dict[str, Any]], **options: Any) -> tuple[list[str], list[str]]:
        return zeta_check(module, nu_index, nu, name, worknodes, **options)

    checks["r10c_held_never_built"] = nu_check("r10c_held_never_built", [nu_node(
        "WN-N-001", entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001"),
        entry("NU-003", ["NU-001"], "held", "criterion:NU-003-A001"),
        entry("GL-001", ["NU-001"], "held", "criterion:GL-001-A001"),
        entry("NU-005", ["NU-001"], "held", "failure:nu_store_full"))])
    checks["r10c_unclaimed"] = nu_check("r10c_unclaimed", [nu_node("WN-N-001"), nu_node("WN-N-004")], graph=graph)
    checks["r10c_unclaimed_bare"] = nu_check("r10c_unclaimed_bare", [nu_node("WN-N-001"), nu_node("WN-N-004")])
    checks["r10c_unclaimed_gate"] = nu_check("r10c_unclaimed_gate", [nu_node("WN-N-001"), nu_node("WN-N-004")],
                                             graph=graph, **gate)
    checks["r10c_claimed"] = nu_check("r10c_claimed", [nu_node("WN-N-001"), nu_node(
        "WN-N-004", entry("NU-002", ["NU-006"], "held", "criterion:NU-002-A001"))], graph=graph)
    checks["r10c_side_by_side"] = nu_check("r10c_side_by_side", [
        nu_node("WN-N-001", entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001")),
        nu_node("WN-N-004", entry("NU-002", ["NU-006"], "outside", "failure:nu_payload_empty"))])
    store = nu_node("WN-N-003")
    checks["r10c_outside_whole"] = nu_check("r10c_outside_whole", [
        nu_node("WN-N-002", entry("NU-005", ["NU-004"], "outside", "criterion:NU-005-A001")), copy.deepcopy(store)])
    store["unit_parts"][0]["coverage"] = "part"
    checks["r10c_outside_part"] = nu_check("r10c_outside_part", [
        nu_node("WN-N-002", entry("NU-005", ["NU-004"], "outside", "criterion:NU-005-A001")), store])
    checks["r10c_held_twice"] = nu_check("r10c_held_twice", [
        nu_node("WN-N-001", entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001")),
        nu_node("WN-N-004", entry("NU-002", ["NU-006"], "held", "criterion:NU-002-A001"))])
    checks["r10c_held_empty"] = nu_check("r10c_held_empty", [nu_node("WN-N-001", entry("NU-002", ["NU-001"], "held"))])
    checks["r10c_outside_empty"] = nu_check("r10c_outside_empty", [
        nu_node("WN-N-004", entry("NU-002", ["NU-006"], "outside"))])

    folder = root / "r10c_files"
    shown = folder / "graph"
    shown.mkdir(parents=True)
    shutil.copy(root / "a/compile-receipt.json", shown / "compile-receipt.json")
    for path in (root / "a").glob("WN-P-*.json"):
        shutil.copy(path, shown / path.name)
    skeleton = json.loads((shown / "WN-P-003.json").read_text(encoding="utf-8"))
    skeleton["reaches"] = [{"contract_unit_id": "BE-001", "via": skeleton["request"]["source_plan_unit_ids"][:1],
                            "side": "held", "rules": [{"rule": "criterion:BE-001-A001", "check_ids": ["zeta_check"]}]}]
    skeleton["interface"] = ["pub struct RecordId(u64)"]
    (shown / "WN-P-003.json").write_text(json.dumps(skeleton), encoding="utf-8")
    bare = folder / "bare"
    bare.mkdir()
    graph_rows = json.loads((root / "a/compile-receipt.json").read_text(encoding="utf-8"))
    graph_rows["worknodes"] = list(graph_rows["worknodes"]) + [{"worknode_id": "WN-P-007"}]
    (bare / "compile-receipt.json").write_text(json.dumps(graph_rows), encoding="utf-8")
    for path in (root / "a").glob("WN-P-*.json"):
        shutil.copy(path, bare / path.name)
    claimant = fresh("WN-P-003")
    claimant["reaches"] = skeleton["reaches"]
    claimant_file = saved(folder / "claimant", [claimant])[0]
    reader = rendered(reaching(fresh("WN-P-002"), ["AL-001"], entry("BE-001", ["AL-001"], "outside",
                                                                     "criterion:BE-001-A001", "failure:beta_mismatch")))
    journeyed = reaching(fresh("WN-P-002"), ["AL-001"], entry("BE-001", ["AL-001"], "outside", "criterion:BE-001-A001"))
    journey_check = dict(copy.deepcopy(journeyed["acceptance_items"][0]["check"]), check_id="nu_journey_check")
    journeyed["journeys"] = [{"journey_id": "J-r10c", "worknode_ids": ["WN-P-005"],
                              "action": "Write a beta record, then read it back.", "result": "The read record matches.",
                              "second_look": "Read it again after a restart.", "check": journey_check}]
    journeyed = rendered(journeyed)
    files = {"reader": saved(folder / "reader", [reader])[0], "journeyed": saved(folder / "journeyed", [journeyed])[0]}
    base, commit = r8_git_base(root, "r10c_base", R10_USES_BASE)
    found["r10c_commit"] = commit
    graph_of = {"shown": ["--workgraph", str(shown / "compile-receipt.json")],
                "bare": ["--workgraph", str(bare / "compile-receipt.json")]}
    landed_all = json.dumps({"WN-P-003": "a" * 40, "WN-P-005": "b" * 40})
    calls = {
        "skeleton": ["bind", str(files["reader"]), "--out", str(folder / "out-skeleton"), "--base-root", str(base),
                     *graph_of["shown"]],
        "file": ["bind", str(files["reader"]), "--out", str(folder / "out-file"), "--base-root", str(base),
                 *graph_of["shown"], "--worknodes", str(claimant_file)],
        "neither": ["bind", str(files["reader"]), "--out", str(folder / "out-neither"), "--base-root", str(base),
                    *graph_of["bare"]],
        "waiting": ["bind", str(files["journeyed"]), "--out", str(folder / "out-waiting"), "--base-root", str(base),
                    "--landed", "{}", *graph_of["shown"], "--worknodes", str(claimant_file)],
        "landed": ["bind", str(files["journeyed"]), "--out", str(folder / "out-landed"), "--base-root", str(base),
                   "--landed", landed_all, *graph_of["shown"], "--worknodes", str(claimant_file)],
        "gate": ["bind", str(files["journeyed"]), "--out", str(folder / "out-gate"), "--base-root", str(base),
                 *graph_of["shown"], "--worknodes", str(claimant_file)]}
    cli_runs(module, [["--root", str(root), *r10e_gate_argv(argv)] for argv in calls.values() if "--landed" in argv])
    runs = dict(zip(calls, cli_runs(module, [["--root", str(root), *argv] for argv in calls.values()])))
    found["r10c_bind"] = {name: {"run": runs[name], "receipts": [
        json.loads(path.read_text(encoding="utf-8")) for path in sorted((folder / f"out-{name}").rglob("*.json"))
        if "--landed" not in calls[name] or ".gate." not in path.name]}
        for name in calls}
    found["r10c_bind"]["claimant_sha256"] = hashlib.sha256(claimant_file.read_bytes()).hexdigest()

    for name, coverage in (("covered", {"BE-001": "WN-P-009"}), ("uncovered", {})):
        target = folder / name / "compile-receipt.json"
        target.parent.mkdir()
        target.write_text(json.dumps({"stage": "workgraph_construction", "coverage": coverage,
                                      "worknodes": [{"worknode_id": "WN-P-009"}]}), encoding="utf-8")
        checks[f"r10c_units_{name}"] = zeta_check(module, index, root, f"r10c_units_{name}", [
            reaching(fresh("WN-P-001"), ["AL-001"])], graph=module.WorkGraph([target]))

    olds = {worknode_id: old_render(worknode_id) for worknode_id in made}
    found["r10c_nu"] = {
        "sources": {worknode_id: document["request"]["source_plan_unit_ids"] for worknode_id, document in made.items()},
        "packets": {path.name.removesuffix(".context.md"): path.read_text(encoding="utf-8")
                    for path in sorted((nu / "n").glob("WN-*.context.md"))},
        "old_digests": {worknode_id: hashlib.sha256(text.encode("utf-8")).hexdigest() for worknode_id, text in olds.items()},
        "old_marked": sorted(worknode_id for worknode_id, text in olds.items() if any(word in text for word in NU_MARK_WORDS)),
        "rule_key": module.REACH_RULE_KEY.pattern}
    found["r10c_nu"]["kinds"] = {unit_id: module.never_built_kind(nu_index, unit_id)
                                 for unit_id in ("NU-002", "NU-003", "GL-001", "NU-005", "NU-007")}
    found["r10c_interface"] = {line: module.interface_form_problems({"interface": [line]})
                               for line in R10C_INTERFACE_PASS + R10C_INTERFACE_REFUSED}
    found["r10c_kit"] = {"entry": entry, "reaching": reaching, "rendered": rendered, "nu_node": nu_node,
                         "nu_check": nu_check, "base": base, "shown": shown, "claimant": claimant_file,
                         "reader": files["reader"], "journeyed": files["journeyed"], "nu_graph": graph}


def r10d_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    kit = found["r10c_kit"]
    entry, reaching, rendered, nu_node, nu_check = (kit[name] for name in (
        "entry", "reaching", "rendered", "nu_node", "nu_check"))
    folder = root / "r10d_files"
    claimant = json.loads(kit["claimant"].read_text(encoding="utf-8"))
    claimant["interface"] = list(R10D_INTERFACE)
    claimant_file = saved(folder / "claimant", [claimant])[0]
    attempted = json.loads(kit["journeyed"].read_text(encoding="utf-8"))
    first_item = attempted["acceptance_items"][0]
    first_item["check"]["completion_command"] = R10D_COMMANDS[FILLED_CHECK_ID]
    kept = copy.deepcopy(first_item)
    kept["item_id"] = first_item["item_id"][:-2] + "99"
    kept["check"].update(check_id="zeta_reader_keeps_order", completion_command=R10D_COMMANDS["zeta_reader_keeps_order"])
    attempted["acceptance_items"].append(kept)
    attempted["journeys"][0]["check"].update(loop_kind="changes", completion_command=R10D_COMMANDS["nu_journey_check"])
    attempted["request"]["write_set_candidates"] = [*attempted["request"]["write_set_candidates"], *R10D_TESTS]
    attempted = rendered(attempted)
    attempted_file = saved(folder / "attempted", [attempted])[0]
    redrafted = copy.deepcopy(attempted)
    redrafted["title"] += " (redrafted)"
    redrafted_file = saved(folder / "redrafted", [redrafted])[0]
    landed = {"WN-P-003": "a" * 40, "WN-P-005": "b" * 40}

    def bind(name: str, landing: dict[str, str] | None, *more: str) -> list[str]:
        return ["--root", str(root), "bind", str(attempted_file), "--out", str(folder / f"out-{name}"), "--base-root",
                str(kit["base"]), *([] if landing is None else ["--landed", json.dumps(landing)]), "--workgraph",
                str(kit["shown"] / "compile-receipt.json"), *(more or ("--worknodes", str(claimant_file)))]

    binds = {"waiting": bind("waiting", {}), "landed": bind("landed", landed),
             "rebuild": bind("rebuild", dict(landed, **{"WN-P-002": "c" * 40})), "gate": bind("gate", None)}
    def guarded(calls: dict[str, list[str]]) -> dict[str, tuple[Any, list[str]]]:
        outcome: dict[str, tuple[Any, list[str]]] = {}
        for name, argv in calls.items():
            try:
                outcome[name] = cli_runs(module, [argv])[0]
            except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as error:
                outcome[name] = (f"raised {type(error).__name__}", [str(error)])
        return outcome

    guarded({f"{name}-gate": r10e_gate_argv(argv) for name, argv in binds.items() if "--landed" in argv})
    bound = guarded(binds)

    def receipt_of(name: str) -> str:
        return str(next(iter(sorted((folder / f"out-{name}").rglob("*.json"), key=lambda path: (".gate." in path.name, path))),
                        folder / f"out-{name}/absent.json"))

    def brief(name: str, worknode_file: Path, *more: str) -> list[str]:
        return ["--root", str(root), "brief", str(worknode_file), "--out", str(folder / "briefs" / f"{name}.md"), *more,
                *(["--base-root", str(kit["base"])] if "--bind-receipt" in more else [])]

    briefs = {"plain": brief("plain", attempted_file),
              "deferred": brief("deferred", attempted_file, "--bind-receipt", receipt_of("waiting")),
              "none": brief("none", attempted_file, "--bind-receipt", receipt_of("landed")),
              "rebuild": brief("rebuild", attempted_file, "--bind-receipt", receipt_of("rebuild")),
              "redrafted": brief("redrafted", redrafted_file, "--bind-receipt", receipt_of("waiting")),
              "gate": brief("gate", attempted_file, "--bind-receipt", receipt_of("gate")),
              "attempt": brief("attempt", attempted_file, "--checks-attempt", receipt_of("waiting"), "--bind-receipt",
                               receipt_of("landed")),
              "attempt_left": brief("attempt_left", attempted_file, "--checks-attempt", receipt_of("waiting"),
                                    "--bind-receipt", receipt_of("waiting"))}
    ran = guarded(briefs)
    changed = dict(claimant, interface=[*R10D_INTERFACE, "pub fn checksum(record: &Record) -> u64"])
    claimant_file.write_text(json.dumps(changed, indent=1), encoding="utf-8")
    briefs["attempt_changed"] = brief("attempt_changed", attempted_file, "--checks-attempt", receipt_of("waiting"),
                                      "--bind-receipt", receipt_of("landed"))
    ran["attempt_changed"] = guarded({"attempt_changed": briefs["attempt_changed"]})["attempt_changed"]
    claimant_file.write_text(json.dumps(claimant, indent=1), encoding="utf-8")

    def text_of(name: str) -> str | None:
        path = folder / "briefs" / f"{name}.md"
        return path.read_text(encoding="utf-8") if path.exists() else None

    def receipt_json(path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    found["r10d_brief"] = {
        "binds": {name: {"run": bound[name], "receipt": receipt_json(Path(receipt_of(name)))} for name in binds},
        "runs": {name: ran[name] for name in briefs}, "texts": {name: text_of(name) for name in briefs},
        "receipts": {name: receipt_json(folder / "briefs" / f"{name}.receipt.json") for name in briefs},
        "paths": {name: receipt_of(name) for name in binds},
        "sha256": {name: hashlib.sha256(Path(receipt_of(name)).read_bytes()).hexdigest()
                   for name in binds if Path(receipt_of(name)).exists()},
        "claimant": str(claimant_file),
        "commands": {str(check.get("check_id")): check.get("completion_command")
                     for check in [attempted["acceptance_items"][0]["check"], attempted["journeys"][0]["check"]]},
        "kept": [str(item["check"].get("check_id")) for item in attempted["acceptance_items"][1:]],
        "tests": [path for path in attempted["request"]["write_set_candidates"] if "tests" in Path(path).parts]}

    def plan_side(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["acceptance_items"][0]["check"] = r10_plan_check("zeta_plan_keeps_once", "stays", "ZE-001",
                                                                  ["keeps each record\nonce"])
        return worknode

    holders = folder / "holders"
    planned = plan_side(fresh("WN-P-004"))
    planned["reaches"] = copy.deepcopy(claimant["reaches"])
    coded = fresh("WN-P-004")
    coded["reaches"] = copy.deepcopy(claimant["reaches"])
    holder_files = {"planned": saved(holders / "planned", [rendered(planned)])[0],
                    "coded": saved(holders / "coded", [rendered(coded)])[0]}
    holder_calls = {name: ["--root", str(root), "bind", str(kit["reader"]), "--out", str(holders / f"out-{name}"),
                           "--base-root", str(kit["base"]), "--workgraph", str(kit["shown"] / "compile-receipt.json"),
                           "--worknodes", str(claimant_file), "--worknodes", str(path)]
                    for name, path in holder_files.items()}
    holder_runs = guarded(holder_calls)
    found["r10d_holders"] = {name: {"run": holder_runs[name], "receipts": [
        json.loads(path.read_text(encoding="utf-8")) for path in sorted((holders / f"out-{name}").rglob("*.json"))]}
        for name in holder_calls}
    checks["r10d_plan_entry"] = zeta_check(module, index, root, "r10d_plan_entry", [reaching(
        plan_side(fresh("WN-P-001")), None, entry("ZE-001", ["ZE-001"], "held", "schema:Plans/zeta.schema.json#/properties/id"))])
    checks["r10d_code_entry"] = zeta_check(module, index, root, "r10d_code_entry", [reaching(
        fresh("WN-P-001"), None, entry("ZE-001", ["ZE-001"], "held", "schema:Plans/zeta.schema.json#/properties/id"))])
    checks["r10d_plan_listed"] = zeta_check(module, index, root, "r10d_plan_listed", [
        reaching(plan_side(fresh("WN-P-001")), ["AL-001"])])
    checks["r10d_code_listed"] = zeta_check(module, index, root, "r10d_code_listed", [reaching(fresh("WN-P-001"), ["AL-001"])])

    for name, entries in r10d_forms(entry).items():
        checks[f"r10d_form_{name}"] = nu_check(f"r10d_form_{name}", [nu_node("WN-N-001", *entries)])
    for name, key in {**R10D_KEYS_PASS, **{name: key for name, (key, _) in R10D_KEYS_REFUSED.items()}}.items():
        checks[f"r10d_key_{name}"] = zeta_check(module, index, root, f"r10d_key_{name}", [
            reaching(fresh("WN-P-001"), None, entry("ZE-001", ["ZE-001"], "held", key))])

    checks["r10d_partial"] = nu_check("r10d_partial", [
        nu_node("WN-N-001", entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001")),
        nu_node("WN-N-004", entry("NU-002", ["NU-006"], "outside", "criterion:NU-002-A001", "failure:nu_payload_empty"))],
        graph=kit["nu_graph"])
    checks["r10d_unclaimed"] = nu_check("r10d_unclaimed", [nu_node("WN-N-001"), nu_node("WN-N-004")], graph=kit["nu_graph"])

    sets = folder / "sets"
    listed = saved(sets / "listed", [json.loads(path.read_text(encoding="utf-8"))
                                     for path in sorted((kit["shown"]).glob("WN-P-005.json"))])[0]
    gathered = sets / "folder"
    gathered.mkdir()
    shutil.copy(claimant_file, gathered / claimant_file.name)
    shutil.copy(listed, gathered / listed.name)
    (gathered / "notes.json").write_text("{", encoding="utf-8")
    (gathered / "WN-P-003.context.md").write_text("not a WorkNode", encoding="utf-8")
    (gathered / "WN-P-9.json").write_text("{", encoding="utf-8")
    (gathered / "deeper").mkdir()
    (gathered / "deeper/WN-P-006.json").write_text("{", encoding="utf-8")
    (sets / "empty").mkdir()
    (sets / "empty/notes.json").write_text("{}", encoding="utf-8")
    set_calls = {"folder": bind("set-folder", landed, "--worknodes", str(gathered)),
                 "twice": bind("set-twice", landed, "--worknodes", str(claimant_file), "--worknodes", str(listed)),
                 "empty": bind("set-empty", landed, "--worknodes", str(sets / "empty")),
                 "check": ["--root", str(root), "check", str(kit["reader"]), "--schema", str(root / "worknode.schema.json"),
                           "--worknodes", str(gathered)],
                 "check_empty": ["--root", str(root), "check", str(kit["reader"]), "--schema",
                                 str(root / "worknode.schema.json"), "--worknodes", str(sets / "empty")]}
    guarded({f"{name}-gate": r10e_gate_argv(argv) for name, argv in set_calls.items() if "--landed" in argv})
    set_runs = guarded(set_calls)
    found["r10d_sets"] = {name: {"run": set_runs[name], "receipt": receipt_json(Path(receipt_of(f"set-{name}")))}
                          for name in set_calls}
    found["r10d_sets"]["files"] = {"claimant": str(claimant_file), "listed": str(listed),
                                   "folder_claimant": str(gathered / claimant_file.name),
                                   "folder_listed": str(gathered / listed.name), "empty": str(sets / "empty")}
    found["r10d_usage"] = guarded({"brief": ["brief", "--help"]})["brief"]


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
    checks["gap_pass"] = zeta_check(module, index, root, "gap_pass", [settled("WN-P-004")], decision_store=good,
                                    for_gate=True)
    checks["gap_reading"] = zeta_check(module, index, root, "gap_reading", [settled("WN-P-001", source_ref="ZE-001")],
                                       decision_store=good, for_gate=True)
    checks["gap_unknown"] = zeta_check(module, index, root, "gap_unknown", [settled("WN-P-001", decision_id="MD-ZE-404")],
                                       decision_store=good)
    gapped = settled("WN-P-004")
    gapped["findings"].append({"finding_id": "F-ZE-004-open", "kind": "contract_gap", "plan_unit_id": "ZE-004",
                               "text": "The sweep interval is unstated.", "disposition": "open_gap", "severity": "medium"})
    checks["gap_blocked"] = zeta_check(module, index, root, "gap_blocked", [gapped], decision_store=good, for_gate=True)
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


def written_tree(base: Path) -> dict[str, str]:
    return {item.relative_to(base).as_posix(): item.read_text(encoding="utf-8") for item in sorted(base.rglob("*"))
            if item.is_file() and ".git" not in item.relative_to(base).parts}


def made_base(root: Path, name: str, files: dict[str, str]) -> Path:
    base = root / name
    for relative, content in files.items():
        (base / relative).parent.mkdir(parents=True, exist_ok=True)
        (base / relative).write_text(content, encoding="utf-8")
    return base


def saved(folder: Path, worknodes: list[dict[str, Any]]) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for worknode in worknodes:
        path = folder / f"{worknode['worknode_id']}.json"
        path.write_text(json.dumps(worknode, indent=1), encoding="utf-8")
        paths.append(path)
    return paths


def changed_paths(before: Any, after: Any, prefix: str = "") -> list[str]:
    if isinstance(before, dict) and isinstance(after, dict):
        return [found for key in sorted(set(before) | set(after))
                for found in changed_paths(before.get(key), after.get(key), f"{prefix}/{key}")]
    return [] if before == after else [prefix or "/"]


def recompiled(module: ModuleType, folder: Path, worknodes: list[dict[str, Any]], options: list[str]) -> dict[str, Any]:
    files = saved(folder, worknodes)
    before = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in files}
    sums = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
    code, lines = cli_runs(module, [["--root", str(folder.parent.parent), "recompile", *map(str, files), *options]])[0]
    receipt = folder / "recompile-receipt.json"
    return {"code": code, "lines": lines, "before": before,
            "after": {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in files},
            "unchanged": sums == [hashlib.sha256(path.read_bytes()).hexdigest() for path in files],
            "receipt": json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else None}


def round5_variants(module: ModuleType, index: Any, root: Path, paths: dict[str, Path], fresh: Any, older: Any, timed: Any,
                    graph: Any, checks: dict[str, tuple[list[str], list[str]]], found: dict[str, Any]) -> None:
    tags_path = root / "t3/t3-tags.json"
    tags_path.parent.mkdir(parents=True, exist_ok=True)
    tags_path.write_text(json.dumps(T3_TAGS), encoding="utf-8")
    tags = module.T3Tags(tags_path)
    for area, files in (("agent-runtime", {"reference.md": "made up\n"}),):
        for relative, text in files.items():
            (root / "t3refs" / area / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / "t3refs" / area / relative).write_text(text, encoding="utf-8")
    (root / "t3refs/storage").mkdir(parents=True, exist_ok=True)
    full_root = root / "refs-full"
    for area, files in T3_FULL.items():
        for relative, text in files.items():
            (full_root / "t3refs" / area / relative).parent.mkdir(parents=True, exist_ok=True)
            (full_root / "t3refs" / area / relative).write_text(text, encoding="utf-8")
    refs = module.T3Refs(root)
    full = module.T3Refs(full_root)
    found["full_root"] = full_root.as_posix()
    hosts = module.HostNames(paths["hosts"])
    good = root / "stores/good.jsonl"
    schema = root / "worknode.schema.json"
    receipt_a = root / "a/compile-receipt.json"
    found["store_where"] = f"the store {good}"
    found["hashes"] = {"hosts": hashlib.sha256(paths["hosts"].read_bytes()).hexdigest(),
                       "tags": hashlib.sha256(tags_path.read_bytes()).hexdigest()}

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        if hasattr(module, "render_test_binding"):
            worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def unsettled(worknode_id: str) -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["assumptions"].append({"key": "reading:sweep-interval", "kind": "reading", "value": "Every minute.",
                                        "source_ref": "ZE-004"})
        worknode["findings"].append({"finding_id": "F-ZE-001-open", "kind": "contract_gap", "plan_unit_id": "ZE-001",
                                     "text": "The store order is unstated.", "disposition": "open_gap", "severity": "medium"})
        return worknode

    checks["drafter_gaps"] = zeta_check(module, index, root, "drafter_gaps", [unsettled("WN-P-001")], decision_store=good)
    checks["gate_gaps"] = zeta_check(module, index, root, "gate_gaps", [unsettled("WN-P-001")], decision_store=good,
                                     for_gate=True, t3_tags=tags)

    def reading(decision_id: str) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["decision_records"].append({"decision_id": decision_id, "source": "managing_decision",
                                             "plan_unit_ids": ["ZE-001"], "overrides_text": False, "tier": "safest_reading",
                                             "evidence": [{"ref": ZETA_DOC, "text": "The store keeps records."}]})
        worknode["assumptions"].append({"key": "reading:store-order", "kind": "reading", "value": "Arrival order.",
                                        "source_ref": f"managing decision {decision_id}"})
        return worknode

    checks["reading_decided"] = zeta_check(module, index, root, "reading_decided", [reading("MD-ZE-001")],
                                           decision_store=good, for_gate=True, t3_tags=tags)
    checks["reading_superseded"] = zeta_check(module, index, root, "reading_superseded", [reading("MD-ZE-000")],
                                              decision_store=good, for_gate=True, t3_tags=tags)

    dispatched = saved(root / "dispatch_cli", [rendered(older(fresh("WN-P-005")))])[0]
    found["dispatch_cli"] = cli_runs(module, [
        ["--root", str(root), "--host-table", str(paths["hosts"]), "check", str(dispatched), "--schema", str(schema),
         "--for-dispatch", "--t3-tags", str(tags_path), "--t3-refs-root", str(full_root)],
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-dispatch"],
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-gate"]])
    loud = older(fresh("WN-P-001"))
    loud["acceptance_items"][0]["check"]["completion_command"] = "ssh NAS1 cargo test -p zeta"
    checks["hosts_older_plain"] = zeta_check(module, index, root, "hosts_older_plain", [copy.deepcopy(loud)], hosts=hosts)
    checks["hosts_older_dispatch"] = zeta_check(module, index, root, "hosts_older_dispatch", [loud], hosts=hosts,
                                                for_dispatch=True, t3_tags=tags)
    checked = older(fresh("WN-P-001"))
    checked["status"] = "checked"
    checked["findings"].append({"finding_id": "F-ZE-001-open", "kind": "contract_gap", "plan_unit_id": "ZE-001",
                                "text": "The store order is unstated.", "disposition": "open_gap", "severity": "medium"})
    checks["gap_checked_plain"] = zeta_check(module, index, root, "gap_checked_plain", [copy.deepcopy(checked)])
    checks["gap_checked_dispatch"] = zeta_check(module, index, root, "gap_checked_dispatch", [checked], for_dispatch=True,
                                                t3_tags=tags)

    def registering(worknode_id: str, line: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["registers_in"] = [{"file": ZETA_LIB, "line": line}]
        return stamped(worknode, version) if version else worknode

    checks["disjoint_080"] = zeta_check(module, index, root, "disjoint_080", [
        registering("WN-P-001", "pub mod store;"), registering("WN-P-003", "pub(crate) mod status;")])
    checks["disjoint_070"] = zeta_check(module, index, root, "disjoint_070", [
        registering("WN-P-001", "pub mod store;", ROUND4), registering("WN-P-003", "pub(crate) mod status;", ROUND4)])

    def placed(worknode_id: str, writes: list[str], registers: list[tuple[str, str]], version: str | None = None) -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["request"]["write_set_candidates"] = writes
        worknode["registers_in"] = [{"file": file, "line": line} for file, line in registers]
        return stamped(worknode, version) if version else worknode

    zeta_files = {relative: "" for relative in ZETA_BASE}
    purge_lines = [(ZETA_LIB, "pub mod purge;"), ("crates/zeta/tests/zeta/main.rs", "#[cfg(test)]\nmod purge_checks;")]
    purge_writes = ["crates/zeta/src/purge.rs", "crates/zeta/tests/zeta/purge_checks.rs"]
    lined = made_base(root, "base_lines", dict(zeta_files, **{ZETA_LIB: "pub mod store;\npub mod purge;\n",
                                                             "crates/zeta/tests/zeta/main.rs": "#[cfg(test)]\nmod purge_checks;\n"}))
    split = made_base(root, "base_split", dict(zeta_files, **{"crates/zeta/tests/zeta/main.rs": "mod purge_checks;\n"}))
    checks["based_pass"] = zeta_check(module, index, root, "based_pass", [
        placed("WN-P-005", purge_writes, purge_lines, "0.3.0")], graph=graph, for_dispatch=True, base_root=lined, t3_tags=tags)
    checks["based_refused"] = zeta_check(module, index, root, "based_refused", [
        placed("WN-P-005", purge_writes, purge_lines, "0.3.0")], graph=graph, for_dispatch=True, base_root=split, t3_tags=tags)
    checks["based_skipped"] = zeta_check(module, index, root, "based_skipped", [
        placed("WN-P-005", purge_writes, purge_lines, "0.3.0")], graph=graph, for_dispatch=True, base_root=split, t3_tags=tags,
        skip_registers_in=True)
    checks["based_live_refused"] = zeta_check(module, index, root, "based_live_refused", [
        placed("WN-P-005", ["crates/zeta/src/report/line.rs"], [("crates/zeta/src/report.rs", "mod line;")], "0.3.0")],
        graph=graph, for_dispatch=True, base_root=split, t3_tags=tags, skip_registers_in=True)

    targets = made_base(root, "base_targets", dict(zeta_files, **{"crates/zeta/src/main.rs": "",
                                                                 "crates/zeta/tests/purge.rs": ""}))
    checks["targets_pass"] = zeta_check(module, index, root, "targets_pass", [placed(
        "WN-P-005", ["crates/zeta/build.rs", "crates/zeta/tests/zeta/common.rs", "crates/zeta/src/cli.rs"],
        [("crates/zeta/src/main.rs", "mod cli;"), ("crates/zeta/tests/zeta/main.rs", "mod common;")])],
        graph=graph, for_gate=True, base_root=targets, t3_tags=tags)
    moded = placed("WN-P-005", ["crates/zeta/tests/common/mod.rs", "crates/zeta/src/report/line.rs"],
                   [("crates/zeta/src/report/mod.rs", "mod line;")])
    checks["mod_rs_gate"] = zeta_check(module, index, root, "mod_rs_gate", [copy.deepcopy(moded)], graph=graph,
                                       for_gate=True, base_root=targets, t3_tags=tags)
    checks["mod_rs_older"] = zeta_check(module, index, root, "mod_rs_older", [stamped(copy.deepcopy(moded), "0.7.0")],
                                        graph=graph)
    checks["mod_rs_older_gate"] = zeta_check(module, index, root, "mod_rs_older_gate", [
        stamped(copy.deepcopy(moded), "0.7.0")], graph=graph, for_gate=True, base_root=targets, t3_tags=tags)
    checks["mod_rs_plain"] = zeta_check(module, index, root, "mod_rs_plain", [moded], graph=graph)
    legacy = made_base(root, "base_legacy", dict(zeta_files, **{"crates/zeta/src/store/mod.rs": ""}))
    checks["mod_rs_on_base"] = zeta_check(module, index, root, "mod_rs_on_base", [placed(
        "WN-P-005", ["crates/zeta/src/store/cache.rs"], [("crates/zeta/src/store.rs", "mod cache;")])], graph=graph,
        for_gate=True, base_root=legacy, t3_tags=tags)
    prerequisite = saved(root / "prereq", [{"worknode_id": "WN-P-001", "status": "draft", "interface": ZETA_INTERFACE,
                                            "request": {"write_set_candidates": ["crates/omega/Cargo.toml",
                                                                                 "crates/omega/src/lib.rs"]}}])
    omega = placed("WN-P-002", ["crates/omega/src/feed.rs"], [("crates/omega/src/lib.rs", "pub mod feed;")])
    checks["gate_prereq"] = zeta_check(module, index, root, "gate_prereq", [copy.deepcopy(omega)], graph=graph, for_gate=True,
                                       base_root=targets, t3_tags=tags, prerequisite_paths=prerequisite)
    checks["gate_unprereq"] = zeta_check(module, index, root, "gate_unprereq", [omega], graph=graph, for_gate=True,
                                         base_root=targets, t3_tags=tags)
    styled = placed("WN-P-005", ["crates/zeta/src/report/line.rs"], [("crates/zeta/src/report/mod.rs", "mod line;")])
    checks["gate_wrong_style"] = zeta_check(module, index, root, "gate_wrong_style", [copy.deepcopy(styled)], graph=graph,
                                            for_gate=True, base_root=targets, t3_tags=tags)
    checks["gate_unbased"] = zeta_check(module, index, root, "gate_unbased", [styled], graph=graph, for_gate=True,
                                        t3_tags=tags)
    found["targets"] = str(targets)
    found["gate_cli"] = cli_runs(module, [
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-gate", "--t3-tags", str(tags_path),
         "--t3-refs-root", str(full_root)],
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-gate", "--t3-tags", str(tags_path),
         "--t3-refs-root", str(full_root), "--base-root", str(targets)],
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-gate", "--t3-tags", str(tags_path),
         "--base-root", str(targets)],
        ["--root", str(root), "check", str(dispatched), "--schema", str(schema), "--for-dispatch", "--t3-tags",
         str(tags_path)]])
    checks["root_written"] = zeta_check(module, index, root, "root_written", [placed(
        "WN-P-005", ["crates/zeta/tests/zeta/main.rs", "crates/zeta/tests/zeta/purge_checks.rs"], [])], graph=graph)
    checks["root_written_older"] = zeta_check(module, index, root, "root_written_older", [placed(
        "WN-P-005", ["crates/zeta/tests/zeta/main.rs", "crates/zeta/tests/zeta/purge_checks.rs"], [], ROUND4)], graph=graph)
    checks["root_made_gate"] = zeta_check(module, index, root, "root_made_gate", [placed(
        "WN-P-005", ["crates/zeta/tests/fresh/sweep_checks.rs", "crates/zeta/tests/fresh/store/slow.rs"],
        [("crates/zeta/tests/fresh/main.rs", "mod sweep_checks;"), ("crates/zeta/tests/fresh/store.rs", "mod slow;")])],
        graph=graph, for_gate=True, base_root=targets, t3_tags=tags)
    report_rs = "crates/zeta/src/report.rs"
    ties = {"tie_wrong_name": placed("WN-P-005", ["crates/zeta/src/report/line.rs"], [(report_rs, "mod lines;")]),
            "tie_two_files": placed("WN-P-005", ["crates/zeta/src/report/line.rs", "crates/zeta/src/report/page.rs"],
                                    [(report_rs, "mod line;")]),
            "tie_no_module": placed("WN-P-005", ["crates/zeta/src/report/line.rs"],
                                    [(report_rs, "mod line;"), (report_rs, "mod ghost;")]),
            "tie_no_added": placed("WN-P-005", ["crates/zeta/src/store.rs"], [(ZETA_LIB, "mod store;")]),
            "tie_twice": placed("WN-P-005", ["crates/zeta/src/report/line.rs"],
                                [(report_rs, "mod line;"), (report_rs, "pub mod line;")]),
            "tie_pass": placed("WN-P-005", ["crates/zeta/src/report/line.rs", "crates/zeta/src/report/page.rs"],
                               [(report_rs, "mod line;"), (report_rs, "pub mod page;")])}
    for name, record in ties.items():
        checks[name] = zeta_check(module, index, root, name, [record], graph=graph, for_gate=True, base_root=targets,
                                  t3_tags=tags)

    setup_base = made_base(root, "setup_base", SETUP_BASE)
    if shutil.which("git"):
        for argv in (["init", "-q"], ["add", "--", "crates"],
                     ["-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "commit", "-qm", "base"]):
            subprocess.run(["git", *argv], cwd=setup_base, check=True, capture_output=True)
        found["setup_head"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=setup_base, check=True, capture_output=True,
                                             text=True).stdout.strip()
    purging = placed("WN-P-005", ["crates/zeta/src/purge.rs", "crates/zeta/tests/checks/purge_checks.rs",
                                  "crates/zeta/src/sweep/timer.rs"],
                     [(ZETA_LIB, "pub mod purge;"), (CHECKS_MAIN, "#[cfg(test)]\nmod purge_checks;"),
                      ("crates/zeta/src/sweep.rs", "mod timer;")])
    reporting = placed("WN-P-006", ["crates/zeta/src/report/line.rs", "crates/zeta/src/report/line_tests.rs",
                                    "crates/zeta/src/purge.rs"],
                       [("crates/zeta/src/report.rs", "pub(crate) mod line;"),
                        ("crates/zeta/src/report.rs", "#[cfg(test)]\nmod line_tests;")])
    feeding = placed("WN-P-003", ["crates/zeta/src/feed/parts/slot.rs"], [("crates/zeta/src/feed/parts.rs", "pub mod slot;")])
    rooted = placed("WN-P-004", ["crates/zeta/tests/fresh/sweep_checks.rs"],
                    [("crates/zeta/tests/fresh/main.rs", "mod sweep_checks;")])
    setup_files = saved(root / "setup_wn", [purging, reporting, feeding, rooted])
    runs = cli_runs(module, [["setup", "--base-root", str(setup_base), *map(str, setup_files)]] * 2)
    found["setup_pass"] = {"runs": runs, "tree": written_tree(setup_base),
                           "sums": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in setup_files}}
    if shutil.which("cargo"):
        cargo = subprocess.run(["cargo", "check", "--offline", "--quiet", "--all-targets", "--manifest-path",
                                str(setup_base / "crates/zeta/Cargo.toml")], capture_output=True, text=True, timeout=900,
                               env=dict(os.environ, CARGO_TARGET_DIR=str(root / "cargo-target")))
        found["setup_cargo"] = (cargo.returncode, cargo.stderr[-3000:])
    refused_base = made_base(root, "setup_refused_base", SETUP_BASE)
    before = written_tree(refused_base)
    refused_files = saved(root / "setup_refused_wn", [
        purging, placed("WN-P-004", ["crates/zeta/src/purge.rs"], [(ZETA_LIB, "mod purge;")]),
        placed("WN-P-006", ["crates/zeta/src/report/line.rs"], [("crates/zeta/src/report/mod.rs", "mod line;")]),
        placed("WN-P-002", ["crates/zeta/src/store.rs"], [(ZETA_LIB, "mod store;")]),
        placed("WN-P-001", ["crates/zeta/src/report/page.rs"], [("crates/zeta/src/report.rs", "mod pages;")])])
    found["setup_refused"] = {"run": cli_runs(module, [["setup", "--base-root", str(refused_base),
                                                         *map(str, refused_files)]])[0],
                              "unchanged": written_tree(refused_base) == before}
    repro_files = saved(root / "setup_repro_wn", [
        placed("WN-P-005", ["crates/zeta/src/store/cache.rs", "crates/zeta/tests/checks/purge_checks.rs"],
               [("crates/zeta/src/store.rs", "mod cache;"), (CHECKS_MAIN, "#[cfg(test)]\nmod purge_checks;")]),
        placed("WN-P-006", ["crates/zeta/src/report/line.rs"], [("crates/zeta/src/report.rs", "pub(crate) mod line;")]),
        placed("WN-P-003", ["crates/zeta/src/report/line_tests.rs"],
               [("crates/zeta/src/report.rs", "#[cfg(test)]\nmod line_tests;")])])
    repro = {}
    for name, order in (("forward", repro_files), ("backward", list(reversed(repro_files)))):
        made = made_base(root, f"setup_repro_{name}", {})
        for relative, content in REPRO_BASE.items():
            (made / relative).parent.mkdir(parents=True, exist_ok=True)
            (made / relative).write_bytes(content.encode("utf-8"))
        repro[name] = {"run": cli_runs(module, [["setup", "--base-root", str(made), *map(str, order)]])[0],
                       "bytes": {item.relative_to(made).as_posix(): item.read_bytes() for item in sorted(made.rglob("*"))
                                 if item.is_file()}}
    found["setup_repro"] = repro
    latin = made_base(root, "setup_latin_base", {})
    for relative, content in SETUP_BASE.items():
        (latin / relative).parent.mkdir(parents=True, exist_ok=True)
        (latin / relative).write_bytes(content.encode("utf-8"))
    (latin / ZETA_LIB).write_bytes("#![doc = \"caf\u00e9\"]\npub mod store;\npub mod sweep;\n".encode("latin-1"))
    latin_before = {item: item.read_bytes() for item in sorted(latin.rglob("*")) if item.is_file()}
    found["setup_latin"] = {"run": cli_runs(module, [["setup", "--base-root", str(latin), *map(str, repro_files)]])[0],
                            "unchanged": latin_before == {item: item.read_bytes() for item in sorted(latin.rglob("*"))
                                                          if item.is_file()}}

    order_pair = [rendered(fresh("WN-P-001")), rendered(fresh("WN-P-003"))]
    for worknode in order_pair:
        worknode["request"]["write_set_candidates"].append(SHARED_WRITE)
    found["rc_order"] = recompiled(module, root / "recompile/order", order_pair, ["--workgraph", str(receipt_a)])
    checks["rc_order_checked"] = zeta_check(module, index, root, "rc_order_checked", list(found["rc_order"]["after"].values()))
    looped = copy.deepcopy(order_pair)
    looped[0]["request"]["ordering"]["depends_on"] = ["WN-P-003"]
    looped[1]["request"]["ordering"]["depends_on"] = ["WN-P-001"]
    found["rc_cycle"] = recompiled(module, root / "recompile/cycle", looped, ["--workgraph", str(receipt_a)])
    stubbed = rendered(fresh("WN-P-004"))
    stubbed["assumptions"].append(dict(CLOCK_STUB))
    found["rc_seam"] = recompiled(module, root / "recompile/seam", [copy.deepcopy(stubbed)], [
        "--workgraph", str(receipt_a), "--clock-seam", SEAM, "--clock-seam-worknode", "WN-P-006"])
    found["rc_seam_refused"] = [
        recompiled(module, root / "recompile/seam_bare", [copy.deepcopy(stubbed)], ["--clock-seam", "Clock"]),
        recompiled(module, root / "recompile/seam_unknown", [copy.deepcopy(stubbed)], [
            "--clock-seam", SEAM, "--clock-seam-worknode", "WN-P-999"])]
    orphan = rendered(fresh("WN-P-002"))
    orphan["prerequisites"] = []
    found["rc_prereq"] = recompiled(module, root / "recompile/prereq", [copy.deepcopy(orphan)], [
        "--workgraph", str(receipt_a), "--worknodes", str(paths["known_planned"])])
    found["rc_prereq_refused"] = recompiled(module, root / "recompile/prereq_bad", [orphan], [
        "--workgraph", str(paths["hosts"])])
    stale = rendered(fresh("WN-P-001"))
    stale["request"]["acceptance_criteria"] = ["A criterion written before the items changed."]
    found["rc_criteria"] = recompiled(module, root / "recompile/criteria", [stale], [])
    broken = rendered(fresh("WN-P-001"))
    del broken["acceptance_items"][0]["result"]
    found["rc_criteria_refused"] = recompiled(module, root / "recompile/criteria_bad", [broken], [])

    briefed = fresh("WN-P-004")
    briefed["registers_in"] = [{"file": "crates/zeta/src/sweep.rs", "line": "#[cfg(test)]\nmod sweep_tests;"}]
    briefed["uses"] = [dict(SEAM_USE)]
    brief_path = saved(root / "briefs", [briefed])[0]
    found["brief_full"] = cli_runs(module, [["--root", str(root), "brief", str(brief_path), "--fleet-build", FLEET]])[0]
    found["brief_plain"] = module.render_brief(index, fresh("WN-P-004"), "", None)

    def tagged(worknode_id: str, refs: list[str]) -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["t3_refs"] = refs
        return worknode

    agent_key, storage_key = t3_key(full_root, "agent-runtime"), t3_key(full_root, "storage")
    found["t3_keys"] = {"agent": agent_key, "storage": storage_key, "partial_agent": t3_key(root, "agent-runtime"),
                        "agent_digest": t3_digest(root / "t3refs/agent-runtime")}
    checks["t3_pass"] = zeta_check(module, index, root, "t3_pass", [
        tagged("WN-P-001", [agent_key]), tagged("WN-P-002", [agent_key, storage_key]),
        tagged("WN-P-004", [T3_CONTRACT_ONLY])], for_gate=True, t3_tags=tags, base_root=targets, t3_refs=full)
    refused_tags = [tagged("WN-P-002", [agent_key]), tagged("WN-P-004", ["no overlap, checked nightly-2026-12-05"])]
    checks["t3_refused"] = zeta_check(module, index, root, "t3_refused", copy.deepcopy(refused_tags), for_gate=True,
                                      t3_tags=tags, base_root=targets, t3_refs=full)
    checks["t3_plain"] = zeta_check(module, index, root, "t3_plain", refused_tags, t3_tags=tags)
    found["t3_refs_root"] = (root / "t3refs").as_posix()
    found["receipt_t3"] = module.compile_scope(index, zeta_scope(), root / "t3c", t3_tags=tags, t3_refs_root=root)
    found["t3c"] = {item.stem: json.loads(item.read_text(encoding="utf-8")) for item in sorted((root / "t3c").glob("WN-*.json"))}
    found["t3c_context"] = {item.name.split(".")[0]: item.read_text(encoding="utf-8")
                            for item in sorted((root / "t3c").glob("WN-*.context.md"))}
    module.compile_scope(index, zeta_scope(), root / "t3f", t3_tags=tags, t3_refs_root=full_root)
    found["t3f"] = {item.stem: json.loads(item.read_text(encoding="utf-8")) for item in sorted((root / "t3f").glob("WN-*.json"))}
    checks["t3_prefilled_gate"] = zeta_check(module, index, root, "t3_prefilled_gate", [
        fresh(worknode_id, "t3f") for worknode_id in ("WN-P-001", "WN-P-002", "WN-P-004")], for_gate=True, t3_tags=tags,
        base_root=targets, t3_refs=full)

    deferred = fresh("WN-P-004")
    deferred["deferred"][0]["criteria"] = ["Expired  records are removed\nby the sweep."]
    good_file = saved(root / "backport/good", [deferred])[0]
    pin = module.content_sha256(deferred)
    pinned = {key: value for key, value in deferred.items() if key not in ("status", "generation", "state_history")}
    recipe = hashlib.sha256(json.dumps(pinned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    pins = root / "backport/pins.json"
    pins.write_text(json.dumps({"WN-P-004": pin}), encoding="utf-8")
    widened = copy.deepcopy(deferred)
    widened["deferred"][0]["criteria"] = ["Expired records are removed by the sweep within 60 s."]
    bad_file = saved(root / "backport/bad", [widened])[0]
    found["bp_pass"] = {"runs": cli_runs(module, [["backport-check", "--root", str(root), f"{good_file}@{pin}"],
                                                  ["backport-check", "--root", str(root), "--pins", str(pins),
                                                   str(good_file)]]),
                        "recipe": pin == recipe.hexdigest(), "pin": pin}
    found["bp_refused"] = {"runs": cli_runs(module, [
        ["backport-check", "--root", str(root), f"{bad_file}@{module.content_sha256(widened)}"],
        ["backport-check", "--root", str(root), f"{good_file}@{'0' * 64}"]]), "pin": pin}

    for name, method, version in (("at_most_max", "max_of_repeated_runs", None), ("at_most_min", "min_of_repeated_runs", None),
                                  ("at_most_p05", "p05_of_repeated_runs", None),
                                  ("at_most_min_older", "min_of_repeated_runs", ROUND4)):
        checks[name] = zeta_check(module, index, root, name, [
            timed(method, 20, "Opening a store takes under 1 s.", "at_most", version)])

    def keyed(second: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["assumptions"] += [{"key": "default:batch-size", "kind": "default_answer", "value": "100",
                                     "source_ref": "ZE-001"},
                                    {"key": second, "kind": "default_answer", "value": "200", "source_ref": "ZE-001"}]
        return stamped(worknode, version) if version else worknode

    checks["keys_unique"] = zeta_check(module, index, root, "keys_unique", [keyed("default:batch-wait")])
    checks["keys_twice"] = zeta_check(module, index, root, "keys_twice", [keyed("default:batch-size")])
    checks["keys_twice_older"] = zeta_check(module, index, root, "keys_twice_older", [keyed("default:batch-size", ROUND4)])

    try:
        module.list_checks(module.CHECK_LIST + (("made-up-check", (), "--for-lunch", "", "a run that does not exist"),))
        found["listing_bad"] = None
    except ValueError as error:
        found["listing_bad"] = str(error)


def round6_variants(module: ModuleType, index: Any, root: Path, paths: dict[str, Path], fresh: Any, timed: Any,
                    graph: Any, checks: dict[str, tuple[list[str], list[str]]], found: dict[str, Any]) -> None:
    tags_path = root / "t3/t3-tags.json"
    tags = module.T3Tags(tags_path)
    full_root = root / "refs-full"
    full = module.T3Refs(full_root)
    targets = root / "base_targets"
    schema = root / "worknode.schema.json"
    receipt_a = root / "a/compile-receipt.json"
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": full, "base_root": targets}
    zeta_files = {relative: "" for relative in ZETA_BASE}
    agent_key, storage_key = found["t3_keys"]["agent"], found["t3_keys"]["storage"]

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        if hasattr(module, "render_test_binding"):
            worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def placed(worknode_id: str, writes: list[str], registers: list[tuple[str, str]],
               version: str | None = None) -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["request"]["write_set_candidates"] = writes
        worknode["registers_in"] = [{"file": file, "line": line} for file, line in registers]
        return stamped(worknode, version) if version else worknode

    def keyed(worknode_id: str, refs: list[str], source: str = "a") -> dict[str, Any]:
        worknode = fresh(worknode_id, source)
        worknode["t3_refs"] = refs
        return worknode

    def set_up(name: str, files: dict[str, str], worknodes: list[dict[str, Any]]) -> dict[str, Any]:
        base = made_base(root, f"r6_setup_{name}", files)
        before = written_tree(base)
        listed = saved(root / f"r6_setup_{name}_wn", worknodes)
        run = cli_runs(module, [["setup", "--base-root", str(base), *map(str, listed)]])[0]
        return {"run": run, "tree": written_tree(base), "unchanged": written_tree(base) == before, "base": base}

    eta = root / "eta"
    binding_root(eta)
    plan_root(eta, ETA_DOC, ETA_UNITS)
    plan_root(eta, THETA_DOC, THETA_UNITS)
    plan_root(eta, KAPPA_DOC, KAPPA_UNITS)
    plan_root(eta, KAPPA_DESIGN_DOC, KAPPA_DESIGN_UNITS)
    body_plan_root(eta, LAMBDA_DOC, LAMBDA_UNITS)
    with (eta / KAPPA_DESIGN_DOC).open("a", encoding="utf-8") as handle:
        handle.write(KAPPA_DESIGN_ENTRY)
    (eta / "Plans/Kappa_Catalog.md").write_text(KAPPA_CATALOG, encoding="utf-8")
    eta_index = module.PlanIndex(eta, None)
    found["eta"] = {}
    for name, units, pinned in (("carried", ["ET-001", "ET-002"], []), ("bare", ["ET-002"], []),
                                ("pinned", ["ET-002"], ["carried"]), ("historical", ["ET-003"], []),
                                ("shares", ["TH-001", "TH-002"], []), ("pointer", ["KA-001"], []),
                                ("body", ["LA-001", "LA-002"], [])):
        known = [path for other in pinned for path in sorted((eta / other).glob("WN-*.json"))]
        receipt = module.compile_scope(eta_index, eta_scope(units), eta / name, known_paths=known)
        found["eta"][name] = {"receipt": receipt, "made": {path.stem: json.loads(path.read_text(encoding="utf-8"))
                                                           for path in sorted((eta / name).glob("WN-*.json"))},
                              "packets": {path.name.removesuffix(".context.md"): path.read_text(encoding="utf-8")
                                          for path in sorted((eta / name).glob("WN-*.context.md"))}}
    (eta / "scope-bare.json").write_text(json.dumps(eta_scope(["ET-002"])), encoding="utf-8")
    found["eta_cli"] = {"run": cli_runs(module, [["--root", str(eta), "skeleton", str(eta / "scope-bare.json"), "--out",
                                                  str(eta / "cli-bare")]])[0],
                        "written": (eta / "cli-bare/compile-receipt.json").is_file()}
    found["eta_lookup"] = cli_runs(module, [["--root", str(eta), "lookup", "ET-003"]])[0]
    found["column"] = handled(module, COLUMN_DOC)
    found["amended"] = handled(module, AMENDED_DOC)

    first = fresh("WN-P-001")
    first["interface"] = list(ZETA_INTERFACE)
    middle = fresh("WN-P-005")
    middle["request"]["ordering"]["depends_on"] = ["WN-P-001"]
    known_files = {"WN-P-001": first, "WN-P-005": middle}
    middle["prerequisites"] = [module.prerequisite_entry("WN-P-001", known_files)]

    def chained(order: list[str]) -> dict[str, Any]:
        last = fresh("WN-P-006")
        last["request"]["ordering"]["depends_on"] = ["WN-P-001", "WN-P-005"]
        last["prerequisites"] = [module.prerequisite_entry(other, known_files) for other in order]
        return last

    checks["r6_prereq_ordered"] = zeta_check(module, index, root, "r6_prereq_ordered", [
        copy.deepcopy(first), copy.deepcopy(middle), chained(["WN-P-001", "WN-P-005"])])
    checks["r6_prereq_reversed"] = zeta_check(module, index, root, "r6_prereq_reversed", [
        copy.deepcopy(first), copy.deepcopy(middle), chained(["WN-P-005", "WN-P-001"])])
    provider = saved(root / "r6_provider", [copy.deepcopy(first)])

    def told(provides: list[str]) -> dict[str, Any]:
        worknode = fresh("WN-P-002")
        worknode["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": provides}]
        return worknode

    checks["r6_provides_right"] = zeta_check(module, index, root, "r6_provides_right", [told(list(ZETA_INTERFACE))],
                                             prerequisite_paths=provider)
    checks["r6_provides_wrong"] = zeta_check(module, index, root, "r6_provides_wrong", [told(["pub fn absent()"])],
                                             prerequisite_paths=provider)

    holder = fresh("WN-P-001")
    holder["request"]["write_set_candidates"] = ["crates/zeta/src/store"]
    inner = fresh("WN-P-003")
    inner["request"]["write_set_candidates"] = ["crates/zeta/src/store/cache.rs"]
    later = fresh("WN-P-002")
    later["request"]["write_set_candidates"] = ["crates/zeta/src/store/cache.rs"]
    checks["r6_overlap_unordered"] = zeta_check(module, index, root, "r6_overlap_unordered", [
        copy.deepcopy(holder), copy.deepcopy(inner)])
    checks["r6_overlap_ordered"] = zeta_check(module, index, root, "r6_overlap_ordered", [copy.deepcopy(holder), later])
    found["r6_overlap_recompile"] = recompiled(module, root / "recompile/r6_overlap", [
        rendered(copy.deepcopy(holder)), rendered(inner)], ["--workgraph", str(receipt_a)])

    regroup = root / "r6_regroup/WN-P-010.json"
    regroup.parent.mkdir(parents=True, exist_ok=True)
    regroup.write_text(json.dumps({"worknode_id": "WN-P-010", "status": "landed", "findings": [], "unit_parts": [
        {"plan_unit_id": "ZE-009", "leftovers": [{"acceptance_unit_ids": ["ZE-003-A001"], "what": "the status list",
                                                  "worknode_id": "WN-C-030",
                                                  "wake": [{"kind": "dependency_landed", "ref": "WN-C-030"}]}]}]}),
                       encoding="utf-8")
    scope_path = root / "r6_scope.json"
    scope_path.write_text(json.dumps(zeta_scope()), encoding="utf-8")
    found["r6_regroup_cli"] = cli_runs(module, [["--root", str(root), "skeleton", str(scope_path), "--out",
                                                 str(root / "r6_regroup_cli"), "--update-leftovers", str(regroup)]])[0]
    found["r6_regroup"] = module.compile_scope(index, zeta_scope(), root / "r6_regroup_out", update_paths=[regroup],
                                               graph=module.WorkGraph([paths["old_graph"]]))
    found["r6_regroup_file"] = json.loads(regroup.read_text(encoding="utf-8"))

    child = placed("WN-P-005", ["crates/zeta/src/child.rs"], [(ZETA_LIB, "mod child;")], "0.3.0")
    for name, lib in (("r6_entry_exact", "pub mod store;\nmod child;\n"),
                      ("r6_entry_cfg", "pub mod store;\n#[cfg(test)]\nmod child;\n"),
                      ("r6_entry_nested", "pub mod store;\nmod outer {\n    mod child;\n}\n")):
        base = made_base(root, f"base_{name}", dict(zeta_files, **{ZETA_LIB: lib}))
        checks[name] = zeta_check(module, index, root, name, [copy.deepcopy(child)], graph=graph, for_dispatch=True,
                                  base_root=base, t3_tags=tags, t3_refs=full)
    found["r6_setup_child"] = set_up("child", dict(SETUP_BASE, **{ZETA_LIB: SETUP_BASE[ZETA_LIB] + "pub mod child;\n"}), [
        placed("WN-P-005", ["crates/zeta/src/child.rs"], [(ZETA_LIB, "pub mod child;")])])
    found["r6_setup_form"] = set_up("form", dict(SETUP_BASE, **{ZETA_LIB: SETUP_BASE[ZETA_LIB] + "#[cfg(test)]\nmod child;\n"}),
                                    [placed("WN-P-005", ["crates/zeta/src/child.rs"], [(ZETA_LIB, "mod child;")])])
    found["r6_setup_paths"] = set_up("paths", SETUP_BASE, [
        placed("WN-P-005", [ZETA_LIB, "crates/zeta/src/child.rs"], [(ZETA_LIB, "mod child;")]),
        placed("WN-P-004", ["crates/zeta/tests/all/main.rs"], [])])
    user = placed("WN-P-002", ["crates/zeta/src/alpha.rs"], [])
    user["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": []}]
    found["r6_setup_chain"] = set_up("chain", SETUP_BASE, [
        placed("WN-P-001", ["crates/zeta/src/alpha.rs"], [(ZETA_LIB, "pub mod alpha;")]), user])
    found["r6_setup_attr"] = set_up("attr", dict(SETUP_BASE, **{
        ZETA_LIB: "#![forbid(unsafe_code)]\n\n#[cfg(any())]\nmod z;\npub mod store;\npub mod sweep;\n"}), [
        placed("WN-P-005", ["crates/zeta/src/a.rs"], [(ZETA_LIB, "mod a;")])])
    if shutil.which("cargo"):
        cargo = subprocess.run(["cargo", "check", "--offline", "--quiet", "--all-targets", "--manifest-path",
                                str(found["r6_setup_attr"]["base"] / "crates/zeta/Cargo.toml")], capture_output=True,
                               text=True, timeout=900, env=dict(os.environ, CARGO_TARGET_DIR=str(root / "cargo-target")))
        found["r6_setup_attr_cargo"] = (cargo.returncode, cargo.stderr[-3000:])

    gated = fresh("WN-P-002", "t3f")
    contract = fresh("WN-P-004", "t3f")
    contract["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": list(ZETA_INTERFACE)}]
    packets = {name: (root / "t3f" / f"{name}.context.md").read_text(encoding="utf-8") for name in ("WN-P-002", "WN-P-004")}
    found["r6_packet_gated"] = packets["WN-P-002"]
    found["r6_brief_gated"] = module.render_brief(index, gated, packets["WN-P-002"], None)
    found["r6_brief_contract"] = module.render_brief(index, contract, packets["WN-P-004"], None)
    found["r6_brief_screen"] = module.render_brief(index, fresh("WN-P-003"),
                                                   (root / "a/WN-P-003.context.md").read_text(encoding="utf-8"), None)
    speedy = timed("max_of_repeated_runs", 20, "Opening a store takes under 1 s.", "at_most")
    speedy["journeys"] = [{"journey_id": "J-zeta", "worknode_ids": ["WN-P-002"], "action": "Store then read a record.",
                           "result": "The read record equals the stored one.",
                           "second_look": "Read it again from a new reader.",
                           "check": copy.deepcopy(speedy["acceptance_items"][0]["check"])}]
    found["r6_brief_speed"] = module.render_brief(index, speedy, "", None)
    plain = fresh("WN-P-005")
    found["r6_plain_prerequisites"] = plain.get("prerequisites") or []
    found["r6_brief_plain"] = module.render_brief(index, plain, (root / "a/WN-P-005.context.md").read_text(encoding="utf-8"),
                                                  None)

    stale_root = root / "r6_stale"
    shutil.copytree(root / "Plans", stale_root / "Plans")
    widened = ["Expired records are removed by the sweep within 1 day."]
    for name, key in (("plan_units.jsonl", "acceptance_criteria"), ("acceptance_units.jsonl", "criterion")):
        index_path = stale_root / "Plans/.plan_index" / name
        rows = [json.loads(line) for line in index_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        for row in rows:
            if row.get("plan_unit_id") == "ZE-004":
                row[key] = list(widened) if key == "acceptance_criteria" else widened[0]
        index_path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    stale = fresh("WN-P-004")
    stale["deferred"][0]["criteria"] = list(widened)
    stale_file = saved(root / "r6_stale_wn", [stale])[0]
    found["r6_backport_stale"] = cli_runs(module, [["backport-check", "--root", str(stale_root),
                                                    f"{stale_file}@{module.content_sha256(stale)}"]])[0]

    rows = rows_fixture(False)
    right = hashlib.sha256(rows.encode("utf-8")).hexdigest()

    def journeyed(sha: str) -> dict[str, Any]:
        owner = fresh("WN-P-001")
        check = copy.deepcopy(owner["acceptance_items"][0]["check"])
        check["fixtures"] = [{"path": ZETA_ROWS, "sha256": sha}]
        owner["journeys"] = [{"journey_id": "J-zeta", "worknode_ids": ["WN-P-002"], "action": "Store then read a record.",
                              "result": "The read record equals the stored one.",
                              "second_look": "Read it again from a new reader.", "check": check}]
        return owner

    checks["r6_journey_fixture_right"] = zeta_check(module, index, root, "r6_journey_fixture_right", [journeyed(right)],
                                                    extra={ZETA_ROWS: rows})
    checks["r6_journey_fixture_wrong"] = zeta_check(module, index, root, "r6_journey_fixture_wrong", [journeyed("0" * 64)],
                                                    extra={ZETA_ROWS: rows})
    checks["r6_journey_fixture_missing"] = zeta_check(module, index, root, "r6_journey_fixture_missing", [journeyed(right)])

    foreign = fresh("WN-P-001")
    foreign["acceptance_items"][0]["source_acceptance_unit_ids"] = ["ZE-005-A001"]
    checks["r6_cited_foreign"] = zeta_check(module, index, root, "r6_cited_foreign", [foreign])
    checks["r6_cited_own"] = zeta_check(module, index, root, "r6_cited_own", [fresh("WN-P-001")])

    def released(verdict: str | None) -> dict[str, Any]:
        worknode = fresh("WN-P-004")
        if verdict is None:
            worknode["deferred"] = []
        else:
            worknode["deferred"][0].update(gate_verdict=verdict, criteria=["Expired records are removed by the sweep."])
        worknode["request"]["blocker_refs"] = []
        worknode["request"]["status"] = "request_draft"
        worknode["status"] = "draft"
        return worknode

    checks["r6_deferred_cleared"] = zeta_check(module, index, root, "r6_deferred_cleared", [released(None)])
    checks["r6_deferred_passed"] = zeta_check(module, index, root, "r6_deferred_passed", [released("pass")])

    refused_scope = dict(zeta_scope(), first_number=995)
    try:
        module.compile_scope(index, refused_scope, root / "r6_numbers_refused")
        found["r6_numbers"] = None
    except Exception as error:
        found["r6_numbers"] = f"{type(error).__name__}: {error}"
    found["r6_numbers_written"] = (root / "r6_numbers_refused").exists()
    module.compile_scope(index, dict(zeta_scope(), first_number=994), root / "r6_numbers_fit")
    found["r6_numbers_fit"] = sorted(path.stem for path in (root / "r6_numbers_fit").glob("WN-*.json"))
    big_path = root / "r6_numbers_scope.json"
    big_path.write_text(json.dumps(refused_scope), encoding="utf-8")
    found["r6_numbers_cli"] = cli_runs(module, [["--root", str(root), "skeleton", str(big_path), "--out",
                                                 str(root / "r6_numbers_cli")]])[0]

    def limited(value: str) -> tuple[dict[str, Any], dict[str, str]]:
        content = rows_fixture(False).replace('"max_seconds": 30}]', f'"max_seconds": {value}}}]')
        worknode = fresh("WN-P-001")
        worknode["acceptance_items"][0]["check"]["fixtures"] = [
            {"path": ZETA_ROWS, "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()}]
        return worknode, {ZETA_ROWS: content}

    for name, value in (("r6_rows_finite", "0.5"), ("r6_rows_infinite", "1e999")):
        made, extra = limited(value)
        checks[name] = zeta_check(module, index, root, name, [made], extra=extra)

    checks["r6_t3_stale"] = zeta_check(module, index, root, "r6_t3_stale", [
        keyed("WN-P-001", ["t3:agent-runtime@" + "0" * 16])], **gate)
    checks["r6_t3_bare"] = zeta_check(module, index, root, "r6_t3_bare", [keyed("WN-P-001", ["t3:agent-runtime"])], **gate)
    checks["r6_t3_absent"] = zeta_check(module, index, root, "r6_t3_absent", [
        keyed("WN-P-001", [agent_key, "t3:sweep@0123456789abcdef"])], **gate)
    checks["r6_t3_plain"] = zeta_check(module, index, root, "r6_t3_plain", [
        keyed("WN-P-001", ["t3:agent-runtime@" + "0" * 16])], t3_tags=tags, t3_refs=full)
    t3_file = saved(root / "r6_gate_t3", [rendered(fresh("WN-P-002", "t3f"))])[0]
    found["r6_gate_t3"] = cli_runs(module, [["--root", str(root), "check", str(t3_file), "--schema", str(schema), "--for-gate",
                                             "--t3-tags", str(tags_path), "--t3-refs-root", str(full_root), "--base-root",
                                             str(targets)]])[0]
    skeletons: dict[str, Any] = {}
    for name in ("P", "C", "S4"):
        scope_file = root / f"r6_t3_scope_{name}.json"
        scope_file.write_text(json.dumps(dict(zeta_scope(), set=name)), encoding="utf-8")
        out = root / f"r6_t3_{name}"
        run = cli_runs(module, [["--root", str(root), "skeleton", str(scope_file), "--out", str(out), "--t3-tags",
                                 str(tags_path), "--t3-refs-root", str(root)]])[0]
        receipt_path = out / "compile-receipt.json"
        skeletons[name] = {"run": run, "written": sorted(item.name for item in out.glob("*")) if out.exists() else [],
                           "receipt": json.loads(receipt_path.read_text(encoding="utf-8")) if receipt_path.exists() else None}
    found["r6_t3_skeleton"] = skeletons

    pending_path = root / "t3/t3-tags-pending.json"
    pending_path.write_text(json.dumps(PENDING_TAGS), encoding="utf-8")
    pending_tags = module.T3Tags(pending_path)
    screens_root = reference_folder(root / "refs-screens", dict(T3_FULL, screens={"README.md": "Screens reference.\n"}))
    found["r6_pending"] = {"screens_key": t3_key(screens_root, "screens")}
    for name, refs_root, scope_set in (("waiting", full_root, "P"), ("early", full_root, "C"), ("ready", screens_root, "P")):
        receipt = module.compile_scope(index, dict(zeta_scope(), set=scope_set), root / f"r6_pending_{name}",
                                       t3_tags=pending_tags, t3_refs_root=refs_root)
        made = json.loads((root / f"r6_pending_{name}" / f"WN-{scope_set}-003.json").read_text(encoding="utf-8"))
        found["r6_pending"][name] = {"receipt": receipt, "refs": made.get("t3_refs")}

    recipe = reference_folder(root / "r6_recipe", {"T3ISO": FABLE_FOLDER})
    area = recipe / "t3refs/T3ISO"
    plain_digest = module.T3Refs(recipe).digest("T3ISO")
    (area / ".DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1")
    (area / ".git").mkdir()
    (area / ".git/HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    dotted = module.T3Refs(recipe)
    found["r6_recipe"] = {"plain": plain_digest, "dotted": dotted.digest("T3ISO"), "key": dotted.key("T3ISO"),
                          "trouble": dotted.trouble("T3ISO")}
    (area / "cases").mkdir()
    (area / "cases/second.md").write_text("F2: a reader never sees a half-written token\n", encoding="utf-8")
    found["r6_recipe"].update(nested=module.T3Refs(recipe).digest("T3ISO"), nested_wanted=t3_digest(area))

    linked_root = reference_folder(root / "refs-linked", T3_FULL)
    (linked_root / "t3refs/storage/link.md").symlink_to(linked_root / "t3refs/storage/README.md")
    unreadable_root = reference_folder(root / "refs-unreadable", T3_FULL)
    locked = unreadable_root / "t3refs/storage/cases/expiry.md"
    root_linked = root / "refs-root-linked"
    root_linked.mkdir()
    (root_linked / "t3refs").symlink_to(reference_folder(root / "refs-root-target", T3_FULL) / "t3refs")
    locked.chmod(0)
    found["r6_refused_refs"] = {"readable_as_locked": os.access(locked, os.R_OK)}
    try:
        for name, refs_root in (("linked", linked_root), ("unreadable", unreadable_root), ("root_linked", root_linked)):
            receipt = module.compile_scope(index, dict(zeta_scope(), set="C"), root / f"r6_refused_{name}", t3_tags=tags,
                                           t3_refs_root=refs_root)
            checks[f"r6_refused_{name}"] = zeta_check(module, index, root, f"r6_refused_{name}", [
                keyed("WN-P-002", [agent_key, storage_key])], t3_tags=tags, t3_refs=module.T3Refs(refs_root))
            refusal = recompiled(module, root / f"recompile/r6_refused_{name}", [rendered(fresh("WN-P-002", "t3f"))], [
                "--t3-tags", str(tags_path), "--t3-refs-root", str(refs_root)])
            found["r6_refused_refs"][name] = {"receipt": receipt, "recompile": refusal}
    finally:
        locked.chmod(0o644)

    t3_options = ["--t3-tags", str(tags_path), "--t3-refs-root", str(full_root)]
    refreshing = [rendered(fresh("WN-P-002", "t3f")), rendered(fresh("WN-P-001", "t3f"))]
    refreshing[0]["t3_refs"] = ["t3:agent-runtime", "t3:storage@" + "0" * 16]
    refreshing[1]["t3_refs"] = [agent_key, "t3:storage"]
    found["r6_rc_t3"] = recompiled(module, root / "recompile/r6_t3", refreshing, t3_options)
    found["r6_rc_t3_again"] = recompiled(module, root / "recompile/r6_t3_again",
                                         copy.deepcopy(list(found["r6_rc_t3"]["after"].values())), t3_options)
    drafter = rendered(fresh("WN-P-001", "t3f"))
    drafter["t3_refs"] = [agent_key, "t3:sweep@0123456789abcdef"]
    found["r6_rc_t3_refused"] = recompiled(module, root / "recompile/r6_t3_refused", [drafter], t3_options)
    early = rendered(fresh("WN-P-001", "t3f"))
    early.pop("t3_refs", None)
    early["provenance"]["compiler_version"] = "0.3.0"
    found["r6_rc_t3_early"] = recompiled(module, root / "recompile/r6_t3_early", [early], t3_options)
    untouched = rendered(fresh("WN-P-004"))
    untouched["request"].update(acceptance_criteria=[], status="request_draft", blocker_refs=[])
    found["r6_rc_criteria_only"] = recompiled(module, root / "recompile/r6_criteria_only", [untouched], [])
    handed = rendered(fresh("WN-P-001"))
    handed.update(status="intake_pending", generation=2)
    handed["request"]["acceptance_criteria"] = []
    settled = rendered(fresh("WN-P-003"))
    settled.update(status="intake_pending", generation=2)
    drafted = rendered(fresh("WN-P-005"))
    drafted["request"]["acceptance_criteria"] = []
    found["r6_rc_generation"] = recompiled(module, root / "recompile/r6_generation", [handed, settled, drafted], [])

    empty = fresh("WN-P-001")
    empty["request"]["acceptance_criteria"] = []
    checks["r6_criteria_empty"] = zeta_check(module, index, root, "r6_criteria_empty", [copy.deepcopy(empty)],
                                             keep_criteria=True)
    checks["r6_criteria_empty_gate"] = zeta_check(module, index, root, "r6_criteria_empty_gate", [copy.deepcopy(empty)],
                                                  keep_criteria=True, **gate)
    checks["r6_criteria_empty_dispatch"] = zeta_check(module, index, root, "r6_criteria_empty_dispatch", [empty],
                                                      keep_criteria=True, for_dispatch=True, t3_tags=tags, t3_refs=full)
    differ = stamped(fresh("WN-P-001"), "0.3.0")
    differ["request"]["acceptance_criteria"] = ["A criterion written before the items changed."]
    checks["r6_criteria_differ_old"] = zeta_check(module, index, root, "r6_criteria_differ_old", [differ], keep_criteria=True)

    both = placed("WN-P-005", [ZETA_LIB, "crates/zeta/src/purge.rs"], [(ZETA_LIB, "pub mod purge;")], "0.5.0")
    checks["r6_both_older_plain"] = zeta_check(module, index, root, "r6_both_older_plain", [copy.deepcopy(both)])
    checks["r6_both_older_gate"] = zeta_check(module, index, root, "r6_both_older_gate", [both], graph=graph, **gate)


def round7_variants(module: ModuleType, index: Any, root: Path, paths: dict[str, Path], fresh: Any, timed: Any,
                    graph: Any, checks: dict[str, tuple[list[str], list[str]]], found: dict[str, Any]) -> None:
    tags_path = root / "t3/t3-tags.json"
    tags = module.T3Tags(tags_path)
    full_root = root / "refs-full"
    full = module.T3Refs(full_root)
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": full, "base_root": root / "base_targets"}
    dispatch = {"for_dispatch": True, "t3_tags": tags, "t3_refs": full}
    old_graph = module.WorkGraph([paths["old_graph"]])
    agent_key, storage_key = found["t3_keys"]["agent"], found["t3_keys"]["storage"]
    stale_storage = "t3:storage@" + "0" * 16

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def criteria_only(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        criteria_only(worknode)
        if hasattr(module, "render_test_binding"):
            worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError) as error:
            found["round7_error"] = f"{found.get('round7_error', '')} {name}: {type(error).__name__} {error};"

    def journey_for(owner: dict[str, Any], listed: list[str], traced: bool = True) -> dict[str, Any]:
        check = copy.deepcopy(owner["acceptance_items"][0]["check"])
        check.update(check_id=R7_JOURNEY_CHECK, level="visual", oracle="screenshot", required_artifact=R7_JOURNEY_SHOT,
                     completion_command=R7_JOURNEY_COMMAND, broken_copy="A reader that returns the record before the "
                                                                        "store has written it.")
        journey = {"journey_id": "J-zeta", "worknode_ids": listed, "action": "Store then read a record.",
                   "result": "The read record equals the stored one.", "second_look": "Read it again from a new reader.",
                   "check": check}
        if traced:
            journey["source_acceptance_unit_ids"] = list(owner["acceptance_items"][0]["source_acceptance_unit_ids"])
        return journey

    def owning(listed: list[str], traced: bool = True, worknode_id: str = "WN-P-001") -> dict[str, Any]:
        owner = fresh(worknode_id)
        owner["acceptance_items"][0]["check"]["check_id"] = R7_ITEM_CHECK
        owner["journeys"] = [journey_for(owner, listed, traced)]
        return owner

    binder = owning(["WN-P-002"])
    binder["acceptance_items"][0]["check"].update(check_id=R7_ITEM_CHECK, completion_command=R7_JOURNEY_COMMAND,
                                                  required_artifact="none")
    attempt("binding", lambda: found.update(r7_binding_render={
        "worknode": copy.deepcopy(binder), "binding": module.render_test_binding(binder, index),
        "skeleton": copy.deepcopy(fresh("WN-P-001")["request"]["test_binding"])}))
    checks["r7_binding_empty"] = zeta_check(module, index, root, "r7_binding_empty", [fresh("WN-P-001")], keep_binding=True)
    checks["r7_binding_empty_gate"] = zeta_check(module, index, root, "r7_binding_empty_gate", [fresh("WN-P-001")],
                                                 keep_binding=True, **gate)
    missing = fresh("WN-P-001")
    del missing["request"]["test_binding"]
    checks["r7_binding_missing_dispatch"] = zeta_check(module, index, root, "r7_binding_missing_dispatch", [missing],
                                                       keep_binding=True, **dispatch)
    for name, version in (("r7_binding_differ", None), ("r7_binding_differ_old", "0.3.0")):
        differ = rendered(fresh("WN-P-001"))
        differ["request"]["test_binding"]["expected_artifacts"] = ["target/zeta/other.png"]
        checks[name] = zeta_check(module, index, root, name, [stamped(differ, version) if version else differ],
                                  keep_binding=True)
    checks["r7_binding_rendered"] = zeta_check(module, index, root, "r7_binding_rendered", [rendered(fresh("WN-P-001"))],
                                               keep_binding=True)
    peer_file = saved(root / "recompile/r7_binding_peer", [rendered(fresh("WN-P-002"))])[0]
    found["r7_rc_binding"] = recompiled(module, root / "recompile/r7_binding", [criteria_only(copy.deepcopy(binder))],
                                        ["--worknodes", str(peer_file)])

    second = fresh("WN-P-002")
    checks["r7_journey_known"] = zeta_check(module, index, root, "r7_journey_known", [
        owning(["WN-P-001"], worknode_id="WN-P-002"), fresh("WN-P-001")])
    phased_graph_path = root / "r10/phased-receipt.json"
    phased_graph_path.parent.mkdir(parents=True, exist_ok=True)
    phased_graph_path.write_text(json.dumps({"stage": "workgraph_construction", "compiler_version": ROUND10, "coverage": {},
                                             "worknodes": [{"worknode_id": "WN-C-030", "unit_ids": ["ZE-003"],
                                                            "build_phase": "core_runtime"}]}), encoding="utf-8")
    checks["r7_journey_graph"] = zeta_check(module, index, root, "r7_journey_graph", [owning(["WN-C-030"])],
                                            graph=module.WorkGraph([phased_graph_path]))
    checks["r10_journey_old_graph"] = zeta_check(module, index, root, "r10_journey_old_graph", [owning(["WN-C-030"])],
                                                 graph=old_graph)
    checks["r7_journey_unknown"] = zeta_check(module, index, root, "r7_journey_unknown", [owning(["WN-P-404"])])
    checks["r7_journey_untraced"] = zeta_check(module, index, root, "r7_journey_untraced", [
        owning(["WN-P-002"], traced=False), copy.deepcopy(second)])
    checks["r7_journey_old"] = zeta_check(module, index, root, "r7_journey_old", [stamped(owning(["WN-P-404"]), "0.9.0")])
    checks["r7_journey_old_gate"] = zeta_check(module, index, root, "r7_journey_old_gate", [
        stamped(owning(["WN-P-404"]), "0.9.0")], **gate)
    after_owner = fresh("WN-P-002")
    after_owner["request"]["ordering"]["depends_on"] = ["WN-P-001"]
    checks["r7_journey_cycle"] = zeta_check(module, index, root, "r7_journey_cycle", [owning(["WN-P-002"]),
                                                                                      copy.deepcopy(after_owner)])
    found["r7_rc_journey_cycle"] = recompiled(module, root / "recompile/r7_journey_cycle", [
        rendered(owning(["WN-P-002"])), rendered(copy.deepcopy(after_owner))], [])
    sharing_owner = owning(["WN-P-003"])
    sharing_owner["request"]["write_set_candidates"] = [SHARED_WRITE]
    sharing_owner["request"]["ordering"]["build_phase"] = "gui_shell"
    sharing_listed = fresh("WN-P-003")
    sharing_listed["request"]["write_set_candidates"] = [SHARED_WRITE]
    found["r7_rc_journey_order"] = recompiled(module, root / "recompile/r7_journey_order", [
        rendered(sharing_owner), rendered(sharing_listed)], [])

    def wired(rows: list[dict[str, Any]], version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-003")
        worknode["wiring"] = rows
        return stamped(worknode, version) if version else worknode

    checks["r7_wiring_pass"] = zeta_check(module, index, root, "r7_wiring_pass", [wired(R7_WIRING_GOOD)])
    checks["r7_wiring_refused"] = zeta_check(module, index, root, "r7_wiring_refused", [wired(R7_WIRING_BAD)])
    checks["r7_wiring_old"] = zeta_check(module, index, root, "r7_wiring_old", [wired(R7_WIRING_BAD, "0.9.0")])

    def evidenced(**fields: Any) -> dict[str, Any]:
        worknode = rendered(fresh("WN-P-004"))
        worknode["deferred"][0].update(gate_verdict="pass", criteria=["Expired records are removed by the sweep."],
                                       completeness_check_ref="gate/WN-P-004/completeness.json",
                                       test_binding_receipt_ref="recompile/recompile-receipt.json#WN-P-004")
        worknode["deferred"][0].update(fields)
        return worknode

    bare = evidenced(test_binding_receipt_ref=None)
    bare["request"].update(blocker_refs=[], status="request_draft")
    bare["status"] = "draft"
    bare["state_history"].append({"state": "draft", "at": "2026-12-06T00:00:00Z", "generation": 0,
                                  "reason": "unblocked by hand"})
    checks["r7_evidence_missing"] = zeta_check(module, index, root, "r7_evidence_missing", [copy.deepcopy(bare)], **dispatch)
    checks["r7_evidence_old"] = zeta_check(module, index, root, "r7_evidence_old", [stamped(bare, "0.3.0")], **dispatch)

    def routed(creative: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["request"]["capability_lane"] = "gui_frontend_worker"
        worknode["creative"] = creative
        if creative != "none":
            worknode["creative_reason"] = "The status panel has no pinned design."
        return stamped(worknode, version) if version else worknode

    checks["r7_route_refused"] = zeta_check(module, index, root, "r7_route_refused", [routed("none")])
    checks["r7_route_pass"] = zeta_check(module, index, root, "r7_route_pass", [routed("creative")])
    checks["r7_route_old"] = zeta_check(module, index, root, "r7_route_old", [routed("none", "0.9.0")])

    good = root / "stores/good.jsonl"

    def managed(decision_id: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["decision_records"].append({"decision_id": decision_id, "source": "managing_decision",
                                             "plan_unit_ids": ["ZE-001"], "overrides_text": False, "tier": "safest_reading",
                                             "evidence": [{"ref": ZETA_DOC, "text": "The store keeps records."}]})
        worknode["findings"].append({"finding_id": "F-ZE-001-order", "kind": "contract_gap", "plan_unit_id": "ZE-001",
                                     "text": "The store order is unstated.", "disposition": "managing_decision",
                                     "decision_id": decision_id, "severity": "medium"})
        return stamped(worknode, version) if version else worknode

    checks["r7_gap_superseded"] = zeta_check(module, index, root, "r7_gap_superseded", [managed("MD-ZE-000")],
                                             decision_store=good)
    checks["r7_gap_decided"] = zeta_check(module, index, root, "r7_gap_decided", [managed("MD-ZE-001")],
                                          decision_store=good)
    checks["r7_gap_old_plain"] = zeta_check(module, index, root, "r7_gap_old_plain", [managed("MD-ZE-000", "0.4.0")],
                                            decision_store=good)
    checks["r7_gap_old_gate"] = zeta_check(module, index, root, "r7_gap_old_gate", [managed("MD-ZE-000", "0.3.0")],
                                           decision_store=good, **gate)

    def prefilled(prefill: list[str] | None, refs: list[str]) -> dict[str, Any]:
        worknode = rendered(fresh("WN-P-001", "t3f"))
        worknode["t3_refs"] = refs
        if prefill is None:
            worknode.pop("t3_refs_prefill", None)
        else:
            worknode["t3_refs_prefill"] = prefill
        return worknode

    t3_options = ["--t3-tags", str(tags_path), "--t3-refs-root", str(full_root)]
    found["r7_prefill_skeleton"] = {name: {"refs": document.get("t3_refs"), "prefill": document.get("t3_refs_prefill")}
                                    for name, document in found["t3f"].items()}
    found["r7_rc_prefill_dropped"] = recompiled(module, root / "recompile/r7_prefill_dropped", [
        prefilled([agent_key, stale_storage], [agent_key, stale_storage])], t3_options)
    dropped_after = list(found["r7_rc_prefill_dropped"]["after"].values())
    found["r7_rc_prefill_again"] = recompiled(module, root / "recompile/r7_prefill_again",
                                              copy.deepcopy(dropped_after), t3_options)
    found["r7_rc_prefill_kept"] = recompiled(module, root / "recompile/r7_prefill_kept", [
        prefilled([agent_key], [agent_key, stale_storage])], t3_options)
    found["r7_rc_prefill_none"] = recompiled(module, root / "recompile/r7_prefill_none", [
        prefilled(None, [agent_key, stale_storage])], t3_options)
    found["r7_rc_prefill_skeleton"] = recompiled(module, root / "recompile/r7_prefill_skeleton", [
        rendered(fresh("WN-P-001", "t3f"))], t3_options)

    for name, method, runs, bound in (("r7_speed_p999", "p99.9_of_repeated_runs", 1000, "at_most"),
                                      ("r7_speed_p999_short", "p99.9_of_repeated_runs", 999, "at_most"),
                                      ("r7_speed_p9999", "p99.99_of_repeated_runs", 10000, "at_most"),
                                      ("r7_speed_p9999_short", "p99.99_of_repeated_runs", 9999, "at_most"),
                                      ("r7_speed_mirrored", "p00.1_of_repeated_runs", 1000, "at_least"),
                                      ("r7_speed_mirrored_short", "p00.1_of_repeated_runs", 999, "at_least"),
                                      ("r7_speed_low_at_most", "p49.9_of_repeated_runs", 1000, "at_most"),
                                      ("r7_speed_high_at_least", "p50.1_of_repeated_runs", 1000, "at_least")):
        worknode = timed(method, runs, "Opening a store takes under 1 s.", bound)
        worknode["acceptance_items"][0]["check"]["speed"]["strict"] = True
        checks[name] = zeta_check(module, index, root, name, [worknode])
    strict = timed("p99.9_of_repeated_runs", 1000, "Opening a store takes under 1 s.", "at_most")
    strict["acceptance_items"][0]["check"]["speed"]["strict"] = True
    attempt("strict", lambda: found.update(r7_brief_strict=module.render_brief(index, strict, "", None)))

    schema = root / "worknode.schema.json"
    stores = root / "r7_stores"
    stores.mkdir()
    separated = dict(decision("MD-ZE-001", ZETA_GAP_KEY), answer="Arrival order. Then by key.")
    (stores / "separator.jsonl").write_text(json.dumps(separated, ensure_ascii=False) + "\n", encoding="utf-8")
    (stores / "carriage.jsonl").write_text(json.dumps(decision("MD-ZE-000", ZETA_GAP_KEY, "superseded")) + "\r"
                                           + json.dumps(decision("MD-ZE-001", ZETA_GAP_KEY)) + "\n", encoding="utf-8")
    found["r7_jsonl"] = {}
    for name in ("separator", "carriage"):
        store = module.DecisionStore(stores / f"{name}.jsonl", schema)
        found["r7_jsonl"][name] = {"records": {key: value.get("answer") for key, value in store.records.items()},
                                   "problems": list(store.problems)}
    plans = root / "r7_jsonl_plans"
    shutil.copytree(root / "Plans", plans / "Plans")
    acceptance = plans / "Plans/.plan_index/acceptance_units.jsonl"
    rows = [json.loads(line) for line in acceptance.read_text(encoding="utf-8").split("\n") if line.strip()]
    for row in rows:
        if row.get("acceptance_unit_id") == "ZE-004-A001":
            row["criterion"] = row["criterion"] + " Swept records leave no trace."
    acceptance.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    separated_index = module.PlanIndex(plans, None)
    found["r7_jsonl"]["index"] = [record.get("criterion") for record in separated_index.acceptance.get("ZE-004", [])]

    def stated(status: str, last: str, featured: bool = True) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["status"] = status
        worknode["state_history"] = [{"state": "draft", "at": "2026-12-06T00:00:00Z", "generation": 0, "reason": "compiled"},
                                     {"state": last, "at": "2026-12-06T01:00:00Z", "generation": 0, "reason": "handed off"}]
        if featured:
            worknode["features"] = [{"id": "feat-zeta-store", "name": "Zeta store", "journeys": [], "source": "hand"}]
        return worknode

    checks["r7_status_match"] = zeta_check(module, index, root, "r7_status_match", [stated("ready", "ready")])
    checks["r7_status_differ"] = zeta_check(module, index, root, "r7_status_differ", [
        stamped(stated("ready", "started"), R7_VERSION)])
    checks["r7_features_later"] = zeta_check(module, index, root, "r7_features_later", [stated("ready", "ready", False)])

    def copied(version: str | None = None, drop_item: bool = True, blank_journey: bool = True) -> dict[str, Any]:
        worknode = owning(["WN-P-002"])
        if drop_item:
            worknode["acceptance_items"][0]["check"].pop("broken_copy", None)
        if blank_journey:
            worknode["journeys"][0]["check"]["broken_copy"] = "  "
        return stamped(worknode, version) if version else worknode

    checks["r7_broken_pass"] = zeta_check(module, index, root, "r7_broken_pass", [
        copied(drop_item=False, blank_journey=False), copy.deepcopy(second)])
    checks["r7_broken_missing"] = zeta_check(module, index, root, "r7_broken_missing", [copied(), copy.deepcopy(second)])
    checks["r7_broken_old"] = zeta_check(module, index, root, "r7_broken_old", [copied("0.3.0"), copy.deepcopy(second)])
    checks["r7_broken_old_dispatch"] = zeta_check(module, index, root, "r7_broken_old_dispatch", [
        copied("0.3.0"), copy.deepcopy(second)], **dispatch)

    def staying(version: str | None = None) -> dict[str, Any]:
        worknode = copied(version, blank_journey=False)
        worknode["acceptance_items"][0]["check"]["loop_kind"] = "stays"
        return worknode

    checks["r7_broken_stays_old"] = zeta_check(module, index, root, "r7_broken_stays_old", [
        staying("0.9.0"), copy.deepcopy(second)], **dispatch)
    checks["r7_broken_stays_new"] = zeta_check(module, index, root, "r7_broken_stays_new", [staying(), copy.deepcopy(second)])

    catalogue_folder = root / "r7_catalogue"
    shutil.copytree(paths["catalogue"].parent, catalogue_folder)
    (catalogue_folder / "manifests").mkdir(exist_ok=True)
    manifest_path = catalogue_folder / "manifests/scr-zeta-status.json"
    pinned_manifest = pinned_shots(catalogue_folder, R7_MANIFEST)
    own_catalogue(catalogue_folder / paths["catalogue"].name, pinned_manifest)
    found["r7_manifest"] = pinned_manifest
    manifest_path.write_text(json.dumps(pinned_manifest), encoding="utf-8")
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    catalogue = module.ScreenCatalogue(catalogue_folder / paths["catalogue"].name)
    plain_catalogue = module.ScreenCatalogue(paths["catalogue"])
    found["r7_catalogue"] = {"manifest_sha": manifest_sha, "matches": {
        name: plain_catalogue.design_source(screen) for name, screen in (
            ("look", ZETA_SCREEN), ("no_look", {key: value for key, value in ZETA_SCREEN.items() if key != "look"}),
            ("theme_only", dict({key: value for key, value in ZETA_SCREEN.items() if key != "look"},
                                theme="basic-dark")),
            ("other_look", dict(ZETA_SCREEN, look="basic-light")),
            ("token_theme", dict(ZETA_SCREEN, theme="tokens/theme.slint")))}}
    undesigned = rendered(fresh("WN-P-003"))
    undesigned.pop("design_source", None)
    found["r7_rc_design"] = recompiled(module, root / "recompile/r7_design", [copy.deepcopy(undesigned)], [
        "--screen-catalogue", str(catalogue.path)])
    found["r7_rc_design_plain"] = recompiled(module, root / "recompile/r7_design_plain", [copy.deepcopy(undesigned)], [
        "--screen-catalogue", str(plain_catalogue.path)])

    def bare_gui(version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-003", "b")
        worknode["creative"] = "gui"
        worknode["creative_reason"] = "a faithful copy"
        worknode.pop("design_source", None)
        return stamped(worknode, version) if version else worknode

    checks["r7_design_note"] = zeta_check(module, index, root, "r7_design_note", [bare_gui()], catalogue=plain_catalogue)
    checks["r7_design_note_bare"] = zeta_check(module, index, root, "r7_design_note_bare", [bare_gui()])
    checks["r7_design_gate"] = zeta_check(module, index, root, "r7_design_gate", [bare_gui("0.6.0")], **gate)
    checks["r7_design_dispatch"] = zeta_check(module, index, root, "r7_design_dispatch", [bare_gui()], **dispatch)

    def manifested(sha: str) -> dict[str, Any]:
        worknode = fresh("WN-P-003")
        worknode["design_source"] = dict(worknode["design_source"], manifest={"path": "manifests/scr-zeta-status.json",
                                                                             "sha256": sha})
        return worknode

    checks["r7_manifest_ok"] = zeta_check(module, index, root, "r7_manifest_ok", [manifested(manifest_sha)],
                                          catalogue=catalogue, **dispatch)
    checks["r7_manifest_changed"] = zeta_check(module, index, root, "r7_manifest_changed", [manifested("0" * 64)],
                                               catalogue=catalogue, **dispatch)
    checks["r7_manifest_plain"] = zeta_check(module, index, root, "r7_manifest_plain", [manifested("0" * 64)],
                                             catalogue=catalogue)

    def digest_section() -> None:
        worked = reference_folder(root / "r7_digest_worked", {"T3ISO": FABLE_FOLDER})
        (worked / "t3refs/T3ISO/.DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1")
        digests: dict[str, Any] = {}

        def digested(name: str, refs_root: Path) -> None:
            refs = module.T3Refs(refs_root)
            digests[name] = {"digest": refs.digest("T3ISO"), "trouble": refs.trouble("T3ISO"), "key": refs.key("T3ISO")}

        digested("worked", worked)
        as_file = root / "r7_digest_file"
        (as_file / "t3refs").mkdir(parents=True)
        (as_file / "t3refs/T3ISO").write_text("not a folder\n", encoding="utf-8")
        digested("file", as_file)
        linked = reference_folder(root / "r7_digest_dot_link", {"T3ISO": FABLE_FOLDER})
        (linked / "t3refs/T3ISO/.git").mkdir()
        (linked / "t3refs/T3ISO/.git/HEAD").symlink_to(linked / "t3refs/T3ISO/reference.md")
        digested("dot_folder_link", linked)
        dot_link = reference_folder(root / "r7_digest_dot_name_link", {"T3ISO": FABLE_FOLDER})
        (dot_link / "t3refs/T3ISO/.link").symlink_to(dot_link / "t3refs/T3ISO/reference.md")
        digested("dot_name_link", dot_link)
        empty = root / "r7_digest_empty"
        (empty / "t3refs/T3ISO").mkdir(parents=True)
        digested("empty", empty)
        locked_root = reference_folder(root / "r7_digest_locked", {"T3ISO": FABLE_FOLDER})
        locked_file = locked_root / "t3refs/T3ISO/.secret"
        locked_file.write_text("hidden\n", encoding="utf-8")
        shut_root = reference_folder(root / "r7_digest_shut", {"T3ISO": FABLE_FOLDER})
        shut_folder = shut_root / "t3refs/T3ISO/.cache"
        shut_folder.mkdir()
        locked_file.chmod(0)
        shut_folder.chmod(0)
        try:
            digests["readable_as_locked"] = os.access(locked_file, os.R_OK) or os.access(shut_folder, os.R_OK)
            digested("dot_file_unreadable", locked_root)
            digested("dot_folder_unreadable", shut_root)
        finally:
            locked_file.chmod(0o644)
            shut_folder.chmod(0o755)
        found["r7_digest"] = digests

    attempt("digest", digest_section)

    def left_unnamed(version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-005")
        del worknode["unit_parts"][0]["leftovers"]
        worknode["unit_parts"][0]["left_acceptance_unit_ids"] = ["ZE-005-A003"]
        return stamped(worknode, version) if version else worknode

    checks["r7_trace_left_note"] = zeta_check(module, index, root, "r7_trace_left_note", [left_unnamed(R7_VERSION)])
    checks["r7_trace_left_gate"] = zeta_check(module, index, root, "r7_trace_left_gate", [left_unnamed(R7_VERSION)],
                                              **gate)
    checks["r7_trace_left_dispatch"] = zeta_check(module, index, root, "r7_trace_left_dispatch",
                                                  [left_unnamed(R7_VERSION)], **dispatch)
    checks["r7_trace_left_old"] = zeta_check(module, index, root, "r7_trace_left_old", [left_unnamed("0.9.0")])
    retired_plans = root / "r7_retired_plans"
    shutil.copytree(root / "Plans", retired_plans / "Plans")
    retired_rows = retired_plans / "Plans/.plan_index/acceptance_units.jsonl"
    rows = [json.loads(line) for line in retired_rows.read_text(encoding="utf-8").split("\n") if line.strip()]
    for row in rows:
        if row.get("acceptance_unit_id") == "ZE-005-A003":
            row["criterion"] = f"{R7_RETIRED_LABEL}: {row['criterion']}"
    retired_rows.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    checks["r7_trace_retired"] = zeta_check(module, module.PlanIndex(retired_plans, None), root, "r7_trace_retired",
                                            [fresh("WN-P-005")])
    dotted_refs = reference_folder(root / "r7_refs_dot_link", T3_FULL)
    (dotted_refs / "t3refs/storage/.git").mkdir()
    (dotted_refs / "t3refs/storage/.git/link").symlink_to(dotted_refs / "t3refs/storage/README.md")
    keyed = fresh("WN-P-002")
    keyed["t3_refs"] = [agent_key, storage_key]
    checks["r7_refs_dot_link"] = zeta_check(module, index, root, "r7_refs_dot_link", [keyed], t3_tags=tags,
                                            t3_refs=module.T3Refs(dotted_refs))

    def brief_section(briefed: dict[str, Any], catalogue: Any) -> None:
        briefed["journeys"] = [journey_for(briefed, ["WN-P-002"])]
        briefed["wiring"] = copy.deepcopy(R7_WIRING_GOOD)
        brief_folder = root / "r7_brief"
        (brief_folder / "design").mkdir(parents=True)
        (brief_folder / "design/WN-P-003.brief.md").write_text(R7_DESIGN_BRIEF, encoding="utf-8")
        briefed["design_brief"] = {"path": "design/WN-P-003.brief.md", "author_model": "claude-opus-5-5", "run_id": "run-r7",
                                   "sha256": hashlib.sha256(R7_DESIGN_BRIEF.encode("utf-8")).hexdigest()}
        context = (root / "a/WN-P-003.context.md").read_text(encoding="utf-8")
        found["r7_brief"] = module.render_brief(index, briefed, context, brief_folder, None, catalogue)
        drifted = copy.deepcopy(briefed)
        drifted["design_brief"]["sha256"] = "0" * 64
        drifted["design_source"]["manifest"]["sha256"] = "0" * 64
        found["r7_brief_drifted"] = module.render_brief(index, drifted, context, brief_folder, None, catalogue)
        brief_file = saved(brief_folder, [briefed])[0]
        (brief_folder / "WN-P-003.context.md").write_text(context, encoding="utf-8")
        out = brief_folder / "out/WN-P-003.brief.md"
        found["r7_brief_cli"] = {"run": cli_runs(module, [["--root", str(root), "brief", str(brief_file), "--out", str(out),
                                                           "--screen-catalogue", str(catalogue.path)]])[0],
                                 "text": out.read_text(encoding="utf-8") if out.exists() else None,
                                 "context_bytes": (brief_folder / "WN-P-003.context.md").stat().st_size,
                                 "content_sha256": module.content_sha256(briefed)}
        receipt_path = brief_folder / "out/WN-P-003.brief.receipt.json"
        found["r7_brief_cli"]["receipt"] = json.loads(receipt_path.read_text(encoding="utf-8")) if receipt_path.exists() else None

    attempt("brief", lambda: brief_section(manifested(manifest_sha), catalogue))


def r8_unblock_set(module: ModuleType, root: Path, name: str, deferred: dict[str, bool], parts: list[list[str]],
                   max_items: int) -> dict[str, Any]:
    plans = root / "r8_unblock" / name
    shutil.copytree(root / "Plans", plans / "Plans")
    items = [{"item_id": f"dac-{unit_id}", "plan_unit_id": unit_id, "state": "approved", "risk_sort": {"risky": risky}}
             for unit_id, risky in deferred.items()]
    (plans / "Plans/deferred_acceptance_criteria_registry.json").write_text(json.dumps({"items": items}), encoding="utf-8")
    index = module.PlanIndex(plans, None)
    scope = {"compile_id": f"pc-r8-{name}", "set": "P", "layout": {}, "limits": {"max_items": max_items},
             "parts": [{"part_id": f"u{number}", "kind": "core", "one_group": True, "select": {"units": units}}
                       for number, units in enumerate(parts, 1)]}
    folder = plans / "set"
    module.compile_scope(index, scope, folder)
    paths: dict[str, Path] = {}
    for path in sorted(folder.glob("WN-*.json")):
        document = filled(module, json.loads(path.read_text(encoding="utf-8")))
        for entry in document.get("deferred") or []:
            entry["criteria"] = [R8_CRITERIA[entry["plan_unit_id"]]]
        document["request"]["acceptance_criteria"] = module.render_criteria(document)
        document["request"]["test_binding"] = module.render_test_binding(document, index)
        path.write_text(json.dumps(document, indent=1), encoding="utf-8")
        paths[document["worknode_id"]] = path
    return {"root": plans, "folder": folder, "paths": paths, "receipt": folder / "compile-receipt.json", "runs": 0}


def r8_content(module: ModuleType, path: Path) -> str:
    return module.content_sha256(json.loads(path.read_text(encoding="utf-8")))


def r8_bound(module: ModuleType, made: dict[str, Any], ids: list[str]) -> tuple[Any, list[str]]:
    return cli_runs(module, [["--root", str(made["root"]), "bind", *[str(made["paths"][worknode_id]) for worknode_id in ids],
                              "--workgraph", str(made["receipt"])]])[0]


def r8_gate(made: dict[str, Any], name: str, lines: list[tuple[str, str, str]]) -> Path:
    gate = made["folder"] / "gate" / f"{name}.jsonl"
    gate.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"run_id": name, "model": "selftest"}] + [{"worknode_id": worknode_id, "content_sha256": sha, "verdict": verdict}
                                                        for worknode_id, sha, verdict in lines]
    gate.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return gate


def r8_evidence(module: ModuleType, made: dict[str, Any], name: str, kind: str, unit_id: str, sha: str,
                verdict: str = "pass") -> Path:
    path = made["folder"] / "evidence" / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"kind": kind, "plan_unit_id": unit_id,
                                "criteria_sha256": module.criteria_sha256([R8_CRITERIA[unit_id]]), "content_sha256": sha,
                                "verdict": verdict, "run_id": name}), encoding="utf-8")
    return path


def r8_unblock(module: ModuleType, made: dict[str, Any], ids: list[str], gates: list[Path], evidence: list[Path],
               handed_off: bool = False, generations: dict[str, int] | None = None) -> dict[str, Any]:
    made["runs"] += 1
    receipt = made["folder"] / f"unblock-receipt-{made['runs']}.json"
    files = [made["paths"][worknode_id] for worknode_id in ids]
    sums = {worknode_id: hashlib.sha256(path.read_bytes()).hexdigest() for worknode_id, path in made["paths"].items()}
    argv = ["--root", str(made["root"]), "unblock", *map(str, files), "--workgraph", str(made["receipt"]),
            "--receipt", str(receipt)]
    argv += [value for gate in gates for value in ("--gate", str(gate))]
    argv += [value for item in evidence for value in ("--evidence", str(item))]
    argv += [value for worknode_id, generation in (generations or {}).items()
             for value in ("--from-generation", f"{worknode_id}={generation}")]
    code, lines = cli_runs(module, [argv + (["--handed-off"] if handed_off else [])])[0]
    links = made["folder"] / "unblock"
    return {"code": code, "lines": lines,
            "after": {worknode_id: json.loads(path.read_text(encoding="utf-8")) for worknode_id, path in made["paths"].items()},
            "changed": sorted(worknode_id for worknode_id, path in made["paths"].items()
                              if hashlib.sha256(path.read_bytes()).hexdigest() != sums[worknode_id]),
            "receipt": json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else None,
            "links": sorted(path.relative_to(links).as_posix() for path in links.rglob("*.json")) if links.exists() else [],
            "content": {worknode_id: r8_content(module, path) for worknode_id, path in made["paths"].items()}}


def r8_git_base(root: Path, name: str, files: dict[str, str]) -> tuple[Path, str | None]:
    base = made_base(root, name, files)
    if not shutil.which("git"):
        return base, None
    for argv in (["init", "-q"], ["add", "--", "."],
                 ["-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "commit", "-qm", "base"]):
        subprocess.run(["git", *argv], cwd=base, check=True, capture_output=True)
    return base, subprocess.run(["git", "rev-parse", "HEAD"], cwd=base, check=True, capture_output=True,
                                text=True).stdout.strip()


def r8_tree(folder: Path) -> dict[str, str]:
    return {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*.json"))} if folder.exists() else {}


def round8_variants(module: ModuleType, index: Any, root: Path, paths: dict[str, Path], fresh: Any, timed: Any,
                    graph: Any, checks: dict[str, tuple[list[str], list[str]]], found: dict[str, Any]) -> None:
    tags_path = root / "t3/t3-tags.json"
    tags = module.T3Tags(tags_path)
    full_root = root / "refs-full"
    full = module.T3Refs(full_root)
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": full, "base_root": root / "base_targets"}
    dispatch = {"for_dispatch": True, "t3_tags": tags, "t3_refs": full}
    plain_catalogue = module.ScreenCatalogue(paths["catalogue"])

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round8_error"] = f"{found.get('round8_error', '')} {name}: {type(error).__name__} {error};"

    def journeyed(listed: list[str], worknode_id: str = "WN-P-001") -> dict[str, Any]:
        owner = fresh(worknode_id)
        owner["acceptance_items"][0]["check"]["check_id"] = R7_ITEM_CHECK
        check = copy.deepcopy(owner["acceptance_items"][0]["check"])
        check.update(check_id=R7_JOURNEY_CHECK, level="visual", oracle="screenshot", required_artifact=R7_JOURNEY_SHOT,
                     completion_command=R7_JOURNEY_COMMAND, broken_copy="A reader that returns the record early.")
        owner["journeys"] = [{"journey_id": "J-zeta", "worknode_ids": listed, "action": "Store then read a record.",
                              "result": "The read record equals the stored one.",
                              "second_look": "Read it again from a new reader.", "check": check,
                              "source_acceptance_unit_ids": list(owner["acceptance_items"][0]["source_acceptance_unit_ids"])}]
        return owner

    def oracle(worknode_id: str, kind: str, level: str = "unit") -> dict[str, Any]:
        worknode = fresh(worknode_id)
        worknode["acceptance_items"][0]["check"].update(oracle=kind, level=level)
        return worknode

    def binding_section() -> None:
        reusing = journeyed(["WN-P-002"])
        reusing["acceptance_items"][0]["check"]["reuses_test_id"] = R8_REUSED
        found["r8_binding"] = {name: module.render_test_binding(worknode, index) for name, worknode in (
            ("journeyed", reusing), ("screen", oracle("WN-P-003", "output")), ("visual_level", oracle("WN-P-001", "unit", "visual")),
            ("browser", oracle("WN-P-001", "browser_dom")), ("emulator", oracle("WN-P-001", "emulator_logs")),
            ("database", oracle("WN-P-001", "database")))}
        stale = fresh("WN-P-003")
        stale["request"]["acceptance_criteria"] = module.render_criteria(stale)
        stale["request"]["test_binding"] = module.round7_test_binding(stale, index)
        found["r8_binding_differs"] = stale["request"]["test_binding"] != module.render_test_binding(stale, index)
        checks["r8_binding_stale"] = zeta_check(module, index, root, "r8_binding_stale", [copy.deepcopy(stale)],
                                                keep_binding=True)
        checks["r8_binding_stale_gate"] = zeta_check(module, index, root, "r8_binding_stale_gate", [copy.deepcopy(stale)],
                                                     keep_binding=True, **gate)
        checks["r8_binding_fresh_gate"] = zeta_check(module, index, root, "r8_binding_fresh_gate", [rendered(fresh("WN-P-003"))],
                                                     keep_binding=True, **gate)

    attempt("binding", binding_section)

    def bind_section() -> None:
        folder = root / "r8_bind"
        out = folder / "bind"
        documents = [rendered(fresh(worknode_id)) for worknode_id in sorted(found["a"])]
        files = saved(folder / "set", documents)
        command = ["--root", str(root), "bind", *map(str, files), "--workgraph", str(root / "a/compile-receipt.json"),
                   "--out", str(out)]
        first = cli_runs(module, [command])[0]
        tree = r8_tree(out)
        second = cli_runs(module, [command])[0]
        receipts = {path.parent.name: json.loads(path.read_text(encoding="utf-8")) for path in out.rglob("*.json")}
        found["r8_bind"] = {"first": first, "second": second, "tree": tree, "again": r8_tree(out), "receipts": receipts,
                            "content": {document["worknode_id"]: module.content_sha256(document) for document in documents}}
        differ = rendered(fresh("WN-P-001"))
        differ["request"]["test_binding"]["completion_commands"] = ["cargo test -p zeta --test other"]
        differ_out = folder / "bind-differ"
        found["r8_bind_differ"] = {"run": cli_runs(module, [["--root", str(root), "bind", str(saved(folder / "differ", [differ])[0]),
                                                             "--out", str(differ_out)]])[0], "tree": r8_tree(differ_out)}
        unnamed = rendered(fresh("WN-P-005"))
        unnamed["unit_parts"][0]["leftovers"][0].update(worknode_id=None, wake=None)
        gap_out = folder / "bind-gap"
        gap_file = saved(folder / "gap", [unnamed])[0]
        found["r8_bind_gap"] = {"run": cli_runs(module, [["--root", str(root), "bind", str(gap_file), "--out", str(gap_out)]])[0],
                                "receipts": [json.loads(path.read_text(encoding="utf-8")) for path in gap_out.rglob("*.json")]}
        uncarried = rendered(fresh("WN-P-004"))
        uncarried["acceptance_items"][0].pop("deferral_item_id", None)
        uncarried_out = folder / "bind-uncarried"
        uncarried_file = saved(folder / "uncarried", [uncarried])[0]
        found["r8_bind_uncarried"] = {
            "run": cli_runs(module, [["--root", str(root), "bind", str(uncarried_file), "--out", str(uncarried_out)]])[0],
            "receipts": [json.loads(path.read_text(encoding="utf-8")) for path in uncarried_out.rglob("*.json")]}
        empty = folder / "bind-empty"
        empty.mkdir()
        checks["r8_gate_bound"] = zeta_check(module, index, root, "r8_gate_bound", [rendered(fresh("WN-P-004"))],
                                             keep_binding=True, bind_folder=out, **gate)
        checks["r8_gate_unbound"] = zeta_check(module, index, root, "r8_gate_unbound", [rendered(fresh("WN-P-004"))],
                                               keep_binding=True, bind_folder=empty, **gate)
        checks["r8_gate_gap"] = zeta_check(module, index, root, "r8_gate_gap", [copy.deepcopy(unnamed)], keep_binding=True,
                                           bind_folder=gap_out, **gate)
        base, commit = r8_git_base(root, "r8_bind_base", {R8_REUSED_FILE: R8_REUSED_TEXT, ZETA_LIB: "pub mod store;\n"})
        found["r8_bind_commit"] = commit
        user = fresh("WN-P-002")
        user["uses"] = [{"name": "RecordId", "from": "zeta::store", "why": "reads the ids the store gives"}]
        user["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": ["zeta::store::RecordId"]}]
        user["acceptance_items"][0]["check"].update(reuses_test_id=R8_REUSED, completion_command=R8_REUSED_COMMAND)
        user = rendered(user)
        provider = fresh("WN-P-001")
        provider["interface"] = list(provider.get("interface") or []) + ["pub struct RecordId(u64)"]
        provider_file = saved(folder / "providers", [provider])[0]
        given = ["--worknodes", str(provider_file)]
        lost = rendered(copy.deepcopy(user))
        lost["acceptance_items"][0]["check"].update(reuses_test_id=R8_REUSED.replace("keeps_records", "drops_records"),
                                                    completion_command=R8_REUSED_COMMAND.replace("keeps", "drops"))
        lost = rendered(lost)
        dispatch_out = folder / "bind-dispatch"
        user_file = saved(folder / "dispatch", [user])[0]
        lost_file = saved(folder / "lost", [lost])[0]
        landed = json.dumps({"WN-P-001": "f" * 40})
        runs = cli_runs(module, [
            ["--root", str(root), "bind", str(user_file), "--out", str(dispatch_out), "--base-root", str(base), *given],
            ["--root", str(root), "bind", str(user_file), "--out", str(dispatch_out), "--base-root", str(base),
             "--landed", "{}", *given],
            ["--root", str(root), "bind", str(lost_file), "--out", str(folder / "bind-lost"), "--base-root", str(base),
             "--landed", landed, *given],
            ["--root", str(root), "bind", str(user_file), "--out", str(dispatch_out), "--base-root", str(base), "--landed",
             landed, *given]])
        found["r8_bind_dispatch"] = {"unlanded": runs[1], "lost": runs[2], "landed": runs[3], "tree": r8_tree(dispatch_out),
                                     "lost_tree": r8_tree(folder / "bind-lost"), "content": module.content_sha256(user),
                                     "receipts": {path.name: json.loads(path.read_text(encoding="utf-8"))
                                                  for path in dispatch_out.rglob("*.json")}}
        checks["r8_dispatch_bound"] = zeta_check(module, index, root, "r8_dispatch_bound", [copy.deepcopy(user)],
                                                 keep_binding=True, bind_folder=dispatch_out, base_root=base, **dispatch)
        unbased = folder / "bind-gate-only"
        cli_runs(module, [["--root", str(root), "bind", str(user_file), "--out", str(unbased), "--base-root", str(base),
                           *given]])
        twice = rendered(copy.deepcopy(user))
        twice["prerequisites"].append({"worknode_id": "WN-P-004", "state": "planned", "provides": []})
        twice = rendered(twice)
        twice_file = saved(folder / "twice", [twice])[0]
        sweeper = fresh("WN-P-004")
        sweeper["interface"] = ["pub struct RecordId(u64)"]
        sweeper_file = saved(folder / "sweeper", [sweeper])[0]
        plain = fresh("WN-P-001")
        plain["interface"] = ["pub fn store(record: Record) -> RecordId"]
        plain_file = saved(folder / "plain", [plain])[0]
        quiet = fresh("WN-P-004")
        quiet["interface"] = ["pub fn sweep()"]
        quiet_file = saved(folder / "quiet", [quiet])[0]
        differ_out = folder / "bind-differ-provider"
        gate_run, dispatch_run = cli_runs(module, [
            ["--root", str(root), "bind", str(twice_file), "--out", str(differ_out), "--base-root", str(base), *given,
             str(quiet_file)],
            ["--root", str(root), "bind", str(twice_file), "--out", str(differ_out), "--base-root", str(base), "--landed",
             json.dumps({"WN-P-001": "f" * 40, "WN-P-004": "e" * 40}), "--worknodes", str(plain_file),
             str(sweeper_file)]])
        found["r10b_uses_differ"] = {
            "gate": gate_run, "dispatch": dispatch_run,
            "gate_receipts": [json.loads(path.read_text(encoding="utf-8")) for path in differ_out.rglob("*.json")],
            "dispatch_tree": sorted(path.name for path in differ_out.rglob("*.json") if path.name.count(".") == 2)}
        checks["r8_dispatch_unbound"] = zeta_check(module, index, root, "r8_dispatch_unbound", [copy.deepcopy(user)],
                                                   keep_binding=True, bind_folder=unbased, base_root=base, **dispatch)

    attempt("bind", bind_section)

    def without(worknode: dict[str, Any], field: str) -> dict[str, Any]:
        worknode["unit_parts"][0]["leftovers"][0].pop(field, None)
        return worknode

    checks["r8_share_pass"] = zeta_check(module, index, root, "r8_share_pass", [fresh("WN-P-005"), fresh("WN-P-006")],
                                         graph=graph)
    checks["r8_share_missing"] = zeta_check(module, index, root, "r8_share_missing", [without(fresh("WN-P-005"), "share_ids"),
                                                                                       fresh("WN-P-006")])
    checks["r8_share_what"] = zeta_check(module, index, root, "r8_share_what", [without(fresh("WN-P-005"), "what"),
                                                                                 fresh("WN-P-006")])
    reversed_shares = fresh("WN-P-006")
    reversed_shares["unit_parts"][0]["leftovers"][0]["share_ids"].reverse()
    checks["r8_share_order"] = zeta_check(module, index, root, "r8_share_order", [fresh("WN-P-005"), reversed_shares])
    foreign = fresh("WN-P-006")
    foreign["acceptance_items"][0]["share_ids"] = ["ZE-004-A001#1"]
    checks["r8_share_foreign"] = zeta_check(module, index, root, "r8_share_foreign", [fresh("WN-P-005"), foreign])
    checks["r8_share_old"] = zeta_check(module, index, root, "r8_share_old", [
        stamped(without(fresh("WN-P-005"), "share_ids"), R7_VERSION), stamped(fresh("WN-P-006"), R7_VERSION)])
    unlisted = fresh("WN-P-006")
    unlisted["acceptance_items"][0].pop("share_ids", None)
    checks["r8_chain_unlisted"] = zeta_check(module, index, root, "r8_chain_unlisted", [fresh("WN-P-005"), unlisted],
                                             graph=graph)
    unsent = fresh("WN-P-006")
    unsent["acceptance_items"][0]["share_ids"] = unsent["acceptance_items"][0]["share_ids"] + ["ZE-005-A003#2"]
    checks["r8_chain_unsent"] = zeta_check(module, index, root, "r8_chain_unsent", [fresh("WN-P-005"), unsent], graph=graph)
    twice = fresh("WN-P-005")
    twice["unit_parts"][0]["leftovers"].append(copy.deepcopy(twice["unit_parts"][0]["leftovers"][0]))
    checks["r8_chain_twice"] = zeta_check(module, index, root, "r8_chain_twice", [twice, fresh("WN-P-006")], graph=graph)
    checks["r8_follow_absent"] = zeta_check(module, index, root, "r8_follow_absent", [fresh("WN-P-005")])
    elsewhere = fresh("WN-P-005")
    elsewhere["unit_parts"][0]["leftovers"][0]["worknode_id"] = "WN-P-001"
    checks["r8_follow_unheld"] = zeta_check(module, index, root, "r8_follow_unheld", [elsewhere, fresh("WN-P-001")])

    def null_carried() -> dict[str, Any]:
        worknode = fresh("WN-P-005")
        worknode["unit_parts"][0]["leftovers"][0].update(worknode_id=None, wake=None)
        return worknode

    checks["r8_null_note"] = zeta_check(module, index, root, "r8_null_note", [null_carried()])
    checks["r8_null_gate"] = zeta_check(module, index, root, "r8_null_gate", [null_carried()], **gate)
    checks["r8_null_dispatch"] = zeta_check(module, index, root, "r8_null_dispatch", [null_carried()], **dispatch)
    entryless = fresh("WN-P-005")
    del entryless["unit_parts"][0]["leftovers"]
    checks["r8_entryless"] = zeta_check(module, index, root, "r8_entryless", [entryless])
    found["r8_skeleton_shares"] = {
        "sent": [entry.get("share_ids") for entry in found["a"]["WN-P-005"]["unit_parts"][0].get("leftovers", [])],
        "listed": [item.get("share_ids") for item in found["a"]["WN-P-006"]["acceptance_items"]],
        "traced": {entry["worknode_id"]: entry.get("traced_share_ids")
                   for entry in found["receipt_a"].get("worknodes", [])}}

    def regroup_section() -> None:
        moved = root / "drafted8/WN-P-011.json"
        moved.parent.mkdir(parents=True)
        moved.write_text(json.dumps({"worknode_id": "WN-P-011", "status": "checked", "findings": [], "unit_parts": [
            {"plan_unit_id": "ZE-009", "leftovers": [
                {"acceptance_unit_ids": ["ZE-001-A001", "ZE-002-A001"], "share_ids": ["ZE-001-A001#2", "ZE-002-A001#3"],
                 "what": "the reads after a restart", "worknode_id": "WN-P-001",
                 "wake": [{"kind": "dependency_landed", "ref": "WN-P-001"}]}]}]}), encoding="utf-8")
        found["r8_regroup_receipt"] = module.compile_scope(index, zeta_scope(), root / "r8_regroup", update_paths=[moved],
                                                           graph=module.WorkGraph([paths["old_graph"]]))
        found["r8_regrouped"] = json.loads(moved.read_text(encoding="utf-8"))

    attempt("regroup", regroup_section)

    def phased(own: str, other: str) -> list[dict[str, Any]]:
        owner = journeyed(["WN-P-003"])
        owner["request"]["ordering"]["build_phase"] = own
        listed = fresh("WN-P-003")
        listed["request"]["ordering"]["build_phase"] = other
        return [owner, listed]

    checks["r8_phase_pass"] = zeta_check(module, index, root, "r8_phase_pass", phased("features", "core_runtime"))
    checks["r8_phase_refused"] = zeta_check(module, index, root, "r8_phase_refused", phased("core_runtime", "promotion"))
    checks["r8_phase_old"] = zeta_check(module, index, root, "r8_phase_old", [
        stamped(worknode, R7_VERSION) for worknode in phased("core_runtime", "promotion")])
    completing = fresh("WN-P-001")
    completing["request"]["ordering"]["required_before_completion"] = ["WN-P-003"]
    starting = fresh("WN-P-003")
    starting["request"]["ordering"]["depends_on"] = ["WN-P-001"]
    checks["r8_completion_cycle"] = zeta_check(module, index, root, "r8_completion_cycle", [completing, starting])
    checks["r8_completion_pass"] = zeta_check(module, index, root, "r8_completion_pass", [copy.deepcopy(completing),
                                                                                           fresh("WN-P-003")])
    late_owner = journeyed(["WN-P-003"])
    late_owner["request"]["ordering"]["build_phase"] = "gui_shell"
    found["r8_rc_journeys"] = recompiled(module, root / "recompile/r8_journeys", [
        rendered(late_owner), rendered(fresh("WN-P-003"))], [])

    def wired(rows: list[dict[str, Any]], version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-003")
        worknode["wiring"] = rows
        return stamped(worknode, version) if version else worknode

    close = {"ui_element_id": "status.close", "ui_command_id": "act.close_details", "handler_location": None,
             "kind": "local_action", "contract_ref": f"{ZETA_BINDINGS}#local_actions/act.close_details"}
    for name, row in (("r8_null_handler_pass", dict(close, sides=["element", "command"])),
                      ("r8_null_handler_all", dict(close, side="all")),
                      ("r8_null_handler_side", dict(close, side="handler")),
                      ("r8_null_handler_sides", dict(close, sides=["element", "command", "handler"])),
                      ("r8_null_handler_lacking", dict(close, sides=["element"])),
                      ("r8_null_handler_supplied", dict(close, sides=["element"], other_side_worknodes=["WN-P-004"])),
                      ("r8_null_handler_command", {key: value for key, value in close.items() if key not in ("kind",
                                                                                                           "contract_ref")}
                       | {"ui_command_id": "cmd.zeta.close", "side": "all"}),
                      ("r8_resolve_missing", dict(close, sides=["element", "command"],
                                                  contract_ref=f"{ZETA_BINDINGS}#local_actions/act.missing")),
                      ("r8_resolve_consumer", dict(close, sides=["element", "command"], ui_element_id="status.other")),
                      ("r8_resolve_form", dict(close, sides=["element", "command"], contract_ref=f"{ZETA_BINDINGS}#act")),
                      ("r8_resolve_file", dict(close, sides=["element", "command"],
                                               contract_ref="Plans/absent.json#local_actions/act.close_details"))):
        checks[name] = zeta_check(module, index, root, name, [wired([row])])
    checks["r8_resolve_old"] = zeta_check(module, index, root, "r8_resolve_old", [
        wired([dict(close, sides=["element", "command"], contract_ref=f"{ZETA_BINDINGS}#local_actions/act.missing")],
              R7_VERSION)])
    unwired = fresh("WN-P-003")
    unwired.pop("wiring", None)
    checks["r8_ui_note"] = zeta_check(module, index, root, "r8_ui_note", [copy.deepcopy(unwired)])
    checks["r8_ui_gate"] = zeta_check(module, index, root, "r8_ui_gate", [copy.deepcopy(unwired)], **gate)
    checks["r8_ui_empty_gate"] = zeta_check(module, index, root, "r8_ui_empty_gate", [wired([])], **gate)
    checks["r8_ui_old_gate"] = zeta_check(module, index, root, "r8_ui_old_gate", [stamped(copy.deepcopy(unwired),
                                                                                          R7_VERSION)], **gate)

    def drafted(model: str, briefed: bool = False, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-003", "b")
        worknode["creative"] = "gui"
        worknode["creative_reason"] = "a faithful copy"
        worknode["provenance"]["runs"] = [{"run_id": "r8-draft", "stage": "nodeseed_candidate_drafting", "model": model,
                                           "account": "selftest"}]
        if briefed:
            worknode["design_brief"] = {"path": "design/WN-P-003.brief.md", "author_model": "claude-opus-5-5",
                                        "run_id": "r8-design", "sha256": "0" * 64}
        return stamped(worknode, version) if version else worknode

    checks["r8_route_note"] = zeta_check(module, index, root, "r8_route_note", [drafted("gpt-5.5-codex")])
    checks["r8_route_gate"] = zeta_check(module, index, root, "r8_route_gate", [drafted("gpt-5.5-codex")], **gate)
    checks["r8_route_opus"] = zeta_check(module, index, root, "r8_route_opus", [drafted("claude-opus-5-5")], **gate)
    checks["r8_route_neon"] = zeta_check(module, index, root, "r8_route_neon", [drafted(module.NEON_DRAFTER, True)], **gate)
    checks["r8_route_neon_bare"] = zeta_check(module, index, root, "r8_route_neon_bare", [drafted(module.NEON_DRAFTER)],
                                              **gate)
    checks["r8_route_old_gate"] = zeta_check(module, index, root, "r8_route_old_gate", [
        drafted("gpt-5.5-codex", version=R7_VERSION)], **gate)

    def membership_section() -> None:
        scope = {"compile_id": "pc-r8-t3", "set": "P", "layout": {}, "limits": {"max_items": 4}, "parts": [
            {"part_id": "z12", "kind": "core", "one_group": True, "select": {"units": ["ZE-001", "ZE-002"]}}]}
        module.compile_scope(index, scope, root / "r8_t3", t3_tags=tags, t3_refs_root=full_root)
        made = json.loads(next((root / "r8_t3").glob("WN-*.json")).read_text(encoding="utf-8"))
        moved_tags = copy.deepcopy(T3_TAGS)
        moved_tags["units"]["ZE-002"] = dict(moved_tags["units"]["ZE-002"], areas=["storage"])
        moved_path = root / "t3/t3-tags-moved.json"
        moved_path.write_text(json.dumps(moved_tags), encoding="utf-8")
        options = ["--t3-tags", str(moved_path), "--t3-refs-root", str(full_root)]
        found["r8_prefill_made"] = made.get("t3_refs_prefill")
        found["r8_rc_membership"] = recompiled(module, root / "recompile/r8_membership", [rendered(filled(module, made))],
                                               options)
        found["r8_rc_membership_again"] = recompiled(module, root / "recompile/r8_membership_again", copy.deepcopy(
            list(found["r8_rc_membership"]["after"].values())), options)
        found["r8_rc_membership_same"] = recompiled(module, root / "recompile/r8_membership_same",
                                                    [rendered(filled(module, made))],
                                                    ["--t3-tags", str(tags_path), "--t3-refs-root", str(full_root)])

    attempt("membership", membership_section)

    def related(value: Any, version: str | None = None) -> dict[str, Any]:
        worknode = timed("p95_of_repeated_runs", 20, "A Markdown render regresses by at most 5 percent.", "at_most", version)
        worknode["acceptance_items"][0]["check"]["speed"].update(relative=True, unit="%", value=value)
        return worknode

    checks["r8_relative_pass"] = zeta_check(module, index, root, "r8_relative_pass", [related(5)])
    checks["r8_relative_refused"] = zeta_check(module, index, root, "r8_relative_refused", [related(10)])
    checks["r8_relative_old"] = zeta_check(module, index, root, "r8_relative_old", [related(10, R7_VERSION)])

    def manifest_section() -> None:
        made: dict[str, Any] = {}
        for name, shots in (("full", None), ("short", 1), ("changed", None)):
            folder = root / f"r8_catalogue_{name}"
            shutil.copytree(paths["catalogue"].parent, folder)
            manifest = pinned_shots(folder, R7_MANIFEST)
            own_catalogue(folder / paths["catalogue"].name, manifest)
            if shots is not None:
                manifest["shots"] = manifest["shots"][shots:]
            if name == "changed":
                (folder / manifest["shots"][0]["png"]).write_text("another shot\n", encoding="utf-8")
            (folder / "manifests").mkdir(exist_ok=True)
            target = folder / "manifests/scr-zeta-status.json"
            target.write_text(json.dumps(manifest), encoding="utf-8")
            made[name] = (module.ScreenCatalogue(folder / paths["catalogue"].name),
                          hashlib.sha256(target.read_bytes()).hexdigest())

        def manifested(name: str, pinned: bool = True, version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-003")
            worknode["creative"] = "gui"
            worknode["creative_reason"] = "a faithful copy"
            worknode["design_source"] = dict(worknode["design_source"])
            if pinned:
                worknode["design_source"]["manifest"] = {"path": "manifests/scr-zeta-status.json", "sha256": made[name][1]}
            else:
                worknode["design_source"].pop("manifest", None)
            return stamped(worknode, version) if version else worknode

        checks["r8_manifest_missing_note"] = zeta_check(module, index, root, "r8_manifest_missing_note", [
            manifested("full", False)], catalogue=made["full"][0])
        checks["r8_manifest_missing_gate"] = zeta_check(module, index, root, "r8_manifest_missing_gate", [
            manifested("full", False)], catalogue=made["full"][0], **gate)
        checks["r8_manifest_missing_old_gate"] = zeta_check(module, index, root, "r8_manifest_missing_old_gate", [
            manifested("full", False, R7_VERSION)], catalogue=made["full"][0], **gate)
        checks["r10e_manifest_old_note"] = zeta_check(module, index, root, "r10e_manifest_old_note", [
            manifested("full", False, R7_VERSION)], catalogue=made["full"][0])
        checks["r10e_manifest_old_dispatch"] = zeta_check(module, index, root, "r10e_manifest_old_dispatch", [
            manifested("full", False, R7_VERSION)], catalogue=made["full"][0], **dispatch)
        checks["r8_manifest_full"] = zeta_check(module, index, root, "r8_manifest_full", [manifested("full")],
                                                catalogue=made["full"][0], **dispatch)
        checks["r8_manifest_short"] = zeta_check(module, index, root, "r8_manifest_short", [manifested("short")],
                                                 catalogue=made["short"][0], **dispatch)
        checks["r8_manifest_changed"] = zeta_check(module, index, root, "r8_manifest_changed", [manifested("changed")],
                                                   catalogue=made["changed"][0], **dispatch)
        checks["r8_manifest_uncatalogued"] = zeta_check(module, index, root, "r8_manifest_uncatalogued", [manifested("full")],
                                                        **dispatch)
        found["r8_manifest_kit"] = {"manifested": manifested, "made": made, "dispatch": dispatch}

    attempt("manifest", manifest_section)

    def stated(status: str, last: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["status"] = status
        worknode["state_history"] = [{"state": "draft", "at": "2026-12-06T00:00:00Z", "generation": 0, "reason": "compiled"},
                                     {"state": last, "at": "2026-12-06T01:00:00Z", "generation": 0, "reason": "handed off"}]
        worknode["features"] = [{"id": "feat-zeta-store", "name": "Zeta store", "journeys": [], "source": "hand"}]
        return stamped(worknode, version) if version else worknode

    checks["r8_state_match"] = zeta_check(module, index, root, "r8_state_match", [stated("ready", "ready")])
    checks["r8_state_intake_match"] = zeta_check(module, index, root, "r8_state_intake_match", [
        stated("intake_pending", "intake_pending")])
    checks["r8_state_draft"] = zeta_check(module, index, root, "r8_state_draft", [stated("draft", "ready")])
    checks["r8_state_intake"] = zeta_check(module, index, root, "r8_state_intake", [stated("checked", "intake_pending")])
    checks["r8_state_old"] = zeta_check(module, index, root, "r8_state_old", [stated("draft", "ready", R7_VERSION)])
    checks["r8_state_old_dispatch"] = zeta_check(module, index, root, "r8_state_old_dispatch", [
        stated("draft", "ready", R7_VERSION)], **dispatch)

    lookless = rendered(fresh("WN-P-003"))
    lookless["context"]["screen"] = {key: value for key, value in lookless["context"]["screen"].items() if key != "look"}
    catalogue_options = ["--screen-catalogue", str(plain_catalogue.path)]
    found["r8_rc_look"] = recompiled(module, root / "recompile/r8_look", [copy.deepcopy(lookless)], catalogue_options)
    found["r8_rc_look_again"] = recompiled(module, root / "recompile/r8_look_again", copy.deepcopy(
        list(found["r8_rc_look"]["after"].values())), catalogue_options)
    found["r8_rc_look_held"] = recompiled(module, root / "recompile/r8_look_held", [rendered(fresh("WN-P-003"))],
                                          catalogue_options)

    def named(check_id: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["acceptance_items"][0]["check"]["check_id"] = check_id
        return stamped(worknode, version) if version else worknode

    for name, check_id, version, options in (("r8_id_pass", "zeta_store_keeps", None, {}),
                                             ("r8_id_upper", "Zeta_store", None, {}),
                                             ("r8_id_keyword", "fn", None, {}),
                                             ("r8_id_reserved", "yield", None, {}),
                                             ("r8_id_old", "Zeta_store", R7_VERSION, {}),
                                             ("r8_id_old_gate", "Zeta_store", R7_VERSION, gate),
                                             ("r8_id_old_dispatch", "Zeta_store", R7_VERSION, dispatch)):
        checks[name] = zeta_check(module, index, root, name, [named(check_id, version)], **options)

    def worded(loop_kind: str, text: str, version: str | None = None) -> dict[str, Any]:
        worknode = fresh("WN-P-001")
        worknode["acceptance_items"][0]["check"].update(loop_kind=loop_kind, fails_on_base_because=text)
        return stamped(worknode, version) if version else worknode

    checks["r8_wording_stays"] = zeta_check(module, index, root, "r8_wording_stays", [
        worded("stays", "passes on base: the store already keeps each record once")])
    checks["r8_wording_stays_bare"] = zeta_check(module, index, root, "r8_wording_stays_bare", [
        worded("stays", "the store already keeps each record once")])
    checks["r8_wording_changes"] = zeta_check(module, index, root, "r8_wording_changes", [
        worded("changes", "passes on base: the store keeps duplicates")])
    checks["r8_wording_changes_pass"] = zeta_check(module, index, root, "r8_wording_changes_pass", [
        worded("changes", "the base store keeps a duplicate, so the count assertion fails")])
    checks["r8_wording_old"] = zeta_check(module, index, root, "r8_wording_old", [
        worded("stays", "the store already keeps each record once", R7_VERSION)])
    checks["r8_wording_older"] = zeta_check(module, index, root, "r8_wording_older", [
        worded("stays", "A store that keeps each record twice.", "0.9.0")])
    attempt("unblock", lambda: r8_unblock_section(module, root, found))


def r8_unblock_section(module: ModuleType, root: Path, found: dict[str, Any]) -> None:
    single = r8_unblock_set(module, root, "single", {"ZE-004": False}, [["ZE-004"]], 4)
    (worknode_id,) = single["paths"]
    found["r8_unblock_id"] = worknode_id
    sha = r8_content(module, single["paths"][worknode_id])
    passed = r8_gate(single, "pass", [(worknode_id, sha, "pass")])
    complete = r8_evidence(module, single, "complete", "completeness", "ZE-004", sha)
    unbound = r8_unblock(module, single, [worknode_id], [passed], [complete])
    other = r8_evidence(module, single, "other", "completeness", "ZE-004", "0" * 64)
    found["r8_unblock_unbound"] = unbound
    found["r8_bind_single"] = r8_bound(module, single, [worknode_id])
    found["r8_unblock_other"] = r8_unblock(module, single, [worknode_id], [passed], [other])
    failed = r8_gate(single, "fail", [(worknode_id, sha, "fail")])
    found["r8_unblock_failed"] = r8_unblock(module, single, [worknode_id], [failed], [complete])
    found["r8_unblock_pass"] = r8_unblock(module, single, [worknode_id], [passed], [complete])
    released = single["paths"][worknode_id]
    schema = root / "worknode.schema.json"
    index = module.PlanIndex(single["root"], None)
    notes: list[str] = []
    found["r8_evidence_ok"] = module.check_worknodes(index, [released], schema, True, 0, notes, for_dispatch=True,
                                                     graph=module.WorkGraph([single["receipt"]]))
    complete.write_text(complete.read_text(encoding="utf-8") + " ", encoding="utf-8")
    found["r8_evidence_moved"] = module.check_worknodes(index, [released], schema, True, 0, [], for_dispatch=True,
                                                        graph=module.WorkGraph([single["receipt"]]))

    risky = r8_unblock_set(module, root, "risky", {"ZE-004": True}, [["ZE-004"]], 4)
    (risky_id,) = risky["paths"]
    risky_sha = r8_content(module, risky["paths"][risky_id])
    r8_bound(module, risky, [risky_id])
    risky_gate = r8_gate(risky, "pass", [(risky_id, risky_sha, "pass")])
    risky_complete = r8_evidence(module, risky, "complete", "completeness", "ZE-004", risky_sha)
    found["r8_unblock_risky"] = r8_unblock(module, risky, [risky_id], [risky_gate], [risky_complete])
    referee = r8_evidence(module, risky, "referee", "referee", "ZE-004", risky_sha)
    found["r8_unblock_refereed"] = r8_unblock(module, risky, [risky_id], [risky_gate], [risky_complete, referee])

    foreign = r8_unblock_set(module, root, "registry", {"ZE-004": False}, [["ZE-004"]], 4)
    (foreign_id,) = foreign["paths"]
    foreign_sha = r8_content(module, foreign["paths"][foreign_id])
    r8_bound(module, foreign, [foreign_id])
    registry = foreign["root"] / "Plans/deferred_acceptance_criteria_registry.json"
    registry.write_text(registry.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    found["r8_unblock_registry"] = r8_unblock(module, foreign, [foreign_id], [
        r8_gate(foreign, "pass", [(foreign_id, foreign_sha, "pass")])], [
        r8_evidence(module, foreign, "complete", "completeness", "ZE-004", foreign_sha)])

    split = r8_unblock_set(module, root, "split", {"ZE-005": False}, [["ZE-005"]], 2)
    members = sorted(split["paths"])
    found["r8_split_members"] = members
    shas = {member: r8_content(module, split["paths"][member]) for member in members}
    r8_bound(module, split, members)
    split_gate = r8_gate(split, "pass", [(member, shas[member], "pass") for member in members])
    split_evidence = {member: r8_evidence(module, split, f"complete-{member}", "completeness", "ZE-005", shas[member])
                      for member in members}
    found["r8_split_one_file"] = r8_unblock(module, split, members[:1], [split_gate], list(split_evidence.values()))
    found["r8_split_lacking"] = r8_unblock(module, split, members, [split_gate], [split_evidence[members[0]]])
    found["r8_split_pass"] = r8_unblock(module, split, members, [split_gate], list(split_evidence.values()))

    handed = r8_unblock_set(module, root, "handed", {"ZE-004": False}, [["ZE-004"]], 4)
    (handed_id,) = handed["paths"]
    handed_path = handed["paths"][handed_id]
    r8_bound(module, handed, [handed_id])
    document = json.loads(handed_path.read_text(encoding="utf-8"))
    document["state_history"] += [
        {"state": "intake_pending", "at": "2026-12-06T02:00:00Z", "generation": 0, "reason": "handed off"},
        {"state": "blocked", "at": "2026-12-06T02:01:00Z", "generation": 0, "reason": "the coordinator holds the deferral",
         "wake": [{"kind": "deferred_criteria", "ref": "dac-ZE-004"}]}]
    handed_path.write_text(json.dumps(document, indent=1), encoding="utf-8")
    handed_sha = r8_content(module, handed_path)
    handed_gate = r8_gate(handed, "pass", [(handed_id, handed_sha, "pass")])
    handed_evidence = r8_evidence(module, handed, "complete", "completeness", "ZE-004", handed_sha)
    found["r8_handed_refused"] = r8_unblock(module, handed, [handed_id], [handed_gate], [handed_evidence])
    found["r8_handed_pass"] = r8_unblock(module, handed, [handed_id], [handed_gate], [handed_evidence], handed_off=True,
                                         generations={handed_id: 0})

    chain = r8_unblock_set(module, root, "chain", {"ZE-004": False, "ZE-005": False}, [["ZE-004", "ZE-005"]], 6)
    (chain_id,) = chain["paths"]
    first = r8_content(module, chain["paths"][chain_id])
    found["r8_chain_first"] = first
    r8_bound(module, chain, [chain_id])
    chain_gate = r8_gate(chain, "pass", [(chain_id, first, "pass")])
    sweep = r8_evidence(module, chain, "complete-sweep", "completeness", "ZE-004", first)
    purge = r8_evidence(module, chain, "complete-purge", "completeness", "ZE-005", first)
    found["r8_chain_one"] = r8_unblock(module, chain, [chain_id], [chain_gate], [sweep])
    found["r8_chain_two"] = r8_unblock(module, chain, [chain_id], [chain_gate], [purge])
    chain_index = module.PlanIndex(chain["root"], None)
    found["r8_chain_gate"] = module.check_worknodes(chain_index, [chain["paths"][chain_id]], root / "worknode.schema.json",
                                                    True, 0, [], for_gate=True, graph=module.WorkGraph([chain["receipt"]]))


def r9_handed(made: dict[str, Any]) -> None:
    for path in made["paths"].values():
        document = json.loads(path.read_text(encoding="utf-8"))
        document["state_history"] += [
            {"state": "intake_pending", "at": "2026-12-06T02:00:00Z", "generation": 0, "reason": "handed off"},
            {"state": "blocked", "at": "2026-12-06T02:01:00Z", "generation": 0, "reason": "the coordinator holds the deferral",
             "wake": [{"kind": "deferred_criteria", "ref": ref} for ref in document["request"]["blocker_refs"]]}]
        path.write_text(json.dumps(document, indent=1), encoding="utf-8")


def r9_files(made: dict[str, Any]) -> dict[str, str]:
    return {name: sha for name, sha in r8_tree(made["folder"]).items() if not name.startswith("unblock-receipt-")}


def r9_prepared(module: ModuleType, root: Path, name: str, deferred: dict[str, bool], parts: list[list[str]],
                max_items: int, handed: bool) -> tuple[dict[str, Any], list[str], dict[str, str], Path]:
    made = r8_unblock_set(module, root, name, deferred, parts, max_items)
    members = sorted(made["paths"])
    r8_bound(module, made, members)
    if handed:
        r9_handed(made)
    shas = {member: r8_content(module, made["paths"][member]) for member in members}
    return made, members, shas, r8_gate(made, "pass", [(member, shas[member], "pass") for member in members])


def r9_unblock_section(module: ModuleType, root: Path, found: dict[str, Any]) -> None:
    full, (full_id,), full_shas, full_gate = r9_prepared(module, root, "r9-full", {"ZE-004": False}, [["ZE-004"]], 4, True)
    complete = r8_evidence(module, full, "complete", "completeness", "ZE-004", full_shas[full_id])
    found["r9_full_id"] = full_id
    found["r9_bare"] = r8_unblock(module, full, [full_id], [full_gate], [complete], handed_off=True)
    found["r9_bare_files"] = r9_files(full)
    found["r9_first"] = r8_unblock(module, full, [full_id], [full_gate], [complete], handed_off=True,
                                   generations={full_id: 0})
    written = r9_files(full)
    found["r9_again"] = r8_unblock(module, full, [full_id], [full_gate], [complete], handed_off=True,
                                   generations={full_id: 0})
    found["r9_again_same"] = r9_files(full) == written
    found["r9_wrong"] = r8_unblock(module, full, [full_id], [full_gate], [complete], handed_off=True,
                                   generations={full_id: 5})
    found["r9_wrong_same"] = r9_files(full) == written

    split, members, split_shas, split_gate = r9_prepared(module, root, "r9-split", {"ZE-005": False}, [["ZE-005"]], 2, True)
    evidence = {member: r8_evidence(module, split, f"complete-{member}", "completeness", "ZE-005", split_shas[member])
                for member in members}
    start = {member: 0 for member in members}
    found["r9_split_members"] = members
    found["r9_split_unnamed"] = r8_unblock(module, split, members, [split_gate], list(evidence.values()), handed_off=True,
                                           generations={members[0]: 0})
    found["r9_split_stray"] = r8_unblock(module, split, members[:1], [split_gate], list(evidence.values()),
                                         handed_off=True, generations=start)
    crashed = split["paths"][members[0]]
    before_bytes = crashed.read_bytes()
    found["r9_split_first"] = r8_unblock(module, split, members, [split_gate], list(evidence.values()), handed_off=True,
                                         generations=start)
    crashed.write_bytes(before_bytes)
    moved = evidence[members[1]]
    kept = moved.read_bytes()
    moved.write_bytes(kept + b" ")
    found["r9_split_stale"] = r8_unblock(module, split, members, [split_gate], list(evidence.values()), handed_off=True,
                                         generations=start)
    moved.write_bytes(kept)
    found["r9_split_rerun"] = r8_unblock(module, split, members, [split_gate], list(evidence.values()), handed_off=True,
                                         generations=start)

    pair, (pair_id,), pair_shas, pair_gate = r9_prepared(module, root, "r9-second", {"ZE-004": False, "ZE-005": False},
                                                         [["ZE-004", "ZE-005"]], 6, True)
    sweep = r8_evidence(module, pair, "complete-sweep", "completeness", "ZE-004", pair_shas[pair_id])
    found["r9_second_first"] = r8_unblock(module, pair, [pair_id], [pair_gate], [sweep], handed_off=True,
                                          generations={pair_id: 0})
    purge = r8_evidence(module, pair, "complete-purge", "completeness", "ZE-005", pair_shas[pair_id])
    found["r9_second_rerun"] = r8_unblock(module, pair, [pair_id], [pair_gate], [sweep, purge], handed_off=True,
                                          generations={pair_id: 0})
    found["r9_second_next"] = r8_unblock(module, pair, [pair_id], [pair_gate], [sweep, purge], handed_off=True,
                                         generations={pair_id: 1})

    early, (early_id,), early_shas, early_gate = r9_prepared(module, root, "r9-early", {"ZE-004": False}, [["ZE-004"]], 4,
                                                             False)
    early_complete = r8_evidence(module, early, "complete", "completeness", "ZE-004", early_shas[early_id])
    found["r9_early_wrong"] = r8_unblock(module, early, [early_id], [early_gate], [early_complete],
                                         generations={early_id: 1})
    found["r9_early_first"] = r8_unblock(module, early, [early_id], [early_gate], [early_complete],
                                         generations={early_id: 0})
    accepted = r9_files(early)
    found["r9_early_again"] = r8_unblock(module, early, [early_id], [early_gate], [early_complete],
                                         generations={early_id: 0})
    found["r9_early_same"] = r9_files(early) == accepted


MEMBERSHIP_KEY = "|t3 membership "
R10_TOUCH = "Plans/touch_closure.json"
R10_CREATE = "Commands manager: Create command, Delete command"
R10_WELCOME = "The look choice at welcome"
R10_TOUCH_DOC = {"schema_id": "pm.touch_closure.v2",
                 "row_columns": ["touch_id", "profile_id", "action_kind", "action_id", "disposition", "residual_risk"],
                 "rows": [["TOUCH-Z-001", "TCP-Z-CMD", "ui_action", "commands.create", "partial", "made up"],
                          ["TOUCH-Z-002", "TCP-Z-ONB", "ui_action", "ui.onboarding.start", "partial", "made up"],
                          ["TOUCH-Z-003", "TCP-Z-CMD", "command", "cmd.zeta.purge", "partial", "made up"]],
                 "profiles": [{"profile_id": "TCP-Z-CMD", "gui_triggers": [R10_CREATE]},
                              {"profile_id": "TCP-Z-ONB", "gui_triggers": [R10_WELCOME]}]}
R10_SECOND_CRITERION = "The sweep logs each removal."
R10_REUSE_BASE = {
    "crates/zeta/tests/files.rs": "mod inner;\nmod other;\n#[path = \"elsewhere.rs\"]\nmod pathed;\n",
    "crates/zeta/tests/inner.rs": "mod deep;\n#[test]\nfn reads_inner() {}\n",
    "crates/zeta/tests/inner/deep.rs": "#[test]\nfn reads_deep() {}\n",
    "crates/zeta/tests/other/mod.rs": "#[test]\nfn keeps_records() {}\n",
    "crates/zeta/tests/elsewhere.rs": "#[test]\nfn hidden() {}\n",
    "crates/zeta/tests/runner/main.rs": "mod helpers;\n",
    "crates/zeta/tests/runner/helpers.rs": "#[test]\nfn helps() {}\n"}
R10_REUSE_FOUND = ["crates/zeta/tests/store.rs::store::keeps_records", "crates/zeta/tests/files.rs::inner::reads_inner",
                   "crates/zeta/tests/files.rs::inner::deep::reads_deep", "crates/zeta/tests/files.rs::other::keeps_records",
                   "crates/zeta/tests/runner/main.rs::helpers::helps"]
R10_REUSE_REFUSED = {"crates/zeta/tests/store.rs::keeps_records": "holds no #[test] function keeps_records",
                     "crates/zeta/tests/files.rs::inner::keeps_records": "holds no #[test] function keeps_records",
                     "crates/zeta/tests/files.rs::pathed::hidden": "with #[path], which bind cannot resolve",
                     "crates/zeta/tests/files.rs::missing::hidden": "declares no module missing"}
R10B_PROVIDERS = [("WN-P-001", ["pub fn store(record: Record) -> RecordId", "pub struct RecordId(u64)"],
                   ["crates/zeta/src/store.rs"]),
                  ("WN-P-004", ["pub struct RecordId(u64)"], ["crates/zeta/src/sweep.rs"]),
                  ("WN-P-005", ["pub use crate::store::RecordId"], ["crates/zeta/src/purge.rs"]),
                  ("WN-P-006", ["pub use crate::inner::Handle as Grip"], ["crates/zeta/src/grip.rs"]),
                  ("WN-P-007", ["pub(crate) const fn open_store() -> Store"], ["crates/zeta/src/open.rs"]),
                  ("WN-P-008", ["pub fn store(record: Record) -> RecordId"], ["crates/zeta/src/listed.rs"])]
R10_USES_BASE = {"crates/zeta/Cargo.toml": "[package]\nname = \"zeta\"\nversion = \"0.1.0\"\n",
                 "crates/zeta/src/lib.rs": "pub mod store;\n",
                 "crates/zeta/src/store.rs": "pub struct RecordId(u64);\npub use crate::inner::Handle as StoreHandle;\n"}


def r10_plan_check(check_id: str, loop: str, anchor: str, holds: list[str], lacks: list[str] | None = None,
                   doc: str = ZETA_DOC) -> dict[str, Any]:
    return {"check_id": check_id, "loop_kind": loop, "level": "contract", "surface": f"{doc} {anchor}", "inputs": [],
            "expected_result": "The plan section holds what the unit requires.", "completion_command": None,
            "required_artifact": None, "oracle": "plan_text", "fails_on_base_because": "The plan section is read as it is.",
            "broken_copy": "A section that drops the sentence the unit requires.", "fixtures": [],
            "plan_text": {"doc": doc, "anchor": anchor, "holds": holds, "lacks": lacks or []}}


def r10_git(folder: Path) -> str | None:
    if not shutil.which("git"):
        return None
    for argv in (["init", "-q"], ["add", "--", "."],
                 ["-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "commit", "-qm", "plans"]):
        subprocess.run(["git", *argv], cwd=folder, check=True, capture_output=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=folder, check=True, capture_output=True, text=True).stdout.strip()


def round10_variants(module: ModuleType, index: Any, root: Path, paths: dict[str, Path], fresh: Any, graph: Any,
                     checks: dict[str, tuple[list[str], list[str]]], found: dict[str, Any]) -> None:
    tags_path = root / "t3/t3-tags.json"
    tags = module.T3Tags(tags_path)
    full_root = root / "refs-full"
    full = module.T3Refs(full_root)
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": full, "base_root": root / "base_targets"}
    dispatch = {"for_dispatch": True, "t3_tags": tags, "t3_refs": full}
    plain_catalogue = module.ScreenCatalogue(paths["catalogue"])

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def rendered(worknode: dict[str, Any]) -> dict[str, Any]:
        worknode["request"]["acceptance_criteria"] = module.render_criteria(worknode)
        worknode["request"]["test_binding"] = module.render_test_binding(worknode, index)
        return worknode

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = f"{found.get('round10_error', '')} {name}: {type(error).__name__} {error};"

    def reuse_section() -> None:
        base = made_base(root, "r10_reuse_base", dict(R10_REUSE_BASE, **{R8_REUSED_FILE: R8_REUSED_TEXT}))
        view = module.BaseView(base)
        found["r10_reuse_found"] = {test_id: module.reused_test_trouble(test_id, view) for test_id in R10_REUSE_FOUND}
        found["r10_reuse_refused"] = {test_id: module.reused_test_trouble(test_id, view) for test_id in R10_REUSE_REFUSED}

        def reusing(command: str, version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-002")
            worknode["acceptance_items"][0]["check"].update(reuses_test_id=R8_REUSED, completion_command=command)
            return stamped(worknode, version) if version else worknode

        checks["r10_reuse_command"] = zeta_check(module, index, root, "r10_reuse_command", [reusing(R8_REUSED_COMMAND)])
        checks["r10_reuse_wrong"] = zeta_check(module, index, root, "r10_reuse_wrong", [reusing(R7_JOURNEY_COMMAND)])
        checks["r10_reuse_wrong_old"] = zeta_check(module, index, root, "r10_reuse_wrong_old", [
            reusing(R7_JOURNEY_COMMAND, ROUND9)])
        checks["r10_reuse_wrong_old_gate"] = zeta_check(module, index, root, "r10_reuse_wrong_old_gate", [
            reusing(R7_JOURNEY_COMMAND, ROUND9)], **gate)

    attempt("reuse", reuse_section)

    def uses_section() -> None:
        base = module.BaseView(made_base(root, "r10_uses_base", R10_USES_BASE))
        files = {worknode_id: {"worknode_id": worknode_id, "interface": interface,
                               "request": {"write_set_candidates": writes}}
                 for worknode_id, interface, writes in R10B_PROVIDERS}

        def listed(*ids: str) -> list[dict[str, Any]]:
            return [{"worknode_id": worknode_id, "state": "planned", "provides": ["zeta::store::RecordId"]}
                    for worknode_id in ids]

        cases = {"pub_fn": (listed("WN-P-007"), {"name": "open_store", "from": "zeta::open"}),
                 "pub_use": (listed("WN-P-005"), {"name": "RecordId", "from": "zeta::purge"}),
                 "as_alias": (listed("WN-P-006"), {"name": "Grip", "from": "zeta::grip"}),
                 "prerequisite": (listed("WN-P-001"), {"name": "RecordId", "from": "zeta::store"}),
                 "told_apart": (listed("WN-P-001", "WN-P-004"), {"name": "RecordId", "from": "zeta::sweep"}),
                 "not_told_apart": (listed("WN-P-001", "WN-P-004"), {"name": "RecordId", "from": "zeta::other"}),
                 "worknode_id_from": (listed("WN-P-001", "WN-P-004"), {"name": "RecordId", "from": "WN-P-004"}),
                 "provides_only": (listed("WN-P-008"), {"name": "RecordId", "from": "zeta::store"}),
                 "base": ([], {"name": "RecordId", "from": "zeta::store"}),
                 "base_alias": ([], {"name": "StoreHandle", "from": "zeta::store"}),
                 "neither": ([], {"name": "Missing", "from": "zeta::store"}),
                 "unread": (listed("WN-P-404"), {"name": "Missing", "from": "zeta::store"})}
        found["r10_uses"] = {name: list(module.uses_provider(dict(entry, why="made up"), {"prerequisites": prerequisites},
                                                             files, base))
                             for name, (prerequisites, entry) in cases.items()}

    attempt("uses", uses_section)

    def reaches_section() -> None:
        for relative, document in R10C_ZETA_SCHEMAS.items():
            (root / relative).write_text(json.dumps(document), encoding="utf-8")

        def reaching(worknode_id: str, sources: list[str], *entries: dict[str, Any], loop: str = "stays") -> dict[str, Any]:
            worknode = fresh(worknode_id)
            worknode["request"]["source_plan_unit_ids"] = list(sources)
            check = worknode["acceptance_items"][0]["check"]
            check["loop_kind"] = loop
            worknode["reaches"] = [json.loads(json.dumps(entry).replace("OWN_CHECK", check["check_id"]))
                                   for entry in entries]
            return worknode

        def held(contract: str, via: list[str], key: str = "failure:store_full", **extra: Any) -> dict[str, Any]:
            return dict({"contract_unit_id": contract, "via": via, "side": "held",
                         "rules": [{"rule": key, "check_ids": ["OWN_CHECK"]}]}, **extra)

        def outside(contract: str, via: list[str], checks: list[str] | None = None, **extra: Any) -> dict[str, Any]:
            return dict({"contract_unit_id": contract, "via": via, "side": "outside",
                         "rules": [{"rule": f"criterion:{contract}-A001",
                                    "check_ids": ["OWN_CHECK"] if checks is None else checks}]}, **extra)

        def unreached(contract: str, via: list[str]) -> dict[str, Any]:
            return {"contract_unit_id": contract, "via": via, "not_reached": "named only as a heading; no rule is reached"}

        variants = {
            "held_source": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"]))],
            "held_other": [reaching("WN-P-002", ["ZE-002"], held("ZE-001", ["ZE-002"])), fresh("WN-P-001")],
            "outside_source": [reaching("WN-P-002", ["ZE-002"], outside("ZE-001", ["ZE-002"])), fresh("WN-P-001")],
            "outside_claimed": [reaching("WN-P-002", ["AL-001"], outside("BE-001", ["AL-001"])),
                                reaching("WN-P-001", ["ZE-001"], held("BE-001", ["ZE-001"]))],
            "twice_held": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"])),
                           reaching("WN-P-002", ["ZE-002", "ZE-001"], held("ZE-001", ["ZE-001"]))],
            "outside_changes": [reaching("WN-P-001", ["AL-001"], outside("BE-001", ["AL-001"]), loop="changes")],
            "outside_good": [reaching("WN-P-001", ["AL-001"], outside("BE-001", ["AL-001"]))],
            "not_reached": [reaching("WN-P-001", ["AL-001"], unreached("BE-001", ["AL-001"]))],
            "module_held": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"], base_module="zeta::store"))],
            "key_encoded": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"],
                                                                  key="schema:Plans/zeta%20rows.schema.json#/properties/id"))],
            "key_space": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"],
                                                                key="schema:Plans/zeta rows.schema.json#/properties/id"))],
            "key_hash": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"],
                                                               key="schema:Plans/zeta.schema.json#/properties/a#b"))],
            "key_hash_encoded": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"],
                                                                       key="schema:Plans/zeta.schema.json#/properties/a%23b"))],
            "key_outside_plans": [reaching("WN-P-001", ["ZE-001"], held("ZE-001", ["ZE-001"],
                                                                        key="schema:zeta.schema.json#/properties/id"))],
            "via": [reaching("WN-P-002", ["ZE-002"], unreached("ZE-001", ["ZE-009"])), fresh("WN-P-001")],
            "foreign": [reaching("WN-P-001", ["ZE-001"], dict(held("ZE-001", ["ZE-001"]), rules=[
                {"rule": "failure:store_full", "check_ids": ["zeta_not_a_check"]}]))],
            "sideless": [reaching("WN-P-001", ["ZE-001"], {"contract_unit_id": "ZE-001", "via": ["ZE-001"],
                                                          "edge": "owner_reference", "rules": []})],
        }
        reused = reaching("WN-P-001", ["AL-001"], outside("BE-001", ["AL-001"]))
        reused["acceptance_items"][0]["check"].update(reuses_test_id=R8_REUSED, completion_command=R8_REUSED_COMMAND)
        variants["reused"] = [reused]
        for name, worknodes in variants.items():
            checks[f"r10b_reach_{name}"] = zeta_check(module, index, root, f"r10b_reach_{name}", worknodes)
        checks["r10b_reach_old"] = zeta_check(module, index, root, "r10b_reach_old", [
            stamped(reaching("WN-P-002", ["ZE-002"], unreached("ZE-001", ["ZE-009"])), ROUND9), fresh("WN-P-001")])
        eta = root / "r10b_eta"
        binding_root(eta)
        plan_root(eta, ETA_DOC, ETA_UNITS)
        eta_index = module.PlanIndex(eta, None)
        own = fresh("WN-P-001")["acceptance_items"][0]["check"]["check_id"]

        def eta_holding(contract: str) -> dict[str, Any]:
            worknode = fresh("WN-P-001")
            worknode["request"]["source_plan_unit_ids"] = ["ET-001"]
            worknode["reaches"] = [{"contract_unit_id": contract, "via": ["ET-001"], "side": "held",
                                    "rules": [{"rule": f"criterion:{contract}-A001", "check_ids": [own]}]}]
            return worknode

        found["r10b_eta"] = {"context_only": eta_index.context_only("ET-002"),
                             "held_context_only": module.reaches_form_problems(eta_holding("ET-002"), eta_index),
                             "held_built": module.reaches_form_problems(eta_holding("ET-003"), eta_index)}

        def listed_set(*worknodes: dict[str, Any], **options: Any) -> tuple[list[str], list[str]]:
            name = f"r10b_listed_{len(checks)}"
            return zeta_check(module, index, root, name, list(worknodes), **options)

        checks["r10b_listed_outside"] = listed_set(reaching("WN-P-001", ["AL-001"]))
        checks["r10b_listed_outside_gate"] = listed_set(stamped(reaching("WN-P-001", ["AL-001"]), ROUND9), **gate)
        checks["r10b_listed_held"] = listed_set(reaching("WN-P-001", ["BE-001"]), reaching("WN-P-002", ["AL-001"]))
        checks["r10b_listed_held_gate"] = listed_set(stamped(reaching("WN-P-001", ["BE-001"]), ROUND9),
                                                     stamped(reaching("WN-P-002", ["AL-001"]), ROUND9), **gate)
        checks["r10b_listed_unreached"] = listed_set(reaching("WN-P-001", ["BE-001"], unreached("BE-001", ["BE-001"])),
                                                     reaching("WN-P-002", ["AL-001"]))
        graph_only = root / "r10b_graph_only"
        graph_only.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / "a/compile-receipt.json", graph_only / "compile-receipt.json")
        checks["r10b_listed_unread_gate"] = listed_set(stamped(reaching("WN-P-001", ["ZE-001"]), ROUND9), **dict(
            gate, graph=module.WorkGraph([graph_only / "compile-receipt.json"])))

        folder = root / "r10b_reach_bind"
        def traced(worknode: dict[str, Any]) -> dict[str, Any]:
            worknode["acceptance_items"][0]["source_acceptance_unit_ids"] = sorted({
                record["acceptance_unit_id"] for unit_id in worknode["request"]["source_plan_unit_ids"]
                for record in index.real_acceptance(unit_id)})
            return worknode

        enforcer = fresh("WN-P-001")
        enforcer["request"]["source_plan_unit_ids"] = ["BE-001"]
        enforcer_file = saved(folder / "enforcer", [traced(enforcer)])[0]

        reader = rendered(traced(reaching("WN-P-002", ["AL-001"], outside("BE-001", ["AL-001"]))))
        lonely = rendered(traced(reaching("WN-P-003", ["AL-002"], outside("BE-001", ["AL-002"]))))
        moduled = rendered(reaching("WN-P-004", ["AL-003"], outside("BE-002", ["AL-003"], base_module="zeta::store")))
        missing = rendered(reaching("WN-P-004", ["AL-003"], outside("BE-002", ["AL-003"], base_module="zeta::absent")))
        claimed = rendered(reaching("WN-P-002", ["AL-001"], outside("BE-001", ["AL-001"], base_module="zeta::store")))
        unchecked = rendered(reaching("WN-P-001", ["ZE-001"], dict(held("ZE-001", ["ZE-001"]), rules=[
            {"rule": "failure:store_full", "check_ids": []}])))
        files = {name: saved(folder / name, [document])[0] for name, document in (
            ("reader", reader), ("lonely", lonely), ("moduled", moduled), ("missing", missing), ("claimed", claimed),
            ("unchecked", unchecked))}
        base, commit = r8_git_base(root, "r10b_reach_base", R10_USES_BASE)
        found["r10b_reach_commit"] = commit
        known = ["--worknodes", str(enforcer_file)]
        calls = {
            "landed": ["bind", str(files["reader"]), "--out", str(folder / "out-landed"), "--base-root", str(base),
                       "--landed", json.dumps({"WN-P-001": "e" * 40}), *known],
            "unlanded": ["bind", str(files["reader"]), "--out", str(folder / "out-unlanded"), "--base-root", str(base),
                         "--landed", "{}", *known],
            "lonely": ["bind", str(files["lonely"]), "--out", str(folder / "out-lonely"), "--base-root", str(base),
                       "--landed", "{}"],
            "moduled": ["bind", str(files["moduled"]), "--out", str(folder / "out-moduled"), "--base-root", str(base)],
            "missing": ["bind", str(files["missing"]), "--out", str(folder / "out-missing"), "--base-root", str(base)],
            "claimed": ["bind", str(files["claimed"]), "--out", str(folder / "out-claimed"), "--base-root", str(base),
                        *known],
            "unchecked": ["bind", str(files["unchecked"]), "--out", str(folder / "out-unchecked")]}
        cli_runs(module, [["--root", str(root), "bind", str(files["lonely" if name == "lonely" else "reader"]), "--out",
                           str(folder / f"out-{name}"), "--base-root", str(base), *([] if name == "lonely" else known)]
                          for name in ("landed", "unlanded", "lonely")])
        runs = dict(zip(calls, cli_runs(module, [["--root", str(root), *argv] for argv in calls.values()])))
        found["r10b_reach_bind"] = {name: {"run": runs[name], "receipts": [
            json.loads(path.read_text(encoding="utf-8")) for path in sorted((folder / f"out-{name}").rglob("*.json"))
            if "--landed" not in calls[name] or ".gate." not in path.name]}
            for name in calls}
        for name, document in (("unlanded", reader), ("lonely", lonely)):
            out = folder / f"out-{name}"
            cli_runs(module, [["--root", str(root), "bind", str(files[name if name == "lonely" else "reader"]), "--out",
                               str(out), "--base-root", str(base), *(known if name == "unlanded" else [])]])
            checks[f"r10b_owner_gate_{name}"] = zeta_check(module, index, root, f"r10b_owner_gate_{name}",
                                                           [copy.deepcopy(document)], keep_binding=True, bind_folder=out,
                                                           **gate)
            checks[f"r10b_owner_dispatch_{name}"] = zeta_check(module, index, root, f"r10b_owner_dispatch_{name}",
                                                               [copy.deepcopy(document)], keep_binding=True,
                                                               bind_folder=out, base_root=base, **dispatch)
        checks["r10b_unchecked_gate"] = zeta_check(module, index, root, "r10b_unchecked_gate", [copy.deepcopy(unchecked)],
                                                   keep_binding=True, bind_folder=folder / "out-unchecked", **gate)
        elsewhere = json.loads(json.dumps(reaching("WN-P-002", ["BE-001"], outside("AL-001", ["BE-001"])))
                               .replace("WN-P-002", "WN-L-001").replace("wn_p_002", "wn_l_001"))
        elsewhere["set"] = "L"
        mutual = [rendered(reaching("WN-P-001", ["AL-001"], outside("BE-001", ["AL-001"]))), rendered(elsewhere)]
        found["r10b_rc_reach"] = recompiled(module, root / "recompile/r10b_reach", mutual, [])
        checks["r10b_mutual"] = zeta_check(module, index, root, "r10b_mutual", [copy.deepcopy(document) for document in mutual])

    attempt("reaches", reaches_section)

    def criteria_section() -> None:
        def criteria(count: int, listed: list[int] | None, carried: bool = True, version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-004")
            worknode["deferred"][0]["criteria"] = [R8_CRITERIA["ZE-004"], R10_SECOND_CRITERION][:count]
            item = worknode["acceptance_items"][0]
            if not carried:
                item.pop("deferral_item_id", None)
            if listed is not None:
                item["deferral_criteria"] = listed
            return stamped(worknode, version) if version else worknode

        checks["r10_dc_both"] = zeta_check(module, index, root, "r10_dc_both", [criteria(2, [1, 2])])
        checks["r10_dc_one"] = zeta_check(module, index, root, "r10_dc_one", [criteria(1, None)])
        checks["r10_dc_missing"] = zeta_check(module, index, root, "r10_dc_missing", [criteria(2, None)])
        checks["r10_dc_outside"] = zeta_check(module, index, root, "r10_dc_outside", [criteria(2, [3])])
        checks["r10_dc_stray"] = zeta_check(module, index, root, "r10_dc_stray", [criteria(2, [1], carried=False)])
        checks["r10_dc_old"] = zeta_check(module, index, root, "r10_dc_old", [criteria(2, [3], version=ROUND9)])
        checks["r10_dc_old_gate"] = zeta_check(module, index, root, "r10_dc_old_gate", [criteria(2, [3], version=ROUND9)],
                                               **gate)

    attempt("deferral_criteria", criteria_section)

    def wiring_section() -> None:
        (root / R10_TOUCH).write_text(json.dumps(R10_TOUCH_DOC), encoding="utf-8")

        def row(action_id: str, element: str) -> dict[str, Any]:
            return {"ui_element_id": element, "ui_command_id": action_id, "handler_location": None, "kind": "local_action",
                    "sides": ["element", "command"], "contract_ref": f"{R10_TOUCH}#rows/{action_id}"}

        def wired(rows: list[dict[str, Any]]) -> dict[str, Any]:
            worknode = fresh("WN-P-003")
            worknode["wiring"] = rows
            return worknode

        checks["r10_rows_pass"] = zeta_check(module, index, root, "r10_rows_pass", [
            wired([row("commands.create", R10_CREATE), row("ui.onboarding.start", R10_WELCOME)])])
        checks["r10_rows_inexact"] = zeta_check(module, index, root, "r10_rows_inexact", [
            wired([row("commands.create", "Commands manager: Create command")])])
        checks["r10_rows_kind"] = zeta_check(module, index, root, "r10_rows_kind", [
            wired([dict(row("cmd.zeta.purge", R10_CREATE), ui_command_id="zeta.purge")])])
        unwired = fresh("WN-P-003")
        unwired.pop("wiring", None)
        checks["r10_ui_old_dispatch"] = zeta_check(module, index, root, "r10_ui_old_dispatch", [
            stamped(unwired, R7_VERSION)], **dispatch)

    attempt("wiring", wiring_section)

    def journey_section() -> None:
        owner = {"worknode_id": "WN-K-001", "status": "checked",
                 "request": {"write_set_candidates": ["crates/zeta/src/k.rs"], "source_plan_unit_ids": [],
                             "ordering": {"build_phase": "core_runtime", "depends_on": [], "required_before_start": []}},
                 "journeys": [{"journey_id": "J-k", "worknode_ids": ["WN-P-003"], "plan_unit_ids": ["ZE-003"]}]}
        owner_path = root / "r10/known-owner/WN-K-001.json"
        owner_path.parent.mkdir(parents=True, exist_ok=True)
        owner_path.write_text(json.dumps(owner), encoding="utf-8")
        out = root / "r10_compile_phase"
        try:
            module.compile_scope(index, zeta_scope(), out, known_paths=[owner_path])
            found["r10_compile_phase"] = {"refused": None}
        except module.ScopeRefused as refusal:
            found["r10_compile_phase"] = {"refused": str(refusal)}
        found["r10_compile_phase"]["files"] = sorted(path.name for path in out.rglob("*") if path.is_file()) \
            if out.exists() else []
        later = dict(owner, request=dict(owner["request"], ordering=dict(owner["request"]["ordering"],
                                                                         build_phase="gui_shell")))
        later_path = root / "r10/known-later/WN-K-001.json"
        later_path.parent.mkdir(parents=True, exist_ok=True)
        later_path.write_text(json.dumps(later), encoding="utf-8")
        found["r10_compile_later"] = module.compile_scope(index, zeta_scope(), root / "r10_compile_later",
                                                          known_paths=[later_path])
        scope_path = root / "r10b/scope.json"
        scope_path.parent.mkdir(parents=True, exist_ok=True)
        scope_path.write_text(json.dumps(zeta_scope()), encoding="utf-8")
        skeleton_out = root / "r10b_skeleton_phase"
        found["r10b_skeleton_phase"] = {
            "run": cli_runs(module, [["--root", str(root), "skeleton", "--out", str(skeleton_out), str(scope_path),
                                      "--worknodes", str(owner_path)]])[0],
            "files": sorted(path.name for path in skeleton_out.rglob("*") if path.is_file()) if skeleton_out.exists() else []}
        late_owner = fresh("WN-P-001")
        late_owner["request"]["ordering"]["build_phase"] = "core_runtime"
        late_owner["journeys"] = [{"journey_id": "J-late", "worknode_ids": ["WN-P-003"], "plan_unit_ids": ["ZE-003"]}]
        late_peer = fresh("WN-P-003")
        late_peer["request"]["ordering"]["build_phase"] = "gui_shell"
        found["r10b_recompile_phase"] = recompiled(module, root / "recompile/r10b_phase",
                                                   [rendered(late_owner), rendered(late_peer)], [])

    attempt("journeys", journey_section)

    def leftover_section() -> None:
        receipt = root / "r10/old-trace-receipt.json"
        receipt.parent.mkdir(parents=True, exist_ok=True)
        carried = fresh("WN-P-005")
        ids = sorted({acceptance_id for part in carried["unit_parts"] for entry in part.get("leftovers") or []
                      for acceptance_id in entry.get("acceptance_unit_ids") or []})
        receipt.write_text(json.dumps({"stage": "workgraph_construction", "coverage": {}, "worknodes": [
            {"worknode_id": "WN-C-040", "unit_ids": ["ZE-005"], "traced_acceptance_unit_ids": ids, "leftovers": []}]}),
            encoding="utf-8")
        (receipt.parent / "WN-C-040.json").write_text(json.dumps({"worknode_id": "WN-C-040", "request": {
            "source_plan_unit_ids": ["ZE-005"]}}), encoding="utf-8")
        old_trace = module.WorkGraph([receipt])

        def sent(keyed: bool) -> dict[str, Any]:
            worknode = fresh("WN-P-005")
            for part in worknode["unit_parts"]:
                for entry in part.get("leftovers") or []:
                    entry.update(worknode_id="WN-C-040", wake=[{"kind": "dependency_landed", "ref": "WN-C-040"}])
                    if not keyed:
                        entry.pop("share_ids", None)
            if not keyed:
                for item in worknode["acceptance_items"]:
                    item.pop("share_ids", None)
                stamped(worknode, R7_VERSION)
            return worknode

        checks["r10_keyed_receipt"] = zeta_check(module, index, root, "r10_keyed_receipt", [sent(True)], graph=old_trace)
        checks["r10_keyed_file"] = zeta_check(module, index, root, "r10_keyed_file", [fresh("WN-P-005"), fresh("WN-P-006")],
                                              graph=old_trace)
        checks["r10_unkeyed_receipt"] = zeta_check(module, index, root, "r10_unkeyed_receipt", [sent(False)],
                                                   graph=old_trace)

    attempt("leftovers", leftover_section)

    def manifest_section() -> None:
        made: dict[str, tuple[Any, str, str]] = {}
        for name in ("own", "screen_id", "shot", "outside"):
            folder = root / f"r10_catalogue_{name}"
            shutil.copytree(paths["catalogue"].parent, folder)
            manifest = pinned_shots(folder, R7_MANIFEST)
            own_catalogue(folder / paths["catalogue"].name, manifest)
            listed = "manifests/scr-zeta-status.json"
            if name == "screen_id":
                manifest["screen_id"] = "scr-zeta-other"
            if name == "shot":
                other = folder / "shots/scr-zeta-other__basic-dark__1280x720.png"
                other.write_text("another screen's shot\n", encoding="utf-8")
                manifest["shots"][0].update(png="shots/scr-zeta-other__basic-dark__1280x720.png",
                                            png_sha256=hashlib.sha256(other.read_bytes()).hexdigest())
            if name == "outside":
                listed = "elsewhere/scr-zeta-status.json"
            target = folder / listed
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(manifest), encoding="utf-8")
            made[name] = (module.ScreenCatalogue(folder / paths["catalogue"].name), listed,
                          hashlib.sha256(target.read_bytes()).hexdigest())
        for name, (catalogue, listed, sha) in made.items():
            worknode = fresh("WN-P-003")
            worknode["creative"] = "gui"
            worknode["creative_reason"] = "a faithful copy"
            worknode["design_source"] = dict(worknode["design_source"], manifest={"path": listed, "sha256": sha})
            checks[f"r10_manifest_{name}"] = zeta_check(module, index, root, f"r10_manifest_{name}", [worknode],
                                                        catalogue=catalogue, **dispatch)

    attempt("manifest", manifest_section)

    def look_section() -> None:
        def looked() -> dict[str, Any]:
            worknode = fresh("WN-P-003")
            worknode.update(creative="gui", creative_reason="a faithful copy")
            worknode.pop("design_source", None)
            worknode["context"]["screen"] = {key: value for key, value in ZETA_SCREEN.items() if key != "look"}
            return worknode

        checks["r10_look_note"] = zeta_check(module, index, root, "r10_look_note", [looked()], catalogue=plain_catalogue)
        checks["r10_look_gate"] = zeta_check(module, index, root, "r10_look_gate", [looked()], catalogue=plain_catalogue,
                                             **gate)
        checks["r10_look_old"] = zeta_check(module, index, root, "r10_look_old", [stamped(looked(), ROUND9)],
                                            catalogue=plain_catalogue)

    attempt("look", look_section)

    def features_section() -> None:
        def held(was_checked: bool, featured: bool) -> dict[str, Any]:
            worknode = fresh("WN-P-001")
            worknode["status"] = "blocked"
            history = [{"state": "checked", "at": "2026-12-06T01:00:00Z", "generation": 0, "reason": "gated"}] \
                if was_checked else []
            worknode["state_history"] = history + [
                {"state": "blocked", "at": "2026-12-06T02:00:00Z", "generation": 0, "reason": "waits",
                 "wake": [{"kind": "dependency_landed", "ref": "WN-P-004"}]}]
            if featured:
                worknode["features"] = [{"id": "feat-zeta-store", "name": "Zeta store", "journeys": [], "source": "hand"}]
            else:
                worknode.pop("features", None)
            return worknode

        checks["r10_features_blocked"] = zeta_check(module, index, root, "r10_features_blocked", [held(True, False)])
        checks["r10_features_blocked_pass"] = zeta_check(module, index, root, "r10_features_blocked_pass", [held(True, True)])
        checks["r10_features_never"] = zeta_check(module, index, root, "r10_features_never", [held(False, False)])

    attempt("features", features_section)

    def membership_section() -> None:
        settled = copy.deepcopy(next(iter(found["r8_rc_membership"]["before"].values())))
        gaps = [finding for finding in next(iter(found["r8_rc_membership"]["after"].values())).get("findings") or []
                if MEMBERSHIP_KEY in finding["finding_id"]]
        settled.setdefault("findings", []).extend(dict(finding, disposition="managing_decision") for finding in gaps)
        again_tags = copy.deepcopy(T3_TAGS)
        again_tags["units"]["ZE-002"] = dict(again_tags["units"]["ZE-002"], areas=["storage"], state="gated")
        again_path = root / "t3/t3-tags-moved-again.json"
        again_path.write_text(json.dumps(again_tags), encoding="utf-8")
        found["r10_membership_same"] = recompiled(module, root / "recompile/r10_membership_same", [copy.deepcopy(settled)],
                                                  ["--t3-tags", str(root / "t3/t3-tags-moved.json"), "--t3-refs-root",
                                                   str(full_root)])
        found["r10_membership_other"] = recompiled(module, root / "recompile/r10_membership_other",
                                                   [copy.deepcopy(settled)],
                                                   ["--t3-tags", str(again_path), "--t3-refs-root", str(full_root)])
        older = copy.deepcopy(next(iter(found["r8_rc_membership"]["before"].values())))
        older.setdefault("findings", []).extend(dict(
            finding, disposition="managing_decision",
            finding_id=f"F-{older['worknode_id']}-t3-membership-agent-runtime-ZE-002") for finding in gaps)
        found["r10_membership_older"] = recompiled(module, root / "recompile/r10_membership_older", [older],
                                                   ["--t3-tags", str(root / "t3/t3-tags-moved.json"), "--t3-refs-root",
                                                    str(full_root)])

    attempt("membership", membership_section)

    def plan_section() -> None:
        def planned(*built: dict[str, Any], writes: list[str] | None = None, worknode_id: str = "WN-P-001") -> dict[str, Any]:
            worknode = fresh(worknode_id)
            worknode["request"]["write_set_candidates"] = writes or []
            worknode.pop("journeys", None)
            first = worknode["acceptance_items"][0]
            items = []
            for number, check in enumerate(built, 1):
                item = copy.deepcopy(first)
                item["item_id"] = f"{worknode_id}-I{number:02d}"
                item["check"] = check
                items.append(item)
            worknode["acceptance_items"] = items
            return worknode

        keeps = r10_plan_check("zeta_plan_keeps_once", "stays", "ZE-001", ["keeps each   record\nonce"])
        variants = {
            "stays_pass": planned(keeps),
            "stays_fail": planned(r10_plan_check("zeta_plan_keeps_twice", "stays", "ZE-001", ["keeps each record twice"])),
            "changes_fail": planned(r10_plan_check("zeta_plan_sweep_hourly", "changes", "ZE-004",
                                                   ["removes expired records every hour"])),
            "changes_pass": planned(r10_plan_check("zeta_plan_sweep_says", "changes", "ZE-004", ["removes expired records"])),
            "heading": planned(r10_plan_check("zeta_plan_reader_heading", "stays", "ZE-002 - Zeta reader",
                                              ["plan_unit_id: ZE-002"], ["plan_unit_id: ZE-003"])),
            "no_anchor": planned(r10_plan_check("zeta_plan_nowhere", "stays", "No such heading", ["anything"])),
            "anchored": planned(r10_plan_check("zeta_plan_lease_renewed", "stays", "Lease renewed",
                                               ["A renewed lease keeps the holder"], ["kappa-lease-lost"],
                                               doc="Plans/Kappa.md")),
            "dotted": planned(r10_plan_check("zeta_plan_dotted", "stays", "ZE-001", ["keeps"], doc="Plans/../Plans/Zeta.md")),
            "mixed": planned(keeps, copy.deepcopy(fresh("WN-P-001")["acceptance_items"][0]["check"])),
            "writing": planned(keeps, writes=[ZETA_WRITES["WN-P-001"]]),
        }
        for name, worknode in variants.items():
            checks[f"r10_plan_{name}"] = zeta_check(module, index, root, f"r10_plan_{name}", [worknode])
        checks["r10_plan_mixed_old"] = zeta_check(module, index, root, "r10_plan_mixed_old", [
            stamped(copy.deepcopy(variants["mixed"]), ROUND9)])
        checks["r10_plan_dispatch"] = zeta_check(module, index, root, "r10_plan_dispatch", [
            planned(copy.deepcopy(keeps))], **dispatch)
        checks["r10_plan_dispatch_old"] = zeta_check(module, index, root, "r10_plan_dispatch_old", [
            stamped(planned(copy.deepcopy(keeps)), ROUND9)], **dispatch)
        checks["r10_plan_dispatch_clean"] = zeta_check(module, index, root, "r10_plan_dispatch_clean", [
            fresh("WN-P-002")], **dispatch)

        def pathed(version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-002")
            worknode["acceptance_items"][0]["check"]["surface"] = f"{ZETA_DOC}#ZE-002"
            return stamped(worknode, version) if version else worknode

        checks["r10_paths_new"] = zeta_check(module, index, root, "r10_paths_new", [pathed()])
        checks["r10_paths_old"] = zeta_check(module, index, root, "r10_paths_old", [pathed(ROUND9)])
        checks["r10_paths_old_gate"] = zeta_check(module, index, root, "r10_paths_old_gate", [pathed(ROUND9)], **gate)
        checks["r10_paths_clean"] = zeta_check(module, index, root, "r10_paths_clean", [fresh("WN-P-002")])

        def writing(version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-002")
            worknode["request"]["write_set_candidates"] = [ZETA_WRITES["WN-P-002"], ZETA_DOC]
            return stamped(worknode, version) if version else worknode

        checks["r10_write_plans"] = zeta_check(module, index, root, "r10_write_plans", [writing()])
        checks["r10_write_plans_old"] = zeta_check(module, index, root, "r10_write_plans_old", [writing("0.5.0")])

        plan_sha = hashlib.sha256((root / ZETA_DOC).read_bytes()).hexdigest()

        def sourced(head: str | None = None, sha: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-002")
            pinned = (worknode.get("provenance") or {}).get("plan_head")
            fixture_path = root / "checks/r10_fixture_rows.json"
            fixture_path.parent.mkdir(parents=True, exist_ok=True)
            fixture_path.write_text("{\"rows\": []}\n", encoding="utf-8")
            worknode["acceptance_items"][0]["check"]["fixtures"] = [{
                "path": ZETA_ROWS, "sha256": hashlib.sha256(fixture_path.read_bytes()).hexdigest(),
                "source": {"path": ZETA_DOC, "anchor": "ZE-002", "plan_head": head or pinned, "sha256": sha or plan_sha}}]
            return worknode

        checks["r10_source_pass"] = zeta_check(module, index, root, "r10_source_pass", [sourced()])
        checks["r10_source_head"] = zeta_check(module, index, root, "r10_source_head", [sourced(head="1" * 40)])
        checks["r10_source_sha"] = zeta_check(module, index, root, "r10_source_sha", [sourced(sha="0" * 64)])

        plans = root / "r10_plans"
        shutil.copytree(root / "Plans", plans / "Plans")
        head = r10_git(plans)
        found["r10_plans_head"] = head
        folder = root / "r10_plan_check"
        passing = saved(folder / "passing", [rendered(copy.deepcopy(variants["stays_pass"]))])[0]
        failing = saved(folder / "failing", [rendered(copy.deepcopy(variants["changes_fail"]))])[0]
        plain = saved(folder / "plain", [rendered(fresh("WN-P-002"))])[0]
        runs = cli_runs(module, [
            ["plan-check", "--root", str(plans), "--receipt-dir", str(folder / "out-pass"), str(passing)],
            ["plan-check", "--root", str(plans), "--receipt-dir", str(folder / "out-fail"), str(failing)],
            ["plan-check", "--root", str(plans), "--receipt-dir", str(folder / "out-refused"), str(passing), str(plain)]])
        found["r10_plan_check"] = {
            "runs": runs, "content": module.content_sha256(json.loads(passing.read_text(encoding="utf-8"))),
            "trees": {name: sorted(path.relative_to(folder / name).as_posix() for path in (folder / name).rglob("*.json"))
                      if (folder / name).exists() else [] for name in ("out-pass", "out-fail", "out-refused")},
            "receipts": {name: [json.loads(path.read_text(encoding="utf-8")) for path in (folder / name).rglob("*.json")]
                         if (folder / name).exists() else [] for name in ("out-pass", "out-fail")}}
        found["r10_rc_plan"] = recompiled(module, root / "recompile/r10_plan", [rendered(copy.deepcopy(variants["mixed"]))],
                                          [])
        bound = cli_runs(module, [["--root", str(root), "bind", str(passing), "--out", str(folder / "bind")]])[0]
        found["r10_plan_bind"] = {"run": bound, "receipts": [json.loads(path.read_text(encoding="utf-8"))
                                                             for path in (folder / "bind").rglob("*.json")]}

    attempt("plan_text", plan_section)


def r10_write_doc(path: Path, document: dict[str, Any]) -> None:
    path.write_text(json.dumps(document, indent=1), encoding="utf-8")


def r10_unblock_section(module: ModuleType, root: Path, found: dict[str, Any]) -> None:
    schema = root / "worknode.schema.json"

    def dispatched(made: dict[str, Any], ids: list[str], given: list[str], **options: Any) -> list[str]:
        notes: list[str] = []
        return module.check_worknodes(module.PlanIndex(made["root"], None), [made["paths"][worknode_id] for worknode_id in ids],
                                      schema, True, 0, notes, graph=module.WorkGraph([made["receipt"]]),
                                      prerequisite_paths=[made["paths"][worknode_id] for worknode_id in given], **options)

    joined, (joined_id,), joined_shas, joined_gate = r9_prepared(module, root, "r10-joined", {"ZE-004": True},
                                                                 [["ZE-004"]], 4, False)
    complete = r8_evidence(module, joined, "complete", "completeness", "ZE-004", joined_shas[joined_id])
    referee = r8_evidence(module, joined, "referee", "referee", "ZE-004", joined_shas[joined_id])
    found["r10_joined"] = r8_unblock(module, joined, [joined_id], [joined_gate], [complete, referee])
    base, commit = r8_git_base(root, "r10_joined_base", {"README.md": "base\n"})
    found["r10_joined_bind"] = cli_runs(module, [["--root", str(joined["root"]), "bind", str(joined["paths"][joined_id]),
                                                  "--workgraph", str(joined["receipt"]), "--base-root", str(base),
                                                  "--landed", "{}"]])[0]
    found["r10_joined_dispatch"] = dispatched(joined, [joined_id], [], for_dispatch=True, base_root=base,
                                              bind_folder=joined["folder"] / "bind") if commit else None

    twin, (twin_id,), twin_shas, twin_gate = r9_prepared(module, root, "r10-joined-twin", {"ZE-004": True}, [["ZE-004"]], 4,
                                                         False)
    twin_evidence = [r8_evidence(module, twin, "complete", "completeness", "ZE-004", twin_shas[twin_id]),
                     r8_evidence(module, twin, "referee", "referee", "ZE-004", twin_shas[twin_id])]
    document = json.loads(twin["paths"][twin_id].read_text(encoding="utf-8"))
    document["provenance"].setdefault("runs", []).append({"run_id": "gate-r10", "model": "selftest", "kind": "gate"})
    r10_write_doc(twin["paths"][twin_id], document)
    found["r10_twin"] = r8_unblock(module, twin, [twin_id], [twin_gate], twin_evidence)
    found["r10_twin_gate"] = dispatched(twin, [twin_id], [], for_gate=True, bind_folder=twin["folder"] / "bind")

    crash, (crash_id,), crash_shas, crash_gate = r9_prepared(module, root, "r10-crash", {"ZE-004": False}, [["ZE-004"]], 4,
                                                             True)
    crash_complete = r8_evidence(module, crash, "complete", "completeness", "ZE-004", crash_shas[crash_id])
    crash_path = crash["paths"][crash_id]
    before = crash_path.read_bytes()
    found["r10_crash_first"] = r8_unblock(module, crash, [crash_id], [crash_gate], [crash_complete], handed_off=True,
                                          generations={crash_id: 0})
    crash_path.write_bytes(before)
    found["r10_crash_rerun"] = r8_unblock(module, crash, [crash_id], [crash_gate], [crash_complete], handed_off=True,
                                          generations={crash_id: 0})
    for link in (crash["folder"] / "unblock").rglob("*.json"):
        link.unlink()
    found["r10_crash_unlinked"] = r8_unblock(module, crash, [crash_id], [crash_gate], [crash_complete], handed_off=True,
                                             generations={crash_id: 0})

    split, members, split_shas, split_gate = r9_prepared(module, root, "r10-split", {"ZE-005": False}, [["ZE-005"]], 2,
                                                         True)
    evidence = [r8_evidence(module, split, f"complete-{member}", "completeness", "ZE-005", split_shas[member])
                for member in members]
    found["r10_split_members"] = members
    found["r10_split_before"] = dispatched(split, [members[1]], [members[0]], for_dispatch=True)
    restored = split["paths"][members[0]]
    kept = restored.read_bytes()
    found["r10_split_first"] = r8_unblock(module, split, members, [split_gate], evidence, handed_off=True,
                                          generations={member: 0 for member in members})
    restored.write_bytes(kept)
    found["r10_split_half"] = dispatched(split, [members[1]], [members[0]], for_dispatch=True)
    found["r10_split_unread"] = dispatched(split, [members[1]], [], for_dispatch=True)
    found["r10_split_rerun"] = r8_unblock(module, split, members, [split_gate], evidence, handed_off=True,
                                          generations={member: 0 for member in members})
    found["r10_split_after"] = dispatched(split, [members[1]], [members[0]], for_dispatch=True)

    handed, (handed_id,), handed_shas, handed_gate = r9_prepared(module, root, "r10-handed", {"ZE-004": False},
                                                                 [["ZE-004"]], 4, True)
    notes: list[str] = []
    found["r10_handed_check"] = (module.check_worknodes(
        module.PlanIndex(handed["root"], None), [handed["paths"][handed_id]], schema, True, 0, notes,
        graph=module.WorkGraph([handed["receipt"]])), notes)
    found["r10_handed_status"] = json.loads(handed["paths"][handed_id].read_text(encoding="utf-8"))["status"]
    handed_complete = r8_evidence(module, handed, "complete", "completeness", "ZE-004", handed_shas[handed_id])
    found["r10_handed_unblock"] = r8_unblock(module, handed, [handed_id], [handed_gate], [handed_complete], handed_off=True,
                                             generations={handed_id: 0})
    found["r10_handed_id"] = handed_id

    made = r8_unblock_set(module, root, "r10-criteria", {"ZE-004": False}, [["ZE-004"]], 4)
    (criteria_id,) = sorted(made["paths"])
    criteria_index = module.PlanIndex(made["root"], None)
    both = [R8_CRITERIA["ZE-004"], R10_SECOND_CRITERION]

    def listed(positions: list[int]) -> str:
        path = made["paths"][criteria_id]
        document = json.loads(path.read_text(encoding="utf-8"))
        document["deferred"][0]["criteria"] = list(both)
        for item in document["acceptance_items"]:
            if item.get("deferral_item_id"):
                item["deferral_criteria"] = positions
        document["request"]["acceptance_criteria"] = module.render_criteria(document)
        document["request"]["test_binding"] = module.render_test_binding(document, criteria_index)
        r10_write_doc(path, document)
        sha = module.content_sha256(document)
        r8_bound(module, made, [criteria_id])
        return sha

    def complete_for(sha: str, name: str) -> Path:
        path = made["folder"] / "evidence" / f"{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"kind": "completeness", "plan_unit_id": "ZE-004",
                                    "criteria_sha256": module.criteria_sha256(both), "content_sha256": sha,
                                    "verdict": "pass", "run_id": name}), encoding="utf-8")
        return path

    one = listed([1])
    found["r10_criteria_gap_receipts"] = [json.loads(path.read_text(encoding="utf-8"))
                                          for path in (made["folder"] / "bind" / criteria_id).glob(f"{one}*.json")]
    found["r10_criteria_one"] = r8_unblock(module, made, [criteria_id], [r8_gate(made, "one", [(criteria_id, one, "pass")])],
                                           [complete_for(one, "complete-one")])
    two = listed([1, 2])
    found["r10_criteria_both"] = r8_unblock(module, made, [criteria_id], [r8_gate(made, "both", [(criteria_id, two, "pass")])],
                                            [complete_for(two, "complete-both")])


def r10b_rewritten(module: ModuleType, made: dict[str, Any], worknode_id: str, criteria: list[str],
                   positions: list[int] | None) -> str:
    path = made["paths"][worknode_id]
    document = json.loads(path.read_text(encoding="utf-8"))
    for entry in document.get("deferred") or []:
        entry["criteria"] = list(criteria)
    for item in document["acceptance_items"]:
        if item.get("deferral_item_id"):
            if positions is None:
                item.pop("deferral_criteria", None)
            else:
                item["deferral_criteria"] = positions
    index = module.PlanIndex(made["root"], None)
    document["request"]["acceptance_criteria"] = module.render_criteria(document)
    document["request"]["test_binding"] = module.render_test_binding(document, index)
    r10_write_doc(path, document)
    return module.content_sha256(document)


def r10b_evidence(module: ModuleType, made: dict[str, Any], name: str, unit_id: str, sha: str, criteria: list[str]) -> Path:
    path = made["folder"] / "evidence" / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"kind": "completeness", "plan_unit_id": unit_id, "criteria_sha256": module.criteria_sha256(criteria),
                                "content_sha256": sha, "verdict": "pass", "run_id": name}), encoding="utf-8")
    return path


def r10b_unblock_section(module: ModuleType, root: Path, found: dict[str, Any]) -> None:
    schema = root / "worknode.schema.json"
    chain, (chain_id,), chain_shas, chain_gate = r9_prepared(module, root, "r10b-chain", {"ZE-004": False, "ZE-005": False},
                                                             [["ZE-004", "ZE-005"]], 6, False)
    found["r10b_chain_id"] = chain_id
    found["r10b_none"] = r8_unblock(module, chain, [chain_id], [chain_gate], [])
    sweep = r8_evidence(module, chain, "complete-sweep", "completeness", "ZE-004", chain_shas[chain_id])
    found["r10b_one"] = r8_unblock(module, chain, [chain_id], [chain_gate], [sweep])

    pair, pair_ids, pair_shas, pair_gate = r9_prepared(module, root, "r10b-pair", {"ZE-004": False, "ZE-005": False},
                                                       [["ZE-004"], ["ZE-005"]], 4, False)
    holder = {unit_id: worknode_id for worknode_id, path in pair["paths"].items()
              for unit_id in json.loads(path.read_text(encoding="utf-8"))["request"]["source_plan_unit_ids"]}
    found["r10b_pair_holder"] = holder
    found["r10b_pair"] = r8_unblock(module, pair, pair_ids, [pair_gate], [
        r8_evidence(module, pair, "complete-sweep", "completeness", "ZE-004", pair_shas[holder["ZE-004"]])])

    both = [R8_CRITERIA["ZE-005"], R10_SECOND_CRITERION]
    differ = r8_unblock_set(module, root, "r10b-differ", {"ZE-005": False}, [["ZE-005"]], 2)
    members = sorted(differ["paths"])
    found["r10b_differ_members"] = members
    r10b_rewritten(module, differ, members[1], both, [1, 2])
    criteria_of = {members[0]: [R8_CRITERIA["ZE-005"]], members[1]: both}
    shas = {member: r8_content(module, differ["paths"][member]) for member in members}
    r8_bound(module, differ, members)
    differ_gate = r8_gate(differ, "pass", [(member, shas[member], "pass") for member in members])
    differ_evidence = [r10b_evidence(module, differ, f"complete-{member}", "ZE-005", shas[member], criteria_of[member])
                       for member in members]
    found["r10b_differ"] = r8_unblock(module, differ, members, [differ_gate], differ_evidence)
    differ_index = module.PlanIndex(differ["root"], None)
    found["r10b_differ_check"] = module.check_worknodes(differ_index, [differ["paths"][members[0]]], schema, True, 0, [],
                                                        graph=module.WorkGraph([differ["receipt"]]))
    found["r10b_differ_alone"] = module.check_worknodes(differ_index, [differ["paths"][members[0]]], schema, True, 0, [])

    two = r8_unblock_set(module, root, "r10b-two", {"ZE-005": False}, [["ZE-005"]], 2)
    pair_members = sorted(two["paths"])
    found["r10b_two_members"] = pair_members

    def named_round(name: str, positions: dict[str, list[int]]) -> dict[str, Any]:
        contents = {member: r10b_rewritten(module, two, member, both, positions[member]) for member in pair_members}
        bound = r8_bound(module, two, pair_members)
        gate_path = r8_gate(two, name, [(member, contents[member], "pass") for member in pair_members])
        evidence = [r10b_evidence(module, two, f"{name}-{member}", "ZE-005", contents[member], both)
                    for member in pair_members]
        receipts = {member: [json.loads(path.read_text(encoding="utf-8"))
                             for path in (two["folder"] / "bind" / member).glob(f"{contents[member]}*.json")]
                    for member in pair_members}
        return {"bound": bound, "receipts": receipts, "unblock": r8_unblock(module, two, pair_members, [gate_path], evidence)}

    found["r10b_two_unnamed"] = named_round("unnamed", {member: [1] for member in pair_members})
    found["r10b_two_named"] = named_round("named", {pair_members[0]: [1], pair_members[1]: [2]})


def own_catalogue(path: Path, manifest: dict[str, Any]) -> None:
    fields = ("look", "size", "png", "png_sha256", "anchors", "anchors_sha256")
    path.write_text(json.dumps({"screens": [{"screen_id": manifest["screen_id"], "shots": [
        {field: shot[field] for field in fields} for shot in manifest["shots"]]}]}), encoding="utf-8")


def pinned_shots(folder: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    pinned = copy.deepcopy(manifest)
    for shot in pinned["shots"]:
        for field in ("png", "anchors", "test_data"):
            target = folder / shot[field]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"{shot[field]}\n", encoding="utf-8")
            shot[f"{field}_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    return pinned


BUILD_PHASES = ["discovery", "source_control", "environment", "contracts_storage", "core_runtime",
                "providers_models_permissions", "gui_shell", "features", "integrations", "automated_tests", "promotion",
                "auditor_certification"]
R7_VERSION = "0.10.0"
ROUND8 = "0.11.0"
ROUND9 = "0.12.0"
ROUND10 = "0.13.0"
R7_ITEM_CHECK = "zeta_store_keeps_records"
R7_RETIRED_LABEL = "Historical (replaced by the purge log)"
R7_UNNAMED_OLD = "WN-P-005: never-drop trace: acceptance unit ZE-005-A003 is left over without naming a later WorkNode id"
R7_UNNAMED_STEP = (f"{R7_UNNAMED_OLD}; the managing step names the later WorkNode before the gate, and --for-gate and "
                   "--for-dispatch refuse it unnamed")
R7_JOURNEY_CHECK = "zeta_journey_store_read"
R7_JOURNEY_SHOT = "target/zeta/journey.png"
R7_JOURNEY_COMMAND = "cargo test -p zeta --test zeta journey -- --exact"
ZETA_BINDINGS = "Plans/projects_refresh_command_bindings.json"
ZETA_MATRIX = "Plans/Wiring_Matrix.production.json"
ZETA_MATRIX_ENTRIES = {"status.purge": {"ui_element_id": "status.purge", "ui_command_id": "cmd.zeta.purge",
                                        "handler_location": "crates/zeta/src/sweep.rs"}}
ZETA_LOCAL_ACTIONS = [{"action_id": "act.open_details", "gui_consumer": "status.open", "handler": "crates/zeta/src/status.rs"},
                      {"action_id": "act.close_details", "gui_consumer": "status.close"}]
R7_CONTRACT = f"{ZETA_BINDINGS}#local_actions/act.open_details"
R7_WIRING_GOOD = [{"ui_element_id": "status.open", "ui_command_id": "act.open_details",
                   "handler_location": "crates/zeta/src/status.rs", "kind": "local_action",
                   "contract_ref": R7_CONTRACT, "side": "all"},
                  {"ui_element_id": "status.purge", "ui_command_id": "cmd.zeta.purge",
                   "handler_location": "crates/zeta/src/sweep.rs", "sides": ["element"],
                   "other_side_worknodes": ["WN-P-004"]}]
R7_WIRING_BAD = [{"ui_element_id": "status.open", "ui_command_id": "cmd.zeta.open", "handler_location": "crates/zeta/src/status.rs",
                  "kind": "local_action", "side": "all"},
                 {"ui_element_id": "status.purge", "ui_command_id": "cmd.zeta.purge",
                  "handler_location": "crates/zeta/src/sweep.rs", "side": "element", "sides": ["element"],
                  "other_side_worknodes": ["WN-P-004"]}]
R7_MANIFEST = {"screen_id": "scr-zeta-status", "shots": [
    {"look": "basic-dark", "size": "1280x720", "png": "shots/scr-zeta-status__basic-dark__1280x720.png",
     "png_sha256": "ab" * 32, "anchors": "anchors/scr-zeta-status__basic-dark__1280x720.json", "anchors_sha256": "cd" * 32,
     "test_data": "data/scr-zeta-status.json", "test_data_sha256": "34" * 32},
    {"look": "basic-dark", "size": "1920x1080", "png": "shots/scr-zeta-status__basic-dark__1920x1080.png",
     "png_sha256": "ef" * 32, "anchors": "anchors/scr-zeta-status__basic-dark__1920x1080.json",
     "anchors_sha256": "12" * 32, "test_data": "data/scr-zeta-status.json", "test_data_sha256": "34" * 32}]}
R7_DESIGN_BRIEF = "The status panel lists stored records newest first; the purge button sits at the panel's foot.\n"
R7_DESIGN_NOTE = ("WN-P-003: creative is gui without design_source; recompile --screen-catalogue writes it when the catalogue "
                  "maps context.screen at its window size and look, and the hand-off runs refuse a gui WorkNode without it")
R7_DESIGN_REFUSED = ("WN-P-003: creative is gui without design_source; the hand-off runs refuse it: recompile "
                     "--screen-catalogue writes design_source when the catalogue maps context.screen at its window size and "
                     "look, and otherwise the WorkNode is creative")
R7_BINDING_EMPTY = ("WN-P-001: saved request test_binding has no generated_test_ids while the WorkNode has checks; recompile "
                    "renders the test binding from the checks, and this check validates the request with it rendered")
R7_BINDING_EMPTY_HANDED = ("WN-P-001: saved request test_binding has no generated_test_ids while the WorkNode has checks; "
                           "the hand-off runs refuse it, and recompile renders the test binding from the checks")
R7_BINDING_MISSING = ("WN-P-001: saved request test_binding is missing; the hand-off runs refuse a WorkNode without it, and "
                      "recompile renders it from the checks")
R7_BINDING_DIFFER = ("WN-P-001: saved request test_binding differs from the test binding as this compiler renders it from "
                     "the checks (expected_artifacts); the managing step's recompile renders it again")
R7_JOURNEY_UNKNOWN = ("WN-P-001: journey J-zeta lists WN-P-404, in neither the checked set (with --worknodes) nor the "
                      "WorkGraph")
R7_JOURNEY_UNTRACED = ("WN-P-001: journey J-zeta names neither source_acceptance_unit_ids nor plan_unit_ids, so it traces to "
                       "no plan text")
R7_WIRING_PROBLEMS = [
    "WN-P-003: wiring row 1 (status.open) is a local_action with no contract_ref naming the file and key that define the "
    "typed action",
    "WN-P-003: wiring row 1 (status.open) is a local_action whose ui_command_id cmd.zeta.open is a cmd. domain command; a "
    "typed local action never names a domain command",
    "WN-P-003: wiring row 2 (status.purge) holds both side and sides; a row holds one of them"]
R7_EVIDENCE = ("WN-P-004: deferred unit ZE-004's dac-ZE-004 is gone from blocker_refs, but its deferred entry lacks the "
               "evidence unblock needs: test_binding_receipt_ref")
R7_ROUTE = ("WN-P-001: request.capability_lane is gui_frontend_worker, the screen route, which needs creative gui or "
            "creative, not none")
R7_STATUS = ("WN-P-001: status is ready, a coordinator state, but the last state_history entry's state is started; after "
             "hand-off status is the coordinator's latest state, the same as that entry's")
R7_BROKEN_ITEM = ("WN-P-001-I01 check zeta_store_keeps_records names no broken_copy: the plausible wrong build it must fail, "
                  "in words")
R7_BROKEN_JOURNEY = ("J-zeta check zeta_journey_store_read names no broken_copy: the plausible wrong build it must fail, in "
                     "words")
R7_DIGEST_TROUBLE = {"file": "T3ISO exists but is not a folder", "dot_folder_link": ".git/HEAD is a symbolic link",
                     "dot_name_link": ".link is a symbolic link",
                     "dot_file_unreadable": ".secret cannot be read (PermissionError)",
                     "dot_folder_unreadable": ".cache cannot be read (PermissionError)"}
CLOCK_DECLARED = ("use std::time::Instant;\n\n#[test]\nfn zeta_store_other() {\n    let started = Instant::now();\n"
                  "    assert!(started.elapsed().as_secs() < 1);\n}\n")
CLOCK_DECLARED_HIT = ["crates/zeta/src/store_clock.rs:5: Instant::now outside a speed check's test"]


R8_REUSED_FILE = "crates/zeta/tests/store.rs"
R8_REUSED = f"{R8_REUSED_FILE}::store::keeps_records"
R8_REUSED_TEXT = "mod store {\n    #[test]\n    #[ignore = \"slow\"]\n    fn keeps_records() {\n        assert!(true);\n    }\n}\n"
R8_REUSED_COMMAND = "cargo test -p zeta --test store store::keeps_records -- --exact"
R8_CRITERIA = {"ZE-004": "Expired records are removed by the sweep.", "ZE-005": "A purge leaves no expired record behind."}
R8_TABLE = {
    "journeyed": (["cli_run", "slint_headless_screenshot"], ["cap:rust_toolchain", "cap:headless_display"],
                  (False, False, True)),
    "screen": (["cli_run", "slint_headless_screenshot"], ["cap:rust_toolchain", "cap:headless_display"], (False, False, True)),
    "visual_level": (["cargo_test"], ["cap:rust_toolchain"], (False, False, True)),
    "browser": (["browser_session"], ["cap:browser"], (True, False, False)),
    "emulator": (["emulator_session"], ["cap:emulator"], (False, True, False)),
    "database": (["cargo_test"], ["cap:rust_toolchain"], (False, False, False))}
R8_NULL_HANDLER = ("WN-P-003: wiring row 1 (status.close) is a local_action with handler_location null that still names a "
                   "handler side")
R8_SHARE_MISSING = ("WN-P-005: leftover entry for ZE-005-A003 has no share_ids; from 0.11.0 each entry names one share per "
                    "acceptance id, <id>#<n>, in order")
R8_SHARE_WHAT = "WN-P-005: leftover entry for ZE-005-A003 has no what saying what the parts it leaves over are"
R8_SHARE_ORDER = ("WN-P-006: leftover entry for ZE-005-A001, ZE-005-A002 has share_ids ['ZE-005-A002#1', 'ZE-005-A001#1'], "
                  "which are not one <id>#<n> per acceptance id, in order")
R8_SHARE_FOREIGN = ("WN-P-006: WN-P-006-I01 lists share ZE-004-A001#1, which is not <id>#<n> for one of its "
                    "source_acceptance_unit_ids (ZE-005-A003)")
R8_CHAIN_UNLISTED = ("WN-P-005, WN-P-006: share ZE-005-A003#1 goes WN-P-005 -> WN-P-006, and WN-P-006 lists it in no item's or "
                     "journey's share_ids and forwards it in no entry of its own")
R8_CHAIN_UNSENT = ("WN-P-006: WN-P-006 lists share ZE-005-A003#2 in share_ids, but no leftover entry in the set or the "
                   "WorkGraph sends that share to it")
R8_CHAIN_TWICE = ("WN-P-005: share ZE-005-A003#1 is left over by more than one entry in WN-P-005; a share has one entry in "
                  "each WorkNode of its chain")
R8_FOLLOW_ABSENT = ("WN-P-005: leftover ZE-005-A003#1 goes WN-P-005 -> WN-P-006, and WN-P-006 is in neither the checked set "
                    "nor the WorkGraph")
R8_FOLLOW_UNHELD = ("WN-P-005: leftover ZE-005-A003#1 goes WN-P-005 -> WN-P-001, and WN-P-001 lists it in no item's or "
                    "journey's share_ids and forwards it in no leftover entry of its own")
R8_NULL_CARRIER = ("WN-P-005: never-drop trace: the leftover entry for ZE-005-A003#1 names no later WorkNode yet (worknode_id "
                   "and wake null)")
R8_ENTRYLESS = ("WN-P-005: never-drop trace: acceptance unit ZE-005-A003 is in left_acceptance_unit_ids with no leftovers "
                "entry")
R8_PHASE = ("WN-P-001: journey J-zeta's owner is in build_phase core_runtime, earlier than WN-P-003's promotion; no journey "
            "orders its owner after a WorkNode of a later phase")
R8_COMPLETION_CYCLE = "WN-P-001 completes after WN-P-003 (required_before_completion)"
R8_RESOLVE_MISSING = (f"WN-P-003: wiring row 1 (status.close): contract_ref {ZETA_BINDINGS}#local_actions/act.missing: "
                      f"{ZETA_BINDINGS}'s local_actions holds no entry with action_id act.missing; a row whose action "
                      "the plan at the WorkNode's head no longer holds resolves against the action's complete retired "
                      "entry when the plan keeps one, and otherwise names prior_plan_head, a plans commit at which its "
                      "contract_ref (or production-matrix key) still resolves; a tombstone or retired list that holds "
                      "only the action's id needs prior_plan_head too")
R8_RESOLVE_CONSUMER = ("WN-P-003: wiring row 1 (status.other): ui_element_id status.other is not the typed action's "
                       f"gui_consumer 'status.close' in {ZETA_BINDINGS}#local_actions/act.close_details")
R8_RESOLVE_FORM = f"WN-P-003: wiring row 1 (status.close): contract_ref {ZETA_BINDINGS}#act is not <file>#<list>/<action_id>"
R8_UI = ("WN-P-003: is UI-scoped (kind screen, creative gui, request.capability_lane gui_frontend_worker) with no wiring field; an empty list says its build adds no interactive element, "
         "which the tier check at landing confirms")
R8_ROUTE = ("WN-P-003: drafting run r8-draft of a gui WorkNode names model gpt-5.5-codex, which is neither Opus, Fable nor "
            "gemini-4-neon-xhigh with a design brief")
R8_ROUTE_BARE = "WN-P-003: drafting run r8-draft of a gui WorkNode names model gemini-4-neon-xhigh, with no design_brief"
R8_RELATIVE = ("WN-P-001: WN-P-001-I01 speed check zeta_store_open_speed is relative with value 10; a relative check has "
               "bound at_most, unit % and value 5, the floor of its regression limit")
R8_STATE_DRAFT = ("WN-P-001: status is draft, but the last state_history entry's state is ready, which the hand-off or the "
                  "coordinator exported; status equals it")
R8_STATE_INTAKE = ("WN-P-001: status is checked, but the last state_history entry's state is intake_pending, which the "
                   "hand-off or the coordinator exported; status equals it")
R8_ID_UPPER = "WN-P-001: WN-P-001-I01 check_id Zeta_store is not a Rust test function name (^[a-z][a-z0-9_]*$)"
R8_ID_KEYWORD = "WN-P-001: WN-P-001-I01 check_id fn is a Rust keyword, which no test function may be named"
R8_ID_RESERVED = "WN-P-001: WN-P-001-I01 check_id yield is a Rust keyword, which no test function may be named"
R8_STAYS = ("WN-P-001: WN-P-001-I01 check filled_for_the_never_drop_self_test is a stays check whose fails_on_base_because "
            "does not start with \"passes on base:\" and the existing behavior it pins")
R8_CHANGES = ("WN-P-001: WN-P-001-I01 check filled_for_the_never_drop_self_test is a changes check whose "
              "fails_on_base_because starts with \"passes on base:\"; a changes check names the assertion that fails on the "
              "base")
R8_MANIFEST_MISSING = "design_source has no manifest, and the catalogue has manifests/scr-zeta-status.json"
R8_LISTED = {"bind-receipt": "any", "bind": ROUND8, "share-form": ROUND8, "share-chain": ROUND8, "journey-phase": ROUND8,
             "wiring-resolve": ROUND8, "ui-wiring": ROUND8, "draft-route": ROUND8, "speed-relative": ROUND8,
             "check-id-rust": ROUND8, "base-wording": ROUND8, "piece-shares": ROUND8, "recompile-journeys": ROUND8,
             "recompile-screen-look": ROUND8, "wiring-form": R7_VERSION, "status-state": R7_VERSION,
             "design-manifest": "any", "deferred-evidence": "any"}


def r7_binding_render(found: dict[str, Any]) -> list[str]:
    entry = found["r7_binding_render"]
    worknode, binding, skeleton = entry["worknode"], entry["binding"], entry["skeleton"]
    checks = [item["check"] for item in worknode["acceptance_items"]] + [journey["check"] for journey in worknode["journeys"]]
    wanted = dict(skeleton, generated_test_ids=[check["check_id"] for check in checks],
                  completion_commands=list(dict.fromkeys(check["completion_command"] for check in checks)),
                  expected_artifacts=[R7_JOURNEY_SHOT], visual_evidence_required=True,
                  required_harnesses=["cli_run", "slint_headless_screenshot"],
                  required_capability_refs=["cap:rust_toolchain", "cap:headless_display"], reused_test_ids=[])
    problems = [] if binding == wanted else [f"the rendered binding is {binding!r}, expected {wanted!r}"]
    if wanted["generated_test_ids"][-1] != R7_JOURNEY_CHECK or wanted["completion_commands"] != [R7_JOURNEY_COMMAND]:
        problems.append(f"the fixture does not exercise ordering and first appearance: {wanted!r}")
    return problems


def r7_rc_binding(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_binding"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    after = result["after"]["WN-P-001"]
    saved_binding = after["request"]["test_binding"]
    problems = []
    if saved_binding["generated_test_ids"] != [R7_ITEM_CHECK, R7_JOURNEY_CHECK] or not saved_binding["visual_evidence_required"]:
        problems.append(f"recompile saved {saved_binding!r}")
    entry = next(iter((result["receipt"] or {}).get("files") or []), {})
    if entry.get("test_binding") != saved_binding:
        problems.append(f"the receipt lists {entry.get('test_binding')!r}, not the saved binding")
    if "test binding rendered again" not in entry.get("changes", []):
        problems.append(f"the receipt's changes are {entry.get('changes')!r}")
    return problems


def r7_rc_journey_cycle(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_journey_cycle"]
    named = [line for line in result["lines"] if "the ordering cycles through journey edges" in line
             and "WN-P-001 owns journey J-zeta listing WN-P-002" in line]
    if result["code"] != 2 or not result["unchanged"] or not named:
        return [f"recompile exits {result['code']!r}, unchanged {result['unchanged']!r}: {result['lines']!r}"]
    return []


def r7_rc_journey_order(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_journey_order"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    listed = result["after"]["WN-P-003"]["request"]["ordering"]["depends_on"]
    owner = result["after"]["WN-P-001"]["request"]["ordering"]
    added = (result["receipt"] or {}).get("edges_added")
    if "WN-P-001" in listed or added != [{"worknode_id": "WN-P-001", "depends_on": "WN-P-003", "paths": [SHARED_WRITE]}]:
        return [f"recompile ordered the listed WorkNode after its journey's owner: depends_on {listed!r}, added {added!r}"]
    if owner.get("required_before_completion") != ["WN-P-003"]:
        return [f"the owner's required_before_completion is {owner.get('required_before_completion')!r}"]
    return []


def by_unit(*pairs: tuple[str, list[str]]) -> list[dict[str, Any]]:
    return [{"key": key, "unit_ids": unit_ids} for key, unit_ids in pairs]


def r7_prefill_skeleton(found: dict[str, Any]) -> list[str]:
    made = found["r7_prefill_skeleton"]
    agent, storage = found["t3_keys"]["agent"], found["t3_keys"]["storage"]
    wanted = {"WN-P-001": [agent], "WN-P-002": [agent, storage]}
    problems = [f"{worknode_id}: t3_refs {made[worknode_id]['refs']!r}, t3_refs_prefill {made[worknode_id]['prefill']!r}, "
                f"expected {keys!r} and those keys by unit" for worknode_id, keys in wanted.items()
                if made[worknode_id]["refs"] != keys or made[worknode_id]["prefill"] != by_unit(
                    *[(key, [worknode_id.replace("WN-P-", "ZE-")]) for key in keys])]
    result = found["r7_rc_prefill_skeleton"]
    if result["code"] != 0 or result["after"]["WN-P-001"].get("t3_refs_prefill") != by_unit((agent, ["ZE-001"])) \
            or result["after"]["WN-P-001"].get("t3_refs") != [agent]:
        problems.append(f"recompile of the skeleton's WN-P-001 gives {result['lines']!r}")
    return problems


def r7_prefill_dropped(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_prefill_dropped"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    agent = found["t3_keys"]["agent"]
    after = result["after"]["WN-P-001"]
    problems = []
    if after.get("t3_refs") != [agent] or after.get("t3_refs_prefill") != by_unit((agent, ["ZE-001"])):
        problems.append(f"t3_refs {after.get('t3_refs')!r}, t3_refs_prefill {after.get('t3_refs_prefill')!r}")
    gaps = {key: value for key, value in t3_gaps(after).items() if "-t3-dropped-" in key}
    finding = gaps.get("F-WN-P-001-t3-dropped-storage") or {}
    if sorted(gaps) != ["F-WN-P-001-t3-dropped-storage"] or (finding.get("kind"), finding.get("disposition")) != (
            "unsettled_detail", "open_gap") or "gap key ZE-001|unsettled_detail|t3 pre-fill key storage dropped" not in \
            finding.get("text", ""):
        problems.append(f"the dropped key's gaps are {gaps!r}")
    problems += gap_key_problems(gaps)
    again = found["r7_rc_prefill_again"]
    held = [key for key in t3_gaps(again["after"]["WN-P-001"]) if "-t3-dropped-" in key]
    if again["code"] != 0 or held != ["F-WN-P-001-t3-dropped-storage"]:
        problems.append(f"a second recompile holds {held!r}: {again['lines']!r}")
    return problems


def r7_prefill_kept(found: dict[str, Any], name: str) -> list[str]:
    result = found[name]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    agent, storage = found["t3_keys"]["agent"], found["t3_keys"]["storage"]
    after = result["after"]["WN-P-001"]
    problems = []
    if after.get("t3_refs") != [agent, storage] or after.get("t3_refs_prefill") != by_unit((agent, ["ZE-001"])):
        problems.append(f"t3_refs {after.get('t3_refs')!r}, t3_refs_prefill {after.get('t3_refs_prefill')!r}")
    dropped = [key for key in t3_gaps(after) if "-t3-dropped-" in key]
    if dropped:
        problems.append(f"a drafter's key was counted as dropped: {dropped!r}")
    return problems


def r7_jsonl(found: dict[str, Any]) -> list[str]:
    entry = found["r7_jsonl"]
    problems = []
    if entry["separator"] != {"records": {"MD-ZE-001": "Arrival order. Then by key."}, "problems": []}:
        problems.append(f"a decision with a raw U+2028 loads as {entry['separator']!r}")
    if not any(" Swept records leave no trace." in str(text) for text in entry["index"]):
        problems.append(f"the plan index's criterion with a raw U+2028 loads as {entry['index']!r}")
    return problems


def r7_jsonl_carriage(found: dict[str, Any]) -> list[str]:
    entry = found["r7_jsonl"]["carriage"]
    if entry["records"] or not any("line 1 is not JSON" in problem for problem in entry["problems"]):
        return [f"two records joined by a carriage return load as {entry!r}"]
    return []


def r7_brief(found: dict[str, Any]) -> list[str]:
    text = found["r7_brief"]
    shots = found["r7_manifest"]["shots"]
    wanted = ["### J-zeta (WorkNodes WN-P-002)", f"`{R7_JOURNEY_CHECK}`",
              "- `status.open` -> `act.open_details` -> `crates/zeta/src/status.rs` (local_action, contract "
              f"{R7_CONTRACT}); this WorkNode builds: all; the other sides come from: this WorkNode alone",
              "this WorkNode builds: element; the other sides come from: WN-P-004",
              "- Manifest: manifests/scr-zeta-status.json",
              f"  - shot basic-dark 1280x720: shots/scr-zeta-status__basic-dark__1280x720.png (sha256 "
              f"{shots[0]['png_sha256'][:12]}); anchors anchors/scr-zeta-status__basic-dark__1280x720.json (sha256 "
              f"{shots[0]['anchors_sha256'][:12]}); test data data/scr-zeta-status.json (sha256 "
              f"{shots[0]['test_data_sha256'][:12]})",
              "  - shot basic-dark 1920x1080: shots/scr-zeta-status__basic-dark__1920x1080.png",
              "## Design brief (by claude-opus-5-5, run run-r7)", "- Path: design/WN-P-003.brief.md", R7_DESIGN_BRIEF.strip(),
              "- Look: basic-dark"]
    return [f"the brief lacks {line!r}" for line in wanted if line not in text]


def r7_brief_drifted(found: dict[str, Any]) -> list[str]:
    text = found["r7_brief_drifted"]
    problems = [f"the drifted brief lacks {line!r}" for line in (
        "no longer matches its sha256; stop and report.",) if text.count(line) != 2]
    if R7_DESIGN_BRIEF.strip() in text or "  - shot basic-dark" in text:
        problems.append("the drifted brief still quotes the design brief or the manifest's shots")
    return problems


def r7_brief_cli(found: dict[str, Any]) -> list[str]:
    entry = found["r7_brief_cli"]
    code, lines = entry["run"]
    receipt, text = entry["receipt"], entry["text"]
    if code != 0 or receipt is None or text is None:
        return [f"brief --out exits {code!r}: {lines!r}"]
    problems = []
    body = text.removesuffix("\n")
    wanted = {"words": len(body.split()), "bytes": len(text.encode("utf-8"))}
    if {key: receipt["brief"].get(key) for key in wanted} != wanted:
        problems.append(f"the receipt's brief is {receipt['brief']!r}, expected {wanted!r}")
    if receipt["context"].get("bytes") != entry["context_bytes"] or receipt.get("content_sha256") != entry["content_sha256"] \
            or receipt.get("compiler_version") != found["compiler_version"]:
        problems.append(f"the receipt is {receipt!r}")
    if "## Design brief (by claude-opus-5-5, run run-r7)" not in text:
        problems.append("the written brief lacks the design brief")
    return problems


def r7_catalogue(found: dict[str, Any]) -> list[str]:
    matches = found["r7_catalogue"]["matches"]
    problems = []
    if (matches["look"] or {}).get("catalogue_screen") != "scr-zeta-status" or \
            (matches["token_theme"] or {}).get("path") != ZETA_SHOT["path"]:
        problems.append(f"a screen with look basic-dark gives {matches['look']!r}, and with a token theme "
                        f"{matches['token_theme']!r}")
    problems += [f"{name} matches {matches[name]!r}" for name in ("no_look", "theme_only", "other_look") if matches[name]]
    return problems


def r7_rc_design(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_design"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    source = result["after"]["WN-P-003"].get("design_source") or {}
    shot = found["r7_manifest"]["shots"][0]
    wanted = {"catalogue_screen": "scr-zeta-status", "path": shot["png"], "sha256": shot["png_sha256"],
              "manifest": {"path": "manifests/scr-zeta-status.json", "sha256": found["r7_catalogue"]["manifest_sha"]}}
    problems = [] if source == wanted else [f"recompile wrote design_source {source!r}, expected {wanted!r}"]
    if not (result["receipt"] or {}).get("screen_catalogue"):
        problems.append(f"the receipt has no screen_catalogue: {result['receipt']!r}")
    plain = found["r7_rc_design_plain"]
    if plain["code"] != 0 or "manifest" in (plain["after"]["WN-P-003"].get("design_source") or {"manifest": None}):
        problems.append(f"without a manifest file recompile wrote {plain['after']['WN-P-003'].get('design_source')!r}")
    return problems


def r7_digest(found: dict[str, Any], names: tuple[str, ...]) -> list[str]:
    digests = found["r7_digest"]
    problems = []
    for name in names:
        if name.endswith("_unreadable") and digests["readable_as_locked"]:
            continue
        entry = digests[name]
        if entry["trouble"] != R7_DIGEST_TROUBLE[name] or entry["digest"] is not None:
            problems.append(f"{name}: digest {entry['digest']!r}, trouble {entry['trouble']!r}, expected "
                            f"{R7_DIGEST_TROUBLE[name]!r}")
    return problems


def r7_digest_worked(found: dict[str, Any]) -> list[str]:
    digests = found["r7_digest"]
    problems = []
    if (digests["worked"]["digest"], digests["worked"]["trouble"]) != (FABLE_DIGEST, None):
        problems.append(f"the worked folder with a .DS_Store gives {digests['worked']!r}")
    if (digests["empty"]["digest"], digests["empty"]["trouble"], digests["empty"]["key"]) != (None, None, "t3:T3ISO"):
        problems.append(f"an empty folder gives {digests['empty']!r}")
    return problems


def r7_clock(found: dict[str, Any]) -> list[str]:
    problems = []
    for name, wanted in (("declared", (2, CLOCK_DECLARED_HIT)), ("registered", (2, CLOCK_DECLARED_HIT)),
                         ("undeclared", (0, []))):
        code, lines = found["clock"][name]
        if (code, [line for line in lines if line.startswith("crates/")]) != wanted:
            problems.append(f"clock scan {name}: exit {code} with {lines!r}, expected {wanted!r}")
    return problems


ROUND7_CASES = [
    {"id": "binding-renders-ids-commands-artifacts-and-visual-from-the-checks",
     "source": "round 7, item 1 (R1), with round 8 item 1's harness table: generated_test_ids are the items' and owned "
               "journeys' check ids in order, completion commands first appearance kept, artifacts not none, visual from a "
               "visual or screenshot check, harnesses and capability refs from the oracles",
     "compiled": r7_binding_render},
    {"id": "binding-empty-is-a-note-naming-recompile",
     "source": "round 7, item 1: an empty generated_test_ids while the WorkNode has checks prints one note on an ordinary run",
     "notes_have": [("r7_binding_empty", R7_BINDING_EMPTY)], "problems_lack": [("r7_binding_empty", "test_binding")]},
    {"id": "binding-empty-or-missing-is-refused-on-the-hand-off-runs",
     "source": "round 7, item 1: the hand-off runs refuse an empty or missing saved test binding",
     "problems_have": [("r7_binding_empty_gate", R7_BINDING_EMPTY_HANDED),
                       ("r7_binding_missing_dispatch", R7_BINDING_MISSING)]},
    {"id": "binding-that-differs-is-a-problem-on-every-run",
     "source": "round 7, item 1: a saved test binding that differs from a fresh render is a problem on every run, whatever "
               "version compiled the WorkNode",
     "problems_have": [("r7_binding_differ", R7_BINDING_DIFFER), ("r7_binding_differ_old", R7_BINDING_DIFFER)]},
    {"id": "binding-rendered-passes",
     "source": "round 7, item 1: a saved test binding equal to the render prints nothing",
     "problems_lack_notes": [("r7_binding_rendered", "test_binding")]},
    {"id": "recompile-renders-the-binding-and-lists-it-in-the-receipt",
     "source": "round 7, item 1: recompile writes the rendered test binding and its receipt lists it",
     "compiled": r7_rc_binding},
    {"id": "journey-targets-in-the-set-or-the-workgraph-pass",
     "source": "round 7, item 2 (R4): a journey listing a WorkNode in the set that it already comes after, or one in the "
               "WorkGraph, passes",
     "problems_lack": [("r7_journey_known", "journey J-zeta"), ("r7_journey_graph", "journey J-zeta"),
                       ("r7_journey_known", "cycles through journey edges")]},
    {"id": "journey-target-outside-the-set-and-graph-or-untraced-is-refused",
     "source": "round 7, item 2: a journey listing an unknown WorkNode, or with no trace source, is refused from 0.10.0",
     "problems_have": [("r7_journey_unknown", R7_JOURNEY_UNKNOWN), ("r7_journey_untraced", R7_JOURNEY_UNTRACED)]},
    {"id": "journey-targets-bind-on-hand-off-whatever-the-version",
     "source": "round 7, item 2: before 0.10.0 an unknown journey target is a note on a plain run and refused on the gate",
     "notes_have": [("r7_journey_old", R7_JOURNEY_UNKNOWN)], "problems_lack": [("r7_journey_old", "journey J-zeta")],
     "problems_have": [("r7_journey_old_gate", R7_JOURNEY_UNKNOWN)]},
    {"id": "journey-edge-cycle-is-refused-and-named",
     "source": "round 7, item 2: an owner listing a WorkNode that depends on it cycles; check refuses it and names the "
               "journey edge, whether the dependency is the compile's or the drafter's",
     "problems_hold": [("r7_journey_cycle", "WN-P-001 owns journey J-zeta listing WN-P-002")]},
    {"id": "recompile-refuses-a-journey-cycle-and-names-it",
     "source": "round 7, item 2: recompile refuses an ordering that cycles through a journey edge and names it",
     "compiled": r7_rc_journey_cycle},
    {"id": "recompile-orders-a-journey-owner-after-the-worknodes-it-lists",
     "source": "round 7, item 2, as round 8 item 4 (R29) changes it: a journey edge is a completion edge, so two WorkNodes "
               "sharing a write set get a start edge ordering the owner after the listed WorkNode, never the listed after "
               "the owner, and the owner's required_before_completion holds the listed WorkNode",
     "compiled": r7_rc_journey_order},
    {"id": "wiring-local-action-with-a-contract-passes",
     "source": "round 7, item 3 (R5): a local_action row with contract_ref and a typed id, and a domain row with sides, pass",
     "problems_lack": [("r7_wiring_pass", "wiring row")]},
    {"id": "wiring-local-action-without-contract-or-with-cmd-or-both-sides-is-refused",
     "source": "round 7, item 3: a local_action row without contract_ref or naming cmd., and a row with side and sides, are "
               "refused from 0.10.0; before it they are notes",
     "problems_have": [("r7_wiring_refused", text) for text in R7_WIRING_PROBLEMS],
     "notes_have": [("r7_wiring_old", text) for text in R7_WIRING_PROBLEMS],
     "problems_lack": [("r7_wiring_old", "wiring row")]},
    {"id": "deferred-evidence-missing-is-refused-on-dispatch-whatever-the-version",
     "source": "round 7, item 4: a dac- id gone without test_binding_receipt_ref is refused on --for-dispatch, also at 0.3.0",
     "problems_have": [("r7_evidence_missing", R7_EVIDENCE), ("r7_evidence_old", R7_EVIDENCE)]},
    {"id": "screen-route-needs-gui-or-creative",
     "source": "round 7, item 5 (R10): request.capability_lane gui_frontend_worker with creative none is refused from 0.10.0; "
               "with creative it passes; before 0.10.0 it is a note",
     "problems_have": [("r7_route_refused", R7_ROUTE)], "problems_lack": [("r7_route_pass", "the screen route"),
                                                                          ("r7_route_old", "the screen route")],
     "notes_have": [("r7_route_old", R7_ROUTE)]},
    {"id": "gap-decision-store-needs-a-decided-record",
     "source": "round 7, item 5 (R10): from 0.10.0 a managing decision whose record is superseded is refused; a decided one "
               "passes",
     "problems_hold": [("r7_gap_superseded", "names managing decision MD-ZE-000, whose status in the store"),
                       ("r7_gap_superseded", "is superseded, not decided")],
     "problems_lack": [("r7_gap_decided", "not decided")]},
    {"id": "gap-decision-store-binds-on-the-gate-whatever-the-version",
     "source": "round 7, item 5: before 0.10.0 a superseded record passes a plain run and is refused on --for-gate",
     "problems_lack": [("r7_gap_old_plain", "not decided")],
     "problems_hold": [("r7_gap_old_gate", "is superseded, not decided")]},
    {"id": "skeleton-writes-the-t3-pre-fill",
     "source": "round 7, item 6 (R11): skeleton writes the keys it wrote to t3_refs_prefill, and recompile keeps it",
     "compiled": r7_prefill_skeleton},
    {"id": "recompile-drops-a-pre-fill-key-and-adds-one-open-gap",
     "source": "round 7, item 6: a pre-fill key that dropped out leaves t3_refs with one open_gap under a stable gap key, "
               "and a second recompile adds no second gap",
     "compiled": r7_prefill_dropped},
    {"id": "recompile-keeps-the-drafters-keys",
     "source": "round 7, item 6: a key not in the old pre-fill is the drafter's and stays, its digest refreshed",
     "compiled": lambda found: r7_prefill_kept(found, "r7_rc_prefill_kept")},
    {"id": "recompile-counts-every-key-as-the-drafters-without-a-pre-fill",
     "source": "round 7, item 6: a WorkNode with no t3_refs_prefill keeps every key it holds",
     "compiled": lambda found: r7_prefill_kept(found, "r7_rc_prefill_none")},
    {"id": "speed-decimal-percentiles-meet-their-floor",
     "source": "round 7, item 7 (R12): p99.9 with 1,000 runs, p99.99 with 10,000, and a mirrored at-least p00.1 with 1,000 "
               "pass",
     "problems_lack": [(name, "runs, under the") for name in ("r7_speed_p999", "r7_speed_p9999", "r7_speed_mirrored")]},
    {"id": "speed-decimal-percentiles-under-their-floor-are-refused",
     "source": "round 7, item 7: one run fewer is refused, and decimals bound at-most and at-least the same way",
     "problems_hold": [("r7_speed_p999_short", "has 999 runs, under the 1000 that p99.9_of_repeated_runs needs"),
                       ("r7_speed_p9999_short", "has 9999 runs, under the 10000 that p99.99_of_repeated_runs needs"),
                       ("r7_speed_mirrored_short", "has 999 runs, under the 1000 that p00.1_of_repeated_runs needs"),
                       ("r7_speed_low_at_most", "is at_most with p49.9_of_repeated_runs"),
                       ("r7_speed_high_at_least", "is at_least with p50.1_of_repeated_runs")]},
    {"id": "speed-strict-is-read-into-the-brief",
     "source": "round 7, item 7: speed.strict is read; the brief says the number itself fails",
     "compiled": lambda found: [] if "(strict: the number itself fails)" in found["r7_brief_strict"] else [
         "the brief does not say the speed check is strict"]},
    {"id": "jsonl-splits-on-newline-only",
     "source": "round 7, item 8 (R13): a decision with a raw U+2028 in its answer, and a plan index criterion with one, load "
               "as one record",
     "compiled": r7_jsonl},
    {"id": "jsonl-carriage-return-is-not-a-line-break",
     "source": "round 7, item 8: two records joined by a carriage return are one line, which is not JSON",
     "compiled": r7_jsonl_carriage},
    {"id": "status-equal-to-the-last-state-passes",
     "source": "round 7, item 9 (R18): status ready with the last state_history entry ready, with features, passes",
     "problems_lack": [("r7_status_match", "a coordinator state"), ("r7_status_match", "features is missing")]},
    {"id": "status-other-than-the-last-state-is-refused",
     "source": "round 7, item 9: status ready with the last state_history entry started is refused",
     "problems_have": [("r7_status_differ", R7_STATUS)]},
    {"id": "features-bind-at-every-later-state",
     "source": "round 7, item 9: features missing on a ready set P WorkNode is refused",
     "problems_have": [("r7_features_later", "WN-P-001: features is missing on a ready set P WorkNode")]},
    {"id": "broken-copy-present-passes",
     "source": "round 7, item 10 (R19): every item's and journey's check with a broken_copy passes",
     "problems_lack": [("r7_broken_pass", "names no broken_copy")]},
    {"id": "broken-copy-missing-is-refused",
     "source": "round 7, item 10: an item's check without broken_copy and a journey's blank one are refused from 0.10.0",
     "problems_have": [("r7_broken_missing", f"WN-P-001: {R7_BROKEN_ITEM}"),
                       ("r7_broken_missing", f"WN-P-001: {R7_BROKEN_JOURNEY}")]},
    {"id": "broken-copy-binds-on-dispatch-whatever-the-version",
     "source": "round 7, item 10: at 0.3.0 a missing broken_copy is a note on a plain run and refused on --for-dispatch",
     "notes_have": [("r7_broken_old", f"WN-P-001: {R7_BROKEN_ITEM}")],
     "problems_lack": [("r7_broken_old", "names no broken_copy")],
     "problems_have": [("r7_broken_old_dispatch", f"WN-P-001: {R7_BROKEN_ITEM}")]},
    {"id": "broken-copy-of-an-earlier-stays-check-is-read-from-fails-on-base-because",
     "source": "round 7, item 10, as amend-10 R19 reads earlier drafts: a 0.9.0 stays check names its broken copy in "
               "fails_on_base_because and passes --for-dispatch; a 0.10.0 stays check without broken_copy is refused",
     "problems_lack": [("r7_broken_stays_old", "names no broken_copy")],
     "problems_have": [("r7_broken_stays_new", f"WN-P-001: {R7_BROKEN_ITEM}")]},
    {"id": "brief-renders-journeys-wiring-manifest-and-design-brief",
     "source": "round 7, item 11 (R15, R20): the brief renders the owned journeys, the wiring rows with their other sides, "
               "the manifest's shots and anchors, and the design brief's path and text",
     "compiled": r7_brief},
    {"id": "brief-stops-on-a-changed-manifest-or-design-brief",
     "source": "round 7, item 11: a manifest or design brief whose sha256 no longer matches is not quoted; the brief says stop",
     "compiled": r7_brief_drifted},
    {"id": "brief-out-writes-its-receipt",
     "source": "round 7, item 11: brief --out writes the brief and a receipt with words, bytes, context bytes, "
               "content_sha256 and the compiler version",
     "compiled": r7_brief_cli},
    {"id": "clock-scan-reads-cfg-test-declared-files",
     "source": "round 7, item 12 (R22): a write-set file a #[cfg(test)] line declares, in a parent write-set file or in "
               "registers_in, is test code; the same file declared without it is not",
     "compiled": r7_clock},
    {"id": "digest-worked-value-with-a-ds-store-and-an-empty-folder",
     "source": "round 7, item 13 (R23): the worked folder with a .DS_Store gives Fable's value; an empty folder has no digest",
     "compiled": r7_digest_worked},
    {"id": "digest-refuses-a-file-root-and-links-or-unreadable-dot-names",
     "source": "round 7, item 13: a root that is a file, a link under a dot-folder or with a dot-name, and an unreadable dot "
               "file or folder are refused",
     "compiled": lambda found: r7_digest(found, tuple(R7_DIGEST_TROUBLE)),
     "problems_hold": [("r7_refs_dot_link", "WN-P-002: t3_refs: T3 area storage's reference at "),
                       ("r7_refs_dot_link", ".git/link is a symbolic link")]},
    {"id": "trace-unnamed-is-a-note-naming-the-managing-step-from-0-10-0",
     "source": "round 7, item 15 (the lead's steer): a 0.10.0 WorkNode listing ZE-005-A003 in left_acceptance_unit_ids with "
               "no leftovers entry naming a later WorkNode is a note naming the managing step on an ordinary --filled run",
     "notes_have": [("r7_trace_left_note", R7_UNNAMED_STEP)],
     "problems_lack": [("r7_trace_left_note", "without naming a later WorkNode id")]},
    {"id": "trace-unnamed-is-refused-on-the-hand-off-runs-from-0-10-0",
     "source": "round 7, item 15: the same WorkNode is refused on --for-gate and --for-dispatch",
     "problems_have": [("r7_trace_left_gate", R7_UNNAMED_STEP), ("r7_trace_left_dispatch", R7_UNNAMED_STEP)]},
    {"id": "trace-unnamed-on-a-0-9-0-worknode-keeps-todays-refusal",
     "source": "round 7, item 15: a WorkNode compiled at 0.9.0 is still refused on an ordinary run, with today's text",
     "problems_have": [("r7_trace_left_old", R7_UNNAMED_OLD)],
     "problems_lack": [("r7_trace_left_old", "the managing step names")]},
    {"id": "trace-unrecorded-retirement-keeps-todays-rule-at-0-10-0",
     "source": "round 7, item 15: the retired-label kind is still refused on an ordinary run of a 0.10.0 WorkNode",
     "problems_have": [("r7_trace_retired", f"WN-P-005: never-drop trace: ZE-005-A003 labels itself \"{R7_RETIRED_LABEL}\" "
                                            "and maps to no item, and no finding names it, so its retirement is not "
                                            "recorded")]},
    {"id": "design-source-matches-by-look",
     "source": "round 7, item 14 (R17): the catalogue matches context.screen.look; theme is the token path; with no look or "
               "another look nothing matches",
     "compiled": r7_catalogue},
    {"id": "recompile-writes-design-source-with-its-manifest",
     "source": "round 7, item 14: recompile --screen-catalogue writes design_source for a filled screen, with the manifest "
               "when the catalogue has one",
     "compiled": r7_rc_design},
    {"id": "gui-without-design-source-is-a-note-on-the-drafters-run",
     "source": "round 7, item 14: a gui WorkNode without design_source whose screen the catalogue maps prints a note naming "
               "recompile, with or without --screen-catalogue",
     "notes_have": [("r7_design_note", R7_DESIGN_NOTE), ("r7_design_note_bare", R7_DESIGN_NOTE)],
     "problems_lack": [("r7_design_note", "without design_source"), ("r7_design_note_bare", "without design_source")]},
    {"id": "gui-without-design-source-is-refused-on-the-hand-off-runs",
     "source": "round 7, item 14: the gate and dispatch refuse a gui WorkNode without design_source, whatever the version",
     "problems_have": [("r7_design_gate", R7_DESIGN_REFUSED), ("r7_design_dispatch", R7_DESIGN_REFUSED)]},
    {"id": "dispatch-refuses-a-changed-manifest",
     "source": "round 7, item 14: --for-dispatch refuses a design_source.manifest whose file no longer matches its sha256; a "
               "matching one passes, and a plain run does not read it",
     "problems_hold": [("r7_manifest_changed", "design_source.manifest manifests/scr-zeta-status.json no longer matches")],
     "problems_lack": [("r7_manifest_ok", "design_source.manifest"), ("r7_manifest_plain", "design_source.manifest")]},
]


def r8_binding_table(found: dict[str, Any]) -> list[str]:
    problems = []
    for name, (harnesses, capabilities, flags) in R8_TABLE.items():
        binding = found["r8_binding"][name]
        got = (binding.get("required_harnesses"), binding.get("required_capability_refs"),
               (binding.get("browser_session_required"), binding.get("emulator_required"),
                binding.get("visual_evidence_required")))
        if got != (harnesses, capabilities, flags):
            problems.append(f"{name}: harnesses, capability refs and flags {got!r}, expected "
                            f"{(harnesses, capabilities, flags)!r}")
    journeyed = found["r8_binding"]["journeyed"]
    if journeyed.get("reused_test_ids") != [R8_REUSED] or journeyed.get("generated_test_ids") != [R7_JOURNEY_CHECK]:
        problems.append(f"a reused check gives reused_test_ids {journeyed.get('reused_test_ids')!r} and generated_test_ids "
                        f"{journeyed.get('generated_test_ids')!r}")
    if any(binding.get("reused_test_ids") for name, binding in found["r8_binding"].items() if name != "journeyed"):
        problems.append("a binding with no reused check lists reused_test_ids")
    if not found["r8_binding_differs"]:
        problems.append("the 0.10.0 render equals the 0.11.0 render for a screen WorkNode, so the stale case proves nothing")
    return problems


def r8_bind_written(found: dict[str, Any]) -> list[str]:
    entry = found["r8_bind"]
    problems = []
    if entry["first"][0] != 0 or entry["second"][0] != 0:
        problems.append(f"bind exits {entry['first'][0]!r} then {entry['second'][0]!r}: {entry['first'][1]!r}")
    wanted = {f"{worknode_id}/{sha}.g0.gate.1.json" for worknode_id, sha in entry["content"].items()}
    if set(entry["tree"]) != wanted:
        problems.append(f"bind wrote {sorted(entry['tree'])!r}, expected {sorted(wanted)!r}")
    if entry["tree"] != entry["again"]:
        problems.append("a second bind on the same content changed the receipts' bytes")
    for worknode_id, receipt in entry["receipts"].items():
        if receipt.get("verdict") != "bound" or receipt.get("gaps") or receipt.get("base_commit") is not None:
            problems.append(f"{worknode_id}'s receipt has verdict {receipt.get('verdict')!r}, gaps {receipt.get('gaps')!r}")
        if receipt.get("content_sha256") != entry["content"].get(worknode_id) or "at" in receipt:
            problems.append(f"{worknode_id}'s receipt names {receipt.get('content_sha256')!r} or carries a clock")
    shares = [share for surface in entry["receipts"].get("WN-P-005", {}).get("surfaces", [])
              if surface.get("acceptance_unit_id") == "ZE-005-A003" for share in surface.get("shares", [])]
    if [(share.get("share_id"), share.get("worknode_id")) for share in shares] != [("ZE-005-A003#1", "WN-P-006")]:
        problems.append(f"WN-P-005's surface for ZE-005-A003 holds shares {shares!r}")
    listing = [surface for surface in entry["receipts"].get("WN-P-006", {}).get("surfaces", [])
               if surface.get("surface") == "acceptance" and surface.get("acceptance_unit_id") == "ZE-005-A003"]
    if not listing or not listing[0].get("checks"):
        problems.append(f"WN-P-006's surface for ZE-005-A003 names no check: {listing!r}")
    deferred = [surface for surface in entry["receipts"].get("WN-P-004", {}).get("surfaces", [])
                if surface.get("surface") == "deferred"]
    if [(surface.get("deferral_item_id"), [check.get("carrier") for check in surface.get("checks", [])])
            for surface in deferred] != [("dac-ZE-004", ["WN-P-004-I01"])]:
        problems.append(f"WN-P-004's deferred surfaces are {deferred!r}")
    return problems


def r8_bind_refused(found: dict[str, Any]) -> list[str]:
    problems = []
    differ = found["r8_bind_differ"]
    if differ["run"][0] != 2 or differ["tree"] or not any("differs from a fresh render" in line for line in differ["run"][1]):
        problems.append(f"bind of a WorkNode whose binding differs exits {differ['run'][0]!r} and wrote "
                        f"{sorted(differ['tree'])!r}: {differ['run'][1]!r}")
    gap = found["r8_bind_gap"]
    receipt = gap["receipts"][0] if gap["receipts"] else {}
    if gap["run"][0] != 0 or receipt.get("verdict") != "gap" or not any(
            "ZE-005-A003#1" in str(item.get("surface")) and item.get("test_gap_policy") == "block_completion"
            for item in receipt.get("gaps", [])):
        problems.append(f"bind of a WorkNode with a share and no carrier gives {gap['run']!r}, receipt {receipt!r}")
    uncarried = found["r8_bind_uncarried"]
    receipt = uncarried["receipts"][0] if uncarried["receipts"] else {}
    if receipt.get("verdict") != "gap" or [item.get("surface") for item in receipt.get("gaps", [])] != [
            "deferred ZE-004 (dac-ZE-004)"]:
        problems.append(f"bind of a deferred unit no item carries gives {uncarried['run']!r}, receipt gaps "
                        f"{receipt.get('gaps')!r}")
    return problems


def r8_bind_dispatch(found: dict[str, Any]) -> list[str]:
    if found.get("r8_bind_commit") is None:
        return []
    entry = found["r8_bind_dispatch"]
    commit, sha = found["r8_bind_commit"], entry["content"]
    problems = []
    if entry["unlanded"][0] != 2 or not any("which has not landed" in line for line in entry["unlanded"][1]):
        problems.append(f"bind at dispatch with an unlanded provider gives {entry['unlanded']!r}")
    if entry["lost"][0] != 2 or entry["lost_tree"] or not any("holds no #[test] function drops_records" in line
                                                               for line in entry["lost"][1]):
        problems.append(f"bind at dispatch with a reused test not on the base gives {entry['lost']!r}")
    if entry["landed"][0] != 0 or set(entry["tree"]) != {f"WN-P-002/{sha}.g0.{commit}.1.json",
                                                         f"WN-P-002/{sha}.g0.gate.1.json"}:
        problems.append(f"bind at dispatch exits {entry['landed'][0]!r} and wrote {sorted(entry['tree'])!r}")
    receipt = entry["receipts"].get(f"{sha}.g0.{commit}.1.json", {})
    used = [surface for surface in receipt.get("surfaces", []) if surface.get("surface") == "uses"]
    reused = [surface for surface in receipt.get("surfaces", []) if surface.get("surface") == "reused_test"]
    if receipt.get("base_commit") != commit or receipt.get("providers") != {"WN-P-001": "f" * 40} or \
            [surface.get("commit") for surface in used] != ["f" * 40] or [surface.get("found") for surface in reused] != [True]:
        problems.append(f"the dispatch receipt is {receipt!r}")
    return problems


def r8_unblock_pass(found: dict[str, Any]) -> list[str]:
    result = found["r8_unblock_pass"]
    worknode_id = found["r8_unblock_id"]
    if result["code"] != 0:
        return [f"unblock exits {result['code']!r}: {result['lines']!r}"]
    after = result["after"][worknode_id]
    problems = []
    if (after["request"]["blocker_refs"], after["request"]["status"], after["status"], after.get("generation", 0)) != (
            [], "request_draft", "accepted", 0):
        problems.append(f"unblock wrote blocker_refs {after['request']['blocker_refs']!r}, request status "
                        f"{after['request']['status']!r}, status {after['status']!r}, generation {after.get('generation')!r}")
    if after["state_history"][-1].get("state") != "accepted":
        problems.append(f"the last state_history entry is {after['state_history'][-1]!r}")
    entry = after["deferred"][0]
    pinned = [entry.get(field) for field in ("completeness_check_ref", "test_binding_receipt_ref")]
    if entry.get("gate_verdict") != "pass" or entry.get("referee_check_ref") is not None or not all(
            isinstance(value, str) and re.fullmatch(r".+@[0-9a-f]{64}", value) for value in pinned):
        problems.append(f"the deferred entry is {entry!r}")
    files = (result["receipt"] or {}).get("files") or [{}]
    written = files[0]
    if written.get("content_sha256_after") != result["content"][worknode_id] or written.get("generation_after") != 0 or \
            "deferred[ZE-004].gate_verdict" not in written.get("fields", []):
        problems.append(f"the unblock receipt's file entry is {written!r}")
    if result["links"] != [f"{worknode_id}/{result['content'][worknode_id]}.g0.json"]:
        problems.append(f"the unblock links are {result['links']!r}")
    return problems


def r8_unblock_waits(found: dict[str, Any], name: str, wanted: str) -> list[str]:
    result = found[name]
    entries = (result["receipt"] or {}).get("files") or []
    waits = [text for entry in entries for item in entry.get("still_waiting", []) for text in item.get("missing", [])]
    if result["code"] != 3 or result["changed"] or not any(wanted in text for text in waits):
        return [f"{name}: exit {result['code']!r}, changed {result['changed']!r}, waiting on {waits!r}: {result['lines']!r}"]
    return []


def r8_unblock_refereed(found: dict[str, Any]) -> list[str]:
    result = found["r8_unblock_refereed"]
    changed = result["changed"]
    after = result["after"][changed[0]] if changed else {}
    if result["code"] != 0 or len(changed) != 1 or after["status"] != "accepted" or not str(
            after["deferred"][0].get("referee_check_ref") or "").count("@"):
        return [f"a risky unit with its referee receipt gives {result['lines']!r}"]
    return []


def r8_unblock_registry(found: dict[str, Any]) -> list[str]:
    result = found["r8_unblock_registry"]
    if result["code"] != 2 or result["changed"] or not any("unblock refused" in line for line in result["lines"]):
        return [f"unblock exits {result['code']!r}, changed {result['changed']!r}: {result['lines']!r}"]
    return []


def r8_evidence_pins(found: dict[str, Any]) -> list[str]:
    problems = []
    held = [line for line in found["r8_evidence_ok"] if "deferred" in line or "evidence" in line]
    if held:
        problems.append(f"--for-dispatch refuses a WorkNode unblock released: {held!r}")
    if not any("no longer matches" in line and "completeness_check_ref" in line for line in found["r8_evidence_moved"]):
        problems.append(f"--for-dispatch passes a changed completeness receipt: {found['r8_evidence_moved']!r}")
    return problems


def r8_split(found: dict[str, Any]) -> list[str]:
    members = found["r8_split_members"]
    problems = [] if len(members) == 2 else [f"the split compile gave {members!r}, not two WorkNodes"]
    result = found["r8_split_pass"]
    if result["code"] != 0 or result["changed"] != members or any(
            result["after"][member]["status"] != "accepted" or result["after"][member]["request"]["blocker_refs"]
            for member in members):
        problems.append(f"the split group with its evidence gives {result['lines']!r}, changed {result['changed']!r}")
    if len(result["links"]) != len(members):
        problems.append(f"the split group's links are {result['links']!r}")
    return problems


def r8_split_refused(found: dict[str, Any]) -> list[str]:
    return (r8_unblock_waits(found, "r8_split_lacking", "without its evidence")
            + r8_unblock_waits(found, "r8_split_one_file", "not given as files"))


def r8_handed(found: dict[str, Any]) -> list[str]:
    problems = []
    refused = found["r8_handed_refused"]
    if refused["code"] != 2 or refused["changed"] or not any("--handed-off" in line for line in refused["lines"]):
        problems.append(f"unblock of a handed-off WorkNode without --handed-off gives {refused['lines']!r}")
    result = found["r8_handed_pass"]
    changed = result["changed"]
    after = result["after"][changed[0]] if changed else {}
    if result["code"] != 0 or len(changed) != 1 or (after.get("status"), after.get("request", {}).get("status"),
                                                    after.get("generation")) != ("ready", "intake_pending", 1):
        problems.append(f"unblock --handed-off gives {result['lines']!r}: status {after.get('status')!r}, generation "
                        f"{after.get('generation')!r}")
    elif after["state_history"][-1].get("state") != "ready" or after["state_history"][-1].get("generation") != 1:
        problems.append(f"the last state_history entry is {after['state_history'][-1]!r}")
    files = ((result["receipt"] or {}).get("files") or [{}])[0]
    if (files.get("generation_before"), files.get("generation_after")) != (0, 1) or "generation" not in files.get("fields", []):
        problems.append(f"the receipt's file entry is {files!r}")
    return problems


def r8_chain(found: dict[str, Any]) -> list[str]:
    one, two = found["r8_chain_one"], found["r8_chain_two"]
    problems = []
    first_after = one["after"][one["changed"][0]] if one["changed"] else {}
    if one["code"] != 3 or len(one["changed"]) != 1 or first_after["request"]["blocker_refs"] != ["dac-ZE-005"] or \
            first_after["status"] != "blocked":
        problems.append(f"the first unblock gives {one['lines']!r}")
    second_after = two["after"][two["changed"][0]] if two["changed"] else {}
    if two["code"] != 0 or len(two["changed"]) != 1 or second_after["request"]["blocker_refs"] or \
            second_after["status"] != "accepted":
        problems.append(f"the second unblock, with evidence for the first content, gives {two['lines']!r}")
    if len(two["links"]) != 2:
        problems.append(f"two unblocks left links {two['links']!r}")
    held = [line for line in found["r8_chain_gate"] if "no gate binding receipt" in line]
    if not held:
        problems.append(f"--for-gate follows the unblock links to the first content's binding receipt: "
                        f"{found['r8_chain_gate']!r}")
    return problems


def r8_shares_written(found: dict[str, Any]) -> list[str]:
    entry = found["r8_skeleton_shares"]
    problems = []
    if entry["sent"] != [["ZE-005-A003#1"]] or entry["listed"] != [["ZE-005-A003#1"]]:
        problems.append(f"skeleton wrote WN-P-005's share_ids {entry['sent']!r} and WN-P-006's item share_ids "
                        f"{entry['listed']!r}")
    if "ZE-005-A003#1" not in (entry["traced"].get("WN-P-006") or []):
        problems.append(f"the compile receipt's traced_share_ids are {entry['traced']!r}")
    return problems


def r8_regroup_shares(found: dict[str, Any]) -> list[str]:
    entries = found["r8_regrouped"]["unit_parts"][0]["leftovers"]
    wanted = [(["ZE-001-A001"], ["ZE-001-A001#2"], "WN-P-001"), (["ZE-002-A001"], ["ZE-002-A001#3"], "WN-P-002")]
    got = [(entry.get("acceptance_unit_ids"), entry.get("share_ids"), entry.get("worknode_id")) for entry in entries]
    problems = [] if sorted(got) == sorted(wanted) else [f"--update-leftovers wrote {got!r}, expected {wanted!r}"]
    if any(entry.get("what") != "the reads after a restart" for entry in entries):
        problems.append(f"--update-leftovers lost the entry's what: {entries!r}")
    return problems


def r8_rc_journeys(found: dict[str, Any]) -> list[str]:
    result = found["r8_rc_journeys"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    ordering = result["after"]["WN-P-001"]["request"]["ordering"]
    problems = []
    if ordering.get("required_before_completion") != ["WN-P-003"] or "WN-P-003" in ordering.get("depends_on", []) or \
            "WN-P-003" in ordering.get("required_before_start", []):
        problems.append(f"the owner's ordering is {ordering!r}")
    changes = [change for entry in (result["receipt"] or {}).get("files", []) for change in entry.get("changes", [])]
    if not any("required_before_completion holds the journeys' WorkNodes WN-P-003" in change for change in changes):
        problems.append(f"the receipt's changes are {changes!r}")
    return problems


def r8_membership(found: dict[str, Any]) -> list[str]:
    result = found["r8_rc_membership"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    made = found["r8_prefill_made"] or []
    problems = []
    if not any(entry.get("unit_ids") == ["ZE-001", "ZE-002"] for entry in made if isinstance(entry, dict)):
        problems.append(f"skeleton's pre-fill for two units is {made!r}")
    after = next(iter(result["after"].values()))
    gaps = membership_gaps(after)
    wanted = "ZE-002|unsettled_detail|t3 membership agent-runtime tagged -> contract-candidate in storage"
    if sorted(gaps) != [wanted] or "gap key ZE-002|unsettled_detail|t3 membership agent-runtime tagged -> " \
                                   "contract-candidate in storage" not in gaps[wanted]["text"]:
        problems.append(f"the membership gaps are {gaps!r}")
    problems += gap_key_problems(gaps)
    prefill = after.get("t3_refs_prefill") or []
    if [entry.get("unit_ids") for entry in prefill] != [["ZE-001"], ["ZE-002"]]:
        problems.append(f"the refreshed pre-fill is {prefill!r}")
    return problems


def r8_membership_held(found: dict[str, Any]) -> list[str]:
    problems = []
    again = found["r8_rc_membership_again"]
    after = next(iter(again["after"].values()))
    held = list(membership_gaps(after))
    if again["code"] != 0 or len(held) != 1:
        problems.append(f"a second recompile holds membership gaps {held!r}: {again['lines']!r}")
    same = found["r8_rc_membership_same"]
    unchanged = next(iter(same["after"].values()))
    if same["code"] != 0 or membership_gaps(unchanged):
        problems.append(f"a recompile with the units still in their areas adds a membership gap: {same['lines']!r}")
    return problems


def r8_confirm(found: dict[str, Any]) -> list[str]:
    result = found["r7_rc_prefill_kept"]
    after = result["after"]["WN-P-001"]
    gaps = {key: value for key, value in t3_gaps(after).items() if "-t3-confirm-" in key}
    problems = []
    if sorted(gaps) != ["F-WN-P-001-t3-confirm-agent-runtime"] or \
            "gap key ZE-001|unsettled_detail|t3 pre-fill key agent-runtime confirm" not in gaps[
                "F-WN-P-001-t3-confirm-agent-runtime"]["text"]:
        problems.append(f"a 0.10.0 pre-fill gives confirm gaps {gaps!r}")
    again = found["r7_rc_prefill_again"]
    held = [key for key in t3_gaps(again["after"]["WN-P-001"]) if "-t3-confirm-" in key]
    if len(held) > 1:
        problems.append(f"a second recompile adds the confirm gap again: {held!r}")
    early = found["r6_rc_t3_early"]["after"]["WN-P-001"]
    if any("-t3-confirm-" in key for key in t3_gaps(early)):
        problems.append("a WorkNode with no pre-fill gets a confirm gap")
    return problems


def r8_digest_key(found: dict[str, Any]) -> list[str]:
    after = found["r6_rc_t3"]["after"]["WN-P-002"]
    storage = found["t3_keys"]["storage"].split("@")[1]
    wanted = f"gap key ZE-002|unsettled_detail|t3 reference storage@{'0' * 16} -> {storage}"
    if not any(wanted in finding["text"] for finding in t3_gaps(after).values()):
        return [f"no digest gap holds {wanted!r}: {t3_gaps(after)!r}"]
    return []


def r8_look_gap(found: dict[str, Any]) -> list[str]:
    result = found["r8_rc_look"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    findings = [finding for finding in result["after"]["WN-P-003"]["findings"] if finding["finding_id"] == "F-WN-P-003-screen-look"]
    problems = []
    if len(findings) != 1 or findings[0].get("disposition") != "open_gap" or \
            "gap key ZE-003|unsettled_detail|screen look scr-zeta-status" not in findings[0].get("text", "") or \
            "basic-dark" not in findings[0].get("text", ""):
        problems.append(f"the screen-look gap is {findings!r}")
    problems += gap_key_problems({finding["finding_id"]: finding for finding in findings})
    again = [finding for finding in found["r8_rc_look_again"]["after"]["WN-P-003"]["findings"]
             if finding["finding_id"] == "F-WN-P-003-screen-look"]
    if len(again) != 1:
        problems.append(f"a second recompile holds {len(again)} screen-look gaps")
    return problems


def r8_look_held(found: dict[str, Any]) -> list[str]:
    held = [finding for finding in found["r8_rc_look_held"]["after"]["WN-P-003"]["findings"]
            if finding["finding_id"].endswith("-screen-look")]
    return [f"a screen with its look gets {held!r}"] if held else []


def r8_listing(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, version in R8_LISTED.items():
        if not any(line.split()[:1] == [version] and name in line.split() for line in lines):
            problems.append(f"check --list-checks has no {version} line for {name}")
    return problems


ROUND8_CASES = [
    {"id": "binding-renders-the-harness-table-and-reused-tests",
     "source": "round 8, item 1 (R26): harnesses, capability refs and the three flags come from the checks' oracles by the "
               "table, in table order; a screen adds the screenshot row, a visual level sets the flag, and a reused test "
               "goes to reused_test_ids",
     "compiled": r8_binding_table, "problems_lack": [("r8_binding_fresh_gate", "test_binding")]},
    {"id": "binding-equal-to-the-0-10-0-render-is-stale",
     "source": "round 8, item 1 (R26): a saved binding equal to 0.10.0's render is a note naming recompile on an ordinary "
               "run, and refused on the hand-off runs",
     "notes_hold": [("r8_binding_stale", "is the 0.10.0 render, stale against 0.11.0's")],
     "problems_lack": [("r8_binding_stale", "0.10.0 render")],
     "problems_hold": [("r8_binding_stale_gate", "the hand-off runs refuse it stale")]},
    {"id": "bind-writes-one-receipt-per-content-and-the-same-bytes-again",
     "source": "round 8, item 2 (R26): bind writes bind/<id>/<content_sha256>.json with the binding, the surfaces and the "
               "shares' carriers, and a second bind writes the same bytes",
     "compiled": r8_bind_written},
    {"id": "bind-refuses-a-changed-binding-and-records-a-share-with-no-carrier-as-a-gap",
     "source": "round 8, item 2 (R26): bind refuses a WorkNode whose binding differs from a fresh render; a share with no "
               "carrier, and a deferred unit no item carries, are test gaps in the receipt",
     "compiled": r8_bind_refused},
    {"id": "bind-at-dispatch-names-provider-commits-and-finds-reused-tests",
     "source": "round 8, item 2 (R26): with --base-root, bind names the provider's landed commit and finds the reused "
               "#[test] on the base; an unlanded provider or a missing test is refused",
     "compiled": r8_bind_dispatch},
    {"id": "gate-needs-a-bound-binding-receipt",
     "source": "round 8, item 2 (R26): --for-gate passes a WorkNode with a bound receipt for its content, and refuses one "
               "with none or with a gap receipt",
     "problems_lack": [("r8_gate_bound", "binding receipt")],
     "problems_hold": [("r8_gate_unbound", "no gate binding receipt"),
                       ("r8_gate_gap", "has verdict gap")]},
    {"id": "dispatch-needs-the-receipt-for-the-base-commit",
     "source": "round 8, item 2 (R26): --for-dispatch passes with a bound receipt for the content and the base commit, and "
               "refuses one bound only for the gate",
     "problems_lack": [("r8_dispatch_bound", "binding receipt")],
     "problems_hold": [("r8_dispatch_unbound", "no dispatch binding receipt")]},
    {"id": "share-form-passes-the-skeletons-shares",
     "source": "round 8, item 3 (R27): skeleton writes a share per left id and the carrier's item lists it; share-form, "
               "share-chain and leftover-target pass them, and an older file without share_ids is not asked for them",
     "compiled": r8_shares_written,
     "problems_lack": [("r8_share_pass", "share"), ("r8_share_old", "share_ids"), ("r8_share_old", "has no what")]},
    {"id": "share-form-refuses-a-missing-misordered-or-foreign-share-and-a-missing-what",
     "source": "round 8, item 3 (R27): from 0.11.0 each entry has share_ids, one per id in order, and a what; an item's "
               "share is one of its own ids",
     "problems_have": [("r8_share_missing", R8_SHARE_MISSING), ("r8_share_what", R8_SHARE_WHAT),
                       ("r8_share_order", R8_SHARE_ORDER), ("r8_share_foreign", R8_SHARE_FOREIGN)]},
    {"id": "share-chain-refuses-an-unlisted-an-unsent-or-a-doubled-share",
     "source": "round 8, item 3 (R27): with --workgraph a share's entries form one chain ending at a listing item, a listed "
               "share was sent, and a WorkNode holds one entry per share",
     "problems_have": [("r8_chain_unlisted", R8_CHAIN_UNLISTED), ("r8_chain_unsent", R8_CHAIN_UNSENT),
                       ("r8_chain_twice", R8_CHAIN_TWICE)]},
    {"id": "leftover-target-follows-by-share",
     "source": "round 8, item 3 (R27): an entry with share_ids is followed by share, to an item that lists it",
     "problems_have": [("r8_follow_absent", R8_FOLLOW_ABSENT), ("r8_follow_unheld", R8_FOLLOW_UNHELD)]},
    {"id": "a-null-carrier-is-a-note-then-refused-at-hand-off",
     "source": "round 8, item 3 (R27): an entry whose worknode_id and wake are null is a note naming the managing step on "
               "--filled runs and refused on --for-gate and --for-dispatch; an id in left_acceptance_unit_ids with no entry "
               "is refused from 0.11.0",
     "notes_hold": [("r8_null_note", R8_NULL_CARRIER)], "problems_lack": [("r8_null_note", "names no later WorkNode yet")],
     "problems_hold": [("r8_null_gate", R8_NULL_CARRIER), ("r8_null_dispatch", R8_NULL_CARRIER),
                       ("r8_entryless", R8_ENTRYLESS)]},
    {"id": "update-leftovers-keeps-share-ids-and-what",
     "source": "round 8, item 3 (R27): skeleton --update-leftovers splits an entry by its new carriers and keeps each id's "
               "share and the entry's what",
     "compiled": r8_regroup_shares},
    {"id": "recompile-writes-journeys-into-required-before-completion",
     "source": "round 8, item 4 (R29): recompile writes each listed WorkNode into the owner's required_before_completion, "
               "never into depends_on or required_before_start",
     "compiled": r8_rc_journeys},
    {"id": "journey-phase-and-completion-cycles-are-refused",
     "source": "round 8, item 4 (R29): an owner in an earlier build_phase than a listed WorkNode is refused, and start and "
               "completion edges together hold no cycle; an owner in a later phase passes",
     "problems_have": [("r8_phase_refused", R8_PHASE)], "problems_hold": [("r8_completion_cycle", R8_COMPLETION_CYCLE)],
     "problems_lack": [("r8_phase_pass", "build_phase"), ("r8_phase_old", "build_phase"),
                       ("r8_completion_pass", "completes after")]},
    {"id": "wiring-form-allows-a-null-handler-on-a-local-action",
     "source": "round 8, item 5 (R30): a local_action row may have handler_location null with sides element and command, "
               "or with other_side_worknodes for a side it lacks",
     "problems_lack": [("r8_null_handler_pass", "wiring row"), ("r8_null_handler_supplied", "wiring row")]},
    {"id": "wiring-form-refuses-a-handler-side-or-a-command-row-without-a-handler",
     "source": "round 8, item 5 (R30) and the lead's steer: with handler_location null, side is neither handler nor all and "
               "sides holds no handler; a command row keeps a string handler; a lacking side needs other_side_worknodes",
     "problems_hold": [("r8_null_handler_all", R8_NULL_HANDLER), ("r8_null_handler_side", R8_NULL_HANDLER),
                       ("r8_null_handler_sides", R8_NULL_HANDLER),
                       ("r8_null_handler_lacking", "whose sides lack command, with no other_side_worknodes"),
                       ("r8_null_handler_command", "is a command row with handler_location null")]},
    {"id": "wiring-resolve-checks-the-contract-list",
     "source": "round 8, item 5 (R30): contract_ref names a list entry by action_id, ui_command_id equals it and "
               "ui_element_id is its gui_consumer; a 0.10.0 file gets notes",
     "problems_lack": [("r7_wiring_pass", "wiring row"), ("r8_resolve_old", "act.missing")],
     "problems_have": [("r8_resolve_missing", R8_RESOLVE_MISSING), ("r8_resolve_consumer", R8_RESOLVE_CONSUMER),
                       ("r8_resolve_form", R8_RESOLVE_FORM)],
     "problems_hold": [("r8_resolve_file", "Plans/absent.json is not under --root")],
     "notes_hold": [("r8_resolve_old", "act.missing")]},
    {"id": "ui-scoped-worknode-needs-the-wiring-field",
     "source": "round 8, item 5 (R30), as round 10 item 7 (R69) changes it: a UI-scoped WorkNode without wiring is a note "
               "on ordinary runs and refused on the hand-off runs whatever version compiled it; an empty list passes",
     "notes_have": [("r8_ui_note", R8_UI)], "problems_have": [("r8_ui_gate", R8_UI), ("r8_ui_old_gate", R8_UI)],
     "problems_lack": [("r8_ui_empty_gate", "UI-scoped"), ("r8_ui_note", "UI-scoped")]},
    {"id": "unblock-checks-the-evidence-and-writes-accepted-before-hand-off",
     "source": "round 8, item 6 (R32): with a gate pass, a completeness receipt for the criteria and a bound binding "
               "receipt, all for this content, unblock writes gate_verdict and each reference as <path>@<sha256>, removes "
               "the dac- id, writes status accepted and request status request_draft, keeps generation, and links the "
               "content",
     "compiled": r8_unblock_pass},
    {"id": "unblock-waits-without-each-piece-of-evidence",
     "source": "round 8, item 6 (R32): no binding receipt, a receipt for other content, or a failing gate line leaves the "
               "blocker and changes no file",
     "compiled": lambda found: r8_unblock_waits(found, "r8_unblock_unbound", "a bound binding receipt")
     + r8_unblock_waits(found, "r8_unblock_other", "a passing completeness receipt")
     + r8_unblock_waits(found, "r8_unblock_failed", "a gate line passing")},
    {"id": "unblock-needs-a-risky-units-referee",
     "source": "round 8, item 6 (R32): a risky unit waits for its referee receipt, and clears with it",
     "compiled": lambda found: r8_unblock_waits(found, "r8_unblock_risky", "a passing referee receipt")
     + r8_unblock_refereed(found)},
    {"id": "unblock-refuses-a-registry-other-than-the-pinned-one",
     "source": "round 7, item 4, kept in round 8: unblock reads the compile's pinned registry and refuses another, changing "
               "no file",
     "compiled": r8_unblock_registry},
    {"id": "unblock-clears-a-split-unit-in-every-worknode-together",
     "source": "round 8, item 6 (R32): a unit split into two WorkNodes is cleared in both when each has its evidence",
     "compiled": r8_split},
    {"id": "unblock-clears-a-split-unit-in-none-when-one-lacks-evidence",
     "source": "round 8, item 6 (R32): when one WorkNode of the split lacks its evidence, or is not given, neither changes",
     "compiled": r8_split_refused},
    {"id": "unblock-after-hand-off-writes-ready-and-the-next-generation",
     "source": "round 8, item 6 (R32): after hand-off unblock needs --handed-off, then writes status ready, request status "
               "intake_pending and generation plus one",
     "compiled": r8_handed},
    {"id": "a-second-unblock-uses-evidence-for-the-first-content",
     "source": "round 8, item 6 (R32): the gate's pass, the receipts and the binding receipt for the content before an "
               "unblock count after it through the link; from round 10e (R97) --for-gate reads the exact content only, "
               "without links",
     "compiled": r8_chain},
    {"id": "deferred-evidence-checks-the-written-files",
     "source": "round 8, item 6 (R32): --for-dispatch passes the references unblock wrote, and refuses one whose file no "
               "longer matches its sha256",
     "compiled": r8_evidence_pins},
    {"id": "draft-route-needs-opus-fable-or-neon-with-a-brief",
     "source": "round 8, item 7 (R34): a gui WorkNode's drafting run names Opus or Fable, or gemini-4-neon-xhigh with a "
               "design brief; anything else is a note, refused on the hand-off runs",
     "problems_lack": [("r8_route_opus", "drafting run"), ("r8_route_neon", "drafting run"), ("r8_route_note", "drafting run"),
                       ("r8_route_old_gate", "drafting run")],
     "notes_hold": [("r8_route_note", R8_ROUTE)],
     "problems_hold": [("r8_route_gate", R8_ROUTE), ("r8_route_neon_bare", R8_ROUTE_BARE)]},
    {"id": "recompile-asks-about-a-unit-that-left-its-t3-area",
     "source": "round 8, item 8 (R40): skeleton writes {key, unit_ids}; when a unit leaves an area while another keeps the "
               "key, recompile adds one open_gap naming the unit and the change",
     "compiled": r8_membership},
    {"id": "recompile-adds-no-membership-gap-twice-or-without-a-move",
     "source": "round 8, item 8 (R40): a second recompile holds the one gap, and units that kept their areas add none",
     "compiled": r8_membership_held},
    {"id": "recompile-confirms-a-0-10-0-pre-fill-once-and-keys-digests-by-both-ends",
     "source": "round 8, item 8 (R40): a list of strings gets one confirm open_gap per key, written once, and a digest gap's "
               "key holds the old and the new digest",
     "compiled": lambda found: r8_confirm(found) + r8_digest_key(found)},
    {"id": "speed-relative-has-its-floor",
     "source": "round 8, item 9 (R41): a relative speed check has bound at_most, unit % and value 5",
     "problems_lack": [("r8_relative_pass", "relative"), ("r8_relative_old", "relative")],
     "problems_have": [("r8_relative_refused", R8_RELATIVE)],
     "notes_have": [("r8_relative_old", R8_RELATIVE)]},
    {"id": "gui-design-source-needs-the-catalogues-manifest",
     "source": "round 8, item 10 (R43): a gui WorkNode whose design_source lacks the manifest the catalogue has is a note, "
               "refused on the hand-off runs from 0.11.0",
     "notes_hold": [("r8_manifest_missing_note", R8_MANIFEST_MISSING)],
     "problems_lack": [("r8_manifest_missing_note", R8_MANIFEST_MISSING),
                       ("r8_manifest_missing_old_gate", R8_MANIFEST_MISSING)],
     "problems_hold": [("r8_manifest_missing_gate", R8_MANIFEST_MISSING)]},
    {"id": "dispatch-checks-the-manifests-coverage-and-files",
     "source": "round 8, item 10 (R43): --for-dispatch passes a manifest listing every shot the catalogue lists with "
               "matching files, refuses a missing shot or a changed file, and refuses a gui WorkNode without "
               "--screen-catalogue",
     "problems_lack": [("r8_manifest_full", "design_source.manifest"), ("r7_manifest_ok", "design_source.manifest")],
     "problems_hold": [("r8_manifest_short", "lists no shot for look basic-dark at 1280x720"),
                       ("r8_manifest_changed", "no longer matches its sha256"),
                       ("r8_manifest_uncatalogued", "cannot be checked: --for-dispatch has no --screen-catalogue")]},
    {"id": "status-state-binds-from-the-exported-state",
     "source": "round 8, item 11 (R44): from 0.11.0, and on --for-dispatch at any version, status equals a last entry of "
               "intake_pending or a coordinator state, whatever status holds",
     "problems_have": [("r8_state_draft", R8_STATE_DRAFT), ("r8_state_intake", R8_STATE_INTAKE)],
     "problems_hold": [("r8_state_old_dispatch", "status is draft")],
     "problems_lack": [("r8_state_match", "status is"), ("r8_state_intake_match", "status is"), ("r8_state_old", "status is")]},
    {"id": "recompile-adds-a-screen-look-gap-once",
     "source": "round 8, item 12 (R45): recompile --screen-catalogue adds one open_gap to a filled screen with no look, "
               "naming the catalogue's looks, and not again",
     "compiled": r8_look_gap},
    {"id": "recompile-adds-no-screen-look-gap-when-the-look-is-there",
     "source": "round 8, item 12 (R45): a screen with its look gets no gap",
     "compiled": r8_look_held},
    {"id": "check-id-is-a-rust-test-name",
     "source": "round 8, item 13 (R46): from 0.11.0 on --filled runs, and on the hand-off runs at any version, a check_id "
               "matches ^[a-z][a-z0-9_]*$ and is no Rust keyword",
     "problems_have": [("r8_id_upper", R8_ID_UPPER), ("r8_id_keyword", R8_ID_KEYWORD), ("r8_id_reserved", R8_ID_RESERVED),
                       ("r8_id_old_gate", R8_ID_UPPER), ("r8_id_old_dispatch", R8_ID_UPPER)],
     "problems_lack": [("r8_id_pass", "Rust"), ("r8_id_old", "Rust")]},
    {"id": "base-wording-follows-the-loop-kind",
     "source": "round 8, item 14 (R37): a stays check's fails_on_base_because starts with \"passes on base:\" and a changes "
               "check's does not; a 0.10.0 file gets notes, and a file before 0.10.0 none (round 7 ruling 2: there it is the "
               "broken copy)",
     "problems_lack": [("r8_wording_stays", "fails_on_base_because"), ("r8_wording_changes_pass", "fails_on_base_because"),
                       ("r8_wording_old", "fails_on_base_because")],
     "problems_have": [("r8_wording_stays_bare", R8_STAYS), ("r8_wording_changes", R8_CHANGES)],
     "notes_have": [("r8_wording_old", R8_STAYS)], "problems_lack_notes": [("r8_wording_older", "fails_on_base_because")]},
    {"id": "list-checks-prints-the-round-8-checks",
     "source": "round 8: every new check has its --list-checks row with the version it binds from",
     "compiled": r8_listing},
]


def r9_refused(found: dict[str, Any], name: str, wanted: list[str]) -> list[str]:
    result = found[name]
    text = " ".join(result["lines"])
    if result["code"] != 2 or result["changed"] or not all(part in text for part in wanted):
        return [f"{name}: exit {result['code']!r}, changed {result['changed']!r}, expected a refusal naming {wanted!r}: "
                f"{result['lines']!r}"]
    return []


def r9_state(result: dict[str, Any], worknode_id: str) -> tuple[Any, Any, Any, Any]:
    after = result["after"][worknode_id]
    return after.get("generation", 0), after["status"], after["request"]["status"], after["request"]["blocker_refs"]


def r9_bare(found: dict[str, Any]) -> list[str]:
    worknode_id = found["r9_full_id"]
    problems = r9_refused(found, "r9_bare", ["--handed-off needs --from-generation", "no file changed"])
    if found["r9_bare"]["links"]:
        problems.append(f"the refused run left links {found['r9_bare']['links']!r}")
    first = found["r9_first"]
    if first["code"] != 0 or first["changed"] != [worknode_id] or r9_state(first, worknode_id) != (
            1, "ready", "intake_pending", []):
        problems.append(f"--handed-off with --from-generation gives {first['lines']!r}, state "
                        f"{r9_state(first, worknode_id)!r}")
    return problems


def r9_again(found: dict[str, Any]) -> list[str]:
    worknode_id = found["r9_full_id"]
    again = found["r9_again"]
    problems = []
    if again["code"] != 0 or again["changed"] or not found["r9_again_same"]:
        problems.append(f"the same command again exits {again['code']!r}, changed {again['changed']!r}, files the same: "
                        f"{found['r9_again_same']!r}")
    if r9_state(again, worknode_id) != (1, "ready", "intake_pending", []):
        problems.append(f"after the rerun the WorkNode is {r9_state(again, worknode_id)!r}, not at generation 1 once")
    receipt = again["receipt"] or {}
    entry = (receipt.get("files") or [{}])[0]
    if receipt.get("all_already_written") is not True or receipt.get("already_written") != [worknode_id] or \
            not str(entry.get("already_written") or "").endswith(f"{worknode_id}/{again['content'][worknode_id]}.g1.json"):
        problems.append(f"the rerun's receipt is {receipt!r}")
    if not any("every WorkNode is already written by this intent" in line for line in again["lines"]):
        problems.append(f"the rerun prints {again['lines']!r}")
    history = again["after"][worknode_id]["state_history"]
    if [entry.get("state") for entry in history].count("ready") != 1:
        problems.append(f"state_history holds {[entry.get('state') for entry in history]!r}")
    return problems


def r9_crash(found: dict[str, Any]) -> list[str]:
    members = found["r9_split_members"]
    first, rerun = found["r9_split_first"], found["r9_split_rerun"]
    problems = [] if len(members) == 2 else [f"the split compile gave {members!r}"]
    if first["code"] != 0 or first["changed"] != members:
        problems.append(f"the first run gives {first['lines']!r}, changed {first['changed']!r}")
    if rerun["code"] != 0 or rerun["changed"] != members[:1]:
        problems.append(f"the rerun after the crash changed {rerun['changed']!r}, not only {members[0]}: {rerun['lines']!r}")
    for member in members:
        if r9_state(rerun, member) != (1, "ready", "intake_pending", []):
            problems.append(f"after the rerun {member} is {r9_state(rerun, member)!r}, not at generation 1")
    if rerun["content"][members[0]] != first["content"][members[0]]:
        problems.append("the rerun wrote other content for the restored member than the first run did")
    entries = {entry["worknode_id"]: entry for entry in (rerun["receipt"] or {}).get("files") or []}
    if not entries.get(members[1], {}).get("already_written") or entries.get(members[0], {}).get("already_written"):
        problems.append(f"the rerun's receipt entries are {entries!r}")
    return problems


def r9_crash_stale(found: dict[str, Any]) -> list[str]:
    members = found["r9_split_members"]
    stale = found["r9_split_stale"]
    waits = [text for entry in (stale["receipt"] or {}).get("files") or [] for item in entry.get("still_waiting", [])
             for text in item.get("missing", [])]
    wanted = f"{members[1]} cleared earlier, but its completeness_check_ref names"
    if stale["code"] != 3 or stale["changed"] or not any(wanted in text and "no longer matches" in text for text in waits):
        return [f"a cleared member whose completeness file changed gives exit {stale['code']!r}, changed "
                f"{stale['changed']!r}, waits {waits!r}"]
    if stale["links"] != found["r9_split_first"]["links"]:
        return [f"the waiting rerun changed the links: {stale['links']!r}"]
    return []


def r9_second(found: dict[str, Any]) -> list[str]:
    first, rerun, following = found["r9_second_first"], found["r9_second_rerun"], found["r9_second_next"]
    worknode_id = (first["changed"] or ["?"])[0]
    problems = []
    if first["code"] != 3 or r9_state(first, worknode_id) != (1, "blocked", "blocked", ["dac-ZE-005"]):
        problems.append(f"the first run gives {first['lines']!r}")
        return problems
    if rerun["code"] != 3 or rerun["changed"] or r9_state(rerun, worknode_id) != (1, "blocked", "blocked", ["dac-ZE-005"]):
        problems.append(f"the rerun with the old from-generation, after dac-ZE-005 gained evidence, gives "
                        f"{rerun['lines']!r}: {r9_state(rerun, worknode_id)!r}")
    if following["code"] != 0 or r9_state(following, worknode_id) != (2, "ready", "intake_pending", []):
        problems.append(f"the next intent, from generation 1, gives {following['lines']!r}: "
                        f"{r9_state(following, worknode_id)!r}")
    return problems


def r9_wrong(found: dict[str, Any]) -> list[str]:
    worknode_id = found["r9_full_id"]
    members = found["r9_split_members"]
    problems = r9_refused(found, "r9_wrong", [worknode_id, "is at generation 1", "--from-generation gives 5"])
    if not found["r9_wrong_same"]:
        problems.append("a refused run changed a file")
    problems += r9_refused(found, "r9_early_wrong", ["is at generation 0", "--from-generation gives 1"])
    problems += r9_refused(found, "r9_split_unnamed", [f"{members[1]} given with no --from-generation"])
    problems += r9_refused(found, "r9_split_stray", [f"--from-generation names {members[1]}, not given as a file"])
    return problems


def r9_early(found: dict[str, Any]) -> list[str]:
    first, again = found["r9_early_first"], found["r9_early_again"]
    worknode_id = (first["changed"] or ["?"])[0]
    problems = []
    if first["code"] != 0 or r9_state(first, worknode_id) != (0, "accepted", "request_draft", []):
        problems.append(f"--from-generation before hand-off gives {first['lines']!r}")
        return problems
    if again["code"] != 0 or again["changed"] or not found["r9_early_same"]:
        problems.append(f"the same command again gives {again['lines']!r}, changed {again['changed']!r}")
    states = [entry.get("state") for entry in again["after"][worknode_id]["state_history"]]
    if states.count("accepted") != 1:
        problems.append(f"state_history holds {states!r}, not one accepted entry")
    return problems


def r9_listing(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    row = next((line for line in lines if line.split()[3:4] == ["unblock"]), "")
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    if R9_UNBLOCK_LISTED not in row:
        problems.append(f"the unblock row is {row!r}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    return problems


R9_UNBLOCK_LISTED = ("from 0.12.0 --handed-off needs --from-generation for each WorkNode, a WorkNode whose link already "
                     "leads from that generation to its current content is left alone, any other state is refused, and a "
                     "split-group member already cleared with matching references counts as cleared")
ROUND9_CASES = [
    {"id": "handed-off-unblock-needs-from-generation",
     "source": "round 9, item 1: --handed-off without --from-generation exits 2 and writes nothing; with it the WorkNode "
               "goes to ready at generation 1",
     "compiled": r9_bare},
    {"id": "a-rerun-of-a-handed-off-unblock-changes-nothing",
     "source": "round 9, items 1 and 3: the same handed-off unblock run again exits 0, every file byte for byte the same, "
               "generation 1 once, and its receipt says every WorkNode was already written",
     "compiled": r9_again},
    {"id": "a-rerun-after-a-crash-between-split-files-writes-only-the-restored-member",
     "source": "round 9, item 2: a split pair cleared, then one member's file restored to its before bytes; the rerun "
               "writes only that member, the other counts as cleared and is left alone, and each ends at generation 1",
     "compiled": r9_crash},
    {"id": "a-cleared-member-whose-evidence-changed-keeps-the-group-waiting",
     "source": "round 9, item 2: the cleared member's completeness file changed, so the group waits, nothing is written, "
               "and the receipt names that member",
     "compiled": r9_crash_stale},
    {"id": "a-rerun-leaves-a-second-blocker-for-the-next-intent",
     "source": "round 9, item 3: a second dac- item that gains evidence after the first run is left alone by the rerun "
               "with the old from-generation, generation staying 1 (exit 3 from the 0.13.0 follow-up, R75: the unit still "
               "waits); the next intent, from generation 1, clears it",
     "compiled": r9_second},
    {"id": "a-wrong-or-missing-generation-is-refused-naming-the-worknode",
     "source": "round 9, item 1: a generation the WorkNode is not at and no link leads from is refused naming the "
               "WorkNode, its generation and the one given, before and after hand-off; so are a WorkNode without "
               "--from-generation while others have one, and a --from-generation for a WorkNode not given",
     "compiled": r9_wrong},
    {"id": "from-generation-before-hand-off-accepts-once",
     "source": "round 9, item 1: before hand-off --from-generation means the same; the status goes to accepted once, and "
               "the rerun changes nothing",
     "compiled": r9_early},
    {"id": "list-checks-prints-the-round-9-unblock-line",
     "source": "round 9, item 4: the unblock row gains the 0.12.0 sentence, and the footer says compiler 0.12.0",
     "compiled": r9_listing},
]


def skip_recorded(found: dict[str, Any]) -> list[str]:
    states = (found["receipt_a"].get("skip_registers_in"), found["receipt_b"].get("skip_registers_in"))
    return [] if states == (False, True) else [f"compile receipts record skip_registers_in {states!r}, expected (False, True)"]


def listing_complete(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name in ROUND4_CHECKS:
        if not any(line.split()[:1] == [ROUND4_LISTED.get(name, ROUND4)] and name in line.split() for line in lines):
            problems.append(f"check --list-checks has no {ROUND4_LISTED.get(name, ROUND4)} line for {name}")
    for version, name in (("0.5.0", "managing-decision-id"), ("0.6.0", "leftover-target"), ("any", "envelope")):
        if not any(line.split()[:1] == [version] and name in line.split() for line in lines):
            problems.append(f"check --list-checks has no {version} line for {name}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}, not with compiler {ROUND10}")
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
        "glob": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_GLOB},
        "shadow": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_SHADOW},
        "leaf": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_LEAF},
        "unpaused": {"crates/zeta/tests/zeta/store_checks.rs": CLOCK_UNPAUSED},
        "declared": {ZETA_LIB: "pub mod store;\n\n#[cfg(test)]\nmod store_clock;\n",
                     "crates/zeta/src/store_clock.rs": CLOCK_DECLARED},
        "registered": {"crates/zeta/src/store_clock.rs": CLOCK_DECLARED},
        "undeclared": {ZETA_LIB: "pub mod store;\n\nmod store_clock;\n",
                       "crates/zeta/src/store_clock.rs": CLOCK_DECLARED},
    }
    writes = {"declared": [ZETA_LIB, "crates/zeta/src/store_clock.rs"],
              "registered": ["crates/zeta/src/store_clock.rs"],
              "undeclared": [ZETA_LIB, "crates/zeta/src/store_clock.rs"]}
    registers = {"registered": [{"file": ZETA_LIB, "line": "#[cfg(test)]\nmod store_clock;"}]}
    for name, files in layouts.items():
        checkout = root / "checkouts" / name
        for relative, text in files.items():
            (checkout / relative).parent.mkdir(parents=True, exist_ok=True)
            (checkout / relative).write_text(text, encoding="utf-8")
        worknode = copy.deepcopy(skeleton)
        worknode["request"]["write_set_candidates"] = writes.get(name, ["crates/zeta/tests/zeta", "crates/zeta/src/store.rs"])
        if name in registers:
            worknode["registers_in"] = registers[name]
        check = worknode["acceptance_items"][0]["check"]
        check.update(check_id=ZETA_SPEED, speed={"value": 1, "unit": "s", "source": {"ref": "ZE-001", "text": "under 1 s"},
                                                 "method": "max_of_repeated_runs", "runs": 20, "host_class": "quiet"},
                     completion_command=f"cargo test -p zeta --test zeta store_checks::{ZETA_SPEED} -- --exact")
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


def r10_lines(lines: list[str], *fragments: str) -> list[str]:
    return [line for line in lines if any(fragment in line for fragment in fragments)]


def r10_joined(found: dict[str, Any]) -> list[str]:
    result = found["r10_joined"]
    problems = []
    if result["code"] != 0 or len(result["changed"]) != 1:
        problems.append(f"unblock of the gated content gives {result['lines']!r}")
    if found["r10_joined_bind"][0] != 0:
        problems.append(f"the dispatch bind at the unblocked content gives {found['r10_joined_bind']!r}")
    held = r10_lines(found["r10_joined_dispatch"] or [], "binding receipt", "deferred", "referee", "completeness",
                     "split group")
    if found["r10_joined_dispatch"] is not None and held:
        problems.append(f"--for-dispatch at the unblocked content refuses the joined evidence: {held!r}")
    return problems


def r10_twin(found: dict[str, Any]) -> list[str]:
    result = found["r10_twin"]
    waits = [text for entry in (result["receipt"] or {}).get("files") or [] for item in entry.get("still_waiting", [])
             for text in item.get("missing", [])]
    problems = []
    if result["code"] != 3 or result["changed"] or not any("--gate" in text or "gate" in text for text in waits):
        problems.append(f"unblock after a run was appended to provenance.runs gives exit {result['code']!r}, changed "
                        f"{result['changed']!r}, waits {waits!r}")
    if not r10_lines(found["r10_twin_gate"], "no gate binding receipt"):
        problems.append(f"--for-gate passes content the gate never judged: {found['r10_twin_gate']!r}")
    return problems


def r10_crash(found: dict[str, Any]) -> list[str]:
    first, rerun, unlinked = found["r10_crash_first"], found["r10_crash_rerun"], found["r10_crash_unlinked"]
    worknode_id = (first["changed"] or ["?"])[0]
    problems = []
    if first["code"] != 0 or r9_state(first, worknode_id) != (1, "ready", "intake_pending", []):
        problems.append(f"the first run gives {first['lines']!r}")
    if rerun["code"] != 0 or rerun["changed"] != [worknode_id] or r9_state(rerun, worknode_id) != (
            1, "ready", "intake_pending", []) or rerun["content"] != first["content"] or rerun["links"] != first["links"]:
        problems.append(f"the rerun after a crash between the link and the WorkNode gives {rerun['lines']!r}, "
                        f"{r9_state(rerun, worknode_id)!r}, links {rerun['links']!r}")
    receipt = unlinked["receipt"] or {}
    if unlinked["code"] != 2 or unlinked["changed"] or receipt.get("exit") != 2 or "no unblock link" not in str(
            receipt.get("refused")):
        problems.append(f"a WorkNode past its generation with no link gives exit {unlinked['code']!r}, changed "
                        f"{unlinked['changed']!r}, receipt {receipt!r}")
    return problems


def r10_split(found: dict[str, Any]) -> list[str]:
    members = found["r10_split_members"]
    problems = []
    if found["r10_split_first"]["code"] != 0 or found["r10_split_first"]["changed"] != members:
        problems.append(f"the first split run gives {found['r10_split_first']['lines']!r}")
    if not r10_lines(found["r10_split_half"], f"{members[0]} of its split group still hold dac-ZE-005"):
        problems.append(f"--for-dispatch passes a written member while the other holds dac-ZE-005: "
                        f"{r10_lines(found['r10_split_half'], 'split group')!r}")
    if not r10_lines(found["r10_split_unread"], f"{members[0]} of its split group cannot be read"):
        problems.append(f"--for-dispatch passes a member whose split partner is not given: "
                        f"{r10_lines(found['r10_split_unread'], 'split group')!r}")
    if found["r10_split_rerun"]["code"] != 0 or found["r10_split_rerun"]["changed"] != members[:1]:
        problems.append(f"the rerun gives {found['r10_split_rerun']['lines']!r}")
    held = r10_lines(found["r10_split_after"], "split group")
    if held:
        problems.append(f"--for-dispatch still refuses after the rerun wrote the other member: {held!r}")
    return problems


def r10_outcomes(found: dict[str, Any]) -> list[str]:
    members = found["r9_split_members"]
    stale = (found["r9_split_stale"]["receipt"] or {})
    outcomes = {entry["worknode_id"]: entry for entry in stale.get("outcomes") or []}
    problems = []
    if stale.get("exit") != 3 or outcomes.get(members[1], {}).get("outcome") != "already_written":
        problems.append(f"the waiting rerun's receipt has exit {stale.get('exit')!r} and outcomes {outcomes!r}")
    waiting = outcomes.get(members[0], {})
    if waiting.get("outcome") != "waiting" or not any(
            entry.get("plan_unit_id") == "ZE-005" and entry.get("member") == members[1]
            and "cleared earlier" in str(entry.get("reason")) for entry in waiting.get("waiting") or []):
        problems.append(f"the waiting member's outcome is {waiting!r}")
    rerun = found["r9_split_rerun"]["receipt"] or {}
    written = {entry["worknode_id"]: entry["outcome"] for entry in rerun.get("outcomes") or []}
    if rerun.get("exit") != 0 or written != {members[0]: "written", members[1]: "already_written"}:
        problems.append(f"the completing rerun's receipt has exit {rerun.get('exit')!r} and outcomes {written!r}")
    missing = found["r8_unblock_unbound"]
    if missing["code"] != 3 or (missing["receipt"] or {}).get("exit") != 3:
        problems.append(f"missing evidence gives exit {missing['code']!r}")
    if found["r9_second_next"]["code"] != 0:
        problems.append(f"the later intent gives exit {found['r9_second_next']['code']!r}")
    refused = found["r9_wrong"]
    if refused["code"] != 2 or (refused["receipt"] or {}).get("exit") != 2 or not found["r9_wrong_same"]:
        problems.append(f"a refused run gives exit {refused['code']!r}, receipt {refused['receipt']!r}")
    return problems


def r10_handed(found: dict[str, Any]) -> list[str]:
    problems_found, notes = found["r10_handed_check"]
    held = r10_lines(problems_found + notes, "state_history", "dac-ZE-004", "blocker_refs", "wake")
    problems = []
    if found["r10_handed_status"] != "blocked" or held:
        problems.append(f"a handed-off blocked WorkNode (status {found['r10_handed_status']!r}) gives {held!r}")
    result = found["r10_handed_unblock"]
    if result["code"] != 0 or r9_state(result, found["r10_handed_id"]) != (1, "ready", "intake_pending", []):
        problems.append(f"the later unblock --handed-off gives {result['lines']!r}")
    return problems


def r10_reuse(found: dict[str, Any]) -> list[str]:
    problems = [f"{test_id} is not found: {trouble}" for test_id, trouble in found["r10_reuse_found"].items() if trouble]
    problems += [f"{test_id} gives {found['r10_reuse_refused'][test_id]!r}, not {wanted!r}"
                 for test_id, wanted in R10_REUSE_REFUSED.items()
                 if wanted not in str(found["r10_reuse_refused"][test_id])]
    return problems


def r10_uses(found: dict[str, Any]) -> list[str]:
    got = found["r10_uses"]
    wanted = {"pub_fn": "WN-P-007", "pub_use": "WN-P-005", "as_alias": "WN-P-006", "prerequisite": "WN-P-001",
              "told_apart": "WN-P-004", "provides_only": "base", "base": "base", "base_alias": "base"}
    problems = [f"uses {name} resolves to {got[name]!r}, not {provider}" for name, provider in wanted.items()
                if got[name] != [provider, None]]
    for name, fragment in (("neither", "no prerequisite provides it and the base does not have it"),
                           ("not_told_apart", "each declare it public in their interface, and none of them hold"),
                           ("worknode_id_from", "each declare it public in their interface, and none of them hold"),
                           ("unread", "prerequisites WN-P-404 have neither a --worknodes file nor a skeleton beside "
                                      "a WorkGraph receipt")):
        if got[name][0] is not None or fragment not in str(got[name][1]):
            problems.append(f"uses {name} gives {got[name]!r}")
    return problems


def r10b_uses_differ(found: dict[str, Any]) -> list[str]:
    if found.get("r8_bind_commit") is None:
        return []
    entry = found["r10b_uses_differ"]
    problems = []
    gate = [use.get("provider") for receipt in entry["gate_receipts"] for use in receipt.get("uses", [])]
    if entry["gate"][0] != 0 or gate != ["WN-P-001"]:
        problems.append(f"bind before the gate gives {entry['gate']!r}, providers {gate!r}")
    if entry["dispatch"][0] != 2 or entry["dispatch_tree"] or not any(
            "the provider is WN-P-004 at dispatch, but the gate's binding receipt" in line and "names WN-P-001" in line
            for line in entry["dispatch"][1]):
        problems.append(f"bind at dispatch with another provider gives {entry['dispatch']!r}, wrote "
                        f"{entry['dispatch_tree']!r}")
    return problems


def r10b_eta(found: dict[str, Any]) -> list[str]:
    entry = found["r10b_eta"]
    problems = []
    if not entry["context_only"]:
        problems.append("ET-002 is not context-only in the Eta index")
    if entry["held_context_only"]:
        problems.append(f"a held entry on the context-only ET-002 gives {entry['held_context_only']!r}")
    if not any("a held entry, but ET-003 is neither a source unit" in line for line in entry["held_built"]):
        problems.append(f"a held entry on the built ET-003 gives {entry['held_built']!r}")
    return problems


def r10b_reach_bind(found: dict[str, Any]) -> list[str]:
    if found.get("r10b_reach_commit") is None:
        return ["git is missing, so the reaches bind fixtures have no base commit"]
    entry, commit = found["r10b_reach_bind"], found["r10b_reach_commit"]
    problems = []

    def rules(name: str) -> list[dict[str, Any]]:
        return [surface for receipt in entry[name]["receipts"] for surface in receipt.get("surfaces", [])
                if surface.get("surface") == "reached_rule"]

    def owner_gaps(name: str) -> list[Any]:
        return [gap.get("missing_build") for receipt in entry[name]["receipts"]
                for gap in receipt.get("owner_build_gaps") or []]

    landed = rules("landed")
    if entry["landed"]["run"][0] != 0 or [rule.get("enforcers") for rule in landed] != [
            [{"worknode_id": "WN-P-001", "commit": "e" * 40}]] or owner_gaps("landed"):
        problems.append(f"bind with the enforcer landed gives {entry['landed']['run']!r}, rules {landed!r}")
    verdicts = {name: [receipt.get("verdict") for receipt in entry[name]["receipts"]] for name in ("unlanded", "lonely")}
    if entry["unlanded"]["run"][0] != 0 or owner_gaps("unlanded")[:1] != [["WN-P-001"]] or "gap" in verdicts["unlanded"]:
        problems.append(f"bind with the enforcer not landed gives {entry['unlanded']['run']!r}, owner-build gaps "
                        f"{owner_gaps('unlanded')!r}, verdicts {verdicts['unlanded']!r}, test gaps "
                        f"{[receipt.get('gaps') for receipt in entry['unlanded']['receipts']]!r}")
    if entry["lonely"]["run"][0] != 0 or "gap" in verdicts["lonely"] or \
            owner_gaps("lonely")[:1] != ["no enforcer in the WorkGraph or the files given"]:
        problems.append(f"bind with no enforcer gives {entry['lonely']['run']!r}, owner-build gaps {owner_gaps('lonely')!r}")
    moduled = rules("moduled")
    if entry["moduled"]["run"][0] != 0 or [(rule.get("route"), rule.get("commit")) for rule in moduled] != [("base", commit)]:
        problems.append(f"bind with a resolving base_module gives {entry['moduled']['run']!r}, rules {moduled!r}")
    if entry["missing"]["run"][0] != 2 or entry["missing"]["receipts"] or not any(
            "base_module zeta::absent: the base has neither crates/zeta/src/absent.rs" in line
            for line in entry["missing"]["run"][1]):
        problems.append(f"bind with a missing base_module gives {entry['missing']['run']!r}")
    claimed = [row for receipt in entry["claimed"]["receipts"] for row in receipt.get("surfaces", [])
               if row.get("surface") == "reached_rule"]
    if entry["claimed"]["run"][0] != 0 or [(row.get("route"), row.get("base_module"), [
            enforcer.get("worknode_id") for enforcer in row.get("enforcers") or []]) for row in claimed] != [
            ("base_and_enforcer_builds", "zeta::store", ["WN-P-001"])]:
        problems.append(f"bind with base_module beside an enforcer, while the base holds the module, gives "
                        f"{entry['claimed']['run']!r}, rules {claimed!r}")
    gaps = [gap for receipt in entry["unchecked"]["receipts"] for gap in receipt.get("gaps", [])]
    if entry["unchecked"]["run"][0] != 0 or [receipt.get("verdict") for receipt in entry["unchecked"]["receipts"]] != [
            "gap"] or not any("no check of this WorkNode tests the rule" in str(gap.get("missing")) for gap in gaps):
        problems.append(f"bind of a held rule with no check gives {entry['unchecked']['run']!r}, gaps {gaps!r}")
    return problems


def r10b_no_edge(found: dict[str, Any]) -> list[str]:
    result = found["r10b_rc_reach"]
    problems = []
    if result["code"] != 0 or "reaches_edges_added" in (result["receipt"] or {}):
        problems.append(f"recompile of two WorkNodes reaching each other gives {result['lines']!r}")
    for worknode_id, document in result["after"].items():
        before = result["before"][worknode_id]["request"]["ordering"].get("depends_on")
        if document["request"]["ordering"].get("depends_on") != before:
            problems.append(f"recompile changed {worknode_id}'s depends_on from {before!r} to "
                            f"{document['request']['ordering'].get('depends_on')!r}")
    return problems


def r10_criteria(found: dict[str, Any]) -> list[str]:
    problems = []
    gaps = [gap for receipt in found["r10_criteria_gap_receipts"] for gap in receipt.get("gaps", [])]
    if not any("deferral_criteria" in str(gap.get("missing")) for gap in gaps):
        problems.append(f"bind with one of two criteria named gives gaps {gaps!r}")
    one = found["r10_criteria_one"]
    waits = [text for entry in (one["receipt"] or {}).get("files") or [] for item in entry.get("still_waiting", [])
             for text in item.get("missing", [])]
    if one["code"] != 3 or one["changed"] or not any("test gaps" in text for text in waits):
        problems.append(f"unblock with a criterion gap gives exit {one['code']!r}, waits {waits!r}")
    both = found["r10_criteria_both"]
    if both["code"] != 0 or len(both["changed"]) != 1:
        problems.append(f"unblock with both criteria bound gives {both['lines']!r}")
    return problems


def r10_journeys(found: dict[str, Any]) -> list[str]:
    problems = []
    refused = found["r10_compile_phase"]
    if not refused.get("refused") or "phase" not in refused["refused"] or refused.get("files"):
        problems.append(f"compile with a phase-breaking journey gives {refused!r}")
    later = found["r10_compile_later"]
    if any("build_phase" not in entry for entry in later.get("worknodes", [])):
        problems.append("a compile receipt entry lacks build_phase")
    files = ((found["r7_rc_binding"]["receipt"] or {}).get("files") or [{}])
    if "build_phase" not in files[0]:
        problems.append(f"the recompile receipt's file entry lacks build_phase: {files[0]!r}")
    return problems


def r10b_rows(result: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {f"{entry['worknode_id']} {row['plan_unit_id']}": row for entry in (result["receipt"] or {}).get("outcomes") or []
            for row in entry.get("units") or []}


def r10b_unblock_units(found: dict[str, Any]) -> list[str]:
    chain_id = found["r10b_chain_id"]
    problems = []
    none = found["r10b_none"]
    rows = r10b_rows(none)
    if none["code"] != 3 or none["changed"] or none["links"] or {key: row["state"] for key, row in rows.items()} != {
            f"{chain_id} ZE-004": "waiting", f"{chain_id} ZE-005": "waiting"}:
        problems.append(f"a WorkNode with no unit cleared gives exit {none['code']!r}, changed {none['changed']!r}, units "
                        f"{rows!r}")
    one = found["r10b_one"]
    rows = r10b_rows(one)
    cleared, waiting = rows.get(f"{chain_id} ZE-004") or {}, rows.get(f"{chain_id} ZE-005") or {}
    if one["code"] != 3 or one["changed"] != [chain_id] or cleared.get("state") != "cleared" or cleared.get("when") != "now" \
            or waiting.get("state") != "waiting" or not all(reason.get("member") and reason.get("reason")
                                                            for reason in waiting.get("waiting") or [{}]):
        problems.append(f"one unit cleared and one waiting gives exit {one['code']!r}, changed {one['changed']!r}, units "
                        f"{rows!r}")
    if not any("a deferred unit still waits" in line and f"{chain_id} ZE-005" in line and "(exit 3)" in line
               for line in one["lines"]):
        problems.append(f"the waiting run prints {one['lines']!r}")
    after = one["after"][chain_id]
    if after["request"]["blocker_refs"] != ["dac-ZE-005"] or after["status"] == "accepted":
        problems.append(f"after one unit cleared the WorkNode is {after['status']!r} with {after['request']['blocker_refs']!r}")
    holder = found["r10b_pair_holder"]
    pair = found["r10b_pair"]
    rows = r10b_rows(pair)
    written, held = holder.get("ZE-004"), holder.get("ZE-005")
    if pair["code"] != 3 or pair["changed"] != [written] or rows.get(f"{written} ZE-004", {}).get("state") != "cleared" \
            or rows.get(f"{held} ZE-005", {}).get("state") != "waiting":
        problems.append(f"one WorkNode cleared and written while another waits gives exit {pair['code']!r}, changed "
                        f"{pair['changed']!r}, units {rows!r}")
    elif pair["after"][written]["status"] != "accepted":
        problems.append(f"the WorkNode whose every unit cleared is {pair['after'][written]['status']!r}, not accepted")
    if (pair["receipt"] or {}).get("exit") != 3:
        problems.append(f"the receipt's exit is {(pair['receipt'] or {}).get('exit')!r}")
    return problems


def r10b_unblock_criteria(found: dict[str, Any]) -> list[str]:
    members = found["r10b_differ_members"]
    differ = found["r10b_differ"]
    problems = []
    text = " ".join(differ["lines"])
    if len(members) != 2 or differ["code"] != 2 or differ["changed"] or differ["links"] or not all(
            part in text for part in (f"split group {', '.join(members)} of ZE-005", "hold different criteria",
                                      "no file changed")):
        problems.append(f"split members with different criteria give exit {differ['code']!r}, changed "
                        f"{differ['changed']!r}: {differ['lines']!r}")
    if (differ["receipt"] or {}).get("exit") != 2 or "hold different criteria" not in str((differ["receipt"] or {}).get(
            "refused")):
        problems.append(f"the refusal's receipt is {differ['receipt']!r}")
    wanted = f"{members[0]}: deferred ZE-005: its criteria"
    if not any(wanted in problem and members[1] in problem and "every member's entry holds the unit's whole criteria"
               in problem for problem in found["r10b_differ_check"]):
        problems.append(f"deferral-criteria with the set's files gives {found['r10b_differ_check']!r}")
    if any("differ from the entries of split members" in problem for problem in found["r10b_differ_alone"]):
        problems.append(f"deferral-criteria without the set's files gives {found['r10b_differ_alone']!r}")
    pair = found["r10b_two_members"]
    unnamed = found["r10b_two_unnamed"]
    result = unnamed["unblock"]
    rows = r10b_rows(result)
    reasons = [reason for row in rows.values() for reason in row.get("waiting") or []]
    if result["code"] != 3 or result["changed"] or not any(
            reason.get("criterion") == 2 and "criterion 2 (The sweep logs each removal.) is named by no member's "
            "deferral_criteria" in reason.get("reason", "") and reason.get("member") == ", ".join(pair) for reason in reasons):
        problems.append(f"a criterion no member names gives exit {result['code']!r}, changed {result['changed']!r}, "
                        f"waits {reasons!r}")
    for name in ("r10b_two_unnamed", "r10b_two_named"):
        bound = found[name]["bound"]
        if bound[0] != 0:
            problems.append(f"{name}: bind on the split members exits {bound[0]!r}: {bound[1]!r}")
        for member, receipts in found[name]["receipts"].items():
            surfaces = [surface for receipt in receipts for surface in receipt.get("surfaces") or []
                        if surface.get("surface") == "deferred"]
            gaps = [gap for receipt in receipts for gap in receipt.get("gaps") or [] if "criterion" in str(gap.get("surface"))]
            if not surfaces or any(surface.get("split_group") != pair for surface in surfaces) or gaps:
                problems.append(f"{name}: {member}'s binding receipts give surfaces {surfaces!r}, criterion gaps {gaps!r}")
    named = found["r10b_two_named"]
    found_named = {member: [surface.get("named_criteria") for receipt in receipts for surface in receipt.get("surfaces") or []
                            if surface.get("surface") == "deferred"] for member, receipts in named["receipts"].items()}
    if found_named != {pair[0]: [[1]], pair[1]: [[2]]}:
        problems.append(f"the bind receipts record named_criteria {found_named!r}")
    result = named["unblock"]
    if result["code"] != 0 or result["changed"] != pair or any(row["state"] != "cleared" for row in r10b_rows(result).values()):
        problems.append(f"each criterion named by some member gives exit {result['code']!r}, changed {result['changed']!r}: "
                        f"{result['lines']!r}")
    return problems


def r10b_journeys(found: dict[str, Any]) -> list[str]:
    problems = []
    skeleton = found["r10b_skeleton_phase"]
    if skeleton["run"][0] != 2 or skeleton["files"] or not any(
            "skeleton refused" in line and "journey J-k" in line and "no file is written" in line
            for line in skeleton["run"][1]):
        problems.append(f"skeleton with a phase-breaking journey gives {skeleton['run']!r}, files {skeleton['files']!r}")
    result = found["r10b_recompile_phase"]
    if result["code"] != 2 or not result["unchanged"] or result["receipt"] is not None or not any(
            "recompile refused" in line and "journey J-late" in line and "no file changed" in line
            for line in result["lines"]):
        problems.append(f"recompile with a phase-breaking journey gives {result['code']!r} {result['lines']!r}, unchanged "
                        f"{result['unchanged']!r}")
    return problems


def r10_membership(found: dict[str, Any]) -> list[str]:
    problems = []
    same = next(iter(found["r10_membership_same"]["after"].values()))
    same_gaps = membership_gaps(same)
    if found["r10_membership_same"]["code"] != 0 or len(same_gaps) != 1 or any(
            value.get("disposition") != "managing_decision" for value in same_gaps.values()):
        problems.append(f"a recompile of the same transition adds {same_gaps!r}")
    other = next(iter(found["r10_membership_other"]["after"].values()))
    other_gaps = membership_gaps(other)
    added = [key for key, value in other_gaps.items() if value.get("disposition") == "open_gap"]
    if found["r10_membership_other"]["code"] != 0 or len(other_gaps) != 2 or len(added) != 1 or \
            added[0] != "ZE-002|unsettled_detail|t3 membership agent-runtime tagged -> gated in storage":
        problems.append(f"a recompile of another transition gives {sorted(other_gaps)!r}")
    older = next(iter(found["r10_membership_older"]["after"].values()))
    if found["r10_membership_older"]["code"] != 0 or membership_gaps(older):
        problems.append(f"a 0.12.0 finding settling the same gap key is asked again: {sorted(membership_gaps(older))!r}")
    return problems


def r10_plan_check_cli(found: dict[str, Any]) -> list[str]:
    if not found.get("r10_plans_head"):
        return []
    entry = found["r10_plan_check"]
    head, sha = found["r10_plans_head"], entry["content"]
    (passed, _), (failed, _), (refused, refused_lines) = entry["runs"]
    problems = []
    if passed != 0 or entry["trees"]["out-pass"] != [f"plan-check/WN-P-001/{sha}@{head}.json"]:
        problems.append(f"plan-check of a passing check exits {passed!r} and wrote {entry['trees']['out-pass']!r}")
    receipt = (entry["receipts"]["out-pass"] or [{}])[0]
    if receipt.get("passed") is not True or [check.get("passed") for check in receipt.get("checks", [])] != [True]:
        problems.append(f"the plan-check receipt is {receipt!r}")
    if failed != 3 or len(entry["trees"]["out-fail"]) != 1:
        problems.append(f"plan-check of a failing check exits {failed!r} and wrote {entry['trees']['out-fail']!r}")
    if refused != 2 or entry["trees"]["out-refused"] or not any("has no plan_text check" in line for line in refused_lines):
        problems.append(f"plan-check with a WorkNode lacking plan_text gives {refused!r}: {refused_lines!r}")
    return problems


def r10_plan_binding(found: dict[str, Any]) -> list[str]:
    problems = []
    result = found["r10_rc_plan"]
    after = result["after"].get("WN-P-001", {})
    ids = after.get("request", {}).get("test_binding", {}).get("generated_test_ids")
    if result["code"] != 0 or "zeta_plan_keeps_once" in (ids or []) or not ids:
        problems.append(f"recompile gives {result['lines']!r} and generated_test_ids {ids!r}")
    code, lines = found["r10_plan_bind"]["run"]
    surfaces = [surface for receipt in found["r10_plan_bind"]["receipts"] for surface in receipt.get("surfaces", [])
                if surface.get("surface") == "plan_text"]
    if code != 0 or [(surface.get("check_id"), surface.get("route")) for surface in surfaces] != [
            ("zeta_plan_keeps_once", "plan_check_receipt")]:
        problems.append(f"bind of a plan-only WorkNode gives {lines!r}, plan surfaces {surfaces!r}")
    return problems


def r10_listing(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    def row_of(name: str) -> str:
        return next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")

    rows = {name: row_of(name) for name in R10_NEW_CHECKS + R10_CHANGED_CHECKS}
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name in R10_NEW_CHECKS:
        if not rows[name]:
            problems.append(f"--list-checks has no row for {name}")
    for name in R10_CHANGED_CHECKS:
        if "0.13.0" not in rows.get(name, ""):
            problems.append(f"the {name} row does not say what changes from 0.13.0: {rows.get(name)!r}")
    if not re.search(r"every run\s+--for-gate, --for-dispatch\s+share-chain\s", rows["share-chain"]):
        problems.append(f"the share-chain row does not print its hand-off binding: {rows.get('share-chain')!r}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    return problems


def r10b_listing(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10B_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}: {flat!r}")
    if "reaches rule's owner WorkNode to request.ordering.depends_on" in " ".join(" ".join(lines).split()):
        problems.append("the recompile-order row keeps its withdrawn 0.13.0 clause")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    return problems


R10C_ZETA_SCHEMAS = {"Plans/zeta.schema.json": {"properties": {"id": {"type": "string"}, "a#b": {"type": "string"},
                                                                 "x/y": {"properties": {"t~n": {"type": "string"}}}}},
                     "Plans/zeta rows.schema.json": {"properties": {"id": {"type": "string"}}}}
R10B_LISTED = {
    "reaches-form": ["side held (its rules may be empty) or side outside with rules, or not_reached with a reason",
                     "schema:Plans/<path>#<JSON pointer> with # raw only after the path and %23 anywhere else",
                     "a held entry names a source unit of the WorkNode or a never-built unit",
                     "an outside rule's checks are stays checks", "base_module sits only on an outside entry",
                     "one rule held by two WorkNodes of the set is refused, naming both"],
    "reaches-listed": ["that is neither a source unit of a WorkNode of the set nor claimed by a held entry in the set "
                       "(outside)", "reaches (held)", "the walks are cached",
                       "a WorkGraph WorkNode with neither file is refused on the hand-off runs, naming it"],
    "bind": ["the prerequisite whose file has an interface line declaring the name public as interface-form reads it",
             "the one whose write set holds the module file from names", "provides is never read as names",
             "a provider that differs from the gate's receipt (the newest: highest generation, then highest number) is "
             "refused",
             "has an owner-build gap (block_completion", "never making the verdict gap",
             "a not_reached entry is recorded with its reason and binds nothing",
             "a criterion with none a test gap unless the entry's unit is in a split group"],
    "bind-receipt": ["owner-build gaps, listed apart, and the deferred_checks a dispatch receipt lists never refuse "
                     "either run"],
    "recompile-order": ["reaches adds no edge and no cycle check counts it"],
    "unblock": ["a WorkNode none of whose units cleared is not written, and one that cleared a unit is written even while "
                "another waits",
                "exits 0 only when every deferred unit of the intent's WorkNodes is cleared (now or before), 3 when any "
                "unit waits, even when every WorkNode that cleared a unit was written",
                "the run receipt recording the refusal", "as cleared (now or before) or waiting, with member and reason",
                "split members whose deferred entries hold different criteria are refused",
                "a criterion is named by no member's deferral_criteria, naming it"],
    "deferral-criteria": ["split members whose deferred entries for one unit hold different criteria are refused"],
    "fixture-source": ["whatever source.plan_head and provenance.plan_head say",
                       "a changed file is refused, naming the fixture and both hashes"]}
R10C_RULE_KEY = ("^(schema:Plans/([A-Za-z0-9_./~:@$-]|%[0-9A-F]{2})+#(/([A-Za-z0-9_.~:@$-]|%[0-9A-F]{2})*)*"
                 "|(failure|criterion):([A-Za-z0-9_./~:@$-]|%[0-9A-F]{2})+)(?!\\n)$")
R10C_VIA = {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"$ref": "#/$defs/unit_id"}}
R10C_REACH_DEFS = {
    "unit_id": {"type": "string", "pattern": "^[A-Za-z0-9][A-Za-z0-9_.-]*-[0-9A-Za-z]+(?!\\n)$"},
    "reach": {"type": "object", "oneOf": [
        {"type": "object", "additionalProperties": False, "required": ["contract_unit_id", "via", "side", "rules"],
         "properties": {"contract_unit_id": {"$ref": "#/$defs/unit_id"}, "via": R10C_VIA, "side": {"const": "held"},
                        "rules": {"type": "array", "items": {"$ref": "#/$defs/reach_rule"}}}},
        {"type": "object", "additionalProperties": False, "required": ["contract_unit_id", "via", "side", "rules"],
         "properties": {"contract_unit_id": {"$ref": "#/$defs/unit_id"}, "via": R10C_VIA, "side": {"const": "outside"},
                        "rules": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/reach_rule"}},
                        "base_module": {"type": "string",
                                        "pattern": "^[a-z_][a-z0-9_]*(::[a-z_][a-z0-9_]*)*(?!\\n)$"}}},
        {"type": "object", "additionalProperties": False, "required": ["contract_unit_id", "via", "not_reached"],
         "properties": {"contract_unit_id": {"$ref": "#/$defs/unit_id"}, "via": R10C_VIA,
                        "not_reached": {"type": "string", "minLength": 1}}}]},
    "reach_rule": {"type": "object", "additionalProperties": False, "required": ["rule", "check_ids"],
                   "properties": {"rule": {"type": "string", "pattern": R10C_RULE_KEY},
                                  "check_ids": {"type": "array", "uniqueItems": True,
                                                "items": {"type": "string", "pattern": "^[a-z0-9_]+(?!\\n)$"}}}}}
NU_DOC = "Plans/Nu.md"
NU_UNITS = {
    "NU-001": ("Nu panel", "The Nu panel follows NU-002, keeps NU-003 answered and uses the GL-001 term.",
               ["The Nu panel opens on a click."], {}),
    "NU-002": ("Nu payload", "The Nu payload fixes what a click carries.", ["A Nu payload holds one record id."],
               {"node_compile_hint": {"mode": "payload_definition"}}),
    "NU-003": ("Nu old route", "The old Nu route stays answered for old links.", ["An old Nu link still opens the Nu panel."],
               {"unit_type": "compatibility_disposition"}),
    "NU-004": ("Nu export", "The Nu export writes the records NU-005 keeps.", ["A Nu export writes one file."], {}),
    "NU-005": ("Nu store", "The Nu store keeps each record once.", ["A Nu record is stored once."], {}),
    "NU-006": ("Nu reader", "The Nu reader reads through NU-002 and hands old records to NU-007.",
               ["The Nu reader returns every record."], {}),
    "NU-007": ("Nu archive", "The Nu archive keeps old records.", ["The Nu archive keeps a record for a year."], {}),
}
NU_GLOSSARY_DOC = "Plans/Glossary.md"
NU_GLOSSARY = {"GL-001": ("Nu record", "A Nu record is one stored panel state.", ["The glossary defines a Nu record."], {})}
NU_SCOPE = {"compile_id": "pc-nu", "set": "N", "layout": {}, "limits": {"max_items": 2},
            "parts": [{"part_id": f"n{number}", "kind": "core", "one_group": True, "select": {"units": [unit_id]}}
                      for number, unit_id in enumerate(["NU-001", "NU-002", "NU-004", "NU-005", "NU-006"], 1)]}
NU_SOURCES = {"WN-N-001": ["NU-001"], "WN-N-002": ["NU-004"], "WN-N-003": ["NU-005"], "WN-N-004": ["NU-006"]}
NU_MARKS = {
    "WN-N-001": ["### GL-001 (Glossary.md, requirement, criteria real) [never built: governance document]",
                 "### NU-002 (Nu.md, requirement, criteria real) [never built: contract only]",
                 "### NU-003 (Nu.md, compatibility_disposition, criteria real) [never built: compatibility disposition]"],
    "WN-N-002": ["### NU-005 (Nu.md, requirement, criteria real) [built by WN-N-003]"],
    "WN-N-003": ["### NU-004 (Nu.md, requirement, criteria real) [built by WN-N-002]"],
    "WN-N-004": ["### NU-002 (Nu.md, requirement, criteria real) [never built: contract only]",
                 "### NU-007 (Nu.md, requirement, criteria real) [buildable: no WorkNode yet]"]}
NU_OLD_DIGESTS = {"WN-N-001": "9fb55d8f8a66b3ed6f11e20840a8984404dbe740a03cf3e25e190a371fbd0b83",
                  "WN-N-002": "85417866d20d7b407fa5d55f844ff9f3a3edd7e22cde0839bbe697aa4fef382e",
                  "WN-N-003": "f866795e6324bf17c12675a6a3ebce6b153caf16086b3cdf7a97c97e6fcf4a2b",
                  "WN-N-004": "10cfa02e9b324bfa03bfb94dac56d30eceb1244fe3e72a9c1547c21b89f0e705"}
NU_MARK_WORDS = ("[never built:", "[buildable:")
R10C_KEYS_PASS = {"resolves": "schema:Plans/zeta.schema.json#/properties/id",
                  "hash_encoded": "schema:Plans/zeta.schema.json#/properties/a%23b",
                  "escaped_tokens": "schema:Plans/zeta.schema.json#/properties/x~1y/properties/t~0n",
                  "encoded_path": "schema:Plans/zeta%20rows.schema.json#/properties/id"}
R10C_KEYS_REFUSED = {
    "hash_raw": ("schema:Plans/zeta.schema.json#/properties/a#b", "is not schema:Plans/<schema file path>#<JSON pointer>"),
    "lower_hex": ("failure:store%2ffull", "is not failure: or criterion: followed by"),
    "bare_percent": ("failure:store_100%", "is not failure: or criterion: followed by"),
    "missing_file": ("schema:Plans/absent.schema.json#/properties/id",
                     "names Plans/absent.schema.json, which is not a file at --root"),
    "dot_dot": ("schema:Plans/../zeta.schema.json#/properties/id",
                "names Plans/../zeta.schema.json, which is not a file under Plans/ without a . or .. segment"),
    "unresolved": ("schema:Plans/zeta.schema.json#/properties/absent",
                   "has a pointer /properties/absent that does not resolve in Plans/zeta.schema.json (no 'absent' there)")}
R10C_INTERFACE_PASS = [
    "pub fn open_store() -> Store", "pub const fn limit() -> usize", "pub async fn sync_all()",
    "pub unsafe fn raw_read(pointer: *const u8) -> u8", 'pub extern "C" fn nu_entry()', "pub(crate) fn helper()",
    "pub(in crate::nu) fn scoped()", "pub struct Record { pub id: u64 }", "pub enum State { Open, Closed }",
    "pub union Raw { a: u32, b: f32 }", "pub trait Reader { fn read(&self); }", "pub type RecordId = u64;",
    "pub const LIMIT: usize = 8;", 'pub static NAME: &str = "nu";', "pub mod archive", "pub use crate::store::Record;",
    "pub use crate::store::{Record, State};", "pub use crate::store::Record as Stored;",
    "impl Store { pub fn open() -> Self }", "nu::store: pub fn keep(record: Record)"]
R10C_INTERFACE_REFUSED = ["zeta::store::RecordId", "Stores each record once and returns its id."]
R10C_INTERFACE_SENTENCE = "interface line 1 ('Stores each record once and returns its id.') holds no public declaration"
R10C_NU_UNCLAIMED = ("reaches-listed: never-built unit NU-002 [never built: contract only] has 1 live criteria, and no held "
                     "entry in set N or the WorkGraph claims it; reached by WN-N-001, WN-N-004; the WorkGraph receipt's "
                     "context_only.NU-002.carried_by: WN-N-001, WN-N-004")
R10C_NU_UNCLAIMED_BARE = ("reaches-listed: never-built unit NU-002 [never built: contract only] has 1 live criteria, and "
                          "no held entry in set N or the WorkGraph claims it; reached by WN-N-001, WN-N-004; no "
                          "--workgraph receipt is given, so its context_only.NU-002.carried_by is not read")
R10C_COMPAT_UNCLAIMED = ("reaches-listed: never-built unit NU-003 [never built: compatibility disposition] has 1 live "
                         "criteria, and no held entry in set N or the WorkGraph claims it; reached by WN-N-001")
R10C_GLOSSARY_UNCLAIMED = ("reaches-listed: never-built unit GL-001 [never built: governance document] has 1 live "
                           "criteria, and no held entry in set N or the WorkGraph claims it; reached by WN-N-001")
R10C_LISTED = {
    "reaches-form": ["a held entry names a source unit of the WorkNode or a never-built unit (a live unit no WorkNode "
                     "builds: a contract-only unit, a compatibility disposition or a governance-document unit)",
                     "a schema: key resolves at --root", "with no . or .. segment that parses as JSON",
                     "an outside entry for a contract unit a WorkNode of the set holds whole as a source unit (unit_parts "
                     "whole, read from its file) is refused, held and outside entries for one contract stand side by side"],
    "reaches-listed": ["naming each unit's kind as the packet marks it (built by WN-..., buildable: no WorkNode yet, or "
                       "never built: contract only, compatibility disposition or governance document)",
                       "read from the --worknodes files first, else from the skeleton beside their WorkGraph receipt, "
                       "which claims nothing",
                       "every run notes, with the set's files, each reached never-built unit with live criteria that no "
                       "held entry in the set or the WorkGraph claims",
                       "the WorkGraph receipt's context_only.<unit>.carried_by"],
    "interface-form": ["each interface line holds a public declaration as bind reads it",
                       "a module path alone or a sentence is refused"],
    "bind": ["an outside rule names its own enforcers, found per rule", "whose held entry for the contract lists that "
             "rule on that surface", "refused in gate binding while a WorkNode enforces any rule of the entry",
             "the receipt names each file a provider or enforcer was read from with its sha256 (read_files) and lists "
             "the WorkNodes read as skeletons (skeletons)",
             "with --landed it lists deferred_checks, each {check_id, reason, waiting_on}",
             "without --landed no deferred_checks is written", "or reword the provider's interface line"],
    "bind-receipt": ["the deferred_checks a dispatch receipt lists never refuse either run"]}
R10D_INTERFACE = ["pub struct Record { pub id: u64 }", "nu::store: pub fn keep(record: Record)"]
R10D_COMMANDS = {FILLED_CHECK_ID: f"cargo test -p zeta --test beta_reader {FILLED_CHECK_ID} -- --exact",
                 "zeta_reader_keeps_order": "cargo test -p zeta --test beta_reader zeta_reader_keeps_order -- --exact",
                 "nu_journey_check": "cargo test -p zeta --test beta_journey nu_journey_check -- --exact"}
R10D_TESTS = ["crates/zeta/tests/beta_reader.rs", "crates/zeta/tests/beta_journey.rs"]
R10D_REBUILD = ("Your base already holds this WorkNode's earlier landing ({commit}): your first commit puts this "
                "WorkNode's own items back as its first build's checks commit had them, stubs that compile for the items "
                "it added and the bodies they had before its first landing for the items it changed, so each `changes` "
                "check fails there for its stated reason and each `stays` check passes.")
R10D_NOT_IN_BUILD = "not in this build: written in a checks attempt"
R10D_SKIP = "write no test for a check marked not in this build"
R10D_NO_PRODUCT = ("No product code changes in this attempt: write only these test files and the patches under `.pmb/`, "
                   "which never land")
R10D_SETTLE = "; the managing step names its claimant, whose held entry is added by a redraft"
R10D_PARTIAL = ("reaches-listed: never-built unit NU-002 [never built: contract only] rule failure:nu_payload_empty, listed "
                "by the outside entry of WN-N-004, is in no held entry in set N or the WorkGraph, though held entries "
                "claim other rules of it; reached by WN-N-001, WN-N-004; the WorkGraph receipt's "
                "context_only.NU-002.carried_by: WN-N-001, WN-N-004" + R10D_SETTLE)
R10D_FORM_RULE = "for one contract a WorkNode writes at most one entry of each form"
R10D_LISTED = {
    "reaches-form": ["a plan-only WorkNode (one whose file holds a plan_text check; a skeleton is not) has no reaches "
                     "entry, each one refused, naming its contract unit",
                     "a %XX whose byte is a letter, a digit or one of _./~:@$- is refused, naming the key and the "
                     "character to write",
                     "for one contract a WorkNode writes at most one held entry, one outside entry without base_module "
                     "and one with it, a not_reached entry stands alone, and a rule and surface are in at most one of its "
                     "entries"],
    "reaches-listed": ["a plan-only WorkNode is asked for no entry",
                       "for one some held entries claim, each rule an outside entry of the set lists that no held entry "
                       "in the set or the WorkGraph lists",
                       "saying the claimant's held entry is added by a redraft"],
    "bind": ["never a plan-only WorkNode, one whose file holds a plan_text check",
             "with --landed naming this WorkNode itself the receipt has rebuild_of, that landed commit, and otherwise none",
             "at dispatch each owned journey's surface names its listed WorkNodes' landed commits and read_files names "
             "their files (role listed)"],
    "bind-receipt": ["brief --bind-receipt and --checks-attempt read only a dispatch receipt of this WorkNode's "
                     "worknode_id, for its content_sha256 or a content its links lead back from"],
    "brief-receipt": ["with --bind-receipt (the dispatch binding receipt, refused when it names another worknode_id, a "
                      "content_sha256 that is neither this WorkNode's nor one its links lead back from, or is not a "
                      "dispatch receipt)",
                      "marked not in this build: written in a checks attempt",
                      "while a receipt with neither renders the plain brief byte for byte",
                      "with --checks-attempt (the dispatch receipt that deferred checks) and --bind-receipt (the current "
                      "one, refused while it lists a deferred check)",
                      "the brief receipt records each binding receipt's path and sha256"]}
R10D_KEYS_PASS = {"space": "failure:store%20full", "hash": "failure:store%23full"}
R10D_KEYS_REFUSED = {
    "letter": ("failure:%61", "writes 'a' as %61; only a character other than a letter, a digit or one of _./~:@$- is "
                              "written as %XX, so write it as 'a'"),
    "slash": ("schema:Plans/zeta.schema.json#/properties%2Fid", "writes '/' as %2F; only a character other than a letter, "
                                                                "a digit or one of _./~:@$- is written as %XX, so write it "
                                                                "as '/'"),
    "tilde": ("schema:Plans/zeta.schema.json#/properties/x~1y/properties/t%7E0n", "writes '~' as %7E; only a character "
                                                                                  "other than a letter, a digit or one "
                                                                                  "of _./~:@$- is written as %XX, so "
                                                                                  "write it as '~'")}


def r10d_forms(entry: Any) -> dict[str, list[dict[str, Any]]]:
    def based(made: dict[str, Any]) -> dict[str, Any]:
        return dict(made, base_module="nu::payload")

    held = entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001")
    return {"held_outside": [held, entry("NU-002", ["NU-001"], "outside", "failure:nu_payload_empty")],
            "outside_both": [entry("NU-002", ["NU-001"], "outside", "criterion:NU-002-A001"),
                             based(entry("NU-002", ["NU-001"], "outside", "failure:nu_payload_empty"))],
            "held_twice": [held, entry("NU-002", ["NU-001"], "held", "failure:nu_payload_empty")],
            "outside_twice": [entry("NU-002", ["NU-001"], "outside", "criterion:NU-002-A001"),
                              entry("NU-002", ["NU-001"], "outside", "failure:nu_payload_empty")],
            "based_twice": [based(entry("NU-002", ["NU-001"], "outside", "criterion:NU-002-A001")),
                            based(entry("NU-002", ["NU-001"], "outside", "failure:nu_payload_empty"))],
            "not_reached_beside": [held, {"contract_unit_id": "NU-002", "via": ["NU-001"],
                                          "not_reached": "named only as a heading"}],
            "key_twice": [held, entry("NU-002", ["NU-001"], "outside", "criterion:NU-002-A001")]}


R10_NEW_CHECKS = ["split-dispatch", "reuse-command", "reaches-form", "reaches-listed", "deferral-criteria", "plan-text",
                  "plan-write", "plan-paths", "plan-only", "plan-dispatch", "plan-text-form", "fixture-source",
                  "compile-journeys", "plan-check"]
R10_CHANGED_CHECKS = ["unblock", "bind", "design-manifest", "journey-phase", "share-chain", "features", "ui-wiring",
                      "wiring-resolve"]
R10_ROW_INEXACT = ("WN-P-003: wiring row 1 (Commands manager: Create command): ui_element_id 'Commands manager: Create "
                   "command' is not one of profile TCP-Z-CMD's gui_triggers quoted exactly (1 there) for "
                   "Plans/touch_closure.json#rows/commands.create")
R10_REUSE_WRONG = f"reuses {R8_REUSED}, so its completion_command is `{R8_REUSED_COMMAND}`, not `{R7_JOURNEY_COMMAND}`"
R10_LOOK = "context.screen names the catalogued screen scr-zeta-status with no look, and there is no design_source"
R10_UNMAPPED = "only a faithful copy of a pinned design is gui"
R10_PLAN_DISPATCH = ("has plan_text checks (WN-P-001-I01 zeta_plan_keeps_once): a plan-only WorkNode is never "
                     "dispatched: the managing step keeps it")
R10_KEYED = "is known only from a WorkGraph receipt that records no traced shares: give the carrier's file or a current"
def r10c_nu(found: dict[str, Any]) -> list[str]:
    entry = found["r10c_nu"]
    problems = []
    if entry["sources"] != NU_SOURCES:
        problems.append(f"the Nu compile made {entry['sources']!r}, not {NU_SOURCES!r}")
    wanted = {"NU-002": "contract only", "NU-003": "compatibility disposition", "GL-001": "governance document",
              "NU-005": None, "NU-007": None}
    if entry["kinds"] != wanted:
        problems.append(f"never-built kinds {entry['kinds']!r}, not {wanted!r}")
    if entry["rule_key"] != R10C_RULE_KEY:
        problems.append(f"the compiler's rule-key pattern {entry['rule_key']!r} differs from the schema's {R10C_RULE_KEY!r}")
    return problems


def r10c_marks(found: dict[str, Any]) -> list[str]:
    entry = found["r10c_nu"]
    problems = []
    for worknode_id, headings in NU_MARKS.items():
        lines = entry["packets"].get(worknode_id, "").split("\n")
        problems.extend(f"the 0.13.0 packet of {worknode_id} lacks the heading {heading!r}" for heading in headings
                        if heading not in lines)
    if entry["old_digests"] != NU_OLD_DIGESTS:
        problems.append(f"the 0.12.0 re-renders digest {entry['old_digests']!r}, not the earlier compiler's "
                        f"{NU_OLD_DIGESTS!r}")
    if entry["old_marked"]:
        problems.append(f"the 0.12.0 re-renders of {entry['old_marked']!r} carry a never-built or buildable mark")
    return problems


def r10c_interface(found: dict[str, Any]) -> list[str]:
    got = found["r10c_interface"]
    problems = [f"interface line {line!r} gives {got[line]!r}" for line in R10C_INTERFACE_PASS if got[line]]
    problems += [f"interface line {line!r} passes" for line in R10C_INTERFACE_REFUSED
                 if not any("holds no public declaration as bind reads it" in text for text in got[line])]
    remedy = str(found["r10_uses"]["neither"][1])
    if "reword the provider's interface line" not in remedy or "adds the providing WorkNode to prerequisites" not in remedy:
        problems.append(f"the uses problem names no third remedy: {remedy!r}")
    return problems


def r10c_files(found: dict[str, Any]) -> list[str]:
    if found.get("r10c_commit") is None:
        return ["git is missing, so the bind fixtures have no base commit"]
    entry = found["r10c_bind"]
    problems = []

    def rules(name: str) -> dict[str, list[str]]:
        return {surface.get("rule"): [row.get("worknode_id") for row in surface.get("enforcers") or []]
                for receipt in entry[name]["receipts"] for surface in receipt.get("surfaces", [])
                if surface.get("surface") == "reached_rule"}

    def field(name: str, key: str) -> list[Any]:
        return [value for receipt in entry[name]["receipts"] for value in receipt.get(key) or []]

    skeletons = field("skeleton", "skeletons")
    if entry["skeleton"]["run"][0] != 0 or rules("skeleton") != {"criterion:BE-001-A001": [], "failure:beta_mismatch": []} \
            or "WN-P-003" not in skeletons or field("skeleton", "read_files"):
        problems.append(f"bind with only the skeletons gives {entry['skeleton']['run']!r}, rules {rules('skeleton')!r}, "
                        f"skeletons {skeletons!r}, read_files {field('skeleton', 'read_files')!r}")
    read = field("file", "read_files")
    if entry["file"]["run"][0] != 0 or rules("file") != {"criterion:BE-001-A001": ["WN-P-003"],
                                                         "failure:beta_mismatch": []} \
            or "WN-P-003" in field("file", "skeletons") or [(row.get("worknode_id"), row.get("read_as"), row.get("sha256"),
                                                              row.get("roles")) for row in read] != [
            ("WN-P-003", "file", entry["claimant_sha256"], ["enforcer"])]:
        problems.append(f"bind with the claimant's file gives {entry['file']['run']!r}, rules {rules('file')!r}, "
                        f"read_files {read!r}, skeletons {field('file', 'skeletons')!r}")
    gaps = [(gap.get("surface"), gap.get("missing_build")) for gap in field("file", "owner_build_gaps")]
    if gaps != [("reaches BE-001 rule failure:beta_mismatch", "no enforcer in the WorkGraph or the files given")]:
        problems.append(f"per-rule owner-build gaps {gaps!r}")
    if entry["neither"]["run"][0] != 2 or entry["neither"]["receipts"] or not any(
            "reaches BE-001: WN-P-007 has neither a --worknodes file nor a skeleton beside a WorkGraph receipt" in line
            for line in entry["neither"]["run"][1]):
        problems.append(f"bind with a WorkGraph WorkNode that has neither file gives {entry['neither']['run']!r}")
    return problems


def r10c_deferred(found: dict[str, Any]) -> list[str]:
    if found.get("r10c_commit") is None:
        return ["git is missing, so the bind fixtures have no base commit"]
    entry = found["r10c_bind"]
    problems = []
    waiting = [receipt.get("deferred_checks") for receipt in entry["waiting"]["receipts"]]
    wanted = [[{"check_id": FILLED_CHECK_ID, "state": "waiting",
                "reason": "an outside check of BE-001 rule criterion:BE-001-A001: the owner build of BE-001: WN-P-003 not "
                          "landed",
                "waiting_on": [{"contract_unit_id": "BE-001", "missing_build": ["WN-P-003"]}]},
               {"check_id": "nu_journey_check", "state": "waiting", "reason": "the check of journey J-r10c: WN-P-005 not "
                                                                             "landed",
                "waiting_on": [{"journey_id": "J-r10c", "unlanded": ["WN-P-005"]}]}]]
    if entry["waiting"]["run"][0] != 0 or waiting != wanted:
        problems.append(f"bind --landed before the landings gives {entry['waiting']['run']!r}, deferred_checks {waiting!r}")
    landed = [receipt.get("deferred_checks") for receipt in entry["landed"]["receipts"]]
    if entry["landed"]["run"][0] != 0 or landed != [[]]:
        problems.append(f"bind --landed after the landings gives {entry['landed']['run']!r}, deferred_checks {landed!r}")
    if entry["gate"]["run"][0] != 0 or not entry["gate"]["receipts"] or any(
            "deferred_checks" in receipt for receipt in entry["gate"]["receipts"]):
        problems.append(f"bind without --landed gives {entry['gate']['run']!r}, receipts "
                        f"{[sorted(receipt) for receipt in entry['gate']['receipts']]!r}")
    return problems


def r10c_list_checks(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10C_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}: {flat!r}")
    interface = " ".join(next((line for line in lines if re.search(r"\sinterface-form\s{2,}", line)), "").split())
    if not interface.startswith(f"{ROUND10} every run --for-gate, --for-dispatch interface-form "):
        problems.append(f"the interface-form row does not bind from {ROUND10} every run and on the hand-off runs whatever "
                        f"version: {interface!r}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    return problems

def r10d_brief_entry(found: dict[str, Any]) -> dict[str, Any]:
    if found.get("r10c_commit") is None:
        raise KeyError("git is missing, so the bind fixtures have no base commit")
    return found["r10d_brief"]


def deferred_ids(receipt: Any) -> list[str] | None:
    if not isinstance(receipt, dict) or "deferred_checks" not in receipt:
        return None
    return [str(row.get("check_id")) for row in receipt["deferred_checks"]]


def r10d_build_brief(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    problems = []
    waiting = entry["binds"]["waiting"]
    if waiting["run"][0] != 0 or deferred_ids(waiting["receipt"]) != [FILLED_CHECK_ID, "nu_journey_check"]:
        problems.append(f"bind --landed before the landings gives {waiting['run']!r}, deferred "
                        f"{deferred_ids(waiting['receipt'])!r}")
    code, lines = entry["runs"]["deferred"]
    text = entry["texts"]["deferred"] or ""
    if code != 0 or not text:
        return problems + [f"brief --bind-receipt with two deferred checks gives {code!r}: {lines!r}"]
    rows = text.split("\n")
    for check_id in (FILLED_CHECK_ID, "nu_journey_check"):
        if not any(row.startswith(f"Check `{check_id}` ") and row.endswith(f": {R10D_NOT_IN_BUILD}") for row in rows):
            problems.append(f"the build-attempt brief does not mark {check_id} {R10D_NOT_IN_BUILD!r}")
        if R10D_COMMANDS[check_id] in text:
            problems.append(f"the build-attempt brief still names the deferred check's command {R10D_COMMANDS[check_id]!r}")
    for reason in ("Deferred because: an outside check of BE-001 rule criterion:BE-001-A001: the owner build of BE-001: "
                   "WN-P-003 not landed", "Waiting on: the owner build of BE-001: WN-P-003 not landed",
                   "Deferred because: the check of journey J-r10c: WN-P-005 not landed",
                   "Waiting on: journey J-r10c: WN-P-005 not landed"):
        if reason not in rows:
            problems.append(f"the build-attempt brief lacks the line {reason!r}")
    commands = next((row for row in rows if row.startswith("Completion commands: ")), "")
    if commands != f"Completion commands: {R10D_COMMANDS['zeta_reader_keeps_order']}":
        problems.append(f"the build-attempt brief's completion commands are {commands!r}")
    headers = [row for row in rows if row.startswith(("## Acceptance items", "## Journeys"))]
    if len(headers) != 2 or not all(R10D_SKIP in row for row in headers):
        problems.append(f"the build-attempt brief's headers still ask for every check's test: {headers!r}")
    plain = entry["texts"]["plain"] or ""
    if R10D_NOT_IN_BUILD in plain or R10D_SKIP in plain or not all(command in plain for command in R10D_COMMANDS.values()):
        problems.append("the plain brief marks a check or lacks a completion command")
    wanted = {"path": entry["paths"]["waiting"], "sha256": entry["sha256"].get("waiting")}
    receipt = entry["receipts"]["deferred"] or {}
    if receipt.get("bind_receipt") != wanted or "checks_attempt" in receipt:
        problems.append(f"the build-attempt brief receipt records {receipt.get('bind_receipt')!r}, not {wanted!r}")
    plain_receipt = entry["receipts"]["plain"] or {}
    if not plain_receipt or "bind_receipt" in plain_receipt or "checks_attempt" in plain_receipt:
        problems.append(f"the plain brief receipt is {sorted(plain_receipt)!r}")
    return problems


def r10d_plain_bound(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    problems = []
    landed = entry["binds"]["landed"]
    if landed["run"][0] != 0 or deferred_ids(landed["receipt"]) != []:
        problems.append(f"bind --landed after the landings gives {landed['run']!r}, deferred "
                        f"{deferred_ids(landed['receipt'])!r}")
    if entry["runs"]["none"][0] != 0 or entry["texts"]["none"] is None or entry["texts"]["none"] != entry["texts"]["plain"]:
        problems.append(f"brief --bind-receipt with no deferred check and no rebuild_of gives {entry['runs']['none']!r} "
                        "and differs from the plain brief")
    wanted = {"path": entry["paths"]["landed"], "sha256": entry["sha256"].get("landed")}
    if (entry["receipts"]["none"] or {}).get("bind_receipt") != wanted:
        problems.append(f"that brief's receipt records {(entry['receipts']['none'] or {}).get('bind_receipt')!r}")
    return problems


def r10d_rebuild(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    problems = []
    rebuild = entry["binds"]["rebuild"]["receipt"] or {}
    if rebuild.get("rebuild_of") != "c" * 40:
        problems.append(f"bind --landed naming the WorkNode itself writes rebuild_of {rebuild.get('rebuild_of')!r}")
    for name in ("landed", "waiting", "gate"):
        receipt = entry["binds"][name]["receipt"] or {}
        if not receipt or "rebuild_of" in receipt:
            problems.append(f"the {name} receipt {'has rebuild_of' if receipt else 'is missing'}")
    line = R10D_REBUILD.format(commit="c" * 40)
    if entry["runs"]["rebuild"][0] != 0 or line not in (entry["texts"]["rebuild"] or ""):
        problems.append(f"brief --bind-receipt with rebuild_of gives {entry['runs']['rebuild']!r} without the rebuild line")
    if "earlier landing" in (entry["texts"]["plain"] or "") + (entry["texts"]["deferred"] or ""):
        problems.append("a brief without rebuild_of has the rebuild line")
    return problems


def r10d_bind_refused(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    problems = []
    for name, fragment in (("redrafted", f"--bind-receipt {entry['paths']['waiting']} names content_sha256 "),
                           ("gate", f"--bind-receipt {entry['paths']['gate']} is not a dispatch binding receipt (its "
                                    "dispatch is not true)")):
        code, lines = entry["runs"][name]
        if code != 2 or entry["texts"][name] is not None or not any(
                line.startswith(f"brief refused: {fragment}") for line in lines) or "nothing written" not in lines:
            problems.append(f"brief --bind-receipt with the {name} receipt gives {code!r}: {lines!r}")
    return problems


def r10d_attempt(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    code, lines = entry["runs"]["attempt"]
    text = entry["texts"]["attempt"] or ""
    if code != 0 or not text:
        return [f"brief --checks-attempt gives {code!r}: {lines!r}"]
    rows = text.split("\n")
    problems = []
    claimant = next((row["path"] for row in (entry["binds"]["landed"]["receipt"] or {}).get("read_files") or []
                     if row.get("worknode_id") == "WN-P-003"), None)
    wanted = ["### WN-P-002-I01 (from AL-001-A001)", "### J-r10c (WorkNodes WN-P-005)",
              f"Check `{FILLED_CHECK_ID}` (unit, stays, oracle output) on Filled for the never-drop self-test.: "
              f"`{R10D_COMMANDS[FILLED_CHECK_ID]}`",
              "Check `nu_journey_check` (unit, changes, oracle output) on Filled for the never-drop self-test.: "
              f"`{R10D_COMMANDS['nu_journey_check']}`",
              "Broken copy it must fail: Filled for the never-drop self-test.",
              "Fails on the base because: Filled for the never-drop self-test.",
              f"  - WN-P-003 at {'a' * 40}, interface from {claimant}:",
              *[f"    - `{line}`" for line in R10D_INTERFACE],
              f"  - WN-P-005 at {'b' * 40}, read from its skeleton",
              "Write only inside: " + ", ".join(R10D_TESTS), R10D_NO_PRODUCT + ".",
              f"- `.pmb/broken/{FILLED_CHECK_ID}.patch`", "- `.pmb/broken/nu_journey_check.patch`",
              "- `.pmb/stub.patch`: puts this WorkNode's own items back as its first build's checks commit had them "
              "(neutral stubs that compile for the items it added, the bodies they had before its first landing for the "
              "items it changed)",
              "each `changes` check (nu_journey_check)", "## Runs the coordinator makes",
              "On the base, which holds every needed landed commit: each check passes."]
    problems += [f"the checks-attempt brief lacks {line!r}" for line in wanted if line not in text]
    if "zeta_reader_keeps_order" in text:
        problems.append("the checks-attempt brief renders the check that was not deferred")
    if any("not in this build" in row for row in rows):
        problems.append("the checks-attempt brief marks a check not in this build")
    receipt = entry["receipts"]["attempt"] or {}
    bound = {"bind_receipt": {"path": entry["paths"]["landed"], "sha256": entry["sha256"].get("landed")},
             "checks_attempt": {"path": entry["paths"]["waiting"], "sha256": entry["sha256"].get("waiting")}}
    recorded = {key: {part: (receipt.get(key) or {}).get(part) for part in ("path", "sha256")} for key in bound}
    if recorded != bound:
        problems.append(f"the checks-attempt brief receipt records {recorded!r}")
    credits = (receipt.get("checks_attempt") or {}).get("credits")
    if not isinstance(credits, list) or not credits:
        problems.append(f"the checks-attempt brief receipt names no checks_attempt.credits: {credits!r}")
    return problems


def r10d_attempt_refused(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    problems = []
    for name, fragment in (
            ("attempt_left", f"--bind-receipt {entry['paths']['waiting']} still lists every deferred check as waiting, "
                             f"none ready: {FILLED_CHECK_ID} ("),
            ("attempt_changed", f"WN-P-003's file {entry['claimant']} has sha256 ")):
        code, lines = entry["runs"][name]
        if code != 2 or entry["texts"][name] is not None or not any(
                line.startswith(f"brief refused: {fragment}") for line in lines):
            problems.append(f"brief --checks-attempt ({name}) gives {code!r}: {lines!r}")
    return problems


def r10d_plan_bind(found: dict[str, Any]) -> list[str]:
    entry = found["r10d_holders"]
    problems = []
    for name, wanted in (("planned", ["WN-P-003"]), ("coded", ["WN-P-003", "WN-P-004"])):
        enforcers = [[row.get("worknode_id") for row in surface.get("enforcers") or []]
                     for receipt in entry[name]["receipts"] for surface in receipt.get("surfaces") or []
                     if surface.get("rule") == "criterion:BE-001-A001"]
        if entry[name]["run"][0] != 0 or enforcers != [wanted]:
            problems.append(f"bind beside the {name} holder gives {entry[name]['run'][0]!r}, enforcers {enforcers!r}, "
                            f"not {[wanted]!r}")
    return problems


def r10d_sets(found: dict[str, Any]) -> list[str]:
    entry = found["r10d_sets"]
    files = entry["files"]
    problems = []

    def read(name: str) -> list[tuple[Any, Any]]:
        return [(row.get("path"), row.get("read_as")) for row in (entry[name]["receipt"] or {}).get("read_files") or []]

    for name, wanted in (("folder", [(files["folder_claimant"], "file"), (files["folder_listed"], "file")]),
                         ("twice", [(files["claimant"], "file"), (files["listed"], "file")])):
        if entry[name]["run"][0] != 0 or read(name) != wanted:
            problems.append(f"bind with --worknodes ({name}) gives {entry[name]['run']!r}, read_files {read(name)!r}")
    refusal = (f"--worknodes {files['empty']} is a folder with no WorkNode file in it (a file named WN-<id>.json, read "
               "from the folder itself, not its subfolders)")
    for name, command in (("empty", "bind"), ("check_empty", "check")):
        code, lines = entry[name]["run"]
        if code != 2 or f"{command} refused: {refusal}" not in lines or entry[name]["receipt"] is not None:
            problems.append(f"{command} with an empty --worknodes folder gives {code!r}: {lines!r}")
    code, lines = entry["check"]["run"]
    if any("refused" in line or "Traceback" in line for line in lines) or not lines or not re.fullmatch(
            r"\d+ problems in 1 WorkNodes", lines[-1]):
        problems.append(f"check with a --worknodes folder gives {code!r}: {lines[-3:]!r}")
    return problems


def r10d_list_checks(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10D_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}: {flat!r}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    usage = re.sub(r"(\w-) (?=\w)", r"\1", " ".join(" ".join(found["r10d_usage"][1]).split()))
    for phrase in ("--bind-receipt BIND_RECEIPT", "--checks-attempt CHECKS_ATTEMPT", "needs --bind-receipt"):
        if phrase not in usage:
            problems.append(f"brief --help lacks {phrase!r}")
    return problems



ROUND10_CASES = [
    {"id": "r10-gate-receipts-at-x-unblock-to-y-and-dispatch-at-y-pass",
     "source": "round 10 proof, joined path (R48): gate, completeness, referee and binding receipts at content X; unblock "
               "X to Y; bind at dispatch and check --for-dispatch at Y pass",
     "compiled": r10_joined},
    {"id": "r10-a-run-appended-to-provenance-after-the-gate-is-a-content-mismatch",
     "source": "round 10 proof, joined path twin (R48): a run written into provenance.runs after the gate changes the "
               "content, so unblock waits on a gate line for this content (exit 3) and --for-gate finds no binding "
               "receipt for it",
     "compiled": r10_twin},
    {"id": "r10-link-first-crash-states",
     "source": "round 10, item 1 (R50): the link is written before the WorkNode; a rerun after a crash between them "
               "writes the WorkNode once at generation g+1; a WorkNode past its generation with no link is refused with "
               "exit 2 and a refusal receipt",
     "compiled": r10_crash},
    {"id": "r10-split-dispatch-refuses-a-part-cleared-group",
     "source": "round 10, item 2 (R50): one split member written and the other not: --for-dispatch refuses the written "
               "one (and one whose partner cannot be read) until the rerun writes the other",
     "compiled": r10_split},
    {"id": "r10-unblock-exits-and-receipt-outcomes",
     "source": "round 10, item 1 (R50): missing evidence and a changed cleared reference exit 3, a later intent exit 0, "
               "a refused run exit 2; the receipt lists each WorkNode as written, already_written or waiting with unit, "
               "member and reason",
     "compiled": r10_outcomes},
    {"id": "r10-handed-off-blocked-worknode-passes-and-unblocks",
     "source": "round 10 proof: intake_pending then blocked with its wake, status blocked, passes deferred-blocked, wake "
               "and status-state; a later unblock --handed-off clears it",
     "compiled": r10_handed},
    {"id": "r10-reused-test-resolves-by-module-file-rules",
     "source": "round 10, item 3 (R51): inline, file, nested, mod.rs and program-main modules resolve; the same name in "
               "another module, a #[path] module and a missing module are refused",
     "compiled": r10_reuse},
    {"id": "r10-reuse-command-matches-the-full-name",
     "source": "round 10, item 3 (R51): completion_command equals the reused test's cargo command; another command is "
               "refused from 0.13.0 on --filled, a note on an older WorkNode's ordinary run and refused on its hand-off run",
     "problems_lack": [("r10_reuse_command", "completion_command is `")],
     "problems_hold": [("r10_reuse_wrong", R10_REUSE_WRONG), ("r10_reuse_wrong_old_gate", R10_REUSE_WRONG)],
     "notes_hold": [("r10_reuse_wrong_old", R10_REUSE_WRONG)]},
    {"id": "r10-uses-providers-by-name",
     "source": "round 10, item 4 (R52), and the follow-up's item 5 (R73): a provider found in its prerequisite's "
               "interface by a pub(crate) const fn line, a pub use re-export and an as alias; two prerequisites told "
               "apart by the module file from names in their write sets; a prerequisite whose provides lists the name "
               "but whose interface does not declare it is no provider (base then is); a base provider (an item or a pub "
               "use alias); neither, and an unread prerequisite file, refused; from never matched against a WorkNode id",
     "compiled": r10_uses},
    {"id": "r10-uses-unlanded-provider-at-dispatch",
     "source": "round 10, item 4 (R52): bind at dispatch refuses a provider that has not landed",
     "compiled": r8_bind_dispatch},
    {"id": "r10b-uses-provider-differs-at-dispatch",
     "source": "round 10 follow-up, item 5 (R73): bind at dispatch refuses a provider that differs from the gate's binding "
               "receipt for the same content_sha256",
     "compiled": r10b_uses_differ},
    {"id": "r10b-reaches-form-entry-forms",
     "source": "round 10 follow-up, item 1 (R72): a held entry on a source unit, an outside entry with a stays check, a "
               "not_reached entry, a percent-encoded key and a %23 inside a pointer pass; a held entry on another WorkNode's "
               "source unit, an outside rule with a changes check, base_module on a held entry, a raw space in a key, a "
               "raw # inside a pointer, a schema path outside Plans/, a via outside the "
               "sources, a foreign check, a check that reuses a test and an entry with no side are refused from 0.13.0, "
               "a note on an older WorkNode",
     "problems_lack": [("r10b_reach_held_source", "reaches ZE-001"), ("r10b_reach_outside_good", "reaches BE-001"),
                       ("r10b_reach_not_reached", "reaches BE-001"), ("r10b_reach_key_encoded", "reaches ZE-001"),
                       ("r10b_reach_key_hash_encoded", "reaches ZE-001")],
     "problems_hold": [("r10b_reach_held_other", "a held entry, but ZE-001 is neither a source unit of this WorkNode nor "
                                                 "a never-built unit"),
                       ("r10b_reach_outside_changes", "is a changes check; an outside rule's checks are stays checks"),
                       ("r10b_reach_module_held", "base_module on a held entry"),
                       ("r10b_reach_key_space", "rule key 'schema:Plans/zeta rows.schema.json#/properties/id' is not "
                                                "schema:Plans/<schema file path>#<JSON pointer>"),
                       ("r10b_reach_key_hash", "rule key 'schema:Plans/zeta.schema.json#/properties/a#b' is not "
                                               "schema:Plans/<schema file path>#<JSON pointer>"),
                       ("r10b_reach_key_outside_plans", "rule key 'schema:zeta.schema.json#/properties/id' is not "
                                                        "schema:Plans/<schema file path>#<JSON pointer>"),
                       ("r10b_reach_via", "via names ZE-009"),
                       ("r10b_reach_foreign", "check zeta_not_a_check is not a check of this WorkNode"),
                       ("r10b_reach_reused", "reuses a test"),
                       ("r10b_reach_sideless", "the entry has neither side held, side outside nor not_reached")],
     "notes_hold": [("r10b_reach_old", "via names ZE-009")]},
    {"id": "r10b-reaches-form-held-context-only",
     "source": "round 10 follow-up, item 1 (R72): a held entry on a context-only unit passes; on a built unit that is not "
               "a source unit it is refused",
     "compiled": r10b_eta},
    {"id": "r10b-reaches-form-with-the-set",
     "source": "round 10 follow-up, item 1 (R72), as the third follow-up's item 2 (R80) changes it: with the set's files, "
               "an outside entry for a contract a WorkNode of the set holds whole as a source unit is refused, an outside "
               "entry beside a set-mate's held entry for the same contract passes, and one rule held by two WorkNodes of "
               "the set is refused, naming both",
     "problems_lack": [("r10b_reach_outside_claimed", "WN-P-002: reaches BE-001: an outside entry")],
     "problems_hold": [("r10b_reach_outside_source", "WN-P-002: reaches ZE-001: an outside entry, but WN-P-001 of set P "
                                                     "holds it whole as a source unit (unit_parts whole)"),
                       ("r10b_reach_twice_held", "WN-P-002: reaches ZE-001 rule failure:store_full: held by both WN-P-002 "
                                                 "and WN-P-001 of set P"),
                       ("r10b_reach_twice_held", "WN-P-001: reaches ZE-001 rule failure:store_full: held by both WN-P-001 "
                                                 "and WN-P-002 of set P")]},
    {"id": "r10b-reaches-listed-outside-and-held",
     "source": "round 10 follow-up, item 2 (R72): a missing outside entry and a missing held entry for a unit a peer's "
               "walk reaches are notes on an ordinary run and refused on a hand-off run; a not_reached entry satisfies "
               "it; on a hand-off run a set WorkNode whose file is not given is refused, naming it",
     "notes_hold": [("r10b_listed_outside", "reaches has no entry for 1 outside contracts"),
                    ("r10b_listed_held", "WN-P-001: reaches has no entry for 1 held source units that the same walk "
                                         "reaches from another source unit of set P (a held entry, or not_reached): "
                                         "BE-001 [built by WN-P-001] (from AL-001)")],
     "problems_hold": [("r10b_listed_outside_gate", "reaches has no entry for 1 outside contracts"),
                       ("r10b_listed_held_gate", "1 held source units"),
                       ("r10b_listed_unread_gate", "WN-P-002, WN-P-003, WN-P-004, WN-P-005, WN-P-006 have neither a "
                                                   "--worknodes file nor a skeleton beside a WorkGraph receipt")],
     "problems_lack_notes": [("r10b_listed_unreached", "reaches has no entry"),
                             ("r10b_listed_held", "WN-P-002: reaches has no entry")]},
    {"id": "r10b-reaches-bind-enforcers-and-owner-build-gaps",
     "source": "round 10 follow-up, item 3 (R72): bind names a landed enforcer's commit; an enforcer not landed and no "
               "enforcer at all are owner-build gaps (block_completion) that leave the verdict bound and pass --for-gate "
               "and --for-dispatch; base_module resolves to the base commit, and is refused when missing or while a "
               "WorkGraph WorkNode enforces the contract; a held rule with no check is a test gap that --for-gate refuses",
     "problems_lack": [("r10b_owner_gate_unlanded", "binding receipt"), ("r10b_owner_dispatch_unlanded", "binding receipt"),
                       ("r10b_owner_gate_lonely", "binding receipt"), ("r10b_owner_dispatch_lonely", "binding receipt")],
     "problems_hold": [("r10b_unchecked_gate", "test gaps (test_gap_policy")],
     "compiled": r10b_reach_bind},
    {"id": "r10b-reaches-adds-no-ordering-edge",
     "source": "round 10 follow-up, item 4 (R72): recompile adds no depends_on for reaches, and two WorkNodes reaching each "
               "other's contracts pass every cycle check",
     "problems_lack": [("r10b_mutual", "cycle"), ("r10b_mutual", "reaches")],
     "compiled": r10b_no_edge},
    {"id": "r10-deferral-criteria-check",
     "source": "round 10, item 6 (R54): both criteria named and one criterion without the field pass; an entry of two "
               "criteria without the field, a position outside, and the field without deferral_item_id are refused from "
               "0.13.0; an older WorkNode gets a note, refused on a hand-off run",
     "problems_lack_notes": [("r10_dc_both", "deferral_criteria"), ("r10_dc_one", "deferral_criteria")],
     "problems_hold": [("r10_dc_missing", "without deferral_criteria naming"), ("r10_dc_outside", "are not positions 1 to 2"),
                       ("r10_dc_stray", "has deferral_criteria without a deferral_item_id"),
                       ("r10_dc_old_gate", "are not positions 1 to 2")],
     "notes_hold": [("r10_dc_old", "are not positions 1 to 2")]},
    {"id": "r10-deferral-criteria-bind-and-unblock",
     "source": "round 10, item 6 (R54): bind gives a test gap for a criterion no item names; unblock waits on it (exit 3) "
               "and clears once both are bound",
     "compiled": r10_criteria},
    {"id": "r10-wiring-row-form",
     "source": "round 10, item 7 (R56): a commands.* and a ui.onboarding.* action by the row form pass; a gui_trigger "
               "not quoted exactly, and an action whose row is not a ui_action, are refused",
     "problems_lack": [("r10_rows_pass", "wiring row")],
     "problems_have": [("r10_rows_inexact", R10_ROW_INEXACT)],
     "problems_hold": [("r10_rows_kind", "and action_kind ui_action")]},
    {"id": "r10-ui-wiring-at-hand-off-whatever-version",
     "source": "round 10, item 7 (R69): an earlier-compiled UI-scoped WorkNode with no wiring is refused on both hand-off "
               "runs",
     "problems_have": [("r10_ui_old_dispatch", R8_UI), ("r8_ui_old_gate", R8_UI)]},
    {"id": "r10-journey-phase-from-receipts-and-compile-writes-nothing",
     "source": "round 10, item 8 (R57): a receipt-only peer with its build_phase passes; one from a receipt without "
               "phases is refused; compile with a phase-breaking journey writes no file; compile and recompile receipts "
               "record build_phase",
     "problems_lack": [("r7_journey_graph", "journey J-zeta")],
     "problems_hold": [("r10_journey_old_graph", "phase of WN-C-030 unknown: give its file or a receipt from 0.13.0")],
     "compiled": r10_journeys},
    {"id": "r10-keyed-leftover-never-falls-back",
     "source": "round 10, item 9 (R58): a keyed entry whose carrier is known only from a receipt without traced shares "
               "is refused; with the carrier's file it passes; an unkeyed old entry traces by its id and passes",
     "problems_hold": [("r10_keyed_receipt", R10_KEYED)],
     "problems_lack_notes": [("r10_keyed_file", "records no traced shares"), ("r10_unkeyed_receipt", "WN-C-040")]},
    {"id": "r10-manifest-belongs-to-its-screen",
     "source": "round 10, item 10 (R59): the wrong screen_id, another screen's shot and a manifest outside manifests/ are "
               "refused; the catalogue's own passes",
     "problems_lack": [("r10_manifest_own", "design_source.manifest"), ("r8_manifest_full", "design_source.manifest")],
     "problems_hold": [("r10_manifest_screen_id", "has screen_id 'scr-zeta-other', not design_source.catalogue_screen"),
                       ("r10_manifest_shot", "differs from the catalogue's shot for scr-zeta-status"),
                       ("r10_manifest_outside", "is not the catalogue's own manifest for scr-zeta-status")]},
    {"id": "r10-inherited-look-is-a-note-then-refused",
     "source": "round 10, item 11 (R62): a gui WorkNode whose catalogued screen has no look and no design_source gets a "
               "note naming the look fill instead of the unmapped-screen problem, and is refused on a hand-off run",
     "notes_hold": [("r10_look_note", R10_LOOK)],
     "problems_lack": [("r10_look_note", R10_UNMAPPED), ("r10_look_note", R10_LOOK)],
     "problems_hold": [("r10_look_gate", R10_LOOK), ("r10_look_old", R10_UNMAPPED)]},
    {"id": "r10-features-counts-a-blocked-worknode-that-held-checked",
     "source": "round 10, item 12 (R65): a blocked WorkNode that has held checked needs features; with them it passes, "
               "and one that never held checked is not asked",
     "problems_hold": [("r10_features_blocked", "that has held checked")],
     "problems_lack_notes": [("r10_features_blocked_pass", "features is missing"),
                             ("r10_features_never", "features is missing")]},
    {"id": "r10-membership-id-carries-its-transition",
     "source": "round 10, item 13 (R66): the finding id is the gap key with its transition; a settled finding settles "
               "the same transition again (also one with a 0.12.0 id holding that gap key), and another transition adds its "
               "own open_gap",
     "compiled": r10_membership},
    {"id": "r10-plan-text-evaluated-in-check",
     "source": "round 10, item 14 (R68): stays passing (whitespace collapsed) and a heading anchor pass; stays failing and "
               "changes passing are problems; changes failing is a note naming the plan defect",
     "problems_lack_notes": [("r10_plan_stays_pass", "plan_text check"), ("r10_plan_heading", "plan_text check")],
     "problems_hold": [("r10_plan_stays_fail", "is a stays check failing at --root"),
                       ("r10_plan_changes_pass", "is a changes check passing at --root")],
     "notes_hold": [("r10_plan_changes_fail", "is a changes check failing at --root")],
     "problems_lack": [("r10_plan_changes_fail", "plan_text check")]},
    {"id": "r10-plan-text-section-ends-above-the-next-heading-anchor",
     "source": "anchor fix 1 (2026-12-07): a plan_text heading's section ends above the anchor lines that lead the "
               "next heading, so a lacks entry naming that next anchor still passes",
     "problems_lack_notes": [("r10_plan_anchored", "plan_text check")]},
    {"id": "r10-plan-text-form-and-plan-only",
     "source": "round 10, item 14 (R68): an anchor not found and a doc with a .. part are refused; a plan_text check beside "
               "another oracle or with a write set is refused (a note on an older WorkNode)",
     "problems_lack": [("r10_plan_stays_pass", "plan_text"), ("r10_plan_stays_pass", "plan-only")],
     "problems_hold": [("r10_plan_no_anchor", "no heading reads 'No such heading'"),
                       ("r10_plan_dotted", "is not a file under Plans/ without a .. part"),
                       ("r10_plan_mixed", "has plan_text checks and checks of other oracles"),
                       ("r10_plan_writing", "a plan-only WorkNode's write set is empty")],
     "notes_hold": [("r10_plan_mixed_old", "has plan_text checks and checks of other oracles")]},
    {"id": "r10-plan-dispatch-refuses-a-plan-only-worknode",
     "source": "round 10 follow-up (reading 12, R68): check --for-dispatch refuses a WorkNode with any plan_text check "
               "whatever version compiled it; a WorkNode without one is not refused by it, and an ordinary run does "
               "not apply it",
     "problems_hold": [("r10_plan_dispatch", R10_PLAN_DISPATCH), ("r10_plan_dispatch_old", R10_PLAN_DISPATCH)],
     "problems_lack_notes": [("r10_plan_dispatch_clean", "never dispatched"),
                             ("r10_plan_stays_pass", "never dispatched")]},
    {"id": "r10-plan-paths-and-plan-write",
     "source": "round 10, item 14 (R68): a check naming a Plans/ path is refused from 0.13.0, a note on an older ordinary "
               "run and refused on its hand-off run; a Plans/ write set is refused whatever the version",
     "problems_hold": [("r10_paths_new", "names a Plans/ path in surface"),
                       ("r10_paths_old_gate", "names a Plans/ path in surface"),
                       ("r10_write_plans", "under Plans/"), ("r10_write_plans_old", "under Plans/")],
     "notes_hold": [("r10_paths_old", "names a Plans/ path in surface")],
     "problems_lack_notes": [("r10_paths_clean", "Plans/ path"), ("r10_paths_clean", "under Plans/")]},
    {"id": "r10-fixture-source",
     "source": "round 10, item 14 (R68), and the follow-up's item 7 (R77, L7): a fixture source whose plan file's sha256 "
               "matches passes at the WorkNode's plan head and at a new head; a changed file is refused, naming both "
               "hashes",
     "problems_lack_notes": [("r10_source_pass", "source Plans/Zeta.md"), ("r10_source_head", "source Plans/Zeta.md")],
     "problems_hold": [("r10_source_sha", "not its source.sha256 0000000000000000000000000000000000000000000000000000000000000000:"
                                          " the plan file changed")]},
    {"id": "r10b-unblock-writes-a-worknode-with-a-cleared-unit-and-exits-3-while-one-waits",
     "source": "round 10 follow-up, item 6 (R75): a WorkNode with one unit cleared and one waiting is written and exits 3, "
               "both listed; one with no unit cleared is not written (exit 3); a WorkNode whose every unit cleared is "
               "written while another WorkNode waits, and the run exits 3",
     "compiled": r10b_unblock_units},
    {"id": "r10b-unblock-split-members-and-their-criteria",
     "source": "round 10 follow-up, item 6 (R76): split members with different criteria are refused (exit 2, no file "
               "written, the refusal in the receipt) and deferral-criteria refuses them with the set's files; a criterion "
               "no member names waits (exit 3, named); bind records each split entry's named criteria with no criterion "
               "gap; each criterion named by some member clears",
     "compiled": r10b_unblock_criteria},
    {"id": "r10b-list-checks-prints-the-follow-up-rows",
     "source": "round 10 follow-up, item 9: the reaches-form, reaches-listed, bind, bind-receipt, recompile-order, unblock, "
               "deferral-criteria and fixture-source rows say what the follow-up changed, and the footer stays compiler "
               "0.13.0",
     "compiled": r10b_listing},
    {"id": "r10b-skeleton-and-recompile-refuse-a-phase-breaking-journey",
     "source": "round 10 follow-up, item 8 (R77, L4): skeleton and recompile exit 2, naming the journey, and write no "
               "file when journey-phase fails on the graph they build",
     "compiled": r10b_journeys},
    {"id": "r10-plan-check-command",
     "source": "round 10, item 14 (R68): plan-check writes plan-check/<id>/<content>@<head>.json and exits 0 when all "
               "pass, 3 when one fails, 2 refused with no receipt",
     "compiled": r10_plan_check_cli},
    {"id": "r10-plan-text-outside-the-binding",
     "source": "round 10, item 14 (R68): recompile leaves the plan_text check out of test_binding, and bind records it as "
               "a plan-side surface routed to its plan-check receipt",
     "compiled": r10_plan_binding},
    {"id": "r10-list-checks-names-the-new-and-changed-checks",
     "source": "round 10, item 15: --list-checks has a row for each new check, the changed rows say what changes from "
               "0.13.0, share-chain prints its hand-off binding, and the footer is compiler 0.13.0",
     "compiled": r10_listing},
    {"id": "r10c-never-built-held",
     "source": "round 10 third follow-up, item 1 (R79): a held entry on a contract-only unit, a compatibility disposition "
               "and a governance-document unit passes; one on a buildable unit another WorkNode holds is refused",
     "problems_lack": [("r10c_held_never_built", "reaches NU-002: a held entry"),
                       ("r10c_held_never_built", "reaches NU-003: a held entry"),
                       ("r10c_held_never_built", "reaches GL-001: a held entry")],
     "problems_hold": [("r10c_held_never_built", "WN-N-001: reaches NU-005: a held entry, but NU-005 is neither a source "
                                                 "unit of this WorkNode nor a never-built unit")],
     "compiled": r10c_nu},
    {"id": "r10c-packet-marks",
     "source": "round 10 third follow-up, item 1 (R79): a 0.13.0 packet marks each reached unit built by WN-..., "
               "buildable: no WorkNode yet, or never built: contract only, compatibility disposition or governance "
               "document; a WorkNode an earlier version compiled re-renders with the earlier compiler's digest",
     "compiled": r10c_marks},
    {"id": "r10c-unclaimed-never-built-note",
     "source": "round 10 third follow-up, item 1 (R79): each reached never-built unit with live criteria that no held "
               "entry claims is a reaches-listed note on every run, naming its reachers and, for a contract-only unit, "
               "the receipt's context_only carried_by; a set-mate's held entry clears it",
     "notes_hold": [("r10c_unclaimed", R10C_NU_UNCLAIMED), ("r10c_unclaimed", R10C_COMPAT_UNCLAIMED),
                    ("r10c_unclaimed", R10C_GLOSSARY_UNCLAIMED), ("r10c_unclaimed_gate", R10C_NU_UNCLAIMED),
                    ("r10c_unclaimed_bare", R10C_NU_UNCLAIMED_BARE),
                    ("r10c_claimed", R10C_COMPAT_UNCLAIMED)],
     "problems_lack_notes": [("r10c_claimed", "never-built unit NU-002")],
     "problems_lack": [("r10c_unclaimed_gate", "never-built unit")]},
    {"id": "r10c-reach-per-rule",
     "source": "round 10 third follow-up, item 2 (R80): held and outside entries for one contract in two WorkNodes of the "
               "set pass; outside for a set-mate's whole source unit is refused and for its part source unit passes; one "
               "rule held twice is refused; an empty held rules list passes; an empty outside list is refused by the "
               "schema",
     "problems_lack": [("r10c_side_by_side", "reaches NU-002"), ("r10c_outside_part", "reaches NU-005: an outside entry"),
                       ("r10c_held_empty", "reaches NU-002"), ("r10c_held_empty", "envelope reaches")],
     "problems_hold": [("r10c_outside_whole", "WN-N-002: reaches NU-005: an outside entry, but WN-N-003 of set N holds it "
                                              "whole as a source unit (unit_parts whole)"),
                       ("r10c_held_twice", "WN-N-001: reaches NU-002 rule criterion:NU-002-A001: held by both WN-N-001 "
                                           "and WN-N-004 of set N"),
                       ("r10c_outside_empty", "WN-N-004: envelope reaches/0")]},
    {"id": "r10c-rule-keys",
     "source": "round 10 third follow-up, item 3 (R84): %23 inside a pointer, ~1 and ~0 tokens, an encoded path and a "
               "resolving key pass; a raw # in the pointer, lower-case hex, a bare %, a missing file, a .. segment and a "
               "pointer that does not resolve are refused; reaches-form refuses on a hand-off run for a WorkNode an "
               "earlier version compiled",
     "problems_lack": [(f"r10c_key_{name}", "rule key") for name in R10C_KEYS_PASS],
     "problems_hold": [(f"r10c_key_{name}", f"reaches ZE-001: rule key {key!r} {fragment}")
                       for name, (key, fragment) in R10C_KEYS_REFUSED.items()]
                      + [("r10c_reach_old_gate", "WN-P-002: reaches ZE-001: via names ZE-009")]},
    {"id": "r10c-set-files",
     "source": "round 10 third follow-up, item 4 (R82): bind reads a WorkGraph WorkNode from its --worknodes file over "
               "its skeleton and names the file and sha256; a skeleton claims nothing and is listed; a WorkNode with "
               "neither is refused, naming it; enforcers are found per rule; source units come from the coverage map "
               "when a receipt row has no unit_ids",
     "notes_hold": [("r10c_units_uncovered", "reaches has no entry for 1 outside contracts"),
                    ("r10c_units_covered", "WN-P-009 has neither a --worknodes file nor a skeleton")],
     "problems_lack_notes": [("r10c_units_covered", "outside contracts")],
     "compiled": r10c_files},
    {"id": "r10c-deferred-checks",
     "source": "round 10 third follow-up, item 5 (R78): bind --landed lists an outside check whose enforcer has not "
               "landed and an owned journey's check with an unlanded WorkNode in deferred_checks; after the landings the "
               "list is empty; without --landed there is no deferred_checks",
     "compiled": r10c_deferred},
    {"id": "r10c-interface-form",
     "source": "round 10 third follow-up, item 6 (R81): each declaration kind passes; a module path alone and a sentence "
               "are refused, from 0.13.0 on every run, a note on an earlier WorkNode's ordinary run and refused on its "
               "hand-off run; the uses problem names the third remedy",
     "problems_hold": [("r10c_interface_new", R10C_INTERFACE_SENTENCE),
                       ("r10c_interface_old_gate", R10C_INTERFACE_SENTENCE)],
     "notes_hold": [("r10c_interface_old", R10C_INTERFACE_SENTENCE)],
     "compiled": r10c_interface},
    {"id": "r10c-list-checks-prints-the-third-follow-up-rows",
     "source": "round 10 third follow-up, item 7: the new interface-form row and the changed reaches-form, "
               "reaches-listed, bind and bind-receipt rows, and the footer stays compiler 0.13.0",
     "compiled": r10c_list_checks},
    {"id": "r10d-build-attempt-brief-marks-deferred-checks",
     "source": "round 10 fourth follow-up, item 1 (R86): brief --bind-receipt marks a deferred item check and a deferred "
               "journey check not in this build with their reasons, drops their completion commands, the headers no "
               "longer ask for their tests, and the brief receipt records the binding receipt's path and sha256",
     "compiled": r10d_build_brief},
    {"id": "r10d-build-attempt-brief-plain-when-nothing-deferred",
     "source": "round 10 fourth follow-up, item 1 (R86): a dispatch receipt with an empty deferred_checks and no "
               "rebuild_of gives the plain brief byte for byte",
     "compiled": r10d_plain_bound},
    {"id": "r10d-rebuild-of",
     "source": "round 10 fourth follow-up, items 1 and 2 (R86): bind --landed naming the WorkNode itself writes "
               "rebuild_of, absent otherwise, and the brief adds the rebuild line",
     "compiled": r10d_rebuild},
    {"id": "r10d-bind-receipt-refused",
     "source": "round 10 fourth follow-up, item 1 (R86): a binding receipt for another content_sha256 and the gate's "
               "receipt (dispatch not true) are refused and nothing is written",
     "compiled": r10d_bind_refused},
    {"id": "r10d-checks-attempt-brief",
     "source": "round 10 fourth follow-up, item 2 (R86, R87): the checks attempt renders only the deferred checks with "
               "their lines, the enforcer's landed commit and interface lines, the listed WorkNode's landed commit, the "
               "tests/ files, no product code change, the broken-copy patches, the stub patch for a changes check, the "
               "coordinator's runs, and records both receipts",
     "compiled": r10d_attempt},
    {"id": "r10d-checks-attempt-refused",
     "source": "round 10 fourth follow-up, item 2 (R86, R87): a current receipt still listing a deferred check and an "
               "enforcer file whose sha256 changed are refused",
     "compiled": r10d_attempt_refused},
    {"id": "r10d-plan-only-worknodes",
     "source": "round 10 fourth follow-up, item 3 (R90): bind never counts a plan-only holder as an enforcer, "
               "reaches-form refuses an entry on a plan-only WorkNode naming the contract, and reaches-listed asks it "
               "for none",
     "problems_hold": [("r10d_plan_entry", "WN-P-001: reaches ZE-001: an entry on a plan-only WorkNode (it holds a "
                                           "plan_text check)")],
     "problems_lack": [("r10d_code_entry", "plan-only")],
     "problems_lack_notes": [("r10d_plan_listed", "reaches has no entry")],
     "notes_hold": [("r10d_code_listed", "reaches has no entry for 1 outside contracts")],
     "compiled": r10d_plan_bind},
    {"id": "r10d-entry-forms",
     "source": "round 10 fourth follow-up, item 4 (R85): held with outside and outside with and without base_module pass; "
               "two held, two plain outside, two outside with base_module, not_reached beside another entry and one rule "
               "key in two entries are refused",
     "problems_lack": [("r10d_form_held_outside", "reaches NU-002"), ("r10d_form_outside_both", "reaches NU-002")],
     "problems_hold": [("r10d_form_held_twice", f"WN-N-001: reaches NU-002: 2 held entries; {R10D_FORM_RULE}"),
                       ("r10d_form_outside_twice", f"WN-N-001: reaches NU-002: 2 outside entries without base_module; "
                                                   f"{R10D_FORM_RULE}"),
                       ("r10d_form_based_twice", f"WN-N-001: reaches NU-002: 2 outside entries with base_module; "
                                                 f"{R10D_FORM_RULE}"),
                       ("r10d_form_not_reached_beside", "WN-N-001: reaches NU-002: a not_reached entry beside 1 other "
                                                        "entry for the contract; a not_reached entry stands alone"),
                       ("r10d_form_key_twice", "WN-N-001: reaches NU-002 rule criterion:NU-002-A001: in 2 entries for "
                                               "the contract; a rule and surface are in at most one of them")]},
    {"id": "r10d-key-spelling",
     "source": "round 10 fourth follow-up, item 5 (R91 L3): a %XX for a letter, a pointer / and a ~ is refused naming "
               "the key and the character to write; %20 and %23 pass",
     "problems_lack": [(f"r10d_key_{name}", "rule key") for name in R10D_KEYS_PASS],
     "problems_hold": [(f"r10d_key_{name}", f"WN-P-001: reaches ZE-001: rule key {key!r} {fragment}")
                       for name, (key, fragment) in R10D_KEYS_REFUSED.items()]},
    {"id": "r10d-worknodes-folders",
     "source": "round 10 fourth follow-up, item 6 (R91 L6): a --worknodes folder is read for its WN-<id>.json files "
               "only, not recursively; a folder with none is refused in words; --worknodes given twice reads both",
     "compiled": r10d_sets},
    {"id": "r10d-unclaimed-rule-note",
     "source": "round 10 fourth follow-up, item 7 (R91 L1, L2): with no claim the unit note; with a partial claim a note "
               "for each outside rule no held entry lists and none for the held rule; each says the claimant's held "
               "entry is added by a redraft",
     "notes_hold": [("r10d_partial", R10D_PARTIAL), ("r10d_unclaimed", R10C_NU_UNCLAIMED + R10D_SETTLE)],
     "problems_lack_notes": [("r10d_partial", "rule criterion:NU-002-A001, listed by"),
                             ("r10d_partial", "NU-002 [never built: contract only] has 1 live criteria")]},
    {"id": "r10d-list-checks-prints-the-fourth-follow-up-rows",
     "source": "round 10 fourth follow-up, item 8: the changed reaches-form, reaches-listed, bind, bind-receipt and "
               "brief-receipt rows, the brief usage for --bind-receipt and --checks-attempt, and the footer stays "
               "compiler 0.13.0",
     "compiled": r10d_list_checks},
]


R10E_KEY = "criterion:BE-001-A001"
R10E_TILDE = {"~": {"type": "string"}, "/": {"type": "string"}}
R10E_KEYS_PASS = {"tilde_zero": "schema:Plans/tilde.schema.json#/~0", "tilde_one": "schema:Plans/tilde.schema.json#/~1"}
R10E_KEYS_REFUSED = {
    "empty_segment": ("schema:Plans//x.json#/a", "has an empty path segment in 'Plans//x.json'"),
    "tilde_two": ("schema:Plans/tilde.schema.json#/~2", "has the pointer token '~2' with a ~ not followed by 0 or 1"),
    "tilde_alone": ("schema:Plans/tilde.schema.json#/~", "has the pointer token '~' with a ~ not followed by 0 or 1")}
R10E_GAP = {"case": "a full store refuses the write", "reason": "no_route"}
R10E_GAP_NULL = "test gap 'a full store refuses the write' (no_route) has decision_id null"
R10E_RECORD = {"decision_id": "MD-ZE-001", "source": "managing_decision", "plan_unit_ids": ["ZE-001"], "overrides_text": False,
               "tier": "safest_reading", "evidence": [{"ref": ZETA_DOC, "text": "The store keeps records."}]}
R10E_RED_FIRST = ("Red first: your first commit (the checks commit) adds the checks and a neutral stub that compiles for each "
                  "item this WorkNode adds; an item that already exists on the base keeps its base body there, and your "
                  "change to it comes in later commits. On that commit each `changes` check fails for its stated reason "
                  "(Fails on the base because), and each `stays` check passes, as on the base.")
R10E_STUB_PATCH = ("- `.pmb/stub.patch`: puts this WorkNode's own items back as its first build's checks commit had them "
                   "(neutral stubs that compile for the items it added, the bodies they had before its first landing for "
                   "the items it changed) and changes nothing else")
R10E_BASE = dict(R10_USES_BASE, **{"crates/zeta/src/lib.rs": "pub mod store;\npub mod clock;\n",
                                   "crates/zeta/src/clock.rs": "pub struct Clock;\n"})
R10E_FIXTURE = {"case_count": 1, "cases": [{"id": "row-1", "input": "a", "returns": "a"}], "excluded": [],
                "guide": {"input": "one record key, read as written"}}
R10E_LATE_INTERFACE = ["pub fn verify(record: &Record) -> bool"]
R10E_DROPPED = {"action_id": "act.dropped", "gui_consumer": "status.dropped"}
R10E_RETIRED = {"action_id": "act.retired", "gui_consumer": "status.retired", "status": "retired"}
R10E_DUPLICATE = {"what": "a second reader of the same rows", "reason": "the pilot reads them twice on purpose",
                  "evidence": "Plans/Zeta.md#zeta-reader", "approved_by": "lead", "approved_at": "2026-12-06T12:00:00Z",
                  "approval_ref": "MD-ZE-002"}
R10E_OUTSIDE = ("An outside check calls each enforcer's surface directly, never through this WorkNode's code, and never "
                "reuses the enforcer's tests.")
R10E_STEMMED = re.compile(r"(?P<sha>[0-9a-f]{64})\.g(?P<generation>[0-9]+)\.(?P<base>gate|[0-9a-f]{40})\.(?P<n>[0-9]+)\.json")


def r10e_commit(folder: Path, message: str) -> str | None:
    if shutil.which("git") is None:
        return None
    for argv in (["init", "-q"], ["add", "--", "."],
                 ["-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "commit", "-qm", message]):
        subprocess.run(["git", *argv], cwd=folder, check=True, capture_output=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=folder, check=True, capture_output=True, text=True).stdout.strip()


def r10e_receipts(folder: Path, kind: str) -> list[Path]:
    named = [(R10E_STEMMED.fullmatch(path.name), path) for path in folder.rglob("*.json")]
    chosen = [(int(match["generation"]), int(match["n"]), path) for match, path in named
              if match and (match["base"] == "gate") == (kind == "gate")]
    return [path for _, _, path in sorted(chosen)]


def r10e_json(path: Path | None) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path is not None and path.exists() else None


def r10e_renamed(document: dict[str, Any], old: str, new: str, set_name: str) -> dict[str, Any]:
    snake_old, snake_new = old.lower().replace("-", "_"), new.lower().replace("-", "_")
    moved = json.loads(json.dumps(document).replace(old, new).replace(snake_old, snake_new))
    moved["set"] = set_name
    return moved


def r10e_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    kit = found["r10c_kit"]
    entry, reaching, rendered = kit["entry"], kit["reaching"], kit["rendered"]
    tags = module.T3Tags(root / "t3/t3-tags.json")
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": module.T3Refs(root / "refs-full"),
            "base_root": root / "base_targets"}
    folder = root / "r10e"
    base, shown = kit["base"], kit["shown"] / "compile-receipt.json"
    claimant = json.loads(kit["claimant"].read_text(encoding="utf-8"))
    landing = json.dumps({"WN-P-003": "a" * 40})
    claimant_file = str(saved(folder / "late/claimant", [dict(claimant, interface=list(R10D_INTERFACE))])[0])

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10_error"] = (f"{found.get('round10_error', '')} fifth follow-up {name}: "
                                      f"{type(error).__name__} {error};")

    def ruled(key: str, checked: bool = True, **more: Any) -> dict[str, Any]:
        return {"rule": key, "check_ids": ["OWN_CHECK"] if checked else [], **more}

    def shaped(contract: str, via: list[str], side: str, *rules: dict[str, Any], **more: Any) -> dict[str, Any]:
        return {"contract_unit_id": contract, "via": via, "side": side, "rules": list(rules), **more}

    def check(name: str, worknodes: list[dict[str, Any]], **options: Any) -> None:
        checks[name] = zeta_check(module, index, root, name, worknodes, **options)

    def stamped(worknode: dict[str, Any], version: str) -> dict[str, Any]:
        worknode["provenance"]["compiler_version"] = version
        return worknode

    def run(argv: list[str]) -> tuple[Any, list[str]]:
        return cli_runs(module, [["--root", str(root), *argv]])[0]

    def consumer(*rules: str, **more: Any) -> dict[str, Any]:
        return rendered(reaching(fresh("WN-P-002"), ["AL-001"], dict(entry("BE-001", ["AL-001"], "outside", *rules), **more)))

    def forms_part() -> None:
        check("r10e_surface_pass", [reaching(fresh("WN-P-001"), None,
                                             shaped("BE-001", ["ZE-001"], "held", ruled(R10E_KEY, surface="ZE-001")),
                                             shaped("BE-001", ["ZE-001"], "outside", ruled(R10E_KEY, surface="AL-001")))])
        check("r10e_surface_twice", [reaching(fresh("WN-P-001"), None,
                                              shaped("BE-001", ["ZE-001"], "held", ruled(R10E_KEY, surface="ZE-001")),
                                              shaped("BE-001", ["ZE-001"], "outside", ruled(R10E_KEY, surface="ZE-001")))])
        check("r10e_surface_whole", [reaching(fresh("WN-P-002"), None,
                                              shaped("BE-001", ["ZE-002"], "outside", ruled(R10E_KEY, surface="ZE-001"))),
                                     fresh("WN-P-001")])
        check("r10e_surface_unknown", [reaching(fresh("WN-P-001"), None,
                                                shaped("BE-001", ["ZE-001"], "outside", ruled(R10E_KEY, surface="ZE-404")))])

        check("r10e_shadowed_bare", [reaching(fresh("WN-P-001"), None,
                                              shaped("BE-001", ["ZE-001"], "outside", ruled(R10E_KEY, disposition="shadowed")))])
        check("r10e_shadowed_evidenced", [reaching(fresh("WN-P-001"), None, shaped(
            "BE-001", ["ZE-001"], "outside", ruled(R10E_KEY, disposition="shadowed", evidence=["Plans/Beta.md#be-001"])))])
        check("r10e_unchecked", [reaching(fresh("WN-P-001"), None,
                                          shaped("ZE-001", ["ZE-001"], "held", ruled("criterion:ZE-001-A001", False)))])

        def gapped(decision: str | None) -> dict[str, Any]:
            worknode = reaching(fresh("WN-P-001"), None, shaped("ZE-001", ["ZE-001"], "held", ruled(
                "criterion:ZE-001-A001", False, test_gaps=[dict(R10E_GAP, decision_id=decision)])))
            if decision is not None:
                worknode["decision_records"].append(dict(R10E_RECORD, decision_id=decision))
            return worknode

        check("r10e_gap_null", [gapped(None)])
        check("r10e_gap_null_gate", [gapped(None)], **gate)
        check("r10e_gap_routed", [gapped("MD-ZE-001")])
        check("r10e_gap_routed_gate", [gapped("MD-ZE-001")], **gate)
        routed_file = saved(folder / "routed", [rendered(gapped("MD-ZE-001"))])[0]
        found["r10e_routed"] = {"run": run(["bind", str(routed_file), "--out", str(folder / "routed-bind")]),
                                "receipts": [r10e_json(path) for path in r10e_receipts(folder / "routed-bind", "gate")]}

    attempt("forms", forms_part)

    def trace_part() -> None:
        traced = fresh("WN-P-005")
        found["r10e_trace_items"] = [list(item["source_acceptance_unit_ids"]) for item in traced["acceptance_items"]]
        moved = traced["acceptance_items"].pop()
        unjourneyed = copy.deepcopy(traced)
        journey_check = dict(copy.deepcopy(moved["check"]), check_id="zeta_purge_journey_keeps_live_records")
        traced["journeys"] = [{"journey_id": "J-r10e-purge", "worknode_ids": ["WN-P-006"], "action": moved["action"],
                               "result": moved["result"], "second_look": moved["second_look"], "check": journey_check,
                               "source_acceptance_unit_ids": list(moved["source_acceptance_unit_ids"])}]
        found["r10e_trace_moved"] = list(moved["source_acceptance_unit_ids"])
        check("r10e_trace_journey", [traced, fresh("WN-P-006")])
        check("r10e_trace_none", [unjourneyed, fresh("WN-P-006")])

    attempt("trace", trace_part)

    def adoption_part() -> None:
        adoption = folder / "adoption"
        roots = {}
        for name, text in (("gated", THETA_UNITS["TH-002"][1]),
                           ("adopted", f"The Theta exports are built by the native writer.\n{R10F_ASSIGNED} Native "
                                       "Theta export handling is required and NOT_RUN.")):
            plans = adoption / f"plans-{name}"
            binding_root(plans)
            plan_root(plans, THETA_DOC, dict(THETA_UNITS, **{"TH-002": (THETA_UNITS["TH-002"][0], text,
                                                                         *THETA_UNITS["TH-002"][2:])}))
            roots[name] = (plans, r10e_commit(plans, f"theta {name}"))
        ticket = fresh("WN-P-004")
        ticket["status"] = "blocked"
        ticket["state_history"] = [{"state": "checked", "at": "2026-12-06T10:00:00Z", "generation": 0},
                                   {"state": "blocked", "at": "2026-12-06T10:05:00Z", "generation": 0}]
        ticket["request"]["blocker_refs"] = ["producer_adoption:TH-002"]
        ticket["findings"].append({"finding_id": "F-TH-002-adoption-gate", "kind": "unsettled_detail", "plan_unit_id": "TH-002",
                                   "disposition": "open_gap", "severity": "medium",
                                   "text": "TH-002's native work waits on producer adoption."})
        ticket_file = saved(adoption / "set", [ticket])[0]
        lone_file = saved(adoption / "lone", [fresh("WN-P-001")])[0]
        adoption_graph = adoption / "graph/compile-receipt.json"
        adoption_graph.parent.mkdir(parents=True)
        shutil.copy(root / "a/compile-receipt.json", adoption_graph)

        def adopt(plans: Path, path: Path, unit: str, receipt: str) -> dict[str, Any]:
            before = path.read_bytes()
            code, lines = cli_runs(module, [["--root", str(plans), "unblock", str(path), "--adoption", unit, "--workgraph",
                                             str(adoption_graph), "--receipt", str(adoption / receipt)]])[0]
            return {"code": code, "lines": lines, "changed": path.read_bytes() != before, "after": r10e_json(path),
                    "receipt": r10e_json(adoption / receipt)}

        if roots["gated"][1] and roots["adopted"][1]:
            found["r10e_adoption"] = {"gated": adopt(roots["gated"][0], ticket_file, "TH-002", "gated.json"),
                                      "adopted": adopt(roots["adopted"][0], ticket_file, "TH-002", "adopted.json"),
                                      "lone": adopt(roots["adopted"][0], lone_file, "TH-002", "lone.json"),
                                      "head": roots["adopted"][1],
                                      "links": sorted(path.relative_to(adoption).as_posix()
                                                      for path in (adoption / "graph/unblock").rglob("*.json"))}

    attempt("adoption", adoption_part)

    def receipts_part() -> None:
        receipts = folder / "receipts"
        peer = copy.deepcopy(claimant)
        peer_file = saved(receipts / "peer", [peer])[0]
        reader = json.loads(kit["reader"].read_text(encoding="utf-8"))
        reader_file = saved(receipts / "reader", [reader])[0]
        reopened = dict(copy.deepcopy(reader), status="reopened", generation=1)
        reopened["state_history"] = list(reopened.get("state_history") or []) + [
            {"state": "intake_pending", "at": "2026-12-06T02:00:00Z", "generation": 0, "reason": "handed off"},
            {"state": "reopened", "at": "2026-12-06T03:00:00Z", "generation": 1, "reason": "a journey run failed"}]
        reopened_file = saved(receipts / "reopened", [reopened])[0]
        out = receipts / "bind"

        def bound(path: Path, *more: str) -> list[str]:
            return ["bind", str(path), "--out", str(out), "--base-root", str(base), "--workgraph", str(shown), "--worknodes",
                    str(peer_file), *more]

        steps: dict[str, Any] = {"first": run(bound(reader_file)), "first_tree": r8_tree(out)}
        steps.update(again=run(bound(reader_file)), again_tree=r8_tree(out))
        check("r10e_fresh_gate", [copy.deepcopy(reader)], keep_binding=True, bind_folder=out, **gate)
        peer["status"] = "landed"
        peer_file.write_text(json.dumps(peer, indent=1), encoding="utf-8")
        steps.update(peer=run(bound(reader_file)), peer_tree=r8_tree(out))
        steps.update(past=run(bound(reopened_file)), past_tree=r8_tree(out))
        peer["title"] = f"{peer['title']} (edited after bind)"
        peer_file.write_text(json.dumps(peer, indent=1), encoding="utf-8")
        check("r10e_stale_gate", [copy.deepcopy(reader)], keep_binding=True, bind_folder=out, **gate)
        steps.update(dispatch=run(bound(reader_file, "--landed", landing)),
                     reopened=run(bound(reopened_file, "--landed", landing)), last_tree=r8_tree(out),
                     content=module.content_sha256(reader), commit=found.get("r10c_commit"))
        found["r10e_receipts"] = steps

    attempt("receipts", receipts_part)

    def lineage_part() -> None:
        lineage = folder / "lineage"
        lout = lineage / "bind"
        graph_a = root / "a/compile-receipt.json"
        known = {state: str(root / "known" / state / "WN-P-001.json") for state in ("planned", "landed")}

        def recompiled_with(path: Path, state: str, out_folder: Path) -> tuple[Any, list[str]]:
            return run(["recompile", str(path), "--workgraph", str(graph_a), "--worknodes", known[state], "--bind",
                        str(out_folder)])

        def gate_bound(path: Path, out_folder: Path) -> tuple[Any, list[str]]:
            return run(["bind", str(path), "--out", str(out_folder), "--base-root", str(base), "--workgraph", str(graph_a)])

        def dispatch_bound(path: Path, out_folder: Path) -> tuple[Any, list[str]]:
            return run(["bind", str(path), "--out", str(out_folder), "--base-root", str(base), "--workgraph", str(graph_a),
                        "--landed", json.dumps({"WN-P-001": "f" * 40})])

        linked_file = saved(lineage / "set", [rendered(fresh("WN-P-002"))])[0]
        edited_file = saved(lineage / "edited", [rendered(fresh("WN-P-002"))])[0]
        eout = lineage / "edited-bind"
        flow: dict[str, Any] = {"planned": recompiled_with(linked_file, "planned", lout)}
        flow["before"] = module.content_sha256(r10e_json(linked_file))
        flow["gate"] = gate_bound(linked_file, lout)
        flow["refresh"] = recompiled_with(linked_file, "landed", lout)
        flow["after"] = module.content_sha256(r10e_json(linked_file))
        flow["link"] = r10e_json(lineage / "links/WN-P-002" / f"{flow['after']}.g0.json")
        flow["dispatch"] = dispatch_bound(linked_file, lout)
        check("r10e_link_dispatch", [r10e_json(linked_file)], keep_binding=True, keep_criteria=True, bind_folder=lout,
              base_root=base, for_dispatch=True)
        flow["edited_planned"] = recompiled_with(edited_file, "planned", eout)
        flow["edited_gate"] = gate_bound(edited_file, eout)
        edited = r10e_json(edited_file)
        edited["acceptance_items"][0]["action"] = f"{edited['acceptance_items'][0]['action']} Then read it once more."
        edited_file.write_text(json.dumps(edited, indent=1), encoding="utf-8")
        flow["edited_refresh"] = recompiled_with(edited_file, "landed", eout)
        flow["edited_after"] = module.content_sha256(r10e_json(edited_file))
        flow["edited_link"] = (lineage / "links/WN-P-002" / f"{flow['edited_after']}.g0.json").exists()
        flow["edited_dispatch"] = dispatch_bound(edited_file, eout)
        check("r10e_link_edited_dispatch", [r10e_json(edited_file)], keep_binding=True, keep_criteria=True, bind_folder=eout,
              base_root=base, for_dispatch=True)
        only = lineage / "dispatch-only/WN-P-002"
        only.mkdir(parents=True)
        for path in r10e_receipts(lout, "dispatch"):
            shutil.copy(path, only / path.name)
        check("r10e_dispatch_only", [r10e_json(linked_file)], keep_binding=True, keep_criteria=True,
              bind_folder=lineage / "dispatch-only", base_root=base, for_dispatch=True)
        duplicated = dict(r10e_json(linked_file), duplicate_allowed=[R10E_DUPLICATE])
        reworded = r10e_json(linked_file)
        reworded["acceptance_items"][0]["action"] = f"{reworded['acceptance_items'][0]['action']} Twice."
        for name, document in (("duplicated", duplicated), ("reworded", reworded)):
            flow[name] = run(["link", str(saved(lineage / name, [document])[0]), "--before", str(linked_file), "--kind",
                              "duplicate_allowed", "--bind", str(lout)])
        flow["duplicated_sha"] = module.content_sha256(duplicated)
        flow["duplicated_link"] = r10e_json(lineage / "links/WN-P-002" / f"{flow['duplicated_sha']}.g0.json")

        user = fresh("WN-P-002")
        user["uses"] = [{"name": "RecordId", "from": "zeta::store", "why": "reads the ids the store gives"}]
        user["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": ["zeta::store::RecordId"]},
                                 {"worknode_id": "WN-P-004", "state": "planned", "provides": []}]
        user = rendered(user)
        landed_user = copy.deepcopy(user)
        for prerequisite in landed_user["prerequisites"]:
            prerequisite["state"] = "landed"
        providers = {}
        for name, worknode_id, interface in (("provider", "WN-P-001", ["pub struct RecordId(u64)"]),
                                             ("quiet", "WN-P-004", ["pub fn sweep()"]),
                                             ("plain", "WN-P-001", ["pub fn store(record: Record) -> RecordId"]),
                                             ("sweeper", "WN-P-004", ["pub struct RecordId(u64)"])):
            document = fresh(worknode_id)
            document["interface"] = interface
            providers[name] = str(saved(lineage / "providers" / name, [document])[0])
        user_file = saved(lineage / "user-before", [user])[0]
        landed_file = saved(lineage / "user-after", [landed_user])[0]
        pout = lineage / "provider-bind"
        both = json.dumps({"WN-P-001": "f" * 40, "WN-P-004": "e" * 40})
        flow["provider"] = {
            "gate": run(["bind", str(user_file), "--out", str(pout), "--base-root", str(base), "--worknodes",
                         providers["provider"], providers["quiet"]]),
            "link": run(["link", str(landed_file), "--before", str(user_file), "--kind", "refresh", "--bind", str(pout)]),
            "differ": run(["bind", str(landed_file), "--out", str(pout), "--base-root", str(base), "--landed", both,
                           "--worknodes", providers["plain"], providers["sweeper"]]),
            "same": run(["bind", str(landed_file), "--out", str(pout), "--base-root", str(base), "--landed", both,
                         "--worknodes", providers["provider"], providers["quiet"]]),
            "gate_name": next((path.name for path in r10e_receipts(pout, "gate")), None)}
        found["r10e_lineage"] = flow

    attempt("lineage", lineage_part)

    def enforcers_part() -> None:
        enforcing = folder / "enforcers"
        split_member = r10e_renamed(fresh("WN-P-005"), "WN-P-005", "WN-S1-005", "S1")
        split_member["request"]["source_plan_unit_ids"] = ["BE-001"]
        split_member["reaches"] = [shaped("BE-001", ["BE-001"], "held", {"rule": "failure:beta_mismatch",
                                                                          "check_ids": ["zeta_check"]})]
        throwaway = r10e_renamed(claimant, "WN-P-003", "WN-L-003", "L")
        holder = r10e_renamed(fresh("WN-P-001"), "WN-P-001", "WN-P-007", "P")
        holder["request"]["source_plan_unit_ids"] = ["BE-001"]
        holder.pop("reaches", None)
        files = {name: str(saved(enforcing / name, [document])[0]) for name, document in (
            ("split", split_member), ("throwaway", throwaway), ("holder", holder), ("claimant", claimant))}
        sol_file = saved(enforcing / "sol", [consumer(R10E_KEY)])[0]
        stale_file = saved(enforcing / "stale", [consumer("failure:beta_stale")])[0]
        sol_out = enforcing / "sol-bind"
        sol_known = ["--worknodes", files["claimant"], files["split"], files["throwaway"]]
        sol_gate = ["bind", str(sol_file), "--out", str(sol_out), "--base-root", str(base), "--workgraph", str(shown), *sol_known]
        found["r10e_enforcers"] = {
            "sol_gate": run(sol_gate), "sol": run([*sol_gate, "--landed", landing]),
            "holder": run(["bind", str(stale_file), "--out", str(enforcing / "holder-bind"), "--base-root", str(base),
                           "--workgraph", str(shown), "--worknodes", files["split"], files["holder"]])}
        found["r10e_enforcers"].update(
            sol_receipt=r10e_json(next(iter(r10e_receipts(sol_out, "dispatch")), None)),
            holder_receipt=r10e_json(next(iter(r10e_receipts(enforcing / "holder-bind", "gate")), None)))

    attempt("enforcers", enforcers_part)

    def late_part() -> None:
        late_folder = folder / "late"
        late = r10e_renamed(claimant, "WN-P-003", "WN-P-008", "P")
        late["interface"] = list(R10E_LATE_INTERFACE)
        late_file = str(saved(late_folder / "late", [late])[0])
        reader_late = saved(late_folder / "consumer", [consumer(R10E_KEY)])[0]
        late_out = late_folder / "bind"

        def late_bind(*more: str) -> list[str]:
            return ["bind", str(reader_late), "--out", str(late_out), "--base-root", str(base), "--workgraph", str(shown),
                    *more]

        stages: dict[str, Any] = {"gate": run(late_bind("--worknodes", claimant_file)),
                                  "first": run(late_bind("--landed", landing, "--worknodes", claimant_file))}
        first_receipt = r10e_receipts(late_out, "dispatch")[-1]
        stages["claimed"] = run(late_bind("--landed", landing, "--since", str(first_receipt), "--worknodes", claimant_file,
                                          late_file))
        claimed_receipt = r10e_receipts(late_out, "dispatch")[-1]
        stages["landed"] = run(late_bind("--landed", json.dumps({"WN-P-003": "a" * 40, "WN-P-008": "d" * 40}), "--since",
                                         str(first_receipt), "--worknodes", claimant_file, late_file))
        landed_receipt = r10e_receipts(late_out, "dispatch")[-1]
        stages["brief"] = run(["brief", str(reader_late), "--out", str(late_folder / "briefs/attempt.md"), "--checks-attempt",
                               str(first_receipt), "--bind-receipt", str(landed_receipt), "--base-root", str(base)])
        stages.update(first_path=str(first_receipt), first_sha=hashlib.sha256(first_receipt.read_bytes()).hexdigest(),
                      first_receipt=r10e_json(first_receipt), claimed_receipt=r10e_json(claimed_receipt),
                      landed_receipt=r10e_json(landed_receipt),
                      text=(late_folder / "briefs/attempt.md").read_text(encoding="utf-8")
                      if (late_folder / "briefs/attempt.md").exists() else None,
                      check_id=consumer(R10E_KEY)["acceptance_items"][0]["check"]["check_id"],
                      files={"claimant": claimant_file, "late": late_file})
        moduled_file = saved(late_folder / "moduled", [consumer(R10E_KEY, base_module="zeta::store")])[0]

        def moduled_bind(out_name: str, *more: str) -> list[str]:
            return ["bind", str(moduled_file), "--out", str(late_folder / out_name), "--base-root", str(base), "--workgraph",
                    str(shown), *more]

        stages["moduled_gate"] = run(moduled_bind("moduled-bind"))
        stages["moduled_claimed_gate"] = run(moduled_bind("moduled-claimed", "--worknodes", claimant_file))
        stages["moduled_dispatch"] = run(moduled_bind("moduled-bind", "--landed", landing, "--worknodes", claimant_file))
        stages["moduled_receipt"] = r10e_json(next(iter(r10e_receipts(late_folder / "moduled-bind", "dispatch")), None))
        stages["moduled_claimed_tree"] = r8_tree(late_folder / "moduled-claimed")
        found["r10e_late"] = stages

    attempt("late", late_part)

    def rich_part() -> None:
        rich_folder = folder / "rich"
        rich_base, rich_commit = r8_git_base(root, "r10e_base", R10E_BASE)
        rich = reaching(fresh("WN-P-002"), ["AL-001"], entry("BE-001", ["AL-001"], "outside", R10E_KEY))
        fixture_text = json.dumps(R10E_FIXTURE, indent=1)
        rich_check = rich["acceptance_items"][0]["check"]
        rich_check["fixtures"] = [{"path": "fixtures/zeta_rows.json",
                                   "sha256": hashlib.sha256(fixture_text.encode("utf-8")).hexdigest()}]
        rich_check["inputs"] = list(rich_check.get("inputs") or []) + ["Plans/zeta.schema.json"]
        rich["request"]["read_set"] = list(rich["request"].get("read_set") or []) + ["Plans/zeta.schema.json"]
        rich["request"]["write_set_candidates"] = list(rich["request"]["write_set_candidates"]) + R10D_TESTS[:1]
        rich["exact_tokens"] = ["ZETA_ROW_LIMIT"]
        rich["negative_constraints"] = [{"text": "Never read the wall clock.", "plan_unit_id": "AL-001"}]
        rich["uses"] = [{"name": "Clock", "from": "zeta::clock", "why": "time through the clock seam, never a real clock"}]
        rich = rendered(rich)
        rich_file = saved(rich_folder / "set", [rich])[0]
        (rich_folder / "set/fixtures").mkdir()
        (rich_folder / "set/fixtures/zeta_rows.json").write_text(fixture_text, encoding="utf-8")
        rich_out = rich_folder / "bind"

        def rich_bind(*more: str) -> list[str]:
            return ["bind", str(rich_file), "--out", str(rich_out), "--base-root", str(rich_base), "--workgraph", str(shown),
                    "--worknodes", claimant_file, *more]

        attempt_runs = {"gate": run(rich_bind()), "waiting": run(rich_bind("--landed", "{}"))}
        waiting_receipt = r10e_receipts(rich_out, "dispatch")[-1] if r10e_receipts(rich_out, "dispatch") else None
        attempt_runs["landed"] = run(rich_bind("--landed", landing))
        landed_rich = r10e_receipts(rich_out, "dispatch")[-1] if r10e_receipts(rich_out, "dispatch") else None
        attempt_runs["brief"] = run(["brief", str(rich_file), "--out", str(rich_folder / "briefs/attempt.md"),
                                     "--checks-attempt", str(waiting_receipt), "--bind-receipt", str(landed_rich),
                                     "--base-root", str(rich_base)])
        attempt_runs["text"] = ((rich_folder / "briefs/attempt.md").read_text(encoding="utf-8")
                                if (rich_folder / "briefs/attempt.md").exists() else None)
        attempt_runs["check_id"] = rich_check["check_id"]
        attempt_runs["commit"] = rich_commit
        found["r10e_attempt"] = attempt_runs

    attempt("rich", rich_part)

    def visual_part() -> None:
        def visual(artifact: str | None, version: str | None = None) -> dict[str, Any]:
            worknode = fresh("WN-P-003")
            worknode["acceptance_items"][0]["check"].update(level="visual", oracle="screenshot", required_artifact=artifact)
            return stamped(worknode, version) if version else worknode

        check("r10e_visual_old", [visual(None, "0.3.0")])
        check("r10e_visual_old_gate", [visual(None, "0.3.0")], **gate)
        check("r10e_visual_new", [visual(None)])
        check("r10e_visual_pass", [visual("shots/zeta-status.png")])
        found["r10e_usage"] = cli_runs(module, [["--help"]])[0]
        found["r10e_visual_listed"] = module.render_test_binding(visual("shots/zeta-status.png"), index)["expected_artifacts"]

    attempt("visual", visual_part)

    def keys_part() -> None:
        (root / "Plans/tilde.schema.json").write_text(json.dumps(R10E_TILDE), encoding="utf-8")
        for name, key in {**R10E_KEYS_PASS, **{name: key for name, (key, _) in R10E_KEYS_REFUSED.items()}}.items():
            check(f"r10e_key_{name}", [reaching(fresh("WN-P-001"), None, entry("ZE-001", ["ZE-001"], "held", key))])

    attempt("keys", keys_part)

    def wiring_part() -> None:
        wiring = folder / "wiring"
        shutil.copytree(root / "Plans", wiring / "Plans")
        shutil.copy(root / "worknode.schema.json", wiring / "worknode.schema.json")
        contract = wiring / ZETA_BINDINGS
        contract.write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS + [R10E_DROPPED]}), encoding="utf-8")
        earlier = r10e_commit(wiring, "plans with act.dropped")
        contract.write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS + [R10E_RETIRED]}), encoding="utf-8")
        later = r10e_commit(wiring, "act.dropped removed, act.retired kept retired")
        found["r10e_wiring_heads"] = (earlier, later)
        if earlier and later:
            wiring_index = module.PlanIndex(wiring, None)
            row = {"handler_location": None, "kind": "local_action", "sides": ["element", "command"]}
            dropped = dict(row, ui_element_id="status.dropped", ui_command_id="act.dropped",
                           contract_ref=f"{ZETA_BINDINGS}#local_actions/act.dropped")
            for name, wired_row in (("retired", dict(row, ui_element_id="status.retired", ui_command_id="act.retired",
                                                     contract_ref=f"{ZETA_BINDINGS}#local_actions/act.retired")),
                                    ("prior", dict(dropped, prior_plan_head=earlier)), ("bare", dropped),
                                    ("wrong", dict(dropped, prior_plan_head=later))):
                worknode = fresh("WN-P-003")
                worknode["wiring"] = [wired_row]
                checks[f"r10e_removal_{name}"] = zeta_check(module, wiring_index, wiring, f"r10e_removal_{name}", [worknode])

    attempt("wiring", wiring_part)


def r10e_routed_bind(found: dict[str, Any]) -> list[str]:
    entry = found["r10e_routed"]
    receipt = (entry["receipts"] or [{}])[-1]
    rows = [(row.get("case"), row.get("decision_id"), row.get("test_gap_policy"), row.get("rule"), row.get("rule_surface"))
            for row in receipt.get("test_gaps") or []]
    problems = []
    if entry["run"][0] != 0 or receipt.get("verdict") != "bound":
        problems.append(f"bind of a routed test gap gives {entry['run']!r}, verdict {receipt.get('verdict')!r}, gaps "
                        f"{receipt.get('gaps')!r}")
    if rows != [(R10E_GAP["case"], "MD-ZE-001", "block_completion", "criterion:ZE-001-A001", "ZE-001")]:
        problems.append(f"the receipt's test_gaps are {receipt.get('test_gaps')!r}")
    if any("test gap" in str(gap.get("missing")) for gap in receipt.get("gaps") or []):
        problems.append(f"the routed test gap is also in gaps: {receipt.get('gaps')!r}")
    return problems


def r10e_trace(found: dict[str, Any]) -> list[str]:
    moved = found["r10e_trace_moved"]
    journeyed, bare = found["checks"]["r10e_trace_journey"][0], found["checks"]["r10e_trace_none"][0]
    problems = [] if moved else [f"WN-P-005's last item traces nothing: {found['r10e_trace_items']!r}"]
    for unit in moved:
        text = f"WN-P-005: acceptance unit {unit} has no item or journey"
        if text in journeyed:
            problems.append(f"an owned journey tracing {unit} still gives {text!r}")
        if text not in bare:
            problems.append(f"with neither an item nor a journey tracing {unit}, the problems are {bare!r}")
    return problems


def r10e_adoption(found: dict[str, Any]) -> list[str]:
    if "r10e_adoption" not in found:
        return ["git is missing, so the adoption fixtures have no plans head"]
    entry = found["r10e_adoption"]
    gated, adopted, lone = entry["gated"], entry["adopted"], entry["lone"]
    problems = []
    if gated["code"] != 3 or gated["changed"] or not any("is still adoption-gated" in line for line in gated["lines"]):
        problems.append(f"unblock --adoption of a gated unit exits {gated['code']!r}, changed {gated['changed']!r}: "
                        f"{gated['lines']!r}")
    after = adopted["after"] or {}
    request = after.get("request") or {}
    finding = next((item for item in after.get("findings") or [] if item.get("finding_id") == "F-TH-002-adoption-gate"), {})
    if adopted["code"] != 0 or (request.get("blocker_refs"), after.get("status"), request.get("status"),
                                finding.get("disposition")) != ([], "checked", "request_draft", "resolved") or \
            f"Resolved at plans head {entry['head']}" not in str(finding.get("text")) or \
            "current assignments" not in str(finding.get("text")):
        problems.append(f"unblock --adoption at a head where TH-002 is no longer gated gives {adopted['lines']!r}: "
                        f"blocker_refs {request.get('blocker_refs')!r}, status {after.get('status')!r}, finding {finding!r}")
    if len(entry["links"]) != 1:
        problems.append(f"the adoption wrote links {entry['links']!r}")
    if lone["code"] != 2 or lone["changed"] or not any("has no native ticket among the files given" in line
                                                       for line in lone["lines"]):
        problems.append(f"unblock --adoption with no native ticket gives {lone['code']!r}: {lone['lines']!r}")
    return problems


def r10e_receipt_names(found: dict[str, Any]) -> list[str]:
    entry = found["r10e_receipts"]
    stem, commit = f"WN-P-002/{entry['content']}", entry["commit"]
    problems = []
    if entry["first"][0] != 0 or set(entry["first_tree"]) != {f"{stem}.g0.gate.1.json"}:
        problems.append(f"the first gate bind gives {entry['first']!r} and wrote {sorted(entry['first_tree'])!r}")
    if entry["again"][0] != 0 or entry["again_tree"] != entry["first_tree"] or not any(
            "matched, nothing written" in line for line in entry["again"][1]):
        problems.append(f"a rerun with the same inputs gives {entry['again']!r}")
    if entry["peer"][0] != 0 or set(entry["peer_tree"]) != {f"{stem}.g0.gate.1.json", f"{stem}.g0.gate.2.json"} or \
            entry["peer_tree"][f"{stem}.g0.gate.1.json"] != entry["first_tree"][f"{stem}.g0.gate.1.json"]:
        problems.append(f"a peer's status change gives {entry['peer']!r} and the tree {sorted(entry['peer_tree'])!r}")
    if entry["past"][0] != 0 or entry["past_tree"] != entry["peer_tree"] or not any(
            "no gate receipt written: dispatch binds it" in line for line in entry["past"][1]):
        problems.append(f"a gate bind past the gate gives {entry['past']!r} and the tree {sorted(entry['past_tree'])!r}")
    added = set(entry["last_tree"]) - set(entry["past_tree"])
    if commit and (entry["dispatch"][0], entry["reopened"][0]) != (0, 0) or commit and added != {
            f"{stem}.g0.{commit}.1.json", f"{stem}.g1.{commit}.1.json"}:
        problems.append(f"dispatch binds at generations 0 and 1 give {entry['dispatch']!r}, {entry['reopened']!r} and "
                        f"wrote {sorted(added)!r}")
    return problems


def r10e_lineage(found: dict[str, Any]) -> list[str]:
    flow = found["r10e_lineage"]
    problems = []
    if flow["gate"][0] != 0 or flow["refresh"][0] != 0 or flow["link"] != {
            "before": {"content_sha256": flow["before"], "generation": 0},
            "after": {"content_sha256": flow["after"], "generation": 0}, "kind": "refresh"}:
        problems.append(f"a refresh after the gate bind gives {flow['refresh']!r} and the link {flow['link']!r}")
    if flow["dispatch"][0] != 0:
        problems.append(f"bind --landed through the refresh link gives {flow['dispatch']!r}")
    if flow["edited_refresh"][0] != 0 or flow["edited_link"] or not any(
            "no refresh link: it changes" in line and "request.acceptance_criteria" in line
            for line in flow["edited_refresh"][1]):
        problems.append(f"a recompile that also re-renders an edited item gives {flow['edited_refresh']!r}, link written "
                        f"{flow['edited_link']!r}")
    if flow["edited_dispatch"][0] != 2 or not any("holds no gate binding receipt" in line
                                                  for line in flow["edited_dispatch"][1]):
        problems.append(f"bind --landed with no link back to the gate's content gives {flow['edited_dispatch']!r}")
    if flow["duplicated"][0] != 0 or (flow["duplicated_link"] or {}).get("before") != {
            "content_sha256": flow["after"], "generation": 0} or (flow["duplicated_link"] or {}).get("kind") != \
            "duplicate_allowed" or ((flow["duplicated_link"] or {}).get("after") or {}).get("generation") != 0:
        problems.append(f"link --kind duplicate_allowed with one added entry gives {flow['duplicated']!r}, link "
                        f"{flow['duplicated_link']!r}")
    if flow["reworded"][0] != 2 or not any(
            "1 difference lies outside a duplicate_allowed link: acceptance_items[0].action" in line
            for line in flow["reworded"][1]):
        problems.append(f"link --kind duplicate_allowed with an item change gives {flow['reworded']!r}")
    provider = flow["provider"]
    if provider["gate"][0] != 0 or provider["link"][0] != 0 or provider["same"][0] != 0:
        problems.append(f"the provider fixtures give gate {provider['gate']!r}, link {provider['link']!r}, same provider "
                        f"{provider['same']!r}")
    if provider["differ"][0] != 2 or not any(
            "uses RecordId from zeta::store (entry 1): the provider is WN-P-004 at dispatch, but the gate's binding receipt "
            f"{provider['gate_name']} names WN-P-001 for that entry" in line for line in provider["differ"][1]):
        problems.append(f"a provider that differs from the gate receipt across a link gives {provider['differ']!r}")
    return problems


def r10e_enforcers(found: dict[str, Any]) -> list[str]:
    entry = found["r10e_enforcers"]
    problems = []
    receipt = entry["sol_receipt"] or {}
    rules = [surface for surface in receipt.get("surfaces") or [] if surface.get("surface") == "reached_rule"]
    if entry["sol"][0] != 0 or [rule.get("enforcers") for rule in rules] != [[{"worknode_id": "WN-P-003",
                                                                              "commit": "a" * 40}]] or \
            receipt.get("deferred_checks") != [] or receipt.get("owner_build_gaps"):
        problems.append(f"Sol's case (landed claimant, an S1 member claiming another rule, an L copy) gives "
                        f"{entry['sol']!r}: rules {rules!r}, deferred {receipt.get('deferred_checks')!r}, owner gaps "
                        f"{receipt.get('owner_build_gaps')!r}")
    receipt = entry["holder_receipt"] or {}
    rules = [surface for surface in receipt.get("surfaces") or [] if surface.get("surface") == "reached_rule"]
    if entry["holder"][0] != 0 or [[enforcer.get("worknode_id") for enforcer in rule.get("enforcers") or []]
                                   for rule in rules] != [["WN-P-007"]]:
        problems.append(f"an unclaimed rule beside an S1 member claiming another rule and an unclaimed holder gives "
                        f"{entry['holder']!r}: rules {rules!r}")
    return problems


def r10e_late(found: dict[str, Any]) -> list[str]:
    entry = found["r10e_late"]
    check_id = entry["check_id"]
    problems = []
    first, claimed, landed = (entry[name] or {} for name in ("first_receipt", "claimed_receipt", "landed_receipt"))
    recheck = [{"check_id": check_id, "rule": R10E_KEY, "surface": "BE-001", "new_enforcers": ["WN-P-008"]}]
    if entry["first"][0] != 0 or first.get("deferred_checks") != [] or "recheck" in first:
        problems.append(f"the first dispatch bind gives {entry['first']!r}, deferred {first.get('deferred_checks')!r}")
    if entry["claimed"][0] != 0 or claimed.get("recheck") != recheck or [
            row.get("check_id") for row in claimed.get("deferred_checks") or []] != [check_id] or \
            claimed.get("since") != {"path": entry["first_path"], "sha256": entry["first_sha"]}:
        problems.append(f"bind --since after a late held claim gives {entry['claimed']!r}, recheck "
                        f"{claimed.get('recheck')!r}, deferred {claimed.get('deferred_checks')!r}, since "
                        f"{claimed.get('since')!r}")
    if entry["landed"][0] != 0 or landed.get("recheck") != recheck or landed.get("deferred_checks") != [
            {"check_id": check_id, "state": "ready", "reason": "every WorkNode in its waiting_on has landed",
             "waiting_on": []}]:
        problems.append(f"bind --since once the claimant landed gives {entry['landed']!r}, recheck {landed.get('recheck')!r}, "
                        f"deferred {landed.get('deferred_checks')!r}")
    text = entry["text"] or ""
    wanted = [f"Rewritten because: {R10E_KEY} on surface BE-001 has new enforcers WN-P-008, which the check's test was not "
              "written against", f"  - WN-P-003 at {'a' * 40}, interface from {entry['files']['claimant']}:",
              *[f"    - `{line}`" for line in R10D_INTERFACE],
              f"  - WN-P-008 at {'d' * 40}, interface from {entry['files']['late']}:",
              *[f"    - `{line}`" for line in R10E_LATE_INTERFACE], f"## Outside checks ({check_id})"]
    if entry["brief"][0] != 0:
        problems.append(f"brief --checks-attempt with a recheck gives {entry['brief']!r}")
    problems += [f"the checks-attempt brief for a recheck lacks {line!r}" for line in wanted if line not in text]
    moduled = entry["moduled_receipt"] or {}
    rules = [surface for surface in moduled.get("surfaces") or [] if surface.get("surface") == "reached_rule"]
    if entry["moduled_gate"][0] != 0 or entry["moduled_claimed_gate"][0] != 0 or not entry["moduled_claimed_tree"]:
        problems.append(f"gate binding with base_module gives {entry['moduled_gate']!r} alone and "
                        f"{entry['moduled_claimed_gate']!r} beside a claimant")
    if entry["moduled_dispatch"][0] != 0 or [(rule.get("route"), rule.get("base_module"), rule.get("enforcers"))
                                             for rule in rules] != [("base_and_enforcer_builds", "zeta::store", [
                                                 {"worknode_id": "WN-P-003", "commit": "a" * 40}])]:
        problems.append(f"dispatch binding with base_module and a later claimant gives {entry['moduled_dispatch']!r}, "
                        f"rules {rules!r}")
    return problems


def r10e_red_first(found: dict[str, Any]) -> list[str]:
    entry = r10d_brief_entry(found)
    texts = entry["texts"]
    problems = []
    if R10E_RED_FIRST not in (texts["plain"] or ""):
        problems.append("the build brief lacks the red-first line that keeps the base bodies of changed items")
    if R10D_REBUILD.format(commit="c" * 40) not in (texts["rebuild"] or ""):
        problems.append("the rebuild brief lacks the rebuild line that puts back the first build's checks commit")
    if R10E_STUB_PATCH not in (texts["attempt"] or ""):
        problems.append("the checks-attempt brief lacks the stub-patch line that puts back the first build's checks commit")
    if "replaces your own items with neutral stubs" in "".join(text or "" for text in texts.values()):
        problems.append("a brief still says the rebuild replaces every own item with a stub")
    return problems


def r10e_attempt(found: dict[str, Any]) -> list[str]:
    entry = found["r10e_attempt"]
    text = entry["text"] or ""
    if entry["brief"][0] != 0 or not text:
        return [f"brief --checks-attempt for a check with a fixture, a clock seam and exact tokens gives {entry['brief']!r}; "
                f"binds {entry['gate']!r}, {entry['waiting']!r}, {entry['landed']!r}"]
    wanted = ["Copy each fixture byte for byte from the WorkNode's folder into the matching tests/fixtures path of the "
              "write set, and never edit one: fixtures/zeta_rows.json.", "## Fixture guide", "### fixtures/zeta_rows.json",
              "1 rows; 0 excluded rows that are never run.", "- `input`: one record key, read as written",
              "## Names and codes to use exactly, and what never to do", "Exact: `ZETA_ROW_LIMIT`",
              "- Never: Never read the wall clock. (AL-001)", "## Time in tests",
              "A test takes time through the clock seam `zeta::clock::Clock`, never a wall-clock budget.",
              "## Files to read", "### Plans/zeta.schema.json", f"## Outside checks ({entry['check_id']})",
              R10E_OUTSIDE]
    return [f"the checks-attempt brief lacks {line!r}" for line in wanted if line not in text]


def r10e_visual_listed(found: dict[str, Any]) -> list[str]:
    listed = found["r10e_visual_listed"]
    return [] if "shots/zeta-status.png" in listed else [f"the rendered binding lists expected_artifacts {listed!r}"]


R10E_LISTED = {
    "reaches-form": ["a rule may name surface, a plan unit at --root (refused otherwise)",
                     "a rule's disposition (tests when absent) human_only, shadowed or named_gap needs evidence",
                     "a schema: key's path has no empty segment, its pointer's tokens use ~ only as ~0 or ~1, and a key "
                     "equals its own re-encoding after decoding"],
    "bind": ["<content_sha256>.g<generation>.gate.<n>.json",
             "bytes equal to the highest-numbered receipt of the name write nothing",
             "--since <receipt> with --landed lists in recheck each outside check whose rule and surface has an enforcer "
             "that receipt did not list", "never a WorkNode of set L, C or D for a WorkNode of another set"],
    "bind-receipt": ["fresh when its generation is the WorkNode's and every read_files sha256 is unchanged, with no links "
                     "read", "a dispatch receipt never counting"],
    "design-source": ["that missing-manifest refusal binds on --for-dispatch whatever version compiled the WorkNode"],
    "acceptance-unit-item": ["an owned journey whose source_acceptance_unit_ids hold it", "has no item or journey"],
    "unblock": ["--adoption <unit> at --root's plans head",
                "while the unit is still gated it exits 3 and changes nothing"],
    "wiring-resolve": ["resolves against the action's retired entry when the plan keeps one, and otherwise through "
                       "prior_plan_head"],
    "visual-artifact": ["names a required_artifact (not empty, not none), and the rendered binding lists it in "
                        "expected_artifacts"],
    "link": ["link <WorkNode> --before <earlier file> --kind <kind> writes links/<worknode_id>/<new "
             "content_sha256>.g<generation>.json"],
    "brief-receipt": ["also renders each check the current receipt lists in recheck, with every enforcer's interface lines "
                      "and landed commit"]}


def r10e_list_checks(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10E_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}: {flat[:300]!r}")
    visual = next((line for line in lines if re.search(r"\svisual-artifact\s{2,}", line)), "")
    if not visual.split() or visual.split()[0] != ROUND10:
        problems.append(f"the visual-artifact row is {visual!r}")
    if not lines or lines[-1].split(";")[0] != f"compiler {ROUND10}":
        problems.append(f"check --list-checks ends {lines[-1:]!r}")
    usage = " ".join(" ".join(found["r10e_usage"][1]).split())
    if "link" not in usage.split("{")[-1].split("}")[0].split(","):
        problems.append(f"the usage text names no link command: {usage[:400]!r}")
    return problems


R10E_CASES = [
    {"id": "r10e-one-rule-key-on-two-surfaces-passes",
     "source": "round 10e, item 1 (R92): one rule key in a held entry on a source-unit surface and in an outside entry on "
               "another surface passes, a held rule on a source unit passing whatever the contract unit is",
     "problems_lack": [("r10e_surface_pass", "reaches BE-001")]},
    {"id": "r10e-surfaces-refused",
     "source": "round 10e, item 1 (R92): the same rule and surface in two entries, an outside rule on a surface a "
               "set-mate holds whole, and a surface that is no plan unit are refused",
     "problems_hold": [("r10e_surface_twice", "reaches BE-001 rule criterion:BE-001-A001 on surface ZE-001: in 2 entries "
                                              "for the contract; a rule and surface are in at most one of them"),
                       ("r10e_surface_whole", "reaches BE-001 rule criterion:BE-001-A001 on surface ZE-001: an outside "
                                              "rule, but WN-P-001 of set P holds ZE-001 whole as a source unit"),
                       ("r10e_surface_unknown", "reaches BE-001 rule criterion:BE-001-A001: surface ZE-404 is not a plan "
                                                "unit at --root")]},
    {"id": "r10e-dispositions-need-evidence-and-checks-or-test-gaps",
     "source": "round 10e, item 2 (R93): shadowed without evidence and empty check_ids without test_gaps are refused; "
               "shadowed with evidence passes",
     "problems_hold": [("r10e_shadowed_bare", "reaches BE-001 rule criterion:BE-001-A001: disposition shadowed without "
                                              "evidence"),
                       ("r10e_unchecked", "reaches ZE-001 rule criterion:ZE-001-A001: no check_ids and no test_gaps")],
     "problems_lack": [("r10e_shadowed_evidenced", "without evidence")]},
    {"id": "r10e-unrouted-test-gap-is-a-note-and-refused-at-the-gate",
     "source": "round 10e, item 2 (R93): a test gap with decision_id null is a note naming the managing step on an "
               "ordinary run and refused on --for-gate",
     "notes_hold": [("r10e_gap_null", R10E_GAP_NULL)], "problems_lack": [("r10e_gap_null", "has decision_id null")],
     "problems_hold": [("r10e_gap_null_gate", R10E_GAP_NULL)]},
    {"id": "r10e-routed-test-gap-passes-the-gate-and-bind-lists-it-apart",
     "source": "round 10e, item 2 (R93): a test gap whose decision record is listed passes --for-gate, and bind lists it "
               "in test_gaps with block_completion and verdict bound",
     "problems_lack_notes": [("r10e_gap_routed", "test gap"), ("r10e_gap_routed_gate", "test gap")],
     "compiled": r10e_routed_bind},
    {"id": "r10e-journey-traces-an-acceptance-unit",
     "source": "round 10e, item 3 (R94), Sol's reproduction: an acceptance unit moved from an item to an owned journey is "
               "no problem; one neither an item nor a journey traces is 'has no item or journey'",
     "compiled": r10e_trace},
    {"id": "r10e-unblock-adoption",
     "source": "round 10e, item 4 (R95): unblock --adoption exits 3 with no change while the unit is gated, removes the "
               "blocker, resolves the finding with the plans head and restores the state before the block once it is not "
               "(R111: checked, short of the gate), and refuses a "
               "unit with no native ticket",
     "compiled": r10e_adoption},
    {"id": "r10e-numbered-receipts",
     "source": "round 10e, item 5 (R96): a rerun writes nothing, a peer's status change writes .2, a gate bind past the "
               "gate writes no gate receipt, and a reopened WorkNode's dispatch receipt has its own name",
     "compiled": r10e_receipt_names},
    {"id": "r10e-stale-gate-receipt-refused",
     "source": "round 10e, item 5 (R96): --for-gate passes a fresh gate receipt and refuses one whose read_files changed",
     "problems_lack": [("r10e_fresh_gate", "binding receipt")],
     "problems_hold": [("r10e_stale_gate", "is stale: read_files changed since bind")]},
    {"id": "r10e-links",
     "source": "round 10e, item 6 (R97): a refresh writes a link dispatch follows; a recompile that also re-renders an "
               "item writes none; link passes a duplicate_allowed difference and refuses an item change; a provider that "
               "differs across a link is refused",
     "compiled": r10e_lineage},
    {"id": "r10e-dispatch-follows-links-and-never-counts-a-dispatch-receipt",
     "source": "round 10e, item 6 (R97): --for-dispatch finds the gate receipt through a refresh link, refuses a content "
               "whose recompile wrote no link, and refuses a folder holding only a dispatch receipt",
     "problems_lack": [("r10e_link_dispatch", "binding receipt")],
     "problems_hold": [("r10e_link_edited_dispatch", "no gate binding receipt"),
                       ("r10e_dispatch_only", "a dispatch binding receipt never stands in for it")]},
    {"id": "r10e-enforcers-per-rule-and-surface",
     "source": "round 10e, item 7 (R99), Sol's case: a P consumer whose claimant landed is not deferred on an unrelated S1 "
               "member or an L copy; an S1 member claiming another rule is not an enforcer, an unclaimed holder is",
     "compiled": r10e_enforcers},
    {"id": "r10e-new-enforcer-recheck-and-base-module",
     "source": "round 10e, item 8 (R101): a late held claim puts the check in recheck, and in deferred_checks until the "
               "claimant lands; the checks-attempt brief renders it with both enforcers; base_module beside a later "
               "claimant is refused in gate binding and binds the claimant at dispatch",
     "compiled": r10e_late},
    {"id": "r10e-red-first-lines",
     "source": "round 10e, item 9 (R103): the red-first, rebuild and stub-patch lines keep the base bodies of changed items",
     "compiled": r10e_red_first},
    {"id": "r10e-design-source-at-dispatch",
     "source": "round 10e, item 10 (R104), Sol's reproduction: a 0.10.0 gui record without its manifest is a note on an "
               "ordinary run and refused on --for-dispatch",
     "notes_hold": [("r10e_manifest_old_note", R8_MANIFEST_MISSING)],
     "problems_hold": [("r10e_manifest_old_dispatch", R8_MANIFEST_MISSING)]},
    {"id": "r10e-checks-attempt-brief-renders-fixtures-clock-and-tokens",
     "source": "round 10e, item 11 (R105): the checks attempt's brief renders a deferred check's fixture with the copy "
               "rule and guide, the clock seam, exact tokens, negative constraints, small files and the outside lines",
     "compiled": r10e_attempt},
    {"id": "r10e-visual-artifact",
     "source": "round 10e, item 12 (R106): a visual check with required_artifact null is a note on an ordinary run of a "
               "0.3.0 file, refused on --for-gate and on every 0.13.0 run; one with an artifact passes and the binding "
               "lists it",
     "notes_hold": [("r10e_visual_old", "has required_artifact None")],
     "problems_lack": [("r10e_visual_old", "required_artifact"), ("r10e_visual_pass", "required_artifact")],
     "problems_hold": [("r10e_visual_old_gate", "has required_artifact None"),
                       ("r10e_visual_new", "has required_artifact None")],
     "compiled": r10e_visual_listed},
    {"id": "r10e-key-spelling",
     "source": "round 10e, item 13 (R106): an empty path segment and a ~ not followed by 0 or 1 are refused; ~0 and ~1 "
               "pass",
     "problems_lack": [(f"r10e_key_{name}", "rule key") for name in R10E_KEYS_PASS],
     "problems_hold": [(f"r10e_key_{name}", text) for name, (_, text) in R10E_KEYS_REFUSED.items()]},
    {"id": "r10e-removal-rows",
     "source": "round 10e, item 14 (R106): a removed action resolves against its retired entry, or through "
               "prior_plan_head; one with neither, or whose prior_plan_head does not hold it, is refused",
     "problems_lack": [("r10e_removal_retired", "contract_ref"), ("r10e_removal_prior", "contract_ref")],
     "problems_hold": [("r10e_removal_bare", "local_actions holds no entry with action_id act.dropped; a row whose "
                                             "action the plan at the WorkNode's head no longer holds"),
                       ("r10e_removal_wrong", "does not resolve at prior_plan_head")]},
    {"id": "r10e-list-checks",
     "source": "round 10e, item 15: --list-checks has the visual-artifact row, the changed rows and the footer compiler "
               "0.13.0, and the usage names link",
     "compiled": r10e_list_checks},
]


R10F_REF = "record_id"
R10F_REF_OTHER = "written_at"
R10F_REF_ABSENT = "store_record"
R10F_EVIDENCE = ["Plans/Beta.md#be-001"]
R10F_ASSIGNED = ("Current selected assignment (2026-12-06): theta.export@1.0.0 is registered for project_only; "
                 "producer adoption is recorded under Plans/Decision_Log.md#DL-theta-export.")
R10F_WAITING = "Current selected assignment (2026-12-06): theta.import@1.0.0 waits for producer adoption."
R10F_NATIVE = "Native Theta export handling is required and NOT_RUN."
R10F_NO_CODE = "No writer, handler or native availability follows from this preparation."
R10F_THETA = {
    "partial": (f"The Theta exports are built by the native writer.\n{R10F_ASSIGNED}\n{R10F_WAITING} {R10F_NATIVE}", {}),
    "adopted": (f"The Theta exports are built by the native writer.\n{R10F_ASSIGNED} {R10F_NATIVE}", {}),
    "prepared": (f"The Theta exports are prepared. {R10F_NO_CODE}\n{R10F_ASSIGNED} {R10F_NATIVE}",
                 {"node_compile_hint": {"mode": "contract_only"}}),
    "kept": (f"The Theta exports are built by the native writer.\n{R10F_ASSIGNED} {R10F_NATIVE}",
             {"negative_constraints": ["No native writer follows from this unit."]}),
}
R10F_SMALL = "Plans/zeta-extra.schema.json"
R10F_SMALL_DOCUMENT = {"type": "object", "properties": {"batch": {"type": "integer", "minimum": 1}}}
R10F_GONE_BASE = {"crates/zeta/Cargo.toml": R10_USES_BASE["crates/zeta/Cargo.toml"], "crates/zeta/src/lib.rs": "pub mod reader;\n",
                  "crates/zeta/src/reader.rs": "pub struct Reader;\n"}
R10F_REMOVED = {"ui_element_id": "status.removed", "ui_command_id": "cmd.zeta.removed",
                "handler_location": "crates/zeta/src/purge.rs"}
R10F_RETIRED_FILE = "Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json"
R10F_RETIRED = {"control_census": {"retired_rows_2026_10_09": {"rows": ["status.tombstoned"]},
                                   "retired_rows_2026_08_12": {"families": ["home.<surface>.move.<host>"]}}}
R10F_PACKED_ID = "zeta_beta_mismatch_contract"
R10F_WAITING_PREFIX = "still lists every deferred check as waiting, none ready: "
R10F_BOTH_ROUTES = "both routes; the test calls each directly, and keeps the base route"
R10F_BASE_ROUTE = ("While a rule's base route stands (base_module), its check also calls the base module's surface "
                   "directly, as the base commit holds it, beside each enforcer's.")
R10F_FOREIGN = ("reaches ZE-001: a held entry whose rule criterion:ZE-001-A001 on surface ZE-002 names a surface that is "
                "neither a source unit of this WorkNode nor a never-built unit; whatever the contract unit")
R10F_SURFACE_NOTE = ("reaches-listed: never-built unit NU-002 [never built: contract only] rule criterion:NU-002-A001 on "
                     "surface NU-003, listed by the outside entry of WN-N-004, is in no held entry in set N or the "
                     "WorkGraph")
R10F_LOOK_NOTE = "context.screen names the catalogued screen scr-zeta-status with no look, and there is no design_source"


def r10f_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    kit = found["r10c_kit"]
    entry, reaching, rendered, nu_node, nu_check = (kit[name] for name in (
        "entry", "reaching", "rendered", "nu_node", "nu_check"))
    base, shown = kit["base"], kit["shown"] / "compile-receipt.json"
    claimant = json.loads(kit["claimant"].read_text(encoding="utf-8"))
    claimant_file = str(kit["claimant"])
    folder = root / "r10f"
    landing = json.dumps({"WN-P-003": "a" * 40})
    tags = module.T3Tags(root / "t3/t3-tags.json")
    gate = {"for_gate": True, "t3_tags": tags, "t3_refs": module.T3Refs(root / "refs-full"),
            "base_root": root / "base_targets"}

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10f_error"] = f"{found.get('round10f_error', '')} {name}: {type(error).__name__} {error};"

    def check(name: str, worknodes: list[dict[str, Any]], **options: Any) -> None:
        checks[name] = zeta_check(module, index, root, name, worknodes, **options)

    def run(argv: list[str]) -> tuple[Any, list[str]]:
        return cli_runs(module, [["--root", str(root), *argv]])[0]

    def ruled(key: str, checked: bool = True, **more: Any) -> dict[str, Any]:
        return {"rule": key, "check_ids": ["OWN_CHECK"] if checked else [], **more}

    def shaped(contract: str, via: list[str], side: str, *rules: dict[str, Any], **more: Any) -> dict[str, Any]:
        return {"contract_unit_id": contract, "via": via, "side": side, "rules": list(rules), **more}

    def consumer(*rules: dict[str, Any], **more: Any) -> dict[str, Any]:
        return rendered(reaching(fresh("WN-P-002"), ["AL-001"], shaped("BE-001", ["AL-001"], "outside", *rules, **more)))

    def newest(out: Path, kind: str) -> Any:
        return r10e_json((r10e_receipts(out, kind) or [None])[-1])

    def bound(path: Path, out: Path, *more: str, worknodes: tuple[str, ...] = (claimant_file,),
              base_root: Path | None = None) -> tuple[Any, list[str]]:
        return run(["bind", str(path), "--out", str(out), "--base-root", str(base_root or base), "--workgraph", str(shown),
                    *(["--worknodes", *worknodes] if worknodes else []), *more])

    def text_of(path: Path) -> str | None:
        return path.read_text(encoding="utf-8") if path.exists() else None

    def surfaces_part() -> None:
        check("r10f_ref_verbatim", [consumer(ruled(R10E_KEY, surface_ref=R10F_REF))])
        check("r10f_ref_absent", [consumer(ruled(R10E_KEY, surface_ref=R10F_REF_ABSENT))])

        def two(first: str, second: str) -> dict[str, Any]:
            return rendered(reaching(fresh("WN-P-002"), ["AL-001"],
                                     shaped("BE-001", ["AL-001"], "outside", ruled(R10E_KEY, surface_ref=first)),
                                     shaped("BE-001", ["AL-001"], "outside", ruled(R10E_KEY, surface_ref=second),
                                            base_module="zeta::store")))

        check("r10f_ref_two", [two(R10F_REF, R10F_REF_OTHER)])
        check("r10f_ref_twice", [two(R10F_REF, R10F_REF)])
        ref_claimant = copy.deepcopy(claimant)
        ref_claimant["reaches"][0]["rules"][0]["surface_ref"] = R10F_REF
        ref_file = str(saved(folder / "refs/claimant", [ref_claimant])[0])
        rows = {}
        for name, ref in (("same", R10F_REF), ("other", R10F_REF_OTHER)):
            path = saved(folder / f"refs/{name}", [consumer(ruled(R10E_KEY, surface_ref=ref))])[0]
            out = folder / f"refs/{name}-bind"
            rows[name] = {"run": bound(path, out, worknodes=(ref_file,)), "receipt": newest(out, "gate")}
        found["r10f_refs"] = rows

    attempt("surfaces", surfaces_part)

    def evidence_part() -> None:
        named_gap = ruled(R10E_KEY, False, disposition="named_gap", evidence=R10F_EVIDENCE)
        check("r10f_evidence_named_gap", [consumer(named_gap)])
        check("r10f_evidence_human_only", [consumer(ruled(R10E_KEY, False, disposition="human_only",
                                                          evidence=R10F_EVIDENCE))])
        check("r10f_evidence_bare", [consumer(ruled(R10E_KEY, False))])
        path = saved(folder / "evidence/set", [consumer(named_gap)])[0]
        out = folder / "evidence/bind"
        found["r10f_evidence"] = {"run": bound(path, out), "receipt": newest(out, "gate")}

    attempt("evidence", evidence_part)

    def trace_part() -> None:
        traced = fresh("WN-P-005")
        moved = traced["acceptance_items"].pop()
        journey_check = dict(copy.deepcopy(moved["check"]), check_id="zeta_purge_journey_counts_records")
        traced["journeys"] = [{"journey_id": "J-r10f-purge", "worknode_ids": ["WN-P-006"], "action": moved["action"],
                               "result": moved["result"], "second_look": moved["second_look"], "check": journey_check,
                               "source_acceptance_unit_ids": list(moved["source_acceptance_unit_ids"])}]
        left = copy.deepcopy(traced)
        left["unit_parts"][0].setdefault("leftovers", []).append({
            "acceptance_unit_ids": list(moved["source_acceptance_unit_ids"]), "worknode_id": "WN-P-006",
            "wake": [{"kind": "dependency_landed", "ref": "WN-P-006"}]})
        found["r10f_trace_moved"] = list(moved["source_acceptance_unit_ids"])
        check("r10f_trace_carried", [traced, fresh("WN-P-006")])
        check("r10f_trace_left", [left, fresh("WN-P-006")])

    attempt("trace", trace_part)

    def ready_part() -> None:
        ready = folder / "ready"
        (root / R10F_SMALL).write_text(json.dumps(R10F_SMALL_DOCUMENT), encoding="utf-8")
        journeyed = json.loads(kit["journeyed"].read_text(encoding="utf-8"))
        journeyed["request"]["read_set"] = list(journeyed["request"].get("read_set") or []) + [R10F_SMALL]
        journeyed = rendered(journeyed)
        path = saved(ready / "set", [journeyed])[0]
        out = ready / "bind"
        runs: dict[str, Any] = {"gate": bound(path, out), "waiting": bound(path, out, "--landed", "{}")}
        first = r10e_receipts(out, "dispatch")[-1]
        runs["landed"] = bound(path, out, "--landed", landing, "--since", str(first))
        second = r10e_receipts(out, "dispatch")[-1]
        runs["brief"] = run(["brief", str(path), "--out", str(ready / "briefs/attempt.md"), "--checks-attempt", str(first),
                             "--bind-receipt", str(second), "--base-root", str(base)])
        runs["none"] = run(["brief", str(path), "--out", str(ready / "briefs/none.md"), "--checks-attempt", str(first),
                            "--bind-receipt", str(first), "--base-root", str(base)])
        runs.update(first=r10e_json(first), second=r10e_json(second), first_path=str(first),
                    text=text_of(ready / "briefs/attempt.md"), none_written=(ready / "briefs/none.md").exists(),
                    item_check=journeyed["acceptance_items"][0]["check"]["check_id"])
        found["r10f_ready"] = runs

    attempt("ready", ready_part)

    def adoption_part() -> None:
        adoption = folder / "adoption"
        heads = {}
        for name, (text, extra) in R10F_THETA.items():
            plans = adoption / f"plans-{name}"
            binding_root(plans)
            title, _, criteria, hints = THETA_UNITS["TH-002"]
            plan_root(plans, THETA_DOC, dict(THETA_UNITS, **{"TH-002": (title, text, criteria, dict(hints, **extra))}))
            heads[name] = (plans, r10e_commit(plans, f"theta {name}"))
        graph_file = adoption / "graph/compile-receipt.json"
        graph_file.parent.mkdir(parents=True)
        shutil.copy(root / "a/compile-receipt.json", graph_file)

        def ticket(name: str, prior: str, unfilled: bool = False, gap: bool = False) -> Path:
            document = fresh("WN-P-004")
            document.update(status="blocked", state_history=[
                {"state": prior, "at": "2026-12-06T10:00:00Z", "generation": 0},
                {"state": "blocked", "at": "2026-12-06T10:05:00Z", "generation": 0}])
            document["request"]["blocker_refs"] = ["producer_adoption:TH-002"]
            document["findings"].append({"finding_id": "F-TH-002-adoption-gate", "kind": "unsettled_detail",
                                         "plan_unit_id": "TH-002", "disposition": "open_gap", "severity": "medium",
                                         "text": "TH-002's native work waits on producer adoption."})
            if gap:
                document["findings"].append({"finding_id": "F-WN-P-004-sweep-order", "kind": "unsettled_detail",
                                             "plan_unit_id": "ZE-004", "disposition": "open_gap", "severity": "medium",
                                             "text": "The sweep order is not settled."})
            if unfilled:
                document["title"] = module.FILL
            return saved(adoption / name, [rendered(document)])[0]

        def adopt(plans_name: str, path: Path, receipt: str, *more: str) -> dict[str, Any]:
            before = path.read_bytes()
            code, lines = cli_runs(module, [["--root", str(heads[plans_name][0]), "unblock", str(path), "--adoption",
                                             "TH-002", "--workgraph", str(graph_file), "--receipt",
                                             str(adoption / receipt), *more]])[0]
            return {"code": code, "lines": lines, "changed": path.read_bytes() != before, "after": r10e_json(path),
                    "receipt": r10e_json(adoption / receipt)}

        if not all(head for _, head in heads.values()):
            return
        accepted = ticket("accepted", "accepted")
        custom = adoption / "custom/bind"
        bind_run = run(["bind", str(accepted), "--out", str(custom), "--base-root", str(base)])
        gate_file = adoption / "gate.jsonl"
        gate_file.write_text(json.dumps({"run": "gate", "set": "P"}) + "\n" + json.dumps({
            "worknode_id": "WN-P-004", "verdict": "pass", "content_sha256": module.content_sha256(r10e_json(accepted))})
            + "\n", encoding="utf-8")
        results = {"partial": adopt("partial", ticket("partial", "checked"), "partial.json"),
                   "ungated": adopt("adopted", ticket("ungated", "draft", unfilled=True, gap=True), "ungated.json"),
                   "bind": bind_run,
                   "accepted": adopt("adopted", accepted, "accepted.json", "--gate", str(gate_file), "--bind",
                                     str(custom)),
                   "rerun": adopt("adopted", accepted, "rerun.json", "--gate", str(gate_file), "--bind", str(custom)),
                   "prepared": adopt("prepared", ticket("prepared", "checked"), "prepared.json"),
                   "kept": adopt("kept", ticket("kept", "checked"), "kept.json"),
                   "roles": {name: module.PlanIndex(plans, None).build_role("TH-002") for name, (plans, _) in heads.items()},
                   "custom_links": sorted(path.relative_to(adoption).as_posix()
                                          for path in (adoption / "custom").rglob("*.g*.json")
                                          if "unblock" in path.parts),
                   "head": heads["adopted"][1], "custom": str(custom)}
        found["r10f_adoption"] = results

    attempt("adoption", adoption_part)

    def past_part() -> None:
        past = folder / "past"
        out = past / "bind"
        start = rendered(fresh("WN-P-001"))
        start["status"] = "checked"
        start_file = saved(past / "start", [start])[0]
        steps: dict[str, Any] = {"gate": run(["bind", str(start_file), "--out", str(out), "--base-root", str(base)])}
        later = dict(copy.deepcopy(start), status="accepted", duplicate_allowed=[R10E_DUPLICATE])
        later_file = saved(past / "later", [later])[0]
        steps["link"] = run(["link", str(later_file), "--before", str(start_file), "--kind", "duplicate_allowed", "--bind",
                             str(out)])
        steps["tree"] = r8_tree(out)
        steps["rebound"] = run(["bind", str(later_file), "--out", str(out), "--base-root", str(base)])
        steps["after"] = r8_tree(out)
        lone_file = saved(past / "lone", [dict(copy.deepcopy(start), status="accepted")])[0]
        lone_out = past / "lone-bind"
        steps["lone"] = run(["bind", str(lone_file), "--out", str(lone_out), "--base-root", str(base)])
        steps["lone_tree"] = r8_tree(lone_out)
        found["r10f_past"] = steps

    attempt("past", past_part)

    def receipts_part() -> None:
        place = folder / "receipts"
        reader = json.loads(kit["reader"].read_text(encoding="utf-8"))
        reader_file = saved(place / "set", [reader])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(reader_file, out), "dispatch": bound(reader_file, out, "--landed", landing)}
        dispatch_path = r10e_receipts(out, "dispatch")[-1]
        gate_path = r10e_receipts(out, "gate")[-1]
        mislabeled = place / "mislabeled/WN-P-002"
        mislabeled.mkdir(parents=True)
        shutil.copy(dispatch_path, mislabeled / dispatch_path.name)
        shutil.copy(dispatch_path, mislabeled / gate_path.name)
        check("r10f_receipt_named", [copy.deepcopy(reader)], keep_binding=True, keep_criteria=True, bind_folder=out,
              base_root=base, for_dispatch=True)
        check("r10f_receipt_mislabeled", [copy.deepcopy(reader)], keep_binding=True, keep_criteria=True,
              bind_folder=place / "mislabeled", base_root=base, for_dispatch=True)
        moved = r10e_json(dispatch_path)
        moved["base_commit"] = "f" * 40
        moved_path = place / "moved" / dispatch_path.name
        moved_path.parent.mkdir(parents=True)
        moved_path.write_text(json.dumps(moved), encoding="utf-8")
        runs["brief_named"] = run(["brief", str(reader_file), "--out", str(place / "briefs/named.md"), "--bind-receipt",
                                   str(dispatch_path), "--base-root", str(base)])
        runs["brief_moved"] = run(["brief", str(reader_file), "--out", str(place / "briefs/moved.md"), "--bind-receipt",
                                   str(moved_path), "--base-root", str(base)])
        runs["help"] = cli_runs(module, [["check", "--help"]])[0]
        runs["moved_path"] = str(moved_path)
        found["r10f_receipts"] = runs

    attempt("receipts", receipts_part)

    def links_part() -> None:
        place = folder / "links"
        bind_folder = place / "bind"
        first = rendered(fresh("WN-P-002"))
        first["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": []}]
        second = copy.deepcopy(first)
        second["prerequisites"][0]["state"] = "landed"
        third = copy.deepcopy(second)
        third["prerequisites"][0]["provides"] = ["zeta::store::RecordId"]
        back = dict(copy.deepcopy(second), generation=1, status="reopened")
        documents = {"first": first, "second": second, "third": third, "back": back}
        files = {name: saved(place / name, [document])[0] for name, document in documents.items()}
        steps: dict[str, Any] = {}
        for name, target, before in (("second", "second", "first"), ("third", "third", "second"),
                                     ("back", "back", "third"), ("again", "back", "third")):
            steps[name] = run(["link", str(files[target]), "--before", str(files[before]), "--kind", "refresh", "--bind",
                               str(bind_folder)])
        shas = {name: module.content_sha256(document) for name, document in documents.items()}
        steps["names"] = sorted(path.name for path in (place / "links/WN-P-002").glob("*.json"))
        steps["shas"] = shas
        steps["lineage"] = module.content_lineage([place / "links"], "WN-P-002", shas["back"], 1)
        whole = fresh("WN-P-005")
        what = "the purge's keep and count rules"
        whole["unit_parts"][0]["leftovers"] = [{"acceptance_unit_ids": ["ZE-005-A002", "ZE-005-A003"], "what": what,
                                                "worknode_id": "WN-P-006",
                                                "wake": [{"kind": "dependency_landed", "ref": "WN-P-006"}]}]
        split = copy.deepcopy(whole)
        split["unit_parts"][0]["leftovers"] = [
            {"acceptance_unit_ids": ["ZE-005-A002"], "what": what, "worknode_id": "WN-P-006",
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-006"}]},
            {"acceptance_unit_ids": ["ZE-005-A003"], "what": what, "worknode_id": "WN-P-004",
             "wake": [{"kind": "dependency_landed", "ref": "WN-P-004"}]}]
        rewritten = copy.deepcopy(split)
        rewritten["unit_parts"][0]["leftovers"][1]["what"] = "the purge's count rule only"
        leftover_files = {name: saved(place / f"leftovers-{name}", [document])[0]
                          for name, document in (("whole", whole), ("split", split), ("rewritten", rewritten))}
        for name in ("split", "rewritten"):
            steps[f"leftovers_{name}"] = run(["link", str(leftover_files[name]), "--before", str(leftover_files["whole"]),
                                              "--kind", "leftovers", "--bind", str(place / f"leftovers-{name}-bind")])
        found["r10f_links"] = steps

    attempt("links", links_part)

    def providers_part() -> None:
        place = folder / "providers"
        user = fresh("WN-P-002")
        user["uses"] = [{"name": "Config", "from": "zeta::store", "why": "reads the store's settings"},
                        {"name": "Config", "from": "zeta::sweep", "why": "reads the sweep's settings"}]
        user["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": ["zeta::store::Config"]},
                                 {"worknode_id": "WN-P-004", "state": "planned", "provides": ["zeta::sweep::Config"]}]
        user_file = saved(place / "user", [rendered(user)])[0]
        made = {}
        for name, worknode_id, interface in (("store", "WN-P-001", ["pub struct Config;"]),
                                             ("sweep", "WN-P-004", ["pub struct Config;"]),
                                             ("plain", "WN-P-001", ["pub fn store(record: Record) -> RecordId"])):
            document = fresh(worknode_id)
            document["interface"] = interface
            made[name] = str(saved(place / name, [document])[0])
        out = place / "bind"
        both = json.dumps({"WN-P-001": "f" * 40, "WN-P-004": "e" * 40})
        common = ["bind", str(user_file), "--out", str(out), "--base-root", str(base)]
        found["r10f_providers"] = {
            "gate": run([*common, "--worknodes", made["store"], made["sweep"]]),
            "same": run([*common, "--landed", both, "--worknodes", made["store"], made["sweep"]]),
            "moved": run([*common, "--landed", both, "--worknodes", made["plain"], made["sweep"]]),
            "gate_receipt": newest(out, "gate")}

    attempt("providers", providers_part)

    def enforcers_part() -> None:
        place = folder / "enforcers"

        def holder(traced: str) -> dict[str, Any]:
            document = r10e_renamed(fresh("WN-P-001"), "WN-P-001", "WN-P-007", "P")
            document["request"]["source_plan_unit_ids"] = ["BE-001"]
            document["acceptance_items"][0]["source_acceptance_unit_ids"] = [traced]
            document["reaches"] = [shaped("BE-001", ["BE-001"], "held")]
            return document

        carrier_file = str(saved(place / "carrier", [holder("BE-001-A001")])[0])
        split_file = str(saved(place / "split", [holder("BE-001-A002")])[0])
        reader_file = saved(place / "reader", [consumer(ruled(R10E_KEY))])[0]
        results = {}
        for name, files in (("both", (claimant_file, carrier_file)), ("split", (split_file,))):
            out = place / f"{name}-bind"
            results[name] = {"run": bound(reader_file, out, worknodes=files), "receipt": newest(out, "gate")}
        found["r10f_enforcers"] = results
        nu = root / "r10c"
        graph_folder = place / "graph"
        graph_folder.mkdir(parents=True)
        receipt = json.loads((nu / "n/compile-receipt.json").read_text(encoding="utf-8"))
        receipt["worknodes"] = list(receipt["worknodes"]) + [{"worknode_id": "WN-L-004"}]
        (graph_folder / "compile-receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
        for path in (nu / "n").glob("WN-N-*.json"):
            shutil.copy(path, graph_folder / path.name)
        l_claimant = r10e_renamed(nu_node("WN-N-004", entry("NU-002", ["NU-006"], "held", "criterion:NU-002-A001")),
                                  "WN-N-004", "WN-L-004", "L")
        l_file = saved(place / "throwaway", [l_claimant])[0]
        checks["r10f_unclaimed_l"] = nu_check("r10f_unclaimed_l", [nu_node("WN-N-001"), nu_node("WN-N-004")],
                                              graph=module.WorkGraph([graph_folder / "compile-receipt.json"]),
                                              prerequisite_paths=[l_file])
        checks["r10f_unclaimed_own"] = nu_check("r10f_unclaimed_own", [nu_node("WN-N-001"), nu_node(
            "WN-N-004", entry("NU-002", ["NU-006"], "held", "criterion:NU-002-A001"))], graph=kit["nu_graph"])
        checks["r10f_unclaimed_surface"] = nu_check("r10f_unclaimed_surface", [
            nu_node("WN-N-001", entry("NU-002", ["NU-001"], "held", "criterion:NU-002-A001")),
            nu_node("WN-N-004", dict(entry("NU-002", ["NU-006"], "outside"), rules=[
                {"rule": "criterion:NU-002-A001", "surface": "NU-003", "check_ids": ["OWN_CHECK"]}]))],
            graph=kit["nu_graph"])

    attempt("enforcers", enforcers_part)

    def pinned_part() -> None:
        place = folder / "pinned"
        thrown = rendered(r10e_renamed(consumer(ruled(R10E_KEY)), "WN-P-002", "WN-L-002", "L"))
        path = saved(place / "set", [thrown])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(path, out), "off": bound(path, out, "--landed", "{}")}
        runs["off_receipt"] = newest(out, "dispatch")
        runs["on"] = bound(path, out, "--landed", json.dumps({"WN-P-003": found.get("r10c_commit")}))
        runs["on_receipt"] = newest(out, "dispatch")
        runs["pin"] = found.get("r10c_commit")
        found["r10f_pinned"] = runs

    attempt("pinned", pinned_part)

    def base_part() -> None:
        place = folder / "base"
        moduled = consumer(ruled(R10E_KEY), base_module="zeta::store")
        path = saved(place / "set", [moduled])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(path, out, worknodes=()), "waiting": bound(path, out, "--landed", "{}")}
        first = r10e_receipts(out, "dispatch")[-1]
        runs["landed"] = bound(path, out, "--landed", landing, "--since", str(first))
        second = r10e_receipts(out, "dispatch")[-1]
        runs["brief"] = run(["brief", str(path), "--out", str(place / "briefs/attempt.md"), "--checks-attempt", str(first),
                             "--bind-receipt", str(second), "--base-root", str(base)])
        gone_base, _ = r8_git_base(root, "r10f_gone", R10F_GONE_BASE)
        gone_out = place / "gone-bind"
        runs["gone_gate"] = bound(path, gone_out, worknodes=())
        runs["gone"] = bound(path, gone_out, "--landed", landing, base_root=gone_base)
        runs.update(text=text_of(place / "briefs/attempt.md"), commit=found.get("r10c_commit"),
                    gone_tree=sorted(r8_tree(gone_out)))
        found["r10f_base"] = runs

    attempt("base", base_part)

    def held_part() -> None:
        def held(surface: str) -> dict[str, Any]:
            return reaching(fresh("WN-P-001"), None, shaped("ZE-001", ["ZE-001"], "held", ruled("criterion:ZE-001-A001",
                                                                                                 surface=surface)))

        check("r10f_held_foreign", [held("ZE-002")])
        check("r10f_held_own", [held("ZE-001")])

    attempt("held", held_part)

    def design_part() -> None:
        design = found["r8_manifest_kit"]
        manifested, made, dispatch = design["manifested"], design["made"], design["dispatch"]

        def creative(pinned: bool, version: str | None = None) -> dict[str, Any]:
            worknode = manifested("full", pinned, version)
            worknode.update(creative="creative", creative_reason="it adds a batch view beside the copied status screen, "
                                                                 "which the catalogue's shots do not show")
            return worknode

        catalogue = made["full"][0]
        check("r10f_creative_note", [creative(False, R7_VERSION)], catalogue=catalogue)
        check("r10f_creative_dispatch", [creative(False, R7_VERSION)], catalogue=catalogue, **dispatch)
        check("r10f_creative_pinned", [creative(True)], catalogue=catalogue, **dispatch)
        check("r10f_creative_uncatalogued", [creative(True)], **dispatch)
        lookless = creative(False)
        lookless.pop("design_source", None)
        lookless["context"]["screen"].pop("look", None)
        check("r10f_creative_look", [copy.deepcopy(lookless)], catalogue=catalogue)
        check("r10f_creative_look_gate", [copy.deepcopy(lookless)], catalogue=catalogue, **gate)

    attempt("design", design_part)

    def wiring_part() -> None:
        wiring = folder / "wiring"
        shutil.copytree(root / "Plans", wiring / "Plans")
        shutil.copy(root / "worknode.schema.json", wiring / "worknode.schema.json")
        (wiring / ZETA_BINDINGS).write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS}),
                                            encoding="utf-8")
        (wiring / ZETA_MATRIX).write_text(json.dumps({"entries": dict(ZETA_MATRIX_ENTRIES, **{
            "status.removed": R10F_REMOVED})}), encoding="utf-8")
        (wiring / R10F_RETIRED_FILE).write_text(json.dumps(R10F_RETIRED), encoding="utf-8")
        earlier = r10e_commit(wiring, "plans with status.removed and the bindings file")
        (wiring / ZETA_MATRIX).write_text(json.dumps({"entries": ZETA_MATRIX_ENTRIES}), encoding="utf-8")
        (wiring / ZETA_BINDINGS).unlink()
        later = r10e_commit(wiring, "status.removed and the bindings file gone")
        found["r10f_wiring_heads"] = (earlier, later)
        if not (earlier and later):
            return
        wiring_index = module.PlanIndex(wiring, None)
        command = dict(R7_WIRING_GOOD[1])
        removed = dict(command, **R10F_REMOVED)
        rows = {"live": command, "live_wrong": dict(command, handler_location="crates/zeta/src/status.rs"),
                "absent": removed, "tombstoned": dict(removed, ui_element_id="status.tombstoned"),
                "family": dict(removed, ui_element_id="home.files.move.left"),
                "prior": dict(removed, prior_plan_head=earlier),
                "prior_wrong": dict(removed, ui_command_id="cmd.zeta.other", prior_plan_head=earlier),
                "local_prior": dict(R7_WIRING_GOOD[0], prior_plan_head=earlier), "local_bare": dict(R7_WIRING_GOOD[0])}
        for name, row in rows.items():
            worknode = fresh("WN-P-003")
            worknode["wiring"] = [row]
            checks[f"r10f_wiring_{name}"] = zeta_check(module, wiring_index, wiring, f"r10f_wiring_{name}", [worknode])

    attempt("wiring", wiring_part)

    def packed_part() -> None:
        place = folder / "packed"
        packed = consumer(ruled(R10E_KEY), {"rule": "failure:beta_mismatch", "check_ids": [R10F_PACKED_ID]})
        item = packed["acceptance_items"][0]
        item["packed_checks"] = [dict(copy.deepcopy(item["check"]), check_id=R10F_PACKED_ID, level="contract",
                                      completion_command=f"cargo test -p zeta --test zeta {R10F_PACKED_ID} -- --exact")]
        packed = rendered(packed)
        both_claimed = copy.deepcopy(claimant)
        both_claimed["reaches"][0]["rules"].append({"rule": "failure:beta_mismatch", "check_ids": ["zeta_check"]})
        both_file = str(saved(place / "claimant", [both_claimed])[0])
        check("r10f_packed_outside", [copy.deepcopy(packed)])
        stray = fresh("WN-P-001")
        stray["acceptance_items"][0]["packed_checks"] = [dict(copy.deepcopy(stray["acceptance_items"][0]["check"]),
                                                              check_id="zeta_store_packed_extra")]
        check("r10f_packed_stray", [stray])
        path = saved(place / "set", [packed])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(path, out, worknodes=(both_file,)),
                                "waiting": bound(path, out, "--landed", "{}", worknodes=(both_file,))}
        first = r10e_receipts(out, "dispatch")[-1]
        runs["landed"] = bound(path, out, "--landed", landing, "--since", str(first), worknodes=(both_file,))
        second = r10e_receipts(out, "dispatch")[-1]
        runs["brief"] = run(["brief", str(path), "--out", str(place / "briefs/attempt.md"), "--checks-attempt", str(first),
                             "--bind-receipt", str(second), "--base-root", str(base)])
        runs.update(binding=packed["request"]["test_binding"], criteria=packed["request"]["acceptance_criteria"],
                    first=r10e_json(first), text=text_of(place / "briefs/attempt.md"), item_check=item["check"]["check_id"])
        found["r10f_packed"] = runs

    attempt("packed", packed_part)


def r10f_rule_rows(receipt: Any) -> list[dict[str, Any]]:
    return [row for row in (receipt or {}).get("surfaces") or [] if row.get("surface") == "reached_rule"]


def r10f_enforcer_ids(row: dict[str, Any]) -> list[str]:
    return [str(enforcer.get("worknode_id")) for enforcer in row.get("enforcers") or []]


def r10f_refs(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_refs"]
    problems = []
    for name, ref, wanted in (("same", R10F_REF, ["WN-P-003"]), ("other", R10F_REF_OTHER, [])):
        rows = r10f_rule_rows(entry[name]["receipt"])
        if entry[name]["run"][0] != 0 or [(row.get("surface_ref"), r10f_enforcer_ids(row)) for row in rows] != [
                (ref, wanted)]:
            problems.append(f"bind with a held claim at surface_ref {R10F_REF!r} and an outside rule at {ref!r} gives "
                            f"{entry[name]['run']!r}, rows {rows!r}")
    return problems


def r10f_evidence(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_evidence"]
    receipt = entry["receipt"] or {}
    rows = r10f_rule_rows(receipt)
    if entry["run"][0] != 0 or receipt.get("verdict") != "bound" or [row.get("evidence_only") for row in rows] != [True] \
            or any("no check of this WorkNode tests the rule" in str(gap.get("missing")) for gap in receipt.get("gaps") or []):
        return [f"bind of an evidence-only named_gap gives {entry['run']!r}, verdict {receipt.get('verdict')!r}, rows "
                f"{rows!r}, gaps {receipt.get('gaps')!r}"]
    return []


def r10f_trace(found: dict[str, Any]) -> list[str]:
    moved = found["r10f_trace_moved"]
    checks = found["checks"]
    problems = []
    for acceptance_id in moved:
        wanted = (f"WN-P-005: acceptance unit {acceptance_id} is both built here and left over in an entry with no what "
                  "naming the part left")
        if wanted not in checks["r10f_trace_left"][0]:
            problems.append(f"a journey carrying {acceptance_id} beside a leftover entry with no what gives "
                            f"{checks['r10f_trace_left'][0]!r}")
        if any(f"acceptance unit {acceptance_id} is both built here" in line for line in checks["r10f_trace_carried"][0]):
            problems.append(f"a journey carrying {acceptance_id} with no leftover for it is refused")
    return problems


def r10f_ready(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_ready"]
    item_check = entry["item_check"]
    states = {row.get("check_id"): (row.get("state"), row.get("waiting_on"))
              for row in (entry["second"] or {}).get("deferred_checks") or []}
    first_states = {row.get("check_id"): row.get("state") for row in (entry["first"] or {}).get("deferred_checks") or []}
    problems = []
    if first_states != {item_check: "waiting", "nu_journey_check": "waiting"}:
        problems.append(f"the first dispatch receipt marks {first_states!r}")
    if states.get(item_check) != ("ready", []) or (states.get("nu_journey_check") or ("",))[0] != "waiting":
        problems.append(f"the dispatch receipt after the enforcer landed marks {states!r}")
    text = entry["text"] or ""
    if entry["brief"][0] != 0 or not text:
        problems.append(f"brief --checks-attempt for a ready subset gives {entry['brief']!r}")
    for line in (f"### {item_check}", "Still waiting, for a later checks attempt, and not written now: nu_journey_check.",
                 f"### {R10F_SMALL}"):
        if line not in text and not (line.startswith("### " + item_check) and item_check in text):
            problems.append(f"the ready-subset brief lacks {line!r}")
    if "### J-r10c" in text:
        problems.append("the ready-subset brief renders the waiting journey check")
    if f"### {R10F_SMALL}\n```json\n{json.dumps(R10F_SMALL_DOCUMENT)}\n```" not in text:
        problems.append(f"the ready-subset brief does not carry {R10F_SMALL}'s text itself")
    code, lines = entry["none"]
    if code != 2 or entry["none_written"] or not any(
            line.startswith(f"brief refused: --bind-receipt {entry['first_path']} {R10F_WAITING_PREFIX}") for line in lines):
        problems.append(f"brief --checks-attempt with none ready gives {code!r}: {lines!r}")
    return problems


def r10f_adoption(found: dict[str, Any]) -> list[str]:
    if "r10f_adoption" not in found:
        return ["git is missing, so the adoption fixtures have no plans head"]
    entry = found["r10f_adoption"]
    problems = []

    def state(name: str) -> tuple[Any, Any, Any]:
        after = entry[name]["after"] or {}
        return entry[name]["code"], after.get("status"), (after.get("request") or {}).get("status")

    partial = entry["partial"]
    if partial["code"] != 3 or partial["changed"]:
        problems.append(f"a head with one family adopted and one still gated gives {partial['code']!r}, changed "
                        f"{partial['changed']!r}: {partial['lines']!r}")
    if state("ungated") != (0, "draft", "request_draft"):
        problems.append(f"an unfilled ticket with an open_gap, never gated, comes back as {state('ungated')!r}: "
                        f"{entry['ungated']['lines']!r}")
    accepted = entry["accepted"]
    restored = next((row.get("restored") for row in (accepted["receipt"] or {}).get("files") or []
                     if row.get("outcome") == "written"), None) or {}
    if state("accepted") != (0, "accepted", "request_draft") or not str(restored.get("test_binding_receipt_ref", "")
                                                                         ).startswith(entry["custom"]):
        problems.append(f"a ticket accepted before the block, with a passing --gate line and a bound receipt in --bind, "
                        f"comes back as {state('accepted')!r}, restored {restored!r}: {accepted['lines']!r}")
    if len(entry["custom_links"]) != 1 or not entry["custom_links"][0].startswith("custom/unblock/WN-P-004/") or \
            not entry["custom_links"][0].endswith(".g0.json"):
        problems.append(f"unblock --bind wrote links {entry['custom_links']!r}")
    rerun = entry["rerun"]
    outcomes = [row.get("outcome") for row in (rerun["receipt"] or {}).get("files") or []]
    if rerun["code"] != 0 or rerun["changed"] or outcomes != ["already_written"]:
        problems.append(f"a retry after the adoption write gives {rerun['code']!r}, changed {rerun['changed']!r}, "
                        f"outcomes {outcomes!r}: {rerun['lines']!r}")
    if entry["roles"].get("prepared") != "build" or entry["roles"].get("kept") != "check":
        problems.append(f"build roles at the adopted heads are {entry['roles']!r}")
    if state("prepared") != (0, "checked", "request_draft"):
        problems.append(f"a contract_only-mode unit whose only no-code sentence is the preparation's comes back as "
                        f"{state('prepared')!r}: {entry['prepared']['lines']!r}")
    kept = entry["kept"]
    if kept["code"] != 2 or kept["changed"] or not any("its build role there is check, not build" in line
                                                       for line in kept["lines"]):
        problems.append(f"a unit still contract-only at the adopted head gives {kept['code']!r}: {kept['lines']!r}")
    return problems


def r10f_past(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_past"]
    problems = []
    if entry["gate"][0] != 0 or entry["link"][0] != 0 or entry["rebound"][0] != 0 or entry["after"] != entry["tree"] or \
            not any("no gate receipt written: dispatch binds it" in line for line in entry["rebound"][1]):
        problems.append(f"gate bind of a linked content past the gate gives {entry['rebound']!r}, tree before "
                        f"{sorted(entry['tree'])!r}, after {sorted(entry['after'])!r}")
    if entry["lone"][0] != 2 or entry["lone_tree"] or not any(
            "bind writes no gate receipt past the gate, for any content" in line for line in entry["lone"][1]):
        problems.append(f"gate bind past the gate with no gate receipt anywhere gives {entry['lone']!r}, tree "
                        f"{sorted(entry['lone_tree'])!r}")
    return problems


def r10f_receipts(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_receipts"]
    problems = []
    if entry["brief_named"][0] != 0:
        problems.append(f"brief --bind-receipt with the dispatch receipt as named gives {entry['brief_named']!r}")
    if entry["brief_moved"][0] != 2 or not any(
            f"is named for base commit {found['r10c_commit']}, but its payload records base_commit {'f' * 40}" in line
            for line in entry["brief_moved"][1]):
        problems.append(f"brief --bind-receipt with a payload base commit unlike its name gives {entry['brief_moved']!r}")
    usage = "".join("".join(entry["help"][1]).split())
    for name in ("<content_sha256>.g<generation>.gate.<n>.json", "<content_sha256>.g<generation>.<basecommit>.<n>.json"):
        if name not in usage:
            problems.append(f"check --help lacks {name!r}")
    return problems


def r10f_links(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_links"]
    shas = entry["shas"]
    problems = []
    if [entry[name][0] for name in ("second", "third", "back", "again")] != [0, 0, 0, 0]:
        problems.append("links A to B, B to C, C back to B at generation 1, and a retry give "
                        + repr([entry[name] for name in ("second", "third", "back", "again")]))
    wanted = sorted([f"{shas['second']}.g0.json", f"{shas['third']}.g0.json", f"{shas['second']}.g1.json"])
    if entry["names"] != wanted:
        problems.append(f"the links are {entry['names']!r}, not {wanted!r}")
    if entry["lineage"] != [shas["second"], shas["third"], shas["first"]]:
        problems.append(f"the lineage from B at generation 1 is {entry['lineage']!r}")
    if entry["leftovers_split"][0] != 0:
        problems.append(f"a leftover split by carrier only gives {entry['leftovers_split']!r}")
    if entry["leftovers_rewritten"][0] != 2 or not any("unit_parts[0].leftovers" in line
                                                       for line in entry["leftovers_rewritten"][1]):
        problems.append(f"a leftover whose what changed gives {entry['leftovers_rewritten']!r}")
    return problems


def r10f_providers(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_providers"]
    gated = [(use.get("name"), use.get("provider")) for use in (entry["gate_receipt"] or {}).get("uses") or []]
    problems = []
    if entry["gate"][0] != 0 or gated != [("Config", "WN-P-001"), ("Config", "WN-P-004")]:
        problems.append(f"gate bind of two same-named uses gives {entry['gate']!r}, uses {gated!r}")
    if entry["same"][0] != 0:
        problems.append(f"dispatch with the same providers gives {entry['same']!r}")
    if entry["moved"][0] != 2 or not any(
            "uses Config from zeta::store (entry 1): the provider is WN-P-004 at dispatch" in line
            for line in entry["moved"][1]):
        problems.append(f"dispatch where the first Config's provider moved gives {entry['moved']!r}")
    return problems


def r10f_enforcers(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_enforcers"]
    problems = []
    for name, wanted in (("both", ["WN-P-003", "WN-P-007"]), ("split", [])):
        rows = r10f_rule_rows(entry[name]["receipt"])
        if entry[name]["run"][0] != 0 or [r10f_enforcer_ids(row) for row in rows] != [wanted]:
            problems.append(f"bind ({name}) gives {entry[name]['run']!r}, enforcers "
                            f"{[r10f_enforcer_ids(row) for row in rows]!r}, wanted {wanted!r}")
    return problems


def r10f_pinned(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_pinned"]
    off, on = entry["off_receipt"] or {}, entry["on_receipt"] or {}
    gaps = [(gap.get("reason"), gap.get("missing_build")) for gap in off.get("owner_build_gaps") or []]
    problems = []
    if entry["off"][0] != 0 or off.get("deferred_checks") != [] or gaps != [("not on L's pinned base", ["WN-P-003"])] or \
            [row.get("not_on_pinned_base") for row in r10f_rule_rows(off)] != [["WN-P-003"]]:
        problems.append(f"an L dispatch with the P enforcer not landed gives {entry['off']!r}, deferred "
                        f"{off.get('deferred_checks')!r}, owner gaps {off.get('owner_build_gaps')!r}")
    if entry["on"][0] != 0 or on.get("deferred_checks") != [] or on.get("owner_build_gaps") or [
            row.get("enforcers") for row in r10f_rule_rows(on)] != [[{"worknode_id": "WN-P-003", "commit": entry["pin"]}]]:
        problems.append(f"an L dispatch with the P enforcer landed gives {entry['on']!r}, deferred "
                        f"{on.get('deferred_checks')!r}, owner gaps {on.get('owner_build_gaps')!r}")
    return problems


def r10f_base(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_base"]
    text = entry["text"] or ""
    problems = []
    if entry["brief"][0] != 0 or not text:
        problems.append(f"brief --checks-attempt for a base_and_enforcer_builds rule gives {entry['brief']!r}; binds "
                        f"{entry['gate']!r}, {entry['waiting']!r}, {entry['landed']!r}")
    for line in (f"- BE-001 rule {R10E_KEY}: {R10F_BOTH_ROUTES}",
                 f"  - the base at {entry['commit']}, base_module `zeta::store`, certified surface BE-001",
                 f"  - WN-P-003 at {'a' * 40}, interface from", R10F_BASE_ROUTE):
        if line not in text:
            problems.append(f"the checks-attempt brief lacks {line!r}")
    if entry["gone_gate"][0] != 0 or entry["gone"][0] != 0 or not any(
            "the base route of BE-001: base_module zeta::store: the base has neither" in line for line in entry["gone"][1]) or \
            all(".gate." in name for name in entry["gone_tree"]):
        problems.append(f"dispatch on a base without the base module gives {entry['gone']!r}, tree {entry['gone_tree']!r}")
    return problems


def r10f_packed(found: dict[str, Any]) -> list[str]:
    entry = found["r10f_packed"]
    item_check = entry["item_check"]
    problems = []
    if entry["binding"].get("generated_test_ids") != [item_check, R10F_PACKED_ID]:
        problems.append(f"the rendered binding lists {entry['binding'].get('generated_test_ids')!r}")
    if not any(f"Check: {item_check} (" in line and f"; {R10F_PACKED_ID} (" in line for line in entry["criteria"]):
        problems.append(f"the rendered criteria are {entry['criteria']!r}")
    deferred = sorted(row.get("check_id") for row in (entry["first"] or {}).get("deferred_checks") or [])
    if entry["gate"][0] != 0 or entry["waiting"][0] != 0 or deferred != sorted([item_check, R10F_PACKED_ID]):
        problems.append(f"bind of a packed outside item gives {entry['gate']!r}, {entry['waiting']!r}, deferred "
                        f"{deferred!r}")
    text = entry["text"] or ""
    if entry["brief"][0] != 0 or f"`{R10F_PACKED_ID}`" not in text and R10F_PACKED_ID not in text.split(
            "## Where you write")[0]:
        problems.append(f"the checks attempt for a packed item gives {entry['brief']!r}")
    if f"## Outside checks ({item_check}, {R10F_PACKED_ID})" not in text:
        problems.append("the checks-attempt brief lacks the outside heading naming both checks")
    return problems


R10F_LISTED = {
    "reaches-form": ["amendment 17: a rule may name surface_ref, which occurs verbatim in its surface unit's text",
                     "packed_checks is allowed only on an outside item"],
    "bind": ["amendment 17: held claims match on rule, surface and surface_ref", "not on L's pinned base",
             "a base module gone at dispatch is refused", "uses providers are compared with the gate receipt per "
             "occurrence", "a WorkNode past the gate gets no gate receipt for any content"],
    "bind-receipt": ["amendment 17: every reader checks a receipt's payload against its name and the exact checkout"],
    "unblock": ["amendment 17: unblock --bind names the bind folder",
                "unblock/<worknode_id>/<content after>.g<generation>.json"],
    "wiring-resolve": ["amendment 17: every command row is looked up in the live production matrix"],
    "design-source": ["amendment 17: the same holds for a creative WorkNode that builds a catalogue-covered screen"],
    "built-and-left-over": ["amendment 17: built means carried by the one carrier trace"],
    "reaches-listed": ["never a WorkNode of set L, C or D for another set"],
    "brief-receipt": ["amendment 17: --checks-attempt renders the ready subset",
                      "every small read_set schema file of the WorkNode is rendered"],
    "link": ["links/<worknode_id>/<new content_sha256>.g<generation>.json, so a return to an earlier content at a new "
             "generation is a new link"]}


def r10f_list_checks(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10F_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}")
    return problems


R10G_TOMBSTONED = {"ui_element_id": "status.tombstoned", "ui_command_id": "cmd.zeta.tombstoned",
                   "handler_location": "crates/zeta/src/purge.rs"}
R10G_FAMILY = {"ui_element_id": "home.files.move.left", "ui_command_id": "cmd.workspace_layout.move_surface",
               "handler_location": "crates/zeta/src/layout.rs"}
R10G_DROPPED = {"action_id": "act.dropped", "gui_consumer": "status.dropped"}
R10G_ID_ONLY = ("only by its id ({kind}), which confirms the retirement but cannot check the row's other columns, so a "
                "removal row resolved through an id-only tombstone or retired list also names prior_plan_head")
R10G_LOCAL_ID_ONLY = (f"wiring row 1 (status.dropped): contract_ref {ZETA_BINDINGS}#local_actions/act.dropped: "
                      f"{ZETA_BINDINGS}'s local_actions entry for act.dropped holds only its id (no gui_consumer), which "
                      "confirms the retirement but cannot check the row's other columns")


R10F_CASES = [
    {"id": "r10f-surface-ref",
     "source": "round 10f, R107 (Sol H1): a surface_ref quoted verbatim from the surface unit passes and one that is not "
               "is refused; one rule on one surface at two surface_refs passes, at one surface_ref twice is refused; "
               "bind matches a held claim by surface_ref and carries it in the receipt",
     "problems_lack": [("r10f_ref_verbatim", "surface_ref"), ("r10f_ref_two", "in 2 entries")],
     "problems_hold": [("r10f_ref_absent", f"reaches BE-001 rule {R10E_KEY} at surface_ref {R10F_REF_ABSENT!r}: surface_ref "
                                           f"{R10F_REF_ABSENT!r} does not occur verbatim in surface BE-001's text"),
                       ("r10f_ref_twice", f"reaches BE-001 rule {R10E_KEY} at surface_ref {R10F_REF!r}: in 2 entries for "
                                          "the contract")],
     "compiled": r10f_refs},
    {"id": "r10f-evidence-only-entries",
     "source": "round 10f, R108 (Sol H2, Neon NH1): empty check_ids on evidence alone pass for named_gap and human_only "
               "and bind as evidence_only with no test gap; empty check_ids with neither test_gaps nor evidence stay "
               "refused",
     "problems_lack": [("r10f_evidence_named_gap", "no check_ids"), ("r10f_evidence_human_only", "no check_ids")],
     "problems_hold": [("r10f_evidence_bare", f"reaches BE-001 rule {R10E_KEY}: no check_ids and no test_gaps, and no "
                                              "evidence")],
     "compiled": r10f_evidence},
    {"id": "r10f-one-carrier-trace",
     "source": "round 10f, R109 (Sol H3): a criterion an owned journey carries and a leftover entry with no what leaves "
               "over is refused as built and left over; the journey alone passes",
     "compiled": r10f_trace},
    {"id": "r10f-ready-subset",
     "source": "round 10f, R110 (Sol H7, Neon NL5), Sol's case: one ready outside check and one journey check waiting on "
               "an outside peer: the dispatch receipt marks each ready or waiting, the checks attempt renders the ready "
               "one, names the waiting one and every small read_set file, and is refused only when none is ready",
     "compiled": r10f_ready},
    {"id": "r10f-adoption-unblock",
     "source": "round 10f, R111 (Sol N1, Neon NH2, NH3): partial adoption exits 3 with no change; an unfilled, ungated "
               "ticket with an open_gap goes back to draft; accepted needs the --gate line and a bound receipt in --bind; "
               "a retry exits 0 and writes nothing; a contract_only-mode unit whose only no-code sentence is the "
               "preparation's becomes build, and a unit still contract-only is refused with exit 2",
     "compiled": r10f_adoption},
    {"id": "r10f-no-gate-receipt-past-the-gate",
     "source": "round 10f, R112 (Neon NH4): gate bind of a past-gate WorkNode at a linked content writes nothing and says "
               "dispatch binds it; one with no gate receipt on its lineage is refused",
     "compiled": r10f_past},
    {"id": "r10f-receipt-payload",
     "source": "round 10f, R113 (Sol N11, N12): a dispatch receipt under a gate name is refused at --for-dispatch, a "
               "dispatch receipt whose payload base commit differs from its name is refused by brief, and check --help "
               "names the numbered gate and dispatch receipts",
     "problems_lack": [("r10f_receipt_named", "binding receipt")],
     "problems_hold": [("r10f_receipt_mislabeled", "is named as a gate receipt, but its payload's dispatch is True")],
     "compiled": r10f_receipts},
    {"id": "r10f-links-by-transition",
     "source": "round 10f, R114 (Sol N6, Neon NM1 parts 1 and 3): A to B, B to C and C back to B at a new generation each "
               "write their own link, a retry writes nothing, and the lineage follows the chain; a leftover split by "
               "carrier only is a leftovers link, a changed what is refused",
     "compiled": r10f_links},
    {"id": "r10f-uses-per-occurrence",
     "source": "round 10f, R115 (Sol N2, Neon NM1 part 2): two uses named Config from two modules bind their own "
               "providers; the same providers pass at dispatch and a moved provider of the first is refused",
     "compiled": r10f_providers},
    {"id": "r10f-enforcers-per-key-kind",
     "source": "round 10f, R116 (Sol N3a, Neon NH5): a criterion's claimer and its carrier are both enforcers; a drafted "
               "rules-[] split holder that does not carry it is none; a set L claimant never silences set N's unclaimed "
               "note, and a claim on another surface leaves the outside rule's note",
     "notes_hold": [("r10f_unclaimed_l", R10C_NU_UNCLAIMED), ("r10f_unclaimed_surface", R10F_SURFACE_NOTE)],
     "problems_lack_notes": [("r10f_unclaimed_own", "never-built unit NU-002")],
     "compiled": r10f_enforcers},
    {"id": "r10f-pinned-base",
     "source": "round 10f, R117 (Sol N3b): an L WorkNode whose P enforcer is not landed gets an owner-build gap 'not on "
               "L's pinned base' and no deferred check; landed, it binds the enforcer",
     "compiled": r10f_pinned},
    {"id": "r10f-late-enforcer-keeps-base-route",
     "source": "round 10f, R118 (Sol N4, Neon NM4): the checks attempt for a base_and_enforcer_builds rule renders both "
               "routes with the base commit, base_module and certified surface; a base module gone at dispatch is "
               "refused with its named reason",
     "compiled": r10f_base},
    {"id": "r10f-held-surface-validated",
     "source": "round 10f, R119 (Neon NM5): a held rule on the WorkNode's own source unit names a surface another "
               "WorkNode builds and is refused; on its own source unit it passes",
     "problems_hold": [("r10f_held_foreign", R10F_FOREIGN)],
     "problems_lack": [("r10f_held_own", "names a surface")]},
    {"id": "r10f-creative-design-source",
     "source": "round 10f, R120 (Sol N5, M10): a creative WorkNode with design_source and no manifest is a note on an "
               "ordinary run and refused on --for-dispatch, passes with its manifest, and without --screen-catalogue is "
               "refused as unchecked; with no design_source and no look on a catalogued screen it gets the look-fill "
               "note, refused on --for-gate",
     "notes_hold": [("r10f_creative_note", R8_MANIFEST_MISSING), ("r10f_creative_look", R10F_LOOK_NOTE)],
     "problems_hold": [("r10f_creative_dispatch", R8_MANIFEST_MISSING),
                       ("r10f_creative_uncatalogued", "cannot be checked: --for-dispatch has no --screen-catalogue"),
                       ("r10f_creative_look_gate", R10F_LOOK_NOTE)],
     "problems_lack": [("r10f_creative_pinned", "design_source has no manifest")]},
    {"id": "r10f-packed-checks",
     "source": "round 10f, R121 (Sol N7, Neon NL1): an outside item packs a second group in packed_checks; the binding "
               "lists its check after the item's, bind defers it and the checks attempt renders it; packed_checks on an "
               "item no outside rule uses is refused, naming the item",
     "problems_lack": [("r10f_packed_outside", "packed")],
     "problems_hold": [("r10f_packed_stray", "acceptance item WN-P-001-I01: packed_checks on an item whose check")],
     "compiled": r10f_packed},
    {"id": "r10f-removal-rows",
     "source": "round 10f, R123 (Sol N9, Neon NM2): a command row is looked up in the live matrix, every column checked; "
               "a removed one resolves through its whole prior entry; one with neither, or a wrong column at "
               "prior_plan_head, is refused; a local_action row whose file is gone resolves through prior_plan_head; "
               "from 10g (R123 ruling) a row the id-only retired-row list names (a row or a family) without "
               "prior_plan_head is refused",
     "problems_lack": [(f"r10f_wiring_{name}", "wiring row 1") for name in ("live", "prior", "local_prior")],
     "problems_hold": [("r10f_wiring_live_wrong", "wiring row 1 (status.purge): handler_location "
                                                  "'crates/zeta/src/status.rs' is not the production matrix"),
                       ("r10f_wiring_absent", "wiring row 1 (status.removed): the production matrix "
                                              "Plans/Wiring_Matrix.production.json holds no entry 'status.removed'"),
                       ("r10f_wiring_prior_wrong", "wiring row 1 (status.removed): ui_command_id 'cmd.zeta.other' is "
                                                   "not the production matrix Plans/Wiring_Matrix.production.json at "
                                                   "prior_plan_head"),
                       ("r10f_wiring_local_bare", "a row whose action the plan at the WorkNode's head no longer holds"),
                       ("r10f_wiring_tombstoned", R10G_ID_ONLY.format(kind="a row")),
                       ("r10f_wiring_family", R10G_ID_ONLY.format(kind="a family"))]},
    {"id": "r10f-list-checks",
     "source": "round 10f: --list-checks carries the amendment 17 rules in the changed rows",
     "compiled": r10f_list_checks},
]


def r10g_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    kit = found["r10c_kit"]
    rendered, base = kit["rendered"], kit["base"]
    folder = root / "r10g"

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10g_error"] = f"{found.get('round10g_error', '')} {name}: {type(error).__name__} {error};"

    def run(argv: list[str]) -> tuple[Any, list[str]]:
        return cli_runs(module, [["--root", str(root), *argv]])[0]

    def wiring_part() -> None:
        wiring = folder / "wiring"
        shutil.copytree(root / "Plans", wiring / "Plans")
        shutil.copy(root / "worknode.schema.json", wiring / "worknode.schema.json")
        (wiring / R10F_RETIRED_FILE).write_text(json.dumps(R10F_RETIRED), encoding="utf-8")
        (wiring / ZETA_MATRIX).write_text(json.dumps({"entries": dict(ZETA_MATRIX_ENTRIES, **{
            row["ui_element_id"]: row for row in (R10G_TOMBSTONED, R10G_FAMILY)})}), encoding="utf-8")
        (wiring / ZETA_BINDINGS).write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS + [
            R10G_DROPPED]}), encoding="utf-8")
        earlier = r10e_commit(wiring, "complete rows")
        (wiring / ZETA_MATRIX).write_text(json.dumps({"entries": ZETA_MATRIX_ENTRIES}), encoding="utf-8")
        (wiring / ZETA_BINDINGS).write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS + [
            {"action_id": "act.dropped", "status": "retired"}]}), encoding="utf-8")
        later = r10e_commit(wiring, "rows removed; act.dropped kept as an id-only tombstone")
        found["r10g_wiring_heads"] = (earlier, later)
        if not (earlier and later):
            return
        wiring_index = module.PlanIndex(wiring, None)
        local = {"ui_element_id": "status.dropped", "ui_command_id": "act.dropped", "handler_location": None,
                 "kind": "local_action", "sides": ["element", "command"],
                 "contract_ref": f"{ZETA_BINDINGS}#local_actions/act.dropped"}
        rows = {"tomb_prior": dict(R10G_TOMBSTONED, sides=["element"], prior_plan_head=earlier),
                "family_prior": dict(R10G_FAMILY, sides=["element"], prior_plan_head=earlier),
                "local_prior": dict(local, prior_plan_head=earlier),
                "tomb_bare": dict(R10G_TOMBSTONED, sides=["element"]),
                "family_bare": dict(R10G_FAMILY, sides=["element"]),
                "local_bare": dict(local),
                "tomb_prior_wrong": dict(R10G_TOMBSTONED, sides=["element"], handler_location="crates/zeta/src/status.rs",
                                         prior_plan_head=earlier),
                "local_prior_wrong": dict(local, ui_element_id="status.other", prior_plan_head=earlier)}
        for name, row in rows.items():
            worknode = fresh("WN-P-003")
            worknode["wiring"] = [row]
            checks[f"r10g_wiring_{name}"] = zeta_check(module, wiring_index, wiring, f"r10g_wiring_{name}", [worknode])

    attempt("wiring", wiring_part)

    def handoff_part() -> None:
        place = folder / "handoff"
        out = place / "bind"
        graph_a = root / "a/compile-receipt.json"
        known = {state: str(root / "known" / state / "WN-P-001.json") for state in ("planned", "landed")}
        path = saved(place / "set", [rendered(fresh("WN-P-002"))])[0]
        steps: dict[str, Any] = {"planned": run(["recompile", str(path), "--workgraph", str(graph_a), "--worknodes",
                                                 known["planned"], "--bind", str(out)])}
        gated = r10e_json(path)
        steps["gate"] = run(["bind", str(path), "--out", str(out), "--base-root", str(base), "--workgraph", str(graph_a)])
        gate_receipt: dict[str, Any] = {}
        checks["r10g_handoff_gate"] = zeta_check(module, index, root, "r10g_handoff_gate", [copy.deepcopy(gated)],
                                                 keep_binding=True, keep_criteria=True, bind_folder=out, base_root=base,
                                                 for_gate=True, receipt=gate_receipt)
        steps["refresh"] = run(["recompile", str(path), "--workgraph", str(graph_a), "--worknodes", known["landed"],
                                "--bind", str(out)])
        steps["dispatch"] = run(["bind", str(path), "--out", str(out), "--base-root", str(base), "--workgraph",
                                 str(graph_a), "--landed", json.dumps({"WN-P-001": "f" * 40})])
        dispatched = r10e_json(path)
        dispatch_receipt: dict[str, Any] = {}
        checks["r10g_handoff_dispatch"] = zeta_check(module, index, root, "r10g_handoff_dispatch",
                                                     [copy.deepcopy(dispatched)], keep_binding=True, keep_criteria=True,
                                                     bind_folder=out, base_root=base, for_dispatch=True,
                                                     receipt=dispatch_receipt)
        short = place / "short"
        (short / "WN-P-002").mkdir(parents=True)
        for receipt_path in r10e_receipts(out, "gate"):
            shutil.copy(receipt_path, short / "WN-P-002" / receipt_path.name)
        short_receipt: dict[str, Any] = {}
        checks["r10g_handoff_short"] = zeta_check(module, index, root, "r10g_handoff_short", [copy.deepcopy(dispatched)],
                                                  keep_binding=True, keep_criteria=True, bind_folder=short,
                                                  base_root=base, for_dispatch=True, receipt=short_receipt)

        def row(file: Path, role: str | None = None) -> dict[str, Any]:
            return {"worknode_id": "WN-P-002", **({"role": role} if role else {}), "path": str(file),
                    "sha256": hashlib.sha256(file.read_bytes()).hexdigest()}

        gate_file = r10e_receipts(out, "gate")[-1]
        links = sorted((place / "links/WN-P-002").glob("*.json"))
        steps.update(gate_receipt=gate_receipt, dispatch_receipt=dispatch_receipt, short_receipt=short_receipt,
                     wanted_gate=[row(gate_file, "gate")],
                     wanted_dispatch=[row(gate_file, "gate"), row(r10e_receipts(out, "dispatch")[-1], "dispatch")],
                     wanted_short=[row(short / "WN-P-002" / gate_file.name, "gate")],
                     wanted_links=[row(link) for link in links], link_count=len(links),
                     contents=(module.content_sha256(gated), module.content_sha256(dispatched)))
        found["r10g_handoff"] = steps

    attempt("handoff", handoff_part)


def r10g_handoff_pass(found: dict[str, Any]) -> list[str]:
    entry = found["r10g_handoff"]
    gate, dispatch = entry["gate_receipt"], entry["dispatch_receipt"]
    problems = []
    if entry["link_count"] != 1 or entry["contents"][0] == entry["contents"][1]:
        problems.append(f"the fixture's refresh wrote {entry['link_count']} links: {entry['refresh']!r}")
    if (gate.get("binding_receipts"), gate.get("links")) != (entry["wanted_gate"], []):
        problems.append(f"check --for-gate's run receipt names binding_receipts {gate.get('binding_receipts')!r} and links "
                        f"{gate.get('links')!r}, not {entry['wanted_gate']!r} and []")
    if (dispatch.get("binding_receipts"), dispatch.get("links")) != (entry["wanted_dispatch"], entry["wanted_links"]):
        problems.append(f"check --for-dispatch's run receipt names binding_receipts {dispatch.get('binding_receipts')!r} "
                        f"and links {dispatch.get('links')!r}, not {entry['wanted_dispatch']!r} and "
                        f"{entry['wanted_links']!r}")
    return problems


def r10g_handoff_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10g_handoff"]
    short = entry["short_receipt"]
    if (short.get("binding_receipts"), short.get("links")) != (entry["wanted_short"], entry["wanted_links"]):
        return [f"a refused check --for-dispatch (no dispatch receipt) names binding_receipts "
                f"{short.get('binding_receipts')!r} and links {short.get('links')!r}, not {entry['wanted_short']!r} and "
                f"{entry['wanted_links']!r}"]
    return []


R10G_CASES = [
    {"id": "r10g-id-only-tombstone-passes",
     "source": "round 10g, R123 (lead's ruling): a removal row named by an id-only tombstone or retired list that also "
               "names prior_plan_head resolves there, every column checked: a retired production row, a retired family, "
               "and a local_action whose entry now holds only its action_id",
     "problems_lack": [(f"r10g_wiring_{name}", "wiring row 1") for name in ("tomb_prior", "family_prior", "local_prior")]},
    {"id": "r10g-id-only-tombstone-refused",
     "source": "round 10g, R123 (lead's ruling): the same rows without prior_plan_head are refused, naming the row, and a "
               "wrong column at prior_plan_head is refused",
     "problems_hold": [("r10g_wiring_tomb_bare", "wiring row 1 (status.tombstoned): the production matrix "
                                                 "Plans/Wiring_Matrix.production.json holds no entry 'status.tombstoned'"),
                       ("r10g_wiring_tomb_bare", R10G_ID_ONLY.format(kind="a row")),
                       ("r10g_wiring_family_bare", "wiring row 1 (home.files.move.left)"),
                       ("r10g_wiring_family_bare", R10G_ID_ONLY.format(kind="a family")),
                       ("r10g_wiring_local_bare", R10G_LOCAL_ID_ONLY),
                       ("r10g_wiring_tomb_prior_wrong", "wiring row 1 (status.tombstoned): handler_location "
                                                        "'crates/zeta/src/status.rs' is not the production matrix "
                                                        "Plans/Wiring_Matrix.production.json at prior_plan_head"),
                       ("r10g_wiring_local_prior_wrong", "wiring row 1 (status.other): ui_element_id status.other is not "
                                                         "the typed action's gui_consumer 'status.dropped'")]},
    {"id": "r10g-hand-off-record-passes",
     "source": "round 10g, R113 hand-off record (lead's ruling): check --for-gate names in its run receipt the gate "
               "receipt it consumed, and check --for-dispatch the gate receipt, the link back to its content and the "
               "dispatch receipt, each with its path and sha256",
     "problems_lack": [("r10g_handoff_gate", "binding receipt"), ("r10g_handoff_dispatch", "binding receipt")],
     "compiled": r10g_handoff_pass},
    {"id": "r10g-hand-off-record-refused",
     "source": "round 10g, R113 hand-off record (lead's ruling): a check --for-dispatch refused for a missing dispatch "
               "receipt still names the gate receipt and link it consumed, and no dispatch receipt",
     "problems_hold": [("r10g_handoff_short", "no dispatch binding receipt")],
     "compiled": r10g_handoff_refused},
]


R10H_SIX_BODY = {
    'rehydrated': (
        'subagent.context_rehydrated 1.0.0 — newly authored owner contract under DL-045.\nPrepared without adm'
        'ission. Exact payload is Plans/event_payloads/subagent_context_rehydrated.schema.json (pm.event_payl'
        'oad.subagent_context_rehydrated.v1); no sibling or legacy spelling is admitted. Scope is application'
        '_or_project; project_id is a real immutable Project ID or, only for application scope, null; never a'
        'n empty or sentinel Project. Payload project_id equals the envelope join. Existing CV-365 scope rule'
        's remain mandatory. CV-366 child lineage joins remain mandatory. Optional envelope lineage comes fro'
        'm the original operation, never ambient focus. Schema-only validity is insufficient. Context before_'
        'revision and after_revision require after=before+1; payload.run_id and envelope.run_id identify the '
        'parent and payload.child_run_id the exact child, joined to the original accepted child lineage.\nProd'
        'ucer: effective-context runtime rehydration adapter. When an already supported rehydration restores '
        'effective context, bind the original source refs and before/after effective-context revisions to the'
        ' exact child identity. Source access/deletion checks precede restoration. No source history is rewri'
        'tten, no missing source is fabricated, and replay never rehydrates or calls a provider.\nFreeze opera'
        'tion_id from fresh entropy in the original owning operation before its effect; preserve it and all s'
        'ource facts on retry/restart. Freeze the completion payload after owner success, before append. If t'
        'he original operation cannot durably retain its intent/result, publication fails closed: never rerun'
        ' the effect to reconstruct evidence. This contract creates no independent operation journal or store'
        'd value. The owner retains its existing intent/result and source refs under its existing storage con'
        'tract.\nAdopt SP-286 first-AppendReceipt custody and CV-339 full-value v2 successor by name, includin'
        'g SP-336/SP-347 current group-commit rules. Validate admission before append; absent membership, unr'
        'esolved retention or unavailable source custody prevents activation. Referenced bodies commit under '
        'SP-337 before append. The first original AppendReceipt is exposed only after the durable group frame'
        '; terminal event success publication follows that receipt. Lost acknowledgement returns that origina'
        'l full stored result and receipt, never a second effect or new receipt; equal identity with differen'
        't semantic digest is a conflict, not a retry.\nIdentity digest is SHA-256 of UTF-8 compact JSON array'
        ' ["subagent.context_rehydrated", "1.0.0", storage_instance_id, payload.project_id, payload.operation'
        '_id], with ensure_ascii=false, no whitespace and array order preserved. event_id="evt_"+digest; Proj'
        'ect idempotency_key="subagent.context_rehydrated:"+digest; application idempotency_key=application@1'
        ':{hex(server_id)}:{hex(owner_operation_id)} exactly under CV-366. For subagent.context_rehydrated, s'
        'erver_id is the actual Server identity durably frozen by its original effective-context runtime rehy'
        'dration adapter; owner_operation_id is that same original payload.operation_id. Encode each complete'
        ' exact UTF-8 byte string as lowercase hexadecimal without hashing, trimming or normalization; absent'
        ' original Server identity refuses publication. Never take Server identity from the retrying Client, '
        'current focus or storage_instance_id; family_revision=1.0.0, replay_policy=dedupe_by_idempotency_key'
        ', redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecord for the closed envelope, not a'
        ' local field list. Envelope occurred_at_utc equals payload.occurred_at_utc byte-for-byte from the or'
        'iginal accepted child-context rehydration operation; retry time is forbidden. Storage alone assigns '
        'sequence_id, observed_at_utc and persisted_at_utc. Full producer semantic digest uses EventRecord an'
        'd CV-339, not only the identity tuple.\nExact envelope joins for subagent.context_rehydrated: actor_r'
        'ef is the non-empty non-secret actor reference retained by the original accepted child-context rehyd'
        'ration operation for payload.agent_id and the exact payload.child_run_id. correlation_id is the non-'
        'empty correlation_id frozen by that same original owner operation; payload.operation_id equals its i'
        'mmutable operation_id. Never synthesize either required value as null. Scope/project and the entire '
        'frozen payload must equal that original operation result. Envelope run_id equals payload.run_id and '
        'the original parent run; the original source must also join payload.agent_id, child_run_id and befor'
        'e/after revisions. Other nullable EventRecord lineage, account, causal and upstream-sequence joins c'
        'opy the retained original operation facts, including required-present nulls only when that original '
        'has no such join; they are never populated from ambient focus. For subagent.context_rehydrated, meas'
        'ure the exact uncompressed canonical MessagePack logical body bytes under Case L-2. At most 16 KiB s'
        'tays inline with payload_ref=null. Above 16 KiB, SP-337 owns the pack bytes/index: payload={} and pa'
        'yload_ref is UTF-8 compact JSON with lexicographically sorted keys {"blake3_id":<lowercase BLAKE3 of'
        ' those exact bytes>,"byte_size":<exact uncompressed byte count>,"media_type":"application/msgpack"},'
        " no whitespace. This newly authored owner binding preserves EventRecord's existing string ref type a"
        'nd the same exact closed logical payload schema after authorized resolution. In external mode every '
        'payload field join and identity recipe in this unit refers to that resolved logical body; the stored'
        ' inline map stays empty. Freeze body, descriptor and representation before append; pack bytes and in'
        'dex must be durable before receipt issuance. Reject oversized inline bodies, inline/base64 duplicate'
        's, missing or uncommitted pack/index, changed bytes/id/size/media type, unavailable permission/delet'
        'ion/hold/source, and substituted refs. Do not hash payload-store bytes with SHA-256; CV-339 semantic'
        '/full-value domains remain unchanged. Resolved logical payload joins the complete original result; i'
        'mmutable replay returns the original stored representation and receipt. New-native migration fields '
        'are null. Freeze all these producer values before append and resolve the complete original EventReco'
        'rd through storage.first_append_receipt.resolve_full_value.v1 on receipt-dependent recovery. Require'
        'd non-null fields retain their schema-required types.\nOperating consumer reader.context.rehydrated@1'
        '.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index@1.0.0, ex'
        'plicitly adopting SP-278. It reads this exact event_type/revision/scope only after the complete CURR'
        'ENT-selected global frontier is verified. Its checkpoint is the existing checkpoints key event_recor'
        'd_index_checkpoint.v1:{storage_instance_id}, value Plans/event_record_index_checkpoint.schema.json#/'
        '$defs/checkpoint; no family-specific persisted cursor or projection is introduced. Generic rows and '
        'frontier advance atomically by the existing SP-278 CAS; a failed CAS preserves the old publication a'
        'nd is retried from a fresh snapshot. Operating reads are passive with no durable progress, so their '
        'own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in one real re'
        'db snapshot; any stored read token must instead be the nine-field DL-076 durable token with redb_sna'
        'pshot_id removed, never a persisted snapshot identity. Rebuild uses original retained seglog through'
        ' SP-278, preserving identity and no side effects. Unauthorized, deleted, unsupported, stale or unres'
        'olved source reads return unavailable; they cannot produce empty-success evidence.\nProfile rationale'
        ' for subagent.context_rehydrated: source and effective-context bodies remain behind authorized refs;'
        ' redaction_profile=secret_refs_only is an existing EventRecord value and does not grant source acces'
        "s.\nCustody remains with effective-context runtime rehydration adapter and Storage's original seglog/"
        'payload owners. Store only bounded metadata and opaque authorized source refs; no transcript, diff b'
        'ody, secrets, provider response, private absolute path or credential content. Recheck current permis'
        'sion, source deletion/tombstone and hold gates before each disclosure; a ref is not permission. Back'
        'up captures coherent original events, refs and first-receipt custody under BRS-031; derived index is'
        ' rebuildable, never backup authority. Restore verifies original identities and current source availa'
        'bility; missing originals remain unavailable rather than reconstructed from an index.\nRetention poli'
        'cy: RP-RUNTIME-365D. Runtime context events are Runtime/run/child attempt evidence under Storage Cas'
        'e L-3, 365 days, subject to existing holds and source anchors. For a PENDING marker no class is sele'
        'cted: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D (operational diagnostic)'
        ', or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual role. Ex'
        'isting generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints; no '
        'new stored derived record is owned here.\nCompatibility: only this exact 1.0.0 schema is a current wr'
        'iter candidate. Historical names/bytes remain unchanged; unknown future revisions halt the consumer '
        "before advance, never normalize by guessed payload. Withdrawal first disables the exact producer's a"
        'dmission, drains/fences outstanding intents and prohibits append under stale admission. Then reader.'
        'context.rehydrated@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing '
        'remains available for other families. Re-enable only after governed schema/admission validation and '
        'verified SP-278 rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution'
        ' is authorized.\nExact-family oracle matrix for subagent.context_rehydrated: Plans/small_owner_event_'
        'fixtures.json owns its full EventRecord, independent original owner operation/result, original eleve'
        'n-field receipt and four-field append result, full-value commitment, and positive/negative vectors; '
        'scripts/pm-small-owner-events.py validates them without registry admission. Positive append vectors '
        'assume fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DE'
        'CISION refuse activation. Every required envelope field, profile (including redacted_refs_only), act'
        'or/correlation/time/payload/subject join and same-identity changed semantic value has a refusal vect'
        'or. The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original '
        'intent/original result/current owner acceptance/body commit/current lease/restore controls before ap'
        'pend, then cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A dura'
        'ble commit with lost acknowledgement or lagging custody rows returns the same original result/receip'
        't; no durable commit returns no receipt. The original owner acceptance freezes its admission epoch, '
        'actual owner session and restore occurrence; seal compares all three to current owner/Storage contro'
        'ls. Re-enable never relabels an old intent: fresh acceptance uses a different logical operation_id. '
        'Recovery never reruns effective-context runtime rehydration adapter or reconstructs old owner admiss'
        'ion. Withdrawal vectors fence pending/prepared and stale-epoch intents, preserve previously issued i'
        'mmutable replay without effects, refuse the withdrawn operating reader, keep unrelated global indexi'
        'ng, and require governed new admission plus verified SP-278 rebuild/currentness before fresh work. B'
        'ackup/source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the'
        ' old complete publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, re'
        'store authority and action-spy execution of these authored cases remain NOT_RUN.\nStatic schema and s'
        'emantic oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py. Nati'
        've append durability, crash cuts, backup/restore and live permission/CAS tests are authored obligati'
        'ons, NOT_RUN. No writer, handler or native availability follows from this preparation.\nsubagent.cont'
        'ext_rehydrated append and current retry reject replay_policy=projector_replay_only as replay_only_no'
        't_appendable before semantic receipt resolution. That policy remains compatibility-reader-only; immu'
        'table historical semantic/full-value reads retain their separate role and unchanged digest. Before t'
        'erminal publication validate the delivered eleven-field first AppendReceipt against protected origin'
        'al committed full-value custody and its exact EventRecord/result; a foreign, missing or mutated rece'
        'ipt publishes no success and never undoes or duplicates the already durable frame. Each identifier/p'
        'ath regex uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its exact-family f'
        'ixture matrix tests replay-only append/retry, every receipt-publication field, encoded project~ part'
        'itions, the inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body bo'
        'undaries.\nCheckpoint identity for subagent.context_rehydrated: before atomic rebuild publication, va'
        'lidate the nine-field durable token against the SP-278 read_token schema with redb_snapshot_id remov'
        'ed and full-match identifier checks. Its storage_instance_id, source_selection.storage_instance_id a'
        'nd event_record_index_checkpoint.v1:{storage_instance_id} key must identify the Storage instance of '
        'this original event; its index_dataset_name must identify its generation_id. Match every durable fie'
        'ld to the independently captured CURRENT-selected live token after removing only redb_snapshot_id, a'
        'nd match the publication frontier_revision to that token. Missing, malformed, foreign, coherently su'
        'bstituted, trailing-LF or stale tokens preserve the old rows and checkpoint without effects; never c'
        'opy an unchecked proposed checkpoint. Passive reads validate the same Storage/key/generation joins b'
        'efore comparing the exact selected live token. Each exact-family oracle includes these identity fail'
        'ures, persisted-snapshot refusal and immutable-publication checks.\nHistorical operating reads and re'
        "build for subagent.context_rehydrated authenticate the retained EventRecord against Storage's protec"
        'ted original source and full-value commitment at the selected CURRENT frontier, including Storage-as'
        'signed sequence_id, observed_at_utc and persisted_at_utc. A retained event valid when written remain'
        's readable after live owner request/session/admission retirement, including compatibility-reader-onl'
        'y projector_replay_only history; never rerun current-writer admission or require a transient old own'
        'er request. Current reader withdrawal, permission, source presence/deletion/hold and supported-versi'
        'on fences still apply. Forged bytes, foreign family/Storage/source selection or missing protected or'
        'iginals refuse disclosure and preserve the old rebuild publication. Caller semantic retry continues '
        'to exclude Storage-assigned metadata; append/current retry still refuse replay_only_not_appendable. '
        'Check 11 isolation is exercised by the Method B guard tables in scripts/pm_small_owner_table_*.py un'
        'der the gated scripts/pm_guard_isolation.py: each refusal witness starts from a valid case, changes '
        'one semantic fact and keeps all Storage/source, generation/dataset and selected/durable observation '
        'copies coherent. The tool cuts each guard row in turn; its witnesses must become accepted, unrelated'
        ' witnesses must still reject, and the complete checker must fail. Identifier grammar failures are se'
        'parate from valid-grammar identity mismatches; no production guard is weakened.\nSweep part 2A/2B num'
        'bers for subagent.context_rehydrated: current input uses the shared CV-1100 calls (current_integer_t'
        'oken/current_integer at every integer slot, producer_semantic_bytes/producer_semantic_digest over th'
        'e unchanged full producer projection beside CV-317, storage_value_bytes with EVENT_VALUE beside SP-0'
        '26/SP-236, and storage_uint64 beside SP-1100 at the Storage sequence joins); no lane-local integer c'
        'ap, serializer or normalization remains. Retained originals verify under the write-time recipe named'
        ' by the one write receipt Storage sealed with that exact original beside SP-1101/SP-286 (the frozen '
        'dm-retained-producer-v1 recipe for originals the earlier writer wrote, the current CV-1100 producer '
        'recipe for originals the current writer wrote), selected only through the protected original custody'
        ', never by default and never through current request data; an original without that receipt, or with'
        ' more than one, does not resolve; full Storage uint64, physical float bytes and signed zero are pres'
        'erved. Current and retained timestamps are checked by the shared CV-1101 predicate pm_event_datetime'
        '.date_time: occurred_at_utc and the family payload clock use the event_record profile, and Storage-a'
        'ssigned observed_at_utc and persisted_at_utc use the storage_utc_z profile beside CV-253; the recipe'
        ' that receipt selects beside SP-1101 selects those profiles (both DM recipes bind the same ones), an'
        'd request data cannot select a profile.\n\nCurrent registration (2026-11-19): Plans/Decision_Log.md#DL'
        '-550 registers only subagent.context_rehydrated; consult the exact live row and selected version in '
        'Plans/event_family_registry.json. The preparation-time pending marker above does not fence an alread'
        'y registered family whose retention is assigned. Absence, an unsupported selected version, missing r'
        'equired producer adoption, authorization or original custody still refuses append/publication. Nativ'
        'e execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or g'
        'overnance seal.'),
    'shrunk': (
        'subagent.context_shrunk 1.0.0 — newly authored owner contract under DL-045.\nPrepared without admissi'
        'on. Exact payload is Plans/event_payloads/subagent_context_shrunk.schema.json (pm.event_payload.suba'
        'gent_context_shrunk.v1); no sibling or legacy spelling is admitted. Scope is application_or_project;'
        ' project_id is a real immutable Project ID or, only for application scope, null; never an empty or s'
        'entinel Project. Payload project_id equals the envelope join. Existing CV-365 scope rules remain man'
        'datory. CV-366 child lineage joins remain mandatory. Optional envelope lineage comes from the origin'
        'al operation, never ambient focus. Schema-only validity is insufficient. Context before_revision and'
        ' after_revision require after=before+1; payload.run_id and envelope.run_id identify the parent and p'
        'ayload.child_run_id the exact child, joined to the original accepted child lineage.\nProducer: effect'
        'ive-context runtime shrinking adapter. When the existing effective-context shrinker commits a shorte'
        'r replacement, preserve source refs and rehydration handles. Automatic default scope remains tool re'
        'sults; optional retrieved/plan blocks require their existing configuration. Protected working-set, s'
        'ystem/provider/persona/tool definitions remain immune. No original history is rewritten and replay n'
        'ever shrinks or calls a provider.\nFreeze operation_id from fresh entropy in the original owning oper'
        'ation before its effect; preserve it and all source facts on retry/restart. Freeze the completion pa'
        'yload after owner success, before append. If the original operation cannot durably retain its intent'
        '/result, publication fails closed: never rerun the effect to reconstruct evidence. This contract cre'
        'ates no independent operation journal or stored value. The owner retains its existing intent/result '
        'and source refs under its existing storage contract.\nAdopt SP-286 first-AppendReceipt custody and CV'
        '-339 full-value v2 successor by name, including SP-336/SP-347 current group-commit rules. Validate a'
        'dmission before append; absent membership, unresolved retention or unavailable source custody preven'
        'ts activation. Referenced bodies commit under SP-337 before append. The first original AppendReceipt'
        ' is exposed only after the durable group frame; terminal event success publication follows that rece'
        'ipt. Lost acknowledgement returns that original full stored result and receipt, never a second effec'
        't or new receipt; equal identity with different semantic digest is a conflict, not a retry.\nIdentity'
        ' digest is SHA-256 of UTF-8 compact JSON array ["subagent.context_shrunk", "1.0.0", storage_instance'
        '_id, payload.project_id, payload.operation_id], with ensure_ascii=false, no whitespace and array ord'
        'er preserved. event_id="evt_"+digest; Project idempotency_key="subagent.context_shrunk:"+digest; app'
        'lication idempotency_key=application@1:{hex(server_id)}:{hex(owner_operation_id)} exactly under CV-3'
        '66. For subagent.context_shrunk, server_id is the actual Server identity durably frozen by its origi'
        'nal effective-context runtime shrinking adapter; owner_operation_id is that same original payload.op'
        'eration_id. Encode each complete exact UTF-8 byte string as lowercase hexadecimal without hashing, t'
        'rimming or normalization; absent original Server identity refuses publication. Never take Server ide'
        'ntity from the retrying Client, current focus or storage_instance_id; family_revision=1.0.0, replay_'
        'policy=dedupe_by_idempotency_key, redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecor'
        'd for the closed envelope, not a local field list. Envelope occurred_at_utc equals payload.occurred_'
        'at_utc byte-for-byte from the original accepted child-context shrink operation; retry time is forbid'
        'den. Storage alone assigns sequence_id, observed_at_utc and persisted_at_utc. Full producer semantic'
        ' digest uses EventRecord and CV-339, not only the identity tuple.\nExact envelope joins for subagent.'
        'context_shrunk: actor_ref is the non-empty non-secret actor reference retained by the original accep'
        'ted child-context shrink operation for payload.agent_id and the exact payload.child_run_id. correlat'
        'ion_id is the non-empty correlation_id frozen by that same original owner operation; payload.operati'
        'on_id equals its immutable operation_id. Never synthesize either required value as null. Scope/proje'
        'ct and the entire frozen payload must equal that original operation result. Envelope run_id equals p'
        'ayload.run_id and the original parent run; the original source must also join payload.agent_id, chil'
        'd_run_id and before/after revisions. Other nullable EventRecord lineage, account, causal and upstrea'
        'm-sequence joins copy the retained original operation facts, including required-present nulls only w'
        'hen that original has no such join; they are never populated from ambient focus. For subagent.contex'
        't_shrunk, measure the exact uncompressed canonical MessagePack logical body bytes under Case L-2. At'
        ' most 16 KiB stays inline with payload_ref=null. Above 16 KiB, SP-337 owns the pack bytes/index: pay'
        'load={} and payload_ref is UTF-8 compact JSON with lexicographically sorted keys {"blake3_id":<lower'
        'case BLAKE3 of those exact bytes>,"byte_size":<exact uncompressed byte count>,"media_type":"applicat'
        'ion/msgpack"}, no whitespace. This newly authored owner binding preserves EventRecord\'s existing str'
        'ing ref type and the same exact closed logical payload schema after authorized resolution. In extern'
        'al mode every payload field join and identity recipe in this unit refers to that resolved logical bo'
        'dy; the stored inline map stays empty. Freeze body, descriptor and representation before append; pac'
        'k bytes and index must be durable before receipt issuance. Reject oversized inline bodies, inline/ba'
        'se64 duplicates, missing or uncommitted pack/index, changed bytes/id/size/media type, unavailable pe'
        'rmission/deletion/hold/source, and substituted refs. Do not hash payload-store bytes with SHA-256; C'
        'V-339 semantic/full-value domains remain unchanged. Resolved logical payload joins the complete orig'
        'inal result; immutable replay returns the original stored representation and receipt. New-native mig'
        'ration fields are null. Freeze all these producer values before append and resolve the complete orig'
        'inal EventRecord through storage.first_append_receipt.resolve_full_value.v1 on receipt-dependent rec'
        'overy. Required non-null fields retain their schema-required types.\nOperating consumer reader.contex'
        't.shrunk@1.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index'
        '@1.0.0, explicitly adopting SP-278. It reads this exact event_type/revision/scope only after the com'
        'plete CURRENT-selected global frontier is verified. Its checkpoint is the existing checkpoints key e'
        'vent_record_index_checkpoint.v1:{storage_instance_id}, value Plans/event_record_index_checkpoint.sch'
        'ema.json#/$defs/checkpoint; no family-specific persisted cursor or projection is introduced. Generic'
        ' rows and frontier advance atomically by the existing SP-278 CAS; a failed CAS preserves the old pub'
        'lication and is retried from a fresh snapshot. Operating reads are passive with no durable progress,'
        ' so their own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in o'
        'ne real redb snapshot; any stored read token must instead be the nine-field DL-076 durable token wit'
        'h redb_snapshot_id removed, never a persisted snapshot identity. Rebuild uses original retained segl'
        'og through SP-278, preserving identity and no side effects. Unauthorized, deleted, unsupported, stal'
        'e or unresolved source reads return unavailable; they cannot produce empty-success evidence.\nProfile'
        ' rationale for subagent.context_shrunk: source and effective-context bodies remain behind authorized'
        ' refs; redaction_profile=secret_refs_only is an existing EventRecord value and does not grant source'
        " access.\nCustody remains with effective-context runtime shrinking adapter and Storage's original seg"
        'log/payload owners. Store only bounded metadata and opaque authorized source refs; no transcript, di'
        'ff body, secrets, provider response, private absolute path or credential content. Recheck current pe'
        'rmission, source deletion/tombstone and hold gates before each disclosure; a ref is not permission. '
        'Backup captures coherent original events, refs and first-receipt custody under BRS-031; derived inde'
        'x is rebuildable, never backup authority. Restore verifies original identities and current source av'
        'ailability; missing originals remain unavailable rather than reconstructed from an index.\nRetention '
        'policy: RP-RUNTIME-365D. Runtime context events are Runtime/run/child attempt evidence under Storage'
        ' Case L-3, 365 days, subject to existing holds and source anchors. For a PENDING marker no class is '
        'selected: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D (operational diagnos'
        'tic), or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual role'
        '. Existing generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints;'
        ' no new stored derived record is owned here.\nCompatibility: only this exact 1.0.0 schema is a curren'
        't writer candidate. Historical names/bytes remain unchanged; unknown future revisions halt the consu'
        'mer before advance, never normalize by guessed payload. Withdrawal first disables the exact producer'
        "'s admission, drains/fences outstanding intents and prohibits append under stale admission. Then rea"
        'der.context.shrunk@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing '
        'remains available for other families. Re-enable only after governed schema/admission validation and '
        'verified SP-278 rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution'
        ' is authorized.\nExact-family oracle matrix for subagent.context_shrunk: Plans/small_owner_event_fixt'
        'ures.json owns its full EventRecord, independent original owner operation/result, original eleven-fi'
        'eld receipt and four-field append result, full-value commitment, and positive/negative vectors; scri'
        'pts/pm-small-owner-events.py validates them without registry admission. Positive append vectors assu'
        'me fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DECISI'
        'ON refuse activation. Every required envelope field, profile (including redacted_refs_only), actor/c'
        'orrelation/time/payload/subject join and same-identity changed semantic value has a refusal vector. '
        'The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original inte'
        'nt/original result/current owner acceptance/body commit/current lease/restore controls before append'
        ', then cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A durable '
        'commit with lost acknowledgement or lagging custody rows returns the same original result/receipt; n'
        'o durable commit returns no receipt. The original owner acceptance freezes its admission epoch, actu'
        'al owner session and restore occurrence; seal compares all three to current owner/Storage controls. '
        'Re-enable never relabels an old intent: fresh acceptance uses a different logical operation_id. Reco'
        'very never reruns effective-context runtime shrinking adapter or reconstructs old owner admission. W'
        'ithdrawal vectors fence pending/prepared and stale-epoch intents, preserve previously issued immutab'
        'le replay without effects, refuse the withdrawn operating reader, keep unrelated global indexing, an'
        'd require governed new admission plus verified SP-278 rebuild/currentness before fresh work. Backup/'
        'source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the old c'
        'omplete publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, restore '
        'authority and action-spy execution of these authored cases remain NOT_RUN.\nStatic schema and semanti'
        'c oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py. Native app'
        'end durability, crash cuts, backup/restore and live permission/CAS tests are authored obligations, N'
        'OT_RUN. No writer, handler or native availability follows from this preparation.\nsubagent.context_sh'
        'runk append and current retry reject replay_policy=projector_replay_only as replay_only_not_appendab'
        'le before semantic receipt resolution. That policy remains compatibility-reader-only; immutable hist'
        'orical semantic/full-value reads retain their separate role and unchanged digest. Before terminal pu'
        'blication validate the delivered eleven-field first AppendReceipt against protected original committ'
        'ed full-value custody and its exact EventRecord/result; a foreign, missing or mutated receipt publis'
        'hes no success and never undoes or duplicates the already durable frame. Each identifier/path regex '
        'uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its exact-family fixture mat'
        'rix tests replay-only append/retry, every receipt-publication field, encoded project~ partitions, th'
        'e inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body boundaries.\n'
        'Checkpoint identity for subagent.context_shrunk: before atomic rebuild publication, validate the nin'
        'e-field durable token against the SP-278 read_token schema with redb_snapshot_id removed and full-ma'
        'tch identifier checks. Its storage_instance_id, source_selection.storage_instance_id and event_recor'
        'd_index_checkpoint.v1:{storage_instance_id} key must identify the Storage instance of this original '
        'event; its index_dataset_name must identify its generation_id. Match every durable field to the inde'
        'pendently captured CURRENT-selected live token after removing only redb_snapshot_id, and match the p'
        'ublication frontier_revision to that token. Missing, malformed, foreign, coherently substituted, tra'
        'iling-LF or stale tokens preserve the old rows and checkpoint without effects; never copy an uncheck'
        'ed proposed checkpoint. Passive reads validate the same Storage/key/generation joins before comparin'
        'g the exact selected live token. Each exact-family oracle includes these identity failures, persiste'
        'd-snapshot refusal and immutable-publication checks.\nHistorical operating reads and rebuild for suba'
        "gent.context_shrunk authenticate the retained EventRecord against Storage's protected original sourc"
        'e and full-value commitment at the selected CURRENT frontier, including Storage-assigned sequence_id'
        ', observed_at_utc and persisted_at_utc. A retained event valid when written remains readable after l'
        'ive owner request/session/admission retirement, including compatibility-reader-only projector_replay'
        '_only history; never rerun current-writer admission or require a transient old owner request. Curren'
        't reader withdrawal, permission, source presence/deletion/hold and supported-version fences still ap'
        'ply. Forged bytes, foreign family/Storage/source selection or missing protected originals refuse dis'
        'closure and preserve the old rebuild publication. Caller semantic retry continues to exclude Storage'
        '-assigned metadata; append/current retry still refuse replay_only_not_appendable. Check 11 isolation'
        ' is exercised by the Method B guard tables in scripts/pm_small_owner_table_*.py under the gated scri'
        'pts/pm_guard_isolation.py: each refusal witness starts from a valid case, changes one semantic fact '
        'and keeps all Storage/source, generation/dataset and selected/durable observation copies coherent. T'
        'he tool cuts each guard row in turn; its witnesses must become accepted, unrelated witnesses must st'
        'ill reject, and the complete checker must fail. Identifier grammar failures are separate from valid-'
        'grammar identity mismatches; no production guard is weakened.\nSweep part 2A/2B numbers for subagent.'
        'context_shrunk: current input uses the shared CV-1100 calls (current_integer_token/current_integer a'
        't every integer slot, producer_semantic_bytes/producer_semantic_digest over the unchanged full produ'
        'cer projection beside CV-317, storage_value_bytes with EVENT_VALUE beside SP-026/SP-236, and storage'
        '_uint64 beside SP-1100 at the Storage sequence joins); no lane-local integer cap, serializer or norm'
        'alization remains. Retained originals verify under the write-time recipe named by the one write rece'
        'ipt Storage sealed with that exact original beside SP-1101/SP-286 (the frozen dm-retained-producer-v'
        '1 recipe for originals the earlier writer wrote, the current CV-1100 producer recipe for originals t'
        'he current writer wrote), selected only through the protected original custody, never by default and'
        ' never through current request data; an original without that receipt, or with more than one, does n'
        'ot resolve; full Storage uint64, physical float bytes and signed zero are preserved. Current and ret'
        'ained timestamps are checked by the shared CV-1101 predicate pm_event_datetime.date_time: occurred_a'
        't_utc and the family payload clock use the event_record profile, and Storage-assigned observed_at_ut'
        'c and persisted_at_utc use the storage_utc_z profile beside CV-253; the recipe that receipt selects '
        'beside SP-1101 selects those profiles (both DM recipes bind the same ones), and request data cannot '
        'select a profile.\n\nCurrent registration (2026-11-19): Plans/Decision_Log.md#DL-551 registers only su'
        'bagent.context_shrunk; consult the exact live row and selected version in Plans/event_family_registr'
        'y.json. The preparation-time pending marker above does not fence an already registered family whose '
        'retention is assigned. Absence, an unsupported selected version, missing required producer adoption,'
        ' authorization or original custody still refuses append/publication. Native execution remains NOT_RU'
        'N; membership grants no owner adoption, effect, checkpoint permission or governance seal.'),
}
R10H_PP_TEXT = {
    'PP-151': (
        'subagent.context_rehydrated 1.0.0 — newly authored owner contract under DL-045.\nPrepared without adm'
        'ission. Exact payload is Plans/event_payloads/subagent_context_rehydrated.schema.json (pm.event_payl'
        'oad.subagent_context_rehydrated.v1); no sibling or legacy spelling is admitted. Scope is application'
        '_or_project; project_id is a real immutable Project ID or, only for application scope, null; never a'
        'n empty or sentinel Project. Payload project_id equals the envelope join. Existing CV-365 scope rule'
        's remain mandatory. CV-366 child lineage joins remain mandatory. Optional envelope lineage comes fro'
        'm the original operation, never ambient focus. Schema-only validity is insufficient. Context before_'
        'revision and after_revision require after=before+1; payload.run_id and envelope.run_id identify the '
        'parent and payload.child_run_id the exact child, joined to the original accepted child lineage.\nProd'
        'ucer: effective-context runtime rehydration adapter. When an already supported rehydration restores '
        'effective context, bind the original source refs and before/after effective-context revisions to the'
        ' exact child identity. Source access/deletion checks precede restoration. No source history is rewri'
        'tten, no missing source is fabricated, and replay never rehydrates or calls a provider.\nFreeze opera'
        'tion_id from fresh entropy in the original owning operation before its effect; preserve it and all s'
        'ource facts on retry/restart. Freeze the completion payload after owner success, before append. If t'
        'he original operation cannot durably retain its intent/result, publication fails closed: never rerun'
        ' the effect to reconstruct evidence. This contract creates no independent operation journal or store'
        'd value. The owner retains its existing intent/result and source refs under its existing storage con'
        'tract.\nAdopt SP-286 first-AppendReceipt custody and CV-339 full-value v2 successor by name, includin'
        'g SP-336/SP-347 current group-commit rules. Validate admission before append; absent membership, unr'
        'esolved retention or unavailable source custody prevents activation. Referenced bodies commit under '
        'SP-337 before append. The first original AppendReceipt is exposed only after the durable group frame'
        '; terminal event success publication follows that receipt. Lost acknowledgement returns that origina'
        'l full stored result and receipt, never a second effect or new receipt; equal identity with differen'
        't semantic digest is a conflict, not a retry.\nIdentity digest is SHA-256 of UTF-8 compact JSON array'
        ' ["subagent.context_rehydrated", "1.0.0", storage_instance_id, payload.project_id, payload.operation'
        '_id], with ensure_ascii=false, no whitespace and array order preserved. event_id="evt_"+digest; Proj'
        'ect idempotency_key="subagent.context_rehydrated:"+digest; application idempotency_key=application@1'
        ':{hex(server_id)}:{hex(owner_operation_id)} exactly under CV-366. For subagent.context_rehydrated, s'
        'erver_id is the actual Server identity durably frozen by its original effective-context runtime rehy'
        'dration adapter; owner_operation_id is that same original payload.operation_id. Encode each complete'
        ' exact UTF-8 byte string as lowercase hexadecimal without hashing, trimming or normalization; absent'
        ' original Server identity refuses publication. Never take Server identity from the retrying Client, '
        'current focus or storage_instance_id; family_revision=1.0.0, replay_policy=dedupe_by_idempotency_key'
        ', redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecord for the closed envelope, not a'
        ' local field list. Envelope occurred_at_utc equals payload.occurred_at_utc byte-for-byte from the or'
        'iginal accepted child-context rehydration operation; retry time is forbidden. Storage alone assigns '
        'sequence_id, observed_at_utc and persisted_at_utc. Full producer semantic digest uses EventRecord an'
        'd CV-339, not only the identity tuple.\nExact envelope joins for subagent.context_rehydrated: actor_r'
        'ef is the non-empty non-secret actor reference retained by the original accepted child-context rehyd'
        'ration operation for payload.agent_id and the exact payload.child_run_id. correlation_id is the non-'
        'empty correlation_id frozen by that same original owner operation; payload.operation_id equals its i'
        'mmutable operation_id. Never synthesize either required value as null. Scope/project and the entire '
        'frozen payload must equal that original operation result. Envelope run_id equals payload.run_id and '
        'the original parent run; the original source must also join payload.agent_id, child_run_id and befor'
        'e/after revisions. Other nullable EventRecord lineage, account, causal and upstream-sequence joins c'
        'opy the retained original operation facts, including required-present nulls only when that original '
        'has no such join; they are never populated from ambient focus. For subagent.context_rehydrated, meas'
        'ure the exact uncompressed canonical MessagePack logical body bytes under Case L-2. At most 16 KiB s'
        'tays inline with payload_ref=null. Above 16 KiB, SP-337 owns the pack bytes/index: payload={} and pa'
        'yload_ref is UTF-8 compact JSON with lexicographically sorted keys {"blake3_id":<lowercase BLAKE3 of'
        ' those exact bytes>,"byte_size":<exact uncompressed byte count>,"media_type":"application/msgpack"},'
        " no whitespace. This newly authored owner binding preserves EventRecord's existing string ref type a"
        'nd the same exact closed logical payload schema after authorized resolution. In external mode every '
        'payload field join and identity recipe in this unit refers to that resolved logical body; the stored'
        ' inline map stays empty. Freeze body, descriptor and representation before append; pack bytes and in'
        'dex must be durable before receipt issuance. Reject oversized inline bodies, inline/base64 duplicate'
        's, missing or uncommitted pack/index, changed bytes/id/size/media type, unavailable permission/delet'
        'ion/hold/source, and substituted refs. Do not hash payload-store bytes with SHA-256; CV-339 semantic'
        '/full-value domains remain unchanged. Resolved logical payload joins the complete original result; i'
        'mmutable replay returns the original stored representation and receipt. New-native migration fields '
        'are null. Freeze all these producer values before append and resolve the complete original EventReco'
        'rd through storage.first_append_receipt.resolve_full_value.v1 on receipt-dependent recovery. Require'
        'd non-null fields retain their schema-required types.\nOperating consumer reader.context.rehydrated@1'
        '.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index@1.0.0, ex'
        'plicitly adopting SP-278. It reads this exact event_type/revision/scope only after the complete CURR'
        'ENT-selected global frontier is verified. Its checkpoint is the existing checkpoints key event_recor'
        'd_index_checkpoint.v1:{storage_instance_id}, value Plans/event_record_index_checkpoint.schema.json#/'
        '$defs/checkpoint; no family-specific persisted cursor or projection is introduced. Generic rows and '
        'frontier advance atomically by the existing SP-278 CAS; a failed CAS preserves the old publication a'
        'nd is retried from a fresh snapshot. Operating reads are passive with no durable progress, so their '
        'own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in one real re'
        'db snapshot; any stored read token must instead be the nine-field DL-076 durable token with redb_sna'
        'pshot_id removed, never a persisted snapshot identity. Rebuild uses original retained seglog through'
        ' SP-278, preserving identity and no side effects. Unauthorized, deleted, unsupported, stale or unres'
        'olved source reads return unavailable; they cannot produce empty-success evidence.\nProfile rationale'
        ' for subagent.context_rehydrated: source and effective-context bodies remain behind authorized refs;'
        ' redaction_profile=secret_refs_only is an existing EventRecord value and does not grant source acces'
        "s.\nCustody remains with effective-context runtime rehydration adapter and Storage's original seglog/"
        'payload owners. Store only bounded metadata and opaque authorized source refs; no transcript, diff b'
        'ody, secrets, provider response, private absolute path or credential content. Recheck current permis'
        'sion, source deletion/tombstone and hold gates before each disclosure; a ref is not permission. Back'
        'up captures coherent original events, refs and first-receipt custody under BRS-031; derived index is'
        ' rebuildable, never backup authority. Restore verifies original identities and current source availa'
        'bility; missing originals remain unavailable rather than reconstructed from an index.\nRetention poli'
        'cy: RP-RUNTIME-365D. Runtime context events are Runtime/run/child attempt evidence under Storage Cas'
        'e L-3, 365 days, subject to existing holds and source anchors. For a PENDING marker no class is sele'
        'cted: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D (operational diagnostic)'
        ', or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual role. Ex'
        'isting generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints; no '
        'new stored derived record is owned here.\nCompatibility: only this exact 1.0.0 schema is a current wr'
        'iter candidate. Historical names/bytes remain unchanged; unknown future revisions halt the consumer '
        "before advance, never normalize by guessed payload. Withdrawal first disables the exact producer's a"
        'dmission, drains/fences outstanding intents and prohibits append under stale admission. Then reader.'
        'context.rehydrated@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing '
        'remains available for other families. Re-enable only after governed schema/admission validation and '
        'verified SP-278 rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution'
        ' is authorized.\nExact-family oracle matrix for subagent.context_rehydrated: Plans/small_owner_event_'
        'fixtures.json owns its full EventRecord, independent original owner operation/result, original eleve'
        'n-field receipt and four-field append result, full-value commitment, and positive/negative vectors; '
        'scripts/pm-small-owner-events.py validates them without registry admission. Positive append vectors '
        'assume fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DE'
        'CISION refuse activation. Every required envelope field, profile (including redacted_refs_only), act'
        'or/correlation/time/payload/subject join and same-identity changed semantic value has a refusal vect'
        'or. The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original '
        'intent/original result/current owner acceptance/body commit/current lease/restore controls before ap'
        'pend, then cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A dura'
        'ble commit with lost acknowledgement or lagging custody rows returns the same original result/receip'
        't; no durable commit returns no receipt. The original owner acceptance freezes its admission epoch, '
        'actual owner session and restore occurrence; seal compares all three to current owner/Storage contro'
        'ls. Re-enable never relabels an old intent: fresh acceptance uses a different logical operation_id. '
        'Recovery never reruns effective-context runtime rehydration adapter or reconstructs old owner admiss'
        'ion. Withdrawal vectors fence pending/prepared and stale-epoch intents, preserve previously issued i'
        'mmutable replay without effects, refuse the withdrawn operating reader, keep unrelated global indexi'
        'ng, and require governed new admission plus verified SP-278 rebuild/currentness before fresh work. B'
        'ackup/source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the'
        ' old complete publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, re'
        'store authority and action-spy execution of these authored cases remain NOT_RUN.\nStatic schema and s'
        'emantic oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py. Nati'
        've append durability, crash cuts, backup/restore and live permission/CAS tests are authored obligati'
        'ons, NOT_RUN. No writer, handler or native availability follows from this preparation.\nsubagent.cont'
        'ext_rehydrated append and current retry reject replay_policy=projector_replay_only as replay_only_no'
        't_appendable before semantic receipt resolution. That policy remains compatibility-reader-only; immu'
        'table historical semantic/full-value reads retain their separate role and unchanged digest. Before t'
        'erminal publication validate the delivered eleven-field first AppendReceipt against protected origin'
        'al committed full-value custody and its exact EventRecord/result; a foreign, missing or mutated rece'
        'ipt publishes no success and never undoes or duplicates the already durable frame. Each identifier/p'
        'ath regex uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its exact-family f'
        'ixture matrix tests replay-only append/retry, every receipt-publication field, encoded project~ part'
        'itions, the inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body bo'
        'undaries.\nCheckpoint identity for subagent.context_rehydrated: before atomic rebuild publication, va'
        'lidate the nine-field durable token against the SP-278 read_token schema with redb_snapshot_id remov'
        'ed and full-match identifier checks. Its storage_instance_id, source_selection.storage_instance_id a'
        'nd event_record_index_checkpoint.v1:{storage_instance_id} key must identify the Storage instance of '
        'this original event; its index_dataset_name must identify its generation_id. Match every durable fie'
        'ld to the independently captured CURRENT-selected live token after removing only redb_snapshot_id, a'
        'nd match the publication frontier_revision to that token. Missing, malformed, foreign, coherently su'
        'bstituted, trailing-LF or stale tokens preserve the old rows and checkpoint without effects; never c'
        'opy an unchecked proposed checkpoint. Passive reads validate the same Storage/key/generation joins b'
        'efore comparing the exact selected live token. Each exact-family oracle includes these identity fail'
        'ures, persisted-snapshot refusal and immutable-publication checks.\nHistorical operating reads and re'
        "build for subagent.context_rehydrated authenticate the retained EventRecord against Storage's protec"
        'ted original source and full-value commitment at the selected CURRENT frontier, including Storage-as'
        'signed sequence_id, observed_at_utc and persisted_at_utc. A retained event valid when written remain'
        's readable after live owner request/session/admission retirement, including compatibility-reader-onl'
        'y projector_replay_only history; never rerun current-writer admission or require a transient old own'
        'er request. Current reader withdrawal, permission, source presence/deletion/hold and supported-versi'
        'on fences still apply. Forged bytes, foreign family/Storage/source selection or missing protected or'
        'iginals refuse disclosure and preserve the old rebuild publication. Caller semantic retry continues '
        'to exclude Storage-assigned metadata; append/current retry still refuse replay_only_not_appendable. '
        'Check 11 isolation is exercised by scripts/pm-small-owner-guard-audit.py: each refusal witness start'
        's from a valid case, changes one semantic fact and keeps all Storage/source, generation/dataset and '
        'selected/durable observation copies coherent. Each enforcement rule is removed only in memory; its w'
        'itnesses must become accepted, unrelated witnesses must still reject, and the complete checker must '
        'fail. Identifier grammar failures are separate from valid-grammar identity mismatches; no production'
        ' guard is weakened.\n\nCurrent registration (2026-11-19): Plans/Decision_Log.md#DL-550 registers only '
        'subagent.context_rehydrated; consult the exact live row and selected version in Plans/event_family_r'
        'egistry.json. The preparation-time pending marker above does not fence an already registered family '
        'whose retention is assigned. Absence, an unsupported selected version, missing required producer ado'
        'ption, authorization or original custody still refuses append/publication. Native execution remains '
        'NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.'),
    'PP-152': (
        'subagent.context_shrunk 1.0.0 — newly authored owner contract under DL-045.\nPrepared without admissi'
        'on. Exact payload is Plans/event_payloads/subagent_context_shrunk.schema.json (pm.event_payload.suba'
        'gent_context_shrunk.v1); no sibling or legacy spelling is admitted. Scope is application_or_project;'
        ' project_id is a real immutable Project ID or, only for application scope, null; never an empty or s'
        'entinel Project. Payload project_id equals the envelope join. Existing CV-365 scope rules remain man'
        'datory. CV-366 child lineage joins remain mandatory. Optional envelope lineage comes from the origin'
        'al operation, never ambient focus. Schema-only validity is insufficient. Context before_revision and'
        ' after_revision require after=before+1; payload.run_id and envelope.run_id identify the parent and p'
        'ayload.child_run_id the exact child, joined to the original accepted child lineage.\nProducer: effect'
        'ive-context runtime shrinking adapter. When the existing effective-context shrinker commits a shorte'
        'r replacement, preserve source refs and rehydration handles. Automatic default scope remains tool re'
        'sults; optional retrieved/plan blocks require their existing configuration. Protected working-set, s'
        'ystem/provider/persona/tool definitions remain immune. No original history is rewritten and replay n'
        'ever shrinks or calls a provider.\nFreeze operation_id from fresh entropy in the original owning oper'
        'ation before its effect; preserve it and all source facts on retry/restart. Freeze the completion pa'
        'yload after owner success, before append. If the original operation cannot durably retain its intent'
        '/result, publication fails closed: never rerun the effect to reconstruct evidence. This contract cre'
        'ates no independent operation journal or stored value. The owner retains its existing intent/result '
        'and source refs under its existing storage contract.\nAdopt SP-286 first-AppendReceipt custody and CV'
        '-339 full-value v2 successor by name, including SP-336/SP-347 current group-commit rules. Validate a'
        'dmission before append; absent membership, unresolved retention or unavailable source custody preven'
        'ts activation. Referenced bodies commit under SP-337 before append. The first original AppendReceipt'
        ' is exposed only after the durable group frame; terminal event success publication follows that rece'
        'ipt. Lost acknowledgement returns that original full stored result and receipt, never a second effec'
        't or new receipt; equal identity with different semantic digest is a conflict, not a retry.\nIdentity'
        ' digest is SHA-256 of UTF-8 compact JSON array ["subagent.context_shrunk", "1.0.0", storage_instance'
        '_id, payload.project_id, payload.operation_id], with ensure_ascii=false, no whitespace and array ord'
        'er preserved. event_id="evt_"+digest; Project idempotency_key="subagent.context_shrunk:"+digest; app'
        'lication idempotency_key=application@1:{hex(server_id)}:{hex(owner_operation_id)} exactly under CV-3'
        '66. For subagent.context_shrunk, server_id is the actual Server identity durably frozen by its origi'
        'nal effective-context runtime shrinking adapter; owner_operation_id is that same original payload.op'
        'eration_id. Encode each complete exact UTF-8 byte string as lowercase hexadecimal without hashing, t'
        'rimming or normalization; absent original Server identity refuses publication. Never take Server ide'
        'ntity from the retrying Client, current focus or storage_instance_id; family_revision=1.0.0, replay_'
        'policy=dedupe_by_idempotency_key, redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecor'
        'd for the closed envelope, not a local field list. Envelope occurred_at_utc equals payload.occurred_'
        'at_utc byte-for-byte from the original accepted child-context shrink operation; retry time is forbid'
        'den. Storage alone assigns sequence_id, observed_at_utc and persisted_at_utc. Full producer semantic'
        ' digest uses EventRecord and CV-339, not only the identity tuple.\nExact envelope joins for subagent.'
        'context_shrunk: actor_ref is the non-empty non-secret actor reference retained by the original accep'
        'ted child-context shrink operation for payload.agent_id and the exact payload.child_run_id. correlat'
        'ion_id is the non-empty correlation_id frozen by that same original owner operation; payload.operati'
        'on_id equals its immutable operation_id. Never synthesize either required value as null. Scope/proje'
        'ct and the entire frozen payload must equal that original operation result. Envelope run_id equals p'
        'ayload.run_id and the original parent run; the original source must also join payload.agent_id, chil'
        'd_run_id and before/after revisions. Other nullable EventRecord lineage, account, causal and upstrea'
        'm-sequence joins copy the retained original operation facts, including required-present nulls only w'
        'hen that original has no such join; they are never populated from ambient focus. For subagent.contex'
        't_shrunk, measure the exact uncompressed canonical MessagePack logical body bytes under Case L-2. At'
        ' most 16 KiB stays inline with payload_ref=null. Above 16 KiB, SP-337 owns the pack bytes/index: pay'
        'load={} and payload_ref is UTF-8 compact JSON with lexicographically sorted keys {"blake3_id":<lower'
        'case BLAKE3 of those exact bytes>,"byte_size":<exact uncompressed byte count>,"media_type":"applicat'
        'ion/msgpack"}, no whitespace. This newly authored owner binding preserves EventRecord\'s existing str'
        'ing ref type and the same exact closed logical payload schema after authorized resolution. In extern'
        'al mode every payload field join and identity recipe in this unit refers to that resolved logical bo'
        'dy; the stored inline map stays empty. Freeze body, descriptor and representation before append; pac'
        'k bytes and index must be durable before receipt issuance. Reject oversized inline bodies, inline/ba'
        'se64 duplicates, missing or uncommitted pack/index, changed bytes/id/size/media type, unavailable pe'
        'rmission/deletion/hold/source, and substituted refs. Do not hash payload-store bytes with SHA-256; C'
        'V-339 semantic/full-value domains remain unchanged. Resolved logical payload joins the complete orig'
        'inal result; immutable replay returns the original stored representation and receipt. New-native mig'
        'ration fields are null. Freeze all these producer values before append and resolve the complete orig'
        'inal EventRecord through storage.first_append_receipt.resolve_full_value.v1 on receipt-dependent rec'
        'overy. Required non-null fields retain their schema-required types.\nOperating consumer reader.contex'
        't.shrunk@1.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index'
        '@1.0.0, explicitly adopting SP-278. It reads this exact event_type/revision/scope only after the com'
        'plete CURRENT-selected global frontier is verified. Its checkpoint is the existing checkpoints key e'
        'vent_record_index_checkpoint.v1:{storage_instance_id}, value Plans/event_record_index_checkpoint.sch'
        'ema.json#/$defs/checkpoint; no family-specific persisted cursor or projection is introduced. Generic'
        ' rows and frontier advance atomically by the existing SP-278 CAS; a failed CAS preserves the old pub'
        'lication and is retried from a fresh snapshot. Operating reads are passive with no durable progress,'
        ' so their own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in o'
        'ne real redb snapshot; any stored read token must instead be the nine-field DL-076 durable token wit'
        'h redb_snapshot_id removed, never a persisted snapshot identity. Rebuild uses original retained segl'
        'og through SP-278, preserving identity and no side effects. Unauthorized, deleted, unsupported, stal'
        'e or unresolved source reads return unavailable; they cannot produce empty-success evidence.\nProfile'
        ' rationale for subagent.context_shrunk: source and effective-context bodies remain behind authorized'
        ' refs; redaction_profile=secret_refs_only is an existing EventRecord value and does not grant source'
        " access.\nCustody remains with effective-context runtime shrinking adapter and Storage's original seg"
        'log/payload owners. Store only bounded metadata and opaque authorized source refs; no transcript, di'
        'ff body, secrets, provider response, private absolute path or credential content. Recheck current pe'
        'rmission, source deletion/tombstone and hold gates before each disclosure; a ref is not permission. '
        'Backup captures coherent original events, refs and first-receipt custody under BRS-031; derived inde'
        'x is rebuildable, never backup authority. Restore verifies original identities and current source av'
        'ailability; missing originals remain unavailable rather than reconstructed from an index.\nRetention '
        'policy: RP-RUNTIME-365D. Runtime context events are Runtime/run/child attempt evidence under Storage'
        ' Case L-3, 365 days, subject to existing holds and source anchors. For a PENDING marker no class is '
        'selected: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D (operational diagnos'
        'tic), or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual role'
        '. Existing generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints;'
        ' no new stored derived record is owned here.\nCompatibility: only this exact 1.0.0 schema is a curren'
        't writer candidate. Historical names/bytes remain unchanged; unknown future revisions halt the consu'
        'mer before advance, never normalize by guessed payload. Withdrawal first disables the exact producer'
        "'s admission, drains/fences outstanding intents and prohibits append under stale admission. Then rea"
        'der.context.shrunk@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing '
        'remains available for other families. Re-enable only after governed schema/admission validation and '
        'verified SP-278 rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution'
        ' is authorized.\nExact-family oracle matrix for subagent.context_shrunk: Plans/small_owner_event_fixt'
        'ures.json owns its full EventRecord, independent original owner operation/result, original eleven-fi'
        'eld receipt and four-field append result, full-value commitment, and positive/negative vectors; scri'
        'pts/pm-small-owner-events.py validates them without registry admission. Positive append vectors assu'
        'me fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DECISI'
        'ON refuse activation. Every required envelope field, profile (including redacted_refs_only), actor/c'
        'orrelation/time/payload/subject join and same-identity changed semantic value has a refusal vector. '
        'The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original inte'
        'nt/original result/current owner acceptance/body commit/current lease/restore controls before append'
        ', then cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A durable '
        'commit with lost acknowledgement or lagging custody rows returns the same original result/receipt; n'
        'o durable commit returns no receipt. The original owner acceptance freezes its admission epoch, actu'
        'al owner session and restore occurrence; seal compares all three to current owner/Storage controls. '
        'Re-enable never relabels an old intent: fresh acceptance uses a different logical operation_id. Reco'
        'very never reruns effective-context runtime shrinking adapter or reconstructs old owner admission. W'
        'ithdrawal vectors fence pending/prepared and stale-epoch intents, preserve previously issued immutab'
        'le replay without effects, refuse the withdrawn operating reader, keep unrelated global indexing, an'
        'd require governed new admission plus verified SP-278 rebuild/currentness before fresh work. Backup/'
        'source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the old c'
        'omplete publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, restore '
        'authority and action-spy execution of these authored cases remain NOT_RUN.\nStatic schema and semanti'
        'c oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py. Native app'
        'end durability, crash cuts, backup/restore and live permission/CAS tests are authored obligations, N'
        'OT_RUN. No writer, handler or native availability follows from this preparation.\nsubagent.context_sh'
        'runk append and current retry reject replay_policy=projector_replay_only as replay_only_not_appendab'
        'le before semantic receipt resolution. That policy remains compatibility-reader-only; immutable hist'
        'orical semantic/full-value reads retain their separate role and unchanged digest. Before terminal pu'
        'blication validate the delivered eleven-field first AppendReceipt against protected original committ'
        'ed full-value custody and its exact EventRecord/result; a foreign, missing or mutated receipt publis'
        'hes no success and never undoes or duplicates the already durable frame. Each identifier/path regex '
        'uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its exact-family fixture mat'
        'rix tests replay-only append/retry, every receipt-publication field, encoded project~ partitions, th'
        'e inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body boundaries.\n'
        'Checkpoint identity for subagent.context_shrunk: before atomic rebuild publication, validate the nin'
        'e-field durable token against the SP-278 read_token schema with redb_snapshot_id removed and full-ma'
        'tch identifier checks. Its storage_instance_id, source_selection.storage_instance_id and event_recor'
        'd_index_checkpoint.v1:{storage_instance_id} key must identify the Storage instance of this original '
        'event; its index_dataset_name must identify its generation_id. Match every durable field to the inde'
        'pendently captured CURRENT-selected live token after removing only redb_snapshot_id, and match the p'
        'ublication frontier_revision to that token. Missing, malformed, foreign, coherently substituted, tra'
        'iling-LF or stale tokens preserve the old rows and checkpoint without effects; never copy an uncheck'
        'ed proposed checkpoint. Passive reads validate the same Storage/key/generation joins before comparin'
        'g the exact selected live token. Each exact-family oracle includes these identity failures, persiste'
        'd-snapshot refusal and immutable-publication checks.\nHistorical operating reads and rebuild for suba'
        "gent.context_shrunk authenticate the retained EventRecord against Storage's protected original sourc"
        'e and full-value commitment at the selected CURRENT frontier, including Storage-assigned sequence_id'
        ', observed_at_utc and persisted_at_utc. A retained event valid when written remains readable after l'
        'ive owner request/session/admission retirement, including compatibility-reader-only projector_replay'
        '_only history; never rerun current-writer admission or require a transient old owner request. Curren'
        't reader withdrawal, permission, source presence/deletion/hold and supported-version fences still ap'
        'ply. Forged bytes, foreign family/Storage/source selection or missing protected originals refuse dis'
        'closure and preserve the old rebuild publication. Caller semantic retry continues to exclude Storage'
        '-assigned metadata; append/current retry still refuse replay_only_not_appendable. Check 11 isolation'
        ' is exercised by scripts/pm-small-owner-guard-audit.py: each refusal witness starts from a valid cas'
        'e, changes one semantic fact and keeps all Storage/source, generation/dataset and selected/durable o'
        'bservation copies coherent. Each enforcement rule is removed only in memory; its witnesses must beco'
        'me accepted, unrelated witnesses must still reject, and the complete checker must fail. Identifier g'
        'rammar failures are separate from valid-grammar identity mismatches; no production guard is weakened'
        '.\n\nCurrent registration (2026-11-19): Plans/Decision_Log.md#DL-551 registers only subagent.context_s'
        'hrunk; consult the exact live row and selected version in Plans/event_family_registry.json. The prep'
        'aration-time pending marker above does not fence an already registered family whose retention is ass'
        'igned. Absence, an unsupported selected version, missing required producer adoption, authorization o'
        'r original custody still refuses append/publication. Native execution remains NOT_RUN; membership gr'
        'ants no owner adoption, effect, checkpoint permission or governance seal.'),
}
R10H_SIX = {
    'CV-623': {
        "doc": 'Plans/Contracts_V0.md',
        "title": 'Event Authority subagent.context_rehydrated closed payload',
        "head": 'subagent.context_rehydrated closed payload', "family": 'rehydrated',
        "sha256": 'b204605e3a4439ae1a9d9a757453ecb31cdd0070ed5978e35d0ccbc75968f737'},
    'CV-624': {
        "doc": 'Plans/Contracts_V0.md',
        "title": 'Event Authority subagent.context_shrunk closed payload',
        "head": 'subagent.context_shrunk closed payload', "family": 'shrunk',
        "sha256": '0c979c56b4bc505bf5b7c3438f28a6671314f475a46220813009ac6f445e15a9'},
    'PP-151': {
        "doc": 'Plans/Prompt_Pipeline.md',
        "title": 'Event Authority subagent.context_rehydrated 1.0.0 — newly authored owner contract under DL-045.',
        "head": None, "family": 'rehydrated',
        "sha256": '22abfa168e13c2de2fda0677db44bb4baa234e016e311fada77ef884755e0b19'},
    'PP-152': {
        "doc": 'Plans/Prompt_Pipeline.md',
        "title": 'Event Authority subagent.context_shrunk 1.0.0 — newly authored owner contract under DL-045.',
        "head": None, "family": 'shrunk',
        "sha256": 'e4ce9e28345f23474f0081f74ab25392a0d7b6c2fe3f421fa37f196a9edfdc32'},
    'SP-603': {
        "doc": 'Plans/storage-plan.md',
        "title": 'Event Authority subagent.context_rehydrated persistence and passive reader',
        "head": 'subagent.context_rehydrated persistence and passive reader', "family": 'rehydrated',
        "sha256": 'b0a924560d653d43a8a7b6bbf1a23ce48259dd4ebece199b64f35450557cba93'},
    'SP-604': {
        "doc": 'Plans/storage-plan.md',
        "title": 'Event Authority subagent.context_shrunk persistence and passive reader',
        "head": 'subagent.context_shrunk persistence and passive reader', "family": 'shrunk',
        "sha256": '5580ec2740825a1c8e563ed3aaf6302ecacd1ff8d03d1422ef94b6f0f83058bc'},
}
R10H_SIX_CRITERIA = [
    'Exact family semantics, schema, identity, replay and withdrawal checks pass; no admission or native proof follows.'
]
R10H_SIX_EXTRA = {
    'unit_type': 'event_contract',
    'node_compile_hint': {'create_nodeseeds': False, 'create_worknodes': False, 'mode': 'contract_only'},
    'negative_constraints': [
        'No Event Authority admission, native readiness, retention choice or new user-visible behavior.'],
    'validation_surfaces': ['python3 scripts/pm-small-owner-events.py'],
    'risk_class': 'event_authority_binding_drift',
    'context_scope': 'event_authority_DM_20261104',
    'reasoning_tier': 'high',
}


R10H_REGISTERED = re.compile(
    r"^(Current registration \(2026-11-19\): Plans/Decision_Log\.md#DL-55[01] registers only subagent\.context_\w+);",
    re.M)
R10H_ADOPTED = r"\1, and producer adoption is recorded under Plans/Decision_Log.md#DL-560;"
R10H_VARIANTS = {
    "pending": r"\1, and producer adoption remains pending;",
    "contradictory": r"\1, and producer adoption is recorded under Plans/Decision_Log.md#DL-560, while producer adoption "
                     r"remains pending for the native writer;"}
R10H_REF_CLAIMED = "Nu store"
R10H_REF_OTHER = "keeps each record"
R10H_TICKET_UNIT = "CV-623"


def r10h_six_texts() -> dict[str, str]:
    return {unit_id: R10H_PP_TEXT[unit_id] if row["head"] is None else f"{row['head']}\n{R10H_SIX_BODY[row['family']]}"
            for unit_id, row in R10H_SIX.items()}


def r10h_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    kit = found["r10c_kit"]
    reaching, rendered, nu_node, nu_check = (kit[name] for name in ("reaching", "rendered", "nu_node", "nu_check"))
    base, shown = kit["base"], kit["shown"] / "compile-receipt.json"
    claimant = json.loads(kit["claimant"].read_text(encoding="utf-8"))
    claimant_file = str(kit["claimant"])
    folder = root / "r10h"
    landing = json.dumps({"WN-P-003": "a" * 40})

    def attempt(name: str, action: Any) -> None:
        try:
            action()
        except (AttributeError, TypeError, KeyError, ValueError, IndexError, StopIteration, OSError,
                subprocess.CalledProcessError) as error:
            found["round10h_error"] = f"{found.get('round10h_error', '')} {name}: {type(error).__name__} {error};"

    def check(name: str, worknodes: list[dict[str, Any]], **options: Any) -> None:
        checks[name] = zeta_check(module, index, root, name, worknodes, **options)

    def run(argv: list[str]) -> tuple[Any, list[str]]:
        return cli_runs(module, [["--root", str(root), *argv]])[0]

    def ruled(key: str, checked: bool = True, **more: Any) -> dict[str, Any]:
        return {"rule": key, "check_ids": ["OWN_CHECK"] if checked else [], **more}

    def consumer(*rules: dict[str, Any], **more: Any) -> dict[str, Any]:
        return rendered(reaching(fresh("WN-P-002"), ["AL-001"], {"contract_unit_id": "BE-001", "via": ["AL-001"],
                                                                 "side": "outside", "rules": list(rules), **more}))

    def pinned(document: dict[str, Any]) -> dict[str, Any]:
        return rendered(r10e_renamed(document, "WN-P-002", "WN-L-002", "L"))

    def newest(out: Path, kind: str) -> Any:
        return r10e_json((r10e_receipts(out, kind) or [None])[-1])

    def bound(path: Path, out: Path, *more: str, worknodes: tuple[str, ...] = (claimant_file,),
              base_root: Path | None = None) -> tuple[Any, list[str]]:
        return run(["bind", str(path), "--out", str(out), "--base-root", str(base_root or base), "--workgraph", str(shown),
                    *(["--worknodes", *worknodes] if worknodes else []), *more])

    def text_of(path: Path) -> str | None:
        return path.read_text(encoding="utf-8") if path.exists() else None

    def brief(path: Path, out: Path, *more: str) -> dict[str, Any]:
        result = run(["brief", str(path), "--out", str(out), *more])
        return {"run": result, "text": text_of(out), "receipt": r10e_json(out.with_name(f"{out.stem}.receipt.json"))}

    def credit_part() -> None:
        place = folder / "credit"
        both = copy.deepcopy(claimant)
        both["reaches"][0]["rules"].append({"rule": "failure:beta_mismatch", "check_ids": ["zeta_check"]})
        both_file = str(saved(place / "claimant", [both])[0])
        shadow = {"rule": "failure:beta_mismatch", "check_ids": ["OWN_CHECK"], "disposition": "shadowed",
                  "evidence": R10F_EVIDENCE}
        made = {"gap": consumer(ruled(R10E_KEY, disposition="named_gap", evidence=R10F_EVIDENCE)),
                "human": consumer(ruled(R10E_KEY, disposition="human_only", evidence=R10F_EVIDENCE)),
                "mixed": consumer(ruled(R10E_KEY), shadow)}
        empty = copy.deepcopy(made["gap"])
        empty["acceptance_items"][0]["check"]["broken_copy"] = ""
        check("r10h_credit_gap_copy", [copy.deepcopy(made["gap"])])
        check("r10h_credit_gap_empty", [empty])
        runs: dict[str, Any] = {"check_id": made["gap"]["acceptance_items"][0]["check"]["check_id"]}
        for name, document in made.items():
            path = saved(place / name, [document])[0]
            out = place / f"{name}-bind"
            runs[name] = {"bind": bound(path, out, worknodes=(both_file,)), "receipt": newest(out, "gate"),
                          "brief": brief(path, place / f"briefs/{name}.md")}
        found["r10h_credit"] = runs

    attempt("credit", credit_part)

    def adoption_part() -> None:
        place = folder / "adoption"
        texts = r10h_six_texts()
        adopted = {unit_id: R10H_REGISTERED.sub(R10H_ADOPTED, text, count=1) for unit_id, text in texts.items()}
        results: dict[str, Any] = {"digests": {unit_id: hashlib.sha256(text.encode("utf-8")).hexdigest()
                                               for unit_id, text in texts.items()},
                                   "rewritten": sorted(unit_id for unit_id in texts if adopted[unit_id] != texts[unit_id])}

        def stage(name: str, table: dict[str, str]) -> Path:
            plans = place / f"stage-{name}"
            binding_root(plans)
            for doc in dict.fromkeys(row["doc"] for row in R10H_SIX.values()):
                plan_root(plans, doc, {unit_id: (row["title"], table[unit_id], R10H_SIX_CRITERIA, R10H_SIX_EXTRA)
                                       for unit_id, row in R10H_SIX.items() if row["doc"] == doc})
            return plans

        def roles(plans: Path) -> dict[str, tuple[bool, str]]:
            read = module.PlanIndex(plans, None)
            return {unit_id: (read.adoption_gated(unit_id), read.build_role(unit_id)) for unit_id in R10H_SIX}

        repo = place / "plans"
        shutil.copytree(stage("pinned", texts), repo)
        results["pinned_head"] = r10e_commit(repo, "the six units as the pinned plans hold them")
        if not results["pinned_head"]:
            return
        graph_file = place / "graph/compile-receipt.json"
        graph_file.parent.mkdir(parents=True)
        shutil.copy(root / "a/compile-receipt.json", graph_file)

        def ticket(name: str, prior: str, handed: bool = False) -> Path:
            document = fresh("WN-P-004")
            history = [{"state": prior, "at": "2026-12-06T10:00:00Z", "generation": 0}]
            if handed:
                history.append({"state": "intake_pending", "at": "2026-12-06T10:02:00Z", "generation": 0})
            history.append({"state": "blocked", "at": "2026-12-06T10:05:00Z", "generation": 0})
            document.update(status="blocked", state_history=history)
            document["request"]["blocker_refs"] = [f"producer_adoption:{R10H_TICKET_UNIT}"]
            document["findings"].append({"finding_id": f"F-{R10H_TICKET_UNIT}-adoption-gate", "kind": "unsettled_detail",
                                         "plan_unit_id": R10H_TICKET_UNIT, "disposition": "open_gap",
                                         "severity": "medium",
                                         "text": f"{R10H_TICKET_UNIT}'s native work waits on producer adoption."})
            return saved(place / name, [rendered(document)])[0]

        def adopt(path: Path, receipt: str, *more: str) -> dict[str, Any]:
            before = path.read_bytes()
            code, lines = cli_runs(module, [["--root", str(repo), "unblock", str(path), "--adoption", R10H_TICKET_UNIT,
                                             "--workgraph", str(graph_file), "--receipt", str(place / receipt),
                                             *more]])[0]
            return {"code": code, "lines": lines, "changed": path.read_bytes() != before, "after": r10e_json(path)}

        results["before"] = roles(repo)
        results["pinned"] = adopt(ticket("pinned", "checked"), "pinned.json")
        shutil.copytree(stage("successor", adopted), repo, dirs_exist_ok=True)
        results["successor_head"] = r10e_commit(repo, "producer adoption recorded for the six units")
        results["after"] = roles(repo)
        accepted = ticket("accepted", "accepted")
        custom = place / "custom/bind"
        results["bind"] = run(["bind", str(accepted), "--out", str(custom), "--base-root", str(base)])
        gate_file = place / "gate.jsonl"
        gate_file.write_text(json.dumps({"run": "gate", "set": "P"}) + "\n" + json.dumps({
            "worknode_id": "WN-P-004", "verdict": "pass", "content_sha256": module.content_sha256(r10e_json(accepted))})
            + "\n", encoding="utf-8")
        results["accepted"] = adopt(accepted, "accepted.json", "--gate", str(gate_file), "--bind", str(custom))
        results["handed"] = adopt(ticket("handed", "checked", handed=True), "handed.json", "--handed-off",
                                  "--from-generation", "WN-P-004=0")
        results["checked"] = adopt(ticket("checked", "checked"), "checked.json")
        read = module.PlanIndex(repo, None)
        variants = {}
        for name, replacement in R10H_VARIANTS.items():
            read.units[R10H_TICKET_UNIT]["canonical_text"] = R10H_REGISTERED.sub(replacement, texts[R10H_TICKET_UNIT],
                                                                                 count=1)
            variants[name] = (read.adoption_gated(R10H_TICKET_UNIT), read.build_role(R10H_TICKET_UNIT))
        results["variants"] = variants
        found["r10h_adoption"] = results

    attempt("adoption", adoption_part)

    def callable_part() -> None:
        claim = {"rule": "criterion:NU-005-A001", "surface_ref": R10H_REF_CLAIMED, "check_ids": ["OWN_CHECK"]}
        every = {key: value for key, value in claim.items() if key != "surface_ref"}

        def holder(rule: dict[str, Any]) -> dict[str, Any]:
            return nu_node("WN-N-003", {"contract_unit_id": "NU-005", "via": ["NU-005"], "side": "held", "rules": [rule]})

        def outside(ref: str) -> dict[str, Any]:
            return nu_node("WN-N-002", {"contract_unit_id": "NU-005", "via": ["NU-004"], "side": "outside", "rules": [
                {"rule": "criterion:NU-005-A001", "surface_ref": ref, "check_ids": ["OWN_CHECK"]}]})

        checks["r10h_callable_other"] = nu_check("r10h_callable_other", [outside(R10H_REF_OTHER), holder(claim)])
        checks["r10h_callable_same"] = nu_check("r10h_callable_same", [outside(R10H_REF_CLAIMED), holder(claim)])
        checks["r10h_callable_every"] = nu_check("r10h_callable_every", [outside(R10H_REF_OTHER), holder(every)])

    attempt("callable", callable_part)

    def pending_part() -> None:
        place = folder / "pending"
        journeyed = json.loads(kit["journeyed"].read_text(encoding="utf-8"))
        path = saved(place / "set", [journeyed])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(path, out), "first": bound(path, out, "--landed", "{}")}
        first = r10e_receipts(out, "dispatch")[-1]
        runs["second"] = bound(path, out, "--landed", landing, "--since", str(first))
        second = r10e_receipts(out, "dispatch")[-1]
        briefs = place / "briefs"
        runs["a1"] = brief(path, briefs / "a1.md", "--checks-attempt", str(first), "--bind-receipt", str(second),
                           "--base-root", str(base))
        runs["again"] = brief(path, briefs / "again.md", "--checks-attempt", str(first), "--bind-receipt", str(second),
                              "--base-root", str(base), "--landed-attempt", str(briefs / "a1.receipt.json"))
        later = dict(copy.deepcopy(journeyed), generation=1, status="accepted",
                     prerequisites=[{"worknode_id": "WN-P-001", "state": "landed", "provides": []}])
        later_path = saved(place / "later", [later])[0]
        runs["link"] = run(["link", str(later_path), "--before", str(path), "--kind", "refresh", "--bind", str(out)])
        runs["third"] = bound(later_path, out, "--landed", json.dumps({"WN-P-003": "a" * 40, "WN-P-005": "b" * 40}),
                              "--since", str(second))
        third = r10e_receipts(out, "dispatch")[-1]
        runs["a2"] = brief(later_path, briefs / "a2.md", "--checks-attempt", str(first), "--bind-receipt", str(third),
                           "--base-root", str(base), "--landed-attempt", str(briefs / "a1.receipt.json"))
        runs["a3"] = brief(later_path, briefs / "a3.md", "--checks-attempt", str(first), "--bind-receipt", str(third),
                           "--base-root", str(base), "--landed-attempt", str(briefs / "a1.receipt.json"),
                           "--landed-attempt", str(briefs / "a2.receipt.json"))
        runs.update(receipts={"second": r10e_json(second), "third": r10e_json(third)}, third_name=third.name,
                    item_check=journeyed["acceptance_items"][0]["check"]["check_id"],
                    a1_path=str(briefs / "a1.receipt.json"),
                    contents=(module.content_sha256(journeyed), module.content_sha256(later)))
        found["r10h_pending"] = runs

    attempt("pending", pending_part)

    def lineage_part() -> None:
        place = folder / "lineage"
        out = place / "bind"
        first = rendered(fresh("WN-P-002"))
        first.update(status="checked", prerequisites=[{"worknode_id": "WN-P-001", "state": "landed",
                                                        "provides": ["zeta::store::RecordId"]}])
        reopened = dict(copy.deepcopy(first), generation=1,
                        prerequisites=[{"worknode_id": "WN-P-001", "state": "landed", "provides": []}])
        back = dict(copy.deepcopy(first), generation=2, status="accepted")
        files = {name: saved(place / name, [document])[0]
                 for name, document in (("first", first), ("reopened", reopened), ("back", back))}
        steps: dict[str, Any] = {"first": run(["bind", str(files["first"]), "--out", str(out), "--base-root", str(base)]),
                                 "reopened": run(["bind", str(files["reopened"]), "--out", str(out), "--base-root",
                                                  str(base)])}
        steps["link"] = run(["link", str(files["back"]), "--before", str(files["reopened"]), "--kind", "refresh",
                             "--bind", str(out)])
        steps["dispatch"] = run(["bind", str(files["back"]), "--out", str(out), "--base-root", str(base), "--landed",
                                 json.dumps({"WN-P-001": "f" * 40})])
        dispatch_receipt: dict[str, Any] = {}
        checks["r10h_lineage_dispatch"] = zeta_check(module, index, root, "r10h_lineage_dispatch",
                                                     [copy.deepcopy(back)], keep_binding=True, keep_criteria=True,
                                                     bind_folder=out, base_root=base, for_dispatch=True,
                                                     receipt=dispatch_receipt)
        shas = {name: module.content_sha256(document) for name, document in (("first", first), ("reopened", reopened))}
        steps.update(dispatch_receipt=dispatch_receipt, shas=shas, tree=sorted(r8_tree(out)),
                     links=sorted(path.name for path in (place / "links/WN-P-002").glob("*.json")))
        reader = json.loads(kit["reader"].read_text(encoding="utf-8"))
        reader_file = saved(place / "reader", [reader])[0]
        reader_out = place / "reader-bind"
        steps["reader_gate"] = bound(reader_file, reader_out)
        steps["reader_dispatch"] = bound(reader_file, reader_out, "--landed", landing)
        mislabeled = place / "mislabeled/WN-P-002"
        mislabeled.mkdir(parents=True)
        shutil.copy(r10e_receipts(reader_out, "dispatch")[-1], mislabeled / r10e_receipts(reader_out, "gate")[-1].name)
        past_file = saved(place / "past", [dict(copy.deepcopy(reader), status="accepted")])[0]
        steps["past"] = bound(past_file, place / "mislabeled")
        steps["past_tree"] = sorted(r8_tree(place / "mislabeled"))
        found["r10h_lineage"] = steps

    attempt("lineage", lineage_part)

    def pin_part() -> None:
        place = folder / "pin"
        user = fresh("WN-P-002")
        user["uses"] = [{"name": "Config", "from": "zeta::store", "why": "reads the store's settings"}]
        user["prerequisites"] = [{"worknode_id": "WN-P-001", "state": "planned", "provides": ["zeta::store::Config"]}]
        user = pinned(user)
        store = fresh("WN-P-001")
        store["interface"] = ["pub struct Config;"]
        store_file = str(saved(place / "store", [store])[0])
        path = saved(place / "set", [user])[0]
        runs: dict[str, Any] = {"pin": found.get("r10c_commit")}
        for name, commit in (("off", "f" * 40), ("on", found.get("r10c_commit"))):
            out = place / f"{name}-bind"
            runs[f"{name}_gate"] = bound(path, out, worknodes=(store_file,))
            runs[name] = bound(path, out, "--landed", json.dumps({"WN-P-001": commit}), worknodes=(store_file,))
            dispatched = r10e_receipts(out, "dispatch")[-1]
            runs[f"{name}_receipt"] = r10e_json(dispatched)
            runs[f"{name}_brief"] = brief(path, place / f"briefs/{name}.md", "--bind-receipt", str(dispatched),
                                          "--base-root", str(base))
            check(f"r10h_pin_{name}", [r10e_json(path)], keep_binding=True, keep_criteria=True, bind_folder=out,
                  base_root=base, for_dispatch=True)
        thrown = pinned(consumer(ruled(R10E_KEY)))
        thrown_path = saved(place / "outside", [thrown])[0]
        out = place / "outside-bind"
        runs["outside_gate"] = bound(thrown_path, out)
        runs["outside"] = bound(thrown_path, out, "--landed", landing)
        dispatched = r10e_receipts(out, "dispatch")[-1]
        runs["outside_receipt"] = r10e_json(dispatched)
        runs["outside_brief"] = brief(thrown_path, place / "briefs/outside.md", "--bind-receipt", str(dispatched),
                                      "--base-root", str(base))
        runs["check_id"] = thrown["acceptance_items"][0]["check"]["check_id"]
        found["r10h_pin"] = runs

    attempt("pin", pin_part)

    def route_part() -> None:
        place = folder / "route"
        moduled = consumer(ruled(R10E_KEY), base_module="zeta::store")
        path = saved(place / "set", [moduled])[0]
        runs: dict[str, Any] = {"check_id": moduled["acceptance_items"][0]["check"]["check_id"]}
        runs["gate"] = bound(path, place / "gate-bind")
        runs["gate_receipt"] = newest(place / "gate-bind", "gate")
        moved_base, _ = r8_git_base(root, "r10h_moved", R10_USES_BASE)
        (moved_base / "crates/zeta/src/store.rs").unlink()
        (moved_base / "crates/zeta/src/records.rs").write_text(R10_USES_BASE["crates/zeta/src/store.rs"], encoding="utf-8")
        (moved_base / "crates/zeta/src/lib.rs").write_text("pub mod records;\n", encoding="utf-8")
        runs["moved_head"] = r10e_commit(moved_base, "the store module moved to records")
        runs["moved_gate"] = bound(path, place / "moved-bind", worknodes=())
        runs["moved"] = bound(path, place / "moved-bind", "--landed", landing, worknodes=(), base_root=moved_base)
        runs["moved_tree"] = sorted(r8_tree(place / "moved-bind"))
        gone_base, _ = r8_git_base(root, "r10h_gone", R10F_GONE_BASE)
        runs["gone_gate"] = bound(path, place / "gone-bind", worknodes=())
        runs["gone"] = bound(path, place / "gone-bind", "--landed", landing, worknodes=(), base_root=gone_base)
        runs["gone_receipt"] = newest(place / "gone-bind", "dispatch")
        thrown_path = saved(place / "pinned", [pinned(consumer(ruled(R10E_KEY), base_module="zeta::store"))])[0]
        runs["pinned_gate"] = bound(thrown_path, place / "pinned-bind", worknodes=())
        runs["pinned"] = bound(thrown_path, place / "pinned-bind", "--landed", landing, worknodes=(), base_root=gone_base)
        runs["pinned_receipt"] = newest(place / "pinned-bind", "dispatch")
        found["r10h_route"] = runs

    attempt("route", route_part)

    def omitted_part() -> None:
        place = folder / "omitted"
        gone, gone_head = r8_git_base(root, "r10i_gone", R10F_GONE_BASE)
        back = root / "r10i_back"
        shutil.copytree(gone, back)
        (back / "crates/zeta/src/store.rs").write_text(R10_USES_BASE["crates/zeta/src/store.rs"], encoding="utf-8")
        (back / "crates/zeta/src/lib.rs").write_text("pub mod reader;\npub mod store;\n", encoding="utf-8")
        runs: dict[str, Any] = {"gone_head": gone_head,
                                "back_head": r10e_commit(back, "the store module restored at the same path")}
        found["r10i_omitted"] = runs
        if not (gone_head and runs["back_head"]):
            return
        on_pin = json.dumps({"WN-P-003": gone_head})

        def at(out: Path, head: str) -> Path:
            return next(path for path in r10e_receipts(out, "dispatch") if f".{head}." in path.name)

        for name, document in (("p", consumer(ruled(R10E_KEY), base_module="zeta::store")),
                               ("l", pinned(consumer(ruled(R10E_KEY), base_module="zeta::store")))):
            path = saved(place / name, [document])[0]
            out = place / f"{name}-bind"
            steps: dict[str, Any] = {"check_id": document["acceptance_items"][0]["check"]["check_id"],
                                     "gate": bound(path, out, worknodes=())}
            steps["gone"] = bound(path, out, "--landed", on_pin, worknodes=(), base_root=gone)
            first = at(out, gone_head)
            steps["gone_receipt"] = r10e_json(first)
            steps["still"] = bound(path, out, "--landed", on_pin, worknodes=(), base_root=gone)
            steps["still_receipt"] = r10e_json(at(out, gone_head))
            steps["back"] = bound(path, out, "--landed", on_pin, worknodes=(), base_root=back)
            current = at(out, runs["back_head"])
            steps["back_receipt"] = r10e_json(current)
            steps["dispatch_names"] = [receipt.name for receipt in r10e_receipts(out, "dispatch")]
            runs[name] = steps
            briefs = place / f"{name}-briefs"
            for step, more in (("a1", ()), ("again", ("--landed-attempt", str(briefs / "a1.receipt.json")))):
                try:
                    steps[step] = brief(path, briefs / f"{step}.md", "--checks-attempt", str(first), "--bind-receipt",
                                        str(current), "--base-root", str(back), *more)
                except OSError as error:
                    steps[step] = {"run": (None, [f"brief crashed: {type(error).__name__} {error}"]), "text": None,
                                   "receipt": None}

    attempt("omitted", omitted_part)

    def screens_part() -> None:
        design = found["r8_manifest_kit"]
        place = folder / "screens"
        shutil.copytree(root / "r8_catalogue_full", place / "catalogue")
        listing = place / "catalogue/catalogue.json"
        document = json.loads(listing.read_text(encoding="utf-8"))
        document["screens"] += [{"screen_id": "scr-zeta-status-busy", "kind": "state", "parent": "scr-zeta-status",
                                 "shots": []},
                                {"screen_id": "scr-zeta-other", "kind": "screen", "shots": []}]
        listing.write_text(json.dumps(document), encoding="utf-8")
        catalogue = module.ScreenCatalogue(listing)

        def visual(surface: str) -> dict[str, Any]:
            worknode = design["manifested"]("full")
            worknode["acceptance_items"][0]["check"].update(level="visual", surface=surface)
            return worknode

        def creative(keep: bool) -> dict[str, Any]:
            worknode = design["manifested"]("full", False, R7_VERSION)
            worknode.update(creative="creative", creative_reason="it adds a batch view beside the copied status screen, "
                                                                 "which the catalogue's shots do not show")
            if not keep:
                worknode.pop("design_source", None)
            return worknode

        check("r10h_screens_state", [visual("the busy state scr-zeta-status-busy of the status panel")],
              catalogue=catalogue)
        check("r10h_screens_two", [visual("the other panel scr-zeta-other")], catalogue=catalogue)
        check("r10h_screens_creative_bare", [creative(False)], catalogue=catalogue, **design["dispatch"])
        check("r10h_screens_creative_kept", [creative(True)], catalogue=catalogue, **design["dispatch"])

    attempt("screens", screens_part)

    def duplicate_part() -> None:
        twice = fresh("WN-P-002")
        item = twice["acceptance_items"][0]
        twice["journeys"] = [{"journey_id": "J-r10h", "worknode_ids": ["WN-P-005"], "action": item["action"],
                              "result": item["result"], "second_look": item["second_look"],
                              "check": copy.deepcopy(item["check"])}]
        once = copy.deepcopy(twice)
        once["journeys"][0]["check"]["check_id"] = "zeta_r10h_journey_check"
        found["r10h_duplicate_id"] = item["check"]["check_id"]
        check("r10h_duplicate_twice", [twice])
        check("r10h_duplicate_once", [once])

    attempt("duplicate", duplicate_part)

    def shadowed_part() -> None:
        place = folder / "shadowed"
        shadowed = consumer(ruled(R10E_KEY, False, disposition="shadowed", evidence=R10F_EVIDENCE))
        check("r10h_shadowed_bare", [copy.deepcopy(shadowed)])
        check("r10h_named_gap_bare", [consumer(ruled(R10E_KEY, False, disposition="named_gap", evidence=R10F_EVIDENCE))])
        path = saved(place / "set", [shadowed])[0]
        found["r10h_shadowed"] = {"bind": bound(path, place / "bind"), "receipt": newest(place / "bind", "gate")}

    attempt("shadowed", shadowed_part)

    def receipts_part() -> None:
        place = folder / "receipts"
        reader = json.loads(kit["reader"].read_text(encoding="utf-8"))
        reader_file = saved(place / "set", [reader])[0]
        out = place / "bind"
        runs: dict[str, Any] = {"gate": bound(reader_file, out), "dispatch": bound(reader_file, out, "--landed", landing)}
        dispatch_path = r10e_receipts(out, "dispatch")[-1]
        gate_path = r10e_receipts(out, "gate")[-1]
        plain = place / "plain/binding.json"
        plain.parent.mkdir(parents=True)
        shutil.copy(dispatch_path, plain)
        other_base, _ = r8_git_base(root, "r10h_other", dict(R10_USES_BASE, **{"crates/zeta/src/extra.rs":
                                                                              "pub struct Extra;\n"}))
        briefs = place / "briefs"
        runs["named"] = brief(reader_file, briefs / "named.md", "--bind-receipt", str(dispatch_path), "--base-root",
                              str(base))
        runs["plain"] = brief(reader_file, briefs / "plain.md", "--bind-receipt", str(plain), "--base-root", str(base))
        runs["bare"] = brief(reader_file, briefs / "bare.md", "--bind-receipt", str(dispatch_path))
        runs["other"] = brief(reader_file, briefs / "other.md", "--bind-receipt", str(dispatch_path), "--base-root",
                              str(other_base))
        runs["since_gate"] = bound(reader_file, out, "--landed", landing, "--since", str(gate_path))
        runs["since_dispatch"] = bound(reader_file, out, "--landed", landing, "--since", str(dispatch_path))
        runs.update(gate_path=str(gate_path), plain_path=str(plain))
        found["r10h_receipts"] = runs

    attempt("receipts", receipts_part)

    def trace_part() -> None:
        owner = fresh("WN-P-005")
        moved = owner["acceptance_items"].pop()
        ids = list(moved["source_acceptance_unit_ids"])
        owner["unit_parts"][0].setdefault("leftovers", []).append({
            "acceptance_unit_ids": ids, "worknode_id": "WN-P-006",
            "wake": [{"kind": "dependency_landed", "ref": "WN-P-006"}]})

        def carrier(carried: bool) -> dict[str, Any]:
            document = fresh("WN-P-006")
            journey = {"journey_id": "J-r10h-carry", "worknode_ids": ["WN-P-005"], "action": moved["action"],
                       "result": moved["result"], "second_look": moved["second_look"],
                       "check": dict(copy.deepcopy(moved["check"]), check_id="zeta_r10h_carried_journey")}
            if carried:
                journey["source_acceptance_unit_ids"] = ids
            document["journeys"] = [journey]
            return document

        found["r10h_trace_ids"] = ids
        check("r10h_trace_journey", [copy.deepcopy(owner), carrier(True)])
        check("r10h_trace_none", [copy.deepcopy(owner), carrier(False)])

    attempt("trace", trace_part)

    def wiring_part() -> None:
        wiring = folder / "wiring"
        shutil.copytree(root / "Plans", wiring / "Plans")
        shutil.copy(root / "worknode.schema.json", wiring / "worknode.schema.json")
        (wiring / ZETA_BINDINGS).write_text(json.dumps({"commands": [], "local_actions": ZETA_LOCAL_ACTIONS}),
                                            encoding="utf-8")
        earlier = r10e_commit(wiring, "the bindings file with its local_actions list")
        (wiring / ZETA_BINDINGS).write_text(json.dumps({"commands": []}), encoding="utf-8")
        later = r10e_commit(wiring, "the local_actions list gone from the surviving bindings file")
        found["r10h_wiring_heads"] = (earlier, later)
        if not (earlier and later):
            return
        wiring_index = module.PlanIndex(wiring, None)
        local = dict(R7_WIRING_GOOD[0])
        for name, row, plans, read in (
                ("listless_prior", dict(local, prior_plan_head=earlier), wiring, wiring_index),
                ("listless_wrong", dict(local, handler_location="wrong::handler", prior_plan_head=earlier), wiring,
                 wiring_index),
                ("live", dict(local), root, index),
                ("live_wrong", dict(local, handler_location="crates/zeta/src/sweep.rs"), root, index)):
            worknode = fresh("WN-P-003")
            worknode["wiring"] = [row]
            checks[f"r10h_wiring_{name}"] = zeta_check(module, read, plans, f"r10h_wiring_{name}", [worknode])

    attempt("wiring", wiring_part)
    found["r10h_help"] = {name: cli_runs(module, [[name, "--help"]])[0] for name in ("brief", "bind")}


def r10h_rule_rows(receipt: Any) -> list[dict[str, Any]]:
    return [row for row in (receipt or {}).get("surfaces") or [] if row.get("surface") == "reached_rule"]


def r10h_omitted(receipt: Any, check_id: str) -> list[Any]:
    return sorted({str(missing.get("reason")) for row in (receipt or {}).get("omitted_checks") or []
                   if row.get("check_id") == check_id for missing in row.get("missing") or []})


def r10h_credit_pass(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_credit"]
    check_id = entry["check_id"]
    problems = []
    for name in ("gap", "human"):
        rows = r10h_rule_rows(entry[name]["receipt"])
        if entry[name]["bind"][0] != 0 or [(row.get("credit"), row.get("no_single_rule_credit")) for row in rows] != [
                ("no single-rule credit", [check_id])]:
            problems.append(f"the {name} bind gives {entry[name]['bind']!r} with rows "
                            f"{[(row.get('rule'), row.get('credit'), row.get('no_single_rule_credit')) for row in rows]!r}")
    rows = r10h_rule_rows(entry["mixed"]["receipt"])
    if entry["mixed"]["bind"][0] != 0 or len(rows) != 2 or any(
            "credit" in row or "no_single_rule_credit" in row for row in rows):
        problems.append(f"a check under one tests rule and one shadowed rule gives {entry['mixed']['bind']!r} with rows "
                        f"{[(row.get('rule'), row.get('credit'), row.get('no_single_rule_credit')) for row in rows]!r}")
    patch = f"- `.pmb/broken/{check_id}.patch`: the broken copy of `{check_id}` ("
    wanted = {"gap": [patch, "); the check must fail on it.", f"`{check_id}` carries no single-rule credit (only named_gap "
                      "rules list it): its broken copy breaks the outcome the check detects and is never a rule deletion",
                      "the copy refuses that valid payload"],
              "human": [patch, f"`{check_id}` carries no single-rule credit (only human_only rules list it)",
                        "the copy breaks the permitted boundary or lifecycle step the check observes"],
              "mixed": [patch, "); the check must fail on it."]}
    for name, lines in wanted.items():
        text = entry[name]["brief"]["text"] or ""
        if entry[name]["brief"]["run"][0] != 0:
            problems.append(f"the {name} build brief gives {entry[name]['brief']['run']!r}")
        problems += [f"the {name} build brief lacks {line!r}" for line in lines if line not in text]
    if "carries no single-rule credit" in (entry["mixed"]["brief"]["text"] or ""):
        problems.append("the mixed build brief marks a check a tests rule credits")
    return problems


def r10h_adoption(found: dict[str, Any]) -> list[str]:
    if "r10h_adoption" not in found:
        return ["git is missing, so the adoption fixtures have no plans head"]
    entry = found["r10h_adoption"]
    problems = []
    real = {unit_id: row["sha256"] for unit_id, row in R10H_SIX.items()}
    if entry["digests"] != real or entry["rewritten"] != sorted(R10H_SIX):
        problems.append(f"the six texts hash {entry['digests']!r}, not the pinned index's {real!r}, or the successor "
                        f"rewrote only {entry['rewritten']!r}")
    if entry["before"] != {unit_id: (True, "check") for unit_id in R10H_SIX}:
        problems.append(f"at the pinned plans the six units read {entry['before']!r}")
    if entry["after"] != {unit_id: (False, "build") for unit_id in R10H_SIX}:
        problems.append(f"at the successor recording producer adoption the six units read {entry['after']!r}")
    status = (entry["accepted"]["after"] or {}).get("status")
    if entry["accepted"]["code"] != 0 or status != "accepted":
        problems.append(f"unblock --adoption {R10H_TICKET_UNIT} of an accepted ticket with gate and binding evidence "
                        f"gives {entry['accepted']['code']!r} ({status!r}): {entry['accepted']['lines']!r}")
    status = (entry["checked"]["after"] or {}).get("status")
    if entry["checked"]["code"] != 0 or status != "checked":
        problems.append(f"unblock --adoption of a filled ticket without evidence gives {entry['checked']['code']!r} "
                        f"({status!r}): {entry['checked']['lines']!r}")
    return problems


def r10h_adoption_refused(found: dict[str, Any]) -> list[str]:
    if "r10h_adoption" not in found:
        return ["git is missing, so the adoption fixtures have no plans head"]
    entry = found["r10h_adoption"]
    problems = []
    if entry["pinned"]["code"] != 3 or entry["pinned"]["changed"]:
        problems.append(f"unblock --adoption {R10H_TICKET_UNIT} at the pinned plans gives {entry['pinned']['code']!r}, "
                        f"changed {entry['pinned']['changed']!r}: {entry['pinned']['lines']!r}")
    handed = entry["handed"]
    if handed["code"] != 2 or handed["changed"] or not any(
            "is never moved back to draft; nothing written" in line for line in handed["lines"]):
        problems.append(f"unblock --adoption of a handed-off ticket without evidence gives {handed['code']!r}, changed "
                        f"{handed['changed']!r}: {handed['lines']!r}")
    if entry["variants"] != {"pending": (True, "check"), "contradictory": (True, "check")}:
        problems.append(f"a pending or contradictory registration line reads {entry['variants']!r}")
    return problems


def r10h_pending(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_pending"]
    item_check = entry["item_check"]
    problems = []
    third = {row.get("check_id"): row.get("state") for row in entry["receipts"]["third"].get("deferred_checks") or []}
    if entry["link"][0] != 0 or entry["contents"][0] == entry["contents"][1] or ".g1." not in entry["third_name"] or \
            third != {item_check: "ready", "nu_journey_check": "ready"}:
        problems.append(f"after a generation-bumping link the dispatch receipt {entry['third_name']} marks {third!r} "
                        f"(link {entry['link']!r}, bind {entry['third']!r})")
    a2 = entry["a2"]
    text = a2["text"] or ""
    if a2["run"][0] != 0 or "### J-r10c" not in text or f"### {item_check}" in text or \
            f"Not written again: {item_check}" not in text:
        problems.append(f"the second checks attempt gives {a2['run']!r} and renders "
                        f"{[line for line in text.splitlines() if line.startswith(('### ', 'Not written'))]!r}")
    attempt = (a2["receipt"] or {}).get("checks_attempt") or {}
    if [row.get("check_id") for row in attempt.get("credits") or []] != ["nu_journey_check"] or [
            row.get("check_id") for row in attempt.get("not_written_again") or []] != [item_check] or [
            row.get("path") for row in (a2["receipt"] or {}).get("landed_attempts") or []] != [entry["a1_path"]]:
        problems.append(f"the second checks attempt's receipt records {attempt!r} and "
                        f"{(a2['receipt'] or {}).get('landed_attempts')!r}")
    return problems


def r10h_pending_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_pending"]
    problems = []
    for name in ("again", "a3"):
        result = entry[name]
        if result["run"][0] != 2 or result["text"] is not None or not any(
                line.startswith("brief refused: nothing is pending: every ready deferred check and recheck is ")
                for line in result["run"][1]):
            problems.append(f"brief --checks-attempt with every ready check credited ({name}) gives {result['run']!r}")
    return problems


def r10h_lineage(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_lineage"]
    receipt = entry["dispatch_receipt"]
    gate = [row for row in receipt.get("binding_receipts") or [] if row.get("role") == "gate"]
    wanted = f"{entry['shas']['reopened']}.g1.gate.1.json"
    problems = []
    if entry["dispatch"][0] != 0 or [Path(row["path"]).name for row in gate] != [wanted]:
        problems.append(f"bind --landed at A g2 after A g0 -> B g1 -> A g2 gives {entry['dispatch']!r}, and check "
                        f"--for-dispatch consumes gate receipts {[row.get('path') for row in gate]!r}, not {wanted}")
    if [Path(row["path"]).name for row in receipt.get("links") or []] != entry["links"] or len(entry["links"]) != 1:
        problems.append(f"check --for-dispatch consumes links {receipt.get('links')!r}, not {entry['links']!r}")
    return problems


def r10h_lineage_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_lineage"]
    code, lines = entry["past"]
    if code != 2 or not any("is past the gate (status accepted), and the gate binding receipt its lineage leads to is "
                            "refused" in line for line in lines):
        return [f"gate bind past the gate over a mislabeled gate receipt gives {code!r}: {lines!r}"]
    return []


def r10h_pin(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_pin"]
    problems = []
    on = entry["on_receipt"] or {}
    if entry["on"][0] != 0 or on.get("not_runnable") or entry["on_brief"]["run"][0] != 0:
        problems.append(f"an L dispatch with its provider landed on the pin gives {entry['on']!r}, not_runnable "
                        f"{on.get('not_runnable')!r}, brief {entry['on_brief']['run']!r}")
    outside = entry["outside_receipt"] or {}
    check_id = entry["check_id"]
    omitted = r10h_omitted(outside, check_id)
    text = entry["outside_brief"]["text"] or ""
    if entry["outside"][0] != 0 or omitted != ["not on L's pinned base"] or check_id in [
            row.get("check_id") for row in outside.get("deferred_checks") or []] or \
            entry["outside_brief"]["run"][0] != 0 or "not in this build: not on L's pinned base" not in text:
        problems.append(f"an L dispatch with its enforcer off the pin gives {entry['outside']!r}, omitted {omitted!r}, "
                        f"deferred {outside.get('deferred_checks')!r}, brief {entry['outside_brief']['run']!r}")
    return problems


def r10h_pin_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_pin"]
    off = entry["off_receipt"] or {}
    named = f"uses Config from zeta::store: provider WN-P-001, landed at {'f' * 40}, not on L's pinned base"
    problems = []
    if entry["off"][0] != 0 or off.get("not_runnable") != [{"surface": "uses Config from zeta::store",
                                                             "provider": "WN-P-001", "landed": "f" * 40,
                                                             "reason": "not on L's pinned base"}]:
        problems.append(f"an L dispatch with its provider off the pin gives {entry['off']!r}, not_runnable "
                        f"{off.get('not_runnable')!r}")
    result = entry["off_brief"]
    if result["run"][0] != 2 or result["text"] is not None or not any(named in line for line in result["run"][1]):
        problems.append(f"the build brief of a not-runnable L WorkNode gives {result['run']!r}")
    return problems


def r10h_route(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_route"]
    check_id = entry["check_id"]
    problems = []
    rows = r10h_rule_rows(entry["gate_receipt"])
    if entry["gate"][0] != 0 or [(row.get("route"), row.get("base_module")) for row in rows] != [
            ("base_and_enforcer_builds", "zeta::store")]:
        problems.append(f"gate bind of a base_module beside an enforcer gives {entry['gate']!r} with rows "
                        f"{[(row.get('route'), row.get('base_module')) for row in rows]!r}")
    gone = entry["gone_receipt"] or {}
    gaps = [gap for gap in gone.get("owner_build_gaps") or [] if gap.get("missing_module") == "zeta::store"]
    if entry["gone"][0] != 0 or [(gap.get("reason"), bool(gap.get("repair"))) for gap in gaps] != [
            ("base module missing", True)] or r10h_omitted(gone, check_id) != ["base module missing"]:
        problems.append(f"a P dispatch on a base without the base module gives {entry['gone']!r}, gaps {gaps!r}, "
                        f"omitted {gone.get('omitted_checks')!r}")
    held = entry["pinned_receipt"] or {}
    gaps = [gap for gap in held.get("owner_build_gaps") or [] if gap.get("missing_module") == "zeta::store"]
    if entry["pinned"][0] != 0 or [(gap.get("reason"), "repair" in gap) for gap in gaps] != [
            ("not on L's pinned base", False)] or r10h_omitted(held, check_id) != ["not on L's pinned base"] or check_id in [
            row.get("check_id") for row in held.get("deferred_checks") or []]:
        problems.append(f"an L dispatch on a pin without the base module gives {entry['pinned']!r}, gaps {gaps!r}, "
                        f"omitted {held.get('omitted_checks')!r}, deferred {held.get('deferred_checks')!r}")
    return problems


def r10h_route_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_route"]
    code, lines = entry["moved"]
    if code != 2 or not any("the base module moved: the base holds the same surface at zeta::records, so bind "
                            "--landed refuses" in line for line in lines) or not all(
            ".gate." in name for name in entry["moved_tree"]):
        return [f"a dispatch whose base module moved gives {code!r}: {lines!r}; tree {entry['moved_tree']!r}"]
    return []


def r10h_shadowed(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_shadowed"]
    receipt = entry["receipt"] or {}
    if receipt.get("verdict") == "bound" or not any(
            "a shadowed rule binds its reachable cases" in str(gap.get("missing")) for gap in receipt.get("gaps") or []):
        return [f"bind of an evidence-only shadowed rule gives {entry['bind']!r}, verdict {receipt.get('verdict')!r}, "
                f"gaps {receipt.get('gaps')!r}"]
    return []


def r10h_receipts(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_receipts"]
    problems = []
    if entry["named"]["run"][0] != 0 or not entry["named"]["text"]:
        problems.append(f"a build brief from the canonical dispatch receipt gives {entry['named']['run']!r}")
    if entry["since_dispatch"][0] != 0:
        problems.append(f"bind --landed --since the dispatch receipt gives {entry['since_dispatch']!r}")
    return problems


def r10h_receipts_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10h_receipts"]
    problems = []
    for name, fragment in (("plain", "a binding receipt given by path keeps its canonical name"),
                           ("bare", "--bind-receipt needs --base-root"),
                           ("other", "not the attempt's exact base")):
        result = entry[name]
        if result["run"][0] != 2 or result["text"] is not None or not any(fragment in line
                                                                          for line in result["run"][1]):
            problems.append(f"brief ({name}) gives {result['run']!r}")
    code, lines = entry["since_gate"]
    if code != 2 or not any(f"--since {entry['gate_path']} is not a dispatch binding receipt" in line for line in lines):
        problems.append(f"bind --landed --since a gate receipt gives {code!r}: {lines!r}")
    return problems


def r10h_help(found: dict[str, Any]) -> list[str]:
    text = " ".join(" ".join(found["r10h_help"]["brief"][1]).split())
    bind_text = " ".join(" ".join(found["r10h_help"]["bind"][1]).split())
    problems = [f"brief --help lacks {fragment!r}" for fragment in (
        "--landed-attempt", "--base-root", "the pending subset", "refused when nothing is pending",
        "refused when it records the WorkNode not runnable at its pin") if fragment not in text]
    problems += [f"bind --help lacks {fragment!r}" for fragment in ("dispatch",) if fragment not in bind_text]
    return problems


R10H_LISTED = {
    "broken-copy": ["amendment 18: no check is exempt", "is never a rule deletion"],
    "bind-receipt": ["exact (content, generation) nodes", "brief --bind-receipt needs --base-root",
                     "refuses a dispatch receipt that lists not_runnable (exit 2), naming each provider and its landed "
                     "commit"],
    "reaches-form": ["decided per callable (contract, rule, surface, surface_ref)",
                     "a duplicate refused naming both carriers", "a shadowed rule with no check_ids and no test_gaps"],
    "leftover-target": ["the legacy bare-id branch follows the one carrier trace"],
    "design-source": ["a second covered screen", "with no design_source whose context.screen the catalogue covers"],
    "wiring-resolve": ["a local list missing from a surviving file falls back to prior_plan_head",
                       "never has to resolve live"],
    "unblock": ["a family counts as adopted only when its own line records producer adoption",
                "is refused (exit 2), its file unchanged"],
    "bind": ["\"no single-rule credit\" in the reached_rule row", "not_runnable with its landed commit",
             "a moved base module is refused naming its new path", "--since takes a dispatch receipt only"],
    "link": ["records both ends with their generations"],
    "brief-receipt": ["--landed-attempt <brief receipt>", "checks_attempt.credits",
                      "every check's .pmb/broken/<check id>.patch line"]}


def r10h_list_checks(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name, phrases in R10H_LISTED.items():
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        flat = " ".join(row.split())
        lacking = [phrase for phrase in phrases if phrase not in flat]
        if lacking:
            problems.append(f"the {name} row lacks {lacking!r}")
    return problems


R10H_CASES = [
    {"id": "r10h-broken-copy-marker-pass",
     "source": "fix 10h, R129 (revised by the lead): every check keeps its broken copy; a check only named_gap or "
               "human_only rules list carries the no-single-rule-credit marker on its binding row and its build brief's "
               "patch line says what its broken copy breaks; a check one tests rule and one shadowed rule list carries "
               "no marker",
     "problems_lack": [("r10h_credit_gap_copy", "names no broken_copy")],
     "compiled": r10h_credit_pass},
    {"id": "r10h-broken-copy-marker-refused",
     "source": "fix 10h, R129 (revised by the lead): a named gap's passing payload with an empty broken_copy is refused "
               "by broken-copy",
     "problems_hold": [("r10h_credit_gap_empty", "names no broken_copy: the plausible wrong build it must fail")]},
    {"id": "r10h-adoption-six-pass",
     "source": "fix 10h, R130: the real text of CV-623, CV-624, PP-151, PP-152, SP-603 and SP-604 at a scratch "
               "successor of the pinned plans that records producer adoption in each Current registration line: each "
               "becomes build; the ticket goes to accepted with gate and binding evidence, and to checked without it",
     "compiled": r10h_adoption},
    {"id": "r10h-adoption-six-refused",
     "source": "fix 10h, R130: at the pinned plans the six stay gated (unblock exits 3, nothing written); a pending or "
               "contradictory registration line stays gated; a handed-off ticket without evidence is refused with exit 2 "
               "and left unchanged",
     "compiled": r10h_adoption_refused},
    {"id": "r10h-callable-scope-pass",
     "source": "fix 10h, R131: an outside entry for a callable of a unit a set-mate holds whole passes when the set-mate "
               "enforces only another callable (its held claim names another surface_ref)",
     "problems_lack": [("r10h_callable_other", "WN-N-002: reaches NU-005: an outside entry, but WN-N-003")]},
    {"id": "r10h-callable-scope-refused",
     "source": "fix 10h, R131: the outside entry is refused for the callable the set-mate claims, and for any callable "
               "when the set-mate's claim names no surface_ref",
     "problems_hold": [("r10h_callable_same", "WN-N-002: reaches NU-005: an outside entry, but WN-N-003 of set N holds "
                                              "it whole as a source unit (unit_parts whole) and enforces"),
                       ("r10h_callable_every", "WN-N-002: reaches NU-005: an outside entry, but WN-N-003 of set N holds "
                                               "it whole as a source unit (unit_parts whole)")]},
    {"id": "r10h-pending-subset-pass",
     "source": "fix 10h, R132: ready status carries across a generation-bumping link, and a checks attempt given the "
               "landed attempt's brief receipt renders only the checks it did not credit, recording its credits under "
               "checks_attempt",
     "compiled": r10h_pending},
    {"id": "r10h-pending-subset-refused",
     "source": "fix 10h, R132: with every ready check credited by a landed attempt, brief --checks-attempt is refused "
               "with exit 2 and writes nothing",
     "compiled": r10h_pending_refused},
    {"id": "r10h-lineage-generations-pass",
     "source": "fix 10h, R133: after A g0 -> reopened B g1 -> refreshed A g2, dispatch selects B's g1 gate receipt and "
               "the hand-off record lists the link it consumed",
     "compiled": r10h_lineage},
    {"id": "r10h-lineage-generations-refused",
     "source": "fix 10h, R133: gate bind past the gate reports a mislabeled gate receipt instead of ignoring it",
     "compiled": r10h_lineage_refused},
    {"id": "r10h-pinned-base-pass",
     "source": "fix 10h, R134: an L WorkNode whose provider landed on its pin is runnable, and an outside check whose "
               "enforcer is off the pin is left out of L's build, not deferred",
     "problems_lack": [("r10h_pin_on", "not runnable at its pin")],
     "compiled": r10h_pin},
    {"id": "r10h-pinned-base-refused",
     "source": "fix 10h, R134 (lead's ruling): a uses provider off L's pin goes to not_runnable with its landed commit; "
               "check --for-dispatch and the build brief refuse with exit 2, naming the provider and its landed commit",
     "problems_hold": [("r10h_pin_off", "records the WorkNode not runnable at its pin (uses Config from zeta::store: "
                                        f"provider WN-P-001, landed at {'f' * 40}, not on L's pinned base)")],
     "compiled": r10h_pin_refused},
    {"id": "r10h-base-route-pass",
     "source": "fix 10h, R135: gate bind binds a base_module beside an enforcer; a P dispatch on a base without the "
               "module records a repair gap and leaves its checks out; in set L the lost base route is a pinned-base "
               "gap, never deferred",
     "compiled": r10h_route},
    {"id": "r10h-base-route-refused",
     "source": "fix 10h, R135: a dispatch whose base module moved is refused, naming the path the base now holds",
     "compiled": r10h_route_refused},
    {"id": "r10h-covered-screens-pass",
     "source": "fix 10h, R136: a visual check on a state of the covered screen keeps one covered screen; a pre-0.13.0 "
               "creative WorkNode with design_source passes dispatch",
     "problems_lack": [("r10h_screens_state", "catalogue-covered screens"),
                       ("r10h_screens_creative_kept", "compiled before 0.13.0, has no design_source")]},
    {"id": "r10h-covered-screens-refused",
     "source": "fix 10h, R136: with the catalogue, a second covered screen is refused, and a pre-0.13.0 creative "
               "WorkNode without design_source whose context.screen is covered is refused at dispatch",
     "problems_hold": [("r10h_screens_two", "it builds 2 catalogue-covered screens (scr-zeta-other: "),
                       ("r10h_screens_creative_bare", "context.screen names the catalogue-covered screen scr-zeta-status, "
                                                      "and this creative WorkNode, compiled before 0.13.0, has no "
                                                      "design_source")]},
    {"id": "r10h-check-ids-pass",
     "source": "fix 10h, R137: an item check and a journey check with distinct ids pass",
     "problems_lack": [("r10h_duplicate_once", "is carried by")]},
    {"id": "r10h-check-ids-refused",
     "source": "fix 10h, R137: one check id carried by an item and a journey is refused",
     "problems_hold": [("r10h_duplicate_twice", "and journey J-r10h's check; every check id is distinct within a "
                                                "WorkNode")]},
    {"id": "r10h-shadowed-evidence-pass",
     "source": "fix 10h, R138: an evidence-only named_gap rule passes reaches-form",
     "problems_lack": [("r10h_named_gap_bare", "reaches BE-001")]},
    {"id": "r10h-shadowed-evidence-refused",
     "source": "fix 10h, R138: an evidence-only shadowed rule is refused by reaches-form and is a test gap in bind",
     "problems_hold": [("r10h_shadowed_bare", "a shadowed rule with no check_ids and no test_gaps")],
     "compiled": r10h_shadowed},
    {"id": "r10h-receipt-reads-pass",
     "source": "fix 10h, R139: the canonical dispatch receipt at the attempt's base renders the build brief, and bind "
               "--since takes the dispatch receipt",
     "compiled": r10h_receipts},
    {"id": "r10h-receipt-reads-refused",
     "source": "fix 10h, R139: a receipt named binding.json, a receipt without --base-root or at another base, and a "
               "gate receipt given to bind --since are refused",
     "compiled": r10h_receipts_refused},
    {"id": "r10h-bare-leftover-pass",
     "source": "fix 10h, R141: a bare-id leftover whose target carries the id in an owned journey resolves",
     "problems_lack": [("r10h_trace_journey", "leftover ZE-005-A002 goes WN-P-005 -> WN-P-006")]},
    {"id": "r10h-bare-leftover-refused",
     "source": "fix 10h, R141: the same leftover is refused when the target's journey does not carry the id",
     "problems_hold": [("r10h_trace_none", "WN-P-005: leftover ZE-005-A002 goes WN-P-005 -> WN-P-006")]},
    {"id": "r10h-local-route-pass",
     "source": "fix 10h, R142: a local_action removal row whose list is gone from the surviving file resolves at "
               "prior_plan_head, and a live row naming its declared handler passes",
     "problems_lack": [("r10h_wiring_listless_prior", "wiring row 1"), ("r10h_wiring_live", "is not the local route")]},
    {"id": "r10h-local-route-refused",
     "source": "fix 10h, R142: a wrong historical handler and a wrong live handler are refused against the declared "
               "local route",
     "problems_hold": [("r10h_wiring_listless_wrong", "handler_location 'wrong::handler' is not the local route"),
                       ("r10h_wiring_live_wrong", "handler_location 'crates/zeta/src/sweep.rs' is not the local route")]},
    {"id": "r10h-list-checks",
     "source": "fix 10h: check --list-checks names amendment 18's rules on each row FORMAT lists them under",
     "compiled": r10h_list_checks},
    {"id": "r10h-help-text",
     "source": "fix 10h, R143: brief's help names --landed-attempt, --base-root, the pending subset and the not-runnable "
               "refusal, and design-manifest names a gui WorkNode's manifest, or a creative one's with design_source",
     "problems_hold": [("r10f_creative_uncatalogued", "a gui WorkNode's manifest, or a creative one's with design_source, "
                                                      "is checked against the catalogue's shots before dispatch")],
     "compiled": r10h_help},
]


R10I_RETURNED = "the base holds the module again, or its enforcer has landed"
R10I_REBIND = "the coordinator re-binds every WorkNode with deferred or omitted checks after each landing"


def r10i_rows(receipt: Any, check_id: str) -> list[tuple[Any, ...]]:
    return [(row.get("state"), row.get("reason"), bool(row.get("omitted_before")))
            for row in (receipt or {}).get("deferred_checks") or [] if row.get("check_id") == check_id]


def r10i_module_gaps(receipt: Any) -> list[tuple[Any, ...]]:
    return [(gap.get("reason"), gap.get("gap_policy"), "repair" in gap)
            for gap in (receipt or {}).get("owner_build_gaps") or [] if gap.get("missing_module") == "zeta::store"]


def r10i_returns(found: dict[str, Any]) -> list[str]:
    entry = found["r10i_omitted"]["p"]
    check_id = entry["check_id"]
    problems = []
    back = entry["back_receipt"] or {}
    if entry["back"][0] != 0 or r10i_rows(back, check_id) != [("ready", R10I_RETURNED, True)] or \
            r10h_omitted(back, check_id) or r10i_module_gaps(back):
        problems.append(f"a P rebind after the base module returned at the same path gives {entry['back']!r}: deferred "
                        f"{back.get('deferred_checks')!r}, omitted {back.get('omitted_checks')!r}, module gaps "
                        f"{r10i_module_gaps(back)!r}")
    a1 = entry["a1"]
    text = a1["text"] or ""
    credits = [row.get("check_id") for row in ((a1["receipt"] or {}).get("checks_attempt") or {}).get("credits") or []]
    wanted = [f"`{check_id}`", "Left out of an earlier build because: an outside check of BE-001",
              f"ready now because: {R10I_RETURNED}"]
    if a1["run"][0] != 0 or credits != [check_id] or any(line not in text for line in wanted):
        problems.append(f"brief --checks-attempt after the return gives {a1['run']!r}, credits {credits!r}, lacking "
                        f"{[line for line in wanted if line not in text]!r}")
    return problems


def r10i_returns_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10i_omitted"]["p"]
    again = entry["again"]
    wanted = (f"brief refused: nothing is pending: every ready deferred check and recheck is {entry['check_id']} "
              "credited by the landed checks attempt a1.receipt.json")
    if again["run"][0] != 2 or again["text"] is not None or not any(line.startswith(wanted) for line in again["run"][1]):
        return [f"brief --checks-attempt with the returned check's attempt landed gives {again['run']!r}"]
    return []


def r10i_pinned(found: dict[str, Any]) -> list[str]:
    entry = found["r10i_omitted"]["l"]
    check_id = entry["check_id"]
    problems = []
    for name in ("gone", "still", "back"):
        receipt = entry[f"{name}_receipt"] or {}
        if entry[name][0] != 0 or r10i_rows(receipt, check_id):
            problems.append(f"the L {name} bind gives {entry[name]!r} and marks {receipt.get('deferred_checks')!r}")
    if r10h_omitted(entry["gone_receipt"], check_id) != ["not on L's pinned base"] or \
            r10h_omitted(entry["back_receipt"], check_id):
        problems.append(f"the L binds omit {(entry['gone_receipt'] or {}).get('omitted_checks')!r} on the pin and "
                        f"{(entry['back_receipt'] or {}).get('omitted_checks')!r} where the base holds the module")
    return problems


def r10i_pinned_refused(found: dict[str, Any]) -> list[str]:
    entry = found["r10i_omitted"]["l"]
    a1, again = entry["a1"], entry["again"]
    problems = []
    if a1["run"][0] != 2 or a1["text"] is not None or not any(
            "lists no deferred check" in line and "so no checks attempt is due" in line for line in a1["run"][1]):
        problems.append(f"brief --checks-attempt for an L WorkNode whose omitted check never returns gives {a1['run']!r}")
    if again["run"][0] != 2 or again["text"] is not None or not any(
            line.startswith("brief refused: --landed-attempt ") and "cannot be read as JSON (FileNotFoundError)" in line
            for line in again["run"][1]):
        problems.append(f"brief --landed-attempt naming the brief receipt that refused attempt never wrote gives "
                        f"{again['run']!r}")
    return problems


def r10i_gap(found: dict[str, Any]) -> list[str]:
    runs = found["r10i_omitted"]
    problems = []
    for side, wanted, reason in (("p", [("base module missing", "block_completion", True)], "base module missing"),
                                 ("l", [("not on L's pinned base", "block_completion", False)], "not on L's pinned base")):
        entry = runs[side]
        for name in ("gone", "still"):
            receipt = entry[f"{name}_receipt"] or {}
            if entry[name][0] != 0 or r10i_module_gaps(receipt) != wanted or \
                    r10h_omitted(receipt, entry["check_id"]) != [reason] or r10i_rows(receipt, entry["check_id"]):
                problems.append(f"the {side.upper()} {name} bind while the check is omitted gives {entry[name]!r}: "
                                f"module gaps {r10i_module_gaps(receipt)!r}, omitted {receipt.get('omitted_checks')!r}, "
                                f"deferred {receipt.get('deferred_checks')!r}")
        if len([name for name in entry["dispatch_names"] if f".{runs['gone_head']}." in name]) != 1:
            problems.append(f"the {side.upper()} rebind on the same base wrote another receipt: {entry['dispatch_names']!r}")
    return problems


def r10i_wording(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 else [f"check --list-checks exits {code!r}"]
    for name in ("bind-receipt", "bind", "brief-receipt"):
        row = next((line for line in lines if re.search(rf"\s{re.escape(name)}\s{{2,}}", line)), "")
        if R10I_REBIND not in " ".join(row.split()):
            problems.append(f"the {name} row lacks {R10I_REBIND!r}")
    for name in ("bind", "brief"):
        if R10I_REBIND not in " ".join(" ".join(found["r10h_help"][name][1]).split()):
            problems.append(f"{name} --help lacks {R10I_REBIND!r}")
    return problems


R10I_CASES = [
    {"id": "r10i-omitted-returns-pass",
     "source": "fix 10i (amendment 18, R135 addendum), self-test (a): a P WorkNode whose base module is missing at its "
               "first dispatch has the check omitted; with the module restored at the same path in a scratch successor "
               "base the rebind marks it ready, and brief --checks-attempt renders it",
     "compiled": r10i_returns},
    {"id": "r10i-omitted-returns-refused",
     "source": "fix 10i, self-test (a): with that attempt's brief receipt passed as --landed-attempt nothing is pending, "
               "so brief --checks-attempt exits 2",
     "compiled": r10i_returns_refused},
    {"id": "r10i-pinned-never-returns-pass",
     "source": "fix 10i, self-test (b): an L WorkNode's pinned-base omitted check never becomes ready on a rebind, at "
               "the pin or where the base holds the module",
     "compiled": r10i_pinned},
    {"id": "r10i-pinned-never-returns-refused",
     "source": "fix 10i, self-test (b): no checks attempt is due for the L WorkNode, so brief --checks-attempt exits 2",
     "compiled": r10i_pinned_refused},
    {"id": "r10i-gap-while-omitted",
     "source": "fix 10i, self-test (c): while the check stays omitted, each receipt carries its owner-build gap "
               "(block_completion), and a rebind on the same base keeps it omitted",
     "compiled": r10i_gap},
    {"id": "r10i-rebind-wording",
     "source": "fix 10i: --list-checks and the help say the coordinator re-binds every WorkNode with deferred or omitted "
               "checks after each landing",
     "compiled": r10i_wording},
]
PROV_DOC = "Plans/Prov.md"
PROV_UNITS = {
    "PV-001": ("Prov writer", "The Prov writer stores each provenance record once.",
               ["A stored provenance record is read back unchanged."], {}),
    "PV-002": ("Prov schema", "The Prov schema names each provenance field.", [],
               {"node_compile_hint": {"mode": "schema_only"}}),
    "PV-003": ("Prov reader", "The Prov reader reads provenance records back.",
               ["The reader returns every stored provenance record."], {}),
    "PV-009": ("Prov audit", "The Prov audit lists provenance records by age.",
               ["The audit lists every provenance record."], {}),
}
PROV_TAGS = {"rule": "made up for the self-test", "units": {
    "PV-002": {"areas": ["T3PROV"], "judged": True, "reason": "made up", "state": "contract-candidate"},
    "PV-003": {"areas": ["T3PROV"], "judged": True, "reason": "made up", "state": "gated"},
    "PV-009": {"areas": ["T3OUT"], "judged": True, "reason": "made up", "state": "gated"}}}
PROV_REFERENCES = {"T3PROV": {"reference.md": "Provenance reference.\n"}, "T3OUT": {"reference.md": "Audit reference.\n"}}


def prov_root(root: Path) -> Path:
    lines = ["# Prov", "", "## PlanUnits", ""]
    for unit_id, (title, _, criteria, _) in PROV_UNITS.items():
        lines += [f"### {unit_id} - {title}", "", "```yaml", f"plan_unit_id: {unit_id}",
                  "acceptance_criteria:" + ("".join(f"\n  - {json.dumps(text)}" for text in criteria) if criteria else " []"),
                  "```", ""]
    (root / "Plans/.plan_index").mkdir(parents=True)
    (root / PROV_DOC).write_text("\n".join(lines), encoding="utf-8")
    units, records = [], []
    for unit_id, (title, text, criteria, extra) in PROV_UNITS.items():
        heading_line = lines.index(f"### {unit_id} - {title}") + 1
        location = {"path": PROV_DOC, "heading": f"{unit_id} - {title}", "heading_level": 3, "heading_line": heading_line,
                    "line": heading_line + 2}
        units.append({"plan_unit_id": unit_id, "owner_doc": PROV_DOC, "canonical_text": text, "acceptance_criteria": criteria,
                      "depends_on": [], "status": "accepted", "unit_type": "requirement", "context_scope": "prov",
                      "reasoning_tier": "standard", "gui_related": False, "preserved_exact_tokens": [],
                      "negative_constraints": [], "validation_surfaces": [], "implementation_surfaces": [PROV_DOC],
                      "source_lineage": [], "source_location": location, **extra})
        records.extend({"acceptance_unit_id": f"{unit_id}-A{number:03d}", "plan_unit_id": unit_id, "criterion": criterion,
                        "criterion_index": number, "owner_doc": PROV_DOC, "gui_related": False, "source_location": location}
                       for number, criterion in enumerate(criteria, 1))
    (root / "Plans/.plan_index/plan_units.jsonl").write_text("".join(json.dumps(unit) + "\n" for unit in units),
                                                             encoding="utf-8")
    (root / "Plans/.plan_index/acceptance_units.jsonl").write_text(
        "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")
    (root / "Plans/deferred_acceptance_criteria_registry.json").write_text(json.dumps({"items": []}), encoding="utf-8")
    return root


def prov_scope(units: list[str], shown_not_built: list[str]) -> dict[str, Any]:
    return {"compile_id": "pc-prov", "set": "S1", "layout": {}, "shown_not_built": shown_not_built,
            "parts": [{"part_id": "prov", "kind": "core", "one_group": True, "select": {"units": units},
                       "write_folder": "src/prov.rs"}]}


def r10l_section(module: ModuleType, root: Path, found: dict[str, Any]) -> None:
    folder = root / "r10l"
    plans = prov_root(folder / "plans")
    index = module.PlanIndex(plans, None)
    tags_path = folder / "t3/t3-tags.json"
    tags_path.parent.mkdir(parents=True)
    tags_path.write_text(json.dumps(PROV_TAGS), encoding="utf-8")
    tags = module.T3Tags(tags_path)
    published = reference_folder(folder / "refs-published", PROV_REFERENCES)
    empty = folder / "refs-empty"
    (empty / "t3refs").mkdir(parents=True)
    link = folder / "refs-link"
    link.symlink_to(published, target_is_directory=True)
    held = prov_scope(["PV-001", "PV-002", "PV-003"], ["PV-003"])
    results: dict[str, Any] = {"published": published, "empty": empty, "link": link,
                               "digest": t3_digest(published / "t3refs/T3PROV")}
    for name, scope, refs_root in (("with_reference", held, published), ("without_reference", held, empty),
                                   ("linked_root", held, link),
                                   ("all_excluded", prov_scope(["PV-001", "PV-003"], ["PV-001", "PV-003"]), published)):
        out = folder / name
        receipt = module.compile_scope(index, copy.deepcopy(scope), out, t3_tags=tags, t3_refs_root=refs_root)
        results[name] = {"receipt": receipt, "worknodes": {path.stem: json.loads(path.read_text(encoding="utf-8"))
                                                          for path in sorted(out.glob("WN-*.json"))}}
    found["r10l"] = results


def r10l_with_reference(found: dict[str, Any]) -> list[str]:
    result = found["r10l"]["with_reference"]
    receipt = result["receipt"]
    areas = (receipt.get("t3_refs") or {}).get("areas", {})
    problems = []
    if [unit_id for unit_id, value in receipt["coverage"].items() if value.startswith("WN-")] != ["PV-001"] or \
            receipt["coverage"].get("PV-003") != "excluded:shown_not_built":
        problems.append(f"coverage {receipt['coverage']!r}: PV-001 should be built, PV-002 held and PV-003 excluded")
    if (areas.get("T3PROV") or {}).get("digest") != found["r10l"]["digest"]:
        problems.append(f"the receipt's t3_refs area T3PROV is {areas.get('T3PROV')!r}, expected digest "
                        f"{found['r10l']['digest']}")
    if "T3OUT" in areas:
        problems.append(f"the receipt lists T3OUT, tagged only on a unit outside the scope's parts: {areas['T3OUT']!r}")
    if any("t3_refs" in worknode or "t3_refs_prefill" in worknode for worknode in result["worknodes"].values()):
        problems.append("an emitted WorkNode whose units carry no T3 tag got t3_refs")
    return problems


def r10l_without_reference(found: dict[str, Any]) -> list[str]:
    receipt = found["r10l"]["without_reference"]["receipt"]
    entry = ((receipt.get("t3_refs") or {}).get("areas") or {}).get("T3PROV")
    if not entry or entry.get("digest") is not None or "no reference" not in str(entry.get("refused") or ""):
        return [f"the receipt's t3_refs area T3PROV is {entry!r}, expected a null digest with the refusal reason"]
    return []


def r10l_set(found: dict[str, Any]) -> list[str]:
    result = found["r10l"]["all_excluded"]
    receipt = result["receipt"]
    problems = []
    if result["worknodes"] or receipt.get("worknodes") or receipt.get("status") != "pass":
        problems.append(f"the all-excluded compile wrote {sorted(result['worknodes'])} with status {receipt.get('status')!r}")
    if receipt.get("set") != "S1":
        problems.append(f"the receipt's set is {receipt.get('set')!r}, expected 'S1'")
    return problems


def r10l_resolved_root(found: dict[str, Any]) -> list[str]:
    refs = found["r10l"]["linked_root"]["receipt"].get("t3_refs") or {}
    wanted = (str(found["r10l"]["link"]), os.path.realpath(found["r10l"]["published"]))
    if (refs.get("root"), refs.get("resolved_root")) != wanted:
        return [f"t3_refs root {refs.get('root')!r} and resolved_root {refs.get('resolved_root')!r}, expected {wanted!r}"]
    if ((refs.get("areas") or {}).get("T3PROV") or {}).get("digest") != found["r10l"]["digest"]:
        return [f"through the linked root, T3PROV is {(refs.get('areas') or {}).get('T3PROV')!r}"]
    return []


R10M_ORPHAN = ("WN-P-005: leftover ZE-005-A003#1 goes WN-P-005 -> WN-P-006, and WN-P-006 is in neither the checked set "
               "nor the WorkGraph")
R10M_RUNS = ("gate", "dispatch")
R10M_HANDOFF = ("leftover ZE-005-A003", "share ZE-005-A003#1", "in neither the checked set")


def r10m_section(module: ModuleType, root: Path, index: Any, fresh: Any, checks: dict[str, tuple[list[str], list[str]]],
                 found: dict[str, Any]) -> None:
    tags = module.T3Tags(root / "t3/t3-tags.json")
    options = {"gate": {"for_gate": True, "t3_tags": tags, "t3_refs": module.T3Refs(root / "refs-full"),
                        "base_root": root / "base_targets"},
               "dispatch": {"for_dispatch": True, "t3_tags": tags, "t3_refs": module.T3Refs(root / "refs-full"),
                            "base_root": root / "base_targets"}}
    sender = fresh("WN-P-005")
    entries = sender["unit_parts"][0]["leftovers"]
    found["r10m_handoff"] = [(entry.get("acceptance_unit_ids"), entry.get("share_ids"), entry.get("worknode_id"))
                             for entry in entries]
    receiver = fresh("WN-P-006")
    found["r10m_receiver_shares"] = sorted(share for item in receiver["acceptance_items"]
                                           for share in item.get("share_ids") or [])
    for run in R10M_RUNS:
        checks[f"r10m_orphan_{run}"] = zeta_check(module, index, root, f"r10m_orphan_{run}", [fresh("WN-P-005")],
                                                  **options[run])
        checks[f"r10m_restored_{run}"] = zeta_check(module, index, root, f"r10m_restored_{run}",
                                                    [fresh("WN-P-005"), fresh("WN-P-006")], **options[run])
        unnamed = fresh("WN-P-005")
        unnamed["unit_parts"][0]["leftovers"][0].update(worknode_id=None, wake=None)
        checks[f"r10m_null_{run}"] = zeta_check(module, index, root, f"r10m_null_{run}", [unnamed], **options[run])


def r10m_restored(found: dict[str, Any]) -> list[str]:
    problems = []
    for run in R10M_RUNS:
        orphan, restored = found["checks"][f"r10m_orphan_{run}"][0], found["checks"][f"r10m_restored_{run}"][0]
        sender_orphan = sorted(line for line in orphan if line.startswith("WN-P-005: "))
        sender_restored = sorted(line for line in restored if line.startswith("WN-P-005: "))
        if sender_restored != [line for line in sender_orphan if line != R10M_ORPHAN]:
            problems.append(f"{run}: with WN-P-006 back, WN-P-005's problems are {sender_restored!r}; expected those "
                            f"without it less the orphan refusal: {sender_orphan!r}")
        problems += [f"{run}: a problem still names the hand-off: {line!r}" for line in restored
                     if any(fragment in line for fragment in R10M_HANDOFF)]
    return problems


def r10m_graph(found: dict[str, Any]) -> list[str]:
    problems = []
    if found["r10m_handoff"] != [(["ZE-005-A003"], ["ZE-005-A003#1"], "WN-P-006")]:
        problems.append(f"WN-P-005's leftover entries are {found['r10m_handoff']!r}, not one handing ZE-005-A003#1 to WN-P-006")
    if found["r10m_receiver_shares"] != ["ZE-005-A003#1"]:
        problems.append(f"WN-P-006 lists shares {found['r10m_receiver_shares']!r}, not the received ZE-005-A003#1")
    return problems


R10M_CASES = [
    {"id": "r10m-handoff-graph-fixture",
     "source": "fix 10m: WN-P-005 leaves ZE-005-A003 over to the later WorkNode WN-P-006 by share ZE-005-A003#1, and "
               "WN-P-006 lists that share in an item",
     "compiled": r10m_graph},
    {"id": "r10m-orphaned-handoff-is-refused-at-the-gate-and-at-dispatch",
     "source": "fix 10m (FORMAT, the requirement trace): with the receiving WorkNode removed, check --for-gate and "
               "check --for-dispatch refuse the leftover, naming the share and the missing WorkNode",
     "problems_have": [("r10m_orphan_gate", R10M_ORPHAN), ("r10m_orphan_dispatch", R10M_ORPHAN)]},
    {"id": "r10m-restored-handoff-is-accepted-at-the-gate-and-at-dispatch",
     "source": "fix 10m: with the receiving WorkNode back in the set, the hand-off is accepted: neither run reports "
               "the leftover, its share or a missing WorkNode, and WN-P-005's problems are those without the receiver "
               "less the orphan refusal",
     "compiled": r10m_restored},
    {"id": "r10m-unnamed-leftover-keeps-its-handling",
     "source": "fix 10m: a leftover whose worknode_id is null is passed over by the hand-off check and keeps today's "
               "refusal on --for-gate and --for-dispatch",
     "problems_hold": [(f"r10m_null_{run}", R8_NULL_CARRIER) for run in R10M_RUNS],
     "problems_lack": [(f"r10m_null_{run}", "goes WN-P-005 ->") for run in R10M_RUNS]},
]
R10L_CASES = [
    {"id": "r10l-receipt-records-an-area-no-emitted-worknode-uses",
     "source": "fix 10l: the receipt's t3_refs covers every T3 area tagged on a unit of the scope's parts; two units "
               "of one part tagged T3PROV, one held (context-only) and one excluded, still give T3PROV's digest, and "
               "an area tagged only outside the scope's parts stays out",
     "compiled": r10l_with_reference},
    {"id": "r10l-receipt-records-an-area-without-reference-as-null-with-reason",
     "source": "fix 10l: an area of the scope with no usable reference is recorded with a null digest and the reason",
     "compiled": r10l_without_reference},
    {"id": "r10l-receipt-names-its-set",
     "source": "fix 10l: a pass S1 compile whose scope units are all excluded emits no WorkNode, and its receipt "
               "carries set S1 at its top level",
     "compiled": r10l_set},
    {"id": "r10l-receipt-records-the-resolved-reference-root",
     "source": "fix 10l: with --t3-refs-root a symbolic link, t3_refs.root is the link as given and "
               "t3_refs.resolved_root is the folder it points to",
     "compiled": r10l_resolved_root},
]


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
    for name, fragment in case.get("notes_hold", []):
        if lacks_any(checks[name][1], fragment):
            problems.append(f"{name}: no note holds {fragment!r}; notes {checks[name][1]!r}")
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
            (["ZE-002-A001"], "WN-P-001", "WN-P-002"), (["ZE-003-A001"], "WN-C-030", "WN-P-003")]:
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
               "ordered WorkNodes share pass, and with the landing-tool switch on an unordered share passes (0.7.0 "
               "WorkNodes since round 5: from 0.8.0 registers_in leaves the disjoint check)",
     "problems_lack": [("registers_ordered", "register"), ("registers_skipped", "register")]},
    {"id": "registers-in-unordered-wrong-form-or-in-the-write-set-is-refused",
     "source": "fix round 3, item 10, and the lead's steer point 1: two unordered WorkNodes registering in one file, a line "
               "in another form, and a file also in write_set_candidates are refused (the unordered pair is 0.7.0 since "
               "round 5: from 0.8.0 registers_in leaves the disjoint check)",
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
ROWS_BARE = f"WN-P-001: fixture {ZETA_ROWS}: 1 of 2 generated_inputs rows carry no finite, positive max_seconds (wide-2)"
BOTH_LISTS = f"WN-P-005: registers_in {ZETA_LIB} is also in write_set_candidates"
ROUND4_CASES = [
    {"id": "gap-checks-settled-reading-and-finding-pass",
     "source": "fix round 4, item 1: a blocked WorkNode handed to the gate whose reading names a listed managing decision "
               "and whose managing_decision finding names a record in the store, with no gap disposition, against a store "
               "whose decided gap keys are unique (a superseded record may share one), passes (run with --for-gate "
               "since round 5, where the reading and gap checks bind)",
     "problems_lack": [("gap_pass", "managing decision"), ("gap_pass", "handed to the gate"), ("gap_pass", "gap_key")]},
    {"id": "gap-checks-unsettled-reading-unknown-decision-open-gap-and-shared-key-are-refused",
     "source": "fix round 4, item 1: a reading naming a unit id, a managing_decision finding whose decision_id is in no "
               "store and no list, an open_gap on a blocked WorkNode handed to the gate, and two decided records with one "
               "gap key are refused (the reading and the open_gap under --for-gate since round 5)",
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
               "on the base, a new folder's <dir>.rs in registers_in (amend-5's style; round 4 had the new folder's own "
               "mod.rs in the write set, and a <dir>/mod.rs on the base, which the lead's round 5 steer retires), a test "
               "program's main.rs) sit in registers_in or the write set pass, a test root needs none, and each compile "
               "receipt records --skip-registers-in",
     "problems_lack": [("parents_pass", "not in the base"), ("parents_pass", "base-root"),
                       ("parents_pass", "write_set_candidates")], "compiled": skip_recorded},
    {"id": "parent-modules-missing-wrong-style-new-folder-or-no-base-are-refused",
     "source": "fix round 4, item 3: a new file whose parent is in neither list, one that names <dir>/mod.rs where the "
               "base uses <dir>.rs, a file in a new folder whose <dir>.rs is in neither list (amend-5's style; round 4 "
               "asked for the folder's module file in the write set), and --for-dispatch without --base-root are refused",
     "problems_have": [("parents_refused", "WN-P-005: crates/zeta/src/purge.rs is not in the base, and its parent module "
                                           "crates/zeta/src/lib.rs is in neither registers_in nor the write set"),
                       ("parents_refused", "WN-P-005: crates/zeta/src/store/cache.rs is not in the base, and its parent "
                                           "module crates/zeta/src/store.rs is in neither registers_in nor the write set"),
                       ("parents_refused", "WN-P-005: crates/zeta/src/report/line.rs is not in the base, and its parent "
                                           "module crates/zeta/src/report.rs is in neither registers_in nor the write set"),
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
     "source": "fix round 4, item 7: check --list-checks exits 0 and prints round 4's checks (the gap-reading, "
               "gap-any-status, parent-module and clock-seam-stub checks at any version on the hand-off runs, and the "
               "store's gap-key check at any version, since round 5), the 0.5.0 and 0.6.0 ones and the ones at any "
               "version, each with its cut-off, ending with the compiler version",
     "compiled": listing_complete},
    {"id": "check-without-list-checks-still-needs-paths-and-a-schema",
     "source": "fix round 4, item 7: with --list-checks optional, check with no paths, or with --schema and no paths, is "
               "still refused with a usage error (exit 2)",
     "compiled": usage_refused},
]


def receipt_line(lines: list[str], label: str) -> dict[str, Any] | None:
    held = [line[len(label) + 2:] for line in lines if line.startswith(f"{label}: ")]
    return json.loads(held[-1]) if held else None


def dispatch_receipt(found: dict[str, Any]) -> list[str]:
    code, lines = found["dispatch_cli"][0]
    receipt = receipt_line(lines, "dispatch receipt")
    if receipt is None:
        return [f"check --for-dispatch printed no dispatch receipt line (exit {code!r}): {lines[-4:]!r}"]
    wanted = {"run": "--for-dispatch", "host_table": found["hashes"]["hosts"], "skip_registers_in": False,
              "t3_tags": found["hashes"]["tags"]}
    return [f"dispatch receipt {key} is {receipt.get(key)!r}, expected {value!r}" for key, value in wanted.items()
            if receipt.get(key) != value]


def untagged_refused(found: dict[str, Any]) -> list[str]:
    return [f"check {run} without --t3-tags exits {code!r}, not 2"
            for run, (code, _) in zip(("--for-dispatch", "--for-gate"), found["dispatch_cli"][1:]) if code != 2]


def gate_needs_base(found: dict[str, Any]) -> list[str]:
    code, lines = found["gate_cli"][0]
    problems = [] if code == 2 else [f"check --for-gate without --base-root exits {code!r}, not 2"]
    if not any("--for-gate needs --base-root" in line for line in lines):
        problems.append(f"check --for-gate without --base-root does not say it needs one: {lines[-3:]!r}")
    return problems


def gate_with_base(found: dict[str, Any]) -> list[str]:
    code, lines = found["gate_cli"][1]
    receipt = receipt_line(lines, "gate receipt")
    if receipt is None:
        return [f"check --for-gate with --base-root printed no gate receipt (exit {code!r}): {lines[-3:]!r}"]
    return [] if receipt.get("base_root") == found["targets"] else [f"gate receipt base_root {receipt.get('base_root')!r}"]


def t3_prefilled(found: dict[str, Any]) -> list[str]:
    made, context = found.get("t3c") or {}, found.get("t3c_context") or {}
    partial = found["t3_keys"]["partial_agent"]
    wanted = {"WN-P-001": [partial], "WN-P-002": [partial, "t3:storage"], "WN-P-003": None,
              "WN-P-004": [T3_CONTRACT_ONLY], "WN-P-005": None, "WN-P-006": None}
    problems = [f"skeleton --t3-tags wrote t3_refs {made.get(worknode_id, {}).get('t3_refs')!r} in {worknode_id}, expected "
                f"{refs!r}" for worknode_id, refs in wanted.items() if made.get(worknode_id, {}).get("t3_refs") != refs]
    refs_root = found["t3_refs_root"]
    agent_digest = found["t3_keys"]["agent_digest"]
    fragments = {"WN-P-002": [f"## 7. T3 areas (pm-build-coord's T3 tags, sha256 {found['hashes']['tags']}; references "
                              f"under {refs_root}/)",
                              "- ZE-002: contract-candidate, agent-runtime, storage",
                              f"- `{partial}`: {refs_root}/agent-runtime/, digest {agent_digest}; files: reference.md",
                              f"- `t3:storage`: no reference yet; {refs_root}/storage/ holds no file",
                              f't3_refs as the compiler wrote it: ["{partial}", "t3:storage"]'],
                 "WN-P-004": ["- ZE-004: contract-only, sweep", f"- `t3:sweep`: no reference yet; {refs_root}/sweep/ holds no file",
                              f't3_refs as the compiler wrote it: ["{T3_CONTRACT_ONLY}"]']}
    problems += [f"{worknode_id}'s context lacks {fragment!r}" for worknode_id, wanted_lines in fragments.items()
                 for fragment in wanted_lines if fragment not in context.get(worknode_id, "")]
    if "## 7. T3 areas" in context.get("WN-P-003", "") or "## 7. T3 areas" in found["context_a_002"]:
        problems.append("a context packet has a T3 areas section for an untagged WorkNode or without --t3-tags")
    if any("t3_refs" in worknode for worknode in found["a"].values()):
        problems.append("skeleton without --t3-tags wrote t3_refs")
    receipt = found.get("receipt_t3") or {}
    if receipt.get("t3_tags", {}).get("sha256") != found["hashes"]["tags"]:
        problems.append(f"the compile receipt's t3_tags is {receipt.get('t3_tags')!r}")
    recorded = (receipt.get("t3_refs") or {}).get("areas", {})
    if (recorded.get("agent-runtime") or {}).get("digest") != agent_digest or (recorded.get("storage") or {}).get(
            "digest", "absent") is not None:
        problems.append(f"the compile receipt's t3_refs areas are {recorded!r}")
    return problems


def setup_written(found: dict[str, Any]) -> list[str]:
    runs, tree = found["setup_pass"]["runs"], found["setup_pass"]["tree"]
    (first_code, first), (second_code, second) = runs
    problems = []
    receipt = receipt_line(first, "setup receipt")
    if first_code != 0 or receipt is None:
        return [f"setup exits {first_code!r} with {first[-6:]!r}"]
    for relative, content in SETUP_WRITTEN.items():
        if tree.get(relative) != content:
            problems.append(f"setup wrote {relative} as {tree.get(relative)!r}, expected {content!r}")
    for relative in ("crates/zeta/src/store.rs", "crates/zeta/Cargo.toml"):
        if tree.get(relative) != SETUP_BASE[relative]:
            problems.append(f"setup changed {relative}, which needed nothing")
    if sorted(entry["path"] for entry in receipt["written"]) != sorted(SETUP_WRITTEN):
        problems.append(f"setup receipt lists {sorted(entry['path'] for entry in receipt['written'])!r}")
    if any(entry["sha256"] != hashlib.sha256(tree[entry["path"]].encode("utf-8")).hexdigest() for entry in receipt["written"]):
        problems.append("a written file's sha256 in the setup receipt differs from the file")
    if {entry["path"]: entry["sha256"] for entry in receipt["worknodes"]} != found["setup_pass"]["sums"]:
        problems.append(f"setup receipt worknodes {receipt['worknodes']!r}")
    if found.get("setup_head") and receipt.get("base_commit") != found["setup_head"]:
        problems.append(f"setup receipt base_commit {receipt.get('base_commit')!r}, expected {found['setup_head']!r}")
    again = receipt_line(second, "setup receipt")
    if second_code != 0 or again is None or again["written"]:
        problems.append(f"a second setup run is not idempotent: exit {second_code!r}, written "
                        f"{(again or {}).get('written')!r}")
    return problems


def setup_refused(found: dict[str, Any]) -> list[str]:
    code, lines = found["setup_refused"]["run"]
    problems = [] if code == 2 else [f"setup exits {code!r}, not 2"]
    for wanted in ("registers_in crates/zeta/src/lib.rs: two lines for module purge: 'pub mod purge;' from WN-P-005 and "
                   "'mod purge;' from WN-P-004",
                   "WN-P-006: crates/zeta/src/report/line.rs is not in the base, and its parent module "
                   "crates/zeta/src/report.rs is in neither registers_in nor the write set",
                   "registers_in crates/zeta/src/lib.rs: WN-P-002 wants 'mod store;', but the base declares module store "
                   "in another form", f"WN-P-006: registers_in crates/zeta/src/report/mod.rs is a mod.rs file; {MOD_RS_STYLE}",
                   "WN-P-002: registers_in crates/zeta/src/lib.rs: 'mod store;' declares crates/zeta/src/store.rs, which the "
                   "base already has, so the entry adds no file",
                   f"WN-P-001: registers_in crates/zeta/src/report.rs: 'mod pages;' declares crates/zeta/src/report/pages.rs, "
                   f"{NOT_ADDED}",
                   no_entry("crates/zeta/src/report/page.rs", "crates/zeta/src/report.rs", "page").replace(
                       "WN-P-005", "WN-P-001")):
        if wanted not in lines:
            problems.append(f"setup output lacks {wanted!r}: {lines!r}")
    if not found["setup_refused"]["unchanged"]:
        problems.append("a refused setup changed the base")
    return problems


REGISTRATION_TEXT = ("#[cfg(test)]", "mod ", "pub mod ", "pub(crate) mod ")


def only_registrations(before: str, after: str) -> list[str]:
    old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
    problems = []
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for tag, start, end, new_start, new_end in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag != "insert":
            problems.append(f"changed existing lines {old[start:end]!r} into {new[new_start:new_end]!r}")
            continue
        problems += [f"inserted {line!r}, which is no registration line" for line in new[new_start:new_end]
                     if not line.rstrip("\r\n").startswith(REGISTRATION_TEXT) or not line.rstrip("\r\n").endswith((";", "]"))]
    return problems


def setup_reproducible(found: dict[str, Any]) -> list[str]:
    forward, backward = found["setup_repro"]["forward"], found["setup_repro"]["backward"]
    problems = [f"setup {name} exits {result['run'][0]!r}: {result['run'][1][-4:]!r}" for name, result in
                (("forward", forward), ("backward", backward)) if result["run"][0] != 0]
    if forward["bytes"] != backward["bytes"]:
        differing = sorted(path for path in set(forward["bytes"]) | set(backward["bytes"])
                           if forward["bytes"].get(path) != backward["bytes"].get(path))
        problems.append(f"setup on the same base and WorkNodes in another order wrote different bytes in {differing}")
    for relative, content in REPRO_WRITTEN.items():
        if forward["bytes"].get(relative) != content.encode("utf-8"):
            problems.append(f"setup wrote {relative} as {forward['bytes'].get(relative)!r}, expected {content!r}")
    for relative, data in forward["bytes"].items():
        before = REPRO_BASE.get(relative)
        text = data.decode("utf-8")
        if before is None:
            problems += [f"new file {relative}: {problem}" for problem in only_registrations("", text)]
        else:
            problems += [f"{relative}: {problem}" for problem in only_registrations(before, text)]
    return problems


def setup_not_utf8(found: dict[str, Any]) -> list[str]:
    code, lines = found["setup_latin"]["run"]
    problems = [] if code == 2 else [f"setup on a base file that is not UTF-8 exits {code!r}"]
    if not any(f"setup: {ZETA_LIB} on the base is not UTF-8" in line for line in lines):
        problems.append(f"setup output does not name the file that is not UTF-8: {lines!r}")
    return problems + ([] if found["setup_latin"]["unchanged"] else ["a refused setup changed the base"])


def setup_cargo(found: dict[str, Any]) -> list[str]:
    code, errors = found["setup_cargo"]
    return [] if code == 0 else [f"cargo check on the crate setup wrote exits {code}: {errors}"]


def refused_run(result: dict[str, Any], fragment: str) -> list[str]:
    problems = []
    if result["code"] != 2:
        problems.append(f"recompile exits {result['code']!r}, not 2: {result['lines']!r}")
    if not any(line.startswith("recompile refused: ") and fragment in line for line in result["lines"]):
        problems.append(f"recompile output lacks a refusal holding {fragment!r}: {result['lines']!r}")
    if not result["unchanged"] or result["receipt"] is not None:
        problems.append("a refused recompile changed a file or wrote a receipt")
    return problems


def only_changed(result: dict[str, Any], allowed: dict[str, set[str]]) -> list[str]:
    problems = []
    for worknode_id, before in result["before"].items():
        changed = set(changed_paths(before, result["after"][worknode_id]))
        if changed - allowed.get(worknode_id, set()):
            problems.append(f"recompile changed {sorted(changed - allowed.get(worknode_id, set()))} in {worknode_id}")
    return problems


def rc_order(found: dict[str, Any]) -> list[str]:
    result = found["rc_order"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    later = result["after"]["WN-P-003"]["request"]["ordering"]
    problems = [] if "WN-P-001" in later["depends_on"] else [f"WN-P-003 depends_on {later['depends_on']!r}"]
    if not later["ordering_reason"].endswith(f"ordered after WN-P-001: both write {SHARED_WRITE}"):
        problems.append(f"WN-P-003 ordering_reason {later['ordering_reason']!r}")
    if [(edge["worknode_id"], edge["depends_on"]) for edge in result["receipt"]["edges_added"]] != [("WN-P-003", "WN-P-001")]:
        problems.append(f"receipt edges_added {result['receipt']['edges_added']!r}")
    problems += only_changed(result, {
        "WN-P-001": {"/request/ordering/unblocks"},
        "WN-P-003": {"/request/ordering/depends_on", "/request/ordering/ordering_reason", "/prerequisites"}})
    return problems + [line for line in found["checks"]["rc_order_checked"][0] if "no order between them" in line]


def rc_seam(found: dict[str, Any]) -> list[str]:
    result = found["rc_seam"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    after = result["after"]["WN-P-004"]
    problems = []
    if [(entry["name"], entry.get("from")) for entry in after.get("uses", [])] != [("Clock", "zeta_clock")]:
        problems.append(f"uses {after.get('uses')!r}")
    if any(assumption["key"] == CLOCK_STUB["key"] for assumption in after["assumptions"]):
        problems.append("the stub:clock-seam assumption is still there")
    if "WN-P-006" not in after["request"]["ordering"]["depends_on"]:
        problems.append(f"depends_on {after['request']['ordering']['depends_on']!r} lacks the seam's WorkNode")
    if "WN-P-006" not in [entry["worknode_id"] for entry in after["prerequisites"]]:
        problems.append(f"prerequisites {after['prerequisites']!r} lack the seam's WorkNode")
    return problems + only_changed(result, {"WN-P-004": {"/assumptions", "/uses", "/request/ordering/depends_on",
                                                         "/prerequisites"}})


def rc_prereq(found: dict[str, Any]) -> list[str]:
    result = found["rc_prereq"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    wanted = [{"worknode_id": "WN-P-001", "state": "planned", "provides": ZETA_INTERFACE}]
    problems = [] if result["after"]["WN-P-002"]["prerequisites"] == wanted else [
        f"prerequisites {result['after']['WN-P-002']['prerequisites']!r}, expected {wanted!r}"]
    return problems + only_changed(result, {"WN-P-002": {"/prerequisites"}})


def rc_criteria(found: dict[str, Any], module_render: Any = None) -> list[str]:
    result = found["rc_criteria"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    after = result["after"]["WN-P-001"]
    items = after["acceptance_items"]
    wanted = [f"{item['item_id']} Action: {item['action']} Result: {item['result']} Second look: {item['second_look']} "
              f"Still works: {item['still_works']} Check: {item['check']['check_id']} ({item['check']['completion_command']})"
              for item in items]
    problems = [] if after["request"]["acceptance_criteria"] == wanted else [
        f"acceptance_criteria {after['request']['acceptance_criteria']!r}"]
    return problems + only_changed(result, {"WN-P-001": {"/request/acceptance_criteria"}})


def brief_full(found: dict[str, Any]) -> list[str]:
    code, lines = found["brief_full"]
    text = "\n".join(lines)
    wanted = ["## Registration lines (registers_in)", "- `crates/zeta/src/sweep.rs`:\n```rust\n#[cfg(test)]\nmod sweep_tests;\n```",
              "You change nothing in these files", "## Uses (call these; never write them again)",
              "Import each name by its name or an alias, never by a glob", "- `Clock` from `zeta_clock`: time through the clock seam",
              "A test takes time through the clock seam `zeta_clock::Clock`, never a wall-clock budget",
              "no `Instant::now`, `SystemTime::now`, real sleep or unpaused async timer",
              f"through the fleet build command `{FLEET}`", "CARGO_TARGET_DIR"]
    return ([] if code == 0 else [f"brief exits {code!r}"]) + [f"the brief lacks {part!r}" for part in wanted if part not in text]


def brief_plain(found: dict[str, Any]) -> list[str]:
    text = found["brief_plain"]
    problems = [f"the brief lacks {part!r}" for part in (
        "runs through the fleet build command, never on a host you pick",
        "A test takes time through the injectable clock, a clock seam or virtual time") if part not in text]
    return problems + [f"the brief holds {part!r} with nothing to show" for part in ("## Registration lines", "## Uses")
                       if part in text]


def backport_pass(found: dict[str, Any]) -> list[str]:
    problems = [] if found["bp_pass"]["recipe"] else ["content_sha256 differs from FORMAT section 8's recipe"]
    return problems + [f"backport-check {how} exits {code!r}: {lines!r}" for how, (code, lines) in zip(
        ("with path@pin", "with --pins"), found["bp_pass"]["runs"]) if code != 0]


def backport_refused(found: dict[str, Any]) -> list[str]:
    (code, lines), (pin_code, pin_lines) = found["bp_refused"]["runs"]
    problems = [] if code == 2 else [f"backport-check on a widened criterion exits {code!r}"]
    wanted = ("WN-P-004: ZE-004 criterion 1: the plan has 'Expired records are removed by the sweep.', the WorkNode wrote "
              "'Expired records are removed by the sweep within 60 s.'")
    if wanted not in lines:
        problems.append(f"backport-check output lacks {wanted!r}: {lines!r}")
    pinned = f"WN-P-004: content_sha256 {found['bp_refused']['pin']} differs from the pin {'0' * 64}; this is not the pinned file"
    if pin_code != 2 or pinned not in pin_lines:
        problems.append(f"backport-check on a wrong pin exits {pin_code!r} with {pin_lines!r}")
    return problems


def listing_runs(found: dict[str, Any]) -> list[str]:
    code, lines = found["listing"]
    problems = [] if code == 0 and lines and lines[0].split()[:5] == ["binds", "from", "binds", "on", "any"] else [
        f"check --list-checks header {lines[:1]!r}"]
    for name, runs in (("envelope", "every run"), ("unfilled", "--filled"), ("gap-reading", "--for-gate, --for-dispatch"),
                       ("parent-module", "--for-gate, --for-dispatch"), ("t3-refs", "--for-gate, --for-dispatch"),
                       ("registers-in-base", "--for-dispatch"), ("assumption-key-unique", "every run"),
                       ("mod-rs", "--for-gate, --for-dispatch"),
                       ("speed-at-most", "every run")):
        if not any(name in line.split() and f"  {runs}  " in line for line in lines):
            problems.append(f"check --list-checks has no {name} line binding on {runs}")
    return problems


def listing_refused(found: dict[str, Any]) -> list[str]:
    error = found["listing_bad"]
    return [] if error and "made-up-check" in error else [f"a check naming an unknown run is listed: {error!r}"]


GATE_READING = ("WN-P-001: assumption reading:sweep-interval names no managing decision listed in decision_records in its "
                "source_ref ('ZE-004')")
GATE_OPEN = ("WN-P-001: finding F-ZE-001-open is open_gap on a draft WorkNode handed to the gate; gaps are settled before "
             "the gate, whatever its status")
CHECKED_OPEN = ("WN-P-001: finding F-ZE-001-open is open_gap on a checked WorkNode handed to the gate; gaps are settled "
                "before the gate, whatever its status")
HOST_NAMED = "WN-P-001: names host NAS1 in acceptance_items/0/check/completion_command"
NOT_ON_BASE = ("is not on the base; the set's setup commit puts every entry there before dispatch while the landing tool is "
               "not live (--skip-registers-in off)")
AT_MOST_MIN = (f"{SPEED_OWNER} is at_most with min_of_repeated_runs, its best run; an at-most budget takes max, or a pN with "
               "N at least 50")
KEY_TWICE = "WN-P-001: assumption key default:batch-size appears 2 times; keys are unique in a WorkNode"
T3_MISSING_PLAIN = "WN-P-002: t3_refs holds no key t3:storage, for ZE-002 contract-candidate in pm-build-coord's T3 tags"
T3_CONTRACT_ONLY = "no T3 overlap: contract code only"
T3_FULL = {"agent-runtime": {"reference.md": "made up\n"},
           "storage": {"README.md": "Storage reference.\n", "cases/expiry.md": "An expired record is removed.\n"}}


def t3_digest(folder: Path) -> str:
    files = sorted(((item.relative_to(folder).as_posix(), item) for item in folder.rglob("*")
                    if item.is_file() and not item.is_symlink()
                    and not any(part.startswith(".") for part in item.relative_to(folder).parts)),
                   key=lambda pair: pair[0].encode("utf-8"))
    lines = "".join(f"{name}\t{hashlib.sha256(item.read_bytes()).hexdigest()}\n" for name, item in files)
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def t3_key(root: Path, area: str) -> str:
    return f"t3:{area}@{t3_digest(root / 't3refs' / area)[:16]}"


def t3_missing(found: dict[str, Any]) -> list[str]:
    wanted = (f"WN-P-002: t3_refs holds no key {found['t3_keys']['storage']}, for ZE-002 contract-candidate in "
              "pm-build-coord's T3 tags")
    held = found["checks"]["t3_refused"][0]
    return [] if wanted in held else [f"t3_refused: problems lack {wanted!r}; problems {held!r}"]
T3_PLACEHOLDER = ('WN-P-004: its T3-tagged units (ZE-004) are all contract-only, and t3_refs does not say "no T3 overlap: '
                  'contract code only", the T3 tags\' own wording')
LANDING_LIVE = ("WN-P-005: registers_in crates/zeta/src/report.rs is not on the base; while the landing tool is live "
                "(--skip-registers-in on) an entry's line may wait for landing, but its file must be on the base, so a setup "
                "commit makes it first")
ROOT_WRITTEN = ("WN-P-005: crates/zeta/tests/zeta/main.rs is a test program's root, which is never in a write set: it takes "
                "the registers_in entries of the modules under it, and setup makes it when the base lacks it")
NOT_ADDED = "which is not in the write set; each entry declares a file this WorkNode adds, by the file's name"


def no_entry(path: str, parent: str, name: str, count: str = "no") -> str:
    verb = "entries" if count not in ("no", "1") else "entry"
    return (f"WN-P-005: {path} is not in the base, and {count} registers_in {verb} in {parent} "
            f"{'declare' if verb == 'entries' else 'declares'} it (mod {name};); an added file has exactly one entry in "
            "its parent")
ROUND5_CASES = [
    {"id": "drafter-run-with-an-open-gap-and-an-unsettled-reading-prints-notes",
     "source": "fix round 5, item 1 (amend-5 T1): on the drafter's --filled run an open_gap finding and a reading naming "
               "no managing decision print as notes, never as problems",
     "notes_have": [("drafter_gaps", GATE_READING), ("drafter_gaps", GATE_OPEN)],
     "problems_lack": [("drafter_gaps", "names no managing decision"), ("drafter_gaps", "handed to the gate")]},
    {"id": "for-gate-refuses-an-open-gap-and-an-unsettled-reading",
     "source": "fix round 5, item 1: check --for-gate binds gap-reading and gap-any-status as problems",
     "problems_have": [("gate_gaps", GATE_READING), ("gate_gaps", GATE_OPEN)]},
    {"id": "gate-reading-decided-in-the-store-passes",
     "source": "lead's round 5 steer: a reading whose source_ref names a managing decision listed in decision_records and "
               "decided in the store passes --for-gate",
     "problems_lack": [("reading_decided", "reading:store-order")]},
    {"id": "gate-reading-superseded-in-the-store-is-refused",
     "source": "lead's round 5 steer: a reading whose decision is listed in decision_records but only superseded in the "
               "store is refused on --for-gate",
     "compiled": lambda found: [] if ("WN-P-001: assumption reading:store-order names managing decision MD-ZE-000, which "
                                      f"is not in {found['store_where']} with status decided") in found["checks"][
         "reading_superseded"][0] else [f"reading_superseded problems {found['checks']['reading_superseded'][0]!r}"]},
    {"id": "for-dispatch-prints-its-receipt-and-an-older-host-name-is-a-plain-note",
     "source": "fix round 5, item 2: check --for-dispatch prints a dispatch receipt line with the host table's sha256, "
               "the --skip-registers-in state and the T3 tags' sha256; a plain check keeps an older file's host name a note",
     "compiled": dispatch_receipt, "notes_have": [("hosts_older_plain", HOST_NAMED)],
     "problems_lack": [("hosts_older_plain", "names host")]},
    {"id": "for-dispatch-refuses-older-host-names-and-gaps-at-checked",
     "source": "fix round 5, item 2: whatever version compiled the WorkNode, --for-dispatch refuses a host name and an "
               "open_gap on a checked WorkNode, which a plain check leaves as notes",
     "problems_have": [("hosts_older_dispatch", HOST_NAMED), ("gap_checked_dispatch", CHECKED_OPEN)],
     "notes_have": [("gap_checked_plain", CHECKED_OPEN)], "problems_lack": [("gap_checked_plain", "open_gap")]},
    {"id": "registers-in-shared-by-unordered-0-8-0-worknodes-passes",
     "source": "fix round 5, item 3.1: from 0.8.0, registers_in never counts in the disjoint write-set check",
     "problems_lack_notes": [("disjoint_080", "write or register in")]},
    {"id": "registers-in-shared-by-unordered-0-7-0-worknodes-is-refused",
     "source": "fix round 5, item 3.1: on 0.6.x and 0.7.x WorkNodes registers-in-order stays",
     "problems_have": [("disjoint_070", f"WN-P-001 and WN-P-003 write or register in ['{ZETA_LIB}'] with no order between "
                                        "them; registers_in counts as the write set until the landing tool writes "
                                        "registration lines")]},
    {"id": "registers-in-base-entries-on-the-base-or-landing-tool-live-pass",
     "source": "fix round 5, item 3.2: under --for-dispatch with --base-root, entries already on the base (a #[cfg(test)] "
               "pair as a pair) pass, and with --skip-registers-in (the landing tool is live) missing ones pass too",
     "problems_lack": [("based_pass", "is not on the base"), ("based_skipped", "is not on the base")]},
    {"id": "registers-in-base-with-the-landing-tool-live-refuses-a-file-the-base-lacks",
     "source": "the lead's amend-6 steer point 2 (U2): with --skip-registers-in on, an entry's line may be missing from "
               "the base, but a registers_in file the base lacks is refused, since a setup commit must come first",
     "problems_have": [("based_live_refused", LANDING_LIVE)]},
    {"id": "for-gate-with-base-root-runs-and-records-the-base",
     "source": "the lead's amend-6 steer point 3 (U3): check --for-gate with --t3-tags and --base-root runs and prints "
               "its gate receipt with the base",
     "compiled": gate_with_base},
    {"id": "for-gate-without-base-root-refuses-to-run",
     "source": "the lead's amend-6 steer point 3 (U3): check --for-gate without --base-root is a usage error, as without "
               "--t3-tags",
     "compiled": gate_needs_base},
    {"id": "test-program-root-only-in-registers-in-passes-the-gate",
     "source": "the lead's amend-6 steer point 4 (U5): a test program root the base lacks, named only as a registers_in "
               "file, with a new folder under it, passes the gate's parent check; setup makes it (see the setup case)",
     "problems_lack": [("root_made_gate", "crates/zeta/tests/fresh")]},
    {"id": "test-program-root-in-a-write-set-is-refused-from-0-8-0",
     "source": "the lead's amend-6 steer point 4 (U5): tests/<program>/main.rs in write_set_candidates is refused from "
               "0.8.0 and a note before",
     "problems_have": [("root_written", ROOT_WRITTEN)], "notes_have": [("root_written_older", ROOT_WRITTEN)],
     "problems_lack": [("root_written_older", "test program's root")]},
    {"id": "entries-tied-to-their-added-files-pass",
     "source": "the lead's amend-6 steer point 5 (U6): each added file with exactly one entry in its parent, and each "
               "entry declaring a file of the write set by its name, pass the gate",
     "problems_lack": [("tie_pass", "declare"), ("tie_pass", "is not in the base"), ("targets_pass", "declare")]},
    {"id": "entries-not-tied-to-their-added-files-are-refused",
     "source": "the lead's amend-6 steer point 5 (U6): a wrong module name, two added files with one entry, an entry for "
               "a module no file has, an entry with no added file, and two entries for one file are refused at the gate",
     "problems_have": [("tie_wrong_name", no_entry("crates/zeta/src/report/line.rs", "crates/zeta/src/report.rs", "line")),
                       ("tie_wrong_name", "WN-P-005: registers_in crates/zeta/src/report.rs: 'mod lines;' declares "
                                          f"crates/zeta/src/report/lines.rs, {NOT_ADDED}"),
                       ("tie_two_files", no_entry("crates/zeta/src/report/page.rs", "crates/zeta/src/report.rs", "page")),
                       ("tie_no_module", "WN-P-005: registers_in crates/zeta/src/report.rs: 'mod ghost;' declares "
                                         f"crates/zeta/src/report/ghost.rs, {NOT_ADDED}"),
                       ("tie_no_added", "WN-P-005: registers_in crates/zeta/src/lib.rs: 'mod store;' declares "
                                        "crates/zeta/src/store.rs, which the base already has, so the entry adds no file"),
                       ("tie_twice", no_entry("crates/zeta/src/report/line.rs", "crates/zeta/src/report.rs", "line", "2"))]},
    {"id": "skeleton-t3-tags-prefills-t3-refs-and-the-context-names-each-area",
     "source": "the lead's amend-6 steer point 1 (U1): skeleton --t3-tags writes t3_refs (the contract-only wording, or "
               "t3:<area> per gated or contract-candidate area), a T3 areas section naming each area's reference under "
               "--t3-refs-root when its folder holds a file, and the tags' sha256 in the compile receipt; without "
               "--t3-tags nothing changes",
     "compiled": t3_prefilled},
    {"id": "skeleton-t3-prefill-passes-the-gate-t3-check",
     "source": "the lead's amend-6 steer point 1 (U1): the WorkNodes skeleton --t3-tags wrote pass --for-gate's t3_refs "
               "check as the skeleton left them",
     "problems_lack": [("t3_prefilled_gate", "t3_refs")]},
    {"id": "registers-in-base-entry-missing-or-split-is-refused",
     "source": "fix round 5, item 3.2: an entry not on the base, and a #[cfg(test)] pair whose mod line is there alone, "
               "are refused at dispatch at any version",
     "problems_have": [("based_refused", f"WN-P-005: registers_in {ZETA_LIB}: 'pub mod purge;' {NOT_ON_BASE}"),
                       ("based_refused", "WN-P-005: registers_in crates/zeta/tests/zeta/main.rs: "
                                         f"'#[cfg(test)]\\nmod purge_checks;' {NOT_ON_BASE}")]},
    {"id": "parent-module-on-the-gate-passes-target-roots-sibling-test-modules-main-and-prerequisites",
     "source": "fix round 5, item 3.3, and the lead's round 5 steer point 1: on --for-gate with --base-root, build.rs, "
               "shared test code as a sibling module registered in tests/<program>/main.rs, a module in main.rs where "
               "lib.rs exists, and a file whose parent a prerequisite's write set adds (--worknodes) pass",
     "problems_lack": [("targets_pass", "is not in the base"), ("targets_pass", "mod.rs"), ("gate_prereq", "is not in the base")]},
    {"id": "parent-module-on-the-gate-refuses-wrong-style-a-base-mod-rs-unprovided-and-no-base",
     "source": "fix round 5, item 3.3, and the lead's round 5 steer point 1: on --for-gate, a new folder's <dir>/mod.rs, "
               "a base that holds a <dir>/mod.rs, a crate root no prerequisite provides, and a run without --base-root are "
               "refused",
     "problems_have": [("gate_wrong_style", "WN-P-005: crates/zeta/src/report/line.rs is not in the base, and its parent "
                                            "module crates/zeta/src/report.rs is in neither registers_in nor the write set"),
                       ("mod_rs_on_base", "WN-P-005: crates/zeta/src/store/cache.rs is not in the base, and the base holds "
                                          f"crates/zeta/src/store/mod.rs; {MOD_RS_STYLE}"),
                       ("gate_unbased", "WN-P-005: --for-gate has no --base-root, so the parent-module check of the .rs "
                                        "files in their write sets could not run")],
     "problems_hold": [("gate_unprereq", "WN-P-002: crates/omega/src/feed.rs is not in the base")]},
    {"id": "mod-rs-is-a-problem-on-every-run-from-0.8.0",
     "source": "round 6, M8, and the round 6 steer, item 6: from 0.8.0 a mod.rs in the write set (tests/common/mod.rs) "
               "or as a registers_in file is a problem on a plain run too",
     "problems_have": [("mod_rs_plain", f"WN-P-005: crates/zeta/tests/common/mod.rs is a mod.rs file in the write set; "
                                        f"{MOD_RS_STYLE}"),
                       ("mod_rs_plain", f"WN-P-005: registers_in crates/zeta/src/report/mod.rs is a mod.rs file; "
                                        f"{MOD_RS_STYLE}")]},
    {"id": "mod-rs-on-an-earlier-file-is-a-note-on-a-plain-run-and-refused-on-the-gate",
     "source": "round 6, M8 (refused side): a 0.7.0 file's mod.rs prints as a note on a plain run, and --for-gate refuses "
               "it whatever version compiled it",
     "notes_have": [("mod_rs_older", f"WN-P-005: crates/zeta/tests/common/mod.rs is a mod.rs file in the write set; "
                                     f"{MOD_RS_STYLE}")],
     "problems_lack": [("mod_rs_older", "mod.rs file")],
     "problems_have": [("mod_rs_older_gate", f"WN-P-005: registers_in crates/zeta/src/report/mod.rs is a mod.rs file; "
                                             f"{MOD_RS_STYLE}")]},
    {"id": "mod-rs-in-the-write-set-or-registers-in-is-refused-on-the-gate",
     "source": "the lead's round 5 steer point 1: on --for-gate, any mod.rs file in the write set, tests/common/mod.rs "
               "included, and any mod.rs registers_in file are refused with a message naming the workspace style",
     "problems_have": [("mod_rs_gate", f"WN-P-005: crates/zeta/tests/common/mod.rs is a mod.rs file in the write set; "
                                       f"{MOD_RS_STYLE}"),
                       ("mod_rs_gate", f"WN-P-005: registers_in crates/zeta/src/report/mod.rs is a mod.rs file; "
                                       f"{MOD_RS_STYLE}")]},
    {"id": "setup-writes-entries-module-files-and-new-folders-idempotently-with-a-receipt",
     "source": "fix round 5, item 3.4: setup writes each entry sorted by module name with #[cfg(test)] kept, an empty file "
               "per declared module, each new folder's <dir>.rs with its line in its parent (widest visibility, "
               "#[cfg(test)] only when all have it; two levels deep), a receipt with sha256s and the base commit, and a "
               "second run writes nothing",
     "compiled": setup_written},
    {"id": "setup-refuses-two-lines-for-one-module-a-refused-path-and-another-form-and-writes-nothing",
     "source": "fix round 5, item 3.4: setup refuses two different lines for one module naming the WorkNodes, a path the "
               "parent rule refuses, and a line the base declares in another form, and leaves the base untouched",
     "compiled": setup_refused},
    {"id": "setup-writes-the-same-bytes-and-only-the-three-kinds-of-change",
     "source": "the lead's round 5 steer point 3: setup on the same base and WorkNodes, given in another order, writes "
               "the same bytes; a CRLF file keeps CRLF, a file without a final line break keeps it so, and the diff holds "
               "only registers_in lines, empty declared module files and new folders' <dir>.rs files",
     "compiled": setup_reproducible},
    {"id": "setup-refuses-a-base-file-it-cannot-keep-byte-for-byte",
     "source": "the lead's round 5 steer point 3: a registers_in file on the base that is not UTF-8 is refused, naming "
               "it, and the base stays untouched",
     "compiled": setup_not_utf8},
    {"id": "recompile-orders-overlapping-write-sets",
     "source": "fix round 5, item 4: the later WorkNode in the WorkGraph's order depends on the earlier, ordering_reason "
               "says why, the receipt lists the edge, nothing else changes, and the disjoint check passes",
     "compiled": rc_order},
    {"id": "recompile-refuses-a-cycle",
     "source": "fix round 5, item 4: recompile refuses an ordering that cycles and changes no file",
     "compiled": lambda found: refused_run(found["rc_cycle"], "the ordering already cycles: WN-P-001 -> WN-P-003 -> WN-P-001")},
    {"id": "recompile-replaces-the-clock-seam-stub",
     "source": "fix round 5, item 4: --clock-seam replaces stub:clock-seam with the seam's uses entry, and "
               "--clock-seam-worknode adds the prerequisite and the edge",
     "compiled": rc_seam},
    {"id": "recompile-refuses-a-malformed-seam-or-an-unknown-seam-worknode",
     "source": "fix round 5, item 4: a --clock-seam without <crate path>::<Type>, and a --clock-seam-worknode in no file, "
               "--worknodes or WorkGraph, are refused",
     "compiled": lambda found: refused_run(found["rc_seam_refused"][0], "--clock-seam 'Clock' is not <crate path>::<Type>")
     + refused_run(found["rc_seam_refused"][1], "--clock-seam-worknode WN-P-999 is in neither")},
    {"id": "recompile-refreshes-prerequisites",
     "source": "fix round 5, item 4: recompile writes prerequisites as skeleton does, from the WorkGraph and --worknodes",
     "compiled": rc_prereq},
    {"id": "recompile-refuses-a-file-that-is-not-a-workgraph",
     "source": "fix round 5, item 4: a --workgraph that is not a workgraph_construction receipt is refused before any file "
               "changes",
     "compiled": lambda found: refused_run(found["rc_prereq_refused"], "is not a workgraph_construction compile receipt")},
    {"id": "recompile-renders-the-saved-criteria-again",
     "source": "fix round 5, item 4: stale saved acceptance_criteria are rendered again from the items, and nothing else "
               "changes",
     "compiled": rc_criteria},
    {"id": "recompile-refuses-an-item-it-cannot-render",
     "source": "fix round 5, item 4: an acceptance item missing a field the criteria render from is refused, all or nothing",
     "compiled": lambda found: refused_run(found["rc_criteria_refused"], "cannot be recompiled: KeyError 'result'")},
    {"id": "brief-renders-registers-in-uses-the-time-rule-and-the-fleet-build-command",
     "source": "fix round 5, item 5: brief --fleet-build renders registers_in with its exact lines and the coordinator's "
               "sentence, uses with no globs, the time rule naming the seam from its uses entry, the fleet build command "
               "and the CARGO_TARGET_DIR line",
     "compiled": brief_full},
    {"id": "brief-without-fleet-build-or-seam-says-both-in-words",
     "source": "fix round 5, item 5: without --fleet-build and without a seam uses entry the brief says the fleet rule and "
               "the time rule in words, and shows no empty registers_in or uses section",
     "compiled": brief_plain},
    {"id": "t3-refs-naming-each-area-or-the-contract-only-wording-pass",
     "source": "fix round 5, item 6, with amend-6 U1: on --for-gate, keys starting t3:<area> for every gated and "
               "contract-candidate area, and \"no T3 overlap: contract code only\" for an all contract-only WorkNode, pass",
     "problems_lack": [("t3_pass", "t3_refs")]},
    {"id": "t3-refs-missing-an-area-or-the-contract-only-wording-are-refused-and-gate-needs-the-tags",
     "source": "fix round 5, item 6, with amend-6 U1: a missing area, and round 5's first wording \"no overlap, checked "
               "<nightly>\" in place of the tags' own, are refused on --for-gate and are notes on a plain run, and "
               "--for-gate or --for-dispatch without --t3-tags is a usage error",
     "problems_have": [("t3_refused", T3_PLACEHOLDER)],
     "notes_have": [("t3_plain", T3_MISSING_PLAIN), ("t3_plain", T3_PLACEHOLDER)], "problems_lack": [("t3_plain", "t3_refs")],
     "compiled": lambda found: untagged_refused(found) + t3_missing(found)},
    {"id": "backport-check-passes-a-pinned-file-whose-criteria-the-plan-carries",
     "source": "fix round 5, item 7: the pin (FORMAT section 8's content_sha256, by path@pin and by --pins) matches, and "
               "the plan's acceptance criteria equal the deferred criteria item for item, whitespace normalized",
     "compiled": backport_pass},
    {"id": "backport-check-refuses-a-changed-criterion-and-a-wrong-pin",
     "source": "fix round 5, item 7: a criterion the plan does not carry, and a file whose content_sha256 differs from the "
               "pin, exit 2 naming the unit and the item",
     "compiled": backport_refused},
    {"id": "speed-at-most-with-max-or-a-high-percentile-passes-and-older-min-is-a-note",
     "source": "fix round 5, item 8: at_most with max or p95 passes, and an at_most min on a 0.7.0 WorkNode is a note",
     "problems_lack": [("at_most_max", "is at_most with"), ("bound_p95", "is at_most with"),
                       ("at_most_min_older", "is at_most with")],
     "notes_have": [("at_most_min_older", AT_MOST_MIN)]},
    {"id": "speed-at-most-with-min-or-a-low-percentile-is-refused",
     "source": "fix round 5, item 8: from 0.8.0, at_most with min or with a pN under 50 is refused",
     "problems_have": [("at_most_min", AT_MOST_MIN),
                       ("at_most_p05", f"{SPEED_OWNER} is at_most with p05_of_repeated_runs; an at-most percentile has N "
                                       "at least 50 (p95 for 95% of runs)")]},
    {"id": "assumption-keys-unique-pass-and-an-older-duplicate-is-a-note",
     "source": "fix round 5, item 9: distinct assumption keys pass, and a duplicate on a 0.7.0 WorkNode is a note",
     "problems_lack": [("keys_unique", "appears"), ("keys_twice_older", "appears")],
     "notes_have": [("keys_twice_older", KEY_TWICE)]},
    {"id": "assumption-key-twice-is-refused-from-0-8-0",
     "source": "fix round 5, item 9: a key held twice in one 0.8.0 WorkNode is refused",
     "problems_have": [("keys_twice", KEY_TWICE)]},
    {"id": "list-checks-names-the-runs-each-check-binds-on",
     "source": "fix round 5, item 11: check --list-checks has a binds-on column naming every run, --filled, --for-gate or "
               "--for-dispatch",
     "compiled": listing_runs},
    {"id": "list-checks-refuses-a-check-naming-an-unknown-run",
     "source": "fix round 5, item 11: a registry row whose run is none of the known runs is refused, naming the check",
     "compiled": listing_refused},
]
CARGO_CASES = [
    {"id": "setup-output-builds-under-cargo-check",
     "source": "fix round 5, item 3.4: cargo check --all-targets passes on the scratch crate setup wrote (only when cargo "
               "is on PATH)",
     "compiled": setup_cargo},
]

def load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("pm_worknode_compile_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PREREQ_REVERSED = ("WN-P-006: prerequisites ['WN-P-005', 'WN-P-001'] differ from the WorkGraph's order and "
                   "context.depends_outside_ids, which give ['WN-P-001', 'WN-P-005']")
PROVIDES_WRONG = ("WN-P-002: prerequisite WN-P-001 is recorded planned providing ['pub fn absent()'], but its file gives "
                  "planned providing ['pub fn store(record: Record) -> RecordId']")
OVERLAP_HELD = "write ['crates/zeta/src/store (holding crates/zeta/src/store/cache.rs)'] with no order between them"
CHILD_NOT_ON_BASE = f"WN-P-005: registers_in {ZETA_LIB}: 'mod child;' {NOT_ON_BASE}"
JOURNEY_CHANGED = f"WN-P-001: J-zeta fixture {ZETA_ROWS} changed since the WorkNode was made"
JOURNEY_MISSING = f"WN-P-001: J-zeta fixture {ZETA_ROWS} is missing"
NOT_CITABLE = "which is neither an indexed acceptance id of its source units nor the synthetic <unit>-A000 id"
CITED_FOREIGN = f"WN-P-001: WN-P-001-I01 cites ZE-005-A001, {NOT_CITABLE} of a source unit with none"
DEFERRED_STATUS = "WN-P-004: deferred units ['ZE-004'] without passing criteria but status draft"
DEFERRED_REFS = "WN-P-004: deferred units without their dac- blocker refs from the pinned deferral registry: ZE-004 (dac-ZE-004)"
EMPTY_NOTE = ("WN-P-001: saved request acceptance_criteria are empty; recompile writes them from the items, and this check "
              "validates the request with them rendered")
EMPTY_REFUSED = ("WN-P-001: saved request acceptance_criteria are empty; the hand-off runs refuse a WorkNode without them, "
                 "and recompile writes them from the items")
CRITERIA_DIFFER = ("WN-P-001: saved request acceptance_criteria differ from the acceptance items as this compiler renders "
                   "them; the managing step's recompile renders them again")
GAP_KEY_SCHEMA = r"^[^|\r\n]+(\|[^|\r\n]+){2,}(?!\n)$"


def r6_carried(found: dict[str, Any]) -> list[str]:
    problems = []
    for name, status in (("carried", "carried"), ("pinned", "carried_by_pinned_worknode")):
        receipt = found["eta"][name]["receipt"]
        entry = (receipt.get("context_only") or {}).get("ET-002", {})
        if receipt.get("status") != "pass" or entry.get("status") != status:
            problems.append(f"{name}: receipt {receipt.get('status')!r} with ET-002 {entry.get('status')!r}, expected pass "
                            f"with {status}")
    pinned = found["eta"]["pinned"]["receipt"]["context_only"]["ET-002"].get("carried_by_pinned_worknodes") or []
    if [entry.get("worknode_id") for entry in pinned] != ["WN-E-001"] or not all(entry.get("content_sha256") for entry in pinned):
        problems.append(f"the pinned carrier is not recorded with its content_sha256: {pinned!r}")
    return problems


def r6_uncarried(found: dict[str, Any]) -> list[str]:
    receipt = found["eta"]["bare"]["receipt"]
    problems = []
    if receipt.get("status") != "fail" or receipt.get("uncovered_requirements") != ["ET-002"]:
        problems.append(f"receipt {receipt.get('status')!r} with uncovered {receipt.get('uncovered_requirements')!r}, "
                        "expected fail with ET-002")
    code, lines = found["eta_cli"]["run"]
    if code != 2 or not found["eta_cli"]["written"]:
        problems.append(f"skeleton exits {code!r} with its receipt written {found['eta_cli']['written']!r}, expected 2 and True")
    if not any(line.startswith("uncovered: ET-002 has live requirements (Plans/Eta.md:L") and "ET-001" in line for line in lines):
        problems.append(f"skeleton prints no uncovered line naming ET-002's live requirement and ET-001: {lines[-3:]!r}")
    return problems


def eta_historical(found: dict[str, Any]) -> tuple[list[str], list[dict[str, Any]]]:
    made = found["eta"]["historical"]["made"]["WN-E-001"]
    return [unit for item in made["acceptance_items"] for unit in item["source_acceptance_unit_ids"]], made["findings"]


def r6_historical(found: dict[str, Any]) -> list[str]:
    cited, findings = eta_historical(found)
    gap = [finding for finding in findings if finding["finding_id"] == "F-WN-E-001-retired-ET-003-A001"]
    problems = ["the historical criterion ET-003-A001 became an item"] if "ET-003-A001" in cited else []
    if [(finding.get("kind"), finding.get("disposition")) for finding in gap] != [("unsettled_detail", "open_gap")]:
        problems.append(f"no open_gap lists the historical criterion ET-003-A001: {findings!r}")
    return problems


def r6_live_criterion(found: dict[str, Any]) -> list[str]:
    cited, _ = eta_historical(found)
    return [] if "ET-003-A002" in cited else [f"the live criterion ET-003-A002 maps to no item: {cited!r}"]


def shares_holding(found: dict[str, Any], unit_id: str) -> dict[str, dict[str, Any]]:
    return {worknode_id: made for worknode_id, made in found["eta"]["shares"]["made"].items()
            if any(source.startswith(f"{unit_id}-A") for item in made["acceptance_items"]
                   for source in item["source_acceptance_unit_ids"])}


def r6_shares_named(found: dict[str, Any]) -> list[str]:
    holding = shares_holding(found, "TH-001")
    actions = [item["action"] for made in holding.values() for item in made["acceptance_items"]]
    problems = [] if len(holding) == 2 else [f"TH-001 is held by {sorted(holding)}, not a static and a native WorkNode"]
    wanted = {"static": "The Theta row checker covers the Theta rows through scripts/pm-theta-rows-check.py.",
              "native": "Native Theta row handling is required and NOT_RUN; static models do not prove it."}
    for role, share in wanted.items():
        if not any(f"builds the {role} share of TH-001-A001, as Plans/Theta.md:L" in action and share in action
                   for action in actions):
            problems.append(f"no item names TH-001's {role} share from its own text: {actions!r}")
    gaps = [finding["finding_id"] for made in holding.values() for finding in made["findings"]
            if "-shares-TH-001" in finding["finding_id"]]
    return problems + ([f"named shares still raised a gap: {gaps!r}"] if gaps else [])


def r6_shares_unnamed(found: dict[str, Any]) -> list[str]:
    holding = shares_holding(found, "TH-002")
    problems = [] if len(holding) == 2 else [f"TH-002 is held by {sorted(holding)}, not a static and a native WorkNode"]
    for worknode_id, made in sorted(holding.items()):
        gaps = [(finding["kind"], finding["disposition"]) for finding in made["findings"]
                if finding["finding_id"] == f"F-{worknode_id}-shares-TH-002"
                and finding["text"].startswith("Split without named shares: TH-002")]
        if gaps != [("unsettled_detail", "open_gap")]:
            problems.append(f"{worknode_id} raises no open_gap for TH-002's unnamed shares: {made['findings']!r}")
        guessed = [item["action"] for item in made["acceptance_items"] if "share of TH-002" in item["action"]]
        if guessed:
            problems.append(f"{worknode_id} guesses a split for TH-002: {guessed!r}")
    return problems


def pointer_packet(found: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
    made = found["eta"]["pointer"]["made"]["WN-E-001"]
    return found["eta"]["pointer"]["packets"]["WN-E-001"], made["findings"]


def r6_pointer_current(found: dict[str, Any]) -> list[str]:
    packet, findings = pointer_packet(found)
    problems = []
    if "| `cmd.kappa.stop` | Stop must cancel the run | `route.stop.v1` |" not in packet:
        problems.append("the pointed cmd.kappa.stop row is cut from the packet")
    if ("Current owner text for `cmd.kappa.stop`, where Plans/Kappa_Catalog.md:L10 leads through KA-002: KA-002, "
            "Plans/Kappa_Design.md:L") not in packet or "Stop routes to `route.stop.v2` and cancels the run." not in packet:
        problems.append("the cmd.kappa.stop row shows no current owner text from KA-002")
    gaps = [finding["text"] for finding in findings if "Named owner text marked as history: Plans/Kappa_Catalog.md:L7" in
            finding["text"]]
    return problems + ([f"a resolved pointer still raised a gap: {gaps!r}"] if gaps else [])


def r6_pointer_unresolved(found: dict[str, Any]) -> list[str]:
    packet, findings = pointer_packet(found)
    problems = []
    if "| `cmd.kappa.send` | Send must queue the draft | `route.send.v1` |" not in packet:
        problems.append("the unresolved cmd.kappa.send row is cut from the packet")
    if "No current owner text: the compiler cannot resolve where that note leads for L8; an open_gap asks" not in packet:
        problems.append("the cmd.kappa.send row has no unresolved-pointer marker")
    gaps = [(finding["kind"], finding["disposition"]) for finding in findings
            if finding["text"].startswith("Named owner text marked as history: Plans/Kappa_Catalog.md:L8 ")]
    if gaps != [("unsettled_detail", "open_gap")]:
        problems.append(f"no open_gap names the unresolved row L8: {findings!r}")
    return problems


def body_packet(found: dict[str, Any], unit_id: str) -> tuple[str, list[dict[str, Any]]]:
    compiled = found["eta"]["body"]
    for worknode_id, packet in compiled["packets"].items():
        if f"### {unit_id} (" in packet:
            return packet, compiled["made"][worknode_id]["findings"]
    return "", []


def r6_body_marked(found: dict[str, Any]) -> list[str]:
    packet, findings = body_packet(found, "LA-001")
    problems = [f"no marked row: {row}" for row in ("[history] | Open | `cmd.lambda.open_old` |",
                                                   "[history] | Close | `cmd.lambda.close_old` |") if row not in packet]
    if "History, not binding, marked in place with [history]: Plans/Lambda.md:L15-L16, retired by a nearby note" not in packet:
        problems.append("the retired rows of LA-001's own text carry no history line naming them")
    if "No current owner text: the compiler cannot resolve where that note leads for L15" not in packet:
        problems.append("the retired row L15 shows no unresolved-pointer marker")
    gaps = [(finding["kind"], finding["disposition"]) for finding in findings
            if finding["text"].startswith("Lineage mark: LA-001 has text marked in place as history, with nothing cut:")
            and "Plans/Lambda.md:L15-L16" in finding["text"]]
    if gaps != [("unsettled_detail", "open_gap")]:
        problems.append(f"no open_gap names LA-001's marked rows: {findings!r}")
    return problems


def r6_body_live(found: dict[str, Any]) -> list[str]:
    packet, findings = body_packet(found, "LA-002")
    problems = [] if "| Open | `cmd.lambda.open` |\n| Close | `cmd.lambda.close` |" in packet else [
        "LA-002's live table is not shown whole"]
    block = packet.split("### LA-002 (", 1)[-1].split("\n### ", 1)[0]
    if "[history]" in block or "History, not binding" in block:
        problems.append("LA-002's live table is marked as history")
    gaps = [finding["text"] for finding in findings if "LA-002" in finding["text"] and "Lineage" in finding["text"]]
    return problems + ([f"a live table raised a lineage gap: {gaps!r}"] if gaps else [])


def r6_lookup(found: dict[str, Any]) -> list[str]:
    code, lines = found["eta_lookup"]
    wanted = ["- ET-003-A001 (retired): Historical preparation snapshot (2026-10-01): exports were queued for a nightly job.",
              "- ET-003-A002: An Eta export writes one file."]
    return [f"lookup ET-003 lacks {line!r}: {lines!r}" for line in wanted if line not in lines] + (
        [] if code == 0 else [f"lookup exits {code!r}"])


def classified(results: list[tuple[str, str | None, list[str], str, list[dict[str, Any]]]],
               start: str) -> list[tuple[str, str | None, list[str]]]:
    return [(raw, kept, marks) for raw, kept, marks, _, _ in results if raw.startswith(start)]


def r6_column_history(found: dict[str, Any]) -> list[str]:
    problems = []
    for command in ("cmd.chat.stop", "cmd.chat.send"):
        rows = classified(found["column"], f"| Command | Meaning | Old route | | `{command}`")
        if len(rows) != 1:
            problems.append(f"{len(rows)} rows for {command}")
            continue
        raw, kept, marks = rows[0]
        if kept != raw:
            problems.append(f"the {command} row is cut: {kept!r}")
        if not any("Old route column is history under" in mark and "DL-333" in mark for mark in marks):
            problems.append(f"the {command} row is not marked as history: {marks!r}")
    return problems


def r6_column_live(found: dict[str, Any]) -> list[str]:
    rows = classified(found["column"], "| Command | Meaning | Route | | `cmd.chat.open`")
    if len(rows) != 1:
        return [f"{len(rows)} rows for cmd.chat.open"]
    raw, kept, marks = rows[0]
    return [] if kept == raw and not marks else [f"the live cmd.chat.open row is cut or marked: {kept!r} {marks!r}"]


def r6_amended(found: dict[str, Any]) -> list[str]:
    rows = classified(found["amended"], "- The drawer must route every alert")
    if len(rows) != 1:
        return [f"{len(rows)} passages for the routed rule"]
    raw, kept, marks = rows[0]
    problems = [] if kept == raw else [f"the amended rule is cut: {kept!r}"]
    if not any(mark.startswith("Marked as history in place by") and "DL-410" in mark for mark in marks):
        problems.append(f"the amended rule is not marked as history: {marks!r}")
    return problems


def r6_amended_live(found: dict[str, Any]) -> list[str]:
    rows = classified(found["amended"], "- The drawer must keep one draft")
    if len(rows) != 1:
        return [f"{len(rows)} passages for the draft rule"]
    raw, kept, marks = rows[0]
    return [] if kept == raw and not marks else [f"the live draft rule is cut or marked: {kept!r} {marks!r}"]


def r6_overlap_edge(found: dict[str, Any]) -> list[str]:
    result = found["r6_overlap_recompile"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    edges = [(edge["worknode_id"], edge["depends_on"]) for edge in result["receipt"]["edges_added"]]
    return [] if edges == [("WN-P-003", "WN-P-001")] else [f"recompile added edges {edges!r}, expected WN-P-003 after WN-P-001"]


def r6_regroup_fits(found: dict[str, Any]) -> list[str]:
    receipt = found["r6_regroup"]
    entry = found["r6_regroup_file"]["unit_parts"][0]["leftovers"][0]
    problems = []
    if receipt.get("status") != "pass" or receipt.get("leftover_unresolved"):
        problems.append(f"receipt {receipt.get('status')!r} with unresolved {receipt.get('leftover_unresolved')!r}")
    if (entry["worknode_id"], entry["wake"]) != ("WN-P-003", [{"kind": "dependency_landed", "ref": "WN-P-003"}]):
        problems.append(f"the WN-C-030 entry was not moved to WN-P-003: {entry!r}")
    return problems


def r6_regroup_dangling(found: dict[str, Any]) -> list[str]:
    receipt = found["receipt_a"]
    problems = []
    if receipt.get("status") != "fail" or [entry["acceptance_unit_id"] for entry in receipt.get("leftover_unresolved", [])] != [
            "ZE-099-A001"]:
        problems.append(f"receipt {receipt.get('status')!r} with unresolved {receipt.get('leftover_unresolved')!r}, expected "
                        "fail on ZE-099-A001")
    code, lines = found["r6_regroup_cli"]
    if code != 1 or not any("--update-leftovers needs --workgraph" in line for line in lines):
        problems.append(f"skeleton --update-leftovers without --workgraph exits {code!r}: {lines[-2:]!r}")
    return problems


def r6_setup_child(found: dict[str, Any]) -> list[str]:
    result = found["r6_setup_child"]
    code, lines = result["run"]
    if code != 0 or result["tree"].get("crates/zeta/src/child.rs") != "":
        return [f"setup exits {code!r} and child.rs is {result['tree'].get('crates/zeta/src/child.rs')!r}: {lines!r}"]
    return []


def r6_setup_form(found: dict[str, Any]) -> list[str]:
    result = found["r6_setup_form"]
    code, lines = result["run"]
    if code != 2 or not result["unchanged"] or not any("declares module child in another form" in line for line in lines):
        return [f"setup exits {code!r}, base unchanged {result['unchanged']!r}: {lines!r}"]
    return []


def r6_setup_chain(found: dict[str, Any]) -> list[str]:
    result = found["r6_setup_chain"]
    code, lines = result["run"]
    if code != 0 or "pub mod alpha;" not in result["tree"].get(ZETA_LIB, ""):
        return [f"setup exits {code!r} with lib.rs {result['tree'].get(ZETA_LIB)!r}: {lines!r}"]
    return []


def r6_setup_paths(found: dict[str, Any]) -> list[str]:
    result = found["r6_setup_paths"]
    code, lines = result["run"]
    problems = [] if code == 2 and result["unchanged"] else [f"setup exits {code!r}, base unchanged {result['unchanged']!r}"]
    for text in (BOTH_LISTS, "WN-P-004: crates/zeta/tests/all/main.rs is a test program's root"):
        if not any(line.startswith(text) for line in lines):
            problems.append(f"setup prints no line starting {text!r}: {lines!r}")
    return problems


def r6_setup_attr(found: dict[str, Any]) -> list[str]:
    result = found["r6_setup_attr"]
    code, lines = result["run"]
    lib = result["tree"].get(ZETA_LIB, "")
    if code != 0 or "#[cfg(any())]\nmod z;\n" not in lib or "mod a;\n" not in lib or "crates/zeta/src/a.rs" not in result["tree"]:
        return [f"setup exits {code!r} with lib.rs {lib!r}: {lines!r}"]
    return []


def r6_setup_attr_cargo(found: dict[str, Any]) -> list[str]:
    code, stderr = found.get("r6_setup_attr_cargo", (None, "cargo check did not run"))
    return [] if code == 0 else [f"cargo check of the set-up base exits {code!r}: {stderr}"]


def brief_lacks(brief: str, texts: list[str], name: str) -> list[str]:
    return [f"the {name} brief lacks {text!r}" for text in texts if text not in brief]


def r6_brief_gated(found: dict[str, Any]) -> list[str]:
    agent, storage = found["t3_keys"]["agent"], found["t3_keys"]["storage"]
    return brief_lacks(found["r6_brief_gated"], [
        "## 6. Prerequisites: what earlier WorkNodes provide", "- WN-P-001 (planned; its interface is not drafted yet)",
        "## 7. T3 areas (pm-build-coord's T3 tags, sha256", "## T3 references (t3_refs)", f"- `{agent}`", f"- `{storage}`",
        "Each key names a T3 reference by its area and digest", "Cover each failure case a reference lists"], "gated")


def r6_brief_contract(found: dict[str, Any]) -> list[str]:
    return brief_lacks(found["r6_brief_contract"], [
        "## 6. Prerequisites", "- WN-P-001 (planned; its interface: pub fn store(record: Record) -> RecordId)",
        "## 7. T3 areas", f"- `{T3_CONTRACT_ONLY}`",
        "Every T3-tagged unit here is contract-only: this WorkNode writes contract code only, so no T3 reference applies."],
        "contract-only")


def r6_brief_details(found: dict[str, Any]) -> list[str]:
    return brief_lacks(found["r6_brief_screen"], [
        "## Screen (pmconcept7)", "- Screen: scr-zeta-status, concept revision 2c75c301ff",
        "- Source page: Concepts/PMConcept7.html", "- Theme: Basic Dark; window 1280x720", "- Test data: fixed"], "screen") + \
        brief_lacks(found["r6_brief_speed"], [
            'Speed budget: 1 s, at most, by the max of 20 runs on a quiet host; source ZE-001: "Opening a store takes under 1 s."',
            "## Journeys (whole flows across WorkNodes; write each check first, as for an item)",
            "### J-zeta (WorkNodes WN-P-002)"], "speed")


def r6_brief_leaves_out(found: dict[str, Any]) -> list[str]:
    problems = [] if "## 5. Exact tokens" in found["r6_packet_gated"] else ["the gated packet has no section 5 to leave out"]
    for name in ("r6_brief_gated", "r6_brief_contract", "r6_brief_plain"):
        if "## 5. Exact tokens" in found[name]:
            problems.append(f"{name} carries the packet's section 5")
    plain = found["r6_brief_plain"]
    for heading in ("## T3 references", "## Screen (pmconcept7)", "## Journeys"):
        if heading in plain:
            problems.append(f"the plain brief shows an empty {heading!r} section")
    if not found["r6_plain_prerequisites"] and "## 6. Prerequisites" in plain:
        problems.append("the plain brief shows a prerequisites section with no prerequisite")
    return problems


def r6_backport_current(found: dict[str, Any]) -> list[str]:
    return [f"backport-check exits {code!r} or names a stale index: {lines!r}" for code, lines in found["bp_pass"]["runs"]
            if code != 0 or any("disagrees with the plan text" in line for line in lines)]


def r6_backport_stale(found: dict[str, Any]) -> list[str]:
    code, lines = found["r6_backport_stale"]
    if code != 2 or not any(line.startswith("WN-P-004: ZE-004: the plan index disagrees with the plan text at "
                                            "Plans/Zeta.md:L") for line in lines):
        return [f"backport-check on a stale index exits {code!r}: {lines!r}"]
    return []


def r6_numbers_fit(found: dict[str, Any]) -> list[str]:
    wanted = [f"WN-P-{number}" for number in range(994, 1000)]
    return [] if found["r6_numbers_fit"] == wanted else [f"wrote {found['r6_numbers_fit']!r}, expected {wanted!r}"]


def r6_numbers_refused(found: dict[str, Any]) -> list[str]:
    problems = []
    text = found["r6_numbers"] or ""
    if "set P would get 6 WorkNodes, numbered up to 1000" not in text or "no file was written" not in text:
        problems.append(f"a set numbered past 999 is not refused: {found['r6_numbers']!r}")
    if found["r6_numbers_written"]:
        problems.append("the refused scope wrote its out folder")
    code, lines = found["r6_numbers_cli"]
    if code != 2 or not any(line.startswith("skeleton refused: set P would get 6 WorkNodes") for line in lines):
        problems.append(f"skeleton exits {code!r} on a set past 999: {lines[-2:]!r}")
    return problems


def r6_t3_gate_pass(found: dict[str, Any]) -> list[str]:
    code, lines = found["r6_gate_t3"]
    receipt = receipt_line(lines, "gate receipt") or {}
    areas = (receipt.get("t3_refs") or {}).get("areas", {})
    problems = [f"the gate refuses a live key: {line!r}" for line in lines if line.startswith("WN-P-002: t3_refs")]
    for area, key in (("agent-runtime", found["t3_keys"]["agent"]), ("storage", found["t3_keys"]["storage"])):
        if ((areas.get(area) or {}).get("digest") or "")[:16] != key.split("@")[1]:
            problems.append(f"the gate receipt records {area} as {areas.get(area)!r}, expected the digest of {key}")
    return problems


def r6_t3_gate_refused(found: dict[str, Any]) -> list[str]:
    checks = found["checks"]
    digest = found["t3_keys"]["agent"].split("@")[1]
    wanted = [("r6_t3_stale", f"WN-P-001: t3_refs key t3:agent-runtime@{'0' * 16} no longer matches its reference "),
              ("r6_t3_bare", f"WN-P-001: t3_refs key t3:agent-runtime carries no digest; its reference's is {digest}, and "
                             "recompile refreshes the key"),
              ("r6_t3_absent", "WN-P-001: t3_refs key t3:sweep@0123456789abcdef names T3 area sweep, which has no reference at ")]
    problems = [f"{name}: no problem starts {text!r}: {checks[name][0]!r}" for name, text in wanted
                if not any(line.startswith(text) for line in checks[name][0])]
    plain_problems, plain_notes = checks["r6_t3_plain"]
    if any("t3_refs" in line for line in plain_problems) or not any("no longer matches its reference" in line
                                                                    for line in plain_notes):
        problems.append(f"a plain run does not print a stale key as a note: {plain_problems!r} {plain_notes!r}")
    for run, (code, lines) in zip(("--for-gate", "--for-dispatch"), found["gate_cli"][2:4]):
        if code != 2 or not any("need --t3-refs-root" in line for line in lines):
            problems.append(f"check {run} without --t3-refs-root exits {code!r}: {lines[-1:]!r}")
    return problems


def r6_t3_skeleton_waits(found: dict[str, Any]) -> list[str]:
    problems = []
    for name in ("P", "S4"):
        entry = found["r6_t3_skeleton"][name]
        code, lines = entry["run"]
        worknode = f"WN-{name}-002"
        if code != 2 or "compile-receipt.json" not in entry["written"] or f"{worknode}.json" not in entry["written"]:
            problems.append(f"set {name}: skeleton exits {code!r} and writes {entry['written']!r}")
        if (entry["receipt"] or {}).get("status") != "fail":
            problems.append(f"set {name}: receipt {(entry['receipt'] or {}).get('status')!r}, expected fail")
        if not any(line.startswith(f"{worknode}: ZE-002 is contract-candidate in T3 area storage, which has no reference at")
                   and "built set" in line for line in lines):
            problems.append(f"set {name}: skeleton names no waiting unit: {lines[-3:]!r}")
    return problems


def r6_t3_skeleton_early(found: dict[str, Any]) -> list[str]:
    entry = found["r6_t3_skeleton"]["C"]
    code, lines = entry["run"]
    problems = [] if code == 0 and (entry["receipt"] or {}).get("status") == "pass" else [
        f"set C: skeleton exits {code!r} with receipt {(entry['receipt'] or {}).get('status')!r}"]
    if not any(line.startswith("note: WN-C-002: ZE-002 is contract-candidate in T3 area storage")
               and "its key is t3:storage with no digest until the reference exists" in line for line in lines):
        problems.append(f"set C: skeleton prints no note for the waiting unit: {lines[-3:]!r}")
    return problems


def r6_pending_ready(found: dict[str, Any]) -> list[str]:
    entry = found["r6_pending"]["ready"]
    wanted = [found["r6_pending"]["screens_key"]]
    if entry["receipt"].get("status") != "pass" or entry["refs"] != wanted:
        return [f"a pending unit with its reference: receipt {entry['receipt'].get('status')!r}, t3_refs {entry['refs']!r}, "
                f"expected pass and {wanted!r}"]
    return []


def r6_pending_waits(found: dict[str, Any]) -> list[str]:
    problems = []
    for name, status in (("waiting", "fail"), ("early", "pass")):
        entry = found["r6_pending"][name]
        waits = [(item["unit_id"], item["state"], item["area"]) for item in entry["receipt"].get("t3_waiting") or []]
        if entry["receipt"].get("status") != status or ("ZE-003", "pending", "screens") not in waits or entry["refs"] != [
                "t3:screens"]:
            problems.append(f"{name}: receipt {entry['receipt'].get('status')!r}, waiting {waits!r}, t3_refs {entry['refs']!r}; "
                            f"expected {status}, ZE-003 pending in screens, and t3:screens")
    return problems


def r6_recipe(found: dict[str, Any]) -> list[str]:
    recipe = found["r6_recipe"]
    problems = [f"the {name} folder's digest is {recipe[name]!r}, not {FABLE_DIGEST}" for name in ("plain", "dotted")
                if recipe[name] != FABLE_DIGEST]
    if recipe["key"] != "t3:T3ISO@ea3da91ec5ad3a47" or recipe["trouble"]:
        problems.append(f"the key is {recipe['key']!r} with trouble {recipe['trouble']!r}")
    if recipe["nested"] in (FABLE_DIGEST, None) or recipe["nested"] != recipe["nested_wanted"]:
        problems.append(f"a file in a subfolder gives {recipe['nested']!r}, expected {recipe['nested_wanted']!r}")
    return problems


def refused_reference(found: dict[str, Any], name: str, why: str) -> list[str]:
    entry = found["r6_refused_refs"][name]
    receipt = entry["receipt"]
    problems = []
    if receipt.get("status") != "fail" or not any(item.get("area") == "storage" and why in (item.get("why") or "")
                                                  for item in receipt.get("t3_refused") or []):
        problems.append(f"{name}: the set C receipt is {receipt.get('status')!r} with t3_refused {receipt.get('t3_refused')!r}")
    held = found["checks"][f"r6_refused_{name}"][0]
    if not any(line.startswith("WN-P-002: t3_refs: T3 area storage's reference at ") and why in line for line in held):
        problems.append(f"{name}: a plain check does not refuse the key: {held!r}")
    refusal = entry["recompile"]
    if refusal["code"] != 2 or not refusal["unchanged"] or not any(why in line for line in refusal["lines"]):
        problems.append(f"{name}: recompile exits {refusal['code']!r}: {refusal['lines']!r}")
    return problems


def r6_refs_linked(found: dict[str, Any]) -> list[str]:
    return refused_reference(found, "linked", "link.md is a symbolic link")


def r6_refs_root_linked(found: dict[str, Any]) -> list[str]:
    return refused_reference(found, "root_linked", "t3refs is a symbolic link")


def r6_refs_unreadable(found: dict[str, Any]) -> list[str]:
    if found["r6_refused_refs"]["readable_as_locked"]:
        return ["this user can read a file with mode 000 (root?), so the unreadable reference cannot be made"]
    return refused_reference(found, "unreadable", "cases/expiry.md cannot be read (PermissionError)")


def membership_gaps(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {finding["finding_id"]: finding for finding in document.get("findings", [])
            if MEMBERSHIP_KEY in finding["finding_id"]}


def t3_gaps(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    prefix = f"F-{document['worknode_id']}-t3-"
    return {finding["finding_id"]: finding for finding in document.get("findings", []) if finding["finding_id"].startswith(prefix)}


def r6_rc_t3(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_t3"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    agent, storage = found["t3_keys"]["agent"], found["t3_keys"]["storage"]
    agent_digest, storage_digest = agent.split("@")[1], storage.split("@")[1]
    after = result["after"]
    problems = [f"{worknode_id} t3_refs {after[worknode_id].get('t3_refs')!r}, expected {[agent, storage]!r}"
                for worknode_id in ("WN-P-002", "WN-P-001") if after[worknode_id].get("t3_refs") != [agent, storage]]
    wanted = {"WN-P-002": {f"F-WN-P-002-t3-agent-runtime-none-{agent_digest}": ("ZE-002", "before: none"),
                           f"F-WN-P-002-t3-storage-{'0' * 16}-{storage_digest}": ("ZE-002", f"before: {'0' * 16}")},
              "WN-P-001": {f"F-WN-P-001-t3-storage-none-{storage_digest}": ("ZE-001", "before: none")}}
    for worknode_id, gaps in wanted.items():
        held = t3_gaps(after[worknode_id])
        if sorted(held) != sorted(gaps):
            problems.append(f"{worknode_id} T3 gaps {sorted(held)!r}, expected {sorted(gaps)!r}")
            continue
        for finding_id, (unit_id, before) in gaps.items():
            finding = held[finding_id]
            if (finding["kind"], finding["disposition"], finding["plan_unit_id"]) != ("unsettled_detail", "open_gap", unit_id) \
                    or before not in finding["text"] or "gap key " not in finding["text"]:
                problems.append(f"{finding_id}: {finding!r}")
    problems += [problem for worknode_id in wanted for problem in gap_key_problems(t3_gaps(after[worknode_id]))]
    receipt = result["receipt"] or {}
    if (receipt.get("t3_tags") or {}).get("sha256") != found["hashes"]["tags"]:
        problems.append(f"the recompile receipt's t3_tags is {receipt.get('t3_tags')!r}")
    areas = (receipt.get("t3_refs") or {}).get("areas", {})
    if ((areas.get("storage") or {}).get("digest") or "")[:16] != storage_digest:
        problems.append(f"the recompile receipt's t3_refs is {receipt.get('t3_refs')!r}")
    return problems


def gap_key_problems(findings: dict[str, dict[str, Any]]) -> list[str]:
    problems = []
    for finding_id, finding in sorted(findings.items()):
        key = finding["text"].split("gap key ", 1)[-1].removesuffix(".")
        if "gap key " not in finding["text"] or not re.search(GAP_KEY_SCHEMA, key):
            problems.append(f"{finding_id}: gap key {key!r} does not match the schema's gap_key pattern")
    return problems


def r6_rc_t3_early(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_t3_early"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    agent = found["t3_keys"]["agent"]
    after = result["after"]["WN-P-001"]
    problems = [] if after.get("t3_refs") == [agent] else [f"t3_refs {after.get('t3_refs')!r}, expected {[agent]!r}"]
    held = t3_gaps(after)
    wanted = f"F-WN-P-001-t3-agent-runtime-none-{agent.split('@')[1]}"
    if sorted(held) != [wanted]:
        return problems + [f"T3 gaps {sorted(held)!r}, expected {[wanted]!r}"]
    finding = held[wanted]
    if (finding["kind"], finding["disposition"], finding["plan_unit_id"]) != ("unsettled_detail", "open_gap", "ZE-001") \
            or "(before: none)" not in finding["text"]:
        problems.append(f"{wanted}: {finding!r}")
    return problems + gap_key_problems(held)


def r6_rc_t3_again(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_t3_again"]
    if result["code"] != 0 or result["after"] != result["before"] or any(
            entry["changes"] for entry in (result["receipt"] or {}).get("files", [])):
        return [f"a second recompile with no digest moved exits {result['code']!r}: {result['lines']!r}"]
    return []


def r6_rc_t3_refused(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_t3_refused"]
    if result["code"] != 2 or not result["unchanged"] or not any(
            "recompile refused: WN-P-001: t3_refs key t3:sweep names T3 area sweep, which has no reference at" in line
            for line in result["lines"]):
        return [f"recompile with a key lacking its reference exits {result['code']!r}: {result['lines']!r}"]
    return []


def r6_rc_criteria_only(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_criteria_only"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    request = result["after"]["WN-P-004"]["request"]
    problems = [] if (request["status"], request["blocker_refs"]) == ("request_draft", []) else [
        f"recompile wrote status {request['status']!r} and blocker_refs {request['blocker_refs']!r}"]
    if not request["acceptance_criteria"]:
        problems.append("recompile left the saved criteria empty")
    changes = result["receipt"]["files"][0]["changes"]
    if changes != ["saved criteria rendered again"]:
        problems.append(f"recompile changes {changes!r}")
    return problems


def r6_rc_generation(found: dict[str, Any]) -> list[str]:
    result = found["r6_rc_generation"]
    if result["code"] != 0:
        return [f"recompile exits {result['code']!r}: {result['lines']!r}"]
    after = result["after"]
    problems = []
    for worknode_id, generation in (("WN-P-001", 3), ("WN-P-003", 2), ("WN-P-005", None)):
        if after[worknode_id].get("generation") != generation:
            problems.append(f"{worknode_id} generation {after[worknode_id].get('generation')!r}, expected {generation!r}")
    moved = [(entry["worknode_id"], entry["from"], entry["to"]) for entry in result["receipt"].get("generations") or []]
    if moved != [("WN-P-001", 2, 3)]:
        problems.append(f"the receipt lists generations {moved!r}")
    return problems


ROUND6_CASES = [
    {"id": "context-only-unit-carried-by-a-scope-worknode-or-a-pinned-one-passes",
     "source": "round 6, H1: a context-only unit with live requirements passes when a WorkNode of the scope renders it, or a "
               "WorkNode given with --worknodes carries it in its packet (pinned by content_sha256)",
     "compiled": r6_carried},
    {"id": "context-only-unit-with-only-a-related-unit-outside-the-scope-fails-and-exits-2",
     "source": "round 6, H1 (refused before): a related build unit outside the selection is no carrier; the receipt fails, "
               "skeleton prints the live requirement's line and exits 2 with its outputs written",
     "compiled": r6_uncarried},
    {"id": "historical-criterion-becomes-no-item-and-an-open-gap",
     "source": "round 6, H2, and steer 1, item 7: a criterion labelled historical maps to no item and is listed as an "
               "open_gap for the managing AI to confirm",
     "compiled": r6_historical},
    {"id": "live-criterion-beside-a-historical-one-stays-an-item",
     "source": "round 6, H2: the unit's live criterion still gets its item",
     "compiled": r6_live_criterion},
    {"id": "lookup-marks-a-retired-criterion-and-leaves-a-live-one-plain",
     "source": "round 6, steer 2, item 6 (W7): lookup prints (retired) beside a criterion the compiler retires",
     "compiled": r6_lookup},
    {"id": "column-pointer-marks-each-row-of-the-table-above-and-cuts-nothing",
     "source": "round 6, H3: \"the Old route column above is history\" marks every row of the table above as history in "
               "place, and cuts nothing",
     "compiled": r6_column_history},
    {"id": "column-pointer-leaves-a-table-in-another-section-unmarked",
     "source": "round 6, H3: a table in another section stays live",
     "compiled": r6_column_live},
    {"id": "amended-no-longer-headline-marks-the-old-rule-in-place",
     "source": "round 6, H4: \"Amended ... the legacy toast queue no longer routes alerts\" marks the rule it withdraws, "
               "in place",
     "compiled": r6_amended},
    {"id": "rule-the-amendment-does-not-name-stays-unmarked",
     "source": "round 6, H4: a rule the amendment does not touch stays live and unmarked",
     "compiled": r6_amended_live},
    {"id": "split-unit-with-named-shares-gives-each-worknode-its-share",
     "source": "round 6, H2 (F-150-A001): a unit built by a static checker WorkNode and an adoption-gated native WorkNode "
               "whose own text names both shares gives each item its share, quoted from the text, and no gap",
     "compiled": r6_shares_named},
    {"id": "split-unit-with-no-named-shares-raises-an-open-gap-and-guesses-nothing",
     "source": "round 6, H2 (refused side): where the unit's text names no shares, each WorkNode holding it gets an open_gap "
               "and no item claims a share",
     "compiled": r6_shares_unnamed},
    {"id": "pointed-row-renders-marked-with-the-current-owner-text",
     "source": "round 6, H3 (WN-D-154): a row a column pointer marks stays in the packet, marked, with the current owner text "
               "the pointer leads to (KA-002, as ACD-639 through UCC-230), and no gap",
     "compiled": r6_pointer_current},
    {"id": "retired-rows-in-a-units-own-text-are-marked-in-place-with-an-open-gap",
     "source": "round 6, H3, found by the class measure (UCC-170, UI_Command_Catalog.md:L17657-L17667): rows the passage "
               "classifier retires inside a source unit's own section text are marked [history] in place, cut nothing, show "
               "the pointer's current owner or its unresolved marker, and raise a lineage open_gap",
     "compiled": r6_body_marked},
    {"id": "live-table-in-a-units-own-text-stays-unmarked",
     "source": "round 6, H3 control: a live table in a unit's own section text is shown whole, with no mark and no gap",
     "compiled": r6_body_live},
    {"id": "unresolved-pointer-row-gets-the-marker-and-an-open-gap",
     "source": "round 6, H3 (refused side): a row whose pointer the compiler cannot resolve keeps the marker, shows no "
               "current owner text and gets an open_gap, never the old row as binding text",
     "compiled": r6_pointer_unresolved},
    {"id": "prerequisites-in-the-workgraph-order-pass",
     "source": "round 6, M2: prerequisites listed in the order the files' ordering gives pass",
     "problems_lack": [("r6_prereq_ordered", "differ from the WorkGraph's order")]},
    {"id": "prerequisites-out-of-order-are-refused",
     "source": "round 6, M2: the same prerequisites reversed are refused (order, not a set)",
     "problems_have": [("r6_prereq_reversed", PREREQ_REVERSED)]},
    {"id": "provides-matching-a-worknodes-file-passes",
     "source": "round 6, M2: a prerequisite given with --worknodes whose interface the entry records passes",
     "problems_lack": [("r6_provides_right", "prerequisite WN-P-001 is recorded")]},
    {"id": "provides-differing-from-a-worknodes-file-is-refused",
     "source": "round 6, M2: provides that differ from the --worknodes file's interface are refused",
     "problems_have": [("r6_provides_wrong", PROVIDES_WRONG)]},
    {"id": "folder-and-a-file-inside-it-ordered-pass",
     "source": "round 6, M3: a folder and a file inside it, written by ordered WorkNodes, pass",
     "problems_lack": [("r6_overlap_ordered", "no order between them")]},
    {"id": "folder-and-a-file-inside-it-unordered-are-refused-and-recompile-orders-them",
     "source": "round 6, M3: a folder and a file inside it overlap by path components; unordered they are refused, and "
               "recompile adds the edge",
     "problems_hold": [("r6_overlap_unordered", OVERLAP_HELD)], "compiled": r6_overlap_edge},
    {"id": "regroup-of-an-old-graph-id-updates-it-and-passes",
     "source": "round 6, M4: a leftover naming WN-C-030, which the old WorkGraph regrouped, moves to WN-P-003 and the "
               "receipt passes",
     "compiled": r6_regroup_fits},
    {"id": "regroup-left-dangling-fails-the-receipt-and-needs-the-workgraph",
     "source": "round 6, M4: a leftover the regroup leaves dangling fails the receipt, and --update-leftovers without "
               "--workgraph exits 1",
     "compiled": r6_regroup_dangling},
    {"id": "registers-in-base-exact-entry-passes-and-setup-makes-its-module-file",
     "source": "round 6, M5: the whole top-level declaration on the base passes dispatch, and setup creates the declared "
               "module file the base lacks",
     "problems_lack": [("r6_entry_exact", "'mod child;' is not on the base")], "compiled": r6_setup_child},
    {"id": "registers-in-base-other-declaration-is-refused-by-dispatch-and-setup",
     "source": "round 6, M5: #[cfg(test)] mod child; or an indented mod child; inside an inline module is not the entry "
               "mod child;",
     "problems_have": [("r6_entry_cfg", CHILD_NOT_ON_BASE), ("r6_entry_nested", CHILD_NOT_ON_BASE)],
     "compiled": r6_setup_form},
    {"id": "setup-accepts-a-path-a-prerequisite-adds",
     "source": "round 6, M6: B writes the file its prerequisite A adds and registers; setup counts A's path, as the gate does",
     "compiled": r6_setup_chain},
    {"id": "setup-refuses-both-lists-and-a-test-root-before-writing",
     "source": "round 6, M6: setup runs the gate's both-lists and test-root checks, and writes nothing",
     "compiled": r6_setup_paths},
    {"id": "setup-keeps-an-attribute-with-its-declaration",
     "source": "round 6, M7: setup never inserts between #[cfg(any())] and mod z;",
     "compiled": r6_setup_attr},
    {"id": "brief-renders-prerequisites-and-t3-sections-for-a-gated-worknode",
     "source": "round 6, M9, and steer 1, item 5 (Fable's WN-C-003 case): the brief keeps the packet's sections 6 and 7 "
               "and renders t3_refs",
     "compiled": r6_brief_gated},
    {"id": "brief-renders-prerequisites-and-the-contract-only-line",
     "source": "round 6, M9, and steer 1, item 5 (Fable's WN-P-011 case): a contract-only WorkNode with a prerequisite gets "
               "section 6 from its field and the contract-only line",
     "compiled": r6_brief_contract},
    {"id": "brief-renders-screen-speed-and-journeys",
     "source": "round 6, M9: context.screen, the structured speed budget and journeys are in the brief",
     "compiled": r6_brief_details},
    {"id": "brief-leaves-out-section-5-and-empty-sections",
     "source": "round 6, M9: the packet's section 5 stays out of the brief, and an untagged WorkNode with no screen gets no "
               "empty section",
     "compiled": r6_brief_leaves_out},
    {"id": "clock-scan-resolves-a-glob-import",
     "source": "round 6, M10: use std::thread::*; then sleep(...) is a real-clock call",
     "clock": ("glob", 2, ["crates/zeta/tests/zeta/store_checks.rs:5: thread::sleep outside a speed check's test"])},
    {"id": "clock-scan-lets-a-local-function-shadow-a-glob",
     "source": "round 6, M10: a local fn sleep shadows the glob import",
     "clock": ("shadow", 0, [])},
    {"id": "clock-scan-excuses-only-the-test-the-completion-command-names",
     "source": "round 6, M10: the speed check's command names store_checks::zeta_store_open_speed; other::zeta_store_open_speed "
               "is not excused",
     "clock": ("leaf", 2, ["crates/zeta/tests/zeta/store_checks.rs:12: Instant::now outside a speed check's test"])},
    {"id": "clock-scan-flags-an-unpaused-tokio-timer",
     "source": "round 6, M10: tokio::time::sleep in a #[tokio::test] without paused time is a real-clock call",
     "clock": ("unpaused", 2, ["crates/zeta/tests/zeta/store_checks.rs:3: tokio::time::sleep without paused time outside a "
                               "speed check's test"])},
    {"id": "backport-check-passes-when-index-and-plan-text-agree",
     "source": "round 6, M11: the plan text is read; an index that agrees with it passes",
     "compiled": r6_backport_current},
    {"id": "backport-check-refuses-a-stale-index",
     "source": "round 6, M11: an index whose criteria differ from the plan text is a mismatch, even when the WorkNode "
               "matches the index",
     "compiled": r6_backport_stale},
    {"id": "journey-fixture-with-its-sha-passes",
     "source": "round 6, M12: a journey's fixture with its recorded sha256 passes",
     "problems_lack": [("r6_journey_fixture_right", "J-zeta fixture")]},
    {"id": "journey-fixture-changed-or-missing-is-refused",
     "source": "round 6, M12: a journey's fixture is hash-checked like an item's",
     "problems_have": [("r6_journey_fixture_wrong", JOURNEY_CHANGED), ("r6_journey_fixture_missing", JOURNEY_MISSING)]},
    {"id": "cited-ids-of-the-source-units-pass",
     "source": "round 6, M13: an item citing its source unit's indexed acceptance id passes",
     "problems_lack": [("r6_cited_own", NOT_CITABLE)]},
    {"id": "cited-id-of-another-unit-is-refused",
     "source": "round 6, M13: an item citing ZE-005-A001 on a ZE-001 WorkNode is refused",
     "problems_have": [("r6_cited_foreign", CITED_FOREIGN)]},
    {"id": "deferred-unit-with-a-passing-entry-may-leave-blocked",
     "source": "round 6, M14: a registry-deferred unit whose deferred entry passed may be draft with no dac- ref",
     "problems_lack": [("r6_deferred_passed", "deferred units")]},
    {"id": "deferred-cleared-in-the-file-is-still-refused",
     "source": "round 6, M14: clearing deferred and the dac- refs does not clear the pinned registry's deferral",
     "problems_have": [("r6_deferred_cleared", DEFERRED_STATUS), ("r6_deferred_cleared", DEFERRED_REFS)]},
    {"id": "set-numbered-up-to-999-is-written",
     "source": "round 6, M15: a scope whose last WorkNode is WN-P-999 is written",
     "compiled": r6_numbers_fit},
    {"id": "set-past-999-is-refused-before-writing",
     "source": "round 6, M15: a scope that would write WN-P-1000 is refused, nothing is written, and skeleton exits 2",
     "compiled": r6_numbers_refused},
    {"id": "finite-row-limit-passes",
     "source": "round 6, L1: a finite, positive max_seconds passes",
     "problems_lack": [("r6_rows_finite", "max_seconds")]},
    {"id": "infinite-row-limit-is-refused",
     "source": "round 6, L1: max_seconds 1e999 decodes to infinity and is refused",
     "problems_have": [("r6_rows_infinite", ROWS_BARE)]},
    {"id": "t3-keys-with-live-digests-pass-the-gate-and-the-receipt-records-them",
     "source": "round 6, steer 1, item 2: keys carrying their reference's live digest pass --for-gate, and the gate receipt "
               "records each digest",
     "compiled": r6_t3_gate_pass},
    {"id": "t3-stale-bare-or-referenceless-keys-are-refused-on-the-gate-and-notes-elsewhere",
     "source": "round 6, steer 1, item 2: a changed digest, a key with no digest and a key whose area has no reference are "
               "refused on --for-gate, a note on a plain run; the hand-off runs need --t3-refs-root",
     "compiled": r6_t3_gate_refused},
    {"id": "built-set-worknode-waiting-for-a-reference-fails-the-receipt-and-exits-2",
     "source": "round 6, steer 1, item 2: in sets P and S4 a WorkNode with a unit whose area has no reference fails the "
               "receipt; skeleton writes its outputs and exits 2",
     "compiled": r6_t3_skeleton_waits},
    {"id": "set-c-worknode-gets-the-key-without-a-digest-and-a-note",
     "source": "round 6, steer 1, item 2: set C gets t3:<AREA> with no digest, and a note",
     "compiled": r6_t3_skeleton_early},
    {"id": "pending-unit-with-its-reference-gets-a-digest-key",
     "source": "round 6, steer 2, item 1 (W1): a pending unit's area gets a key with its reference's digest",
     "compiled": r6_pending_ready},
    {"id": "pending-unit-waits-for-its-reference",
     "source": "round 6, steer 2, item 1 (W1): a unit in any state but contract-only waits; set P fails, set C notes",
     "compiled": r6_pending_waits},
    {"id": "digest-recipe-gives-fables-worked-value-and-leaves-dot-names-out",
     "source": "round 6, steer 2, item 4 (W4): Fable's worked folder gives ea3da91e..., also with .DS_Store, a .git folder "
               "and a dot-named link beside it; a file in a subfolder counts",
     "compiled": r6_recipe},
    {"id": "reference-with-a-symbolic-link-is-refused",
     "source": "round 6, steer 2, item 4 as pm-build-coord changed it: a symbolic link in a reference folder fails the "
               "receipt in any set, and check and recompile refuse the key",
     "compiled": r6_refs_linked},
    {"id": "reference-root-whose-t3refs-folder-is-a-symbolic-link-is-refused",
     "source": "TOOL-ISSUES T3WAIT-R1-OPUS-20261207, finding 8: a t3refs folder that is itself a symbolic link under "
               "--t3-refs-root is refused like a linked area folder: the receipt fails in any set, and check and "
               "recompile refuse the key",
     "compiled": r6_refs_root_linked},
    {"id": "reference-with-an-unreadable-file-is-refused",
     "source": "round 6, steer 2, item 4 as pm-build-coord changed it: an unreadable file in a reference folder fails the "
               "receipt in any set, and check and recompile refuse the key",
     "compiled": r6_refs_unreadable},
    {"id": "recompile-refreshes-t3-keys-and-adds-one-open-gap-per-moved-digest",
     "source": "round 6, steer 1, item 3, and steer 2, item 2 (W2): recompile writes each key with its live digest, keeps "
               "the drafter's key, and on a filled WorkNode adds one open_gap per area whose digest is new or changed",
     "compiled": r6_rc_t3},
    {"id": "second-recompile-with-no-digest-moved-adds-nothing",
     "source": "round 6, steer 2, item 2 (W2): the gap key is stable; a second recompile changes nothing",
     "compiled": r6_rc_t3_again},
    {"id": "recompile-refuses-a-key-without-a-reference",
     "source": "round 6, steer 1, item 3: recompile refuses a drafter key whose area has no reference, and changes nothing",
     "compiled": r6_rc_t3_refused},
    {"id": "recompile-gives-an-early-draft-with-no-t3-refs-field-its-key-and-an-open-gap",
     "source": "round 6, steer 3, item 2: a filled 0.3.0 draft with no t3_refs field gets its key with the digest and the "
               "steer 2.2 open_gap with before: none; its gap key matches the schema's gap_key pattern (steer 3, item 3)",
     "compiled": r6_rc_t3_early},
    {"id": "recompile-writes-criteria-only-and-leaves-status-and-blocker-refs",
     "source": "round 6, steer 2, item 3 (W3): recompile writes the saved criteria only, never status or blocker_refs",
     "compiled": r6_rc_criteria_only},
    {"id": "recompile-adds-one-generation-to-a-changed-handed-off-worknode",
     "source": "round 6, steer 2, item 5 (W5): an intake_pending WorkNode whose content recompile changed goes from "
               "generation 2 to 3, listed in the receipt; an unchanged one and a draft keep theirs",
     "compiled": r6_rc_generation},
    {"id": "empty-saved-criteria-are-a-note-on-a-plain-run-and-the-request-validates-rendered",
     "source": "round 6, steer 2, item 3 (W3): empty saved criteria print one note naming recompile, and the request is "
               "validated with them rendered, so no status or blocker_refs problem follows",
     "notes_have": [("r6_criteria_empty", EMPTY_NOTE)],
     "problems_lack": [("r6_criteria_empty", "acceptance_criteria"), ("r6_criteria_empty", "worknode_request")]},
    {"id": "empty-criteria-refused-on-the-hand-off-runs-and-different-ones-on-every-run",
     "source": "round 6, steer 2, item 3 (W3): --for-gate and --for-dispatch refuse empty saved criteria, and criteria "
               "that differ are a problem on a plain run of a 0.3.0 file",
     "problems_have": [("r6_criteria_empty_gate", EMPTY_REFUSED), ("r6_criteria_empty_dispatch", EMPTY_REFUSED),
                       ("r6_criteria_differ_old", CRITERIA_DIFFER)]},
    {"id": "registers-in-both-on-an-older-file-passes-a-plain-run",
     "source": "round 6, steer 1, item 6: a 0.5.0 file with a registers_in file in its write set passes a plain run",
     "problems_lack": [("r6_both_older_plain", "is also in write_set_candidates")]},
    {"id": "registers-in-both-binds-on-the-gate-at-any-version",
     "source": "round 6, steer 1, item 6: the same 0.5.0 file is refused on --for-gate",
     "problems_have": [("r6_both_older_gate", BOTH_LISTS)]},
]
ROUND6_CARGO_CASES = [
    {"id": "setup-output-with-a-cfg-any-module-passes-cargo-check",
     "source": "round 6, M7: after setup adds mod a; beside #[cfg(any())] mod z;, cargo check --all-targets passes",
     "compiled": r6_setup_attr_cargo},
]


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
    for case in AMENDMENT_CASES + ROUND4_CASES + ROUND5_CASES + ROUND6_CASES + ROUND7_CASES + ROUND8_CASES + ROUND9_CASES + (
            ROUND10_CASES + R10E_CASES + R10F_CASES + R10G_CASES + R10H_CASES + R10I_CASES + R10L_CASES + R10M_CASES) + (
            CARGO_CASES + ROUND6_CARGO_CASES if shutil.which("cargo") else []):
        try:
            problems = amendment_judge(case, found)
        except (KeyError, TypeError, AttributeError, StopIteration, IndexError, ValueError) as error:
            problems = [f"compiler lacks what this case needs: {type(error).__name__} {error}; {found.get('error', '')}"
                        f"{found.get('round5_error', '')}{found.get('round6_error', '')}{found.get('round7_error', '')}"
                        f"{found.get('round8_error', '')}{found.get('round9_error', '')}"
                        f"{found.get('round10_error', '')}{found.get('round10f_error', '')}"
                        f"{found.get('round10g_error', '')}{found.get('round10h_error', '')}"
                        f"{found.get('round10l_error', '')}{found.get('round10m_error', '')}"]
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
