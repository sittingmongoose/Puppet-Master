# GUI Rebuild Requirements Checklist (2026-02-23)


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Coverage blocker concern lifecycle owner section
> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


<!--
PUPPET MASTER -- GUI REBUILD CHECKLIST

ABSOLUTE NAMING RULE:
- Platform name is "Puppet Master" only.
- If older naming exists, refer to it only as "legacy naming" (do not quote it).
-->

## Purpose

This checklist is the single auditable summary that verifies the 2026-02-23 GUI rebuild handoff requirements are covered by canonical plan documents.

## Concern lifecycle verification checklist
- [ ] Concern lifecycle states are explicitly `active`, `acknowledged`, `resolved`, and `dismissed`.
- [ ] `resolution_kind` includes `fixed`, `accepted_risk`, `superseded`, `merged`, `split`, `invalidated`, `obsoleted_by_patch`, and `obsoleted_by_recovery`.
- [ ] `accepted_risk` is verified as a resolution path and never treated as a dismissal shortcut.
- [ ] Confirmation rules distinguish acknowledge, dismiss, resolve, and lineage-edit actions, and each path records rationale plus acting authority.
- [ ] Concern identity stays distinct from blocked episodes, review findings, annotations, and graph patch requests.
- [ ] Owner, creator, and resolver roles remain separately testable so ownership reassignment does not change concern identity.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md

Remaining high-value Orchestrator blind spots stay in scope for checklist verification: exact Source Control/worktree handshake, widget-system hostability and persistence, command palette / shortcut / context-menu / bulk-action integration, large-graph and many-record `/performance`, multi-run behavior in one project, object `/text` search across Plan Compile / Seams / Graph / Evidence / History / Ledger, notification `/escalation` beyond in-page alerts, accessibility for dense `/records`, and safety `/confirmation` for user-facing actions.

Orchestrator tab redesign is explicit: `Progress` is the widget-hosting operational summary; `Plan Compile` is the plans-to-code projection tab; `Seams` replaces `Tiers` as seam-first, package-second, node-on-drill-in hierarchy; `Node Graph`, `Evidence`, `History`, and `Ledger` remain native tabs; `History` is the chronological runtime story and `Ledger` is structured exact-record inspection.

`Orchestrator_Page` / `Orchestrator_Page.md` must retire `Tiers`, keep only `Progress` widget-composed, treat `Evidence`, `History`, and `Ledger` as native tabs, replace `tier_id` filters with canonical node `/attempt/runtime` identity, and elevate blocked/runtime event sources over request-centric HITL and `TierChanged` assumptions.

Non-Progress Orchestrator widget layouts are retired: `/Tiers`, `Orch/Tiers`, `widget_layout:v1:orchestrator:tiers`, `widget_layout:v1:orchestrator:evidence`, `widget_layout:v1:orchestrator:history`, `widget_layout:v1:orchestrator:ledger`, and `widget.tier_tree` remain migration evidence only while active Orchestrator layout uses the current `widget_layout` family.

Impacted Orchestrator rebuild surfaces are `Plans/Orchestrator_Page.md`, `Plans/Run_Graph_View.md`, `Plans/Widget_System.md`, and `Plans/GUI_Rebuild_Requirements_Checklist.md` / `/Orchestrator_Page.md`, `/Run_Graph_View.md`, `/Widget_System.md`, and `/GUI_Rebuild_Requirements_Checklist.md`; checklist verification must ensure first-class work package, feature seam, lane, promotion, contamination, and resolution-thread surfaces rather than restoring `Tiers` as the mental model.

Exact record inspection in `Ledger` uses paging: exactness does not require eager full materialization of every record.

`Run_Graph_View` / `Run_Graph_View.md` performance verification covers 500-node render targets, 1000-node stretch targets, 60 fps pan `/zoom`, layout under 500ms at 500 nodes, and initial load under 1s at 500 nodes.

Runtime artifact and command-surface checks reference `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, `Plans/Runtime_Artifacts_Panel.md`, `/FinalGUISpec.md`, `/UI_Command_Catalog.md`, and `/Runtime_Artifacts_Panel.md`.

Tooling and memory-adjacent checklist rows reference `Plans/newtools.md`, `Plans/assistant-memory-subsystem.md`, `/newtools.md`, and `/assistant-memory-subsystem.md`.

Container packaging checklist rows reference `Plans/Containers_Registry_and_Unraid.md`, `Plans/Document_Packaging_Policy.md`, `/Containers_Registry_and_Unraid.md`, and `/Document_Packaging_Policy.md`.

Usage artifact checklist rows reference `Plans/FinalGUISpec.md`, `Plans/usage-feature.md`, `Plans/Runtime_Artifacts_Panel.md`, `/FinalGUISpec.md`, `/usage-feature.md`, and `/Runtime_Artifacts_Panel.md`.

Orchestrator artifact checklist rows reference `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, `Plans/Runtime_Artifacts_Panel.md`, `/FinalGUISpec.md`, `/Orchestrator_Page.md`, and `/Runtime_Artifacts_Panel.md`.

## Verification Table

| Area | Required canonical state | Verification status rule | Plan-coverage status (2026-11-25) | Evidence ref |
|---|---|---|---|---|
| Orchestrator tabs | `Progress`, `Plan Compile`, `Seams`, `Node Graph`, `Evidence`, `History`, `Ledger` | Fail if `Tiers` remains canonical, if `Plan Compile` is omitted, or if non-Progress tabs remain widget canvases | `pass` | `Plans/Orchestrator_Page.md#OP-002`; `Plans/Widget_System.md#WS-010` |
| Widget hostability | Dashboard, Usage, and Orchestrator `Progress` only | Fail if `Plan Compile`, `Seams`, `Node Graph`, `Evidence`, `History`, or `Ledger` are still treated as widgetized | `pass` | `Plans/Widget_System.md#WS-010`; `Plans/Widget_System.md#section=Progress-only widget hostability` |
| Runtime approval identity | blocked-episode identity with `run_id`, `node_id`, `blocked_sequence`, `attempt_id?`, `allowed_action_ids[]` | Fail if `request_id`, `tier_id`, or `allowed_actions[]` remain primary | `pass` | `Plans/Contracts_V0.md#CV-029` (`allowed_actions[]`, `request_id`, `tier_id` compatibility or lineage only) |
| Runtime identity display | inherited/overridden, requested/effective, honored/skipped/clamped | Fail if compact or detailed surfaces collapse these states | `pass` | `Plans/Personas.md#section=10. Persona Runtime Contract Expansion (2026-03-06)` (the three pairs stay distinct); `Plans/Contracts_V0.md#section=Requested/effective runtime identity field split` |
| Projection state | `projection_freshness` and `projection_health` | Fail if trust is still modeled as one overloaded field | `fail` (2026-11-26) | `Plans/FinalGUISpec.md#section=15.6 Durable Storage Recovery, Continuity, and Trust Surfaces (Case L)` renders separate freshness and health enums. `Plans/Contracts_V0.md#CV-048` still defines one combined health vocabulary in its acceptance criteria. |
| Usage correlation | `usage_event_ref` and runtime attribution fields | Fail if Orchestrator/Graph/Usage still correlate primarily by `tier_id` | `pass` | `Plans/Contracts_V0.md#CV-059` (tier/run/thread filters are degraded compatibility, not primary identity) |
| Source-open behavior | `route_target`, `OpenSubject`, `OpenFile` split | Fail if path-only open is still treated as universal | `pass` | `Plans/Contracts_V0.md`, section 7.3 `route_target`; `Plans/Contracts_V0.md#section=7.4 OpenSubject`; `Plans/Contracts_V0.md#section=route_target, OpenSubject, and command normalization` (FileManager `OpenFile` stays narrow and path-based) |
| Source Control boundary | narrow worktree-first Source Control; operational lane/package/seam Orchestrator | Fail if Source Control becomes lane-first canon or Orchestrator duplicates raw worktree inventory | `pass` | `Plans/Crosswalk.md#section=3.13B Rewrite-era owner-routing safety` (Source Control `worktree-first`, Orchestrator lane/package/seam first); `Plans/Crosswalk.md#section=3.4 Source Control and lane/worktree ownership` |
| Graph lineage | graph patches create new generations and retain superseded visible paths | Fail if graph patching still rewrites in place conceptually | `pass` | `Plans/Run_Graph_View.md#section=1. Scope and canonical role` (lineage spans generations when graph patching occurs); `Plans/Run_Graph_View.md#RGV-004` |
| Instant Grep rebuild concurrency | Regex-index rebuilds write to a new generation directory and publish the live snapshot through one `ArcSwap::store()` pointer swap; reader queries remain wait-free and continue on their held snapshot | Fail if an index rebuild mutates the current generation in place, blocks live queries, or bypasses the `Plans/storage-plan.md` and `Plans/Wiring_Matrix.md` publication contract | `pass` | `Plans/storage-plan.md#SP-018`; `Plans/storage-plan.md#section=2.1 File locations and directory layout` (builder publishes from `gen-{N+1}/` by one atomic pointer swap; readers keep their `Arc` snapshot) |
| Concern model | first-class concern lifecycle and lineage | Fail if concerns remain buried in reviews/alerts only | `pass` | `Plans/Contracts_V0.md#CV-063` |

ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md

Status recording rule (2026-11-25). Each row records one status, `pass`, `fail`, `blocked` or `not_applicable`, and an evidence ref, as the FABLE Deferred Action Concrete Repair Addendum below requires. This checklist verifies that the GUI rebuild requirements are covered by canonical plan documents (Purpose), so a row is `pass` when the cited owner unit or section states the required canonical state and keeps the alternative named in the row's fail condition to compatibility or lineage only. A plan-coverage `pass` is not runtime, implementation or PNC-019 evidence. A row reads `fail` when the owner text still makes the failing alternative canonical, `blocked` when the owner text is missing or ambiguous, and `not_applicable` only with a written reason. The statuses above were checked against `main` on 2026-11-25. When a cited owner unit or section changes, its row is checked again before anyone claims completion. `- [ ]` checkbox lines elsewhere in this document list verification scope; they are not statuses and are not completion inputs.

## Command Catalog Coverage Check

Verify the following current command groups and IDs in the canonical command registry.

- `cmd.widget.*`
- `cmd.graph.*`
- `cmd.orchestrator.*`
- `cmd.orchestrator.preview_open`
- `cmd.orchestrator.preview_stop`
- `cmd.orchestrator.open_preview_artifact`
- `cmd.orchestrator.build_run`
- `cmd.orchestrator.open_build_artifact`
- `cmd.chat.compact_context`

`Plans/assistant-chat-design.md#ACD-252` retires the detached usage pop-out and its former `cmd.chat.open_usage_popout` and `cmd.chat.close_usage_popout` command IDs.

REF: `Plans/UI_Command_Catalog.md` sections 2.3 through 2.6.

## Completion Criteria

This checklist is complete when all rows in the verification table are `PASS` and verifier gates pass.

`PASS` means the row's recorded status is `pass` (or `not_applicable` with a written reason) with an evidence ref that resolves on the current `main`. The verifier gates are `python3 scripts/pm-plans-verify.py run-gates` and the landing check (`python3 scripts/pm-landing-check.py`) with no failure that names this checklist or a cited owner section. The Projection state row remains `fail` until CV-048 applies the separate vocabularies and its citations are rechecked.

ContractRef: ContractName:Plans/Widget_System.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md

## 2026-03-07 addendum — DockerHub / Unraid GUI requirements

| Requirement | Canonical expectation | Source |
|---|---|---|
| Source Control surface | Separate first-class Source Control surface with Changes, History, Graph, Worktrees, and Branches / Stash; not merged into GitHub Actions | `Plans/GitHub_Integration.md`, `Plans/WorktreeGitImprovement.md`, `Plans/FinalGUISpec.md` |
| GitHub Actions surface | Separate first-class GitHub Actions surface with Current Branch, Workflows, Settings, rerun/cancel/pin, and secrets/variables/environments CRUD | `Plans/GitHub_Integration.md`, `Plans/GitHub_API_Auth_and_Flows.md`, `Plans/newtools.md` |
| Docker Manager visibility | Contextual Docker Manager surface shown for Docker-related projects, with `Hide Docker Manager when not used in Project.` defaulting to enabled; the older `Hide Docker Manage when not used in Project.` key is a migration alias only | `Plans/Containers_Registry_and_Unraid.md`, `Plans/FinalGUISpec.md` |
| Docker Manager breadth | Containers, images, compose, registries, build/bake, Publish / Unraid, networks/volumes/contexts, and project-focused Kubernetes | `Plans/Containers_Registry_and_Unraid.md`, `Plans/newtools.md` |
| DockerHub auth UX | Browser login plus PAT, requested-vs-effective capability display, and disabled-with-explanation controls when capability is partial | `Plans/Containers_Registry_and_Unraid.md`, `Plans/newtools.md` |
| Repo creation safety | Missing-repo creation is explicit, non-bypassable, and distinct from image-push approval | `Plans/Containers_Registry_and_Unraid.md`, `Plans/Permissions_System.md` |
| Orchestrator pivots | Orchestrator exposes `Open in Source Control`, `Open in Actions & Pipelines`, and `Open in Docker Manager` with preserved context | `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md` |
| Usage/Ledger linkage | cost-bearing receipts from these surfaces deep-link into canonical Usage/Ledger, not a feature-local cost view | `Plans/usage-feature.md`, `Plans/Runtime_Artifacts_Panel.md` |
| GitHub auth boundary | Git transport auth and GitHub API auth are separate; `github_api` tokens never transfer to SSH remotes, and GitHub API auth failure is a canonical blocked/runtime condition rather than a panel-local refresh | `Plans/GitHub_API_Auth_and_Flows.md`, `Plans/GitHub_Integration.md`, `Plans/Permissions_System.md` |
| Actions readiness | Opening `GitHub Actions > Current Branch`, dispatch forms, `GitHub Actions > Settings`, workflow-file saves, branch/worktree changes, and secrets/variables/environments CRUD re-evaluate readiness; readiness is event-driven plus bounded refresh, not timer-only or manual-only, and stale snapshots cannot authorize Actions-gated Orchestrator steps | `Plans/GitHub_Integration.md`, `Plans/storage-plan.md`, `Plans/Orchestrator_Page.md` |
| Runtime payload lineage | Runtime-analysis exports, receipts, and artifacts reuse scheduler `/attempt/safe-point/remediation` identities and canonical route `/payload` shapes rather than feature-local receipt IDs; `docker_manage_surface_state` migrates into Docker Manager state, and runtime blocked payloads use `allowed_action_ids[]` rather than legacy `recovery_options[]` | `Plans/storage-plan.md`, `Plans/Runtime_Artifacts_Panel.md`, `Plans/Containers_Registry_and_Unraid.md` |
| Container-runtime ownership | Docker Manager is the canonical `container-runtime` surface for Docker, Podman, Compose, Build / Bake, Registries, Publish / Unraid, and project-focused Kubernetes; a project is `container-related` when any of those owner inputs or persisted runtime receipts exist | `Plans/Containers_Registry_and_Unraid.md`, `Plans/storage-plan.md`, `Plans/FinalGUISpec.md` |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md

Stale checklist proof text is not a readiness signal. Checklist consumers must use the first-class `Source Control`, `GitHub Actions`, and `Docker Manager` surfaces; `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, and `Plans/GUI_Rebuild_Requirements_Checklist.md` are runtime consumers of those owner docs rather than alternate owners. Persona-related checklist references use canonical `requested_persona` and `effective_persona` naming from runtime contracts. Older generated-actions-settings, combined Git/GitHub, `Docker Manage`, and side-panel occupant lists are migration evidence only when they conflict with the accepted IA above.

## Derived evidence regeneration

`Plans/.evidence/**` is not live canon. After GUI rebuild checklist verification, evidence artifacts under `Plans/.evidence/**` / `/.evidence/` must be re-generate / re-generated from the current SSOT docs rather than edited or cited as canonical requirements.

## 2026-03-09 addendum — Artifacts panel and Usage/Ledger linkage


- [ ] Artifacts panel in view inventory and panel system (FinalGUISpec §7.1, §4.1, §5).
- [ ] Git, Docker, Source Control, Unraid, Artifacts and Files share the single side-panel slot with last-click wins. The Chat entry shows or hides the chat column on every page (DL-187, D40).
- [ ] Usage/Ledger linkage from cost_usage artifact (Show in Ledger / Show in Usage actions).

## Concern lifecycle verification checklist

Before shipping the rebuilt Orchestrator GUI, verify the following concern lifecycle behaviors:

### Basic concern creation and update
- [ ] A concern is created when an execution unit enters a blocking condition (approval, manual input, error).
- [ ] The concern_id is stable across restarts and re-entries; a new concern_id is only minted for root-cause changes.
- [ ] The blocked_episode_id increments monotonically for each episode within a concern_id.
- [ ] The escalation_stack accumulates frames; frames are never removed or reordered.
- [ ] Dismiss `/resolve` paths record `resolution_kind` and rationale while keeping concerns separate from review findings, annotations, blocked episodes, and recovery records, with explicit cross-linking where relationships exist.

### Concern visibility and filtering


- [ ] Active concerns are visible to users with execute permission on the execution_unit_context.
- [ ] Escalation stack internals are hidden unless audit mode is active.
- [ ] Help/notification surfaces show concern_id and general guidance without exposing sensitive escalation details.
- [ ] Dismissed concerns are visually distinguished from resolved concerns (see concern_reason rationale in transfer_coverage).

### Approval scope isolation
- [ ] An approval at run scope gates the entire run; child nodes do not bypass it.
- [ ] An approval at node scope gates only that node; sibling nodes proceed independently.
- [ ] An approval at delegated_subagent scope gates the subagent call but not the parent orchestrator.
- [ ] Approval scope is tied to execution_unit_context level, not to concern_id; multiple concerns can exist within the same scope.
- [ ] HITL checkpoints do not use `checkpoints.hitl.{run_id}` or `checkpoints.hitl` as the sole key; approval identity includes run_id plus the finer approval/blocked scope.

### Restart and recovery
- [ ] If a unit restarts (restart_count increments), the blocked_episode_id is preserved and rebound to the same concern_id.
- [ ] The escalation_stack shows all prior attempts; a UI inspection can trace the full recovery path.
- [ ] If runtime identity is unresolvable, escalate to execution_role's escalation chain; do not silently use a default identity.
- [ ] Route fallback (e.g., switching to workspace://project/concern) is logged in the concern record; do not hide route failures.

### Concern cleanup and retention


- [ ] Resolved concerns remain visible for inspection but are marked with resolution metadata (resolved_at, resolved_by, resolution_reason).
- [ ] Dismissed concerns are retained per retention policy (default: 7 days, configurable per concern_class).
- [ ] Archived concerns are moved to a separate ledger; do not delete them.
- [ ] Audit log contains a record of every concern lifecycle transition (created, escalated, approved, resolved, dismissed, archived).

ContractRef: ContractName:Plans/Contracts_V0.md, Primitive:ConcernRecord, Primitive:ApprovalScope

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/GUI_Rebuild_Requirements_Checklist.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### GRRC-002 - Checklist Authority, Naming, And Audit Purpose

```yaml
plan_unit_id: GRRC-002
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: The GUI rebuild checklist is the single auditable summary for verifying the 2026-02-23 GUI rebuild handoff requirements against canonical plan documents, under the canonical owner-section requirement, Puppet Master naming rule, DRY rules, Contracts_V0, and Decision_Policy defaults.
gui_related: true
gui_classification_reason: This unit governs a GUI rebuild checklist and its user-facing product verification scope, even though it is mostly authority and naming metadata.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-002 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: checklist_authority_naming_and_audit_purpose
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0003
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0004
preserved_exact_tokens:
- GUI Rebuild Requirements Checklist (2026-02-23)
- Canonical owner-section requirements
- Coverage blocker concern lifecycle owner section
- Puppet Master
- legacy naming
- single auditable summary
- 2026-02-23 GUI rebuild handoff requirements
negative_constraints: []
compatibility_only_notes:
- If older naming exists, refer to it only as "legacy naming" and do not quote older names.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md owns checklist verification coverage; referenced SSOT documents own implementation details.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- ContractName:Plans/DRY_Rules.md
- ContractName:Plans/Contracts_V0.md
- ContractName:Plans/Decision_Policy.md
```

### GRRC-003 - Concern States And Resolution Kinds

```yaml
plan_unit_id: GRRC-003
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Checklist verification must prove concern lifecycle states are explicitly active, acknowledged, resolved, and dismissed; resolution_kind includes fixed, accepted_risk, superseded, merged, split, invalidated, obsoleted_by_patch, and obsoleted_by_recovery; accepted_risk is a resolution path and never a dismissal shortcut.
gui_related: false
gui_classification_reason: This unit defines concern lifecycle state and resolution semantics, not visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-003 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A concern is in one of the explicit lifecycle states active, acknowledged, resolved or dismissed."
- "resolution_kind is one of fixed, accepted_risk, superseded, merged, split, invalidated, obsoleted_by_patch or obsoleted_by_recovery."
- "accepted_risk resolves a concern and is never used as a dismissal shortcut."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: concern_states_and_resolution_kinds
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- active
- acknowledged
- resolved
- dismissed
- resolution_kind
- fixed
- accepted_risk
- superseded
- merged
- split
- invalidated
- obsoleted_by_patch
- obsoleted_by_recovery
negative_constraints:
- accepted_risk must not be treated as a dismissal shortcut.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-004 - Concern Action Confirmation And Identity Boundaries

```yaml
plan_unit_id: GRRC-004
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Checklist verification must distinguish acknowledge, dismiss, resolve, and lineage-edit confirmation paths; each path records rationale and acting authority, concern identity stays distinct from blocked episodes, review findings, annotations, and graph patch requests, and owner, creator, and resolver roles remain separately testable.
gui_related: true
gui_classification_reason: This unit includes user-visible confirmation paths and concern identity behavior on GUI surfaces.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-004 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The acknowledge, dismiss, resolve and lineage-edit confirmation paths are distinguishable from one another."
- "Each of those confirmation paths records its rationale and its acting authority."
- "A concern's identity stays distinct from a blocked episode, a review finding, an annotation and a graph patch request."
- "Reassigning a concern's ownership does not change the concern's identity."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: concern_action_confirmation_and_identity_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- acknowledge
- dismiss
- resolve
- lineage-edit
- rationale
- acting authority
- blocked episodes
- review findings
- annotations
- graph patch requests
- Owner, creator, and resolver roles
negative_constraints:
- Ownership reassignment must not change concern identity.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-005 - Orchestrator Blind-spot Verification Scope

```yaml
plan_unit_id: GRRC-005
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Remaining high-value Orchestrator blind spots stay in checklist scope, including Source Control/worktree handshake, widget-system hostability and persistence, command palette, shortcut, context-menu, bulk-action integration, large-graph and many-record performance, multi-run behavior, object text search, escalation beyond in-page alerts, dense records accessibility, and safety confirmation.
gui_related: true
gui_classification_reason: This unit verifies GUI workflows, command surfaces, accessibility, performance, and confirmation behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-005 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: orchestrator_blind_spot_verification_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- Source Control/worktree handshake
- widget-system hostability
- command palette
- shortcut
- context-menu
- bulk-action
- /performance
- multi-run
- /text
- /escalation
- /records
- /confirmation
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-006 - Orchestrator Tab Redesign And Tiers Retirement

```yaml
plan_unit_id: GRRC-006
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: 'The Orchestrator tab redesign is explicit: Progress is the widget-hosting operational summary; Plan Compile is the plans-to-code projection tab; Seams replaces Tiers as seam-first, package-second, node-on-drill-in hierarchy; Node Graph, Evidence, History, and Ledger remain native tabs; non-Progress Orchestrator widget layouts and Tiers-era identifiers remain migration evidence only.'
gui_related: true
gui_classification_reason: This unit directly governs GUI navigation, tabs, widget hostability, and retired Orchestrator layout behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-006 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: orchestrator_tab_redesign_and_tiers_retirement
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- Progress
- Seams
- Node Graph
- Evidence
- History
- Ledger
- Tiers
- tier_id
- TierChanged
- /Tiers
- Orch/Tiers
- widget_layout:v1:orchestrator:tiers
- widget.tier_tree
- work package
- feature seam
- lane
- promotion
- contamination
- resolution-thread
negative_constraints:
- Orchestrator_Page must retire Tiers and must not restore Tiers as the mental model.
compatibility_only_notes: []
stale_retired_dispositions:
- Non-Progress Orchestrator widget layouts are retired; /Tiers, Orch/Tiers, widget_layout:v1:orchestrator:tiers, widget_layout:v1:orchestrator:evidence, widget_layout:v1:orchestrator:history, widget_layout:v1:orchestrator:ledger, and widget.tier_tree remain migration evidence only.
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-007 - Ledger Paging And Run Graph Performance Targets

```yaml
plan_unit_id: GRRC-007
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Exact record inspection in Ledger uses paging rather than eager full materialization, and Run_Graph_View performance verification covers 500-node render targets, 1000-node stretch targets, 60 fps pan/zoom, layout under 500ms at 500 nodes, and initial load under 1s at 500 nodes.
gui_related: true
gui_classification_reason: This unit defines visible Ledger inspection and Run Graph interaction performance targets.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-007 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: ledger_paging_and_run_graph_performance_targets
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- Ledger
- paging
- exactness
- 500-node render targets
- 1000-node stretch targets
- 60 fps pan
- /zoom
- layout under 500ms
- initial load under 1s
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-008 - Cross-doc Checklist Reference Surfaces

```yaml
plan_unit_id: GRRC-008
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Checklist rows preserve cross-doc references for runtime artifacts, command surfaces, tools and memory-adjacent requirements, container packaging, usage artifacts, and Orchestrator artifacts through both Plans/*.md paths and slash aliases.
gui_related: false
gui_classification_reason: This unit is a cross-document reference and ownership-routing requirement rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-008 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: cross_doc_checklist_reference_surfaces
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0005
preserved_exact_tokens:
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/newtools.md
- Plans/assistant-memory-subsystem.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Document_Packaging_Policy.md
- Plans/usage-feature.md
- /FinalGUISpec.md
- /Runtime_Artifacts_Panel.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Referenced owner docs own implementation details; this checklist verifies their coverage without becoming an alternate owner.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-009 - Orchestrator Tabs And Widget-hostability Verification

```yaml
plan_unit_id: GRRC-009
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: The verification table fails if Tiers remains canonical, if Plan Compile is omitted from the seven-tab shell, if non-Progress Orchestrator tabs remain widget canvases, or if widget hostability extends beyond Dashboard, Usage, and Orchestrator Progress.
gui_related: true
gui_classification_reason: This unit verifies visible Orchestrator tabs and widget-hosting behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-009 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: orchestrator_tabs_and_widget_hostability_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0006
preserved_exact_tokens:
- Orchestrator tabs
- Progress
- Plan Compile
- Seams
- Node Graph
- Evidence
- History
- Ledger
- Tiers
- Widget hostability
- Dashboard
- Usage
- Orchestrator Progress
negative_constraints:
- Fail if Tiers remains canonical, if Plan Compile is omitted, or if Plan Compile, Seams, Node Graph, Evidence, History, or Ledger are still treated as widgetized.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-010 - Runtime Identity, Projection, Usage, And Source-open Verification

```yaml
plan_unit_id: GRRC-010
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Verification fails unless runtime approval identity uses run_id, node_id, blocked_sequence, optional attempt_id, and allowed_action_ids; runtime identity display preserves inherited/overridden, requested/effective, honored/skipped/clamped states; projection_freshness and projection_health remain separate; usage correlates by usage_event_ref and runtime attribution; source-open behavior preserves route_target and OpenSubject/OpenFile split.
gui_related: true
gui_classification_reason: This unit verifies user-visible runtime identity, projection state, usage correlation, and source-open behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-010 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Runtime approval identity uses run_id, node_id, blocked_sequence, the optional attempt_id and allowed_action_ids."
- "request_id, tier_id and allowed_actions[] are not primary in runtime approval identity."
- "The runtime identity display keeps inherited/overridden, requested/effective and honored/skipped/clamped states distinct rather than collapsed."
- "Source-open behaviour keeps route_target and the OpenSubject/OpenFile split."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: runtime_identity_projection_usage_and_source_open_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0006
preserved_exact_tokens:
- run_id
- node_id
- blocked_sequence
- attempt_id?
- allowed_action_ids[]
- request_id
- tier_id
- allowed_actions[]
- inherited/overridden
- requested/effective
- honored/skipped/clamped
- projection_freshness
- projection_health
- usage_event_ref
- route_target
- OpenSubject
- OpenFile
negative_constraints:
- Fail if request_id, tier_id, or allowed_actions[] remain primary.
- Fail if compact or detailed surfaces collapse runtime identity states.
- Fail if trust is modeled as one overloaded field.
- Fail if path-only open is treated as universal.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-011 - Source Control Boundary And Graph Lineage Verification

```yaml
plan_unit_id: GRRC-011
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Verification preserves a narrow worktree-first Source Control boundary, operational lane/package/seam Orchestrator ownership, and graph patch lineage where patches create new generations and retain superseded visible paths rather than rewriting in place.
gui_related: true
gui_classification_reason: This unit covers user-facing Source Control and graph lineage verification behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-011 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A graph patch creates a new generation and keeps the superseded path visible rather than rewriting the graph in place."
- "The Source Control boundary stays narrow and worktree-first, and Orchestrator does not duplicate raw worktree inventory."
- "Operational lane, package and seam ownership stays with Orchestrator."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: source_control_boundary_and_graph_lineage_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0006
preserved_exact_tokens:
- Source Control boundary
- narrow worktree-first Source Control
- operational lane/package/seam Orchestrator
- Graph lineage
- graph patches
- new generations
- superseded visible paths
negative_constraints:
- Fail if Source Control becomes lane-first canon or Orchestrator duplicates raw worktree inventory.
- Fail if graph patching still rewrites in place conceptually.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-012 - Instant Grep Rebuild Concurrency Verification

```yaml
plan_unit_id: GRRC-012
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Instant Grep rebuild verification requires regex-index rebuilds to write to a new generation directory, publish the live snapshot through one ArcSwap::store() pointer swap, keep reader queries wait-free on held snapshots, and follow storage-plan and Wiring_Matrix publication contracts.
gui_related: false
gui_classification_reason: This unit defines indexing concurrency and publication semantics, not GUI layout.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-012 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A regex-index rebuild writes into a new generation directory rather than mutating the current generation in place."
- "The live snapshot is published through exactly one ArcSwap::store() pointer swap."
- "A reader query on a held snapshot stays wait-free while the rebuild runs."
- "The rebuild follows the storage-plan and Wiring_Matrix publication contracts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: instant_grep_rebuild_concurrency_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0006
preserved_exact_tokens:
- Instant Grep rebuild concurrency
- Regex-index rebuilds
- new generation directory
- ArcSwap::store()
- reader queries remain wait-free
- Plans/storage-plan.md
- Plans/Wiring_Matrix.md
negative_constraints:
- Fail if an index rebuild mutates the current generation in place, blocks live queries, or bypasses the publication contract.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-013 - First-class Concern Model Verification

```yaml
plan_unit_id: GRRC-013
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Verification fails if the concern model remains buried in reviews or alerts only; the concern lifecycle and lineage must be first-class.
gui_related: false
gui_classification_reason: This unit defines concern-model verification semantics rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-013 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Verification fails while the concern model exists only inside reviews or alerts."
- "The concern lifecycle and its lineage are first-class rather than incidental to a review or an alert."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: first_class_concern_model_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0006
preserved_exact_tokens:
- Concern model
- first-class concern lifecycle
- lineage
- reviews/alerts only
negative_constraints:
- Fail if concerns remain buried in reviews/alerts only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/FileManager.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-014 - Command Catalog Coverage

```yaml
plan_unit_id: GRRC-014
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Verify the current widget, Run Graph, Orchestrator preview/open/build, and chat compact-context IDs against UI_Command_Catalog sections 2.3 through 2.6. ACD-252 retires the detached usage pop-out and its cmd.chat.open_usage_popout and cmd.chat.close_usage_popout command IDs.
gui_related: true
gui_classification_reason: This unit covers user-facing command palette, shortcut, context-menu, and command registry behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-014 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: command_catalog_coverage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0007
preserved_exact_tokens:
- cmd.widget.*
- cmd.graph.*
- cmd.orchestrator.*
- cmd.orchestrator.preview_open
- cmd.orchestrator.preview_stop
- cmd.orchestrator.open_preview_artifact
- cmd.orchestrator.build_run
- cmd.orchestrator.open_build_artifact
- cmd.chat.compact_context
- cmd.chat.open_usage_popout
- cmd.chat.close_usage_popout
- Plans/UI_Command_Catalog.md
- 2.3 through 2.6
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- ACD-252 retires cmd.chat.open_usage_popout and cmd.chat.close_usage_popout. Both IDs document detached usage pop-out lineage.
owner_boundary_notes:
- Plans/UI_Command_Catalog.md owns command registry details; this checklist verifies coverage.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-015 - Checklist Completion Criteria

```yaml
plan_unit_id: GRRC-015
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: The GUI rebuild checklist is complete only when every verification-table row is PASS and verifier gates pass.
gui_related: false
gui_classification_reason: This unit defines checklist completion and validation criteria, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-015 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: checklist_completion_criteria
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0008
preserved_exact_tokens:
- Completion Criteria
- PASS
- verifier gates pass
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Widget_System.md, ContractName:Plans/Run_Graph_View.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md'
```

### GRRC-016 - Source Control And GitHub Actions Surface Separation

```yaml
plan_unit_id: GRRC-016
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: 'Source Control and GitHub Actions are separate first-class surfaces: Source Control owns Changes, History, Graph, Worktrees, Branches, and Stash; GitHub Actions owns Current Branch, Workflows, Settings, rerun, cancel, pin, and secrets/variables/environments CRUD.'
gui_related: true
gui_classification_reason: This unit governs visible source-control and hosted-workflow surfaces.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-016 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With a GitHub automation binding selected, Actions & Pipelines uses the repository_automation side panel for Current Branch, Workflows and Settings. Rerun and cancel target GitHub’s hosted workflow when the operation is permitted."
- "For a Git repository, Changes and Worktrees are on Source Control, with the graph under History and stashes under Branches. Opening these Git views does not require the GitHub Actions surface."
- "Reading a saved github_actions panel alias selects repository_automation with a GitHub automation binding and creates no additional side-panel occupant."
- "Within a selected GitHub binding, Current Branch hosts pins, rerun and cancel. GitHub Actions Settings hosts repository administration for secrets, variables and environments within the binding’s admin permissions."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: source_control_and_github_actions_surface_separation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- Source Control surface
- Changes
- History
- Graph
- Worktrees
- Branches / Stash
- not merged into GitHub Actions
- GitHub Actions surface
- Current Branch
- Workflows
- Settings
- rerun/cancel/pin
- secrets/variables/environments CRUD
negative_constraints:
- Source Control must not be merged into GitHub Actions.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-017 - Docker Manager Visibility, Breadth, And Ownership

```yaml
plan_unit_id: GRRC-017
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Docker Manager is the contextual canonical container-runtime surface for Docker-related projects, covers containers, images, compose, registries, build/bake, Publish/Unraid, networks, volumes, contexts, and project-focused Kubernetes, and treats the older Hide Docker Manage spelling as a migration alias only.
gui_related: true
gui_classification_reason: This unit directly governs the visible Docker Manager surface and its project-context behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-017 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: docker_manager_visibility_breadth_and_ownership
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- Docker Manager
- Hide Docker Manager when not used in Project.
- Hide Docker Manage when not used in Project.
- containers
- images
- compose
- registries
- build/bake
- Publish / Unraid
- networks/volumes/contexts
- project-focused Kubernetes
- container-runtime
- container-related
negative_constraints: []
compatibility_only_notes:
- The older Hide Docker Manage when not used in Project. key is a migration alias only.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Containers_Registry_and_Unraid.md owns Docker Manager/container-runtime behavior; GUI checklist verifies visibility and breadth.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-018 - DockerHub Auth UX And Repo Creation Safety

```yaml
plan_unit_id: GRRC-018
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: DockerHub auth UX includes browser login plus PAT, requested-vs-effective capability display, and disabled-with-explanation controls for partial capability; missing-repo creation is explicit, non-bypassable, and distinct from image-push approval.
gui_related: true
gui_classification_reason: This unit governs user-visible authentication, disabled-state, and confirmation behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-018 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "DockerHub auth offers browser login plus a PAT."
- "A partial-capability state shows its controls disabled with an explanation beside the requested-vs-effective capability display."
- "Missing-repo creation is an explicit, non-bypassable step that stays separate from image-push approval."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: dockerhub_auth_ux_and_repo_creation_safety
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- DockerHub auth UX
- Browser login plus PAT
- requested-vs-effective capability display
- disabled-with-explanation controls
- partial capability
- Missing-repo creation
- explicit
- non-bypassable
- image-push approval
negative_constraints:
- Missing-repo creation must remain distinct from image-push approval.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-019 - Orchestrator Pivots And Usage/Ledger Deep Links

```yaml
plan_unit_id: GRRC-019
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Orchestrator exposes Open in Source Control, Open in Actions & Pipelines, and Open in Docker Manager with preserved context, and cost-bearing receipts from these surfaces deep-link into canonical Usage/Ledger rather than feature-local cost views. Open in GitHub Actions is migration-read input only and normalizes to repository_automation with an explicit GitHub AutomationBinding (Crosswalk C-042).
gui_related: true
gui_classification_reason: This unit defines visible Orchestrator pivot actions and Usage/Ledger navigation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-019 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: orchestrator_pivots_and_usage_ledger_deep_links
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- Open in Source Control
- Open in GitHub Actions
- Open in Docker Manager
- preserved context
- Usage/Ledger linkage
- cost-bearing receipts
- Show in Ledger
- Show in Usage
- canonical Usage/Ledger
- feature-local cost view
negative_constraints:
- Cost-bearing receipts must not route only to a feature-local cost view.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-020 - GitHub Auth Boundary And Actions Readiness

```yaml
plan_unit_id: GRRC-020
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Git transport auth and GitHub API auth remain separate; github_api tokens never transfer to SSH remotes, GitHub API auth failure is a canonical blocked/runtime condition, and Actions readiness re-evaluates on relevant branch, workflow, settings, dispatch, and secrets/variables/environments events through event-driven plus bounded refresh semantics.
gui_related: true
gui_classification_reason: This unit covers user-visible GitHub auth failure, readiness, and Actions-gated surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-020 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Git transport auth and GitHub API auth stay separate, and a github_api token never transfers to an SSH remote."
- "A GitHub API auth failure is reported as a canonical blocked/runtime condition."
- "Actions readiness re-evaluates on branch, workflow, settings, dispatch and secrets/variables/environments events, through event-driven plus bounded refresh semantics that are not timer-only or manual-only."
- "A stale snapshot cannot authorize an Actions-gated Orchestrator step."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: github_auth_boundary_and_actions_readiness
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- Git transport auth
- GitHub API auth
- github_api
- SSH remotes
- canonical blocked/runtime condition
- GitHub Actions > Current Branch
- dispatch forms
- GitHub Actions > Settings
- workflow-file saves
- branch/worktree changes
- secrets/variables/environments CRUD
- event-driven plus bounded refresh
- stale snapshots cannot authorize
negative_constraints:
- github_api tokens never transfer to SSH remotes.
- Stale snapshots cannot authorize Actions-gated Orchestrator steps.
- Readiness is not timer-only or manual-only.
compatibility_only_notes: []
stale_retired_dispositions:
- Actions readiness must be event-driven plus bounded refresh; stale snapshots cannot authorize Actions-gated Orchestrator steps.
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-021 - Runtime Payload Lineage And Legacy Runtime Aliases

```yaml
plan_unit_id: GRRC-021
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Runtime-analysis exports, receipts, artifacts, and runtime blocked payloads reuse scheduler attempt/safe-point/remediation identities and canonical route payload shapes; docker_manage_surface_state migrates into Docker Manager state, allowed_action_ids replaces legacy recovery_options, and legacy runtime aliases remain compatibility evidence only.
gui_related: false
gui_classification_reason: This unit governs runtime payload identity and migration aliases, not visible layout.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-021 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A runtime-analysis export, receipt, artifact or runtime blocked payload reuses the scheduler attempt, safe-point and remediation identity and the canonical route payload shape."
- "A runtime-analysis export does not create a feature-local receipt ID when the canonical attempt or payload identity is available."
- "allowed_action_ids replaces the legacy recovery_options, and a legacy runtime alias counts as compatibility evidence only."
- "docker_manage_surface_state migrates into Docker Manager state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: runtime_payload_lineage_and_legacy_runtime_aliases
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- /attempt/safe-point/remediation
- /payload
- docker_manage_surface_state
- allowed_action_ids[]
- recovery_options[]
- runtime-analysis exports
- receipts
- artifacts
negative_constraints:
- Runtime-analysis exports must not create feature-local receipt IDs when canonical attempt/payload identity is available.
compatibility_only_notes:
- 'Runtime payload lineage rows are compatibility-sensitive: legacy recovery_options[] is a migration alias only when it conflicts with allowed_action_ids[].'
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-022 - Stale Proof Text And IA Migration Dispositions

```yaml
plan_unit_id: GRRC-022
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Stale checklist proof text is not a readiness signal; checklist consumers must use first-class Source Control, GitHub Actions, and Docker Manager surfaces, runtime consumers must not become alternate owners, persona references use requested_persona and effective_persona, and older generated-actions-settings, combined Git/GitHub, Docker Manage, and side-panel occupant lists are migration evidence only.
gui_related: false
gui_classification_reason: This unit records stale/compatibility IA dispositions and owner boundaries rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-022 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: stale_proof_text_and_ia_migration_dispositions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0009
preserved_exact_tokens:
- Stale checklist proof text is not a readiness signal
- Source Control
- GitHub Actions
- Docker Manager
- requested_persona
- effective_persona
- generated-actions-settings
- combined Git/GitHub
- Docker Manage
- side-panel occupant lists
- migration evidence only
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Stale checklist proof text is not a readiness signal.
- Older generated-actions-settings, combined Git/GitHub, Docker Manage, and side-panel occupant lists are migration evidence only when they conflict with accepted IA.
owner_boundary_notes:
- Run_Graph_View.md, Orchestrator_Page.md, and GUI_Rebuild_Requirements_Checklist.md are runtime consumers of Source Control, GitHub Actions, and Docker Manager owner docs rather than alternate owners.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md'
split_recommendation_reason: The source span contains multiple checklist atoms with different implementation and GUI surfaces; repeated source lineage preserves exact source provenance without inventing subspans.
```

### GRRC-023 - Derived Evidence Regeneration Constraint

```yaml
plan_unit_id: GRRC-023
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Plans/.evidence/** is not live canon; after GUI rebuild checklist verification, evidence artifacts under Plans/.evidence/** and /.evidence/ must be regenerated from current SSOT docs rather than edited or cited as canonical requirements.
gui_related: false
gui_classification_reason: This unit defines governance/evidence regeneration constraints, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-023 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: derived_evidence_regeneration_constraint
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0010
preserved_exact_tokens:
- Plans/.evidence/**
- not live canon
- GUI rebuild checklist verification
- /.evidence/
- re-generate
- re-generated
- current SSOT docs
- edited or cited as canonical requirements
negative_constraints:
- Plans/.evidence/** must not be edited or cited as canonical requirements.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Evidence artifacts are governance outputs; live canon remains in SSOT plan docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-024 - Artifacts Panel And Usage/Ledger Linkage

```yaml
plan_unit_id: GRRC-024
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: The rebuilt GUI checklist verifies the Artifacts panel in view inventory and panel system, single side-panel slot toggling for Git, Docker, Source Control, Unraid, Artifacts, and Files with last-click wins behavior, while the Chat entry shows or hides the chat column instead (DL-187, D40), and Usage/Ledger linkage from cost_usage artifacts through Show in Ledger and Show in Usage actions.
gui_related: true
gui_classification_reason: This unit governs visible panel inventory, side-panel toggling, and user-facing Usage/Ledger actions.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-024 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: artifacts_panel_and_usage_ledger_linkage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0011
preserved_exact_tokens:
- Artifacts panel
- FinalGUISpec §7.1
- §4.1
- §5
- Git
- Docker
- Source Control
- Unraid
- Artifacts
- Chat
- Files
- single side-panel slot
- last-click wins
- cost_usage
- Show in Ledger
- Show in Usage
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-025 - Concern Creation, Stable IDs, Episodes, And Escalation Stack

```yaml
plan_unit_id: GRRC-025
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Before shipping the rebuilt Orchestrator GUI, concern lifecycle verification must prove that blocking conditions create concerns, concern_id remains stable across restarts and re-entries unless root cause changes, blocked_episode_id increments monotonically, escalation_stack frames are append-only, and Dismiss /resolve paths record resolution_kind, rationale, and explicit cross-links.
gui_related: false
gui_classification_reason: This unit defines lifecycle identity and audit semantics, not visible presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-025 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For a qualifying new Project condition with current source and authority evidence and no matching concern, an accepted creation by an authorized creator produces one active concern at revision one. A worker nomination by itself creates no concern."
- "Across restart and re-entry for the same root cause, concern_id stays fixed. Successive blocked episodes increment blocked_episode_id monotonically."
- "After escalation adds a frame to escalation_stack, all previous frames are still present in the same order."
- "For an admitted dismissal or resolution, the concern’s resolution_kind and evidence or lineage links can be inspected together with the rationale from the typed action response."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: concern_creation_stable_ids_episodes_and_escalation_stack
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0013
preserved_exact_tokens:
- Before shipping the rebuilt Orchestrator GUI
- concern_id
- blocked_episode_id
- escalation_stack
- root-cause changes
- monotonically
- frames are never removed or reordered
- Dismiss `/resolve`
- resolution_kind
- rationale
- explicit cross-linking
negative_constraints:
- A new concern_id is minted only for root-cause changes.
- Escalation stack frames are never removed or reordered.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-026 - Concern Visibility, Filtering, Notification, And Visual Distinction

```yaml
plan_unit_id: GRRC-026
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Before shipping the rebuilt Orchestrator GUI, active concerns must be visible to users with execute permission on execution_unit_context, escalation internals are hidden unless audit mode is active, help/notification surfaces show concern_id and general guidance without sensitive escalation details, and dismissed concerns are visually distinguished from resolved concerns.
gui_related: true
gui_classification_reason: This unit governs visible concern filtering, help/notification surfaces, and visual distinction between dismissed and resolved concerns.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-026 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An active concern is visible to a user who holds execute permission on execution_unit_context."
- "Escalation internals stay hidden unless audit mode is active."
- "A help or notification surface shows the concern_id and general guidance without sensitive escalation details."
- "A dismissed concern is visually distinguished from a resolved concern."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: concern_visibility_filtering_notification_and_visual_distinction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0014
preserved_exact_tokens:
- active concerns
- execute permission
- execution_unit_context
- audit mode
- Help/notification surfaces
- concern_id
- sensitive escalation details
- Dismissed concerns
- visually distinguished
- resolved concerns
- concern_reason
- transfer_coverage
negative_constraints:
- Escalation stack internals stay hidden unless audit mode is active.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-027 - Approval Scope Isolation And HITL Key Shape

```yaml
plan_unit_id: GRRC-027
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Before shipping the rebuilt Orchestrator GUI, approval scope isolation must prove run-scope approvals gate the entire run, node-scope approvals gate only that node, delegated_subagent approvals gate the subagent call but not the parent orchestrator, approval scope is tied to execution_unit_context, and HITL checkpoint keys are not only checkpoints.hitl.{run_id} or checkpoints.hitl.
gui_related: false
gui_classification_reason: This unit defines approval identity and HITL key semantics, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-027 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A run-scope approval gates the entire run, while a node-scope approval gates only that node."
- "A delegated_subagent approval gates the subagent call and not the parent orchestrator."
- "Approval scope is tied to execution_unit_context."
- "A HITL checkpoint key is not only checkpoints.hitl.{run_id} and not only checkpoints.hitl."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: approval_scope_isolation_and_hitl_key_shape
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0015
preserved_exact_tokens:
- run scope
- node scope
- delegated_subagent scope
- execution_unit_context
- concern_id
- checkpoints.hitl.{run_id}
- checkpoints.hitl
- run_id
- approval/blocked scope
negative_constraints:
- HITL checkpoints do not use checkpoints.hitl.{run_id} or checkpoints.hitl as the sole key.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-028 - Restart, Recovery Inspection, Identity Escalation, And Route Fallback

```yaml
plan_unit_id: GRRC-028
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Before shipping the rebuilt Orchestrator GUI, restart and recovery behavior must preserve and rebind blocked_episode_id when restart_count increments, allow UI inspection to trace the full recovery path, escalate unresolvable runtime identity to execution_role escalation, and log route fallback such as workspace://project/concern in the concern record.
gui_related: true
gui_classification_reason: This unit includes UI inspection and visible recovery/fallback behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-028 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "After a restart that increments restart_count, blocked_episode_id is preserved and rebound rather than reissued."
- "UI inspection can trace the full recovery path of the episode."
- "An unresolvable runtime identity escalates to execution_role escalation instead of silently taking a default identity."
- "A route fallback such as workspace://project/concern is logged in the concern record rather than hidden."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: restart_recovery_inspection_identity_escalation_and_route_fallback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0016
preserved_exact_tokens:
- restart_count
- blocked_episode_id
- UI inspection
- full recovery path
- runtime identity
- execution_role
- workspace://project/concern
- route fallback
- concern record
- do not hide route failures
negative_constraints:
- Do not silently use a default identity when runtime identity is unresolvable.
- Do not hide route failures.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

### GRRC-029 - Concern Cleanup, Retention, Archive, And Audit Log

```yaml
plan_unit_id: GRRC-029
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: Before shipping the rebuilt Orchestrator GUI, resolved concerns remain inspectable with resolved_at, resolved_by, and resolution_reason metadata; dismissed concerns are retained by policy with default seven-day configurable retention; archived concerns move to a separate ledger rather than being deleted; and the audit log records every lifecycle transition.
gui_related: false
gui_classification_reason: This unit defines retention and audit-log semantics rather than GUI layout.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through GRRC-029 instead of broad GRRC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A resolved concern stays inspectable with its resolved_at, resolved_by and resolution_reason metadata."
- "A dismissed concern is retained by policy for a default of seven days, configurable per concern_class."
- "An archived concern moves to a separate ledger instead of being deleted."
- "The audit log records every lifecycle transition, including created, escalated, approved, resolved, dismissed and archived."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_rebuild_checklist_drift
reasoning_tier: standard
context_scope: gui_rebuild_requirements_checklist_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: concern_cleanup_retention_archive_and_audit_log
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0017
preserved_exact_tokens:
- resolved_at
- resolved_by
- resolution_reason
- dismissed concerns
- 'default: 7 days'
- configurable per concern_class
- Archived concerns
- separate ledger
- do not delete
- Audit log
- created
- escalated
- approved
- resolved
- dismissed
- archived
negative_constraints:
- Archived concerns are moved to a separate ledger; do not delete them.
compatibility_only_notes:
- Audit lifecycle transition wording is preserved for compatibility with the source checklist.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md remains the checklist owner for this verification requirement while implementation ownership follows the referenced owner docs.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, Primitive:ConcernRecord, Primitive:ApprovalScope'
```

### GRRC-001 - GUI Rebuild Requirements Checklist Retired Source-Preserving Bridge

```yaml
plan_unit_id: GRRC-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: GRRC-001 is retained only as migration-lineage compatibility disposition for the retired GUI_Rebuild_Requirements_Checklist source-preserving bridge. Product coverage has been atomized into GRRC-002 through GRRC-029 or structurally dispositioned, and GRRC-001 must not re-own checklist product spans or use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: This retired bridge records migration lineage only; product GUI coverage is owned by fine-grained GRRC PlanUnits.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- GRRC-001 no longer uses source_preserving_planunit compile mode.
- GRRC-002 through GRRC-029 own product coverage for atomized GUI rebuild checklist spans.
- Structural spans are explicit coverage dispositions, not product coverage owned by GRRC-001.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GUI_Rebuild_Requirements_Checklist-S0020
preserved_exact_tokens:
- GRRC-001
- source_preserving_planunit
- source_preserving_bridge_retired
- GUI Rebuild Requirements Checklist (2026-02-23)
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
- GUI_Rebuild_Requirements_Checklist-S0020
negative_constraints:
- GRRC-001 must not re-own atomized GUI_Rebuild_Requirements_Checklist product coverage.
- GRRC-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this retired bridge.
compatibility_only_notes:
- GRRC-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former GRRC-001 source-preserving bridge is retired by Phase 2B batch 080.
owner_boundary_notes:
- GRRC-002 through GRRC-029 own atomized GUI rebuild checklist product coverage.
- GUI_Rebuild_Requirements_Checklist-S0020 is migration-lineage coverage only after bridge retirement.
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

## Migration Coverage

Original hash: `d24273041bd0358f8c0c529d8a434baca7fb88f5ea5ad322408feaf770edfa2a`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batch 080 atomized `GUI_Rebuild_Requirements_Checklist-S0001` through `GUI_Rebuild_Requirements_Checklist-S0017` into `GRRC-002` through `GRRC-029`, with dense concern lifecycle, verification-table, and DockerHub/Unraid GUI addendum spans split where safe. `GUI_Rebuild_Requirements_Checklist-S0018`, `GUI_Rebuild_Requirements_Checklist-S0019`, and `GUI_Rebuild_Requirements_Checklist-S0021` are structural owner-map, PlanUnits heading, and Migration Coverage dispositions. `GRRC-001` is retired as migration-lineage compatibility coverage for `GUI_Rebuild_Requirements_Checklist-S0020`; this document has no residual source-preserving product coverage. This batch did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## Ledger Compile Addendum - pldg-20260614-001

### GRRC-030 - Concern Lifecycle Verification Coverage Compile Addendum

```yaml
plan_unit_id: GRRC-030
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: >-
  GUI_Rebuild_Requirements_Checklist consumes concern lifecycle, concern routing, approval scope, blocked owner taxonomy, projection trust,
  and action gating as verification coverage. It must not own the implementation contract for concern records or lifecycle fields; those remain
  with Contracts, Orchestrator, storage, HITL, and Final GUI owner docs.
gui_related: true
gui_classification_reason: This checklist verifies GUI rebuild surfaces and user-visible concern lifecycle behavior.
depends_on: [CV-279, OP-020, F3-387]
unblocks: []
acceptance_criteria:
  - Checklist items point to owner docs for concern lifecycle behavior.
  - Verification coverage does not duplicate implementation ownership.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual checklist owner-reference review
risk_class: checklist_owner_drift
reasoning_tier: standard
context_scope: gui_rebuild_verification_coverage
implementation_surfaces: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: verification_coverage_only, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0071
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0073
preserved_exact_tokens: ["concern lifecycle", "verification coverage", "not implementation ownership", "GUI_Rebuild_Requirements_Checklist"]
negative_constraints:
  - Do not make the checklist the implementation owner for concern lifecycle or blocked-state fields.
owner_hints: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md, Plans/Orchestrator_Page.md]
```

### GRRC-031 - GUI Usage Acceptance Fixture Matrix Checklist Gate

```yaml
plan_unit_id: GRRC-031
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: >-
  The GUI rebuild checklist is not Usage-complete until it verifies the UF-088 fixture matrix across
  Usage, Ledger, Context Detail Pane and chat usage surfaces, Dashboard-hosted Usage widgets,
  Runtime Artifacts, Run Graph, Orchestrator, provider/settings rows, and model rows. Required
  checklist fixtures are GUI-USG-001 missing usage, GUI-USG-002 provider-reported zero, GUI-USG-003
  unknown cost, GUI-USG-004 BYOK/subscription hidden cost, GUI-USG-005 disabled quota bucket,
  GUI-USG-006 cache zero versus unsupported, GUI-USG-007 inclusive/exclusive no-double-count,
  GUI-USG-008 partial/aborted stream, GUI-CBP-001 Antigravity missing commands, GUI-CBP-002
  Antigravity G1 credits, GUI-ROUTE-001 object-first usage route, GUI-RAW-001 non-chat diagnostic
  Raw/Curated redaction, and GUI-RAP-001 runtime-artifact envelope plus per-type validation.
gui_related: true
gui_classification_reason: This checklist gate verifies user-visible Usage, dashboard/widget, chat/detail, provider/model, and runtime-artifact GUI behavior.
depends_on: [UF-087, UF-088, F3-418, WS-015, ACD-434, MA-069, MS-136, RAP-043, RAP-044, UCC-109, WM-043]
unblocks: []
acceptance_criteria:
  - "GUI-USG-001 through GUI-USG-008 are present as named checklist fixtures and cover missing usage, provider zero, unknown cost, hidden BYOK/subscription cost, disabled quota, cache zero versus unsupported, no-double-count, and partial/aborted streams."
  - "GUI-CBP-001 and GUI-CBP-002 verify Antigravity CLI `antigravity_cli` route `agy`, missing `/stats` `/usage` `/quota` `/credits`, disabled buckets, and G1 credits as credits-only state."
  - "GUI-ROUTE-001 verifies the PMConcept7 Ledger attempt branch uses route_target.object_kind = usage_attempt and object_id from attempt_id, repeats attempt_id at top level, retains usage_event_ref plus UsageRecord/runtime/provider refs as correlation, and carries no OpenSubject; event-primary artifact routes remain usage_event/usage_event_ref."
  - "GUI-RAW-001 verifies non-chat diagnostic Curated normalized fields and Raw redacted refs, hashes, omitted counts, and permission state without credentials, account identifiers, local paths, or raw provider secrets."
  - "GUI-RAP-001 verifies cost_usage and tool_llm_trace artifacts validate against the envelope plus matching per-type schema and reject envelope-only or arbitrary non-empty type_payload payloads."
  - "Checklist evidence spans Usage, Ledger, Context Detail Pane, chat usage surfaces, Dashboard-hosted Usage widgets, Runtime Artifacts, Run Graph, Orchestrator, provider/settings rows, and model rows."
  - "Shared fixture coverage verifies that non-chat diagnostics retain their redaction contract while chat context/message surfaces expose no source-composition, raw/curated source-inspection view or per-run inclusion receipt."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-usage-gui-fixtures
  - python3 scripts/pm-plans-verify.py validate-runtime-artifact-schemas
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-shard-plans.py --check
  - future GUI Usage fixture suite
  - future Dashboard Usage widget fixture suite
  - future chat Context Detail Pane usage fixture suite
  - future provider/model usage-state fixture suite
risk_class: gui_usage_fixture_false_pass
reasoning_tier: high
context_scope: gui_usage_fixture_matrix_checklist_gate
implementation_surfaces: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/usage-feature.md, Plans/FinalGUISpec.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: gui_usage_fixture_matrix_checklist_gate, create_worknodes: false}
source_lineage:
  - Plans/usage-feature.md#UF-088
  - Plans/FinalGUISpec.md#F3-418
  - Plans/Runtime_Artifacts_Panel.md#RAP-044
  - subagent:GUI checklist/fixture auditor
  - "DL-475; settings batch 2 round r2 complete context-inspection sweep, 2026-11-12"
preserved_exact_tokens:
  - GUI-USG-001
  - GUI-USG-002
  - GUI-USG-003
  - GUI-USG-004
  - GUI-USG-005
  - GUI-USG-006
  - GUI-USG-007
  - GUI-USG-008
  - GUI-CBP-001
  - GUI-CBP-002
  - GUI-ROUTE-001
  - GUI-RAW-001
  - GUI-RAP-001
  - antigravity_cli
  - agy
negative_constraints:
  - Do not render missing, unknown, hidden_byok, hidden_subscription, disabled, not_exposed, stale, estimated, failed, partial, or unsupported usage states as zero or success.
  - Do not route Usage primarily by timestamp, run-only, thread-only, tier-only, or artifact-only filters when usage_event_ref is available.
  - Do not expose unredacted Raw provider payloads, credentials, account identifiers, or local machine paths in GUI fixture evidence.
  - Do not accept envelope-only cost_usage or tool_llm_trace artifacts as GUI-ready evidence.
owner_hints: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/usage-feature.md, Plans/FinalGUISpec.md, Plans/Runtime_Artifacts_Panel.md]
owner_boundary_notes:
  - "Raw/Curated redaction and source-level inspection in this shared contract apply only to existing non-chat Usage/Ledger and expert diagnostic surfaces, not the chat context ring, Context Detail Pane or message-info UI. Chat keeps normalized capacity/cost/model/settlement facts and useful compaction status; source accounting and raw references remain internal."
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime GUI checklist rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-42b8d395baf8155efb2d98bc`: unchecked checklist rows are not PASS evidence. The checklist is an auditable summary only after each row references a validator, screenshot, or owner-doc evidence record and has status `pass`, `fail`, `blocked`, or `not_applicable`.
- Repairs `sfk-8bbca61cb9960d94f08e192a`: automatable checklist rows must carry `test_id`, `validator_command?`, `evidence_ref?`, and `owner_doc_ref`. Prose-only assertions remain source-lineage until converted.

## PMConcept7 Home Workspace checklist — 2026-08-04

Superseded 2026-10-09 (DL-180, DL-181): Home is one universal panel system with a fixed chat column, and a terminal is
one session per tab, so this checklist no longer decides whether the GUI rebuild is Home-complete; GRRC-040 and its
rows GUI-PNL-001 to GUI-PNL-018 and GUI-TRM-001 to GUI-TRM-009 do. Retired with the model they check: the four stable
editor panels and File Manager's Open in Panel 1 to 4 (now GUI-PNL-005 and GUI-PNL-006); the more-options popup with
Open Panel, Open Browser in Panel and Collapse Bottom Terminal (the "+" menu, GUI-PNL-003, and collapse of any panel to
its strip, GUI-PNL-001; Restore home layout stays, GUI-PNL-012); Dashboard, Chat and terminal-section movement through
`home_main`, the edge docks, in-canvas floating and the host caps (panels and tabs move by the split tree, GUI-PNL-001,
and the chat moves only by Pop out, GUI-PNL-009); the four terminal sections, four panes per section, workgroup
movement, the section cap and Move Workgroup to New Section (one session per tab, GUI-TRM-001); the bottom-terminal
collapse chevron and its Expand Bottom Terminal label; the surface kebab, grip and terminal empty-section guidance;
the overflow chip of the editor panels (the "+N" list, GUI-PNL-004); and the exact 72-case visual matrix (ATS-075).
What carries over: rendered-outcome evidence rather than dispatch counts, exact restoration on cancel, one command and
one write per commit, the contact-aware silhouette and Retro's three effects (GUI-PNL-002), the minimap as the only
code-pane scrollbar (GUI-PNL-018), dashboard widget gestures (GUI-PNL-010), every look, inline SVG only, no emoji, and
zero page and console errors.

The GUI rebuild is not Home-complete until the evidence set verifies:

- four stable editor panels with Panel 1/2 open defaults, Panel 3/4 closed defaults,
  panel menus, close/reopen identity, Browser access in every panel, and File
  Manager `Open in Panel` submenu targets 1 through 4; Panels 3 and 4 render real
  buffers on open and behave identically to 1 and 2 (tweak wave 2026-08-13; the
  kebab Close Panel row is the single pane-close affordance — the dedicated
  pane-close glyph is retired);
- one 28 by 28 Home more-options button immediately left of Theme whose compact
  popup contains exactly Open Panel, Open Browser in Panel, divider, Collapse
  Bottom Terminal, and Reset Layout (amended 2026-08-13: reset is dual-surface —
  the top-bar row and the Settings Startup & Recovery row both dispatch
  `cmd.workspace_layout.reset`, and the demo's post-reset reload stays off the
  command bus; amended 2026-09-27: the Settings row is Reset the layout under
  App & Input -> Window & panels, asks one plain question first, and dispatches
  the same command);
- Dashboard, Chat, and terminal-section movement through `home_main`, all four
  in-app edge docks, and web in-canvas floating, with independent editor floating
  panels and native Slint multi-window disclosure; floating is explicit-only
  (Pop Out rows on editor panels, Chat, and Dashboard, or the keyboard float key)
  — dragging past the window edge is invalid_target, the chat pop-out floats
  in-canvas with no scrim and never a second chat, and boot demotes persisted
  floating surfaces to `last_docked_host` with a `storage.boot_demote_floating`
  receipt;
- four terminal sections, four visible panes per active section, workgroup movement,
  empty-section behavior, and rejection at the section cap;
- model-first Pointer Events movement/resize with U10 cues, cancellation-safe
  restoration, reduced motion, shared resizer glow/recovery, four-edge scroll
  dissolve, and exactly one command/persist at semantic commit;
- direct-manipulation movement from one grip per eligible surface — as of the
  2026-08-13 tweak wave a small lines-only glyph (two diagonal strokes, no filled
  plate) over an 18 px hit triangle at the surface's TOP-RIGHT corner, clip-path
  hit-test with the empty half falling through, in-glyph focus treatment (the
  same-day top-left corner triangle is retired) — with live neighbour reflow and
  a change-gated in-flow placeholder that projects the TARGET geometry (fair
  share of the destination host; full width plus track thickness in row docks),
  the pickup-band and preview-capture drag guards, no
  target-picker rail, keyboard pick-up/move/drop on the same handle announced through
  a polite live region, the per-surface Move or dock menu rows retired, the kebab
  Placement hint retired, and host
  caps (left/right 3, top/bottom 2, floating 4, home_main uncapped) refusing with
  an announced host_full disposition while normalization spills to home_main;
- resize endpoints on the boundary the gesture moves, proven by changed rendered
  geometry rather than by a dispatch count; adjacent-pair pixel transfer (+N/-N
  exactly, non-adjacent surfaces untouched, no settle flash), fair-share minimum
  degradation so every boundary stays reachable, a floating bottom-right corner
  handle driving both axes, the row-dock full-width track handle driving dock
  thickness through the persisted cross_basis_px field (host-max semantics,
  host-band clamped, migrated from basis_px), and the no-dead-space invariant
  re-summing visible
  home_main bases to the host width so degenerate persisted layouts self-heal;
- a bottom-terminal collapse chevron that both collapses and expands, staying visible
  and hit-testable on the collapsed strip; the top-bar menu row is likewise a toggle
  (runtime relabel to Expand Bottom Terminal while collapsed — tweak wave 2026-08-13);
- Move Workgroup to New Section leaving the vacated source section empty and reusable
  with its guidance state (DL-070 retires the earlier fresh-workgroup reseed below);
  historical wording: reseeding the vacated source section with a fresh
  workgroup in the same commit (tidy guidance state instead at the four-pane cap),
  and reset reconstituting a live workgroup (preferring a section that owns one,
  pristine seed otherwise);
- Open in Panel rendering a real buffer and tab in all four editor panels;
- the width-aware overflow chip present in every open editor panel styled in the
  app portal-menu family, sitting immediately left of the actions cluster with
  live fitting on tab add/remove (a newly opened overflowing tab stays visible,
  displacing the chip-adjacent non-active tab into the picker); editor tab
  drag-reorder that persists on all four panes, survives a re-render, and
  animates as a pointer-capture gesture (wave 4: HTML5 DnD retired; 4 px
  threshold, 1:1 translateX glide, 220 ms neighbour FLIP, 200 ms low-bounce
  settle, model re-render at settle-end, Safari-identical, first re-slot never
  ends the gesture, reduced-motion instant, silhouette glued to the insertion
  slot); latch-based drop targeting (one host transition and one track opening
  per approach into an occupied dock, no painted-stack resolution); model-first
  browser-in-panel deactivation (no resurrectable DOM-only flag); and the
  contact-aware active-tab silhouette
  with independent left/right contact corners, masked shoulder cutouts, the
  translucent frosted rail that ghosts scrolled code beneath the strip,
  per-theme skin tokens (retro hard outline, basic accent-blue crown, glass
  bevel at 84 percent rail alpha), and the minimap as the only code-pane
  scrollbar (native bars suppressed, margin-aligned band);
- the surface kebab as a vertical-dots 16 by 20 control at the surface's right
  edge directly below the grip on every surface (no head-row kebab, no stray
  terminal control strip), 2 px vertical workspace padding via
  --pm-home-pad-y/--pm-home-gap-y with 4 px sides, and the terminal
  empty-section guidance truth-gated by data-pm-term-empty with
  restoreOwnerRefs never dropping section records;
- dashboard widget reorder and grid-snap resize on the shared direct-manipulation
  vocabulary, still persisted under the widget layout contract;
- project/workspace persistence, corruption/migration/off-screen recovery, all ten
  themes, Light/Dark/Auto, inline SVG only, no emoji, and zero page/console errors.
- one source-hashed zero-omission control census, byte-identical dual pipeline
  builds, and the exact 72-case fresh-context visual matrix plus direct headful
  keyboard/drag/blur/glow/scroll/popup pass.

Each row requires a `test_id`, validator or harness command, evidence reference,
owner-document reference, and status. An unchecked or screenshot-only row is not
PASS evidence.

## Shared Runtime GUI Projection Verification Addendum - 2026-08-13

These rows verify that the rebuilt GUI consumes canonical shared-runtime and
domain-owner projections. They do not authorize a GUI-local state machine,
command, event family, receipt, schema, or persistence record. `NOT_RUN` remains
failure to prove the row; a plan validator or screenshot alone cannot turn it
into `PASS`.

| Test ID | Required GUI behavior | Canonical owners | Validator or harness | Evidence ref | Status |
|---|---|---|---|---|---|
| `GUI-SRT-001` | Thread rail uses `ThreadShell`, bounded pinned `PinnedSummary`, and focused-only `ThreadDetail`; a many-thread fixture proves no full-detail fanout. | `Plans/assistant-chat-design.md` ACD-445; `Plans/FinalGUISpec.md` F3-506 | future GUI thread shell/detail subscription census | pending | `NOT_RUN` |
| `GUI-SRT-002` | Offline outbox and reconnect show queued/waiting/cancelled/rejected-stale/accepted truth, server continuation, epoch-fenced replay or snapshot plus buffered live convergence, and no duplicate effect or idempotency-bypassing resend. | `Plans/Shared_Integration_Runtime.md` §§6-7; `Plans/FinalGUISpec.md` F3-506 | future GUI offline/restart/reconnect race matrix | pending | `NOT_RUN` |
| `GUI-SRT-003` | Coalescing preserves order and immediately presents approval, tool transition, failure, cancellation, completion, security, and lease-loss changes while freshness remains visible. | `Plans/Shared_Integration_Runtime.md` §7.2; `Plans/FinalGUISpec.md` F3-506 | future GUI stream pressure and immediate-transition matrix | pending | `NOT_RUN` |
| `GUI-SRT-004` | `ObservableWork` phase, wait reason, reevaluation, cancellation, and outcome are distinct from spinner/dispatch state; exact Host/Environment/Source and requested/effective capacity remain visible. | `Plans/Shared_Integration_Runtime.md` §§3 and 8; `Plans/FinalGUISpec.md` F3-507 | future GUI work/resource/old-hardware matrix | pending | `NOT_RUN` |
| `GUI-SRT-005` | Discovery, installation, provider first-acquisition consent and official source, authentication, route/account readiness, and Usage are separate axes; unknown or partial proof never renders ready. | `Plans/Shared_Integration_Runtime.md` §4; provider owners; `Plans/FinalGUISpec.md` F3-507 | future GUI installation/auth/readiness/update/rollback matrix | pending | `NOT_RUN` |
| `GUI-SRT-006` | Lease collision, stale generation/holder, cleanup pending, resource pressure, and awareness `current`/`partial`/`stale`/`unavailable`/`conflicted` show owner reasons and canonical receipt/log/artifact routes without granting action authority. | `Plans/Shared_Integration_Runtime.md` §9; `Plans/FinalGUISpec.md` F3-507 | future GUI lease/awareness race and drill-through matrix | pending | `NOT_RUN` |
| `GUI-SRT-007` | BSD renders `Off`/`Auto`/`On` with effective default and recommended value `Auto`; explicit stored `Off` remains Off, silent/duplicate outcomes add no transcript note, material advice is attributable, and failures never block primary work or resemble mutation/safety authority. | `Plans/Run_Modes.md` RM-050; `Plans/assistant-chat-design.md` ACD-446; `Plans/FinalGUISpec.md` F3-508 | future GUI BSD mode/silence/failure/authority matrix | pending | `NOT_RUN` |
| `GUI-SRT-008` | DebugSession and EvalSession retain distinct target, lease, generation, wait, output, artifact, restart, and cleanup projections; persistent Eval never appears as DAP frame state or a hidden global kernel. | `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-139/140; `Plans/FinalGUISpec.md` F3-509 | future GUI DAP immediate-event and Eval persistence/cleanup matrix | pending | `NOT_RUN` |
| `GUI-SRT-009` | MCP exposes requested/effective availability and independent transport/init/capability/auth/epoch/retry/subscription/rollback state without fabricating readiness. | `Plans/MCP_Integration.md`; `Plans/FinalGUISpec.md` F3-509 | future GUI MCP reconnect/retry/subscription rollback matrix | pending | `NOT_RUN` |
| `GUI-SRT-010` | Ordinary browser views are PM-native and show controller lease, observer state, and `PageGeneration`; protected `AuthBrowserSession` content and controls exist only in the human-only foreground surface, with every agent/tool/BSD/awareness/capture consumer denied visibility. | `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-142 through SMPFS-145; `Plans/FinalGUISpec.md` F3-509 | future GUI Browser controller-race and protected-session negative matrix | pending | `NOT_RUN` |
| `GUI-SRT-011` | Every runtime mutation control has canonical Commands and production Wiring coverage or is disabled/omitted with owner reason; the GUI invents no look-alike command, event, receipt, or state. | `Plans/Commands_System.md`; `Plans/UI_Command_Catalog.md`; `Plans/UI_Wiring_Rules.md`; `Plans/Wiring_Matrix.production.json` | future GUI command/wiring fail-closure census | pending | `NOT_RUN` |
| `GUI-SRT-012` | Storage health shows, for each owner-named group, usage against disk budget, reclaimable bytes and the last compaction; the reclaim row dispatches only `cmd.storage.compaction.request`, shows the owner lifecycle, reports bytes returned only from the owner's before-and-after measurement, and is disabled with the Case L reason in viewer mode. | `Plans/storage-plan.md` SP-340, SP-344; `Plans/FinalGUISpec.md` F3-457 | future GUI storage-health and verified-reclaim matrix | pending | `NOT_RUN` |
| `GUI-SRT-013` | The last verified backup, with its time and last event, and what a restore from it would lose appear on Data Backup and Retention, the restore preview, the recovery shell and Storage & Retention from one Backup-owned projection, in the existing `data_loss_risk.class` words; derived families are stated as not backed up. | `Plans/Backup_Restore_System.md` BRS-031; `Plans/FinalGUISpec.md` F3-528, F3-457 | future GUI backup-status and restore-loss matrix | pending | `NOT_RUN` |
| `GUI-SRT-014` | A 100k-event chat opens on its first page within 150 ms at p95, warm or cold, reading at most 2 MiB and replaying no event; scrolling near the top loads the next older page by itself with the reading position held, and the Load 50 older row stays as the fallback; a jump to an unloaded message pages it in; the row is keyboard reachable. | `Plans/storage-plan.md` SP-338, SP-344; `Plans/assistant-chat-design.md` ACD-242; `Plans/FinalGUISpec.md` F3-667, F3-506 | future GUI 100k-event open, paging and jump matrix | pending | `NOT_RUN` |
| `GUI-SRT-015` | The record inspector opens a record from the Storage & Retention value row through `cmd.storage.open_value` (another entry passes only with its own production wiring row), shows decoded fields, resolves payload references on demand under redaction, reads the same record as `pm inspect`, opens in viewer mode, and reads no JSON or JSONL mirror file. | `Plans/storage-plan.md` SP-339, SP-337; `Plans/FinalGUISpec.md` F3-666 | future GUI record-inspector parity matrix | pending | `NOT_RUN` |
| `GUI-SRT-016` | The Usage page, its Ledger room and every Usage widget read redb rollups and scan no raw usage event; usage totals, windows and charts come from rollups while the Keep usage history for setting governs only detailed records; a per-event drill-through is a keyed lookup. | `Plans/usage-feature.md` UF-108; `Plans/storage-plan.md` SP-341; `Plans/FinalGUISpec.md` F3-418; `Plans/Widget_System.md` WS-015 | future GUI usage rollup-only read census | pending | `NOT_RUN` |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Backup_Restore_System.md, ContractName:Plans/usage-feature.md

### GRRC-032 - Shared Runtime GUI Projection Checklist Gate

```yaml
plan_unit_id: GRRC-032
unit_type: validation_criterion
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: >-
  The GUI rebuild is not shared-runtime complete until GUI-SRT-001 through GUI-SRT-016 prove bounded thread
  shell/detail projection, durable offline/reconnect/coalescing truth, ObservableWork, separate installation/auth/readiness,
  lease and awareness conflicts, evidence drill-through, BSD, typed Debug/Eval/MCP/Browser state, protected
  AuthBrowserSession isolation, command/wiring fail closure, storage health with verified reclaim, the last verified
  backup with restore loss, the chat first-page open with load-older paging, the record inspector, and rollup-only
  Usage reads (DL-270, amended 2026-10-31). The checklist consumes owner truth and does not
  create lifecycle, command, event, receipt, schema, or persistence authority.
gui_related: true
gui_classification_reason: This unit gates user-visible runtime projections, storage, backup and chat-open projections, and protected-session presentation in the rebuilt GUI.
depends_on: [F3-418, F3-457, F3-528, F3-666, F3-667, ACD-242, SP-338, SP-339, SP-340, BRS-031, UF-108, F3-506, F3-507, F3-508, F3-509, ACD-445, ACD-446, ATS-030, ATS-031, ATS-032, ATS-033, ATS-034, ATS-035]
unblocks: []
acceptance_criteria:
  - GUI-SRT-001 through GUI-SRT-016 each carry a harness, durable evidence ref, owner ref, and PASS before shared-runtime GUI completion is claimed.
  - Plan validation or screenshot-only evidence cannot satisfy functional, restart, race, poor-network, pressure, or protected-boundary rows.
  - No row treats stale projection, awareness, lease possession, authentication, process exit, or a dispatch receipt as mutation or success authority.
  - Protected AuthBrowserSession content and controls remain human-only and absent from every prohibited consumer.
  - Missing command or production-wiring closure leaves the related control disabled or omitted.
validation_surfaces: [python3 scripts/pm-plan-index.py validate, future GUI-SRT executable matrix]
risk_class: gui_shared_runtime_false_completion_or_authority_drift
reasoning_tier: high
context_scope: shared_runtime_gui_checklist_gate
implementation_surfaces: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: shared_runtime_gui_verification_gate, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/02_T3_DURABLE_THREADS_NETWORK_AND_OUTBOX.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/05_BSD_TIME_TRAVEL_GOAL_AND_OPERATIONAL_AWARENESS.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/09_TEST_MIGRATION_AND_ACCEPTANCE_MATRIX.md
  - Plans/Decision_Log.md#DL-270
preserved_exact_tokens: [ThreadShell, ThreadDetail, ObservableWork, Off, Auto, On, DebugSession, EvalSession, AuthBrowserSession, human-only]
negative_constraints: [Do not let the checklist become implementation authority., Do not claim PASS from plan or screenshot evidence., Do not expose protected authentication content., Do not invent commands, events, receipts, or state.]
owner_hints: [Plans/GUI_Rebuild_Requirements_Checklist.md, Plans/FinalGUISpec.md, Plans/Shared_Integration_Runtime.md, Plans/Automated_Testing_System.md]
```

## DL-180 to DL-185 — Universal Panels And Terminal Tab Checklist (2026-10-09)

Jared's home redesign (`Plans/Decision_Log.md#DL-180` to `#DL-184`) replaces the Home that the 2026-08-04 checklist
above was written for. These rows say what the rebuilt GUI must prove for the universal panels and the terminal tab;
GRRC-040 is their gate. They follow the 2026-07-08 repair: each row names its test, its harness, its owner and its
evidence, and a row is `NOT_RUN` until its harness passes; a plan validator, a screenshot or a concept check alone never
turns it into `PASS`. The checklist consumes owner truth and creates no command, event, receipt, schema or persistence
authority. It supersedes the 2026-08-04 Home checklist with the dated note at its head. It creates no WorkNodes,
NodeSeeds, executable queues, implementation files or production build tasks.

Amended 2026-10-10 (DL-186, DL-187, DL-188): Jared's answers of 2026-10-10 (dashboards on the Usage board engine and
custom dashboards, the chat after a restart and its rail entry, the Debug Console's sub-tabs, shells in "+", terminal
tab marks, notifications, secrets in saved scrollback and the total cap) and the admitted `workspace.layout_changed`
2.0.0 are added to the rows they touch as dated notes; no row is added.

| Test ID | Required GUI behavior | Canonical owners | Validator or harness | Evidence ref | Status |
|---|---|---|---|---|---|
| `GUI-PNL-001` | The centre is one split tree of panels: its invariants hold after every change, splits follow the fit rule and shares, dividers have their gaps, hit target and keys, a panel dragged below half its minimum collapses to its 35 px strip with its state kept, maximize is a flag that restores, locked panels stay, and closing the last tab follows the panel lifecycle. | `Plans/FinalGUISpec.md` F3-630; `Plans/storage-plan.md` SP-330 | future ATS-075 split-tree matrix | pending | `NOT_RUN` |
| `GUI-PNL-002` | Every panel, the dashboard's included, has one 35 px strip with 31 px tabs and 8 px gaps (2 px in Retro); the seated chip (DL-214) is the only active-tab marker in every look, Glass dark included (amended 2026-10-17, DL-228; it read: the fused silhouette, the active tab one surface with its panel); widths, shrink order, pinned tabs, close targets and every mark follow F3-631; drag reorder and Retro's three effects work. | `Plans/FinalGUISpec.md` F3-631, F3-647 | future ATS-075 strip matrix | pending | `NOT_RUN` |
| `GUI-PNL-003` | The "+" after the last tab opens its menu and never makes a tab by itself; rows in order, row body a new tab, trailing cell, Alt+click or Alt+Enter a new panel, Ctrl+T the panel's usual kind; an empty panel shows the same rows as a launcher with recent files. Amended 2026-10-10 (DL-187, D39): the Terminal row lists the installed shells inline and the SSH hosts in one "SSH hosts" submenu row, ungrouped sub-rows are not capped, and the launcher shows the same. | `Plans/FinalGUISpec.md` F3-632; `Plans/UI_Command_Catalog.md` UCC-200 | future ATS-075 "+" and launcher cases | pending | `NOT_RUN` |
| `GUI-PNL-004` | Tabs that do not fit are counted by a plain-text "+N" that opens a searchable list grouped by kind and accepts a dropped tab; the active tab never hides. | `Plans/FinalGUISpec.md` F3-633 | future ATS-075 overflow cases | pending | `NOT_RUN` |
| `GUI-PNL-005` | Every caller opens through the one opening module: one id one tab with reveal, preview and keep, placement of document, dedicated and tool kinds with the tools fallback, locked panels skipped, Alt+click a new panel, agent opens in the background without focus. | `Plans/FinalGUISpec.md` F3-634; `Plans/Contracts_V0.md` CV-360; `Plans/DRY_Rules.md` DR-071; `Plans/assistant-chat-design.md` ACD-500 | future ATS-075 opening-rules matrix | pending | `NOT_RUN` |
| `GUI-PNL-006` | In the file tree a single click opens the preview tab, a double click or Enter keeps it, Alt+click opens a new panel, Ctrl+click opens in the background, an open file is revealed where it is, the context menu starts with Open, Open in new panel and Open to the side, and no Open in Panel 1 to 4 submenu exists. | `Plans/FileManager.md` F-090 | future ATS-075 file-tree cases | pending | `NOT_RUN` |
| `GUI-PNL-007` | Each of the fifteen tab kinds registers once with its id prefixes and content minimum; tab bodies size by their own box; the shared header row follows its widths and heights; every menu opens in the one overlay root; no internal id appears as text. Amended 2026-10-10 (DL-187, D33): the Debug Console is one tab whose session sub-tabs switch the session shown as view state, and old per-session ids fold into it. | `Plans/FinalGUISpec.md` F3-635; `Plans/DRY_Rules.md` DR-065, DR-067 | future ATS-075 kind, header row, overlay and census cases | pending | `NOT_RUN` |
| `GUI-PNL-008` | The narrow ladder folds by centre width in its fixed order with 48 px hysteresis, matches the measured rail, chat and centre widths at 1920, 1680, 1470, 1440, 1280, 1024 and 900 px, and saves none of its states. | `Plans/FinalGUISpec.md` F3-636 | future ATS-075 width matrix | pending | `NOT_RUN` |
| `GUI-PNL-009` | The chat is a fixed column on the right from the title bar to the status bar, never a tab and never moved inside the window; its default width follows the window, its drag range runs to the active centre's or page's own floor, and Pop out is its only way to move, returning to its column. Amended 2026-10-10 (DL-187): the drag floor is the active centre's or page's own floor as F3-637 now says (superseded 2026-10-29, DL-254: 960 px was a measured example, not a width limit; this row's earlier 600 px was the panels contract's first figure), and neither the default width nor a drag ever leaves the Usage page's board under 400 px; a popped-out chat starts back in its column after a restart (D32); the left rail's Chat entry shows or hides the column on every page (D40); a stored Chat Layout value of Overlay or Detached is cleared on first read with no pop-out and no notice; Keep the chat open in narrow windows is on the chat's header menu. | `Plans/FinalGUISpec.md` F3-637; `Plans/assistant-chat-design.md` ACD-500 | future ATS-075 chat-column cases | pending | `NOT_RUN` |
| `GUI-PNL-010` | Several dashboard tabs can be open, each one board with its own widget layout, any Usage widget can be added, the Home board is pinned in the default layout, and widget gestures stay inside the tab. Amended 2026-10-10 (DL-186): the old Dashboard layout is converted into no board (this row's earlier "today's Dashboard layout becomes the Home board's without a reset" is retired), and the old Home widgets leave Home; every board but Agents runs on the Usage board engine with the Usage page's gravity, Tidy and previews; boards are kept per project; a person makes, renames and deletes custom dashboards while Home, Metrics, Monitoring and Agents only reset; Reset and Start from use `set_id`; presets are per person with no command; range and scope are per board; a closed custom dashboard that leaves the reopen list is forgotten; named layouts keep their boards within 64 KB (Amended 2026-10-31 (DL-270): SP-340 caps every redb value at 16 KiB, below this 64 KB allowance; board snapshots over the family's cap are held in the payload store (SP-337) and the named-layout record keeps their reference, and SP-330 restates the 64 KB figure and its storage home, which this row follows); boards sit on Home's tab surface in every look; Details opens the Usage inspector; the tour's widget step adds Upcoming resets. | `Plans/Widget_System.md` WS-030, WS-019; `Plans/FinalGUISpec.md` F3-638; `Plans/Planning_Wizard.md` PWIZ-035 | future ATS-075 dashboard cases | pending | `NOT_RUN` |
| `GUI-PNL-011` | Artifacts open in the artifact viewer tab through `cmd.nav.open_subject`, with a subtype per type, versioned tabs, honest loading, stale, error and tombstone states, and no other viewer. | `Plans/Runtime_Artifacts_Panel.md` RAP-065 | future ATS-075 artifact viewer cases | pending | `NOT_RUN` |
| `GUI-PNL-012` | The named layouts Home, Build, Terminals 2x2 and Focus apply with their exact trees and proportions and keep every tab, terminal session and unsaved buffer; Restore home layout applies Home the same way; saved layouts keep shape, sizes and slot kinds. | `Plans/FinalGUISpec.md` F3-630; `Plans/Settings_System.md` SSYS-050 | future ATS-075 layout cases | pending | `NOT_RUN` |
| `GUI-PNL-013` | The desktop keyboard map works without Ctrl+1..9 or Ctrl+K, and the web client answers the browser's four chords as Alt+T, Alt+W, Alt+Shift+T and Alt+backtick with every label showing the key that works there. | `Plans/FinalGUISpec.md` F3-635 | future ATS-075 keyboard cases | pending | `NOT_RUN` |
| `GUI-PNL-014` | A v1 Home layout and the Home part of `layout:v1` become the v2 record on first read with nothing reset and nothing lost; corrupt and unknown inputs follow the record's owner. | `Plans/storage-plan.md` SP-330 | future ATS-075 migration cases | pending | `NOT_RUN` |
| `GUI-PNL-015` | Every panel surface is drawn in Friendly, Glass, Retro and Basic, light and dark, in NieR Mode with each touch gated by its installed part, and under Reduced Motion with every motion instant. | `Plans/FinalGUISpec.md` F3-647 | future ATS-075 visual matrix | pending | `NOT_RUN` |
| `GUI-PNL-016` | A lint fails the build on a forbidden pill label under F3-648 (action buttons and non-label marks exempt), a coloured side border or inset side shadow of 2 px or wider, or an emoji in Puppet Master's chrome. | `Plans/DRY_Rules.md` DR-069; `Plans/FinalGUISpec.md` F3-648 | future bans lint | pending | `NOT_RUN` |
| `GUI-PNL-017` | Each structural commit dispatches one command and appends one `workspace.layout_changed`; reveals, `ui.*` actions, menus, hover and drags append nothing; a cancelled or rejected gesture restores the model exactly; every control is in the census with its wiring row. Amended 2026-10-10 (DL-188): each appended `workspace.layout_changed` is at family revision 2.0.0 and validates against its payload. | `Plans/UI_Command_Catalog.md` UCC-200; `Plans/Commands_System.md` CS-100; `Plans/Contracts_V0.md` CV-361; `Plans/UI_Wiring_Rules.md` UIW-040, UIW-041; `Plans/Wiring_Matrix.md` WM-090 | future ATS-075 command and census matrix | pending | `NOT_RUN` |
| `GUI-PNL-018` | The editor tab keeps the contact-aware strip and the minimap as the only code-pane scrollbar, and adds sticky scroll, find and replace, go to line, preview tabs and the side-by-side or inline diff. | `Plans/FinalGUISpec.md` F3-639; `Plans/FileManager.md` F-073 | future ATS-075 editor tab cases | pending | `NOT_RUN` |
| `GUI-TRM-001` | Each terminal tab holds one session that survives moving, collapsing, maximizing, hiding and layout changes; Split makes a new panel; closing asks first; Reopen closed tab and restore start a new session in the same folder and profile and say so. | `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-180; `Plans/FinalGUISpec.md` F3-640 | future ATS-076 session matrix | pending | `NOT_RUN` |
| `GUI-TRM-002` | The tab label, header row, gutter, scrollbar, the More, context and command-mark menus and the inline notices match their owner; there is no bottom bar, no modal notice, no side stripe and no internal id as text. Amended 2026-10-10 (DL-187): no terminal tab shows a colour or icon of the person's choosing on the strip (D34), and Mute notifications sits in the More menu and the tab's menu, absent where the platform has no system notifications (D38). | `Plans/FinalGUISpec.md` F3-640; `Plans/UI_Command_Catalog.md` UCC-201 | future ATS-076 chrome cases | pending | `NOT_RUN` |
| `GUI-TRM-003` | Command marks need the terminal's secret, every command a trusted shell-integration record attributes records who typed it (`Plans/Contracts_V0.md#CV-362`), links open by the opening rules, and find, copy mode, quick select, the plain-text buffer and the keys work; no AI action exists in the terminal. Amended 2026-10-10 (DL-187, D38): a program's notification raises a system notification only while Puppet Master is in the background, at most one every 3 s per terminal, and a muted terminal raises none. | `Plans/FinalGUISpec.md` F3-641; `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-183 | future ATS-076 feature cases | pending | `NOT_RUN` |
| `GUI-TRM-004` | The appearance model resolves its four layers field by field, applies every field live with no restart badge, keeps the contrast floor, and imports themes within its limits. | `Plans/FinalGUISpec.md` F3-642; `Plans/storage-plan.md` SP-331; `Plans/Settings_System.md` SSYS-051; `Plans/DRY_Rules.md` DR-068 | future ATS-076 appearance cases | pending | `NOT_RUN` |
| `GUI-TRM-005` | Effects run only in the focused, visible terminal, stop when idle, turn off on battery saver, draw only static looks without a GPU, and stop every motion under Reduced Motion. | `Plans/FinalGUISpec.md` F3-643 | future ATS-076 effects cases | pending | `NOT_RUN` |
| `GUI-TRM-006` | The six terminal faces load at their default sizes and line heights, JetBrains Mono comes from the page's code face, and every face has a permissive licence. | `Plans/FinalGUISpec.md` F3-644 | future ATS-076 faces cases | pending | `NOT_RUN` |
| `GUI-TRM-007` | Kitty graphics, sixel and iTerm2 images render in their tiers and stay anchored; every hardening case returns its exact fixed reply; quotas, eviction and limits hold; animation pauses when hidden and under Reduced Motion; screen readers and agents get text descriptions. | `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-181; `Plans/FinalGUISpec.md` F3-645 | future ATS-076 image and hardening matrix | pending | `NOT_RUN` |
| `GUI-TRM-008` | Saved scrollback restores with its images, shows the placeholder for an image the quota dropped, brings back a running command as ended, honours its cadence, Clear scrollback, retention and load budget, and stays on this machine. Amended 2026-10-10 (DL-187): well-known secret formats are replaced in the saved copy before it is written while the live screen keeps the original (D36), and all saved copies together stay within a fixed 512 MiB, the oldest giving way first, with 64 MiB per terminal kept (D37). | `Plans/storage-plan.md` SP-332; `Plans/FinalGUISpec.md` F3-640, F3-645 | future ATS-076 saved-scrollback cases | pending | `NOT_RUN` |
| `GUI-TRM-009` | People and agents share a terminal safely: take-over and `preempted`, Allow once, Allow in this terminal (never stored, ended on close, take-over or run end, never replacing command approval), Deny, `secret_input` with the padlock, attribution, and input protection over every grant. | `Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-182; `Plans/FinalGUISpec.md` F3-646; `Plans/Contracts_V0.md` CV-362 | future ATS-076 agent matrix | pending | `NOT_RUN` |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Automated_Testing_System.md#ATS-075, ContractName:Plans/Automated_Testing_System.md#ATS-076

### GRRC-040 - Universal Panels And Terminal Tab Checklist Gate

```yaml
plan_unit_id: GRRC-040
unit_type: validation_criterion
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: >-
  The GUI rebuild is not Home-complete until GUI-PNL-001 to GUI-PNL-018 prove the universal panels (the split tree,
  the tab strip, "+", "+N", the opening rules, the file tree's opens, the tab kinds, the narrow ladder, the chat column,
  dashboard tabs, the artifact viewer, named layouts, the keys, the v1-to-v2 migration, every look, the bans, command
  and event truth, and the editor tab) and GUI-TRM-001 to GUI-TRM-009 prove the terminal tab (one session per tab, its
  chrome, its features, its appearance, effects and faces, images and their hardening, saved scrollback, and agents),
  each with its harness, a durable evidence reference, its owner reference and a status of PASS (DL-180 to DL-184).
  ATS-075 and ATS-076 are the certification these rows read. This supersedes the 2026-08-04 PMConcept7 Home Workspace
  checklist, its four editor panels, its terminal sections and the terminal rows the terminal audit listed; the
  checklist consumes owner truth and creates no command, event, receipt, schema or persistence authority.
  Amended 2026-10-10 (DL-186, DL-187, DL-188): the same rows also prove Jared's answers of 2026-10-10, each in the
  row named in its dated note: dashboards on the Usage board engine (GUI-PNL-010), the chat after a restart, its rail
  entry, the retired Chat Layout setting and the 400 px Usage board floor (GUI-PNL-009), the Debug Console's session
  sub-tabs (GUI-PNL-007), installed shells and SSH hosts in "+" (GUI-PNL-003), `workspace.layout_changed` at 2.0.0
  (GUI-PNL-017), terminal tabs without chosen colours or icons and the notification mute (GUI-TRM-002), terminal
  notifications (GUI-TRM-003), and secrets scrubbed from saved scrollback within the 512 MiB total cap (GUI-TRM-008).
  No row is added, so the gate still reads GUI-PNL-001 to GUI-PNL-018 and GUI-TRM-001 to GUI-TRM-009.
gui_related: true
gui_classification_reason: The gate decides whether the rebuilt GUI's universal panels and terminal tab are proven.
split_recommended: false
depends_on: [DL-180, DL-181, DL-182, DL-183, DL-184, DL-186, DL-187, DL-188, ATS-075, ATS-076, WS-030, F-090, RAP-065]
unblocks: []
acceptance_criteria:
  - "GUI-PNL-001 to GUI-PNL-018 and GUI-TRM-001 to GUI-TRM-009 each carry a harness, a durable evidence reference, an owner reference and PASS before Home is claimed complete."
  - "A plan validator, a screenshot, a dispatch count or a concept check alone cannot move a row to PASS."
  - "No row of the 2026-08-04 Home checklist counts toward Home completion."
  - "No WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, or production build tasks are created by this unit."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
  - "future ATS-075 and ATS-076 executable matrices"
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/GUI_Rebuild_Requirements_Checklist.md
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: shared_runtime_gui_verification_gate
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-180"
  - "Plans/Decision_Log.md#DL-181"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md, SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8 (section 3.7; audit lineage only)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-terminal-audit.md, SHA-256 12f95fa6f79b1c0a1f9f34b1eee004cac9edacfd8e0a7f4e6495fe1af23aabe3 (the GUI_Rebuild_Requirements_Checklist rows; audit lineage only)"
preserved_exact_tokens:
  - "GUI-PNL-001"
  - "GUI-PNL-018"
  - "GUI-TRM-001"
  - "GUI-TRM-009"
  - "NOT_RUN"
  - "PASS"
negative_constraints:
  - "Do not let the checklist become implementation authority."
  - "Do not claim PASS from plan, screenshot, dispatch-count or concept evidence."
  - "Do not count a row of the 2026-08-04 Home checklist toward Home completion."
compatibility_only_notes: []
stale_retired_dispositions:
  - "Superseded 2026-10-09 (DL-180, DL-181): the 2026-08-04 PMConcept7 Home Workspace checklist, including its more-options popup, surface movement, terminal caps, collapse chevron, Move Workgroup and kebab rows."
  - "Amended 2026-10-10 (DL-186, DL-187, DL-188): rows GUI-PNL-003, 007, 009, 010 and 017 and GUI-TRM-002, 003 and 008 carry the 2026-10-10 answers; DL-254 superseded GUI-PNL-009's former 960 px floor wording on 2026-10-29. F3-637 follows the active centre or page floor."
owner_hints:
  - Plans/GUI_Rebuild_Requirements_Checklist.md
  - Plans/Automated_Testing_System.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/Automated_Testing_System.md#ATS-075, ContractName:Plans/Automated_Testing_System.md#ATS-076

### GRRC-041 - Appearance And Shell Owner Closure

```yaml
plan_unit_id: GRRC-041
unit_type: requirement
status: accepted
owner_doc: Plans/GUI_Rebuild_Requirements_Checklist.md
canonical_text: >-
  Appearance and shell requirements are covered through FinalGUISpec F3-650 through F3-658 and the
  amended notification, hover and panel owners; Settings_System SSYS-052 through SSYS-054;
  storage-plan SP-333; UI_Command_Catalog UCC-204; Commands_System CS-102; Wiring_Matrix WM-093;
  UI_Wiring_Rules UIW-043; and Automated_Testing_System ATS-077. The linked registry/census/schema
  companions must agree before implementation certification. Decision_Log DL-189 through DL-229
  records the decisions and supersessions. DL-218 is recorded separately. The Glass/wallpaper concept publication is complete;
  F3-652, F3-644 and F3-656 own the settled hover-light, delivered font range and GLY-4 boundaries.
  F3-642/F3-643/F3-650 and SP-331 own round-3 terminal controls/presets, F3-632 owns picker levels,
  and SSYS-044 consumes MA-073. Terminal round 5 (DL-213), the consistency pass and Friendly
  lavender (DL-214), the motion bar and calls (DL-215) and the P1000 reading and covers (DL-216) and the landed lanes' contracts (DL-217) are recorded, with Q13 and every motion fix lane recorded as landed in DL-217. F6 is recorded by DL-219 through DL-223 (no platform-specific tier, concept performance work stops at not horribly slow, Q22 closed as best effort, the landed behaviours, and wallpaper fade-first). The week sweep adds DL-224 through DL-227 (the quality bar, Friendly's design cues, Glass carry frost, and Ctrl+Shift+D reserved for Readiness and Doctor), DL-228 (the behaviour the four week sweeps found, recorded in its owners, with cmd.workspace_layout.restore registered) and DL-229 (Jared's 2026-10-11 calm Usage under Glass). Home/Settings content glyph adoption is not falsely marked complete. No
  concept-only demo or harness becomes a product surface. An approved packet is specification
  evidence, never native implementation proof.
gui_related: true
gui_classification_reason: Appearance And Shell Owner Closure.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- All owner references and companion validation resolve; holds and native evidence gaps remain explicit.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: high
context_scope: appearance_and_shell_owner_closure
implementation_surfaces:
- Plans/GUI_Rebuild_Requirements_Checklist.md
node_compile_hint:
  mode: doc_standardized_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-10-14-plans-canon/sources/COORDINATOR-LOG-20261014-LATE-DECISIONS.md,
  SHA-256 126ae52840c8e5a30d2c1788b5427e6dc219cd2804d7cbd43f94d25aa0de2d07 (Jared decisions at lines 296
  and 306; not implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-14-plans-canon/sources/COORDINATOR-LOG.md, SHA-256 82267ce22bcc9c7d17d9f19ad806902718e1978555ada3559d24558baabbdd4f
  (approved campaign source lineage; not native implementation evidence)
- Plans/Automated_Testing_System.md#ATS-077
- Plans/UI_Wiring_Rules.md#UIW-043
- Plans/Decision_Log.md#DL-201
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-terminal-round3--LANDING.md,
  SHA-256 4d6556ff98168f22719c5d401c4e677d5d380d2ef370b67a838cb3aa45301c2d (source lineage; not native
  certification)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-15-panels-picker-back--NOTES.md,
  SHA-256 29bac44f166cb8e0e67f4f00634cb15d0a3be576eb2f68e7e19606f3a4a1a71c (source lineage; not native
  certification)
preserved_exact_tokens: []
negative_constraints: []
owner_hints:
- Plans/GUI_Rebuild_Requirements_Checklist.md
```

ContractRef: ContractName:Plans/Automated_Testing_System.md#ATS-077, ContractName:Plans/UI_Wiring_Rules.md#UIW-043, ContractName:Plans/Decision_Log.md#DL-201


Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.
