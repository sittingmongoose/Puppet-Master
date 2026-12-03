# To-Do Runtime

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Canonical sole owner of the thread-local To-Do list: item identity, hierarchy, bounded leaf outcomes, dependencies, parallel groups, the five-value status enum, the `ToDoController` admission and transition semantics, work bindings, individually receipted item transitions, parent rollup, recovery and replay, provider-native To-Do reconciliation, and the Activity projection semantics. It does not own work execution, Plans, Goals, PlanUnits, WorkNodes, scheduling, artifacts, or physical storage.

## 0. Scope

### Scope and product model

The product label is **To-Dos**. A To-Do is the user-visible, thread-local representation of current work. Exactly one current To-Do list exists per thread. The list may be restructured as the active task evolves, and it is never grouped by Goal, by Plan, by request, by Crew, by source, or across threads.

This document exists because To-Do accuracy was the failure mode of the previous model. A model that replaced the whole list and declared several items complete produced a list that looked authoritative and was wrong. The correction is structural: a To-Do's status is a consequence of admitted work and accepted outcome evidence, recorded one item at a time, and a model can only ever propose.

To-Do Runtime owns:

- stable `todo_id` identity, thread membership, and display order;
- parent and child structure, where parents are rollups and leaves are bounded executable outcomes;
- `depends_on[]` admission control and `parallel_group_id` intended concurrency;
- the exact status enum `pending | in_progress | completed | blocked | skipped`;
- the `ToDoController` as the sole writer of item state;
- `TodoWorkBinding` records that tie a leaf to admitted work;
- `TodoTransition` records that make every status change individually receipted;
- derived parent rollup, recovery, and replay;
- reconciliation of provider-native whole-list proposals;
- the semantics the Activity hover and Activity Detail projections render.

It does not own:

- execution of the work itself (`Plans/Executor_Protocol.md`, `Plans/Tools.md`, `Plans/orchestrator-subagent-integration.md`);
- Assistant Plan documents, versions, or Build state (`Plans/Assistant_Plan_Runtime.md`);
- Goal objective or continuation (`Plans/Goal_Runtime_System.md`);
- canonical repository PlanUnits or WorkNodes (`Plans/Plan_Document_System.md`, `Plans/Plan_To_Node_Compilation.md`);
- collaborative participant assignment (`Plans/Collaborative_Workflows.md`);
- schedules, execution windows, or quota resume (`Plans/Scheduling_and_Quota_Resume.md`);
- artifacts, versions, or retention (`Plans/Runtime_Artifacts_Panel.md`, `Plans/Project_Output_Artifacts.md`);
- permission grants (`Plans/Permissions_System.md`);
- storage keys, replay, retention, indexes, or projector checkpoints (`Plans/storage-plan.md`).

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Tools.md

## 1. Ownership And Consumers

### Explicit rejections

The following are rejected outright. An active To-Do record, projection, event, command, or GUI surface carrying any of them is a defect.

- **Whole-list model authority.** A model may not replace the list and thereby set statuses. Whole-list replacement exists only as an import-compatibility path with per-item reconciliation, never as normal live authority.
- **Verification status.** There is no `verifying` status and no `verification_state` field. Verification is not a To-Do property. When validation is needed it becomes its own explicit To-Do — run the tests, inspect the output, confirm the rollback, compare the expected state.
- **Source grouping.** No `source_group_label`, no "From Plan" or "From Goal" or "From Crew" headers, and no cross-source sections. Goal, Plan, and PlanUnit refs are internal lineage only and never produce a visible group.
- **A separate Done section.** No `done_category`. Completed items remain inline, in place, with a filled dot and strike-through.
- **Cross-thread aggregation.** The list is thread-local. There is no global To-Do view assembled from several threads.
- **One-in-progress-only assumptions.** Several leaves may be `in_progress` at once, and display order is not execution authority.
- **Retired statuses.** There is no `verifying`, `replanned`, `canceled`, or `superseded` To-Do status in this scope.

ContractRef: ContractName:Plans/DRY_Rules.md

## 2. Canonical PlanUnits

### TDR-001 - One Thread-Local Current To-Do List

```yaml
plan_unit_id: TDR-001
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  Exactly one current To-Do list exists per thread. The list may be restructured as the active task
  evolves but is never grouped by Goal, Plan, request, Crew, source, or other threads, and is never
  aggregated across threads. Goal, Plan, plan-step, and PlanUnit refs on an item are internal lineage that
  enable navigation and audit only; they must not produce a visible source group, section header, or
  origin filter that partitions the list. The same sole thread-local list works with null Project in an
  app thread; No project/Computer is shared scope chrome, not a new grouping. All no-project threads use
  counterpart capacity policy and no cross-thread aggregation.
gui_related: true
gui_classification_reason: This unit decides the structure of the To-Do Activity hover and Activity Detail list.
depends_on: []
unblocks: [TDR-002, TDR-007]
acceptance_criteria:
  - Only the active thread's items are shown, and no cross-thread view exists.
  - No source group label, section header, or origin filter appears in any To-Do surface.
  - Lineage refs remain available for navigation and audit without producing grouping.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: cross_source_or_cross_thread_todo_grouping
reasoning_tier: standard
context_scope: todo_runtime_list_scope
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: todo_list_scope_contract
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/todos.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:TODO-001"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#6.1"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "To-Dos"
  - "one current list per thread"
negative_constraints:
  - Do not group To-Dos by Goal, Plan, request, Crew, or source.
  - Do not build a cross-thread To-Do view.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-002 - Hierarchy With Bounded Leaf Outcomes

```yaml
plan_unit_id: TDR-002
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  Parent To-Dos are rollups carrying no independent work binding or outcome; leaves are executable outcomes and the only items work binds to. A leaf must be split when it contains multiple independent outcomes, when parts can succeed or fail independently, when parts can run concurrently, when different agents or tools suit different parts, when one part depends on another, when it spans major unrelated systems, or when it hides multi-day work. A well-formed leaf has one independently observable result, one principal assignment, one coherent tool and mutation scope, and one retry or block boundary, stated in expected_outcome. Sub-To-Dos are ordinary To-Dos with parent_todo_id set; a cycle in parent_todo_id or depends_on is rejected at write time.
gui_related: true
gui_classification_reason: Hierarchy and leaf granularity determine the rendered tree and its expansion behavior.
depends_on: [TDR-001]
unblocks: [TDR-003]
acceptance_criteria:
  - A parent carries no work binding and no independent outcome.
  - expected_outcome states one independently observable result for every leaf.
  - A parent or dependency cycle is rejected with a typed error.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: unbounded_todo_leaf_or_cyclic_graph
reasoning_tier: standard
context_scope: todo_runtime_hierarchy
implementation_surfaces:
  - Plans/ToDo_Runtime.md
node_compile_hint:
  mode: todo_hierarchy_contract
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:TODO-002
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#6.2
preserved_exact_tokens:
  - "parent_todo_id"
  - "expected_outcome"
negative_constraints:
  - Do not bind work to a parent To-Do.
  - Do not accept a cyclic parent or dependency graph.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-003 - Dependencies, Parallel Execution, And Out-Of-Order Admission

```yaml
plan_unit_id: TDR-003
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  depends_on controls admission: a leaf is runnable when every dependency is completed or skipped. parallel_group_id describes intended concurrency and grants no authority. Several leaves may be in_progress simultaneously and may start out of display order when dependencies permit; display order is never execution authority. Waiting on another To-Do is pending with a dependency, never blocked. Parent status derives from children -- any child in_progress makes the parent in_progress, all children completed or skipped with at least one completed makes the parent completed, all skipped makes the parent skipped, any blocked child with nothing running makes the parent blocked, otherwise the parent is pending -- and a parent is never completed by direct assertion while a child is unfinished.
gui_related: true
gui_classification_reason: Concurrent in-progress items must be individually indicated rather than collapsed into one current item.
depends_on: [TDR-002]
unblocks: [TDR-004]
acceptance_criteria:
  - Multiple leaves run concurrently and each updates independently.
  - A leaf admitted out of display order behaves correctly.
  - Waiting on a dependency renders as pending, not blocked.
  - A parent cannot complete while a child is unfinished.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: single_current_item_assumption
reasoning_tier: high
context_scope: todo_runtime_concurrency
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/Executor_Protocol.md
node_compile_hint:
  mode: todo_dependency_and_concurrency
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:TODO-003
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#6.3
preserved_exact_tokens:
  - "depends_on"
  - "parallel_group_id"
negative_constraints:
  - Do not assume one in-progress item.
  - Do not treat display order as execution order.
  - Do not mark a dependency wait as blocked.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-004 - Five-Value Status Enum Without Verification

```yaml
plan_unit_id: TDR-004
unit_type: constraint
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  The To-Do status enum is exactly pending, in_progress, completed, blocked, and skipped. There is no verifying, replanned, canceled, or superseded status, and no verification_state field, in this scope. Verification is not a To-Do property: when validation is needed it becomes its own explicit validation To-Do such as run the tests, inspect the output, confirm the rollback, or compare the expected state. blocked is reserved for genuine external, user, permission, authentication, resource, or failure conditions and always carries blocked_reason_ref.
gui_related: true
gui_classification_reason: This unit forbids a verification column or badge in every To-Do surface.
depends_on: [TDR-003]
unblocks: [TDR-005]
acceptance_criteria:
  - Only the five statuses exist in records, events, and projections.
  - No verification state or field appears in any user-visible surface.
  - A validation need produces its own To-Do rather than a status.
  - blocked always names its owner condition.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: verification_status_reintroduced
reasoning_tier: high
context_scope: todo_runtime_status_enum
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: todo_status_enum
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:TODO-004
  - pm-assistant-implementation-2026-09-02-recovered:TODO-005
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#6.4
preserved_exact_tokens:
  - "pending | in_progress | completed | blocked | skipped"
  - "verification_state"
negative_constraints:
  - Do not add a verification status or field.
  - Do not add canceled, replanned, or superseded statuses.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-005 - ToDoController Is The Sole Writer And Models Only Propose

```yaml
plan_unit_id: TDR-005
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  ToDoController is the sole writer of To-Do state and the only component permitted to change status. It
  owns stable item creation and update, parent/child and dependency validation, work-admission binding,
  transactional state changes, derived rollups, recovery and replay, and the thread projection. A model --
  assistant, subagent, Crew participant, or provider-native tool -- may propose add, split, reorder,
  dependency, skip, and reopen actions; the controller validates each proposal against the current graph
  and applies exact item changes or rejects with a typed error. A proposal never carries a status
  assertion the controller has not independently derived from a work binding and an accepted outcome
  receipt. Bulk completion without per-item evidence fails and applies nothing; a batch commits every
  validated change or none. App work bindings join actual thread/Computer/roots/scope and admitted
  Goal/Plan/Crew work. N25 conversion maps exact destination Plan steps/units/associations through this
  controller under fresh authority; copied statuses are not accepted outcomes.
gui_related: false
gui_classification_reason: This unit defines runtime write authority; its GUI effect is only that displayed status is trustworthy.
depends_on: [TDR-004]
unblocks: [TDR-006]
acceptance_criteria:
  - No component other than ToDoController writes status.
  - A model proposal asserting completion without a receipt is rejected and leaves the item unchanged.
  - Bulk completion without item evidence fails and applies no partial change.
  - Every accepted change validates against the current graph.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: whole_list_model_authority
reasoning_tier: high
context_scope: todo_runtime_controller
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/Tools.md
node_compile_hint:
  mode: todo_controller_authority
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:TODO-006"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#6.6"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "ToDoController"
negative_constraints:
  - Do not let a model replace the list and thereby set statuses.
  - Do not partially apply a rejected batch.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-006 - Individually Receipted Transitions And Outcome-Gated Completion

```yaml
plan_unit_id: TDR-006
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  Every status change writes one TodoTransition record carrying from_status, to_status, cause_kind, cause_ref, expected_revision, and committed_revision, and a transition whose expected_revision does not match the item's current revision is rejected. Admission of a durable assignment or tool batch moves an item to in_progress; only an accepted outcome receipt satisfying the item's expected_outcome or output contract moves it to completed. A tool call returning successfully is evidence about the tool and not about the outcome. There is no bulk status event: changing five items emits five todo.status_changed records so an audit can see which receipt justified each one.
gui_related: false
gui_classification_reason: This unit defines transition receipts; the GUI consequence is only that a completed item is genuinely complete.
depends_on: [TDR-005]
unblocks: []
acceptance_criteria:
  - Each status change has exactly one transition record with expected and committed revisions.
  - A stale expected_revision is rejected.
  - A successful tool call without outcome satisfaction does not complete an item.
  - Five item changes emit five separate status events.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: unreceipted_or_bulk_completion
reasoning_tier: high
context_scope: todo_runtime_transitions
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: todo_transition_receipts
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:TODO-007
  - pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#6.3
preserved_exact_tokens:
  - "pm.chat.todo_transition.v1"
  - "cause_kind"
negative_constraints:
  - Do not emit a bulk status event.
  - Do not complete an item from tool success alone.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-007 - Inline Completed Items And No Done Section

```yaml
plan_unit_id: TDR-007
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  To-Dos are Activity-only and are never rendered as transcript cards. The Activity hover preview shows completed over total, the currently in_progress items, the next runnable items, and a blocked count when nonzero. Activity Detail renders one hierarchical list in display order within each parent, with completed items remaining inline and in place with a filled dot and strike-through. There is no Done category, no source header, no verification column, no per-item progress percentage, and no single-current-item stepper. Parent expansion and collapse is local view state that writes no transition, concurrent in_progress items are indicated individually, and a blocked item shows its blocker detail.
gui_related: true
gui_classification_reason: This unit is the complete rendering contract for the To-Do Activity hover and detail surfaces.
depends_on: [TDR-001, TDR-004]
unblocks: []
acceptance_criteria:
  - Completed items remain inline with a filled dot and strike-through.
  - No Done section, source header, or verification column is rendered.
  - Parent toggle writes no transition and changes no status.
  - Concurrent in-progress items are individually visible.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
  - node tests/activity-detail-verify.mjs
risk_class: done_section_or_transcript_todo_card
reasoning_tier: standard
context_scope: todo_runtime_activity_projection
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: todo_activity_projection
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/todos.js (5.6 Pro prototype; behaviour reference only)"
  - pm-assistant-implementation-2026-09-02-recovered:TODO-008
  - pm-assistant-implementation-2026-09-02-recovered:04_GUI_IMPACTS.md#9
preserved_exact_tokens:
  - "strike-through"
  - "filled dot"
negative_constraints:
  - Do not add a Done section or move completed items.
  - Do not render To-Dos as transcript cards.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-008 - Provider-Native To-Do Reconciliation Without Authority Transfer

```yaml
plan_unit_id: TDR-008
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  A provider-native whole-list to-do tool is translated into a proposal, never into authority. Reconciliation matches proposed entries to existing items by stable identity first and then by a bounded title and position heuristic; matched items may receive title, order, dependency, and structure changes, unmatched entries become new pending items, and existing items absent from the proposal are retained and reported rather than deleted or completed. A proposed status change is accepted only where the controller can independently justify it from a work binding and an accepted outcome receipt; a proposal asserting completion without a receipt leaves the item unchanged and records a rejected-proposal entry. Where an adapter genuinely cannot express the canonical model the constraint is disclosed and the provider-native surface is disabled, redirected, or marked noncanonical.
gui_related: false
gui_classification_reason: Reconciliation is an adapter boundary; its GUI effect is that provider behavior cannot corrupt the visible list.
depends_on: [TDR-005]
unblocks: []
acceptance_criteria:
  - A provider proposal cannot delete or complete an existing item.
  - Items missing from a proposal are retained and reported.
  - A constrained adapter is disclosed as constrained, never as full control.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/todo-runtime-verify.mjs
risk_class: provider_native_todo_authority_transfer
reasoning_tier: high
context_scope: todo_runtime_provider_reconciliation
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/Tools.md
  - Plans/CLI_Bridged_Providers.md
node_compile_hint:
  mode: todo_provider_reconciliation
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:TODO-009
  - pm-assistant-implementation-2026-09-02-recovered:07_DRY_OWNERSHIP_MAP.md#6
preserved_exact_tokens:
  - "TodoWrite"
  - "noncanonical"
negative_constraints:
  - Do not let a provider whole-list call delete or complete canonical items.
  - Do not claim full control for a constrained adapter.
owner_hints:
  - Plans/ToDo_Runtime.md
```

### TDR-009 - Recovery, Replay, And Legacy To-Do Migration

```yaml
plan_unit_id: TDR-009
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  Recovery recomputes item status from durable TodoWorkBinding and TodoTransition records rather than from
  conversation context; a restart mid-run leaves an item in_progress with its binding intact and the
  controller transitions it exactly once when the executing owner reports the terminal result. Replay of a
  committed transition is idempotent on transition_id, and a binding reporting recovery_required leaves
  the item in_progress and surfaces the condition rather than silently completing or reverting. Migration
  drops verification state and creates an explicit validation To-Do where the verification was real work,
  maps replanned to pending or skipped with a recorded cause, maps canceled to skipped with a reason,
  drops source-group and done-category membership into the receipt, requires separately validated
  conversion of whole-list snapshots to per-item records, with import-marked transition representation
  still blocked by the cause-enum gap recorded in TDR-012, and splits cross-thread aggregations back to
  their owning threads, quarantining any item whose thread edge cannot validate. Migration never marks an
  item completed on the strength of a legacy snapshot alone. App recovery uses the same canonical
  controller facts and scope-specific owner/writer/Stop evidence. Conversion preserves original
  transitions and maps new destination work without replaying settled effects or manufacturing completion.
gui_related: false
gui_classification_reason: Recovery and migration are storage and controller operations with no surface of their own.
depends_on: [TDR-006]
unblocks: []
acceptance_criteria:
  - Status after restart is recomputed from bindings and transitions, not from context.
  - Replaying a committed transition changes nothing.
  - Migration creates explicit validation To-Dos rather than preserving a verification state.
  - Migration never completes an item from a whole-list snapshot.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py
  - python3 scripts/pm-plan-index.py validate
risk_class: fabricated_todo_completion_on_recovery_or_migration
reasoning_tier: high
context_scope: todo_runtime_recovery_and_migration
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: todo_recovery_and_migration
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:TODO-010"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#12.2"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#13"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "recovery_required"
  - "transition_id"
negative_constraints:
  - Do not recompute status from conversation context.
  - Do not complete an item during migration without item evidence.
owner_hints:
  - Plans/ToDo_Runtime.md
```

## 3. Contracts, Schemas, Events, Or Data Shapes

### Hierarchy and granularity

Parent To-Dos are rollups; they carry no independent work binding and no independent outcome. Leaves are executable outcomes and are the only items work binds to.

A leaf must be split when any of the following is true: it contains multiple independent outcomes; its parts can succeed or fail independently; its parts can run concurrently; different agents or tools suit different parts; one part depends on another; it spans major unrelated systems; or it hides multi-day work.

A well-formed leaf has exactly one independently observable result, one principal assignment, one coherent tool and mutation scope, and one retry or block boundary. `expected_outcome` states that observable result in the user's terms, because it is the thing completion is checked against.

Sub-To-Dos are ordinary To-Dos with `parent_todo_id` set. Nesting depth is bounded by product policy rather than by structure, and a parent may itself be a child. A cycle in `parent_todo_id` or in `depends_on[]` is rejected at write time with a typed error; the controller never accepts a graph it cannot admit.

ContractRef: ContractName:Plans/Contracts_V0.md

### Dependencies, concurrency, and admission

`depends_on[]` controls admission: a leaf is runnable when every dependency is `completed` or `skipped`. `parallel_group_id` describes intended concurrency for display and for the executor's benefit; it grants no authority of its own.

Several leaves may be `in_progress` simultaneously, and they may start out of display order when dependencies permit. The Activity list therefore shows more than one live item routinely, and a projection that assumes a single current item is wrong.

Waiting on another To-Do is `pending` with a dependency. It is **not** `blocked`. `blocked` is reserved for genuine external conditions — a user decision, a permission or authentication requirement, a missing resource, an unrecoverable failure — and always carries `blocked_reason_ref` naming the owner condition.

Parent status derives from children: any child `in_progress` makes the parent `in_progress`; all children `completed` or `skipped` with at least one `completed` makes the parent `completed`; all children `skipped` makes the parent `skipped`; any child `blocked` with no child running makes the parent `blocked`; otherwise the parent is `pending`. An explicit policy skip of a parent skips its remaining children with a recorded reason. A parent is never completed by direct assertion while a child is unfinished.

ContractRef: ContractName:Plans/Executor_Protocol.md

### Statuses

The status enum is exactly:

```text
pending | in_progress | completed | blocked | skipped
```

`pending` means not yet admitted, including waiting on a dependency. `in_progress` means work has been durably admitted for this item. `completed` means the item's expected outcome or output contract has been satisfied and an outcome receipt was accepted. `blocked` means an external condition named by `blocked_reason_ref` prevents progress. `skipped` means the item is no longer required, with a recorded reason.

Completion is not implied by a tool call returning successfully. A tool succeeding is evidence about the tool, not about the outcome. Completion requires that the item's `expected_outcome` or declared output contract be satisfied, and the controller records which receipt satisfied it.

### ToDoController

`ToDoController` is the sole writer of To-Do state. Every mutation goes through it, and it is the only component permitted to change `status`.

It owns stable item creation and update, parent/child and dependency validation, work-admission binding, transactional state changes, derived rollups, recovery and replay, and the thread projection.

A model — the assistant, a subagent, a Crew participant, or a provider-native To-Do tool — may **propose** add, split, reorder, dependency, skip, and reopen actions. The controller validates each proposal against the current graph and applies exact item changes, or rejects the proposal with a typed error. A proposal never carries a status assertion that the controller has not independently derived from work and receipts.

Transitions the controller admits, and their causes:

| Cause | Effect |
|---|---|
| assignment or tool batch durably admitted | `pending` → `in_progress` |
| required outcome receipt or evidence accepted | `in_progress` → `completed` |
| recoverable failed attempt | stays `in_progress`, or returns to `pending` under an explicit retry policy |
| genuine external block | any non-terminal status → `blocked` with `blocked_reason_ref` |
| block cleared | `blocked` → `pending` |
| no longer required | any non-terminal status → `skipped` with reason |
| child rollup | parent status derived per section 3 |
| explicit reopen | `completed` or `skipped` → `pending`, recorded with cause |

Every transition writes a `TodoTransition` record carrying `expected_revision` and `committed_revision`. A transition whose `expected_revision` does not match the item's current revision is rejected; the controller never applies a change computed against a stale view.

Bulk completion is refused. A request that would mark several items `completed` without a corresponding accepted outcome receipt for each item fails with a typed error and applies none of the changes. Partial application is not permitted: a batch either commits every validated item change or commits nothing.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md

### Records

`TodoItemV2` is the item record:

```yaml
schema_id: pm.chat.todo_item.v2
fields:
  todo_id: string
  project_id: string
  thread_id: string
  parent_todo_id: string|null
  title: string
  status: pending|in_progress|completed|blocked|skipped
  display_order: integer
  depends_on: [string]
  parallel_group_id: string|null
  plan_id: string|null
  plan_version: integer|null
  plan_step_ids: [string]
  planunit_ids: [string]
  goal_id: string|null
  expected_outcome: string|null
  active_work_ids: [string]
  blocked_reason_ref: string|null
  created_at: timestamp
  started_at: timestamp|null
  completed_at: timestamp|null
  revision: integer
negative_fields:
  - verification_state
  - source_group_label
  - done_category
```

`plan_id`, `plan_version`, `plan_step_ids`, `planunit_ids`, and `goal_id` are internal lineage. They enable "open the work" and "open the Plan step" navigation and audit. They must not produce a visible source group, a section header, or a filter chip that partitions the list by origin.

`TodoWorkBinding` ties a leaf to admitted work:

```yaml
schema_id: pm.chat.todo_work_binding.v1
fields:
  binding_id: string
  todo_id: string
  work_kind: primary_segment|subagent_assignment|crew_assignment|tool_batch|research|validation|artifact_generation
  work_id: string
  attempt_id: string
  expected_outcome: string|null
  admitted_at: timestamp
  terminal_result_ref: string|null
  state: admitted|running|succeeded|failed|cancelled|recovery_required
```

`TodoTransition` makes each status change individually receipted:

```yaml
schema_id: pm.chat.todo_transition.v1
fields:
  transition_id: string
  todo_id: string
  from_status: string
  to_status: string
  cause_kind: work_admitted|outcome_satisfied|dependency_changed|external_block|explicit_skip|retry|reopen|child_rollup
  cause_ref: string
  expected_revision: integer
  committed_revision: integer
  created_at: timestamp
```

A To-Do may aggregate several tightly related tool operations, and a Plan step or scoped PlanUnit may map to several To-Dos. Raw WorkNodes and PlanUnits are never rendered as To-Dos, and the To-Do list is never the scheduler database.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Plan_Document_System.md

### Exact commands and required result boundaries

| Command ID | Meaning | Required result boundary |
|---|---|---|
| `cmd.chat.todos.open` | Open the thread's To-Do Activity domain or detail panel | Navigation only; opening never changes an item status or revision. |
| `cmd.chat.todos.toggle_parent` | Expand or collapse a parent To-Do | Local view state only; it is never a status change and writes no transition. |
| `cmd.chat.todos.open_work` | Open the admitted work record bound to a leaf | Navigation only; returns the exact `work_id` and `attempt_id` under the executing owner. |

Item mutation itself is not a user-facing command in this scope: the user's list changes as a consequence of admitted work, model proposals validated by the controller, and Plan or Review promotion commands owned elsewhere. Where a future direct-edit surface is admitted, it must route through `ToDoController` with expected-revision checking and per-item transitions on the same terms as every other writer.

Every request carries `schema_id`, `schema_version`, command ID, command instance ID, `project_id`, `thread_id`, `todo_id` where applicable, expected item revision, actor, permission snapshot, idempotency key, source surface, and return route. Typed errors are `invalid_request`, `todo_not_found`, `stale_todo_revision`, `dependency_cycle`, `parent_cycle`, `outcome_evidence_required`, `bulk_completion_refused`, `command_not_registered`, `permission_denied`, `owner_unavailable`, or `cancelled`.

Until the central command catalog, Event Authority, and production wiring rows close for a given ID, its controls render disabled with `command_not_registered`. No page-local handler, alias, fixture, or toast may simulate success.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md

### Events

The required semantic event names are `todo.created`, `todo.updated`, `todo.work_bound`, `todo.status_changed`, `todo.dependency_changed`, `todo.reordered`, and `todo.removed_from_current_list`. All seven require central EventRecord registration and payload schemas before emission; until then the controller records only its typed result, receipt, and projection.

`todo.status_changed` carries `from_status`, `to_status`, `cause_kind`, `cause_ref`, `expected_revision`, and `committed_revision`. There is deliberately no bulk status event: a change to five items emits five `todo.status_changed` records, so an audit can see which receipt justified each one.

`todo.removed_from_current_list` records that an item left the current list without being completed or skipped — for example when a restructure supersedes it. It is not a deletion of history.

No event carries a verification state, a source group label, or a done category, because registering one would reintroduce a retired concept through the event catalog.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/storage-plan.md

### Historical Chat TODO mutation compatibility and future event mapping

DL-042 records the genuine user approval of LC-CHAT-TODO-MIGRATION option A at `2026-09-11T16:23:08.849454Z` (`LC-CHAT-TODO-MIGRATION-RESPONSE-001`). The approved option preserves `chat.plan_todo_updated` as historical readable identity. It is not an alias for any `todo.*` event. Historical envelopes, event identity, field spelling, old/new values and source attribution remain identifiable as their original record; readers never rewrite them in place, relabel them as controller outcomes, or manufacture an admitted work binding, revision, outcome receipt or completion from them. Historical readability applies under existing access, deletion and retention policy; it grants neither indefinite retention nor new append authority. The existing proposed static payload schema is a bounded shape reference, not evidence that historical records were emitted, centrally admitted, or all have that exact shape/version. Unknown or invalid historical shapes receive a truthful unsupported or invalid read result under Storage rules; they do not mutate the current list.

Future durable To-Do changes are emitted only by the `ToDoController`, after owner validation and central admission of the individually appropriate event families. The table maps the exact existing historical payload `field` values to future semantic handling, not to replay aliases. Tool proposals and legacy fields never bypass current graph, scope, work-evidence, permission or revision checks.

| Existing historical `field` operation | Future controller operation and candidate event after admission | Required boundary |
|---|---|---|
| `item_created` | Validated creation of one `TodoItemV2` → `todo.created` | Stable owning thread and item identity; a new proposal entry starts `pending`. A legacy embedded item is not copied wholesale into V2. |
| `item_removed` | Validated removal from the current list → `todo.removed_from_current_list` | Preserve historical identity; do not equate removal with completion, skip, physical deletion or cancellation of active work. Apply replacement disposition checks where relevant. |
| `title` | Validated current item title update → `todo.updated` | Change the current title against the expected revision; title matching is not scope or work identity. |
| `summary` | No established `TodoItemV2` destination | Retain historical readability. A future mutation remains unmapped until the owner defines its current destination; do not add a retired/unsupported field or silently fold it into title/expected_outcome. |
| `status` | Independently justified per-item transition → `todo.status_changed` | Exactly one `TodoTransition` per actual status change, with current cause, evidence and expected/committed revisions. No bulk status event; no bare historical or provider status assertion. |
| `dependencies` | Validated change to current `depends_on` → `todo.dependency_changed` | Validate candidate graph and exact thread edges before atomic commit. Preserve historical spelling in historical records; no blind field rename during replay. |
| `order_index` | Validated change to current `display_order` → `todo.reordered` | Display order only; do not infer or modify dependency, parent, parallel group or status. Preserve original field spelling in historical records. |
| `owner_hint` | No established `TodoItemV2` destination | Retain historical readability. A hint cannot create or rebind `TodoWorkBinding`; the current work owner and admission evidence must supply exact binding identity. |
| `verification_hint` | No established `TodoItemV2` destination | Retain historical readability without reviving verification state, columns, or completion authority. Where verification is actual work, use the existing migration rule for a separate validation To-Do and recorded lineage. A hint alone proves neither work nor outcome. |
| `notes` | No established `TodoItemV2` destination | Retain historical readability. Neither notes nor their edits imply a status transition; no new current field is created by this mapping. |

Current work admission has no direct historical `field` operation: a validated `TodoWorkBinding` uses `todo.work_bound` after admission; any resulting status change also has its own `TodoTransition` and `todo.status_changed`. Do not infer binding from `owner_hint`, title or position. The controller's existing add, split, reorder, dependency, skip and reopen proposals are decomposed into their actual validated per-item creations, updates, removals, binding changes and transitions. There is no new split, replacement or bulk status event. A split/restructure preserves or explicitly resolves active work through the existing list replacement disposition; it never silently drops an omitted item.

The status transition causes remain exactly `work_admitted`, `outcome_satisfied`, `dependency_changed`, `external_block`, `explicit_skip`, `retry`, `reopen`, and `child_rollup`. A recoverable attempt with unchanged status produces no invented status transition. A rollup that actually changes a parent status is individually recorded against current graph membership. Reopen, skip, external block, unblock and retry retain their existing cause/evidence rules; none is an unconditional conversion from a legacy string. Bulk completion without an accepted outcome receipt for each item fails atomically.

Currentness is checked using current list revision, expected item revision, exact work binding, Plan version and run epoch where applicable. Late or stale inputs remain rejected evidence and never overwrite current state by timestamp. An atomic list replacement retains, rebinds, cancels at a safe boundary, or refuses each active work reference before committing; provider whole-list snapshots remain proposals. Rejected proposals emit no successful mutation event. Opening To-Do Activity, toggling a parent, opening work and `todoread` are non-mutating and emit no To-Do mutation event.

Each of the seven named future event families requires its own central registration, closed versioned payload schema, producer/consumer/projector and checkpoint bindings, replay/idempotency semantics and retention policy before EventRecord emission. This approval supplies no missing binding identifiers and admits no family by itself. Until the affected families and atomic transaction/replay contract are admitted, the controller uses only the already specified typed result, receipt and projection boundaries; it does not fall back to new `chat.plan_todo_updated` appends or simulate durable events. A compound mutation cannot partially publish an admitted subset as a complete durable mutation history. The owner admission must define complete atomic visibility for all affected event records and projections before execution consumes a revised list.

Historical conversion into current state is a separately receipted, validated migration, not event aliasing. It cannot synthesize outcome satisfaction or a completed item from a whole-list snapshot. Historical records retain their identity even where a migration receipt links to current records. Existing legacy conversion prose that requests `cause_kind=import` does not authorize that value: the current `TodoTransition.cause_kind` enum excludes `import`. That import representation remains a technical contract gap and must be closed explicitly before synthesizing such transitions.


### TDR-012 - Historical Chat TODO Identity And Future Mutation Mapping

```yaml
plan_unit_id: TDR-012
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  DL-042 preserves chat.plan_todo_updated as historical readable identity without automatic aliasing or new legacy append authority. The adjacent per-operation mapping is normative: item_created maps to todo.created, item_removed to todo.removed_from_current_list, title to todo.updated, independently justified status to todo.status_changed, dependencies to current depends_on and todo.dependency_changed, and order_index to current display_order and todo.reordered. Historical summary, owner_hint, verification_hint, and notes have no established TodoItemV2 destination and remain explicit technical gaps. Current work admission uses todo.work_bound with an exact TodoWorkBinding; it is never inferred from historical hints. Each future event requires separate central admission and complete schema, append, replay, retention, projection and checkpoint bindings before emission. Historical reads preserve original identity and never manufacture current revisions, bindings or outcome proof. Controller proposal-only, graph/currentness, per-item evidence, atomic mutation and no-bulk-status rules remain unchanged. The existing import cause representation remains a technical gap because import is absent from the current TodoTransition cause enum.
gui_related: false
gui_classification_reason: This amendment defines event migration and authority boundaries without changing current GUI behavior.
depends_on: [TDR-005, TDR-007, TDR-008, TDR-009]
unblocks: []
acceptance_criteria:
  - All ten historical field operations retain readable original identity and have an explicit mapped or unresolved current destination.
  - Historical read, provider proposal and permission approval cannot assert current status, revisions, work bindings or completion evidence.
  - Every future event remains emission-gated until its individual central admission and complete bindings are established.
  - Compound mutations cannot publish an admitted subset as complete durable history; stale events never overwrite current state by timestamp.
  - No missing import cause, payload field, consumer, projector or checkpoint identifier is synthesized by this approval.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
risk_class: todo_event_migration_authority_drift
reasoning_tier: high
context_scope: todo_historical_event_compatibility
implementation_surfaces: [Plans/ToDo_Runtime.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/assistant-chat-design.md, Plans/Tools.md]
node_compile_hint: {mode: todo_event_migration_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-042
  - LC-CHAT-TODO-MIGRATION-RESPONSE-001
preserved_exact_tokens:
  - chat.plan_todo_updated
  - item_created
  - item_removed
  - title
  - summary
  - status
  - dependencies
  - order_index
  - owner_hint
  - verification_hint
  - notes
negative_constraints:
  - Do not automatically alias historical events or emit new legacy events as an admission fallback.
  - Do not create bulk status events, restore retired fields, or relax controller proposal-only authority.
  - Do not treat this mapping approval as registry admission or allocation of missing runtime binding identifiers.
owner_hints: [Plans/ToDo_Runtime.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/assistant-chat-design.md, Plans/Tools.md]
```

ContractRef: ContractName:Plans/Decision_Log.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Tools.md

## 4. Integration Surfaces

### Provider-native To-Do reconciliation

Several providers expose a native to-do or task tool that replaces the whole list on every call. Puppet Master owns the canonical list. A provider-native call is translated into a **proposal**, never into authority.

Reconciliation matches proposed entries to existing items by stable identity first, then by a bounded title and position heuristic. Matched items may receive title, order, dependency, and structure changes. Unmatched proposed entries become new `pending` items. Existing items absent from the proposal are **not** deleted and **not** completed; they are retained and reported, because a provider that forgets an item must not be able to erase it.

A proposed status change is accepted only where the controller can independently justify it from a work binding and an accepted outcome receipt. A proposal that asserts `completed` with no receipt leaves the item as it was and records a rejected-proposal entry.

Where the adapter genuinely cannot express the canonical model, the constraint is disclosed rather than hidden, and the provider-native surface is disabled, redirected, or marked noncanonical per `Plans/CLI_Bridged_Providers.md`. No adapter is described as having full control when it does not.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md

### Activity projection

To-Dos are Activity-only. They are never rendered as transcript cards.

The Activity bar hover preview shows the completed-over-total summary, the currently `in_progress` items, the next runnable items, and a blocked count when it is nonzero. It shows no verification state and no source grouping.

Activity Detail renders one hierarchical list in `display_order` within each parent. Completed items remain **inline**, in place, with a filled dot and strike-through — there is no Done section and no reordering of completed work to the bottom. Parents expand and collapse as local view state. Concurrent `in_progress` items are individually indicated rather than collapsed into one "current" item. A `blocked` item shows its blocker detail from `blocked_reason_ref`. Where useful, a leaf links to its active work, subagent, or artifact through `cmd.chat.todos.open_work`, offered as Open work in the item's selected detail; rows carry no buttons (DL-147).

The panel must not show a Done category, source headers, a verification column, a per-item progress percentage, or a single-current-item stepper.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md

## 5. Validation And Acceptance

### Verification

Structural tests validate the schema and fixtures, the absence of every negative field, the five-value status enum, dependency and parent cycle rejection, expected-revision rejection, and the parent rollup derivation table.

Behavioral tests must prove that several leaves can be `in_progress` at once and update immediately from admitted work; that a leaf starting out of display order is admitted correctly; that a tool call succeeding without the expected outcome does not complete an item; that a bulk completion without per-item evidence fails and applies nothing; that a provider-native whole-list proposal cannot delete or complete an existing item; that a restart recovers status from bindings and transitions rather than conversation context; and that replaying a committed transition changes nothing.

Negative tests must prove that no surface shows a Done section, a source group, or a verification state; that waiting on a dependency renders as `pending` and not `blocked`; and that a parent cannot complete while a child is unfinished.

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Progression_Gates.md

## 6. Plan-To-Node Readiness

This document authorizes no WorkNodes, NodeSeeds, executable queues, runtime dispatch, or implementation files. A To-Do is user-visible current work and is never the scheduler database; raw WorkNodes and PlanUnits are never rendered as To-Dos. Every command in this document remains `handler_unavailable` until the central catalog, Event Authority, storage registration, and production wiring close.

## 7. Deferred, Retired, Compatibility, And Non-Goals

### Recovery, replay, and migration

Recovery recomputes item status from durable `TodoWorkBinding` and `TodoTransition` records rather than from conversation context. A restart mid-run leaves an item `in_progress` with its binding intact; the executing owner reports the attempt's terminal result and the controller then transitions the item exactly once. Replay of an already-committed transition is idempotent on `transition_id`.

A binding whose work owner reports `recovery_required` leaves the item `in_progress` and surfaces the recovery condition; it never silently completes and never silently reverts.

Migration from the previous model:

- items carrying a verification state are migrated with that field dropped and, where the verification was real work, a separate explicit validation To-Do is created with a recorded lineage ref;
- items carrying a `replanned` status map to `pending` with a recorded cause, or to `skipped` where the item is genuinely no longer required;
- items carrying `canceled` map to `skipped` with a recorded reason;
- source-group labels and done-category membership are dropped and recorded in the migration receipt;
- whole-list snapshot conversion requires per-item records and separately receipted migration; the previous requirement for synthesized transitions whose `cause_kind` is an import remains unimplemented contract lineage because `import` is absent from the closed cause enum (TDR-012). Do not synthesize these transitions until that representation is explicitly closed, and never substitute `outcome_satisfied`;
- cross-thread aggregations are split back to their owning threads, and an item whose thread edge cannot validate quarantines rather than being assigned to a guess.

Migration never marks an item `completed` on the strength of a legacy whole-list snapshot alone.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## 8. Source Lineage And Governance

This document was compiled from the approved Puppet Master Assistant redesign packet `pm-assistant-implementation-2026-09-02-recovered`, whose captured conversation decisions are the controlling authority, followed by `Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md` and then older `Plans/**`. Registration is recorded in `Plans/00-plans-index.md` under the 2026-09-03 entry and routed in `Plans/Crosswalk.md`. Generated governance is refreshed by its owner scripts after live owner documents stabilize and is never hand-edited to make a gate pass.

## Additive Correction v4 — To-Do Graph And List-Replacement Integrity (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` (`TDG-001..016`) to this owner.
It is additive: the accepted v2 design — one thread-local hierarchical list, bounded leaf
outcomes, sub-To-Dos, dependencies, parallel and out-of-order execution, individually receipted
transitions, inline completed strike-through, and **no** verification status, source groups, or
separate Done section — stays exactly as it is.

### TDG-001..005 — Graph validation fails closed

`ToDoController` validates a candidate graph **before** commit and rejects the whole mutation
on any of the following. Nothing partial is written, and nothing is silently repaired.

| Rejected condition | Typed result |
|---|---|
| An item names itself as parent | `invalid_graph` with `self_parent_ids` |
| A parent/child cycle of any length | `invalid_graph` with `parent_cycles` |
| A dependency cycle, including one spanning sibling branches | `invalid_graph` with `dependency_cycles` |
| A parent, dependency, or work binding in another thread | `invalid_graph` with `cross_thread_refs` |
| An unknown or duplicate item ID or reference | `invalid_graph` with `unknown_refs` |

```text
pm.todo.graph_validation_result.v1
  thread_id, candidate_revision, valid,
  self_parent_ids[], parent_cycles[], dependency_cycles[],
  unknown_refs[], cross_thread_refs[]
```

Cycle detection runs over the candidate graph itself, not over rendered nesting depth. A missing
referenced item is never auto-created. To-Dos stay current-thread local and thread identity is
exact; a title or a Plan name is never a scope.

### TDG-006 — Display order is not dependency

Reordering changes `display_order` and nothing else. Dependencies, parallel groups, and parent
links are untouched, out-of-order execution stays possible, and dependency is never inferred
from visible numbering.

### TDG-007..009 — Replacing the list is an owner transaction

Replacing the current thread list is one atomic owner operation, permitted only for initial
materialisation or an explicit validated restructuring. A provider `TodoWrite`-style whole-list
snapshot is a **proposal**: it cannot directly invoke replacement and is never runtime authority.

Before the new list commits, every active work reference is classified:

```text
pm.todo.list_replacement_disposition.v1
  thread_id, old_revision, new_revision,
  retained[]   item survives with identity intact
  rebound[]    work moves to a new item, exact work binding preserved
  canceled[]   work stopped at a safe boundary, cancellation receipted
  refused[]    replacement rejected because the work cannot be safely handled
  active_work_refs[]
```

No active work is orphaned, and an in-progress item's identity is never deleted while its work
continues. Retained and rebound work keeps its exact work binding and receives the new current
item and list revisions, so later events target the current revision. Binding is by identity,
never by matching titles.

### TDG-010..012 — Currentness beats timestamps

A late status event is applied only when the current list revision, item revision, work binding,
Plan version, and run epoch all still match. A stale event is retained as rejected evidence and
never applied; last-write-wins by timestamp is prohibited.

A historical child removed from the graph cannot later mutate the current parent's derived
state. Parent rollup reads current graph membership only, and no hidden stale edge stays active.

Parent status is derived from current required children. A parent cannot be bulk-completed while
a required leaf is unresolved, and a provider cannot mark a parent and its children complete in
one unsupported snapshot. Individual leaf outcomes stay auditable.

### TDG-013 — Large hierarchies are preserved, not capped

Large hierarchical lists use the existing virtualization and preserve every item. The compact
hover may summarise; full Activity may not truncate. Search and expand retain stable identities,
and the number of To-Dos is never capped to simplify rendering.

### TDG-014 — Validation stays an ordinary To-Do, and the name says so

Validation work remains an ordinary To-Do wherever it is needed. No verification field, status,
badge, group, or `todo-verify` product concept is introduced, and `verifying` is not revived.

The correction renames the ambiguous test label: what was `todo-verify` is `todo-runtime-verify`.
The rename is naming hygiene only. The old filename is not a licence to reintroduce a
verification status.

### TDG-015..016 — Leaf outcomes and quota waits

Every completed leaf retains one item-level outcome, cause, and evidence reference — including
purely conversational work that produced no tool receipt. Completion is never an untraceable
bulk mutation, and a test receipt is not required for a conversational outcome.

A quota or execution-window wait leaves an admitted in-progress item `in_progress` with the run
wait state attached. Resume continues the same binding. An item becomes `blocked` only when the
item itself has a genuine blocker; a Usage wait is not a blocker.

## Notebook Promotion Boundary Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Working Notebook content reaches the To-Do list only through the existing `ToDoController` proposal path: a note may propose a To-Do, and the controller validates that proposal exactly like any other — a proposal never carries a status assertion the controller has not independently derived from a work binding and an accepted outcome receipt. Note text, checkpoint references, or capsule content never directly change item status, structure, or ordering, and a rejected promotion leaves the original note unchanged with truthful state.

```yaml
plan_unit_id: TDR-010
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: Notebook-to-To-Do promotion runs only through ToDoController proposal validation with lineage back to the source note revision. Note text never directly changes item status or structure, never carries a status assertion the controller has not independently derived, and a rejected promotion leaves the note with truthful state.
gui_related: false
gui_classification_reason: To-Do authority semantics are runtime behavior, not GUI work.
depends_on: [TDR-005, WN-011]
unblocks: []
acceptance_criteria:
  - A note cannot mark a task complete; only receipted controller transitions can.
  - Rejected promotion leaves the note unchanged and truthful.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: authority_bypass
reasoning_tier: standard
context_scope: todo_runtime
implementation_surfaces: [Plans/ToDo_Runtime.md, Plans/Working_Notebook.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-N13
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I03
preserved_exact_tokens: ["ToDoController", "proposal", "receipted"]
negative_constraints:
  - Do not let note writes mutate To-Do state outside the controller.
owner_hints: [Plans/ToDo_Runtime.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Working_Notebook.md

## Cumulative v3 To-Do Presentation and Hierarchy Specification (2026-09-07)

This section incorporates the cumulative To-Do hover preview architecture, concise information
hierarchy, and surface projection standards in accordance with APR-005, APR-008, APR-034, and
APR-059.

### 9. Single Bounded Hover Surface and Concise Detail Hierarchy (APR-005, APR-008)

- **Single Outer Hover Surface (APR-005):** The To-Do hover preview renders within exactly one
  bounded, non-scrolling outer surface. Nested floating panels, secondary popovers, and duplicated
  DOM trees are strictly eliminated. Previews display a compact snapshot of active and upcoming
  tasks with an overflow counter row that directly navigates to the full-size Activity Detail (G1/G2; F3-535, ACD-453/ACD-506) on click.
- **Concise Information Hierarchy (APR-008):** To-Do Activity Detail prioritizes immediate
  actionability:
  1. *Primary Visibility:* Task title, state glyph (pending, in-progress, completed with strike-through,
     blocked), ownership assignment (only when an explicit agent or persona is assigned), and the
     next immediate action.
  2. *Secondary Disclosure:* Execution metadata, attempt history, dependency links, and tool
     receipts are placed behind deliberate disclosure toggles.
  3. *Inline Completion:* Completed items remain inline within the hierarchy with a filled dot and
     strike-through typography. Separate "Done" sections, verification badges, or artificial groupings
     are forbidden.
- **Prohibition of Decorative Stripes (APR-034):** Decorative left-edge accent borders, stripes,
  and pseudo-element highlights are removed throughout To-Do surfaces, enforcing clean uniform
  perimeters. Functional indentation and tree hierarchy connectors are explicitly preserved.
- **Visual Alignment and Typography (APR-059):** Task rows enforce consistent baseline alignment,
  proportional typography, and aligned action glyphs across all task states.
- **Reference-Layout Supersession (USER-REFERENCE-LAYOUT-ROLLBACK-20260908):** Per user correction
  USER-REFERENCE-LAYOUT-ROLLBACK-20260908, To-Do Activity Detail presentation restores native card and
  hierarchy presentation rather than reference-derived forced flat-row CSS, preserving visual baseline
  alignment, inline completion (filled dot + strike-through), single bounded hover preview without nested
  panels, disclosures, and zero decorative left stripes. Scoped exception (2026-10-08, DL-147, FinalGUISpec
  F3-593): each row is one line in the To-Do hover preview's checklist form, inside the native panel, with the
  ownership assignment shown only when an explicit agent or Persona is assigned and no Start work or Run work
  control; the next immediate action reads as the row's status word and the selected item's Open work.

```yaml
plan_unit_id: TDR-011
unit_type: requirement
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: >-
  To-Dos project a single bounded hover preview without nested panels or internal scrolling, routing
  overflow clicks directly to full-size Activity Detail (G1/G2; F3-535, ACD-453/ACD-506). To-Do Activity Detail prioritizes task title,
  state, assigned ownership, and next action, placing secondary technical metadata behind deliberate
  disclosures. Completed items remain inline with a filled dot and strike-through with no separate Done
  heading or decorative left-edge accent stripes.
gui_related: true
gui_classification_reason: Governs To-Do hover preview surfaces, detail information hierarchy, and visual presentation.
depends_on: [TDR-010]
unblocks: []
acceptance_criteria:
  - Exactly one outer hover surface renders for To-Do previews with no nested panels.
  - Task detail prioritizes title, state, ownership, and next action; technical metadata is behind disclosures.
  - Completed items render inline with filled dot and strike-through without a separate Done section.
  - Decorative left-edge accent stripes are eliminated while functional tree connectors remain.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: todo_surface_nesting_or_visual_stripe_regression
reasoning_tier: standard
context_scope: todo_ui_projection
implementation_surfaces:
  - Plans/ToDo_Runtime.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: todo_ui_specification
  create_worknodes: false
source_lineage:
  - APR-005
  - APR-008
  - APR-034
  - APR-059
preserved_exact_tokens:
  - "single bounded hover"
  - "inline completion"
  - "filled dot"
negative_constraints:
  - Do not render nested floating panels for To-Do previews.
  - Do not create a separate Done heading or group for completed tasks.
  - Do not render decorative left-edge accent stripes on To-Do rows.
owner_hints:
  - Plans/ToDo_Runtime.md
```

ContractRef: ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/FinalGUISpec.md


## TDR-1575 — `todo.created`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1575
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.created@1.0.0, the adjacent twelve-criterion contract binds the already specified
  fact: ToDoController validates a proposal and atomically creates one new pending TodoItemV2 in the sole thread-local
  list. Stable item identity and graph edges are checked first; no cross-thread aggregation or whole-list model
  authority. Newly authored technical bindings follow deck-1 4b A (DL-411) and the documented exact-family search.
  Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.created@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-686 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.created
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.created@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-686 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController validates a proposal and atomically creates one new pending TodoItemV2 in the sole thread-local list. Stable item identity and graph edges are checked first; no cross-thread aggregation or whole-list model authority. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1575, persistence is SP-1575.
3. **Producer.** Sole producer `ToDoController::created` calls `storage.w3h.todo_created.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_created`, `commit_todo_created`, `resolve_todo_created_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_created.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.created` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1575`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController validates a proposal and atomically creates one new pending TodoItemV2 in the sole thread-local list. Stable item identity and graph edges are checked first; no cross-thread aggregation or whole-list model authority. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated created source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_created.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.created`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.created` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1575, ContractName:Plans/storage-plan.md#SP-1575, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1576 — `todo.dependency_changed`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1576
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.dependency_changed@1.0.0, the adjacent twelve-criterion contract binds the already
  specified fact: ToDoController validates the full candidate graph and atomically changes current depends_on edges
  of one item. Reject self/unknown/cross-thread refs and cycles before any commit. Dependency is independent of
  display order; a resulting status change is individually receipted separately. Newly authored technical bindings
  follow deck-1 4b A (DL-411) and the documented exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.dependency_changed@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-687 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.dependency_changed
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.dependency_changed@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-687 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController validates the full candidate graph and atomically changes current depends_on edges of one item. Reject self/unknown/cross-thread refs and cycles before any commit. Dependency is independent of display order; a resulting status change is individually receipted separately. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1576, persistence is SP-1576.
3. **Producer.** Sole producer `ToDoController::dependency_changed` calls `storage.w3h.todo_dependency_changed.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_dependency_changed`, `commit_todo_dependency_changed`, `resolve_todo_dependency_changed_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_dependency_changed.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.dependency_changed` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1576`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController validates the full candidate graph and atomically changes current depends_on edges of one item. Reject self/unknown/cross-thread refs and cycles before any commit. Dependency is independent of display order; a resulting status change is individually receipted separately. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated dependency_changed source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_dependency_changed.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.dependency_changed`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.dependency_changed` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1576, ContractName:Plans/storage-plan.md#SP-1576, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1577 — `todo.removed_from_current_list`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1577
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.removed_from_current_list@1.0.0, the adjacent twelve-criterion contract binds
  the already specified fact: ToDoController records removal from current graph membership without completion, skip
  or deletion of history. A replacement transaction classifies all active work as retained/rebound/cancelled-at-safe-boundary/refused
  before commit; no work is orphaned. Historical removed edges cannot later mutate parent rollup. Newly authored
  technical bindings follow deck-1 4b A (DL-411) and the documented exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.removed_from_current_list@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-688 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.removed_from_current_list
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.removed_from_current_list@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-688 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController records removal from current graph membership without completion, skip or deletion of history. A replacement transaction classifies all active work as retained/rebound/cancelled-at-safe-boundary/refused before commit; no work is orphaned. Historical removed edges cannot later mutate parent rollup. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1577, persistence is SP-1577.
3. **Producer.** Sole producer `ToDoController::removed_from_current_list` calls `storage.w3h.todo_removed_from_current_list.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_removed_from_current_list`, `commit_todo_removed_from_current_list`, `resolve_todo_removed_from_current_list_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_removed_from_current_list.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.removed_from_current_list` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1577`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController records removal from current graph membership without completion, skip or deletion of history. A replacement transaction classifies all active work as retained/rebound/cancelled-at-safe-boundary/refused before commit; no work is orphaned. Historical removed edges cannot later mutate parent rollup. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated removed_from_current_list source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_removed_from_current_list.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.removed_from_current_list`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.removed_from_current_list` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1577, ContractName:Plans/storage-plan.md#SP-1577, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1578 — `todo.reordered`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1578
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.reordered@1.0.0, the adjacent twelve-criterion contract binds the already specified
  fact: ToDoController changes only display_order in the current parent/thread scope. Preserve dependencies, parent
  links, parallel groups, active work and status. Display order neither authorizes execution nor imposes a single
  in-progress item. Newly authored technical bindings follow deck-1 4b A (DL-411) and the documented exact-family
  search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.reordered@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-689 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.reordered
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.reordered@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-689 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController changes only display_order in the current parent/thread scope. Preserve dependencies, parent links, parallel groups, active work and status. Display order neither authorizes execution nor imposes a single in-progress item. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1578, persistence is SP-1578.
3. **Producer.** Sole producer `ToDoController::reordered` calls `storage.w3h.todo_reordered.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_reordered`, `commit_todo_reordered`, `resolve_todo_reordered_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_reordered.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.reordered` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1578`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController changes only display_order in the current parent/thread scope. Preserve dependencies, parent links, parallel groups, active work and status. Display order neither authorizes execution nor imposes a single in-progress item. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated reordered source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_reordered.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.reordered`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.reordered` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1578, ContractName:Plans/storage-plan.md#SP-1578, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1579 — `todo.status_changed`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1579
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.status_changed@1.0.0, the adjacent twelve-criterion contract binds the already
  specified fact: ToDoController commits exactly one individually receipted TodoTransition per actual status change.
  Cause is one of the eight existing values. Completion requires item-level accepted outcome evidence (including
  conversational outcome, not necessarily a tool receipt); tool success alone is insufficient. Parent rollup uses
  current required children; dependency wait is pending, and quota wait leaves admitted in_progress work in_progress.
  Bulk completion without each item’s proof fails atomically. Newly authored technical bindings follow deck-1 4b
  A (DL-411) and the documented exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.status_changed@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-690 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.status_changed
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.status_changed@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-690 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController commits exactly one individually receipted TodoTransition per actual status change. Cause is one of the eight existing values. Completion requires item-level accepted outcome evidence (including conversational outcome, not necessarily a tool receipt); tool success alone is insufficient. Parent rollup uses current required children; dependency wait is pending, and quota wait leaves admitted in_progress work in_progress. Bulk completion without each item’s proof fails atomically. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1579, persistence is SP-1579.
3. **Producer.** Sole producer `ToDoController::status_changed` calls `storage.w3h.todo_status_changed.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_status_changed`, `commit_todo_status_changed`, `resolve_todo_status_changed_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_status_changed.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.status_changed` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1579`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController commits exactly one individually receipted TodoTransition per actual status change. Cause is one of the eight existing values. Completion requires item-level accepted outcome evidence (including conversational outcome, not necessarily a tool receipt); tool success alone is insufficient. Parent rollup uses current required children; dependency wait is pending, and quota wait leaves admitted in_progress work in_progress. Bulk completion without each item’s proof fails atomically. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated status_changed source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_status_changed.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.status_changed`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.status_changed` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1579, ContractName:Plans/storage-plan.md#SP-1579, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1580 — `todo.updated`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1580
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.updated@1.0.0, the adjacent twelve-criterion contract binds the already specified
  fact: ToDoController validates an actual current item content update against the expected revision; the historical
  title operation maps here. Unsupported summary/owner_hint/verification_hint/notes do not become new fields, work
  bindings or status authority. Status/dependency/order changes use their own actual per-item facts. Newly authored
  technical bindings follow deck-1 4b A (DL-411) and the documented exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.updated@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-691 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.updated
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.updated@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-691 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController validates an actual current item content update against the expected revision; the historical title operation maps here. Unsupported summary/owner_hint/verification_hint/notes do not become new fields, work bindings or status authority. Status/dependency/order changes use their own actual per-item facts. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1580, persistence is SP-1580.
3. **Producer.** Sole producer `ToDoController::updated` calls `storage.w3h.todo_updated.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_updated`, `commit_todo_updated`, `resolve_todo_updated_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_updated.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.updated` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1580`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController validates an actual current item content update against the expected revision; the historical title operation maps here. Unsupported summary/owner_hint/verification_hint/notes do not become new fields, work bindings or status authority. Status/dependency/order changes use their own actual per-item facts. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated updated source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_updated.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.updated`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.updated` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1580, ContractName:Plans/storage-plan.md#SP-1580, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## TDR-1581 — `todo.work_bound`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: TDR-1581
unit_type: interface_contract
status: accepted
owner_doc: Plans/ToDo_Runtime.md
canonical_text: 'For exactly todo.work_bound@1.0.0, the adjacent twelve-criterion contract binds the already specified
  fact: ToDoController attaches the genuine TodoWorkBinding of one admitted leaf with exact work_id/attempt_id,
  expected outcome and owner admission receipt. Never infer binding from a title, hint, source note or provider
  status. Any resulting real status transition has its own TodoTransition and todo.status_changed. Newly authored
  technical bindings follow deck-1 4b A (DL-411) and the documented exact-family search. Registry membership was absent at preparation; criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.

  Current registration (2026-11-19): consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, unresolved retention, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN. Registration confers no owner adoption, effect, checkpoint permission or governance seal.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- TDR-001
- TDR-005
- TDR-007
- TDR-008
- TDR-009
- TDR-012
unblocks: []
acceptance_criteria:
- The exact family `todo.work_bound@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-692 and retains each original owner boundary.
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
- Plans/ToDo_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- todo.work_bound
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/ToDo_Runtime.md
```

1. **Membership/version.** `todo.work_bound@1.0.0` was prepared without admission, a registry append or a native writer. Select the exact Application and Project row and source edition under DL-692 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: ToDoController attaches the genuine TodoWorkBinding of one admitted leaf with exact work_id/attempt_id, expected outcome and owner admission receipt. Never infer binding from a title, hint, source note or provider status. Any resulting real status transition has its own TodoTransition and todo.status_changed. Reuse TDR-001, TDR-005, TDR-007, TDR-008, TDR-009, TDR-012; payload binding is CV-1581, persistence is SP-1581.
3. **Producer.** Sole producer `ToDoController::work_bound` calls `storage.w3h.todo_work_bound.append.v1@1.0.0`. Source is TDR-001..009/012 original TodoItemV2, candidate graph, TodoWorkBinding and individually receipted TodoTransition or replacement disposition; explicit null Project application thread keeps identical thread-local authority. The source adapter methods `prepare_todo_work_bound`, `commit_todo_work_bound`, `resolve_todo_work_bound_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths. For this exact ToDo family in a compound mutation, compute the required event components from the actual validated controller before/after graph, bindings and transitions, never from a caller-supplied slot list. Preflight admission of every affected exact family before the domain mutation. The owner commits all resulting per-family journals with its one original body transaction; append the complete correlated cohort in one SP-347 durable group. A dependent acknowledgement or read claiming complete mutation history waits for the whole authenticated group and all original member receipts, never an admitted subset or partial prefix. An unavailable member fences publication and dependent consumption without repeating the accepted owner body.
4. **Payload.** `Plans/event_payloads/w3h/todo_work_bound.schema.json#/$defs/payload` is this family’s closed 1.0.0 schema. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `todo.work_bound` and exact `todo_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-CHAT-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G20` (DL-401). The exact RP-CHAT-THREAD-LIFETIME@1.0.0 object landed on main in 26cd8a3aeb, byte-identical to the reviewed 2663667e14 object, and this branch's Storage registry carries it unchanged; its Case L-3 owner text arrives with the batch rebase. Do not substitute Goal lifetime or indefinite audit. 250,000/thread rolls to a linked continuation, never drops old history. Chat deletion hides immediately, purges within 24 hours and backups within 30 days; holds delay physical purge without restoring visibility. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-CHAT-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1581`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** ToDoController attaches the genuine TodoWorkBinding of one admitted leaf with exact work_id/attempt_id, expected outcome and owner admission receipt. Never infer binding from a title, hint, source note or provider status. Any resulting real status transition has its own TodoTransition and todo.status_changed. Extra family-specific predicates: todo_thread: exact current thread/list/item identity, no focus or title join; todo_currentness: current list/item revision and applicable binding/Plan version/run epoch agree before commit; todo_graph: candidate graph has no self/cycle/unknown/cross-thread refs; todo_effect: genuine individually validated work_bound source result; todo_evidence: status/work/outcome/replacement claims have their own exact owner evidence; todo_atomic: compound mutation publishes all affected facts together or none. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.todo_work_bound.recovery_read.v1@1.0.0`, called by `ToDoController` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`todo.work_bound`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `todo.work_bound` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1581, ContractName:Plans/storage-plan.md#SP-1581, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286
