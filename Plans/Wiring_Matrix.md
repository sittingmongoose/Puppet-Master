# Wiring Matrix (Canonical)


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Route/open compatibility-only fallback marking
> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


<!--
PUPPET MASTER -- UI WIRING MATRIX SSOT

ABSOLUTE NAMING RULE:
- Platform name is "Puppet Master" only.
- If older naming exists, refer to it only as "legacy naming" (do not quote it).
-->

<a id="section-0"></a>
## 0. Scope
This file is the wiring matrix template and example entries.
Real project wiring matrices are generated/maintained as JSON validated against `Plans/Wiring_Matrix.schema.json`.
The current production GUI/PMConcept repair artifact is `Plans/Wiring_Matrix.production.json`; `Plans/Wiring_Matrix.production.exclusions.json` records generic, parser, glob, or compatibility-only command-family tokens that are not valid production wiring rows.

ContractRef: SchemaID:Wiring_Matrix.schema.json, ContractName:Plans/UI_Wiring_Rules.md, Gate:GATE-010

---

<a id="section-1"></a>
## 1. Template

Column definitions for wiring matrix entries:

| Column | Description |
|---|---|
| `ui_element_id` | Stable DOM/widget ID of the triggering UI element (e.g., `btn.github.connect`). |
| `ui_location` | Human-readable surface path where the element appears (e.g., "Settings > GitHub/Auth"). |
| `ui_command_id` | The `cmd.*` ID from `UI_Command_Catalog.md` that this element dispatches. |
| `handler_location` | Canonical Rust module/function path (e.g., `handlers::github_auth::connect` or `crate::core::handlers::auth::connect`). |
| `expected_event_types` | Event types emitted on successful dispatch, or "(none — UI-only)" for view-state-only commands. |
| `acceptance_checks` | 2–3 checks that GATE-010 verification validates for this entry. |
| `evidence_required` | Evidence artifact or bundle required to satisfy the gate. |

Machine-readable format note:
- `entries` in JSON is a map keyed by `ui_element_id` (not an array). This keying makes interactive-element IDs unique by construction.
- The production root requires `response_contract_ref = Plans/ui_command_response.schema.json` through the central response gate. It applies once to all rows; row-level `result_schema_ref` remains the typed owner result, not a duplicate envelope. Historical examples may omit the production-only root binding. This declaration proves neither native handlers nor unmaterialized typed result adapters.

**Markdown table header:**

| ui_element_id | ui_location | ui_command_id | handler_location | expected_event_types | acceptance_checks | evidence_required |
|---|---|---|---|---|---|---|

ContractRef: Primitive:UICommand, ContractName:Plans/Contracts_V0.md#7-uicommand, Gate:GATE-010

---

<a id="section-2"></a>
## 2. Example Entries

The following 10 rows are drawn from `Plans/UI_Command_Catalog.md`.
Each row is marked `(EXAMPLE)` — real entries live in JSON validated against `Plans/Wiring_Matrix.schema.json`.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, SchemaID:Wiring_Matrix.schema.json

| ui_element_id | ui_location | ui_command_id | handler_location | expected_event_types | acceptance_checks | evidence_required |
|---|---|---|---|---|---|---|
| btn.github.connect | Settings > GitHub/Auth | cmd.github.connect | handlers::github_auth::connect | auth.github.device_code.issued, auth.github.token.polling, auth.github.authenticated, auth.github.failed | Handler registered in dispatcher; Dispatch emits expected events in order; UI element rendered in Settings > GitHub/Auth surface | (EXAMPLE) |
| btn.github.disconnect | Settings > GitHub/Auth | cmd.github.disconnect | handlers::github_auth::disconnect | auth.github.disconnected | Handler registered in dispatcher; Dispatch emits auth.github.disconnected; Token removed from credential store | (EXAMPLE) |
| menu.lsp.goto_def | File Editor context menu | cmd.lsp.goto_definition | handlers::lsp::goto_definition | tool.invoked | Handler registered in dispatcher; Dispatch emits tool.invoked with tool_name=lsp; Editor navigates to definition location | (EXAMPLE) |
| menu.lsp.find_refs | File Editor context menu | cmd.lsp.find_references | handlers::lsp::find_references | tool.invoked | Handler registered in dispatcher; Dispatch emits tool.invoked with tool_name=lsp; References panel populated | (EXAMPLE) |
| btn.widget.add | Dashboard widget picker | cmd.widget.add | handlers::widget_layout::add | (none — UI-only) | Handler registered in dispatcher; Widget instance added to layout state; Widget rendered in target page grid | (EXAMPLE) |
| btn.widget.remove | Dashboard widget header | cmd.widget.remove | handlers::widget_layout::remove | (none — UI-only) | Handler registered in dispatcher; Widget instance removed from layout state; Widget no longer rendered in grid | (EXAMPLE) |
| node.graph.select | Orchestrator > Node Graph Display | cmd.run_graph.set_selection | handlers::run_graph::set_selection | (none — UI-only) | Handler registered in dispatcher; Selection state updated to target node_id; Detail panel reflects selected node | (EXAMPLE) |
| btn.graph.retry | Orchestrator > Node Graph Display detail panel | cmd.runtime.retry_now | handlers::runtime::retry_now | receipt, no event | Handler registered in dispatcher; Dispatch records the retry receipt and emits no event; Node state transitions to retrying when the retry is accepted | (EXAMPLE) |
| tab.orchestrator.switch | Orchestrator page tab bar | cmd.orchestrator.switch_tab | handlers::orchestrator::switch_tab | (none — UI-only) | Handler registered in dispatcher; Active tab state updated to target tab_id; Tab content panel switches | (EXAMPLE) |
| btn.chat.new | Assistant chat input | cmd.chat.new | handlers::chat::new_thread | chat.thread.created | Handler registered in dispatcher; Dispatch emits chat.thread.created; New empty thread displayed in chat panel | (EXAMPLE) |

ContractRef: UICommand:cmd.github.connect, UICommand:cmd.github.disconnect, UICommand:cmd.lsp.goto_definition, UICommand:cmd.lsp.find_references, UICommand:cmd.widget.add, UICommand:cmd.widget.remove, UICommand:cmd.run_graph.set_selection, UICommand:cmd.runtime.retry_now, UICommand:cmd.orchestrator.switch_tab, UICommand:cmd.chat.new

---

<a id="section-3"></a>
## 3. JSON Example

A machine-readable wiring matrix conforms to `Plans/Wiring_Matrix.schema.json`.
Below are 3 representative entries illustrating the JSON format:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "schema_id": "pm.wiring_matrix.v0",
  "generated_at": "2026-02-24T00:00:00Z",
  "entries": {
    "btn.github.connect": {
      "ui_element_id": "btn.github.connect",
      "ui_location": "Settings > GitHub/Auth",
      "ui_command_id": "cmd.github.connect",
      "handler_location": "handlers::github_auth::connect",
      "expected_event_types": [
        "auth.github.device_code.issued",
        "auth.github.token.polling",
        "auth.github.authenticated",
        "auth.github.failed"
      ],
      "acceptance_checks": [
        "Handler registered in dispatcher",
        "Dispatch emits expected events in order",
        "UI element rendered in Settings > GitHub/Auth surface"
      ],
      "evidence_required": "evidence/wiring/cmd.github.connect.json"
    },
    "menu.lsp.goto_def": {
      "ui_element_id": "menu.lsp.goto_def",
      "ui_location": "File Editor context menu",
      "ui_command_id": "cmd.lsp.goto_definition",
      "handler_location": "handlers::lsp::goto_definition",
      "expected_event_types": [
        "tool.invoked"
      ],
      "acceptance_checks": [
        "Handler registered in dispatcher",
        "Dispatch emits tool.invoked with tool_name=lsp",
        "Editor navigates to definition location"
      ],
      "evidence_required": "evidence/wiring/cmd.lsp.goto_definition.json"
    },
    "btn.widget.add": {
      "ui_element_id": "btn.widget.add",
      "ui_location": "Dashboard widget picker",
      "ui_command_id": "cmd.widget.add",
      "handler_location": "handlers::widget_layout::add",
      "expected_event_types": [],
      "acceptance_checks": [
        "Handler registered in dispatcher",
        "Widget instance added to layout state",
        "Widget rendered in target page grid"
      ],
      "evidence_required": "evidence/wiring/cmd.widget.add.json"
    }
  }
}
```

## GUI / PMConcept production wiring repair addendum (2026-07-02)

This addendum closes the GUI wiring defects from the PMConcept readiness report. It does not create WorkNodes, NodeSeeds, executable queues, implementation code, runtime dispatch, generated governance artifacts, or a governance seal.

### Production JSON artifact

`Plans/Wiring_Matrix.production.json` is the production wiring-matrix JSON artifact for the current GUI/PMConcept repair packet and validates against `Plans/Wiring_Matrix.schema.json`. It contains one map entry per schema-valid production command/control binding, keyed by `ui_element_id`, with `ui_command_id`, `handler_location`, expected event types, acceptance checks, required evidence, typed state selector, disabled-reason projection, effect contract, accessibility contract, and test evidence. `Plans/Wiring_Matrix.production.exclusions.json` records command-family roots, parser false positives, glob tokens, invalid historical aliases, and compatibility-only namespace roots that must not count as production coverage.

The schema command pattern now allows underscores in every command segment so accepted namespaces such as `cmd.source_control.*`, `cmd.prd_builder.*`, `cmd.planning_wizard.*`, and `cmd.plan_compile.*` can be represented without inventing alternate command names.

### PMConcept control reconciliation artifact

`Plans/PMConcept_Control_Reconciliation.json` inventories PMConcept controls and dispositions. The current generated summary is:

| Metric | Count |
|---|---:|
| Control-like nodes inventoried | 1284 |
| Inline-handler controls | 339 |
| Controls containing `cmd.*` tokens | 71 |
| Controls with accessibility gaps | 250 |
| Controls with local/demo markers | 13 |
| Concept fixture-only controls | 64 |
| Production wiring required | 44 |
| Production-intended controls missing a command | 0 |
| Concept-only controls already owner-adjudicated as source-lineage | 1175 |
| Concept-only controls pending owner adjudication before promotion | 0 |
| Production accessibility gaps | 0 |
| Production accessibility contracts added | 17 |
| Retired or re-scoped non-launch controls | 1 |

Controls marked `concept_fixture_only` are source-lineage fixtures only and cannot satisfy acceptance evidence. Controls marked `concept_only_owner_adjudicated` are already adjudicated as concept/source-lineage only; they are not production evidence and are not promoted unless a canonical owner doc accepts the behavior and a production wiring row supplies command, state selector, disabled reason, handler, receipt/event effect, accessibility contract, and test evidence. `concept_only_pending_owner_adjudication` is currently 0. Controls marked `retired_or_rescoped_non_launch_authority` include stale `START`, `BUILD`, and `Approve & Continue` launch semantics.

### Approve And Build wiring rule

The production `Approve And Build` control maps to `cmd.planning_wizard.approve_and_build` and the high-risk row `planning.wizard.final_review.approve_and_build` in `Plans/Wiring_Matrix.production.json`. Acceptance evidence must prove:

- final-review CAS fields match the displayed ApprovedPlanPack, PlanningRun revision, topic map version, project-context hash, PlanUnit index hash, acceptance-unit index hash, testing policy hash, and final audit/closure hash;
- stale CAS inputs fail closed with bounded revalidation or final-review refresh;
- success atomically writes `approval_cas_receipt`, `PlanApproved`, and `PlanCompileRun_created_or_bound`;
- duplicate idempotency key plus identical CAS inputs returns the same `PlanCompileRun`;
- Orchestrator Plan Compile opens as pending-launch or durable-run projection, not as a tab-switch-only success;
- no ordinary `START`, `BUILD`, or `Approve & Continue` control can create a second build launch from the same approval inputs.

### Visible testing wiring rule

The production matrix rows for `cmd.testing.capability_policy.set`, `cmd.testing.visibility_policy.set`, `cmd.testing.session.open`, `cmd.testing.session.watch`, `cmd.testing.session.background`, and `cmd.testing.session.redaction.inspect` are required for visible testing readiness. Evidence must cover global and per-project `Auto` / `On` / `Off`, inheritance/effective-policy projection, `show_when_possible`, `Open` / `Watch`, browser navigation/click/form/assertion/screenshot/console/network streams, native preview/simulator/emulator/device streams, redaction-before-display/persist, disabled reasons, and background continuation.

### Accessibility evidence rule

Every retained production control in PMConcept or Final GUI wiring evidence must prove:

`ui_element_id -> accessible_name -> role -> keyboard_contract -> state_attributes -> disabled_reason_projection -> ui_command_id -> handler_location -> expected_event_types -> evidence_required`

The acceptance bar is zero unnamed actionable controls, zero retained custom clickable elements without keyboard parity, correct tab/menu/disclosure state semantics, visible focus handling, and disabled reason projection for every disabled production action.

ContractRef: SchemaID:Wiring_Matrix.schema.json, ContractName:Plans/Contracts_V0.md#EventRecord

---

<a id="section-4"></a>
## 4. Verification

Wiring matrix entries are verified by **GATE-010** (see `Plans/Progression_Gates.md`) through `python3 scripts/pm-plans-verify.py validate-wiring-matrix`, `run-gates`, and `audit-governance`.

### 4.1 Schema validation
All wiring matrix JSON artifacts MUST validate against `Plans/Wiring_Matrix.schema.json`.
GATE-010 runs JSON Schema validation as its first check and fails production rows that lack typed state selector, disabled-reason projection, effect contract, accessibility contract, test evidence, or event-test requirements.

### 4.2 Coverage
Every `cmd.*` ID in `Plans/UI_Command_Catalog.md` MUST have at least one wiring matrix entry unless `Plans/Wiring_Matrix.production.exclusions.json` records the token as a parser false positive, glob token, invalid historical alias, generic family root, or compatibility-only namespace root.
GATE-010 extracts command IDs from the catalog, applies the exclusions, and verifies each remaining command has a corresponding production entry.
Research-session and web-tool wiring entries must use the canonical command identities from `Plans/UI_Command_Catalog.md` and tool payload owners from `Plans/Tools.md`; stale local command aliases for research-session, web-tool, or terminal command identity are verification failures, not compatibility shortcuts.
Terminal command-catalog coverage is not satisfied by `cmd.dev.start_session` and `cmd.dev.stop_session` alone; terminal action coverage includes reveal, show, rerun, split, close, clear, restart, terminate, kill, detach, reattach, and focus-session wiring rows with matching acceptance checks.

Amended 2026-10-09 (DL-181): terminal action coverage is now the one-session-per-tab set (WM-091): open, reveal, show, rerun, focus, clear, clear_scrollback, restart_replace, terminate_session, kill_session and the agent commands each keep wiring rows with matching acceptance checks; Split is `cmd.workspace_layout.split` with a terminal spec and Close is `cmd.panel_tab.close`. Detach, reattach and focus-session have no row: `cmd.terminal.detach`, `cmd.terminal.detach_section` and `cmd.terminal.reattach_section` are retired and `cmd.terminal.focus_session` is an alias of `cmd.terminal.focus` (`Plans/Commands_System.md#CS-101`). The sentence above stays for lineage.
When route/subject-aware matrix cells are backfilled, the old work-item ledger `w-20260316-160450` lines 748-941 may be used only as source-lineage evidence for per-cell justification; it does not replace generated JSON entries, and each incorporated detail must land in explicit `ui_element_id`, `ui_command_id`, handler, event, acceptance-check, and evidence fields.

### 4.2.1 One element, one command enforcement
Every `entries` key is a unique `ui_element_id`, so duplicates are invalid by structure.
GATE-010 also checks each row's `ui_element_id` value matches its key to prevent accidental drift.

### 4.3 Handler resolution
Every `handler_location` in the wiring matrix MUST resolve to an existing module and function in the codebase.
GATE-010 parses module paths (e.g., `handlers::github_auth::connect`) and verifies the target exists in `puppet-master-rs/src/`.
The canonical format is `(crate::)?module(::submodule)+::function`, with the final segment naming the callable handler symbol. When resolution fails, GATE-010 evidence MUST record the owning `ui_element_id`, `ui_command_id`, unresolved `handler_location`, and the candidate files/modules inspected so the failure is actionable.

### 4.4 Event tests
Every wiring matrix entry with non-empty `expected_event_types` MUST have a corresponding dispatch test that:
1. Invokes the command through the dispatcher.
2. Asserts that all declared event types are emitted in the expected order.
3. Asserts that no undeclared event types are emitted.

GATE-010 checks that matching test functions exist and pass.

ContractRef: Gate:GATE-010, Invariant:INV-011, Invariant:INV-012, SchemaID:Wiring_Matrix.schema.json

### 4.5 Gate/schema limits and owner references

Wiring_Matrix and UI_Wiring_Rules / `UI_Wiring_Rules.md` share the `/docs` and `/consumer` boundary for recovery wiring, but the matrix must still expose exact structural limits: `cmd.runtime` / `cmd.runtime.*` CTAs need dispatcher-level producer/consumer rows, stale-projection revalidation, `correlation_id` trace-through, `allowed_action_ids`, and `allowed_action_ids[]`. `Wiring_Matrix.schema.json`, `schema.json`, `/matrix/gate`, command-family coverage, and deprecated-vs-canonical command-family status are gate inputs until generated matrix rows can represent them directly.

Extraction hazards are explicit gate failures, not real command IDs: regex-style scans must distinguish catalog IDs from filename-shaped `cmd.*.json`, generic `cmd.*` prose, command-family references, and `schema.json` evidence names. GUI side-panel targets such as Unraid and shell commands such as `cmd.panel.switch` require route/panel owner proof before `/evidence` can count them as wired.

Route-aware gate evidence is shared with `Plans/Wiring_Matrix.md` / `/Wiring_Matrix.md`, `Plans/Progression_Gates.md` / `/Progression_Gates.md`, and `evidence.schema.json`; `/gate/evidence` records must show `GATE`, `GATE-010`, `/route`, route-aware checks, first-class `OpenSubject`, `cmd.nav` / `cmd.nav.*` alias handling, wrapper-to-canonical consistency, blocked-action admissibility, and projection-trust preconditions when those concepts are claimed.

Runtime owner references remain split by contract: Contracts_V0 / `Contracts_V0.md` names `scheduler.pass`, `attempt.started`, `attempt.completed`, `node.blocked`, `safe_point`, and `safe_point.*`; Prompt_Pipeline / `Prompt_Pipeline.md` owns immutable attempt-start handoff context; storage-plan / `storage-plan.md` owns `attempt_record` and `blocked_projection`.

Command/wiring ownership must keep `cmd.chat.run_user_command`, `/compact`, `/mode`, runtime-mode, slash-command, `IDs`, `GUI`, `{ mode }`, `/wiring`, command-owner, command-system, and reverse-coverage visible until the catalog, command-system, and matrix agree on canonical dispatch boundaries.

`Wiring_Matrix` / `Wiring_Matrix.md` remains a wiring-row owner, not a general runtime schema: `/recovery` producer/consumer prose may require widened evidence, but `Wiring_Matrix.schema.json` and `schema.json` still validate matrix shape until a separate producer/consumer matrix is adopted.

Route/open compatibility evidence references `Plans/Contracts_V0.md` / `/Contracts_V0.md` for `/open`, `tab_id`, `resume_url`, and `/prohibited` serialization classes. Runtime-artifact, chat, catalog, and file-open consumer references remain `Plans/Runtime_Artifacts_Panel.md` / `/Runtime_Artifacts_Panel.md`, `Plans/assistant-chat-design.md` / `/assistant-chat-design.md`, `Plans/UI_Command_Catalog.md` / `/UI_Command_Catalog.md`, and `Plans/FileManager.md` / `/FileManager.md`.

---

## References
- `Plans/UI_Wiring_Rules.md` — UI wiring rules and dispatcher boundary
- `Plans/Wiring_Matrix.schema.json` — JSON Schema for machine-readable wiring entries
- `Plans/UI_Command_Catalog.md` — Canonical command ID definitions
- `Plans/Contracts_V0.md` — Core contracts (UICommand, EventRecord)
- `Plans/Progression_Gates.md` — Gate definitions including GATE-010

## Scheduler/Remediation/Event Wiring Addendum (2026-03-08)

Compatibility/source-lineage disposition: this historical wiring addendum preserves exact producer, consumer, event, and projection tokens. It is a compatibility/source-lineage section; named wiring PlanUnits and Contracts_V0 event identities govern overlapping runtime wiring precedence.

Add the following producer -> consumer paths to the wiring matrix.

### 1. Scheduler analysis

- canonical event: `scheduler.pass` (legacy alias: `run.scheduler_analysis`)
- producer: executor/orchestrator scheduler pass
- consumers: Run Graph View queue-analysis panel, storage `scheduler_pass_record` projection, usage/analytics dashboard
- storage projection: `scheduler_pass.{run_id}.{scheduler_pass_id}`

### 2. Blocked/unblocked

- canonical events: `node.blocked`, `node.unblocked`, `wizard.blocked`, `wizard.unblocked` (legacy aliases: `run.node_blocked`, `run.node_unblocked`)
- producer: executor/orchestrator blocked-state manager
- consumers: Run Graph View node badge/detail, assistant-chat blocked_notice, dashboard blocked-count badge, storage `blocked_projection`
- storage projection: `blocked_projection.{run_id}.{node_id}.{blocked_sequence}`

### 3. Safe points
- producer: mutation-capable attempt dispatcher / retry controller
- canonical events: `safe_point.created`, `safe_point.restored`
- consumers: runtime recovery logic, Run Graph detail panel, audit/debug surfaces

### 4. Remediation lineage

- canonical events: `remediation.spawned`, `remediation.resolved` (legacy aliases: `run.remediation_started`, `run.remediation_completed`)
- producer: executor/orchestrator remediation manager
- consumers: Run Graph View remediation lineage tree, storage `remediation_lineage_record`, dashboard remediation badge
- storage projection: `remediation.{run_id}.{remediation_root_id}`

### 5. Degradation evidence
- producer: draft decomposition/planning pipeline
- canonical event: `plan.decomposition_degraded`
- consumers: wizard/interview planning UI, storage projections, audit/debug surfaces
## Runtime recovery wiring requirements (2026-03-09)

Compatibility/source-lineage disposition: this historical recovery-wiring section preserves minimum-row and UI-handler tokens. It remains source-lineage for WM-036 and must not be read as a separate peer wiring precedence layer.

The wiring matrix MUST contain explicit producers, handlers, and projection consumers for the runtime packet.

### Runtime recovery wiring minimum rows
- runtime event producers for `scheduler.pass`, `attempt.started`, `attempt.completed`, `node.blocked`, `safe_point.created`, `safe_point.restored`, `remediation.spawned`, and `remediation.resolved`
- projection consumers feeding run graph, orchestrator summaries, chat banners, and history/evidence tabs
- UI command handlers for queue-analysis open, attempt details open, blocked resume, retry, safe-point restore-and-retry, and remediation lineage open

The matrix must make it possible to trace every new packet field from producer to UI consumer.
## Canonical Runtime Event Wiring Canonical Alignment (2026-03-09)

Compatibility/source-lineage disposition: this historical event-wiring alignment preserves canonical event row tokens and handler-rule wording. Follow the named Wiring_Matrix PlanUnits and Contracts_V0 event identities rather than adjacent addendum order.

The wiring matrix MUST use the canonical runtime names and identities from `Plans/Contracts_V0.md`.

### Canonical runtime event minimum rows
- producer: scheduler/executor
  - canonical event: `scheduler.pass`
  - identity: `scheduler_pass_id`
  - consumers: storage pass projection, Run Graph, Orchestrator Page, analytics/debug surfaces
- producer: executor attempt dispatcher / retry controller
  - canonical events: `attempt.started`, `attempt.completed`
  - persisted record: `attempt_record`
  - consumers: storage attempt projection, Run Graph attempt detail, history/evidence tabs, scheduler retry logic, safe-point and remediation recovery flows
- producer: executor/orchestrator/auth/permissions/HITL/FileSafe/worktree/plugins
  - canonical events: `node.blocked`, `node.unblocked`, `node.prerequisite_resolved`
  - consumers: blocked projections, Run Graph, Orchestrator Page, assistant thread/banner surfaces
- producer: remediation controller
  - canonical events: `remediation.spawned`, `remediation.resolved`
  - consumers: remediation lineage storage, Run Graph, Orchestrator Page, artifacts/evidence views
- producer: graph builder / replan reconciler
  - canonical events: `run.graph_canonical_locked`, `run.graph_integrity_failed`
  - consumers: executor admission logic, progression gates, blocked/replan surfaces

### UI command handler rule
Recovery UI handlers MUST be keyed by canonical `allowed_action_id` families and then bind any domain-specific command ids using the blocked payload metadata.
## Canonical Runtime Producer Consumer and Action Wiring Canonical Alignment (2026-03-09)

Compatibility/source-lineage disposition: this historical producer/consumer/action section preserves command and action-binding tokens. It remains source-lineage for runtime wiring consolidation and does not create a new executable queue, WorkNode, or NodeSeed surface.

### Context Lens minimum rows

| Producer | Consumer | Payload / Contract | Notes |
| --- | --- | --- | --- |
| `cmd.chat.context_lens.toggle` | Assistant chat header controller | toggle request for the top-right Context Lens icon/dropdown | Opens or closes the Context Lens control to the right of the search bar. |
| `cmd.chat.context_lens.set_mode` | Assistant chat thread projection and selection overlay | mode = `mute` \| `focus` \| `subcompact` | Establishes one active Context Lens mode at a time. |
| `cmd.chat.context_lens.turn_off` | Assistant chat thread projection and selection overlay | clear active mode and clear transient selection state | Mirrors the `Turn Off` dropdown action in the PM concept. |
| `cmd.chat.context_lens.toggle_message_selection` | Thread-local context overlay store | message ids[] selection mutation under the current mode | Multi-select is supported in all Context Lens modes. |
| `cmd.chat.context_lens.clear_selection` | Thread-local context overlay store | clear current selection set for the current mode | Clears pending selection without changing persistent canonical history. |
| `cmd.chat.context_lens.apply_subcompact` | Subcompact summarizer and effective-context assembler | selected message ids[] -> local summary replacement in effective context | `Subcompact` is explicit-apply and remains distinct from automatic dynamic context shrinking. |
| `cmd.chat.context_lens.revert_subcompact` | Thread-local context overlay store and effective-context assembler | restore original selected message block into effective assembly | Rehydration uses canonical source messages rather than already-compressed derivatives. |

ContractRef: Context Lens wiring MUST remain thread-local, must support multi-select in all modes, and must keep `Subcompact` as an explicit apply/revert path distinct from automatic dynamic context shrinking. [Source: assistant-chat-design.md#176-context-lens-mute--focus--subcompact; Prompt_Pipeline.md#dynamic-context-shrinking]

The wiring above is part of the canonical chat control surface and must remain aligned with the command catalog, final GUI placement, and effective-context assembly rules.
ContractRef: Wiring rows for Context Lens MUST remain aligned with command IDs, chat placement, and overlay persistence semantics; a packet may not leave those elements split between unrelated addenda. [Source: UI_Command_Catalog.md#context-lens-command-set; FinalGUISpec.md#context-lens-placement-and-behavior]

Add canonical rows for:
- `node.ready`
- `scheduler.pass`
- `node.blocked`
- `node.unblocked`
- `safe_point.created`
- `safe_point.restored`
- `remediation.spawned`
- `remediation.resolved`

Each row MUST identify:
- producer
- persisted record
- UI consumers
- policy consumers
- replay/recovery expectations
- command surfaces that act on the resulting state
## Runtime Recovery Producer / Consumer Wiring
### Minimum required rows
The following rows are required for the promoted Section 15 feature set and the reconciled terminal/editor integration model.

Amended 2026-10-09 (DL-180, DL-181): a terminal is one tab kind with one session per tab in the universal panels (`Plans/UI_Command_Catalog.md#UCC-201`, WM-091). Terminal sections, workgroups, sub-tabs, panes inside a tab, the editor terminal stack and detached sections are retired, and so are the rows below that name them; they stay for lineage, marked "(retired 2026-10-09, WM-091)". Fourteen of those ids existed only in this table, and none is promoted: a new terminal is `cmd.panel_tab.open` with a terminal spec; a terminal tab is activated with `ui.panel_tab.activate`, reordered or moved with `cmd.panel_tab.move`, renamed with `cmd.panel_tab.rename`, pinned with `cmd.panel_tab.pin` and closed with `cmd.panel_tab.close`; Split and Add Pane become `cmd.workspace_layout.split` with a terminal spec (`Plans/UI_Command_Catalog.md#UCC-200`). `cmd.terminal.detach`, `cmd.terminal.detach_section` and `cmd.terminal.reattach_section` retire with no replacement, because no tab pops out; `cmd.terminal.close_pane` and `cmd.terminal.close_tab` become `cmd.panel_tab.close` (`Plans/Commands_System.md#CS-101`). `cmd.terminal.restart_session` is a retired spelling of `cmd.terminal.restart_replace` and `cmd.terminal.focus_session` an alias of `cmd.terminal.focus` (`Plans/UI_Command_Catalog.md#UCC-202`). The terminal toolbar is now the tab's header row and More menu (`Plans/FinalGUISpec.md#F3-640`); WM-091's tables give the wiring row of every control in it.

| UI element / surface | UICommand ID | Producer | Consumer / handler | Required effect |
|---|---|---|---|---|
| Project switcher result row | `cmd.project.switch_active_tab` | Projects view / command palette / title-bar project box (B1) | shell state controller | Switch active workspace tab to target project and recalc effective state |
| Project switcher alternate action | `cmd.project.open_in_new_workspace_tab` | Projects view / command palette / title-bar row Ctrl/Cmd+Enter (B6) | shell state controller | Open target project in a new workspace tab |
| Thread context hover `More Details` | `cmd.chat.open_thread_context_details` | chat header hover module | chat layout / editor-tab controller | Open or focus the canonical thread Context Detail Pane |
| Thread context click `Compact Now` | `cmd.chat.compact_context` | chat header Compact Now action | chat runtime controller | Dispatch only after explicit user choice; project the receipt/result as started, already_running, cancelled, no_op, degraded, unavailable, retry_scheduled, completed, or failed; no `context.compaction.*` EventRecord family is currently registered |
| Goal button/chip/icon or slash `/goal` | `cmd.chat.goal.start` | Assistant Chat composer / Goal chip / slash-command dispatcher | Goal Runtime controller | Start visible Goal Mode from the current thread using the Goal Runtime event envelope; concrete Goal event names and payload schemas remain owner-registered in Goal_Runtime_System, Contracts_V0, and storage-plan |
| Goal status update icon, `/goal again`, or natural-language update request | `cmd.chat.goal.update` | Assistant Chat status/menu / composer / slash-command dispatcher | Goal Runtime controller | Submit an active-goal update through the Goal Runtime event envelope without inventing concrete payload schemas in Wiring_Matrix |
| Restore-and-branch CTA | `cmd.chat.branch_from_restore` | History / restore UI | thread/session controller | Create new thread/session branch from restore point |
| Browser toolbar `Open in Browser` | `cmd.browser.open_workspace_preview` | file preview / command palette / open action | browser-session controller | Create or focus the canonical `workspace_preview` browser session |
| Browser toolbar `Open in Detached Browser` | `cmd.browser.open_detached_preview` | file preview / command palette / open action | browser-session controller | Create or focus the canonical `detached_preview` browser session |
| Browser toolbar `Focus Browser` | `cmd.browser.focus_browser_tab` | browser chrome / command palette | browser-session controller | Focus the owning canonical browser session |
| Browser toolbar `Detach Browser` | `cmd.browser.detach_browser_tab` | browser chrome | browser-session controller | Convert the owning normal browsing session into detached presentation without inventing a new logical browser subject |
| Browser toolbar `Open DevTools` | `cmd.browser.open_devtools` | browser chrome / command palette | browser-session controller / DevTools host | Open DevTools for the focused browser session |
| Browser toolbar `Toggle DevTools Dock` | `cmd.browser.toggle_devtools_dock` | browser chrome / DevTools chrome | DevTools host | Switch the focused browser DevTools between docked layouts |
| Browser toolbar share button | `cmd.browser.share_with_agent` | browser chrome | browser context controller | Mark current browser subject shared with active thread |
| Browser toolbar revoke button | `cmd.browser.revoke_share_with_agent` | browser chrome / attention center | browser context controller | Clear shared-with-agent state |
| Browser toolbar `Pick Element for Chat` | `cmd.browser.pick_element_for_chat` | browser chrome | browser context controller | Capture explicit `browser_element_context` into composer-prep state |
| Browser toolbar `Add Selection to Chat` | `cmd.browser.add_selection_to_chat` | browser chrome | browser context controller | Capture explicit `browser_selection_context` into composer-prep state |
| Browser toolbar `Add Selection + Screenshot` | `cmd.browser.add_selection_screenshot_to_chat` | browser chrome | browser context controller / runtime-artifact controller | Capture browser context and screenshot evidence for chat |
| Browser toolbar `Add Selection + Full Screenshot` | `cmd.browser.add_selection_full_screenshot_to_chat` | browser chrome | browser context controller / runtime-artifact controller | Capture browser context and full screenshot evidence for chat |
| Browser toolbar `Add Screenshot to Chat` | `cmd.browser.add_screenshot_to_chat` | browser chrome | runtime-artifact controller / chat prep controller | Capture screenshot artifact and stage it for chat |
| Browser toolbar `Add Full Screenshot to Chat` | `cmd.browser.add_full_screenshot_to_chat` | browser chrome | runtime-artifact controller / chat prep controller | Capture full screenshot artifact and stage it for chat |
| Browser takeover prompt default action | `cmd.browser.take_over` | live browser takeover prompt | browser-session controller / runtime controller | Pause the live automation browser and keep the visible session in focus |
| Browser action `Pause Agent` | `cmd.browser.pause_agent` | browser chrome / automation banner | runtime controller | Pause the live automation run without reclassifying the browser session |
| Browser action `Let agent continue` | `cmd.browser.let_agent_continue` | live browser takeover prompt | runtime controller | Dismiss takeover without interrupting live automation |
| Browser action `Stop agent and keep browser` | `cmd.browser.stop_agent_keep_browser` | live browser takeover prompt | runtime controller / browser-session controller | Stop automation work while preserving the visible browser session |
| Browser action `Promote to Normal Browsing` | `cmd.browser.promote_to_normal_browsing` | browser chrome / automation banner | browser-session controller / storage controller | Promote eligible state into a normal browsing session and update restore behavior |
| Browser recovery banner `Reopen` | `cmd.browser.reopen` | browser recovery banner / attention center | browser-session controller | Recreate a recoverable browser session after failure |
| Browser recovery banner `Retry` | `cmd.browser.retry` | browser recovery banner / attention center | browser-session controller / runtime controller | Retry the failed browser launch or action path |
| Browser recovery banner `Keep Closed` | `cmd.browser.keep_closed` | browser recovery banner / attention center | browser-session controller | Keep the failed browser session closed while preserving auditability |
| Chat command card `Open in Terminal` | `cmd.terminal.open` | assistant chat command card | terminal workspace controller | Reveal the terminal tab of the exact existing session wherever it is, or the historical receipt bound to the referenced terminal runtime (amended 2026-10-09, DL-181) |
| Chat command card `Show Terminal` | `cmd.terminal.show` | assistant chat command card / derived runtime surfaces | terminal workspace controller | Focus the same live or historical terminal session already bound to the card context |
| Chat command card `Rerun in Terminal` | `cmd.terminal.rerun` | assistant chat command card | terminal workspace controller / process-host controller | Replay the command through the terminal launch context without collapsing it into show/focus |
| Terminal command card `Detach/Pop-Out` | `cmd.terminal.detach` (retired 2026-10-09, WM-091) | assistant chat command card / terminal surfaces | terminal workspace controller | Detach the referenced terminal session or pane while preserving terminal identity |
| Command palette `New Terminal` | `cmd.terminal.new_tab` (retired 2026-10-09, WM-091) | command palette / terminal header | terminal workspace controller / process-host controller | Create a new workgroup or new root terminal tab in the chosen section |
| Terminal workgroup pill | `cmd.terminal.activate_workgroup` (retired 2026-10-09, WM-091) | bottom workgroup strip | terminal workspace controller | Activate the target terminal workgroup and reveal its subtabs |
| Terminal subtab chip | `cmd.terminal.activate_subtab` (retired 2026-10-09, WM-091) | subtab row | terminal workspace controller | Focus the target leaf pane within the active workgroup |
| Terminal workgroup drag-reorder | `cmd.terminal.reorder_workgroup` (retired 2026-10-09, WM-091) | workgroup strip | terminal workspace controller | Reorder workgroups without changing leaf pane identity |
| Terminal subtab drag-reorder | `cmd.terminal.reorder_subtab` (retired 2026-10-09, WM-091) | subtab row | terminal workspace controller | Swap or reorder leaf panes inside the same workgroup tree |
| Terminal pane chrome `Split` | `cmd.terminal.split_pane` (retired 2026-10-09, WM-091) | terminal pane chrome | terminal workspace controller / process-host controller | Create a new leaf pane and bound terminal session with deterministic split direction |
| Terminal strip `Add Pane` | `cmd.terminal.add_leaf` (retired 2026-10-09, WM-091) | bottom strip action cluster | terminal workspace controller / process-host controller | Add a new leaf pane to the active workgroup |
| Terminal editor drop target | `cmd.terminal.embed_in_editor` (retired 2026-10-09, WM-091) | editor drop host | terminal workspace controller | Add the dropped pane reference to the editor terminal panel stack |
| Editor terminal panel close | `cmd.terminal.remove_from_editor` (retired 2026-10-09, WM-091) | editor terminal panel chrome | terminal workspace controller | Remove the pane reference from the editor stack without destroying the underlying terminal session |
| Editor terminal stack `Undock All` | `cmd.terminal.undock_all_from_editor` (retired 2026-10-09, WM-091) | editor terminal stack chrome | terminal workspace controller | Clear all editor panel references for the current stack |
| Output or Problems or Ports `Show Terminal` link | `cmd.terminal.focus_session` (alias of `cmd.terminal.focus` from 2026-10-09, WM-091) | derived runtime surfaces | terminal workspace controller | Focus the owning terminal session without spawning a duplicate shell |
| Terminal tab context `Move to Other Section` | `cmd.terminal.move_tab_to_section` (retired 2026-10-09, WM-091) | terminal tab context menu | terminal workspace controller | Move the tab between sections while preserving tab and session identity |
| Terminal tab inline rename | `cmd.terminal.rename_tab` (retired 2026-10-09, WM-091) | terminal tab chrome | terminal workspace controller | Update visible tab label without changing session identity |
| Terminal tab pin toggle | `cmd.terminal.pin_tab` (retired 2026-10-09, WM-091) | terminal tab chrome | terminal workspace controller | Toggle pin state and update bulk-close behavior |
| Terminal pane close affordance | `cmd.terminal.close_pane` (retired 2026-10-09, WM-091) | terminal pane chrome | terminal workspace controller | Close the pane and apply explicit termination policy if a live session is attached |
| Terminal tab close affordance | `cmd.terminal.close_tab` (retired 2026-10-09, WM-091) | terminal tab chrome | terminal workspace controller | Close the tab and its pane tree with explicit termination behavior when needed |
| Terminal More menu `Clear scrollback` (was toolbar `Clear`; More menu `Clear` is `cmd.terminal.clear` from 2026-10-09, WM-091) | `cmd.terminal.clear_scrollback` | terminal More menu (was the terminal toolbar, retired 2026-10-09, WM-091) / command palette | terminal session controller | Clear retained scrollback without minting a new runtime identity |
| Terminal toolbar `Restart` | `cmd.terminal.restart_session` (retired spelling of `cmd.terminal.restart_replace` from 2026-10-09, WM-091) | terminal More menu and Session ended row (was the terminal toolbar, retired 2026-10-09, WM-091) / recovery banner | terminal session controller / process-host controller | Replace the runtime with a new terminal session bound to the same tab (no panes inside a tab from 2026-10-09) |
| Terminal toolbar `Terminate` (the toolbar retired 2026-10-09; the command stays on the command palette and recovery surfaces, WM-091) | `cmd.terminal.terminate_session` | command palette / recovery surfaces (was the terminal toolbar) | terminal session controller / process-host controller | Request graceful shutdown for the selected live session |
| Terminal recovery action `Kill` | `cmd.terminal.kill_session` | recovery banner (the terminal toolbar retired 2026-10-09, WM-091) | terminal session controller / process-host controller | Force termination for the selected live session |
| Terminal section header `Detach` | `cmd.terminal.detach_section` (retired 2026-10-09, WM-091) | terminal section header / command palette | shell layout controller | Present the chosen terminal section in a detached window without changing section identity |
| Detached terminal window `Reattach` | `cmd.terminal.reattach_section` (retired 2026-10-09, WM-091) | detached terminal window chrome | shell layout controller | Return the section to docked layout with preserved tab and pane state |
| Chat live-tool action | `cmd.dev.start_session` | chat action / toolbar | dev-session controller | Start dev session and route output to linked shell panes |
| Dev stop button | `cmd.dev.stop_session` | toolbar / ports / terminal | dev-session controller | Stop active dev session deterministically |
| Dev restart button | `cmd.dev.restart_session` | toolbar / ports / terminal | dev-session controller | Restart the dev session and refresh linked shell surfaces |
| Dev status row `Show Output` | `cmd.dev.show_output` | chat status row / toolbar | runtime-surfaces controller | Reveal Output linked to the owning dev session |
| Dev status row `Show Problems` | `cmd.dev.show_problems` | chat status row / toolbar | runtime-surfaces controller | Reveal Problems linked to the owning dev session |
| Dev status row `Show Ports` | `cmd.dev.show_ports` | chat status row / toolbar | runtime-surfaces controller | Reveal Ports linked to the owning dev session |
| Catalog install button | `cmd.catalog.install_item` | catalog UI | catalog lifecycle controller | Install target item and propagate subsystem effects |
| Catalog remove button | `cmd.catalog.remove_item` | catalog UI | catalog lifecycle controller | Remove item using subsystem-specific active-item rules |

Terminal wiring owner split: `Plans/Section15_MVP_Promoted_Features_Spec.md §3.14` owns terminal section/tab/pane/session identity (amended 2026-10-09, DL-181: tab and session identity, one session per tab; sections and panes are retired, `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`), `/reveal` and focus behavior, interaction modes, shell-integration disclosure, lifecycle states, capability `/degradation`, and non-ship terminal-core rules; `storage-plan.md` owns `/runtime-queryable` persistence for `terminal_workspace_state`, `terminal_session_record`, `terminal_command_block`, `dev_session_record`, renderer state, shell-integration tier, capability degradations, restore outcome, and transcript-retention tier. `UI_Command_Catalog.md` and this Wiring Matrix expose the controller split between terminal workspace controller, terminal session controller, process-host controller, dev-session controller, and runtime-surfaces controller; restart or `/replacement` mints a new runtime identity only when the command says so.

Terminal workspace-structure commands must distinguish content-only actions from destructive workspace mutations: `replace-with-new-terminal` keeps the pane slot and attaches a new live-session `terminal_session_id`, `/close` removes pane/tab/section workspace structure (amended 2026-10-09, DL-181: a terminal tab, through `cmd.panel_tab.close` and its close check, WM-090) only after user-visible `/escalation` and `/cleanup` rules, `/disconnected/review-only` and other non-live panes can be replaced without pretending the old session remains live, and clear or `/reset` affects terminal content without implying restart.

Superseded 2026-10-09 (DL-181): the workgroup activation, sub-tab focus, split-pane tree, editor terminal stack, strip regions and accent-led sub-tab focus named in the next paragraph are retired with terminal sections; a terminal tab is moved, split and resized as a panel tab (WM-090, WM-091). The paragraph stays for lineage. Its last rule holds for the panels: no drag, reorder or split preview dims a terminal's screen.

Terminal/editor wiring treats `Concepts/PMConcept.html` (`/PMConcept.html`) as GUI concept lineage only while preserving the command coverage implied by that concept. Wiring rows cover `/workgroup` activation, active-group `/subtab` focus, split-pane tree operations, editor-integrated multi-panel terminal stacks, pane/subtab/workgroup `/drop` payloads, `/center/right` strip regions, `/right` action clusters for split `/add/collapse`, visible gutters and `/resizers`, accent-led subtab focus, command-log removal, and the rule that split-parent opacity effects must not dim terminal grids during reorder or drag operations.

### Browser session, capture, and recovery wiring invariants

- `Plans/Wiring_Matrix.md` is the wiring SSOT for browser command producer/consumer rows; stale `Plans/newfeatures.md §15.18` and `/newfeatures.md` references are cross-reference cleanup lineage only, and the old `trust-tier`/`/trust-tier` matrix must not stand beside the current permission-layer `/capability-degradation` model.
- Browser runtime wiring assumes the PM-native, tab-first Browser Program model: `workspace_preview` is the user-facing editor/browser session, `detached_preview` is the same subject in a detached window when supported, and `automation_session` is a visible/watchable ordinary agent-driven web-app/testing session. Protected `AuthBrowserSession` is a separate foreground human-only domain-scoped flow, not an ordinary navigation subject.
- Legacy `auth_session` navigation/copy/share/capture wiring is retired. Protected `AuthBrowserSession` is ephemeral, never restored or auto-completed, and has no generic navigation/reload, selection, programmatic clipboard, share, capture, recording, DOM/PageRepresentation, console, network, storage/profile, artifact, agent, tool, BSD, or awareness-detail wiring.
- Live `automation_session` direct user input routes through user-takeover wiring: prompt actions are `Take over and pause agent`, `Let agent continue`, and `Stop agent and keep browser`; default highlighted action is `Take over and pause agent`; user-takeover leaves no half-owned session, and `/stop/take-over` or `/stop/take` handling must pause, stop, or take over rather than silently auto-resume work.
- Browser capture is explicit, chip-based, share-to-chat, and non-auto-send: ordinary clicks do not inject `/context`; `/highlight/share-to-chat`, `/highlight/share`, `/highlighting`, `/highlight`, `/elements`, `/selection`, `/DOM`/DOM, URL, and source anchors create removable pending composer chips, allow multi-capture, and attach to an active `/thread` or open a new thread when needed.
- Browser capture commands include `Add Selection to Chat`, `Pick Element for Chat`, `Add Selection + Screenshot`, `Add Element + Screenshot`, standalone screenshots, and screenshot-with-selection variants; screenshot-with-selection defaults to clipped context while full viewport remains explicit; `/trace/video`, `/video/screenshot`, and `/download` artifacts route through Runtime Artifacts.
- DevTools is a concrete browser UX/tool contract: `Open DevTools` and `Toggle DevTools Dock` are user-visible wiring rows; `/tool` and advanced testing permissions allow when user explicitly opens DevTools or policy permits attach/open, and named actions remain first-class `/capability` paths instead of forcing arbitrary browser-code.
- Recovery wiring preserves ordinary-session URL, tabs, session class, originating identity, and permitted completed artifacts; `workspace_preview` can restore, eligible `detached_preview` follows its originating restored session, and automation never auto-resumes active work. Protected AuthBrowserSession has no restore/reopen/retry-with-state path; close, crash, expiry, restart, or disconnect destroys transient protected state and exterior recovery records only redacted lifecycle/denial facts.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/UI_Command_Catalog.md

This section is normative and not an example/template section.
### Debug investigation minimum rows

The following rows are additionally required for Debug Mode and Investigation Context wiring.

| UI element / surface | UICommand ID | Producer | Consumer / handler | Required effect |
|---|---|---|---|---|
| Assistant mode strip `Debug` | `cmd.chat.mode` | chat header mode strip | session mode controller | switch the thread into Debug overlay and focus the active investigation or target picker |
| Slash command `/mode debug` | `cmd.chat.mode` | slash-command dispatcher | session mode controller | same canonical mode-switch behavior as the visible mode strip |
| Debug target picker button | `cmd.chat.open_debug_target_picker` | thread header / command palette | debug investigation controller | reveal canonical target discovery / rebinding flow |
| Investigation header `Open target` | `cmd.chat.open_investigation_target` | Investigation Context card / Context Detail Pane | debug investigation controller | open the investigation's effective target in its owning surface; no-persist route/open disposition, no event |
| Investigation header `Export Bundle` | `cmd.chat.export_investigation_bundle` | Investigation Context card / Context Detail Pane | debug investigation controller / runtime-artifact controller | write bundle manifest and emit export event |
| Investigation item `Revoke` | `cmd.chat.revoke_investigation_item` | Investigation Context card / Context Detail Pane | debug investigation controller | mark the item revoked and exclude it from future prompt injection |
| Debug Automation banner `Approve` | `cmd.runtime.approve` | investigation banner / attention surface | runtime controller / permission controller | activate the requested run-scoped Debug Automation Profile |
| Debug Automation banner `Resume automation` | `cmd.runtime.resume_after_prerequisite` | investigation banner / attention surface | runtime controller / debug investigation controller | resume the current investigation automation from its paused step pointer after the prerequisite or handoff completes |
| Debug Automation banner `Retry this step` | `cmd.runtime.retry_now` | investigation banner / attention surface | runtime controller / debug investigation controller | retry the current paused investigation step or repro step without changing target, browser session, or investigation lineage |
| Debug Automation banner `Stop agent and keep browser` | `cmd.browser.stop_agent_keep_browser` | investigation banner / automation banner | runtime controller / browser-session controller | stop the agent automation while preserving the visible browser session for the current investigation |
| Debug Automation banner `Promote to normal browsing` | `cmd.browser.promote_to_normal_browsing` | investigation banner / automation banner | browser-session controller / storage controller / permission controller | promote eligible session state into normal browsing only after `explicit-confirmation`; do not silently promote the automation/auth session |
| Debug Automation banner `Cancel investigation` | `cmd.runtime.abort_run` | investigation banner / attention surface | runtime controller / debug investigation controller | cancel the current investigation run and record the investigation as `cancelled` with `stop_reason_code = investigation.cancelled_by_user` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md

## Source Control, GitHub Actions, and Docker Manager Wiring Addendum (2026-03-12)

### Assistant Worktree Wiring Addendum

Cross-component wiring for the assistant thread-to-worktree binding feature.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Contracts_V0.md

**Chat ↔ WorktreeManager wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Chat header button `Create Worktree` | WorktreeManager `create_worktree` | User clicks header button or `cmd.chat.worktree.create` | thread_id, branch_name, base_ref → worktree_id, path |
| Chat dropdown `Remove Worktree` | WorktreeManager `remove_worktree` | User confirms removal | worktree_id → success/error |
| Chat merge dialog | WorktreeManager `merge_worktree` | User confirms merge | worktree_id, target_branch, strategy → result |
| Chat merge dialog | WorktreeManager `create_pr` | User clicks Create PR | worktree_id, branch, target → pr_url |
| Auto-create (thread creation) | WorktreeManager `create_worktree` | `branching.assistant_auto_worktree` is true | thread_id, auto-generated branch name |
| Settings `Clean up now` (`branching.worktrees.cleanup-now`) | WorktreeManager `cleanup_assistant_worktrees` (`handlers::git::worktree_cleanup_assistant`) | User clicks Clean up now (`cmd.git.worktree.cleanup_assistant`) with at least one Workspace cleanup rule enabled | repo_id, permission_snapshot_id → recheck enabled rules & W.7/W.8 protections → removed, kept, unlinked, receipt_ref |

Retired 2026-11-05 (DL-335): the former `Chat dropdown Bind Existing` → WorktreeManager `list_worktrees` row (open a bind dialog, return the unbound worktree list) is removed and is not wired. UCC-058 says Bind Existing must not be exposed as `cmd.chat.worktree.bind_existing`, and assistant-chat-design W.17 keeps Bind Existing out of the MVP; no surface offers it.

**Chat ↔ Source Control wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| SC Worktrees accordion `Open Thread` | Chat panel navigation | User clicks Open Thread in worktree row | thread_id → scroll to thread |
| SC Worktrees accordion expanded-row `Merge` / `PR` | Chat merge dialog / PR panel | User clicks Merge or PR in a thread-owned expanded-row | worktree_id, thread_id → merge dialog or PR panel |
| SC filter control | redb filter key | User changes filter | filter enum → persisted key |
| Chat worktree bound/unbound events | SC worktree list refresh | Seglog event processed | worktree_id → refresh row |

**Chat ↔ File Manager wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Thread switch (with worktree) | File manager root | Thread selected, `worktree_follow_thread` true | worktree_path → set FM root |
| Breadcrumb worktree toggle | File manager root | User clicks worktree crumb | toggle between worktree_path and project_root |
| Worktree unbound/removed | File manager root reset | Binding removed | → reset FM root to project_root |
| Chat `Open Worktree Files` | File manager panel | User clicks from header dropdown | worktree_path → open FM panel at path |

**Chat ↔ LSP wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Thread switch (with worktree) | LSP root_identity | Thread selected | worktree_path → LSP session key (host_id, server_id, root_identity) |
| Worktree created | LSP warm-start | New worktree available | worktree_path → background indexing |

**Chat ↔ Executor wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Thread with worktree enters Agent/Plan/Debug mode | Executor working_directory | Execution unit created | worktree_path → execution context |
| Pre-merge test | Executor | Merge dialog test phase | command, worktree_path → terminal execution |

Execution context population is deterministic: when a thread has a binding, `execution_unit_context.worktree_id = binding.worktree_id` and `execution_unit_context.working_directory = binding.worktree_path`; when unbound, `worktree_id = null` and `working_directory = project_root`.

Terminology for thread worktree binding, accordion layout, `working_directory`, merge lock, and pre-merge test gate stays in `Plans/Glossary.md` (`/Glossary.md` compatibility references); Wiring Matrix records producer/consumer edges only.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileManager.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/Run_Modes.md


This wiring addendum also covers Search, File Manager action handoff, chat restore/file-reference actions, and host-aware LSP/remote projections because those seams now share one shell slot and one cross-surface identity model.

| Surface / flow | Canonical command / route | Owner doc | Downstream consumers / notes |
|---|---|---|---|
| Show Search panel | `cmd.search.show` | `Plans/FinalGUISpec.md` + `Plans/UI_Command_Catalog.md` | Right-hand side panel owner for find/replace-in-files |
| Run find/replace in files | `cmd.search.find_in_files`, `cmd.search.replace_in_files` | `Plans/UI_Command_Catalog.md` | Query-session state persists in `Plans/storage-plan.md`; remote execution rules live in `Plans/GitHub_Integration.md` |
| Open Search result | `cmd.search.open_result` | `Plans/UI_Command_Catalog.md` | Uses shared open-file contract from `Plans/FileManager.md` |
| File-tree actions | `cmd.file.*` | `Plans/FileManager.md` + `Plans/UI_Command_Catalog.md` | Reuse FileSafe-backed transfer/mutation path |
| Add file to chat | `cmd.chat.add_file_reference` | `Plans/assistant-chat-design.md` | Visible composer chips; file-only in MVP |
| Revert last agent edit | `cmd.chat.revert` | `Plans/assistant-chat-design.md` | Refreshes editors via canonical mutation pipeline |
| Rewind chat only | `cmd.chat.rewind` | `Plans/assistant-chat-design.md` | Must not restore files |
| Source Control tab selection | `cmd.source_control.select_tab` | `Plans/UI_Command_Catalog.md` + `Plans/Source_Control_System.md#SCS-005` + `Plans/Jujutsu_Integration.md#JJI-006` | Keeps Source Control in the right-hand side-panel slot |
| Source Control review, diff, and conflict actions | `cmd.source_control.open_review`, `cmd.source_control.set_compare_target`, `cmd.source_control.toggle_generated_filter`, `cmd.source_control.open_conflict`, `cmd.source_control.open_merge_editor`, `cmd.source_control.resolve_conflict_side`, `cmd.source_control.mark_conflict_resolved`; `cmd.git.diff_set_compare_target { target_kind: "head"\|"index"\|"merge_base"\|"branch"\|"commit"\|"parent", ref? }`, `cmd.git.diff_search { query, direction?: "next"\|"prev" }`, `cmd.git.stage_hunks { path, hunk_ids: string[] }`, `cmd.git.unstage_hunks { path, hunk_ids: string[] }`, `cmd.git.discard_hunks { path, hunk_ids: string[] }`, and `cmd.git.conflict_apply_resolution { path, conflict_id, resolution: "ours"\|"theirs"\|"both" }` remain lower-level diff operations | `Plans/UI_Command_Catalog.md` + `Plans/WorktreeGitImprovement.md` | Review mode and Conflict assistant stay Source Control owned; `cmd.git.*` rows are lower-level diff/git operations, not substitutes for `cmd.source_control.*` GUI entrypoints. Diff-local `local-search` belongs to the git diff/review surface and must not route through project-wide `cmd.search.find_in_files`; `/hunk/conflict/search-in-diff` affordances route through Source Control review and the git diff command family. |
| Host-aware LSP session projection | `(host_id, server_id, root_identity)` session key | `Plans/LSPSupport.md` | Consumed by editor, Problems, status, and persistence |
| Remote reconnect compatibility wrapper | `cmd.remote.reconnect` resolves one exact `ExecutionEnvironmentId` into canonical `cmd.environment.reconnect` | `Plans/Commands_System.md` + `Plans/Shared_Integration_Runtime.md` | `Plans/GitHub_Integration.md` and remote UI are consumers; one bounded auto-retry precedes this explicit action and no peer connection lifecycle is created. |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/FileManager.md, ContractName:Plans/GitHub_Integration.md


### Search Index Acceleration Wiring Addendum

Cross-component wiring for the sparse n-gram regex index that transparently accelerates grep and Search-panel regex.

Lifecycle, file-format, and remote-correctness canon remain owned by `Plans/storage-plan.md`, `Plans/GitHub_Integration.md`, and `Plans/Tools.md`. This addendum records cross-component edges only.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

**Grep tool <-> Index Engine wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Agent/subagent `grep` call | IndexEngine `query` | Tool invocation | pattern, path/glob filters -> candidate file IDs |
| Search-panel regex query | IndexEngine `query` | User executes find-in-files with regex ON | pattern, scope -> candidate file IDs |
| IndexEngine candidates | ripgrep verification | Query returns candidate set | file IDs -> paths -> verification on authoritative content -> final matches |
| PM-mediated file write | DirtyLayer `insert` | Tool write returns | path -> generation-aware dirty entry before write success is surfaced |
| File watcher event | DirtyLayer `insert` | External file change detected | path -> dirty entry (backup/dedup for PM writes) |
| Remote Git re-anchor | IndexBuilder `build_incremental` | staged dirty content + fetched diff ready | staged paths + `old_anchor..new_HEAD` diff -> changed-file set |

Freshness and dirty-layer wiring rules:
- PM-mediated writes insert into the dirty layer SYNCHRONOUSLY before returning success. This is the agent-write-then-grep CRITICAL FIX: agent tool writes, editor saves, and remote write relays add the written path before the caller can immediately grep, while file watchers remain backup/dedup for external changes.
- DirtyLayer storage is a `HashMap` with generation stamps, not a plain `HashSet`, so re-anchor clearing can distinguish entries created before and during a rebuild.
- On project open, background index build waits for the project-ready signal after file watcher, LSP, and Tantivy startup, then anchors to current Git `HEAD` / `SHA` or to a filesystem snapshot timestamp for non-Git projects.
- Crash recovery treats the dirty layer as in-memory cache state: if PM restarts and the anchor `SHA` / `HEAD` mismatch indicates movement, PM triggers automatic incremental rebuild. First grep after restart may use ripgrep fallback until rebuild completes, and there is no data loss because the index is only a cache.
- In MVP, remote cache refresh starts on project open, on a timer every 5 minutes after the previous fetch+build cycle completes, and on explicit pull or `/sync/refresh`; webhook or push notification remains aspirational. When fetch advances `HEAD`, PM immediately runs `git diff --name-only old_anchor..new_HEAD` (`name-only`) and inserts changed paths into the dirty layer BEFORE incremental rebuild. This closes the false-negative window between fetch and rebuild completion; generation-stamped entries are cleared only when the rebuild re-anchors safely.

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md

**Index build <-> Storage wiring:**

| Source | Target | Trigger | Data flow |
|---|---|---|---|
| Project open | IndexBuilder `build_full` or `validate` | Project-ready signal | project_id + current anchor -> validation or full build |
| Git fetch (remote) | IndexBuilder `build_incremental` | New commits detected | `old_anchor..new_HEAD` diff -> dirty paths -> incremental rebuild |
| `cmd.search.rebuild_index` | IndexBuilder `build_full` | User action or command | project_id -> full rebuild |
| Startup recovery | IndexSnapshot `load` | project open / app restart | highest valid generation -> checksum validation -> mmap / rebuild |
| IndexBuilder completion | ArcSwap publish | New generation ready | new `IndexSnapshot` -> atomic pointer swap through the `arc-swap` crate's production-proven, wait-free read-mostly `ArcSwap<T>` pattern used by tokio, hyper, and other production Rust projects |
| Status bar | IndexBuilder state | Build or refresh lasts >2s | build_state + progress -> `Indexing` / `Refreshing index` indicator |
| `cmd.search.evict_remote_cache` | RemoteCacheManager `evict_project` | User confirms per-project eviction | remove `r/{hash8}` cache root |
| Clear All Remote Caches (command binding pending Search owner resolution) | RemoteCacheManager `evict_all` | User confirms global clear | remove all remote cache roots |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/GitHub_Integration.md
## Route-aware wiring reconciliation

### Route-aware navigation and open-contract rows

<a id="wm-route-open-acceptance"></a>
#### Acceptance carry-through
- Carry selector precedence, reject rules, closed tab_id vocabulary, scoped resolver rules, route examples, ref-family split, and resume_url demotion into live route/open docs
- Carry Primitive:RouteTarget/OpenSubject and wrapper/canonical normalization into crosswalk and wiring docs

### Verification evidence hooks

<a id="wm-verification-evidence-acceptance"></a>
#### Acceptance carry-through
- Expand Wiring Matrix and GATE-010 to verify route args, wrapper normalization, stale revalidation, admissibility, and correlation passthrough
- Add structured gate-specific evidence details for route-aware verification

### Compatibility-only fallback marking

<a id="wm-compat-fallback-acceptance"></a>
#### Acceptance carry-through
- Mark timestamp/run/thread fallback logic as compatibility-only inside route/open contracts
- Keep ref-family split explicit when route/open normalization is transferred

### Catalog-owned normalization metadata

`Plans/UI_Command_Catalog.md` and `/UI_Command_Catalog.md` own command identity and alias metadata; Wiring Matrix rows consume that catalog ownership rather than duplicating route semantics. The matrix command-binding contract still exposes `ui_element_id`, `ui_command_id`, `handler_location`, and `expected_event_types`, but route-aware completeness requires each wrapper command to declare when it normalizes over canonical route/open semantics. This keeps `/open` meaning in the route contract while letting wiring/gates verify that the command row points at the catalog-owned normalization metadata.

`GATE-010` completeness includes `GATE` coverage for route/subject-aware navigation, stale-projection revalidation, wrapper-to-canonical normalization, admissibility, and correlation passthrough. The clean rule for `/gates` is catalog-owned normalization metadata consumed by wiring/gates, not a second routing schema inside the matrix.

Owner-level runtime records remain a demotion hazard for wiring. `tier_runtime_record`, tier-keyed `usage_record`, and tier-keyed `evidence_record` need owner-level demotion or replacement before generated wiring rows treat them as canonical producers or consumers.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/Wiring_Matrix.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### WM-002 - Document Authority And Compatibility Naming Guard

```yaml
plan_unit_id: WM-002
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Plans/Wiring_Matrix.md is the canonical wiring matrix owner document and preserves `PUPPET MASTER -- UI WIRING MATRIX SSOT`, the platform name `Puppet Master`, and older naming only as compatibility-only legacy naming.'
gui_related: true
gui_classification_reason: 'The span includes UI wiring matrix authority and naming rules for user-visible UI wiring docs.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
unblocks: []
acceptance_criteria:
- WM-002 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: wiring_doc_authority
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0003
preserved_exact_tokens:
- 'Wiring Matrix (Canonical)'
- 'Canonical owner-section requirements'
- 'Route/open compatibility-only fallback marking'
- 'PUPPET MASTER -- UI WIRING MATRIX SSOT'
- 'Puppet Master'
- 'legacy naming'
- 'do not quote it'
- 'Plans/DRY_Rules.md'
- 'Plans/Contracts_V0.md'
- 'Plans/Decision_Policy.md'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'Older naming exists only as legacy naming and must not be quoted as live platform naming.'
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/DRY_Rules.md'
- 'Plans/Contracts_V0.md'
- 'Plans/Decision_Policy.md'
```

### WM-003 - Wiring Matrix Scope And Schema Ownership

```yaml
plan_unit_id: WM-003
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'This document provides the wiring matrix template and examples, while real project wiring matrices are generated or maintained as JSON validated against `Plans/Wiring_Matrix.schema.json` and gated by `GATE-010`.'
gui_related: false
gui_classification_reason: 'The unit defines schema/gate ownership rather than visual presentation.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-002
unblocks: []
acceptance_criteria:
- WM-003 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: wiring_matrix_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0004
preserved_exact_tokens:
- '0. Scope'
- 'wiring matrix template and example entries'
- 'generated/maintained as JSON'
- 'Plans/Wiring_Matrix.schema.json'
- 'GATE-010'
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: SchemaID:Wiring_Matrix.schema.json, ContractName:Plans/UI_Wiring_Rules.md, Gate:GATE-010'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/UI_Wiring_Rules.md'
```

### WM-004 - Entry Template Contract

```yaml
plan_unit_id: WM-004
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Wiring matrix entries expose `ui_element_id`, `ui_location`, `ui_command_id`, `handler_location`, `expected_event_types`, `acceptance_checks`, and `evidence_required`, with JSON `entries` keyed by `ui_element_id` for unique interactive element IDs.'
gui_related: true
gui_classification_reason: 'The unit defines UI element and command wiring table fields for visible interactive elements.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-003
unblocks: []
acceptance_criteria:
- WM-004 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: entry_template
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0005
preserved_exact_tokens:
- 'ui_element_id'
- 'ui_location'
- 'ui_command_id'
- 'handler_location'
- 'expected_event_types'
- 'acceptance_checks'
- 'evidence_required'
- 'entries'
- 'map keyed by `ui_element_id`'
- 'btn.github.connect'
- 'Settings > GitHub/Auth'
- 'handlers::github_auth::connect'
- 'crate::core::handlers::auth::connect'
- '(none — UI-only)'
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: Primitive:UICommand, ContractName:Plans/Contracts_V0.md#7-uicommand, Gate:GATE-010'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Contracts_V0.md'
- 'Plans/UI_Command_Catalog.md'
```

### WM-005 - Catalog Example Rows

```yaml
plan_unit_id: WM-005
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The Markdown example rows remain `(EXAMPLE)` rows drawn from `Plans/UI_Command_Catalog.md`,
  preserving the listed command IDs for GitHub auth, LSP, widgets, graph selection/retry, orchestrator tab
  switching, and chat thread creation.


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: The unit preserves user-visible UI element example wiring rows.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
unblocks: []
acceptance_criteria:
- WM-005 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: example_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0006
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- Example Entries
- (EXAMPLE)
- btn.github.connect
- btn.github.disconnect
- menu.lsp.goto_def
- menu.lsp.find_refs
- btn.widget.add
- btn.widget.remove
- node.graph.select
- btn.graph.retry
- tab.orchestrator.switch
- btn.chat.new
- cmd.github.connect
- cmd.github.disconnect
- cmd.lsp.goto_definition
- cmd.lsp.find_references
- cmd.widget.add
- cmd.widget.remove
- cmd.graph.select_node
- cmd.graph.retry_node
- cmd.orchestrator.switch_tab
- cmd.chat.new
negative_constraints:
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/UI_Command_Catalog.md, SchemaID:Wiring_Matrix.schema.json'
- 'ContractRef: UICommand:cmd.github.connect, UICommand:cmd.github.disconnect, UICommand:cmd.lsp.goto_definition,
  UICommand:cmd.lsp.find_references, UICommand:cmd.widget.add, UICommand:cmd.widget.remove, UICommand:cmd.graph.select_node,
  UICommand:cmd.graph.retry_node, UICommand:cmd.orchestrator.switch_tab, UICommand:cmd.chat.new'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
```

### WM-006 - Json Example Shape

```yaml
plan_unit_id: WM-006
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The JSON example preserves `pm.wiring_matrix.v0`, representative keyed entries, schema linkage, expected events, acceptance checks, evidence paths, and EventRecord linkage.'
gui_related: true
gui_classification_reason: 'The JSON examples describe UI element records and their event wiring.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
unblocks: []
acceptance_criteria:
- WM-006 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: json_example
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0007
preserved_exact_tokens:
- 'JSON Example'
- 'pm.wiring_matrix.v0'
- 'generated_at'
- 'btn.github.connect'
- 'menu.lsp.goto_def'
- 'btn.widget.add'
- 'auth.github.device_code.issued'
- 'auth.github.token.polling'
- 'auth.github.authenticated'
- 'auth.github.failed'
- 'tool.invoked'
- 'evidence/wiring/cmd.github.connect.json'
- 'evidence/wiring/cmd.lsp.goto_definition.json'
- 'evidence/wiring/cmd.widget.add.json'
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: SchemaID:Wiring_Matrix.schema.json, ContractName:Plans/Contracts_V0.md#EventRecord'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Contracts_V0.md'
```

### WM-007 - Gate 010 Schema Verification

```yaml
plan_unit_id: WM-007
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'GATE-010 verifies wiring matrix entries by running JSON Schema validation against `Plans/Wiring_Matrix.schema.json` before further wiring checks.'
gui_related: false
gui_classification_reason: 'The unit defines validation gate behavior rather than GUI presentation.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-003
unblocks: []
acceptance_criteria:
- WM-007 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: gate010_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0008
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0009
preserved_exact_tokens:
- '4. Verification'
- 'GATE-010'
- 'Plans/Progression_Gates.md'
- '4.1 Schema validation'
- 'MUST validate'
- 'Plans/Wiring_Matrix.schema.json'
- 'first check'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Progression_Gates.md'
```

### WM-008 - Gate 010 Coverage And Uniqueness

```yaml
plan_unit_id: WM-008
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'GATE-010 requires every catalog `cmd.*` ID to have at least one wiring entry, treats stale research-session, web-tool, or terminal aliases as failures, and enforces one unique `ui_element_id` key/value per entry.'
gui_related: false
gui_classification_reason: 'The unit defines gate coverage and uniqueness validation rather than GUI presentation.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
- DL-181
unblocks: []
acceptance_criteria:
- WM-008 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: gate010_coverage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0011
preserved_exact_tokens:
- '4.2 Coverage'
- 'Every `cmd.*` ID'
- 'at least one wiring matrix entry'
- 'Research-session'
- 'web-tool'
- 'terminal command identity'
- 'stale local command aliases'
- 'verification failures'
- 'cmd.dev.start_session'
- 'cmd.dev.stop_session'
- 'reveal'
- 'show'
- 'rerun'
- 'split'
- 'close'
- 'clear'
- 'restart'
- 'terminate'
- 'kill'
- 'detach'
- 'reattach'
- 'focus-session'
- 'w-20260316-160450'
- '4.2.1 One element, one command enforcement'
- 'ui_element_id'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'The `detach`, `reattach` and `focus-session` tokens above are kept for lineage only: since DL-181 they name retired or alias ids with no wiring row (`Plans/Commands_System.md#CS-101`).'
- 'Old work-item ledger `w-20260316-160450` lines 748-941 may be source-lineage evidence only and does not replace generated JSON entries.'
stale_retired_dispositions:
- 'Stale local command aliases for research-session, web-tool, or terminal command identity are verification failures, not compatibility shortcuts.'
- 'Amended 2026-10-09 (DL-181): terminal coverage is the one-session-per-tab set of WM-091; detach, reattach and focus-session are retired or alias ids with no row (CS-101).'
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/UI_Command_Catalog.md'
- 'Plans/Tools.md'
```

### WM-009 - Handler And Event Validation

```yaml
plan_unit_id: WM-009
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'GATE-010 requires each `handler_location` to resolve to an existing handler path and requires dispatch tests for non-empty `expected_event_types` that assert declared events in order and no undeclared events.'
gui_related: false
gui_classification_reason: 'The unit defines handler and event validation mechanics rather than GUI presentation.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-009 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Each handler_location resolves to an existing handler path."
- "A dispatch test with non-empty expected_event_types asserts the declared events in order and asserts no undeclared events."
- "A handler_location that resolves to no existing path does not pass the handler-resolution gate."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: handler_event_validation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0013
preserved_exact_tokens:
- '4.3 Handler resolution'
- 'handler_location'
- 'MUST resolve'
- 'puppet-master-rs/src/'
- '(crate::)?module(::submodule)+::function'
- 'ui_element_id'
- 'ui_command_id'
- 'unresolved `handler_location`'
- 'candidate files/modules inspected'
- '4.4 Event tests'
- 'expected_event_types'
- 'declared event types'
- 'expected order'
- 'no undeclared event types'
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: Gate:GATE-010, Invariant:INV-011, Invariant:INV-012, SchemaID:Wiring_Matrix.schema.json'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Progression_Gates.md'
- 'Plans/Contracts_V0.md'
```

### WM-010 - Gate Schema Owner Boundary

```yaml
plan_unit_id: WM-010
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The wiring matrix preserves gate/schema and owner limits for `cmd.runtime.*`, `correlation_id`, `allowed_action_ids[]`, route-aware evidence, extraction hazards, runtime owner references, command/wiring ownership, and route/open compatibility references without becoming a general runtime schema.'
gui_related: true
gui_classification_reason: 'The unit includes GUI command IDs, route/open evidence, and UI/runtime wiring ownership boundaries.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-010 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: gate_owner_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0014
preserved_exact_tokens:
- '4.5 Gate/schema limits and owner references'
- 'cmd.runtime'
- 'cmd.runtime.*'
- 'stale-projection revalidation'
- 'correlation_id'
- 'allowed_action_ids'
- 'allowed_action_ids[]'
- 'Wiring_Matrix.schema.json'
- 'schema.json'
- '/matrix/gate'
- 'deprecated-vs-canonical command-family status'
- 'regex-style scans'
- 'cmd.*.json'
- 'cmd.panel.switch'
- '/gate/evidence'
- 'GATE'
- 'GATE-010'
- '/route'
- 'OpenSubject'
- 'cmd.nav'
- 'cmd.nav.*'
- 'scheduler.pass'
- 'attempt.started'
- 'attempt.completed'
- 'node.blocked'
- 'safe_point'
- 'safe_point.*'
- 'attempt_record'
- 'blocked_projection'
- 'cmd.chat.run_user_command'
- '/compact'
- '/mode'
- 'runtime-mode'
- 'slash-command'
- 'IDs'
- 'GUI'
- '{ mode }'
- '/wiring'
- '/recovery'
- '/open'
- 'tab_id'
- 'resume_url'
- '/prohibited'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'Route/open compatibility evidence references Contracts_V0 for `/open`, `tab_id`, `resume_url`, and `/prohibited` serialization classes.'
stale_retired_dispositions:
- 'Extraction hazards and stale projection revalidation are gate failures rather than compatibility shortcuts.'
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/UI_Wiring_Rules.md'
- 'Plans/Contracts_V0.md'
- 'Plans/Progression_Gates.md'
- 'Plans/storage-plan.md'
- 'Plans/Prompt_Pipeline.md'
- 'Plans/Runtime_Artifacts_Panel.md'
- 'Plans/assistant-chat-design.md'
- 'Plans/UI_Command_Catalog.md'
- 'Plans/FileManager.md'
```

### WM-011 - Scheduler Analysis Wiring Row

```yaml
plan_unit_id: WM-011
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The scheduler analysis producer/consumer path wires canonical event `scheduler.pass` with legacy alias `run.scheduler_analysis` from executor/orchestrator scheduler pass to Run Graph queue-analysis, storage `scheduler_pass_record`, usage/analytics dashboard, and `scheduler_pass.{run_id}.{scheduler_pass_id}` projection.'
gui_related: true
gui_classification_reason: 'The unit links runtime scheduler events to user-visible Run Graph and dashboard consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-011 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A new scheduler pass emits canonical `scheduler.pass`, and a producer that still emits `run.scheduler_analysis` is out of contract because that name is a legacy alias accepted only during migration."
- "A `scheduler.pass` event reaches the Run Graph queue-analysis panel, the storage `scheduler_pass_record`, the usage/analytics dashboard and the `scheduler_pass.{run_id}.{scheduler_pass_id}` projection."
- "The scheduler pass row carries a `wake_reason` from the values `scheduler.pass` owns, which include the startup recovery and watchdog recheck cases."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_event_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0016
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0017
preserved_exact_tokens:
- 'Scheduler/Remediation/Event Wiring Addendum'
- 'producer -> consumer paths'
- 'scheduler.pass'
- 'run.scheduler_analysis'
- 'executor/orchestrator scheduler pass'
- 'Run Graph View queue-analysis panel'
- 'scheduler_pass_record'
- 'usage/analytics dashboard'
- 'scheduler_pass.{run_id}.{scheduler_pass_id}'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/storage-plan.md'
- 'Plans/usage-feature.md'
```

### WM-012 - Blocked Unblocked Wiring Rows

```yaml
plan_unit_id: WM-012
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Blocked/unblocked wiring rows cover `node.blocked`, `node.unblocked`, `wizard.blocked`, and `wizard.unblocked` with legacy aliases `run.node_blocked` and `run.node_unblocked`, producing blocked projections for Run Graph, assistant chat, dashboard counts, and storage.'
gui_related: true
gui_classification_reason: 'The unit routes blocked/unblocked events to visible Run Graph, chat, and dashboard consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-012 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A blocked node's projection is written under the canonical key blocked_projection.v1:{project_id}:{node_id} with blocked reason, family, approval scope and allowed actions, and blocked_projection.{run_id}.{node_id}.{blocked_sequence} is a migration-read alias only."
- "`node.blocked` reaches the Run Graph node badge/detail, the assistant-chat `blocked_notice`, the dashboard blocked-count badge and storage, and `run.node_blocked` is lineage only beside it."
- "Blocked-episode identity is anchored by run, node and blocked sequence, so a tier boundary or a page-local approval grouping does not stand in for it (CV-218)."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_event_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0018
preserved_exact_tokens:
- 'Blocked/unblocked'
- 'node.blocked'
- 'node.unblocked'
- 'wizard.blocked'
- 'wizard.unblocked'
- 'run.node_blocked'
- 'run.node_unblocked'
- 'executor/orchestrator blocked-state manager'
- 'Run Graph View node badge/detail'
- 'assistant-chat blocked_notice'
- 'dashboard blocked-count badge'
- 'blocked_projection'
- 'blocked_projection.{run_id}.{node_id}.{blocked_sequence}'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'Legacy aliases `run.node_blocked` and `run.node_unblocked` are lineage only beside canonical blocked events.'
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/assistant-chat-design.md'
- 'Plans/storage-plan.md'
```

### WM-013 - Safe Point Wiring Rows

```yaml
plan_unit_id: WM-013
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Safe-point wiring rows cover mutation-capable attempt dispatcher or retry controller production of `safe_point.created` and `safe_point.restored` to runtime recovery logic, Run Graph detail, and audit/debug surfaces.'
gui_related: true
gui_classification_reason: 'The unit routes safe-point runtime events to user-visible Run Graph and audit/debug consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-013 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A safe_point.created or safe_point.restored event is produced by the mutation-capable attempt dispatcher or by the retry controller, and is wired to runtime recovery logic."
- "A safe_point.restored event reaches the Run Graph detail panel and the audit/debug surfaces."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_event_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0019
preserved_exact_tokens:
- 'Safe points'
- 'mutation-capable attempt dispatcher'
- 'retry controller'
- 'safe_point.created'
- 'safe_point.restored'
- 'runtime recovery logic'
- 'Run Graph detail panel'
- 'audit/debug surfaces'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/Executor_Protocol.md'
```

### WM-014 - Remediation And Degradation Wiring Rows

```yaml
plan_unit_id: WM-014
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Remediation and degradation wiring rows cover `remediation.spawned`, `remediation.resolved`, and `plan.decomposition_degraded`, preserving remediation lineage storage, Run Graph, dashboard, wizard/interview planning UI, storage projections, and audit/debug consumers.'
gui_related: true
gui_classification_reason: 'The unit routes remediation/degradation events to visible Run Graph, dashboard, wizard/interview, and audit/debug consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-014 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "The remediation.spawned and remediation.resolved wiring rows connect the remediation manager to lineage storage, the Run Graph remediation tree and the dashboard remediation badge."
- "The plan.decomposition_degraded row connects the draft decomposition/planning pipeline to the wizard/interview planning UI, storage projections and audit/debug surfaces."
- "A remediation row uses remediation.spawned or remediation.resolved as its canonical event name. The older run.remediation_started and run.remediation_completed remain lineage aliases."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_event_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0020
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0021
preserved_exact_tokens:
- 'Remediation lineage'
- 'remediation.spawned'
- 'remediation.resolved'
- 'run.remediation_started'
- 'run.remediation_completed'
- 'remediation manager'
- 'remediation_lineage_record'
- 'dashboard remediation badge'
- 'remediation.{run_id}.{remediation_root_id}'
- 'Degradation evidence'
- 'plan.decomposition_degraded'
- 'draft decomposition/planning pipeline'
- 'wizard/interview planning UI'
- 'storage projections'
- 'audit/debug surfaces'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'Legacy aliases `run.remediation_started` and `run.remediation_completed` are lineage only beside canonical remediation events.'
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/storage-plan.md'
- 'Plans/Orchestrator_Page.md'
```

### WM-015 - Runtime Recovery Packet Wiring

```yaml
plan_unit_id: WM-015
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Runtime recovery wiring requires explicit producers, handlers, projection consumers, UI command handlers, and packet-field traceability from runtime event producers through run graph, orchestrator summaries, chat banners, and history/evidence tabs.'
gui_related: true
gui_classification_reason: 'The unit wires runtime recovery data to multiple user-visible UI consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-011
- WM-012
- WM-013
- WM-014
unblocks: []
acceptance_criteria:
- WM-015 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "For each new runtime recovery packet field, the matrix identifies its producer and traces the field to its UI consumer."
- "The matrix identifies the UI command handler for each recovery action that opens queue analysis, attempt details or remediation lineage, resumes blocked work, retries, or restores a safe point and retries."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_recovery_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0022
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0023
preserved_exact_tokens:
- 'Runtime recovery wiring requirements'
- 'runtime packet'
- 'Runtime recovery wiring minimum rows'
- 'scheduler.pass'
- 'attempt.started'
- 'attempt.completed'
- 'node.blocked'
- 'safe_point.created'
- 'safe_point.restored'
- 'remediation.spawned'
- 'remediation.resolved'
- 'projection consumers'
- 'run graph'
- 'orchestrator summaries'
- 'chat banners'
- 'history/evidence tabs'
- 'queue-analysis open'
- 'attempt details open'
- 'blocked resume'
- 'retry'
- 'safe-point restore-and-retry'
- 'remediation lineage open'
- 'trace every new packet field'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/Orchestrator_Page.md'
- 'Plans/assistant-chat-design.md'
```

### WM-016 - Canonical Runtime Event Rows

```yaml
plan_unit_id: WM-016
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Canonical runtime event rows use `Plans/Contracts_V0.md` identities for scheduler, attempts, blocked/prerequisite, remediation, and graph lock/integrity events, including persisted `attempt_record` and consumers across storage, Run Graph, Orchestrator Page, history/evidence, scheduler, recovery, executor admission, progression gates, and blocked/replan surfaces.'
gui_related: true
gui_classification_reason: 'The unit routes canonical runtime event rows to user-visible and runtime consumers.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-015
unblocks: []
acceptance_criteria:
- WM-016 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "The scheduler.pass wiring row identifies the pass by scheduler_pass_id and names the storage pass projection, Run Graph, Orchestrator Page and analytics/debug surfaces as consumers."
- "The attempt.started and attempt.completed wiring rows identify attempt_record as the persisted record and include history/evidence tabs among their consumers."
- "The run.graph_integrity_failed wiring row uses the Contracts event identity and names executor admission, progression gates and blocked/replan surfaces among its consumers."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: canonical_runtime_events
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0024
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0025
preserved_exact_tokens:
- 'Canonical Runtime Event Wiring Canonical Alignment'
- 'Plans/Contracts_V0.md'
- 'scheduler/executor'
- 'scheduler.pass'
- 'scheduler_pass_id'
- 'attempt.started'
- 'attempt.completed'
- 'attempt_record'
- 'node.blocked'
- 'node.unblocked'
- 'node.prerequisite_resolved'
- 'remediation.spawned'
- 'remediation.resolved'
- 'run.graph_canonical_locked'
- 'run.graph_integrity_failed'
- 'executor admission logic'
- 'progression gates'
- 'blocked/replan surfaces'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Contracts_V0.md'
- 'Plans/storage-plan.md'
- 'Plans/Run_Graph_View.md'
- 'Plans/Orchestrator_Page.md'
- 'Plans/Progression_Gates.md'
```

### WM-017 - Recovery Ui Action Binding

```yaml
plan_unit_id: WM-017
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Recovery UI handlers are keyed by canonical `allowed_action_id` families before binding domain-specific command IDs through blocked payload metadata.'
gui_related: true
gui_classification_reason: 'The unit defines user-visible recovery UI handler command binding.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-015
- WM-016
unblocks: []
acceptance_criteria:
- WM-017 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A recovery UI handler is keyed by its canonical allowed_action_id family before it binds a domain-specific command ID."
- "A domain-specific recovery command ID binds through blocked payload metadata, so the action a user can trigger comes from the recorded action family."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: ui_action_binding
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0026
preserved_exact_tokens:
- 'UI command handler rule'
- 'Recovery UI handlers'
- 'canonical `allowed_action_id` families'
- 'domain-specific command ids'
- 'blocked payload metadata'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/UI_Command_Catalog.md'
- 'Plans/Contracts_V0.md'
```

### WM-018 - Context Lens Wiring Rows

```yaml
plan_unit_id: WM-018
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Context Lens wiring rows preserve thread-local multi-select in all modes and explicit `Subcompact` apply/revert semantics, including mode toggle, target selection, export/revoke, Debug Automation banner, browser takeover, and investigation cancellation commands.'
gui_related: true
gui_classification_reason: 'The unit defines user-visible Context Lens and Debug investigation command wiring rows.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-007
unblocks: []
acceptance_criteria:
- WM-018 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Context Lens multi-select stays thread-local in every mode."
- "Subcompact apply and revert stay explicit steps, distinct from automatic dynamic context shrinking."
- "The Context Lens rows include the mode toggle, target selection, export/revoke, Debug Automation banner, browser takeover and investigation cancellation commands."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: context_lens_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0028
preserved_exact_tokens:
- 'Context Lens minimum rows'
- 'cmd.chat.context_lens.toggle'
- 'cmd.chat.context_lens.set_mode'
- 'cmd.chat.context_lens.turn_off'
- 'cmd.chat.context_lens.toggle_message_selection'
- 'cmd.chat.context_lens.clear_selection'
- 'cmd.chat.context_lens.apply_subcompact'
- 'cmd.chat.context_lens.revert_subcompact'
- 'mute'
- 'focus'
- 'subcompact'
- 'Subcompact'
- 'explicit-apply'
- 'automatic dynamic context shrinking'
- 'cmd.chat.mode'
- 'cmd.chat.open_debug_target_picker'
- 'cmd.chat.export_investigation_bundle'
- 'cmd.chat.revoke_investigation_item'
- 'cmd.runtime.approve'
- 'cmd.runtime.resume_after_prerequisite'
- 'cmd.runtime.retry_now'
- 'cmd.browser.stop_agent_keep_browser'
- 'cmd.browser.promote_to_normal_browsing'
- 'cmd.runtime.abort_run'
negative_constraints:
- 'Context Lens wiring must remain thread-local, support multi-select in all modes, and keep `Subcompact` as explicit apply/revert distinct from automatic dynamic context shrinking.'
preserved_contractrefs:
- 'ContractRef: Context Lens wiring MUST remain thread-local, must support multi-select in all modes, and must keep `Subcompact` as an explicit apply/revert path distinct from automatic dynamic context shrinking. [Source: assistant-chat-design.md#176-context-lens-mute--focus--subcompact; Prompt_Pipeline.md#dynamic-context-shrinking]'
- 'ContractRef: Wiring rows for Context Lens MUST remain aligned with command IDs, chat placement, and overlay persistence semantics; a packet may not leave those elements split between unrelated addenda. [Source: UI_Command_Catalog.md#context-lens-command-set; FinalGUISpec.md#context-lens-placement-and-behavior]'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/assistant-chat-design.md'
- 'Plans/Prompt_Pipeline.md'
- 'Plans/UI_Command_Catalog.md'
- 'Plans/FinalGUISpec.md'
- 'Plans/storage-plan.md'
```

### WM-019 - Project Thread Minimum Rows

```yaml
plan_unit_id: WM-019
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Minimum required rows cover project switcher, thread details, compaction, restore branch,
  and related shell/chat/history command wiring without losing canonical project/thread identity, including
  explicit Compact Now dispatch, result/receipt-backed visible degraded-state wiring with no unregistered context.compaction.*
  EventRecord, and command-result statuses for already_running, cancelled, no_op, unavailable, retry_scheduled,
  completed, and failed. Amended 2026-10-29 (PM7): B1/B6: title-bar project box adds producers for cmd.project.switch_active_tab
  and cmd.project.open_in_new_workspace_tab, retaining Projects view/palette as primary and the same project/workspace
  owner.


  Current projects-refresh contract: One Permissions admission distinguishes actual human, task mode and human-approved
  build_grant. YOLO permits ordinary push/publish and needed create without another ordinary yes; force-with-lease
  only on a PM-created-for-this-work branch, never main/default/protected. Retain risky asks outside an exact
  grant-created-resource exception and retain FileSafe/trust/secrets/DAE/capabilities/explicit Always. Approve/expand/renew
  a Project build grant remains human-only and binds exact Plan/hash/build/resources/permission/Stop; cleanup
  requires verified created UID/generation. What the build did is the existing ObservableWork/History projection;
  Start/Stop stay with the run owner, no new build event/log engine. Preview, target/receipt links and truthful
  Undo/No safe Undo remain visible. The exact consumer contract is UCC-217/WM-103 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: The unit defines user-visible project/thread command wiring rows.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
unblocks: []
acceptance_criteria:
- WM-019 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- 'B1/B6: minimum Project switcher result row and Project switcher alternate action include the title-bar Project
  box ordinary-pick and Ctrl/Cmd+Enter producers routed through UCC-209/CS-105 to their sole project/workspace
  owner.'
- 'B1/B2/B6: project-box ordinary and Ctrl/Cmd+Enter activations select the switch/new-tab commands respectively;
  Ctrl+Shift+P opens only, retaining stable project/workspace identity and Projects view/palette as primary.'
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-217; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: promoted_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0030
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/compaction_compile_readiness_matrix.json:cmp-automated-testing-acceptance
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0094
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- Minimum required rows
- project switcher
- thread details
- compaction
- Compact Now
- context.compaction.failed
- already_running
- cancelled
- no_op
- retry_scheduled
- restore branch
- cmd.chat
- cmd.project
- cmd.history
- thread
- project
- shell
- history
negative_constraints:
- The preserved context.compaction.failed token is historical source lineage and must not be emitted or registered
  as an EventRecord family.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- The former context.compaction.failed event wording is retired; the production row uses command result/receipt
  projection and an empty expected_event_types list.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
```

### WM-020 - Browser Command Rows

```yaml
plan_unit_id: WM-020
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Browser command rows cover browser open/focus/detach, DevTools, share/capture, takeover, pause/continue/stop/promote, screenshot capture, and recovery commands while preserving browser-session identity.'
gui_related: true
gui_classification_reason: 'The unit defines user-visible browser command wiring rows.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
unblocks: []
acceptance_criteria:
- WM-020 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: browser_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0030
preserved_exact_tokens:
- 'cmd.browser.focus_browser_tab'
- 'Focus Browser'
- 'cmd.browser.detach_browser_tab'
- 'Detach Browser'
- 'cmd.browser.open_devtools'
- 'Open DevTools'
- 'cmd.browser.toggle_devtools_dock'
- 'Toggle DevTools Dock'
- 'cmd.browser.share_with_agent'
- 'cmd.browser.revoke_share_with_agent'
- 'cmd.browser.pick_element_for_chat'
- 'cmd.browser.add_selection_to_chat'
- 'cmd.browser.add_selection_screenshot_to_chat'
- 'cmd.browser.add_selection_full_screenshot_to_chat'
- 'cmd.browser.add_screenshot_to_chat'
- 'cmd.browser.add_full_screenshot_to_chat'
- 'cmd.browser.take_over'
- 'Pause Agent'
- 'Let agent continue'
- 'Stop agent and keep browser'
- 'cmd.browser.promote_to_normal_browsing'
- 'cmd.browser.reopen'
- 'cmd.browser.retry'
- 'cmd.browser.keep_closed'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Section15_MVP_Promoted_Features_Spec.md'
- 'Plans/Runtime_Artifacts_Panel.md'
- 'Plans/FinalGUISpec.md'
```

### WM-021 - Terminal Dev And Catalog Rows

```yaml
plan_unit_id: WM-021
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Terminal, dev, and catalog wiring rows cover terminal open/reveal/show/rerun/focus/clear/restart/terminate/kill commands for one session per tab, dev session start/stop/restart/status commands, and catalog install/remove lifecycle commands. Amended 2026-10-09 (DL-181): the detach/new/split/add/embed/move/rename/pin/close/reattach terminal rows of the sections, workgroups, sub-tabs, panes and editor terminal stack model are retired and stay in the runtime-recovery table as lineage; a terminal tab is opened, moved, renamed, pinned, split and closed by the panel tab rows of WM-090, and the controls inside it are WM-091.'
gui_related: true
gui_classification_reason: 'The unit defines user-visible terminal, dev, and catalog command wiring rows.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- DL-181
unblocks: []
acceptance_criteria:
- WM-021 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: terminal_dev_catalog_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0030
preserved_exact_tokens:
- 'cmd.terminal.open'
- 'cmd.terminal.show'
- 'cmd.terminal.rerun'
- 'cmd.terminal.detach'
- 'cmd.terminal.new_tab'
- 'cmd.terminal.activate_workgroup'
- 'cmd.terminal.activate_subtab'
- 'cmd.terminal.reorder_workgroup'
- 'cmd.terminal.reorder_subtab'
- 'cmd.terminal.split_pane'
- 'cmd.terminal.add_leaf'
- 'cmd.terminal.embed_in_editor'
- 'cmd.terminal.remove_from_editor'
- 'cmd.terminal.undock_all_from_editor'
- 'cmd.terminal.focus_session'
- 'cmd.terminal.move_tab_to_section'
- 'cmd.terminal.rename_tab'
- 'cmd.terminal.pin_tab'
- 'cmd.terminal.close_pane'
- 'cmd.terminal.close_tab'
- 'cmd.terminal.clear_scrollback'
- 'cmd.terminal.restart_session'
- 'cmd.terminal.terminate_session'
- 'cmd.terminal.kill_session'
- 'cmd.terminal.detach_section'
- 'cmd.terminal.reattach_section'
- 'cmd.dev.start_session'
- 'cmd.dev.stop_session'
- 'cmd.dev.restart_session'
- 'cmd.dev.show_output'
- 'cmd.dev.show_problems'
- 'cmd.dev.show_ports'
- 'cmd.catalog.install_item'
- 'cmd.catalog.remove_item'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- 'The preserved tokens cmd.terminal.detach, new_tab, activate_workgroup, activate_subtab, reorder_workgroup, reorder_subtab, split_pane, add_leaf, embed_in_editor, remove_from_editor, undock_all_from_editor, move_tab_to_section, rename_tab, pin_tab, close_pane, close_tab, detach_section and reattach_section are retired ids kept as lineage; cmd.terminal.restart_session is a retired spelling of cmd.terminal.restart_replace and cmd.terminal.focus_session an alias of cmd.terminal.focus (UCC-201, UCC-202).'
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-181): the terminal rows of the sections and workgroups model retire; one session per tab keeps open, reveal, show, rerun, focus, clear_scrollback, restart_replace, terminate_session and kill_session.'
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Section15_MVP_Promoted_Features_Spec.md'
- 'Plans/storage-plan.md'
- 'Plans/UI_Command_Catalog.md'
```

### WM-022 - Terminal Identity Constraints

```yaml
plan_unit_id: WM-022
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Terminal wiring preserves terminal workspace/session identity, distinguishing content-only actions from destructive workspace mutations, preserving `/replacement`, `/close`, `/disconnected/review-only`, `Concepts/PMConcept.html` GUI lineage, and the rule that split-parent opacity effects must not dim terminal grids. Amended 2026-10-09 (DL-181): the drag/drop layout concepts of workgroups, sub-tabs, split-pane trees and editor terminal stacks are retired; a terminal tab is moved, split and resized as a panel tab (WM-090), moving, collapsing, maximizing or hiding it never touches its session (SMPFS-180), and no drag, reorder or split preview dims a terminal''s screen.'
gui_related: true
gui_classification_reason: 'The unit preserves user-visible terminal identity, layout, and GUI concept lineage constraints.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-021
- DL-181
unblocks: []
acceptance_criteria:
- WM-022 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Terminal wiring keeps terminal workspace state and terminal session identity apart, so a layout move does not change the session identity."
- "Content-only terminal actions stay distinguished from destructive workspace mutations."
- "A split-parent opacity effect does not dim a terminal grid during a reorder or drag."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: terminal_identity_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0030
preserved_exact_tokens:
- 'Terminal wiring owner split'
- 'Section15_MVP_Promoted_Features_Spec.md §3.14'
- 'terminal_workspace_state'
- 'terminal_session_record'
- 'terminal_command_block'
- 'dev_session_record'
- 'restart'
- '/replacement'
- 'replace-with-new-terminal'
- '/close'
- '/disconnected/review-only'
- 'clear'
- '/reset'
- 'Concepts/PMConcept.html'
- '/drop'
- '/center/right'
- '/right'
- '/resizers'
- 'command-log removal'
- 'must not dim terminal grids'
negative_constraints:
- 'Split-parent opacity effects must not dim terminal grids during reorder or drag operations.'
preserved_contractrefs: []
compatibility_only_notes:
- 'Concepts/PMConcept.html is GUI concept lineage only while preserving implied command coverage.'
- 'Retired 2026-10-09 (DL-181), lineage only: /workgroup, /subtab, split-pane tree operations, multi-panel terminal stacks and accent-led subtab focus.'
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-181): the workgroup, sub-tab, split-pane tree and terminal stack layout tokens leave the preserved tokens; the identity rules and the no-dimming rule hold for terminal tabs in panels.'
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/Section15_MVP_Promoted_Features_Spec.md'
- 'Plans/storage-plan.md'
```

### WM-023 - Browser Session Capture And Recovery Invariants

```yaml
plan_unit_id: WM-023
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Browser wiring invariants preserve stale source cleanup and PM-native ordinary Browser Program capture, DevTools, takeover, and recovery behavior while structurally denying protected AuthBrowserSession generic navigation, capture, recording, inspection, persistence, artifact, agent/tool, and restore wiring.'
gui_related: true
gui_classification_reason: 'The unit defines user-visible browser session, capture, takeover, DevTools, and recovery invariants.'
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-020
unblocks: []
acceptance_criteria:
- WM-023 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- Ordinary and protected-auth subjects are discriminated before command selection; protected_auth has no generic browser command row.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_199
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: browser_invariants
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0031
preserved_exact_tokens:
- 'Browser session, capture, and recovery wiring invariants'
- 'newfeatures.md §15.18'
- 'trust-tier'
- '/trust-tier'
- 'permission-layer `/capability-degradation`'
- 'CEF-class, tab-first, in-app `/browser` model'
- 'workspace_preview'
- 'detached_preview'
- 'automation_session'
- 'auth_session'
- '/cookie'
- 'Take over and pause agent'
- 'Let agent continue'
- 'Stop agent and keep browser'
- '/stop/take-over'
- '/stop/take'
- 'chip-based'
- 'share-to-chat'
- 'non-auto-send'
- '/highlight/share-to-chat'
- '/elements'
- '/selection'
- '/DOM'
- 'Add Selection to Chat'
- 'Pick Element for Chat'
- 'Add Selection + Screenshot'
- 'Add Element + Screenshot'
- '/trace/video'
- 'Open DevTools'
- 'Toggle DevTools Dock'
- 'runtime_unavailable'
negative_constraints:
- 'auth_session is not general-purpose browsing state, is not auto-restored, must not auto-close or auto-complete on presumed success.'
- 'Ordinary clicks do not inject `/context`.'
- 'Automation/auth sessions never auto-resume active work, auth never auto-completes.'
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/UI_Command_Catalog.md'
compatibility_only_notes:
- 'Stale `Plans/newfeatures.md §15.18` and `/newfeatures.md` references are cross-reference cleanup lineage only.'
stale_retired_dispositions: []
owner_hints:
- 'Plans/Wiring_Matrix.md'
- 'Plans/storage-plan.md'
- 'Plans/assistant-chat-design.md'
- 'Plans/Runtime_Artifacts_Panel.md'
- 'Plans/Section15_MVP_Promoted_Features_Spec.md'
- 'Plans/FinalGUISpec.md'
- 'Plans/Permissions_System.md'
- 'Plans/UI_Command_Catalog.md'
```
### WM-024 - Debug Investigation Minimum Rows

```yaml
plan_unit_id: WM-024
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Debug Mode and Investigation Context wiring requires the listed cmd.chat.mode, cmd.chat.open_debug_target_picker, investigation export/revoke, cmd.runtime.* approval/resume/retry/abort rows, and browser stop/promote rows, including explicit-confirmation and stop_reason_code = investigation.cancelled_by_user.
gui_related: true
gui_classification_reason: The unit defines user-visible Debug Mode and Investigation Context command rows and attention-surface actions.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-018
- WM-020
- WM-023
unblocks: []
acceptance_criteria:
- WM-024 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "The Debug investigation wiring includes cmd.chat.mode, cmd.chat.open_debug_target_picker, investigation export and revoke, the cmd.runtime.* approval, resume, retry and abort rows, and the browser stop and promote rows."
- "Investigation cancellation carries explicit confirmation and records stop_reason_code = investigation.cancelled_by_user."
- "A browser promotion of the automation session is an explicit user-confirmed action and never a silent one, and a Protected AuthBrowserSession is never promoted."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: debug_investigation_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0032
preserved_exact_tokens:
- Debug investigation minimum rows
- cmd.chat.mode
- /mode debug
- cmd.chat.open_debug_target_picker
- cmd.chat.export_investigation_bundle
- cmd.chat.revoke_investigation_item
- cmd.runtime.approve
- cmd.runtime.resume_after_prerequisite
- cmd.runtime.retry_now
- cmd.browser.stop_agent_keep_browser
- cmd.browser.promote_to_normal_browsing
- explicit-confirmation
- cmd.runtime.abort_run
- stop_reason_code = investigation.cancelled_by_user
negative_constraints:
- Do not silently promote the automation/auth session.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/assistant-chat-design.md
- Plans/storage-plan.md
```

### WM-025 - Assistant Worktree Lifecycle Wiring

```yaml
plan_unit_id: WM-025
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Chat-to-WorktreeManager wiring covers create/remove/merge/create-pr flows, auto-create via
  branching.assistant_auto_worktree, Settings Clean up now (branching.worktrees.cleanup-now)
  dispatching cmd.git.worktree.cleanup_assistant to WorktreeManager
  (handlers::git::worktree_cleanup_assistant) to sweep eligible assistant worktrees under enabled
  rules and W.7 protections and return removed, kept, and unlinked counts, and preservation of
  thread_id, branch/base refs, worktree_id, and path data flow; the Bind Existing list flow
  (list_worktrees) is retired by DL-335 and not wired.
gui_related: true
gui_classification_reason: The unit covers user-visible chat header, dropdown, merge dialog, PR, and Source Control worktree actions.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-019
unblocks: []
acceptance_criteria:
- WM-025 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: assistant_worktree_lifecycle
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0033
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0034
preserved_exact_tokens:
- Source Control, GitHub Actions, and Docker Manager Wiring Addendum (2026-03-12)
- Assistant Worktree Wiring Addendum
- Chat ↔ WorktreeManager wiring
- Create Worktree
- cmd.chat.worktree.create
- remove_worktree
- list_worktrees
- merge_worktree
- create_pr
- branching.assistant_auto_worktree
- thread_id
- branch_name
- base_ref
- worktree_id
- path
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Contracts_V0.md'
compatibility_only_notes: []
stale_retired_dispositions:
- 'Retired 2026-11-05 (DL-335): the Chat dropdown Bind Existing wiring row (WorktreeManager list_worktrees) is removed; UCC-058 forbids exposing Bind Existing as cmd.chat.worktree.bind_existing and W.17 keeps it out of the MVP.'
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/assistant-chat-design.md
- Plans/GitHub_Integration.md
- Plans/Contracts_V0.md
```

### WM-026 - Worktree Cross-Surface Identity And Execution Context

```yaml
plan_unit_id: WM-026
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Worktree binding wires Source Control, File Manager roots, LSP root_identity, and executor
  execution_unit_context.worktree_id / working_directory deterministically; Glossary keeps thread-worktree
  terminology as compatibility reference only while Wiring Matrix records producer/consumer edges.


  Current projects-refresh contract: One Permissions admission distinguishes actual human, task mode and human-approved
  build_grant. YOLO permits ordinary push/publish and needed create without another ordinary yes; force-with-lease
  only on a PM-created-for-this-work branch, never main/default/protected. Retain risky asks outside an exact
  grant-created-resource exception and retain FileSafe/trust/secrets/DAE/capabilities/explicit Always. Approve/expand/renew
  a Project build grant remains human-only and binds exact Plan/hash/build/resources/permission/Stop; cleanup
  requires verified created UID/generation. What the build did is the existing ObservableWork/History projection;
  Start/Stop stay with the run owner, no new build event/log engine. Preview, target/receipt links and truthful
  Undo/No safe Undo remain visible. The exact consumer contract is UCC-217/WM-103 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: The unit covers visible Source Control, File Manager, chat, LSP, and execution context
  switching behavior.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-019
- WM-025
unblocks: []
acceptance_criteria:
- WM-026 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-217; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: worktree_cross_surface_identity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0034
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- Chat ↔ Source Control wiring
- Chat ↔ File Manager wiring
- Chat ↔ LSP wiring
- Chat ↔ Executor wiring
- worktree_follow_thread
- worktree_path
- project_root
- root_identity
- (host_id, server_id, root_identity)
- execution_unit_context.worktree_id
- execution_unit_context.working_directory
- working_directory
- Plans/Glossary.md
- /Glossary.md
negative_constraints:
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileManager.md, ContractName:Plans/LSPSupport.md,
  ContractName:Plans/Run_Modes.md'
compatibility_only_notes:
- Terminology for thread worktree binding, accordion layout, working_directory, merge lock, and pre-merge test
  gate stays in Plans/Glossary.md; Wiring Matrix records producer/consumer edges only.
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/FileManager.md
- Plans/LSPSupport.md
- Plans/Executor_Protocol.md
- Plans/Run_Modes.md
- Plans/Glossary.md
```

### WM-027 - Search File And Source Control Command Handoff Rows

```yaml
plan_unit_id: WM-027
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Search, file, chat restore/reference, Source Control review/conflict, host-aware LSP projection, and cmd.remote.reconnect handoffs share one shell slot and identity model; cmd.git.* rows stay lower-level, diff-local local-search must not route through project-wide search, and cmd.chat.rewind must not restore files.
gui_related: true
gui_classification_reason: The unit defines user-visible Search panel, File Manager, chat, Source Control review/conflict, and remote reconnect command routing.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-025
- WM-026
unblocks: []
acceptance_criteria:
- WM-027 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Search, file, chat restore/reference, Source Control review/conflict, host-aware LSP projection and cmd.remote.reconnect handoffs share one shell slot and identity model."
- "cmd.chat.rewind does not restore files."
- "Diff-local local-search goes to the git diff/review surface and does not route through project-wide cmd.search.find_in_files."
- "cmd.git.* rows stay lower-level diff and git operations and do not substitute for the cmd.source_control.* GUI entrypoints."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: side_panel_command_handoff
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0034
preserved_exact_tokens:
- cmd.search.show
- cmd.search.find_in_files
- cmd.search.replace_in_files
- cmd.search.open_result
- cmd.file.*
- cmd.chat.add_file_reference
- cmd.chat.revert
- cmd.chat.rewind
- cmd.source_control.switch_subview
- cmd.source_control.open_review
- cmd.source_control.set_compare_target
- cmd.source_control.toggle_generated_filter
- cmd.source_control.open_conflict
- cmd.source_control.open_merge_editor
- cmd.source_control.resolve_conflict_side
- cmd.source_control.mark_conflict_resolved
- cmd.git.diff_set_compare_target
- cmd.git.diff_search
- cmd.git.stage_hunks
- cmd.git.unstage_hunks
- cmd.git.discard_hunks
- cmd.git.conflict_apply_resolution
- local-search
- /hunk/conflict/search-in-diff
- cmd.remote.reconnect
negative_constraints:
- cmd.git.* rows are lower-level diff/git operations, not substitutes for cmd.source_control.* GUI entrypoints.
- Diff-local local-search belongs to the git diff/review surface and must not route through project-wide cmd.search.find_in_files.
- cmd.chat.rewind must not restore files.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/FileManager.md, ContractName:Plans/GitHub_Integration.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/FinalGUISpec.md
- Plans/FileManager.md
- Plans/GitHub_Integration.md
- Plans/UI_Command_Catalog.md
- Plans/WorktreeGitImprovement.md
- Plans/assistant-chat-design.md
- Plans/LSPSupport.md
```

### WM-028 - Regex Index Query And Dirty Layer Wiring

```yaml
plan_unit_id: WM-028
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Grep/index wiring routes agent grep calls and Search-panel regex queries through IndexEngine candidates and ripgrep verification, while PM-mediated writes, file watchers, and remote re-anchor insert generation-stamped DirtyLayer entries before callers can observe false-negative search results.
gui_related: false
gui_classification_reason: The unit defines backend index, verification, dirty-layer, and remote re-anchor wiring rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-009
unblocks: []
acceptance_criteria:
- WM-028 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Agent grep calls and Search-panel regex queries route through IndexEngine candidates with ripgrep verification."
- "A PM-mediated write, file watcher event or remote re-anchor inserts a generation-stamped DirtyLayer entry before callers can observe a false-negative search result."
- "DirtyLayer storage holds a generation stamp per entry rather than plain set membership."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: regex_index_dirty_layer
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0035
preserved_exact_tokens:
- Search Index Acceleration Wiring Addendum
- sparse n-gram regex index
- Agent/subagent `grep` call
- IndexEngine `query`
- ripgrep verification
- DirtyLayer `insert`
- PM-mediated writes
- SYNCHRONOUSLY
- agent-write-then-grep CRITICAL FIX
- HashMap
- generation stamps
- old_anchor..new_HEAD
negative_constraints:
- DirtyLayer storage is a HashMap with generation stamps, not a plain HashSet.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md'
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Tools.md
- Plans/storage-plan.md
- Plans/GitHub_Integration.md
```

### WM-029 - Search Panel Index UX And Cache Commands

```yaml
plan_unit_id: WM-029
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Search-panel regex, status-bar Indexing / Refreshing index, cmd.search.rebuild_index, and cmd.search.evict_remote_cache expose index state and cache control without re-owning storage or remote correctness. Clear All Remote Caches requires separate global confirmation. The Search owner still needs to define its command binding and the meaning of omitted remote_cache_id.
gui_related: true
gui_classification_reason: The unit covers user-visible Search panel regex behavior, status-bar indicators, and cache control commands.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-027
- WM-028
unblocks: []
acceptance_criteria:
- WM-029 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: search_index_user_commands
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0035
preserved_exact_tokens:
- Search-panel regex query
- regex ON
- cmd.search.rebuild_regex_index
- Indexing
- Refreshing index
- cmd.search.evict_remote_cache
- cmd.search.clear_all_remote_caches
- RemoteCacheManager `evict_project`
- RemoteCacheManager `evict_all`
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/GitHub_Integration.md'
compatibility_only_notes: []
stale_retired_dispositions:
- cmd.search.clear_all_remote_caches is the original wiring-table spelling retained as source lineage. The command binding for Clear All Remote Caches awaits the Search owner.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/storage-plan.md
- Plans/GitHub_Integration.md
```

### WM-030 - Index Build Storage Publication And Recovery

```yaml
plan_unit_id: WM-030
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Index build/storage wiring covers project-ready full or validation builds, Git incremental rebuilds, IndexSnapshot load, ArcSwap publication, crash recovery, remote fetch cadence, git diff --name-only old_anchor..new_HEAD, and cache-only no-data-loss behavior.
gui_related: false
gui_classification_reason: The unit defines backend index build, storage publication, recovery, and remote refresh wiring rather than GUI presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-028
unblocks: []
acceptance_criteria:
- WM-030 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "When a remote fetch advances HEAD from a reachable old anchor, the paths reported by git diff --name-only old_anchor..new_HEAD enter the dirty layer before incremental rebuild starts."
- "After loss of the in-memory dirty layer, restarting with an otherwise valid index and a reachable anchor behind current Git HEAD triggers an automatic incremental rebuild. Losing this cache leaves the source files intact."
- "A query that already holds the old IndexSnapshot at publication can finish on it after the rebuilt snapshot is published through ArcSwap."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: index_storage_publication
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0035
preserved_exact_tokens:
- Index build <-> Storage wiring
- Project open
- IndexBuilder `build_full`
- IndexBuilder `build_incremental`
- IndexSnapshot `load`
- ArcSwap
- arc-swap
- Project-ready signal
- Git fetch (remote)
- git diff --name-only old_anchor..new_HEAD
- mmap
- rebuild
- timer every 5 minutes
- cache
- no data loss
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/GitHub_Integration.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/storage-plan.md
- Plans/GitHub_Integration.md
- Plans/Tools.md
```

### WM-031 - Route Open Contract Carry Through

```yaml
plan_unit_id: WM-031
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Route/open reconciliation carries selector precedence, reject rules, closed tab_id vocabulary, scoped resolver rules, route examples, ref-family split, resume_url demotion, Primitive:RouteTarget, OpenSubject, and wrapper/canonical normalization into owner docs and wiring consumers.
gui_related: false
gui_classification_reason: The unit carries route/open contract semantics and wiring-consumer metadata rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-010
unblocks: []
acceptance_criteria:
- WM-031 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Route/open reconciliation carries selector precedence, reject rules, the closed tab_id vocabulary and scoped resolver rules into the owner docs and wiring consumers."
- "Route examples, the ref-family split and the resume_url demotion reach the same owner docs and consumers."
- "Primitive:RouteTarget, OpenSubject and wrapper/canonical normalization are carried through to wiring consumers."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: route_open_contract_carrythrough
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0036
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0037
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0038
preserved_exact_tokens:
- Route-aware wiring reconciliation
- Route-aware navigation and open-contract rows
- selector precedence
- reject rules
- closed tab_id vocabulary
- scoped resolver rules
- route examples
- ref-family split
- resume_url demotion
- Primitive:RouteTarget/OpenSubject
- wrapper/canonical normalization
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/Crosswalk.md
- Plans/UI_Command_Catalog.md
```

### WM-032 - Route Aware Gate Evidence Hooks

```yaml
plan_unit_id: WM-032
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: GATE-010 must verify route args, wrapper normalization, stale revalidation, admissibility, correlation passthrough, and structured gate-specific evidence for route-aware verification. The Expand Wiring Matrix source wording is preserved as stale/carry-through lineage, not as a new owner schema.
gui_related: false
gui_classification_reason: The unit defines verification and evidence requirements rather than GUI implementation work.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-007
- WM-008
- WM-009
- WM-010
- WM-031
unblocks: []
acceptance_criteria:
- WM-032 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Route-aware verification checks route args, wrapper normalization, stale revalidation, admissibility and correlation passthrough."
- "A route-aware verification verdict carries structured gate-specific evidence."
- "The Expand Wiring Matrix source wording stays stale/carry-through lineage and is not a new owner schema."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gate_coverage_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: route_aware_gate_evidence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0039
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0040
preserved_exact_tokens:
- Verification evidence hooks
- GATE-010
- route args
- wrapper normalization
- stale revalidation
- admissibility
- correlation passthrough
- structured gate-specific evidence details
- Expand Wiring Matrix and GATE-010
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Expand Wiring Matrix and GATE-010 to verify route args, wrapper normalization, stale revalidation, admissibility, and correlation passthrough is preserved as carry-through lineage rather than a second routing owner schema.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Progression_Gates.md
- Plans/UI_Wiring_Rules.md
- Plans/Contracts_V0.md
```

### WM-033 - Route Open Compatibility Only Fallback Marking

```yaml
plan_unit_id: WM-033
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Timestamp/run/thread fallback logic is compatibility-only inside route/open contracts, and the ref-family split remains explicit when route/open normalization is transferred.
gui_related: false
gui_classification_reason: The unit defines compatibility-only route/open contract handling rather than GUI presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-031
unblocks: []
acceptance_criteria:
- WM-033 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: route_open_compatibility_marking
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0041
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0042
preserved_exact_tokens:
- Compatibility-only fallback marking
- timestamp/run/thread fallback logic
- compatibility-only
- route/open contracts
- ref-family split
- route/open normalization
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- Timestamp/run/thread fallback logic is compatibility-only inside route/open contracts.
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/Crosswalk.md
- Plans/UI_Command_Catalog.md
```

### WM-034 - Catalog Owned Wrapper Normalization Boundary

```yaml
plan_unit_id: WM-034
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Plans/UI_Command_Catalog.md owns command identity and alias metadata; Wiring Matrix consumes that metadata, still exposes ui_element_id, ui_command_id, handler_location, and expected_event_types, and must not create a second routing schema inside the matrix.
gui_related: false
gui_classification_reason: The unit defines catalog/wiring ownership and gate-consumer boundaries rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-004
- WM-010
- WM-031
- WM-032
- WM-033
unblocks: []
acceptance_criteria:
- WM-034 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: wiring_matrix_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: catalog_owned_normalization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0043
preserved_exact_tokens:
- Catalog-owned normalization metadata
- Plans/UI_Command_Catalog.md
- /UI_Command_Catalog.md
- command identity
- alias metadata
- ui_element_id
- ui_command_id
- handler_location
- expected_event_types
- wrapper command
- canonical route/open semantics
- /open
- /gates
- not a second routing schema inside the matrix
negative_constraints:
- Wiring Matrix must not duplicate route semantics or create a second routing schema inside the matrix.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- GATE-010 completeness includes stale-projection revalidation as gate coverage consumed by wiring/gates, not a second routing schema.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/UI_Wiring_Rules.md
- Plans/Progression_Gates.md
- Plans/Contracts_V0.md
```

### WM-035 - Runtime Record Demotion Hazard For Wiring

```yaml
plan_unit_id: WM-035
unit_type: constraint
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: tier_runtime_record, tier-keyed usage_record, and tier-keyed evidence_record remain demotion hazards; generated wiring rows must not treat them as canonical producers or consumers until owner-level demotion or replacement is complete.
gui_related: false
gui_classification_reason: The unit records runtime/storage owner demotion risk rather than GUI implementation work.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- WM-016
- WM-034
unblocks: []
acceptance_criteria:
- WM-035 remains addressable as a fine-grained Wiring Matrix PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_demotion_drift
reasoning_tier: standard
context_scope: wiring_matrix_batch_200
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: runtime_record_demotion_hazard
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0043
preserved_exact_tokens:
- Owner-level runtime records remain a demotion hazard for wiring
- tier_runtime_record
- tier-keyed usage_record
- tier-keyed evidence_record
- owner-level demotion
- generated wiring rows
- canonical producers or consumers
negative_constraints:
- Generated wiring rows must not treat tier_runtime_record, tier-keyed usage_record, or tier-keyed evidence_record as canonical producers or consumers until owner-level demotion or replacement is complete.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/usage-feature.md
```

### WM-001 - Wiring Matrix Source-Preserving Bridge Retired

```yaml
plan_unit_id: WM-001
unit_type: generated_artifact_residual
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'WM-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 201 because Wiring_Matrix-S0044 through S0047 are generated standardization tail material: Owner / Consumer Map, PlanUnits heading, former generated WM-001 bridge, and Migration Coverage. Wiring_Matrix-S0001 through S0043 are covered by WM-002 through WM-035 or explicit structural/reference dispositions. WM-001 no longer carries source_preserving_planunit compile mode and must not own product coverage.'
gui_related: false
gui_classification_reason: The retired bridge is generated migration lineage rather than implementation-facing GUI behavior, even though the retired source lineage preserved earlier GUI-related Wiring Matrix product tokens.
split_recommended: false
depends_on:
- WM-002
- WM-003
- WM-004
- WM-005
- WM-006
- WM-007
- WM-008
- WM-009
- WM-010
- WM-011
- WM-012
- WM-013
- WM-014
- WM-015
- WM-016
- WM-017
- WM-018
- WM-019
- WM-020
- WM-021
- WM-022
- WM-023
- WM-024
- WM-025
- WM-026
- WM-027
- WM-028
- WM-029
- WM-030
- WM-031
- WM-032
- WM-033
- WM-034
- WM-035
unblocks: []
acceptance_criteria:
- Wiring_Matrix-S0001 through S0043 remain mapped to fine-grained Wiring Matrix PlanUnits or structural dispositions rather than WM-001.
- Wiring_Matrix-S0044 through S0047 are generated standardization tail material or retired bridge lineage, not product implementation coverage.
- WM-001 no longer uses source_preserving_planunit mode and creates no WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: wiring_matrix_generated_tail_batch_201
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0044
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0045
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0046
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Wiring_Matrix-S0047
preserved_exact_tokens:
- source_preserving_planunit
- Wiring Matrix (Canonical)
- Wiring_Matrix-S0044
- Wiring_Matrix-S0047
- Migration Coverage
- PlanUnits
- Owner / Consumer Map
negative_constraints:
- WM-001 must not provide product implementation coverage for Wiring_Matrix-S0001 through S0047 after Phase 2B batch 201.
- WM-001 must not override WM-002 through WM-035 or later fine-grained Wiring Matrix PlanUnits.
- Do not rely on one coarse source_preserving_planunit as the final implementation standard for Wiring_Matrix.md.
preserved_contractrefs:
- ContractRef lineage remains preserved in span_map and coverage_map; malformed trailing apostrophes from the generated WM-001 bridge are lineage only and are not promoted as active ContractRefs.
compatibility_only_notes:
- The retired bridge is compatibility lineage for generated Owner / Consumer Map, generated PlanUnits, former WM-001 bridge, and Migration Coverage tail spans only.
stale_retired_dispositions:
- Former generated source-preserving bridge material is retired as migration lineage only.
owner_hints:
- Plans/Wiring_Matrix.md
```

## Migration Coverage

Original hash: `b1b5c11a92299e43899c9697d2a6a58b37cdb1b3ba7360c956f7cddfee7cf4b6`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

Phase 2B batch 199 atomized `Wiring_Matrix-S0001` through `Wiring_Matrix-S0031` into fine-grained PlanUnits `WM-002` through `WM-023`, while structurally dispositioning references and container headings in `Wiring_Matrix-S0015`, `Wiring_Matrix-S0027`, and `Wiring_Matrix-S0029`. `WM-001` is narrowed to residual source-preserving coverage for `Wiring_Matrix-S0032` through `Wiring_Matrix-S0047` only and must not override the fine-grained units. Batch 199 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

Phase 2B batch 200 atomized `Wiring_Matrix-S0032` through `Wiring_Matrix-S0043` into fine-grained PlanUnits `WM-024` through `WM-035`, while structurally dispositioning container headings in `Wiring_Matrix-S0033`, `Wiring_Matrix-S0036`, `Wiring_Matrix-S0037`, `Wiring_Matrix-S0039`, and `Wiring_Matrix-S0041`. `WM-001` is narrowed to residual source-preserving generated-tail coverage for `Wiring_Matrix-S0044` through `Wiring_Matrix-S0047` only and must not override `WM-002` through `WM-035`. Batch 200 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

Phase 2B batch 201 structurally dispositioned generated tail spans `Wiring_Matrix-S0044` through `Wiring_Matrix-S0047`: Owner / Consumer Map, PlanUnits heading, the former generated `WM-001` bridge, and Migration Coverage. `WM-001` is retired to migration-lineage-only compatibility disposition with `node_compile_hint.mode: source_preserving_bridge_retired`; `Plans/Wiring_Matrix.md` no longer has active `source_preserving_planunit` coverage. Batch 201 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

## Ledger Compile Addendum - pldg-20260615-001

### WM-036 - Runtime Wiring Addenda Consolidation Boundary

```yaml
plan_unit_id: WM-036
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Wiring_Matrix runtime recovery, blocked/unblocked, safe-point, remediation, canonical event row, and
  recovery action-binding addenda are consolidated into explicit producer/consumer/action wiring PlanUnits.
  Historical `Scheduler/Remediation/Event Wiring Addendum (2026-03-08)`, `Canonical Runtime Event Wiring
  Canonical Alignment (2026-03-09)`, and `Canonical Runtime Producer Consumer and Action Wiring Canonical
  Alignment (2026-03-09)` headings remain source-lineage and compatibility search targets; wiring
  implementers must follow the named PlanUnits and referenced Contracts_V0 event identities instead of
  inferring precedence from adjacent addendum order.
gui_related: false
gui_classification_reason: This unit defines runtime producer/consumer/action wiring and precedence; GUI consumers
  are referenced, but the unit does not define visual presentation.
depends_on:
- WM-012
- WM-013
- WM-014
- WM-015
- WM-016
- WM-017
unblocks: []
acceptance_criteria:
- Runtime wiring precedence is explicit through PlanUnits for blocked/unblocked, safe-point, remediation, packet
  wiring, canonical event rows, and recovery action binding.
- Legacy aliases and addendum headings/dates remain auditable without becoming competing wiring canon.
- Wiring_Matrix remains a wiring-row owner and does not replace Contracts_V0 event identity or Executor scheduler
  ownership.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, product implementation files, Rust/Slint
  app scaffolds, legacy Iced app files, or production build tasks are created; explicit governance/index/evidence
  refreshes are recorded in the repair/seal artifacts.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260615-001-part-4-fable-cleanup
risk_class: wiring_addenda_precedence_drift
reasoning_tier: high
context_scope: wiring_matrix_runtime_addenda_consolidation
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
- Plans/UI_Command_Catalog.md
- Plans/Run_Graph_View.md
- Plans/Orchestrator_Page.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/chain-wizard-flexibility.md
node_compile_hint:
  mode: runtime_wiring_addenda_consolidation
  create_worknodes: false
source_lineage:
- pldg-20260615-001-part-4-fable-cleanup:atom-0013
- pldg-20260615-001-part-4-fable-cleanup:atom-0014
- pldg-20260615-001-part-4-fable-cleanup:atom-0015
- pldg-20260615-001-part-4-fable-cleanup:atom-0018
- local:Plans/Wiring_Matrix.md:207
- local:Plans/Wiring_Matrix.md:243
- local:Plans/Wiring_Matrix.md:255
- local:Plans/Wiring_Matrix.md:282
preserved_exact_tokens:
- Scheduler/Remediation/Event Wiring Addendum (2026-03-08)
- Runtime recovery wiring requirements (2026-03-09)
- Canonical Runtime Event Wiring Canonical Alignment (2026-03-09)
- Canonical Runtime Producer Consumer and Action Wiring Canonical Alignment (2026-03-09)
- node.blocked
- node.unblocked
- wizard.blocked
- wizard.unblocked
- attempt.started
- attempt.completed
- node.prerequisite_resolved
- run.graph_canonical_locked
- run.graph_integrity_failed
- safe_point.created
- safe_point.restored
- remediation.spawned
- remediation.resolved
- allowed_action_id
negative_constraints:
- Do not rely on adjacent addendum order as wiring precedence.
- Do not make Wiring_Matrix a general runtime schema owner.
compatibility_only_notes:
- Plans/Planning_Wizard.md#PWIZ-038 owns wizard_status and the wizard blocked lifecycle behind wizard.blocked /
  wizard.unblocked (DL-330; retired chain-wizard-flexibility is lineage only); WM-036 only wires canonical event/action identities.
- Cited wiring addenda sections are compatibility/source-lineage sections; named wiring PlanUnits and Contracts_V0
  event identities carry precedence.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
- Plans/UI_Command_Catalog.md
- Plans/Run_Graph_View.md
- Plans/Orchestrator_Page.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/chain-wizard-flexibility.md
```

### WM-037 - Assistant Chat Goal Command Wiring

```yaml
plan_unit_id: WM-037
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Wiring_Matrix binds Assistant Chat Goal Mode command producers to stable command IDs and the Goal Runtime controller. Goal button/chip/icon activation and slash `/goal` dispatch `cmd.chat.goal.start`; Goal status update icon, `/goal again`, and natural-language update requests dispatch `cmd.chat.goal.update`. Wiring uses the Goal Runtime event envelope and does not define concrete Goal event payload schemas.
gui_related: true
gui_classification_reason: This unit wires user-visible Assistant Chat Goal button, chip, icon, slash command, and status update surfaces to command IDs.
depends_on:
  - UCC-096
  - CS-051
  - ACD-416
unblocks: []
acceptance_criteria:
  - Goal activation producers route to `cmd.chat.goal.start`.
  - Goal update producers route to `cmd.chat.goal.update`.
  - Goal command wiring targets the Goal Runtime controller without re-owning Goal Runtime lifecycle semantics.
  - Wiring rows avoid inventing concrete Goal event names or payload schemas.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future wiring coverage validation
risk_class: goal_command_wiring_gap
reasoning_tier: standard
context_scope: assistant_chat_goal_commands
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/UI_Command_Catalog.md
  - Plans/Commands_System.md
  - Plans/assistant-chat-design.md
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: assistant_chat_goal_command_wiring
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0017
  - pldg-20260616-001-goal-runtime-system:atom-0024
  - pldg-20260616-001-goal-runtime-system:atom-0025
  - pldg-20260616-001-goal-runtime-system:atom-0030
  - pldg-20260616-001-goal-runtime-system:dec-0008
  - source_ref:audit-20260616-006-goal-runtime-system:SR-018
preserved_exact_tokens:
  - "/goal"
  - "/goal again"
  - "cmd.chat.goal.start"
  - "cmd.chat.goal.update"
  - "Goal button/chip/icon"
  - "Goal status update icon"
negative_constraints:
  - Do not make Wiring_Matrix the owner of concrete Goal Runtime event payload schemas.
  - Do not route Goal command wiring through unregistered local command IDs.
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/UI_Command_Catalog.md
  - Plans/Commands_System.md
  - Plans/assistant-chat-design.md
  - Plans/Goal_Runtime_System.md
```


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### WM-038 - Planning Product Command And Event Wiring

```yaml
plan_unit_id: WM-038
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Approve And Build atomically writes the immutable pack, user approval receipt, and PlanApproved
  transactional-outbox event so approval cannot be committed without a recoverable downstream trigger. PlanApproved
  uses a deterministic idempotency key derived from project_id, pack_id, pack version, and pack hash; duplicate
  delivery returns the existing PlanCompileRun rather than creating another run. After provisioning acceptance,
  one activation transaction materializes all WorkNodes, queues runnable entrypoints, records the activation
  receipt, and writes BuildStarted through a transactional outbox. GoalRun build activation and certified-graph
  installation are retired (DL-478). Commands for topic navigation, reopen, defer,
  annotation revision, approve PRD, Approve And Build, pause, cancel, resume, retry, inspect blocker, inspect
  evidence, inspect assignment, request bounded recompile, and open resulting build define permission, enablement,
  disabled reason, idempotency, stale-projection behavior, receipt effect, and recovery. Run a doc-impact pass
  over Assistant Chat, Goal Runtime, Planning Ledger, Plan Document, Plan Compile, Automated Testing, Executor,
  Orchestrator, Personas, Models, FileSafe, Git/worktree, GitHub, permissions, contracts, commands, GUI, wiring,
  artifacts, indexes, and reference docs.


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical
  product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits
  through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts,
  or production build tasks are created by this compile.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: execution_boundary
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/UI_Command_Catalog.md
- Plans/Commands_System.md
- Plans/Orchestrator_Page.md
- Plans/00-plans-index.md
- Plans/Crosswalk.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0104
- pldg-20260618-001-prd-planning-wizard:atom-0105
- pldg-20260618-001-prd-planning-wizard:atom-0125
- pldg-20260618-001-prd-planning-wizard:atom-0154
- pldg-20260618-001-prd-planning-wizard:atom-0160
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/10-doc-and-contract-impact.md#SRC-IMPACT
- source_ref:chat:2026-11-03-projects-pass2-approved
source_atom_ids:
- atom-0104
- atom-0105
- atom-0125
- atom-0154
- atom-0160
decision_refs:
- dec-0021
- dec-0025
- dec-0029
correction_refs: []
preserved_exact_tokens:
- PlanApproved
- transactional outbox
- idempotency_key
- project_id
- pack_hash
- BuildStarted
- activation transaction
- Approve And Build
- pause
- cancel
- resume
- inspect evidence
- doc-impact pass
negative_constraints:
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/UI_Command_Catalog.md
- Plans/Commands_System.md
- Plans/Orchestrator_Page.md
- Plans/00-plans-index.md
- Plans/Crosswalk.md
- Plans/Wiring_Matrix.md
```

## Ledger Compile Addendum - pldg-20260627-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260627-001-feature-intake` into Wiring Matrix owner canon. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### WM-039 - Notifications And Sounds Settings Wiring

```yaml
plan_unit_id: WM-039
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Notifications and Sounds wiring opens the exact Settings target through `cmd.settings.open`; the predecessor
  `cmd.settings.open_notifications` spelling remains searchable source lineage only and is neither a production wiring
  row nor a compatibility alias. Destination create/update/delete/toggle/test commands map to notification destination
  storage, credential custody, live-send authority, delivery service, and receipt projection; mapping/override commands
  map to global/project override records; and sound preview/upload/pack import/asset delete/asset restore/asset export/
  mapping set commands map to sound asset validation, manifest storage, PM-managed blobs, and local-only preview.
  Destination create/update wiring validates provider-specific Slack, Discord, generic webhook, ntfy, Pushover, and
  Telegram profile payloads against CV-298 before writing non-secret settings and credential refs. This PlanUnit records
  wiring obligations only and does not generate wiring JSON.
gui_related: true
gui_classification_reason: Defines user-visible settings command wiring and command-to-surface behavior.
depends_on: [UCC-103, F3-405, CV-298, SP-222, PS-124]
unblocks: [ATS-016]
acceptance_criteria:
  - Settings entry uses `cmd.settings.open`; no production row or compatibility alias exists for `cmd.settings.open_notifications`.
  - Destination test-send wiring requires explicit user action, enabled destination, masking, rate limit, and receipt recording.
  - Provider-specific destination payloads are validated before storage or live-send test wiring can proceed.
  - Sound preview wiring stays local-only and cannot send remote notifications.
  - Global/project override wiring follows built-in < global < project < runtime safety constraints.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Notifications and Sounds wiring fixtures
risk_class: notification_wiring_gap
reasoning_tier: high
context_scope: notifications_sounds_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - future Settings command wiring
node_compile_hint:
  mode: notifications_sounds_settings_wiring
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/notifications_sounds_readiness_matrix.json:notify-settings-gui-command-wiring
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/notifications_sounds_readiness_matrix.json:notify-global-project-overrides
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0064
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0065
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0068
source_atom_ids: [atom-0064, atom-0065, atom-0068]
preserved_exact_tokens:
  - "cmd.settings.open"
  - "cmd.notifications.destination.create"
  - "cmd.notifications.destination.update"
  - "cmd.notifications.destination.delete"
  - "cmd.notifications.destination.toggle"
  - "cmd.notifications.destination.test"
  - "cmd.notifications.mapping.update"
  - "cmd.notifications.override.set"
  - "cmd.sound.preview"
  - "cmd.sound.upload"
  - "cmd.sound.pack.import"
  - "cmd.sound.asset.delete"
  - "cmd.sound.asset.restore"
  - "cmd.sound.asset.export"
  - "cmd.sound.mapping.set"
stale_retired_dispositions:
  - "cmd.settings.open_notifications is source-lineage-only; it is neither a production row nor a compatibility alias."
negative_constraints:
  - Do not generate wiring JSON, WorkNodes, or executable queues during this compile phase.
  - Do not wire local preview through remote delivery.
  - Do not let quiet/mute override blocked or security-sensitive notifications.
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/UI_Command_Catalog.md
  - Plans/FinalGUISpec.md
  - Plans/storage-plan.md
```

## Usage GUI Propagation Addendum - 2026-07-09

This addendum constrains generated wiring validation for Usage route/open commands. It creates no generated wiring JSON, WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, production build tasks, final manifests, or PNC-019 receipts.

### WM-043 - Usage Route Wiring Alias And Correlation Gate

```yaml
plan_unit_id: WM-043
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Production wiring for Usage route/open commands consumes UI_Command_Catalog alias metadata.
  `cmd.chat.open_thread_usage`, `cmd.chat.focus_thread_usage`, and `cmd.chat.close_thread_usage` are retired
  compatibility aliases and must not appear as canonical production UICommand rows. Typed selector proof is
  caller-aware: the pre-existing `cmd.artifacts.show_in_usage` and `cmd.artifacts.show_in_ledger` rows remain
  event-primary with usage_event/usage_event_ref and retain their artifact route/open OpenSubject bridge; event-primary
  `cmd.nav.open_usage_subject` uses the same event selector without OpenSubject; and a PMConcept7 Ledger attempt
  row uses `cmd.nav.open_usage_subject` with usage_attempt/attempt_id, retains usage_event_ref as correlation,
  and carries no OpenSubject. Wiring evidence must prove route_open effect_kind, the command-appropriate selector/OpenSubject
  disposition, and correlation passthrough for UsageRecord/provider/runtime fields. Current PMConcept7 aggregate
  provider/account/panel cards are local inspectors with no command, receipt, or event. On the redesigned Usage
  Accounts room (2026-10-09) the account card body and Details stay local inspectors; the card''s Use this
  account and each provider plate''s Auto-switch toggle and switch level are owner-routed actions, not route/open
  commands, wired through the existing `catalog.account_select_profile`, `catalog.settings_transaction_preview`
  and `catalog.settings_transaction_apply` rows, whose `ui_location` names the Usage Accounts room (UCC-147,
  `Plans/Settings_System.md#SSYS-044`), so they never satisfy or weaken this unit''s route/open selector proof.


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Wiring determines whether visible Usage navigation controls dispatch canonical commands.
depends_on:
- WM-034
- WM-042
- UCC-109
- CV-316
unblocks: []
acceptance_criteria:
- validate-wiring-matrix fails if production wiring registers `cmd.chat.open_thread_usage`, `cmd.chat.focus_thread_usage`,
  or `cmd.chat.close_thread_usage` as canonical command rows instead of compatibility aliases or exclusions.
- Usage route/open wiring entries declare effect_kind route_open or mixed with route_open detail, not generic
  receipt-only success; event-primary dispatch proves usage_event/usage_event_ref, while a PMConcept7 Ledger
  attempt dispatch proves usage_attempt/attempt_id plus usage_event_ref correlation. The two cmd.nav.open_usage_subject
  selector branches carry no OpenSubject; the two pre-existing artifact rows retain their artifact OpenSubject
  bridge and remain event-primary; all preserve applicable provider/account/runtime refs.
- Wiring fixtures prove Usage correlation refs survive dispatch and route restoration without being replaced
  by timestamp/run/thread/tier filters, while current PMConcept7 aggregate provider/account/panel cards remain
  local inspectors with no command, receipt, event, route object id, or invented route kind.
- The Usage Accounts room's Use this account, each provider's Auto-switch toggle and switch level and each
  account's own switch level (D43, 2026-10-10) appear only on their existing account-select and Settings-transaction
  rows, with Usage Accounts locations, and never as route/open rows; the account card body and Details still
  dispatch nothing.
- Wiring evidence distinguishes thread Context Detail Pane commands from app-wide Usage route/open commands.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-plan-index.py validate
- future Usage route wiring fixture suite
risk_class: usage_wiring_alias_false_certification
reasoning_tier: high
context_scope: usage_route_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: usage_route_wiring_alias_gate
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Wiring_Matrix.md:2705-2784
- Plans/Wiring_Matrix.md:3325-3390
- Plans/Wiring_Matrix.production.json:42762
- Plans/Wiring_Matrix.production.json:3664
- Plans/Wiring_Matrix.production.json:4819
- Plans/Wiring_Matrix.production.json:16493
- Plans/UI_Command_Catalog.md:798-799
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- cmd.chat.open_thread_usage
- cmd.chat.focus_thread_usage
- cmd.chat.close_thread_usage
- cmd.nav.open_usage_subject
- cmd.artifacts.show_in_usage
- cmd.artifacts.show_in_ledger
- route_open
- route_target.object_kind = usage_event
- correlation_passthrough
negative_constraints:
- Do not certify retired chat usage IDs as live production UICommands.
- Do not let generic family-root exclusions hide concrete stale command rows.
- Do not accept receipt-only wiring for a command whose effect is route/open navigation.
- Do not route without the stable selector required by the chosen branch, attach OpenSubject to either cmd.nav.open_usage_subject
  selector branch, remove the pre-existing artifact OpenSubject bridge without a separately owned migration,
  substitute correlation identity for the selected object_id, or invent an aggregate-card route kind.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
```

## FABLE Production Wiring Repair Addendum - 2026-07-07

This addendum closes the FABLE production wiring portion of the GUI command/wiring repair. It records contract obligations for `Plans/Wiring_Matrix.production.json` and `Plans/Wiring_Matrix.production.exclusions.json`; it does not create WorkNodes, NodeSeeds, executable queues, runtime handlers, Slint/Rust implementation files, generated governance artifacts, or production build tasks.

### WM-042 - FABLE Production Wiring Semantic Repair

```yaml
plan_unit_id: WM-042
unit_type: validation_rule
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The FABLE production wiring repair requires the production wiring matrix to cover cataloged UI commands after
  exact exclusions, use concrete owner-surface locations instead of generic Cataloged GUI surface rows, remove
  bare namespace-root production rows, replace fabricated command_applied placeholder events with canonical
  event types or explicit no-persist dispatch and route/open receipts, and keep the PRD Builder to Planning Wizard
  to runtime approval to Plan Compile open-build chain wired with projected availability and disabled reasons.
gui_related: true
gui_classification_reason: Defines user-visible command wiring, projected availability, disabled reasons, and route/open behavior.
depends_on: [UCC-108]
unblocks: [PG-061]
acceptance_criteria:
  - validate-wiring-matrix passes against the production matrix and exact exclusion list.
  - No production row uses `Cataloged GUI surface` as a concrete location.
  - No production row emits `*.command_applied` placeholder events.
  - Bare command namespace roots are excluded as parser artifacts or compatibility roots, not represented as production UI rows.
  - Commands with no persisted domain event declare explicit no-persist dispatch or route/open receipts and event-test requirements.
  - Launch-chain rows preserve CAS/currentness, projected availability, disabled reasons, and receipt/event effects without claiming runtime buildability.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: production_wiring_semantic_drift
reasoning_tier: high
context_scope: fable_gui_command_wiring_gate_repair
implementation_surfaces:
  - Plans/Wiring_Matrix.production.json
  - Plans/Wiring_Matrix.production.exclusions.json
  - Plans/UI_Command_Catalog.md
  - future UI command dispatcher fixtures
node_compile_hint:
  mode: production_wiring_semantic_repair
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/.audits/fable-20260706/P0_P1_REPAIR_PLAN.md:fable-20260706-p1-wiring-matrix-preimplementation-and-placeholder-events
  - Plans/.audits/fable-20260706/P0_P1_REPAIR_PLAN.md:fable-20260706-p1-launch-approval-chain-preimplementation-proof
preserved_exact_tokens:
  - Cataloged GUI surface
  - "*.command_applied"
  - cmd.prd_builder.approve_for_planning_wizard
  - cmd.planning_wizard.approve_and_build
  - cmd.runtime.approve
  - cmd.plan_compile.open_build
negative_constraints:
  - Do not treat wiring JSON existence as runtime certification or buildability proof.
  - Do not create runtime handlers, WorkNodes, NodeSeeds, executable queues, or production build tasks.
  - Do not fabricate command_applied events for receipt-only or route/open commands.
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/UI_Command_Catalog.md
  - Plans/PRD_Builder.md
  - Plans/Planning_Wizard.md
  - Plans/Goal_Runtime_System.md
  - Plans/Plan_To_Node_Compilation.md
```

## Ledger Compile Addendum - pldg-20260701-001-feature-intake

This addendum preserves the first-run/provider-command proposal from bootstrap ledger `pldg-20260701-001-feature-intake` as source lineage and reconciles WM-041 to the current Product Onboarding and Guided Tour owner contracts. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, wiring JSON, generated governance artifacts, or a governance seal.

### WM-041 - Product Onboarding And Guided Tour Typed Local Action And Owner-Route Wiring

```yaml
plan_unit_id: WM-041
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Current Product Onboarding wiring consumes PWIZ-021''s owner-defined main_stage_order, connect_existing_stage_order,
  and deferred_project_stage_order. The eleven-stage main path commits the Project before paid-provider setup
  and then Free Models. The six-stage connect-existing shortcut does not fabricate a Project or run provider phases;
  Project Later sets up AI and Free Models through its explicit app/Computer binding, then lands in No project (DL-287). These graphs bind exactly fourteen typed local actions: `ui.onboarding.start`,
  `ui.onboarding.next`, `ui.onboarding.back`, `ui.onboarding.close`, `ui.onboarding.skip`, `ui.onboarding.defer`,
  `ui.onboarding.open_details`, `ui.onboarding.more_ways`, `ui.onboarding.choose_simple_path`, `ui.onboarding.open_owner_flow`,
  `ui.onboarding.run_automatic_preparation`, `ui.onboarding.choose_first_project`, `ui.onboarding.finish`,
  and `ui.onboarding.choose_look`. These actions transition or project local Product Onboarding state; they
  are not UICommands and receive no command-catalog row, semantic command handler, generic Onboarding mutation
  handler, or EventRecord. They use the closed pm.product_onboarding.action_request.v2 -> pm.product_onboarding.action_result.v2
  local contract. Every request has required closed, normalized, secret-free local_context fields; arbitrary/raw
  payload fields, additional keys, and secret-bearing values are rejected. Exact intent/scope/choice/branch
  combinations distinguish setup/project disclosure from branch-local more_ways updates and whole-session Skip
  from Project/Remote-Access optional-scope Skip. `ui.onboarding.start` consumes the one Settings-resolved first-paint look for first_run, including before
  a Project exists, with Basic Dark only as the factory/pre-claim fallback; settings_rerun preselects the look on screen; `ui.onboarding.choose_look`
  previews the five-family look choice (Q22), the header''s Look menu and the NieR Mode editor panel through
  a closed look_choice. Neither dispatches `cmd.theme.*` or a Settings transaction; the look is written once at
  the accepted application/Computer or real-Project commit boundary (F3-520, DL-286). When a selected branch needs owner work, its local draft queues the
  typed owner route and intent. The only precommit dispatch is owner-authorized read-only preflight or authentication
  necessary for the selected source, with exact current owner request validation, permission, consent, draft/session
  revision, hash, expiry and return context. MACS-005 supports first-time source sign-in without phantom Project/account/repository
  identities; it is not broad provider setup. Other Project mutations wait for current Review and PJCT-007''s
  exact Project-owned setup-commit binding; N15 Later instead uses its reviewed app/Computer setup binding. The Project confirmation binds `path_kind`, `queued_setup_plan_ref`, `queued_setup_plan_revision`,
  `reviewed_setup_plan_revision`, `review_confirmation=person_confirmed_reviewed_plan`, `approved_setup_plan_sha256`,
  revision, and continuation generation plus the bounded draft and actual commit binding; a matching `automatic_preparation_currentness_ref`
  admits the Project owner''s existing command and sole commit chain once. Settings copy uses SSYS-036''s precommit
  preview and postcommit rebind/apply. Paid-provider setup then Free Models use the actual Project result on the Project path or the explicit app/Computer binding on Later;
  explicit paid Skip still offers Free Models. Current owner ObservableWork/results/receipts reverse-project
  through the exact reviewed revision and plan hash; terminal success may advance without a second confirmation,
  while stale, mismatched, blocked, failed, cancelled, or recovery-required results dispatch nothing new and
  cannot replace the last accepted projection. Session/continuation wiring preserves independent `scm_backend_selection`
  for local Git/Jujutsu Safe History and `forge_provider_selection` for an optional online copy. Legacy migration
  supplies exact `mapped_stage_counts` and `mapped_path_counts`, maps unresolved work to unconfirmed Review,
  and never replays owner work. Guided Tour wiring consumes PWIZ-023''s three chapters in exact `chat_teacher
  -> workspace -> planning_wizard` order over the real mounted application. Its exact eleven typed local actions
  are `ui.guided_tour.start`, `ui.guided_tour.next`, `ui.guided_tour.back`, `ui.guided_tour.pause`, `ui.guided_tour.resume`,
  `ui.guided_tour.skip`, `ui.guided_tour.focus_route`, `ui.guided_tour.toggle_eli5`, `ui.guided_tour.finish`,
  and `ui.guided_tour.replay`, and `ui.guided_tour.show_me`; they are not UICommands, owner mutations, EventRecords,
  or a new persistence authority. The Tour bar''s Look menu and sound control are not `ui.guided_tour.*` actions:
  a five-family Look choice (Q22), every live NieR Mode editor edit and the sound control''s write of `general.interaction.sound-effects`
  compose `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply`, and Adjust NieR is `ui.settings.nier_editor.open`
  (DL-153). Chat opens first and uses the existing Persona/Chat commands for Teacher selection, the supplied
  local question, a streamed same-conversation answer, and that same answer in simple words as one extra, simpler
  reply from Explain this reply simply (`cmd.chat.eli5.explain_reply`), the original reply unchanged (DL-126).
  Workspace practice routes actual panel and widget actions through their existing owners. Amended 2026-10-09
  (DL-180): the chat is a fixed column that moves only by popping out, so the practice that asked the learner
  to move or dock the chat is retired; the workspace chapter teaches opening a tab from the "+" menu (`cmd.panel_tab.open`),
  opening a file from the rail into a panel (`cmd.file.open`), splitting by dragging a tab to a panel edge
  (`cmd.panel_tab.move` with a split; the tab menu''s Split right and Split down count too) and adding a widget
  to the dashboard tab (`cmd.widget.add` with its `board_id`), each checkpoint observed from the panels'' own
  committed results (PWIZ-035, WM-090). Amended 2026-10-10 (DL-186; P1 B, P10): the widget practice adds Upcoming
  resets to the Home dashboard and then moves or resizes it there, through `cmd.widget.add` and then `cmd.widget.move`
  or `cmd.widget.resize` naming the Home board in their existing `room` field (it read: `board_id`), finished
  only by the board''s accepted add and then move or resize (PWIZ-035); the old Home widgets are gone from
  Home. Planning receives about half of meaningful actions and dwell (amended 2026-10-17, DL-230: it read at
  least half), including a genuine answer edit and its affected consequence. Try it and Show Me share each
  exact mounted owner handler and observed success predicate; generic Next, narration, timers, or look-alike
  controls cannot fabricate a checkpoint. ELI5 stays beside Pause and Skip; that tour control, `ui.guided_tour.toggle_eli5`,
  changes the shared general.interaction.mode preference (the retired `tour_narration_only` predecessor, Plans/guided_tour_contracts.schema.json)
  and never rewrites the Teacher example answer. The same-answer ELI5 checkpoint depends on the admission of
  `cmd.chat.eli5.explain_reply`: until then its control renders disabled with `command_not_registered` (WM-064)
  and the checkpoint is never synthesized. Reduced Motion remains Settings-owned. Skip reverse-routes restoration
  of the captured layout, Chat state, composer placeholder, and focus. The captured layout is the v2 Home layout
  record (`pm.home_workspace_layout.v2`, SP-330): the tour captures it when it starts and restores it through
  one `cmd.workspace_layout.restore` commit from the production entry `tour.layout_restore`, its dashboard
  boards included (UCC-200, PWIZ-035; amended 2026-10-17, review r1, it read: through `cmd.workspace_layout.*`
  and `cmd.panel_tab.*` commits), putting every panel, tab and size back; terminal sessions and unsaved buffers
  of tabs the learner opened are never ended or dropped silently (amended 2026-10-09, DL-180). While any restore
  runs, the application''s own notices about it (a widget removed, a persona applied from the next turn) stay
  quiet in every look, and the Tour''s closing note says what was put back (F3-521, DL-153). Finish restores
  by default or keeps layout only after explicit selection through the existing finish action, removes practice
  content, and lands on the real Planning Wizard when a Project is committed, otherwise in the No project chat; no work auto-starts.
  Close/reload requires a safe owner- revalidated checkpoint; absent original state or stale observations never
  yield a newly invented snapshot: what of the original basis still resolves is restored, then a fresh session
  starts with a plain notice, and only a restoration failure exposes recovery. Run Onboarding Again resets
  the tour completely through its normal restoration, and Settings reaches resume and replay through the route-only
  `settings.guided_tour.resume` and `settings.guided_tour.replay`. These are static wiring obligations, not
  proof of a durable adapter, native handler, recovery, or runtime acceptance. The eleven predecessor `cmd.onboarding.*`
  spellings listed below and their provider-first/Free-Models CTA choreography remain searchable source lineage
  only; none is a production wiring row or compatibility alias. The separate packet candidates cmd.onboarding.back,
  cmd.onboarding.cancel, cmd.onboarding.continue, cmd.onboarding.defer, cmd.onboarding.finish, cmd.onboarding.open_details,
  cmd.onboarding.resume, and cmd.onboarding.skip are source-lineage candidate tokens only and are rejected
  as commands, aliases, and handlers because typed local ui.onboarding.* actions own those semantics. This
  PlanUnit records wiring obligations only and does not generate wiring JSON. Amended Q22, Jared 2026-10-30
  (DL-257): the fifth NieR family supersedes independent-override wording; SSYS-043 owns migration and retained
  Adjust controls. Q22 visible copy is Adjust NieR, or Adjust NieR… in the title-bar menu (foundations source
  confirmation 1030182542-5544). QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the
  actual backup before asking to unlock it. A Recovery Kit is an untrusted locator plus protected recovery
  credential, not a storage place, backup payload, NAS password or cloud sign-in. Offer the Kit first, then
  the explicit no-Kit path to a folder, another device/NAS, or a cloud service. Continue waits for the selected
  file/folder/device/account and required fields. Validate the locator/trust and reach/authenticate the selected
  place through its existing owner. An accepted Kit may unlock that backup, but cannot bypass storage authentication.
  Show Unlock the backup only for a still-locked backup without an accepted unlock; name its selected place.
  Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and snapshot
  selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit
  boundaries remain mandatory; only a verified Backup owner result proves unlock or restore. H5: the onboarding
  owner holds one original inert-state basis for the entire open lifetime. Replacing an already-open screen
  acquires only newly encountered background nodes; it never re-snapshots nodes already held by that modal
  as originally inert. Every close/finish/skip path removes only the modal’s own holds, preserves pre-existing
  inert nodes and restores focus/input. Q1/Q2: onboarding sound defaults on under general.interaction.sound-effects,
  through the existing one player and trusted-gesture gate. Until the Settings owner supplies the applicable
  sound preference, retain the factory-on or current effective choice rather than muting on every refresh.
  An explicit readable Project value wins when it binds; a genuinely refused bound write remains refused. An
  unavailable Settings projection never fabricates a saved value or authorizes a write. DL-259, Jared 2026-10-31:
  ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode through the Settings
  owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars reflect
  the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices,
  assuming no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay
  single; dual copy is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a
  chat reply. Existing cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5
  is a compatibility local adapter to that shared preference, not a tour-only setting or chat ELI5 command.
  The predecessor tour_narration_only tag is retired. D3 A: generated proxy settings support Caddy, NGINX and
  Traefik, with Caddy the default. Nginx Proxy Manager is existing-only: it can be selected as an existing
  proxy but never sent to a generation/install/export operation. DL-259 CERT-1 / srv C1, Jared 2026-10-31:
  onboarding offers Make the settings file or I have one already. The first generates/exports Caddy, NGINX
  or Traefik configuration for the person to add on their own system before the owner’s DNS, reachability and
  live-connection checks; Caddy is the default. The second only checks the existing proxy route and live connection,
  with nothing generated. Set it up for me is removed: Puppet Master does not install or host the proxy. The
  onboarding draft carries proxy_hosting=generate_only or existing_proxy for this new-Server proxy branch and
  keeps proxy_tls null; it collects no certificate choice. Generating a file proves neither installation nor
  consent, identity, secure reachability or a live route. For generation, onboarding proxy_kind is exactly
  caddy, nginx or traefik and maps to reverse_proxy_configuration.proxy_family. The existing-proxy branch may
  record nginx_proxy_manager but never emits a generated-configuration record; neither branch silently substitutes
  a family. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected
  execution host. Official tool sign-ins and private account roots stay with that tool on that host; direct
  API keys are held by Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection
  and Usage share stable account/profile/host/environment references, never provider-name booleans or copied
  secrets. Protected returns are bound to the exact operation, initiating Client/session/generation and execution
  host. Changing account, host or route invalidates stale validation; another account of the same provider
  has a distinct identity. D7 B supersedes the former no-per-Client-node restriction. Native Puppet Master
  apps on Windows, macOS and Linux have their own built-in Tailscale connection and sign in once through the
  shared protected auth owner, with no separate Tailscale app install. The same signed PM-owned Go tsnet helper
  is supervised by its owning PM process. A Server keeps one active node per stable server_id; a native Client
  installation keeps one active node per stable client_id, independent of Projects, windows, tabs, sessions
  and Server endpoint selection. Owner-qualified configuration, process, IPC, authorization, egress and secure-state
  references prevent identity/key sharing or duplicate active nodes. Native Client nodes provide bounded Dial/stream
  access only to verified PM endpoints, not arbitrary proxying or a Server public listener. Server nodes retain
  the automatic private listener; Funnel remains Server-only, explicit, off by default and unavailable on Headscale.
  Human approval and reusable connection identity do not grant PM pairing/trust or work permission. A plain
  browser tab has no embedded Tailscale connection: it needs Remote Link or a private endpoint reachable through
  the device’s own Tailscale connection. It cannot be enrolled by a browser sign-in. Existing user-managed
  host Tailscale stays external and unmanaged. DL-259 srv final, 2026-10-31: Creating observes only the reviewed
  Project creation/open/restore result and its actual prerequisites. It does not run optional remote-access
  configuration. After that owner settlement, a separate postcommit remote-setup view inside automatic_preparation
  runs any requested Remote Access continuation, before the normal provider/Free Models continuation; the eleven-stage
  graph is unchanged. Tailscale/Headscale authorization, new Remote Link output, and configuration-file/export
  or existing-proxy checks (CERT-1 / srv C1) use their existing domain owners, approvals and truthful results.
  Later always finishes onboarding and leaves the committed Project intact: it does not wait for optional setup,
  certify it, undo owner effects or invent readiness. Unstarted setup is deferred; any already-started work
  obeys the owner’s existing cancel/background rules, and the app shows its actual result or pending state.
  Existing whole-session ui.onboarding.skip/close semantics supply this exit without a new mutation command.
  DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds the
  shell, Settings and status views to the stable Client, Server, Execution Host, route and Project identities
  supplied by current owner results and registries, with their actual readiness/deferred state. Display names
  never become IDs, and the reviewed setup plan is intent rather than effective state. Onboarding creates no
  second account/server/Project registry or durable handoff writer; its initial context is a non-authoritative
  join of existing owner receipts/projections, followed by their normal updates. No concept-global object,
  event or store key is a product contract. DL-259 owner answers, Jared 2026-10-31: CERT-1 removes PM certificate
  administration and every certificate-selection/validation gate; configuration generation and actual PM route
  checks report only their own result, never certificate validity. CLOUD-1 uses the protected console one-time-code
  handoff; DESKTOP-RESTORE-1 uses protected native local handoff with no code to type. Both consume Server-owned
  initial claim authorization through the existing exact claim tuple before separate bootstrap/full restore.
  REMOTE-CODE-1 is an accepted pre-build protocol check alongside D4; no code grammar, new resolver command
  or wizard caveat is invented. Existing public-exposure consent and truthful reachability/identity/pairing
  checks remain. DL-259 late integration, 2026-10-31: consume PWIZ-024’s one current resolved service/variant/address
  and validation result for the online-copy/import view, its Continue availability/reason and activation. Recheck
  Protect Connect and restore Continue prerequisites through the same existing owners at activation. Invalid
  or stale input advances nothing and dispatches no owner action. Existing local onboarding IDs, reviewed commit,
  protected auth, permission and return fences remain unchanged. DL-259 FO-6/FO-7/FO-8/FO-9, 2026-10-31: redraw/Copy
  feedback and answered pairing are local view state, not extra onboarding commands or owner transitions. Follow
  PWIZ-022’s protected-field lifetime, SRV-004’s terminal pairing-result handling, F3-182’s acknowledgment
  interval and PWIZ-021’s verified Creating phases. Existing typed local actions and domain approval/recovery/export
  routes remain; refresh never resubmits a consumed result or marks an unexecuted phase complete. DL-259 FO-9
  final, 2026-10-31: Creating’s recovery feedback consumes PWIZ-021/PJCT-007’s current accepted owner result.
  Continue Setup retains the existing cmd.project.resume_creation owner route and its fresh-attempt/retained-recovery
  fence, never the original creation key. Check again consumes the applicable current owner observation/recovery
  result; neither action nor refresh may mark unexecuted phases complete or manufacture Project publication.
  Checklist, block count and stage progress agree on verified settled effects. Existing fourteen local actions,
  exact return, permission and owner-result adoption rules remain; no new phase, recheck or recovery command
  is admitted. DL-259 FO-10 final, 2026-10-31: Connect’s existing ui.onboarding.next control consumes PWIZ-025’s
  current-route reason projection. A visible web-address/Remote Link field or typed-address alternative gets
  its own actionable reason before a hidden Server-list prompt; the found-list prompt is reserved for that
  list. Continue’s disabled feedback and Pip use the same cause and common screen copy. The fourteen typed
  actions, envelopes, owner routes and validation/permission/currentness gates remain unchanged; no new action
  or dispatch is added. DL-271, 2026-10-31: the existing onboarding/authentication routes distinguish OpenCode
  server passwords from provider API keys and retain execution-host credential custody (PO-009). Protect’s
  required fields remain Backup-owner data; its speech is count-neutral and Unlock asks for the recovery phrase
  without a word-count contract. Shared SSH-key eligibility refuses DSA/RSA-1024 before prior authorization/unlock
  and before advance/install. Initial live-invitation waiting says No requests yet with Check again, while
  answered runs keep FO-7’s terminal state. These use existing local actions and owner routes; no new primary
  command, handler, request field or trust/permission bypass.


  DL-272: existing auth/browser/credential/Project/remote/pairing producers retain current payload, permission,
  generation and receipt fences across the footage corrections. Native-Client Sign in before listing is an
  explicit auth action, not discovery or a trust grant. UIW-047/WM-099 register the one new Free Models disable
  producer.


  DL-273, Jared 2026-11-01: Provider choice, profile validation and owner dispatch consume FGI-011’s admitted
  variants. Hosted Forgejo is not offered; only forgejo_self_managed can identify Forgejo in a current profile
  or plan. Existing local actions and Forge/auth/Project command routes remain, and refuse a retired variant
  before accepting or dispatching it. No new handler, command, setting or trust writer is added.


  DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is
  unchanged. generic_git and generic_host remain transport-only, never aliases that restore retired provider,
  review, CI, auth or mirror authority.

  DL-273, Jared 2026-11-01: Onboarding Source Control service producers consume the admission gate in PWIZ-024
  and UIW-015 for their current effective selection, including restored controls and incoming actions. Failed
  admission settles locally before the existing owner route; an unpicked draft cannot validate a retired view
  choice. No new row, command, handler, event or return path is introduced.

  FO-22, 2026-11-02: Reverse navigation and resumed entry consume PWIZ-021/PWIZ-024’s valid path for the current
  answers, including the fresh-Review return and first Back from the service chooser. Existing local actions
  preserve valid answers and exact focus/continuation identity; no abandoned branch or discarded attempt is
  routed as current work. No production row, command, handler, event, preference or typed payload is added.


  Current projects-refresh contract: One reviewed Project setup binding serves onboarding/New Project/conversion-to-new;
  no generic create or clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing,
  and native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name
  only; refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong
  Storage purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical
  move remain distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account
  choices. Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork
  recovery and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive
  pause and last-good protection. The exact consumer contract is UCC-215/WM-101 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Defines owner-referenced Product Onboarding phase graphs and three-scene Guided
  Tour actions, transitions, reverse wiring, and owner-routed GUI behavior.
depends_on:
- PWIZ-021
- PWIZ-022
- PWIZ-023
- F3-520
- ACD-484
- DL-180
- DL-186
- PWIZ-035
- SP-330
- WM-090
- F3-741
- F3-742
unblocks: []
acceptance_criteria:
- Main, connect-existing and Project Later consume the three exact PWIZ-021 stage-order definitions; wiring
  does not re-own their roster. Provider/Free Models phases use a real committed Project on the Project path,
  the reviewed app/Computer binding on Later, and do not run on connect-existing; no path fabricates completed work.
- Back consumes the exact durable history of the currently valid path under PWIZ-021: connect-existing `remote_access_setup`
    returns to `simple_path`, while main-path `remote_access_setup` returns to `server_storage_client`; no
    skipped shortcut stage is synthesized into reverse wiring. FO-22 excludes steps invalidated by a replaced
    answer or permitted discarded attempt rather than replaying their obsolete history.
- The exact current action set contains the fourteen named `ui.onboarding.*` IDs; every authored control emits
  one typed local action and no action is registered as a UICommand, domain event, or production wiring row.
  `simple_path` and `ui.onboarding.choose_simple_path` are current visible behavior.
- '`ui.onboarding.start` preselects the Settings-resolved saved look for first_run, even without a Project; Basic Dark
  is only the factory/pre-claim fallback. settings_rerun keeps the look on screen. `ui.onboarding.choose_look` previews
  the five-family look, including NieR (Q22), the Look menu and the editor panel with no owner route, `cmd.theme.*`
  or Settings transaction; the look commits once at the accepted application/Computer or real-Project boundary (DL-286).'
- Requests and results validate against the closed action schema; applied, disabled, and rejected are distinct,
  and disabled/rejected results dispatch no owner work, write no session/continuation, carry no production
  receipt, and expose exact reasons.
- Every request consumes the exact closed v2 local_context definition, including phase-specific owner-command/preflight/commit
  proof. The schema owns its required/null/gated fields; missing gated proof, an additional/arbitrary/raw field,
  or secret-bearing context fails closed.
- more_ways uses toggle_setup_options plus setup_options/project_options and a matching choice for stage disclosure,
  or update_branch_state plus non-null canonical branch_kind and choice=null for branch-local updates; the
  variants cannot normalize into each other.
- Skip uses skip_product_onboarding/product_onboarding/choice=null with session_skipped and skipped status,
  or skip_optional_scope with matching Project/Remote-Access choice/scope/branch and optional_scope_skipped
  while the session remains active.
- Defer durably writes exact path/stage/setup-mode/local-backend/forge/queued-plan/review/branch/history/revision/continuation/initiating-Client/focus-return
  state before dismissal; Close is non-completing; Skip records an explicit skipped session; Details is ephemeral,
  same-stage, non-persistent, and has no owner command.
- Every inline SVG `?` choice-help control reuses `ui.onboarding.open_details` with `intent=toggle_choice_explanation`,
  exact current-stage scope, a stable help-topic `selection_ref`, and exact expanded state; it is same-stage,
  non-persistent, keyboard reachable, accessibility-linked, and owner-route-free.
- Before exact Project commit, selections are bounded draft writes or observations; only owner-authorized read-only
  preflight and selected-source authentication may dispatch. Both require a valid actual owner request and
  current authorization join, not a local ref/availability claim. Project/repository/filesystem mutation and
  broad provider setup remain forbidden.
- Close/resume preserves the actual Project binding and exact provider/free-model phase. Back does not cross
  into an uncreated draft or replay commit, completed auth, copied Settings, or settled provider work. Local
  action results never claim a production receipt.
- Person confirmation requires matching `path_kind`, `queued_setup_plan_ref`, queued/reviewed revision, exact
  approved-plan SHA-256, session revision, and continuation generation. Automatic Preparation additionally
  requires the matching currentness ref; stale, unconfirmed, expanded, revision-mismatched, hash-mismatched,
  path-mismatched, or currentness-mismatched plans dispatch nothing.
- Owner work uses the selected owner's existing canonical command and sole handler; each unchanged reviewed
  operation dispatches at most once, current terminal owner results reverse-project through ObservableWork/receipt
  refs, and retry/reload/resume observes the existing dedupe identity instead of launching a duplicate.
- Confirmed intents route only to existing Project, Git/Jujutsu/forge, Server/Storage/Client, Remote Access,
  backup/restore, provider, authentication, Settings, widget, layout, Planning, or Assistant Chat owners as
  applicable; Wiring Matrix creates no parallel owner or generic mutation handler.
- A new local Project routes through `cmd.project.new_local with the exact reviewed project_setup_binding,
  selected native backend, typed Starter intent and required child receipts`; `cmd.source_control.repository.init`
  has no request, alias, handler, or visible route.
- Safe History backend selection (`git|jujutsu|null`) is local and independent from optional forge selection
  (`github|gitlab|azure_devops|bitbucket_cloud|bitbucket_data_center|none|null`). Git and Jujutsu have no service
  accounts; account connection/sign-in or verified official signup-page handoff, repository list/create, backend-appropriate
  clone/publish, and Project registration follow their existing owners and exact terminal results.
- First Project, Source Control, Server/Storage/Client, and Remote Access remain distinct progressive stages
  and owner routes; protected AuthBrowserSession content and credentials never enter Onboarding state, transport,
  or evidence.
- Legacy provider-first/four-screen, predecessor-five-stage, and superseded seven-stage rows map once to the
  first unresolved current stage, force `review_confirmation=unconfirmed`, report exact `mapped_stage_counts`
  and `mapped_path_counts`, quarantine secret-bearing rows, and never replay owner work.
- Skip and Close preserve truthful incomplete state, and arrival at `ready` never marks skipped Server, provider,
  Project, restore, Doctor, or other owner work Ready.
- Guided Tour consumes the v3 owner schema's exact `chat_teacher`, `workspace`, `planning_wizard` order and
  eleven `ui.guided_tour.*` actions; local transport creates no command, owner handler, EventRecord, or parallel
  persistence owner.
- The `ui.guided_tour.focus_route` action changes only the mounted application's visible route and focus; it
  cannot satisfy an owner-observed performed checkpoint.
- Tour Next and Back follow valid story beats with exact scene-heading focus but cannot satisfy Teacher selection,
  composer send, same-answer ELI5 (the one extra, simpler reply from Explain this reply simply), panel/widget
  practice, Planning answer edit, or any other required observed checkpoint.
- Every important practice action offers Try it and Show Me through the same mounted owner handler and success
  predicate; stale, unrelated, narrated, or timer-only observations never advance the story.
- Chat opens first; `cmd.persona.select`, `cmd.chat.send`, `cmd.chat.eli5.set` (the quick dot, later replies
  only), and `cmd.chat.eli5.explain_reply` retain their sole Persona/Chat owners and gain exact tour consumers.
  The guided conversation is locally isolated, retains its identity across the chat's Pop out and Dock back
  (the chat never moves inside the window, DL-180), and shows the same answer for ELI5 only as one extra, simpler
  reply from Explain this reply simply; the original reply is never re-sent, regenerated or rewritten (DL-126).
- ? Workspace practice consumes existing panel, workspace-layout, and widget commands according to the chosen
    action. Its four actions (amended 2026-10-09, DL-180) are opening a tab from the "+" menu, opening a file
    from the rail into a panel, splitting by dragging a tab to a panel edge (or the tab menu's Split right
    or Split down) and adding a widget to the dashboard tab (amended 2026-10-10, DL-186
  : Upcoming resets added to the Home dashboard, then moved or resized there); no step asks the learner to
    move or dock the chat. Planning retains at least half of meaningful actions and dwell, accepts a genuine
    edited answer, changes only the dependent consequence, and leaves unsure choices unresolved.
- ELI5 is at the top beside Pause and Skip; `ui.guided_tour.toggle_eli5` changes the shared general.interaction.mode
  preference and never rewrites the Teacher example answer. The same-answer ELI5 checkpoint is never satisfied
  while `cmd.chat.eli5.explain_reply` is not admitted. Effective Reduced Motion is a Settings-owned projection/change
  route; Guided Tour has no Reduced Motion setting or action.
- While a Skip or Finish restore runs, the application's own notices about it stay quiet in every look, and
  the Tour's closing note says what was put back (F3-521, DL-153).
- 'The Tour bar''s Look menu and sound control are not `ui.guided_tour.*` actions: their writes compose `cmd.settings.transaction.preview`
  then `cmd.settings.transaction.apply`, Adjust NieR is `ui.settings.nier_editor.open`, and the Tour''s census
  stays its eleven actions (DL-153).'
- Skip and Finish restore the captured v2 Home layout record (`pm.home_workspace_layout.v2`) through one `cmd.workspace_layout.restore`
  commit (`tour.layout_restore`; amended 2026-10-17, review r1, replacing the `cmd.workspace_layout.*` and
  `cmd.panel_tab.*` commits), and the restore stays quiet (DL-153) (amended 2026-10-09, DL-180).
- Skip restores captured layout, Chat state, placeholder, and focus through existing owners; Finish restores
  by default or keeps layout only on explicit selection through `ui.guided_tour.finish`, then removes practice
  content and focuses the real Planning Wizard with a committed Project, otherwise the No project chat, with no auto-started work. No `ui.guided_tour.restore_layout`,
  `ui.guided_tour.keep_layout`, or generic owner mutation is introduced.
- Close/reload revalidates the last safe checkpoint and original restoration references against current owners
  before resume; missing or stale state restores what still resolves and starts a fresh session with a notice,
  failed restoration exposes recovery, and neither reports completion or captures the temporary arrangement
  as the original.
- Run Onboarding Again discards the tour checkpoint, snapshot ref, resume affordance, and any restoration-pending
  notice; Settings Resume Guided Tour (`settings.guided_tour.resume`) is disabled unless a checkpoint can resume.
- Retired five-chapter ordering and `ui.guided_tour.restore_layout`, `ui.guided_tour.keep_layout`, and `ui.guided_tour.toggle_reduced_motion`
  have no current Tour control, request, alias, handler, or production row; similarly named canonical layout
  or Settings commands remain available to unrelated non-Tour consumers under their existing owners.
- Disabled/rejected Tour actions change no scene or owner state. Stale owner observations, missing exact mounted
  targets, restoration failure, layout failure, or deterministic-reply failure pause or fail closed with a
  named recovery reason and never synthesize completion.
- The eleven listed `cmd.onboarding.*` spellings remain source-lineage-only and appear as neither production
  wiring rows nor compatibility aliases.
- The eight packet candidate `cmd.onboarding.*` tokens remain source-lineage-only and are rejected as commands,
  aliases, handlers, and production rows.
- The provider-first, paid-provider-before-Free-Models, direct limited-Planning-Wizard, and Teacher-copy proposal
  is predecessor lineage rather than current stage, route, or command authority.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to
  unlock it. A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place,
  backup payload, NAS password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder,
  another device/NAS, or a cloud service. Continue waits for the selected file/folder/device/account and required
  fields. Validate the locator/trust and reach/authenticate the selected place through its existing owner.
  An accepted Kit may unlock that backup, but cannot bypass storage authentication. Show Unlock the backup
  only for a still-locked backup without an accepted unlock; name its selected place. Select a copy, coverage
  and preview only afterwards. Repointing invalidates the former unlock and snapshot selection. Owner recovery
  prerequisites, approval, protected secret handling and actual restore/Project commit boundaries remain mandatory;
  only a verified Backup owner result proves unlock or restore. H5: the onboarding owner holds one original
  inert-state basis for the entire open lifetime. Replacing an already-open screen acquires only newly encountered
  background nodes; it never re-snapshots nodes already held by that modal as originally inert. Every close/finish/skip
  path removes only the modal’s own holds, preserves pre-existing inert nodes and restores focus/input. Q1/Q2:
  onboarding sound defaults on under general.interaction.sound-effects, through the existing one player and
  trusted-gesture gate. Until the Settings owner supplies the applicable sound preference, retain the factory-on
  or current effective choice rather than muting on every refresh. An explicit readable Project value wins
  when it binds; a genuinely refused bound write remains refused. An unavailable Settings projection never
  fabricates a saved value or authorizes a write.'
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5.
  Both bars reflect the same effective state. Every opened onboarding question tip and prose help section has
  useful Plain English and technical versions, including FileSafe, service differences, storage, remote access
  and AI/auth choices, assuming no coding experience. Screen copy, control labels, exact fingerprints, paths
  and receipt data stay single; dual copy is limited to tips/help (DL-126). A mode change updates an open tip
  without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5
  is a compatibility local adapter to that shared preference, not a tour-only setting or chat ELI5 command.
  The predecessor tour_narration_only tag is retired. D3 A: generated proxy settings support Caddy, NGINX and
  Traefik, with Caddy the default. Nginx Proxy Manager is existing-only: it can be selected as an existing
  proxy but never sent to a generation/install/export operation. DL-259 CERT-1 / srv C1, Jared 2026-10-31:
  onboarding offers Make the settings file or I have one already. The first generates/exports Caddy, NGINX
  or Traefik configuration for the person to add on their own system before the owner’s DNS, reachability and
  live-connection checks; Caddy is the default. The second only checks the existing proxy route and live connection,
  with nothing generated. Set it up for me is removed: Puppet Master does not install or host the proxy. The
  onboarding draft carries proxy_hosting=generate_only or existing_proxy for this new-Server proxy branch and
  keeps proxy_tls null; it collects no certificate choice. Generating a file proves neither installation nor
  consent, identity, secure reachability or a live route. For generation, onboarding proxy_kind is exactly
  caddy, nginx or traefik and maps to reverse_proxy_configuration.proxy_family. The existing-proxy branch may
  record nginx_proxy_manager but never emits a generated-configuration record; neither branch silently substitutes
  a family. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected
  execution host. Official tool sign-ins and private account roots stay with that tool on that host; direct
  API keys are held by Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection
  and Usage share stable account/profile/host/environment references, never provider-name booleans or copied
  secrets. Protected returns are bound to the exact operation, initiating Client/session/generation and execution
  host. Changing account, host or route invalidates stale validation; another account of the same provider
  has a distinct identity. D7 B supersedes the former no-per-Client-node restriction. Native Puppet Master
  apps on Windows, macOS and Linux have their own built-in Tailscale connection and sign in once through the
  shared protected auth owner, with no separate Tailscale app install. The same signed PM-owned Go tsnet helper
  is supervised by its owning PM process. A Server keeps one active node per stable server_id; a native Client
  installation keeps one active node per stable client_id, independent of Projects, windows, tabs, sessions
  and Server endpoint selection. Owner-qualified configuration, process, IPC, authorization, egress and secure-state
  references prevent identity/key sharing or duplicate active nodes. Native Client nodes provide bounded Dial/stream
  access only to verified PM endpoints, not arbitrary proxying or a Server public listener. Server nodes retain
  the automatic private listener; Funnel remains Server-only, explicit, off by default and unavailable on Headscale.
  Human approval and reusable connection identity do not grant PM pairing/trust or work permission. A plain
  browser tab has no embedded Tailscale connection: it needs Remote Link or a private endpoint reachable through
  the device’s own Tailscale connection. It cannot be enrolled by a browser sign-in. Existing user-managed
  host Tailscale stays external and unmanaged.'
- 'DL-259 srv final, 2026-10-31: Creating observes only the reviewed Project creation/open/restore result and
  its actual prerequisites. It does not run optional remote-access configuration. After that owner settlement,
  a separate postcommit remote-setup view inside automatic_preparation runs any requested Remote Access continuation,
  before the normal provider/Free Models continuation; the eleven-stage graph is unchanged. Tailscale/Headscale
  authorization, new Remote Link output, and configuration-file/export or existing-proxy checks (CERT-1 / srv
  C1) use their existing domain owners, approvals and truthful results. Later always finishes onboarding and
  leaves the committed Project intact: it does not wait for optional setup, certify it, undo owner effects
  or invent readiness. Unstarted setup is deferred; any already-started work obeys the owner’s existing cancel/background
  rules, and the app shows its actual result or pending state. Existing whole-session ui.onboarding.skip/close
  semantics supply this exit without a new mutation command.'
- 'DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds
  the shell, Settings and status views to the stable Client, Server, Execution Host, route and Project identities
  supplied by current owner results and registries, with their actual readiness/deferred state. Display names
  never become IDs, and the reviewed setup plan is intent rather than effective state. Onboarding creates no
  second account/server/Project registry or durable handoff writer; its initial context is a non-authoritative
  join of existing owner receipts/projections, followed by their normal updates. No concept-global object,
  event or store key is a product contract.'
- 'DL-259 owner answers, Jared 2026-10-31: CERT-1 removes PM certificate administration and every certificate-selection/validation
  gate; configuration generation and actual PM route checks report only their own result, never certificate
  validity. CLOUD-1 uses the protected console one-time-code handoff; DESKTOP-RESTORE-1 uses protected native
  local handoff with no code to type. Both consume Server-owned initial claim authorization through the existing
  exact claim tuple before separate bootstrap/full restore. REMOTE-CODE-1 is an accepted pre-build protocol
  check alongside D4; no code grammar, new resolver command or wizard caveat is invented. Existing public-exposure
  consent and truthful reachability/identity/pairing checks remain.'
- 'DL-259 late integration, 2026-10-31: consume PWIZ-024’s one current resolved service/variant/address and
  validation result for the online-copy/import view, its Continue availability/reason and activation. Recheck
  Protect Connect and restore Continue prerequisites through the same existing owners at activation. Invalid
  or stale input advances nothing and dispatches no owner action. Existing local onboarding IDs, reviewed commit,
  protected auth, permission and return fences remain unchanged.'
- 'DL-259 FO-6/FO-7/FO-8/FO-9, 2026-10-31: redraw/Copy feedback and answered pairing are local view state,
  not extra onboarding commands or owner transitions. Follow PWIZ-022’s protected-field lifetime, SRV-004’s
  terminal pairing-result handling, F3-182’s acknowledgment interval and PWIZ-021’s verified Creating phases.
  Existing typed local actions and domain approval/recovery/export routes remain; refresh never resubmits a
  consumed result or marks an unexecuted phase complete.'
- 'DL-259 FO-9 final, 2026-10-31: Creating’s recovery feedback consumes PWIZ-021/PJCT-007’s current accepted
  owner result. Continue Setup retains the existing cmd.project.resume_creation owner route and its fresh-attempt/retained-recovery
  fence, never the original creation key. Check again consumes the applicable current owner observation/recovery
  result; neither action nor refresh may mark unexecuted phases complete or manufacture Project publication.
  Checklist, block count and stage progress agree on verified settled effects. Existing fourteen local actions,
  exact return, permission and owner-result adoption rules remain; no new phase, recheck or recovery command
  is admitted.'
- 'DL-259 FO-10 final, 2026-10-31: Connect’s existing ui.onboarding.next control consumes PWIZ-025’s current-route
  reason projection. A visible web-address/Remote Link field or typed-address alternative gets its own actionable
  reason before a hidden Server-list prompt; the found-list prompt is reserved for that list. Continue’s disabled
  feedback and Pip use the same cause and common screen copy. The fourteen typed actions, envelopes, owner
  routes and validation/permission/currentness gates remain unchanged; no new action or dispatch is added.'
- 'DL-271, 2026-10-31: the existing onboarding/authentication routes distinguish OpenCode server passwords
  from provider API keys and retain execution-host credential custody (PO-009). Protect’s required fields remain
  Backup-owner data; its speech is count-neutral and Unlock asks for the recovery phrase without a word-count
  contract. Shared SSH-key eligibility refuses DSA/RSA-1024 before prior authorization/unlock and before advance/install.
  Initial live-invitation waiting says No requests yet with Check again, while answered runs keep FO-7’s terminal
  state. These use existing local actions and owner routes; no new primary command, handler, request field
  or trust/permission bypass.'
- 'DL-272: existing auth/browser/credential/Project/remote/pairing producers retain current payload, permission,
  generation and receipt fences across the footage corrections. Native-Client Sign in before listing is an
  explicit auth action, not discovery or a trust grant. UIW-047/WM-099 register the one new Free Models disable
  producer.'
- 'DL-273, Jared 2026-11-01: Provider choice, profile validation and owner dispatch consume FGI-011’s admitted
  variants. Hosted Forgejo is not offered; only forgejo_self_managed can identify Forgejo in a current profile
  or plan. Existing local actions and Forge/auth/Project command routes remain, and refuse a retired variant
  before accepting or dispatching it. No new handler, command, setting or trust writer is added.'
- 'DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is
  unchanged. generic_git and generic_host remain transport-only, never aliases that restore retired provider,
  review, CI, auth or mirror authority.'
- 'DL-273: Existing routes remain unchanged for admitted choices, while retired choices from any producer state
  reach no auth or service owner.'
- 'FO-22: Back/forward/resumed-entry consumers share PWIZ-021/PWIZ-024’s current valid path, fresh-Review return
  and service-chooser exit; valid history stays reversible without reopening abandoned steps, owner work or
  stale authority.'
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-215; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- Plans/guided_tour_contracts.schema.json
- Plans/guided_tour_contract_fixtures.json
- future native Product Onboarding and Guided Tour local-action, owner-route, reverse-wiring, accessibility,
  and visual fixtures
risk_class: onboarding_fake_command_or_parallel_owner_wiring
reasoning_tier: high
context_scope: product_onboarding_and_guided_tour_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- future Product Onboarding and Guided Tour local-action and owner-route bindings
node_compile_hint:
  mode: product_onboarding_typed_local_action_wiring
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0016
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0032
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0033
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0035
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0036
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0037
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0038
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0040
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0041
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0042
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0043
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0045
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0046
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0047
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/onboarding_doctor_user_decisions_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/assistant_provider_wizard_proposal_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/user_accepts_provider_wizard_proposal_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/doctor_onboarding_plan_review_20260701.json
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/DECISIONS-ONBOARDING.md (Owner questions, Jared 2026-10-31;
  DL-259)
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/srv/REPORT.md — Owner answers C1–C4, Jared 2026-10-31;
  product-only rules, no hints.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/onb/REPORT.md — GLM Name/Kept in amendment at
  7aafb35322; product behavior only.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/fields/REPORT.md — GLM online-service validation
  and same-kind sweep; source implementation serviceChoice and address map are lineage only.
- Concepts/onboarding/opus-5.5/src/js/73-screens-ai.js at cf0ae92b9a; 638b68f169 makes phase-skip feedback
  immediately visible. Source DOM keys, callback helpers and demonstration controls are not product APIs.
- 'PM7 FO-9 final 503368802df57c9d35660d0a89dea15df01afc53 (completes b75da99bef), merged GUI d5a370fc98: 72-screens-review.js
  shownPhases and 55-scenes.js creating props/vars are source lineage, not native API names. Lead 1031175210-c5f1;
  fields report FO-9 final.'
- PM7 FO-10 final 03a02a178b1c386488b4a6f7865f9172cca7990c, merged integration 619cd29955; lead 1031184303-22ee
  and srv/final-onb FO-10 reports. 67-screens-connect.js routeReason/c-route foot and pip.oops copy keys are
  source lineage, not native API/error-grammar admission.
- 'PM7 final batch, lead 1031214952-2d19 (2026-10-31), integration 2819a3def0: FO-11 2a3661f021; FO-12/Unlock
  4c6305553d; weak-key/waiting view dfbaacbad7. Provider/onboarding/server reports are source lineage only;
  no concept host, seeded situation, artificial delay or helper API is a product requirement. Lead 1031215509-a74e
  confirms unconditional weak-key refusal.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md,
  2026-11-01. Source spellings are lineage, not product API.
- 'Jared 2026-11-01 via PM7 lead: hosted Forgejo is not offered; Forgejo repository-restricted tokens — we
  can leave it for now. Fields8762cda61a658081878344ddff95f9916c1aa0f0 is source lineage only.'
- DL-273, Jared 2026-11-01 via lead1101190655-f8ab; removal of agent-proposed hosted offerings, Cursor AI unchanged.
- source_ref:chat:2026-11-03-projects-pass2-approved
source_atom_ids:
- atom-0016
- atom-0032
- atom-0033
- atom-0035
- atom-0036
- atom-0037
- atom-0038
- atom-0040
- atom-0041
- atom-0042
- atom-0043
- atom-0045
- atom-0046
- atom-0047
decision_refs:
- dec-0003
- dec-0004
- dec-0006
- dec-0007
- dec-0008
preserved_exact_tokens:
- welcome
- simple_path
- first_project
- source_control_setup
- server_storage_client
- remote_access_setup
- review_setup_plan
- automatic_preparation
- ready
- path_kind
- queued_setup_plan_ref
- queued_setup_plan_revision
- reviewed_setup_plan_revision
- review_confirmation
- approved_setup_plan_sha256
- automatic_preparation_currentness_ref
- mapped_stage_counts
- mapped_path_counts
- scm_backend_selection
- forge_provider_selection
- ui.onboarding.start
- ui.onboarding.next
- ui.onboarding.back
- ui.onboarding.close
- ui.onboarding.skip
- ui.onboarding.defer
- ui.onboarding.open_details
- ui.onboarding.more_ways
- ui.onboarding.choose_simple_path
- ui.onboarding.open_owner_flow
- ui.onboarding.run_automatic_preparation
- ui.onboarding.choose_first_project
- ui.onboarding.finish
- ui.onboarding.choose_look
- usage
- planning_wizard
- chat_teacher
- ui.guided_tour.start
- ui.guided_tour.next
- ui.guided_tour.back
- ui.guided_tour.pause
- ui.guided_tour.resume
- ui.guided_tour.skip
- ui.guided_tour.focus_route
- ui.guided_tour.toggle_eli5
- tour_narration_only
- ui.guided_tour.finish
- ui.guided_tour.replay
- local_context
- skip_product_onboarding
- skip_optional_scope
- toggle_setup_options
- update_branch_state
- session_skipped
- optional_scope_skipped
- Set up a paid provider
- Use this provider
- Sign in
- Set up provider
- Reconnect
- Skip for now
- Review Free Models
- Maybe later
- Continue to Planning Wizard
- Open Planning Wizard
- onboarding_setup_state
- Provider setup is not finished
- Teacher
- cmd.onboarding.back
- cmd.onboarding.cancel
- cmd.onboarding.continue
- cmd.onboarding.defer
- cmd.onboarding.finish
- cmd.onboarding.open_details
- cmd.onboarding.resume
- cmd.onboarding.skip
- Explain this reply simply
- cmd.chat.eli5.explain_reply
stale_retired_dispositions:
- server_setup is superseded seven-stage source lineage only; current wiring uses server_storage_client.
- The five-chapter chat_teacher, shell_navigation, panel_layout, widget_workspace, planning_wizard order is
  retired source lineage and never a current Tour route.
- ui.guided_tour.restore_layout is retired as a Tour action; existing layout-owner commands remain available
  to unrelated consumers.
- ui.guided_tour.keep_layout is retired as a Tour action; existing layout-owner commands remain available to
  unrelated consumers.
- ui.guided_tour.toggle_reduced_motion is retired as a Tour action; Settings remains the sole Reduced Motion
  owner for every consumer.
- cmd.onboarding.first_run.open is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.provider_setup.open is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.provider_setup.use_provider is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.skip_to_planning_wizard is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.free_models.review is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.free_models.defer is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.review_setup is source-lineage-only; it is neither a production row nor a compatibility alias.
- cmd.onboarding.open_planning_wizard is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.free_models.refresh is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.free_models.retry is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.free_models.setup is source-lineage-only; it is neither a production row nor a compatibility
  alias.
- cmd.onboarding.back, cmd.onboarding.cancel, cmd.onboarding.continue, cmd.onboarding.defer, cmd.onboarding.finish,
  cmd.onboarding.open_details, cmd.onboarding.resume, and cmd.onboarding.skip are packet source-lineage candidates
  rejected as commands, aliases, and handlers.
- 'Amended 2026-10-09 (DL-180): the move-or-dock-chat practice retires; the workspace chapter practises the
  "+" menu, opening a file from the rail, splitting by dragging a tab and adding a widget to the dashboard
  tab, and the tour captures and restores the v2 Home layout record.'
- 'Amended 2026-10-10 (DL-186; P1 B, P10): the widget practice teaches Upcoming resets on the Home dashboard,
  added then moved or resized, its widget commands naming the Home board in room.'
negative_constraints:
- Do not generate wiring JSON, WorkNodes, NodeSeeds, executable queues, or runtime dispatch during this compile
  phase.
- Do not register a `cmd.onboarding.*` semantic command, production row, compatibility alias, generic handler,
  or EventRecord.
- Do not give a local `ui.onboarding.*` action a fictitious domain handler or let it replay owner work.
- Do not accept open-ended local_context, raw/arbitrary payload copies, secret-bearing values, or ambiguous
  more_ways/skip variants.
- Do not claim native Slint, dispatcher, handler, persistence, or runtime wiring from schemas, static assertions,
  PMConcept7, or browser evidence.
- Do not turn the bounded modal into a route or add browser-style Back/breadcrumb chrome.
- Do not restore provider-first setup or insert peer advanced/Tour stages; paid-provider then Free Models are
  the PWIZ-021 post-Project phases, not pre-Project setup. Do not treat `ready` as universal owner readiness.
- Do not broaden current owner-authorized precommit reads/selected-source auth into mutation; do not accept
  stale revision/hash/path/continuation/currentness or a ref-shaped authorization claim. Exact reviewed Project
  commit remains mandatory before provider phases.
- Do not restore the retired five-chapter Tour, synthesize separate move/resize/configure/focus checkpoints,
  or admit retired restore-layout, keep-layout, or Tour-owned Reduced Motion actions.
- Do not let narration, timers, generic Next, look-alike controls, or browser/static fixtures fabricate a performed
  Tour checkpoint, owner result, native handler, production receipt, or completion.
- Do not persist Guided Tour scene, status, Teacher text, focus, motion, demonstrated-action, or completed-action
  state.
- Do not redefine installation, claim, pairing, remote access, provider auth, Project, backup/restore, update,
  Doctor, storage, or Planning Wizard engines in Wiring_Matrix.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
- Plans/Planning_Wizard.md
```
### WM-040 - DRY Method Settings Wiring

```yaml
plan_unit_id: WM-040
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Under DL-408 (replacing DL-041 naming), the eventual DRY Method mutation path reuses the existing cmd.settings.transaction.preview
  and cmd.settings.transaction.apply sequence for the exact app.agent_rules.dry_method_default_guard identity,
  preserving enabled | disabled_by_user and default enabled. The sole Settings change event spelling is settings.layer.changed;
  its eventual closed contract must preserve this exact key and the existing transaction_id, request_id, project_id,
  changed_setting_ids, revisions and receipt_ref of pm.settings_transaction_result.v1. Settings and Storage
  retain scope and persistence authority; the app. spelling alone confers no scope or writer authority; the
  admitted Settings level/key model applies, but owner key-to-setting mapping still must be proven. The exact
  owner key is not automatically a valid ordinary setting_id: do not insert it into changed_setting_ids, silently
  substitute memory.assembly.dry-method-guard, or claim a closed writer mapping until owner evidence establishes
  it. Until that mapping and writer are proven, owner_contract_missing disables the toggle and prevents mutation
  command dispatch and setting writes; naming agreement alone cannot enable the action. Until the existing owner-adoption prerequisites are satisfied, no settings.layer.changed EventRecord is emitted. Assistant Chat and run-detail DRY disclosure
  projections continue to consume owner readback and receipts, and SSYS-023 renders the same requested/effective
  owner projection. The retired cmd.settings.agent_rules.dry_method_default_guard.set row cannot grant dispatch,
  handler or emission authority. Historical settings.agent_rules.dry_method_default_guard.updated records remain
  read-only lineage; no automatic alias or payload rewrite is introduced. Turning off the default guard preserves
  receipt provenance and all explicit instructions, safety, secrets, source authority, governance, permissions
  and source-control hygiene.


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Defines user-visible settings toggle wiring and disclosure refresh behavior.
depends_on:
- UCC-104
- CV-299
- SP-223
- ACD-429
- SSYS-023
unblocks:
- ATS-018
acceptance_criteria:
- Missing owner-key/writer mapping yields owner_contract_missing with zero mutation dispatches and writes.
  Only after the mapping is proven may the existing transaction sequence write enabled or disabled_by_user
  under current owner scope, revision and receipt rules.
- Only settings.layer.changed records that change under DL-408 and existing owner-adoption prerequisites,
  and historical dedicated names are not automatic aliases.
- Assistant Chat and run-detail disclosures refresh after the setting changes.
- Disabled DRY state remains receipt-backed and does not bypass non-DRY authority boundaries.
- Settings renders the same requested/effective DRY owner projection and never becomes a second DRY owner.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- DRY Method settings wiring fixture
risk_class: dry_method_settings_wiring_gap
reasoning_tier: high
context_scope: dry_method_settings_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- future Settings command wiring
node_compile_hint:
  mode: dry_method_settings_wiring
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_compile_readiness_matrix.json:dry-app-default
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_compile_readiness_matrix.json:dry-chat-what-why
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_defaults_matrix.json:dry-val-001
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_defaults_matrix.json:dry-val-002
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0073
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0074
- Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0089
- source_ref:chat:2026-11-03-projects-pass2-approved
source_atom_ids:
- atom-0073
- atom-0074
- atom-0089
decision_refs:
- dec-0016
- dec-0017
preserved_exact_tokens:
- cmd.settings.agent_rules.dry_method_default_guard.set
- app.agent_rules.dry_method_default_guard
- enabled
- disabled_by_user
- settings.agent_rules.dry_method_default_guard.updated
- DRY applied
- DRY degraded
- DRY disabled
negative_constraints:
- Do not generate wiring JSON, WorkNodes, or executable queues during this compile phase.
- Do not treat disabled DRY as permission to bypass explicit instructions, safety, secrets, source authority,
  governance, permissions, or source-control hygiene.
- Do not hide trust-affecting DRY state in backend logs only.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
- Plans/storage-plan.md
```

## Cozy Shelves Panel Reconciliation Addendum - 2026-07-27

This addendum records the production wiring absorption of the Cozy Shelves catalog registrations (UI_Command_Catalog Cozy Shelves Panel Reconciliation Addendum - 2026-07-27, UCC-127..UCC-138); the contract content lives in `Plans/Wiring_Matrix.production.json`, not in this file, and no markdown wiring tables are added here.
Thirty-six planned wiring rows were appended to `Plans/Wiring_Matrix.production.json` (`catalog.github_actions_rerun` through `catalog.docker_compose_open_file`) covering the newly registered canonical commands of the eight rail panels, each carrying handler target, `state.cmd_<snake>.enabled` / `state.cmd_<snake>.disabled_reason` projections, receipt-or-event effect, accessibility contract, and the six test-evidence class placeholders from the PMConcept_Control_Reconciliation template.
Every appended row is future-evidence-only: `handler_status: planned` and `owner_doc_ref` are recorded in each row's `evidence_required` field per the established planned-row convention, because `Plans/Wiring_Matrix.schema.json` forbids additional top-level fields; no row asserts that any handler, runtime, or Slint surface exists.
`Plans/Wiring_Matrix.production.exclusions.json` gains the `cmd.agents` / `cmd.editor` family roots, the retired or alias prototype tokens adjudicated by the catalog addendum, keeping the catalog-to-production coverage gate closed in both directions.
This addendum creates no WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks, and validation runs through `python3 scripts/pm-plans-verify.py run-gates` (validate-wiring-matrix) executed by the orchestrated pipeline after all reconciliation docs land.

## u11 Prism II Usage Wiring Addendum - 2026-08-18

This addendum records the wiring obligation for the one new Usage command registered by UCC-146. One row,
`catalog.usage_forecast_request`, is appended to `Plans/Wiring_Matrix.production.json` with all thirteen
required fields. The addendum generates no wiring JSON of its own and creates no WorkNodes, NodeSeeds,
executable queues, implementation files, runtime artifacts, production build tasks, final manifests, or
PNC-019 receipts.

The row carries `expected_event_types: []`. That is the ruling, not an omission: all four existing
usage-named production rows carry the same empty list, the Event Authority denominator is `UNKNOWN_OPEN`,
and wiring must record the missing-event-registration disposition rather than fabricate an expected event.
Admission of a usage event family is a separate, individually adjudicated change that requires a registry
row with its own payload schema file and retention policy reference, an existing owner anchor, and a fresh
reconciliation of the open Event Authority finding; bulk registration is forbidden. Until all of that
lands, populating this row's event list would be a governance violation rather than an improvement.

### WM-044 - Usage Forecast Wiring Obligation

```yaml
plan_unit_id: WM-044
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Production wiring for cmd.usage.forecast.request is the single row catalog.usage_forecast_request carrying
  all thirteen required fields: ui_element_id matching its key, ui_location naming the Usage page host,
  ui_command_id, the sole handler location, an empty expected_event_types list, acceptance checks, the
  standing evidence-required sentence, a state selector and a disabled-reason projection under the
  state.commands namespace, a receipt effect contract with a dispatch receipt reference, a full
  accessibility contract, the four standard test-evidence items, and an event-test requirement asserting a
  no-persist disposition. The row declares no event family and no route contract, because the command
  requests a labelled projection rather than navigating; it is not a usage route/open row and must not
  borrow the usage route correlation-passthrough contract. The empty event list is the required state while
  the Event Authority denominator remains UNKNOWN_OPEN, and it changes only through individual Event
  Authority admission of a named usage family with its own payload schema, retention policy reference, and
  existing owner anchor. No second primary row is created for this command, and the rejected candidate
  cmd.provider.usage.open_management is recorded as an excluded token rather than wired.
  Amended 2026-10-17 (DL-228): the redesigned Usage page has no Request forecast control: month-end figures
  are labelled estimates read from the projection (UF-107), so catalog.usage_forecast_request has no Usage
  producer and its "Forecast module" location is lineage until an owner places one.
gui_related: true
gui_classification_reason: Wiring determines whether the visible Usage forecast control dispatches a canonical command and how its unavailability is announced.
depends_on: [WM-034, WM-043, UCC-146, CS-067]
unblocks: []
acceptance_criteria:
  - catalog.usage_forecast_request validates against the production wiring schema with all thirteen required fields and a ui_element_id matching its entries key.
  - The row declares expected_event_types as an empty list and carries an event-test requirement asserting a no-persist dispatch disposition.
  - The row declares a receipt effect contract and no route contract, and is not asserted against the usage route/open correlation-passthrough requirement.
  - The row carries the four standard test-evidence kinds and the standing evidence-required sentence.
  - cmd.provider.usage.open_management has no production wiring row and is present in the production exclusions token list.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
  - future Usage forecast wiring fixture suite
risk_class: usage_wiring_false_event_certification
reasoning_tier: high
context_scope: usage_forecast_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
  - Plans/Wiring_Matrix.production.exclusions.json
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: usage_forecast_wiring_obligation
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Concepts/usage-concepts/QwenUsageConcept/u11-prism.html (u11 Prism II Usage concept; source-lineage-only)"
  - Concepts/usage-concepts/PM_Usage_Independent_Audit_2026-08-17/handoff/PORT_HANDOFF_PLANS_ROUTE.md
  - Concepts/usage-concepts/PM_Usage_Independent_Audit_2026-08-17/handoff/HANDOFF_CORRECTIONS.md
preserved_exact_tokens:
  - catalog.usage_forecast_request
  - cmd.usage.forecast.request
  - missing_event_registration
  - UNKNOWN_OPEN
  - "state.commands.usage_forecast_request.availability"
negative_constraints:
  - Do not populate expected_event_types for this row before individual Event Authority admission of a named usage family.
  - Do not add a usage event family to the event family registry in this change.
  - Do not create a second primary wiring row for the same command.
  - Do not wire the rejected candidate id.
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/UI_Command_Catalog.md
  - Plans/Commands_System.md
```

## PMConcept7 settled interaction production wiring addendum - 2026-08-27

Production wiring for the recovered PMConcept7 surfaces is command-owner-first and settled-state-only.
The machine-readable rows in `Plans/Wiring_Matrix.production.json` carry the same producer, handler,
state selector, effect, cancellation, error, and evidence boundaries summarized here.

Amended 2026-10-09 (DL-180): Home is one universal panel system and the chat a fixed column (WM-090). The Home row
below now covers every panel and tab commit (`cmd.panel_tab.*` and `cmd.workspace_layout.*` on
`pm.home_workspace_layout.v2`, SP-330); Collapse Bottom Terminal retires and any panel folds to its strip. The Chat row
no longer re-seats the chat: show and hide stay `cmd.panel.switch`, the width is
`cmd.workspace_layout.resize_surface` with `{ surface: chat, width }`, and Pop out and Dock back are `cmd.panel.undock`
and `cmd.panel.redock` with `chat` (UCC-203). Dashboard widgets live in dashboard tabs, each board kept per project as
`widget_layout:v1:<project_id>:<board_id>` (WS-030; amended 2026-10-10, DL-186; it read: each board in its own
`widget_layout:v1:dashboard:<board_id>`).

Amended 2026-10-10 (DL-186): every dashboard tab is its own board on the Usage board engine. The rows below that say
Usage now hold on every dashboard board too: a dashboard's resize and reorder preview and settle exactly as the Usage
page's, with gravity at settle and no frozen peers (the clause "Dashboard resize peers remain frozen" and
"Dashboard reflows after commit" are retired), and Tidy on a dashboard is the same one `cmd.widget.move` with
`arrange` (`detail` `diagnostics`, `Plans/Widget_System.md#WS-019`). A dashboard's widget commands name the board in
their existing `room` field, not `board_id`, and each board is kept per project as
`widget_layout:v1:<project_id>:<board_id>` (`Plans/Widget_System.md#WS-030`); the wave 1 key
`widget_layout:v1:dashboard:<board_id>` was never written. A dashboard's own Live readings is the Usage page's one
Live / Paused choice (the Live / Paused row). The dashboard tab's own controls are WM-090's Dashboard tab table.

| Producer | Command/disposition | Handler/reducer and owner state | Persistence/effect | Consumer | Cancel/error path |
|---|---|---|---|---|---|
| Usage/Dashboard widget add/remove/configure | existing `cmd.widget.*` row, naming the board in its existing `room` field in a dashboard tab (amended 2026-10-09; amended 2026-10-10, DL-186: it read addressed by `board_id`) | `handlers::widget::*`; Widget System owner | settled `widget_layout:v1:usage` on the Usage page, or in a dashboard tab that board's per-project `widget_layout:v1:<project_id>:<board_id>` (amended 2026-10-10, DL-186, WS-030; it read: `widget_layout:v1:usage` or `widget_layout:v1:dashboard`, per board `widget_layout:v1:dashboard:<board_id>` from 2026-10-09, a key never written); dispatch receipt; no persisted domain event | current widget host and saved layout projection | disabled/rejected/stale result leaves owner state unchanged |
| Usage/Dashboard resize or reorder | `cmd.widget.resize` / `cmd.widget.move` on changed pointer release, keyboard reorder drop, or atomic keyboard-resize activation; preview is `view_only` | `handlers::widget::resize` / `handlers::widget::move`; surface-specific local draft: Usage pointer resize and pointer/keyboard reorder visibly repack affected peers in the held preview and apply Usage board gravity only at settle, Dashboard resize peers remain frozen (retired 2026-10-10, DL-186: every dashboard board previews and settles as the Usage board does) | one settled write and receipt for the whole room, gravity included; no pointer-preview event | Usage retains the accepted last-painted pointer-preview topology once, with gravity applied at settle; Dashboard reflows after commit (retired 2026-10-10, DL-186: a dashboard board keeps its last-painted preview the same way) | Escape, `pointercancel`, invalid/no-change release/drop/activation restores prior geometry/order and dispatches nothing |
| Usage Tidy (card menu or Customize panel) | one existing `cmd.widget.move` carrying `arrange` `{ mode: "tidy", detail }` for the whole repacked room | `handlers::widget::move`; Widget System owner (`Plans/Widget_System.md#WS-019`) | one settled layout transaction: one write of `widget_layout:v1:usage` and one receipt; no per-card move, no Tidy command | current Usage room and saved layout projection | a Tidy that moves nothing dispatches nothing; rejection leaves the pre-Tidy layout |
| Usage size picker preset | `cmd.widget.resize` with the preset's geometry | `handlers::widget::resize`; settled record stores `preset_id` (`Plans/Widget_System.md#WS-020`) | one settled write and receipt, gravity included; picker open and row-hover preview are `view_only` | current Usage card and saved layout projection | dismissing the picker or an unchanged choice dispatches nothing |
| Home move/resize/collapse/reset (amended 2026-10-09: every panel and tab commit) | `cmd.workspace_layout.*` and `cmd.panel_tab.*` rows (WM-090) | `handlers::workspace_layout::*`, `handlers::panel_tab::*`; `pm.home_workspace_layout.v2` owner (`pm.home_workspace_layout.v1` is a read-only migration input) | one revision-checked commit; existing `workspace.layout_changed` effect with its v2 payload (CV-361); no preview effect | Home panels: split tree, tabs, sizes and folded panels | cancel/invalid/stale revision restores prior layout and emits no command/effect; error projects owner reason |
| Home preset size | concept alias normalized to `cmd.workspace_layout.resize_surface` | preset resolver produces committed width/height/flex and optional `preset_id` | same resize commit as direct resize | Home surface layout | no primary `cmd.workspace_layout.size_surface` row or handler exists |
| Usage Refresh | `cmd.usage.refresh` | `handlers::usage::refresh`; existing Usage projection owner | no-persist dispatch receipt; background refresh remains independent | Usage freshness/health projection | unavailable/stale failure remains visible and does not overwrite current projection |
| PMConcept7 Ledger attempt drill-through | `cmd.nav.open_usage_subject`, with stable `attempt_id` and `usage_event_ref` | `handlers::nav::open_usage_subject`; route/open owner resolves `route_target.object_kind = usage_attempt` plus `object_id = attempt_id`; usage_event/provider/account/runtime refs are correlation | route/open receipt, no fabricated domain event, no `OpenSubject` | canonical Usage attempt inspector/route | missing/invalid attempt identity or unavailable target returns typed route/open failure without state mutation |
| Aggregate provider/account/panel details | `view_only` local inspector | current Usage projection; no router or command handler | no command, receipt, domain event, or persistence | local inspector | missing presentation data remains local; no fallback route or invented object kind |
| Usage Accounts Use this account | `cmd.account.select_profile`, shown only when `supports_manual_set_active` | `handlers::account::select_profile`; Multi-Account owner (`Plans/Multi-Account.md#MA-073`) | dispatch receipt and the existing `account_switch_event` history; no Usage-side state | the account card and every account and provider projection | past the provider's switch point it asks first; declining dispatches nothing; owner disabled reasons stay visible |
| Usage Accounts provider Auto-switch toggle and switch level | `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply` at scope `provider` | `handlers::settings::transaction_preview` / `handlers::settings::transaction_apply`; Settings owner (`Plans/Settings_System.md#SSYS-044`) | one Settings transaction per settled change, read back | the provider plate and Settings › Providers & Accounts, showing the same value | stale revision, invalid value or denial leaves the stored value and both surfaces unchanged and shows the reason |
| Usage Accounts account switch level (D43, 2026-10-10) | `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply` at scope `account` with the account id | `handlers::settings::transaction_preview` / `handlers::settings::transaction_apply`; Settings owner (`Plans/Settings_System.md#SSYS-044`) | one Settings transaction per settled change, read back | the account's card and Details and its own row in Settings › Providers & Accounts, showing the same value | a level at or past the warning level that applies to the account is offered only as disabled, with the reason; stale revision, invalid value or denial leaves the stored value and both surfaces unchanged and shows the reason |
| Usage room/scope/range/disclosure/filter/More-menu | `view_only` | current Usage view projection | no command/receipt/event; settled preference storage remains storage-owned | current Usage render | dismissal/cancel restores or retains prior local selection |
| Usage Live / Paused | `view_only` | current Usage view projection holds or applies arriving projection updates | no command/receipt/event; the remembered choice is the storage-owned Usage view preference `live` | current Usage render | none; the concept's demo controls have no row (`Plans/usage-feature.md#UF-107`) |
| Context ring popup/hover | `view_only` | shared Assistant local overlay projection | no command/receipt/event | compact context summary | dismissal emits nothing |
| Context ring `Compact Now` | `cmd.chat.compact_context` | `handlers::chat::compact_context`; live Prompt Pipeline/context owner | explicit dispatch receipt and visible result/projection; no fabricated `context.compaction.*` event while unregistered | the same ring and Context Detail Pane | already-running/no-op/degraded/unavailable/retry/failed states remain visible and preserve thread identity |
| Context ring `More Details` and pane focus/close | existing thread Context Detail Pane commands | `handlers::chat::*thread_context_details`; shared Assistant/thread state | no-persist receipt/layout state | one shared Context Detail Pane | unavailable/close returns focus deterministically; no second pane store |
| Chat visibility, width and pop-out (amended 2026-10-09; re-seating retired) | `cmd.panel.switch` for visibility; `cmd.workspace_layout.resize_surface` with `{ surface: chat, width }` for the width; `cmd.panel.undock` / `cmd.panel.redock` with `chat` for Pop out and Dock back (desktop app) | shell panel reducer plus one shared Assistant node/store | no clone and no transcript/state fork; visibility is a receipt, the width a `workspace.layout_changed` commit, Pop out and Dock back `panel.undocked` / `panel.redocked` | the fixed chat column on the right, from the title bar to the status bar, or its own window | a failed width commit restores the earlier width; a failed pop-out keeps the chat in its column; node identity and thread state remain intact |

The production matrix does not register `cmd.workspace_layout.size_surface`, does not register
`cmd.provider.usage.open_management`, and does not add an event for preview frames. A command receipt
proves dispatch/admission only; a committed owner projection or declared event proves the settled effect.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/DRY_Rules.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md

### WM-045 - PMConcept7 Producer Commit Cancel Error And Shared Assistant Wiring

```yaml
plan_unit_id: WM-045
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The PMConcept7 production wiring matrix binds every relevant producer to an existing command or view_only
  disposition, its sole handler/reducer, owner projection/store, settled persistence or declared effect, dispatch receipt,
  consumer, cancel path, and error path. Pointer/hover/popup previews never dispatch or persist; Usage pointer resize
  may locally advance its target footprint and visibly repack only obstructed peers, with Usage board gravity applied
  at settle and never previewed, while Dashboard resize peers remain frozen (amended 2026-10-10, DL-186: retired, every
  dashboard board previews and settles as the Usage board does, gravity included); one changed pointer release, keyboard
  reorder drop, or atomic keyboard-resize activation commits through cmd.widget.* or cmd.workspace_layout.*, and on Usage
  that one command carries the whole settled room, gravity included. Usage Tidy commits the whole repacked room as one
  settled layout transaction through exactly one existing cmd.widget.move carrying arrange { mode: tidy, detail } with
  one receipt, never one move per card, and a size-picker preset commits one cmd.widget.resize. The Usage Accounts room''s
  Use this account reuses the account-select row, and each provider''s Auto-switch toggle and switch level at scope provider
  and each account''s own switch level at scope account (D43, 2026-10-10) reuse the Settings transaction rows; Live /
  Paused is view_only. Usage refresh and stable-event drill-through reuse their existing rows while current PMConcept7
  aggregate provider/account/panel details remain local inspectors; Context-ring actions reuse their existing rows; and
  the same Assistant node/store is re-seated across Home and global docks without cloning. Amended 2026-10-09 (DL-180):
  the chat no longer re-seats inside the window; it is a fixed column whose only move is Pop out into its own window
  and Dock back, and the same node/store serves both without cloning. Home commits are every panel and tab commit of
  WM-090 on pm.home_workspace_layout.v2. The concept-only size_surface token is normalized to resize_surface, rejected
  provider management stays unwired, and no pointer-preview event family is added. Amended DL-260, Jared 2026-10-31:
  only real product behavior remains an implementation requirement.'
gui_related: true
gui_classification_reason: The wiring contract connects the recovered visible controls, their disabled/error states, and the shared Assistant seating behavior.
split_recommended: false
depends_on: [WM-044, CS-068, UCC-147, WS-019, SP-249, SP-250]
unblocks: [UIW-012, DR-039, ACD-448]
acceptance_criteria:
- Prose and production JSON agree on producer, command/disposition, handler, selector/store, persistence/effect, receipt,
  consumer, cancel, and error behavior for every covered family; event-primary callers use usage_event/usage_event_ref,
  while a PMConcept7 Ledger attempt row dispatches cmd.nav.open_usage_subject as a usage_attempt/attempt_id object route
  without OpenSubject and retains usage_event_ref plus provider/account/runtime refs as correlation. Current aggregate
  cards remain local with no command, receipt, or event. The production matrix retains all 726 keys and this recovery
  enriches exactly 40 existing rows, comprising the 13 named catalog rows for Chat Context, Usage, panel switching, and
  widget commands plus the 27 existing home.* rows; cmd.artifacts.show_in_usage and cmd.artifacts.show_in_ledger retain
  their pre-recovery bytes and are not counted in that enrichment set.
- 'Amended 2026-10-09 (DL-180): the counts in the criterion above are the 2026-08-27 recovery''s. After DL-180 the Home
  rows are WM-090''s tables: 51 fixed-zone home.* rows retired, five rebuilt on the v2 model, and the chat''s rows are
  show and hide, width, Pop out and Dock back with no re-seat row.'
- Preview frames, popup/hover disclosure, and cancellation produce zero commands, receipts, persisted events, and storage
  writes.
- Changed widget pointer releases, keyboard reorder drops, atomic keyboard-resize activations, and changed Home releases
  produce exactly one existing semantic command and settle only after owner acceptance.
- A changed Usage move, resize, preset, hide, or show produces one command whose settled write includes every peer the
  resolver or Usage board gravity moved; a Tidy that moves cards produces exactly one cmd.widget.move, one receipt, and
  one write of widget_layout:v1:usage; no gravity or Tidy path produces a per-card command or a second commit.
- The Context ring and shared Assistant rows preserve one node/store and use existing compact/details/panel authorities.
- No production row exists for cmd.workspace_layout.size_surface or cmd.provider.usage.open_management.
- No WorkNodes, NodeSeeds, executable queues, implementation files, final node manifests, or production build tasks are
  created.
- Usage account selection, provider/account Auto-switch controls and Tidy reuse catalog.account_select_profile, catalog.settings_transaction_preview/apply
  and catalog.widget_move at their exact existing scopes; Live/Pause dispatches nothing.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
risk_class: pm7_production_wiring_or_cancel_path_drift
reasoning_tier: high
context_scope: pm7_commands_wiring_dry_assistant
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: pm7_production_wiring_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Concepts/pm7-tools/base/PM7-base.html (historical PM7 base; source-lineage-only)
  - Concepts/pm7-tools/widget_live_resize_preview_source.py (retired Usage live resize-preview source; source-lineage-only)
  - Concepts/PMConcept7.html (look-and-behaviour reference)
  - Plans/.audits/audit-20260829-001-pmconcept7-widget-followup/audit_report.json (current repo-local successor audit status; verdict remains report-owned)
  - "Concepts/usage-redesign/src/js/40-board.js (Usage redesign board: gravity and Tidy commits; source-lineage-only)"
  - Plans/Decision_Log.md#DL-176
preserved_exact_tokens:
  - view_only
  - widget_layout:v1:usage
  - widget_layout:v1:dashboard
  - pm.home_workspace_layout.v1
  - pm.home_workspace_layout.v2
  - workspace.layout_changed
  - pm:command-dispatch
negative_constraints:
  - Do not treat a receipt as terminal domain success.
  - Do not wire Usage board gravity or Tidy as per-card commands, a second commit, or a new command.
  - Do not emit a command, event, or persistence write from pointer-preview or cancel state.
  - Do not clone the Assistant or create a second pane/store while re-seating it.
  - Do not move, dock or float the chat inside the window; Pop out is its only move (DL-180).
  - Do not create production rows for compatibility-only or rejected command tokens.
  - Do not route aggregate Usage cards, dispatch cmd.nav.open_usage_subject without the branch's stable selector, attach OpenSubject to either cmd.nav.open_usage_subject selector branch, or use correlation identity as the PMConcept7 Ledger object_id.
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-180): the chat's in-window re-seat across Home and global docks retires (Pop out and Dock back remain), and Home commits move to the v2 record. DL-180 is cited here and not in depends_on: DL-180 builds on DL-147, whose chain already reaches this unit, so the dependency would close a loop; WM-090 depends on this unit instead. Pop out's command is Plans/UI_Command_Catalog.md#UCC-203."
  - "Amended 2026-10-10 (DL-186): the frozen Dashboard resize peers retire; every dashboard board runs the Usage board engine, so its resize, reorder, gravity and Tidy wire exactly as the Usage page's, its widget commands name the board in room, and each board is kept per project (WS-030). DL-186 is cited here and not in depends_on for the same loop reason as DL-180."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

## Packet-owner command and Touch Closure wiring addendum - 2026-08-31

The Settings/Onboarding/Doctor/Server/WAN/Backup/Browser/Capture/SCM/Forge/plugin/performance wave uses `Plans/touch_closure.json` as its bidirectional coverage register and `Plans/Wiring_Matrix.production.json` as the production-intent row set. Each canonical command has one catalog entry and one sole handler target, while every GUI-required command has every intended visible consumer enumerated in reverse. Typed local UI actions use the same availability, disabled-reason, accessibility, return-route, and evidence discipline but do not receive fictitious domain handlers or EventRecords.

Current Product Onboarding consumes PWIZ-021's exact fourteen typed local actions and v2 main/connect-existing/deferred stage definitions. It adds no semantic command or production-wiring row. Draft choices and Settings copy previews remain uncommitted; the narrow owner-issued read-only/selected-source-auth exception is checked against actual owner inputs. PJCT-007 owns the one exact Review-bound Project commit chain. Paid-provider setup then Free Models consume that real Project, and explicit paid Skip still offers Free Models. WM-041 carries the reverse-wiring obligations; the roster and phase contract are not duplicated here.

The actions consume `pm.product_onboarding.action_request.v2` -> `pm.product_onboarding.action_result.v2` from the owner schema, including closed phase-gated `local_context`, applied/disabled/rejected results, zero dispatch/write on disabled or rejected outcomes, and no local production receipt. SSYS-036 owns draft copy preview/rebind; MACS-005 owns first-time selected-source sign-in; PJCT-007 owns actual Project commit binding; MS-122 owns post-commit Free Models. Exact durable bounded draft, phase, Project binding and focus continuation follow PWIZ-021/SP-252. Close never completes, Back never undoes/repeats commit, Defer retains the exact continuation, and Details stays ephemeral and owner-command-free. A selected owner route consumes the existing sole owner handler and gains reverse consumers without a wrapper command. The predecessor `cmd.onboarding.first_run.open`, `cmd.onboarding.provider_setup.open`, `cmd.onboarding.provider_setup.use_provider`, `cmd.onboarding.skip_to_planning_wizard`, `cmd.onboarding.free_models.review`, `cmd.onboarding.free_models.defer`, `cmd.onboarding.review_setup`, `cmd.onboarding.open_planning_wizard`, `cmd.onboarding.free_models.refresh`, `cmd.onboarding.free_models.retry`, and `cmd.onboarding.free_models.setup` spellings are source-lineage-only: none is a production row or compatibility alias. The separate packet candidates `cmd.onboarding.back`, `cmd.onboarding.cancel`, `cmd.onboarding.continue`, `cmd.onboarding.defer`, `cmd.onboarding.finish`, `cmd.onboarding.open_details`, `cmd.onboarding.resume`, and `cmd.onboarding.skip` are source-lineage candidate tokens only and are rejected as commands, aliases, and handlers because typed local `ui.onboarding.*` actions own their semantics.

Current Guided Tour consumes the v3 owner schema's eleven typed local actions, including `ui.guided_tour.show_me`, in exact `chat_teacher` -> `workspace` -> `planning_wizard` order. Teacher selection and local send reuse `cmd.persona.select` and `cmd.chat.send`. Same-answer ELI5 reuses only `cmd.chat.eli5.explain_reply` (one extra, simpler reply; the example answer is never rewritten, DL-126), and `cmd.chat.eli5.set` is used only as the quick dot, which changes later replies; panel, workspace layout, and widget practice retain their existing owners and command identities (amended 2026-10-09, DL-180: the panel docking practice is retired with the movable chat; WM-041 lists the four workspace actions). Try it and Show Me share mounted handlers and observed predicates. Planning receives at least half of meaningful actions and dwell and includes genuine answer editing. Skip restores captured state; Finish restores by default or keeps layout only on explicit selection through `ui.guided_tour.finish`, removes practice content, and lands on the real Planning Wizard with a committed Project, otherwise the No project chat, with no auto-start. Safe close/reload requires owner-revalidated checkpoint and original restoration references, not an ephemeral-only session or an invented baseline. `ui.guided_tour.restore_layout`, `ui.guided_tour.keep_layout`, and `ui.guided_tour.toggle_reduced_motion` remain retired action IDs; explicit Keep is a finish disposition and Reduced Motion remains Settings-owned. Touch Closure adds reverse consumers without duplicate catalog/production rows, and records missing machine/native/durable evidence as partial rather than runtime closure.

The retired Settings spellings `cmd.settings.open_notifications`, `cmd.settings.category.reset`, and `cmd.settings.suggestion.dismiss` are likewise source-lineage-only and are neither production rows nor compatibility aliases. Exact Settings navigation uses `cmd.settings.open`; reset and dismissal compose `cmd.settings.transaction.preview` plus `cmd.settings.transaction.apply`.

Rows whose Rust/native dispatcher, owner handler, persistence adapter, or runtime receipt does not exist remain `planned`/`partial` with explicit evidence requirements. PMConcept7 action logs, fixture adapters, schemas, and browser verifiers are concept/static evidence only. Event candidates stay `receipt_only_no_eventrecord_pending_event_authority` unless their individual family is admitted into `Plans/event_family_registry.json` with a closed payload contract.

ContractRef: ContractName:Plans/touch_closure.json, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/event_family_registry.json

### WM-046 - Bidirectional Touch Closure and production-intent wiring

```yaml
plan_unit_id: WM-046
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Every touched canonical command has exactly one catalog identity, one request/result/error/availability/permission
  contract, one sole owner-handler route, one production-intent wiring row, and reverse coverage to every intended
  GUI consumer. Every touched local UI action has a typed action contract, accessibility and disabled behavior,
  exact return, and reverse consumer coverage without a false domain handler. The hash-bound SSYS-023 packet
  disposition registry is transitive input: canonical replacements require rows, typed local actions require
  rows, and retired or rejected packet spellings remain non-actionable. Missing native dispatch, handler, persistence,
  event admission, or runtime receipt remains explicitly planned or partial; schemas, fixtures, PMConcept7
  simulations, and browser evidence cannot satisfy those dimensions.


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Connects every touched visible control and command to handlers, consumers, responses,
  and evidence.
split_recommended: false
depends_on:
- WM-045
- DR-040
- UIW-013
- SSYS-023
unblocks: []
acceptance_criteria:
- Commands, handlers, and GUI consumers are each complete in both directions with no duplicate primary ID or
  owner.
- Typed local actions carry availability, disabled reason, accessibility, and exact-return evidence without
  fictitious runtime command rows.
- Product Onboarding exposes exactly the fourteen `ui.onboarding.*` typed local actions and routes owner work
  through existing owner commands/handlers; no `cmd.onboarding.*` production row, compatibility alias, generic
  handler, or EventRecord is admitted.
- 'Product Onboarding consumes the PWIZ-021 v2 stage/phase definitions and fourteen local actions: bounded
  draft and explicit Settings preview, narrowly admitted precommit read/source authentication, PJCT-007 exact
  Review commit, actual Project-bound paid-provider then Free Models setup, or N15 explicit Later application
  setup on the named Computer, and non-replaying phase-safe continuation. Existing owner rows enumerate these
  reverse consumers without changing command/handler rosters.'
- Every Product Onboarding request carries the closed normalized secret-free local_context; more_ways and skip
  variants are exact and non-ambiguous, and arbitrary/raw/secret-bearing context is rejected.
- Guided Tour consumes the v3 owner schema's eleven typed local actions in Chat/Teacher, workspace, Planning
  Wizard order; the shared Show Me path, Persona/Chat commands, panel/workspace/widget practice, safe checkpoint,
  default restoration or explicit Keep, and final real-Wizard handoff only with a real Project, otherwise the
  admitted No project chat landing have exact reverse consumers without duplicate domain owners or production
  rows. Missing machine/native/durable proof remains partial.
- The packet candidates `cmd.onboarding.back`, `cmd.onboarding.cancel`, `cmd.onboarding.continue`, `cmd.onboarding.defer`,
  `cmd.onboarding.finish`, `cmd.onboarding.open_details`, `cmd.onboarding.resume`, and `cmd.onboarding.skip`
  are source-lineage only and rejected as commands, aliases, and handlers.
- '`cmd.settings.open_notifications`, `cmd.settings.category.reset`, and `cmd.settings.suggestion.dismiss`
  remain source-lineage-only and appear as neither production rows nor compatibility aliases.'
- The exact seven local actions `settings.search.focus`, `settings.search.result.activate`, `settings.category.select`,
  `settings.subcategory.select`, `settings.setting.focus`, `settings.scope.details.open`, and `settings.provider.installation.select`
  have Touch Closure rows and no domain handlers.
- The named projections `settings.manager.teacher-help`, `settings.manager.project-search-index`, and `settings.manager.dry-method`
  have presentation rows, while their four owner commands retain their existing sole owner routes and reverse
  consumers.
- The 80-token Settings registry retains the exact 41/7/1/31 disposition partition, and no replacement spelling,
  retired bakeoff token, or rejected token becomes a command or alias.
- Orphan controls, commands without handlers, handlers without commands, missing reverse consumers, duplicate
  IDs, stale PlanRefs, and incomplete Touch Closure rows fail gates.
- Event effects remain receipt-only unless individually admitted by Event Authority.
- Concept, static, browser, native-runtime, visual, motion, accessibility, performance, and readiness evidence
  classes remain separate.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-touch-closure-verify.py
- python3 scripts/pm-plan-index.py validate
risk_class: one_way_or_false_production_wiring
reasoning_tier: high
context_scope: packet_owner_touch_closure_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
- Plans/touch_closure.json
node_compile_hint:
  mode: touch_closure_wiring
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- approved Parallel Canon, Settings, and PMConcept7 Integration Plan
- scratchpad/approval-gated-touch-closure-packet-custody-20260831-001/central-contract-map/central-contract-map.json
- scratchpad/pm-integration-20260831/audits/settings-owner-closure/settings-owner-central-delta-proposal.json
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- planned
- partial
- receipt_only_no_eventrecord_pending_event_authority
- ui.onboarding.*
- cmd.settings.open
- cmd.settings.transaction.preview
- cmd.settings.transaction.apply
negative_constraints:
- Do not claim production wiring from PMConcept7 or browser evidence.
- Do not assign two handlers or owners to one primary command.
- Do not admit an EventRecord family through a wiring row.
- Do not omit reverse GUI coverage for a GUI-required command.
- Do not normalize a predecessor `cmd.onboarding.*` or retired Settings spelling into a production row or compatibility
  alias.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/UI_Command_Catalog.md
- Plans/Commands_System.md
```

## Guided Tour typed local route wiring disposition - 2026-09-01

`ui.guided_tour.focus_route` is covered by Touch Closure profile
`TCP-GUIDED-NAV`, not by the production command matrix. Its one concept
consumer is the Guided Tour `Open Usage` control; its one specified local
controller consumes `route_target.page_id`, checks the mounted application router,
changes visible route/focus only, and returns the closed
`pm.guided_tour.focus_route_result.v1` no-domain/no-persistence local result.
The native Slint presentation controller remains absent and must not be
inferred from the authored HTML or browser verifier.

`catalog.nav_focus_route` is removed because it falsely implied an adopted
command and `handlers::nav::focus_route`. The retained historical token
`cmd.nav.focus_route` is exclusions-only. This disposition does not affect the
separately adopted `cmd.nav.open_subject` and
`cmd.nav.open_usage_subject` wrapper rows.

ContractRef: ContractName:Plans/Commands_System.md#CS-072, ContractName:Plans/UI_Command_Catalog.md#UCC-150, ContractName:Plans/touch_closure.json#TCP-GUIDED-NAV

### WM-049 - Guided Tour focus route uses Touch Closure, not false production wiring

```yaml
plan_unit_id: WM-049
unit_type: wiring_disposition
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  TCP-GUIDED-NAV binds ui.guided_tour.focus_route to its typed route target,
  mounted-application local controller, exact result, accessible disabled state,
  return route, tests, and sole Guided Tour consumer. cmd.nav.focus_route and
  catalog.nav_focus_route have no production standing and no handler claim.
gui_related: true
gui_classification_reason: Governs exact GUI-to-local-controller and reverse-consumer coverage for the Guided Tour route step.
depends_on: [WM-046, CS-072, UCC-150, PWIZ-023]
unblocks: []
acceptance_criteria:
  - TCP-GUIDED-NAV has one typed UI action, one local controller, one GUI trigger, one exact return, and tests.
  - No production matrix row, dispatcher, handler, domain event, or persistence effect is attributed to cmd.nav.focus_route.
  - Missing-router state remains keyboard-focusable, hover-bound, described, and non-dispatching.
  - Concept, browser, native Slint, and production-runtime evidence remain separate.
validation_surfaces: [Plans/touch_closure.json, Plans/Wiring_Matrix.production.json, Plans/Wiring_Matrix.production.exclusions.json, python3 scripts/pm-touch-closure-verify.py, python3 scripts/pm-plans-verify.py validate-wiring-matrix]
risk_class: false_production_wiring_or_missing_reverse_local_action_coverage
reasoning_tier: high
context_scope: guided_tour_application_focus_route
implementation_surfaces: [Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.production.json, Plans/Wiring_Matrix.production.exclusions.json, Plans/touch_closure.json]
node_compile_hint: {mode: guided_tour_local_action_wiring_disposition, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - approved Parallel Canon, Settings, and PMConcept7 Integration Plan
  - Plans/Planning_Wizard.md#PWIZ-023
preserved_exact_tokens: [TCP-GUIDED-NAV, ui.guided_tour.focus_route, route_target.page_id, pm.guided_tour.focus_route_result.v1, cmd.nav.focus_route, catalog.nav_focus_route]
negative_constraints:
  - Do not restore catalog.nav_focus_route or invent handlers::nav::focus_route.
  - Do not treat the PMConcept7 controller as a native Slint or production handler.
  - Do not remove the adopted open-subject wrapper rows.
owner_hints: [Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md, Plans/Commands_System.md, Plans/Planning_Wizard.md]
```

## Agent plugin production-intent and consumer wiring addendum - 2026-09-01

The production-intent matrix carries one row for each CS-071/UCC-149 identity. Each row names the one future
Plugins target and every Plugins/Settings/Doctor/palette consumer, but remains default-disabled with
`handler_unavailable` until a native dispatcher, handler, package operation, persistence path, and fresh
runtime receipt exist. These are planned routing contracts, not fake Rust handlers or production proof.

| Wiring row | Command | Specified target | Primary reverse consumers |
|---|---|---|---|
| `catalog.agent_plugin_scan` | `cmd.agent_plugin.scan` | `handlers::plugins::scan` | Plugins inventory; Settings manager; Doctor recheck; palette |
| `catalog.agent_plugin_install` | `cmd.agent_plugin.install` | `handlers::plugins::install` | Plugins catalog/local import; Settings manager; palette |
| `catalog.agent_plugin_update` | `cmd.agent_plugin.update` | `handlers::plugins::update` | Plugins update review; Settings manager; Doctor remediation |
| `catalog.agent_plugin_enable` | `cmd.agent_plugin.enable` | `handlers::plugins::enable` | Plugins row/details; Settings manager |
| `catalog.agent_plugin_disable` | `cmd.agent_plugin.disable` | `handlers::plugins::disable` | Plugins row/details; Settings manager; Doctor remediation |
| `catalog.agent_plugin_reload` | `cmd.agent_plugin.reload` | `handlers::plugins::reload` | Plugins details/review; Settings manager |
| `catalog.agent_plugin_remove` | `cmd.agent_plugin.remove` | `handlers::plugins::remove` | Plugins details; Settings manager |
| `catalog.agent_plugin_validate` | `cmd.agent_plugin.validate` | `handlers::plugins::validate` | Plugins details; Settings manager; Doctor checks |
| `catalog.agent_plugin_review_changes` | `cmd.agent_plugin.review_changes` | `handlers::plugins::review_changes` | Plugins review; Settings manager; Doctor permission/update review |
| `catalog.agent_plugin_rollback` | `cmd.agent_plugin.rollback` | `handlers::plugins::rollback` | Plugins recovery; Settings manager; Doctor rollback health |
| `catalog.agent_plugin_open_details` | `cmd.agent_plugin.open_details` | `handlers::plugins::open_details` | Plugins/Settings/Doctor bounded Details |
| `catalog.agent_plugin_open_logs` | `cmd.agent_plugin.open_logs` | `handlers::plugins::open_logs` | Plugins/Settings/Doctor bounded Logs |

Every request/result binds the exact package/plugin, Host/Environment, package/permission/topology generations,
manifest lane and separate hashes, admitted package/supply-chain/conformance/permission/update-diff/rollback refs,
idempotency, confirmation where required, bounded projection, and exact caller return. Mutating and long work retains
`ObservableWork`; read-only Details and Logs do not claim mutation. Effects are typed results and immutable receipts
under `receipt_only_no_eventrecord_pending_event_authority`. Caller close never silently cancels owner work; only the
exact owner cancellation semantics may do so. Error or stale state changes no package generation/status.

Settings and Doctor consume the same Plugins owner facts. Settings does not parse packages, run adapters, migrate
manifests, validate signatures, scan containment, or mutate lifecycle state. Doctor reads cached/fresh projections,
routes recheck/remediation, and never privately performs a Plugins action. All browser-concept controls stay disabled
and return the exact reason; their action logs prove neither dispatch nor owner work.

ContractRef: ContractName:Plans/Commands_System.md#CS-071, ContractName:Plans/UI_Command_Catalog.md#UCC-149, ContractName:Plans/Plugins_System.md#PLUG-070, ContractName:Plans/touch_closure.json

### WM-048 - Agent plugin production-intent and reverse-route closure

```yaml
plan_unit_id: WM-048
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Twelve planned production-intent rows bind every exact agent-plugin identity to its Plugins-owned
  request/result contracts, one specified future target, truthful handler_unavailable projection, receipt-only
  effect, exact return, accessibility, tests, and all Plugins/Settings/Doctor/palette reverse consumers. The rows
  do not prove a native handler or runtime effect, and Settings, Doctor, and PMConcept7 never simulate owner success.
gui_related: true
gui_classification_reason: Connects every visible plugin lifecycle, review, recovery, details, and logs control to one owner route and return path.
depends_on: [WM-047, CS-071, UCC-149, PLUG-070]
unblocks: []
acceptance_criteria:
  - Exactly twelve unique production-intent rows cover the twelve CS-071 identities, each with one Plugins target, typed request/result, availability selector, disabled reason, receipt effect, accessibility, tests, and reverse consumers.
  - Every row is disabled with handler_unavailable until executable dispatcher/handler and fresh runtime proof exist; a target string, schema, fixture, concept log, or browser pass is not handler evidence.
  - Mutating work preserves confirmation, currentness, conformance, provenance, containment, permission, update-diff, rollback, ObservableWork, cancellation, recovery, and exact-return requirements.
  - Settings and Doctor consume Plugins owner facts and commands without private parsing, validation, adapter, migration, repair, or lifecycle mutation.
  - All effects remain receipt-only and no plugin.* or agent_plugin.* EventRecord, alias, second handler, or success simulation is admitted.
validation_surfaces: [Plans/Wiring_Matrix.production.json, Plans/touch_closure.json, Plans/plugin_contract_fixtures.json, python3 scripts/pm-plans-verify.py validate-wiring-matrix, python3 scripts/pm-touch-closure-verify.py]
risk_class: plugin_wiring_or_false_runtime_closure
reasoning_tier: high
context_scope: agent_plugin_production_intent
implementation_surfaces: [Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.production.json, Plans/touch_closure.json]
node_compile_hint: {mode: agent_plugin_production_intent, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Commands_System.md#CS-071
  - Plans/UI_Command_Catalog.md#UCC-149
  - scratchpad/pm-integration-20260831/authority-repairs/plugin-contract-closure/central-settings-doctor-delta-proposal.md
preserved_exact_tokens: [catalog.agent_plugin_scan, catalog.agent_plugin_install, catalog.agent_plugin_update, catalog.agent_plugin_enable, catalog.agent_plugin_disable, catalog.agent_plugin_reload, catalog.agent_plugin_remove, catalog.agent_plugin_validate, catalog.agent_plugin_review_changes, catalog.agent_plugin_rollback, catalog.agent_plugin_open_details, catalog.agent_plugin_open_logs, handler_unavailable, receipt_only_no_eventrecord_pending_event_authority]
negative_constraints:
  - Do not treat planned wiring, a handler-location string, PMConcept7 behavior, or browser evidence as native/runtime proof.
  - Do not let Settings or Doctor become a plugin lifecycle, adapter, migration, validation, or repair owner.
  - Do not enable a control, simulate a successful owner result, expose unbounded/private data, or invent an EventRecord family.
owner_hints: [Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md, Plans/Commands_System.md, Plans/Plugins_System.md]
```

## Cross-owner setup, restore, Server, pairing, and protected-auth wiring addendum - 2026-09-01

The production-intent matrix adds one row for each of the ten commands registered by CS-070/UCC-148 and
strengthens the existing Project and Authentication rows. These rows specify the required future native
route; they do not assert that a dispatcher, handler, persistence path, or native runtime currently exists.
Every new row is default-disabled with `handler_unavailable` until those executable surfaces and fresh
runtime evidence exist.

DL-273, Jared 2026-11-01: shared Git/Jujutsu clone routes use the current Settings Source Control manager and admitted Forge connections. Existing command ids, sole handlers, typed results and exact caller returns remain; no retired service manager is a reverse consumer.

| Wiring row | Command | Specified target | Reverse GUI consumers | Effect/return |
|---|---|---|---|---|
| `catalog.source_control_repository_clone` | `cmd.source_control.repository.clone` | `handlers::source_control::repository_clone` | Onboarding first project; Settings Source Control | Owner receipt plus exact caller return; no Project row until registration succeeds. |
| `catalog.jujutsu_git_clone` | `cmd.jujutsu.git.clone` | `handlers::jujutsu::git_clone` | Onboarding first project; Settings Source Control | JJ operation receipt plus exact caller return. |
| `catalog.restore_preview` | `cmd.restore.preview` | `handlers::backup_restore::preview_restore` | Onboarding restore; Settings Backup/Restore; Doctor recovery | Read-only validation/preview receipt; no activation. |
| `catalog.server_connect` | `cmd.server.connect` | `handlers::server::connect` | Onboarding discovery; Settings Server; Doctor | Exact connect/reconnect/resume result and focus return. |
| `catalog.server_bootstrap_start` | `cmd.server.bootstrap.start` | `handlers::server::bootstrap_start` | Onboarding post-claim; Settings Server | Observable bootstrap receipt; unavailable without native handler. |
| `catalog.client_pair_start` | `cmd.client.pair.start` | `handlers::client_pairing::start` | Onboarding pairing; Settings paired clients | Pairing-run receipt; no trust grant. |
| `catalog.client_pair_approve` | `cmd.client.pair.approve` | `handlers::client_pairing::approve` | Settings pairing request; Onboarding return | Current-generation approval result. |
| `catalog.client_pair_reject` | `cmd.client.pair.reject` | `handlers::client_pairing::reject` | Settings pairing request; Onboarding return | Terminal refusal result. |
| `catalog.client_pair_cancel` | `cmd.client.pair.cancel` | `handlers::client_pairing::cancel` | Settings pairing progress; Onboarding return | Requester abort and cleanup result. |
| `catalog.client_revoke` | `cmd.client.revoke` | `handlers::client_trust::revoke` | Settings paired-client detail; Doctor remediation | Durable revocation receipt and exact return. |

The `catalog.project_new_local`, `catalog.project_add_existing`, and `catalog.project_open` rows use the
Project owner request/result schemas and preserve exact identity, currentness, receipt, and caller return
context. The `catalog.authentication_start|cancel|resume` rows retain their sole shared-runtime handlers
and additionally prove the owner-selected Client/session fence, same operation/revision, exact return
target, redacted timeout/cancel/success, and rejection of wrong-Client or stale-operation returns. The
September 9 approved RAS-015/SIR-032 handoff lets a current authorized Client resume the Server-owned
hosted-Tailscale operation only with a fresh authorized handoff generation and protected session; origin
Client fields remain lineage. All other protected providers retain initiating-active-Client-only behavior.

PMConcept7 is a concept consumer only. The bounded Product Onboarding modal maps standalone/container
post-claim work to `cmd.server.bootstrap.start`, pairing-method initiation to `cmd.client.pair.start`, known
Server connection to `cmd.server.connect`, ordinary Git and JJ clone to their distinct owners, and
protected-auth cancellation to `cmd.authentication.cancel`. The Settings/Doctor Server manager exposes
the five pairing/trust operations as separate controls. No browser interaction or action log satisfies the
native-handler evidence requirement.

ContractRef: ContractName:Plans/Commands_System.md#CS-070, ContractName:Plans/UI_Command_Catalog.md#UCC-148, ContractName:Plans/touch_closure.json

### WM-047 - Cross-owner production-intent and reverse-route closure

```yaml
plan_unit_id: WM-047
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Ten owner-backed production-intent rows and six strengthened existing rows bind exact commands,
  request/results, specified targets, availability/disabled projections, receipt-only effects,
  accessibility, and every intended PMConcept7/Settings/Onboarding/Doctor reverse consumer. All missing
  native handlers remain truthfully unavailable; static wiring is not production execution evidence.
gui_related: true
gui_classification_reason: Governs visible setup, project, restore, Server, pairing, trust, and authentication control routing and exact focus return.
depends_on: [WM-046, CS-070, UCC-148]
unblocks: []
acceptance_criteria:
  - Exactly ten new production-intent rows exist with unique commands and keys, exact owner schemas, one specified target, selectors, disabled reasons, accessibility, tests, and reverse consumers.
  - The three Project and three Authentication rows are strengthened in place rather than duplicated.
  - Pairing start/approve/reject/cancel and Client trust revocation remain separate operations; reconnect/resume remain modes of cmd.server.connect.
  - Protected-auth return uses the exact operation/revision and owner-selected Client fence: RAS-015 hosted Tailscale requires a current authorized Client/session and newly authorized handoff under SIR-032; other protected providers require the initiating active Client. No protected content inheritance, exposure, capture, recording, persistence, or unauthorized fallback navigation is allowed.
  - Product Onboarding modal close restores focus but does not cancel owner work; explicit cancellation uses the exact owner command.
  - Every row remains partial/default-disabled until its native handler and fresh runtime evidence exist, and no EventRecord is invented.
validation_surfaces: [Plans/Wiring_Matrix.production.json, Plans/Wiring_Matrix.schema.json, Plans/touch_closure.json, python3 scripts/pm-plans-verify.py validate-wiring-matrix, python3 scripts/pm-touch-closure-verify.py]
risk_class: missing_reverse_wiring_or_false_production_claim
reasoning_tier: high
context_scope: cross_owner_setup_wiring
implementation_surfaces: [Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.production.json, Plans/UI_Command_Catalog.md, Plans/touch_closure.json]
node_compile_hint: {mode: cross_owner_production_intent_wiring, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - scratchpad/pm-integration-20260831/authority-repairs/central-owner-merge/merged-central-owner-delta-manifest.json
  - approved Parallel Canon, Settings, and PMConcept7 Integration Plan
preserved_exact_tokens: [catalog.source_control_repository_clone, catalog.jujutsu_git_clone, catalog.restore_preview, catalog.server_connect, catalog.server_bootstrap_start, catalog.client_pair_start, catalog.client_pair_approve, catalog.client_pair_reject, catalog.client_pair_cancel, catalog.client_revoke, handler_unavailable]
negative_constraints:
  - Do not claim native implementation from a production-intent row or handler string.
  - Do not add rejected aliases, false owner-local authentication commands, or an EventRecord family.
  - Do not omit exact return, accessibility, disabled reason, or reverse consumers.
owner_hints: [Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md, Plans/Commands_System.md]
```
## Server/Egolite Production-Intent Wiring Addendum - 2026-09-01


The current machine partition is 171 packet rows: 87 new canonical commands, 43 pre-policy aliases, 38 typed local UI actions, and three rejected spellings. Six retained Egolite commands also lacked central rows. Eleven existing alias targets require the same central repair, with `cmd.source_control.workspace.create` the sole overlap with the retained six. Therefore 104 obligation references collapse to **103 unique primary command/catalog/production-intent rows**; the packet primary denominator is 93 (`87 + 6`). USER-PROJECT-UNARCHIVE-REGISTRY-20260911 reclassifies only source row 128 from local-only presentation to the Project-owner registry mutation. The earlier 86/39, 102-central and 92-packet counts remain historical source-report lineage, not current denominators; every source row identity is preserved.

Every primary row below is static central intent. A named `handler_location` is the sole future dispatch target, not evidence that Rust code, registration, provider execution, persistence, native Slint wiring, security behavior, or runtime success exists. Initial availability remains `handler_unavailable`; the exact disabled reason is projected accessibly. All rows use receipt/projection-only effects and `expected_event_types=[]` until Event Authority separately admits an exact family. `ObservableWork` applies only where the owner contract declares asynchronous work. Exact owner permissions, generations, currentness, idempotency, cancellation, reconciliation, and exact-return rules remain intact.


`Plans/Wiring_Matrix.production.json` carries the 103 unique primary rows keyed `catalog.<command_snake>`. Every row names the exact primary command, sole planned target, exact request/result schema pointers, all intended GUI consumers, `state.commands.<command_snake>.availability`, `state.commands.<command_snake>.disabled_reason`, an empty EventRecord list, receipt/projection-only effect, accessibility semantics, and four required future evidence classes: dispatcher fixture, state projection, receipt-or-event assertion, and accessibility regression. `Plans/Wiring_Matrix.production.exclusions.json` covers exactly the 43 aliases, 38 command-shaped typed-local predecessors, and three rejections from this adjudication; it never excludes one of the 103 primaries.

The row-128 successor `catalog.project_unarchive` consumes PJCT-002's existing Project action request/result and the sole `handlers::project::unarchive` target. `ui.project.restore_archived` is only a pre-gate entry adapter with no peer production row or local writer. Its receipt effect represents persisted registry metadata/readback, not no-persist navigation; no new EventRecord or native implementation is claimed.

Aliases are represented in `Plans/touch_closure.json#/alias_bindings`, not as production rows. Their exact target supplies availability, permission, handler, result, and effect. Typed local targets appear only as `ui_action` Touch rows and owner-local GUI wiring. Rejected spellings have neither a Touch action row nor a production route.

### WM-050 - Server And Egolite Production-Intent Closure

```yaml
plan_unit_id: WM-050
unit_type: wiring_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Production intent binds 103 unique server/Egolite primary commands to exact owner contracts,
  one sole planned target, complete GUI consumers, truthful handler-unavailable state, receipt/projection-only
  effects, and future evidence requirements while aliases, local predecessors, and rejections receive no peer
  production rows; the September 11 unarchive correction consumes Project-owned registry persistence rather
  than a local-only action.


  Current projects-refresh contract: One reviewed Project setup binding serves onboarding/New Project/conversion-to-new;
  no generic create or clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing,
  and native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name
  only; refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong
  Storage purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical
  move remain distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account
  choices. Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork
  recovery and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive
  pause and last-good protection. The exact consumer contract is UCC-215/WM-101 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
depends_on:
- CS-073
- UCC-151
unblocks:
- UIW-016
acceptance_criteria:
- The production matrix validates and contains all 103 unique rows with exact command, handler, schema, state,
  disabled-reason, effect, accessibility, and evidence fields.
- The exclusion list contains the complete 84 source-token partition and excludes none of the 103 primaries;
  cmd.project.unarchive is admitted atomically with its one production-intent row under USER-PROJECT-UNARCHIVE-REGISTRY-20260911.
- Touch alias bindings have exact targets with no independent handler/wiring and every intended GUI consumer
  appears in reverse coverage.
- All rows remain static production intent and handler_unavailable until native dispatcher and runtime evidence
  exists.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-215; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.schema.json
- Plans/Wiring_Matrix.production.exclusions.json
- Plans/touch_closure.json
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: wiring_or_reverse_coverage_false_completion
reasoning_tier: high
context_scope: server_egolite_production_intent
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
- Plans/touch_closure.json
node_compile_hint:
  mode: production_intent_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:server-command-gap-adjudication:rows-1-171
- source_report:scratchpad/pm-integration-20260831/authority-repairs/server-gap-adjudication/production-wiring-manifest/production-wiring-exact-map.json#92-command-denominator
- source_ref:chat:2026-11-03-projects-pass2-approved
negative_constraints:
- No peer alias handler.
- No domain handler for local presentation.
- No unadmitted event.
- No native proof from static wiring.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- handler_unavailable
```

## Central Touch Production Wiring Closure Addendum - 2026-09-01

`Plans/Wiring_Matrix.production.json` now carries one production-intent row for every actionable Touch primary command. Every primary command row has at least one production entry and exactly one handler identity except `cmd.artifacts.open_panel`, which remains the single blocked non-admitted false inventory with no handler or production row; the primary-command and actionable denominators are the ones `scripts/pm-touch-closure-verify.py` reports and are not frozen here. The rows this September 1 closure added preserve owner schemas, `handler_unavailable`, `expected_event_types=[]`, owner receipt/projection semantics, exact state/disabled-reason selectors, accessibility, deterministic return, and future-evidence requirements.

Added profile counts: `TCP-AUTH-PROFILE`=7, `TCP-BACKUP`=40, `TCP-BROWSER`=14, `TCP-CAPTURE`=10, `TCP-FORGE`=43, `TCP-INSTALL`=1, `TCP-JJ`=30, `TCP-NAMED`=6, `TCP-REMOTE`=43, `TCP-SCM`=8, `TCP-SERVER`=25.

The machine registries contain primary command rows (all actionable except the one blocked false inventory), compatibility aliases, typed local UI actions, presentation rows, Touch rows, profiles, and production-intent entries whose exact denominators `scripts/pm-touch-closure-verify.py` resolves and reports; this addendum defers to that report rather than freezing a census. The nine Forge and sixteen Backup additions plus the Remote Access three-primary/four-alias replacement remain event-silent and handler-unavailable.

### WM-051 - Remaining Touch Production-Intent Wiring

```yaml
plan_unit_id: WM-051
unit_type: production_wiring
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Every actionable Touch primary command has production-intent wiring and one sole handler identity; the one blocked false-inventory token has neither. The actionable-primary denominator is the one scripts/pm-touch-closure-verify.py reports and is not carried here as a literal. Static rows prove no runtime implementation and admit no new EventRecord type.
gui_related: true
gui_classification_reason: Production rows bind GUI controls to availability, disabled reasons, dispatch targets, results, accessibility, and return routes.
depends_on: [WM-050, CS-074, UCC-152]
unblocks: []
acceptance_criteria:
- Production JSON validates against Plans/Wiring_Matrix.schema.json and its unique entry-key count equals the production-intent entry denominator scripts/pm-touch-closure-verify.py reports; no literal key count is carried here.
- Every non-blocked Touch primary command has production wiring and resolves to exactly one handler identity; aliases have no peer production rows.
- Every new row uses expected_event_types=[] and remains handler_unavailable until native source-hashed evidence exists.
validation_surfaces: [python3 scripts/pm-touch-closure-verify.py --json, python3 scripts/pm-plans-verify.py validate-wiring-matrix]
risk_class: production_intent_wiring_and_claim_boundary
reasoning_tier: high
context_scope: touch_production_closure
implementation_surfaces: [Plans/Wiring_Matrix.production.json, Plans/touch_closure.json]
node_compile_hint: {mode: touch_production_closure, create_worknodes: false, create_nodeseeds: false}
source_lineage: [Plans/Commands_System.md#CS-074, Plans/UI_Command_Catalog.md#UCC-152]
negative_constraints: [Do not claim native runtime implementation from static wiring., Do not register an event without Event Authority., Do not restore a literal actionable-primary or production-entry count; those denominators belong to scripts/pm-touch-closure-verify.py.]
compile_disposition: extend_existing_owner
```

## Terminal Research Planned Wiring — DL-035 (2026-09-09)

The six handlerless catalog candidates are represented explicitly in `Plans/Wiring_Matrix.production.exclusions.json`, following the existing Working Notebook candidate convention. These are exact temporary candidate exclusions, not active-command exemptions. Future admission must remove each exact exclusion atomically with its command/handler registration and production wiring.

The D2 terminal actions follow the candidate disposition in UCC-160 and UIW-019. This is planned owner-to-consumer wiring; it creates no production registry row or handler implementation. Future central registration must bind one semantic owner route per command across cards, menus, palette, Settings and keyboard entry points, with the same permissions, exact identity, availability and result. A control remains disabled with `command_not_registered` before registration and `handler_unavailable` when registration exists without a usable handler. Pure visual affordances do not gain a peer runtime action.

| Command | Planned semantic owner route | UI consumers | Required result and return behavior |
|---|---|---|---|
| `cmd.terminal.remote_compatibility_setup` | Terminal compatibility operation (`SMPFS-161`), consuming shared remote authorization/install primitives | Terminal host diagnostics/setup; owner-projected Settings; menu/palette where offered | Exact authenticated environment and selected mode, authorization/verification result, effective capability and no silent fallback; return to initiating host/pane. |
| `cmd.terminal.insert_command` | Terminal input owner (`SMPFS-163`) | Existing terminal command history/card actions; equivalent menu/palette/keyboard entry | Exact source command and target prompt, verified no-execution insertion or no-effect refusal; input guard and request replay checked before any child write; protected user/agent insertion returns an explicit blocked result without a child write. |
| `cmd.terminal.open_retained_output` | Terminal retained-output resolver (`SMPFS-163`) then canonical route/open and editor owner | Existing command card/history action and equivalent menu/palette | One coherent retained subject, source identity and completeness/redaction label; OpenSubject for the output artifact; exact originating context retained. |
| `cmd.terminal.environment_provenance` | Terminal launch-provenance projection (`SMPFS-164`) then canonical object route | Terminal diagnostics and owner-projected Settings | Redacted known/unknown source layers and pending-next-launch differences; deterministic return without live environment mutation. |
| `cmd.terminal.input_protection.enable` | Terminal input-protection owner (`SMPFS-165`) | Live pane controls, existing menu/palette/keyboard action surfaces | Exact-session enabled state or no-effect refusal; duplicate enable stays enabled, output continues, and user/agent input is blocked with an explicit blocked result for agents. |
| `cmd.terminal.input_protection.disable` | Same input-protection owner (`SMPFS-165`) | Same live pane controls and action surfaces | Exact-session disabled state or refusal; unlock does not replace the session. |
| Existing `cmd.terminal.restart_replace` | Existing terminal replacement owner | Environment pending-change display links to the existing restart surface | Explicit replacement creates a new session and leaves prior identity/outcome truthful; no new restart handler. |

Each future production entry must bind the admitted request/result contract, one actual registered handler, all intended reverse consumers, availability and disabled-reason selectors, accessibility/focus-return semantics, and native dispatcher/result/projection evidence. This table does not fabricate Rust paths, runtime registry entries, EventRecord types or an implementation receipt. Generic UI acknowledgement is not domain completion. Close, interrupt and terminate keep their existing owner routes; reconnect follows verified session identity rather than inheriting protection from a pane label or a historical record.

### WM-052 - Terminal Research Planned Wiring

```yaml
plan_unit_id: WM-052
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: Planned wiring binds the six accepted terminal action candidates to their single semantic owner
  and all visible consumers, while reusing the existing restart route. Actual production registration and handler
  evidence remain prerequisites, with truthful disabled states and exact result/return identity.
gui_related: true
gui_classification_reason: User-visible command routing, availability, failure and result projection.
depends_on:
- UCC-160
- SMPFS-161
- SMPFS-163
- SMPFS-164
- SMPFS-165
unblocks: []
acceptance_criteria:
- The six UCC-160 commands each resolve to exactly one planned semantic route; every offered card/menu/palette/Settings/keyboard
  entry shares that ID and owner.
- Retained-output editor opening resolves backing before the route/OpenSubject handoff and preserves source
  identity, partial/unavailable truth and deterministic return.
- Remote setup and insertion revalidate exact target, authorization, revision and idempotency before effects;
  no local/most-recent-pane fallback, unsafe multiline write or duplicate insertion.
- Protection enable/disable project the actual exact-session state, preserve output draining and reconnect
  identity, and do not alter process lifetime or running-pane close policy.
- No production row or actual-handler claim is created for these candidate actions; future dispatcher, owner
  result, projection and accessibility fixtures must supply native evidence.
- Exactly the six handlerless UCC-160 candidates appear as exact, explained exclusions in Plans/Wiring_Matrix.production.exclusions.json
  only while candidate_not_registered. No wildcard or active-command exemption is added; each exact exclusion
  is removed atomically with command/handler admission and production wiring.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
- Plans/Automated_Testing_System.md#ATS-047 — future terminal fixtures
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: terminal_wiring_identity_or_false_registration
reasoning_tier: high
context_scope: terminal_research_planned_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/UI_Command_Catalog.md
- Plans/UI_Wiring_Rules.md
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: planned_wiring_candidates_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-038
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0014
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/source_shards/input_scope_answer_20260909.md
- Plans/Decision_Log.md#DL-035
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0008
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0010
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0011
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0012
negative_constraints:
- No duplicate handler, alias or view-local runtime bypass.
- No unregistered event producer or proof of runtime from this table.
- No implementation, WorkNodes or NodeSeeds.
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-035, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/Wiring_Matrix.md, ContractName:Plans/Server_System.md, ContractName:Plans/Automated_Testing_System.md

## Research Decision Review Planned Wiring — DL-036 (2026-09-09)

These are owner/consumer planning obligations, with current runtime disposition explicit. The six questionnaire lifecycle commands and the two DL-2624 decision cards panel commands documented by UCC-161 remain `candidate_not_registered` and have exact explained exclusions in the machine wiring inventory; this addendum creates no native handler or production row. Future admission removes the exact corresponding exclusion atomically with command/handler registration and complete production wiring. The existing artifact navigation production-intent row is reused without claiming its native implementation works. Since DL-2624 each card is a typed decision card in the decision cards panel (`Plans/Planning_Wizard.md#PWIZ-133`).

| Surface / producer | Shared dispatch / owner | Typed effect and consumer | Required future verification |
|---|---|---|---|
| The detailed card: one of its options, None of these, something else with its text, or Ask a question with its question | UCC-161 draft update / ACD-459 and PWIZ-133 | CV-328 questionnaire profile draft only | No defaults, preselected suggested answer, auto-submit or fifth response; reload preserves unsubmitted text. |
| Explicit answer on the detailed card, one of the four responses | UCC-161 submit / CV-328 and SP-258 | Host-derived user response with the option id or exact text, the card version and route `card`; durable pending/approved/denied/denied_with_changes projection | Exact identity/revision, user source, required text read back before Deny with changes is sent, idempotent retry and storage-failure recovery; no answered status before acknowledgement. |
| Ask a question round and research answer | Shared submit / top-level question owner | Same pending item and correlated inquiry/answer under ACD-459 | Questionnaire submission cannot consume decision; no duplicate research request on replay, no automatic next item. |
| Dismiss, resume, lifecycle expiry or unavailable state | Corresponding UCC-161 lifecycle command | Existing questionnaire outcome; SP-258 disposition unchanged | Same decision item and recorded round state restored; a fresh round follows CV-328. No fabricated decision or re-asking an answered item. |
| Open complete artifact before/during/after cards | Existing `cmd.nav.open_subject` and canonical `OpenSubject` | Complete packet read/navigation with no disposition mutation | Existing route/permission/currentness contract, explicit missing backing and no duplicate navigation registry row. |
| Persisted disposition → planning run | SP-258 → PWIZ-027 | Approved topics, excluded proposals, exact denied-with-changes amendments, pending inquiries | No silent approval of changed proposal; PWIZ-010 execution gate remains separate. |
| Decision cards panel: open, overview pick and agent switch | `cmd.planning_wizard.decision_cards.open` / PWIZ-133 | The panel and its one detailed card; no draft, answer or disposition change | A named card must be one the overview lists, otherwise `stale_projection` with the panel unchanged; an agent's switch never answers, drafts or submits; closing the panel, a reload and a resume answer nothing. |
| Accept all suggested answers | `cmd.planning_wizard.decision_cards.accept_all_suggested` / PWIZ-133, CV-328 and SP-258 | Each eligible listed card's own answer at its listed version, with route `accept_all`, through the same path as the submit row | Explicit host user action only; exactly the listed cards and versions; only cards still waiting at their listed version, with a suggested answer and eligible as PWIZ-133 defines, are answered, and every other card is left as it is with its CV-328 reason; one durable acknowledgement per card; replay answers no card twice. |

Command receipts describe the actual dispatch/result; they are not user decisions or invented persisted event producers. Matching authoritative disposition state controls text statuses under F3-550. The fixture matrix covers duplicate delivery, stale packet/item revision, dismissal, interrupted research, late answer, reload, packet reorder/republication, persistence failure and unavailable artifact, and, for the panel, closing it, switching cards, an agent's switch, Accept all suggested answers with new, changed, already answered, unsuggested, not-asked and ineligible cards, and a storage failure partway through Accept all suggested answers. General questionnaire multiple-item submission remains unchanged outside this specialized one-at-a-time decision profile.

### WM-053 — Research Decision Review

```yaml
plan_unit_id: WM-053
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The DL-036 planning matrix maps shared questionnaire dispatch, same-item inquiry return, artifact
  navigation, durable dispositions and downstream planning, while retaining truthful candidate inventory and the
  separate build gate. Since DL-2624 it also maps the typed decision card's answers (PWIZ-133), the decision cards
  panel's open, overview pick and agent switch, and Accept all suggested answers, which writes each listed card's
  answer through the same submit path.
gui_related: true
gui_classification_reason: User-visible decision commands, the decision cards panel and truthful availability.
depends_on:
- UCC-161
- UIW-022
- CV-328
- SP-258
- PWIZ-027
- F3-550
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- All eight table rows resolve to UCC-161, CV-328, SP-258, ACD-459, PWIZ-027, PWIZ-133 and F3-550 without a private
  answer store, new approve/deny command family or fabricated native producer.
- Eight exact candidate exclusions match the actual unregistered lifecycle IDs and the two decision cards panel
  commands, and are removed atomically on real admission; the existing artifact-open intent remains unexcluded.
- Native fixtures must prove required conditional text, authenticated user source, exact current identity, idempotent
  replay and durable acknowledgement before a card shows as answered.
- Accept all suggested answers fixtures prove an explicit host user action, only the listed cards and versions, each
  card's own answer with route accept_all, the cards left as they are, and replay without a second answer. Panel
  open, card switch and agent switch fixtures prove no answer, draft or disposition change.
- Ask/answer and lifecycle fixtures preserve the same pending decision; resume/republication restores terminal
  outcomes without re-asking.
- Full artifact access has no decision mutation and reports unavailable backing explicitly. Text status has no
  colored border bars/stripes or emoji glyphs.
- Dispositions feed planning topics/exclusions/exact amendments only; no command receipt, generic questionnaire
  submission or feature approval bypasses PWIZ-010.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-plans-verify.py run-gates
- Future native decision-review fixtures for response, identity, replay, persistence and dismissal.
risk_class: decision_authority_or_disposition_loss
reasoning_tier: high
context_scope: research_audit_decision_review
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
- Plans/assistant-chat-design.md
- Plans/Planning_Wizard.md
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0005
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/Decision_Log.md#DL-2624
- Plans/Planning_Wizard.md#PWIZ-133
negative_constraints:
- No auto-submit, auto-approval or auto-denial on dismissal, expiry or navigation.
- No agent-originated answer or client-declared user identity as decision authority.
- No fifth response, new approve/deny command family or rewrite of general questionnaire enums.
- No duplicate inquiry, disposition or amendment on replay; no re-asking an answered item.
- No answer from panel navigation or an agent's switch; no Accept all suggested answers outside the listed cards and versions.
- No execution approval, runtime implementation, WorkNodes, NodeSeeds or fabricated production wiring.
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/FinalGUISpec.md#F3-550, ContractName:Plans/UI_Command_Catalog.md#UCC-161, ContractName:Plans/UI_Wiring_Rules.md#UIW-022, ContractName:Plans/Wiring_Matrix.md#WM-053, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133

### WM-057 - Browser Command Event Reverse Coverage

```yaml
plan_unit_id: WM-057
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The fifteen existing Browser production-intent rows consume the exact command_event_bindings in the scoped
  admission manifest while retaining owner-DRY request/result/error/availability/permission refs, disabled reasons,
  selectors and future handler targets. Event lists are conditional owner intent: a prepared_not_admitted row or
  absent/mismatched central binding cannot emit, persist, project or advance a checkpoint. This is static reverse
  coverage, not admission or implemented dispatch.
gui_related: true
gui_classification_reason: Browser controls retain truthful disabled state and exact command/result/event wiring.
depends_on: [SMPFS-157, CV-332]
unblocks: []
acceptance_criteria:
  - All fifteen canonical commands are covered exactly once by the admission bindings and production-intent rows; no additional Browser or protected-auth command family is created.
  - Workspace/page transitions map to their actual owner events; page evaluate emits navigation/document-generation events only when those transitions occur.
  - Representation capture/delta/query map to their selected transitions only after exact family admission; program run/pause/resume/cancel consume declared lifecycle events only after their own admission, with compiler/segment/workspace subevents independently reviewed and admitted.
  - Inspect is read-only/no-effect and receipt-only by contract; it does not require an invented inspect EventRecord.
  - Handler-unavailable, pre-dispatch rejection, acceptance-only and no-change results produce zero transition events and no fabricated successful outcome.
  - Every control remains handler_unavailable until exact native handler and effect proof exists; a selector, catalog row, schema, receipt or event registration is not runtime or UI wiring proof.
validation_surfaces: [python3 scripts/pm-browser-event-admission.py, python3 scripts/pm-plans-verify.py validate-wiring-matrix, Plans/Wiring_Matrix.production.json, Plans/touch_closure.json, future native Browser disabled-state and effect-event wiring fixtures]
risk_class: browser_command_event_reverse_coverage_or_false_dispatch
reasoning_tier: high
context_scope: browser_command_event_wiring
implementation_surfaces: [Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.production.json, Plans/browser_event_admission.json, Plans/touch_closure.json]
node_compile_hint: {mode: static_wiring_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:packet:PKT-04/04_COMMAND_EVENT_WIRING_REGISTER.md, USER-PACKET-GAP-CLOSURE-20260910]
negative_constraints: [No native handler or producer proof from production-intent rows., No new Browser inspect event or protected-auth automation route., No availability lift or false success.]
```

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-166, ContractName:Plans/Contracts_V0.md#CV-332, ContractName:Plans/browser_event_admission.json, ContractName:Plans/Wiring_Matrix.production.json


### WM-055 - One Production Response Contract With Separate Typed Results

```yaml
plan_unit_id: WM-055
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: "The production matrix carries one response_contract_ref for all existing command rows. Per-row typed result refs remain owned contracts, not duplicate UI response envelopes or evidence of native adapter implementation."
gui_related: true
gui_classification_reason: This governs visible command feedback and control wiring.
depends_on: [CV-333, UIW-023]
unblocks: []
acceptance_criteria:
  - "Require response_contract_ref to equal Plans/ui_command_response.schema.json in the production response gate; retain historical matrix examples without treating them as production proof."
  - "At the response-bridge snapshot, 1154 production-intent rows inherited the declared envelope; 387 had explicit typed result schema refs and 767 did not. WM-056 records subsequent peer-row exclusions; derive the current counts from the actual matrix. Neither snapshot is adapter certification."
  - "All twenty-six shared-runtime commands have exact typed result refs inheriting the required command outcome binding."
  - "No row, handler, availability, event effect, candidate exclusion or command identity is added or lifted merely by adding the root reference."
  - "Native admission still requires actual typed-result resolution, authenticated owner verification, effect receipts and end-to-end interaction proof."
validation_surfaces: [Plans/ui_command_response_fixtures.json, tests/test_pm_ui_command_response.py, python3 scripts/pm-plans-verify.py validate-ui-command-response, python3 scripts/pm-plan-index.py validate]
risk_class: command_response_identity_or_false_completion
reasoning_tier: high
context_scope: central_command_response_bridge
implementation_surfaces: [Plans/Wiring_Matrix.schema.json, Plans/Wiring_Matrix.production.json, scripts/pm-ui-command-response.py]
node_compile_hint: {mode: static_command_response_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [USER-PACKET-GAP-CLOSURE-20260910, Plans/Shared_Integration_Runtime.md#SIR-015]
negative_constraints:
  - No native dispatcher, owner authentication, effect execution, new command, event or physical storage-family admission is proved by static fixtures.
  - No second command outcome owner, fabricated operation scope, automatic retry of unknown effects, or governance/readiness lift.
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/ui_command_response.schema.json, ContractName:Plans/Shared_Integration_Runtime.md#SIR-015

### WM-056 - Bounded Gap-Repair Touch Inventory And Whole-Command Accounting

The table below is the exact additional Touch Closure inventory for the September 10 gap repair:
nine existing BSD commands, seven existing Context Lens commands, and twenty-two existing
commands affected by the owner-reference/sole-handler repair. The fifteen scoped Browser
program commands and `cmd.bsd.set` already have rows and are not duplicated. This is an explicit
bounded extension, not permission to turn every catalog mention, alias, source candidate or
unrelated production command into a new packet denominator.

<!-- gap-repair-touch-inventory-20260910:start -->
| Canonical command | Touch profile | Canonical owner PlanUnit |
|---|---|---|
| `cmd.bsd.configure` | `TCP-GAP-001` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.workflow.configure` | `TCP-GAP-002` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.assignment.pause` | `TCP-GAP-003` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.assignment.resume` | `TCP-GAP-004` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.assignment.retry` | `TCP-GAP-005` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.assignment.stop` | `TCP-GAP-006` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.finding.open` | `TCP-GAP-007` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.open_usage` | `TCP-GAP-008` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.bsd.open_transcript` | `TCP-GAP-009` | `Plans/Back_Seat_Driver.md#BSD-020` |
| `cmd.chat.context_lens.toggle` | `TCP-GAP-010` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.set_mode` | `TCP-GAP-011` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.turn_off` | `TCP-GAP-012` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.toggle_message_selection` | `TCP-GAP-013` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.clear_selection` | `TCP-GAP-014` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.apply_subcompact` | `TCP-GAP-015` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.context_lens.revert_subcompact` | `TCP-GAP-016` | `Plans/assistant-chat-design.md#ACD-460` |
| `cmd.chat.attachment.add` | `TCP-GAP-017` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.remove` | `TCP-GAP-018` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.retry` | `TCP-GAP-019` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.open` | `TCP-GAP-020` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.download` | `TCP-GAP-021` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.details` | `TCP-GAP-022` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.freeze_reference` | `TCP-GAP-023` | `Plans/FileManager.md#F-084` |
| `cmd.chat.attachment.save_to_project` | `TCP-GAP-024` | `Plans/FileManager.md#F-084` |
| `cmd.chat.composer.destination.set` | `TCP-GAP-025` | `Plans/assistant-chat-design.md#ACD-462` |
| `cmd.chat.thread.regenerate_title` | `TCP-GAP-026` | `Plans/assistant-chat-design.md#ACD-462` |
| `cmd.chat.goal.propose_update` | `TCP-GAP-027` | `Plans/Goal_Runtime_System.md#GRS-054` |
| `cmd.chat.plan.build` | `TCP-GAP-028` | `Plans/Assistant_Plan_Runtime.md#APR-007` |
| `cmd.chat.plan.build_with_crew` | `TCP-GAP-029` | `Plans/Assistant_Plan_Runtime.md#APR-011` |
| `cmd.chat.plan.export` | `TCP-GAP-030` | `Plans/Assistant_Plan_Runtime.md#APR-003` |
| `cmd.chat.crew_auto.set` | `TCP-GAP-031` | `Plans/Collaborative_Workflows.md#CWR-004` |
| `cmd.collaboration.start` | `TCP-GAP-032` | `Plans/Collaborative_Workflows.md#CWR-001` |
| `cmd.brainstorm.synthesize_plan` | `TCP-GAP-033` | `Plans/Collaborative_Workflows.md#CWR-007` |
| `cmd.browser.capture.full_to_chat` | `TCP-GAP-034` | `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-089` |
| `cmd.browser.capture.region_to_chat` | `TCP-GAP-035` | `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-089` |
| `cmd.browser.component.send_now` | `TCP-GAP-036` | `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-090` |
| `cmd.browser.component.add_to_composer` | `TCP-GAP-037` | `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-090` |
| `cmd.chat.revert` | `TCP-GAP-038` | `Plans/assistant-chat-design.md#ACD-217` |
<!-- gap-repair-touch-inventory-20260910:end -->

Every entry remains partial. A Markdown payload/result/error reference identifies the current
owner declaration and its gap; it is not a materialized JSON schema. None of these rows proves
native dispatch, authenticated owner-result resolution, durable effects, event producers,
reverse-surface interaction, accessibility, visual or motion acceptance. Required unadmitted
event families block their effects: a receipt or an empty expected-event list is no substitute.
Existing historical audit identities and alias/source cases remain retained even when an
illegal peer production row is removed.

Whole-command accounting separately enumerates every actual production row and unique command,
including commands outside the packet Touch inventory, without silently treating them as reviewed
or implemented. It validates actual references, exact exclusions and one handler identity per
canonical command. Missing machine request/result bindings remain visible in that accounting.
The single shared exclusion predicate is consumed by both the standard wiring gate and the
read-only inspector; it must not fork into conflicting alias rules.

```yaml
plan_unit_id: WM-056
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The bounded gap-repair table adds exactly thirty-eight existing commands to partial Touch
  Closure. Whole-production command accounting is separate from the packet denominator and cannot promote structural
  coverage to semantic review or native proof. Excluded aliases and retired commands have no peer production
  row, and each canonical command has one sole handler identity across surfaces.


  Current projects-refresh contract: The six existing cmd.chat.goal.* mutations, Goal editor, four collaboration
  kinds, participant/message actions and Crew Auto admit explicit app siblings and original exact Project contracts.
  Scope, original accepted source/hash, body/control/Stop, parent/receiver authority, roots, roster/config
  revisions and canonical backup join at final dispatch. Ordinary updates never retarget immutable Goal/Plan/Crew
  bindings. No retired goal.scheduled/degraded/child-state producer or Project Workflow/WorkNode certification
  is revived. App Crew Auto uses an app-thread configuration revision, distinct from a thread override and
  Project configuration; the same evaluator/coordination board remains sole owner. Conversion defaults to linked
  new destination records after safe stop/fence. The exact consumer contract is UCC-218/WM-104 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Visible command controls retain exact owner, disabled, trigger and return coverage.
depends_on:
- WM-046
- DR-040
- DR-041
- BSD-020
- ACD-460
- ACD-462
- F-084
unblocks: []
acceptance_criteria:
- The exact thirty-eight listed commands each have one partial Touch Closure row and the listed owner/profile;
  unrelated catalog or source tokens cannot expand that set.
- The September 10 repair moves the retained Touch inventory from 606 rows/93 profiles to 644 rows/131 profiles,
  preserves its then-current 58 exclusions and 64 alias bindings, and removes eleven forbidden peer production
  rows from the 1154-row predecessor. The September 11 unarchive correction keeps 644 rows/131 profiles and
  64 alias bindings, removes one exclusion (57 remain), and adds one owner command row (1144 production entries);
  it does not restore a forbidden peer or promote native closure. These scoped counts are not native or semantic-review
  verdicts.
- The eleven excluded production spellings are cmd.actions.pin/unpin, seven cmd.github_actions compatibility
  spellings, retired cmd.chat.delete_message, and file-only cmd.chat.add_file_reference. The last retains its
  catalog signature and normalizes to cmd.chat.attachment.add before every gate; preserve its source identity
  and reject folder input without a peer handler.
- Existing Browser and BSD mode rows remain single; BSD mode request/result/error refs resolve to the existing
  shared-runtime schemas without a parallel contract family.
- Each new profile names its actual sole future handler and actual production placements plus intended family
  consumers; no native wiring status is inferred.
- Markdown declarations remain explicitly unmaterialized machine-contract gaps and cannot establish complete
  payload, result or error coverage.
- Every production row and unique command is separately accounted, including out-of-packet commands and missing
  machine bindings.
- Exact excluded tokens cannot reappear as peer production rows, and differing handler identities for one canonical
  command fail the standard gate.
- Historical source cases, superseded spellings and missing runtime findings remain retained; removal of a
  peer row cannot erase them from the audit.
- No native implementation, event family, storage family, WorkNode, NodeSeed, readiness unlock or governance
  seal is admitted by this repair.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-218; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- scripts/pm-touch-closure-verify.py
- scripts/pm-assistant-contract-check.py
- scripts/pm_wiring_inventory.py
- tests/test_pm_touch_closure_source.py
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: omitted_touch_or_false_whole_command_closure
reasoning_tier: high
context_scope: bounded_packet_gap_accounting
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/touch_closure.json
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: static_inventory_and_contract_references_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- USER-PACKET-GAP-CLOSURE-20260910
- Plans/UI_Command_Catalog.md#UCC-156
- Plans/UI_Command_Catalog.md#UCC-158
- Plans/Back_Seat_Driver.md
- Plans/assistant-chat-design.md
- source_ref:chat:2026-11-03-projects-pass2-approved
negative_constraints:
- No ambient-token denominator expansion.
- No fabricated machine schema or native evidence.
- No duplicate owner handler or alias production row.
- No audit-case deletion or false aggregate pass.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- handler_unavailable
```

ContractRef: ContractName:Plans/DRY_Rules.md#DR-040, ContractName:Plans/DRY_Rules.md#DR-041, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/touch_closure.json

### Existing Testing/Recording Typed-Wiring Repair — 2026-09-11

ATS-048 and RAP-056 bind the seven existing Testing/recording consumers to their
actual command schemas. All eleven placements retain their existing command,
control identity and sole planned handler, and now carry exact `request_schema_ref`
and `result_schema_ref`. Availability, disabled reasons, settlement and replay
consume those owners, not a capture schema that excludes the dispatched ID.

Existing Touch rows `TOUCH-CAP-009` through `TOUCH-CAP-013` move to
`TCP-TESTING-EVIDENCE`; `TOUCH-CAP-014` and `TOUCH-CAP-015` move to
`TCP-ARTIFACT-RECORDING`. `TCP-CAPTURE` remains the ten capture-owned IDs.
The current denominator stays 644 Touch rows and 1,144 production placements;
the profile count becomes 133 solely because of these two owner splits. All seven
rows remain `partial`. This correction is not native handler, runtime, visual,
security, whole-packet audit completion, WorkNode, readiness or governance proof.
Event obligations remain separate: a typed command binding cannot admit an event.
The eight session placements additionally consume ATS-049 through their exact
`Plans/testing_session_event_admission.json` row. Its closed candidate payload
describes only the committed owner transition; pending, no-op, refused/failed/cancelled, unknown-effect
and command replay results emit none. Other Testing/recording event dispositions
are unchanged. DL-039 keeps these four send-only obligations `quarantined_not_admitted`:
there is no registered-event append, replay/projection, identity consumption or
checkpoint advance, even for valid candidates. Static contracts do not supply a
native producer or change the fixed54 holding receipt.

ContractRef: ContractName:Plans/Automated_Testing_System.md#ATS-048, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-056, ContractName:Plans/Test_Capture_and_Motion_Evidence.md#TCME-004, ContractName:Plans/Commands_System.md

### Existing GitHub Project-Creation Wiring — 2026-09-11

`catalog.project_new_github_repo` retains `cmd.project.new_github_repo`, its sole
planned `handlers::github::project_new_repo`, existing selector/disabled projection
and one placement. Request/result refs now resolve the existing Project action
family, consuming GI-042 / PJCT-008. Its send-only event obligations bind exact rows 0/1 in
`Plans/github_project_event_admission.json`: application-scoped approved intake
first, actual Project-scoped committed/readback binding only after owner success.
Both remain `quarantined_not_admitted` under DL-039; candidate validity does not
authorize EventRecord append, admitted-event replay, dedupe identity consumption,
projection or checkpoint advance. Retention/storage metadata remains proposed only.
Generic click-emits-both assertions are superseded; pending, rejection, cancellation,
unknown effects and replay cannot fabricate Project completion. The central
response joins the existing application-scoped operation to its owner result,
without changing operation scope to the returned Project ID. PJCT-007 remains
required for Onboarding callers. Static checks do not prove native availability.

This is one repaired consumer, not a new command or row. The inventory remains
1,080 IDs and 1,144 placements. Touch row `TOUCH-PJCT-003` remains partial because
native owner dispatch, authenticated receipt resolution and runtime evidence are
absent; none of these counts establishes whole-inventory integration closure.

ContractRef: ContractName:Plans/Decision_Log.md#DL-039, ContractName:Plans/GitHub_Integration.md#GI-042, ContractName:Plans/Project_System.md#PJCT-008, ContractName:Plans/Project_System.md#PJCT-007, ContractName:Plans/Commands_System.md

## DL-043 — Accepted Jujutsu Surface And Contract Planning (2026-09-11)

This addendum compiles accepted planning decisions only. Live semantic owners retain command admission, native behavior, authorization and evidence authority. Existing command schemas and production wiring remain unchanged.

### WM-054 — Jujutsu Planned Consumer Wiring And Observable Results

```yaml
plan_unit_id: WM-054
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: UCC-162/UCC-163 define planned consumer obligations only. Future wiring routes all Jujutsu semantic
  effects through the Source Control/Jujutsu boundary and PM-owned separate internal adapter service; no UI/agent
  consumer owns subprocesses or bypasses existing owner services. Existing production command/schema admission
  is unchanged.
gui_related: true
gui_classification_reason: Defines visible actions, state, producer/consumer routes and user feedback.
depends_on:
- UCC-162
- UCC-163
- JJI-003
- JJI-009
- CV-330
unblocks: []
acceptance_criteria:
- Each action in UCC-163 receives an exact owner route and registered handler only after admission, plus intended
  reverse consumers and typed availability/result projection. View-local reads cannot dispatch mutation, and stateful
  effects cannot hide behind a local action.
- Group undo, redo, selected-operation reversal, rewrite preview/apply and historical browsing have distinct routing
  and result semantics matching F3-553/F3-554. Shared UI furniture cannot collapse these routes.
- Accepted work links ObservableWork; every established terminal command_result references its typed owner receipt
  for succeeded, blocked, failed, cancelled, recovery_required or effect_unknown. Consumers distinguish acceptance,
  completion, partial steps and unknown effect and restore exact caller context.
- Read-only, stale identity, lease loss, denied authorization, FileSafe block, unsupported adapter/target, handler_unavailable
  and unknown capability prevent dispatch with stable focus and explained remediation. Restart/cancellation reconciles
  owner work and receipts, never process-exit inference.
- Internal service routing preserves current Server/Client and workspace ownership. No shared public multi-repository
  daemon, IDE endpoint, MCP surface, third-party diff engine or external-agent route is introduced.
validation_surfaces:
- Future owner-qualified request/result, stale identity, denied, cancellation, partial and unknown-effect fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: jujutsu_identity_authority_or_effect_misrepresentation
reasoning_tier: high
context_scope: dl043_accepted_jujutsu_planning
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d001
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d002
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d003
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d004
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d005
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d006
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d007
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d008
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d009
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d010
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d011
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d012
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d013
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d014
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d015
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d016
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d017
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d018
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d019
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d027
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d028
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d029
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d030
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d031
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d032
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d035
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d037
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d038
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d039
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d040
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d043
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d022
- Plans/Decision_Log.md:DL-043
negative_constraints:
- 'Planning only: no new admitted command ID, native handler, runtime readiness, EventRecord family, schema widening,
  WorkNode, NodeSeed or governance seal follows from this unit.'
- Declined DL-043 dispositions remain declined; do not reopen them or add a third-party diff/source-control library,
  external IDE/MCP interface, shared public service, custom publish hooks, specialized storage or specialized
  AI workspace-review workflow.
owner_boundary_notes:
- Jujutsu and Source Control own native semantics and admitted command contracts; Final GUI owns presentation,
  Backup owns restore/completion/maintenance policy, FileManager owns newline behavior, Permissions and FileSafe
  independently own safety, and Forge owns hosted workflows.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
- Plans/FinalGUISpec.md
- Plans/Backup_Restore_System.md
- Plans/FileManager.md
- Plans/Forge_Integrations.md
- Plans/FileSafe.md
```

## Project Recovery And Forge Delete/CI Production Intent — 2026-09-26

`Plans/Wiring_Matrix.production.json` carries one production-intent row for each of the seven UCC-165 primaries: `catalog.project_resume_creation` for `cmd.project.resume_creation`, and `catalog.forge_repository_delete`, `catalog.forge_pipeline_artifact_download`, `catalog.forge_pipeline_secret_set`, `catalog.forge_pipeline_secret_remove`, `catalog.forge_pipeline_variable_set`, `catalog.forge_pipeline_variable_remove` for the six FGI-021 commands. Each row names the exact owner request/result refs, the one sole future handler from the PJCT-007 or FGI-021 table, typed state/disabled-reason selectors, receipt-only effects with `expected_event_types=[]`, accessibility, deterministic return, and future-evidence requirements. The existing `catalog.forge_pipeline_open_in_browser` row keeps its FGI-010 binding and adds the FGI-021 exact `official_destination_kind` with three values: `automation_run_artifacts` binds the exact automation run (immutable `automation_run_id` plus the pipeline/definition identity, with job where applicable) behind `Open artifacts in service`, `hosted_service_settings` binds the exact service settings scope (non-null `hosted_setting_scope_ref`) behind `Open service settings` with no run identity, and `automation_service_overview` binds the selected automation service overview with its exact `AutomationBinding` behind the first-card `Open in <provider>` action with neither run nor scope identity. The allowed official-page origin resolves from the provider instance profile `web_base_url`, which may differ from the API host `api_root`; the handoff's allowed origin and route match the instance/tenant profile-approved official UI origin and route reference; the API host is not an official UI-origin equality constraint. The generic `Connect automation` control names no configured service and dispatches no pipeline request: it is existing local setup/navigation intent, not a malformed `cmd.forge.pipeline.open_in_browser`.

Every row inherits the one production-root `response_contract_ref` while its typed owner result stays separate per UIW-023: the central v2 envelope projects acceptance, pending, and terminal state, and dispatch acceptance is never completion. All rows remain static production intent and `handler_unavailable` until source-hashed native dispatcher and handler evidence exists. Recovery reverse consumers dispatch Continue Setup through `cmd.project.resume_creation`, Open Repository through the existing `cmd.forge.repository.open_in_browser`, and Delete Repository through `cmd.forge.repository.delete`; neither open nor delete is Project-local mutation. Denominators are the ones `scripts/pm-touch-closure-verify.py` reports and are not frozen here. The Commands & Shortcuts local action census gains no production row in this batch.

### WM-058 - Project Recovery And Forge Delete/CI Production Intent

```yaml
plan_unit_id: WM-058
unit_type: production_wiring
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The seven UCC-165 primaries each have exactly one production-intent row with the exact owner
  request/result refs, one sole future handler, expected_event_types=[], central response separation, and complete
  reverse consumers with exact return; the pipeline open_in_browser row carries the exact automation-run versus
  hosted-settings destination kind with provider-profile origin resolution, and recovery open/delete reuse
  Forge owner routes.


  Current projects-refresh contract: One reviewed Project setup binding serves onboarding/New Project/conversion-to-new;
  no generic create or clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing,
  and native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name
  only; refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong
  Storage purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical
  move remain distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account
  choices. Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork
  recovery and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive
  pause and last-good protection. The exact consumer contract is UCC-215/WM-101 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Production rows bind recovery, delete, CI artifact, secret/variable, and official-service
  controls to availability, disabled reasons, dispatch targets, results, accessibility, and return routes.
depends_on:
- WM-051
- UCC-165
- UIW-023
unblocks: []
acceptance_criteria:
- Each of the seven commands has exactly one production entry keyed catalog.<suffix> with the same command
  and sole target as its catalog row.
- Every new row validates against Plans/Wiring_Matrix.schema.json with typed request/result refs, state/disabled-reason
  selectors, receipt-only effects, expected_event_types=[], accessibility, and the four required evidence kinds.
- The open_in_browser row requires exactly one official_destination_kind, never conflates run and settings
  identities, and resolves the allowed origin from the provider instance profile web_base_url.
- Recovery open/delete dispatch through Forge owner routes only; no Project-local mutation row exists for either.
- All rows remain handler_unavailable static intent; no EventRecord, native handler, or runtime is claimed,
  and no literal denominator is carried here.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-215; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- Plans/Wiring_Matrix.production.json
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-touch-closure-verify.py --json
risk_class: production_intent_wiring_and_claim_boundary
reasoning_tier: high
context_scope: project_recovery_forge_delete_ci_production_intent
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: production_intent_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/UI_Command_Catalog.md#UCC-165
- Plans/Project_System.md#PJCT-007
- Plans/Forge_Integrations.md#FGI-021
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- catalog.project_resume_creation
- catalog.forge_repository_delete
- catalog.forge_pipeline_artifact_download
- catalog.forge_pipeline_secret_set
- catalog.forge_pipeline_secret_remove
- catalog.forge_pipeline_variable_set
- catalog.forge_pipeline_variable_remove
- official_destination_kind
- automation_run_artifacts
- hosted_service_settings
- automation_service_overview
- automation_run_id
- hosted_setting_scope_ref
- AutomationBinding
- Open in <provider>
- handler_unavailable
- expected_event_types=[]
negative_constraints:
- Do not claim native runtime implementation from static wiring.
- Do not register an event without Event Authority.
- Do not restore a literal actionable-primary or production-entry count; those denominators belong to scripts/pm-touch-closure-verify.py.
- Do not admit Commands & Shortcuts local actions in this batch.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
compile_disposition: extend_existing_owner
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-165, ContractName:Plans/Project_System.md#PJCT-007, ContractName:Plans/Forge_Integrations.md#FGI-021

## Commands Shortcuts Wiring Companions — 2026-09-26

Zero production-intent rows are added here: `WiringEntry.ui_command_id` requires `^cmd\.`, so the eight `commands.*` typed local file actions cannot be production-row targets without a schema change, and none is requested. The CS-081 census keeps its sole future handler `handlers::commands::apply_local_action` with persistent filesystem effects (actor, permission snapshot, FileSafe containment, CAS generation, idempotency, durable readback); preview stays inert with no read, shell, ask-flow, permission evaluation, or dispatch. Shortcut and hints controls dispatch only through the existing transaction production rows (`cmd.settings.transaction.preview`, `cmd.settings.transaction.apply`, `cmd.settings.transaction.rollback`) against `extensions.commands.keyboard-shortcuts`, `extensions.commands.shortcut-hints`, `extensions.commands.keyboard-layout`, and `extensions.commands.command-palette-visibility`; remaining selected controls are view-only with no dispatch. The seven UCC-165/WM-058 production rows stay exactly once each, and the `catalog.forge_pipeline_open_in_browser` row keeps its FGI-010 binding with the three FGI-021 destination kinds. Denominators are the ones `scripts/pm-touch-closure-verify.py` reports and are not frozen here.

### WM-059 - Commands Shortcuts Wiring Companions

```yaml
plan_unit_id: WM-059
unit_type: production_wiring
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: The CS-081 commands.* typed local census gains zero production-intent rows because local actions are not cmd.* primaries; shortcut, hints, layout, and palette controls reuse the existing Settings transaction production rows, presentation controls stay view-only, and the seven WM-058 rows plus the three-kind open_in_browser row stay exactly once each.
gui_related: true
gui_classification_reason: Wiring companions bind manager controls to local-action availability, transaction dispatch targets, disabled reasons, and return routes without adding a production row.
depends_on: [WM-058, UCC-166, UIW-023]
unblocks: []
acceptance_criteria:
  - Zero production entries are added; no entry targets a commands.* ID or a rejected cmd.commands.custom.*, cmd.shortcuts.*, cmd.user_command.*, or cmd.keybinding.* spelling.
  - Shortcut, backup, hints, layout, and palette controls resolve only through existing transaction rows; presentation controls stay view-only.
  - The seven WM-058 rows stay exactly once each with the same command and sole target; the open_in_browser row carries all three official_destination_kind values.
  - All rows remain handler_unavailable static intent; no EventRecord, native handler, or runtime is claimed, and no literal denominator is carried here.
validation_surfaces: [Plans/Wiring_Matrix.production.json, Plans/touch_closure.json, python3 scripts/pm-plans-verify.py validate-wiring-matrix, python3 scripts/pm-touch-closure-verify.py --json]
risk_class: production_intent_wiring_and_claim_boundary
reasoning_tier: high
context_scope: commands_shortcuts_wiring_companions
implementation_surfaces: [Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: production_intent_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [Plans/UI_Command_Catalog.md#UCC-166, Plans/Commands_System.md#CS-081, reports/packet-integration-completion-20260926/commands-shortcuts.md]
preserved_exact_tokens: [commands.create, commands.update, commands.delete, commands.preview, commands.import_preview, commands.import_commit, commands.export, commands.reset_all, handlers::commands::apply_local_action, handler_unavailable, "expected_event_types=[]", extensions.commands.keyboard-shortcuts, extensions.commands.shortcut-hints, extensions.commands.keyboard-layout, extensions.commands.command-palette-visibility]
negative_constraints: [Do not add a production row for any commands.* local action., Do not retarget an existing row at a local action or rejected spelling., Do not claim native runtime implementation from static wiring., Do not register an event without Event Authority., Do not restore a literal actionable-primary or production-entry count; those denominators belong to scripts/pm-touch-closure-verify.py.]
compile_disposition: extend_existing_owner
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-166, ContractName:Plans/Commands_System.md#CS-081, ContractName:Plans/DRY_Rules.md#DR-042

## Git adapter packet command production intent — 2026-09-27

`Plans/Wiring_Matrix.production.json` carries one row for each UCC-167/CS-083 command. Source Control Changes, Branches / Stash, remote configuration, command palette and authorized automation consume the same exact owner request and availability. The planned dispatch path begins at the selected repository and Git workspace, resolves current capability, permission, FileSafe and writer lease, then binds the action-specific paths, remote, stash or branch target before returning to the invoking surface. It cannot infer these identities from focus or display text. Whole-file stage/unstage remain separate from hunk actions. Remote update has no network transport effect. Stash apply and branch delete require current target-bound previews; branch delete requires dangerous-action authority. Every row has `handler_unavailable` and `expected_event_types=[]` until source-hashed native dispatcher, receipt, currentness and regression evidence exists.

### WM-060 - Git Adapter Exact Wiring And Reverse Coverage

```yaml
plan_unit_id: WM-060
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Ten Git-only command rows bind the UCC-167 primaries to the SCS-024 owner request/result,
  sole future handler, projected availability/disabled reason, owner receipt and deterministic return. Source
  Control, palette and authorized automation share exact target and refusal semantics. The rows are production
  intent only and retain handler_unavailable and expected_event_types=[].


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Binds Source Control controls and reverse consumers to typed dispatch, disabled
  state, accessible focus and return.
depends_on:
- SCS-024
- UCC-167
- CS-083
unblocks: []
acceptance_criteria:
- Ten exact production rows and reverse touch-closure entries agree on command ID, owner, handler, request/result
  and consumer surfaces.
- Dispatch refuses stale, wrong-backend, wrong-target, FileSafe, permission, preview and dangerous-action failures
  before any effect.
- No hunk command is reused for whole-file staging; no remote update transports bytes or changes hosted refs.
- Static wiring claims no native dispatch, EventRecord, provider effect or readiness.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- Plans/Wiring_Matrix.production.json
- Plans/touch_closure.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: cross_target_dispatch_or_false_runtime_claim
reasoning_tier: high
context_scope: packet_git_adapter_production_intent
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/touch_closure.json
node_compile_hint:
  mode: production_intent_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 18 and 19 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a branch can be renamed on this computer, and merged into the current one after a preview.'
- Plans/Source_Control_System.md#SCS-024
- Plans/UI_Command_Catalog.md#UCC-167
- Plans/Commands_System.md#CS-083
- source_ref:chat:2026-11-03-projects-pass2-approved
- "Plans/Decision_Log.md#DL-2617"
preserved_exact_tokens:
- cmd.git.stage
- cmd.git.unstage
- cmd.source_control.remote.update
- cmd.source_control.stash.create
- cmd.source_control.stash.apply
- cmd.source_control.branch.create
- cmd.source_control.branch.delete
- cmd.source_control.branch.rename
- cmd.source_control.branch.merge
- handler_unavailable
- expected_event_types=[]
- "cmd.source_control.stop_tracking_managed_plans"
negative_constraints:
- Do not treat production-intent strings or static fixtures as a native handler or Event Authority admission.
- Do not infer repository, workspace, paths, remote, stash or branch from mutable UI focus.
- Do not silently retry an effect whose outcome is unknown before exact reconciliation.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Source_Control_System.md#SCS-024, ContractName:Plans/UI_Command_Catalog.md#UCC-167, ContractName:Plans/Commands_System.md#CS-083, ContractName:Plans/WorktreeGitImprovement.md#W-096

### WM-061 - Forge Review Edit And Runner Producer Binding

`catalog.forge_review_edit` maps `cmd.forge.review.edit` to the sole future `handlers::forge::review_edit` route, the FGI-022 typed command request/result/error and owner MutationReceipt. Availability and disabled reason derive from exact provider/binding/revision/capability/currentness and `handler_unavailable` until native proof. The Forge-owned runner list and registration preview producers have typed FGI-022 records and no central command dispatch row; apply consumes the exact current preview by ref and digest. Reverse GUI consumers use Source Control reviews and Actions & Pipelines administration, preserving keyboard/pointer parity and return focus.

## Wand Modules Redesign Addendum (2026-09-27)

This addendum states the production wiring of the redesigned Assistant wand modules. WM-062 wires the producer surfaces of UI_Command_Catalog UCC-169. WM-063 wires the surfaces of UCC-172 and holds the seven new UCC-171 rows as candidate exclusions. WM-064 does the same for the two UCC-174 rows and the ELI5 surfaces of UCC-175. The wiring entries and exclusions themselves are written by the companion task.

### WM-062 - Wand Module Producer Surfaces

The wand-module redesign changes producer surfaces, not handlers. For every row UCC-169 names, the production wiring entry's "the surfaces that may raise it are exactly: …" list gains the surfaces UCC-169 adds to that row, and no others. The `assistant.redesign.cmd.chat_teach_open_memory` entry uses `wand`, `chat_header` and `memory_save_receipt`, with the saved note selected for View; `memory_proposal_line` is retired; `cmd.runtime.approve`, `cmd.runtime.decline` and `cmd.permissions.review_request` gain `workflow_card`, and never `run_dock`, and the first two also gain `usage_alert` (UF-129); `cmd.chat.revert` gains `revert_confirm` as its only GUI dispatcher, with `message_files_row` recorded as an entry to that sheet and not as a dispatcher. BrainStorm "Answer now" binds `cmd.questionnaire.resume` from `run_dock` and `brainstorm_card` under the questionnaire family's existing exact exclusion: the control reads availability and renders disabled with `command_not_registered` until the family's command and handler admission removes that exclusion. A control that CDRY-021 lists as view state or draft state gets no production wiring entry. The wiring entries themselves are written in `Plans/Wiring_Matrix.production.json` by the companion task, not by this unit.

```yaml
plan_unit_id: WM-062
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Production wiring follows UCC-169's producer surfaces exactly. Each named row's exact surface list
  gains only the surfaces UCC-169 adds to it: assistant.redesign.cmd.chat_teach_open_memory uses
  wand, chat_header and memory_save_receipt, never the retired memory_proposal_line;
  cmd.runtime.approve, cmd.runtime.decline and cmd.permissions.review_request gain workflow_card and
  never run_dock; cmd.chat.revert is dispatched only from revert_confirm, with message_files_row an
  entry to that sheet. cmd.questionnaire.resume is bound from run_dock and brainstorm_card under the
  questionnaire family's existing exclusion and renders disabled with command_not_registered until
  admission. CDRY-021 view-state and draft-state controls get no production wiring entry. The
  entries are written by the companion task. DL-138 adds plan_card to the existing
  cmd.execution_window.cancel production entry alongside schedule_manager, matching UCC-169 and the
  already accepted request source; no new entry or handler is added.
gui_related: true
gui_classification_reason: "Binds visible dock, card, sheet and header producers to existing command routes and their disabled states."
split_recommended: false
depends_on: [UCC-169, CDRY-021]
unblocks: [WM-063]
acceptance_criteria:
  - "Every surface UCC-169 adds to a row appears in that row's production wiring surface list, and no other surface is added."
  - "run_dock is absent from the approve, decline and permission-review producer lists."
  - "No production wiring entry exists for a CDRY-021 view-state or draft-state control."
  - "cmd.questionnaire.resume stays disabled with command_not_registered from run_dock and brainstorm_card until its exclusion is removed by admission."
  - "Memory-open uses only the admitted shared-page producers; memory_proposal_line and teach_receipt are absent."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: assistant_wand_module_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-138 (owner answers, 2026-09-29)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.4, 8.10, 8.12, 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 lines B-CMD-03, B-CMD-04, B-ACD-12"
  - "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
preserved_exact_tokens:
  - "DL-138"
  - "cmd.execution_window.cancel"
  - "plan_card"
  - "assistant.redesign.cmd.chat_teach_open_memory"
  - "workflow_card"
  - "run_dock"
  - "revert_confirm"
  - "cmd.questionnaire.resume"
  - "command_not_registered"
negative_constraints:
  - "Do not add a producer surface that UCC-169 does not name."
  - "Do not fabricate a handler or remove the questionnaire exclusion without admission."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-169, ContractName:Plans/Commands_System.md#CDRY-021

### WM-063 - Wand Module Wiring After The Owner's Answers

**New rows.** The seven new rows of UCC-171 have no handler yet. Each one is therefore an exact candidate exclusion in `Plans/Wiring_Matrix.production.exclusions.json`, under the DL-035 convention:
- the exclusion is temporary, and is not an active-command exemption;
- a surfaced control renders disabled with `command_not_registered`;
- admission removes each exclusion atomically with that row's command and handler registration and its production wiring entry.

**Surfaces.** Where a row UCC-172 names already has a production wiring entry, that entry's list of the surfaces that may raise it gains exactly the surfaces UCC-172 adds, and nothing more:
- `assistant.redesign.cmd.chat_crew_auto_open_config` gains `workflow_modal` and `crew_auto_receipt`, the Change control of the Crew Auto note in the chat (DL-135).
- The Teach capture entry gains `teach_document`. Its `wand` surface comes from UCC-169 under WM-062.
- `teach_receipt` returns to the existing Standing instructions destination, never the saved-note Memory route.
- Legacy preview/pin/verify/discard/auto-save and upkeep commands have no ordinary GUI producer; support contracts and held execution remain internal.

**Held.** `crew_auto_receipt` was held here while card p11 was open. DL-135 has since answered that card, so the surface joins the open-config entry above, and it has no candidate exclusion. `cmd.runtime.automation_stop.set` is never wired and has no candidate exclusion. It is excluded only as deliberately not registered, because the catalog names it as the audit's draft name for the pause. `eli5_sheet` was held here too. It has since been settled by DL-126, and WM-064 wires it.

The exclusions and the list changes themselves are written by the companion task, not by this unit.

```yaml
plan_unit_id: WM-063
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The seven UCC-171 rows are exact candidate exclusions in
  Plans/Wiring_Matrix.production.exclusions.json under the DL-035 convention until admission, and
  admission removes each exclusion atomically with its registration and production wiring entry.
  Until admission, the controls of the other six rows render disabled with command_not_registered.
  cmd.chat.teach.set_lock is internal compatibility only (DL-475, CS-085, UCC-171): it keeps its
  exclusion, codecs, protection and admission holds, and never renders an ordinary control or a
  disabled placeholder. Existing production wiring entries gain exactly
  the UCC-172 surfaces: assistant.redesign.cmd.chat_crew_auto_open_config gains workflow_modal and
  crew_auto_receipt (DL-135), the Teach capture entry gains teach_document, teach_receipt returns to
  Standing instructions and never Memory; no ordinary capsule-preview producer remains.
  crew_auto_receipt raises only the open-config entry and has no candidate exclusion;
  cmd.runtime.automation_stop.set is never wired and is excluded only as deliberately not
  registered. eli5_sheet, settled by DL-126, is wired by WM-064. The companion task writes the
  entries. DL-138 requires the CS-085 request/result pairs and TeachConfirmRequest.locked to be
  defined in their existing Collaboration, Back Seat Driver and Memory contract pairs before
  admission. Schema completion does not admit a handler or remove an exclusion. The existing
  assistant.redesign.cmd.chat_crew_auto_open_config entry includes crew_auto_receipt;
  assistant.redesign.w_024.chat_crew_auto_set states project | thread, with the chat check writing
  only its thread override and never opening the sheet. The existing
  cmd.review.send_findings_to_agent entry keeps only review_card/review_panel ordinary producers;
  taught_rule_check is internal compatibility without message_chrome. Internal source variants
  retain ComposerBufferResult, composer_not_empty and the source-thread empty-composer/no-send rule
  (UCC-172). These are revisions of existing entries, not new production rows.  Current
  projects-refresh contract: No project is genuine application scope, with a named fixed Computer
  after first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary
  files/browser/editor/terminal/tools/notebook/history/recovery under exact app roots and owner
  versions, retaining private notebook/memory isolation and counterpart limits. Six projects.* read
  tools return explicit requested/looked_in/not_looked_in/partial coverage; source read grants do
  not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and
  receiver authority; maximum three automatic round trips. Two equal conversion choices share one
  manifest/copy-check/cutover/report/Undo engine; stop/fence Goal/Crew/Plan/timers and use linked
  destination records by default. No new work plus seven days bounds chat Undo, not independent
  canonical custody. Screen use is off until exact chat/app/controller/disclosure admission, with
  one targeted Stop. The exact consumer contract is UCC-216/WM-102 and
  Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay resources and all
  unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable handlers
  remain handler_unavailable. Retired Memory/Teach-lock commands are explicitly
  internal_support_only with no GUI consumers/triggers; maintenance holds remain.
gui_related: true
gui_classification_reason: Binds the visible Teach, Crew Auto and new-command controls to wiring entries or
  exclusions and their disabled states.
split_recommended: false
depends_on:
- WM-062
- UCC-170
- UCC-171
- UCC-172
- CS-085
unblocks:
- WM-064
acceptance_criteria:
  - "Each of the seven new rows has exactly one candidate exclusion until it is admitted, and none has a production wiring entry before then."
  - "Only the surfaces UCC-172 names are added to existing entries."
  - "crew_auto_receipt appears only on assistant.redesign.cmd.chat_crew_auto_open_config and has no candidate exclusion. No wiring entry or candidate exclusion exists for cmd.runtime.automation_stop.set; it is excluded only as deliberately not registered. eli5_sheet is wired only as WM-064 states."
  - "Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from static closure."
  - "No Memory proposal/preview/verification/pin/cleanup producer, no Teach receipt that opens Memory and no ordinary rule-check fix-link producer remains; the deliberate Teach receipt (teach_receipt) opens Standing instructions, and current Memory CRUD and written instructions retain separate owners."
  - "cmd.chat.teach.set_lock keeps its candidate exclusion but renders no ordinary control and no disabled placeholder (DL-475, CS-085, UCC-171)."
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: assistant_wand_module_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-138 (owner answers, 2026-09-29)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/commands.md sha256:1f1544580d18467a03931d8e208fbe24a253e3c4b97f14cdcd5b4f1acf7e2c6f
  section 7.4 CC-9
- /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493
  line B-CMP-02
- 'Plans/Decision_Log.md#DL-130, #DL-135'
- source_ref:chat:2026-11-03-projects-pass2-approved
- "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
preserved_exact_tokens:
- composer_not_empty
- ComposerBufferResult
- taught_rule_check
- message_chrome
- cmd.review.send_findings_to_agent
- assistant.redesign.w_024.chat_crew_auto_set
- locked
- TeachConfirmRequest
- DL-138
- Plans/Wiring_Matrix.production.exclusions.json
- command_not_registered
- assistant.redesign.cmd.chat_crew_auto_open_config
- crew_auto_receipt
- teach_document
- teach_receipt
negative_constraints:
- Do not write a production wiring entry for a UCC-171 row before its admission.
- Do not wire crew_auto_receipt to any entry but the Crew Auto open-config entry, and never wire cmd.runtime.automation_stop.set.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.exclusions.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-171, ContractName:Plans/UI_Command_Catalog.md#UCC-172, ContractName:Plans/Commands_System.md#CS-085

### WM-064 - Wand Module Wiring After The Closure Answers

**New rows.** The two new rows of UCC-174, `cmd.chat.eli5.explain_reply` and `cmd.runtime.automation_pause.set`, have no handler yet. Each is therefore an exact candidate exclusion in `Plans/Wiring_Matrix.production.exclusions.json`, under the same DL-035 convention as WM-063:
- the exclusion is temporary, and is not an active-command exemption;
- a surfaced control renders disabled with `command_not_registered`;
- admission removes each exclusion atomically with that row's command and handler registration and its production wiring entry.

When `cmd.runtime.automation_pause.set` is admitted, its production entry names `schedule_manager` as the only surface that may raise it. It also carries the negative path that no automatic producer dispatches it and that only a user clears the pause (DL-136).

**The ELI5 entry is revised.** `assistant.redesign.w_051.chat_eli5_set` is revised as follows:
- It is rebound from the wand row to `eli5_sheet`, because the wand's ELI5 row now only opens the sheet.
- Its list of the surfaces that may raise it is exactly `eli5_sheet` and `composer`, the ELI5 dot.
- It gains the value `inherit`.
- It gains a negative path: an ELI5 switch never re-sends, regenerates or rewrites an earlier reply (DL-126, UCC-175).

The guided tour's same-answer ELI5 step consumes `cmd.chat.eli5.explain_reply` (WM-041), and the tour becomes a consumer of that row's production entry when the row is admitted. Where the tour uses `cmd.chat.eli5.set`, it is the quick dot for later replies only, through this same entry; no second entry is added for it.

**Held and unchanged.** `crew_auto_receipt` is wired as WM-063 states (DL-135). `cmd.runtime.automation_stop.set` keeps only its deliberately-not-registered exclusion. The Settings levels of the ELI5 sheet are Settings transactions: they get no command entry here, and Settings SSYS-028 persists their project scope (DL-138).

The exclusions and the entry changes themselves are written by the companion task, not by this unit.

```yaml
plan_unit_id: WM-064
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  cmd.chat.eli5.explain_reply and cmd.runtime.automation_pause.set (UCC-174) are exact candidate
  exclusions in Plans/Wiring_Matrix.production.exclusions.json under the DL-035 convention until
  admission, rendering disabled with command_not_registered, and admission removes each exclusion
  atomically with its registration and production wiring entry; the pause's entry will name only
  schedule_manager and the negative path that no automatic producer dispatches it (DL-136).
  assistant.redesign.w_051.chat_eli5_set is rebound from the wand row to eli5_sheet, raised by exactly
  eli5_sheet and composer, gains the inherit value and the negative path that an ELI5 switch never
  re-sends, regenerates or rewrites an earlier reply (DL-126). cmd.runtime.automation_stop.set keeps
  only its deliberately-not-registered exclusion, and the ELI5 sheet's Settings levels get no command
  entry. The companion task writes the entries.
  DL-138 confirms that assistant.redesign.w_051.chat_eli5_set describes the tour's quick dot
  for later replies only. Its same-answer step uses cmd.chat.eli5.explain_reply after admission;
  no new production entry is added for the tour.
gui_related: true
gui_classification_reason: "Binds the visible ELI5 sheet, ELI5 dot, Explain this reply simply action and Pause all automations switch to wiring entries or exclusions and their disabled states."
split_recommended: false
depends_on: [WM-063, UCC-170, UCC-174, UCC-175, CS-087]
unblocks: [ATS-066]
acceptance_criteria:
  - "Each of the two new rows has exactly one candidate exclusion until it is admitted, and none has a production wiring entry before then."
  - "assistant.redesign.w_051.chat_eli5_set is raised by exactly eli5_sheet and composer, and not by the wand row."
  - "No wiring entry names an automatic producer for cmd.runtime.automation_pause.set."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: assistant_wand_module_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
  - Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-138 (owner answers, 2026-09-29)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/commands.md sha256:1f1544580d18467a03931d8e208fbe24a253e3c4b97f14cdcd5b4f1acf7e2c6f section 7.4 CC-9"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 lines B-CMD-03, B-CMP-02"
  - "Plans/Decision_Log.md#DL-126, #DL-136"
preserved_exact_tokens:
  - "DL-138"
  - "Plans/Wiring_Matrix.production.exclusions.json"
  - "command_not_registered"
  - "assistant.redesign.w_051.chat_eli5_set"
  - "eli5_sheet"
  - "composer"
  - "inherit"
  - "cmd.chat.eli5.explain_reply"
  - "cmd.runtime.automation_pause.set"
  - "schedule_manager"
negative_constraints:
  - "Do not write a production wiring entry for a UCC-174 row before its admission."
  - "Do not let the wand row raise cmd.chat.eli5.set, or add a second ELI5 entry for the guided tour."
  - "Do not wire an automatic producer for cmd.runtime.automation_pause.set."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
  - Plans/Wiring_Matrix.production.exclusions.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-174, ContractName:Plans/UI_Command_Catalog.md#UCC-175, ContractName:Plans/Commands_System.md#CS-087, ContractName:Plans/Decision_Log.md#DL-126, ContractName:Plans/Decision_Log.md#DL-136

## 5.6 Pro Chat Round Wiring (2026-10-09)

This addendum states the production wiring of the 5.6 Pro chat round (DL-140 to DL-151, FinalGUISpec F3-584 to F3-597, F3-616, F3-617, assistant-chat-design ACD-485), whose command census is UI_Command_Catalog UCC-188. The round adds no production wiring entry and no exclusion: it adds producer surfaces and acceptance checks to five existing entries in `Plans/Wiring_Matrix.production.json`, written with these units. Every entry keeps `handler_unavailable` and its `expected_event_types`; nothing here claims a native dispatcher, handler or event.

### WM-073 - Subagent Openers Reuse The Agents Open-Thread Entry

Every opener of a subagent's read-only live transcript that ACD-485 names raises the existing `catalog.agents_open_thread` entry (`cmd.agents.open_thread`, UCC-129) with the child run's thread ref: the Activity Detail Subagents row and its Open live transcript, a live agents card row, a working-activity satellite, a row of the working activity's Child agents list, and another working-activity row that names a child agent. From the chat, the route result opens the child run as one editor document beside the chat (ACD-480), focusing an open document instead of duplicating it. A Subagents row in the activity bar preview is not a producer: it routes into Activity Detail on that agent (F3-537). The document's controls bind no mutation (UIW-031), so the live transcript adds no other production entry.

```yaml
plan_unit_id: WM-073
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The subagent openers of ACD-485 (the Activity Detail Subagents row and its Open live transcript,
  a live agents card row, a working-activity satellite, a Child agents row and another working-activity row
  naming a child agent) raise the existing catalog.agents_open_thread entry, cmd.agents.open_thread with the
  child run''s thread ref, and its route result opens one read-only editor document per child run beside the
  chat (ACD-480), focusing an open one. A Subagents preview row is not a producer and routes into Activity
  Detail (F3-537). No chat-local alias entry is added, and the document binds no mutation entry (UIW-031).
  The entry keeps handler_unavailable and expected_event_types=[].


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Binds the chat's subagent openers to the existing open-thread wiring entry.
split_recommended: false
depends_on:
- UCC-188
- UCC-129
- ACD-485
- UIW-031
unblocks: []
acceptance_criteria:
- catalog.agents_open_thread's acceptance checks name every ACD-485 opener, and no other entry is raised by
  them.
- No production entry exists for a chat-local subagent open command or alias.
- No Subagents preview row raises cmd.agents.open_thread.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: chat_tweaks_20261007
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/UI_Command_Catalog.md#UCC-188
- Plans/assistant-chat-design.md#ACD-485
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- catalog.agents_open_thread
- cmd.agents.open_thread
- handler_unavailable
negative_constraints:
- Do not add a chat-local subagent open entry.
- Do not let a Subagents preview row raise cmd.agents.open_thread.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-188, ContractName:Plans/UI_Command_Catalog.md#UCC-129, ContractName:Plans/assistant-chat-design.md#ACD-485, ContractName:Plans/UI_Wiring_Rules.md#UIW-031

### WM-074 - Send And Stop Chip Wiring

The composer's Send and Stop chip (F3-587) raises the existing `catalog.chat_send` and `catalog.chat_stop` entries under UIW-030: exactly one is bound at a time, chosen from the run, composer-buffer and follow-up-queue projections; a press dispatches once; the second click of a double-click dispatches nothing; a press with nothing to send, or on a full queue, dispatches nothing, and the full queue announces `queue_full`; Stop never removes or sends a queued entry.

```yaml
plan_unit_id: WM-074
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The composer's Send and Stop chip (F3-587) raises catalog.chat_send while it shows Send or Queue and catalog.chat_stop
  while a run is live and the composer is empty, one at a time from the owners' projections (UIW-030). Each press
  dispatches once; a multi-click's later clicks, counted by click count, dispatch nothing, so a double-click on Send
  never stops its run. A press with nothing to send, or on a full follow-up queue, dispatches nothing, and the full
  queue announces queue_full. cmd.chat.stop never dispatches cmd.chat.queue.remove or a queued send (ACD-471). Both
  entries gain these acceptance checks and keep handler_unavailable.
gui_related: true
gui_classification_reason: "Binds the Send, Queue and Stop states of one composer control to the existing send and stop entries."
split_recommended: false
depends_on: [UIW-030, UCC-168, UCC-188, F3-587]
unblocks: []
acceptance_criteria:
  - "catalog.chat_send and catalog.chat_stop carry the UIW-030 acceptance checks."
  - "No new entry exists for Queue, the sputter or the refusal motion."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: double_dispatch_or_state_morph_misbind
reasoning_tier: medium
context_scope: chat_composer_commands
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-143"
  - "Plans/UI_Wiring_Rules.md#UIW-030"
preserved_exact_tokens:
  - "catalog.chat_send"
  - "catalog.chat_stop"
  - "queue_full"
negative_constraints:
  - "Do not add a wiring entry for Queue or for the chip's motion."
  - "Do not let a double-click on Send dispatch cmd.chat.stop."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md#UIW-030, ContractName:Plans/UI_Command_Catalog.md#UCC-168, ContractName:Plans/FinalGUISpec.md#F3-587, ContractName:Plans/assistant-chat-design.md#ACD-471

### WM-075 - Goal Panel And To-Do Row Wiring After DL-147

Goal: `assistant.redesign.cmd.chat_goal_open_editor` stays raised from `goal_hover` only, now the Goal preview that draws the compact Goal projection; inside Goal Activity Detail, Edit objective only swaps in the editor and dispatches nothing. Pause, Resume, Cancel Goal and Save keep their entries. View Goal, Details and Ask for a replacement have no producer and no entry; `cmd.chat.goal.propose_update` keeps its agent-proposal location. To-Dos: `assistant.redesign.cmd.chat_todos_open_work` is raised from a To-Do's selected detail only, and Start work and Run work have no producer. Technical details has no wiring entry anywhere (F3-617).

```yaml
plan_unit_id: WM-075
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  After DL-147, assistant.redesign.cmd.chat_goal_open_editor is raised from goal_hover only, the Goal preview drawing
  the compact Goal projection; Edit objective inside Goal Activity Detail is view state and dispatches nothing. The
  Goal pause, resume, cancel and update entries are unchanged, and View Goal, Details and Ask for a replacement have no
  producer and no entry, while cmd.chat.goal.propose_update keeps its agent-proposal location.
  assistant.redesign.cmd.chat_todos_open_work is raised from a To-Do's selected detail only; Start work and Run work
  have no producer. Technical details has no wiring entry (F3-617). The two revised entries gain these acceptance
  checks and keep handler_unavailable.
gui_related: true
gui_classification_reason: "Binds the tidied Goal panel and the one-line To-Do rows to their existing wiring entries."
split_recommended: false
depends_on: [UCC-188, F3-593, GRS-055, TDR-011]
unblocks: []
acceptance_criteria:
  - "assistant.redesign.cmd.chat_goal_open_editor and assistant.redesign.cmd.chat_todos_open_work carry the DL-147 acceptance checks."
  - "No entry exists for View Goal, Details, Ask for a replacement, Start work, Run work or Technical details."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: chat_tweaks_20261007
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-147"
  - "Plans/UI_Command_Catalog.md#UCC-188"
preserved_exact_tokens:
  - "assistant.redesign.cmd.chat_goal_open_editor"
  - "assistant.redesign.cmd.chat_todos_open_work"
  - "goal_hover"
negative_constraints:
  - "Do not wire a retired Goal or To-Do control."
  - "Do not let Edit inside Goal Activity Detail dispatch cmd.chat.goal.open_editor."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-188, ContractName:Plans/FinalGUISpec.md#F3-593, ContractName:Plans/Goal_Runtime_System.md#GRS-055, ContractName:Plans/ToDo_Runtime.md#TDR-011

## Open Exact Plan Version Wiring (2026-10-09)

The owner's decision DL-157 gives a bound Goal's Open exact Plan · Vn, and every Open plan button, the command `cmd.chat.plan.open_version` (UI_Command_Catalog UCC-176, Commands_System CS-088). This addendum adds its one production wiring entry, `assistant.redesign.cmd.chat_plan_open_version`, to `Plans/Wiring_Matrix.production.json`. It keeps `handler_unavailable` and declares one `workspace.layout_changed` when the route adds a tab and none for a reveal (DL-188; amended 2026-10-17, review r1, it read: `expected_event_types=[]`); nothing here claims a native dispatcher, handler or event.

### WM-065 - Open Exact Plan · Vn Raises The Open Plan Version Entry

```yaml
plan_unit_id: WM-065
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  assistant.redesign.cmd.chat_plan_open_version binds cmd.chat.plan.open_version to the sole future handler
  handlers::assistant_plan::plan_open_version with AssistantPlanVersionRoute -> RouteResult. Its producers are exactly
  every Open plan button, on the Plan card's action row and its Build-started and Plan-revised receipts (plan_card)
  and on a build schedule's row in the Scheduled manager (schedule_manager), each sending the version it names, and
  a bound Goal's Open exact Plan · Vn in Goal Activity Detail (goal_activity) and in the activity bar's Goal preview
  (goal_hover), each sending the GoalPlanBinding's assistant_plan_id, plan_version and plan_hash. The route result
  opens that version's document, the Plan's own tab while it is current and its retained read-only document once a
  later version exists, and never Plan Details or a newer version (UIW-026). The existing
  assistant.redesign.cmd.chat_plan_open_details entry gains no Goal producer. The new entry keeps handler_unavailable;
  it declares workspace.layout_changed for a route that adds a tab and nothing for a reveal (DL-188; amended
  2026-10-17, DL-228, it read: expected_event_types=[]).
gui_related: true
gui_classification_reason: "Wires every Open plan button and the bound Goal's Open exact Plan · Vn to their own command entry."
split_recommended: false
depends_on: [UCC-176, CS-088, UIW-026, DL-157]
unblocks: []
acceptance_criteria:
  - "Wiring_Matrix.production.json holds one entry assistant.redesign.cmd.chat_plan_open_version for cmd.chat.plan.open_version, raised from plan_card, schedule_manager, goal_activity and goal_hover only."
  - "assistant.redesign.cmd.chat_plan_open_details has no Goal producer."
  - "The entry keeps handler_unavailable and declares workspace.layout_changed only for a route that adds a tab (DL-188; amended 2026-10-17, DL-228)."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: wand_module_surface_drift
reasoning_tier: medium
context_scope: goal_bound_plan_open_20261009
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-157"
  - "Plans/UI_Command_Catalog.md#UCC-176"
preserved_exact_tokens:
  - "assistant.redesign.cmd.chat_plan_open_version"
  - "cmd.chat.plan.open_version"
  - "goal_activity"
  - "goal_hover"
negative_constraints:
  - "Do not let a Goal surface raise assistant.redesign.cmd.chat_plan_open_details."
  - "Do not add a chat-local alias entry for opening a Plan version."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-176, ContractName:Plans/Commands_System.md#CS-088, ContractName:Plans/UI_Wiring_Rules.md#UIW-026, ContractName:Plans/Decision_Log.md#DL-157


## DL-180 to DL-183 — Wiring For The Universal Panels And The Terminal Tab (2026-10-09)

Jared's home redesign (`Plans/Decision_Log.md#DL-180` to `#DL-183`) replaces Home's four fixed editor panels, its singleton dashboard, its movable chat and its docked terminal sections with one universal panel system, and rebuilds the terminal as one session per tab. He called the wiring for it "hyper critical". This addendum gives every control the redesign adds one wiring row: a production entry in `Plans/Wiring_Matrix.production.json` when the control dispatches a command, or a typed local action or "dispatches nothing" when it does not; it retires every row whose control is gone, and it makes each row name the one event set its command emits. Command ids, arguments, availability and disabled reasons are `Plans/UI_Command_Catalog.md#UCC-200` to `#UCC-203` and `Plans/Commands_System.md#CS-100` and `#CS-101`; this addendum does not restate them. The census rules are `Plans/UI_Wiring_Rules.md#UIW-040` to `#UIW-042`.

It adds WM-090 (Home panels), WM-091 (the terminal tab) and WM-092 (event sets corrected). It retires 51 `home.*` production entries (the `home.editor_panel_N.*`, `home.file_manager.open_panel_N`, `home.more_options.open_panel_N` and `open_browser_panel_N`, `home.drop_target.*`, `home.dashboard.*`, `home.chat.grab`, `home.terminal_section.*`, `home.more_options.collapse_bottom` and the fixed resizers) and 8 catalog entries whose commands retired or became aliases, and adds 103 `home.*` and 36 `terminal.*` entries (108 `home.*` entries in all with the five kept ones); the five kept `home.*` entries are rebuilt on the v2 model, and the open routes carry the placement fields of `Plans/Contracts_V0.md#CV-360`. The retired entries are listed in `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` (`control_census.retired_rows_2026_10_09`), the file's own record of retired rows. It amends WM-021, WM-022, WM-041 and WM-045, the runtime-recovery terminal table and the PM7 settled interaction table with dated notes. It does not edit WM-065 to WM-075.

Amended 2026-10-10 (DL-186, DL-187, DL-188; lead rulings F1, F2, F5, F6, F7 and F8): Jared's answers of 2026-10-10 add 20 `home.*` production entries and change others in place, each change dated where it stands. Added: the "+" menu's SSH hosts row (`home.plus_menu.ssh_host`, `home.plus_menu.ssh_host_new_panel`) and New dashboard (`home.plus_menu.new_dashboard`, `home.plus_menu.new_dashboard_new_panel`); the empty-panel launcher's sub-row links (`home.launcher.terminal_shell`, `home.launcher.ssh_host`, `home.launcher.browser_recent`, `home.launcher.recent_file_link`, `home.launcher.dashboard_board`, `home.launcher.new_dashboard`); and the dashboard tab's command-bearing controls (`home.dashboard_tab.add_widget`, `.open_dashboard`, `.new_dashboard`, `.start_from`, `.preset_start_from`, `.tidy`, `.reset_widgets`, `.rename_dashboard`, `.delete_dashboard` and `.agent_card`). So `Plans/Wiring_Matrix.production.json` holds 128 `home.*` entries and 1256 in all. Amended 2026-10-10 (lead ruling on the Undo after Start from): `home.dashboard_tab.undo_start_from` (`cmd.widget.reset_layout` with `restore_revision`) is added too, so the file holds 129 `home.*` entries and 1257 in all (it read: 128 `home.*` entries and 1256 in all). Changed in place: the "+" menu's and the launcher's Dashboard row bodies open or reveal `dashboard:home` (wave 1's table said a new board, against UCC-200's L10 rule); the Terminal rows name installed shells; the Debug Console rows open or reveal the one `debug-console` tab; the rail's Chat entry works on every page; the six `catalog.widget_*` entries and `catalog.dashboard_catalog` name a dashboard board in `room` and the per-project key, and `catalog.widget_reset_layout` carries `set_id`; the Debug Console reveal lands in `debug-console`; the terminal's New terminal names installed shells and SSH hosts; and `assistant.redesign.cmd.chat_plan_open_version` declares `workspace.layout_changed` (WM-092, lead ruling F8). No entry is retired. The typed local actions the answers add (`ui.widget_board.set_view`, `ui.widget_preset.save`, `.rename` and `.delete`, `ui.terminal.mute_notifications`, `ui.chat_column.keep_open`) have no entry, like every typed local action.

### Home controls and their wiring

Every control below commits through the gesture transaction of `Plans/UI_Wiring_Rules.md#UIW-012`: opening a menu, a list, a picker or a prompt, hovering and every drag preview dispatch nothing; a changed release or activation dispatches one command; an unchanged or cancelled gesture (Escape, a pointer cancel, a lost window, a drop past the workspace) dispatches nothing and restores the earlier picture; a failed commit rolls back and emits nothing. Every committed structural change emits the one existing event `workspace.layout_changed` with the v2 payload that names the change (`Plans/Contracts_V0.md#CV-361`), and an open that only reveals a tab that is already open emits nothing. Typed local actions (`ui.panel_tab.*`, `ui.workspace_layout.*`) have no production entry, no receipt and no event (`Plans/Commands_System.md#CS-100`).

**Tab strip** (`Plans/FinalGUISpec.md#F3-631`, `#F3-633`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| A tab: click; arrows, Home, End, Enter or Space in a focused strip | `ui.panel_tab.activate` | none | typed local action, no receipt, no event |
| Ctrl+PgDn / Ctrl+PgUp; Alt+1..8 and Alt+9 (last tab) | `ui.panel_tab.activate` | none | typed local action, no receipt, no event |
| Ctrl+Tab / Ctrl+Shift+Tab, hold, step, release (web client Alt+\` / Alt+Shift+\`) | `ui.panel_tab.activate` on release | none | typed local action, no receipt, no event |
| A tab's close target (24 x 24 px), a middle click, Delete on the focused tab | `cmd.panel_tab.close` with this tab, after the kind's close check | `home.tab.close` | `workspace.layout_changed` |
| Double click on a preview tab; the first edit in a preview tab | `cmd.panel_tab.keep` | `home.tab.keep` | `workspace.layout_changed` |
| Alt+click on a tab | `cmd.panel_tab.move` with `split` by the fit rule (Move to new panel) | `home.tab.alt_click` | `workspace.layout_changed` |
| Drag a tab within its strip | `cmd.panel_tab.move` with the new `index`, one commit on a changed release | `home.tab.drag_reorder` | `workspace.layout_changed` |
| Drag a tab onto another panel's strip | `cmd.panel_tab.move` with `panel_id` and `index` | `home.tab.drag_to_panel` | `workspace.layout_changed` |
| Drag a tab onto a panel's edge band or the centre's outer edge band | `cmd.panel_tab.move` with `split: { panel_id, edge }` | `home.tab.drag_to_edge` | `workspace.layout_changed` |
| Drop a carried tab on "+N" | `cmd.panel_tab.move` into that panel | `home.tab.drag_to_overflow` | `workspace.layout_changed` |
| Tear-off: the pointer leaves the strip band by 14 px vertically or 40 px horizontally | nothing: a preview until the release lands as one of the three drag rows above | none | none |
| Double click on a strip's empty space | `ui.workspace_layout.maximize` | none | typed local action, no receipt, no event |
| The "+" after the last tab; Ctrl+Shift+Space | opens the "+" menu | none | view-local, dispatches nothing |
| "+N" | opens the "+N" list | none | view-local, dispatches nothing |
| A "+N" list row: click or Enter | `ui.panel_tab.activate` | none | typed local action, no receipt, no event |
| A "+N" list row's close target, or Delete on a row; the same in the every-tab list | `cmd.panel_tab.close` | `home.overflow_list.close` | `workspace.layout_changed` |
| Ctrl+Shift+A (every tab, searchable); typing in a list's search field | opens or filters the list | none | view-local, dispatches nothing |
| A tab's menu: right click, or Shift+F10 on the focused tab | opens the tab menu | none | view-local, dispatches nothing |
| Tab menu > Close | `cmd.panel_tab.close` | `home.tab_menu.close` | `workspace.layout_changed` |
| Tab menu > Close others | `cmd.panel_tab.close` with the panel's other unpinned tabs, one commit | `home.tab_menu.close_others` | `workspace.layout_changed` |
| Tab menu > Close to the right | `cmd.panel_tab.close` with the unpinned tabs to the right, one commit | `home.tab_menu.close_to_right` | `workspace.layout_changed` |
| Tab menu > Keep open (preview tabs only) | `cmd.panel_tab.keep` | `home.tab_menu.keep` | `workspace.layout_changed` |
| Tab menu > Pin | `cmd.panel_tab.pin` | `home.tab_menu.pin` | `workspace.layout_changed` |
| Tab menu > Unpin | `cmd.panel_tab.unpin` | `home.tab_menu.unpin` | `workspace.layout_changed` |
| Tab menu > Rename... (the prompt is view-local), then Rename | `cmd.panel_tab.rename` | `home.tab_menu.rename` | `workspace.layout_changed` |
| Tab menu > Move to new panel | `cmd.panel_tab.move` with `split` by the fit rule | `home.tab_menu.move_to_new_panel` | `workspace.layout_changed` |
| Tab menu > Move to panel > a panel | `cmd.panel_tab.move` with `panel_id` | `home.tab_menu.move_to_panel` | `workspace.layout_changed` |
| Tab menu > Split right with this tab | `cmd.panel_tab.move` with `split: { panel_id, edge: right }` | `home.tab_menu.split_right_with_tab` | `workspace.layout_changed` |
| Tab menu > Split down with this tab | `cmd.panel_tab.move` with `split: { panel_id, edge: bottom }` | `home.tab_menu.split_down_with_tab` | `workspace.layout_changed` |

**The "+" menu, Quick Open and the empty-panel launcher** (`Plans/FinalGUISpec.md#F3-632`, `#F3-634`). A row's body opens its item as a new tab in this panel (`where: tab`); its 34 x 34 px trailing cell, Alt+click or Alt+Enter opens it as a new panel by the fit rule (`where: panel`).

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| The filter field "Open anything: kinds, files, URLs": typing | filters the menu; a kind it finds behaves as that kind's row | none | view-local, dispatches nothing |
| The filter field: a file it found | `cmd.file.open` with `mode: keep` | `home.plus_menu.filter_file` | `workspace.layout_changed` when a tab is added; none on a reveal |
| The filter field: an address it recognised | `cmd.browser.open_workspace_preview` | `home.plus_menu.filter_address` | the browser event set; `workspace.layout_changed` only when a tab is added |
| "+" > Terminal: the row's body | `cmd.panel_tab.open` with `{ kind: terminal }` and the default profile, `where: tab` | `home.plus_menu.terminal` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Terminal: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: terminal }` and the default profile, `where: panel` | `home.plus_menu.terminal_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Terminal > an installed shell: the row's body (amended 2026-10-10, D39: every installed shell, uncapped; SSH hosts have their own row below) | `cmd.panel_tab.open` with `{ kind: terminal, profile }`, `where: tab` | `home.plus_menu.terminal_profile` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Terminal > an installed shell: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: terminal, profile }`, `where: panel` | `home.plus_menu.terminal_profile_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > SSH hosts (only when the terminal kind knows SSH hosts) | opens its submenu | none | view-local, dispatches nothing |
| "+" > SSH hosts > a host: the row's body; the same host found by typing in the menu's filter field (added 2026-10-10, D39) | `cmd.panel_tab.open` with `{ kind: terminal }` and that host's `profile`, `where: tab` | `home.plus_menu.ssh_host` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > SSH hosts > a host: the trailing cell, Alt+click, Alt+Enter (added 2026-10-10, D39) | `cmd.panel_tab.open` with `{ kind: terminal }` and that host's `profile`, `where: panel` | `home.plus_menu.ssh_host_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Browser: the row's body | `cmd.panel_tab.open` with `{ kind: browser }` (a blank browser), `where: tab` | `home.plus_menu.browser` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Browser: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: browser }` (a blank browser), `where: panel` | `home.plus_menu.browser_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Browser > a recent address: the row's body | `cmd.browser.open_workspace_preview`, `where: tab` | `home.plus_menu.browser_recent` | the browser event set; `workspace.layout_changed` only when a tab is added |
| "+" > Browser > a recent address: the trailing cell, Alt+click, Alt+Enter | `cmd.browser.open_workspace_preview`, `where: panel` | `home.plus_menu.browser_recent_new_panel` | the browser event set; `workspace.layout_changed` only when a tab is added |
| "+" > File... > one of the three recent files: the row's body | `cmd.file.open` with `mode: keep`, `where: tab` | `home.plus_menu.recent_file` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > File... > one of the three recent files: the trailing cell, Alt+click, Alt+Enter | `cmd.file.open` with `mode: keep`, `where: panel` | `home.plus_menu.recent_file_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Dashboard: the row's body | `cmd.panel_tab.open` with `{ kind: dashboard, board_id: home }`, opening or revealing `dashboard:home`, `where: tab` (amended 2026-10-10, DL-186: it read with no `board_id` (a new board), against UCC-200's L10 rule; New dashboard is its own sub-row below) | `home.plus_menu.dashboard` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Dashboard: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: dashboard, board_id: home }`, `where: panel` (amended 2026-10-10, DL-186, as the row above) | `home.plus_menu.dashboard_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Dashboard > a board (Home, Metrics, Monitoring, Agents, or one of this project's custom dashboards by name; amended 2026-10-10, DL-186): the row's body | `cmd.panel_tab.open` with `{ kind: dashboard, board_id }`, `where: tab` | `home.plus_menu.dashboard_board` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Dashboard > a board: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: dashboard, board_id }`, `where: panel` | `home.plus_menu.dashboard_board_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Dashboard > New dashboard: the row's body (added 2026-10-10, DL-186, D35) | `cmd.panel_tab.open` with `{ kind: dashboard }` and no `board_id`: a new, empty custom dashboard `dashboard:dash-<n>`, `where: tab` | `home.plus_menu.new_dashboard` | `workspace.layout_changed` |
| "+" > Dashboard > New dashboard: the trailing cell, Alt+click, Alt+Enter (added 2026-10-10, DL-186, D35) | `cmd.panel_tab.open` with `{ kind: dashboard }` and no `board_id`, `where: panel` | `home.plus_menu.new_dashboard_new_panel` | `workspace.layout_changed` |
| "+" > Plan or document... > a choice in its picker: the row's body | `cmd.nav.open_subject`, `where: tab` | `home.plus_menu.plan_or_document` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Plan or document... > a choice in its picker: the trailing cell, Alt+click, Alt+Enter | `cmd.nav.open_subject`, `where: panel` | `home.plus_menu.plan_or_document_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Artifact... > a choice in its picker: the row's body | `cmd.nav.open_subject` with the artifact subject, `where: tab` | `home.plus_menu.artifact` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Artifact... > a choice in its picker: the trailing cell, Alt+click, Alt+Enter | `cmd.nav.open_subject` with the artifact subject, `where: panel` | `home.plus_menu.artifact_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Output: the row's body | `cmd.panel_tab.open` with `{ kind: output }`, tab id `output`, `where: tab` | `home.plus_menu.output` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Output channel picker > switch channel | `ui.output.select_channel` with `channel`, view state of `output` | none | typed local action, no receipt, no event |
| Output channel picker > Open in new tab | `cmd.panel_tab.open` with `output:<channel>` | same `cmd.panel_tab.open` wiring (UCC-200) | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Output: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: output }`, tab id `output`, `where: panel` | `home.plus_menu.output_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Problems: the row's body | `cmd.panel_tab.open` with `{ kind: problems }`, `where: tab` | `home.plus_menu.problems` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Problems: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: problems }`, `where: panel` | `home.plus_menu.problems_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Ports: the row's body | `cmd.panel_tab.open` with `{ kind: ports }`, `where: tab` | `home.plus_menu.ports` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Ports: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: ports }`, `where: panel` | `home.plus_menu.ports_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Debug Console: the row's body | `cmd.panel_tab.open` with `{ kind: debug_console }`, opening or revealing the one tab `debug-console` (amended 2026-10-10, DL-187, D33), `where: tab` | `home.plus_menu.debug_console` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > Output, Problems, Ports, Debug Console > Debug Console: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: debug_console }`, `where: panel` | `home.plus_menu.debug_console_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| "+" > File... (the row's body); "+" > Plan or document... and Artifact... (opening the picker); "+" > the tool row (opening its submenu) | opens Quick Open, a picker or a submenu | none | view-local, dispatches nothing |
| "+" > File...: the trailing cell, Alt+click, Alt+Enter | opens Quick Open for a new panel; its Enter dispatches `cmd.file.open` with `mode: keep`, `where: panel` through `home.quick_open.open` | none | view-local, dispatches nothing |
| "+" > Split right | `cmd.workspace_layout.split` with `direction: right` | `home.plus_menu.split_right` | `workspace.layout_changed` |
| "+" > Split down | `cmd.workspace_layout.split` with `direction: down` | `home.plus_menu.split_down` | `workspace.layout_changed` |
| "+" > Reopen closed tab | `cmd.panel_tab.reopen_closed` | `home.plus_menu.reopen_closed` | `workspace.layout_changed` |
| Quick Open (Ctrl+P, or a File... row): Enter on a file; Alt+Enter as a new panel | `cmd.file.open` with `mode: keep` | `home.quick_open.open` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Terminal: the row's body | `cmd.panel_tab.open` with `{ kind: terminal }`, `where: tab` | `home.launcher.terminal` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Terminal: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: terminal }`, `where: panel` | `home.launcher.terminal_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Browser: the row's body | `cmd.panel_tab.open` with `{ kind: browser }`, `where: tab` | `home.launcher.browser` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Browser: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: browser }`, `where: panel` | `home.launcher.browser_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Dashboard: the row's body | `cmd.panel_tab.open` with `{ kind: dashboard, board_id: home }`, opening or revealing `dashboard:home`, `where: tab` (amended 2026-10-10, DL-186: it read a new board) | `home.launcher.dashboard` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Dashboard: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: dashboard, board_id: home }`, `where: panel` (amended 2026-10-10, DL-186, as the row above) | `home.launcher.dashboard_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Plan or document... > a choice in its picker: the row's body | `cmd.nav.open_subject`, `where: tab` | `home.launcher.plan_or_document` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Plan or document... > a choice in its picker: the trailing cell, Alt+click, Alt+Enter | `cmd.nav.open_subject`, `where: panel` | `home.launcher.plan_or_document_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Artifact... > a choice in its picker: the row's body | `cmd.nav.open_subject` with the artifact subject, `where: tab` | `home.launcher.artifact` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Artifact... > a choice in its picker: the trailing cell, Alt+click, Alt+Enter | `cmd.nav.open_subject` with the artifact subject, `where: panel` | `home.launcher.artifact_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Output: the row's body | `cmd.panel_tab.open` with `{ kind: output }`, tab id `output`, `where: tab` | `home.launcher.output` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Output: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: output }`, tab id `output`, `where: panel` | `home.launcher.output_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Problems: the row's body | `cmd.panel_tab.open` with `{ kind: problems }`, `where: tab` | `home.launcher.problems` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Problems: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: problems }`, `where: panel` | `home.launcher.problems_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Ports: the row's body | `cmd.panel_tab.open` with `{ kind: ports }`, `where: tab` | `home.launcher.ports` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Ports: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: ports }`, `where: panel` | `home.launcher.ports_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Debug Console: the row's body | `cmd.panel_tab.open` with `{ kind: debug_console }`, opening or revealing the one tab `debug-console` (amended 2026-10-10, DL-187, D33), `where: tab` | `home.launcher.debug_console` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Debug Console: the trailing cell, Alt+click, Alt+Enter | `cmd.panel_tab.open` with `{ kind: debug_console }`, `where: panel` | `home.launcher.debug_console_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Split right | `cmd.workspace_layout.split` with `direction: right` | `home.launcher.split_right` | `workspace.layout_changed` |
| Empty-panel launcher > Split down | `cmd.workspace_layout.split` with `direction: down` | `home.launcher.split_down` | `workspace.layout_changed` |
| Empty-panel launcher > Reopen closed tab | `cmd.panel_tab.reopen_closed` | `home.launcher.reopen_closed` | `workspace.layout_changed` |
| Empty-panel launcher > one of the five recent files | `cmd.file.open` with `mode: keep` | `home.launcher.recent_file` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Terminal's sub-row link: an installed shell (added 2026-10-10, D39; the launcher shows each row's sub-row as links, hidden in a panel under 360 px) | `cmd.panel_tab.open` with `{ kind: terminal, profile }`, `where: tab` | `home.launcher.terminal_shell` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > SSH hosts (opens its submenu from the row) > a host (added 2026-10-10, D39) | `cmd.panel_tab.open` with `{ kind: terminal }` and that host's `profile`, `where: tab` | `home.launcher.ssh_host` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Browser's sub-row link: a recent address (added 2026-10-10) | `cmd.browser.open_workspace_preview`, `where: tab` | `home.launcher.browser_recent` | the browser event set; `workspace.layout_changed` only when a tab is added |
| Empty-panel launcher > File...'s sub-row link: one of the three recent files (added 2026-10-10) | `cmd.file.open` with `mode: keep`, `where: tab` | `home.launcher.recent_file_link` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Dashboard's sub-row link: a board (added 2026-10-10, DL-186) | `cmd.panel_tab.open` with `{ kind: dashboard, board_id }`, `where: tab` | `home.launcher.dashboard_board` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Empty-panel launcher > Dashboard's sub-row link: New dashboard (added 2026-10-10, DL-186, D35) | `cmd.panel_tab.open` with `{ kind: dashboard }` and no `board_id`, `where: tab` | `home.launcher.new_dashboard` | `workspace.layout_changed` |
| Empty-panel launcher > File...; the hint line | opens Quick Open; the hint dispatches nothing | none | view-local, dispatches nothing |
| Empty-panel launcher > File...: the trailing cell, Alt+click, Alt+Enter | opens Quick Open for a new panel; its Enter dispatches `cmd.file.open` with `mode: keep`, `where: panel` through `home.quick_open.open` | none | view-local, dispatches nothing |

**Panels: grip, Move panel, dividers, panel menu, named layouts** (`Plans/FinalGUISpec.md#F3-630`, `#F3-502`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| A panel's corner grip: drag the whole panel | `cmd.workspace_layout.move_surface` with `target: { panel_id, edge }` or `{ centre_edge }` | `home.panel.grip` | `workspace.layout_changed` |
| Enter on a panel's grip | opens Move panel | none | view-local, dispatches nothing |
| Move panel > a side of another panel, or the centre's outer edge | `cmd.workspace_layout.move_surface` | `home.panel_menu.move_panel` | `workspace.layout_changed` |
| Move panel > Into another panel (as tabs) | `cmd.workspace_layout.move_surface` with `edge: center` | `home.panel_menu.move_into` | `workspace.layout_changed` |
| A divider: drag, or double click to even the two sides | `cmd.workspace_layout.resize_surface` with `split_id` and `sizes`, one commit on release | `home.panel.divider` | `workspace.layout_changed` |
| A focused divider: arrows 8 px, Shift+arrows 48 px, Home or End, Enter evens | `cmd.workspace_layout.resize_surface`, one commit per changed key press | `home.panel.divider_keys` | `workspace.layout_changed` |
| A divider drag that leaves a panel below half its minimum, or pulls a folded panel open | `cmd.workspace_layout.set_collapsed`, instead of a resize on that release | `home.panel.divider_collapse` | `workspace.layout_changed` |
| The panel menu (the options button at the end of a strip) | opens the panel menu | none | view-local, dispatches nothing |
| Panel menu > Split right | `cmd.workspace_layout.split` with `direction: right` | `home.panel_menu.split_right` | `workspace.layout_changed` |
| Panel menu > Split down | `cmd.workspace_layout.split` with `direction: down` | `home.panel_menu.split_down` | `workspace.layout_changed` |
| Panel menu > Maximize / Restore panels; Shift+Escape; Escape while focus is in a strip | `ui.workspace_layout.maximize` | none | typed local action, no receipt, no event |
| Panel menu > Collapse to tabs / Expand | `cmd.workspace_layout.set_collapsed` | `home.panel_menu.collapse` | `workspace.layout_changed` |
| Panel menu > Lock panel / Unlock panel | `cmd.workspace_layout.lock` | `home.panel_menu.lock` | `workspace.layout_changed` |
| Panel menu > Show all tabs in this panel | opens the "+N" list with every tab | none | view-local, dispatches nothing |
| Panel menu > Layouts > a named or saved layout | `cmd.workspace_layout.apply_named` | `home.panel_menu.apply_layout` | `workspace.layout_changed` |
| Panel menu > Layouts > Save this layout... (the prompt is view-local), then Save | `cmd.workspace_layout.save_named` | `home.panel_menu.save_layout` | `workspace.layout_changed` |
| Panel menu > Layouts > Restore home layout | `cmd.workspace_layout.reset` | `home.panel_menu.restore_home_layout` | `workspace.layout_changed` |
| Panel menu > Close other tabs | `cmd.panel_tab.close` with the panel's other unpinned tabs | `home.panel_menu.close_other_tabs` | `workspace.layout_changed` |
| Panel menu > Close panel | `cmd.workspace_layout.close_panel` | `home.panel_menu.close_panel` | `workspace.layout_changed` |
| Title bar > Home options menu (the trigger) | opens the menu | none | view-local, dispatches nothing |
| Home options menu > a named or saved layout | `cmd.workspace_layout.apply_named` | `home.more_options.apply_layout` | `workspace.layout_changed` |
| Home options menu > Save this layout..., then Save | `cmd.workspace_layout.save_named` | `home.more_options.save_layout` | `workspace.layout_changed` |
| Home options menu > Restore home layout | `cmd.workspace_layout.reset` | `home.more_options.reset_layout` | `workspace.layout_changed` |
| Settings > General & Appearance > Startup & Recovery > Restore home layout | `cmd.workspace_layout.reset` after one confirmation (its row is `general.startup.reset-home-layout`, `Plans/Settings_System.md#SSYS-050`) | `home.settings.reset_layout` | `workspace.layout_changed` |
| Home options menu > Run Onboarding Again (formerly Run setup wizard; amended 2026-10-17, DL-228) | `ui.onboarding.start` (UCC-106, WM-041) | none | typed local action, no receipt, no event |

**The chat column** (`Plans/FinalGUISpec.md#F3-637`, `Plans/UI_Command_Catalog.md#UCC-203`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Activity bar > Chat, on every page (amended 2026-10-10, DL-187, D40: it shows or hides the column without changing the page in front; a press that moves 4 px or more is the rail's reorder and toggles nothing) | `cmd.panel.switch` with `chat` | `home.chat.activity_toggle` | receipt, no event |
| Home options menu > Show the chat / Hide the chat | `cmd.panel.switch` with `chat` | `home.more_options.chat_visibility` | receipt, no event |
| The chat column's inner edge: drag | `cmd.workspace_layout.resize_surface` with `{ surface: chat, width }`, one commit on release | `home.resizer.chat` | `workspace.layout_changed` |
| The chat header menu > Pop out (desktop app) | `cmd.panel.undock` with `chat` | `home.chat.pop_out` | `panel.undocked` |
| Home options menu > Pop out the chat (desktop app) | `cmd.panel.undock` with `chat` | `home.more_options.chat_pop_out` | `panel.undocked` |
| The popped-out chat window > Dock back (return) | `cmd.panel.redock` with `chat` | `home.chat.dock_back` | `panel.redocked` |
| Home options menu > Dock the chat back | `cmd.panel.redock` with `chat` | `home.more_options.chat_dock_back` | `panel.redocked` |
| Home options menu > Keep the chat open in narrow windows | `ui.chat_column.keep_open` (amended 2026-10-10, DL-187: the planning thread's ruling under D4 makes it the chat's own preference, not a Settings row; it read: the Settings transaction pair over its SSYS-050 row) | none | typed local action, no receipt, no event |
| The chat header's menu > Keep the chat open in narrow windows (added 2026-10-10, DL-187) | `ui.chat_column.keep_open` | none | typed local action, no receipt, no event |
| The History list's pin (5.6 Pro History flyout) | `ui.chat_column.pin_history` with `history_pinned` | none | typed local action (view state); the v2 chat column's `history_pinned` is saved as view state in the v2 record's chat column, with no `workspace.layout_changed` event, revision advance or receipt, like `ui.workspace_layout.maximize` |
| The chat's 32 px edge strip in a narrow window: opening the chat from it | nothing: a narrow-ladder state, never saved (F3-636) | none | none |

Amended 2026-10-10 (DL-187, D32): a popped-out chat lasts only while the app runs. Its pop-out is never saved, so after a restart the chat starts in its column and nothing dispatches `cmd.panel.redock` at start; a stored Chat Layout value (`general.visual.chat-layout-mode`, retired) never pops it out (`Plans/Settings_System.md#SSYS-050`).

**The narrow switcher** (`Plans/FinalGUISpec.md#F3-636`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| The panel switcher ("2/3") in the one-column strip: choosing a panel, or its previous and next | `ui.workspace_layout.focus_panel` | none | typed local action, no receipt, no event |
| "New panel", trailing cells and splits while the centre is one column | the same rows as above; the item opens in the next panel of the switcher and the announcement says so; nothing new is created | none | as the row it came from |

**The dashboard tab** (`Plans/FinalGUISpec.md#F3-638`; `Plans/UI_Command_Catalog.md#UCC-200`'s Dashboard tab controls). Added 2026-10-10 (DL-186; D10 P1 to P13, D35; lead rulings F1, F2 and F7). Every dashboard tab is its own board on the Usage board engine; widget commands name the board in their existing `room` field and emit no `workspace.layout_changed` (a board's widgets are not the Home layout); opening the Add widget list, the Board menu, Start from, a submenu, a name prompt or a confirm dispatches nothing.

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Header row > Add widget; the empty board's Add widget | opens the "Find a widget" list | none | view-local, dispatches nothing |
| Add widget list > a widget | `cmd.widget.add` with the board in `room` and the `widget_id` | `home.dashboard_tab.add_widget` | receipt, no event |
| Header row > Board | opens the Board menu | none | view-local, dispatches nothing |
| Header row > Maximize / Restore | `ui.workspace_layout.maximize` | none | typed local action, no receipt, no event |
| Board > Dashboards > a dashboard | `cmd.panel_tab.open` with `{ kind: dashboard, board_id }` | `home.dashboard_tab.open_dashboard` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Board > Dashboards > New dashboard | `cmd.panel_tab.open` with `{ kind: dashboard }` and no `board_id`: a new, empty custom dashboard | `home.dashboard_tab.new_dashboard` | `workspace.layout_changed` |
| Board > This dashboard > Range > a range; Scope > a scope | `ui.widget_board.set_view` (lead ruling F1) | none | typed local action, no receipt, no event |
| Board > This dashboard > Start from > a set; the empty board's Start from... > a set | `cmd.widget.reset_layout` with `{ scope: room, room: <board_id>, set_id }` | `home.dashboard_tab.start_from` | receipt, no event |
| Board > This dashboard > Save as preset...; Start from > Your presets > Save this dashboard as a preset..., then Save | `ui.widget_preset.save` (lead ruling F2) | none | typed local action, no receipt, no event |
| Start from > Your presets > Rename or delete presets > a preset > Start from this preset | `cmd.widget.reset_layout` with `set_id: user:<preset_id>` | `home.dashboard_tab.preset_start_from` | receipt, no event |
| ... > Rename preset..., then Rename | `ui.widget_preset.rename` | none | typed local action, no receipt, no event |
| ... > Delete preset..., then Delete preset; Keep it | `ui.widget_preset.delete`; Keep it dispatches nothing | none | typed local action, no receipt, no event |
| Board > This dashboard > Tidy | one `cmd.widget.move` carrying `arrange { mode: tidy, detail: diagnostics }` (`Plans/Widget_System.md#WS-019`) | `home.dashboard_tab.tidy` | receipt, no event |
| Board > This dashboard > Reset widgets | `cmd.widget.reset_layout` with `{ scope: room, room: <board_id> }` and no `set_id` | `home.dashboard_tab.reset_widgets` | receipt, no event |
| Board > Live > Live readings | the Usage page's one Live / Paused choice (`Plans/usage-feature.md#UF-107`) | none | view_only, as the PM7 table's Live / Paused row |
| Board > Rename dashboard... (custom dashboards only), then Rename | `cmd.panel_tab.rename` on that dashboard's tab with the name | `home.dashboard_tab.rename_dashboard` | `workspace.layout_changed` |
| Board > Delete dashboard... (custom dashboards only), then Delete dashboard; Keep it | `cmd.panel_tab.close` on that tab, after which its board, quarantine and name are forgotten (`Plans/Widget_System.md#WS-030`); Keep it dispatches nothing | `home.dashboard_tab.delete_dashboard` | `workspace.layout_changed` |
| The Undo notice after Start from > Undo; Escape | Undo: one `cmd.widget.reset_layout` with `{ scope: room, room: <board_id>, restore_revision }`, the board's committed layout revision just before that Start from, only while the notice is up (8 s, held on pointer or focus), never with `set_id`, refused with a disabled reason when that revision is no longer the board's previous one; Escape dismisses the notice (amended 2026-10-10, lead ruling; it read: Undo: no id yet, open for the lead's ruling (the concept writes the board's earlier record back with no command); Escape dismisses the notice) | `home.dashboard_tab.undo_start_from` (added 2026-10-10, lead ruling; it read: none) | receipt, no event; Escape dispatches nothing (amended 2026-10-10, lead ruling; it read: not certified until ruled; Escape dispatches nothing) |
| A widget card's gestures, size picker, card menu and gear | the Usage board's own `cmd.widget.*` rows, naming the board in `room` | the `catalog.widget_*` entries | receipt, no event |
| A widget card > Details | the Usage page opens at that widget's room with its inspector (P8) | none | view state: a page change and the Usage page's own inspector, no command |
| Agents > Show > a filter | that tab's own view state (lead ruling F7) | none | view-local, dispatches nothing |
| Agents > an agent's card; Alt+click | `cmd.agents.open_thread` as a kept transcript tab; Alt+click with `where: panel` | `home.dashboard_tab.agent_card` | `workspace.layout_changed` when a tab is added; none on a reveal |

A custom dashboard leaving the reopen list is forgotten by storage housekeeping that dispatches nothing (WS-030). In a panel whose usual kind is the dashboard, Ctrl+T (`home.keys.new_tab`) and a split make a new custom dashboard.

**Tool tabs** (`Plans/FinalGUISpec.md#F3-635`, `#F3-490`). Added 2026-10-10 (DL-187, D33; lead ruling F6).

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| The Debug Console's session sub-tabs in its header row: a click; Left, Right, Home, End, Enter or Space | nothing: the session shown is view state of the one `debug-console` tab | none | view-local, dispatches nothing |

**Keys** (`Plans/FinalGUISpec.md#F3-635`, `Plans/UI_Command_Catalog.md#UCC-200`). In a web browser the four chords the browser owns are answered as Alt+T, Alt+W, Alt+Shift+T and Alt+\`, and every label shows the key that works where the app runs. The shell keeps Ctrl+1..9 and Ctrl+K: there are no Ctrl+K chords, and no bare letter or digit is a panel key.

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Ctrl+T (web client Alt+T) | `cmd.panel_tab.open`, a new tab of the panel's usual kind | `home.keys.new_tab` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+W (web client Alt+W) | `cmd.panel_tab.close` with the focused tab | `home.keys.close_tab` | `workspace.layout_changed` |
| Ctrl+Shift+T (web client Alt+Shift+T) | `cmd.panel_tab.reopen_closed` | `home.keys.reopen_closed` | `workspace.layout_changed` |
| Ctrl+Shift+\` | `cmd.panel_tab.open` with `{ kind: terminal }` | `home.keys.new_terminal` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+Shift+B | `cmd.panel_tab.open` with `{ kind: browser }` | `home.keys.new_browser` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+Shift+PgUp / Ctrl+Shift+PgDn | `cmd.panel_tab.move` one step left or right | `home.keys.move_tab` | `workspace.layout_changed` |
| Alt+Shift+arrows | `cmd.panel_tab.move` to the panel in that direction, or a split that way when there is none and it fits | `home.keys.move_tab_to_panel` | `workspace.layout_changed` |
| Ctrl+\ | `cmd.workspace_layout.split` with `direction: right` | `home.keys.split_right` | `workspace.layout_changed` |
| Ctrl+Shift+\ | `cmd.workspace_layout.split` with `direction: down` | `home.keys.split_down` | `workspace.layout_changed` |
| Ctrl+P; Ctrl+Shift+A; Ctrl+Shift+Space; Shift+F10 on a tab; Enter on a grip | open Quick Open, the every-tab list, the "+" menu, the tab menu, Move panel | none | view-local, dispatches nothing |
| Ctrl+Tab, Ctrl+PgDn / PgUp, Alt+1..9 | `ui.panel_tab.activate` | none | typed local action, no receipt, no event |
| Alt+arrows; Alt+Shift+1..9 | `ui.workspace_layout.focus_panel` | none | typed local action, no receipt, no event |
| Shift+Escape | `ui.workspace_layout.maximize` | none | typed local action, no receipt, no event |
| F6 / Shift+F6 (rail, panels, chat) | keyboard focus movement owned by FinalGUISpec's keyboard rules; no action id | none | none |
| Tab to a divider, then the divider keys | see `home.panel.divider_keys` above | none | as that row |

### WM-090 - Home Panels Wiring

```yaml
plan_unit_id: WM-090
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Every Home control of the universal panel system (DL-180) has exactly one wiring row: a production
  entry in Plans/Wiring_Matrix.production.json when it dispatches a command, otherwise a typed local action
  or a view-local disposition with no entry, as this addendum''s tables list them. The tab strip, the tab menu,
  the "+" menu with each row''s body (where tab) and its trailing cell, Alt+click or Alt+Enter (where panel),
  Quick Open, the empty-panel launcher, the "+N" list and the every-tab list, the panel grip and Move panel,
  dividers with their keys, the panel menu, the named layouts and Restore home layout, the title bar''s Home
  options menu, the chat column (show and hide, width, Pop out, Dock back, keep open in narrow windows), the
  narrow switcher and the keyboard map with its web-client mapping are covered. Tabs commit through cmd.panel_tab.open,
  cmd.panel_tab.close, cmd.panel_tab.move and the rest of the cmd.panel_tab.* family, and panels through cmd.workspace_layout.split,
  cmd.workspace_layout.move_surface, cmd.workspace_layout.resize_surface, cmd.workspace_layout.set_collapsed,
  cmd.workspace_layout.reset and the rest of the cmd.workspace_layout.* family (UCC-200). Commits run the gesture
  transaction of UIW-012: previews, menus, lists and hovering dispatch nothing, a changed release dispatches
  one command, a cancelled or unchanged gesture restores the earlier picture with no dispatch, and a failed
  commit rolls back. Every committed structural change emits the one existing event workspace.layout_changed
  with its v2 payload (CV-361) and writes pm.home_workspace_layout.v2 once (SP-330); an open that only reveals
  a tab emits nothing; cmd.panel.switch is receipt only; cmd.panel.undock and cmd.panel.redock emit panel.undocked
  and panel.redocked for the chat only. ui.panel_tab.activate, ui.workspace_layout.maximize and ui.workspace_layout.focus_panel
  are typed local actions with no entry. Fifty-one home.* entries of the fixed-zone model retire and are recorded
  in the reconciliation file; five are rebuilt on the v2 model. ui.chat_column.pin_history is a typed local
  action (view state); its value is the v2 record''s chat column history_pinned, saved as view state in the
  v2 record''s chat column, with no workspace.layout_changed event, revision advance or receipt, like ui.workspace_layout.maximize.
  It has no production entry, like the other typed local actions. Output opens or reveals `output`. The channel
  picker switches its channel with `ui.output.select_channel`, a typed local action with no production entry,
  receipt or event. "Open in new tab" uses `cmd.panel_tab.open` with `output:<channel>`; it emits workspace.layout_changed
  only when it adds a tab (UCC-200, F3-635). Amended 2026-10-10 (DL-186, DL-187; lead rulings F1, F2, F6 and
  F7): the census grows by the answers of 2026-10-10, with 21 new home.* entries (129 in all; amended 2026-10-10,
  lead ruling, for the Undo after Start from; it read: with 20 new home.* entries (128 in all)). The "+" menu''s
  SSH hosts row and New dashboard, and the empty-panel launcher''s sub-row links, each have an entry; the "+"
  menu''s and the launcher''s Dashboard row bodies open or reveal dashboard:home; the Terminal rows list installed
  shells; the Debug Console rows open or reveal the one debug-console tab, whose session sub-tab dispatches
  nothing. A dashboard tab''s command-bearing controls have home.dashboard_tab.* entries: Add widget (cmd.widget.add),
  a dashboard and New dashboard in its Board menu (cmd.panel_tab.open), Start from and Start from this preset
  (cmd.widget.reset_layout with set_id), Tidy (cmd.widget.move with arrange), Reset widgets (cmd.widget.reset_layout),
  Rename dashboard... (cmd.panel_tab.rename), Delete dashboard... (cmd.panel_tab.close, after its confirm),
  the Undo after Start from (cmd.widget.reset_layout with restore_revision; added 2026-10-10, lead ruling)
  and an Agents card (cmd.agents.open_thread); the widget commands name the board in their existing room field
  and emit no workspace.layout_changed. Range and Scope (ui.widget_board.set_view) and the preset save, rename
  and delete (ui.widget_preset.*) are typed local actions with no entry; Live readings is the Usage page''s
  view_only Live / Paused; the Undo in the notice that follows Start from is home.dashboard_tab.undo_start_from,
  one cmd.widget.reset_layout with { scope: room, room: <board_id>, restore_revision } while the notice is
  up, never with set_id, refused without dispatch and disabled with a reason when any other board change was
  committed since, excluding the preset hold''s settling resizes, with a receipt and no event (amended 2026-10-10,
  lead ruling; it read: the Undo after Start from has no entry until the lead rules). The rail''s Chat entry
  dispatches cmd.panel.switch on every page; Keep the chat open in narrow windows, in the Home options menu
  and the chat header''s menu, is the typed local action ui.chat_column.keep_open with no entry; the chat''s
  pop-out is never saved. The same dashboard Undo notice and existing Undo route serve Start from and a Reset
  widgets that changed anything: one cmd.widget.reset_layout { scope: ''room'', room: <board_id>, restore_revision
  }, one receipt and no workspace.layout_changed, never set_id with restore_revision. The revision and its
  envelope are captured before that operation and written back and read by the board owner after acceptance.
  Any other committed board change disables Undo without dispatch, except the preset hold''s settling resizes;
  eligibility is rechecked while the notice is up on commit, pointer or focus entering and click (WS-030, F3-638).
  The census includes F3-632''s Back and equivalent level-navigation keys in + pickers, launcher pickers, Move
  panel, Layouts, Move to panel, Show all tabs and kind submenus. They resolve to ui.panel_tab.picker_back,
  a typed local navigation action with no production entry, Settings write, receipt or event; final row selection
  alone uses its existing command. F3-647 owns drawing, F3-635 keys, and the exact controls are listed in pm7_control_bindings.json.


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Binds every visible control of the universal panels, the chat column and the Home
  keys to exactly one command or typed local action.
split_recommended: false
depends_on:
- DL-180
- DL-186
- DL-187
- UCC-200
- UCC-202
- UCC-203
- CS-100
- CS-101
- F3-630
- F3-631
- F3-632
- F3-633
- F3-634
- F3-635
- F3-636
- F3-637
- F3-638
- F3-502
- CV-360
- CV-361
- SP-330
- UIW-012
- UIW-040
- UIW-041
- WM-045
unblocks:
- ATS-075
acceptance_criteria:
- Every control in the Home tables maps to exactly one production entry, typed local action or view-local disposition,
  and every home.* production entry appears in the tables.
- No production entry exists for ui.panel_tab.activate, ui.workspace_layout.maximize, ui.workspace_layout.focus_panel,
  a menu or list opening, a hover or a drag preview.
- Every entry of a cmd.panel_tab.* or cmd.workspace_layout.* command declares exactly workspace.layout_changed;
  every cmd.panel_tab.open and open-route entry declares workspace.layout_changed for an added tab and nothing
  for a reveal.
- No production entry names editor_panel_1 to editor_panel_4, a dock host, the floating host, a terminal section,
  a workgroup, Collapse Bottom Terminal or a chat grab.
- In the web client the four browser-owned chords are answered as Alt+T, Alt+W, Alt+Shift+T and Alt+`, and
  the key entries say so.
- All rows sharing a command name one handler.
- Output opens or reveals output; its picker switch is ui.output.select_channel without a production entry,
  and Open in new tab dispatches cmd.panel_tab.open with output:<channel>.
- 'Every dashboard tab control in the dashboard tab table maps to its one entry, typed local action or view-local
  disposition, the Undo after Start from to home.dashboard_tab.undo_start_from (cmd.widget.reset_layout with
  restore_revision and no set_id; amended 2026-10-10, lead ruling; it read: except the Undo after Start from,
  which waits for the lead''s ruling); the home.dashboard_tab.* entries of a cmd.widget.* command declare no
  event and those of a cmd.panel_tab.* or cmd.agents.open_thread command declare workspace.layout_changed.'
- The "+" menu's and the launcher's Dashboard row bodies open or reveal dashboard:home, New dashboard makes
  a custom dashboard, and every launcher sub-row link dispatches what its menu sub-row dispatches, as a new
  tab in this panel.
- The rail's Chat entry dispatches cmd.panel.switch on every page; Keep the chat open in narrow windows and
  the Debug Console's session sub-tab have no production entry and no Settings transaction.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json (superseded fixed-model Home reconciliation;
  control_census.retired_rows_2026_10_09 retains the retired rows)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-2.md,
  SHA-256 1eecc96b03a1a774f52d06420c913553d5f5d1917e1bd5705e2f6e0bbc11fad6 (D31)
- Plans/Decision_Log.md#DL-180
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md (SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-CONTRACT-v1-778c8494e6.md
  (SHA-256 aa16fc080f44f6824b0ef32a2b568bfcae81277b6962caaba1b441015d68dae9; sections 6 to 9 and 13; concept
  lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-NUMBERS-407e6fb6fe.md
  (SHA-256 019721f5215d95c80b999d5b61e1ee4bf79b29afc5b229a12bccde6f738c5162; the "+" menu, Commands and keys;
  concept lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md (SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8;
  section 6.2 items 2, 7 and 10)
- Plans/Decision_Log.md#DL-186
- Plans/Decision_Log.md#DL-187
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-3.md,
  SHA-256 ecd18c2f2d8ac8f714f9578170d321584fb871e3d19601a68061898ffd6759a9 (D32, D33, D35, D39, D40)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/panels-NUMBERS-339203bd76.md,
  SHA-256 2e2c2a95819842cd5cbcc108ed302460ddea3ed0a98be7dfe4f1b78507660ce6 (the "+" menu's shells and SSH hosts,
  the launcher links, the Debug Console sub-tabs, the rail's Chat entry; concept lineage only)
- 'The panels thread''s build facts, pm-mail 1010221905-e13e and 1010223444-a10e (2026-10-10): set_id, presets,
  rename and delete through the tab commands'
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/small-round/panels-CONTRACT-2926ad987e.md,
  SHA-256 c579d0dfef41fd1fc7327d14c2adb9e2b101c24b216ff64a9db5fc19895ad989 (small-round concept lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/small-round/panels-NUMBERS-51c316e18b.md,
  SHA-256 a9c42b88e5cb50706ff1716a254cb68e026a538bb7a0c840905779a9a482cff2 (small-round concept lineage only)
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- home.dashboard_tab.start_from
- home.dashboard_tab.undo_start_from
- restore_revision
- home.plus_menu.new_dashboard
- home.plus_menu.ssh_host
- ui.chat_column.keep_open
- Open in new tab
- output:<channel>
- output
- ui.output.select_channel
- cmd.panel_tab.open
- cmd.panel_tab.close
- cmd.panel_tab.move
- cmd.workspace_layout.split
- cmd.workspace_layout.move_surface
- cmd.workspace_layout.resize_surface
- cmd.workspace_layout.set_collapsed
- cmd.workspace_layout.reset
- ui.panel_tab.activate
- ui.workspace_layout.maximize
- ui.workspace_layout.focus_panel
- workspace.layout_changed
- pm.home_workspace_layout.v2
negative_constraints:
- Do not add a production entry for a typed local action, a menu or list opening, a hover or a drag preview.
- Do not wire a chat move, dock or in-window float, or a pop-out of any panel, tab or dashboard.
- Do not emit workspace.layout_changed for a reveal, a cancelled or unchanged gesture, or a failed commit.
- Do not use Ctrl+1..9, a Ctrl+K chord, or a bare letter or digit as a panel key.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
compatibility_only_notes:
- cmd.workspace_layout.size_surface still normalizes to cmd.workspace_layout.resize_surface and has no entry.
stale_retired_dispositions:
- 'Amended 2026-10-10 (D31, DL-180): Output uses one tab with its channel as view state; only an explicit channel
  split-off uses output:<channel>.'
- 'Amended 2026-10-10 (lead ruling L9): The History pin is wired as ui.chat_column.pin_history with no production
  entry.'
- 'Amended 2026-10-10 (lead ruling L9, corrected to view state with no event): The History pin is saved as
  view state with no workspace.layout_changed event; it is no longer committed with chat_column_changed (CV-361
  binds chat_column_changed to a width drag only).'
- 'Retired 2026-10-09 (DL-180): 51 home.* entries of the fixed-zone model; the list is control_census.retired_rows_2026_10_09
  in Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json.'
- 'Amended 2026-10-10 (DL-186; D35; lead rulings F1, F2 and F7): 14 home.* entries added for the dashboard
  tab''s controls, New dashboard and the launcher''s dashboard links; the Dashboard row bodies open or reveal
  dashboard:home; range, scope and presets are typed local actions without entries.'
- 'Amended 2026-10-10 (DL-187; D32, D33, D39, D40): 6 home.* entries added for SSH hosts and the launcher''s
  sub-row links (shells, a host, a recent address, a recent file); installed shells in the Terminal rows; one
  debug-console tab whose sub-tab dispatches nothing; the rail''s Chat entry on every page; Keep the chat open
  in narrow windows is ui.chat_column.keep_open, no longer a Settings transaction; the pop-out is never saved.'
- 'Amended 2026-10-10 (lead ruling on the Undo after Start from): 1 home.* entry added, home.dashboard_tab.undo_start_from
  for cmd.widget.reset_layout with restore_revision (129 home.* entries); the Undo is no longer an open item.'
- 'Amended 2026-10-11 (wave 2, panels NUMBERS 51c316e18b): The existing dashboard Undo restores the captured
  revision after Start from or a changed Reset with the same command and guard.'
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/Decision_Log.md#DL-186, ContractName:Plans/Decision_Log.md#DL-187, ContractName:Plans/UI_Command_Catalog.md#UCC-200, ContractName:Plans/UI_Command_Catalog.md#UCC-203, ContractName:Plans/FinalGUISpec.md#F3-630, ContractName:Plans/FinalGUISpec.md#F3-638, ContractName:Plans/Contracts_V0.md#CV-361, ContractName:Plans/UI_Wiring_Rules.md#UIW-040

### Terminal tab controls and their wiring

A terminal is one tab kind with one session per tab (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`). Its tab is moved, closed, renamed and pinned by the Home rows above like every tab; the rows below are the controls inside the tab, as `Plans/FinalGUISpec.md#F3-640` to `#F3-646` draw them and `Plans/UI_Command_Catalog.md#UCC-201` registers them. Terminal session commands emit no event and no `workspace.layout_changed`; the agent commands' receipts carry the fields of `Plans/Contracts_V0.md#CV-362`. A focused terminal keeps the shell's keys and gives back to the host the keys of the revised terminal SPEC's section 3 (UCC-201); `ui.terminal.*` actions have no production entry.

**Header row** (`Plans/FinalGUISpec.md#F3-640`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Find (Ctrl+Shift+F, Cmd+F) | `ui.terminal.find` | none | typed local action, no receipt, no event |
| Split (Ctrl+Shift+5, Cmd+D) | `cmd.workspace_layout.split` with `{ kind: terminal, profile, cwd }`, `direction: auto` | `terminal.header.split` | `workspace.layout_changed` |
| Maximize / Restore | `ui.workspace_layout.maximize` | none | typed local action, no receipt, no event |
| More (the ⋮ menu) | opens the More menu | none | view-local, dispatches nothing |

**More menu**, in SPEC section 2's order

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| New terminal > an installed shell, or SSH hosts > a host (amended 2026-10-10, DL-187, D39: every installed shell, then after a hairline an SSH hosts submenu) | `cmd.panel_tab.open` with `{ kind: terminal, profile }`, `where: tab` | `terminal.more.new_terminal` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Split down | `cmd.workspace_layout.split` with the terminal spec, `direction: down` | `terminal.more.split_down` | `workspace.layout_changed` |
| Appearance... | opens the Customize screen (F3-650) | none | view-local, dispatches nothing |
| Text size > Bigger, Smaller, Reset (Ctrl+=, Ctrl+-, Ctrl+0) | `ui.terminal.zoom` | none | typed local action, no receipt, no event |
| Copy mode (Ctrl+Shift+X) | `ui.terminal.copy_mode` | none | typed local action, no receipt, no event |
| Quick select (Ctrl+Shift+E) | `ui.terminal.quick_select` | none | typed local action, no receipt, no event |
| Select all (Cmd+A on macOS) | `ui.terminal.select_all` | none | typed local action, no receipt, no event |
| Clear (Ctrl+Shift+K, Cmd+K) | `cmd.terminal.clear` | `terminal.more.clear` | receipt, no event |
| Clear scrollback | `cmd.terminal.clear_scrollback` | `terminal.more.clear_scrollback` | receipt, no event |
| Plain-text buffer (Alt+F2) | `ui.terminal.a11y_buffer` | none | typed local action, no receipt, no event |
| Agent input > Ask each time | nothing: a state row | none | none |
| Agent input > an agent allowed in this terminal | `cmd.terminal.revoke_agent_input` | `terminal.more.revoke_agent_input` | receipt, no event |
| Mute notifications (a check, between Agent input and Send signal; absent where the platform has no system notifications; added 2026-10-10, DL-187, D38) | `ui.terminal.mute_notifications` (lead ruling F5) | none | typed local action, no receipt, no event; that tab's own state, saved with the tab |
| Send signal > Interrupt (SIGINT) | `cmd.terminal.interrupt` | `terminal.more.signal_interrupt` | receipt, no event |
| Send signal > Terminate (SIGTERM) | `cmd.terminal.send_signal` with `SIGTERM` | `terminal.more.signal_terminate` | receipt, no event |
| Send signal > Kill (SIGKILL) | `cmd.terminal.send_signal` with `SIGKILL` | `terminal.more.signal_kill` | receipt, no event |
| Restart session | `cmd.terminal.restart_replace` | `terminal.more.restart_session` | receipt, no event |

**Context menu** (right click; Shift+right click while a program reports the mouse) **and command-mark menu** (a click on a gutter glyph)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Context menu > Open in editor (on a file reference) | `cmd.file.open` with the path, line and column | `terminal.context.open_in_editor` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Context menu > Open link (on a URL) | `cmd.browser.open_workspace_preview` | `terminal.context.open_link` | the browser event set; `workspace.layout_changed` only when a tab is added |
| Context menu > Copy path, Copy link, Copy (Ctrl+Shift+C, Cmd+C) | `ui.terminal.copy` | none | typed local action, no receipt, no event |
| Context menu > Paste (Ctrl+Shift+V, Cmd+V) | `ui.terminal.paste`, through the same input path and guard as typing | none | typed local action, no receipt, no event |
| Context menu > Select all; Find | `ui.terminal.select_all`; `ui.terminal.find` | none | typed local action, no receipt, no event |
| Context menu > Clear | `cmd.terminal.clear` | `terminal.context.clear` | receipt, no event |
| Command-mark menu > its header row (command, state, duration, who typed it) | nothing | none | none |
| Command-mark menu > Copy command; Copy output; Select output | `ui.terminal.mark.copy_command`; `ui.terminal.mark.copy_output`; `ui.terminal.mark.select_output` | none | typed local action, no receipt, no event |
| Command-mark menu > Rerun | `ui.terminal.mark.rerun`, which dispatches `cmd.terminal.rerun` | `terminal.mark_menu.rerun` | receipt, no event |
| Command-mark menu > Insert command (without Enter) | `ui.terminal.mark.insert`, which would dispatch the DL-035 candidate `cmd.terminal.insert_command`; disabled with `command_not_registered` until UCC-160 admits it | none | no row while the candidate is excluded |
| Command-mark menu > Open output in an editor tab | `ui.terminal.mark.open_output`, which dispatches `cmd.panel_tab.open` with an editor buffer, `mode: keep` | `terminal.mark_menu.open_output` | `workspace.layout_changed` when a tab is added; none on a reveal |
| The sticky command header: a click; Ctrl+Up / Ctrl+Down | `ui.terminal.jump_to_command` | none | typed local action, no receipt, no event |
| Scrolling: Shift+PageUp / Shift+PageDown, Ctrl+Shift+Home / Ctrl+Shift+End, the wheel and the scrollbar | nothing: view-local scrolling | none | view-local, dispatches nothing |

**Find, copy mode, quick select and links** (`Plans/FinalGUISpec.md#F3-641`; revised SPEC section 3)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| The find bar: Enter (previous), Shift+Enter (next), Alt+C, Alt+W, Alt+R, Esc | inside `ui.terminal.find` | none | typed local action, no receipt, no event |
| Copy mode's own keys (h j k l, w b e, v, V, Ctrl+V, y or Enter, /, Esc or q) | inside `ui.terminal.copy_mode` | none | typed local action, no receipt, no event |
| Quick select: a hint (copies); Shift+hint (inserts at the prompt) | inside `ui.terminal.quick_select` | none | typed local action, no receipt, no event |
| Quick select: Alt+hint on a path | `cmd.file.open` | `terminal.quick_select.open_file` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Quick select: Alt+hint on a URL | `cmd.browser.open_workspace_preview` | `terminal.quick_select.open_url` | the browser event set; `workspace.layout_changed` only when a tab is added |
| A plain click on a link | nothing: it selects text, as in every terminal | none | none |
| Ctrl+click (Cmd+click) on a file reference | `cmd.file.open` with `mode: preview` | `terminal.link.open_preview` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+double-click on a file reference | `cmd.file.open` with `mode: keep` | `terminal.link.open_keep` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+Alt+click on a file reference | `cmd.file.open` with `where: panel` | `terminal.link.open_new_panel` | `workspace.layout_changed` when a tab is added; none on a reveal |
| Ctrl+click (Cmd+click) on a URL | `cmd.browser.open_workspace_preview` (a Browser tab) | `terminal.link.open_url` | the browser event set; `workspace.layout_changed` only when a tab is added |

**Notice rows: agents, an ended session, closing a running terminal, restore and images** (`Plans/FinalGUISpec.md#F3-640`, `#F3-645`, `#F3-646`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| Driving row > Take over | `cmd.terminal.take_over` | `terminal.agent_row.take_over` | receipt, no event |
| Driving row > Interrupt | `cmd.terminal.interrupt` | `terminal.agent_row.interrupt` | receipt, no event |
| Driving row > Stop | `cmd.terminal.stop_agent` | `terminal.agent_row.stop` | receipt, no event |
| Any keystroke from the person in a terminal an agent is driving | `cmd.terminal.take_over` with `origin: keystroke` | `terminal.screen.keystroke_take_over` | receipt, no event |
| Paused row > Hand back | `cmd.terminal.hand_back` | `terminal.agent_row.hand_back` | receipt, no event |
| Paused row > Stop <agent> | `cmd.terminal.stop_agent` | `terminal.agent_row.stop_paused` | receipt, no event |
| Permission row > Allow once | `cmd.terminal.allow_agent_input` with `grant: once` | `terminal.agent_row.allow_once` | receipt, no event |
| Permission row > Allow in this terminal | `cmd.terminal.allow_agent_input` with `grant: this_terminal` | `terminal.agent_row.allow_in_this_terminal` | receipt, no event |
| Permission row > Deny | `cmd.terminal.deny_agent_input` | `terminal.agent_row.deny` | receipt, no event |
| Secret input row > Type it | `ui.panel_tab.activate` with `focus: true` on this terminal | none | typed local action, no receipt, no event |
| Session ended row > Restart | `cmd.terminal.restart_replace` | `terminal.ended_row.restart` | receipt, no event |
| Enter in an ended terminal | `cmd.terminal.restart_replace` | `terminal.ended_row.enter_restarts` | receipt, no event |
| Session ended row > Close tab | `cmd.panel_tab.close` | `terminal.ended_row.close_tab` | `workspace.layout_changed` |
| Closing a running terminal: "Close this terminal? <process> is still running and will be stopped." > Close terminal | `cmd.panel_tab.close`, the confirmed two-step close that ends the session | `terminal.close_row.close_terminal` | `workspace.layout_changed` |
| The same row > Keep it open | nothing: the close is cancelled | none | none |
| The restored notice and the could-not-load-scrollback notice | nothing: text only; no control dispatches | none | none |
| The tab's menu > Mute notifications, the terminal kind's row after a hairline (added 2026-10-10, DL-187, D38) | `ui.terminal.mute_notifications` | none | typed local action, no receipt, no event |
| A system notification a program raised (OSC 9, OSC 777 `notify`, OSC 99) while Puppet Master is in the background: a click (added 2026-10-10, DL-187, D38) | brings the app and that terminal forward: `ui.panel_tab.activate` with `focus: true` | none | typed local action, no receipt, no event |
| The notification permission notice (where the platform asks, once, after a notification arrived) > Allow; Mute this terminal; Not now (added 2026-10-10, DL-187, D38) | Allow asks the platform's own permission; Mute this terminal is `ui.terminal.mute_notifications`; Not now dispatches nothing | none | no command, receipt or event |
| An image a limit, a quota or a transfer rule refuses | nothing: the image is not drawn and the program receives SMPFS-181's fixed reply; no notice control exists | none | none |

**Customize screen (F3-650)** (`Plans/FinalGUISpec.md#F3-642`, `#F3-643`)

| Control | Dispatch | Production entry | Effect |
|---|---|---|---|
| This terminal / All terminals switch; scheme search; hovering a scheme (a live preview that Escape reverts); Close | nothing | none | view-local, dispatches nothing |
| Any field with This terminal selected | `cmd.terminal.appearance.set` with `panel_tab_id` and the changed fields | `terminal.appearance.field` | receipt, no event |
| Any field with All terminals selected | `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply` over SSYS-051's rows | none | the existing `catalog.settings_transaction_preview` and `catalog.settings_transaction_apply` rows; receipt, no event |
| Import scheme... | `cmd.terminal.appearance.import_scheme` | `terminal.appearance.import_scheme` | receipt, no event |
| Background image > Choose... | a file picker (view-local); the chosen image is written like any field | none | as the field row |
| Degauss (Retro) | `ui.terminal.degauss` | none | typed local action, no receipt, no event |

### WM-091 - Terminal Tab Wiring

```yaml
plan_unit_id: WM-091
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Every control inside a terminal tab (DL-181) has exactly one wiring row as this addendum's terminal
  tables list them: the header row (Find, Split, Maximize or Restore, More), every More menu leaf, the
  screen's context menu, the command-mark menu, find, copy mode, quick select, links (Ctrl+click opens the
  panel's preview tab, Ctrl+double-click keeps it, Ctrl+Alt+click opens a new panel, a URL opens a Browser
  tab, a plain click selects), the agent rows (Take over, Interrupt, Stop, Hand back, Stop <agent>, Allow
  once, Allow in this terminal, Deny, Type it), a person's keystroke take-over, the Session ended row
  (Restart, Close tab, Enter), the close-a-running-terminal row (Close terminal, Keep it open), the
  restored and image notices, and the Customize screen (F3-650) (This terminal writes
  cmd.terminal.appearance.set; All terminals composes the Settings transaction pair over SSYS-051's rows;
  Import scheme...). The agent rows dispatch cmd.terminal.take_over (a person's keystroke is the same
  command with origin: keystroke, never a second id), cmd.terminal.hand_back, cmd.terminal.interrupt,
  cmd.terminal.stop_agent, cmd.terminal.allow_agent_input (grant once or this_terminal) and
  cmd.terminal.deny_agent_input; the More menu's Agent input rows dispatch
  cmd.terminal.revoke_agent_input, Clear dispatches cmd.terminal.clear, Send signal's Terminate and Kill
  dispatch cmd.terminal.send_signal, and Import scheme... dispatches
  cmd.terminal.appearance.import_scheme. Thirty-six terminal.* production entries carry the
  command-bearing controls; ui.terminal.* actions, the Ask each time row, the command-mark header, Keep it
  open and the notices have no entry. Terminal session commands emit no event and no
  workspace.layout_changed; a Split, a new terminal or a closed tab is the Home structural command it
  dispatches. The fourteen terminal ids that existed only in this document's runtime-recovery table, and
  cmd.terminal.split_pane, move_pane, close_pane, detach, reattach_section, move_workgroup and the
  restart_session spelling, have no row; cmd.terminal.focus_session is alias metadata of
  cmd.terminal.focus. Amended 2026-10-10 (DL-187; D34, D38, D39; lead ruling F5): Mute notifications, in
  the More menu and at the end of the tab's menu, and the permission notice's Mute this terminal are the
  typed local action ui.terminal.mute_notifications with no entry; the notice's Allow asks the platform
  and Not now dispatches nothing; a click on a system notification brings the terminal forward with
  ui.panel_tab.activate; New terminal's entry covers every installed shell and the SSH hosts submenu. No
  control sets a terminal tab's colour or icon (D34), and no terminal.* entry is added.
gui_related: true
gui_classification_reason: >-
  Binds every control of the terminal tab, its menus, links, notices, agent rows and Customize screen
  (F3-650) to exactly one command or typed local action.
split_recommended: false
depends_on: [DL-181, DL-183, DL-187, UCC-201, UCC-202, CS-101, F3-640, F3-641, F3-642, F3-645, F3-646, SMPFS-180, SMPFS-182, CV-362, SSYS-051, UIW-042, WM-090]
unblocks: [ATS-076]
acceptance_criteria:
  - "Every control in the terminal tables maps to exactly one production entry, typed local action or no-dispatch disposition, and every terminal.* production entry appears in the tables."
  - "No production entry dispatches a retired terminal id, cmd.terminal.restart_session or cmd.terminal.focus_session."
  - "The Permission row offers Allow once, Allow in this terminal and Deny; Allow in this terminal dispatches cmd.terminal.allow_agent_input with grant this_terminal and the label Always allow here appears nowhere."
  - "A person's keystroke in an agent-driven terminal is recorded as cmd.terminal.take_over with origin keystroke, never as a second id."
  - "Ctrl+click on a file reference dispatches cmd.file.open with mode preview, Ctrl+double-click with mode keep, Ctrl+Alt+click with where panel, and a plain click dispatches nothing."
  - "No terminal session command entry declares an event."
  - "Mute notifications in the More menu and the tab menu, the permission notice's three answers and a notification's click have no production entry, and Mute notifications is absent where the platform has no system notifications."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-181"
  - "Plans/Decision_Log.md#DL-183"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md (SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/terminal-SPEC-ac63b1f467.md (SHA-256 4e3b5aabb4e41fed43d338a1b8c852b752b5860277f2058332575ba3953dbc8b; sections 1 to 3 and 8; concept lineage only)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-terminal-audit.md (SHA-256 12f95fa6f79b1c0a1f9f34b1eee004cac9edacfd8e0a7f4e6495fe1af23aabe3; E.3, the fourteen Wiring_Matrix-only terminal ids)"
  - "Plans/Decision_Log.md#DL-187"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/terminal-SPEC-01c5e78c42.md, SHA-256 a0723f6663990723fc8bd879610c8dedcf2ef6b19a467a2d5c1e1c6d183aabfc (sections 1 and 2: notifications, the More menu; concept lineage only)"
preserved_exact_tokens:
  - "ui.terminal.mute_notifications"
  - "cmd.terminal.take_over"
  - "cmd.terminal.hand_back"
  - "cmd.terminal.interrupt"
  - "cmd.terminal.stop_agent"
  - "cmd.terminal.allow_agent_input"
  - "cmd.terminal.deny_agent_input"
  - "cmd.terminal.revoke_agent_input"
  - "cmd.terminal.clear"
  - "cmd.terminal.send_signal"
  - "cmd.terminal.appearance.set"
  - "cmd.terminal.appearance.import_scheme"
  - "Allow in this terminal"
  - "origin: keystroke"
negative_constraints:
  - "Do not wire a split inside a terminal, a section, a workgroup, a sub-tab or a terminal pop-out."
  - "Do not let an agent's input reach a terminal a person opened without Allow once or Allow in this terminal, or a secret prompt at all."
  - "Do not add AI controls to the terminal."
stale_retired_dispositions:
  - "Retired 2026-10-09 (DL-181): catalog.terminal_split_pane, catalog.terminal_move_pane, catalog.terminal_close_pane, catalog.terminal_detach, catalog.terminal_reattach_section and catalog.terminal_focus_session lose their production entries."
  - "Amended 2026-10-10 (DL-187; D34, D38, D39; lead ruling F5): Mute notifications, the notification click and the permission notice are wired as typed local actions or no dispatch with no entry; New terminal lists installed shells and an SSH hosts submenu."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-181, ContractName:Plans/UI_Command_Catalog.md#UCC-201, ContractName:Plans/FinalGUISpec.md#F3-640, ContractName:Plans/FinalGUISpec.md#F3-646, ContractName:Plans/Contracts_V0.md#CV-362, ContractName:Plans/UI_Wiring_Rules.md#UIW-042

### Event sets corrected

The home audit found commands whose production rows named different event sets (one row with an event, a sibling without). Each command now names the one event set it emits, in every row:

| Command | Rows before | Before | After (every row) |
|---|---|---|---|
| `cmd.panel.switch` | `catalog.panel_switch`, `home.chat.activity_toggle` | `[]` and `[workspace.layout_changed]` | `[]`: showing or hiding the chat is a receipt (UCC-138, UCC-203) |
| `cmd.panel.undock` | `catalog.panel_undock`, `home.chat.pop_out`, `home.dashboard.pop_out`, `home.editor_panel_1.pop_out` to `_4` | `[panel.undocked]` and `[workspace.layout_changed, panel.undocked]` | `[panel.undocked]`; the dashboard and editor panel pop-outs retire (UCC-203) |
| `cmd.file.open` | `catalog.file_open`, `home.file_manager.open_panel_1` to `_4` | `[]` and `[workspace.layout_changed]` | `[workspace.layout_changed]`, emitted only when a tab is added; a reveal emits nothing. The Panel 1 to 4 rows retire |
| `cmd.terminal.move_workgroup` | `home.terminal_section.move_workgroup`, `home.terminal_section.new_section` | `[workspace.layout_changed, terminal.workgroup_moved]` | no row: the command retires and `terminal.workgroup_moved` is withdrawn (UCC-201, CS-101) |
| `cmd.terminal.split_pane` | `catalog.terminal_split_pane`, `home.terminal_section.split_pane` | `[]` and `[workspace.layout_changed]` | no row: Split is `cmd.workspace_layout.split` with a terminal spec (`terminal.header.split`) |
| `cmd.dashboard.add_widget` | `catalog.dashboard_add_widget` | `[dashboard.widget_added]`, beside `catalog.widget_add` with `[]` | no row: an alias of `cmd.widget.add`, whose rows emit no event; `dashboard.widget_added` is withdrawn (UCC-202) |
| `cmd.browser.devtools.open` | `assistant.redesign.cmd.browser_devtools_open` beside `catalog.browser_open_devtools` | two ids and two handlers for one action | the Assistant toolbar row dispatches `cmd.browser.open_devtools`; both rows name `handlers::browser_runtime::devtools_open` (UCC-202) |
| Open routes that can add a tab: `cmd.file.open_with`, `cmd.git.diff_open`, `cmd.source_control.open_merge_editor`, `cmd.docker.compose.open_file`, `cmd.run_debug.config.open_file`, `cmd.search.open_result`, `cmd.nav.open_subject`, `cmd.collaboration.open`, `cmd.agents.open_thread`, `cmd.chat.open_thread_context_details`, `cmd.chat.close_thread_context_details`, `cmd.terminal.open`, `cmd.dev.show_output`, `cmd.dev.show_problems`, `cmd.dev.show_ports`, `cmd.run_debug.console.reveal`, `cmd.chat.plan.open_details`, `cmd.chat.attachment.open` | their one catalog or Assistant row each | `[]`, while `cmd.browser.open_workspace_preview` already declared `workspace.layout_changed` for the same kind of open | `[workspace.layout_changed]`, emitted only when the route adds (or, for the context close, removes) a tab; a reveal emits nothing (`Plans/Contracts_V0.md#CV-361`, UCC-200) |
| `cmd.chat.plan.open_version` (added 2026-10-10, lead ruling F8) | `assistant.redesign.cmd.chat_plan_open_version` | `[]` (CS-088, WM-065, before DL-188 admitted the event) | `[workspace.layout_changed]`, emitted only when the route adds a tab; a reveal of the Plan's tab already open emits nothing; the entry declares the effect, placement and layout-event test exactly as `cmd.chat.plan.open_details`'s does |

Amended 2026-10-10 (lead ruling F8; DL-188): `cmd.chat.plan.open_version` (DL-157) is an open route of the one opening module like `cmd.chat.plan.open_details`, so its entry declares `workspace.layout_changed` with the same effect contract, placement fields and layout-event test. This amends the empty event set that `Plans/Commands_System.md#CS-088` and `#WM-065` gave the route while `workspace.layout_changed` 2.0.0 was not yet admitted; Jared admitted it on 2026-10-10 (D42, `Plans/Decision_Log.md#DL-188`), and CS-088 and WM-065 themselves are not edited here.

`cmd.browser.open_workspace_preview` keeps its canonical event set exactly (`workspace.layout_changed`, `browser.session.created`, `browser.session.state_changed`), the set `scripts/pm-plans-verify.py` pins. The four alias tokens (`cmd.editor.close_tab`, `cmd.dashboard.add_widget`, `cmd.browser.devtools.open`, `cmd.terminal.focus_session`) and the retired command ids keep no production entry; the exact exclusions they need in `Plans/Wiring_Matrix.production.exclusions.json` are a companion edit of that file.

### WM-092 - One Event Set Per Command

```yaml
plan_unit_id: WM-092
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Every production entry of one command names that command's one event set. cmd.panel.switch is receipt only in every
  row, so home.chat.activity_toggle no longer declares workspace.layout_changed. cmd.panel.undock declares
  panel.undocked only, so home.chat.pop_out drops workspace.layout_changed, and the dashboard and editor panel
  pop-outs retire. cmd.file.open declares workspace.layout_changed in every row, emitted only when an open adds a tab,
  and so does every open route that can add a tab (file open-with, diffs, merge editor, compose and launch files,
  search results, subjects, collaboration runs, agent transcripts, the thread context tab and its close, Open in
  Terminal, Show Output, Show Problems, Show Ports, the Debug Console reveal, the chat's plan details and attachments);
  a reveal of an open tab emits nothing. cmd.browser.open_workspace_preview keeps its pinned set exactly.
  Amended 2026-10-10 (lead ruling F8; DL-188): cmd.chat.plan.open_version joins the open routes: its entry declares
  workspace.layout_changed, emitted only when it adds a tab, with the effect contract, placement fields and
  layout-event test of cmd.chat.plan.open_details. This amends the empty event set CS-088 and WM-065 recorded for it
  before Jared admitted workspace.layout_changed 2.0.0 (D42).
  cmd.terminal.move_workgroup and cmd.terminal.split_pane lose their rows with their commands, and
  terminal.workgroup_moved is withdrawn. cmd.dashboard.add_widget is an alias of cmd.widget.add with no row, and
  dashboard.widget_added is withdrawn. The Assistant toolbar's DevTools row dispatches the canonical
  cmd.browser.open_devtools with its one handler. No new event family is added.
gui_related: true
gui_classification_reason: "Makes each visible control's declared effect the one event set its command emits."
split_recommended: false
depends_on: [DL-180, DL-181, DL-188, UCC-200, UCC-201, UCC-202, UCC-203, CV-361, WM-090, WM-091]
unblocks: []
acceptance_criteria:
  - "For every command, all production entries that dispatch it declare the same expected_event_types and name one handler."
  - "home.chat.activity_toggle declares no event; home.chat.pop_out declares panel.undocked only."
  - "Every cmd.file.open entry, and every open-route entry listed in this unit, declares workspace.layout_changed and its effect contract says the event follows an added tab only."
  - "No entry declares terminal.workgroup_moved or dashboard.widget_added."
  - "assistant.redesign.cmd.chat_plan_open_version declares workspace.layout_changed with a layout-event test, its effect contract saying the event follows an added tab only."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-180"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md (SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8; section 6.2 items 2, 7 and 10)"
  - "Plans/Decision_Log.md#DL-188"
  - "Plans/Decision_Log.md#DL-157 (the exact-version open route; cited, not a dependency)"
  - "Plans/Commands_System.md#CS-088 and Plans/Wiring_Matrix.md#WM-065 (the route's earlier empty event set, amended here; cited, not dependencies)"
preserved_exact_tokens:
  - "cmd.chat.plan.open_version"
  - "workspace.layout_changed"
  - "panel.undocked"
  - "terminal.workgroup_moved"
  - "dashboard.widget_added"
negative_constraints:
  - "Do not let two rows of one command declare different event sets."
  - "Do not add an event family for panels, tabs or layouts."
stale_retired_dispositions:
  - "Corrected 2026-10-09 (DL-180): the per-row event mismatches the home audit listed (section 6.2, item 7)."
  - "Amended 2026-10-10 (lead ruling F8; DL-188): cmd.chat.plan.open_version's entry declares workspace.layout_changed like cmd.chat.plan.open_details; this amends CS-088's and WM-065's empty event set for the route, which predates the admission of workspace.layout_changed 2.0.0 (D42)."
owner_hints:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-200, ContractName:Plans/UI_Command_Catalog.md#UCC-202, ContractName:Plans/UI_Command_Catalog.md#UCC-203, ContractName:Plans/Contracts_V0.md#CV-361

### WM-093 - Appearance Controls And Settings Bindings

```yaml
plan_unit_id: WM-093
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Plans/pm7_control_bindings.json is this unit''s enumerated companion table; UIW-043 owns its
  completeness rule. This editor fields/reset/quick sets bind to production editor.appearance.field and cmd.editor.appearance.set.
  This terminal binds to terminal.appearance.field; import to terminal.appearance.import_scheme. All scopes,
  every corresponding Settings row and general.visual.wallpaper bind to catalog.settings_transaction_preview
  then catalog.settings_transaction_apply, over the exact ids named in each census row. Menu/Settings entry,
  scope, search, sample trial, token-kind selection and noncommitted previews are CS-102 local actions with
  no production dispatch row. The notification inbox''s dismiss/Delete binds catalog.alert_dismiss; Clear all
  composes it per captured eligible item, while toast close/swipe remains local and domain actions reuse catalog.alert_acknowledge,
  catalog.alert_snooze and their existing owner commands. DnD commits reuse UCC-200''s panel_tab.move/workspace_layout
  split or move_surface according to target; cancel/hover commit nothing. Divider/chat/rail/history resize
  controls keep their existing layout command/view-state ownership, with keyboard alternatives; F3-657 adds
  presentation only. A rendered control disabled for an intrinsically required missing Project target, stale
  state, locked target or owner permission dispatches nothing and announces the projected reason. All new evidence
  is planned production evidence, never inferred from a concept callback or screenshot. Plans/appearance_quick_sets.json
  supplies the exact composite payloads consumed by the binding rows; each scope names precisely those affected
  ids. The extended background/bezel/mask controls have exact per-field bindings to those same writers. Saved-preset
  Apply uses their exact whole-scope replacement adapter; Save/Rename/Delete/Undo are CS-102 local library
  actions, excluded from production command rows but enumerated in the census. F3-632 picker Back is also enumerated
  as local navigation, with its keyboard equivalents and no layout mutation. The NieR background control consumes
  SSYS-054’s admitted two-setting patch through the existing Settings preview/apply pair, not a second wallpaper
  command. The existing rail Chat producer remains home.chat.activity_toggle; its selected state reflects visibility
  and the removed Dashboard button has no replacement producer. The retired cmd.theme.preview producer is removed
  from production wiring and its sole obsolete Touch Closure obligation/profile; its rejected packet token
  is retained and explicitly excluded as lineage under UCC-204; this does not exclude either Settings transaction
  command. PM7 B1/B2/B6, S5, D5/G4: extend the shell control census with the project box/row-key paths, Settings/wand/titlebar
  Pip editor and two status work items; decorative Pip/loader draw no controls. WM-097 lists the exact new
  bindings and owner routes.


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Appearance controls and Settings bindings.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Each census command route resolves a production entry with typed payload, owner state, accessibility and
  effect assertions.
- This/All, Clear all races, drop/cancel and no-Project paths have explicit planned fixtures.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: high
context_scope: appearance_controls_and_settings_bindings
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: doc_standardized_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-10-14-editor-customizer/PROPOSAL-canon.md, SHA-256 8b8f3179c3970cb165e4fb4722eb02381f0456faad235c4330207d2bec5f5431
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-terminal-customizer/PROPOSAL-canon-followups.md, SHA-256 1e0739b70d9b0f8c55f8df4747d80ff099baae6d40caf6ae784dc13864d580b0
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-notifications/NOTES.md, SHA-256 f09d2b8856652950762b6580b8ebab43022bdf053272738f52720de25922a895
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-panel-dnd-resize/NOTES.md, SHA-256 03a80f0dea3235ea637149bbec63626c4a4be8521078f9dd601f2b691f03d2d6
  (approved campaign source lineage; not native implementation evidence)
- Plans/UI_Wiring_Rules.md#UIW-043
- Plans/UI_Command_Catalog.md#UCC-204
- Plans/Commands_System.md#CS-102
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-terminal-round3--LANDING.md, SHA-256
  4d6556ff98168f22719c5d401c4e677d5d380d2ef370b67a838cb3aa45301c2d (source lineage; not native certification)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-15-panels-picker-back--NOTES.md, SHA-256
  29bac44f166cb8e0e67f4f00634cb15d0a3be576eb2f68e7e19606f3a4a1a71c (source lineage; not native certification)
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens: []
negative_constraints:
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md#UIW-043, ContractName:Plans/UI_Command_Catalog.md#UCC-204, ContractName:Plans/Commands_System.md#CS-102

## DL-218 shared research and grilling wiring

| Producer | Command | Disposition and target |
|---|---|---|
| workflow_card, workflow_panel, wonderer_workspace Check It | `cmd.collaboration.research_lead` | Exact candidate exclusion; sole future handlers::collaboration::research_lead, CollaborationLeadResearchRequest → CollaborationLeadResearchResult. Require lead_admission_open, return an existing in-flight operation, or refuse lead_admission_closed after BrainStorm/Crew synthesis starts. |
| Legacy BrainStorm brainstorm_panel or wonderer_workspace Check It | `cmd.brainstorm.research_lead` | Compatibility-only normalization to the preceding row; brainstorm_panel maps to workflow_panel; no second primary row or handler. |
| questionnaire_card recommended-answer acceptance or edit | `cmd.questionnaire.draft_update` | Reuse existing exact candidate exclusion and host draft operation. |
| questionnaire_card accept whole round | `cmd.questionnaire.submit` | Reuse existing exact candidate exclusion and explicit validated round submission; no agreement confirmation. |
| questionnaire_card Wrap up | `cmd.questionnaire.grill_me.wrap_up` | Exact candidate exclusion; sole future handlers::questionnaire::grill_me_wrap_up, QuestionnaireGrillWrapUpRequest → QuestionnaireGrillWrapUpResult. |
| questionnaire_card What we agreed / Confirm | `cmd.questionnaire.grill_me.confirm` | Exact candidate exclusion; sole future handlers::questionnaire::grill_me_confirm, QuestionnaireGrillConfirmRequest → QuestionnaireGrillConfirmResult. |
| questionnaire_card What we agreed / Keep going | `cmd.questionnaire.grill_me.keep_going` | Exact candidate exclusion; sole future handlers::questionnaire::grill_me_keep_going, QuestionnaireGrillKeepGoingRequest → QuestionnaireGrillKeepGoingResult. |
| brainstorm_panel Allow more questions mid-run | `cmd.collaboration.reconfigure` | Existing assistant.redesign.cmd.collaboration_reconfigure gains this source and the switch-only add_grill_me acceptance test; interview at the next boundary, continue running work and gate only the step using that session's confirmed answers. |
| BrainStorm Write the plan | `cmd.brainstorm.synthesize_plan` | Existing assistant.redesign.w_029.brainstorm_synthesize_plan gains the pass-in-flight, lead disposition/research and current grilling-confirmation gates; start closes lead admission and freezes the lead/research revision for publication. |

The four new candidates and six existing questionnaire candidates stay handler_unavailable, render disabled command_not_registered, and have empty expected_event_types under DL-093. Plans/Wiring_Matrix.production.exclusions.json is their current inventory location; admission atomically removes an exact candidate exclusion and supplies its native command/handler and sole production row. Adding a production row now would contradict the existing candidate boundary (WM-063). Existing production-intent entries above are updated in Plans/Wiring_Matrix.production.json; they still prove no native runtime. Every surface reads its owner availability, currentness and exact reason, preserves route/focus, and uses the same keyboard/pointer request. An unavailable control, denied request, stale agreement or replay changes no extra state. No new event is proposed by these companions.

### WM-094 - Shared Research Alias And Grilling Control Wiring

```yaml
plan_unit_id: WM-094
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  DL-218 places cmd.collaboration.research_lead and cmd.questionnaire.grill_me.wrap_up,
  cmd.questionnaire.grill_me.confirm and cmd.questionnaire.grill_me.keep_going in exact candidate
  exclusions under UCC-205..206 and CS-103. Canonical Check It sources are workflow_card,
  workflow_panel and wonderer_workspace, and grilling session controls use questionnaire_card. All
  render disabled command_not_registered with handler_unavailable and no expected_event_types until
  admission removes each exact exclusion atomically with its handler and production row.
  cmd.brainstorm.research_lead is only the BrainStorm compatibility alias; normalize before all
  gates, map brainstorm_panel to workflow_panel and preserve operation identity with no peer handler
  or production row. Both spellings return the same operation if research is in flight and refuse
  lead_admission_closed after BrainStorm/Crew synthesis starts; successful results need receipts,
  resulting revision/currentness and terminal evidence/reason or observable work. Existing
  draft_update and submit exclusions cover recommendation edits and accept-the-round without
  changing lifecycle semantics. assistant.redesign.cmd.collaboration_reconfigure gains
  brainstorm_panel and switch-only add_grill_me tests, starts the interview at the next round,
  assignment or phase boundary and gates only the step using that session's newly confirmed answers
  while running work continues; assistant.redesign.w_029.brainstorm_synthesize_plan gains the
  pass-in-flight, undecided-lead, pending-research and current grilling-Confirm gates, atomic
  lead-admission closure and a frozen lead/research revision for publication. Chat Room round 1
  never waits for Wonderer; its first pass joins between turns when delivered. The two
  production-intent edits and exclusions are machine companions, never native proof or event
  admission.
gui_related: true
gui_classification_reason: Wires visible Check It, grilling and synthesis controls and exact disabled
  reasons.
depends_on:
- UCC-205
- UCC-206
- CS-103
- ACD-503
unblocks: []
acceptance_criteria:
  - "Each candidate has its exact explained exclusion and no premature production row."
  - "Both research spellings reach one canonical operation."
  - "Switch enabling adds no ParticipantSpec and preserves question history."
  - "Synthesis gates and keyboard/pointer availability agree with owner state."
  - "In-flight research coalesces, and synthesis atomically closes admission with lead_admission_closed and binds its starting revision."
  - "Mid-run grilling waits for the next boundary and only its consuming step waits for the current session's Confirm."
  - "Chat Room round 1 starts without waiting for a Wonderer pass."
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-new-contracts-verify.py
- python3 scripts/pm-plan-index.py validate
risk_class: collaboration_wiring_semantics
reasoning_tier: high
context_scope: wonderer_grill_me_companions
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
preserved_exact_tokens:
- cmd.collaboration.research_lead
- cmd.brainstorm.research_lead
- questionnaire_card
- add_grill_me
- expected_event_types
negative_constraints:
- Do not create peer alias handlers or fabricate native availability.
- Do not add an EventRecord.
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-218, ContractName:Plans/UI_Command_Catalog.md#UCC-205, ContractName:Plans/UI_Command_Catalog.md#UCC-206, ContractName:Plans/Commands_System.md#CS-103

## DL-231 Chat Room round wiring

### WM-095 - Chat Room Pause And Next Round Wiring

```yaml
plan_unit_id: WM-095
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  DL-231 and UCC-207 update assistant.redesign.cmd.collaboration_reconfigure in
  Plans/Wiring_Matrix.production.json to admit chat_room_card and chat_room_panel alongside the
  existing workflow_modal, workflow_card, workflow_panel, activity, composer and brainstorm_panel
  sources. Their Pause between rounds switch raises cmd.collaboration.reconfigure with
  set_pause_between_rounds and boolean pause_between_rounds. The sole handler remains
  handlers::collaboration::reconfigure. Require waiting, running, blocked or paused, the expected
  definition revision and currentness; write one new definition revision and one system transcript
  entry. Apply the switch at the next round boundary without cancelling a turn; switching off at
  the between-round wait starts the next round immediately. CWR-020 allows only one actionable
  host. The same chat_room_card source covers Add 2 more rounds (add_rounds) and Continue without
  (waive_participant), with CWR-024's explicit waiver and revision contracts. The existing
  assistant.redesign.cmd.chat_room_next_round row retains chat_room_card and chat_room_panel and
  handlers::collaboration::chat_room_next_round; cmd.chat_room.next_round is available only at the
  switch-on between-round wait after round 1 with remaining configured rounds and an unmet stop
  condition. It starts exactly one round under the unchanged policy and returns the deterministic
  participant order; otherwise run_state_invalid. Start, Grill Me Confirm and automatic round
  progression raise no Next Round command, and automatic starts dispatch no command at all.
  Ask Everyone has no producer. Both rows retain handler_unavailable, command_not_registered and
  empty expected_event_types until native admission; their dispatcher, availability, currentness,
  permission, replay, keyboard/pointer and return-route obligations prove no runtime behavior here.
  assistant.redesign.cmd.collaboration_cancel also checks the Chat Room waiting state: between
  rounds, after exhaustion and at the stop condition it remains available through the same
  cmd.collaboration.cancel handler and wins over automatic progression, settling cancelled while
  retaining transcripts and artifacts.
gui_related: true
gui_classification_reason: Wires the Chat Room card and panel switches and restricts the Next Round control.
depends_on: [CWR-020, CWR-024, CWR-044, UCC-207]
unblocks: []
acceptance_criteria:
  - Both run-switch surfaces dispatch the same reconfigure request and apply its boundary effect without cancelling work.
  - The existing card round-extension and participant-waiver producers reach the same reconfigure row.
  - Next Round dispatches only from the switch-on between-round wait; other states refuse run_state_invalid.
  - Automatic round starts dispatch nothing; no Ask Everyone producer is wired.
  - Disabled controls, stale revision, denial and replay create no extra work or system entry.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plans-verify.py validate-new-contracts
  - python3 scripts/pm-plan-index.py validate
risk_class: chat_room_wiring_availability_drift
reasoning_tier: standard
context_scope: chat_room_rounds_companions
implementation_surfaces:
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-231
  - Plans/Collaborative_Workflows.md#CWR-044
preserved_exact_tokens:
  - assistant.redesign.cmd.collaboration_reconfigure
  - assistant.redesign.cmd.chat_room_next_round
  - set_pause_between_rounds
  - pause_between_rounds
  - chat_room_card
  - chat_room_panel
  - run_state_invalid
negative_constraints:
  - Do not mint a switch command or dispatch automatic round starts through user commands.
  - Do not claim native or event admission from production-intent wiring.
owner_hints:
  - Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-231, ContractName:Plans/Collaborative_Workflows.md#CWR-044, ContractName:Plans/UI_Command_Catalog.md#UCC-207


### WM-096 - Existing Wiring For The Hosted Chat

```yaml
plan_unit_id: WM-096
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The hosted 5.6 Pro chat reuses the production-intent rows of its existing commands under UCC-208
  and UIW-044 (DL-232). catalog.agents_open_thread includes the chat''s Activity Detail transcript action,
  live child card and working-activity child openers; the preview row itself still opens Activity Detail. catalog.terminal_open
  and catalog.terminal_rerun cover the compact card''s Open in Terminal and Rerun in Terminal under ACD-502,
  preserving exact-session behavior and candidate limits from UCC-201. terminal.mark_menu.open_output also
  covers the compact card''s View output and View output log through the same kept read-only editor-buffer
  open; its location names both producers. catalog.terminal_show and catalog.terminal_focus keep their existing
  other-surface producers; neither gains a compact-card control. assistant.redesign.cmd.chat_plan_open_version
  retains exact-version Plan opening; assistant.redesign.w_051.chat_eli5_set retains only the per-chat override
  producers, with application/project defaults written by Settings. home.tab.close uses cmd.panel_tab.close,
  with cmd.editor.close_tab as its alias; host close/activate updates the chat without another dispatch. home.chat.activity_toggle
  and home.more_options.chat_visibility keep cmd.panel.switch, and home.resizer.chat keeps cmd.workspace_layout.resize_surface.
  History pin and Keep open stay their existing typed-local exclusions, never duplicate production rows. The
  port changes producer locations and acceptance checks in Plans/Wiring_Matrix.production.json only; it adds
  no command, handler, physical storage family, EventRecord or claim of native readiness. Every row''s planned-handler
  and unavailable-candidate boundary remains in force. Settings preferences use the existing Settings transaction
  rows, not one synthetic row per preference. The hosted surface''s boot, body mounting and appearance projection
  are local presentation with no command or event. These rows remain product wiring requirements. Run-card
  controls move to the run view only while its tab is active in a panel that is visible, including narrow-switcher
  and collapsed-panel state. Browser capture must retain the original thread and composer destination; context-tab
  actions use that tab''s thread; attachment viewers retain thread/message/attachment identity. More Info uses
  ACD-500''s bounded popover. Application/project/current-chat ELI5 writes retain their exact admitted scope.
  Capture composer attachment, list and insertion restore the saved originating destination or refuse a mismatch
  before draft mutation; preserving the thread alone is insufficient. PM7 W4/W6/W7: hosted chat adds Pip editor
  producers through the existing Settings pair and the conditional Processes domain through UCC-210. Existing
  file/terminal/thread routes retain exact identity; no private opener or small Activity Detail returns. G1
  B (Jared 2026-10-30) restores the view-local ui.activity_detail.pin / chat.activity.pin contract: pinned
  detail follows the new thread across switches, and unpinned detail closes on a switch. DL-259 FS-1, 2026-10-31,
  supersedes Q17’s dimming: hover/focus emphasis begins only at an actual control in its affects region, including
  an embedded plate control; plain text, empty space and the picture alone trigger none. Affected marks take
  a one-pixel theme accent ring, with the shared soft glow in Glass and ink in NieR; their connecting lines
  and the job-card edge take accent, and the linked read-back takes the shared wash. Hover/focus never lowers
  another cast part’s opacity or recolours a Pip body, seat or label; each retains its intrinsic colours. Genuine
  owner-state quietness remains independent of hover. Scheduled emphasises only a row/mark with a drawn partner
  and never dims unrelated marks. Keyboard focus uses the same emphasis, Reduced Motion settles it instantly,
  and emphasis changes no layout or owner state. One shared affects/partner owner serves every sheet; there
  is no per-sheet hover engine. Q15: the menu head and trigger use the same registry wand with the same rod/star/sparkle
  ink roles. Pip and that wand remain the head’s own children so a wrapper cannot discard the glyph’s role-specific
  colours. The sign’s kind glyph matches its sheet head; do not fork a second wand or fallback icon. Q16: You
  is the person alone, head and shoulders in each family’s materials and small-size maps. It carries no marionette
  cross, strings, holding arm/control or connection to a cross, and is never an agent Pip. Diagram edges to
  You express the plate’s result/topology, not puppet strings. The one shared person-silhouette renderer owned by F3-594 serves crew
  diagrams, cast plates, run cards and rosters. Optional agent strings and the single Pip primitive retain
  their existing meaning. Amended DL-260, Jared 2026-10-31: only real product behavior remains an implementation
  requirement.


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Binds hosted chat producers to existing wiring rows and their reverse GUI consumers.
split_recommended: false
depends_on:
- DL-232
- UCC-208
- UIW-044
- WM-090
- WM-091
- WM-092
- WM-094
- WM-095
unblocks: []
acceptance_criteria:
- The changed production-intent entries identify the hosted producers and retain their existing commands and
  handlers.
- No duplicate rows are added for local History pin, Keep open, modal opening or concept demos.
- 'DL-259 FS-1, 2026-10-31, supersedes Q17’s dimming: hover/focus emphasis begins only at an actual control
  in its affects region, including an embedded plate control; plain text, empty space and the picture alone
  trigger none. Affected marks take a one-pixel theme accent ring, with the shared soft glow in Glass and ink
  in NieR; their connecting lines and the job-card edge take accent, and the linked read-back takes the shared
  wash. Hover/focus never lowers another cast part’s opacity or recolours a Pip body, seat or label; each retains
  its intrinsic colours. Genuine owner-state quietness remains independent of hover. Scheduled emphasises only
  a row/mark with a drawn partner and never dims unrelated marks. Keyboard focus uses the same emphasis, Reduced
  Motion settles it instantly, and emphasis changes no layout or owner state. One shared affects/partner owner
  serves every sheet; there is no per-sheet hover engine. Q15: the menu head and trigger use the same registry
  wand with the same rod/star/sparkle ink roles. Pip and that wand remain the head’s own children so a wrapper
  cannot discard the glyph’s role-specific colours. The sign’s kind glyph matches its sheet head; do not fork
  a second wand or fallback icon. Q16: You is the person alone, head and shoulders in each family’s materials
  and small-size maps. It carries no marionette cross, strings, holding arm/control or connection to a cross,
  and is never an agent Pip. Diagram edges to You express the plate’s result/topology, not puppet strings.
  The one shared person-silhouette renderer owned by F3-594 serves crew diagrams, cast plates, run cards and rosters. Optional agent
  strings and the single Pip primitive retain their existing meaning.'
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
  - scripts/pm-shard-plans.py
  - scripts/pm-plan-index.py
risk_class: hosted_chat_owner_drift
reasoning_tier: high
context_scope: chat56_pmconcept7_port
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: owner_presentation_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-185
- /mnt/Cursor/share/puppet-master/2026-10-09-home-panels-terminal/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D3, D4, D7, D8, D9, D26, D27, D28)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/CONTRACT.md, SHA-256 10adf449002887257c2a95eb97bf25d923e68a1650264622b6461e954f87389b
  (concept integration lineage, not native API authority)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/handoff/plans-sources/integrated-behavior-59ca2d4382.md,
  SHA-256 108510ec4a80a24dc8a3fe05d7c45ebb7632934cd5b36bfd4edb3f01f833c649 (lead integration brief, corroborated
  against concept source; not native or final visual verification)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/handoff/plans-sources/capture-destination-r2-gap.md,
  SHA-256 9f8937823eeac12174ab07a023a4c3d5b867bf94b498e99e5b96aeaafb691208 (Astra round-2 verified composer
  destination gap; corrects the broad integrated capture claim)
- 'PM7 final FS-1: chatpip fc1aa3f503 / deliverable 8ae180658e; pmx-system generatedCss and scheduling linkStyle
  are source evidence, not native APIs.'
- source_ref:chat:2026-11-03-projects-pass2-approved
- "DL-260 source lineage only (no product API or implementation obligation): ppYou/PX_YOU/pnYou were the concept person-rendering helpers and pixel table; the shared product renderer is owned by F3-594."
preserved_exact_tokens:
- Keep open
negative_constraints:
- Do not remove DL-218 exclusions or assert native proof from the port.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.production.json, ContractName:Plans/UI_Command_Catalog.md#UCC-208, ContractName:Plans/UI_Wiring_Rules.md#UIW-044


### WM-097 - PM7 Project Pip And Work Control Closure

```yaml
plan_unit_id: WM-097
unit_type: requirement
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'B1/B2/B6, S1–S9, D1–D14, G1–G10. pm7_control_bindings.json enumerates project-box rows/keys,
  statusbar.agents/processes, Agents/Processes/Resources tabs and view controls, thread Processes, stop/restart/input/delivery/clear/quit,
  and the one Pip editor/entry hosts. Command rows resolve production-intent wiring and typed owner payload/availability/permission/error/receipt
  contracts; local rows resolve declared no-write actions with focus return and teardown. Stop all shares cmd.work.stop.
  Existing terminal/owner/schedule/Settings routes are reused. New event candidates do not emit. Counts are
  derived/pinned together in companions; partial native evidence remains partial. Decorative brand/loader are
  excluded because they are not controls. D10/D13/G4: Each production row has command-specific locations and
  falsifiable effect checks. Request/source scope pairing is explicit: application scope has project_id null,
  project scope has a real Project, and platform target permissions remain per owner. Null is never permission
  to substitute an active/default Project. Local action requests preserve the same source scope without persistence.
  G1 B, Jared 2026-10-30: chat.activity.pin binds ui.activity_detail.pin, with thread_id, boolean pinned, view/scope/focus
  identity and one Touch reverse consumer. It is an explicit local wiring disposition with no production mutation
  row. Thread-switch coverage requires pinned follow-new-thread and unpinned close, including teardown and
  stale-action rejection. D11/G4, PM7 Step4, 2026-10-30: System status is a small read-only overlay popover,
  reached from the existing status-bar System status item and the Processes System services link. ui.system_status.open
  and ui.system_status.close are typed local visibility actions, with statusbar.system_status, work.open_system_status
  and system_status.close binding families. Service owner links use the existing ui.settings.route.open action
  and system_status.service.open_settings binding, selecting code.editing.lsp-server-catalog for language servers,
  system.mcp.server-list for MCP servers or web.index.enable for the search index. They open Settings and reveal
  the owner row without writing a value or controlling a service. The popover has close/Escape/outside closure,
  return focus and the common overlay/Glass plate; unavailable owner navigation says why. Each new PM7 binding
  carries concept_sources path/token anchors for its actual GUI adapter. DL-260: project controls, Work surfaces
  and the Pip editor consume their shared product owners; System status owner links use the existing Settings
  reveal route. Source adapter names are lineage only. No JavaScript adapter is native command/effect proof.
  W6 identity mapping: Work item delivery maps to completion_delivery, restarting maps to pending with Restarting words, and Clear finished binds the exact invoking platform or thread view. Current prompt eligibility and answers come from their owner; native process identity, generation,
  permission, yes/no-only stdin and read-only-service gates remain unchanged. D2/D7, PM7 Step4 final-source
  alignment, 2026-10-30 (integration e9b15abc64): chat.work_dock.process_open maps Review/Show to existing
  pm7.processes_open / cmd.chat.processes.open. chat.work_dock.agent_review records ordinary local Subagents
  row selection with no command or new action ID. Both source-anchor work-dock-review in activity-panel.js
  and preserve exact selected-thread/work identity. Existing work controls are reused in rail/Home shared rows;
  Resources Time reuses ui.work_panel.sort. No new production row or Touch action is created by these producers;
  the Q22 census has 479 records, with 61 source-anchored producer families after QA2 family-control alignment;
  the three retired checkbox rows remain non_dispatch tombstones. D7/D8/D13, PM7 companion review fix1, 2026-10-30:
  the reverse work-detail census covers every rendered action, including both owner-navigation destinations and scheduled Cancel versus process Stop, and requires each action’s binding/owner disposition through the existing UCC-210/UIW-045 owners.
  It covers Copy command, Open port, Rerun, actual Open thread/Open surface and local owner selection; forward
  token counts alone are not closure. Existing owner commands receive producer/Touch coverage, never a new
  native handler or evidence promotion. D7/D8/D13, PM7 final-review direct correction, 2026-10-30 (Astra r2
  N1/N2): TCP-PM7-BROWSER-OPEN, TCP-PM7-SCHEDULE-CANCEL and TCP-PM7-TERMINAL-RERUN replace the incorrect reused-command
  assignment to TCP-PM7-WORK. Their request/result/error/receipt refs stay with the actual owners, with command-identity
  fences and explicit catalog-only request-body limits. All 715 Touch rows now use 140 profiles; command/binding
  counts are unchanged. cmd.chat.open_thread retains one owner and one row: consumer rules require a Teacher/help
  target and Settings return only for its Teacher Settings producer; Work accepts its ordinary bound Assistant
  thread and returns to the exact invoking Work view/focus. Wrong-owner request/result, non-Teacher Work and
  per-consumer return cases are focused requirements, not native dispatch evidence. G2/F3-1, Jared follow-ups
  2026-10-30: static presentation companions exercise widen-first, the 360 px docking/squeeze threshold and
  full-height-cover fallback, plus bell/theme-menu-resting-top placement on every page, the lead’s open-inbox
  push exception and the entry/exit click guard. F3-5/F3-6, final GUI 5abe285507, adds every-page/Usage first-mount
  and leaving-card pass-through plus inbox resting-height measurement after owner open/reopen, content/height
  updates and resize, and offset removal on close. Notification body/action/dismiss bindings keep their owner
  contracts and record the transient no-dispatch gate; static cases and actual pure-helper probes remain distinct
  from native or rendered evidence. No control-clearance or chat-head placement rule, new binding, command,
  event, setting or native certification is introduced. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18:
  Q13/CC5: the owner-backed work dock provider gives a live process and the next pending scheduled run a 60000 ms presentation
  lifetime from first exposure in that thread’s dock projection. Key freshness by thread, work identity and
  run start/occurrence time; repaint or returning to the same run does not restart it, while a restarted/new
  occurrence gets a new lifetime. At elapsed >=60000 the non-needs line leaves. Needs-you lines bypass expiry
  and remain until the owning question/input is answered. One next-expiry timer requests a redraw; it owns
  no work, schedule or persisted state and expiry never stops/cancels/deletes work. Existing dock priority,
  at-most-three budget and transcript visibility gates remain; full work remains reachable through Activity
  and the panel. Q12 amends G4: every Project’s Resources includes This computer and Puppet Master’s own services,
  which are shared and belong to no individual Project, alongside that Project’s own servers. An empty Project
  says that nothing in this Project is running, above the shared rows; it does not look empty or report another
  Project’s work as its own. Shared machines show only environments with running work. Metadata/freshness is
  available on tab entry; the existing visible-only 2 s sampling owner remains. Permission, exact host/environment
  identity and stale disclosure remain authoritative; shared read scope creates no Stop/Restart/Stop all or
  service-control authority. DL-259, Jared 2026-10-31: Q2 A: Jared confirmed on 2026-10-31 that staged toasts
  stay below the open bell inbox through the shared inbox owner’s measured stage offset; it is his ruling, not an unresolved lead
  exception. Closed-inbox theme-menu resting-top placement and entry/exit click guards remain.


  Current projects-refresh contract: One reviewed Project setup binding serves onboarding/New Project/conversion-to-new;
  no generic create or clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing,
  and native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name
  only; refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong
  Storage purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical
  move remain distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account
  choices. Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork
  recovery and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive
  pause and last-good protection. The exact consumer contract is UCC-215/WM-101 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Defines visible PM7 presentation and interactions.
split_recommended: false
depends_on:
- DL-255
- UCC-209
- UCC-210
- UCC-211
- UIW-045
unblocks: []
acceptance_criteria:
- Every one of 468 binding families resolves its declared command/local disposition with unique control identity
  and valid Settings IDs.
- All eleven new production-intent rows have typed requests/results/availability/accessibility/effect evidence
  requirements and one handler.
- Touch covers each admitted action once; Stop all and all reused terminal/Settings routes retain their owner
  identity without native-certification promotion.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q13/CC5: the owner-backed work dock provider gives a live process
  and the next pending scheduled run a 60000 ms presentation lifetime from first exposure in that thread’s
  dock projection. Key freshness by thread, work identity and run start/occurrence time; repaint or returning
  to the same run does not restart it, while a restarted/new occurrence gets a new lifetime. At elapsed >=60000
  the non-needs line leaves. Needs-you lines bypass expiry and remain until the owning question/input is answered.
  One next-expiry timer requests a redraw; it owns no work, schedule or persisted state and expiry never stops/cancels/deletes
  work. Existing dock priority, at-most-three budget and transcript visibility gates remain; full work remains
  reachable through Activity and the panel. Q12 amends G4: every Project’s Resources includes This computer
  and Puppet Master’s own services, which are shared and belong to no individual Project, alongside that Project’s
  own servers. An empty Project says that nothing in this Project is running, above the shared rows; it does
  not look empty or report another Project’s work as its own. Shared machines show only environments with running
  work. Metadata/freshness is available on tab entry; the existing visible-only 2 s sampling owner remains.
  Permission, exact host/environment identity and stale disclosure remain authoritative; shared read scope
  creates no Stop/Restart/Stop all or service-control authority.'
- 'DL-259, Jared 2026-10-31: Q2 A: Jared confirmed on 2026-10-31 that staged toasts stay below the open bell
  inbox through the shared inbox owner’s measured stage offset; it is his ruling, not an unresolved lead exception. Closed-inbox theme-menu
  resting-top placement and entry/exit click guards remain.'
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-215; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- "scripts/pm-shard-plans.py"
- "scripts/pm-plan-index.py"
- "scripts/pm7-build-check.py"
- "scripts/pm-plans-verify.py"
risk_class: owner_drift
reasoning_tier: high
context_scope: pm7_build_20261029
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "DL-260/DL-280 source lineage only (no product DOM or implementation obligation): data-work-act, act.* and goto were concept action-emission spellings used by the source audit; product coverage follows the actual Work controls and their declared owner bindings."
- "DL-260/DL-280 source lineage only (no product DOM or CSS obligation): #themeMenuWrap, MENU_GAP and --pmn-push were concept selector/paint shims. F3-447 owns the theme-menu resting-top anchor; F3-461 supplies the inbox owner’s resting/destination-height stage offset, update triggers and close cleanup."
- reports/pm7-build-20261029/IDS.md
- Concepts/Icon-Concepts/Opus5.5icon/README.md
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build-decisions/README.md — Jared's answers (2026-10-30)
- 'DL-260 implementation lineage only: Sources use PM_PROJECT_BOX/PM_TB_DENSITY for project controls, PM7_WORK_UI/PM_WORK
  for work, PM_PIP_EDITOR and the shared parts registry for Pip, and the existing Settings reveal route for
  System status owner links.'
- source_ref:chat:2026-11-03-projects-pass2-approved
- "DL-260 source lineage only (no product API or implementation obligation): PM_WORK was the concept work-projection adapter; dock eligibility and lifetime are DR-078/ACD-476 product presentation rules."
- "DL-260 source lineage only (no product API): PM7_WORK_UI/PM_WORK, clearFinished platform/thread:<id> and canSendInput/answer were concept route/view adapters; native owners retain exact command, view, prompt, generation and permission checks."
preserved_exact_tokens: []
negative_constraints:
- Do not treat concept JavaScript or static fixtures as native runtime certification.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-255, ContractName:Plans/UI_Command_Catalog.md#UCC-209, ContractName:Plans/UI_Command_Catalog.md#UCC-210, ContractName:Plans/UI_Command_Catalog.md#UCC-211, ContractName:Plans/UI_Wiring_Rules.md#UIW-045




Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.

## DL-270 storage health, record inspector and chat paging wiring

| Producer | Command | Disposition and target |
|---|---|---|
| settings.storage_retention.open, Settings > Advanced > Storage & Retention | `cmd.settings.open_storage_retention` | Existing row. The destination gains the Storage health section (SP-340); the section is a read-only projection, not a row. |
| Storage health > Reclaim space | `cmd.storage.compaction.request` | Existing row settings.storage_retention.compaction_request, shown as Reclaim space in Storage health (no settings row is relabelled); one action for the whole storage instance, with the result shown per storage group (store compaction is redb `compact()`). No second reclaim or compact command. |
| Storage diagnostics > Value row > Open value, which is the record inspector's entry (F3-666) | `cmd.storage.open_value` | Existing row storage.value.open gains the record-tab, decoded-field, redaction and viewer-mode checks. No new inspector command. |
| Any other control that opens a record in the inspector (a Ledger row, a log or audit row, a Raw view, Show raw data) | `cmd.storage.open_value` | One row per interactive element, each with its own ui_element_id, location and disabled projection and the same command and handler. Added by the owner document that defines the control; none is added here. |
| Chat history > Load 50 older (the fallback row), and the history list's near-top auto-load | `cmd.chat.load_older` | New production-intent row assistant.chat.history.load_older; sole future handlers::chat::load_older. One request fetches one sealed 50-item page from the render-page store. |
| Opening a chat thread | `cmd.chat.open_thread` | Existing row catalog.chat_open_thread gains the check that opening reads thread_head, the hot tail and the newest page and never replays events. |
| Expanding a collapsed section or tool output | `cmd.chat.toggle_message_details` | Existing row catalog.chat_toggle_message_details gains the check that the body loads on demand from the event log or payload store. |
| Last verified backup and what a restore would lose (Backup manager, Project and Server cards) | none (read-only projection) | No row. Refreshed by a completed `cmd.backup.verify`; catalog.backup_verify gains the reverse-consumer check. |
| Usage Ledger rows and drill-through | `cmd.usage.export`, `cmd.nav.open_usage_subject` | Existing rows gain the check that they resolve through the indexed ledger projection, never a raw scan or usage.jsonl (UF-108). |

`pm db dump`, `pm inspect`, `pm tail` and `pm export` are command-line tools, not UICommands, and have no row here; bulk export stays with `pm export`; copying one shown, redacted record as JSON is part of the record tab under `cmd.storage.open_value` (F3-666), with no row of its own. No new event is proposed: the new row is receipt-only, and the reclaim result rides the existing storage_maintenance_operation row and storage.compaction_lifecycle_changed event.

### WM-098 - Storage Health, Record Inspector And Chat Paging Wiring

```yaml
plan_unit_id: WM-098
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'DL-270 (SP-338, SP-339, SP-340, ACD-242, BRS-031) adds one production-intent row to Plans/Wiring_Matrix.production.json
  and amends eight existing ones; it adds no EventRecord, no peer reclaim, compact or inspector command and
  no Touch row. assistant.chat.history.load_older dispatches cmd.chat.load_older (sole handler handlers::chat::load_older)
  from the Load 50 older button and the history list''s near-top threshold, one request fetching one sealed
  50-item page from the thread''s render-page store. Reclaim space is the existing settings.storage_retention.compaction_request
  and keeps cmd.storage.compaction.request; the Storage health section is reached through settings.storage_retention.open.
  Storage health (about eight user-facing storage groups, each with one budget; usage against disk budget,
  reclaimable bytes, last compaction), the Last verified backup line and the restore-loss line are read-only
  projections with no command and no row (UIW-046). The record inspector opens a record through the existing
  cmd.storage.open_value; each further control that opens a record in it is its own element row on that command
  and handler, added by the owner document that defines the control. catalog.chat_open_thread reads thread_head,
  the hot tail and the newest page and never replays events; catalog.chat_toggle_message_details loads a body
  on demand; a completed cmd.backup.verify refreshes the Last verified backup line; the Usage Ledger rows resolve
  through an indexed projection. pm db dump, pm inspect, pm tail and pm export are command-line tools and have
  no row. Every row keeps its planned-handler and unavailable-candidate boundary: these are product wiring
  requirements, not native dispatcher, handler or storage evidence.


  Current projects-refresh contract: No project is genuine application scope, with a named fixed Computer after
  first message, lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart limits.
  Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage; source read
  grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local previews and receiver
  authority; maximum three automatic round trips. Two equal conversion choices share one manifest/copy-check/cutover/report/Undo
  engine; stop/fence Goal/Crew/Plan/timers and use linked destination records by default. No new work plus
  seven days bounds chat Undo, not independent canonical custody. Screen use is off until exact chat/app/controller/disclosure
  admission, with one targeted Stop. The exact consumer contract is UCC-216/WM-102 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Wires the visible Storage health actions, the record inspector entry and the chat
  Load 50 older control.
split_recommended: false
depends_on:
- DL-270
- SP-338
- SP-339
- SP-340
- ACD-242
- BRS-031
- UF-108
- UCC-212
- CS-107
- WM-096
unblocks: []
acceptance_criteria:
- The Load 50 older control has one command, one sole handler, a disabled reason from the closed set and a
  reverse consumer.
- Reclaim space reuses cmd.storage.compaction.request; no second reclaim or compact command is registered.
- Storage health and the Last verified backup line are projections with no production row.
- Opening a thread and loading older pages never replay events, and the Load 50 older control is required,
  not optional.
- The inspector opens through cmd.storage.open_value and writes no mirror file.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-216; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-new-contracts-verify.py
- python3 scripts/pm-plan-index.py validate
risk_class: storage_wiring_projection_vs_command_drift
reasoning_tier: high
context_scope: dl270_storage_wiring
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: static_wiring_intent_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-270
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- cmd.chat.load_older
- cmd.storage.compaction.request
- cmd.storage.open_value
- Load 50 older
- pm db dump
negative_constraints:
- Do not register a second reclaim, compact or inspector command.
- Do not give a read-only projection a production row or a fabricated command.
- Do not claim native or event admission from production-intent wiring.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-270, ContractName:Plans/storage-plan.md#SP-340, ContractName:Plans/UI_Command_Catalog.md#UCC-212, ContractName:Plans/UI_Wiring_Rules.md#UIW-046


### WM-099 — Footage auth and Free Models route producers

```yaml
plan_unit_id: WM-099
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'WM-099. DL-272: onboarding.free_models.route.disable is the shared Free Models row’s Turn
  off control, including the Settings-guided rerun of that same renderer. It dispatches cmd.free_models.route.disable
  to handlers::models::disable_free_route using CS-108’s typed request/result; native dispatch remains unavailable
  until its owner exists. CS-108’s typed request and result own the payload contract. Existing catalog.auth_profile_sign_in
  handles the native-Client protected Sign in and browser fallback with exact Client/control-network/return
  identity; connector writes remain RAS-015’s owner. Pair approval, repository/name retry, endpoint checks,
  proxy configuration file and download/copy keep their existing owners and local action dispositions; no second
  handler or event is introduced.


  Current projects-refresh contract: Exactly five Settings primaries consume offered level/key, the single
  resolver, per-setting CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere.
  Human rows edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project
  versions and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. The exact
  consumer contract is UCC-214/WM-100 and Plans/projects_refresh_command_bindings.json. Historical schema/hash/replay
  resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified; unavailable
  handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Defines user-visible setup/feedback or its exact owner-routed control.
split_recommended: false
depends_on:
- DL-272
- MS-121
- MA-045
unblocks: []
acceptance_criteria:
- 'DL-272: onboarding.free_models.route.disable is the shared Free Models row’s Turn off control, including
  the Settings-guided rerun of that same renderer. It dispatches cmd.free_models.route.disable to handlers::models::disable_free_route
  using CS-108’s typed request/result; native dispatch remains unavailable until its owner exists. CS-108’s
  typed request and result own the payload contract. Existing catalog.auth_profile_sign_in handles the native-Client
  protected Sign in and browser fallback with exact Client/control-network/return identity; connector writes
  remain RAS-015’s owner. Pair approval, repository/name retry, endpoint checks, proxy configuration file and
  download/copy keep their existing owners and local action dispositions; no second handler or event is introduced.'
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-214; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm7-canon-check.py
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: owner_identity_and_truthful_feedback
reasoning_tier: high
context_scope: pm7_footage_review_20261101
implementation_surfaces:
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01
- Concepts/onboarding/opus-5.5 at7d2dd568be76874ff8b4d3e82bad3701226d248c (source lineage only)
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- WM-099
- cmd.free_models.route.disable
negative_constraints:
- Do not infer native handlers, trust, success, credential authority or governance readiness from a concept
  or static fixture.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Wiring_Matrix.md
```

### WM-100 - Projects Refresh Settings

```yaml
plan_unit_id: WM-100
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'Exactly five Settings primaries consume offered level/key, the single resolver, per-setting
  CAS, exact owner readback and return. All chats/All editors/All terminals uses Everywhere. Human rows
  edit their origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project versions
  and sole owner. Computer installations, credentials and protected source trust never travel in copy.
  Origin-word/Details/Changed/Varies menus are local. Commands & Shortcuts retains exactly eight commands.*
  local owner actions through handlers::commands::apply_local_action, not cmd.commands.custom.*. Exact
  command identities: cmd.persona.save_as_override, cmd.mcp.server.copy, cmd.skill.copy, cmd.plugin.copy_configuration,
  cmd.server.settings_home.move, cmd.server.settings_peer_trust, cmd.settings.open, cmd.persona.create,
  cmd.persona.delete, cmd.persona.duplicate, cmd.persona.export, cmd.persona.import, cmd.persona.select,
  cmd.persona.update, cmd.settings.export, cmd.settings.transaction.apply, cmd.settings.transaction.preview,
  cmd.settings.transaction.rollback, cmd.editor.appearance.set. Native availability remains handler_unavailable.
  Resolve the selected WorkflowScopeV2: application has an actual Server/Computer, scope_partition=app
  and project_id=null, with owner-required thread or pre-message draft and Host/root identity. Server-owned
  pause/trust/home operations use their actual Server scope without fabricating a thread; view-only and
  metadata reads require only their declared owner targets. Project operations use actual immutable Project
  identity. Never use focus, an empty ID, a sentinel Project, HOME or CWD as authority. Permissions PS-144–148
  alone composes actual human|mode|build_grant evidence with retained FileSafe, trust, secrets, capabilities,
  root and parent/receiver ceilings. An app chat or copied receipt conveys no Project mutation/build-grant
  authority. Validate the exact operation-declared source/target refs and revisions/hashes. Mutation/execution
  rechecks the sole writer/lease, permission and Stop/pause/revocation generations at entry and immediately
  before effect. Read/navigation/local paths validate their declared read target/source/view generation;
  they do not demand a write lease merely to inspect. Owner-admitted stale/as-of read-only presentation
  never claims fresh authority or enables effects. Same idempotency key/digest returns the original result;
  conflict or dedupe unavailable performs no effect. Preserve initiating Client, captured source scope/object,
  invocation/correlation token, route, focus, context revision and continuation generation/expiry; return
  the exact owner result, refusal or paused recovery there. Never retarget to a newly focused tab. A late
  capture, attachment or draft insertion preserves both the originating thread AND composer destination,
  or refuses before draft mutation. Every selected request/result/source and active writer/read/backup/retention
  graph is adopted together or remains unavailable. Plans/projects_refresh_command_bindings.json enumerates
  exact commands, local actions, schema pointers, handlers, selectors and producer contracts; expected_event_types=[]
  for each new primary grants no event admission. Native handlers, runtime receipts, visual/accessibility
  evidence and governance certification remain unproved. The matrix retains existing ui_element_id identities
  and adds reverse consumers to them. A new primary has one production row; existing distinct legacy UI
  producer rows remain their explicit control identities, with the same canonical command and sole handler.
  Typed local actions have no production mutation row. P11 Import from another app remains non_dispatch
  with not here yet. Every action is discovered from the stable extraction inventory and has exactly one
  partial Touch action row. Protected SSH is owned by SRV-018/RAS-017: cmd.server.ssh.trust -> handlers::server::ssh_host_trust
  and cmd.server.ssh.public_key.install -> handlers::server::ssh_public_key_install use the selected Server
  SshHostTrustCommandRequestV1/ResultV1 and SshPublicKeyInstallCommandRequestV1/ResultV1. Both have preview|apply
  phases on the initiating active Client; preview is bounded read-only and apply requires a protected
  human decision even in YOLO. Host trust pins the exact host/port/key observation; a changed key blocks
  the old preview until a fresh explicit replacement preview and protected human decision show both old
  and new fingerprints. Installation uses only the shared-list public-key ref, exact remote account and
  observed authorized_keys CAS, preserves entries, rejects weak keys before reuse and authenticates readback;
  unknown effect reconciles before retry. No private key/password, Client pairing, PM claim, provisioning
  or remote-ingress authority travels. Native absence remains handler_unavailable; neither command admits
  an EventRecord. SSH executes in actual Server application scope; any initiating Project/draft is descriptive,
  and the unmanaged remote host has no fabricated PM Server identity. Actor is human_gui or human_palette.
  Missing caller after settlement is caller_unavailable with original result/work still discoverable,
  never an assertion that the completed effect vanished.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- SSYS-059
- SSYS-060
- SSYS-061
- SSYS-062
- SSYS-063
- SSYS-065
- SRV-016
- UCC-214
- SRV-018
- RAS-017
unblocks: []
acceptance_criteria:
- Exactly five Settings primaries consume offered level/key, the single resolver, per-setting CAS, exact
  owner readback and return. All chats/All editors/All terminals uses Everywhere. Human rows edit their
  origin; agent edits use SSYS-065. Library things retain their home/reach/whole Project versions and
  sole owner. Computer installations, credentials and protected source trust never travel in copy. Origin-word/Details/Changed/Varies
  menus are local. Commands & Shortcuts retains exactly eight commands.* local owner actions through handlers::commands::apply_local_action,
  not cmd.commands.custom.*.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result,
  per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing
  adopted source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept
  evidence proves no native dispatch, storage, visual, event or readiness fact.
- Protected SSH preview applies no trust/key effect; wrong active Client, changed host key, weak key or
  stale authorized_keys refuses.
- Each protected SSH primary has one Server handler, selected request/result, production/PM7 producer
  and independently discovered Touch action; replay cannot repeat remote installation.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_settings
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- A-F01
- A-F05
- A-F03
- A-F04
- A-F08
- A-F10
- B-F01
- B-F02
- B-F03
- E-F05
- E-F09
- C-F01
- projects-refresh-20261030/pass2/plans-edit-requests/PHASE2-BRIEF.md#known-corrections
- Plans/Server_System.md#SRV-018; Plans/Remote_Access_System.md#RAS-017; Fb-ACE01/Fc-ACE01
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
- cmd.server.ssh.trust
- cmd.server.ssh.public_key.install
- handlers::server::ssh_host_trust
- handlers::server::ssh_public_key_install
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied
  content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Personas.md
- Plans/MCP_Integration.md
- Plans/Skills_System.md
- Plans/Plugins_System.md
- Plans/Server_System.md
- Plans/Server_System.md
- Plans/Settings_System.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Personas.md
- Plans/Settings_System.md
- Plans/Settings_System.md
- Plans/Settings_System.md
```


ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-100, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-214

### WM-101 - Projects Refresh Projects

```yaml
plan_unit_id: WM-101
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'One reviewed Project setup binding serves onboarding/New Project/conversion-to-new; no generic
  create or clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing,
  and native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name
  only; refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong
  Storage purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical
  move remain distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account
  choices. Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork
  recovery and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive
  pause and last-good protection. Exact command identities: cmd.project.rename, cmd.source_control.repository.inspect,
  cmd.source_control.remote.add, cmd.source_control.remote.sync, cmd.backup.archive.retrieve, cmd.backup.browse,
  cmd.backup.cancel, cmd.backup.delete, cmd.backup.destination.add, cmd.backup.destination.discover, cmd.backup.destination.remove,
  cmd.backup.destination.test, cmd.backup.destination.update, cmd.backup.export, cmd.backup.extract, cmd.backup.file.compare,
  cmd.backup.file.download, cmd.backup.open_details, cmd.backup.open_history, cmd.backup.policy.update, cmd.backup.project.create,
  cmd.backup.protect, cmd.backup.prune, cmd.backup.recovery_key.acknowledge_saved, cmd.backup.recovery_key.copy,
  cmd.backup.recovery_key.export, cmd.backup.recovery_key.print, cmd.backup.recovery_key.reencrypt, cmd.backup.recovery_key.rotate,
  cmd.backup.recovery_key.test, cmd.backup.retention.preview, cmd.backup.retry, cmd.backup.server.create, cmd.backup.test_restore,
  cmd.backup.unlock, cmd.backup.verify, cmd.forge.connection.reauthorize, cmd.forge.mirror.connect, cmd.forge.mirror.detach,
  cmd.forge.mirror.inspect, cmd.forge.mirror.sync, cmd.forge.pipeline.approve, cmd.forge.pipeline.cancel, cmd.forge.pipeline.list,
  cmd.forge.pipeline.open_in_browser, cmd.forge.pipeline.artifact.download, cmd.forge.pipeline.secret.set,
  cmd.forge.pipeline.secret.remove, cmd.forge.pipeline.variable.set, cmd.forge.pipeline.variable.remove, cmd.forge.pipeline.open_job,
  cmd.forge.pipeline.open_logs, cmd.forge.pipeline.refresh, cmd.forge.pipeline.retry, cmd.forge.pipeline.run,
  cmd.forge.release.asset.download, cmd.forge.release.list, cmd.forge.repository.create, cmd.forge.repository.fork,
  cmd.forge.repository.list, cmd.forge.repository.open_in_browser, cmd.forge.repository.delete, cmd.forge.repository.policy.apply,
  cmd.forge.repository.policy.preview, cmd.forge.repository.refresh, cmd.forge.review.approve, cmd.forge.review.checkout,
  cmd.forge.review.checks, cmd.forge.review.close, cmd.forge.review.comment, cmd.forge.review.create, cmd.forge.review.mark_ready,
  cmd.forge.review.merge, cmd.forge.review.open, cmd.forge.review.open_in_browser, cmd.forge.review.refresh,
  cmd.forge.review.reopen, cmd.forge.review.request_changes, cmd.forge.review.thread.list, cmd.forge.review.thread.reopen,
  cmd.forge.review.thread.reply, cmd.forge.review.thread.resolve, cmd.forge.review.version.compare, cmd.forge.review.version.open,
  cmd.forge.runner.registration.apply, cmd.forge.runner.remove, cmd.forge.webhook.delivery.list, cmd.forge.webhook.redeliver,
  cmd.git.push, cmd.jujutsu.git.clone, cmd.jujutsu.git.push, cmd.project.add_existing, cmd.project.archive,
  cmd.project.chain_wizard_open_deferred, cmd.project.unarchive, cmd.project.duplicate_configuration, cmd.project.duplicate_with_history,
  cmd.project.execution_host.select, cmd.project.execution_policy.set, cmd.project.home_server.set, cmd.project.move.cancel,
  cmd.project.move.pause, cmd.project.move.preflight, cmd.project.move.resume, cmd.project.move.retry, cmd.project.move.rollback,
  cmd.project.move.start, cmd.project.new_github_repo, cmd.project.new_local, cmd.project.open, cmd.project.resume_creation,
  cmd.project.open_settings, cmd.project.refresh, cmd.project.remove, cmd.project.source_location.add, cmd.project.source_location.remove,
  cmd.project.source_location.set_primary, cmd.project.source_location.test, cmd.project.source_location.update,
  cmd.project_template.create_project, cmd.project_template.delete, cmd.project_template.rename, cmd.project_template.save,
  cmd.restore.cancel, cmd.restore.open_details, cmd.restore.preview, cmd.restore.project_as_new, cmd.restore.project_in_place,
  cmd.restore.retry, cmd.restore.rollback, cmd.restore.selective, cmd.restore.server_full, cmd.source_control.accept_commit_group,
  cmd.source_control.backend.detect, cmd.source_control.backend.select, cmd.source_control.branch.create, cmd.source_control.branch.switch,
  cmd.source_control.checkpoint.create, cmd.source_control.checkpoint.inspect, cmd.source_control.checkpoint.restore,
  cmd.source_control.diff.open, cmd.source_control.generate_commit_message, cmd.source_control.graph_filter,
  cmd.source_control.graph.filter, cmd.source_control.graph_focus, cmd.source_control.graph.focus, cmd.source_control.graph.layout,
  cmd.source_control.history.open, cmd.source_control.history_open_commit, cmd.source_control.mark_conflict_resolved,
  cmd.source_control.open_conflict, cmd.source_control.open_merge_editor, cmd.source_control.open_review, cmd.source_control.remote.fetch,
  cmd.source_control.remote.publish, cmd.source_control.repository.bind, cmd.source_control.repository.clone,
  cmd.source_control.repository.unbind, cmd.source_control.resolve_conflict_side, cmd.source_control.review.filter,
  cmd.source_control.review.open, cmd.source_control.review.swap, cmd.source_control.select_tab, cmd.source_control.set_compare_target,
  cmd.source_control.stash, cmd.source_control.stash.apply, cmd.source_control.stash.create, cmd.source_control.stash.drop,
  cmd.source_control.stash.list, cmd.source_control.stash.pop, cmd.source_control.status.refresh, cmd.source_control.suggest_commit_batches,
  cmd.source_control.suggest_commit_groups, cmd.source_control.toggle_generated_filter, cmd.source_control.workspace.create,
  cmd.source_control.workspace.list, cmd.source_control.workspace.open, cmd.source_control.workspace.remove,
  cmd.source_control.workspace.switch, cmd.project.delete_data, cmd.source_control.remote.update, cmd.source_control.branch.delete,
  cmd.forge.review.edit, cmd.project.switch_active_tab, cmd.project.open_in_new_workspace_tab. Native availability
  remains handler_unavailable. Resolve the selected WorkflowScopeV2: application has an actual Server/Computer,
  scope_partition=app and project_id=null, with owner-required thread or pre-message draft and Host/root identity.
  Server-owned pause/trust/home operations use their actual Server scope without fabricating a thread; view-only
  and metadata reads require only their declared owner targets. Project operations use actual immutable Project
  identity. Never use focus, an empty ID, a sentinel Project, HOME or CWD as authority. Permissions PS-144–148
  alone composes actual human|mode|build_grant evidence with retained FileSafe, trust, secrets, capabilities,
  root and parent/receiver ceilings. An app chat or copied receipt conveys no Project mutation/build-grant
  authority. Validate the exact operation-declared source/target refs and revisions/hashes. Mutation/execution
  rechecks the sole writer/lease, permission and Stop/pause/revocation generations at entry and immediately
  before effect. Read/navigation/local paths validate their declared read target/source/view generation; they
  do not demand a write lease merely to inspect. Owner-admitted stale/as-of read-only presentation never claims
  fresh authority or enables effects. Same idempotency key/digest returns the original result; conflict or
  dedupe unavailable performs no effect. Preserve initiating Client, captured source scope/object, invocation/correlation
  token, route, focus, context revision and continuation generation/expiry; return the exact owner result,
  refusal or paused recovery there. Never retarget to a newly focused tab. A late capture, attachment or draft
  insertion preserves both the originating thread AND composer destination, or refuses before draft mutation.
  Every selected request/result/source and active writer/read/backup/retention graph is adopted together or
  remains unavailable. Plans/projects_refresh_command_bindings.json enumerates exact commands, local actions,
  schema pointers, handlers, selectors and producer contracts; expected_event_types=[] for each new primary
  grants no event admission. Native handlers, runtime receipts, visual/accessibility evidence and governance
  certification remain unproved. The matrix retains existing ui_element_id identities and adds reverse consumers
  to them. A new primary has one production row; existing distinct legacy UI producer rows remain their explicit
  control identities, with the same canonical command and sole handler. Typed local actions have no production
  mutation row. P11 Import from another app remains non_dispatch with not here yet. Every action is discovered
  from the stable extraction inventory and has exactly one partial Touch action row.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- PJCT-009
- PJCT-010
- PJCT-011
- PJCT-012
- SCS-025
- FGI-023
- FGI-024
- BRS-032
- BRS-033
- UCC-215
unblocks: []
acceptance_criteria:
- One reviewed Project setup binding serves onboarding/New Project/conversion-to-new; no generic create or
  clone wrapper. Preserve all nine historical registration kinds, add owner-verified mounted_existing, and
  native clone plus acquisition provenance for online_import/fork_contribute. Rename changes display name only;
  refresh remains nullable-Project registry read; remove remains list-only and delete_data remains strong Storage
  purge. Inspection is read-only evidence, not a linked origin. Source-location repoint and physical move remain
  distinct. Starters/My starters are file sets; Saved setups are detached own values/things/account choices.
  Preserve FO-22 and live DL-273 service admission, Git/JJ capabilities, exact remote-create/fork recovery
  and all receipt joins. Backups use first-policy absent-key CAS, Standard plus Advanced, archive pause and
  last-good protection.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result,
  per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing adopted
  source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept evidence
  proves no native dispatch, storage, visual, event or readiness fact.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_projects
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- E-F01
- E-F02
- E-F03
- E-F04
- E-F05
- E-F06
- E-F07
- E-F08
- E-F09
- B-F15
- D-F04
- C-F01
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Project_System.md
- Plans/Source_Control_System.md
- Plans/Source_Control_System.md
- Plans/Source_Control_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
- Plans/Backup_Restore_System.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-101, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-215

### WM-102 - Projects Refresh No Project

```yaml
plan_unit_id: WM-102
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'No project is genuine application scope, with a named fixed Computer after first message,
  lazy visible chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart
  limits. Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage;
  source read grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local
  previews and receiver authority; maximum three automatic round trips. Two equal conversion choices share
  one manifest/copy-check/cutover/report/Undo engine; stop/fence Goal/Crew/Plan/timers and use linked
  destination records by default. No new work plus seven days bounds chat Undo, not independent canonical
  custody. Screen use is off until exact chat/app/controller/disclosure admission, with one targeted Stop.
  Exact command identities: cmd.chat.place.set, cmd.chat.move.preview, cmd.chat.move.apply, cmd.chat.move.resume,
  cmd.chat.move.cancel, cmd.chat.move.undo.preview, cmd.chat.move.undo.apply, cmd.chat.continue_elsewhere,
  cmd.chat.incoming.accept, cmd.chat.incoming.decline, cmd.chat.chat_folder.open, cmd.chat.chat_folder.delete,
  cmd.computer_use.stop, cmd.thread.request, cmd.thread.spawn, cmd.chat.load_older, cmd.chat.create_restore_point,
  cmd.chat.delete_restore_point, cmd.browser.component.insert_at_cursor, cmd.browser.component.mode.set_default,
  cmd.browser.open_devtools, cmd.chat.attachment.details, cmd.chat.attachment.freeze_reference, cmd.chat.attachment.open,
  cmd.chat.attachment.remove, cmd.chat.attachment.retry, cmd.chat.attachment.save_to_project, cmd.chat.composer.destination.clear,
  cmd.chat.teach.cancel, cmd.chat.teach.confirm, cmd.chat.teach.open_memory, cmd.chat.todos.open, cmd.chat.todos.open_work,
  cmd.chat.todos.toggle_parent, cmd.chat.attachment.add, cmd.chat.attachment.download, cmd.chat.composer.destination.set,
  cmd.browser.capture.full_to_chat, cmd.browser.capture.region_to_chat, cmd.browser.component.pick, cmd.browser.component.send_now,
  cmd.browser.component.add_to_composer, cmd.chat.teach.capture, cmd.chat.eli5.set, cmd.chat.revert, cmd.chat.thread.regenerate_title,
  cmd.auth_profile.cancel, cmd.auth_profile.open_official_page, cmd.auth_profile.rename, cmd.auth_profile.retry,
  cmd.auth_profile.revoke, cmd.auth_profile.select, cmd.auth_profile.sign_in, cmd.auth_profile.sign_out,
  cmd.auth_profile.submit_code, cmd.auth_profile.transfer.apply, cmd.auth_profile.transfer.preview, cmd.auth_profile.verify,
  cmd.browser.add_full_screenshot_to_chat, cmd.browser.add_screenshot_to_chat, cmd.browser.add_selection_full_screenshot_to_chat,
  cmd.browser.add_selection_screenshot_to_chat, cmd.browser.add_selection_to_chat, cmd.browser.detach_browser_tab,
  cmd.browser.focus_browser_tab, cmd.browser.keep_closed, cmd.browser.let_agent_continue, cmd.browser.navigate,
  cmd.browser.open_detached_preview, cmd.browser.open_workspace_preview, cmd.browser.page.activate, cmd.browser.page.close,
  cmd.browser.page.create, cmd.browser.page.evaluate, cmd.browser.page.representation.capture, cmd.browser.page.representation.delta,
  cmd.browser.page.representation.query, cmd.browser.pause_agent, cmd.browser.pick_element_for_chat, cmd.browser.program.cancel,
  cmd.browser.program.inspect, cmd.browser.program.pause, cmd.browser.program.resume, cmd.browser.program.run,
  cmd.browser.promote_to_normal_browsing, cmd.browser.reload, cmd.browser.reopen, cmd.browser.retry, cmd.browser.revoke_share_with_agent,
  cmd.browser.share_with_agent, cmd.browser.stop_agent_keep_browser, cmd.browser.take_over, cmd.browser.toggle_devtools_dock,
  cmd.browser.workspace.close, cmd.browser.workspace.create, cmd.browser.workspace.reset, cmd.chat.apply_code_block,
  cmd.chat.archive, cmd.chat.branch_from_restore, cmd.chat.close_thread_context_details, cmd.chat.compact_context,
  cmd.chat.context_lens.apply_subcompact, cmd.chat.context_lens.clear_selection, cmd.chat.context_lens.revert_subcompact,
  cmd.chat.context_lens.set_mode, cmd.chat.context_lens.toggle, cmd.chat.context_lens.toggle_message_selection,
  cmd.chat.context_lens.turn_off, cmd.chat.copy_code_block, cmd.chat.copy_message, cmd.chat.debug_investigation.dismiss,
  cmd.chat.debug_investigation.promote, cmd.chat.delete, cmd.chat.edit_last_user_message, cmd.chat.effort,
  cmd.chat.export, cmd.chat.export_investigation_bundle, cmd.chat.focus_thread_context_details, cmd.chat.insert_code_block,
  cmd.chat.memory.dedup_sweep, cmd.chat.memory.discard, cmd.chat.memory.edit, cmd.chat.memory.pin, cmd.chat.memory.preview_capsule,
  cmd.chat.memory.prune_archive, cmd.chat.memory.rebuild_lexical_index, cmd.chat.memory.rebuild_semantic_index,
  cmd.chat.memory.summarize_monthly, cmd.chat.memory.toggle_auto_save_unverified, cmd.chat.memory.verification_sweep,
  cmd.chat.memory.verify, cmd.chat.mode, cmd.chat.model, cmd.chat.new, cmd.chat.open_debug_target_picker,
  cmd.chat.open_thread, cmd.chat.open_thread_context_details, cmd.chat.pin,
  cmd.chat.platform, cmd.chat.queue.remove, cmd.chat.rename, cmd.chat.resend_last_user_message, cmd.chat.retry_message,
  cmd.chat.revoke_investigation_item, cmd.chat.rewind, cmd.chat.run_user_command, cmd.chat.search, cmd.chat.send,
  cmd.chat.settings, cmd.chat.stop, cmd.chat.switch_thread, cmd.chat.toggle_message_details, cmd.chat.web.cancel,
  cmd.chat.web.crawl, cmd.chat.web.extract, cmd.chat.web.fetch, cmd.chat.web.help, cmd.chat.web.map, cmd.chat.web.request_again,
  cmd.chat.web.research, cmd.chat.web.search, cmd.chat.worktree, cmd.chat.worktree.create,
  cmd.chat.worktree.info, cmd.chat.worktree.merge, cmd.chat.worktree.pr, cmd.chat.worktree.remove, cmd.chat.worktree.unbind,
  cmd.file.copy_full_path, cmd.file.copy_nodes, cmd.file.copy_path, cmd.file.copy_relative_path, cmd.file.cut_nodes,
  cmd.file.delete, cmd.file.expand_capped, cmd.file.new_file, cmd.file.new_folder, cmd.file.open, cmd.file.open_in_system_default,
  cmd.file.open_with, cmd.file.paste_nodes, cmd.file.refresh, cmd.file.rename, cmd.file.reveal, cmd.file.save_local_copy,
  cmd.integration.connection.activate, cmd.integration.connection.add, cmd.integration.connection.open_details,
  cmd.integration.connection.remove, cmd.integration.connection.test, cmd.integration.connection.update,
  cmd.terminal.clear_scrollback, cmd.terminal.focus, cmd.terminal.kill_session, cmd.terminal.open, cmd.terminal.rerun,
  cmd.terminal.restart_replace, cmd.terminal.reveal, cmd.terminal.show, cmd.terminal.terminate_session,
  cmd.terminal.allow_agent_input, cmd.terminal.deny_agent_input, cmd.terminal.hand_back, cmd.terminal.interrupt,
  cmd.terminal.stop_agent, cmd.terminal.take_over, cmd.terminal.appearance.set, cmd.terminal.appearance.import_scheme,
  cmd.terminal.clear, cmd.terminal.revoke_agent_input, cmd.terminal.send_signal, cmd.chat.queue.send_now,
  cmd.chat.processes.open. cmd.chat.worktree.bind_existing is not one of them: DL-335 retires it as a non-alias
  because UCC-058 forbids exposing it, and its Touch row TCP-FB-259 stays blocked. APR-002 retires
  cmd.chat.plan_thoroughness as a non-alias and its Touch row TCP-FB-234 stays blocked. Native availability remains
  handler_unavailable. Resolve the selected WorkflowScopeV2:
  application has an actual Server/Computer, scope_partition=app and project_id=null, with owner-required
  thread or pre-message draft and Host/root identity. Server-owned pause/trust/home operations use their
  actual Server scope without fabricating a thread; view-only and metadata reads require only their declared
  owner targets. Project operations use actual immutable Project identity. Never use focus, an empty ID,
  a sentinel Project, HOME or CWD as authority. Permissions PS-144–148 alone composes actual human|mode|build_grant
  evidence with retained FileSafe, trust, secrets, capabilities, root and parent/receiver ceilings. An
  app chat or copied receipt conveys no Project mutation/build-grant authority. Validate the exact operation-declared
  source/target refs and revisions/hashes. Mutation/execution rechecks the sole writer/lease, permission
  and Stop/pause/revocation generations at entry and immediately before effect. Read/navigation/local
  paths validate their declared read target/source/view generation; they do not demand a write lease merely
  to inspect. Owner-admitted stale/as-of read-only presentation never claims fresh authority or enables
  effects. Same idempotency key/digest returns the original result; conflict or dedupe unavailable performs
  no effect. Preserve initiating Client, captured source scope/object, invocation/correlation token, route,
  focus, context revision and continuation generation/expiry; return the exact owner result, refusal or
  paused recovery there. Never retarget to a newly focused tab. A late capture, attachment or draft insertion
  preserves both the originating thread AND composer destination, or refuses before draft mutation. Every
  selected request/result/source and active writer/read/backup/retention graph is adopted together or
  remains unavailable. Plans/projects_refresh_command_bindings.json enumerates exact commands, local actions,
  schema pointers, handlers, selectors and producer contracts; expected_event_types=[] for each new primary
  grants no event admission. Native handlers, runtime receipts, visual/accessibility evidence and governance
  certification remain unproved. The matrix retains existing ui_element_id identities and adds reverse
  consumers to them. A new primary has one production row; existing distinct legacy UI producer rows remain
  their explicit control identities, with the same canonical command and sole handler. Typed local actions
  have no production mutation row. P11 Import from another app remains non_dispatch with not here yet.
  Every action is discovered from the stable extraction inventory and has exactly one partial Touch action
  row. The T-186 executable screen census is exactly computer.screen -> tools::computer::screen, computer.pointer
  -> tools::computer::pointer and computer.keys -> tools::computer::keys. Plans/computer_use_contracts.schema.json
  selects ComputerScreenRequestV1/ResultV1, ComputerPointerRequestV1/ResultV1 and ComputerKeysRequestV1/ResultV1.
  These three plus the six projects.* read tools make nine Tools dispatch identities; computer.* is a
  family selector, and cmd.computer_use.stop remains the sole separate Stop control, never a fourth tool.
  Per-action schema/native mapping/ActiveToolNamespaceReceipt and session/controller/app/observation/geometry/permission/disclosure/Stop
  joins precede capture/input. Protected surfaces cannot be captured or controlled; images remain scrubbed
  transient provider inputs, and exact effect policy gates sends/purchases/installs/deletion/publication.
  Matching replay never repeats input, unknown effect reconciles, and late results retain the initiating
  target/return. Missing schema/source/native capability remains unavailable and admits no event.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- ACD-508
- ACD-509
- ACD-510
- ACD-511
- OSI-439
- UCC-216
- T-186
unblocks: []
acceptance_criteria:
- No project is genuine application scope, with a named fixed Computer after first message, lazy visible
  chat folder and no invented Project/Vault. Admit ordinary files/browser/editor/terminal/tools/notebook/history/recovery
  under exact app roots and owner versions, retaining private notebook/memory isolation and counterpart
  limits. Six projects.* read tools return explicit requested/looked_in/not_looked_in/partial coverage;
  source read grants do not authorize writes. Existing cmd.thread.request/spawn Send uses current local
  previews and receiver authority; maximum three automatic round trips. Two equal conversion choices share
  one manifest/copy-check/cutover/report/Undo engine; stop/fence Goal/Crew/Plan/timers and use linked
  destination records by default. No new work plus seven days bounds chat Undo, not independent canonical
  custody. Screen use is off until exact chat/app/controller/disclosure admission, with one targeted Stop.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result
  (request_schema_ref and result_schema_ref), per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing
  adopted source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept
  evidence proves no native dispatch, storage, visual, event or readiness fact.
- 'Exactly nine agent tool identities are bound: six projects.* reads and three computer.* screen tools;
  no extra command, local action or Stop tool.'
- Stale controller/window/geometry or missing disclosure/native mapping refuses before capture/input;
  protected surfaces never reach provider, unknown effects reconcile and exact replay never repeats input.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_no_project
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- A-F06
- A-F07
- C-F01
- B-F04
- B-F05
- B-F06
- B-F07
- B-F08
- B-F09
- B-F10
- B-F11
- B-F12
- C-F02
- C-F03
- C-F04
- C-F05
- C-F10
- C-F11
- D-F05
- projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#phase-2-owner-corrections
- Plans/Tools.md#T-186 executable tool census, version 1.0.0
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
- computer.screen
- computer.pointer
- computer.keys
- tools::computer::screen
- tools::computer::pointer
- tools::computer::keys
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied
  content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
- Plans/Tools.md
- Plans/orchestrator-subagent-integration.md
- Plans/orchestrator-subagent-integration.md
- Plans/assistant-chat-design.md
- Plans/assistant-chat-design.md
```
ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-102, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-216

### WM-103 - Projects Refresh Automation

```yaml
plan_unit_id: WM-103
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'One Permissions admission distinguishes actual human, task mode and human-approved build_grant.
  YOLO permits ordinary push/publish and needed create without another ordinary yes; force-with-lease only
  on a PM-created-for-this-work branch, never main/default/protected. Retain risky asks outside an exact grant-created-resource
  exception and retain FileSafe/trust/secrets/DAE/capabilities/explicit Always. Approve/expand/renew a Project
  build grant remains human-only and binds exact Plan/hash/build/resources/permission/Stop; cleanup requires
  verified created UID/generation. What the build did is the existing ObservableWork/History projection; Start/Stop
  stay with the run owner, no new build event/log engine. Preview, target/receipt links and truthful Undo/No
  safe Undo remain visible. Exact command identities: cmd.permissions.create_computer_rule, cmd.build_grant.preview,
  cmd.build_grant.approve, cmd.build_grant.revoke, cmd.docker.create_repository, cmd.docker.create_repository.cancel,
  cmd.docker.create_repository.confirm, cmd.docker.image.push, cmd.docker.registry.tag_push, cmd.docker.template.push,
  cmd.orchestrator.build_run, cmd.orchestrator.push_image, cmd.permissions.create_global_rule, cmd.permissions.create_project_rule,
  cmd.permissions.delete_rule, cmd.permissions.open, cmd.permissions.pick_external_directory, cmd.permissions.reorder_rule,
  cmd.permissions.review_request, cmd.permissions.revoke, cmd.permissions.update_rule, cmd.permissions.validate_rule,
  cmd.runtime.approve, cmd.runtime.decline. Native availability remains handler_unavailable. Resolve the selected
  WorkflowScopeV2: application has an actual Server/Computer, scope_partition=app and project_id=null, with
  owner-required thread or pre-message draft and Host/root identity. Server-owned pause/trust/home operations
  use their actual Server scope without fabricating a thread; view-only and metadata reads require only their
  declared owner targets. Project operations use actual immutable Project identity. Never use focus, an empty
  ID, a sentinel Project, HOME or CWD as authority. Permissions PS-144–148 alone composes actual human|mode|build_grant
  evidence with retained FileSafe, trust, secrets, capabilities, root and parent/receiver ceilings. An app
  chat or copied receipt conveys no Project mutation/build-grant authority. Validate the exact operation-declared
  source/target refs and revisions/hashes. Mutation/execution rechecks the sole writer/lease, permission and
  Stop/pause/revocation generations at entry and immediately before effect. Read/navigation/local paths validate
  their declared read target/source/view generation; they do not demand a write lease merely to inspect. Owner-admitted
  stale/as-of read-only presentation never claims fresh authority or enables effects. Same idempotency key/digest
  returns the original result; conflict or dedupe unavailable performs no effect. Preserve initiating Client,
  captured source scope/object, invocation/correlation token, route, focus, context revision and continuation
  generation/expiry; return the exact owner result, refusal or paused recovery there. Never retarget to a newly
  focused tab. A late capture, attachment or draft insertion preserves both the originating thread AND composer
  destination, or refuses before draft mutation. Every selected request/result/source and active writer/read/backup/retention
  graph is adopted together or remains unavailable. Plans/projects_refresh_command_bindings.json enumerates
  exact commands, local actions, schema pointers, handlers, selectors and producer contracts; expected_event_types=[]
  for each new primary grants no event admission. Native handlers, runtime receipts, visual/accessibility evidence
  and governance certification remain unproved. The matrix retains existing ui_element_id identities and adds
  reverse consumers to them. A new primary has one production row; existing distinct legacy UI producer rows
  remain their explicit control identities, with the same canonical command and sole handler. Typed local actions
  have no production mutation row. P11 Import from another app remains non_dispatch with not here yet. Every
  action is discovered from the stable extraction inventory and has exactly one partial Touch action row.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- PS-144
- PS-145
- PS-146
- PS-147
- PS-148
- UCC-217
unblocks: []
acceptance_criteria:
- One Permissions admission distinguishes actual human, task mode and human-approved build_grant. YOLO permits
  ordinary push/publish and needed create without another ordinary yes; force-with-lease only on a PM-created-for-this-work
  branch, never main/default/protected. Retain risky asks outside an exact grant-created-resource exception
  and retain FileSafe/trust/secrets/DAE/capabilities/explicit Always. Approve/expand/renew a Project build
  grant remains human-only and binds exact Plan/hash/build/resources/permission/Stop; cleanup requires verified
  created UID/generation. What the build did is the existing ObservableWork/History projection; Start/Stop
  stay with the run owner, no new build event/log engine. Preview, target/receipt links and truthful Undo/No
  safe Undo remain visible.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result,
  per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing adopted
  source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept evidence
  proves no native dispatch, storage, visual, event or readiness fact.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_automation
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- D-F01
- D-F06
- D-F02
- D-F03
- D-F04
- D-F05
- D-F07
- C-F01
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Orchestrator_Page.md
- Plans/Orchestrator_Page.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-103, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-217

### WM-104 - Projects Refresh Goal Crew

```yaml
plan_unit_id: WM-104
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'The six existing cmd.chat.goal.* mutations, Goal editor, four collaboration kinds, participant/message
  actions and Crew Auto admit explicit app siblings and original exact Project contracts. Scope, original accepted
  source/hash, body/control/Stop, parent/receiver authority, roots, roster/config revisions and canonical backup
  join at final dispatch. Ordinary updates never retarget immutable Goal/Plan/Crew bindings. No retired goal.scheduled/degraded/child-state
  producer or Project Workflow/WorkNode certification is revived. App Crew Auto uses an app-thread configuration
  revision, distinct from a thread override and Project configuration; the same evaluator/coordination board
  remains sole owner. Conversion defaults to linked new destination records after safe stop/fence. Exact command
  identities: cmd.brainstorm.next_round, cmd.chat.crew_auto.open_config, cmd.chat.goal.open_editor, cmd.chat_room.next_round,
  cmd.chat_room.summarize, cmd.collaboration.cancel, cmd.collaboration.configure, cmd.collaboration.export,
  cmd.collaboration.open, cmd.collaboration.participant.open, cmd.collaboration.pause, cmd.collaboration.reconfigure,
  cmd.collaboration.resume, cmd.review.create_todos, cmd.review.run_again, cmd.review.send_findings_to_agent,
  cmd.collaboration.message, cmd.chat.goal.start, cmd.chat.goal.pause, cmd.chat.goal.resume, cmd.chat.goal.cancel,
  cmd.chat.goal.update, cmd.chat.goal.propose_update, cmd.collaboration.start, cmd.chat.crew_auto.set, cmd.brainstorm.synthesize_plan,
  cmd.chat_room.promote_to_goal, cmd.chat_room.promote_to_plan, cmd.chat_room.promote_to_todo. Native availability
  remains handler_unavailable. Resolve the selected WorkflowScopeV2: application has an actual Server/Computer,
  scope_partition=app and project_id=null, with owner-required thread or pre-message draft and Host/root identity.
  Server-owned pause/trust/home operations use their actual Server scope without fabricating a thread; view-only
  and metadata reads require only their declared owner targets. Project operations use actual immutable Project
  identity. Never use focus, an empty ID, a sentinel Project, HOME or CWD as authority. Permissions PS-144–148
  alone composes actual human|mode|build_grant evidence with retained FileSafe, trust, secrets, capabilities,
  root and parent/receiver ceilings. An app chat or copied receipt conveys no Project mutation/build-grant
  authority. Validate the exact operation-declared source/target refs and revisions/hashes. Mutation/execution
  rechecks the sole writer/lease, permission and Stop/pause/revocation generations at entry and immediately
  before effect. Read/navigation/local paths validate their declared read target/source/view generation; they
  do not demand a write lease merely to inspect. Owner-admitted stale/as-of read-only presentation never claims
  fresh authority or enables effects. Same idempotency key/digest returns the original result; conflict or
  dedupe unavailable performs no effect. Preserve initiating Client, captured source scope/object, invocation/correlation
  token, route, focus, context revision and continuation generation/expiry; return the exact owner result,
  refusal or paused recovery there. Never retarget to a newly focused tab. A late capture, attachment or draft
  insertion preserves both the originating thread AND composer destination, or refuses before draft mutation.
  Every selected request/result/source and active writer/read/backup/retention graph is adopted together or
  remains unavailable. Plans/projects_refresh_command_bindings.json enumerates exact commands, local actions,
  schema pointers, handlers, selectors and producer contracts; expected_event_types=[] for each new primary
  grants no event admission. Native handlers, runtime receipts, visual/accessibility evidence and governance
  certification remain unproved. The matrix retains existing ui_element_id identities and adds reverse consumers
  to them. A new primary has one production row; existing distinct legacy UI producer rows remain their explicit
  control identities, with the same canonical command and sole handler. Typed local actions have no production
  mutation row. P11 Import from another app remains non_dispatch with not here yet. Every action is discovered
  from the stable extraction inventory and has exactly one partial Touch action row.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- GRS-086
- GRS-087
- CWR-045
- OSI-440
- UCC-218
unblocks: []
acceptance_criteria:
- The six existing cmd.chat.goal.* mutations, Goal editor, four collaboration kinds, participant/message actions
  and Crew Auto admit explicit app siblings and original exact Project contracts. Scope, original accepted
  source/hash, body/control/Stop, parent/receiver authority, roots, roster/config revisions and canonical backup
  join at final dispatch. Ordinary updates never retarget immutable Goal/Plan/Crew bindings. No retired goal.scheduled/degraded/child-state
  producer or Project Workflow/WorkNode certification is revived. App Crew Auto uses an app-thread configuration
  revision, distinct from a thread override and Project configuration; the same evaluator/coordination board
  remains sole owner. Conversion defaults to linked new destination records after safe stop/fence.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result,
  per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing adopted
  source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept evidence
  proves no native dispatch, storage, visual, event or readiness fact.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_goal_crew
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- C-F06
- C-F07
- C-F11
- D-F05
- C-F01
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/assistant-chat-design.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
- Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-104, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-218

### WM-105 - Projects Refresh Plan Schedule

```yaml
plan_unit_id: WM-105
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: 'All six Plan/Deep Plan strategies, exact approved versions, agent/goal_driven/Crew Build,
  Build At and scheduled messages/tasks work in app scope through existing owners. Only Planning Wizard, PRD
  Builder and Orchestrator retain no-project workflow gates; Project-native actions still require actual targets.
  Build At atomically commits one frozen schedule/window, creates no run, and never dispatches execution_window.create
  a second time. Server-owned timers preserve DST/grace/missed-policy/idempotency, frozen text/attachments/target
  version and fresh authority/Stop checks. App operational pause has independent real Server custody and user-only
  clear, never a Settings value or missing-as-off. N25 stops/fences source work and explicitly re-admits mapped
  frozen targets with fresh consent/epochs; no automatic resume, latest-version substitution or duplicate occurrence.
  Exact command identities: cmd.chat.plan.cancel, cmd.chat.plan.open_details, cmd.chat.plan.open_version, cmd.chat.plan.view.set,
  cmd.chat.schedule_message.cancel, cmd.chat.schedule_message.update, cmd.execution_window.cancel, cmd.execution_window.create,
  cmd.execution_window.update, cmd.chat.plan.strategy.set, cmd.chat.plan.create, cmd.chat.plan.request_revision,
  cmd.chat.plan.build, cmd.chat.plan.build_with_crew, cmd.chat.plan.schedule_build, cmd.chat.plan.send_to_planning_wizard,
  cmd.chat.plan.export, cmd.chat.schedule_message, cmd.runtime.quota_resume.set, cmd.runtime.automation_pause.set.
  Native availability remains handler_unavailable. Resolve the selected WorkflowScopeV2: application has an
  actual Server/Computer, scope_partition=app and project_id=null, with owner-required thread or pre-message
  draft and Host/root identity. Server-owned pause/trust/home operations use their actual Server scope without
  fabricating a thread; view-only and metadata reads require only their declared owner targets. Project operations
  use actual immutable Project identity. Never use focus, an empty ID, a sentinel Project, HOME or CWD as authority.
  Permissions PS-144–148 alone composes actual human|mode|build_grant evidence with retained FileSafe, trust,
  secrets, capabilities, root and parent/receiver ceilings. An app chat or copied receipt conveys no Project
  mutation/build-grant authority. Validate the exact operation-declared source/target refs and revisions/hashes.
  Mutation/execution rechecks the sole writer/lease, permission and Stop/pause/revocation generations at entry
  and immediately before effect. Read/navigation/local paths validate their declared read target/source/view
  generation; they do not demand a write lease merely to inspect. Owner-admitted stale/as-of read-only presentation
  never claims fresh authority or enables effects. Same idempotency key/digest returns the original result;
  conflict or dedupe unavailable performs no effect. Preserve initiating Client, captured source scope/object,
  invocation/correlation token, route, focus, context revision and continuation generation/expiry; return the
  exact owner result, refusal or paused recovery there. Never retarget to a newly focused tab. A late capture,
  attachment or draft insertion preserves both the originating thread AND composer destination, or refuses
  before draft mutation. Every selected request/result/source and active writer/read/backup/retention graph
  is adopted together or remains unavailable. Plans/projects_refresh_command_bindings.json enumerates exact
  commands, local actions, schema pointers, handlers, selectors and producer contracts; expected_event_types=[]
  for each new primary grants no event admission. Native handlers, runtime receipts, visual/accessibility evidence
  and governance certification remain unproved. The matrix retains existing ui_element_id identities and adds
  reverse consumers to them. A new primary has one production row; existing distinct legacy UI producer rows
  remain their explicit control identities, with the same canonical command and sole handler. Typed local actions
  have no production mutation row. P11 Import from another app remains non_dispatch with not here yet. Every
  action is discovered from the stable extraction inventory and has exactly one partial Touch action row.'
gui_related: true
gui_classification_reason: Defines visible control dispatch, availability, disabled feedback, accessibility
  and exact caller return.
depends_on:
- APR-073
- APR-074
- SQR-019
- SQR-020
- CV-368
- UCC-219
unblocks: []
acceptance_criteria:
- All six Plan/Deep Plan strategies, exact approved versions, agent/goal_driven/Crew Build, Build At and scheduled
  messages/tasks work in app scope through existing owners. Only Planning Wizard, PRD Builder and Orchestrator
  retain no-project workflow gates; Project-native actions still require actual targets. Build At atomically
  commits one frozen schedule/window, creates no run, and never dispatches execution_window.create a second
  time. Server-owned timers preserve DST/grace/missed-policy/idempotency, frozen text/attachments/target version
  and fresh authority/Stop checks. App operational pause has independent real Server custody and user-only
  clear, never a Settings value or missing-as-off. N25 stops/fences source work and explicitly re-admits mapped
  frozen targets with fresh consent/epochs; no automatic resume, latest-version substitution or duplicate occurrence.
- Pointer/keyboard/agent origins resolve one canonical owner and sole handler with exact selected request/result,
  per-action state selector and closed disabled reason; new primary identity occurs exactly once in production
  intent.
- Stale scope/root/target/revision/source/preview/permission/Stop/return mismatch refuses with zero unadmitted
  effects; matching replay returns authentic original custody and no duplicate effect.
- Return preserves original Client/scope/object/route/focus/continuation; unavailable owner or missing adopted
  source graph is reported rather than replaced by focus/current/latest context.
- Local draft/disclosure/navigation has no fictitious domain handler or EventRecord; candidates, forbidden
  aliases and protected auth remain non-dispatchable.
- All relevant original exact Project schema/hash/replay resources remain valid; schema/catalog/concept evidence
  proves no native dispatch, storage, visual, event or readiness fact.
validation_surfaces:
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
- Plans/touch_closure_action_sources.json
- scripts/pm-touch-closure-verify.py
- scripts/pm-plans-verify.py
risk_class: scope_target_authority_or_command_binding_drift
reasoning_tier: high
context_scope: projects_refresh_plan_schedule
implementation_surfaces:
- Plans/Wiring_Matrix.md
- Plans/projects_refresh_command_bindings.json
- Plans/Wiring_Matrix.production.json
- Plans/pm7_control_bindings.json
- Plans/touch_closure.json
node_compile_hint:
  mode: static_command_wiring_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:chat:2026-11-03-projects-pass2-approved
- PLANS-EDIT-PLAN.md#3
- F-LANE-BRIEF.md
- C-F08
- C-F09
- C-F10
- C-F11
- D-F05
- C-F01
preserved_exact_tokens:
- handler_unavailable
- project_id=null
- request_schema_ref
- result_schema_ref
negative_constraints:
- Do not create duplicate primaries, aliases or independent domain writers.
- Do not infer authority from scope nullability, a preview, a visible control, source reach or copied content.
- Do not reinterpret old exact Project contracts, codecs, hashes or authentic source/receipt bytes.
- Do not claim native availability, Event Authority, buildability, WorkNodes, runtime or governance certification.
owner_hints:
- Plans/Wiring_Matrix.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Planning_Wizard.md
- Plans/Assistant_Plan_Runtime.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-105, ContractName:Plans/projects_refresh_command_bindings.json, ContractName:Plans/UI_Command_Catalog.md#UCC-219

## Screen buttons addendum (2026-12-22)

### WM-126 - Wiring For Screen Buttons

```yaml
plan_unit_id: WM-126
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  The nine commands of UCC-252 get one new row each in Plans/Wiring_Matrix.production.json.
  Every other button that calls a command uses the row that command had before. The place of the button is
  added to ui_location of that row, and nothing else in the row changes for it, except that the two runtime
  rows name usage_alert as UCC-169 does.
  The buttons that check something use the local action ui.doctor.run_check (N2-244), and the buttons that
  copy something use ui.clipboard.copy_value (F3-739). They have no row here.
  Rename and Merge into current on Source Control, Branches have commands of the SCS-024 list. Their rows belong to
  WM-060 and stand in the table here with their places.
  A unit that is open for Jared has no row and no place here.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, MS-221, CRAU-141, LSPS-194, UF-129, FGI-045]
unblocks: []
acceptance_criteria:
  - "Each row that the table names is in the production list, carries the command the table names, and has the place of the table in ui_location. Wrong: a button in the table whose place the row does not name."
  - "cmd.tool.discover has one row, and Find tools in this project stands in it. Wrong: a second row settings.toolchain.find_tools."
  - "Allow once on a usage alert reaches handlers::runtime::approve. Wrong: a handler of the usage page, or a refusal because the alert is no workflow_card. The same request from run_dock is still refused."
  - "Sign in again on Docker Hub reaches the handler of cmd.docker.browser_login, and on another registry that of cmd.auth_profile.retry. Wrong: Docker Hub's sign-in opens for a registry of the person's own."
  - "Pull has its row catalog.docker_image_pull with the place Docker Manager > Images > Pull. Wrong: it shares the row of push."
  - "cmd.source_control.branch.rename and cmd.source_control.branch.merge have one production row each, and it names the place under Source Control > Branches. Wrong: a second row for the same button, or a merge that uses the row of cmd.git.worktree.merge."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_reaches_no_handler
reasoning_tier: standard
context_scope: screen_button_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 17, 18 and 19 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: Try it, Rename and Merge into current get their commands.'
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 20 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: every run has Output, with the full text.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 6, 8 to 13, 15, 19 to 25"
preserved_exact_tokens:
  - "WM-126"
  - "catalog.skill_add"
  - "catalog.mcp_server_save"
  - "catalog.permissions_profile_change"
  - "catalog.search_cancel_index_build"
  - "catalog.docker_image_pull"
  - "catalog.docker_registry_browse"
  - "catalog.artifacts_pin"
  - "catalog.chat_duplicate"
  - "catalog.persona_try"
  - "catalog.integration_connection_add"
  - "catalog.integration_connection_test"
  - "catalog.integration_connection_update"
  - "catalog.docker_browser_login"
  - "catalog.auth_profile_retry"
  - "catalog.tool_discover"
  - "catalog.settings_transaction_apply"
  - "catalog.runtime_approve"
  - "catalog.runtime_decline"
  - "catalog.forge_pipeline_open_in_browser"
  - "catalog.nav_open_subject"
  - "catalog.source_control_branch_rename"
  - "catalog.source_control_branch_merge"
negative_constraints:
  - "Do not give a button of this table a second handler."
owner_hints:
  - Plans/Wiring_Matrix.md
```

| Place | Command | Production row | Row is | Owner |
|---|---|---|---|---|
| Settings > Skills > Add skill | `cmd.skill.add` | `catalog.skill_add` | new | `Plans/Skills_System.md#SS-060` |
| Settings > MCP servers > Add server, Edit, and Add after Look for servers | `cmd.mcp.server.save` | `catalog.mcp_server_save` | new | `Plans/MCP_Integration.md#MI-065` |
| Settings > Permissions > New profile, Make a copy, Edit, Delete, Attach a rule from this project, Use this profile | `cmd.permissions.profile.change` | `catalog.permissions_profile_change` | new | `Plans/Permissions_System.md#PS-169` |
| Search > index strip > Cancel | `cmd.search.cancel_index_build` | `catalog.search_cancel_index_build` | new | `Plans/FinalGUISpec.md#F3-740` |
| Docker Manager > Images > Pull; Registries > Browse > Pull | `cmd.docker.image.pull` | `catalog.docker_image_pull` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-139` |
| Docker Manager > Registries > Browse | `cmd.docker.registry.browse` | `catalog.docker_registry_browse` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-140` |
| Artifacts > row > Pin, Unpin | `cmd.artifacts.pin` | `catalog.artifacts_pin` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-150` |
| Chat > More options > Duplicate thread | `cmd.chat.duplicate` | `catalog.chat_duplicate` | new | `Plans/assistant-chat-design.md#ACD-664` |
| Settings > Personas > a Persona > Try it > Ask | `cmd.persona.try` | `catalog.persona_try` | new | `Plans/Personas.md#P-146` |
| Settings > Providers & Accounts > Add a service | `cmd.integration.connection.add` | `catalog.integration_connection_add` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Providers & Accounts > Check service | `cmd.integration.connection.test` | `catalog.integration_connection_test` | from before, place added | `Plans/Models_System.md#MS-221` |
| Docker Manager > Registries > Add registry | `cmd.integration.connection.add` | `catalog.integration_connection_add` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Reconnect | `cmd.integration.connection.test` | `catalog.integration_connection_test` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Sign in again, for Docker Hub | `cmd.docker.browser_login` | `catalog.docker_browser_login` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Sign in again, for the others | `cmd.auth_profile.retry` | `catalog.auth_profile_retry` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Change address | `cmd.integration.connection.update` | `catalog.integration_connection_update` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Settings > Toolchain > Find tools in this project | `cmd.tool.discover` | `catalog.tool_discover` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > Toolchain > Add language server | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > Permissions > Use this profile | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/Permissions_System.md#PS-169` |
| Usage > Alerts > Allow once | `cmd.runtime.approve` | `catalog.runtime_approve` | from before, place added | `Plans/usage-feature.md#UF-129` |
| Usage > Alerts > Keep guard | `cmd.runtime.decline` | `catalog.runtime_decline` | from before, place added | `Plans/usage-feature.md#UF-129` |
| Side panels > Testing > a run > Output | `cmd.nav.open_subject` | `catalog.nav_open_subject` | from before, place added | `Plans/Automated_Testing_System.md#ATS-436` |
| Source Control > Branches > a branch > Rename | `cmd.source_control.branch.rename` | `catalog.source_control_branch_rename` | new, under WM-060 | `Plans/Source_Control_System.md#SCS-106` |
| Source Control > Branches > a branch > Merge into current; Conflict Assistant > Call off merge | `cmd.source_control.branch.merge` | `catalog.source_control_branch_merge` | new, under WM-060 | `Plans/Source_Control_System.md#SCS-107` |
| Actions & Pipelines > Settings > Manage on the service | `cmd.forge.pipeline.open_in_browser` | `catalog.forge_pipeline_open_in_browser` | from before, place added | `Plans/Forge_Integrations.md#FGI-045` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/UI_Command_Catalog.md#UCC-169, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/LSPSupport.md#LSPS-194, ContractName:Plans/Permissions_System.md#PS-169, ContractName:Plans/usage-feature.md#UF-129, ContractName:Plans/Forge_Integrations.md#FGI-045

## Screen buttons addendum (2026-12-24)

### WM-127 - Wiring For The Last Settings Buttons

```yaml
plan_unit_id: WM-127
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Each command that the table marks as new gets one new row in Plans/Wiring_Matrix.production.json: the 22 of UCC-253,
  and those of the buttons that Jared decides on, as far as they are in the plan.
  The other buttons use the row their command had before. The place of the button is added to ui_location of that row,
  and nothing else in the row changes.
  The check buttons use the local action ui.doctor.run_check (N2-247) and have no row here.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-253, WM-126]
unblocks: []
acceptance_criteria:
  - "Each row that the table names is in the production list, carries the command the table names, and has the place of the table in ui_location. Wrong: a button in the table whose place the row does not name."
  - "Turn on at a free route reaches handlers::models::enable_free_route. Wrong: it shares the row of Turn off."
  - "Pick folder stands in the row of cmd.agent_plugin.update. Wrong: a new row for a plugin command."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_reaches_no_handler
reasoning_tier: standard
context_scope: settings_button_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, 30 groups, and names by judgement"
preserved_exact_tokens:
  - "WM-127"
  - "catalog.docker_engine_start"
  - "catalog.server_ssh_key_create"
  - "catalog.mcp_server_sign_out"
  - "catalog.permissions_explain"
  - "catalog.permissions_audit_export"
  - "catalog.free_models_route_enable"
  - "catalog.crew_change"
  - "catalog.skill_set_enabled"
  - "catalog.skill_remove"
  - "catalog.skills_open_source_for_edit"
  - "catalog.artifacts_save_copy"
  - "catalog.mcp_server_refresh_sign_in"
  - "catalog.server_ssh_keys_discover"
  - "catalog.server_ssh_key_add"
  - "catalog.server_ssh_key_rename"
  - "catalog.server_ssh_key_remove"
  - "catalog.mcp_server_set_project_switch"
  - "catalog.mcp_server_remove"
  - "catalog.permissions_rules_export"
  - "catalog.permissions_rules_import"
  - "catalog.history_export"
  - "catalog.artifacts_keep_for"
  - "catalog.history_import"
  - "catalog.artifacts_delete"
  - "catalog.artifacts_restore"
  - "catalog.artifacts_cleanup_keep"
  - "catalog.artifacts_location_change"
  - "catalog.source_control_history_open"
  - "catalog.source_control_graph_focus_canonical"
  - "catalog.jujutsu_history_open"
  - "catalog.skill_add"
  - "catalog.permissions_review_request"
  - "catalog.agent_plugin_update"
  - "catalog.agent_plugin_enable"
  - "catalog.agent_plugin_disable"
  - "catalog.doctor_export_report"
  - "catalog.mcp_server_save"
  - "catalog.settings_transaction_preview"
  - "catalog.settings_transaction_apply"
  - "catalog.integration_connection_add"
  - "catalog.integration_connection_update"
  - "catalog.installation_install"
  - "catalog.chat_open_thread"
  - "catalog.chat_rename"
  - "catalog.chat_archive"
  - "catalog.chat_delete"
  - "catalog.artifacts_pin"
  - "catalog.history_open_row"
  - "catalog.history_compare_versions"
  - "catalog.backup_file_compare"
negative_constraints:
  - "Do not give a button of this table a second handler."
owner_hints:
  - Plans/Wiring_Matrix.md
```

| Place | Command | Production row | Row is | Owner |
|---|---|---|---|---|
| Docker Manager > not running > Start Docker and try again | `cmd.docker.engine.start` | `catalog.docker_engine_start` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-142` |
| Settings > Servers > SSH keys > New key; a new key while setting up a server, an SSH computer or Git; Onboarding > SSH key > New key | `cmd.server.ssh.key.create` | `catalog.server_ssh_key_create` | new | `Plans/Server_System.md#SRV-019` |
| Settings > MCP servers > a server > Sign out | `cmd.mcp.server.sign_out` | `catalog.mcp_server_sign_out` | new | `Plans/MCP_Integration.md#MI-066` |
| Settings > Permissions > Why is this allowed > Explain | `cmd.permissions.explain` | `catalog.permissions_explain` | new | `Plans/Permissions_System.md#PS-171` |
| Settings > Permissions > Export audit report | `cmd.permissions.audit.export` | `catalog.permissions_audit_export` | new | `Plans/Permissions_System.md#PS-172` |
| Settings > Providers & Accounts > Free Models > a route > Turn on; Onboarding > Free Models route > Turn on | `cmd.free_models.route.enable` | `catalog.free_models_route_enable` | new | `Plans/Models_System.md#MS-222` |
| Settings > Personas > Crews > New crew, Edit, Add member, Duplicate, Delete | `cmd.crew.change` | `catalog.crew_change` | new | `Plans/Models_System.md#MS-223` |
| Settings > Skills > the switch of a skill, also with the page set to This project | `cmd.skill.set_enabled` | `catalog.skill_set_enabled` | new | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Remove skill | `cmd.skill.remove` | `catalog.skill_remove` | new | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Edit its instructions; a skill that has problems > its button | `cmd.skills.open_source_for_edit` | `catalog.skills_open_source_for_edit` | new | `Plans/Skills_System.md#SS-062` |
| Settings > History > Artifacts > an artifact > Download | `cmd.artifacts.save_copy` | `catalog.artifacts_save_copy` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-151` |
| Settings > MCP servers > a server > Refresh a server sign-in | `cmd.mcp.server.refresh_sign_in` | `catalog.mcp_server_refresh_sign_in` | new | `Plans/MCP_Integration.md#MI-067` |
| Settings > Servers > SSH keys > Add a key; the key step of onboarding, of a server, of an SSH computer and of Git | `cmd.server.ssh.keys.discover` | `catalog.server_ssh_keys_discover` | new | `Plans/Server_System.md#SRV-020` |
| Settings > Servers > SSH keys > Add key; the window that asks for a key while a server, an SSH computer or Git is set up; Onboarding > SSH key | `cmd.server.ssh.key.add` | `catalog.server_ssh_key_add` | new | `Plans/Server_System.md#SRV-020` |
| Settings > Servers > SSH keys > a key > Rename | `cmd.server.ssh.key.rename` | `catalog.server_ssh_key_rename` | new | `Plans/Server_System.md#SRV-021` |
| Settings > Servers > SSH keys > a key > Remove | `cmd.server.ssh.key.remove` | `catalog.server_ssh_key_remove` | new | `Plans/Server_System.md#SRV-021` |
| Settings > MCP servers, set to This project > the switch of a server or of one of its tools; Settings > Toolchain > Agent Tools > Filesystem Tools | `cmd.mcp.server.set_project_switch` | `catalog.mcp_server_set_project_switch` | new | `Plans/MCP_Integration.md#MI-065` |
| Settings > MCP servers > a server > Remove server | `cmd.mcp.server.remove` | `catalog.mcp_server_remove` | new | `Plans/MCP_Integration.md#MI-068` |
| Settings > Permissions > Import and export > Export rules | `cmd.permissions.rules.export` | `catalog.permissions_rules_export` | new | `Plans/Permissions_System.md#PS-174` |
| Settings > Permissions > Import and export > Import rules | `cmd.permissions.rules.import` | `catalog.permissions_rules_import` | new | `Plans/Permissions_System.md#PS-174` |
| Settings > History > Timeline > More options > Export | `cmd.history.export` | `catalog.history_export` | new | `Plans/UI_Command_Catalog.md#UCC-257` |
| Settings > History > Artifacts > an artifact > Keep for | `cmd.artifacts.keep_for` | `catalog.artifacts_keep_for` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-153` |
| Settings > History > Timeline > More options > Import | `cmd.history.import` | `catalog.history_import` | new | `Plans/UI_Command_Catalog.md#UCC-254` |
| Settings > History > Artifacts > an artifact > Delete; Settings > History > Cleanup > a group > Delete | `cmd.artifacts.delete` | `catalog.artifacts_delete` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Cleanup > Recently removed > Bring back | `cmd.artifacts.restore` | `catalog.artifacts_restore` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Cleanup > a group > Keep | `cmd.artifacts.cleanup.keep` | `catalog.artifacts_cleanup_keep` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Artifacts > Storage locations > Add location, Remove | `cmd.artifacts.location.change` | `catalog.artifacts_location_change` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-154` |
| Source Control > Open full graph | `cmd.source_control.history.open` | `catalog.source_control_history_open` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Source Control > Open full graph, with a commit chosen | `cmd.source_control.graph.focus` | `catalog.source_control_graph_focus_canonical` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Source Control > Open full graph, in a Jujutsu project | `cmd.jujutsu.history.open` | `catalog.jujutsu_history_open` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Settings > Skills > a skill > Update | `cmd.skill.add` | `catalog.skill_add` | from before, place added | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Allow | `cmd.permissions.review_request` | `catalog.permissions_review_request` | from before, place added | `Plans/Skills_System.md#SS-062` |
| Settings > Plugins > a plugin > Pick folder | `cmd.agent_plugin.update` | `catalog.agent_plugin_update` | from before, place added | `Plans/Plugins_System.md#PLUG-139` |
| Settings > Toolchain > Agent Tools > GitHub Tools, on | `cmd.agent_plugin.enable` | `catalog.agent_plugin_enable` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Toolchain > Agent Tools > GitHub Tools, off | `cmd.agent_plugin.disable` | `catalog.agent_plugin_disable` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > a service > Export a report without keys | `cmd.doctor.export_report` | `catalog.doctor_export_report` | from before, place added | `Plans/newtools.md#N2-246` |
| Settings > MCP servers > the switch, Turn on and Disable of a server, and the switch of one of its tools | `cmd.mcp.server.save` | `catalog.mcp_server_save` | from before, place added | `Plans/MCP_Integration.md#MI-065` |
| Settings > Providers & Accounts > Use this service, Turn on; Settings > Toolchain > Agent Tools > Built-in Browser, Which tool goes first, What each tool may do | `cmd.settings.transaction.preview` | `catalog.settings_transaction_preview` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > Use this service, Turn on; Settings > Toolchain > Agent Tools > Built-in Browser, Which tool goes first, What each tool may do | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > Local model server > Enter address | `cmd.integration.connection.add` | `catalog.integration_connection_add` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Providers & Accounts > Local model server and a service of the person's own > Edit address | `cmd.integration.connection.update` | `catalog.integration_connection_update` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Toolchain > Add language server, Add formatter > Install it for me | `cmd.installation.install` | `catalog.installation_install` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > History > Sessions > an entry with a chat > Open | `cmd.chat.open_thread` | `catalog.chat_open_thread` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Rename | `cmd.chat.rename` | `catalog.chat_rename` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Archive | `cmd.chat.archive` | `catalog.chat_archive` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Delete | `cmd.chat.delete` | `catalog.chat_delete` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Artifacts > an artifact > Keep for > Keep indefinitely | `cmd.artifacts.pin` | `catalog.artifacts_pin` | from before, place added | `Plans/Runtime_Artifacts_Panel.md#RAP-153` |
| Settings > History > Sessions > an entry without a chat > Open | `cmd.history.open_row` | `catalog.history_open_row` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Timeline > an item > Compare with an earlier version | `cmd.history.compare_versions` | `catalog.history_compare_versions` | from before, place added | `Plans/UI_Command_Catalog.md#UCC-256` |
| Settings > History > Timeline > two backups side by side > a file | `cmd.backup.file.compare` | `catalog.backup_file_compare` | from before, place added | `Plans/UI_Command_Catalog.md#UCC-256` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-253, ContractName:Plans/newtools.md#N2-247, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-142, ContractName:Plans/Server_System.md#SRV-019, ContractName:Plans/MCP_Integration.md#MI-066, ContractName:Plans/Permissions_System.md#PS-171, ContractName:Plans/Permissions_System.md#PS-172, ContractName:Plans/Models_System.md#MS-222, ContractName:Plans/Models_System.md#MS-223, ContractName:Plans/Skills_System.md#SS-062, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-151, ContractName:Plans/MCP_Integration.md#MI-067, ContractName:Plans/Server_System.md#SRV-020, ContractName:Plans/Server_System.md#SRV-021, ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/MCP_Integration.md#MI-068, ContractName:Plans/Permissions_System.md#PS-174, ContractName:Plans/UI_Command_Catalog.md#UCC-257, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-153, ContractName:Plans/Source_Control_System.md#SCS-108, ContractName:Plans/Plugins_System.md#PLUG-139, ContractName:Plans/Settings_System.md#SSYS-080, ContractName:Plans/newtools.md#N2-246, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/LSPSupport.md#LSPS-194
