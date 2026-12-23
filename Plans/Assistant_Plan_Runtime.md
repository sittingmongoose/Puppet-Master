# Assistant Plan Runtime

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document owns the thread-scoped Assistant Plan runtime; it does not make an Assistant Plan a canonical repository Plan, a NamedPlan, or an Orchestrator work source.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Canonical owner for the thread-scoped `AssistantPlan` identity, the six Plan and Deep Plan strategy choices, the direct and ledger-bound backends, structured Plan document revisions with version/hash lineage, Rich Text/Markdown/PDF projection semantics, Revise-only mutation, the one-current-Plan-per-thread invariant, the single Build control state machine, Build admission, `PlanRun` lifecycle, Plan adherence classification, Build With Crew and Build At binding rules, the run-scoped Deep Plan ledger and Plan-scoped PlanUnit bundle boundary, and the direct Planning Wizard handoff boundary. It is not the owner of the global Plan Document/PlanUnit standard, the canonical PlanUnit index, Plan Compile, NodeSeeds, WorkNodes, Orchestrator, the `NamedPlan` aggregate, artifact rendering/retention, or physical storage.

## 0. Scope

### Scope and product boundary

An Assistant Plan is the human-readable deliverable a Puppet Master chat thread produces when the user selects the `Plan` or `Deep Plan` primary mode. It is a thread task Plan. It is not a product specification in `Plans/**`, it is not automatically a `NamedPlan`, and it never becomes an Orchestrator work source by itself. `Plans/07_DRY_OWNERSHIP_MAP.md`-style separation applies literally: `AssistantPlan`, `NamedPlan`, and canonical `Plans/**` are three distinct meanings and the word `Plan` is never used in a writer, record, command, or schema without a disambiguating type and owner.

All six strategy choices produce the same user-facing artifact family. The difference between choices is depth of inspection, research, and multi-agent protocol, plus which backend materializes the Plan. The difference is never a second document model, a second card, a second Build control, or a second status vocabulary.

Every Assistant Plan belongs to one real thread and an explicit immutable creation scope: actual Project, or application with `project_id=null` and the owning Server/Computer. APR-073 selects separate app editions while exact Project v1 records remain readable. Focus/tab/card never supplies identity; mutations carry explicit scope/thread/Plan and expected version/currentness. One current unfinished Plan is enforced for the retained thread across scopes, not once per partition.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Named_Plan_System.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/storage-plan.md

## 1. Ownership And Consumers

### Ownership and consumers

Assistant Plan Runtime owns:

- the `AssistantPlan` aggregate, its immutable `assistant_plan_id`, its thread scope, and its lifecycle;
- the exact strategy enumeration and the mapping from strategy to backend;
- `PlanDocumentRevision` semantics, version increment, `content_hash`, immutability of approved revisions, and stable block/step identity requirements;
- the rule that Rich Text and Markdown are projections of one structured revision and that neither is user-editable;
- the one-current-unfinished-Plan-per-thread invariant and the linear-history rule;
- the single Build control state machine and its exactly four labels;
- Build admission, the frozen build binding, `PlanRun` state, and run-to-control-state projection;
- `PlanAdherenceRecord` classification and the resulting admission decision;
- the requirement that Build With Crew and Build At bind an exact Plan version and hash;
- the scoping rules for the Deep Plan run-scoped ledger session and the Plan-scoped PlanUnit bundle, including their negative effects;
- the Planning Wizard handoff payload boundary and the PRD Builder bypass;
- the Plan-side half of Plan-to-To-Do materialization, expressed as typed requests to the To-Do owner.

It does not own:

- the Plan document layout standard, PlanUnit field standard, `gui_related` classification rule, or generated PlanUnit indexes (`Plans/Plan_Document_System.md`);
- ledger record shapes, ledger persistence, or the bootstrap ledger transfer pipeline (`Plans/Planning_Ledger_System.md`);
- NodeSeed, WorkGraph, WorkNode, PlanCompile, Executor intake, or activation (`Plans/Plan_To_Node_Compilation.md`, `Plans/Executor_Protocol.md`);
- `PlanningRun`, topic graphs, topic audits, Final Plan Pack, `ApprovedPlanPack`, or `Approve And Build` (`Plans/Planning_Wizard.md`);
- the `NamedPlan` aggregate, its name, priority, lifecycle, or child-ref summary (`Plans/Named_Plan_System.md`);
- To-Do item records, statuses, transitions, rollups, or projection (`Plans/ToDo_Runtime.md`);
- Goal objective, revision, or continuation semantics (`Plans/Goal_Runtime_System.md`);
- Crew, BrainStorm, Review, and Chat Room participant/run/transcript infrastructure (`Plans/Collaborative_Workflows.md`);
- schedule timers, execution windows, DST behavior, or quota-resume consent (`Plans/Scheduling_and_Quota_Resume.md`);
- artifact rendering, versioning, retention, download, or export engines (`Plans/Runtime_Artifacts_Panel.md`, `Plans/Project_Output_Artifacts.md`, `Plans/FileManager.md`);
- physical key encoding, seglog/redb/index behavior, encryption, or transaction implementation (`Plans/storage-plan.md`);
- command catalog registration, event registration, or production wiring rows (`Plans/Commands_System.md`, `Plans/UI_Command_Catalog.md`, `Plans/Wiring_Matrix.production.json`);
- Settings persistence for default strategy, default export format, or Grill Me default (`Plans/Settings_System.md`).

Consumers project Plan state without re-owning it. Assistant Chat renders the Plan transcript card, the Rich/Markdown toggle, the Build control, and the revision target chrome. `Plans/FinalGUISpec.md` owns placement. `Plans/ToDo_Runtime.md` consumes Plan step identity as internal lineage and must not render Plan-derived source headers. `Plans/usage-feature.md` consumes run attribution. None of these may invent a Plan status, a fifth Build label, or a local Plan store.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Settings_System.md, ContractName:Plans/Commands_System.md

### Explicit exclusions and negative ownership

This document explicitly excludes, and no reader may infer, the following:

- **Global Plan Document and PlanUnit ownership.** The Plan doc layout standard, PlanUnit field standard, `gui_related` rule, lossless conversion, and generated PlanUnit indexes belong to `Plans/Plan_Document_System.md`. Assistant Deep Plan units are a scoped profile of that standard, never a second standard.
- **Plan Compile.** No Assistant Plan of any strategy enters Plan Compile. The only route to Plan Compile is Planning Wizard approval after an explicit handoff.
- **NodeSeeds and WorkNodes.** No Assistant Plan creates NodeSeed candidates, WorkGraph drafts, WorkNodeRequest records, or WorkNodeRecord objects. Deep Plan scoped PlanUnits map directly to To-Dos and stop there. There is no hidden Assistant shortcut into WorkNode generation.
- **Orchestrator.** No Assistant Plan, no Build, no Build With Crew, and no Build At admits work to Orchestrator. Orchestrator is reachable only downstream of Planning Wizard approval.
- **NamedPlan aggregate ownership.** Name, priority, aggregate lifecycle, derived phase, attention summary, and child-ref reduction belong to `Plans/Named_Plan_System.md`.
- **Artifact rendering, versioning, retention, and export engines.** This owner supplies exact version, hash, and refs; the artifact and file owners render, store, retain, and deliver.
- **Physical storage.** Key encoding, storage engines, encryption, retention windows, and transactions belong to `Plans/storage-plan.md`.
- **To-Do item semantics.** Statuses, transitions, rollups, dependency admission, and projection belong to `Plans/ToDo_Runtime.md`. This owner requests materialization and consumes item identity.
- **Goal semantics.** Objective text, revision, approval dialog, pause/resume, and continuation belong to `Plans/Goal_Runtime_System.md`.
- **Collaborative infrastructure.** Participant specs, transcripts, votes, proposals, and panels belong to `Plans/Collaborative_Workflows.md`.
- **Scheduling machinery.** Timers, windows, wind-down, DST, and quota-resume consent belong to `Plans/Scheduling_and_Quota_Resume.md`.
- **A user-facing Plan editor.** There is no Plan editor, no inline block mutation command, and no draft Plan surface.
- **A `superseded` status.** Retired from the thread-card model entirely.
- **A fourth regular depth or `Light|Balanced|Comprehensive` labels.** Retired; migration aliases only.

### Stage boundary

These PlanUnits close static canonical ownership and typed command-shape declarations. Plans/event_family_registry.json registers eight 1.0.0 families, each with a separate Application and Project payload edition, under Plans/Decision_Log.md#DL-555 through DL-562 in this order: `assistant_plan.build_started`, `assistant_plan.cancelled`, `assistant_plan.completed`, `assistant_plan.created`, `assistant_plan.exported`, `assistant_plan.schedule_invalidated`, `assistant_plan.version_created`, and `assistant_plan.wizard_handoff_created`. Emission still requires adoption by the exact producer and an enabled native writer. Central catalog and native sole-handler admission, production wiring and reverse coverage, GUI implementation, migration execution, and runtime proof remain outstanding. They create no WorkNodes, NodeSeeds, executable queues, Assistant Plan records, emitted commands or events, storage keys, generated indexes, or certification evidence.

## 2. Canonical PlanUnits

### APR-001 - Assistant Plan Runtime Owner Boundary And Negative Ownership

```yaml
plan_unit_id: APR-001
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Assistant Plan Runtime is the sole owner of the thread-scoped AssistantPlan identity, the six strategy
  choices, the direct and ledger_bound backends, structured document revisions with version and hash
  lineage, Rich Text and Markdown projection semantics, Revise-only mutation, the
  one-current-Plan-per-thread invariant, the single Build control state machine, Build admission, PlanRun
  lifecycle, Plan adherence classification, Build With Crew and Build At exact-version binding, the
  run-scoped Deep Plan ledger and Plan-scoped PlanUnit bundle boundary, and the direct Planning Wizard
  handoff boundary. It explicitly does not own the global Plan Document or PlanUnit standard, the
  canonical PlanUnit index, Plan Compile, NodeSeeds, WorkNodes, Orchestrator, the NamedPlan aggregate,
  artifact rendering or retention, or physical storage. APR-073/074 extend this same owner to application
  threads without a Project. Only a later explicit real-Project Wizard handoff may enter product
  planning/compile/Orchestrator; no scope extension changes the excluded owners.
gui_related: true
gui_classification_reason: The Plan card, mode submenu, view toggle, Build control, and revision composer chrome are user-visible surfaces this owner defines.
depends_on: []
unblocks:
  - APR-002
  - APR-008
  - APR-009
acceptance_criteria:
  - AssistantPlan, NamedPlan, and canonical Plans/** remain three distinct meanings with no shared writer type.
  - Every excluded domain in section 16 resolves to its named owner document and not to this runtime.
  - No consumer surface stores Plan status, version, or hash as local authority.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: assistant_plan_owner_collapse
reasoning_tier: high
context_scope: assistant_plan_runtime
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: owner_boundary_declaration
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-008"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-006"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-007"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "AssistantPlan"
  - "NamedPlan"
  - "assistant_plan_id"
negative_constraints:
  - Do not treat an Assistant Plan as a canonical repository Plan or PlanUnit source.
  - Do not create a parallel Plan document, PlanUnit, or artifact standard inside this runtime.
  - Do not let a GUI surface become a second Plan state owner.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-002 - Exactly Six Plan Strategy Choices

```yaml
plan_unit_id: APR-002
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  The complete closed set of Plan strategies is Plan Quick, Plan Standard, Plan Thorough, Deep Plan Thorough, Deep Plan Exhaustive, and Deep Plan BrainStorm. There is no fourth regular depth and no Light, Balanced, or Comprehensive label outside migration read aliases. The canonical strategy values are quick, standard, thorough, deep_thorough, deep_exhaustive, and deep_brainstorm; cmd.chat.plan.strategy.set transports workflow and strategy separately and the owner schema rejects illegal combinations with invalid_strategy_combination rather than coercing to the nearest legal value. Strategy determines backend: quick, standard, and thorough use backend direct; the three deep strategies use backend ledger_bound.
  AssistantPlanDocumentRevisionApplicationV1 persists the same six canonical strategy values as AssistantPlanRecordApplicationV1. Stored immutable revisions never use the UI transport spellings plan_quick or deep_plan_thorough; backend selection uses the exact three canonical deep strategies and rejects a mismatched backend.
  The selected PlanStrategySetV3Request accepts cmd.chat.plan.strategy.set with workflow plan|deep_plan and a legal separate depth, then returns the canonical stored strategy/backend. PlanRequestRevisionV3Request queues exact-version feedback through the captured composer and never edits Plan content. PlanWizardHandoffV3Request requires the exact source revision/hash, real destination Project, revision map and fresh person/destination permission evidence, returning intake readiness without starting Orchestrator. Historical V2 references remain compatibility resources.
gui_related: true
gui_classification_reason: The Plan and Deep Plan submenus render exactly these six choices to the user.
depends_on:
  - APR-001
unblocks:
  - APR-008
  - APR-009
acceptance_criteria:
  - The Plan submenu renders exactly Quick, Standard, Thorough and no other option.
  - The Deep Plan submenu renders exactly Thorough, Exhaustive, BrainStorm plus the additive Grill Me check option.
  - A quick, standard, or thorough selection under deep_plan and an exhaustive or brainstorm selection under plan are rejected as typed errors.
  - Legacy Light, Balanced, and Comprehensive labels appear nowhere in a live selector.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - strategy enumeration and rejected-combination fixtures
risk_class: plan_depth_enumeration_drift
reasoning_tier: high
context_scope: assistant_plan_strategy
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: closed_enumeration
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:PLAN-001
  - pm-assistant-implementation-2026-09-02-recovered:DPLAN-001
preserved_exact_tokens:
  - "Plan: Quick | Standard | Thorough"
  - "Deep Plan: Thorough | Exhaustive | BrainStorm"
  - "invalid_strategy_combination"
negative_constraints:
  - Do not add a fourth regular Plan depth.
  - Do not reintroduce Light, Balanced, or Comprehensive as live labels.
  - Do not silently coerce a rejected workflow and strategy combination.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Settings_System.md
```

### APR-003 - One Plan Document Family With Rich, Markdown, And PDF Projections

```yaml
plan_unit_id: APR-003
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: 'Every one of the six strategy choices produces the same user-facing Plan document family. The durable
  canonical content is a structured document tree with stable block identifiers and plan_step_id-bearing plan-step blocks.
  Rich Text is the default view, Markdown is a toggle over the same revision without losing block identity, and PDF export
  is a third projection of the same exact version. Embedded artifacts open in the ordinary artifact viewer through refs
  this runtime supplies. Progress display is a separate projection keyed by plan_step_id and approved Markdown is never
  mutated to show status. DL-259 FX-1 final, 2026-10-31: an export/print attempt that fails before producing a PDF closes
  any unusable temporary print window and says plainly in its result/receipt and visible failure notice that no PDF was
  made. Opening the print flow alone is not proof that a file was created. A receipt records only the artifact owner’s
  actual result and never claims a successful PDF that was not made; failure or cancellation leaves the exact Plan revision
  unchanged. This is an outcome/feedback rule, not a new export command, receipt family or platform-detection mechanism.'
gui_related: true
gui_classification_reason: Rich Text default, the Markdown toggle, embedded artifact rendering, and export are user-visible Plan card behavior.
depends_on:
  - APR-001
unblocks:
  - APR-004
acceptance_criteria:
- The Plan card opens in Rich Text by default and the Markdown toggle renders the same revision.
- Block and plan step identifiers remain stable across both projections and across export.
- Markdown and PDF export deliver the exact bound version and hash with an export receipt.
- No projection mutates the structured revision or its content hash.
- 'DL-259 FX-1 final, 2026-10-31: an export/print attempt that fails before producing a PDF closes any unusable temporary
  print window and says plainly in its result/receipt and visible failure notice that no PDF was made. Opening the print
  flow alone is not proof that a file was created. A receipt records only the artifact owner’s actual result and never
  claims a successful PDF that was not made; failure or cancellation leaves the exact Plan revision unchanged. This is
  an outcome/feedback rule, not a new export command, receipt family or platform-detection mechanism.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - document revision projection and export fixtures
risk_class: plan_projection_divergence
reasoning_tier: high
context_scope: assistant_plan_document
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: document_projection_contract
  create_worknodes: false
source_lineage:
- pm-assistant-implementation-2026-09-02-recovered:PLAN-002
- 'PM7 foundations FX-1 final d8df03ac1820a7cb68d0d1b4897eeb03fa228a6b: plans.js PDF export outcome/error cleanup; lead
  1031173939-a128. Source implementation/preview mechanics do not become product requirements.'
preserved_exact_tokens:
  - "Rich Text"
  - "Markdown"
  - "plan_step_id"
negative_constraints:
  - Do not make Markdown a second canonical content store.
  - Do not mutate an approved revision to display progress.
  - Do not lose block identity in any projection or export.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Runtime_Artifacts_Panel.md
```

### APR-004 - Read-Only Plan Content And Revise-Only Mutation

```yaml
plan_unit_id: APR-004
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Plan content is read-only to the user. The user can select, copy, scroll, and ask about Plan content but has no editable caret, no inline block replace or remove command, and no separate Plan editor. The only content mutation route is Revise, labeled exactly Revise and never Edit. Revise targets the ordinary composer at the current Plan and version, visibly changes composer chrome and placeholder to a form such as Revising Plan V5 with a dismiss control, accepts prose feedback, and causes the agent to produce a complete new structured revision. This applies identically to regular Plan and Deep Plan; Deep Plan gains no editing privilege before Build.
gui_related: true
gui_classification_reason: The absence of an editable caret and the Revise composer targeting chrome are directly user-visible.
depends_on:
  - APR-003
unblocks:
  - APR-006
acceptance_criteria:
  - No GUI surface exposes an editable caret or a direct block mutation command against Plan content.
  - Pressing Revise visibly retargets the ordinary composer and does not open a document editor.
  - Submitting revision feedback produces a new agent-authored structured revision rather than a user edit.
  - A Deep Plan awaiting Build offers the same agent-mediated revision route and no direct editing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - direct-edit attempt negative fixtures
risk_class: plan_direct_edit_reintroduction
reasoning_tier: high
context_scope: assistant_plan_revision
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: mutation_route_restriction
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:PLAN-003
  - pm-assistant-implementation-2026-09-02-recovered:DPLAN-004
preserved_exact_tokens:
  - "Revise"
  - "Revising Plan · V5"
negative_constraints:
  - Do not provide direct Rich Text or Markdown editing of Plan content.
  - Do not add an inline replace or remove command that bypasses the agent.
  - Do not label the revision action Edit.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/assistant-chat-design.md
```

### APR-005 - One Current Plan Per Thread And Linear History

```yaml
plan_unit_id: APR-005
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  At most one Assistant Plan per thread holds control_state build or building. Completed and canceled
  Plans are historical and immutable except retention metadata, and their cards remain in chronological
  transcript order with a compact default presentation. An explicit new-Plan request while an unfinished
  Plan exists cancels the old Plan and creates the new one; when the old Plan is building, cancellation is
  requested immediately and creation waits for a safe stop boundary reported as waiting_for_safe_stop.
  Simultaneous Plan execution in one thread is never admissible. The status superseded is retired from the
  thread-card model and is not a control_state, relationship, badge, or user-visible word. The one-current
  slot is global for the retained thread across app and Project scope. N25 conversion releases/cancels the
  source slot after safe stop before admitting a linked destination Plan; no per-partition duplicate
  current Plan is allowed.
gui_related: true
gui_classification_reason: Card ordering, compact history presentation, and the absence of a Superseded label are user-visible.
depends_on:
  - APR-001
unblocks:
  - APR-007
acceptance_criteria:
  - A second unfinished Plan request cancels the first and never yields two current Plans.
  - Historical Completed and Canceled cards stay at their original transcript position and default compact.
  - No Plan picker, no re-anchoring of history, and no Superseded label exists anywhere.
  - A new-Plan request against a building Plan reports waiting_for_safe_stop rather than failing or forking.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - one-current invariant and concurrent-create fixtures
risk_class: multiple_current_plan_or_superseded_regression
reasoning_tier: high
context_scope: assistant_plan_lifecycle
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: aggregate_invariant
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-004"
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-015"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Canceled"
  - "waiting_for_safe_stop"
negative_constraints:
  - Do not expose superseded as a status or relationship.
  - Do not allow two current Plans or simultaneous Plan execution in one thread.
  - Do not reorder or collapse historical Plan cards.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/assistant-chat-design.md
```

### APR-006 - Single Plan Identity With Vn Version Lineage

```yaml
plan_unit_id: APR-006
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  A revision keeps one Plan identity. PlanDocumentRevision carries version, parent_version, content_hash,
  structured and Markdown refs, step index, embedded artifact refs, research refs, source message refs,
  and a change summary. current_version advances by exactly one per accepted revision and the card shows a
  Vn badge that is independent of the Build control and never encodes status. Old versions remain
  immutable and reachable through Details and version lineage, and an approved revision bound by
  approved_version and approved_hash can never be rewritten, re-serialized differently, or annotated in
  place. APR-073 makes null Project legal only at app birth; ordinary revisions never change immutable
  assistant_plan_id/thread_id/project_id, creation identity or approved bytes. N25 uses explicit exact
  source/revision/hash lineage and linked destination identity or a separate owner-admitted immutable
  rebind.
gui_related: true
gui_classification_reason: The Vn version badge and version lineage in Details are user-visible.
depends_on:
  - APR-004
unblocks:
  - APR-007
acceptance_criteria:
  - Revision preserves assistant_plan_id and increments current_version by exactly one.
  - The prior version remains byte-immutable and retrievable with its original content hash.
  - The version badge renders independently of the Build control label.
  - An approved revision rejects any in-place mutation with approved_revision_immutable.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - revision lineage and immutability fixtures
risk_class: plan_version_identity_drift
reasoning_tier: high
context_scope: assistant_plan_document
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: revision_lineage_contract
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-005"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Plan · V5"
  - "approved_revision_immutable"
negative_constraints:
  - Do not create a new Plan identity for a revision.
  - Do not mutate or re-serialize an approved revision.
  - Do not encode status in the version badge.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-007 - One Build Control With Exactly Four Labels

```yaml
plan_unit_id: APR-007
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  A Plan card exposes exactly one Build control, and that control renders exactly one of Build, Building…,
  Completed, or Canceled. There is no second build affordance, no separate progress control, and no fifth
  label. Building… persists across a quota wait, an execution-window pause, a restart, and a model or
  provider switch, because the label reflects the durable PlanRun state rather than a live connection.
  Completed and Canceled are terminal for that build; a subsequent build of a later revision is a new
  PlanRun with its own control state. The control is disabled with its exact owner reason when the Plan is
  not admissible, and it never optimistically shows Completed before a terminal PlanRun result is
  recorded. App Plan controls use the same labels and state projection with actual Computer/roots. Absence
  of Project alone is not a disabled reason; real missing target/permission/provider or scope custody
  remains an exact owner refusal.
gui_related: true
gui_classification_reason: This unit is the exact rendering contract for the Plan card's Build control.
depends_on: [APR-005, APR-006]
unblocks: [APR-008]
acceptance_criteria:
  - Exactly one Build control exists and shows one of the four labels.
  - Building… survives a quota wait, a window pause, and a restart.
  - Completed is never shown before a terminal PlanRun result is recorded.
  - A non-admissible Plan disables the control with its exact reason.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
risk_class: optimistic_or_duplicated_build_control
reasoning_tier: high
context_scope: assistant_plan_build_control
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: assistant_plan_build_control
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/plans.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-007"
  - "pm-assistant-implementation-2026-09-02-recovered:04_GUI_IMPACTS.md#7.3"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Build"
  - "Building…"
  - "Completed"
  - "Canceled"
negative_constraints:
  - Do not render a second build affordance or a fifth label.
  - Do not show Completed before a terminal PlanRun result exists.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-008 - Regular Plan Creates Document And To-Dos Only

```yaml
plan_unit_id: APR-008
unit_type: constraint
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Plan Quick, Plan Standard, and Plan Thorough use the direct backend. Each creates exactly two things:
  one read-only Plan document and a mapped set of To-Dos under ToDo Runtime. A regular Plan creates no
  Planning Ledger session, no PlanUnits of any scope, no WorkNodes, no Plan Compile run, and no
  Orchestrator effect, and building one produces none of those either. The three depths differ in research
  and analysis effort, not in backend, and there is no fourth regular depth and no legacy Light, Balanced,
  or Comprehensive labelling. This direct backend works in app scope under APR-073 with canonical app
  Plan/To-Do custody and no user-folder requirement until a file save or command. No product compilation
  effects are added.
gui_related: true
gui_classification_reason: This closes the Plan submenu at three depths and forbids surfaces that would imply ledger or Orchestrator work.
depends_on: [APR-002, APR-007]
unblocks: [APR-009]
acceptance_criteria:
  - A regular Plan produces exactly one document and its To-Dos.
  - No ledger, PlanUnit, WorkNode, Plan Compile run, or Orchestrator record is created by a regular Plan or its build.
  - The Plan submenu offers exactly Quick, Standard, and Thorough.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
risk_class: regular_plan_leaks_into_orchestrator
reasoning_tier: high
context_scope: assistant_plan_regular_backend
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/ToDo_Runtime.md
  - Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: assistant_plan_regular_backend
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-008"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#5.3"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Quick"
  - "Standard"
  - "Thorough"
negative_constraints:
  - Do not create a ledger, PlanUnit, WorkNode, or Orchestrator record from a regular Plan.
  - Do not add a fourth regular depth or legacy depth labels.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-009 - Deep Plan Scoped Ledger And Post-Approval Scoped PlanUnits

```yaml
plan_unit_id: APR-009
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Deep Plan Thorough, Deep Plan Exhaustive, and Deep Plan BrainStorm use the ledger backend. A Deep Plan
  opens a run-scoped Planning Ledger session under the Deep Plan profile owned by Planning Ledger System,
  and on Build approval -- not before -- it creates standard-schema, Plan-scoped PlanUnits under the
  scoped profile owned by Plan Document System, mapped to To-Dos. Those scoped units are not admitted into
  the global product PlanUnit index. A Deep Plan still creates no WorkNodes, no Plan Compile run, and no
  Orchestrator effect. The scoped ledger and scoped units are hidden behind Plan details rather than
  presented as the primary Plan surface. The same three Deep Plan strategies work in app scope with
  PLS-024/PDS-023 ledger/bundle identities and no product owner-doc/index/WorkNode effect. Artifact
  profile scope_kind=assistant_deep_plan is distinct from EventRecord application scope.
gui_related: true
gui_classification_reason: The scoped ledger and units appear only behind Plan details, never as the primary Plan document view.
depends_on: [APR-008]
unblocks: [APR-010]
acceptance_criteria:
  - Deep Plan opens a run-scoped ledger session under the Deep Plan profile.
  - Scoped PlanUnits are created only after Build approval and are mapped to To-Dos.
  - Scoped units never enter the global product PlanUnit index.
  - No WorkNode, Plan Compile run, or Orchestrator record is created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
risk_class: scoped_units_admitted_as_global_canon
reasoning_tier: high
context_scope: assistant_plan_deep_backend
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
node_compile_hint:
  mode: assistant_plan_deep_backend
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:DEEP-001"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#5.4"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "run-scoped ledger"
  - "Plan-scoped PlanUnits"
negative_constraints:
  - Do not create scoped PlanUnits before Build approval.
  - Do not admit scoped units into the global PlanUnit index.
  - Do not create WorkNodes or enter Orchestrator from a Deep Plan.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-010 - Send To Planning Wizard Is The Only Orchestrator Route And Bypasses PRD Builder

```yaml
plan_unit_id: APR-010
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Neither a regular Plan nor a Deep Plan enters the Orchestrator except through an explicit user-initiated
  Send To Planning Wizard action, which hands the exact Plan revision to Planning Wizard direct intake and
  bypasses PRD Builder entirely. PRD Builder is not a precondition on this route. After the handoff,
  Planning Wizard owns the full planning, Plan Compile, and Orchestrator flow, and the Assistant Plan
  becomes a linked source reference rather than a parallel authority. There is no implicit build detour,
  no automatic promotion on Build, and no silent creation of a NamedPlan; a NamedPlan child or source
  reference is created only on explicit save, explicit promotion, or this Wizard handoff. For an app Plan
  this explicit person-started action first offers ACD-510's new/existing conversion/Project choice;
  cancellation starts no Wizard. After successful conversion use N25's exact carried revision map and
  fresh intake with source/attachment/research/ledger lineage; source approval is not Wizard build
  authority.
gui_related: true
gui_classification_reason: This defines a Plan card action, its confirmation, and the receipt shown after handoff.
depends_on: [APR-009]
unblocks: []
acceptance_criteria:
  - The only route into Orchestrator is an explicit Send To Planning Wizard action.
  - The route bypasses PRD Builder and does not require a PRD.
  - Building a Plan never promotes it implicitly.
  - No NamedPlan is created without explicit save, promotion, or handoff.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
risk_class: implicit_orchestrator_entry_from_assistant_plan
reasoning_tier: high
context_scope: assistant_plan_wizard_handoff
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Planning_Wizard.md
  - Plans/PRD_Builder.md
  - Plans/Named_Plan_System.md
node_compile_hint:
  mode: assistant_plan_wizard_handoff
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-009"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#5.13"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Send To Planning Wizard"
  - "bypasses PRD Builder"
negative_constraints:
  - Do not enter Orchestrator implicitly from a Plan build.
  - Do not require a PRD on the Wizard handoff route.
  - Do not auto-create a NamedPlan for every small Plan.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-011 - Build With Crew And Exact-Version Scheduled Build

```yaml
plan_unit_id: APR-011
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Build With Crew admits the exact current Plan revision for execution through a configured Crew run owned
  by Collaborative Workflows instead of the single-agent build path; the crew configuration belongs to the
  build target and the Build control still shows exactly one of the four labels. Build At binds an
  execution schedule to the exact plan_id, plan_version, and content hash through Scheduling and Quota
  Resume, and a Plan revision invalidates that pending schedule with a named reason rather than silently
  rebinding to the newer version. Repeated occurrences of a recurring window resume one PlanRun rather
  than producing duplicate builds, and a manual Stop, Pause, or Cancel outranks every scheduled or
  quota-driven resume. DL-138 confirms that, when execution_started is true, ExecutionOccurrenceSummary
  joins saved schedule/dispatch records to the exact plan_run_id and approved Plan version/hash and the
  durable work, To-Do mappings and adherence facts used by AssistantPlanProgressProjector. Real execution
  bounds and the close reason come from dispatch and safe-pause or terminal-run facts; steps_built counts
  distinct approved plan_step_id values completed during that occurrence, not skipped steps or raw To-Do
  counts, and steps_total is the bound Plan total. A closed occurrence held before any build work starts
  instead uses retained Scheduling eligibility/hold and closure facts for that exact occurrence and the
  bound approved Plan: execution_started false, end_reason held, steps_built 0, and null actual_start and
  actual_end. plan_run_id is null if no run was admitted, or names the existing run for a held
  continuation window. This creates no run. Missing historical facts remain unavailable, distinct from a
  recorded not-started outcome. Replay reconstructs the same summary without a new authoritative run
  record or event family. App Build With Crew/Build At use the same atomic exact-version target and frozen
  team under APR-074/SQR-019. Each timer/dispatch checks real app Computer/roots plus task/app Stop epochs
  and scope pause. Old source schedules cannot silently adopt a mapped/latest revision after conversion.
gui_related: true
gui_classification_reason: These are Plan card actions with their own modals and an invalidated-schedule state on the card.
depends_on: [APR-007]
unblocks: []
acceptance_criteria:
  - Build With Crew runs the exact current revision through a configured Crew.
  - Build At binds the exact version and hash and shows an invalidated state on revision.
  - A recurring window resumes one run rather than producing duplicate builds.
  - A manual stop defeats every scheduled or quota resume.
  - ExecutionOccurrenceSummary is reproducible from durable owner facts; missing historical facts never become guessed times, counts or end reasons.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
  - node tests/scheduling-verify.mjs
risk_class: wrong_version_or_duplicate_scheduled_build
reasoning_tier: high
context_scope: assistant_plan_build_routes
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Collaborative_Workflows.md
  - Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: assistant_plan_build_routes
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md#DL-138"
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-010"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#5.11"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#5.12"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "ExecutionOccurrenceSummary"
  - "AssistantPlanProgressProjector"
  - "steps_built"
  - "steps_total"
  - "DL-138"
  - "Build With Crew"
  - "Build At"
negative_constraints:
  - Do not rebind a scheduled build to a newer Plan revision.
  - Do not produce one build per window occurrence.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

### APR-012 - Plan Adherence And To-Do Mapping

```yaml
plan_unit_id: APR-012
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  A built Plan is authoritative over the work admitted for it. PlanAdherenceRecord tracks which Plan steps
  were executed, which were skipped with a reason, and which produced work outside the Plan, and a
  divergence is surfaced rather than absorbed silently. Plan steps map to To-Dos under ToDo Runtime: one
  step may map to several To-Dos and one To-Do may aggregate several tightly related tool operations, but
  every executable leaf keeps stable work bindings. Raw scoped PlanUnits and WorkNodes are never rendered
  as To-Dos. Completing the To-Dos does not by itself complete the Plan; the PlanRun terminal result does,
  and it requires the recorded outcome evidence its own owner defines. The same adherence, stable work and
  To-Do outcome rules apply in app scope. N25 source-to-target step/unit/To-Do maps preserve approved
  version/hash; copied completion or a transcript move is not accepted destination work evidence.
gui_related: true
gui_classification_reason: Divergence must be visible on the Plan card and the To-Do mapping drives the Activity list.
depends_on: [APR-008, APR-009]
unblocks: []
acceptance_criteria:
  - Executed, skipped, and out-of-plan work are each recorded with reasons.
  - A divergence is surfaced rather than silently absorbed.
  - Scoped PlanUnits and WorkNodes are never rendered as To-Dos.
  - Completing To-Dos alone does not complete the Plan.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/assistant-plan-verify.mjs
  - node tests/todo-runtime-verify.mjs
risk_class: silent_plan_divergence
reasoning_tier: standard
context_scope: assistant_plan_adherence
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/ToDo_Runtime.md
node_compile_hint:
  mode: assistant_plan_adherence
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-011"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#5.7"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "PlanAdherenceRecord"
negative_constraints:
  - Do not absorb a Plan divergence silently.
  - Do not render raw PlanUnits or WorkNodes as To-Dos.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

## 3. Contracts, Schemas, Events, Or Data Shapes

### The exact six strategy choices

The primary mode menu exposes `Plan` and `Deep Plan` as two separate primary modes, each with a submenu. The complete, closed set of Plan strategies is:

```text
Plan:      Quick | Standard | Thorough
Deep Plan: Thorough | Exhaustive | BrainStorm
```

There is no fourth regular depth. `Light`, `Balanced`, and `Comprehensive` are retired labels and exist only as migration read aliases described in section 15. `cmd.chat.plan_thoroughness` and any control that offered those three labels are retired; `cmd.chat.plan.strategy.set` replaces them.

The canonical `strategy` value written to `AssistantPlanRecord` is one of `quick`, `standard`, `thorough`, `deep_thorough`, `deep_exhaustive`, `deep_brainstorm`. The selection command transports `workflow` and `strategy` separately as `workflow: plan|deep_plan` plus `strategy: quick|standard|thorough|exhaustive|brainstorm`; the owner schema validates the allowed combinations and rejects `quick` under `deep_plan`, `brainstorm` under `plan`, and `exhaustive` under `plan`. A rejected combination is a typed `invalid_strategy_combination` error, never a silent coercion to the nearest legal value.

Strategy determines the backend:

```text
quick | standard | thorough           -> backend: direct
deep_thorough | deep_exhaustive | deep_brainstorm -> backend: ledger_bound
```

Regular depth behavior is a bounded obligation, not a token budget. `Quick` performs only the inspection and questioning that the request requires, produces a compact document and a bounded To-Do hierarchy, and still may not omit obvious safety or validation work. `Standard` is the default practical depth and covers relevant context, dependencies, risks, expected outcomes, and appropriate validation To-Dos. `Thorough` broadens cross-file and cross-system inspection, records alternatives, downstream effects, compatibility, and rollback, and produces finer To-Dos while remaining an Assistant task Plan rather than a product specification.

Deep depth obligations are defined in section 6. `Grill Me` is an additive, persistent check option in the Deep Plan submenu; it does not create a seventh choice and does not change the backend. Question-allowance arithmetic for Grill Me is owned by `QMAX-001..016` in the Additive Correction v4 section of this document (`+25`, one shared counter); `Plans/Skills_System.md` owns the Grill Me methodology (SS-038), and APR-072 how the assistant applies it (DL-218). `assistant.chat.deep_plan.grill_me_default` remains a Settings value, not a Plan record field.

Default strategy per workflow comes from Settings (`assistant.chat.plan.default_strategy`, default `standard`; `assistant.chat.deep_plan.default_strategy`, default `thorough`). Settings stores the preference; this runtime stores the strategy actually frozen into the created Plan. A later Settings change never rewrites an existing `AssistantPlanRecord`.

### Plan identity, the one-current invariant, and version lineage

The exact original Project aggregate is `assistant_plan_id` is immutable. `thread_id` and `project_id` are immutable. `strategy` and `backend` are frozen at creation; changing depth means creating a new Plan, never mutating an existing one. APR-073 adds an app aggregate with `project_id=null` at birth; the same assistant_plan_id/thread_id/project_id/creation binding stays immutable. N25 uses linked new destination birth or an explicit owner-versioned association transaction, never revise/update.

At most one Assistant Plan in a thread may hold `control_state` of `build` or `building`. That is the one-current invariant and it is enforced by the owner, not by the card. `completed` and `canceled` Plans are historical and immutable except for retention metadata.

An explicit new-Plan request while an unfinished Plan exists never produces two current Plans. If the current Plan is merely proposed (`control_state: build`), the request cancels it and creates the new Plan in the same admitted operation. If the current Plan is `building`, cancellation is requested immediately, new-Plan creation waits for a safe stop boundary, and the request returns `waiting_for_safe_stop` as an observable state rather than a failure. Simultaneous Plan execution in one thread is not admissible under any topology.

`superseded` is retired. It is not a `control_state`, not a relationship, not a badge, and not a user-visible word. A replaced Plan is `canceled` and says so.

Historical Plan cards remain in chronological transcript order at the position where they were created. A new Plan appears lower in the transcript. There is no Plan picker, no re-anchoring of an old card to the bottom, and no collapse of history into one live card.

Revision keeps one Plan identity. `PlanDocumentRevision` (`pm.assistant_plan.document_revision.v1`) carries `version`, `parent_version`, `content_hash`, `structured_document_ref`, `markdown_artifact_ref`, `step_index`, embedded artifact refs, research refs, source message refs, and a change summary. `current_version` on the aggregate advances by exactly one per accepted revision. The card shows `Plan · V5`; the version badge is independent of the Build control and never encodes status.

Old versions remain immutable and reachable through Details and version lineage. An approved revision, meaning one bound by `approved_version` and `approved_hash`, can never be rewritten, re-serialized with different bytes, or annotated in place. Progress display for a building Plan is a separate projection keyed by `plan_step_id`; approved Markdown is never mutated to show status.

### The Plan document, its projections, and the read-only rule

The durable canonical content is a structured document tree with stable block IDs. Block types are `heading`, `paragraph`, `ordered_list`, `unordered_list`, `todo_like_plan_step`, `table`, `code`, `mermaid`, `image`, `artifact`, `quote`, `callout`, and `divider`. A plan-step block additionally carries `plan_step_id`, `title`, `description`, `parent_step_id`, `depends_on[]`, optional `parallel_group_id`, optional `expected_outcome`, `validation_todo_hints[]`, and `source_refs[]`.

Rich Text is the default view. Markdown is a toggle over the same revision. Both are projections of one structured revision, both are read-only, and the Markdown view must not lose block identity. PDF export is a third projection of the same exact version. Embedded artifacts render through the ordinary artifact viewer owned by the artifact owners; this runtime supplies refs and version identity only.

The user can select, copy, scroll, and ask the agent about Plan content. The user cannot place an editable caret in the Plan, cannot issue an inline replace or remove command against a block, and has no separate Plan editor. There is no direct Rich Text mutation, no direct Markdown mutation, and no command that bypasses the agent to change a block.

`Revise` is the only content mutation route and the label is exactly `Revise`, never `Edit`. Pressing `Revise` targets the ordinary composer at the current Plan and version, visibly changes composer chrome and placeholder to a form such as `Revising Plan · V5` with a dismiss control, and accepts ordinary prose feedback. On submit the agent produces a complete new structured revision; the version increments; the transcript may show a compact revision receipt; old versions stay immutable. The composer is the ordinary composer with a destination, not a document editor.

Revision while `Building…` requires stopping the current execution first, because approved source cannot mutate beneath admitted work. Revision after a schedule was created invalidates that schedule; see section 9.

### Regular Plan backend

Regular Plan uses `backend: direct`. Its complete flow is:

```text
request -> relevant inspection and questions -> Plan document -> Revise/Build -> To-Dos -> direct execution
```

Regular Plan creates a Plan document and To-Dos and nothing else. It does not create or invoke a Planning Ledger session, PlanUnits, a PlanUnit index entry, NodeSeeds, WorkNodes, Plan Compile, Orchestrator admission, Spec Lock, shards, evidence, or any other governance artifact. A regular Plan build that produced a PlanUnit, a NodeSeed, or an Orchestrator record is a defect, and the negative test in section 18 asserts zero such effects.

A regular Plan may use Goal-driven execution only when the user explicitly asks for it. Selecting a Goal never changes the backend to `ledger_bound` and never upgrades a `Plan` strategy to a `Deep Plan` strategy. The Goal is a `goal_driven` value of `PlanRun.execution_topology` plus a Goal reference; Goal objective, revision, pause/resume, and continuation remain owned by `Plans/Goal_Runtime_System.md`.

Question behavior in regular Plan reuses the existing questionnaire host. Agents reuse existing thread answers, merge semantic duplicates, research factual questions instead of asking the user when research can answer them, and stop early when enough information exists. Question ceilings for regular strategies are Settings-owned and are not Plan record fields: Quick 3, Standard 6, Thorough 8, each raised by the Grill Me extension of 25 when it is enabled (`QMAX-001..004`).

### Deep Plan backend

Deep Plan uses `backend: ledger_bound`. Its complete flow is:

```text
request -> run-scoped native ledger -> questions and research -> standardized Plan document
       -> Revise/Build -> scoped standard PlanUnits -> To-Dos -> direct Assistant execution
```

`DeepPlanLedgerSession` (`pm.assistant_plan.deep_ledger_session.v1`) is a run-scoped native ledger session bound to one `assistant_plan_id` and one `plan_version`, holding design atoms, decisions, questions, corrections, research, and current-state refs with `status` of `collecting`, `ready`, `sealed`, or `cancelled`. Record shapes and persistence are owned by `Plans/Planning_Ledger_System.md` under its Assistant Deep Plan profile. This runtime owns only the binding, the scope, and the negative effects: the session is not sharded, does not run the bootstrap ledger migration or transfer pipeline, does not modify `Plans/**` product canon, does not update the global `.plan_index`, and is never used by a regular Plan.

The ledger produces one standardized, human-readable Plan document in the same document family described in section 4. The user sees a Plan, not a ledger. Ledger internals are reachable only through Details and sources.

Before Build, the user may request agent-mediated revisions exactly as in section 4. Deep Plan gains no editing privilege. The ledger session follows the Plan version: a new version either extends the session or seals it and opens the next, and the session's `plan_version` always matches the revision it justifies.

On Build approval, and only then, Deep Plan materializes `AssistantDeepPlanUnitBundle` (`pm.assistant_plan.planunit_bundle.v1`) scoped to `assistant_plan_id + plan_version + plan_hash` with `scope_kind: assistant_deep_plan`. The bundle uses standard PlanUnit field meanings owned by `Plans/Plan_Document_System.md` and may carry dependencies, acceptance conditions, negative constraints, source and research lineage, affected surfaces, risks, expected outcomes, validation tasks, and parallelization hints. The bundle is validated before To-Do mapping; `validation_status: failed` blocks the build with an exact reason and creates no To-Dos.

The bundle's negative effects are mandatory and testable: no global plan index mutation, no product `Plans/**` modification, no owner-doc implication, no NodeSeed or WorkNode creation, no Plan Compile entry, no Orchestrator admission, and no governance sealing. Scope and parent identity exist precisely so these units can never be mistaken for global product PlanUnits.

Deep depth obligations:

- **Thorough** — structured ledger, broad project inspection, alternatives, dependencies, failure handling, tests, rollback, and scoped PlanUnits.
- **Exhaustive** — every Thorough obligation plus more complete external research, adversarial alternatives, cross-system impact, migrations, compatibility, security and privacy, performance, deployment and operations, long-tail failure analysis, and uncertainty closure.
- **BrainStorm** — a strict superset of Exhaustive. Every Exhaustive dimension is still required, and BrainStorm adds configurable multi-agent discovery and research, independent proposals produced before debate, evidence-driven debate, targeted follow-up research, voting, preserved dissent, and synthesis into exactly one Deep Plan document.

BrainStorm's participant roster, transcript, proposals, votes, question bank, and card/panel behavior are owned by `Plans/Collaborative_Workflows.md`. Its target-project read-only rule and temporary research provisioning are owned there and by `Plans/MCP_Integration.md`. This runtime owns only that BrainStorm is the third Deep Plan strategy, that it is a strict superset of Exhaustive, and that its single output is one `AssistantPlan` document in this family. A BrainStorm process card remains in the transcript after the Plan is created; the Plan card does not absorb or replace it.

The BrainStorm base maximum of 20 user-decision questions, the shared question frontier across participants, and the configurable Grill Me extension (default `+25`, giving a BrainStorm effective maximum of 45) are recorded here as consumed constraints. The full six-strategy table, the single-counter rule, the charge point, and the typed exhaustion result are owned by `QMAX-001..016` in the Additive Correction v4 section of this document; the durable question registry is owned by `Plans/Planning_Ledger_System.md` and participant protocol by `Plans/Collaborative_Workflows.md`.

### Build admission, the Build control, and PlanRun

### 7.1 The single Build control

The Plan card footer has exactly one primary control. It renders exactly one of four labels and is never replaced by a separate status badge:

```text
Build  ->  Building…  ->  Completed
                       ↘  Canceled
```

The exact preserved tokens are `Build`, `Building…`, `Completed`, and `Canceled`. `Build` is actionable. `Building…` is disabled as a duplicate-build action and reflects an active run. `Completed` and `Canceled` are terminal, non-actionable labels on the same control; Details and Export remain reachable through their own controls.

There is no fifth label. Paused, quota-wait, window-wait, and manual-pause states leave the control at `Building…` and place the explanation in secondary support copy such as `Building… · paused until 10:00 PM` near the card or in Activity. A run state never becomes a Build label.

The eligible card actions, shown as applicable to state and capability, are `Revise`, `Build`, `Build With Crew`, `Build At…`, `Send To Planning Wizard`, `Export`, `Cancel`, and the open-sources/artifacts/details routes. During execution the footer shows `Building…`, an `Open To-Dos` route, run-owned pause/resume where the run owner exposes it, and `Cancel`.

### 7.2 Build admission

Build freezes the exact `assistant_plan_id`, `version`, `content_hash`, the full `plan_step_id` set, the selected runtime, the permission snapshot, the tool set, and the explicit app or Project scope, actual Computer/working roots and any genuinely relevant repository/worktree identity. `approved_version` and `approved_hash` are written on the aggregate at that moment and are immutable afterwards. App permission/writer/Stop/pause joins are APR-074/EP-132; no Project is fabricated.

Regular Plan then creates a To-Do hierarchy directly through the To-Do owner. Deep Plan first materializes and validates the scoped PlanUnit bundle and only then maps units and steps to To-Dos. Neither route launches Orchestrator, and neither route may fabricate To-Do completion.

Build is idempotent. The request carries an idempotency key; a replayed key returns the original `plan_run_id`, the original To-Do list revision, and the original receipt, and creates no second run and no duplicate To-Dos. A double-click, a restart-and-retry, and a network replay are all the same admitted operation. A same-key/different-binding request is rejected as `idempotency_conflict`.

Build fails closed. A stale expected version, a stale currentness hash, a missing permission snapshot, an unresolved actual required scope/Computer/root/repository/Project target, a failed PlanUnit bundle validation, or a To-Do materialization rejection leaves the control at `Build`, creates no `PlanRun`, creates no To-Dos, and returns an exact typed reason. A legitimate app null Project is not project_not_found.

### 7.3 PlanRun

The exact original Project edition `PlanRun` (`pm.assistant_plan.run.v1`) carries `plan_run_id`, the plan identity and frozen `plan_version`/`plan_hash`, `execution_topology` of `agent`, `crew`, or `goal_driven`, `todo_list_revision`, a runtime snapshot ref, a permission snapshot ID, a project context ref, an optional schedule ref, and `state` of `running`, `paused`, `waiting_quota`, `waiting_window`, `blocked`, `completed`, `cancelled`, or `failed`. The versioned app PlanRun sibling uses real app thread/Computer/roots and null Project under APR-073/074, with the same frozen Plan/run/evidence/Stop/state fields and no invented Project context.

`AssistantPlanRecord.control_state` remains `building` while the run is `paused`, `waiting_quota`, `waiting_window`, or `blocked`. The run state is the explanatory truth and is shown separately. `control_state` becomes `completed` only when the run reaches `completed`, and `canceled` when the run reaches `cancelled` or when an unstarted Plan is cancelled. A `failed` run does not silently become `Completed`; it presents the failure and leaves the Plan cancellable or revisable per owner policy.

No client-local timer is authoritative for run state, pause, resume, quota wait, or window wait. Restart restores the active Plan, its control state, its run state, and its To-Do binding from durable records.

### Plan adherence

Every material work segment, subagent assignment, Crew assignment, mutation or tool batch, research task, and validation task admitted under a `PlanRun` carries:

```text
plan_id
plan_version
plan_step_ids[]
todo_ids[]
planunit_ids[] when Deep Plan
```

A host-side `PlanAdherenceController` evaluates observed work against the frozen Plan and writes `PlanAdherenceRecord` (`pm.assistant_plan.adherence.v1`) with one of four classifications and its bound result:

| Classification | Meaning | Required result |
|---|---|---|
| `implementation_detail` | Work is within the approved step's intent | `allowed`; continue and record |
| `minor_extension` | Work needs a bounded addition under an existing step | `todo_added`; add a child To-Do under the current Plan step, source Plan unchanged |
| `material_plan_change` | Work would change what the Plan says will be done | `revision_required`; stop admitting new mutation work and return the user to Revise |
| `constraint_conflict` | Work conflicts with a recorded constraint | `blocked`; block the affected work until user resolution |

`minor_extension` never rewrites the approved document. `material_plan_change` never proceeds by silently editing the Plan; the approved revision is immutable and the only route forward is a new version through `Revise`. `constraint_conflict` blocks only the affected work, not the whole run, unless the conflict makes the run unsafe.

Back Seat Driver may advise about drift and its findings may reference adherence records, but BSD is never the adherence authority and cannot authorize, classify, or clear a divergence. That boundary is restated in `Plans/Back_Seat_Driver.md`.

### Build With Crew and Build At

`Build With Crew` always opens the Crew configuration modal, preselected with the exact current Plan version and hash, populated from Settings defaults. It never starts a Crew silently. Final `Start` is one atomic admission: the `CollaborativeRun`, the `PlanRun` with `execution_topology: crew`, and the To-Do hierarchy are created together or none of them are. Partial creation is a defect and must roll back. There is no Orchestrator route from `Build With Crew`.

Crew definition, participant specs, effective roster, transcript, and card/panel behavior are owned by `Plans/Collaborative_Workflows.md`. This runtime owns the exact-version binding and the atomicity requirement.

`Build At…` creates an exact-version scheduled build. The schedule binds `assistant_plan_id`, `plan_version`, and `plan_hash`. A later revision invalidates the pending schedule, emits `assistant_plan.schedule_invalidated`, places a `Schedule needs update` notice on the Plan card, and disables automatic dispatch until the user explicitly updates or reschedules. There is no silent retarget to the newer version, and no schedule may dispatch a version it did not bind.

Before dispatch, the scheduler revalidates the bound Plan version and hash, the provider and account, the project and worktree, the permission and tool snapshot, and the execution window. A revalidation failure holds the dispatch with an exact reason instead of building a different Plan. A recurring window resumes the one existing run; it never starts a duplicate build per occurrence. Manual pause, cancel, or Stop always overrides scheduled or quota auto-resume. The project-wide "Pause all automations" switch (`Plans/Scheduling_and_Quota_Resume.md` SQR-018, DL-136) is such a manual pause at project scope: while it is on, a scheduled build in the project is not admitted, and a `PlanRun` bound to a schedule that is running when it is turned on moves to `paused` at its next safe boundary, never mid-atomic-operation. For that run the control stays `Building…` and the secondary line reads `Paused`, naming "Pause all automations is on"; the scheduler resumes the run only after the user turns the switch off and the scheduler's eligibility check passes again. Work the user starts directly, such as Build or an explicit user resume of that run, is not an automation and still acts while the switch stays on (SQR-018).

DL-138 confirms the run-owner input to `ExecutionOccurrenceSummary` (SQR-016): the scheduler joins its saved schedule and dispatch records to the exact `plan_run_id`, approved Plan version/hash and durable owner work, To-Do mappings and adherence facts used by `AssistantPlanProgressProjector`. It derives the real occurrence bounds and close reason from those dispatch and safe-pause or terminal-run facts, and counts the distinct approved `plan_step_id` values completed during the occurrence against the bound Plan's step total; skipped steps and raw To-Do counts are not built steps. Scheduled-message outcomes come from Scheduling records in the same thread and occurrence. For a closed occurrence held before any build work starts, SQR-016 instead reconstructs from retained Scheduling eligibility/hold and closure facts for that occurrence and the bound approved Plan. It records `execution_started: false`, `end_reason: held`, `steps_built: 0`, and null `actual_start` and `actual_end`; `plan_run_id` is null if no run was admitted, or names the existing run for a held continuation window. The summary creates no run. This is a reconstructable projection, not a new authoritative run record or event family: missing required historical facts leave it unavailable, distinct from a recorded not-started outcome. Replay and restart must reproduce the same summary for the same schedule and occurrence start. This is the runtime contract, not a claim that a runtime exists or has passed it.

Timer authority, window arithmetic, wind-down, DST behavior, and quota-resume consent are owned by `Plans/Scheduling_and_Quota_Resume.md`. `cmd.chat.plan.schedule_build` is that owner's command; this document owns the Plan-side binding and invalidation rules it must honor.

### Exact command IDs and required result boundaries

The exact Assistant Plan Runtime command IDs requiring central catalog registration are:

| Command ID | Kind | Request -> result | Source surfaces | Required result boundary |
|---|---|---|---|---|
| `cmd.chat.plan.strategy.set` | domain_action | `AssistantPlanStrategyRequest` -> `AssistantPlanStrategyResult` | `mode_menu` | Sets the strategy applied to the next Plan request only. Validates the `workflow`/`strategy` combination. Never mutates an existing Plan record, version, hash, or backend. |
| `cmd.chat.plan.create` | domain_action | `AssistantPlanCreateRequest` -> `AssistantPlanCreateResult` | `composer`, `slash`, `natural_language` | Creates exactly one current Plan planning run and V1 document identity, or cancels and replaces the unfinished current Plan under explicit new-Plan intent. Never creates two current Plans, a ledger for a direct backend, or a NamedPlan. |
| `cmd.chat.plan.request_revision` | domain_action | `AssistantPlanRevisionRequest` -> `AssistantPlanRevisionResult` | `targeted_composer` | Starts an agent-mediated revision against an exact `assistant_plan_id` plus expected version and hash. Never mutates the document directly and never edits an approved revision. |
| `cmd.chat.plan.view.set` | shell_view | `AssistantPlanViewRequest` -> `AssistantPlanViewResult` | `plan_card` | Selects `rich` or `markdown` view state only. Produces no revision, no hash change, and no durable Plan mutation. |
| `cmd.chat.plan.build` | domain_action | `AssistantPlanBuildRequest` -> `AssistantPlanBuildResult` | `plan_card` | Freezes exact version/hash/runtime/permissions/project, validates the scoped PlanUnit bundle for Deep Plan, materializes To-Dos through the To-Do owner, creates exactly one `PlanRun`, and moves the control to `Building…`. Idempotent replay returns the original run. Never admits Orchestrator, WorkNodes, or Plan Compile. |
| `cmd.chat.plan.build_with_crew` | domain_action | `AssistantPlanCrewBuildRequest` -> `AssistantPlanBuildResult` | `plan_card`, `crew_modal` | Opens the Crew modal preselected with the exact version/hash, then creates `CollaborativeRun`, `PlanRun`, and To-Dos atomically or creates none of them. Never starts a Crew without the modal and never routes to Orchestrator. |
| `cmd.chat.plan.cancel` | domain_action | `AssistantPlanCancelRequest` -> `AssistantPlanCancelResult` | `plan_card` | Cancels the current unfinished Plan or the active run under exact expected-state rules and sets the control to `Canceled`. Never emits `superseded`, never deletes history, and never purges shared referenced artifacts. |
| `cmd.chat.plan.export` | domain_action | `AssistantPlanExportRequest` -> `ArtifactExportResult` | `plan_card` | Produces a versioned `markdown`, `pdf`, or `pm_bundle` export of the exact bound version with an export receipt. Never re-serializes a different version and never mutates the source revision. |
| `cmd.chat.plan.open_details` | navigation_wrapper | `AssistantPlanRoute` -> `RouteResult` | `plan_card`, `artifact_details` | Navigation only, to Plan details, sources, and version lineage. Never mutates Plan, run, To-Do, or artifact state. |
| `cmd.chat.plan.open_version` | navigation_wrapper | `AssistantPlanVersionRoute` -> `RouteResult` | `plan_card`, `schedule_manager`, `goal_activity`, `goal_hover` | Navigation only, to the document of the exact `assistant_plan_id` and `plan_version` an Open plan button's surface names (the card's version, a receipt's version, a build schedule's bound version), or the `plan_version` and `plan_hash` a bound Goal names (DL-157, UCC-176): the Plan's own editor tab, focused rather than duplicated (APR-014), while that version is the Plan's version, otherwise that version's retained read-only document. Never opens Plan details, never substitutes a newer version, and never mutates Plan, run, Goal, To-Do, or artifact state; an unretained or hash-mismatched version is a typed error that opens nothing. |

Two adjacent commands are owned elsewhere and are consumed, not redefined, here. `cmd.chat.plan.schedule_build` (`AssistantPlanScheduleRequest` -> `ExecutionScheduleResult`, surface `plan_card`) is owned by `Plans/Scheduling_and_Quota_Resume.md` and must honor the exact-version binding and invalidation rules in section 9. `cmd.chat.plan.send_to_planning_wizard` (`AssistantPlanHandoffRequest` -> `PlanningWizardIntakeResult`, surface `plan_card`) is owned by `Plans/Planning_Wizard.md` and must honor the payload boundary and PRD bypass in section 10.

These exact IDs are canonical owner requests. They are not registered until the central command catalog, the event catalog, and production wiring rows adopt them. Until that registration closes, GUI controls remain disabled with `command_not_registered`; no page-local handler, alias, fixture, or concept action may simulate success. A concept interaction that appears to work may be fixture-backed and must never be recorded as registered native command, handler, provider, or persistence proof.

### Typed request, result, and error enumerations

Every request reuses the central command/runtime envelope and carries, as applicable, `schema_id`, `schema_version`, `command_id`, `command_instance_id`, explicit scope, `project_id` (present null for app), actual Server/Computer, `thread_id`, `assistant_plan_id`, `expected_version`, `expected_currentness_hash`, `actor_identity`, `permission_snapshot_id`, `idempotency_key`, `source_surface`, `correlation_id`, `causation_id`, and `created_at`. App variants reference APR-073/074 and preserve original Project codec/result identity.

Command-specific request payloads:

```text
AssistantPlanStrategyRequest   workflow, strategy, grill_me_enabled
AssistantPlanCreateRequest     source_message_ref, strategy, requested_runtime,
                               grill_me_enabled, explicit_new_plan_intent,
                               requested_goal_driven (explicit user request only)
AssistantPlanRevisionRequest   assistant_plan_id, expected_version, expected_hash,
                               revision_instruction_message_ref
AssistantPlanViewRequest       assistant_plan_id, view: rich|markdown
AssistantPlanBuildRequest      assistant_plan_id, version, plan_hash,
                               execution_topology: agent|goal_driven,
                               runtime_ref, permission_snapshot_id,
                               project_context_ref, idempotency_key
AssistantPlanCrewBuildRequest  AssistantPlanBuildRequest fields plus
                               collaborative_definition_ref
AssistantPlanCancelRequest     assistant_plan_id, expected_version, expected_hash,
                               active_run_disposition
AssistantPlanExportRequest     assistant_plan_id, version, plan_hash,
                               format: markdown|pdf|pm_bundle
AssistantPlanRoute             assistant_plan_id, target: details|sources|versions
```

Every mutation result carries `status`, `committed`, the revision and currentness after the operation, receipt refs, an `observable_work` ref when the operation is asynchronous, an error or reason enum when not committed, and `replay_of` when the result is an idempotent replay. A UI acknowledgement is not domain success, and an accepted dispatch is not a completed build.

The typed error enumeration is `invalid_request`, `invalid_strategy_combination`, `project_not_found`, `thread_not_found`, `assistant_plan_not_found`, `stale_plan_version`, `stale_currentness`, `plan_not_current`, `current_plan_unfinished`, `waiting_for_safe_stop`, `approved_revision_immutable`, `planunit_bundle_validation_failed`, `todo_materialization_failed`, `schedule_binding_stale`, `crew_start_not_atomic`, `idempotency_conflict`, `command_not_registered`, `permission_denied`, `owner_unavailable`, and `cancelled`. A failure remains a failure: it never advances `control_state`, never writes `approved_version`/`approved_hash`, never creates To-Dos, and never emits a success-shaped receipt.

Availability results name the exact missing prerequisite — central catalog registration, native sole handler, storage writer, Event Authority payload registration, production wiring row, or owner service — rather than presenting a generic disabled state.

### Events

The required semantic event names for this owner are:

```text
assistant_plan.created
assistant_plan.version_created
assistant_plan.build_started
assistant_plan.completed
assistant_plan.cancelled
assistant_plan.exported
assistant_plan.wizard_handoff_created
assistant_plan.schedule_invalidated
```

Use the registered payloads and scopes in the Stage boundary. Command routing keeps `expected_event_types` empty pending its own wiring, and event emission requires exact producer adoption and native writer enablement. Envelopes carry project, thread, and Plan identity, plan version and hash, aggregate revision, actor, correlation and causation, idempotency key, currentness, and redacted source refs.

Ordinary Assistant Plan and Assistant Deep Plan execution must not emit global `PlanCompile`, `NodeSeed`, `WorkNode`, or Orchestrator events. Emission of any of those from an Assistant Plan build is a contract violation, and the negative test in section 18 asserts a count of zero.

To-Do lifecycle events (`todo.created`, `todo.status_changed`, and the rest of that family) belong to `Plans/ToDo_Runtime.md` and are never emitted by this owner. Schedule and window events belong to `Plans/Scheduling_and_Quota_Resume.md`; this owner emits only `assistant_plan.schedule_invalidated` to record that its own version change invalidated a binding.

### Records and persistence boundary

This document owns the payload semantics of `pm.assistant_plan.record.v1`, `pm.assistant_plan.document_revision.v1`, `pm.assistant_plan.run.v1`, and `pm.assistant_plan.adherence.v1`. It consumes `pm.assistant_plan.deep_ledger_session.v1`, whose owner is `Plans/Planning_Ledger_System.md`, and `pm.assistant_plan.planunit_bundle.v1`, whose owner is `Plans/Plan_Document_System.md`.

`Plans/storage-plan.md` owns physical key encoding, seglog and index behavior, encryption, retention, replay, projector checkpoints, and transaction implementation for all six families. Canonical storage keys require central Storage and Contracts adjudication; this document does not invent registered bytes, and new storage writers stay disabled until that registration closes.

The companion typed artifacts `Plans/assistant_plan_runtime_contracts.schema.json` and `Plans/assistant_plan_runtime_contract_fixtures.json` are required and do not exist yet. Until an integrator creates and validates them, the command table in section 11 is a canonical owner declaration without static schema proof, and every listed command remains unregistered.

Recovery invariants that bind this owner: every asynchronous Start command is idempotent; a double-click cannot create two Plan builds or two schedules; restart restores the active Plan, its control state, its run, and its To-Do binding; a replayed result returns the original object and receipt IDs with no second side effect; projection delay renders as pending or reconciling rather than false failure; and a stale or missing record fails closed with an exact reason.

<!-- W3G phase 1 owner block: newly authored, prepared without admission. -->

### APR-1500 - assistant_plan.build_started: prepared event contract

```yaml
plan_unit_id: APR-1500
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.build_started alone under deck-2 9.a A (DL-450);
  prepared without admission. The current Plan control build becomes building after exact-version admission. Exactly
  one new PlanRun freezes the approved version/hash; Crew, Goal association and To-Dos commit under their existing
  atomic owners. An existing paused/waiting run resuming is not another build_started.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-555 registers only assistant_plan.build_started; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.build_started
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime build admission for cmd.chat.plan.build or cmd.chat.plan.build_with_crew; Scheduling may invoke that same owner for one admitted occurrence. Reuse APR-008, APR-011, APR-073/074, PGOAL-003..006 and the complete native AssistantPlanRecord/PlanRun, approved revision, To-Do mapping and applicable Crew/Goal/schedule original result. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1500 selects `Plans/event_authority_w3g/payloads/assistant_plan_build_started.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. The current Plan control build becomes building after exact-version admission. Exactly one new PlanRun freezes the approved version/hash; Crew, Goal association and To-Dos commit under their existing atomic owners. An existing paused/waiting run resuming is not another build_started.

**Replay, consumer and checkpoints.** SP-1500 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.build_started.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1500 binds retention as `RP-RUNTIME-365D@1.0.0`. Case L-3 Runtime/run/node/attempt; this exact event requires a real admitted PlanRun and its original completion anchor. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.build_started` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1500, ContractName:Plans/storage-plan.md#SP-1500

### APR-1501 - assistant_plan.cancelled: prepared event contract

```yaml
plan_unit_id: APR-1501
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.cancelled alone under deck-2 9.a A (DL-450); prepared
  without admission. An unfinished control build or building becomes canceled. If a run exists, its safe-stop, cancelled
  state, epoch fence and exact schedule/quota invalidation must be settled by their original owners before publication.
  A pre-Build cancellation has no fabricated PlanRun. A waiting safe stop, failed attempt or unknown cancellation
  is not completed cancellation.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-556 registers only assistant_plan.cancelled; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.cancelled
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime cmd.chat.plan.cancel and the exact explicit-new-Plan replacement cancellation path. Reuse APR-005, APR-010, APR-017, APR-074 and PFAIL-003..009 original Plan/cancel/PlanRun/epoch/schedule-quota settlement. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1501 selects `Plans/event_authority_w3g/payloads/assistant_plan_cancelled.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. An unfinished control build or building becomes canceled. If a run exists, its safe-stop, cancelled state, epoch fence and exact schedule/quota invalidation must be settled by their original owners before publication. A pre-Build cancellation has no fabricated PlanRun. A waiting safe stop, failed attempt or unknown cancellation is not completed cancellation.

**Replay, consumer and checkpoints.** SP-1501 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.cancelled.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1501 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17646): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.cancelled` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1501, ContractName:Plans/storage-plan.md#SP-1501

### APR-1502 - assistant_plan.completed: prepared event contract

```yaml
plan_unit_id: APR-1502
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.completed alone under deck-2 9.a A (DL-450); prepared
  without admission. The original building control becomes completed only when the exact frozen Plan completion
  predicate, required To-Dos, admitted work and any scoped PlanUnits are resolved. Failed, paused, blocked, waiting
  and cancelled work cannot supply completion. No provider final message is a completion receipt.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-557 registers only assistant_plan.completed; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.completed
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime final Plan completion owner, never a provider callback acting alone. Reuse APR-008/010, PFAIL-003..009, PPROG-001..018, APR-073/074 original PlanRun completion and To-Do/approved-step/scoped-bundle evidence. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1502 selects `Plans/event_authority_w3g/payloads/assistant_plan_completed.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. The original building control becomes completed only when the exact frozen Plan completion predicate, required To-Dos, admitted work and any scoped PlanUnits are resolved. Failed, paused, blocked, waiting and cancelled work cannot supply completion. No provider final message is a completion receipt.

**Replay, consumer and checkpoints.** SP-1502 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.completed.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1502 binds retention as `RP-RUNTIME-365D@1.0.0`. Case L-3 Runtime/run/node/attempt; the required real PlanRun terminal record supplies the original run-completion anchor. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.completed` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1502, ContractName:Plans/storage-plan.md#SP-1502

### APR-1503 - assistant_plan.created: prepared event contract

```yaml
plan_unit_id: APR-1503
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.created alone under deck-2 9.a A (DL-450); prepared
  without admission. Birth is version 1 with the selected legal strategy/backend. The retained thread has at most
  one unfinished Plan across both scopes. Explicit replacement first settles its predecessor cancellation; no two
  current slots. Creation does not build, create a NamedPlan or admit product planning.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-558 registers only assistant_plan.created; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.created
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime cmd.chat.plan.create after its actual one-current-slot admission. Reuse APR-001/002/005, APR-073/074, exact AssistantPlanRecord and first document revision under the direct or ledger-bound source owner. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1503 selects `Plans/event_authority_w3g/payloads/assistant_plan_created.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. Birth is version 1 with the selected legal strategy/backend. The retained thread has at most one unfinished Plan across both scopes. Explicit replacement first settles its predecessor cancellation; no two current slots. Creation does not build, create a NamedPlan or admit product planning.

**Replay, consumer and checkpoints.** SP-1503 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.created.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1503 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17646): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.created` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1503, ContractName:Plans/storage-plan.md#SP-1503

### APR-1504 - assistant_plan.exported: prepared event contract

```yaml
plan_unit_id: APR-1504
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.exported alone under deck-2 9.a A (DL-450); prepared
  without admission. Export records the exact version/hash and actual produced artifact. It changes neither the
  source revision nor Build control. Opening a print window, a failed PDF, cancellation and an unusable temporary
  window produce no exported success event (DL-259 FX-1).

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-559 registers only assistant_plan.exported; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.exported
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime cmd.chat.plan.export after the artifact/export owner returns its actual successful result. Reuse APR-003, PPROG-015..016, PDET-009..012 and the original artifact export receipt of the exact immutable revision. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1504 selects `Plans/event_authority_w3g/payloads/assistant_plan_exported.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. Export records the exact version/hash and actual produced artifact. It changes neither the source revision nor Build control. Opening a print window, a failed PDF, cancellation and an unusable temporary window produce no exported success event (DL-259 FX-1).

**Replay, consumer and checkpoints.** SP-1504 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.exported.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1504 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17646): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.exported` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1504, ContractName:Plans/storage-plan.md#SP-1504

### APR-1505 - assistant_plan.version_created: prepared event contract

```yaml
plan_unit_id: APR-1505
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.version_created alone under deck-2 9.a A (DL-450);
  prepared without admission. The same Plan gets version previous_version+1 and an exact parent revision/hash link.
  Approved prior bytes, Plan/thread/Project/creation identity, strategy and backend remain immutable. Building work
  first reaches its owner safe stop; pending exact-version schedules are invalidated through Scheduling without
  retargeting.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-561 registers only assistant_plan.version_created; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.version_created
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime cmd.chat.plan.request_revision after agent-mediated full revision commit. Reuse APR-004/005/073 and original immutable PlanDocumentRevision plus its exact parent/current-slot result. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1505 selects `Plans/event_authority_w3g/payloads/assistant_plan_version_created.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. The same Plan gets version previous_version+1 and an exact parent revision/hash link. Approved prior bytes, Plan/thread/Project/creation identity, strategy and backend remain immutable. Building work first reaches its owner safe stop; pending exact-version schedules are invalidated through Scheduling without retargeting.

**Replay, consumer and checkpoints.** SP-1505 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.version_created.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1505 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17646): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.version_created` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1505, ContractName:Plans/storage-plan.md#SP-1505

### APR-1506 - assistant_plan.wizard_handoff_created: prepared event contract

```yaml
plan_unit_id: APR-1506
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: |-
  Newly authored owner contract for assistant_plan.wizard_handoff_created alone under deck-2 9.a A
  (DL-450); prepared without admission. An explicit person-started exact-version handoff records the genuine Wizard
  intake identity. An application source requires explicit real-Project selection/conversion and fresh destination
  permission. Cancel leaves the source intact. Intake bypasses PRD Builder and starts no Orchestrator before Wizard
  approval and compilation.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-562 registers only assistant_plan.wizard_handoff_created; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.
gui_related: false
gui_classification_reason: Defines event data, custody and passive reads; existing visual owners retain presentation.
depends_on:
- CV-317
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- The complete original source satisfies the exact family transition and admission predicate.
- Retry returns the original result without a new effect; inspection never becomes action authority.
validation_surfaces:
- Plans/event_authority_w3g/oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_original_authority_or_replay_loss
reasoning_tier: high
context_scope: event_authority_w3g_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/event_authority_w3g
node_compile_hint:
  mode: event_contract_draft
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- W3G phase 1; deck-2 answer 9.a A (DL-450), 2026-11-05
- reports/event-authority-20261105/W3G.md
preserved_exact_tokens:
- assistant_plan.wizard_handoff_created
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** AssistantPlanRuntime records the successful PlanningWizard intake returned to explicit cmd.chat.plan.send_to_planning_wizard. Reuse APR-012, APR-074 and Planning_Wizard intake original handoff receipt with exact source Plan revision/hash and real destination Project. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

**Payload and scope.** CV-1506 selects `Plans/event_authority_w3g/payloads/assistant_plan_wizard_handoff_created.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. An explicit person-started exact-version handoff records the genuine Wizard intake identity. An application source requires explicit real-Project selection/conversion and fresh destination permission. Cancel leaves the source intact. Intake bypasses PRD Builder and starts no Orchestrator before Wizard approval and compilation.

**Replay, consumer and checkpoints.** SP-1506 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.assistant_plan.wizard_handoff_created.history.v1@1.0.0` is the sole newly authored family history reader for Assistant Chat Plan history and exact-version details. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1506 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17646): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1260` and the `assistant_plan.wizard_handoff_created` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. The phase-1 plan graded criterion 12 PARTIAL. The phase-2 executable fixtures and shared guard-isolation proof record a static PASS under ATS-1260. Native execution remains NOT_RUN.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1506, ContractName:Plans/storage-plan.md#SP-1506

## 4. Integration Surfaces

### Planning Wizard handoff and NamedPlan promotion

`Send To Planning Wizard` is the only route from an Assistant Plan into the full planning, Plan Compile, and Orchestrator flow. It is always explicit, always user-initiated, and it bypasses PRD Builder because the Assistant Plan is itself the intake specification.

The handoff payload preserves Plan identity, `version`, `content_hash`, the structured document ref, the Rich and Markdown refs, `backend`, the Deep Plan ledger session ref and scoped PlanUnit bundle ref when present, attachments, research refs, recorded decisions, assumptions, constraints, unanswered questions, thread and source-message refs, project/repository/worktree context, and the selected Wizard start options.

After intake, `Plans/Planning_Wizard.md` owns everything downstream: the `PlanningRun`, topics, topic agents, audits, the Final Plan Pack, approval, `ApprovedPlanPack`, Plan Compile, and Orchestrator navigation. Assistant Plan Runtime records the `planning_wizard_handoff_id` and stops. It never inherits Wizard state and never mirrors Wizard progress as a Plan control state.

A small Assistant Plan is not automatically a `NamedPlan`. `named_plan_id` stays null until an explicit durable action — an explicit save/promotion, or a Planning Wizard handoff that the Wizard binds to a Named Plan — creates or links one. When such a link exists, the Assistant Plan ID and version remain a child or source ref of the `NamedPlan`; the `NamedPlan` does not own Assistant Plan runtime, does not force Orchestrator, and does not become a shell around every chat Plan. File and artifact details may show the related `NamedPlan` only when such a link genuinely exists.

## 5. Validation And Acceptance

### Verification

Structural tests validate the closed strategy enumeration and every rejected `workflow`/`strategy` combination; the immutable `assistant_plan_id`, `thread_id`, `project_id`, `strategy`, and `backend`; the one-current invariant under concurrent create requests; version increment, `parent_version` lineage, and approved-revision immutability; the absence of `superseded` from every enumeration; the four-label Build control with no fifth state; build freeze completeness; build idempotency including replayed keys and same-key/different-binding rejection; PlanUnit bundle validation failure blocking To-Do creation; adherence classification-to-result binding; exact-version schedule binding and revision invalidation; handoff payload completeness; the typed error enumeration; command-disabled behavior before catalog registration; event-disabled behavior before EventRecord registration; and the legacy thoroughness and `superseded` migration maps including ambiguous-value disclosure.

Negative tests assert zero effects that this owner must never produce: a regular Plan build creates no ledger session, no PlanUnit, no PlanUnit index entry, no NodeSeed, no WorkNode, no Plan Compile record, and no Orchestrator admission; a Deep Plan build creates no global plan index mutation, no `Plans/**` modification, no NodeSeed, no WorkNode, no Plan Compile entry, no Orchestrator admission, and no governance seal; no build of any strategy emits a `PlanCompile`, `NodeSeed`, `WorkNode`, or Orchestrator event; no direct document mutation path exists from any GUI surface; and no automatic `NamedPlan` is created for a chat Plan.

GUI and behavior tests cover the six-choice submenu content; Rich Text default and the Markdown toggle over one revision; the absence of an editable caret; the `Revise` composer target chrome and the resulting `V+1`; the same Plan identity and immutable prior version; the one-current cancellation flow; `Build → Building… → Completed` and `Build/Building… → Canceled`; `Building…` persistence during paused, quota-wait, and window-wait with truthful secondary reason; duplicate Build returning the original run; the always-open Crew modal and atomic Crew start; `Build At` binding disclosure and the `Schedule needs update` notice; the Wizard handoff route; Markdown and PDF export of the exact version with receipt and download; adherence minor-extension child To-Do creation; material-divergence pause with a Revise prompt; constraint-conflict block; and linear compact history with no `Superseded` label and no Plan picker.

Proof discipline is explicit and layered. Packet consistency proves only that registers agree. Canonical specification proves only that owner docs, PlanUnits, commands, wiring, and schemas agree. Concept behavior proves only that the concept surface responds and renders. Native runtime proof requires Rust, Slint, services, adapters, and persistence executing these contracts. A lower level never certifies a higher one, a fixture-backed concept success is never recorded as native proof, and static validation is not runtime registration, persistence, GUI, migration, event, wiring, or buildability proof.

## 6. Plan-To-Node Readiness

No WorkNodes, NodeSeeds, executable queues, runtime dispatch, or implementation files are authorized by this document. An Assistant Plan reaches Plan Compile and the Orchestrator only through an explicit `Send To Planning Wizard` handoff, after which `Plans/Planning_Wizard.md` and `Plans/Plan_To_Node_Compilation.md` own readiness under their own contracts. Scoped Deep Plan PlanUnits created after Build approval carry `create_worknodes: false` and are never admitted into the global product PlanUnit index. Every command in this document remains `handler_unavailable` until the central catalog, Event Authority, storage registration, and production wiring close.

## 7. Deferred, Retired, Compatibility, And Non-Goals

### Migration

Existing Assistant Plan fixtures migrate to `AssistantPlanRecord` only when they are genuinely thread-scoped. Project-level `NamedPlan` records are never migrated into Assistant Plans, and a migration that would collapse a durable cross-surface Plan into a chat Plan must quarantine instead.

Legacy thoroughness values map explicitly:

```text
Light         -> Quick
Balanced      -> Standard
Comprehensive -> Thorough           when the record is a regular Plan
Comprehensive -> Deep Exhaustive    only when prior context proves deep-plan intent
```

An ambiguous `Comprehensive` value requires a compatibility disclosure on the migrated record, not a silent semantic widening to a deep strategy.

Legacy `superseded` Assistant Plans map to `canceled` for user-facing history, with the migration reason retained in migration metadata. The word `superseded` never resurfaces as a user-visible status, badge, or relationship.

The retired `cmd.chat.plan_thoroughness` command and its `Light|Balanced|Comprehensive` option set are replaced by `cmd.chat.plan.strategy.set`. Legacy IDs remain compatibility aliases only where one-to-one semantics are provable; where they are not, the legacy row is retired rather than aliased. A census of existing command IDs precedes adding any row.

Retired Chain Wizard Multi-Pass and old BrainStorm child-goal records become source lineage for this runtime and the collaborative runtime. They are not reactivated, and their child-Goal authority is replaced by `CollaborativeRun` plus a simple Goal where appropriate.

Migration receipts record alias mapping, accepted and quarantined records, before/after hashes, disclosed ambiguity, and unresolved residual risk. Migration never reruns PRD approval, Planning Wizard, Plan Compile, Goal, provider, source-control, sync, or backup work.

### Closed edge cases

- An explicit new-Plan request while the current Plan is merely proposed cancels it and creates a new one in the same admitted operation.
- If the current Plan is `Building…`, cancellation is requested immediately and new-Plan creation waits for a safe stop boundary. There is never a moment with two current Plans.
- The Build control remains `Building…` during quota wait, window wait, and manual pause. The explanation is secondary copy.
- `Completed` and `Canceled` are non-actionable on the primary control; Details and Export remain available through their own controls.
- A revision after a scheduled build invalidates the schedule. There is no automatic schedule retarget.
- A revision while `Building…` requires stopping the current execution; approved source cannot mutate beneath admitted work.
- A regular Plan may use a Goal only when the user explicitly requests it, and the Goal never changes the backend to Deep Plan.
- The Planning Wizard handoff never routes through PRD Builder.
- An Assistant Plan links to a `NamedPlan` only through an explicit durable promotion or handoff.
- Deleting a message or a Plan cannot purge a shared artifact still referenced by another message, Plan, Goal, workflow, evidence record, or hold.
- A BrainStorm process card remains in the transcript after the linked Plan is created and continues to open its own transcript and panel.
- A hard-constraint violation disqualifies a BrainStorm proposal regardless of votes, and unresolved dissent stays visible in the synthesized Plan.
- Export delivers the exact bound version and hash; a later revision does not retroactively change a delivered export.

## 8. Source Lineage And Governance

This document was compiled from the approved Puppet Master Assistant redesign packet `pm-assistant-implementation-2026-09-02-recovered`, whose captured conversation decisions are the controlling authority, followed by `Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md` and then older `Plans/**`. Registration is recorded in `Plans/00-plans-index.md` under the 2026-09-03 entry and routed in `Plans/Crosswalk.md`. Its command rows live in `Plans/UI_Command_Catalog.md` and `Plans/Commands_System.md`, its production-intent wiring rows in `Plans/Wiring_Matrix.production.json`, and its settings in `Plans/settings_inventory.json`. Generated governance -- shards, evidence, the PlanUnit index, and Spec Lock -- is refreshed by its owner scripts after live owner documents stabilize and is never hand-edited to make a gate pass.

## Additive Correction v4 — Question Budget, Progress, Failure, Details, And Build As Goal (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` to this owner. It is additive to
the implemented v2 branch: everything above remains in force except where a clause here
explicitly retires an earlier value. Where a number in this section disagrees with a number
earlier in this document, this section wins and the earlier value is retired, not aliased.

### QMAX-001..004 — The six question ceilings and the Grill Me extension

Question ceilings are per strategy, not per depth family. The factory values are:

```text
Plan   Quick                base  3    with Grill Me  28
Plan   Standard             base  6    with Grill Me  31
Plan   Thorough             base  8    with Grill Me  33
Deep   Thorough             base 10    with Grill Me  35
Deep   Exhaustive           base 15    with Grill Me  40
Deep   BrainStorm           base 20    with Grill Me  45
Grill Me extension          +25 (one value, applied to whichever strategy owns the run)
```

`effective_limit = base_limit + (grill_me_enabled ? grill_me_extension : 0)`. The six totals
above are derived, never stored as a second literal; a stored total that disagrees with the
arithmetic is a defect, not an override.

Retired by this section: the BrainStorm baseline of 15, the Grill Me extension of `+10`, the
implied `25` BrainStorm-with-Grill total, and the earlier statement that regular-strategy
ceilings exist only as unnamed Settings values. `Light`/`Balanced`/`Comprehensive` remain
retired as strategy names by section 7 and carry no budget of their own.

### QMAX-005..007 — What is counted, and when it is charged

The counted unit is one user-facing `QuestionItem` with a stable `question_item_id`. A
questionnaire card holding five items consumes five slots. A container render, a conversation
turn, a message, a round, a panel, a participant, and a retry consume nothing.

A `QuestionItem` is charged exactly once, at the moment its stable identity is **first durably
presented to the user**. Re-render, reconnect, host restart, provider retry, panel reopen,
thread switch, and scroll-back do not charge again, because the durable question record
already carries that identity. A model-proposed question that never reached the user is never
charged and is never persisted as asked.

### QMAX-006 — One counter per run, shared by every participant

Question admission for a Plan or Deep Plan run uses exactly one durable counter, keyed by the
planning run, not by participant, agent, specialist, pass, or card. BrainStorm question requesters
and the participant running Grill Me share that counter through the coordinator or questionnaire
host. The Wonderer never asks the user and never reads or writes the question counter (DL-218). The ceiling is
never multiplied by participant count and is never partitioned into per-agent pools.

For a Deep Plan run, `Plans/Planning_Ledger_System.md` owns the durable question record and its
single-registry guarantee. This document owns the arithmetic and the admission decision.

The durable question records that back this counter are mapped per backend, and the budget names
in this section never collapse into one type. For a Deep Plan run they are the ledger session
question records inside `DeepPlanLedgerSession` (`pm.assistant_plan.deep_ledger_session.v1`); a
BrainStorm run, and a Crew or Chat Room with Grill Me on, record the shared participant frontier
and research-routed set in one `QuestionBank` (`pm.brainstorm.question_bank.v1`, owned by
`Plans/Collaborative_Workflows.md` sections 8.4, 9.3 and 12), keyed by `collaboration_run_id`.
Legacy `brainstorm_run_id` denotes the same BrainStorm bank. Crew and Chat Room have
`baseline_limit` 0, with the configured extension as their whole maximum. Their charge point
is QMAX-005..007 and their typed exhaustion is QMAX-014..015; no separate counter is added
(DL-218). For a Crew or Chat Room, QMAX-005..007 and QMAX-014..015 apply to its QuestionBank
directly. QMAX-001..004's strategy table, QMAX-008 and the QMAX-016 projection remain Plan and
Deep Plan only. Its bank opens when Grill Me is first turned on; earlier ordinary needs-you
prompts are not charged to it. For a regular
Plan run, which creates no ledger session, they are the durably admitted `QuestionnaireEnvelope`
question and answer records of the existing questionnaire host owned by
`Plans/assistant-chat-design.md`; opening a ledger session for a regular Plan remains an
owner-boundary violation. `PlanningQuestionBudgetProjection`
(`pm.assistant_plan.question_budget_projection.v1`, QMAX-016) is the derived projection rebuilt
from the Plan and Deep Plan durable records, and `pm.assistant_plan.question_budget_policy.v2` is the policy
record whose seven factory values are the registered Settings rows (QMAX-018). Physical storage
registration for every record named here follows the boundary in section 3: no writer is
admitted until central Storage and Contracts adjudication closes.

### QMAX-008 — Revisions keep the counter; a new Plan gets a new one

The counter's identity is the planning run for one `assistant_plan_id`, not the Plan version.
`V2` and `V3` revisions of the same Plan continue the same count. A genuinely new Plan identity
starts at zero. Plan version is never used as counter identity.

### QMAX-009..010 — Toggling Grill Me mid-run

Enabling Grill Me after questions have been asked raises `effective_limit` by the extension and
leaves `questions_asked` untouched; `questions_remaining` increases by exactly the extension.
No second Grill-only counter exists.

Disabling Grill Me during an allowed reconfiguration deletes no answers and lowers no count. If
`questions_asked` already exceeds `base_limit`, that is valid history, not corruption: no new
question is admitted, and the existing question and answer records remain intact and readable.

### QMAX-011..013 — Reuse, research, and stopping early

Before a question is admitted it is deduplicated against prior answers in the same thread and
against imported planning context. A semantically equivalent already-resolved question does not
consume a slot; it resolves from the existing answer and increments `reused_answer_count`.

A fact resolvable through admitted files, tools, repository inspection, or external research is
assigned as research work rather than asked. Research-resolved facts increment
`research_resolved_count` and never `questions_asked`.

The ceiling is a maximum, not a target. Planning stops asking as soon as sufficient decisions
exist, and a run that synthesises after two questions under a ceiling of twenty is correct
behaviour, not an under-run.

### QMAX-014..015 — Exhaustion is typed, and it does not fail the run

Attempting to admit a question when `questions_remaining` is zero returns typed
`question_budget_exhausted`. No extra `QuestionItem` is persisted, the planning run does not
fail, and synthesis continues. With Grill Me on, that continuation first shows What we agreed and
waits for Confirm before writing or revising the Plan (APR-072, DL-218).

Exhaustion preserves unresolved questions in the Plan document as visible open items. Build is
disabled **only** when an unresolved item carries an explicit `build_blocker: true`
classification. `questions_remaining == 0` on its own never disables Build.

### QMAX-016 — `PlanningQuestionBudgetProjection`

```text
pm.assistant_plan.question_budget_projection.v1
  workflow_id                the planning run this counter belongs to
  strategy                   quick|standard|thorough|deep_thorough|deep_exhaustive|brainstorm
  base_limit                 3|6|8|10|15|20 from Settings
  grill_me_enabled           boolean
  grill_me_extension         25 from Settings
  effective_limit            base_limit + (grill_me_enabled ? grill_me_extension : 0)
  questions_asked            durable charged count
  questions_remaining        max(0, effective_limit - questions_asked)
  reused_answer_count        resolved from prior answers instead of asked
  research_resolved_count    resolved by research instead of asked
  exhausted                  questions_remaining == 0
```

The projection is rebuilt from durable question records, never from the cards currently
visible. It survives restart and must equal the durable truth after one.

The policy record is `pm.assistant_plan.question_budget_policy.v2` and carries
`policy_version`, `plan_limits`, `deep_plan_limits`, and `grill_me_extension`.

### PPROG-001..003 — `PlanProgressProjection` and its sole projector

```text
pm.assistant_plan.progress_projection.v1
  project_id, thread_id, assistant_plan_id
  plan_version, plan_hash        the exact approved bytes this projection describes
  plan_run_id                    the run being observed
  projection_revision            monotonic per (plan, run)
  currentness_hash               inputs digest; a mismatch means stale
  generated_at
  step_states[]                  see PPROG-004
```

A projection is joined by these keys only. Title equality, list position, heading text, and
"the card that currently has focus" are never join keys.

`AssistantPlanProgressProjector` is the sole status authority. It derives every step state from
`ToDoController` state, admitted work records, Plan-step mappings, Plan adherence records, and —
for a Deep Plan only — scoped PlanUnits. Model prose cannot write canonical progress, and no
GUI-local progress engine may compute a competing status.

Plan steps carry stable `plan_step_id` values that are independent of heading text. Each step
maps to zero or more current To-Dos and, for Deep Plan only, to scoped PlanUnits. Renaming
display prose does not orphan a mapping.

### PPROG-004..008 — Step states and their derivation

Leaf step states are exactly `pending`, `in_progress`, `completed`, `blocked`, `skipped`. A
parent or aggregate step may additionally be `mixed`. There is no `verifying`, no `replanned`,
no `superseded`, and no fabricated percentage.

Several steps may be `in_progress` at once, and steps may complete out of display order when
dependencies allow. The projection reports that truth; it never collapses concurrency into one
active step for presentation.

`completed` on a step requires every required mapped leaf to be `completed` or explicitly and
validly `skipped`. One successful tool call never completes a step, and a parent is derived
rather than declared.

`blocked` applies only when required mapped work carries a genuine blocker, and the state
records the owning condition. Work that is merely waiting on a dependency stays `pending`.

Each step state may carry `todo_ids`, `planunit_ids`, `active_work_refs`, `evidence_refs`,
`deviation_kind`, and `updated_at`. Raw evidence is reachable from Details, never inlined into
the compact card.

### PPROG-009..011 — Rich Text, Markdown, and the compact summary

Rich Text renders a subtle status marker beside each step. It does not strike through, rewrite,
reorder, or re-wrap approved Plan prose, and a status change animates without changing one byte
of the document.

Markdown stays read-only and shows status in a separate gutter or adjacent rail keyed to stable
block IDs. No checkbox, no `[x]`, and no status word is injected into the Markdown serialisation;
Markdown export of a Plan under execution is byte-identical to the same version at rest.

The Plan card may show a compact To-Do completion summary. The Build control remains the sole
display of Build/Building…/Completed/Canceled, and once the current projection has arrived the
two never disagree. No second Plan lifecycle chip exists.

### PPROG-012..014 — Staleness, restart, and late events

When the projection is delayed or `currentness_hash` no longer matches its inputs, the surface
discloses `Updating progress…` or an explicit stale marker. Old data is never presented as
current, and a stale projection cannot enable a mutation control.

After restart the projector rebuilds from durable To-Dos, work bindings, Plan-step mappings,
scoped PlanUnits, and adherence records. A view cache is never the authority, and the
reconstructed projection must equal pre-restart durable truth.

A late work or To-Do event is rejected unless thread, Plan version and hash, PlanRun epoch,
To-Do revision, and work binding are all still current. Timestamp ordering alone never admits
an event.

### PPROG-015..016, CDRY-005 — Export separates the Plan from its execution

Plan document export contains the approved document only. Live execution state is never written
into it, and exporting never alters `plan_hash`.

An execution report is a separate versioned artifact
(`pm.assistant_plan.execution_report.v1`) carrying To-Dos, step states, deviations, evidence,
attempts, and a completion summary, keyed to the exact `plan_version`, `plan_hash`, and
`plan_run_id`, and stating its own currentness. It is never presented as the approved Plan.

Both use `cmd.chat.plan.export` with `content_kind: plan_document | execution_report` alongside
the existing format discriminator. No peer export command is minted.

### PPROG-017, PDET-001..003 — Details, and the two truthful backends

Plan Details show Plan identity, version and hash, backend, creation and revision sources,
source messages, attachments, research, exports, run history, and currentness, all through
shared route and artifact identities rather than a duplicated metadata copy.

A **Regular Plan** states `Direct planning` and `No ledger, no PlanUnits` explicitly. It never
claims a guardrail it did not use.

A **Deep Plan** additionally shows ledger summary and currentness, scoped PlanUnit count and
validation state, and the PlanUnit-to-To-Do mapping. Scoped PlanUnits remain hidden by default
and inspectable in Details; they never appear as To-Do items and never become an Activity
domain. A Deep Plan that fell back to direct planning discloses that fallback rather than
implying a ledger.

### PDET-004..008 — One document tree, immutable revisions, frozen embeds

Each Plan version is one immutable shared Runtime Artifact revision referenced by the thread.
Rich Text and Markdown resolve the same structured revision; there are never two independently
editable bodies.

The structured tree owns stable block and step IDs, and both projections are deterministic
round trips over typed blocks, code, tables, Mermaid, and artifact references. Direct user
editing is not available in either projection.

Assistant Plans stay thread-scoped. They are not written into the project automatically and are
not promoted to a `NamedPlan` unless the user explicitly promotes or hands off through the
Planning Wizard, which may then bind `named_plan_id`.

Deleting or hiding a thread card never purges a Plan artifact still referenced by a Wizard,
Goal, Crew, Review, Usage record, export, or another artifact. Retention follows shared
reachability and hold rules; card visibility is not deletion authority.

`PlanArtifactEmbed` (`pm.assistant_plan.artifact_embed.v1`) freezes `block_id`, `artifact_id`,
`artifact_version`, `renderer_kind`, `display`, `caption`, `text_summary`, `static_fallback_ref`,
and `source_ref` at approval. A later change to that artifact does not change an approved Plan,
and no embed resolves "latest" at render time.

### PDET-009..012 — Renderers, sandbox, PDF, and unavailability

Supported blocks are Mermaid, graphs, charts, images, diagrams, tables, code, checklists, video,
interactive artifacts, and any future registered renderer kind. Every one goes through the
shared artifact renderer; the Plan never carries a private per-type renderer.

Interactive content runs only in the shared sandbox with renderer capability and origin checked.
Markdown-embedded HTML is never treated as trusted application UI and arbitrary script is not
executed.

PDF export renders video and interactive blocks through their `static_fallback_ref` with the
caption and a stable artifact reference. PDF never silently drops a supported block and never
implies that interactivity survived.

A missing, stale, denied, or unsupported embed renders an explicit unavailable block naming the
reason, with Details and a repair or re-export route. Content is never omitted silently and one
artifact version is never substituted for another.

### PFAIL-001..002 — Four labels, and where trouble is told

The primary Build control has exactly four labels. While a Plan is unfinished it reads
`Building…` — including when the run is paused, waiting on an execution window, waiting on a
Usage reset, holding a failed attempt, requiring attention, or requiring recovery. Only final
success or cancellation changes the label, to `Completed` or `Canceled`. `Failed` is not a
fourth terminal label.

Nonterminal trouble is secondary truth beside the control: `Paused`, `Waiting for Usage`,
`Outside execution window`, `Needs attention`, `Build failed`, `Recovery required`. The exact
owner reason and the allowed actions are visible. A generic `Working` label that hides a failure
is prohibited. On the Plan card's schedule line, every one of these states the line shows leads
with its token (for example `Outside execution window` · continues Mon 10 PM); the line sits
beside the Build control and never replaces `Building…` (APR-071).

```text
pm.assistant_plan.execution_attention_projection.v1
  plan_run_id, condition_kind, reason, allowed_action_ids, currentness_hash
```

### PFAIL-003..009 — Attempts, recovery, cancellation, completion, restart

A failed attempt never marks the Plan `Completed` and never silently starts a duplicate
`PlanRun`. Retry creates a new attempt under the current run unless owner policy explicitly
creates a new run, and completed side effects are not replayed.

Where recovery is possible, Resume and Retry use the existing recovery and currentness owners
and preserve Plan and To-Do identity; recovered work continues from durable state rather than
resetting the control to `Build`.

Where no safe recovery exists, the Plan stays unfinished at `Needs attention` until the user
cancels, revises after a safe stop, or resolves the owner condition. Completion is never
fabricated and the run is never auto-cancelled.

Cancel fences the active `PlanRun` and every attempt, sets the control to `Canceled`, and
prevents late callbacks and automatic resume. No post-cancel event changes status, and no quota
or window timer can resume it.

`Completed` requires the Plan completion predicate, the required To-Dos, admitted work, and —
when present — scoped PlanUnits all to be resolved. A provider's final response is a proposal,
never the completion.

Revising while `Building…` requires a safe stop or cancel boundary. Revise is disabled or routed
through "stop current work"; approved bytes never mutate under in-flight work and a Plan version
is never hot-swapped beneath a run.

Restart and reconnect restore `Building…` plus the exact secondary reason and allowed actions
from owner state. No transient false `Build` or `Completed` appears, and status is never
inferred from the last visible message.

### PFAIL-010, PSCHED-005 — Immediate build invalidates the pending schedule

Starting Build Now for a Plan version atomically invalidates any pending exact-version build
schedule for that same version before admitting the run, and the immediate build returns a
schedule-invalidation receipt. A later timer delivery for the invalidated schedule admits
nothing.

### PGOAL-001..002, MODAL-013..014, CDRY-004 — Build as Goal is exposed, and mints no command

`Build as Goal` appears in the Plan secondary/overflow action menu and is reachable by explicit
natural-language request. The primary control stays `Build`; no second large button is added.

It reuses `cmd.chat.plan.build` with `execution_topology: goal_driven`. `cmd.chat.plan.build_as_goal`
is not registered. `cmd.chat.plan.build_with_crew` keeps its specialised atomic contract and is
not decomposed into a collaboration start plus a separate build (`MODAL-013`):
`PlanRun` and `CrewRun` commit together or neither commits, so the two never race.
It freezes Plan version and hash at Start and refuses a Plan that changed while its
modal was open, sending the user back to reopen against the new version
(`MODAL-014`). `Plans/Collaborative_Workflows.md` owns the modal side of both.

### PGOAL-003..006 — Atomic binding, reuse, and what it must not create

Admission atomically creates or binds exactly one simple Goal, one `PlanRun`, and one
`GoalPlanBinding` for the exact `assistant_plan_id`, `plan_version`, and `plan_hash`. All three
records commit or none do; an active Goal without its `PlanRun`, or the reverse, is a defect.

```text
pm.goal.plan_binding.v1
  goal_id, assistant_plan_id, plan_version, plan_hash, plan_run_id,
  todo_list_ref, planunit_bundle_ref
```

`todo_list_ref` and `planunit_bundle_ref` reference the existing thread To-Do list and the
existing Deep Plan scoped PlanUnit bundle by identity. Neither is duplicated, and identity
equality is the proof of reuse.

The Goal objective refers to completing the exact approved Plan version. The Plan is bound as
hidden lineage, not copied into the objective and not decomposed into Goal phases.

Goal-driven Plan execution does not enter the Orchestrator and creates no phases, tranches,
child Goals, or Goal-specific budgets. It uses the same simple host continuation as every other
internal Goal.

### PGOAL-007..010 — Lifecycle coupling and conflict

Goal `Pause`/`Resume` control the bound `PlanRun` at shared safe boundaries. The Plan control
stays `Building…` and the pause state and reason appear as secondary truth; the control never
returns to `Build`.

Goal `Cancel` stops the bound run, sets the Plan control to `Canceled`, invalidates
run-specific schedules and quota consent, and fences callbacks. Unrelated scheduled messages in
the same thread are untouched, and no window or reset resumes the cancelled work.

Successful Plan completion completes the bound Goal exactly once and records the completion
lineage. Replay of the completion effect is idempotent.

Editing a Goal never edits the approved Plan. A material Goal/Plan conflict stops new mutation
admission and returns the Plan to `Revise` after a safe stop, showing the conflict rather than
silently conforming either object to the other.

### PGOAL-011..015 — Preconditions, idempotency, scope, and links

Before commit, Build as Goal validates the current Plan version and hash, project and worktree,
permissions, provider route, and the absence of an existing active run for that Plan. Stale or
duplicate requests fail closed; the binding is never made from current UI focus.

Repeated clicks or network retries carrying the same idempotency binding return the original
Goal and `PlanRun` result. Exactly one Goal and one run exist afterwards.

Build as Goal is available for both Regular and Deep Plans without changing either planning
backend: a Regular Plan stays no-ledger and no-PlanUnits, and a Deep Plan retains its scoped
ones. Choosing a Goal never upgrades a Regular Plan into a Deep Plan.

Goal Activity links to the bound Plan and Plan Details links back to the Goal, both through
route and open identities. No Goal thread card is created and the objective text is not
duplicated as a Plan card section.

A **scheduled** goal-driven build freezes `execution_topology: goal_driven` at schedule commit
and creates the Goal only when the scheduled dispatch is admitted. While only a future schedule
exists, no active Goal exists.

### PART-015, WONV-005 — Unresolved decisions inside the Plan

A material choice left unresolved by a collaborative run is recorded in the Plan as an explicit
disagreement or open decision. Build is disabled only when that choice carries
`build_blocker: true`. Non-blocking dissent stays visible and does not block the Plan.

A Wonderer lead reaches the Plan only after it has been researched, decided by the user, or
explicitly retained as an unresolved hypothesis. An accepted factual or architectural claim
cites its convergent evidence path; fertility alone is never promoted to truth.

### PPROG-018, CDRY-002 — Progress has no mutation command

Progress projection changes are owner events and internal projector updates. No user command and
no model tool sets Plan progress; `cmd.chat.plan.progress.set` is not registered, and the
internal recompute is `internal.plan_progress.recompute`.

## Working Notebook Plan Identity Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Fresh context-window continuation never changes approved Plan identity: a reconstructed window rebinds the exact `assistant_plan_id`, `plan_version`, and `approved_hash` that were current, from owner state — never from a note, capsule, or summary. Notebook research may assist ongoing planning work, but notes cannot substitute for accepted planning atoms, required Deep Plan ledger turn commits, or Build approval, and a regular Plan never implicitly acquires a Deep Plan ledger session because a notebook referenced one.

```yaml
plan_unit_id: APR-013
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  A fresh context window rebinds the exact approved plan_id, plan_version, and content hash from owner
  state; notes and capsules cannot select a different approved Plan revision. Notebook content never
  substitutes for accepted planning atoms, required ledger turn commits, or Build approval, and a regular
  Plan never implicitly gains a Deep Plan ledger session through a notebook reference. Application
  Plan/thread/Computer context uses the same exact-version, notebook/artifact/To-Do/question/progress
  owners and typed refusals under APR-073/074; no focused Project fallback or new UI/control/store is
  permitted.
gui_related: false
gui_classification_reason: Plan identity binding is runtime behavior, not GUI work.
depends_on: [APR-012, PP-087]
unblocks: []
acceptance_criteria:
  - A new window cannot select a different approved Plan revision than owner state holds.
  - Regular Plan does not acquire a Deep Plan ledger implicitly.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: plan_identity_drift
reasoning_tier: high
context_scope: plan_runtime
implementation_surfaces: [Plans/Assistant_Plan_Runtime.md, Plans/Prompt_Pipeline.md, Plans/Planning_Ledger_System.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_packet:PM-WNC-2026-09-05-v1:WNC-I04"
  - "source_packet:PM-WNC-2026-09-05-v1:WNC-A42"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens: ["approved_version", "approved_hash", "exact current Plan revision"]
negative_constraints:
  - Do not rebind Plan identity from notebook or capsule content.
owner_hints: [Plans/Assistant_Plan_Runtime.md, Plans/Prompt_Pipeline.md]
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Planning_Ledger_System.md

## Cumulative v3 Plan Tab Navigation and Schedule Invalidation Specification (2026-09-07)

This section incorporates the cumulative Plan tab editor navigation, full surface control parity,
and schedule invalidation semantics in accordance with APR-019, APR-036, APR-037, APR-038, and
APR-066.

### 16. Plan Tab Navigation, Deduplication, and Control Parity (APR-036, APR-037)

Amended 2026-10-22 (DL-232): for Home, the left editor tab bar below means the plan-kind tab chosen by F3-634 and ACD-500. It reveals the exact revision wherever already open and expands a collapsed host panel. The old 480 px editor split and 360 px chat minimum below are superseded for Home by F3-635/F3-636/F3-637 and their panel fit and narrow rules; no plan action resizes the fixed chat column or creates a private editor pane.

- **Left Editor Plan Tab Navigation:** Activating a plan via title click, "Details" link, "Expand",
  or "Open plan" in the transcript opens or activates the plan in the left editor tab bar. Every "Open plan"
  button is `cmd.chat.plan.open_version` with the version its surface names: while that version is the Plan's
  version it opens this tab, and once a later version exists it opens that version's retained read-only
  document (DL-157).
- **Tab Deduplication:** If the plan tab is already open in the editor tab bar, the existing tab is
  focused and brought to the front. Duplicate editor tabs for the same `assistant_plan_id` are
  strictly prohibited.
- **Full Control Parity:** The left editor plan tab exposes the identical set of owner-backed plan
  controls present on the transcript Plan card:
  1. *Rich Text / Markdown toggle* (defaulting to Rich Text view).
  2. *Primary status control:* Build / Building… / Completed / Canceled.
  3. *Action triggers:* Build With Crew, Build At (schedule), Revise, Send To Planning Wizard,
     Export, Cancel, and Open To-Dos.
- **Responsive Split Resizing (APR-038, APR-066):** Explicitly opening a plan automatically expands
  the editor pane to a readable width (minimum 480 px) if the split was previously collapsed to zero.
  Subsequent user resizing of the editor-to-chat divider preserves a minimum functional width for the
  chat canvas (minimum 360 px), preventing chat controls or the composer from collapsing into the
  resize handle dead zone. DL-138 confirms 360 px as the minimum, superseding the older 320 px chat minimum.

### 17. Plan Schedule Invalidation and Immediate Build Precedence (APR-019)

- **Cancellation Invalidation:** Explicitly canceling a pending scheduled plan build immediately
  invalidates the registered timer or cron job in the scheduler. A canceled schedule is fenced and
  will not dispatch under any condition.
- **Immediate Build Precedence:** Triggering "Build" (immediate execution) on a plan that currently
  has a future build scheduled automatically invalidates and removes that specific pending scheduled
  action before admitting the active run. Unrelated schedules across other plans or messages remain
  untouched.
- **Version Rebinding:** Revisions to a plan invalidate pending schedules bound to the prior
  unapproved version, requiring explicit re-scheduling against the approved new version hash.

```yaml
plan_unit_id: APR-014
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Clicking a plan title, Details, Expand, or Open plan in the transcript opens or focuses the plan in the
  left editor tab bar with tab deduplication; an Open plan button is cmd.chat.plan.open_version with the
  version its surface names, which opens that version's retained read-only document instead once a later
  version exists (DL-157). The left plan tab exposes complete owner-backed control parity with the
  transcript Plan card (Rich/Markdown toggle, Build, Build With Crew, Build At, Revise, Send To Planning
  Wizard, Export, Cancel, Open To-Dos). Opening a plan expands collapsed splits to readable width, and
  split resizing preserves a minimum 360 px chat canvas width (DL-138), superseding the older 320 px chat
  minimum. Amended 2026-10-22 (DL-232): for Home the plan tab is the universal panel chosen by F3-634 and
  ACD-500, keyed by exact revision, revealing its existing tab and expanding its host panel if collapsed.
  The old 480 px editor split and 360 px chat minimum are superseded for Home by F3-635, F3-636 and
  F3-637; no plan action resizes the chat or creates a private editor pane. Application
  Plan/thread/Computer context uses the same exact-version, notebook/artifact/To-Do/question/progress
  owners and typed refusals under APR-073/074; no focused Project fallback or new UI/control/store is
  permitted.
gui_related: true
gui_classification_reason: Governs left editor plan tab navigation, control parity, and responsive editor/chat split geometry.
depends_on: [APR-013]
unblocks: [APR-015]
acceptance_criteria:
  - Plan navigation actions focus the existing tab if already open, preventing tab duplication.
  - Left plan tab provides all plan card controls backed by the canonical plan runtime.
  - Opening a plan reveals its readable host; for Home, F3-634/F3-635/F3-636/F3-637 govern fit and narrow behavior, superseding the old 360 px chat split minimum.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: tab_duplication_or_control_disparity
reasoning_tier: standard
context_scope: plan_editor_tab
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: plan_tab_specification
  create_worknodes: false
source_lineage:
  - "APR-036"
  - "APR-037"
  - "APR-038"
  - "APR-066"
  - "Plans/Decision_Log.md#DL-138"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "plan tab"
  - "deduplication"
  - "360 px"
  - "DL-138"
  - "Build With Crew"
negative_constraints:
  - Do not create duplicate editor tabs for the same plan.
  - Do not omit primary plan controls from the left editor tab.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/FinalGUISpec.md

```yaml
plan_unit_id: APR-015
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Canceling a scheduled plan build invalidates the scheduled action and prevents dispatch. Triggering an
  immediate Build on a scheduled plan automatically invalidates its pending schedule without affecting
  unrelated schedules. Plan revisions invalidate schedules bound to earlier plan version hashes.
  Application Plan/thread/Computer context uses the same exact-version,
  notebook/artifact/To-Do/question/progress owners and typed refusals under APR-073/074; no focused
  Project fallback or new UI/control/store is permitted.
gui_related: false
gui_classification_reason: Governs schedule invalidation, execution precedence, and version binding in plan runtime.
depends_on: [APR-014]
unblocks: []
acceptance_criteria:
  - Canceled schedules are fenced and do not dispatch.
  - Immediate Build invalidates the corresponding pending schedule.
  - Version revisions invalidate schedules bound to older version hashes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: schedule_invalidation_failure_or_duplicate_dispatch
reasoning_tier: high
context_scope: plan_scheduling_lifecycle
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: plan_schedule_specification
  create_worknodes: false
source_lineage:
  - "APR-019"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "immediate Build"
  - "schedule invalidation"
  - "version hash"
negative_constraints:
  - Do not dispatch a canceled plan schedule.
  - Do not leave an orphaned pending schedule when immediate Build is triggered.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Scheduling_and_Quota_Resume.md
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Scheduling_and_Quota_Resume.md

### APR-016 - Original Goal Plan binding participation

```yaml
plan_unit_id: APR-016
unit_type: schema_contract
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  The original build-as-Goal transaction jointly publishes the exact seven-field GoalPlanBinding,
  Goal/PlanRun association and GRS-074 binding origin/revision/control through its actual owners. All Plan
  binding changes participate in the exhaustive writer domain. Current association truth and original Plan
  cancellation effects remain separately owned; a no-Plan association never waives independently required
  Workflow safe-stop work. Application build-as-Goal selects a complete scope-aware sibling of the joint
  Goal/PlanRun/association publication, with real thread/Computer and null Project. Original Project
  GoalPlanBinding/source/writer domains remain exact. N25 linked destination birth cannot transplant
  existing Goal/Plan association or completion authority.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- APR-001
- APR-007
- APR-015
- GRS-074
- SP-305
unblocks: []
acceptance_criteria:
- Genuine original Plan build publication jointly commits exact GoalPlanBinding and original association authority;
  a later capture cannot repair missing participation.
- All original Plan association writers and current readers participate in complete writer-domain/Stop/cancellation
  fencing.
- Missing binding control, a null active_run_ref or an empty supplied Plan list cannot establish no bound work.
- APR-017 and SQR-011 supply the original PlanRun/Plan/schedule/quota source contracts; GRS-076 and SIR-051
  bind their exact C-source/assignment/publication profile. All existing PGOAL and actual native admission
  obligations remain mandatory.
- No unrelated message schedule, peer build route, new Workflow policy or certification claim is introduced.
validation_surfaces:
- Plans/goal_cancel_command_custody.schema.json
- Plans/goal_execution_binding_custody.schema.json
- Plans/goal_cancel_schema_resources.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: apr-016_original_cancel_contract
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-039"
  - "Plans/Decision_Log.md#DL-045"
  - "Plans/Decision_Log.md#DL-047"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
- No fifth Goal state, objective/body revision mutation, child/tool settlement list, new command or peer handler.
- No raw Goal content in indefinite audit, new retention limit, silent codec substitution or fabricated original
  receipt.
- No native execution proof, full event-depth verdict, WorkNode/readiness admission or governance seal.
```

The original PGOAL Goal/PlanRun/binding birth joins GRS-074/SP-305 through the existing actual Plan build issuer, Goal body/Stop owner and Storage transaction. `StorageGoalPlanBinding` stores the exact existing seven-field GoalPlanBinding under `goal_plan_binding.v1:G:k(plan_run_id)`; its full original plan/run/Goal/revision identities and original origin must agree. A later copy, caller-built tuple, independently callable peer build service or live cache does not establish original participation. Every original Plan association creator/changer/detacher, pending resolver, migration/restore/deletion participant enrolls in the current exhaustive writer domain and respects complete Goal/Stop/control/cancellation fences.

PGOAL-007 through PGOAL-010 retain all original bound-run effects: cancel the actual bound PlanRun, set the Plan control to Canceled, invalidate only that execution's schedules and quota consent, fence late callbacks, and preserve unrelated scheduled messages. SP-305 supplies original association selection; it does not supply the remaining exact original PlanRun/Plan/schedule/quota expected-state CAS, durable settlement and invalidation query/result adapters. Until those source contracts are actually bound, that variant is unavailable before C-stop. The minimal Goal cancellation receipt or v3 event proves none of those independently owned settlements. Likewise no AssistantPlan binding is not evidence of absent Workflow association or permission to discard its ordinary in-flight run/tool obligations.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-073, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/Contracts_V0.md#CV-347, ContractName:Plans/storage-plan.md#SP-305

### APR-017 - Original bound Plan cancellation effects and retained reads

The original Assistant Plan and Scheduling owners supply the bound cancellation source profile through `Plans/assistant_plan_cancel_custody.schema.json` and `Plans/assistant_plan_cancel_contracts/methods.json`. CV-348 owns the complete typed preparation and codec domains; SP-306 owns physical custody; SQR-011 owns exact execution selection; GRS-076 and SIR-051 join original Goal cancellation. The method suffixes in the canonical map are exact technical identities, not the schema resource version.

Assistant_Plan_Runtime owns AssistantPlanRecord, PlanRun, expected-state cancellation and durable Build control. Scheduling_and_Quota_Resume owns ExecutionSchedule, QuotaResumeConsent, server timers, shared eligibility and exact execution-scoped invalidation. ToDoController remains the sole To-Do writer; Plan cancellation adds no To-Do status and never bulk-completes, skips or rewrites the list. The full existing owners remain authoritative for all other operations.

Plans/assistant_plan_cancel_custody.schema.json declares closed full native records using every identified owner field for these four record roles. These closed schemas materialize the complete original native records, not summaries used instead of them. Native additions such as source_revision and original origin are in Storage wrappers; plan_run_epoch binds the already-required PlanRun epoch, not a new lifecycle. goal_ref binds the already-named Goal reference. named_plan_id preserves the owner-defined nullable promotion link. ExecutionSchedule.dst_policy binds the owner's explicitly stored DST policy; the known named policy is preserve_local_wall_clock. Unknown policy semantics are not guessed or silently normalized. The exact canonical field map is Plans/assistant_plan_cancel_contracts/owner-field-map.json.

The four logical state enums are unchanged: Plan control build/building/completed/canceled; PlanRun running/paused/waiting_quota/waiting_window/blocked/completed/cancelled/failed; schedule active/paused/cancelled/completed/invalidated; quota uses its original enabled boolean, no invented state. Result transport status committed is a technical committed-result discriminator, not a fifth Plan control or new PlanRun state. Scope, strategy/backend, version/hash, approved document and To-Do/runtime/permission/project bindings retain their exact owner meanings.

Fresh native original writers create the declared whole records under the original Plan or Scheduling owner and simultaneously create SourceOrigin. Original scope/owner/currentness/permission/source custody is held by the actual native operation, never inferred from schema validation or supplied origin. Every later original writer preserves the full schema and updates the same authoritative source; no duplicate cancellation-owned Plan database or scheduling service exists. A real preexisting native record with additional/unknown fields, a different epoch representation or different full carrier must be adjudicated/migrated by its owner before this source profile may read or write it. It is never trimmed into this schema and called original.

#### Original coupled effects

C-stop remains the genuine existing Goal/host Stop operation and cancellation receipt. Do not reissue Stop, reset its epoch, fake a new cancellation or undo a genuine earlier Stop on later failure. The CancellationLink binds the actual source audit, cancellation receipt, Stop receipt/epoch and separately owned original scope selection. A typed link supplies joins; it is not the native lease or owner authority.

The Goal handler calls the original Assistant Plan cancellation owner internally for this bound effect. It does not spoof plan_card, register a new public command or synthesize a user PlanCancelRequest. handlers::assistant_plan::plan_cancel remains the canonical declared public handler; native wiring evidence remains NOT_RUN. BoundCancelRequest is a narrow internal owner integration interface, retaining the genuine original GoalCancelRequest ref/hash and exact expected-state selection. This fully typed internal cancellation operation is caused by that actual Goal command; it does not depend on inventing active_run_disposition alternatives for the separate general public Plan command.

At the original safe-stop boundary, the actual Plan owner quiesces in-flight mutation using its existing safe-stop/recovery semantics. All attempts and callback consumers are already fenced by the real current Stop. Waiting is waiting_for_safe_stop under the existing owner result; it is not terminal Plan cancellation. Unknown external effects remain with their original reconciliation owner and cannot be counted as safely stopped from a matching receipt hash.

Once the genuine original safe-stop condition is established, a single original native transaction enlists Assistant Plan and Scheduling owners and Storage. It CASes every complete selected native source/wrapper, source revision, original correlation/currentness, current Stop/permission/owner and scheduler complete-set predicate. Under that final fence it performs exactly these native changes:

* PlanRun.state becomes cancelled and plan_run_epoch advances by one. Every other PlanRun record field is preserved exactly, including To-Do revision, runtime/permission/project snapshots, goal_ref, optional schedule_ref, frozen version/hash and identity.
* AssistantPlanRecord.control_state becomes canceled. All other record fields are unchanged; neither approved bytes/version/hash nor current document version/strategy/backend/NamedPlan binding changes.
* Every selected active or paused ExecutionSchedule becomes invalidated, its existing revision advances by one, and invalidated_reason is the original owner cancellation reason identifying this execution. Other fields, exact target/version/hash, local time/timezone/DST and policy are unchanged. Already cancelled/completed/invalidated schedules remain whole-byte unchanged and are reported as preserved original terminal values; no historical reason is overwritten. The associated original schedule correlation remains unchanged.
* Every selected enabled QuotaResumeConsent becomes enabled=false with updated_at set by the actual original Scheduling operation. All other fields, including original user_stop_epoch, reset truth/time/confidence, provider/account/run and optional schedule identity, are preserved. Already-disabled consent remains whole-byte unchanged. The current genuine Stop epoch defeats any old eligibility computation independently of this field update.
* Each actual changed source advances only its Storage source_revision as specified; unchanged rows preserve it. Each changed source gets its genuine original SourceOrigin in that same transaction. The two immutable original PlanEffect and ScheduleQuotaEffect receipts and their origins publish in that original transaction; their metadata is derived from the actual before/after records. Native owner result identity and idempotent result custody join this commit, not a later helper acknowledgement.

Every parser, schema check, codec, copy, set builder, source resolver and returned helper completes before the final native predicate. After all such helpers return, the original owners independently compare full actual beforeimages, independently derived afterimages, exact original Stop/ownership/permissions and whole selected membership once more. No returning helper executes between that final predicate and commit. Readback verifies complete actual committed native values and original effect receipts. Hash equality is a commitment check in that real owner transaction, never a stand-in for native mutation or effect.

The entire positive coupled effect commits or none of its Plan/schedule/quota changes do. This atomicity is a technical implementation of the already-required coupled cancellation, not a new cancellation policy. C-stop can already be genuine if this later transaction cannot finish; preserve it and existing cancellation progress/recovery semantics. Do not fabricate bound_plan_settled, roll back the Stop or route to none_required. If an independently genuine earlier owner effect exists, preserve its original identity and use the existing recovery path instead of reapplying/renaming it.

#### Run and late-callback fences

Every Plan admission/retry/resume and every attempt result/worker/provider/tool callback retains original plan_run_id and captured plan_run_epoch. At its actual mutation/effect boundary the original execution owner reads the current PlanRun and current effective Stop, confirms state remains eligible and epoch matches, and rechecks after returning helpers. A callback admitted before the Stop or old run epoch cannot publish new Plan status or resume cancelled work. Cancel advances the epoch in the real original run record; a side receipt does not fence an attempt.

ToDoController independently checks current thread/list/item revision, exact TodoWorkBinding, Plan version/hash and captured/current run epoch before applying any late proposal/outcome, as TDR/PPROG require. This contract supplies the original PlanRun read source; it does not take over To-Do statuses, produce a new To-Do cancelled status, mutate completed side effects, or discard required audit evidence. Unknown in-flight outcomes are reconciled under the existing owner.

Scheduling re-evaluates all canonical eligibility clauses at decision and immediately before dispatch. It reads the exact original schedule/consent, original run binding, current PlanRun and real current Stop; a state/revision/currentness change, disabled consent, terminal run, mismatched epoch or invalidated target refuses the dispatch and retains the existing precise failed clause. A quota reset, window open, old timer, fresh context or new schedule cannot resume this cancelled run: target existing-and-unfinished remains independently mandatory. Only the existing explicit user/new-work owner semantics can admit another run; no old run ID is repurposed.

#### Current effects and retained original result

`owner.goal.cancel.read_current_plan_effects.v3` accepts the closed `EffectSelector`, not pre-Stop preparation. The native reader resolves it and obtains actual complete current Goal/body/Stop/binding/writer-domain sources, Plan and Run after-values/origins, every selected current schedule/binding and consent, original safe-stop result and callback domain, actual Plan/Scheduler owners, and the complete native current read boundary. The directly callable inner `owner.storage.plan_effects.verify_current_custody.v3` receives `CurrentEffectReadRequest` containing those full `CurrentEffectSources`. This is the private original owner read result; a public caller cannot grant it authority. Missing source resolution returns exact NotSettled through the outer selector route rather than requiring a fabricated input bundle.

The current reader independently authenticates original effects/result/origins and verifies their full scope, original C-source/Stop/cancellation links, same original joint transaction, complete owner-set selection and actual current after-state physical bytes. Its expected original effect/result must derive from authentic original custody rather than a later caller selection. The current Goal/Stop/binding/control facts must satisfy the canonical C-owner settlement contract, including any legitimately progressed cancellation control. A later legitimate source change or loss can make this strict current-after-state route unavailable. It cannot substitute retained audit metadata for current completion/publication admission. Result is complete `SettledResult` or exact `NotSettled`.

`owner.goal.cancel.read_retained_plan_effects.v3` instead accepts the closed `RetainedEffectSelector`: exact Run/Goal/Plan scope, original normalized operation/cancellation, original request ref/hash and idempotency key, and `retained_audit` or `original_result_replay`. It requires no `BeforeStopPrepared`, old Plan/run/schedule/consent beforeimages, old native safe-stop lease, old Goal body/control or old UI approval handle. The lookup derives all original physical effect/result keys from exact selected scope/cancellation identity using the registered grammar. It never trusts an arbitrary supplied source path or grants a different role based on a string.

The native inner reader takes `RetainedEffectReadSources`: the actual original `RetainedEffectCustody` and actual current `ReadOwnerBoundary`. Custody contains the full original immutable stored result and its origin, both complete original effects and their origins, the exact original OwnerSettlement delivery projection, and the complete original run first-settlement SourceOrigin selected by `PlanEffect.run_change.after.origin`. These are the authentic original published compact objects, not a fresh current full-source capture. Their original physical hashes, keys, schemas, same actual original operation/transaction, owner issuance, complete CancellationLink and scope agree. The original result wrapper's immutable OriginalOperationIdentity joins the requested original request/idempotency identity and the original effect links. Same key with different original identity is idempotency_conflict. Missing/unavailable original custody is owner_unavailable, never proof that no effect happened.

Validate the original run settlement anchor from that original SourceOrigin and its exact linkage to the original cancelled Run selector and PlanEffect. No raw Run body is reacquired or reconstructed after its lawful retirement. Other native-source hashes in the original effects remain original commitments; a retained read does not newly certify those full values as currently present. Complete original effect/result authority comes from their real original issuer/transaction custody and current retained-row authentication, not from merely comparing detached hashes.

ReadOwnerBoundary selects actual current native root/generation, installed exact reader/schema/codec/migration/backup/restore authority, Storage owner, current read principal, permission and deletion/hold sources. References name the actual original current sources consulted by that native read; the reader independently captures their complete native values and current preimages before helpers and repeats final native checks afterward. A serialized boundary is not a grant, and losing actual complete source access makes the read unavailable. Retained audit requires current app/Project/audit disclosure permission and actual original row custody, not surviving Goal body text or a live Goal action lease. Original-result replay additionally requires the real original command/SIR replay participant and its current original-request/principal checks. Merely choosing `original_result_replay` in JSON cannot enter that participant.

For retained audit, the delivery's `SettledResult.replay_of` is null. For original-result replay, that delivery field identifies the exact original stored result physical reference. The stored `plan_result.record.replay_of` and all stored result/effect/origin bytes remain unchanged. The unchanged OwnerSettlement fields are a projection of the two original effect selectors and original scope proof in their existing links, not a new settlement publication. The returned `RetainedEffectReadSuccess` explicitly has `action_authority=none` and `full_run_read=not_requested`; it cannot start an event/body/GoalRun transition, certify a current control, release a hold, resume work or mint a new cancellation effect. Current publication requires its separate current route and all original canonical publication/SIR checks.

Both outer and inner retained methods return success or the exact existing NotSettled arm. Their own independent before-helper capture and final whole-current read guard apply even when called directly. A lost original preparation never requires a new preparation for retained replay. No full source archive is created to make the reader pass.

C-owners fills the unchanged OwnerSettlement bound_plan_settled arm: original_scope_proof_ref/hash is the already selected original Goal/Plan scope source; original_owner_settlement_ref/hash selects the complete original PlanEffect physical value; original_schedule_quota_invalidation_ref/hash selects the complete original ScheduleQuotaEffect physical value. Both refs/hashes are non-null even when the scheduler proves an empty relevant set. The original ExecutionBinding is byte-exact. No new goal.cancelled field or run event is added.

For this declared original source route, expected_currentness_hash is SHA-256 of the complete canonical StorageAssistantPlanRecord physical value. Whole PlanRun/source/Stop/membership CAS is independently required and cannot be omitted because the Plan currentness hash matches. PlanCancelCommittedResult.revision is the unchanged current Plan document version, not the independently advanced Storage source_revision; its currentness_hash binds the actual new whole Plan physical value. The complete typed native result is durably stored in assistant_plan_cancel_result with its own original origin in the same owner effect commit. The result references the already assembled PlanEffect source/origin, so it introduces no circular hash. Its schema describes the native internal owner result and does not claim the broader public command union has been installed.

Replay delivery preserves StoragePlanCancelResult and all source/origin bytes exactly. The original committed result has replay_of=null; the SettledResult delivery envelope supplies replay_of for a repeated read of that immutable original result. It does not edit a persisted result to mark the replay or mint a second result/origin.

OwnerSelection.original_safe_stop_source_ref identifies the actual native safe-stop owner/source consulted during preparation; it is not a promise that stop already completed. PlanEffect.safe_stop_source_ref names the genuine same-cancellation safe-stop result at commit. The owner verifies its actual causation/run/Stop identity; an unrelated historical safe point or prepared method name cannot satisfy the final safe-stop predicate.

The original scheduler selection and callback-domain refs in OwnerSelection are typed native operation/resource references, not assertions that another physical service or archive exists. scheduler_selection_source_ref identifies the actual original native read operation producing the complete selection under the Scheduling owner; its durable original outcome evidence is the same ScheduleQuotaEffect with genuine issuer origin and complete source/result bindings. original_callback_domain_ref identifies the actual installed all-callback owner integration resource. Neither ref grants custody by itself. Current reads require the original native operation/resource authentication; retained audit cannot reconstruct a vanished private lease from these strings. These owner entrypoints and their full typed inputs/outputs are declared in Plans/assistant_plan_cancel_contracts/methods.json and this protocol; native installation is separately NOT_RUN.

#### Exact original bound selection

Consume the GRS-074/GRS-076 original Goal execution association selection. Its exact bound_plan ExecutionBinding and seven-field GoalPlanBinding supply Goal, PlanRun, approved version/hash and reuse identity; this contract never writes, re-derives or replaces that authority. Workflow associations are not handled by this Plan profile.

The original Assistant Plan owner resolves the exact PlanRun and AssistantPlanRecord from that association and reads their whole native values/origins. Require matching project/thread/Plan/run/Goal identity, approved_version/hash and frozen PlanRun version/hash, actual goal_driven topology and Goal reference, expected version/currentness, current permissions and live owner sources. The positive new cancellation starts from the bound unfinished run with Plan control building. A completed run is not reclassified as cancelled; a different prior cancellation is not relabeled as this operation. Exact replay is recognized from the original operation's durable result and returns that result with unchanged identities. A failed unfinished run remains cancellable only through the existing Plan owner policy. No new disposition for other states is invented.

Every independently callable original participant captures complete authentic inputs, native participant/root/registration/operation/currentness/permission/deletion/hold sources, all beforeimages and the independently derived full permissible output before any returning helper. After all returning parsers, builders, codecs, resolvers, copies and comparators, it repeats one pure full-native and whole-candidate predicate with no helper, callback, logger or async gap to its own commit or passive disclosure. The outer publisher also checks the complete joined result. Original readback precedes dependent publication. Shape, detached hashes, matching names and serialized leases do not authenticate authority. Refusal preserves every genuine prior effect and unrelated original member.

This is a source-contract integration. Native installation, original issuer authentication, all-writer enrollment, safe-stop/callback exclusion, exact codec execution, redb atomicity/fsync/crash behavior, source/result replay, backup/restore and Janitor execution remain NOT_RUN. No new public command, event, Goal state, WorkNode, NodeSeed, readiness admission, event-depth pass or governance seal follows.

```yaml
plan_unit_id: APR-017
unit_type: schema_contract
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  Original bound Plan cancellation effects and retained reads. The original owners preserve all 61 logical
  native fields and their existing types except the explicitly authorized cancellation deltas. App
  Plan/PlanRun/schedule/consent/cancel-source custody requires separate exact scope-aware sibling graphs
  under APR-073/SQR-019, preserving all original native fields/partial effects and retained-read
  semantics. Original Project codecs/61-field custody and source commitments remain readable unchanged;
  neither historical events nor copied snapshots reconstruct accepted source.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- APR-016
- SP-306
unblocks: []
acceptance_criteria:
- The original owners preserve all 61 logical native fields and their existing types except the explicitly
  authorized cancellation deltas.
- Only a genuine safe-stop-bound joint transaction publishes full Plan/Run/Scheduler changes, source origins,
  both effects and the original result.
- Current-effect reads require actual current after-state custody; retained original-result reads disclose
  compact original custody with no action authority.
- Every late callback and To-Do outcome independently checks actual Run epoch, state and current Stop;
  no To-Do status is rewritten.
- Missing or conflicting original custody returns exact NotSettled; repeated original result delivery
  never repeats mutation.
validation_surfaces:
- Plans/assistant_plan_cancel_custody.schema.json
- Plans/assistant_plan_cancel_contracts/methods.json
- Plans/assistant_plan_cancel_contracts/semantic-obligations.json
- Plans/assistant_plan_cancel_contracts/owner-field-map.json
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: apr_017_bound_plan_custody
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-039"
  - "Plans/Decision_Log.md#DL-045"
  - "Plans/Decision_Log.md#DL-047"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
- No public command, event, Goal or Plan lifecycle expansion, peer owner or fabricated original effect.
- No native field redaction, numeric coercion, new retention policy, full runtime archive or automatic
  deployed migration.
- No model/native execution, WorkNode/NodeSeed/readiness admission or governance seal.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts M1-M9/W2 and APR-1130 complete original Plan association/pending/effect/result mapping. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


## Wand Modules Redesign Addendum (2026-09-27)

The 2026-09-27 redesign of the Puppet Master 5.6 Pro wand modules (design spec §8.1, §8.8 and §8.15, frozen at `/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md`, SHA-256 `dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de`) redraws the Plan card's schedule line and the Crew sheet opened from a Plan. This addendum records what those surfaces must keep of this runtime's contract. It changes no Build label, no admission rule and no command. The Crew sheet itself, its fields and its copy are owned by `Plans/Collaborative_Workflows.md`; windows, timers and the frozen topology snapshot by `Plans/Scheduling_and_Quota_Resume.md` (PSCHED-001..003).

### APR-071 - Plan Card Schedule Line And The Two Plan-Bound Crew Modes

```yaml
plan_unit_id: APR-071
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  The Plan card's schedule line is secondary truth beside the Build control and never replaces its label:
  while the Plan is unfinished the control still reads Building…, and every nonterminal run state the line
  shows leads with its PFAIL-002 token, so a build stopped for the night reads "Outside execution window ·
  …", a build waiting on a quota reset reads "Waiting for Usage · …" (with no countdown when the reset
  time is unknown), a build the user paused reads "Paused · …"; a schedule invalidated by a revision is
  not a PFAIL-002 state and leads instead with the Schedule needs update notice that this runtime's Build
  With Crew and Build At rule places on the Plan card (PSCHED-005..006), reading "Schedule needs update ·
  …". The Crew sheet has two Plan-bound modes, and both bind the exact Plan version and hash. Build With
  Crew mode builds the current version now: it dispatches cmd.chat.plan.build_with_crew, never
  cmd.collaboration.start, so the PlanRun and the CrewRun commit together or neither commits (MODAL-013);
  the Plan identity, version and fingerprint are shown, the request comes from the Plan and is read-only,
  and a Plan that changed while the sheet was open refuses Start in place with stale_plan_version and
  sends the user back to reopen against the new version (MODAL-014). Scheduled mode, opened from Build At
  with the Crew topology, starts nothing: its confirmed configuration becomes the collaboration definition
  frozen by cmd.chat.plan.schedule_build at schedule commit (PSCHED-001..003), and because that build runs
  unattended, anything that would need the user at dispatch (specialists, a separate Coordinator model, a
  model that is not ready) is disabled with the reason "Scheduled builds can't use this: they run while
  you're away." App Plan/Crew scheduled modes disclose No project/Computer and bind the same exact
  Plan/version/hash and frozen configuration through SQR-019. The same unattended capability restrictions
  and no-run-at-schedule-commit rules remain; conversion uses the explicit target map and both pause/Stop
  scopes.
gui_related: true
gui_classification_reason: The schedule line and the two Crew sheet modes are user-visible Plan card and modal behaviour.
depends_on: [APR-007, APR-011]
unblocks: []
acceptance_criteria:
  - The Build control reads Building… whatever the schedule line shows; the line's states lead with Outside execution window, Waiting for Usage, Paused or Schedule needs update.
  - Build With Crew mode dispatches cmd.chat.plan.build_with_crew and never cmd.collaboration.start; a changed Plan refuses Start with stale_plan_version.
  - Scheduled mode creates no PlanRun, CrewRun or provider attempt; its configuration is frozen with the schedule, and disabled options carry the scheduled-build reason.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-004-wand-memory-plan-usage --base origin/main
risk_class: wrong_version_or_hidden_build_state
reasoning_tier: high
context_scope: assistant_plan_build_routes
implementation_surfaces: [Plans/Assistant_Plan_Runtime.md, Plans/Collaborative_Workflows.md, Plans/Scheduling_and_Quota_Resume.md]
node_compile_hint: {mode: assistant_plan_build_routes, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md#8.8 IMPACT A1-30,"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md#B-APR-01 (SHA-256 71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493)"
  - "Plans/ledgers/v2/pldg-20260927-004-wand-memory-plan-usage"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens: ["Building…", "Outside execution window", "Waiting for Usage", "Paused", "Schedule needs update", "Build With Crew", "Build At", "cmd.chat.plan.build_with_crew", "cmd.collaboration.start", "stale_plan_version", "cmd.chat.plan.schedule_build", "Scheduled builds can't use this: they run while you're away."]
negative_constraints:
  - Do not let the schedule line replace or relabel the Build control.
  - Do not start Build With Crew as a collaboration start plus a separate build.
  - Do not create a run or a provider attempt when a Crew is configured for a scheduled build.
owner_hints: [Plans/Assistant_Plan_Runtime.md, Plans/Collaborative_Workflows.md, Plans/Scheduling_and_Quota_Resume.md]
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md#pfail-001002--four-labels-and-where-trouble-is-told, ContractName:Plans/Assistant_Plan_Runtime.md#build-with-crew-and-build-at, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Scheduling_and_Quota_Resume.md, UICommand:cmd.chat.plan.build_with_crew, UICommand:cmd.chat.plan.schedule_build

## Grill Me In Plan And Deep Plan Addendum (2026-10-16)

DL-218 makes Grill Me the grilling Skill of `Plans/Skills_System.md` SS-038 turned on by a switch, never a participant. In a Plan or Deep Plan run the participant that talks to the user is the assistant itself, so the assistant runs it. This addendum fixes how, over the question counter of QMAX-001..016. BrainStorm's intake is the coordinator's and is owned by `Plans/Collaborative_Workflows.md` CWR-042.

### APR-072 - The Assistant Grills The User When Grill Me Is On

```yaml
plan_unit_id: APR-072
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: >-
  With Grill Me on in a Plan or Deep Plan run, the assistant asks its questions as the grilling Skill
  (SS-038, DL-218). It works the frontier in rounds through the existing questionnaire host: each round
  asks every decision whose prerequisites are settled, each question numbered and carrying a recommended
  answer that yes accepts, and a question that depends on one still open waits for a later round. A fact
  goes to research and is never asked, and research holds only the questions that depend on it. I don't
  know removes that decision from the frontier and lists it as open in What we agreed unless the user
  reopens it. The session ends by itself only when no decision is ready, no fact research is pending and
  no branch is unsettled. A decision left open, and every decision that depends on it, is listed as open
  in What we agreed and does not count as an unsettled branch. If every remaining question waits on
  research, the interview waits, says it is looking things up and recomputes when research returns. The
  user may also end it with Wrap up; the effective limit of QMAX-001..004 is a safety net, and reaching it
  ends the session with the typed question_budget_exhausted result of QMAX-014..015. When the session ends
  the user sees What we agreed, every decision with its answer and every decision left open, with Confirm
  and Keep going, and the Plan document is not written or revised from those answers until the user
  confirms; Keep going returns to the interview within the limit. Every later decision session ends in its
  own What we agreed and requires a fresh Confirm of that agreement before the Plan step using its new
  answers proceeds; already running work continues. Every question still counts once against the run's one
  counter (QMAX-005..007), and Grill Me adds no participant and no second counter. The same
  frontier/session/Confirm and single question counter apply to app Plan/Deep Plan; N24 adds no fresh
  budget per chat or conversion. Grill Me remains read-only and may not act for the user or authorize
  execution.
gui_related: true
gui_classification_reason: The rounds, Wrap up and the What we agreed step are visible in the chat's questionnaire.
depends_on: [APR-002, APR-009]
unblocks: []
acceptance_criteria:
  - "Every round holds only questions whose prerequisites are settled, each with a recommended answer."
  - "Pending fact research keeps an otherwise blocked interview waiting until it returns."
  - "Automatic completion requires no ready decision, pending research or unsettled branch; Wrap up and typed exhaustion list open items. A decision left open, and every decision that depends on it, is listed as open in What we agreed and does not count as an unsettled branch."
  - "I do not know leaves an open decision outside the frontier until explicitly reopened."
  - "Each agreement needs its own Confirm before the consuming Plan step; already running work continues."
  - "Grill Me charges one shared counter and never adds a participant or second counter."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: grill_me_acts_before_confirm
reasoning_tier: standard
context_scope: assistant_plan_questions
implementation_surfaces:
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Skills_System.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Wrap up"
  - "What we agreed"
  - "question_budget_exhausted"
negative_constraints:
  - Do not write or revise the Plan from grilling answers before Confirm.
  - Do not add a Grill Me participant or a second question counter.
owner_hints:
  - Plans/Assistant_Plan_Runtime.md
```

ContractRef: ContractName:Plans/Skills_System.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Decision_Log.md#DL-218

### APR-073 - Application Assistant Plan Identity And Deep Planning

```yaml
plan_unit_id: APR-073
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: Plan and Deep Plan work in an app thread with project_id=null and real Server/thread/Computer context,
  using the same six strategies, AssistantPlan identity, linear revisions and exact approved version/hash as Project
  Plans. Plan Quick/Standard/Thorough use the direct document-and-To-Do backend; Deep Plan Thorough/Exhaustive/BrainStorm
  use the scoped ledger and Build-time scoped bundle. Internal records need no visible folder. Planning may read
  only admitted sources and write its own planning records; it remains read-only toward task files/system settings
  in every execution posture. New application record/document/run/adherence/cancel-source editions preserve original
  Project v1 resources and hash domains. assistant_plan_id, thread_id, project_id and creation identity remain immutable,
  including null; scope metadata lives in the proper wrapper, not focus. Revise never mutates approved bytes. One
  current unfinished Plan is enforced for the retained thread across both scopes, not once per partition. UI uses
  the ordinary Plan card/tabs, Revise/export/To-Do/progress and exact-version open owners with No project and named
  Computer; unavailable actual targets say why. This is no product Plans/** ledger/index/owner-doc or WorkNode/NamedPlan/Orchestrator
  path. A genuine null Project is not project_not_found; an invalid supplied real Project still is. CV-366/368 select
  the app record/run/adherence/cancel/ledger/bundle definitions and original-source graphs, with SP-352 physical
  custody. Original Project resources and full source manifests stay unchanged. Missing app root/source/retention
  materialization keeps the affected route unavailable; a valid schema or current Plan projection proves no original
  source, native execution or canonical completion.
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- ACD-508
- SIR-055
- PLS-024
- PDS-023
unblocks: []
acceptance_criteria:
- All six strategies and exact-version revise/export/open work in app scope with unchanged Plan/To-Do semantics.
- Ordinary revise rejects Project/thread changes and approved-byte mutation; no two current Plans across conversion.
- No-project Wizard/PRD/Orchestrator remains unavailable while Plan/Deep Plan and scheduling are positive cases.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N21-N22; Plan-modes
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c01
preserved_exact_tokens:
- project_id=null
- assistant_plan_id
- thread_id
- project_id
- No project
- Plans/**
- project_not_found
negative_constraints:
- Do not create a fake Project, global PlanUnit index, WorkNodes, alternate Plan UI/store or editable approved revision.
- No global nullable edit of historical exact Project/cancel codecs or native readiness claim.
owner_hints:
- Plans/Assistant_Plan_Runtime.md
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md#APR-073, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/storage-plan.md#SP-352

### APR-074 - Application Build Exact Scheduling And Immutable Conversion

```yaml
plan_unit_id: APR-074
unit_type: requirement
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: App Build freezes exact Plan/version/hash/steps, app Computer/roots/runtime/tools/permission evidence,
  admitted agent/crew/goal_driven topology and current Stop/pause state. Repository/worktree are included only when
  actually relevant; missing required inputs block without a fabricated Project. The one control retains Build,
  Building…, Completed and Canceled; Plan adherence and To-Do evidence remain separate from completion. Build With
  Crew atomically admits PlanRun/Crew/To-Dos, Build as Goal uses genuine Goal association custody, and Build At
  atomically stores one exact schedule/window without launching work or a second execution_window.create. Revision
  invalidates pending exact-version schedules with Schedule needs update; no latest substitution. N25 preview settles
  current source PlanRun at a safe stop and defaults to a linked new destination Plan with exact revision/hash map,
  fresh authority and no repeated effects. Release/cancel the unfinished source's current slot through the existing
  owner transition before destination current admission; source approved history remains immutable and shows Canceled
  with a secondary moved explanation where appropriate, never a fifth control state. Ordinary project_id/thread_id
  mutation remains forbidden. An explicit rebind requires its own admitted immutable association transaction/version,
  not revise/update. Pending schedules are held/invalidated then explicitly recreated/rebound by Scheduling against
  the exact mapped target and fresh consent, roots, timer and both scopes' Stop/pause checks. Conversion never resumes
  stopped work. Send To Planning Wizard remains person-started on an exact revision and requires explicit new/existing
  Project conversion/selection and fresh intake; cancel leaves the app Plan intact. It bypasses PRD Builder and
  starts no Orchestrator until Wizard approval/compilation. CV-367/SP-350 own exact source safe-stop, current-slot
  release, destination mapping and independent retention. Optional association rebind remains unavailable until
  its complete separate owner transaction/source/cancel/replay/backup protocol is admitted; linked destination birth
  is the available design. CV-368/SP-352 govern exact replacement schedules and the independent source-app and destination-Project
  pause/Stop checks.
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- APR-073
- SQR-019
- CWR-045
- GRS-087
unblocks: []
acceptance_criteria:
- App immediate/Goal/Crew/Build At paths preserve exact revision and atomic once-only results.
- Move/timer/build/cancel races cannot create duplicate runs, effects, current Plans or scheduled occurrences.
- Wizard handoff before Project choice refuses cleanly; successful conversion uses exact carried revision and new
  intake.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N21-N22; N25; Plan-build-schedules
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c02
preserved_exact_tokens:
- Build
- Building…
- Completed
- Canceled
- N25
- Schedule needs update
- Send To Planning Wizard
- project_id/thread_id
negative_constraints:
- Never rewrite source project_id/thread_id/approved history, carry stale approval, synthesize completion or clear
  Stop/pause.
- No implicit Wizard, PRD, WorkNode, NamedPlan or Orchestrator effect from Build or conversion.
owner_hints:
- Plans/Assistant_Plan_Runtime.md
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md#APR-074, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-367, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/storage-plan.md#SP-350, ContractName:Plans/storage-plan.md#SP-352

## DG-OWN-C original source and boundary contracts (2026-11-05)

### APR-1130 - Goal cancellation migration of existing Plan association

```yaml
plan_unit_id: APR-1130
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.cancelled, M2-M9 adopts APR-017
  complete actual AssistantPlanRecord, PlanRun, seven-field GoalPlanBinding, approved version/hash, original
  origin/effect/result and every pending joint issue before SP-305 enrollment. A completed/failed/cancelled
  Run remains its actual original state and never implies no association. Preserve unknown effects; only the
  actual Plan owner can reconcile or settle them. Existing joint Plan/Goal/Scheduler exclusion and Stop priority
  stay mandatory.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- APR-017
- SP-1131
unblocks: []
acceptance_criteria:
- Independently acquire complete original owner sources before helpers and recheck complete sources and entire
  candidate after the last helper at each own effect or disclosure.
- Preserve genuine earlier effects, original receipts and immutable replay; missing or unknown authority stays
  unavailable.
- Use exact own-family source, scope, selected schema realm and existing retention; no registry admission,
  native runtime or governance proof.
validation_surfaces:
- scripts/pm_goal_own_c_oracles.py
- Plans/goal_own_c_contracts/protocol.md
risk_class: forged_original_authority_or_lost_pending_effect
reasoning_tier: high
context_scope: dg_own_c_20261105
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
- Plans/goal_own_c_contracts/contracts.schema.json
- Plans/goal_own_c_contracts/protocol.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md#work-the-drafting-lead-can-assign-under-dl-045
negative_constraints:
- No new approval policy, cancellation lifecycle, retention/deletion policy or application goal_run.stopped
  edition.
- No source capability, runtime installation, full oracle PASS, Event Authority or WorkNode from a test adapter.
```

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (Goal cancellation migration of existing Plan association). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

## APR-1550 — `assistant_plan.schedule_invalidated`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: APR-1550
unit_type: interface_contract
status: accepted
owner_doc: Plans/Assistant_Plan_Runtime.md
canonical_text: 'For exactly assistant_plan.schedule_invalidated@1.0.0, the adjacent twelve-criterion contract binds
  the already specified fact: A genuinely committed new Plan version invalidates that Plan’s pending exact-version
  binding. Preserve the old binding as audit; never silently rebind to the new version. This records the Plan-side
  fact, not the Scheduling owner’s distinct execution_window.invalidated. No timer, schedule opening, unchanged
  revision or Build completion emits it. Newly authored technical bindings follow deck-1 4b A (DL-411) and the documented
  exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-560 registers only assistant_plan.schedule_invalidated; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- APR-003
- APR-017
- APR-073
- SQR-003
unblocks: []
acceptance_criteria:
- The exact family `assistant_plan.schedule_invalidated@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-560 and retains each original owner boundary.
- Closed payload, authentic original source joins, receipt custody and read-only recovery satisfy the adjacent family-specific
  contract.
- Criterion 12 requires executable cases and isolation proof for every planned guard. ATS-1270 records this family’s phase-2 static PASS. Native execution remains NOT_RUN.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- reports/event-authority-20261105/W3H-oracle-plan.json
risk_class: event_source_identity_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3h_phase1
implementation_surfaces:
- Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- assistant_plan.schedule_invalidated
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/Assistant_Plan_Runtime.md
```

1. **Membership/version.** `assistant_plan.schedule_invalidated@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-560 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: A genuinely committed new Plan version invalidates that Plan’s pending exact-version binding. Preserve the old binding as audit; never silently rebind to the new version. This records the Plan-side fact, not the Scheduling owner’s distinct execution_window.invalidated. No timer, schedule opening, unchanged revision or Build completion emits it. Reuse APR-003, APR-017, APR-073, SQR-003; payload binding is CV-1550, persistence is SP-1550.
3. **Producer.** Sole producer `AssistantPlanRuntime::commit_document_revision` calls `storage.w3h.assistant_plan_schedule_invalidated.append.v1@1.0.0`. Source is the original AssistantPlan document-version commit and its exact schedule binding; original Project APR-017/SP-306 custody or APR-073/CV-366 application edition. The source adapter methods `prepare_assistant_plan_schedule_invalidated`, `commit_assistant_plan_schedule_invalidated`, `resolve_assistant_plan_schedule_invalidated_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths.
4. **Payload.** `Plans/event_payloads/w3h/assistant_plan_schedule_invalidated.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `assistant_plan.schedule_invalidated` and exact `plan_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-AUTHORITY-INDEFINITE@1.0.0`, approved deck-1 Card 1 `G18` (DL-401). No TTL or count cap. For Project entries only explicit Delete Puppet Master project data removes this audit history under existing holds; Remove project from list, deleting a described object or deleting its chat does not. Application records retain the existing app-root custody/deletion rules, never a fabricated Project. Disk pressure refuses new records. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-AUTHORITY-INDEFINITE@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1550`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** A genuinely committed new Plan version invalidates that Plan’s pending exact-version binding. Preserve the old binding as audit; never silently rebind to the new version. This records the Plan-side fact, not the Scheduling owner’s distinct execution_window.invalidated. No timer, schedule opening, unchanged revision or Build completion emits it. Extra family-specific predicates: version_change: new version must differ from the bound original version; binding_join: schedule belongs to this exact Plan/version/hash; no_rebind: binding is invalidated and old target remains unchanged. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.assistant_plan_schedule_invalidated.recovery_read.v1@1.0.0`, called by `AssistantPlanRuntime` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`assistant_plan.schedule_invalidated`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `assistant_plan.schedule_invalidated` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1550, ContractName:Plans/storage-plan.md#SP-1550, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## Scout cards on the question counter (2026-12-19)

### QMAX-021 — Scout's asked cards are an additive extension of the counter

Scout's must-ask cards (`Plans/Scout_Competitive_Analysis.md#SCA-015`) follow the Grill Me precedent: they are an
additive extension of the run's one counter, and QMAX's other rules stay as they are. On 2026-12-05 Jared chose to be
asked every hard card and gave soft cards their own allowance of up to 10 per plan or plan part, which the counter
never takes (pm-build-coord, pm-mail 1205195922-a2ce, 1205205529-e44d and 1205213103-f98f). A Scout card the cap
selects is charged under QMAX-005..007 exactly once, when its stable card identity is first durably presented in the
typed decision cards panel (`Plans/Planning_Wizard.md#PWIZ-133`), and the run's durable question record keeps it
under that identity. It is tallied apart from `questions_asked`: it never lowers `questions_remaining`, and
`effective_limit` stays QMAX-001..004's arithmetic. `question_budget_exhausted` (QMAX-014..015) still applies to every
other question, and it never stops a hard Scout card, or a soft Scout card within its allowance, from being asked. A
Scout card the cap did not select is never charged; it is recorded as not asked (PWIZ-133). Puppet Master's own plan
conversion runs no Grill Me and keeps no counter, so there SCA-015 is Scout's only limit. QMAX-016's projection keeps
its fields; each card's asked state lives in Scout's decision record (`Plans/Scout_Competitive_Analysis.md#SCA-020`).

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015, ContractName:Plans/Planning_Wizard.md#PWIZ-133
