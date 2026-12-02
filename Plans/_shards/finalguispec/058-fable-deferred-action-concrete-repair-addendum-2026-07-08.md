# Shard 058: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/FinalGUISpec.md`

Source lines: L29690-L29766

Source SHA256: `b10742a9987c2a97fd35d6f8d902c5569b246ca2949c85b55133425c70840b07`

---

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum is canonical GUI spec text for deferred non-runtime FABLE rows. It creates no WorkNodes, NodeSeeds, executable queues, runtime artifacts, implementation files, build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

### CTA Card Contracts

Repairs row `sfk-cae1da5c6109a0d306d04dd9`.

All CTA cards share fields `card_id`, `card_kind`, `severity`, `title`, `body`, `primary_action_id`, `secondary_action_ids[]`, `dismissible`, `owner_route`, `blocked_reason_code?`, and `created_at_utc`.

| card_kind | Required primary action | Secondary actions | Required fields |
| --- | --- | --- | --- |
| `hitl_approval` | `cmd.runtime.approve` | `cmd.runtime.decline`, `cmd.runtime.open_attempt_details` | `approval_scope_key`, `permission_snapshot_id` |
| `run_interrupted` | `cmd.run.resume` | `cmd.run.view_log`, `cmd.run.stop` | `run_id`, `interruption_reason_code` |
| `rate_limit` | `cmd.provider.retry_after` | `cmd.provider.switch_route`, `cmd.usage.view_budget` | `provider_id`, `retry_after_ms` |
| `warning` | `cmd.warning.acknowledge` | `cmd.warning.open_owner` | `warning_code`, `owner_doc_ref` |
| `wizard_attention_required` | `cmd.planning_wizard.topic.open` | `cmd.planning_wizard.topic.defer` | `planning_run_id`, `topic_card_id` |

CTA cards must never rely on generic "function identically" prose without the row-specific fields above.

### Activity Bar Groups And Shortcut Binding

Repairs row `sfk-94c4451c654561bebe80cef7`.

The four Activity Bar groups are:

1. `project`: File Manager, Search, Source Control.
2. `automation`: Actions & Pipelines, Docker Manager, Testing.
3. `communication`: Chat, Agents.
4. `system`: Runtime Artifacts.

PMConcept7 trim (2026-07-23): the former `work` group (Orchestrator, Run Graph, Planning Wizard) is removed in full, Notifications is removed from `communication`, and Settings and Usage are removed from `system`. The removed pages stay reachable through the title-bar page tabs, and the alerts affordance is the title-bar notification stack and count badge (F3-460, F3-461), not an activity-bar shortcut.

`Ctrl+1..9` binds to the first nine visible side-panel items in group order after policy and feature availability filtering. Hidden or unsupported items remain command-palette addressable but do not consume a shortcut slot. The binding mechanics are unchanged by the PMConcept7 trim; the shortcuts simply resolve over the remaining visible items (F3-419 mechanics unchanged).

### Settings Registry And Numbering Supersession

Repairs rows `sfk-66fc2872ed5f759cc6aaa0f5`, `sfk-832d3cce203e9e0009e0b90b`, and `sfk-affcf9f0d9b8260854b1bfc4`.

- The former 19-entry Settings table remains owner-routing and migration lineage only. F3-432 owns the search-first visible surface; Catalog, Sync, SSH, and Debug route to their named subsections or owner panels rather than becoming new tabs.
- `Settings > Terminal` is owned by the terminal settings subsection; `Agent Config Skills` is owned by Agent Config and Skills owner docs.
- The duplicate promoted-widget `## 15` heading is superseded by the named promoted-widget addendum anchor. Any "Section 15 terminal-core architecture" reference resolves to the terminal-core screen/buffer section, not the promoted-widget catalog. Clarified 2026-11-26 (DL-2602): no separate addendum anchor exists; the promoted-widget heading stays as the declared alias below and is cited by its full heading name. The terminal-core screen/buffer section is `Terminal-Core Section Anchor`, and its model is SMPFS-073 (Native Buffer Render Performance Model).
- New citations must use explicit heading names instead of bare `§7.4` or `§15` when more than one migration-era alias exists.
- Declared aliases (2026-11-24, DL-2602): `## 15. Persistence` and `## 15. Promoted widget catalog (web tools, planning, question, operation cards)` share the number 15, and `#### 7.4.2 Indexing settings subsection` and `#### 7.4.2 Agent Config Skills tab` share 7.4.2. All four headings stay as they are; citations use the full heading name, and renumbering waits for a scheduled structural cleanup (F3-389).

### Slint Host File Inventory

Repairs row `sfk-4c6ed162c01a11a1649fac43`.

Required Slint host files:

| Surface | Host file |
| --- | --- |
| Orchestrator seven-tab page | `ui/orchestrator/orchestrator_page.slint` |
| Docker/Hosts | `ui/docker/docker_hosts_view.slint` |
| Source Control | `ui/source_control/source_control_panel.slint` |
| Actions & Pipelines | `ui/repository_automation/repository_automation_panel.slint` |
| Docker Manager | `ui/docker/docker_manager_panel.slint` |
| Artifacts | `ui/artifacts/artifacts_panel.slint` |
| Search | `ui/search/search_panel.slint` |
| Run & Debug | `ui/run_debug/run_debug_panel.slint` |

These paths are planned GUI host locations only. They do not create implementation files or authorize a source tree.

### Startup Restore GUI State

Repairs row `sfk-047b362fce3b487a9bce5d6b`.

Startup restore reads `hotreload_state.v1:{project_id}` and the current `onboarding_state` session binding defined by SP-252 / `Plans/storage_value_registry.json`. These two registered `resettable_ui_state` families may use defaults when missing; corrupt/incompatible bytes are secured in quarantine before reset and the warning card names the affected family. Resetting Onboarding UI state never deletes a real Project or proves it was never committed: the Project owner is revalidated before a new creation or provider-phase resume. `editor_workspace_state.v1:{project_id}` and per-file `editor_state.v1:{project_id}:{file_path_hash}` are instead canonical non-rebuildable families: missing/corrupt/incompatible state attempts mandatory-backup recovery and discloses credible loss rather than showing a false first-run, empty project, or silent default. Editor/hotreload aliases and SP-252's exact Onboarding predecessor roster are coordinator-only migration inputs; the global Onboarding alias requires an unambiguous Project/session.

### Terminal-Core Section Anchor

Repairs row `sfk-832d3cce203e9e0009e0b90b`.

The terminal-core architecture reference means the screen/buffer/diff-painting model: high-frequency render loop, dirty-region diffing, off-UI-thread PTY ingestion, bounded UI event delivery, and explicit session/pane identity. If a future section number changes, citations must use `terminal-core screen/buffer architecture` rather than a bare Section 15 number.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
