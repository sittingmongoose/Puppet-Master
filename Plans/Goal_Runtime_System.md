# Goal Runtime System

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document owns native Goal Mode runtime behavior, not the bootstrap ledger conversation that produced it.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Sole canonical owner of the Goal object and the Goal runtime: one text-only `objective_text`, integer `revision`, the `active|paused|blocked|completed` lifecycle plus cancellation receipt semantics, durable host continuation, the direct-edit versus agent-proposal authority split, Goal creation authority, the Goal event family, Goal V1 -> V2 migration, and the read-only Goal projection consumed by the Activity domain. It does not own Goal phases, Goal tranches, child Goals or child-goal topology, Goal-owned workflow budgets, or a Goal-specific planner/evaluator/verifier/adjudicator role cast; those constructs are retired by the 2026-09-03 Assistant redesign and survive only as compatibility/source lineage. It does not own scheduling windows or quota resume, To-Do state, Assistant Plan documents, collaborative workflow runtime, permission/approval hosting, model or account identity, subagent lifecycle, or any workflow's own durable state.

## 0. Scope

The Goal Runtime System is Puppet Master's native durable-continuation mode for long-running, cross-referential, or multi-step work. It is not a prompt-packet workflow, not a D2-style staged handoff, and not a planning-only assistant feature.

A Goal is deliberately small. It is one stable text objective plus a host-owned continuation promise: continue ordinary capable agent execution until this objective is achieved, the user pauses or cancels, or a genuine blocker prevents continuation. Everything else that a long run needs — questions, stages, topics, findings, ledgers, PlanUnits, assignments, checkpoints, tests, evidence, artifacts, retries, schedules, and quotas — stays in the durable state of the workflow that owns it and reaches the Goal-driven agent by reference. The Goal does not absorb that data and does not grow structure to describe it.

Goal is general-purpose and remains extensively used on both sides of the product. User-facing Assistant Chat invokes it for bugs, features, tests-until-pass, refactors, documentation, repository research, migrations, audits/repairs, and planning/doc transfer. Internal Puppet Master workflows invoke the same mechanism for external and internal research, ledger-to-Plans transfer, PlanUnit generation, audit and repair passes, WorkNode preparation, and WorkNode-related execution. Both sides get the same simple Goal record; they differ only in which workflow owns the state supplied by reference and which owner supplies completion evidence. Legacy Chain Wizard transfer references remain compatibility/source-lineage aliases only.

Goal-driven work may self-initiate `websearch`, `webfetch`, `webextract`, `webresearch`, `deep_research`, `webcrawl`, `webmap`, and Site Reader / BrowserAction evidence when current, external, URL, visual, dynamic-page, docs/issues/PR, comparison, research, or deep-research evidence matters. These calls go through the shared PM WebOperation/BrowserAction dispatcher, record `invocation_source` and `agent_reason`, obey the effective permission/no-network/egress policy, and render visible operation, progress, partial, denied, fallback, source, approval, session, or unavailable cards in the owning surface.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md

## 1. Ownership And Consumers

Goal Runtime owns the Goal record, the Goal revision history, the Goal lifecycle transitions, the continuation decision, blocked-reason identity, cancellation receipt semantics, the Goal event family, and the Goal migration contract.

Goal Runtime owns:

- `GoalRecordV2`: `goal_id`, `project_id`, `thread_id`, `objective_text`, `revision`, `state`, `blocked_reason_ref`, `active_run_ref`, `created_at`, `updated_at`, and `currentness_hash`;
- `GoalRevisionRecord`: the append-only objective history with `change_source` `user_direct|agent_proposed_user_approved`;
- `GoalContinuationRecord`: the per-evaluation continuation decision with `result` `continue|complete|pause|blocked|cancelled` and `user_stop_epoch`;
- the rule that one model response ending is not Goal completion;
- the rule that a manual Stop, Pause, or Cancel defeats every automatic continuation and resume path until the user explicitly resumes;
- the authority split between direct user editing and agent-proposed replacement;
- the six `cmd.chat.goal.*` command contracts in section 8 and the `goal.*` event family in section 10.

Goal Runtime does not own:

- Goal phases, phase boundaries, phase-bound snapshots, tranches, child Goals, parent/child completion authority, Goal-owned workflow budgets, or a Goal-specific planner/evaluator/verifier/adjudicator role cast — all retired, see section 11;
- To-Do identity, hierarchy, or status (`Plans/ToDo_Runtime.md`);
- Assistant Plan documents, Plan revisions, or Build admission (`Plans/Assistant_Plan_Runtime.md`);
- execution windows, wind-down, recurring resume, timezone/DST behavior, or Usage-reset auto-resume (`Plans/Scheduling_and_Quota_Resume.md`);
- Crew, BrainStorm, Review, or Chat Room participant/transcript/artifact runtime (`Plans/Collaborative_Workflows.md`);
- the approval ladder and rule resolution (`Plans/Permissions_System.md`);
- provider, model, and account identity (`Plans/Prompt_Pipeline.md`, `Plans/Models_System.md`, `Plans/Multi-Account.md`);
- subagent spawn, lease, budget, and result settlement lifecycle (`Plans/orchestrator-subagent-integration.md`, GRS-035, GRS-036);
- loop, no-progress, and spend taxonomy (`Plans/Run_Modes.md`, GRS-037);
- ledger records, PlanUnits, generated indexes, WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks (`Plans/Planning_Ledger_System.md`, `Plans/Plan_Document_System.md`, `Plans/Plan_To_Node_Compilation.md`, `Plans/Executor_Protocol.md`).

Assistant Chat renders the Goal Activity domain: the Activity-bar item, the interactive hover preview, and Goal Activity Detail. Goal is never a transcript card. `Plans/assistant-chat-design.md` owns that placement and chrome; this document owns the state and the actions those controls dispatch.

FinalGUISpec owns Settings GUI placement. The two Goal Mode model selectors for worker and verifier/adjudicator roles are retired with the role cast; Goal-driven work starts with the initiating chat's ordinary model/Persona selection owned by `Plans/Models_System.md` and `Plans/Personas.md`. Goals may not use Crews. Crews, plans, reviews and similar systems may start a separate Goal with no parent edge (GRS-052). Testing uses the existing Let the assistant test its work and Speed or thoroughness choices, with no named test profiles. Goals finish when their proof is in, without Ask me to confirm; existing pauses remain.

Planning Ledger, Plan Document, and Plan-To-Node docs remain owners for ledger records, PlanUnits, generated indexes, and the readiness-only compiler boundary. Goal Runtime may consume those contracts for ledger-to-Plans goals, but it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

When a Goal is created by PRD Builder, Planning Wizard, Chain Wizard compatibility flows, or ledger-to-Plans transfer, web/browser evidence is source evidence only until an explicit compile/build phase. Read receipts, extract receipts, citations, browser artifacts, and research closure states may flow into ledger records, PRD source refs, PlanningRun evidence, PlanUnit source lineage, or the owning workflow's receipts, but they do not create implementation work or runtime dispatch by themselves.

Permissions_System owns the global approval ladder and rule resolution. Goal Runtime owns exactly two Goal-specific approval facts: an agent-proposed objective replacement must pass through the existing approval host before it is written, and an internal Goal blocks rather than silently widening when the requested action is outside predeclared authority.

Runtime_Artifacts_Panel owns user-visible runtime-artifact browsing and retention UI. Completion evidence identity belongs to the workflow owner that produced it; Goal Runtime consumes `completion_evidence_refs` and does not restate the evidence.

## Goal V2 record and retired fields

A Goal is one concise text objective plus a lifecycle. There is no title field, no separate summary, no structured decomposition, and no second text field of any kind. The objective prose itself carries the outcome, the finish condition, and the constraints, because a user who wants to change any of those edits one paragraph rather than reconciling five fields.

`GoalRecordV2` below is the exact original Project writer edition; GRS-086 admits a distinct application edition with the same eleven fields and `project_id=null` at birth. Scope/Computer metadata belongs to the wrapper/execution record. Neither edition permits ordinary binding mutation, and original Project bytes/hashes remain valid.

```yaml
schema_id: pm.goal.record.v2
fields:
  goal_id: string
  project_id: string
  thread_id: string
  objective_text: string
  revision: integer
  state: active|paused|blocked|completed
  blocked_reason_ref: string|null
  active_run_ref: string|null
  created_at: timestamp
  updated_at: timestamp
  currentness_hash: string
negative_fields:
  - title
  - phase
  - tranche
  - child_goal_ids
  - goal_budget
  - planner_role
  - verifier_role
  - adjudicator_role
  - separate_done_when
  - separate_scope
  - separate_constraints
  - attachment_manifest
```

`objective_text` is expected to remain concise. GRS-064 implements the existing approximately 4,000-character Goal convention as exactly 4,000 Unicode scalar values; a request that exceeds it is rejected with the existing typed error rather than silently truncated, and the user is shown the limit. `currentness_hash` is the compare-and-swap token for every mutation; a stale projection cannot write. Every body writer uses `owner.goal.body.mutation@1.0.0` under GRS-064/SP-287 shared canonical custody, including metadata, lifecycle and cancellation association; this adds no field to `GoalRecordV2`.

The lifecycle enum is exactly `active | paused | blocked | completed`. `active` means the host may schedule the next turn when the thread is idle and eligible. `paused` means the user stopped continuation. `blocked` means an owner-supplied condition prevents safe progress and names it through `blocked_reason_ref`. `completed` means objective-completion evidence satisfied the continuation check.

Cancellation is not a fifth state. Cancelling writes a `goal.cancelled` event and a minimal cancellation receipt, then removes the Goal from the active projection. A cancelled Goal is not rendered as an enduring status card, and no continuation may fire for it afterwards. History remains readable for audit; the Activity domain simply stops showing it.

Every Goal has zero or one `active_run_ref`. Concurrency between the Goal and its run is resolved by the run owner, not by adding queue structure to the Goal.

`GoalRevisionRecord` is the append-only objective history:

```yaml
schema_id: pm.goal.revision.v2
fields:
  goal_id: string
  revision: integer
  objective_text: string
  change_source: user_direct|agent_proposed_user_approved
  source_message_id: string|null
  approval_id: string|null
  prior_revision_hash: string|null
  revision_hash: string
  created_at: timestamp
```

Only two `change_source` values exist. There is no third path by which a Goal's text changes. Automatic memory, compaction, title generation, summarization, Persona switching, model switching, provider retry, and BSD advice can none of them write `objective_text`. A semantic diff or a predicted To-Do impact is not required for the approval UI, though internal audit may retain `prior_revision_hash` and `revision_hash`.

Relevant attachments and context remain thread-owned. A Goal never carries an attachment manifest, and a Goal never freezes an input snapshot at creation. Where a workflow needs frozen inputs, that workflow owns the freeze under its own contract.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md

## Durable host continuation

Continuation is the entire reason the Goal object exists, and it is host-owned. One model response ending is not completion. When a model turn ends, the host — not the model, and not a prompt instruction telling the model to keep going — reloads canonical Goal state, checks currentness, checks the user stop epoch, evaluates objective-completion evidence supplied by the owning caller, and decides whether to admit another ordinary agent turn.

The evaluation is recorded as a `GoalContinuationRecord`:

```yaml
schema_id: pm.goal.continuation.v2
fields:
  continuation_id: string
  goal_id: string
  goal_revision: integer
  owning_run_id: string
  evaluated_at: timestamp
  result: continue|complete|pause|blocked|cancelled
  completion_evidence_refs: [string]
  blocked_reason_ref: string|null
  next_attempt_ref: string|null
  user_stop_epoch: integer
```

Rules that hold for every continuation evaluation:

- The next turn is an ordinary agent turn with bounded current workflow context. The host does not paste the full thread history forward and does not accumulate a growing Goal prompt; a Goal that has run for two hours sends no more objective text than it did on turn one.
- `result: continue` requires an unfinished objective, an eligible thread, an unchanged stop epoch, and a runnable next attempt. Any one of those failing produces a non-`continue` result with a recorded reason.
- `result: complete` requires `completion_evidence_refs` from the owning caller. A model asserting that it is finished is a proposal; the recorded evidence is what closes the Goal.
- `user_stop_epoch` is captured at evaluation time and compared at dispatch time. A continuation that was decided before a Stop and would dispatch after it is discarded.
- Continuation is idempotent per `(goal_id, goal_revision, owning_run_id, next_attempt_ref)`. A crash-and-restart replays the decision without duplicating a completed effect.
- Continuation survives compaction, restart, model switch, provider switch, and account switch, because the Goal record is durable and the continuation decision is recomputed from it rather than carried in conversation context.

Manual Stop, Pause, and Cancel are authoritative and terminal for automation. They defeat Goal continuation, scheduled resume, Usage-reset resume, execution-window resume, Crew Auto, and provider-native retry until the user explicitly resumes or creates a new schedule. Nothing auto-resumes a manually stopped Goal — not a quota reset, not a window opening, not a successful dependency, not a later approval. This document defers to `Plans/Scheduling_and_Quota_Resume.md` for window and quota mechanics and for the precedence of a manual stop over every automatic resume; this paragraph applies that rule to Goal continuation and claims no precedence of its own.

Provider quota may put a run into the shared quota wait. That wait belongs to the scheduling/quota owner. It does not mutate `objective_text`, does not create a Goal phase, and does not change `state` on its own; the Goal stays `active` with its run waiting, exactly as the Build control stays `Building…` during a quota pause.

Execution windows may pause and resume the run through `Plans/Scheduling_and_Quota_Resume.md`. Goal Runtime consumes that service and specifies none of its internals here.

ContractRef: ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Executor_Protocol.md

## Goal change authority

Three authority paths write a Goal, and no other path may.

**Creation.** `/goal`, the Goal control, or an explicit natural-language request such as "make that a goal" creates a Goal through `cmd.chat.goal.start`. The agent may create it on the user's explicit request without a second approval dialog, because the request itself is the approval. What the agent may not do is infer a Goal from a long task, from repeated failures, from a Plan Build, or from a schedule. Absent an explicit request there is no Goal.

**Direct user edit.** The user edits `objective_text` in Goal Activity Detail and presses Save. Save *is* the approved change. There is no confirmation dialog, no agent review of the user's own text, and no material-difference analysis presented back to the user. The edit writes revision `n+1` with `change_source: user_direct` and a `source_message_id` of `null`. A direct edit is permitted in `active`, `paused`, and `blocked`; editing an `active` Goal takes effect at the next continuation boundary rather than mutating a turn already in flight.

**Agent-proposed replacement.** The agent may propose a complete replacement objective only after an explicit user instruction to change the Goal. It dispatches `cmd.chat.goal.propose_update`, which returns an `ApprovalRequest` and writes nothing. The existing approval host shows exactly the current objective, the proposed complete replacement objective, `Approve Change`, and `Cancel`. On approval the accepted text is written through `cmd.chat.goal.update` with `change_source: agent_proposed_user_approved` and the originating `approval_id`. Nothing about the Goal changes before approval, and a denied or expired proposal leaves `revision` and `currentness_hash` untouched.

The system must never silently rewrite, narrow, broaden, summarize, reformat, translate, or "clarify" `objective_text`. An agent that believes the objective is wrong proposes; it does not edit. A rejected silent-rewrite attempt is a typed error, not a quiet no-op, so the attempt is visible in audit.

Pause, Resume, and Cancel are user controls. Resume from `paused` is eligible whenever currentness and permissions still resolve; Resume from `blocked` is eligible only when the owner condition named by `blocked_reason_ref` reports that it has cleared, and the control renders disabled with that reason when it has not.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/human-in-the-loop.md, ContractName:Plans/assistant-chat-design.md

## Goal Activity domain surface

Goal is a per-thread Activity domain. It is not a transcript card, it does not scroll away, and it is never duplicated as a message. To-Dos are the sibling Activity domain and are owned by `Plans/ToDo_Runtime.md`.

The Activity-bar item appears only for the current thread and only when an active or retained Goal record exists. Its hover preview is interactive rather than a passive tooltip:

```text
Goal · Running · Revision n
<two-line objective preview>
[Pause] [Edit objective]          [Cancel Goal]
Objective history ▾  (n revisions)
```

The preview draws the same compact Goal projection as Goal Activity Detail below, with the bound Plan row when the Goal is bound and no Details button (DL-147, FinalGUISpec F3-593, amended 2026-10-09). `Paused` and `Blocked` states substitute `Resume` for `Pause`, and render `Resume` disabled with the owner-supplied reason when the Goal is blocked and the condition has not cleared. Edit objective opens Goal Activity Detail already in edit mode with the objective textarea focused. Clicking the Activity item itself opens the ordinary detail view. No separate `Open` button is required.

Goal Activity Detail contains the objective, one lifecycle control row and the objective history (DL-147, FinalGUISpec F3-593):

```text
Goal
<objective>
[Pause/Resume] [Edit objective]          [Cancel Goal]
Objective history ▾  (n revisions)
```

Edit objective swaps the objective for the text-only objective editor with `[Save] [Cancel edit]`. Cancel Goal stands alone at the far edge of the row, apart from the safe actions. `Objective history` is a compact revision list that opens in place under the footer: revision number, timestamp, `change_source`, and the objective text at that revision. The blocker reason is shown when `blocked_reason_ref` is present. The panel has no route to a separate Goal document and no control that asks the agent for a replacement; an agent-proposed replacement still follows the authority path above when the user asks for one in the chat.

The detail view must not show a title field, phases, tranches, child Goals, budgets, a current action, a next action, a task drawer, a progress bar derived from invented percentages, or separate scope/done-when/constraints fields. Goal progress is visible through To-Dos and through the ordinary transcript, not through a Goal-owned task tracker.

Every control on both surfaces dispatches a registered command from the Goal V2 command section below. Until the central command catalog, event catalog, and production wiring rows adopt those IDs, the controls render disabled with `command_not_registered`; no page-local handler, alias, or fixture may simulate success.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/UI_Command_Catalog.md

## Internal workflow use of Goal V2

Goal V2 is used extensively inside Puppet Master, not only in Assistant Chat. Internal research, Planning Ledger to Plans transfer, PlanUnit generation, audit and repair sweeps, WorkNode preparation, and execution all run under the same engine, with the same record, the same continuation loop, and the same stop semantics. There is no second internal Goal engine and no internal-only Goal field.

What the internal callers get from Goal is exactly two things: a stable objective that survives compaction, restart, and model change, and a durable host continuation that keeps working the objective until it is complete, paused, blocked, or cancelled. What they do not get, and must not ask for, is a place to store their own workflow state.

Each internal caller keeps its own state under its own owner:

| Caller | Goal supplies | Caller owns |
|---|---|---|
| Internal research | objective, continuation | queries, sources, extracts, citations, dedup, coverage |
| Ledger to Plans transfer | objective, continuation | ledger session, atoms, decisions, corrections, topic coverage, conversion receipts |
| PlanUnit generation | objective, continuation | unit drafts, owner placement, dependency graph, acceptance criteria, validation surfaces |
| Audit and repair | objective, continuation | findings, severity, disposition, repair attempts, re-verification evidence |
| WorkNode preparation | objective, continuation | node seeds, readiness, inputs, compile receipts |
| Execution | objective, continuation | assignments, checkpoints, tests, evidence, artifacts, retries, schedules, quotas |

An internal caller that needs staged progress models the stages in its own records and reports readiness to Goal through completion evidence. It does not add a phase to the Goal, and Goal does not grow a field to hold it. This is the DRY boundary that the retired phase model violated: a Goal phase was a second, weaker copy of a workflow stage that the workflow already owned, and the two drifted.

A Goal may drive several workflows by reference over its life. It holds no queue of them. The active work is whatever `active_run_ref` names, and the run owner resolves ordering, parallelism, and dependency among its own units.

Invisible internal Goals are not rendered in the Assistant Activity bar. They are visible in the surfaces their owning workflow already provides, and they obey the same Stop epoch as user-facing Goals.

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/orchestrator-subagent-integration.md

## Retired Goal structure and negative ownership

The following are retired from Goal Runtime. They are not deprecated-but-tolerated; an active Goal V2 record, projection, event, command, or GUI surface that carries any of them is a defect.

- **Goal phases.** No phase list, no `currentPhaseId`, no phase status, no phase exit criterion, no phase-bound evidence, no phase-bound attachment snapshot, no phase stepper, and no phase-derived progress bar.
- **Goal tranches.** No tranche grouping, no tranche budget, no tranche admission.
- **Child Goals.** No child-goal topology, no parent completion authority over children, no child write leases, no subgoal tree display, and no "3 child goals active" projection. Work that used to be a child Goal is either a To-Do under `Plans/ToDo_Runtime.md`, a participant under `Plans/Collaborative_Workflows.md`, or a separate Goal with no parent edge.
- **Goal budgets.** No Goal-owned token, cost, turn, or wall-clock budget. Usage truth belongs to `Plans/usage-feature.md`; quota waiting belongs to `Plans/Scheduling_and_Quota_Resume.md`.
- **Mandatory role cast.** No Goal-specific planner, evaluator, verifier, or adjudicator role is required to run a Goal. Where a workflow genuinely needs a reviewer, that reviewer is a Review run under `Plans/Collaborative_Workflows.md` or a certification step under the workflow's own owner, selected by that owner rather than imposed by Goal.

Goal also does not own, and must not duplicate: To-Do state, Plan documents, ledgers, PlanUnits, WorkNodes, Orchestrator scheduling, schedules and execution windows, quota and reset truth, artifact version and retention, permission grants, Persona or model identity, thread or message lifecycle, or context materialization.

Back Seat Driver is never a required step in a Goal. `Plans/Back_Seat_Driver.md` is read-only advice, and a Goal must complete, pause, block, or cancel identically whether BSD is Off, Auto, On, degraded, or quarantined.

ContractRef: ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/usage-feature.md, ContractName:Plans/DRY_Rules.md

## Goal V2 exact commands and required result boundaries

| Command ID | Meaning | Required result boundary |
|---|---|---|
| `cmd.chat.goal.start` | Create one text-only Goal for the thread | Returns `goal_id`, revision 1, `currentness_hash`, and a creation receipt. Creates no phase, child Goal, budget, schedule, Plan, or To-Do. |
| `cmd.chat.goal.update` | Write an approved objective revision | Requires the expected revision and currentness hash, and either a user-authored edit or a resolved `approval_id`. The body transaction returns revision `n+1` atomically under GRS-068/SP-299; later event/command settlement can remain unresolved while preserving that accepted body. |
| `cmd.chat.goal.propose_update` | Agent requests an objective change | Returns an `ApprovalRequest` and writes nothing. A denied or expired proposal leaves revision and currentness untouched. |
| `cmd.chat.goal.pause` | User pauses continuation | Sets `paused`, latches the stop epoch, and cancels no workflow-owned record. Nothing may auto-resume afterwards. |
| `cmd.chat.goal.resume` | User resumes continuation | Refused while a manual stop is latched or while `blocked_reason_ref` has not cleared; the refusal names the reason. |
| `cmd.chat.goal.cancel` | User ends the Goal | Writes a cancellation receipt, removes the Goal from the active projection, and forbids further continuation. Workflow-owned records remain under their owners. |
| `cmd.chat.goal.open_editor` | Open Goal Activity Detail in edit mode | Navigation only. Opening the editor is not a mutation and cannot change revision or currentness. |

`cmd.chat.goal.start` and `cmd.chat.goal.update` are pre-existing registered command IDs. This wave revises their request and result contracts in place to `GoalStartRequestV2`/`GoalStartResultV2` and `GoalUpdateRequestV2`/`GoalUpdateResultV2`. They keep one registration, one sole future handler, and one wiring identity; no peer row, compatibility spelling, or second handler is minted for them.

Every request carries `schema_id`, `schema_version`, command ID, command instance ID, explicit app/Project scope, `project_id` (null for app), actual Server/Computer, `thread_id`, `goal_id` where applicable, expected revision, expected `currentness_hash`, actor, permission snapshot, idempotency key, source surface, and return route. Typed errors are `invalid_request`, `goal_not_found`, `stale_goal_revision`, `stale_currentness`, `objective_too_long`, `approval_required`, `approval_not_resolved`, `manual_stop_latched`, `blocked_condition_unresolved`, `command_not_registered`, `permission_denied`, `owner_unavailable`, or `cancelled`. A rejection or proven no-effect before original body admission writes no body/revision and emits no success-shaped receipt. For cmd.chat.goal.start, a later refusal or unresolved event/result step after a valid joined body commit preserves that accepted original revision and pending custody, emits no success-shaped receipt and creates no additional revision under GRS-066/SP-294. Other commands retain their existing atomic mutation and typed-error boundaries. GRS-086 selects a new exact app edition and source/result graph; old Project commands/results remain unchanged.

Until the central command catalog, Event Authority, and production wiring rows close for a given ID, its controls render disabled with `command_not_registered`. No page-local handler, alias, fixture, or toast may simulate success.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/Wiring_Matrix.production.json

## Goal V2 events

The required semantic event names are `goal.created`, `goal.updated`, `goal.paused`, `goal.resumed`, `goal.blocked`, `goal.completed`, `goal.cancelled`, and `goal.continuation_evaluated`. Each exact name requires its own central EventRecord registration and payload schema before emission. `goal.created` is admitted only through CV-341/SP-294 and `goal.updated` only through CV-342/SP-299; their current source/receipt/result obligations and native availability still apply. Other names retain their own individual admission state; no sibling registration grants emission.

Envelopes carry explicit app/Project scope, null or actual Project as appropriate, real thread/Computer and Goal identity, revision, `currentness_hash`, actor, correlation and causation, idempotency key, and redacted source refs. `goal.updated` carries `change_source` and, for the agent path, `approval_id`. `goal.continuation_evaluated` carries `result`, `user_stop_epoch`, and completion-evidence refs by reference rather than by value. Each app payload/source/append/read/backup version is admitted explicitly under GRS-086; no historical-only family is revived.

No event may carry `objective_text` in full where a hash and a revision reference suffice for audit, and no event may carry secrets, tokens, provider credentials, or raw file bodies.

There is deliberately no `goal.phase_*`, `goal.tranche_*`, `goal.child_*`, or `goal.budget_*` event. Registering one would reintroduce retired structure through the event catalog.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/storage-plan.md

<!-- W3G phase 1 owner block: newly authored, prepared without admission. -->

### GRS-1512 - goal.paused: prepared event contract

```yaml
plan_unit_id: GRS-1512
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract for goal.paused alone under deck-2 9.a A (DL-450); prepared without
  admission. An eligible nonterminal original Goal moves active or blocked to paused through the admitted lifecycle
  body mutation. The current Stop epoch is latched before another continuation can dispatch. Same-state pause has
  no second change event. Objective text and accepted objective-history head are preserved; workflow records are
  never cancelled by this event.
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
- Plans/Goal_Runtime_System.md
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
- goal.paused
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** GoalRuntime cmd.chat.goal.pause through the existing owner.goal.body.mutation@1.0.0 authority and actual host Stop control. Reuse GRS-048/051/064/086, SP-287/SP-351 complete original body/control/Stop and original narrow body mutation receipt. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

The original lifecycle mutation advances the ordinary Goal body revision from expected_revision to expected_revision+1 under GRS-064; accepted objective history/head and objective bytes remain unchanged. The complete actual source/control/Stop afterimages must match the original narrow body receipt.


**Exact control edition and fences.** Current Project writes/retries and their complete before/after control joins select Plans/goal_cancel_command_custody.schema.json#/$defs/StorageBodyControlV2 (wrapper pm.storage_value.goal_body_control.v2, schema_version 2.0.0, record pm.goal.body_control.v2). Validate the actual complete original V2 control, including independently owned cancellation_pending and cancellation_receipt_ref; never default either from missing fields. The selected source is independently authenticated by native owner/installation, not payload source_schema_id. Plans/goal_body_custody.schema.json#/$defs/storage_control is decoder-only for retained originals whose authenticated original installation and original family/selector admission selected V1. It cannot authorize a current write/retry, be relabelled V2 or receive a fabricated cancellation_pending=null upgrade. A retained V2 original keeps its original V2 admission/edition despite later cancellation or Stop. Current disclosure/deletion/withdrawal remains separate. Application sources retain their distinct original GRS-086/CV-366 selected graph; no Project control or hash is cast into an application value and unresolved original app custody leaves the route unavailable. The original current Project body mutation requires `record.cancellation_pending=null` and `record.cancellation_receipt_ref=null` as separate fences. It preserves the complete legal ordinary pending reservation/CAS and actual host Stop; neither field may be inferred from V1 or cleared by this event. Whole original body/control before/after and narrow receipt joins are rechecked at the final write/retry boundary. Already committed native results resolve through their original custody without repeating the mutation. This selection reuses main `73f2231a9ec1c93190adafcdde51030f028c8c2d`: GRS-064 selects BodyControlV2 for every current mutation/read/backup route; the existing `goal_body_control` registry row selects schema 2.0.0 and explicitly includes pause/resume. No DG/DG-OWN owner change or integration-only control copy is required.

**Payload and scope.** CV-1512 selects `Plans/event_authority_w3g/payloads/goal_paused.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. An eligible nonterminal original Goal moves active or blocked to paused through the admitted lifecycle body mutation. The current Stop epoch is latched before another continuation can dispatch. Same-state pause has no second change event. Objective text and accepted objective-history head are preserved; workflow records are never cancelled by this event.

**Replay, consumer and checkpoints.** SP-1512 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.goal.paused.history.v1@1.0.0` is the sole newly authored family history reader for Goal Activity history; current controls still reload native Goal/Stop state. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1512 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17648): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1262` and the `goal.paused` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. Executable fixtures and shared guard-isolation proof are phase 2; criterion 12 remains PARTIAL.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1512, ContractName:Plans/storage-plan.md#SP-1512

### GRS-1513 - goal.resumed: prepared event contract

```yaml
plan_unit_id: GRS-1513
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Newly authored owner contract for goal.resumed alone under deck-2 9.a A (DL-450); prepared without
  admission. An original paused or blocked Goal becomes active only on explicit user resume, exact body/currentness
  and permission checks, no effective manual-stop latch, and cleared blocked_reason_ref where present. This event
  does not clear a latch: the existing host owner must independently establish eligibility. Quota/window/dependency/approval/reconnect
  cannot supply user resume authority. Same-state active replay emits no second change.'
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
- Plans/Goal_Runtime_System.md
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
- goal.resumed
negative_constraints:
- No admission, current writer enablement, registry family append, Decision Log entry or governance seal.
- No native proof, WorkNode, NodeSeed, new product behavior or chosen pending retention rule.
```

**Producer and original source.** GoalRuntime cmd.chat.goal.resume after explicit user authority and existing host continuation revalidation. Reuse GRS-048/050/051/064/086, original body/control/Stop, current permission and any blocked-condition clearance source. Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply.

The original lifecycle mutation advances the ordinary Goal body revision from expected_revision to expected_revision+1 under GRS-064; accepted objective history/head and objective bytes remain unchanged. Resume preserves every unrelated workflow/Plan/To-Do record and never changes scope or creation identity.


**Exact control edition and fences.** Current Project writes/retries and their complete before/after control joins select Plans/goal_cancel_command_custody.schema.json#/$defs/StorageBodyControlV2 (wrapper pm.storage_value.goal_body_control.v2, schema_version 2.0.0, record pm.goal.body_control.v2). Validate the actual complete original V2 control, including independently owned cancellation_pending and cancellation_receipt_ref; never default either from missing fields. The selected source is independently authenticated by native owner/installation, not payload source_schema_id. Plans/goal_body_custody.schema.json#/$defs/storage_control is decoder-only for retained originals whose authenticated original installation and original family/selector admission selected V1. It cannot authorize a current write/retry, be relabelled V2 or receive a fabricated cancellation_pending=null upgrade. A retained V2 original keeps its original V2 admission/edition despite later cancellation or Stop. Current disclosure/deletion/withdrawal remains separate. Application sources retain their distinct original GRS-086/CV-366 selected graph; no Project control or hash is cast into an application value and unresolved original app custody leaves the route unavailable. The original current Project body mutation requires `record.cancellation_pending=null` and `record.cancellation_receipt_ref=null` as separate fences. It preserves the complete legal ordinary pending reservation/CAS and actual host Stop; neither field may be inferred from V1 or cleared by this event. Whole original body/control before/after and narrow receipt joins are rechecked at the final write/retry boundary. Already committed native results resolve through their original custody without repeating the mutation. This selection reuses main `73f2231a9ec1c93190adafcdde51030f028c8c2d`: GRS-064 selects BodyControlV2 for every current mutation/read/backup route; the existing `goal_body_control` registry row selects schema 2.0.0 and explicitly includes pause/resume. No DG/DG-OWN owner change or integration-only control copy is required.

**Payload and scope.** CV-1513 selects `Plans/event_authority_w3g/payloads/goal_resumed.schema.json` at each named closed selector in `Plans/event_authority_w3g/contracts.json`. Project and application are distinct new selectors; app has real Server/Computer/thread and null Project. Payload identity must match the native source and Contracts_V0 EventRecord. Payloads carry refs/hashes and closed scalar facts, never Plan documents, notebook bodies, research propositions, Goal objective text, secrets or private content. An original paused or blocked Goal becomes active only on explicit user resume, exact body/currentness and permission checks, no effective manual-stop latch, and cleared blocked_reason_ref where present. This event does not clear a latch: the existing host owner must independently establish eligibility. Quota/window/dependency/approval/reconnect cannot supply user resume authority. Same-state active replay emits no second change.

**Replay, consumer and checkpoints.** SP-1513 adopts SP-286/CV-339 strict stored-v2 first-receipt custody and `storage.first_append_receipt.resolve_full_value.v1`, preserving the original eleven receipt fields and whole original EventRecord commitment. `reader.goal.resumed.history.v1@1.0.0` is the sole newly authored family history reader for Goal Activity history; current controls still reload native Goal/Stop state. It adopts SP-278's `projector.storage.event_record_index@1.0.0`, `reader.storage.event_record_index@1.0.0` and exact generic checkpoint `event_record_index_checkpoint.v1:{storage_instance_id}` / `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`. This family intentionally has no persisted filtered projection or private checkpoint. Its reader scans the entire captured generic global range, filters this exact event/scope/subject, returns authenticated observations, and holds only the current read's ten-field token. Any stored resume token has only SP-278/DL-076's nine durable fields, never redb_snapshot_id. Only the generic projector advances its existing checkpoint, atomically with rows under full CAS. Empty matching results still require complete examined coverage; missing source is unavailable. History cannot drive another command, notification, provider request, charge, note write, resume, completion or approval.

**Custody, retention and withdrawal.** Original custody means the genuine original owner-issued record/result and transaction, not an event-shaped caller object, digest alone, current cache or supplied success boolean. Resolve the full named native source using its selected exact schema/codec; independently compare all copied identities, state, version, revision, refs and hashes at entry and after returning helpers, immediately before append/release. Source bodies remain with their existing owners and lifetimes. A valid retained original is inspected against its authenticated original edition without reacquiring mutable current source state; current access/deletion/withdrawal checks still apply. SP-1513 binds retention as `RP-AUTHORITY-INDEFINITE@1.0.0` in its Project and application scopes, assigned by DL-453 (E-CARDS-3 item 1.a, option A) as Storage's third-sitting retention assignments record it on main f8b2098608 (Plans/storage-plan.md:17638 and :17648): no age or count expiry and no new count allowance; explicit Project or application data deletion and storage-pressure refusal apply exactly as DL-453 states, and the native record, receipt and source keep their own lifetimes. No reference extends the linked body's retention. Withdrawal first fences this exact producer/schema selector at append admission, drains or preserves original pending operations without undoing committed native effects, and records the cutoff through existing Storage migration/registry ownership. Current consumption of the withdrawn selector stops; held/staged/current generic index generations cannot bypass it. Rebuild the generic index only from surviving authentic originals under SP-278; never rewrite event bytes, relabel an old schema, rehash a retained original, revive purged content or infer an absent admission. Retained audit uses its original edition and current access/hold/deletion policy, explicitly disclosing a withdrawn/unsupported selector as unavailable rather than executing it. Future/unknown editions fail closed. No family is admitted by this phase.

**Criterion 12.** `ATS-1262` and the `goal.resumed` entry in `Plans/event_authority_w3g/oracle_plan.json` name each planned positive and single-defect negative. Executable fixtures and shared guard-isolation proof are phase 2; criterion 12 remains PARTIAL.

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1513, ContractName:Plans/storage-plan.md#SP-1513

## Goal V1 to V2 migration

Migration reads `pm.goal.record.v1` and writes `pm.goal.record.v2`. It is a one-way structural reduction with explicit custody of what is dropped.

- `objective` maps to `objective_text` unchanged. A V1 record whose objective exceeds the product maximum is quarantined for owner review rather than truncated.
- `title` is dropped. Where a V1 title carried meaning the objective does not, migration does not merge it silently; it records the dropped title in the migration receipt so an owner can decide.
- `phases`, `currentPhaseId`, `tranches`, `subgoals`, `child_goal_ids`, `budget`, and role-cast fields are dropped and recorded in the receipt. Evidence that was attached to a completed phase is re-parented to the workflow owner that produced it, or retained as an immutable historical artifact reference; it is never deleted to make a migration pass.
- V1 status maps as `active → active`, `paused → paused`, `blocked → blocked`, `completed → completed`, and `cancelled → cancelled receipt plus removal from the active projection` (cancellation is not a V2 state).
- Revision history is synthesized as a single revision 1 with `change_source: user_direct` when no V1 revision history exists. Migration never fabricates intermediate revisions.
- In-flight V1 Goals are paused across the migration boundary and require an explicit user resume. Migration never resumes work by itself, and a V1 Goal that was manually stopped stays stopped.

Receipts record before and after hashes, dropped-field custody, quarantined records, and unresolved residual risk. A migration that cannot validate a Project or thread edge quarantines rather than guessing.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## Goal V2 verification

Structural tests validate the V2 schema and fixtures, the absence of every retired field, revision monotonicity, compare-and-swap rejection of a stale `currentness_hash`, the two-value `change_source` enum, objective-length rejection, and the four-value lifecycle enum with cancellation modelled as a receipt rather than a state.

Behavioral tests must prove that a Goal continues past a single model response across at least three host-admitted turns; that continuation survives a simulated restart and a compaction without growing the prompt; that a manual Stop, Pause, or Cancel defeats continuation, scheduled resume, Usage-reset resume, execution-window resume, and provider-native retry; that a direct user edit writes revision `n+1` with no approval dialog; that an agent proposal writes nothing before approval and nothing after denial; that an unrequested silent rewrite is refused with a typed error; and that a `complete` result requires recorded completion evidence rather than a model assertion.

Negative tests must prove that no active surface exposes a phase, tranche, child Goal, budget, or mandatory verifier role; that a Goal cannot be inferred without an explicit user request; that a blocked Goal cannot resume until its named condition clears; and that BSD state — Off, Auto, On, degraded, or quarantined — changes no Goal outcome.

Internal-caller tests must prove that a research Goal, a ledger-to-Plans Goal, and a PlanUnit-generation Goal each complete multi-turn work while keeping their own workflow state under their own owners, and that none of them writes a Goal field to hold it.

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Progression_Gates.md

## 2. Canonical PlanUnits

### GRS-001 - Native Goal Mode Scope And Retired Prompt Boundary

```yaml
plan_unit_id: GRS-001
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Mode is a native autonomous execution mode for finished Puppet Master product behavior. It replaces
  the failed long prompt-packet/D2 handoff approach for long or cross-referential work. It must support
  arbitrary assistant goals and must not be narrowed to planning-doc transfer, bootstrapped PM Goal Mode,
  prompt loops, or staged prompt packets under a different name. The same native Goal owner admits
  ordinary app-thread Goals under GRS-086; no Project/NamedPlan/WorkNode is fabricated and no prompt
  packet substitutes for canonical state.
gui_related: false
gui_classification_reason: This unit defines runtime/product scope and retired workflow boundaries, not GUI implementation.
depends_on: []
unblocks: []
acceptance_criteria:
  - Goal Runtime docs describe a native autonomous execution system rather than a prompt-packet or D2 slicing workflow.
  - User-facing Goal Mode remains general-purpose for bugs, features, tests-until-pass, refactors, docs, repo research, migrations, audits/repairs, and planning/doc transfer.
  - Bootstrap-only implementation work is not presented as the product foundation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual Goal Runtime owner review
risk_class: product_scope_drift
reasoning_tier: standard
context_scope: goal_runtime_system
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - future Goal Mode service
node_compile_hint:
  mode: runtime_scope_contract
  create_worknodes: false
source_lineage:
  - "pldg-20260616-001-goal-runtime-system:atom-0002"
  - "pldg-20260616-001-goal-runtime-system:atom-0003"
  - "pldg-20260616-001-goal-runtime-system:atom-0004"
  - "pldg-20260616-001-goal-runtime-system:atom-0005"
  - "pldg-20260616-001-goal-runtime-system:atom-0081"
  - "pldg-20260616-001-goal-runtime-system:dec-0002"
  - "pldg-20260616-001-goal-runtime-system:dec-0004"
  - "pldg-20260616-001-goal-runtime-system:dec-0005"
  - "pldg-20260616-001-goal-runtime-system:corr-0001"
  - "pldg-20260616-001-goal-runtime-system:corr-0002"
  - "pldg-20260616-001-goal-runtime-system:corr-0004"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "native autonomous execution mode"
  - "not merely a smarter prompt"
  - "Do not rebuild long staged prompt handoffs under a different name."
  - "Do not implement Goal Mode as only a prompt loop."
  - "Do not limit Goal Mode to planning docs."
  - "No bootstrapped PM Goal Mode required"
  - "bugs, features, tests-until-pass"
negative_constraints:
  - Do not reintroduce old prompt-packet/D2 workflow as the product foundation.
  - Do not document a separate bootstrapped Goal Mode implementation as required for Puppet Master.
  - Do not narrow Assistant Chat Goal Mode to plan-doc tasks.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-048 - Goal V2 Record And Retired Field Prohibition

```yaml
plan_unit_id: GRS-048
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  A Goal is one concise text objective plus a lifecycle. GoalRecordV2 (pm.goal.record.v2) carries goal_id,
  project_id, thread_id, objective_text, revision, state, blocked_reason_ref, active_run_ref, created_at,
  updated_at, and currentness_hash and nothing else. There is no title, no second text field, no phase, no
  tranche, no child_goal_ids, no goal_budget, no planner/verifier/adjudicator role field, no separate
  done_when/scope/constraints, and no attachment manifest. The lifecycle enum is exactly
  active|paused|blocked|completed; cancellation is a receipt plus removal from the active projection, not
  a fifth state. currentness_hash is the compare-and-swap token for every mutation, and an objective that
  exceeds the approximately 4,000-character product maximum is rejected with a typed error rather than
  truncated. GRS-064/SP-287 supply the concrete scalar limit, semantic codec/currentness recipe and shared
  owner.goal.body.mutation@1.0.0 custody route without adding a Goal field. GRS-086 adds a distinct
  application edition with the same eleven fields and a null project_id at birth; the existing Project
  pm.goal.record.v2 semantic codec is not relaxed. Wrapper/execution scope supplies real Computer
  metadata. All binding fields remain immutable; no Goal budget or child hierarchy is reintroduced.
gui_related: true
gui_classification_reason: The record shape decides what the Goal Activity bar and Goal Activity Detail may render, and forbids every retired projection.
depends_on: []
unblocks: [GRS-050, GRS-052]
acceptance_criteria:
  - An active Goal V2 record, projection, event, command, or GUI surface carries none of the negative fields.
  - The lifecycle enum has exactly four values and cancellation is modelled as a receipt.
  - A stale currentness_hash is rejected and cannot write.
  - An oversized objective is rejected with a typed error and the limit is shown.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: retired_goal_structure_reintroduced
reasoning_tier: high
context_scope: goal_runtime_v2_record
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: goal_v2_record_contract
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/goals.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-001"
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-002"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#4.1"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "pm.goal.record.v2"
  - "objective_text"
  - "currentness_hash"
  - "active|paused|blocked|completed"
negative_constraints:
  - Do not add a title, phase, tranche, child Goal, budget, or role field to the Goal record.
  - Do not model cancellation as a lifecycle state.
  - Do not truncate an oversized objective silently.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-049 - Retired Goal Role Cast And Model-Role Policy

```yaml
plan_unit_id: GRS-049
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime no longer requires a planner, evaluator, reducer, verifier, adjudicator, or certifier role to run a Goal, and no longer persists a Goal-owned model-role policy or certification tier. Model and account selection belong to Models System and Multi-Account. Where a workflow genuinely needs review, that review is an explicitly configured Review run under Collaborative Workflows or a certification step owned by the workflow itself, chosen by that owner rather than imposed by Goal. Bounded worker authority, evidence discipline, and proposal-versus-canonical distinctions remain requirements of the executing run owner, not of the Goal record.
gui_related: false
gui_classification_reason: This unit removes runtime role requirements and names their new owners; it defines no user-visible surface.
depends_on: [GRS-048]
unblocks: []
acceptance_criteria:
  - No Goal command, record, event, or projection names a required planner, evaluator, verifier, adjudicator, or certifier role.
  - A Goal completes, pauses, blocks, or cancels identically regardless of whether any reviewer exists.
  - Review remains available as an explicitly configured Collaborative Workflows run.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: mandatory_goal_role_cast_reintroduced
reasoning_tier: standard
context_scope: goal_runtime_role_retirement
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Collaborative_Workflows.md
  - Plans/Models_System.md
node_compile_hint:
  mode: goal_role_retirement
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:GOAL-003
  - pm-assistant-implementation-2026-09-02-recovered:AUTHORITY_AND_PRECEDENCE.md#4
preserved_exact_tokens:
  - "mandatory planner/verifier roles"
negative_constraints:
  - Do not reintroduce a Goal-specific role cast or certification tier.
  - Do not make any Goal outcome depend on a reviewer Goal Runtime does not own.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-050 - Durable Host Continuation And Evidence-Gated Completion

```yaml
plan_unit_id: GRS-050
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Continuation is host-owned and durable. One model response ending is never completion. At each turn
  boundary the host reloads canonical Goal state, checks currentness, compares the user stop epoch,
  evaluates owner-supplied completion evidence, and records a GoalContinuationRecord
  (pm.goal.continuation.v2) with result continue|complete|pause|blocked|cancelled. The next turn is an
  ordinary agent turn with bounded current workflow context; the host never accumulates a growing Goal
  prompt. result complete requires completion_evidence_refs supplied by the owning caller -- a model
  asserting it is finished is a proposal, not a completion. Continuation is idempotent per goal_id,
  goal_revision, owning_run_id, and next_attempt_ref, and survives compaction, restart, model switch,
  provider switch, and account switch. App continuation checks the Server-owned app pause and scope epoch
  as well as target Stop, permissions, working roots and storage writer. Owner outage is unavailable
  state, not completion/failure or a move; budgets and parent ceilings do not reset per chat.
gui_related: false
gui_classification_reason: Continuation is runtime behavior; its only GUI consequence is the Goal state shown in Activity.
depends_on: [GRS-048]
unblocks: [GRS-051]
acceptance_criteria:
  - A Goal continues past a single model response across at least three host-admitted turns.
  - Continuation survives a simulated restart and a compaction without growing the prompt.
  - A complete result without recorded completion evidence is refused.
  - Replay after a crash does not duplicate a completed effect.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal continuation harness
risk_class: goal_completes_on_one_model_response
reasoning_tier: high
context_scope: goal_runtime_continuation
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Executor_Protocol.md
node_compile_hint:
  mode: goal_continuation_contract
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-004"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#4.3"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "pm.goal.continuation.v2"
  - "completion_evidence_refs"
  - "user_stop_epoch"
negative_constraints:
  - Do not treat the end of a model turn as objective completion.
  - Do not carry the continuation decision in conversation context instead of durable state.
  - Do not accumulate objective or history text across turns.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-051 - Manual Stop Precedence Over Every Automatic Resume

```yaml
plan_unit_id: GRS-051
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  A manual Stop, Pause, or Cancel is authoritative and terminal for automation. It defeats Goal
  continuation, scheduled resume, Usage-reset resume, execution-window resume, Crew Auto, and
  provider-native retry until the user explicitly resumes or creates a new schedule. A continuation
  decided before a Stop that would dispatch after it is discarded by stop-epoch comparison at dispatch
  time. Goal Runtime consumes Scheduling and Quota Resume for window and quota mechanics and for the
  precedence of a manual stop over every automatic resume; this unit applies that rule to Goal
  continuation and claims no precedence of its own. Quota waiting does not mutate objective_text, does not create a
  phase, and does not change state by itself; the Goal stays active with its run waiting. The app-scope
  SQR-020 latch participates independently of a Project latch. No new schedule, conversion, YOLO
  continuation or reconnect clears either scope latch; a per-run new user-schedule exception never clears
  scope pause.
gui_related: true
gui_classification_reason: The Resume control must render disabled with the exact latched-stop reason rather than appearing available.
depends_on: [GRS-050]
unblocks: []
acceptance_criteria:
  - A manually stopped Goal is not resumed by a quota reset, a window opening, a cleared dependency, or a later approval.
  - A continuation decided before a Stop is discarded at dispatch.
  - Quota wait leaves state active and objective_text unchanged.
  - The Resume control names the latched reason when disabled.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: automatic_resume_overrides_user_stop
reasoning_tier: high
context_scope: goal_runtime_stop_precedence
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Scheduling_and_Quota_Resume.md
  - Plans/usage-feature.md
node_compile_hint:
  mode: goal_stop_precedence
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-005"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#1.5"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "manual_stop_latched"
  - "user_stop_epoch"
negative_constraints:
  - Do not auto-resume a manually stopped Goal for any reason.
  - Do not let a quota wait change Goal state or objective text.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-052 - Retired Child Goals And Their Replacement Owners

```yaml
plan_unit_id: GRS-052
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Child Goals, child-goal topology, parent completion authority over children, child write
  leases, and subgoal tree display are retired. A Goal has zero or one active_run_ref and no queue of
  children. Work that was previously a child Goal is either a To-Do under ToDo Runtime, a participant
  under Collaborative Workflows, or a separate Goal with no parent edge. Write isolation, worktree separation,
  and scope-conflict detection remain requirements of the executing run and worktree owners. No subagent
  may resume or advance a Goal; only the host continuation loop admits the next turn. Crews, plans, reviews
  and similar systems may start a separate Goal with no parent edge through the normal Goal owner and
  authority checks. The new Goal uses its initiating chat Persona/model and cannot itself use a Crew;
  starting a Goal creates no child topology or parent-completion authority.
gui_related: true
gui_classification_reason: This retires the collapsible child-goal display and every child-count projection from the Assistant surface.
depends_on: [GRS-048]
unblocks: []
acceptance_criteria:
  - No Goal record, projection, event, or GUI surface exposes a child Goal, a child count, or a subgoal tree.
  - Bounded parallel work resolves to To-Dos or collaborative participants.
  - A subagent cannot resume or advance a Goal.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: child_goal_topology_reintroduced
reasoning_tier: high
context_scope: goal_runtime_child_retirement
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/ToDo_Runtime.md
  - Plans/Collaborative_Workflows.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: goal_child_retirement
  create_worknodes: false
source_lineage:
- pm-assistant-implementation-2026-09-02-recovered:GOAL-006
- pm-assistant-implementation-2026-09-02-recovered:AUTHORITY_AND_PRECEDENCE.md#4
- DL-475; Jared 2026-11-11, quiet Memory and Goals rulings, settings batch 2
preserved_exact_tokens:
  - "child goals"
  - "active_run_ref"
negative_constraints:
  - Do not reintroduce child Goals, child leases, or parent completion authority.
  - Do not let a subagent continue a Goal.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-053 - Internal Caller Boundary And Workflow-Owned State

```yaml
plan_unit_id: GRS-053
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal V2 is used extensively inside Puppet Master: internal research, ledger-to-Plans transfer, PlanUnit generation, audit and repair, WorkNode preparation, and execution all run on the same engine, record, continuation loop, and stop semantics. Goal supplies exactly two things to those callers -- a stable objective and durable host continuation. Every caller keeps its own questions, stages, topics, findings, ledgers, PlanUnits, assignments, checkpoints, tests, evidence, artifacts, retries, schedules, and quotas under its own owner. A caller needing staged progress models the stages in its own records and reports readiness through completion evidence; it never adds a phase to the Goal and Goal never grows a field to hold it. Invisible internal Goals are not rendered in the Assistant Activity bar and obey the same stop epoch.
gui_related: false
gui_classification_reason: Internal Goals are not rendered in the Assistant surface; this unit defines a runtime and ownership boundary.
depends_on: [GRS-048, GRS-050]
unblocks: []
acceptance_criteria:
  - A research Goal, a ledger-to-Plans Goal, and a PlanUnit-generation Goal each complete multi-turn work.
  - None of them writes a Goal field to hold workflow state.
  - Internal Goals do not appear in the Assistant Activity bar and honour the stop epoch.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: workflow_state_absorbed_into_goal
reasoning_tier: high
context_scope: goal_runtime_internal_callers
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Executor_Protocol.md
node_compile_hint:
  mode: goal_internal_caller_boundary
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:GOAL-007
  - pm-assistant-implementation-2026-09-02-recovered:07_DRY_OWNERSHIP_MAP.md#3
preserved_exact_tokens:
  - "ledger-to-Plans"
  - "WorkNode preparation"
negative_constraints:
  - Do not add a workflow-state field to the Goal record for an internal caller.
  - Do not build a second internal Goal engine.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-054 - Goal Change Authority And Two-Path Revision

```yaml
plan_unit_id: GRS-054
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Exactly two paths write objective_text. A direct user edit in Goal Activity Detail writes revision n+1
  with change_source user_direct; Save is the approved change and requires no confirmation dialog, no
  agent review, and no material-difference analysis. An agent-proposed complete replacement, permitted
  only after an explicit user instruction to change the Goal, dispatches cmd.chat.goal.propose_update,
  returns an ApprovalRequest, and writes nothing until the user approves, at which point the accepted text
  is written with change_source agent_proposed_user_approved and the originating approval_id. The agent
  may create a Goal on an explicit user request without a second approval, and may never infer one from a
  long task, repeated failures, a Plan Build, or a schedule. The system must never silently rewrite,
  narrow, broaden, summarize, reformat, translate, or clarify objective_text; an attempt is a typed error,
  not a quiet no-op. Q22, Jared 2026-10-30 (DL-257): Goal Activity Detail consumes the same
  five-family/ten-variant Project theme snapshot, including NieR Light/Dark and its retained Adjust
  parts/background. No Goal-local NieR override, appearance command, stored theme or lifecycle mutation is
  introduced; SSYS-043 owns appearance and migration. For app Goal Activity Detail the same
  five-family/ten-variant appearance comes from the Settings resolver without a Project rung. Goal text
  authority is unchanged by YOLO and scope conversion is not an objective update.
gui_related: true
gui_classification_reason: This defines the Goal editor Save behavior and the approval dialog contents for agent proposals.
depends_on: [GRS-048]
unblocks: []
acceptance_criteria:
  - A direct user edit writes revision n+1 with no approval dialog.
  - An agent proposal writes nothing before approval and nothing after denial or expiry.
  - An unrequested silent rewrite is refused with a typed error.
  - No Goal is created without an explicit user request.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: silent_goal_rewrite_or_inferred_goal
reasoning_tier: high
context_scope: goal_runtime_change_authority
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
  - Plans/Permissions_System.md
node_compile_hint:
  mode: goal_change_authority
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-008"
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-009"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#4.6"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "user_direct"
  - "agent_proposed_user_approved"
  - "Approve Change"
negative_constraints:
  - Do not show the user an approval dialog for the user's own edit.
  - Do not let any subsystem write objective_text outside the two paths.
  - Do not infer a Goal from workload or failure.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-055 - Goal And To-Dos Are Activity Domains

```yaml
plan_unit_id: GRS-055
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal and To-Dos are Activity domains, not transcript cards. The Activity bar renders a compact Goal
  projection with state and a truncated objective, and a hover menu offering Pause/Resume, Cancel, and an
  edit icon that opens Goal Activity Detail in edit mode. Goal Activity Detail shows the full objective,
  an editable field with Save and Cancel edit, the lifecycle controls, and a compact revision History
  listing revision number, timestamp, change_source, and the objective text at that revision. The detail
  view must not show a title field, phases, tranches, child Goals, budgets, a current action, a next
  action, a task drawer, an invented percentage progress bar, or separate scope, done-when, and
  constraints fields. Goal progress is visible through To-Dos and the ordinary transcript. The identical
  Activity/Detail/history controls work in application scope and disclose No project/Computer through
  shared chrome; no app-only Goal card, state or task grouping is created.
gui_related: true
gui_classification_reason: This unit defines the Goal Activity bar projection, hover menu, and Activity Detail surface.
depends_on: [GRS-048, GRS-054]
unblocks: []
acceptance_criteria:
  - No Goal or To-Do card is rendered in the transcript.
  - The Goal hover menu offers Pause/Resume, Cancel, and edit-to-panel.
  - The detail view exposes none of the retired fields.
  - Every control dispatches a registered command and renders disabled with command_not_registered until registration closes.
  - Active updated-v3 refresh uses GRS-064/SP-299 current body/control and accepted history readers with final visibility/owner guards; event observation never supplies current text, pending afterimages or action authority.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node tests/activity-detail-verify.mjs
risk_class: retired_goal_projection_in_transcript
reasoning_tier: standard
context_scope: goal_runtime_activity_surface
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: goal_activity_projection
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/goals.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-010"
  - "pm-assistant-implementation-2026-09-02-recovered:04_GUI_IMPACTS.md#8"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Goal Activity Detail"
  - "Pause/Resume"
  - "Cancel Goal"
negative_constraints:
  - Do not render Goal or To-Dos as transcript cards.
  - Do not show a phase stepper, child goal tree, or budget meter.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-056 - Goal V1 To V2 Migration With Dropped-Field Custody

```yaml
plan_unit_id: GRS-056
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Migration reads pm.goal.record.v1 and writes pm.goal.record.v2 as a one-way structural reduction with
  explicit custody. objective maps to objective_text unchanged and an oversized objective quarantines
  rather than truncating. title, phases, currentPhaseId, tranches, subgoals, child_goal_ids, budget, and
  role-cast fields are dropped and recorded in the migration receipt; evidence attached to a completed
  phase is re-parented to the workflow owner that produced it or retained as an immutable historical
  artifact reference, never deleted to make a migration pass. V1 cancelled maps to a cancellation receipt
  plus removal from the active projection because cancellation is not a V2 state. Revision history is
  synthesized as a single revision 1 with change_source user_direct when none exists; migration never
  fabricates intermediate revisions. In-flight V1 Goals are paused across the boundary and require an
  explicit user resume, and a manually stopped V1 Goal stays stopped. App birth is a deliberate new scope
  edition, not a reinterpretation of migrated Project V1/V2 bodies. Migration never supplies a null
  Project by guessing and never reenrolls an old source under a new hash.
gui_related: false
gui_classification_reason: Migration is a storage and custody operation with no user-visible surface of its own.
depends_on: [GRS-048]
unblocks: []
acceptance_criteria:
  - Every dropped V1 field appears in the migration receipt with its custody disposition.
  - Phase evidence is re-parented or retained, never deleted.
  - Migration pauses in-flight Goals and resumes none of them.
  - A record whose Project or thread edge cannot validate quarantines rather than guessing.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py
  - python3 scripts/pm-plan-index.py validate
risk_class: silent_goal_data_loss_on_migration
reasoning_tier: high
context_scope: goal_runtime_v1_to_v2_migration
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/storage-plan.md
  - Plans/Bootstrap_Planning_Migration.md
node_compile_hint:
  mode: goal_v1_to_v2_migration
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:GOAL-011"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#12.1"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "pm.goal.record.v1"
  - "pm.goal.record.v2"
negative_constraints:
  - Do not delete dropped-field data to make a migration pass.
  - Do not fabricate revision history.
  - Do not resume work during migration.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

## Server command-gap owner closure - Goal handoff family (2026-09-01)

`GoalExecutionHandoffCoordinator` owns one DRY command family in `Plans/goal_handoff_contracts.schema.json`: request, result, error, availability, disabled reason, permission decision, exact-return round trip, and the typed local details action. The six canonical commands and their sole future handlers are:

- `cmd.goal.checkpoint` -> `handlers::goal_handoff::checkpoint`
- `cmd.goal.continue_on_host` -> `handlers::goal_handoff::continue_on_host`
- `cmd.goal.handoff.cancel` -> `handlers::goal_handoff::handoff_cancel`
- `cmd.goal.handoff.retry` -> `handlers::goal_handoff::handoff_retry`
- `cmd.goal.pause` -> `handlers::goal_handoff::pause`
- `cmd.goal.resume_here` -> `handlers::goal_handoff::resume_here`

All six are `handler_unavailable` until central registration, schema binding, the named sole native handler, permission/FileSafe route, production wiring, and receipt-or-admitted-event disposition are current. No fixture or Plan text makes a handler available. Source token `cmd.goal.handoff.open_details` is retained only as the adjudicated spelling for `ui.goal.handoff.open_details`, a typed, bounded, redacted, lazy local projection with no domain handler and no domain EventRecord. Its exact consumers are Goal/Assistant status, Project activity, Goal handoff modal, status bar, and Doctor.

Checkpoint and pause serialize only a durable continuation boundary, source/worktree identity, artifact refs, owner state, generations, and non-secret credential refs; they never freeze, serialize, or migrate a live process. Continue and resume revalidate exact Goal/GoalRun, explicit application or Project scope, source location/current Host/target Host, topology, source, worktree, capability, credential, permission, and checkpoint generations. Retry keeps the same idempotent handoff identity but revalidates the typed failure and all currentness inputs. Cancel targets only the exact cancellable handoff operation. Restart converges from the durable handoff journal to resume, rollback, or `recovery_required`; duplicated, stale, or racing requests cannot produce two continuations. Results restore the exact initiating surface, route, focus, and invocation generation or report `caller_unavailable` without redirecting to a convenient fallback. Requests, results, receipts, logs, details projections, and ObservableWork expose no raw secret, protected authentication content, credential value, or unrestricted filesystem path. App handoff uses GRS-086 current scope/roots/writer and does not invent a Project; source and destination authority are independent.

### GRS-047 - Goal Handoff Command And Local-Projection Closure

```yaml
plan_unit_id: GRS-047
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  GoalExecutionHandoffCoordinator owns six exact checkpoint, pause, continue, resume, retry, and cancel commands through
  one closed request/result/error/availability/disabled/permission family, plus one presentation-only details action.
  Every command remains handler_unavailable until its named sole native handler and complete central integration exist;
  durable checkpoints transfer reconstructible authority only and never claim live-process migration.
gui_related: true
gui_classification_reason: Goal handoff availability, progress, blockers, details, and exact return are visible across five named GUI consumers.
depends_on: [GRS-019, GRS-043]
unblocks: []
acceptance_criteria:
  - The schema and fixtures cover exactly six canonical command IDs, six sole handlers, and ui.goal.handoff.open_details as a no-domain-handler/no-domain-event local action.
  - Goal/Assistant status, Project activity, Goal handoff modal, status bar, and Doctor consume the same owner projection.
  - Checkpoint, pause, continue, resume, retry, cancel, restart, duplicate, stale-generation, race, permission, FileSafe, secret-redaction, and exact-return cases remain typed and fail closed.
  - No command becomes available from schema, fixture, catalog text, or browser/static evidence alone.
validation_surfaces: [Plans/goal_handoff_contracts.schema.json, Plans/goal_handoff_contract_fixtures.json, focused Server owner-bundle-A validator]
risk_class: goal_handoff_false_migration_or_duplicate_continuation
reasoning_tier: high
context_scope: server_command_gap_goal_handoff
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/goal_handoff_contracts.schema.json, future Goal handoff native handler]
node_compile_hint: {mode: goal_handoff_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:server-command-gap-adjudication:rows-77-83]
negative_constraints:
  - Do not serialize or migrate a live process.
  - Do not create a domain handler or EventRecord for ui.goal.handoff.open_details.
  - Do not expose raw secrets, protected authentication content, credential values, or unrestricted paths.
```

### GRS-046 - Frozen Goal Route And Explicit Rebind

```yaml
plan_unit_id: GRS-046
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'A GoalRun freezes its requested and effective provider, model, account, route, Persona,
  mode, topology, policy generations, and resolver evidence at admission. Replan, provider rotation, fallback,
  or user route change creates an explicit revisioned rebind with reason, authority/currentness checks,
  prior/new snapshots, and owner epoch; focus, thread selection, reconnect, compaction, or current Settings
  never silently retarget an admitted GoalRun. App admission uses real thread/Computer/roots with null
  Project; scope conversion cannot use this ordinary runtime rebind to change Goal identity. GRS-087 requires
  linked birth or its separate association transaction. DL-475: a Goal starts with the Persona and model
  of the chat thread that started it. Goals may not use Crews at all, in Project or app scope. Existing
  explicit revisioned runtime rebind rules remain; no separate new-Goal Persona/Crew preference is admitted.
  Testing uses Let the assistant test its work and Speed or thoroughness, never named test profiles. Proof
  completes the Goal without an Ask me to confirm switch; existing pauses remain authoritative.'
gui_related: false
depends_on: [GRS-044, MS-137]
unblocks: []
acceptance_criteria:
  - AGT-003 route identity survives context compaction, client loss, reconnect, and current-catalog change.
  - A required route/account cannot silently fall back; permitted changes produce a new immutable binding and reason.
  - Late prior-binding work cannot commit after rebind or owner-epoch change.
validation_surfaces: [Goal route-freeze and rebind fixtures]
risk_class: goal_route_retargeting
reasoning_tier: high
context_scope: frozen_goal_route
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Models_System.md, Plans/Multi-Account.md]
node_compile_hint: {mode: goal_route_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#AGT-003
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning
  wizard/prd builder/orchestrator that isn''t.'
- DL-475; Jared 2026-11-11, quiet Memory and Goals rulings, settings batch 2
negative_constraints: [Do not retarget a Goal from focus or current settings., Do not commit late prior-binding work.]
```

## Remaining runtime integration addendum (2026-08-13)

`Plans/Shared_Integration_Runtime.md` owns shared connection, synchronization, outbox, resource-governance, operational-awareness, and `ObservableWork` lifecycle seams. Goal Runtime retains Goal/GoalRun lifecycle policy, durable lineage, execution-owner fencing, replan, evidence, and completion truth; Chat and Orchestrator are control/projection consumers.

### Durable Goal, Plan, thread, and agent lineage

A Goal preserves `goal_id`, Goal revision, checkpoint refs, owner-defined Plan lineage refs, originating/current thread refs, agent/WorkNode refs where present, correlation/causation, policy/Persona/route snapshots, evidence/blocker/completion refs, and execution-owner epoch across provider rotation, compaction, restart, client reconnect, and client closure. These relationships are never reconstructed from the focused thread, selected Plan, prompt text, or a client-local transcript.

Provider processes, Goals, agents, tests, and approved work are Server/Execution-Host-owned after durable admission. Closing or disconnecting a client changes observation/control connectivity only. One concrete GoalRun has one accepted execution owner/epoch; transfer requires durable disposition, a safe checkpoint, a new fencing epoch, rejection of late prior-owner writes, and recreation or resolution of nonportable local resources. UI focus, server connection, thread selection, and execution ownership are separate. Reconnect consumes shared epoch-fenced cursor replay or snapshot-plus-live-buffer recovery, deduplicated by durable event identity, and cannot duplicate a Goal transition, child spawn, approval, provider attempt, charge, or completion.

Goal Runtime consumes compact typed `OperationalAwarenessService` and `ObservableWork` projections, fetching detail on demand. It never injects raw registries, full transcripts, process tables, secrets, or all active Goal internals into prompts, and no projection replaces lifecycle, evidence, receipt, or certification truth. Selecting another thread or Plan does not retarget, pause, resume, re-parent, or transfer a Goal.

### BSD, conditional rules, and control gaps

Goal Runtime requests BSD evaluation only through the effective BSD policy in `Plans/Run_Modes.md`. Each assignment has independent route, cursor, stable-prefix fingerprint, budget, health, and Usage lineage; input is a redacted bounded delta; output is read-only, may remain silent, and is deterministically deduplicated. BSD never widens Goal, child, tool, file, network, permission, or cross-project authority and never accesses protected `AuthBrowserSession`. Failure, timeout, refusal, quota, or unhealthy route records degraded advice and Usage/diagnostics without blocking primary work.

Prompt Pipeline conditional-rule decisions may add one concise reminder, request a bounded steer/retry, advance ContextEpoch, and emit a receipt. They cannot own deterministic safety, permission decisions, Goal state transitions, certification, or unbounded retry.

Current command evidence materializes Assistant Chat Goal start and update while visible designs also describe pause, resume, stop, clear, edit, and replan. This owner mints no command IDs. Commands/wiring/GUI owners must census and adjudicate reuse versus new registration and close typed payload/result/error, exact Goal identity/revision, disabled reason, handler, event/receipt, `ObservableWork`, recovery, and production wiring. Until then, an affected visible control is disabled or omitted.

### GRS-044 - Durable Server-Owned Goal Lineage

```yaml
plan_unit_id: GRS-044
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime preserves durable Goal, Plan, thread, child, agent, run, checkpoint, policy, evidence, blocker, receipt, and execution-owner lineage across compaction, restart, disconnect, reconnect, and host transfer. Admitted work remains server-owned; one GoalRun has one accepted owner epoch; shared cursor/snapshot recovery never duplicates an effect.
gui_related: false
gui_classification_reason: Runtime identity, continuation, fencing, and recovery semantics are not visual implementation.
depends_on: [GRS-049, GRS-019, GRS-040]
unblocks: []
acceptance_criteria:
  - Client closure/reconnect preserves Goal execution without duplicate transitions, attempts, charges, or completion.
  - Thread/Plan selection cannot retarget a Goal and transfer rejects late prior-owner writes.
  - OperationalAwarenessService and ObservableWork remain compact projections, not Goal truth.
validation_surfaces: [python3 scripts/pm-plan-index.py validate, future Goal continuation and owner-epoch fixtures]
risk_class: goal_lineage_and_continuation_drift
reasoning_tier: high
context_scope: durable_goal_runtime_lineage
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: durable_goal_lineage_policy, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/02_T3_DURABLE_THREADS_NETWORK_AND_OUTBOX.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/05_BSD_TIME_TRAVEL_GOAL_AND_OPERATIONAL_AWARENESS.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/reference/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md
preserved_exact_tokens: [goal_id, Plan lineage, owner epoch, ObservableWork]
negative_constraints: [Do not derive Goal authority from focus or transcript., Do not treat disconnect as cancellation., Do not let projections certify completion.]
owner_hints: [Plans/Goal_Runtime_System.md, Plans/Shared_Integration_Runtime.md]
```

### GRS-045 - Bounded Advisory Consumers And Goal Control Fail Closure

```yaml
plan_unit_id: GRS-045
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime consumes BSD and conditional-rule outputs as bounded read-only attributable advice. Advice can remain silent, cannot widen authority or access AuthBrowserSession, and cannot block primary work on failure. Goal controls without command, handler, event, revision, and production-wiring closure remain disabled or omitted; this owner invents no IDs.
gui_related: true
gui_classification_reason: Visible Goal control availability, advisory projection, and disabled reasons are user-facing behavior.
depends_on: [GRS-050, GRS-021, RM-050]
unblocks: []
acceptance_criteria:
  - Silent, duplicate, timeout, quota, and failure cases preserve primary progress and Usage attribution.
  - Conditional rules cannot perform deterministic safety or Goal transitions.
  - Every visible Goal mutation control is fully wired or visibly unavailable.
validation_surfaces: [python3 scripts/pm-plan-index.py validate, future Goal BSD and command-gap fixtures]
risk_class: advisory_authority_and_goal_command_drift
reasoning_tier: high
context_scope: goal_advisory_and_control_closure
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Run_Modes.md, Plans/Prompt_Pipeline.md, Plans/assistant-chat-design.md]
node_compile_hint: {mode: goal_advisory_consumer_policy, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/05_BSD_TIME_TRAVEL_GOAL_AND_OPERATIONAL_AWARENESS.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/09_TEST_MIGRATION_AND_ACCEPTANCE_MATRIX.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/reference/ASSISTANT_CHAT_SHARED_CONTRACTS.md
preserved_exact_tokens: [Off, Auto, On, AuthBrowserSession, bounded delta, duplicate suppression]
negative_constraints: [Do not make advice mutation authority., Do not invent Goal command IDs here., Do not present unwired controls as actionable.]
owner_hints: [Plans/Goal_Runtime_System.md, Plans/Run_Modes.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json]
```

## Ledger Compile Addendum - pldg-20260630-001-feature-intake

This addendum compiles containerized-host Goal Runtime consumption obligations from bootstrap ledger `pldg-20260630-001-feature-intake`. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, production build tasks, generated governance artifacts, or a governance seal.

### GRS-032 - Goal Runtime Host Capability Consumption Boundary

```yaml
plan_unit_id: GRS-032
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime may request and consume work that depends on containerized-host capability, but it does not
  dispatch host work directly and cannot treat blocked host state as completion evidence. Host-dependent
  work passes host_capability_ref, host_profile_id, host_assignment_id, execution_unit_context_ref,
  TestRunReceipt refs, host_preflight_receipt, host_execution_receipt, cleanup_retention_receipt, blocked_reason_code, and
  Runtime Artifacts evidence refs through Executor, Automated Testing, Tools, and subagent boundaries.
  Runtime Artifacts remains projection and evidence browsing, not receipt truth.
gui_related: false
gui_classification_reason: Goal Runtime host-capability consumption is backend/runtime behavior, not GUI presentation.
depends_on: [EP-109, RM-048, T-166, ATS-019, RAP-042, CV-303]
unblocks: [OSI-431, OP-028, RGV-015]
acceptance_criteria:
  - Host-dependent work can carry host_capability_ref, host_assignment_id, execution_unit_context_ref, and receipt refs without owning host mutation.
  - Blocked host outcomes are preserved as blocked != failed and cannot be transformed into success.
  - Runtime Artifacts links are used as evidence projection, not as the authoritative receipt source.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal host-evidence fixture
risk_class: goal_runtime_host_certification_drift
reasoning_tier: high
context_scope: goal_runtime_containerized_host_consumption
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - future Goal host-evidence consumption
node_compile_hint:
  mode: goal_runtime_host_capability_consumption
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0040
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0044
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0053
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0069
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0078
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0079
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/implementation_readiness_hardening_20260701.json#execution_lane_matrix
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/subagent_hardening_synthesis_20260701.json#ref-002-testrunreceipt-host-fields
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/subagent_hardening_synthesis_20260701.json#ref-003-blocker-taxonomy-projection-boundary
source_atom_ids: [atom-0040, atom-0044, atom-0053, atom-0069, atom-0078, atom-0079]
preserved_exact_tokens:
  - "agent harnesses"
  - "execution_unit_context"
  - "host_assignment_id"
  - "blocked != failed"
negative_constraints:
  - Do not let Goal Runtime dispatch host work directly.
  - Do not complete from a blocked host state.
  - Do not make Runtime Artifacts the receipt authority.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/orchestrator-subagent-integration.md
  - Plans/Executor_Protocol.md
  - Plans/Automated_Testing_System.md
```

### GRS-002 - One Runtime Engine With Three Product Integrations

```yaml
plan_unit_id: GRS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime uses one Goal Runtime engine with three product integrations labeled A. invisible, B. Goal mode exposed to the user in chat assistant, and C. orchestration flow: invisible internal goals for product flows, visible user-directed Goal mode in Assistant Chat, and Orchestrator goals started by Orchestrator flows, which leave WorkNode readiness, backoff, capacity, and dispatch to Executor. The Orchestrator Goal runtime projection of GoalRun and WorkGraph state under one Goal lifecycle is retired by DL-478: no GoalRun is created, and a WorkGraph is not Goal state. Invisible goals are hands-off for ordinary ambiguity and continue from start to finish unless a hard stop, approval boundary, or true blocker applies. Hard-stop classes include explicit user stop, a forbidden specific action, missing source ledger, missing project plans or inaccessible target artifacts, permissions/file-system failure, unsafe/destructive scope, contradictory goal text, and true infrastructure blocker. Visible goals and Orchestrator goals expose controls and status through their owner surfaces while sharing the same runtime state and lifecycle model.
gui_related: false
gui_classification_reason: This unit defines runtime presentation modes; chat-specific controls are owned by Assistant Chat consumer PlanUnits.
depends_on:
  - GRS-001
unblocks: []
acceptance_criteria:
  - Invisible internal goals, visible Assistant Chat Goal mode, and Orchestrator goals share one lifecycle/state model.
  - The three integrations preserve the labels A. invisible, B. Goal mode exposed to the user in chat assistant, and C. orchestration flow.
  - Invisible goals do not ask row-by-row or ordinary ambiguity questions.
  - Hard stops remain available for authority, safety, missing preconditions, and true blockers.
  - Hard-stop classification preserves explicit user stop, missing source ledger, missing project plans, permissions/file-system failure, unsafe/destructive, and contradictory cases.
  - Orchestrator goals do not replace Executor readiness, backoff, capacity, or dispatch authority.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal Runtime lifecycle tests
risk_class: runtime_split_brain
reasoning_tier: high
context_scope: goal_runtime_system
implementation_surfaces:
  - future Goal Mode service
  - future Planning Wizard
  - Plans/assistant-chat-design.md
  - Plans/Orchestrator_Page.md
  - Plans/Executor_Protocol.md
node_compile_hint:
  mode: shared_goal_runtime
  create_worknodes: false
source_lineage:
  - pldg-20260618-001-prd-planning-wizard:atom-0001
  - pldg-20260618-001-prd-planning-wizard:atom-0002
  - pldg-20260618-001-prd-planning-wizard:atom-0004
  - pldg-20260618-001-prd-planning-wizard:atom-0158
  - pldg-20260618-001-prd-planning-wizard:atom-0159
  - pldg-20260618-001-prd-planning-wizard:atom-0160
  - pldg-20260618-001-prd-planning-wizard:atom-0161
  - pldg-20260616-001-goal-runtime-system:atom-0006
  - pldg-20260616-001-goal-runtime-system:atom-0007
  - pldg-20260616-001-goal-runtime-system:atom-0008
  - pldg-20260616-001-goal-runtime-system:dec-0003
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0003
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0008
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0009
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0013
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0007
preserved_exact_tokens:
  - "same engine"
  - "A. invisible"
  - "B. Goal mode exposed to the user in chat assistant"
  - "C. orchestration flow"
  - "invisible internal goals"
  - "visible assistant-chat goals"
  - "Goal mode exposed to the user in chat assistant"
  - "orchestration flow"
  - "one Goal Runtime engine"
  - "GoalRun"
  - "WorkGraph"
  - "COMPLETELY hands off"
  - "from start to finish"
  - "hard-stop exceptions"
  - "explicit user stop"
  - "missing source ledger"
  - "missing project plans"
  - "permissions/file-system failure"
  - "unsafe/destructive"
  - "contradictory"
negative_constraints:
  - Do not create a separate invisible-goal lifecycle that diverges from visible Goal Mode.
  - Do not ask row-by-row or ordinary ambiguity questions during invisible internal goals.
  - Do not let Orchestrator projections become Executor scheduler truth.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
  - Plans/chain-wizard-flexibility.md
  - Plans/Orchestrator_Page.md
```

### GRS-003 - Invisible Planning Wizard Goal Boundary

```yaml
plan_unit_id: GRS-003
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Future Planning Wizard and PRD Builder flows use the v2 ledger system conversationally first, preserving exact user intent before any invisible Goal conversion runs. After readiness, invisible Goal Mode may convert the accepted ledger to requirements docs, Plans, or graph-preparation artifacts while the Planning Wizard UI stays minimal with statuses such as Updating plan docs, Building project plan graph, and Reconciling feature requirements. Conversational PRD Builder work is not a default Orchestrator WorkNode; any later Orchestrator handoff is explicit and carries ledger lineage, readiness evidence, and Goal Runtime receipts. Legacy Chain Wizard and Requirements Doc Builder references remain compatibility/source-lineage aliases only.
gui_related: true
gui_classification_reason: This unit includes user-visible Planning Wizard UI minimalism during invisible goals.
depends_on:
  - GRS-002
unblocks: []
acceptance_criteria:
  - Ledger-to-Plans transfer can invoke invisible Goal Runtime without exposing row-by-row decisions.
  - Planning Wizard maintains structured ledger source state before invoking invisible Goal Mode to convert the ledger to the plan docs.
  - PRD Builder uses the ledger system conversationally before invisible Goal conversion.
  - Invisible PRD Builder conversion goals are not default Orchestrator WorkNodes.
  - Minimal Planning Wizard status examples include Updating plan docs, Building project plan graph, and Reconciling feature requirements.
  - Planning Wizard does not re-own Goal Runtime execution semantics.
  - Any Orchestrator handoff from PRD Builder is explicit and preserves ledger lineage, readiness evidence, and receipts.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Planning Wizard integration review
risk_class: planning_wizard_runtime_drift
reasoning_tier: standard
context_scope: planning_wizard_integration
implementation_surfaces:
  - future Planning Wizard
  - Plans/chain-wizard-flexibility.md
  - Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: invisible_goal_consumer_boundary
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0013
  - pldg-20260616-001-goal-runtime-system:atom-0014
  - pldg-20260616-001-goal-runtime-system:atom-0015
  - pldg-20260616-001-goal-runtime-system:dec-0011
  - pldg-20260616-001-goal-runtime-system:q-0001
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0004
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0007
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0103
preserved_exact_tokens:
  - "Chain Wizard ledger-to-Plans"
  - "structured ledger"
  - "convert the ledger to the plan docs"
  - "invisible Goal Mode"
  - "Updating plan docs"
  - "Building project plan graph"
  - "Reconciling feature requirements"
  - "Requirements Doc Builder"
  - "ledger system"
  - "conversational"
  - "not a default Orchestrator WorkNode"
  - "exact redesigned Chain Wizard flow"
  - "current Chain Wizard docs are incomplete"
  - "current plans for the chain wizard are wrong/incomplete"
  - "completely redo all that after goal mode is finalized"
negative_constraints:
  - Do not treat current Chain Wizard docs as final Goal Runtime design.
  - Do not turn invisible Planning Wizard execution into a row-by-row user questioning flow.
  - Do not treat conversational ledger capture as a Goal run by default.
  - Do not treat invisible PRD Builder conversion goals as Orchestrator WorkNodes by default.
  - Do not define concrete Planning Wizard UI flow, layout, copy, or screen behavior in Goal Runtime canon; route those details to Planning Wizard and Assistant Chat owner docs.
compatibility_only_notes:
  - Chain Wizard and Requirements Doc Builder are retained in preserved_exact_tokens and source_lineage as historical aliases for Planning Wizard and PRD Builder.
stale_retired_dispositions:
  - Chain Wizard is retired as current product/workflow terminology; current prose uses Planning Wizard.
  - Requirements Doc Builder is retired as current product terminology; current prose uses PRD Builder.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Wizard.md
  - Plans/PRD_Builder.md
  - Plans/chain-wizard-flexibility.md
  - Plans/assistant-chat-design.md
```

### GRS-004 - Whole-Goal Coherence With Sharded Inputs

```yaml
plan_unit_id: GRS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime must preserve whole-task coherence while operating over sharded ledgers, sharded Plans, document maps, manifests, compact state, and source/target universes. Shard-group focus carries the whole goal summary, current focus, full objective, full source set/source universe, full target set/target universe, inspected scopes, uninspected scopes, hash/version metadata, and owner/consumer coverage; workers may request more context through runtime retrieval for source shards, target docs, code files, logs, images, or tests. Sharding is access, recovery, and verification infrastructure; it is not D2-style workflow slicing and must not become the core execution model.
gui_related: false
gui_classification_reason: Sharded source/context handling is runtime and document infrastructure, not GUI behavior.
depends_on:
  - GRS-001
unblocks: []
acceptance_criteria:
  - Goal Runtime records the source and target universe for each goal.
  - Compact state can resume work without losing whole-goal context.
  - Document maps/manifests expose enough identity to recover exact source shards when needed.
  - Worker context includes the whole goal summary and current focus rather than only a tiny slice.
  - Runtime context requests can fetch additional source shards, target docs, code files, logs, images, and tests.
  - Completion coverage tracks inspected scopes, uninspected scopes, hash/version metadata, and owner/consumer relationships.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future context/resume tests
risk_class: context_fragmentation
reasoning_tier: high
context_scope: repo_and_goal_context
implementation_surfaces:
  - future Goal Mode service
  - Plans/ledgers/v2
  - Plans/.plan_index
node_compile_hint:
  mode: context_and_shard_contract
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0009
  - pldg-20260616-001-goal-runtime-system:atom-0010
  - pldg-20260616-001-goal-runtime-system:atom-0011
  - pldg-20260616-001-goal-runtime-system:atom-0012
  - pldg-20260616-001-goal-runtime-system:atom-0066
  - pldg-20260616-001-goal-runtime-system:atom-0067
  - pldg-20260616-001-goal-runtime-system:atom-0068
  - pldg-20260616-001-goal-runtime-system:dec-0007
  - pldg-20260616-001-goal-runtime-system:corr-0003
preserved_exact_tokens:
  - "whole-task coherence"
  - "sharded ledgers"
  - "sharded Plans"
  - "document maps"
  - "manifests"
  - "compact-state-first resume"
  - "whole goal summary"
  - "current focus"
  - "request more context"
  - "source shards"
  - "target docs"
  - "code files"
  - "logs"
  - "images"
  - "tests"
  - "source and target universe"
  - "source universe"
  - "target universe"
  - "inspected scopes"
  - "uninspected scopes"
  - "hash"
  - "owner"
  - "consumer"
  - "source_ledger_manifest"
  - "source_ledger_shards"
  - "target_plan_manifest"
  - "target_plan_shards"
  - "project_doc_index"
  - "goal_work_journal"
  - "goal_change_plan"
  - "goal_apply_report"
  - "goal_completion_report"
  - "Sharding is not D2-style workflow slicing"
negative_constraints:
  - Do not let sharding fragment the agent's understanding of the whole goal.
  - Do not recreate D2-style staged workflow slicing through shard boundaries.
  - Do not tell the worker to only process a tiny slice and forget the rest.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

### GRS-005 - Durable Goal State And Event Log

```yaml
plan_unit_id: GRS-005
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-048
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The concise Goal V2 record replaces the expanded durable Goal state under GRS-048 (DL-478); the old text below is retained for lineage only.
  Goal Runtime owns durable execution state for each goal, including objective, lifecycle status, task list, allowed scope, constraints, budgets, attachment manifest, child goals, evidence references, completion receipt, revision, and append-only goal event log. Goal state survives compaction, restarts, and model switches, and optimistic concurrency prevents stale overwrite.
gui_related: false
gui_classification_reason: Durable goal state and event logs are runtime/persistence contracts, not GUI implementation.
depends_on:
  - GRS-002
unblocks: []
acceptance_criteria:
  - A resumed goal can reconstruct objective, constraints, tasks, status, child goals, evidence, and receipt state.
  - Concurrent or stale goal updates are rejected or reconciled through revision checks.
  - 'Amended 2026-10-31 (DL-270): the storage substrate is fixed. Goal records and the append-only goal event log persist in the canonical seglog and redb families (SP-335, SP-336, SP-340). SQLite and SQLite-format engines are not options (SP-342) and there is no always-on JSONL copy (SP-339); people read goal events through pm tail and pm export (SP-339). Required state fields are unchanged.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future goal-state persistence tests
risk_class: durable_state_loss
reasoning_tier: high
context_scope: goal_runtime_state
implementation_surfaces:
  - future Goal Mode service
  - future storage layer
node_compile_hint:
  mode: durable_goal_state_contract
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0031
  - pldg-20260616-001-goal-runtime-system:atom-0032
  - pldg-20260616-001-goal-runtime-system:atom-0033
  - pldg-20260616-001-goal-runtime-system:atom-0034
  - pldg-20260616-001-goal-runtime-system:q-0004
preserved_exact_tokens:
  - "durable execution data"
  - "append-only goal event log"
  - "goal_events.jsonl"
  - "goal_revision"
  - "expected_goal_revision"
  - "compare-and-swap"
  - "acceptance_criteria"
  - "non_goals"
  - "work_queue"
  - "model_policy"
  - "evidence_index"
  - "persisted runtime state"
  - "Optimistic concurrency"
  - "compaction, restarts, model switches"
  - "database tables, project files, or a hybrid"
negative_constraints:
  - Do not let exact persistence substrate deferral remove the durable state contract.
  - Do not allow stale goal state to silently overwrite newer state.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-006 - Scheduler Continuation And Revisioned Goal Updates

```yaml
plan_unit_id: GRS-006
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Host-owned try_start_turn_if_idle reloads canonical concise Goal/body/control and exact thread scope,
  verifies currentness, owner permission/root/storage/recovery and Stop epochs, and admits one bounded
  ordinary turn under the existing run limits. App continuation uses GRS-086; scope conversion uses
  GRS-087. Objective updates retain the exact two accepted sources and revision chain. Legacy
  previous_revision/objective_update/constraint_added/active_subgoals_notified fields, child Goal
  re-scoping and Goal budgets are compatibility/source-lineage only under GRS-048/051; they are not active
  Goal fields or a second scheduler.
gui_related: false
gui_classification_reason: Scheduler continuation and revisioning are runtime behavior; visible controls are Assistant Chat consumer behavior.
depends_on:
  - GRS-048
unblocks: []
acceptance_criteria:
  - "The host reloads canonical state and Stop/currentness/root/permission/writer evidence before every bounded turn."
  - "Goal revision writes use the current two-source text contract; retired child/role/budget fields stay lineage-only."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future scheduler state-machine tests
risk_class: scheduler_drift
reasoning_tier: high
context_scope: goal_runtime_scheduler
implementation_surfaces:
  - future Goal Mode scheduler
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: scheduler_revision_contract
  create_worknodes: false
source_lineage:
  - "pldg-20260616-001-goal-runtime-system:atom-0035"
  - "pldg-20260616-001-goal-runtime-system:atom-0036"
  - "pldg-20260616-001-goal-runtime-system:atom-0037"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Runtime-driven continuation"
  - "runtime-driven idle continuation"
  - "thread is idle"
  - "scheduler"
  - "not model self-recursion"
  - "try_start_turn_if_idle"
  - "User preemption"
  - "constraint updates"
  - "user message pending"
  - "re-steer"
  - "Goal updates are revisioned"
  - "goal_revision"
  - "previous_revision"
  - "objective_update"
  - "constraint_added"
  - "active_subgoals_notified"
  - "stale child goals"
negative_constraints:
  - Do not rely on the worker model's final answer as the scheduler completion source.
  - Do not apply material goal updates as silent mutable prompt text.
  - Do not rely on a model saying "continue" as the only loop mechanism.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
```

### GRS-007 - Goal Replan Event For Material Changes

```yaml
plan_unit_id: GRS-007
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-054
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Direct user edits and approved agent proposals replace Goal Replan Events under GRS-054 (DL-478); the old text below is retained for lineage only.
  Material mid-goal user changes create an explicit Goal Replan Event. The runtime pauses scheduling, classifies the interruption as pause/resume, stop/cancel, constraint update, scope expansion, scope reduction, goal replacement, or clarifying instruction, computes impact, updates the visible task list, re-steers or cancels child goals, and then resumes when valid. Trivial clarifications may apply inline; hard constraints apply immediately; forks are reserved for alternate paths or material conflicts.
gui_related: true
gui_classification_reason: The runtime event includes user-visible task-list updates and chat-facing replan feedback.
depends_on:
  - GRS-006
unblocks: []
acceptance_criteria:
  - Material scope and constraint changes produce a durable Goal Replan Event.
  - Hard constraints are applied immediately rather than waiting for a phase boundary.
  - Active and child work is cancelled, re-scoped, forked, or allowed to finish only after impact analysis.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future goal-update/replan tests
risk_class: silent_goal_mutation
reasoning_tier: high
context_scope: goal_runtime_updates
implementation_surfaces:
  - future Goal Mode scheduler
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: goal_replan_event
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0094
  - pldg-20260616-001-goal-runtime-system:atom-0095
  - pldg-20260616-001-goal-runtime-system:dec-0014
preserved_exact_tokens:
  - "pause / resume"
  - "stop / cancel"
  - "constraint update"
  - "scope expansion"
  - "scope reduction"
  - "goal replacement"
  - "clarifying instruction"
  - "Goal Replan Event"
  - "pauses scheduling"
  - "updates the visible task list"
  - "hard constraints apply immediately"
negative_constraints:
  - Do not silently mutate a running goal for material scope or constraint changes.
  - Do not queue hard constraints until the current phase finishes.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
```

### GRS-008 - Objective Attachments And Phase-Bound Snapshots

```yaml
plan_unit_id: GRS-008
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-048
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Goal objective attachment bundles and phase-bound input freezing are retired: a Goal V2 record carries no attachment manifest and freezes no snapshot, and every freeze is owned by the workflow that needs it. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-048.
  Goal Runtime preserves oversized objectives, large pasted blocks, image attachments, and remote-session attachments as runtime-readable objective attachment bundles. Objective attachment bundles include goal-objective.md, pasted-text-N.txt, and attachments/manifest.json; local images and remote image URLs must resolve to runtime-readable paths or artifact IDs for local and remote app-server sessions. Objective bundles and referenced attachments freeze at goal creation; read/evaluation inputs freeze at certification or phase boundaries; active editing uses live state while recording start state, checkpoints, diffs, hashes, VCS identity, and test-state identity for replayable evidence.
gui_related: false
gui_classification_reason: Attachment preservation and snapshot identity are runtime/evidence behavior, not visual presentation.
depends_on:
  - GRS-005
unblocks: []
acceptance_criteria:
  - Attachments are materialized to paths or artifact IDs that workers and verifiers can read.
  - Attachment bundles preserve goal-objective.md, pasted-text-N.txt, attachments/manifest.json, runtime-readable paths, local images, and remote image URLs where applicable.
  - Evidence records identify the source state used for each judgment.
  - Coding goals do not pretend the entire repo is static, but certification does not rely on unspecified latest state.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future attachment preservation tests
risk_class: evidence_reproducibility
reasoning_tier: high
context_scope: goal_inputs_and_evidence
implementation_surfaces:
  - future Goal Mode service
  - future runtime artifact storage
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
node_compile_hint:
  mode: attachment_snapshot_contract
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0038
  - pldg-20260616-001-goal-runtime-system:atom-0039
  - pldg-20260616-001-goal-runtime-system:atom-0040
  - pldg-20260616-001-goal-runtime-system:atom-0099
  - pldg-20260616-001-goal-runtime-system:atom-0100
  - pldg-20260616-001-goal-runtime-system:dec-0010
  - pldg-20260616-001-goal-runtime-system:dec-0016
  - pldg-20260616-001-goal-runtime-system:corr-0005
preserved_exact_tokens:
  - "oversized text"
  - "large pasted blocks"
  - "image attachments"
  - "remote app-server sessions"
  - "objective attachment bundle"
  - "snapshotted at goal phase boundaries"
  - "Freeze the objective bundle"
  - "Freeze referenced attachments"
  - "Freeze read/evaluation inputs"
  - "VCS commit/diff identity"
  - "goal-objective.md"
  - "pasted-text-N.txt"
  - "attachments/manifest.json"
  - "runtime-readable paths"
  - "local images"
  - "remote image URLs"
negative_constraints:
  - Do not lose attachments when a goal runs in a remote session.
  - Do not truncate or lose large pasted goal content or image inputs.
  - Do not preserve only placeholder tokens for images, large pasted text, or oversized objectives.
  - Do not base certification on an unspecified latest file state.
  - Do not let stale snapshots cause the agent to ignore legitimate current changes.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

### GRS-009 - Worker Role Separation And Bounded Authority

```yaml
plan_unit_id: GRS-009
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-049
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The Goal-specific worker/planner/evaluator/reducer/verifier/adjudicator role separation is retired as a Goal Runtime requirement; bounded authority and evidence discipline now belong to the executing run owner and to Review runs. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-049.
  Goal Runtime separates worker, planner, evaluator, reducer, verifier, adjudicator, and runtime controller roles. Workers have bounded authority, and weak-worker outputs are proposal only until stronger or deterministic layers verify, merge, route, or complete them. A low quality agent over massive documents may miss a lot, hallucinate issues, or claim no issues, and must never make global completion judgment. Material worker claims carry source_spans, target_spans, and evidence_refs; no-material claims use no_material_items_found with source_span_checked and reason duplicate, nonmaterial, already_covered, or context_only. Unsupported content cannot become canonical plan content or completion evidence. Workers cannot certify global or parent completion by themselves. Risk-triggered verification escalates when worker capability, confidence, scope, evidence, or validation status is insufficient.
gui_related: false
gui_classification_reason: Runtime role separation and safety policy are backend/control-plane behavior.
depends_on:
  - GRS-006
unblocks: []
acceptance_criteria:
  - Worker roles cannot unilaterally mark a goal complete.
  - Runtime policy can route stronger evaluation or adjudication when evidence or risk demands it.
  - No-op or low-change completion claims require coverage evidence.
  - Material and no-material worker claims preserve source_spans, target_spans, evidence_refs, no_material_items_found, source_span_checked, and duplicate/nonmaterial/already_covered/context_only reasons.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future verifier/escalation policy tests
risk_class: weak_worker_false_completion
reasoning_tier: high
context_scope: goal_runtime_safety
implementation_surfaces:
  - future Goal Mode service
  - future model/provider policy layer
node_compile_hint:
  mode: role_separation_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0041
  - pldg-20260616-001-goal-runtime-system:atom-0042
  - pldg-20260616-001-goal-runtime-system:atom-0043
  - pldg-20260616-001-goal-runtime-system:atom-0044
  - pldg-20260616-001-goal-runtime-system:atom-0045
  - pldg-20260616-001-goal-runtime-system:atom-0046
  - pldg-20260616-001-goal-runtime-system:dec-0006
preserved_exact_tokens:
  - "Low-quality agents cannot certify global completion"
  - "low quality agent"
  - "massive documents"
  - "misses a lot"
  - "hallucinates issues"
  - "no issues"
  - "must never make global completion judgment"
  - "Model role separation"
  - "Workers have bounded authority"
  - "Evidence-backed claims"
  - "Coverage evidence for no-op results"
  - "Risk-triggered verification escalation"
  - "reducer"
  - "runtime controller"
  - "proposal only"
  - "source_spans"
  - "target_spans"
  - "evidence_refs"
  - "no_material_items_found"
  - "source_span_checked"
  - "duplicate"
  - "nonmaterial"
  - "already_covered"
  - "context_only"
  - "unsupported content"
  - "canonical plan content"
negative_constraints:
  - Do not let weak agents certify global completion.
  - Do not rely on worker confidence alone when escalation triggers are present.
  - Do not accept unsupported invented requirements.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-010 - Model Role Policy And Certification-Tier Verifier Requirements

```yaml
plan_unit_id: GRS-010
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-049
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Goal-owned model-role policy with mandatory verifier and adjudicator tiers is retired; model selection belongs to Models System and any reviewer is an explicitly configured Review run. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-049.
  Goal Runtime persists separate model-role policy for worker execution and verifier/adjudicator authority. The role-policy record names worker_default, planner, evaluator, adjudicator, and verifier roles, and escalation inputs include risk_class, failure_count, task type, and provider constraints. Goal Mode must provide native goal support for users will be using other models; lower quality agent paths require stronger evidence gates/escalation and must not assume the newest/biggest/highest quality model. The verifier/adjudicator model may inherit the worker model only when the inherited model satisfies the required policy for the goal's certification tier. Low-risk goals can inherit by default; standard and strong-certification goals use policy-derived verifier/adjudicator requirements; strong-certification goals block, not merely warn, when the requirement cannot be met. Exact provider-specific default tier mappings remain deferred.
gui_related: false
gui_classification_reason: This unit defines runtime/provider model-role policy, not the Settings GUI control.
depends_on:
  - GRS-009
unblocks: []
acceptance_criteria:
  - Runtime configuration supports independent worker and verifier/adjudicator role settings.
  - Role-policy records preserve worker_default, planner, evaluator, adjudicator, verifier, risk_class, failure_count, and provider constraints.
  - Strong-certification goals cannot proceed with an underqualified verifier/adjudicator model.
  - Provider-specific default mappings can be added later without changing the role-policy contract.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future model-role policy tests
risk_class: model_role_policy_drift
reasoning_tier: high
context_scope: goal_runtime_model_policy
implementation_surfaces:
  - future Goal Mode service
  - future Settings model policy storage
  - Plans/FinalGUISpec.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
node_compile_hint:
  mode: verifier_adjudicator_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0075
  - pldg-20260616-001-goal-runtime-system:atom-0076
  - pldg-20260616-001-goal-runtime-system:atom-0104
  - pldg-20260616-001-goal-runtime-system:atom-0105
  - pldg-20260616-001-goal-runtime-system:dec-0018
  - pldg-20260616-001-goal-runtime-system:dec-0019
  - pldg-20260616-001-goal-runtime-system:q-0005
preserved_exact_tokens:
  - "Runtime-neutral model support"
  - "worker model"
  - "verifier/adjudicator model"
  - "inherit the worker only when"
  - "goal's certification tier"
  - "Low-risk goals can inherit by default"
  - "must block, not merely warn"
  - "worker_default"
  - "planner"
  - "evaluator"
  - "adjudicator"
  - "verifier"
  - "risk_class"
  - "failure_count"
  - "provider constraints"
  - "users will be using other models"
  - "native goal support"
  - "lower quality agent"
  - "newest/biggest/highest quality model"
negative_constraints:
  - Do not hard-code one provider/model as required for correctness.
  - Do not hard-code Goal Mode correctness to a single model/provider.
  - Do not force verifier/adjudicator work to use the same model setting as ordinary worker execution.
  - Do not treat inheritance as always valid for verifier/adjudicator roles.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
```

### GRS-011 - Provider-Neutral Escalation Triggers

```yaml
plan_unit_id: GRS-011
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-049
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The initiating chat model and workflow-owned Review replace Goal-specific verifier escalation under GRS-049 (DL-478); the old text below is retained for lineage only.
  Goal Runtime escalates to a stronger verifier, second-pass worker, adjudicator, or stronger policy handling when evidence is incomplete, stale, or non-replayable; child outputs conflict; retries or blockers repeat; strong-certification surfaces are touched; destructive or governance actions are proposed; worker confidence is low; high-density slice or high-signal input produces an empty/weak result; target conflict, large deletion/replacement, or failing tests appear; writes are out of scope; validators fail; or completion claims are unsupported.
gui_related: false
gui_classification_reason: Escalation policy is runtime safety behavior, not GUI implementation.
depends_on:
  - GRS-009
  - GRS-010
unblocks: []
acceptance_criteria:
  - Escalation triggers are evaluated independently of provider-specific model names.
  - Unsupported completion claims cannot pass certification merely because the worker says the goal is done.
  - Validator failures and out-of-scope writes escalate even when worker confidence is high.
  - High-density slices, target conflicts, large deletions/replacements, failing tests, and low-confidence worker output escalate to stronger review.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future escalation policy tests
risk_class: unsupported_completion_claim
reasoning_tier: high
context_scope: goal_runtime_safety
implementation_surfaces:
  - future Goal Mode service
  - future verifier/adjudicator policy layer
node_compile_hint:
  mode: escalation_trigger_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0046
  - pldg-20260616-001-goal-runtime-system:atom-0106
  - pldg-20260616-001-goal-runtime-system:dec-0020
preserved_exact_tokens:
  - "incomplete/stale/non-replayable evidence"
  - "conflicting child outputs"
  - "repeated retries/blockers"
  - "strong-certification surfaces"
  - "destructive/governance actions"
  - "low worker confidence"
  - "stronger verifier"
  - "second-pass worker"
  - "adjudicator"
  - "high-density slice"
  - "target conflict"
  - "large deletion"
  - "failing tests"
  - "out-of-scope writes"
  - "validator failures"
  - "unsupported completion claims"
negative_constraints:
  - Do not certify completion from unsupported claims.
  - Do not ignore failed validators or out-of-scope writes.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-012 - Goal Completion Receipt Authority

```yaml
plan_unit_id: GRS-012
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-050
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Evidence-gated completion replaces Goal completion certification under GRS-050 (DL-478); the old text below is retained for lineage only.
  Every goal produces a Goal Completion Receipt. Completion is a runtime-certified state, not a worker-model judgment. A worker can propose completion, but the controller/evaluator/certifier decides whether the goal is complete. Required inputs must be inventoried, required work represented or dispositioned, validations run or explicitly skipped with reason, acceptance criteria satisfied, unresolved items explicit, and no required source or target areas left unaccounted for. Ledger-to-Plans completion additionally requires material ledger content represented in live Plans or intentionally captured as open questions or unresolved decisions, conflicts preserved, unsupported inventions absent, and source-to-target evidence present. Receipts separate source evidence, canonical evidence, process evidence, governance evidence, unresolved items, changed artifacts, and validator outcomes.
gui_related: false
gui_classification_reason: Completion receipt authority and evidence classes are runtime/governance behavior.
depends_on:
  - GRS-009
  - GRS-011
unblocks: []
acceptance_criteria:
  - Every goal has a receipt or a stopped/blocked/degraded receipt explaining why completion is not certified normally.
  - Receipts distinguish worker claims from controller/evaluator/certifier decisions.
  - Evidence classes are recorded without treating ledger/source memory as canonical product truth.
  - Goal completion certification verifies that required inputs were inventoried, represented or dispositioned, validations ran, acceptance criteria are satisfied, unresolved items are explicit, and no required source/target areas are unaccounted for.
  - Ledger-to-Plans receipts prove material ledger content in live Plans or explicit open-question/unresolved-decision disposition, conflicts preserved, unsupported inventions absent, and source-to-target evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future completion receipt validators
risk_class: false_completion
reasoning_tier: high
context_scope: goal_completion
implementation_surfaces:
  - future Goal Mode service
  - future runtime evidence storage
node_compile_hint:
  mode: completion_receipt_authority
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0047
  - pldg-20260616-001-goal-runtime-system:atom-0048
  - pldg-20260616-001-goal-runtime-system:atom-0049
  - pldg-20260616-001-goal-runtime-system:atom-0093
  - pldg-20260616-001-goal-runtime-system:dec-0013
preserved_exact_tokens:
  - "Evidence-based completion certification"
  - "Goal Completion Receipt"
  - "source/canonical/process evidence separation"
  - "worker can propose completion"
  - "controller/evaluator/certifier decides"
  - "runtime-certified state"
  - "not a worker-model judgment"
  - "completion certification"
  - "inventoried"
  - "represented"
  - "dispositioned"
  - "acceptance criteria"
  - "unaccounted for"
  - "material ledger content"
  - "represented in Plans"
  - "open questions"
  - "unresolved decisions"
  - "conflicts preserved"
  - "unsupported inventions absent"
  - "source-to-target evidence"
negative_constraints:
  - Do not let done be only a worker-model judgment.
  - Do not allow a worker or child goal to certify global or parent completion by itself.
  - Do not count source ledger text, scaffold, or process artifacts as canonical live Plans evidence.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

### GRS-013 - Risk-Tiered Completion Certification

```yaml
plan_unit_id: GRS-013
unit_type: validation_criterion
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-050
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Risk-tiered Goal completion certification with an independent verifier role is retired; Goal V2 completes only on completion evidence supplied by the owning caller, with no Goal-imposed certification tier. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-050.
  Completion certification is tiered by risk and phase. Lightweight read-only or answer-only goals require final answer, addressed objective, known uncertainty, no file mutation, and no hidden blocker. Standard code/doc work requires changed files, task checklist disposition, relevant tests/checks run or skipped with reason, no known unresolved blockers, and respected user constraints. Strong-certification goals require replayable evidence, source-to-target mapping where applicable, independent verifier or verifier role, deterministic validators where available, changed artifact hashes, explicit unresolved/open items, and written completion certificate.
gui_related: false
gui_classification_reason: Certification tiers are runtime/validation policy, not GUI implementation.
depends_on:
  - GRS-012
unblocks: []
acceptance_criteria:
  - File-writing, Plan-writing, code-editing, test-running, migration, destructive, and governance-sensitive goals use stronger certification than read-only goals.
  - Strong-certification receipts include replayable evidence and independent/deterministic verification where available.
  - Standard receipts account for checks, changed files, constraints, and blockers.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future receipt-tier validators
risk_class: certification_underfit
reasoning_tier: high
context_scope: goal_completion
implementation_surfaces:
  - future Goal Mode service
  - future verifier/adjudicator policy layer
node_compile_hint:
  mode: tiered_completion_certification
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0089
  - pldg-20260616-001-goal-runtime-system:atom-0090
  - pldg-20260616-001-goal-runtime-system:atom-0091
  - pldg-20260616-001-goal-runtime-system:atom-0092
  - pldg-20260616-001-goal-runtime-system:dec-0013
preserved_exact_tokens:
  - "Every goal requires a Goal Completion Receipt"
  - "Lightweight certification"
  - "Standard certification"
  - "Strong certification"
  - "changed files listed"
  - "task checklist completed"
  - "skipped with reason"
  - "replayable evidence"
  - "source-to-target mapping"
  - "deterministic validators"
  - "changed artifact hashes"
  - "completion certificate written"
negative_constraints:
  - Do not certify normal code/doc work without accounting for checks and constraints.
  - Do not mark governance-sensitive or mutation-heavy goals complete without stronger certification.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-014 - Verifier Unavailable And Evidence Retention Policy

```yaml
plan_unit_id: GRS-014
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-050
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Verifier and adjudicator availability tiering is retired from Goal Runtime; a Goal never blocks on a Goal-specific reviewer because Goal Runtime no longer requires one. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-050.
  Verifier/adjudicator unavailable behavior is tiered: low-risk goals may finish with a degraded receipt; standard goals may degrade only when no mutation or required check is affected; strong-certification goals become blocked, not complete. Receipts retain hashes, summaries, changed files, command identities, validator outputs, child receipts, verifier/adjudicator decisions, and source-to-target mappings where relevant. Raw logs are capped, redacted, separately stored, and referenced by hash/path.
gui_related: false
gui_classification_reason: Degraded verification and evidence retention are runtime/evidence policy, not GUI implementation.
depends_on:
  - GRS-013
unblocks: []
acceptance_criteria:
  - Strong-certification goals do not complete when verifier/adjudicator requirements cannot be met.
  - Standard degraded receipts are allowed only when mutation and required checks are unaffected.
  - Raw logs are never stored uncapped or unredacted inside the receipt.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future evidence retention/redaction validators
risk_class: evidence_retention_drift
reasoning_tier: high
context_scope: goal_completion_evidence
implementation_surfaces:
  - future Goal Mode service
  - future runtime artifact storage
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: verifier_degraded_mode_and_retention
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0107
  - pldg-20260616-001-goal-runtime-system:atom-0109
  - pldg-20260616-001-goal-runtime-system:dec-0021
  - pldg-20260616-001-goal-runtime-system:dec-0023
preserved_exact_tokens:
  - "low-risk goals may finish with a degraded receipt"
  - "standard goals may degrade only when no mutation or required check is affected"
  - "strong-certification goals become blocked, not complete"
  - "hashes"
  - "summaries"
  - "changed files"
  - "command identities"
  - "validator outputs"
  - "child receipts"
  - "verifier/adjudicator decisions"
  - "source-to-target mappings"
  - "Raw logs"
  - "capped"
  - "redacted"
  - "separately stored"
  - "referenced by hash/path"
negative_constraints:
  - Do not complete strong-certification goals in degraded verifier mode.
  - Do not retain secrets in logs or receipts.
  - Do not store uncapped raw logs inline in completion receipts.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/storage-plan.md
compatibility_only_notes:
  - Plans/Project_Output_Artifacts.md remains a boundary/distinction reference only; it does not own Goal Runtime evidence receipts.
```

### GRS-015 - Progress Fingerprints, Budgets, And Validators

```yaml
plan_unit_id: GRS-015
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-051
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Goal-owned hard budgets and limit gates are retired; no-progress and repeated-blocker detection remains with the executing run owner and quota truth remains with the Usage and scheduling owners. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-051.
  Goal Runtime uses progress_fingerprint records, blocker_signature, artifact hashes, retry/blocker detection, repeat_count, no-progress continuations, hard budgets, limit statuses, and deterministic validators as first-class gates. Budget and limit gates carry exact fields max_turns, max_tokens, max_wall_time_seconds, max_parallel_agents, budget_limited, and usage_limited. Repeated identical blockers without artifact change route to repair/adjudication rather than infinite retry, and a goal cannot hide repeated non-progress, validator failure, or budget exhaustion behind a normal completion claim.
gui_related: false
gui_classification_reason: Progress, budget, and validator gates are runtime control behavior, not GUI implementation.
depends_on:
  - GRS-012
unblocks: []
acceptance_criteria:
  - Repeated retries or blockers escalate instead of looping silently.
  - Budget and limit statuses are represented distinctly from successful completion.
  - Budget and limit gates expose max_turns, max_tokens, max_wall_time_seconds, max_parallel_agents, budget_limited, and usage_limited.
  - Validators are first-class gates for certification where available.
  - Progress records expose progress_fingerprint, blocker_signature, repeat_count, artifact hashes, and no-progress continuation detection.
  - Repeated identical blockers without artifact change route to repair/adjudication rather than indefinite retry.
  - "Default budget values are explicit: max_turns=25, max_tokens=null (provider/model policy owns the concrete token ceiling), max_wall_time_seconds=7200, and max_parallel_agents=0 unless a parent Goal or user-supplied run policy narrows them."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future progress-fingerprint and validator-gate tests
risk_class: loop_or_validator_false_completion
reasoning_tier: high
context_scope: goal_runtime_progress
implementation_surfaces:
  - future Goal Mode service
  - future validator registry
node_compile_hint:
  mode: progress_budget_validator_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0050
  - pldg-20260616-001-goal-runtime-system:atom-0051
  - pldg-20260616-001-goal-runtime-system:atom-0052
preserved_exact_tokens:
  - "Progress fingerprints"
  - "progress_fingerprint"
  - "blocker_signature"
  - "repeat_count"
  - "loop detection"
  - "artifact hashes"
  - "no-progress"
  - "Hard budgets"
  - "limit statuses"
  - "Validators are first-class gates"
  - "max_turns"
  - "max_tokens"
  - "max_wall_time_seconds"
  - "max_parallel_agents"
  - "budget_limited"
  - "usage_limited"
negative_constraints:
  - Do not claim normal completion when validators fail.
  - Do not hide repeated non-progress behind repeated worker attempts.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

### GRS-016 - Parallel Child Goals And Parent Completion Authority

```yaml
plan_unit_id: GRS-016
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-052
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Parallel child Goals and parent completion authority over children are retired; bounded parallel work is now To-Dos under the To-Do Runtime or participants under Collaborative Workflows. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-052.
  Parent goals may spawn parallel child goals/subagents with dedicated child_goal_id, parent_goal_id, agent_id, objectives, allowed scope, write policy, budgets, task lists, recovery state, stale/re-steer state, result artifacts, and local completion receipts. Subagents are preferred by default for bounded parallel work. "As many as needed" parallel child goals are capped by max_parallel_agents and budget, and remain bounded by write_scope_conflict_detection, worktree isolation, and parent synthesis requirements. Child goals may complete themselves locally, but they cannot complete the parent goal; parent goals own synthesis, merge, final verification, and parent completion certification.
gui_related: false
gui_classification_reason: Child-goal state and authority are runtime orchestration behavior; chat display is an Assistant Chat consumer surface.
depends_on:
  - GRS-006
  - GRS-012
unblocks: []
acceptance_criteria:
  - Child goals have first-class runtime identity and are not hidden implementation details.
  - Parent goal synthesis and completion authority cannot be delegated to a child goal.
  - Parallel execution is bounded by declared scope, budgets, and recovery state.
  - Parallel child goal spawning honors max_parallel_agents, write_scope_conflict_detection, worktree isolation, and parent synthesis requirements.
  - Child-goal state preserves child_goal_id, parent_goal_id, agent_id, allowed_scope, write_policy, result_artifacts, and stale/re-steer state.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future child-goal orchestration tests
risk_class: child_goal_authority_drift
reasoning_tier: high
context_scope: parent_child_goal_runtime
implementation_surfaces:
  - future Goal Mode service
  - future subagent runtime
node_compile_hint:
  mode: parent_child_goal_runtime
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0053
  - pldg-20260616-001-goal-runtime-system:atom-0054
  - pldg-20260616-001-goal-runtime-system:atom-0055
  - pldg-20260616-001-goal-runtime-system:atom-0056
  - pldg-20260616-001-goal-runtime-system:atom-0057
  - pldg-20260616-001-goal-runtime-system:atom-0058
  - pldg-20260616-001-goal-runtime-system:atom-0096
  - pldg-20260616-001-goal-runtime-system:atom-0098
  - pldg-20260616-001-goal-runtime-system:dec-0009
  - pldg-20260616-001-goal-runtime-system:dec-0015
preserved_exact_tokens:
  - "parallel child goals"
  - "Subagents preferred by default"
  - "Parent/child goal tree"
  - "Parent-only synthesis and merge authority"
  - "first-class runtime objects"
  - "child_goal_id"
  - "parent_goal_id"
  - "agent_id"
  - "allowed_scope"
  - "write_policy"
  - "completion_receipt"
  - "stale/re-steer state"
  - "as many as needed"
  - "max_parallel_agents"
  - "write_scope_conflict_detection"
  - "worktree isolation"
  - "parent synthesis"
  - "Child goals may complete themselves locally"
  - "cannot complete the parent goal"
  - "For this task, write yourself a new goal and spawn agents in parallel - as many as needed to do it better and faster. Split the work into independent pieces, dispatch them concurrently, and synthesize the results as they return. Give each agent its own dedicated /goal."
negative_constraints:
  - Do not hide child agents as untracked implementation details.
  - Do not let a child goal certify, merge, or finish the parent goal independently.
  - Do not launch unlimited agents.
  - Do not allow multiple write agents to edit conflicting scopes without isolation/merge control.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
```

### GRS-017 - Child Goal Write Authority And Single-Writer Leases

```yaml
plan_unit_id: GRS-017
unit_type: constraint
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-052
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Child-goal write authority and single-writer leases are retired together with child Goals; write isolation belongs to the executing run and worktree owners. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-052.
  Child goals default to read_only or proposal_only. Direct writes require an isolated worktree, explicit non-overlapping scope, or a parent-granted single-writer lease. If two child goals need the same file, the parent goal serializes or isolates the work, and write_scope_conflict_detection runs before writes proceed.
gui_related: false
gui_classification_reason: Write authority and conflict policy are runtime/file orchestration behavior, not GUI implementation.
depends_on:
  - GRS-016
unblocks: []
acceptance_criteria:
  - Parallel child goals do not perform blind concurrent direct writes.
  - Write scopes are isolated, explicitly partitioned, or leased to a single writer by the parent.
  - Parent synthesis handles conflicting child outputs.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future worktree/write-scope conflict tests
risk_class: concurrent_write_conflict
reasoning_tier: high
context_scope: parent_child_goal_runtime
implementation_surfaces:
  - future Goal Mode service
  - future worktree manager
node_compile_hint:
  mode: child_write_authority_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0055
  - pldg-20260616-001-goal-runtime-system:atom-0101
  - pldg-20260616-001-goal-runtime-system:atom-0102
  - pldg-20260616-001-goal-runtime-system:atom-0110
  - pldg-20260616-001-goal-runtime-system:dec-0017
  - pldg-20260616-001-goal-runtime-system:dec-0024
preserved_exact_tokens:
  - "read_only"
  - "proposal_only"
  - "isolated_worktree"
  - "direct_write_single_owner"
  - "direct_write_partitioned"
  - "parent goal is the default merger/writer"
  - "No blind concurrent writes"
  - "parent-granted single-writer lease"
  - "write_scope_conflict_detection"
negative_constraints:
  - Do not allow blind concurrent direct writes from multiple child goals.
  - Do not default parallel child agents to direct file mutation.
  - Do not allow child direct writes without isolation, partitioning, or a parent-granted lease.
  - Do not allow multiple write agents to edit conflicting scopes without isolation/merge control.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-018 - Task Template Catalog And Goal-Type Completion Criteria

```yaml
plan_unit_id: GRS-018
unit_type: requirement
status: retired
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  RETIRED BY DL-478 (Jared, 2026-11-12, "Sweep and retire all") -- NOT ACTIVE CURRENT-PRODUCT TRUTH. Goal task templates and Goal-type completion criteria are retired. The old text below is retained for lineage only.
  Goal Runtime provides a task template catalog for common goal classes: bug_fix, feature_build, test_until_pass, doc_update, repo_research, refactor, migration, audit_and_repair, ledger_to_plan_transfer, governance seal, and future plan_graph_build only after the PlanUnit-to-NodeSeed-to-WorkNode compiler contract exists. Each template carries goal-type completion criteria, validator expectations, evidence requirements, and no-WorkNode boundary where applicable. Bug-fix goals require the bug reproduced or a reason recorded, fix applied, relevant tests pass, and changed files/evidence summarized. Feature-build goals require implementation done within scope, tests added/updated and passing, docs/plans updated when required, and acceptance criteria proved. Test-until-pass goals keep running until the command passes or external/blocking status is classified with logs captured. Doc-update goals require target docs reflect the request, unsupported content absent, source refs/lineage preserved where required, and validators or lint checks pass. Ledger-to-plan transfer goals load compact state and relevant records, inspect sharded source/target docs through runtime retrieval, update live Plans, verify coverage, repair missed/weak areas autonomously, and complete with evidence/certification.
gui_related: false
gui_classification_reason: Goal templates and completion criteria are runtime/task policy, not GUI implementation.
depends_on:
  - GRS-012
  - GRS-015
unblocks: []
acceptance_criteria:
  - No product work or acceptance obligation is compiled from this retired unit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future template catalog tests
risk_class: goal_template_ambiguity
reasoning_tier: standard
context_scope: goal_runtime_templates
implementation_surfaces:
  - future Goal Mode service
  - Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: goal_template_catalog
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0059
  - pldg-20260616-001-goal-runtime-system:atom-0060
  - pldg-20260616-001-goal-runtime-system:atom-0061
  - pldg-20260616-001-goal-runtime-system:atom-0062
  - pldg-20260616-001-goal-runtime-system:atom-0063
  - pldg-20260616-001-goal-runtime-system:atom-0064
  - pldg-20260616-001-goal-runtime-system:atom-0065
  - pldg-20260616-001-goal-runtime-system:dec-0005
  - pldg-20260616-001-goal-runtime-system:q-0002
preserved_exact_tokens:
  - "bug_fix"
  - "feature_build"
  - "test_until_pass"
  - "doc_update"
  - "repo_research"
  - "refactor"
  - "migration"
  - "audit_and_repair"
  - "ledger_to_plan_transfer"
  - "governance seal"
  - "plan_graph_build"
  - "Plan graph build goal deferred"
  - "PlanUnit-to-NodeSeed-to-WorkNode compiler contract"
  - "bug reproduced"
  - "fix applied"
  - "relevant tests pass"
  - "implementation done"
  - "tests added/updated"
  - "tests pass"
  - "docs/plans updated"
  - "test until pass"
  - "command passes"
  - "external/blocking"
  - "logs captured"
  - "source refs"
  - "lineage"
  - "validators"
  - "lint checks"
  - "compact state"
  - "relevant records"
  - "sharded source/target docs"
  - "update live Plans"
  - "verify coverage"
negative_constraints:
  - Do not create NodeSeeds or WorkNodes until Plans/Plan_To_Node_Compilation.md defines the compiler contract.
  - Do not treat a task template as an executable queue.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Plan_To_Node_Compilation.md
```

### GRS-019 - Autonomous Recovery And Exact Blockers

```yaml
plan_unit_id: GRS-019
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime handles ordinary ambiguity and large-work recovery autonomously by preserving open
  questions, conflicts, or unplaced requirements in appropriate docs/artifacts, selecting a safe canonical
  destination when policy is clear, retrying, inspecting, replanning, narrowing scope, and rolling back isolated changes when
  appropriate, and recording precise blockers when it cannot proceed. Large, cross-referential,
  ambiguous-in-ordinary-ways, or many-shard tasks do not route to manual decision merely because they are
  large. Blocked status must store and display blocker_class, cause, affected scope, last attempted
  recovery, why autonomous recovery cannot continue safely, and next safe action rather than a generic
  failure label. For app Goals autonomous recovery stays inside real task roots and authority; missing
  permission/capability/Computer remains a recorded blocker. Large work does not justify inventing a
  Project, borrowing a grant or issuing a protected approval.
gui_related: true
gui_classification_reason: Exact blocker status is a user-visible goal status surface as well as runtime state.
depends_on:
  - GRS-006
unblocks: []
acceptance_criteria:
  - Ordinary large-work ambiguity does not become a manual decision request by default.
  - Recovery actions are recorded as goal events or receipt evidence.
  - Blocked states expose exact blocker causes for user review.
  - Ordinary ambiguity can be preserved as open questions, conflicts, or unplaced requirements with safe canonical destination evidence.
  - Blocked states record blocker_class, cause, affected scope, last attempted recovery, why autonomous recovery cannot continue safely, and next safe action.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future recovery/blocker-state tests
risk_class: hidden_blocker
reasoning_tier: high
context_scope: goal_runtime_recovery
implementation_surfaces:
  - future Goal Mode service
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: autonomous_recovery_and_blockers
  create_worknodes: false
source_lineage:
  - "pldg-20260616-001-goal-runtime-system:atom-0069"
  - "pldg-20260616-001-goal-runtime-system:atom-0070"
  - "pldg-20260616-001-goal-runtime-system:atom-0071"
  - "pldg-20260616-001-goal-runtime-system:atom-0072"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Autonomous ambiguity handling"
  - "ordinary ambiguity"
  - "open questions"
  - "conflicts"
  - "unplaced requirements"
  - "safe canonical destination"
  - "Autonomous recovery actions"
  - "retry"
  - "replan"
  - "roll back"
  - "precise blockers"
  - "No manual decision for ordinary large work"
  - "do not route to manual decision just because the task count is large"
  - "large"
  - "cross-referential"
  - "many shards"
  - "Blocked status carries exact blocker"
  - "blocker_class"
  - "affected scope"
  - "last attempted recovery"
  - "next safe action"
negative_constraints:
  - Do not ask the user for ordinary invisible-goal ambiguity.
  - Do not hide an unresolved blocker behind a successful completion receipt.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
```

### GRS-020 - Approval Boundaries For High-Risk Goal Actions

```yaml
plan_unit_id: GRS-020
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime requires explicit user approval for destructive actions, governance seal, broad writes outside declared scope, external paid/network side effects, production-affecting actions, data deletion/migration, dependency/license/security-policy changes, and credential/secrets touching. Invisible internal goals use predeclared authority and block when outside it.
gui_related: false
gui_classification_reason: Approval authority boundaries are runtime/permission policy, not GUI layout or presentation.
depends_on:
  - GRS-049
  - GRS-050
unblocks: []
acceptance_criteria:
  - High-risk goal actions request explicit user approval before execution.
  - Invisible/internal goals cannot exceed predeclared authority.
  - Approval boundaries are enforced even when a child goal or worker requests the action.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future permission/approval policy tests
risk_class: authority_boundary_violation
reasoning_tier: high
context_scope: goal_runtime_permissions
implementation_surfaces:
  - future Goal Mode service
  - Plans/Permissions_System.md
node_compile_hint:
  mode: goal_approval_boundary_policy
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0108
  - pldg-20260616-001-goal-runtime-system:dec-0022
preserved_exact_tokens:
  - "explicit user approval"
  - "destructive actions"
  - "governance seal"
  - "broad writes outside declared scope"
  - "external paid/network side effects"
  - "production-affecting actions"
  - "data deletion/migration"
  - "dependency/license/security-policy changes"
  - "credential/secrets touching"
  - "Invisible internal goals"
  - "predeclared authority"
  - "block when outside it"
negative_constraints:
  - Do not proceed with high-risk operations without explicit approval.
  - Do not let invisible internal goals exceed predeclared authority.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Permissions_System.md
```

### GRS-021 - Goal Compile Acceptance And Governance Boundary

```yaml
plan_unit_id: GRS-021
unit_type: validation_criterion
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime compilation from this ledger creates a new Goal Runtime owner doc plus consumer PlanUnits only. During ordinary ledger planning, plan drafting, and ledger compile, agents must not update Plans/.plan_index, Spec Lock, generated shards, evidence bundles, plan_graph, auto_decisions, WorkNodes, NodeSeeds, executable queues, final node manifests, product implementation files, Rust/Slint app scaffolds, legacy Iced app files, production build tasks, or final node queues. A separate explicit PlanUnit index phase may regenerate allowed Plans/.plan_index/** outputs after live Plans docs are stable. If Plans or Plans/.plan_index change, governance_status remains pending_seal until a separate explicit governance seal phase; that seal may refresh governance artifacts without changing product behavior or creating node/build artifacts.
gui_related: false
gui_classification_reason: Compile and governance boundaries are planning/governance behavior, not GUI implementation.
depends_on:
  - GRS-001
unblocks: []
acceptance_criteria:
  - Canonical Goal Runtime behavior is represented in live non-pipeline Plans docs.
  - Ledger planning, plan drafting, and ledger compile do not update Plans/.plan_index, generated indexes, shards, evidence, Spec Lock, graph, or decisions.
  - Allowed PlanUnit index outputs may be regenerated only in a separate explicit PlanUnit index phase after live Plans docs are stable; seal-phase governance artifacts are not touched until explicit seal.
  - Compile reports changed files, PlanUnits, atom dispositions, validators, and pre-seal pending seal status.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-shard-plans.py --check
  - python3 scripts/pm-plans-verify.py validate-auto-decisions
  - python3 scripts/pm-plans-verify.py verify-spec-lock
  - python3 scripts/pm-plans-verify.py validate-evidence
  - git diff --check
risk_class: governance_boundary
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/00-plans-index.md
  - Plans/.plan_index
node_compile_hint:
  mode: compile_governance_boundary
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0080
  - pldg-20260616-001-goal-runtime-system:atom-0082
  - pldg-20260616-001-goal-runtime-system:atom-0083
  - pldg-20260616-001-goal-runtime-system:atom-0084
  - pldg-20260616-001-goal-runtime-system:dec-0012
preserved_exact_tokens:
  - "Create new Goal Runtime System plan doc"
  - "Goal Runtime PlanUnit coverage areas"
  - "Do not create generated governance artifacts during ledger planning"
  - "Goal Mode compile acceptance"
  - "WorkNodes"
  - "NodeSeeds"
  - "Spec_Lock"
  - "shards"
  - "evidence bundles"
  - "plan_graph"
  - "auto_decisions"
negative_constraints:
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks during this compile.
  - Do not update Spec_Lock, generated shards, evidence, plan_graph, or auto_decisions during the pre-seal compile phase.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-022 - Goal Runtime Risk Register

```yaml
plan_unit_id: GRS-022
unit_type: risk
status: retired
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  RETIRED BY DL-478 (Jared, 2026-11-12, "Sweep and retire all") -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The Goal risk register and runtime-certification mitigation policy are retired. The old text below is retained for lineage only.
  The primary Goal Runtime risks are false completion by weak agents, hidden work without user control, and invisible/internal flows interrupting the user for ordinary blockers. Runtime certification, visible control surfaces, exact blocker states, autonomous recovery, and explicit authority boundaries mitigate these risks.
gui_related: true
gui_classification_reason: This risk register includes hidden-work/user-control UX risk and visible control mitigation.
depends_on:
  - GRS-009
  - GRS-012
  - GRS-019
  - GRS-020
unblocks: []
acceptance_criteria:
  - No product work or acceptance obligation is compiled from this retired unit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual Goal Runtime risk review
risk_class: goal_runtime_product_risk
reasoning_tier: high
context_scope: goal_runtime_system
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: goal_runtime_risk_register
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0085
  - pldg-20260616-001-goal-runtime-system:atom-0086
  - pldg-20260616-001-goal-runtime-system:atom-0087
preserved_exact_tokens:
  - "Main product risk: false completion by weak agents"
  - "Main UX risk: hidden work without control"
  - "Main internal-flow risk: user interruption for ordinary blockers"
negative_constraints:
  - Do not make invisible work impossible to inspect or stop when it affects the user.
  - Do not route ordinary invisible-goal ambiguity to the user by default.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
```

### GRS-023 - Reference Patterns Are Lineage, Not Canonical Owners

```yaml
plan_unit_id: GRS-023
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Codex implementation patterns, attachment behavior references, and competitor evaluator/judge-loop lessons are source-lineage and implementation research inputs only. Exact lineage tokens retained include /goal now preserves oversized text, large pasted blocks, and image attachments, rust-v0.140.0, #27508, #27509, #27510, runtime.rs, tool.rs, spec.rs, steering.rs, continuation.md, thread_goal.rs, goal_menu.rs, goal_status.rs, thread_goal_processor.rs, Codex, Claude Code, Hermes, OpenClaw, OpenCode, PI, separate evaluator, judge loop, and core-owned session goals. These tokens may guide Goal Runtime implementation, but they remain lineage/research and do not override Puppet Master-owned runtime, evidence, model-role, or completion contracts.
gui_related: false
gui_classification_reason: Research/source-lineage disposition is not GUI implementation.
depends_on:
  - GRS-001
unblocks: []
acceptance_criteria:
  - External or comparative references remain cited as lineage or implementation research.
  - Puppet Master-owned PlanUnits remain the canonical behavior source.
  - External file names, PR numbers, and competitor/runtime names remain source-lineage tokens rather than Puppet Master behavior.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual source-lineage review
risk_class: external_reference_overreach
reasoning_tier: standard
context_scope: goal_runtime_source_lineage
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: source_lineage_reference_disposition
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0040
  - pldg-20260616-001-goal-runtime-system:atom-0073
  - pldg-20260616-001-goal-runtime-system:atom-0074
preserved_exact_tokens:
  - "Codex v0.140 attachment behavior reference"
  - "Codex implementation patterns to inspect"
  - "Evaluator and judge-loop lessons"
  - "/goal now preserves oversized text, large pasted blocks, and image attachments"
  - "rust-v0.140.0"
  - "#27508"
  - "#27509"
  - "#27510"
  - "runtime.rs"
  - "tool.rs"
  - "spec.rs"
  - "steering.rs"
  - "continuation.md"
  - "thread_goal.rs"
  - "goal_menu.rs"
  - "goal_status.rs"
  - "thread_goal_processor.rs"
  - "Claude Code"
  - "Hermes"
  - "OpenClaw"
  - "OpenCode"
  - "PI"
  - "separate evaluator"
  - "judge loop"
  - "core-owned session goals"
negative_constraints:
  - Do not make competitor or external implementation references canonical Puppet Master behavior.
  - Do not rely only on marker-based completion or host-specific stop hooks.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-024 - Legacy Chain Wizard Compatibility And Plan Graph Runtime Boundary

```yaml
plan_unit_id: GRS-024
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Current Planning Wizard flow semantics are owned by Plans/Planning_Wizard.md, and legacy Chain Wizard compatibility remains source-lineage-only unless a separate compatibility owner explicitly implements an import/display bridge. Goal Runtime may support invisible ledger-to-Plans execution, but Goal Runtime plan/index/governance phases must not create NodeSeeds, WorkNodes, executable queues, final node manifests, or production build tasks. The plan_graph_build Goal template and Goal-owned completion certification are retired by DL-478; runtime compilation remains owned by Plan_To_Node_Compilation and Executor.
gui_related: false
gui_classification_reason: Legacy compatibility/source-lineage and runtime compiler boundary design is not a GUI implementation requirement.
depends_on:
  - GRS-003
unblocks: []
acceptance_criteria:
  - Current Planning Wizard flow semantics route to Plans/Planning_Wizard.md.
  - Legacy Chain Wizard compatibility is source-lineage-only and is not required by accepted runtime flow.
  - No node artifacts are produced by Goal Runtime documentation, index, or governance phases.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/.plan_index/node_readiness_report.json
risk_class: legacy_compiler_boundary
reasoning_tier: high
context_scope: chain_wizard_and_compiler
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/chain-wizard-flexibility.md
node_compile_hint:
  mode: legacy_chain_wizard_source_lineage_runtime_boundary
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0015
  - pldg-20260616-001-goal-runtime-system:atom-0016
  - pldg-20260616-001-goal-runtime-system:atom-0065
  - pldg-20260616-001-goal-runtime-system:q-0001
  - pldg-20260616-001-goal-runtime-system:q-0002
preserved_exact_tokens:
  - "Plan graph goals come after compiler contract"
  - "exact redesigned Chain Wizard flow"
  - "PlanUnit-to-NodeSeed-to-WorkNode compiler contract"
negative_constraints:
  - Do not make legacy Chain Wizard compatibility a dependency for accepted runtime flow.
  - Do not let Goal Runtime bypass Plan_To_Node_Compilation or Executor intake.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/chain-wizard-flexibility.md
```

### GRS-025 - Goal UI Styling, Persistence Substrate, And Provider Defaults

```yaml
plan_unit_id: GRS-025
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Goal chip/status/task-drawer styling and persistence bind to their named owner docs, durable
  state/event families, validation surfaces and acceptance evidence before production readiness. Model/account
  selection belongs to Models System and Multi-Account under GRS-049; the Goal uses its initiating chat choice
  and has no own model-role policy, certification tier or required verifier/adjudicator cast. Retired provider-specific
  Goal model-default/tier maps are not unresolved implementation choices and cannot block a Goal outcome. Any
  genuine review is an explicitly configured Review run or workflow-owned certification step, preserving that
  owner’s bounded authority and evidence requirements.
gui_related: true
gui_classification_reason: This requirement includes final visual styling, iconography, and layout for Goal
  UI surfaces.
depends_on:
- GRS-048
- GRS-054
- GRS-049
unblocks: []
acceptance_criteria:
- Goal visual styling binds to owner-doc UI contracts before certification.
- 'Persistence binds to durable state and event-log contracts before certification. Amended 2026-10-31 (DL-270):
  the substrate is no longer an open choice. Goal records and events persist in the canonical seglog and redb
  families (SP-335, SP-336, SP-340), and SQLite-format engines are excluded (SP-342). Closing this gate means
  checking the binding against those units.'
- Model/account selection follows Models System, Multi-Account and GRS-049; no Goal-owned model defaults, role
  cast or certification tier is recreated.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- UI design, persistence, and provider-policy reviews
risk_class: implementation_binding_drift
reasoning_tier: standard
context_scope: goal_runtime_implementation_bindings
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: goal_runtime_implementation_bindings
  create_worknodes: false
source_lineage:
- pldg-20260616-001-goal-runtime-system:atom-0017
- pldg-20260616-001-goal-runtime-system:atom-0031
- pldg-20260616-001-goal-runtime-system:atom-0104
- pldg-20260616-001-goal-runtime-system:atom-0105
- pldg-20260616-001-goal-runtime-system:q-0003
- pldg-20260616-001-goal-runtime-system:q-0004
- pldg-20260616-001-goal-runtime-system:q-0005
- DL-476; settings batch3 fix round r1, 2026-11-12
preserved_exact_tokens:
- final visual styling, iconography, and exact layout
- database tables, project files, or a hybrid
- default model-role tier mappings
- worker, planner, evaluator, verifier, and adjudicator
negative_constraints:
- Do not treat deferred styling as absence of required Goal controls.
- Do not hard-code provider-specific model defaults as canonical correctness requirements in this compile.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
compatibility_only_notes:
- Historical provider-default/tier mapping and separate Goal worker/verifier policy language is retired by
  GRS-049; it is not current readiness or completion authority.
```

## 3. Contracts, Schemas, Events, Or Data Shapes

Goal Runtime requires these data-shape families:

- Goal event log: append-only events using the Contracts_V0 registered names `goal.created`, `goal.scheduled`, `goal.progressed`, `goal.tool_check_recorded`, `goal.updated`, `goal.replanned`, `goal.child_status_changed`, `goal.evidence_captured`, `goal.verification_decided`, `goal.receipt_recorded`, `goal.completed`, `goal.degraded`, `goal.stopped`, `goal.blocked`, and `goal.cancelled`, plus Orchestrator GoalRun projections from `goal_run.started`, `goal_run.replanned`, `goal_run.blocked`, `goal_run.certified`, `goal_run.cancelled`, and `goal_run.stopped`. `goal.child_status_changed` (GRS-060/CV-334), `goal.degraded` (GRS-061/CV-335), and `goal.scheduled` (GRS-062/CV-336) are historical-only and admit no current writes under their individual owner rulings. The independent exact-family rulings for `goal.progressed` (GRS-069/CV-343), `goal.replanned` (GRS-070/CV-344), `goal.stopped` (GRS-071/CV-345), and `goal.verification_decided` (GRS-072/CV-346) likewise prohibit their current writes and preserve original historical interpretation. Historical records preserve original custody and cannot rebuild retired current Goal states or child topology.
- **Compatibility/source lineage only:** older Goal update event fields goal_revision/previous_revision/objective_update/constraint_added/active_subgoals_notified/stale child goals do not define active body/event writers. Current updates consume GRS-048/054/064/068 and app GRS-086 with exact two-source objective history, no child Goals or constraint-role fields.
- Progress state: `progress_fingerprint`, `blocker_signature`, artifact hashes, retry count, `repeat_count`, and no-progress continuation markers.
- Write authority: canonical `write_mode` values are `read_only`, `proposal_only`, `patch_only`, `isolated_worktree`, and `leased_writer`, the Goal's own write ceiling with `read_only` as its default; `direct_write_single_owner`, `direct_write_partitioned` and the `parent_writer` option are retired by DL-478. The phrase "parent-granted single-writer lease" is a human-readable description of `leased_writer`, not a separate enum value.

### Goal and GoalRun payload minima

For the complete retained `goal.created` v2 resource and the other independently governed v2 rows, the shared runtime envelope from `Contracts_V0` remains: `event_name`, payload `schema_version`, `occurred_at_utc`, `project_id`, `thread_id?`, `goal_id`, `parent_goal_id?`, `goal_revision`, `expected_goal_revision?` when compare-and-swap applies, `actor_ref`, `execution_role`, requested/effective provider refs, requested/effective model refs, requested/effective account refs, `correlation_id`, `causation_event_ref?`, `idempotency_key?`, `evidence_refs[]`, `artifact_refs[]`, `approval_refs[]?`, and `block_refs[]?`.

Event-specific minima:

| Event | Additional minimum payload |
| --- | --- |
| `goal.created` | Active v3: the exact twelve content-free revision/currentness/body-receipt/source fields in CV-341/GRS-066. Retained whole-v2 only: `objective`, `acceptance_criteria[]`, `non_goals[]`, `allowed_scope`, `constraints[]`, `budget`, `attachment_refs[]`, `model_policy`, `agent_control_envelope_ref`, `agent_control_envelope_hash`. |
| `goal.scheduled` | `scheduler_reason`, `eligible_at_utc`, `queue_id?`, `priority`, `budget_snapshot_ref`, `next_action` |
| `goal.progressed` | `progress_fingerprint`, `task_delta`, `status_before`, `status_after`, `artifact_hashes[]`, `repeat_count?`, `no_progress_marker?` |
| `goal.tool_check_recorded` | `tool_call_id`, `tool_name`, `check_kind`, `check_result`, `policy_decision`, `output_ref?`, `log_ref?`  Historical-only in both scopes: GRS-207/SP-433/CV-426. |
| `goal.updated` | Active v3: exact content-free before/after revision/currentness, accepted predecessor, original acceptance/body/source evidence under GRS-068/CV-342. The prior delta/child/budget minima remain whole-v2 historical interpretation only. |
| `goal.replanned` | `interruption_class`, `impact_summary`, `affected_child_goal_ids[]`, `affected_worknode_refs[]`, `child_decisions[]`, `remaining_evidence_refs[]`, `new_revision`, `next_action` |
| `goal.child_status_changed` | `child_goal_id`, `child_agent_lease_id?`, `previous_status`, `next_status`, `result_ref?`, `receipt_ref?`, `parent_action_required?` |
| `goal.evidence_captured` | `evidence_ref`, `evidence_kind`, `source_spans[]`, `content_hash`, `snapshot_ref?`, `currentness_state`, `redaction_profile`, `retention_policy_ref?`  Historical-only in both scopes: GRS-205/SP-431/CV-424. |
| `goal.verification_decided` | `audit_cycle_id?`, `verification_cycle_id?`, `decision`, `verifier_ref`, `adjudicator_ref?`, `finding_refs[]`, `closure_refs[]`, `unresolved_risk_refs[]` |
| `goal.receipt_recorded` | `receipt_id`, `receipt_kind`, `certification_tier`, `validator_outputs[]`, `child_receipt_refs[]`, `worknode_receipt_refs[]`, `certifier_decision`  Historical-only in both scopes: GRS-206/SP-432/CV-425. |
| `goal.completed` | `completion_receipt_ref`, `acceptance_criteria_disposition[]`, `changed_artifact_refs[]`, `validator_outputs[]`, `final_certifier_decision`  Whole historical v2 only; current Project v3 prepared at GRS-204/SP-430/CV-423, activation refused on the explicit source/edge gaps. |
| `goal.degraded` | `degraded_reason`, `affected_scope`, `exception_refs[]?`, `approval_refs[]?`, `residual_risk_refs[]`, `allowed_actions[]` |
| `goal.stopped` | `stop_reason_code`, `safe_point_ref?`, `interruption_boundary`, `child_settlement_refs[]`, `tool_settlement_refs[]`, `resumable` |
| `goal.blocked` | `blocker_class`, `blocked_reason_code`, `cause`, `affected_scope`, `last_recovery_attempt_ref?`, `autonomous_recovery_stop_reason`, `next_safe_action`, `allowed_action_ids[]`  Whole historical v2 only; current Project v3 prepared at GRS-203/SP-429/CV-422, activation refused on the explicit source/edge gaps. |
| `goal.cancelled` (whole historical v2 only; active v3: GRS-073) | `cancel_reason`, `mutation_started`, `cancellation_scope`, `settlement_refs[]`, `rollback_refs[]?` |
| `goal_run.started` (whole historical v2 only; active v3: GRS-079 with SP-311) | `goal_run_id`, `workgraph_ref`, `activation_receipt_ref`, `active_worknode_request_refs[]`, `write_mode`, `certification_tier` |
| `goal_run.replanned` | `goal_run_id`, `previous_workgraph_ref`, `new_workgraph_ref`, `replan_generation`, `affected_worknode_refs[]`, `cancelled_or_resteered_refs[]`, `next_action` Current v3 (prepared, DL-080 option 1): GRS-3100 with CV-3100, SP-3100 and EP-3101 on `all_writers.v8` births, adding `original_graph_patch` and `original_graph_patch_history`; this v2 row stays the historical reader. |
| `goal_run.blocked` | `goal_run_id`, `blocked_reason_code`, `blocked_scope`, `allowed_action_ids[]`, `preserved_work_refs[]`, `block_receipt_ref` Current v3 (prepared, DL-080): GRS-201 with CV-420/421, SP-426/427 and EP-200; this v2 row stays the historical reader. |
| `goal_run.certified` | Active v3: the complete `pm.goal_runtime_event.goal_run_certified.schema.v3` payload and coordinator identity EventRecord root that GRS-084 selects (schema roots bound by CV-352), only for a genuine fresh `pm.executor.workflow_source.all_writers.v7` birth and `pm.goal_run_certified.producer_source.v2` prepare.v2 binding, with GRS-085 governing its mandatory started/cancelled/certified prefix projection, SP-316 its compact original authority families and v7 wrapper routes, and SP-317 its projection/checkpoint families. Retained whole-v2 only: `goal_run_id`, `certification_receipt_ref`, `validator_outputs[]`, `worknode_receipt_refs[]`, `unresolved_risk_refs[]`, `final_certifier_decision`. |
| `goal_run.cancelled` (whole historical v2 only; active v3: GRS-080 with SP-312) | `goal_run_id`, `cancel_reason`, `mutation_started`, `settlement_refs[]`, `rollback_refs[]?` |
| `goal_run.stopped` | `goal_run_id`, `stop_reason_code`, `safe_point_ref?`, `child_settlement_refs[]`, `resumable` Current v3 (prepared, DL-080): GRS-200 with CV-420/421, SP-426/427 and EP-200; this v2 row stays the historical reader. |

Routing note, 2026-09-24: the `goal_run.certified` row of `Plans/event_family_registry.json` keeps this section as its `semantic_owner_doc` and SP-214 as its `payload_owner_doc`, while its version and source refs have advanced to v3 under GRS-084. The `goal_run.certified` row above therefore names the units that govern v3, and the `goal_run.started` and `goal_run.cancelled` rows name theirs as the `goal.cancelled` row does. For these three `goal_run` rows the listed event-specific fields are unchanged inside the active v3 payloads; v3 changes the envelope (required `expected_goal_run_revision`, `goal_run_revision` and `idempotency_key`; no `expected_goal_revision` or `parent_goal_id`) under GRS-079, GRS-080 and the schema GRS-084 selects. This note changes no payload, schema, registry row, admission or behavior.

Goal-linked uses of workflow and Auditor records. The `CertificationReceipt`, `AuditCycle`, `AuditFinding` and `AuditClosure` rows describe these records in a Goal-linked use. A `goal_id` shown here applies to that use. The workflow and Auditor define the underlying records for their own scopes (PWIZ-011, GRS-041, DL-478). Goal event writers use the fields and record references selected by the registered schema for each family and scope.

| Record | Spec-level minimum |
| --- | --- |
| `LoopBreakerRegistry` | `registry_id`, `schema_version`, families `identical_tool_failure`, `empty_assistant`, `no_tool_progress`, `repeated_edit_miss`, `compaction_no_gain`, `context_overflow_replay`, `MCP_resource_missing`, `first_event_timeout`, `transport_idle`, `reasoning_no_action`, `subagent_same_read`, and `spend_anomaly`; each family has `fingerprint_fields[]`, `max_count`, `observation_window`, `terminal_action`, and `user_facing_reason`. |
| `AgentControlEnvelope` | `envelope_id`, `schema_version`, `autonomy_mode`, `write_surface`, provider/model/effort policy refs, tool/MCP permission ceiling, context/token budgets, loop budgets, wall-clock budgets, terminal/browser/device authority, child-spawn policy, cancellation/steering policy, progress heartbeat policy, and receipt refs. |
| `CertificationReceipt` | `receipt_id`, `schema_version`, `goal_id`, `goal_run_id?`, `certification_tier`, acceptance-criteria disposition, changed artifact refs, validator outputs, child/worknode receipt refs, authority checks, unresolved risks, certifier identity, and final decision. |
| `ChildAgentLease` | `lease_id`, `schema_version`, `parent_goal_id` (the one independent Goal whose work the subagent serves; never a Goal-to-Goal parent/child edge, GRS-052, DL-478), `agent_id`, `allowed_phase`, `read_write_mode`, `max_depth`, `delegation_depth`, `cannot_resume_parent_goal`, `terminal_return_channel`, budget ceiling, and settlement requirement. |
| `WorkNodeRequests` | `request_set_id`, `schema_version`, active required request refs, optional request refs, accepted/deferred/excluded disposition, readiness snapshot, activation transaction ref, and reason for any mixed result. |
| `AuditCycle` | `audit_cycle_id`, `schema_version`, `goal_id`, `target_ref`, `cycle_index`, auditor refs, scope refs, finding refs, closure refs, validator outputs, status, and next action. |
| `AuditFinding` | `finding_id`, `schema_version`, `audit_cycle_id`, `finding_family`, severity, target refs, evidence refs, root_cause_key?, repeated_signature_count?, proposed repair refs, status, and owner refs. |
| `AuditClosure` | `closure_id`, `schema_version`, `finding_id`, `audit_cycle_id`, repair evidence refs, validation outputs, residual risks, reopen conditions, closed_by_ref, and closure decision. |

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md

These data-shape bullets are Goal Runtime feature-local constraints; adjacent owner docs carry the shared envelope, concrete event-name registry, persistence, replay, projection, retention, and approval-scope registration needed for cross-owner routing. Concrete cross-owner Goal event names and payload minima are registered in `Plans/Contracts_V0.md` and persisted/replayed through `Plans/storage-plan.md`. `Plans/Goal_Runtime_System.md` remains the semantic owner for Goal Runtime behavior.

### Known-37 Goal Runtime v2 owner materialization (EA-DEV-K37-001)

Status: `STATICALLY_MATERIALIZED` for this canonical owner prose and its schema-decidable common-definition source. Transition, side-effect, replay, authority, currentness, provider/tool, persistence, gate, runtime, certification, and buildability behavior is `NON_EXECUTABLE_UNDER_THIS_TRANSACTION` unless an unchanged pre-existing read-only check demonstrably covers the clause. The legacy aggregate `Plans/goal_runtime_events.schema.json` remains reader-only input; new writes select exactly one self-contained v2 root per event at `Plans/event_payloads/goal_runtime/*.schema.json#`.

Payload schema authority: under `Plans/Decision_Log.md#DL-039`, the exact 21 v2 row schemas listed in the machine-oriented materialization table below (`EA-UND-0001-GOAL..EA-UND-0021-GOAL`) are `AUTHORITATIVE_PAYLOAD_SCHEMA` as of 2026-09-11, owned by `Plans/Goal_Runtime_System.md`. This promotion replaces their former candidate/draft authority restriction; it changes no schema validation rule and establishes no registry admission, per-family Event Authority depth, executable behavior, certification, or buildability. The existing `NON_EXECUTABLE_UNDER_THIS_TRANSACTION` boundary, central registration prerequisite for emission, reader-only legacy handling, and Goal V2 retirement boundaries remain in force.

ContractRef: ContractName:Plans/Decision_Log.md, ContractName:Plans/Goal_Runtime_System.md#GRS-041

#### Goal Runtime v2 common schema-definition source

##### 3.1 JSON Schema construction

All 21 row schema files use `"$schema": "https://json-schema.org/draft/2020-12/schema"` and are self-contained validation roots. Each row file:

1. has the row `$id` from Section 6;
2. declares `type:object`, the complete common root `properties` and `required` list, `additionalProperties:false`, and `unevaluatedProperties:false`;
3. embeds every common definition named below under its own `$defs` and uses only local `#/$defs/...` references;
4. constrains `event_name` to the row const;
5. constrains `schema_version` to the row schema ID;
6. defines the local non-root target `#/$defs/event_payload` as `type:object` with `additionalProperties:false`, preserves every approved row field/domain/branch from Section 8, and points root `payload` to it.

Exact common `$defs` identities are:

`non_empty_string`, `non_empty_ref`, `ref_array`, `non_empty_ref_array`, `utc_date_time`, `sha256_hex`, `execution_role`, `goal_status`, `goal_run_status`, `scope`, `budget`, `model_policy`, `constraint`, `delta`, `source_span`, `validator_output`, `criterion_disposition`, `task_delta`, `artifact_hash`, `no_progress_marker`, and `child_decision`.

This subsection owns machine-copyable canonical JSON values for the common root property schemas, common required list, and the definition body for every name above. Each of the 21 row files contains a mechanically identical local copy of every common definition body: the JCS value of a common `$defs` member must be byte-identical across all rows and to the owner value. No schema may duplicate one of those definitions under another name. Event-local defs are limited to `event_payload` and an event-specific conditional helper if the branch cannot be expressed inline. The row consts, `event_payload`, and those approved conditional helpers are the only per-row specializations.

The following closed JSON value is the machine-copyable canonical source for the shared common `$defs` bodies. Its JCS value must equal the shared common-definition value in every approved row root:

```json
{
  "artifact_hash": {
    "additionalProperties": false,
    "properties": {
      "artifact_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "sha256": {
        "$ref": "#/$defs/sha256_hex"
      }
    },
    "required": [
      "artifact_ref",
      "sha256"
    ],
    "type": "object"
  },
  "budget": {
    "additionalProperties": false,
    "properties": {
      "max_parallel_agents": {
        "minimum": 0,
        "type": "integer"
      },
      "max_tokens": {
        "anyOf": [
          {
            "minimum": 1,
            "type": "integer"
          },
          {
            "type": "null"
          }
        ]
      },
      "max_turns": {
        "minimum": 1,
        "type": "integer"
      },
      "max_wall_time_seconds": {
        "minimum": 1,
        "type": "integer"
      }
    },
    "required": [
      "max_turns",
      "max_tokens",
      "max_wall_time_seconds",
      "max_parallel_agents"
    ],
    "type": "object"
  },
  "child_decision": {
    "additionalProperties": false,
    "oneOf": [
      {
        "properties": {
          "decision": {
            "const": "resteer"
          }
        },
        "required": [
          "decision",
          "new_scope"
        ]
      },
      {
        "not": {
          "required": [
            "new_scope"
          ]
        },
        "properties": {
          "decision": {
            "enum": [
              "continue",
              "pause",
              "cancel"
            ]
          }
        },
        "required": [
          "decision"
        ]
      }
    ],
    "properties": {
      "child_goal_id": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "decision": {
        "enum": [
          "continue",
          "pause",
          "cancel",
          "resteer"
        ],
        "type": "string"
      },
      "new_scope": {
        "$ref": "#/$defs/scope"
      },
      "reason": {
        "$ref": "#/$defs/non_empty_string"
      }
    },
    "required": [
      "child_goal_id",
      "decision",
      "reason"
    ],
    "type": "object"
  },
  "constraint": {
    "additionalProperties": false,
    "properties": {
      "constraint_id": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "kind": {
        "enum": [
          "positive",
          "negative",
          "authority",
          "compatibility",
          "safety"
        ],
        "type": "string"
      },
      "statement": {
        "$ref": "#/$defs/non_empty_string"
      }
    },
    "required": [
      "constraint_id",
      "kind",
      "statement"
    ],
    "type": "object"
  },
  "criterion_disposition": {
    "additionalProperties": false,
    "oneOf": [
      {
        "properties": {
          "disposition": {
            "const": "satisfied"
          },
          "evidence_refs": {
            "$ref": "#/$defs/non_empty_ref_array"
          }
        },
        "required": [
          "disposition"
        ]
      },
      {
        "properties": {
          "disposition": {
            "enum": [
              "unsatisfied",
              "not_applicable",
              "deferred"
            ]
          }
        },
        "required": [
          "disposition",
          "reason"
        ]
      }
    ],
    "properties": {
      "criterion_id": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "disposition": {
        "enum": [
          "satisfied",
          "unsatisfied",
          "not_applicable",
          "deferred"
        ],
        "type": "string"
      },
      "evidence_refs": {
        "$ref": "#/$defs/ref_array"
      },
      "reason": {
        "$ref": "#/$defs/non_empty_string"
      }
    },
    "required": [
      "criterion_id",
      "disposition",
      "evidence_refs"
    ],
    "type": "object"
  },
  "delta": {
    "additionalProperties": false,
    "oneOf": [
      {
        "properties": {
          "op": {
            "enum": [
              "clear",
              "remove"
            ]
          }
        },
        "required": [
          "op",
          "before_hash"
        ]
      },
      {
        "properties": {
          "op": {
            "enum": [
              "set",
              "add"
            ]
          }
        },
        "required": [
          "op",
          "after_hash"
        ]
      },
      {
        "properties": {
          "op": {
            "const": "replace"
          }
        },
        "required": [
          "op",
          "before_hash",
          "after_hash"
        ]
      }
    ],
    "properties": {
      "after_hash": {
        "$ref": "#/$defs/sha256_hex"
      },
      "before_hash": {
        "$ref": "#/$defs/sha256_hex"
      },
      "op": {
        "enum": [
          "set",
          "clear",
          "add",
          "remove",
          "replace"
        ],
        "type": "string"
      },
      "path": {
        "minLength": 1,
        "pattern": "^(?:/(?:[^~/]|~0|~1)*)+$",
        "type": "string"
      }
    },
    "required": [
      "op",
      "path"
    ],
    "type": "object"
  },
  "execution_role": {
    "enum": [
      "user",
      "worker",
      "planner",
      "evaluator",
      "reducer",
      "verifier",
      "adjudicator",
      "runtime_controller"
    ],
    "type": "string"
  },
  "goal_run_status": {
    "enum": [
      "ready",
      "running",
      "provisional_success",
      "verifying",
      "failed_verification",
      "repairing",
      "certified",
      "failed",
      "blocked",
      "cancelled",
      "stopped"
    ],
    "type": "string"
  },
  "goal_status": {
    "enum": [
      "created",
      "scheduled",
      "running",
      "paused",
      "replanning",
      "verifying",
      "repairing",
      "degraded",
      "blocked",
      "stopped",
      "budget_limited",
      "usage_limited",
      "failed",
      "cancelled",
      "completed"
    ],
    "type": "string"
  },
  "model_policy": {
    "additionalProperties": false,
    "properties": {
      "adjudicator_policy_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "evaluator_policy_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "inheritance": {
        "enum": [
          "inherit_parent",
          "override_within_ceiling"
        ],
        "type": "string"
      },
      "planner_policy_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "verifier_policy_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "worker_policy_ref": {
        "$ref": "#/$defs/non_empty_ref"
      }
    },
    "required": [
      "worker_policy_ref",
      "inheritance"
    ],
    "type": "object"
  },
  "no_progress_marker": {
    "additionalProperties": false,
    "properties": {
      "blocker_signature": {
        "$ref": "#/$defs/non_empty_string"
      },
      "continuation_count": {
        "minimum": 2,
        "type": "integer"
      },
      "unchanged_artifact_hashes": {
        "items": {
          "$ref": "#/$defs/artifact_hash"
        },
        "type": "array"
      }
    },
    "required": [
      "blocker_signature",
      "unchanged_artifact_hashes",
      "continuation_count"
    ],
    "type": "object"
  },
  "non_empty_ref": {
    "minLength": 1,
    "type": "string"
  },
  "non_empty_ref_array": {
    "items": {
      "$ref": "#/$defs/non_empty_ref"
    },
    "minItems": 1,
    "type": "array",
    "uniqueItems": true
  },
  "non_empty_string": {
    "minLength": 1,
    "type": "string"
  },
  "ref_array": {
    "items": {
      "$ref": "#/$defs/non_empty_ref"
    },
    "type": "array",
    "uniqueItems": true
  },
  "scope": {
    "additionalProperties": false,
    "allOf": [
      {
        "if": {
          "properties": {
            "scope_kind": {
              "const": "external_read_only"
            }
          },
          "required": [
            "scope_kind"
          ]
        },
        "then": {
          "properties": {
            "write_allowed": {
              "const": false
            }
          }
        }
      }
    ],
    "properties": {
      "exclude_refs": {
        "$ref": "#/$defs/ref_array"
      },
      "include_refs": {
        "$ref": "#/$defs/ref_array"
      },
      "scope_kind": {
        "enum": [
          "repository",
          "plan_corpus",
          "project",
          "external_read_only"
        ],
        "type": "string"
      },
      "write_allowed": {
        "type": "boolean"
      }
    },
    "required": [
      "scope_kind",
      "include_refs",
      "exclude_refs",
      "write_allowed"
    ],
    "type": "object"
  },
  "sha256_hex": {
    "pattern": "^[0-9a-f]{64}$",
    "type": "string"
  },
  "source_span": {
    "additionalProperties": false,
    "oneOf": [
      {
        "$comment": "Owner predicate retained in prose: end_line >= start_line.",
        "not": {
          "anyOf": [
            {
              "required": [
                "json_pointer"
              ]
            },
            {
              "required": [
                "fragment"
              ]
            }
          ]
        },
        "properties": {
          "locator_kind": {
            "const": "line_range"
          }
        },
        "required": [
          "locator_kind",
          "start_line",
          "end_line"
        ]
      },
      {
        "not": {
          "anyOf": [
            {
              "required": [
                "start_line"
              ]
            },
            {
              "required": [
                "end_line"
              ]
            },
            {
              "required": [
                "fragment"
              ]
            }
          ]
        },
        "properties": {
          "locator_kind": {
            "const": "json_pointer"
          }
        },
        "required": [
          "locator_kind",
          "json_pointer"
        ]
      },
      {
        "not": {
          "anyOf": [
            {
              "required": [
                "start_line"
              ]
            },
            {
              "required": [
                "end_line"
              ]
            },
            {
              "required": [
                "json_pointer"
              ]
            }
          ]
        },
        "properties": {
          "locator_kind": {
            "const": "artifact_fragment"
          }
        },
        "required": [
          "locator_kind",
          "fragment"
        ]
      }
    ],
    "properties": {
      "end_line": {
        "minimum": 1,
        "type": "integer"
      },
      "fragment": {
        "$ref": "#/$defs/non_empty_string"
      },
      "json_pointer": {
        "minLength": 1,
        "pattern": "^(?:/(?:[^~/]|~0|~1)*)+$",
        "type": "string"
      },
      "locator_kind": {
        "enum": [
          "line_range",
          "json_pointer",
          "artifact_fragment"
        ],
        "type": "string"
      },
      "source_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "start_line": {
        "minimum": 1,
        "type": "integer"
      }
    },
    "required": [
      "source_ref",
      "locator_kind"
    ],
    "type": "object"
  },
  "task_delta": {
    "$comment": "Owner predicate retained in prose: membership is disjoint across the four arrays.",
    "additionalProperties": false,
    "anyOf": [
      {
        "properties": {
          "added_task_ids": {
            "$ref": "#/$defs/non_empty_ref_array"
          }
        }
      },
      {
        "properties": {
          "updated_task_ids": {
            "$ref": "#/$defs/non_empty_ref_array"
          }
        }
      },
      {
        "properties": {
          "completed_task_ids": {
            "$ref": "#/$defs/non_empty_ref_array"
          }
        }
      },
      {
        "properties": {
          "removed_task_ids": {
            "$ref": "#/$defs/non_empty_ref_array"
          }
        }
      }
    ],
    "properties": {
      "added_task_ids": {
        "$ref": "#/$defs/ref_array"
      },
      "completed_task_ids": {
        "$ref": "#/$defs/ref_array"
      },
      "removed_task_ids": {
        "$ref": "#/$defs/ref_array"
      },
      "updated_task_ids": {
        "$ref": "#/$defs/ref_array"
      }
    },
    "required": [
      "added_task_ids",
      "updated_task_ids",
      "completed_task_ids",
      "removed_task_ids"
    ],
    "type": "object"
  },
  "utc_date_time": {
    "format": "date-time",
    "type": "string"
  },
  "validator_output": {
    "$comment": "A certified-success row refines skipped outputs to require waiver_ref.",
    "additionalProperties": false,
    "oneOf": [
      {
        "properties": {
          "outcome": {
            "const": "passed"
          }
        },
        "required": [
          "outcome",
          "evidence_ref"
        ]
      },
      {
        "properties": {
          "outcome": {
            "enum": [
              "failed",
              "blocked",
              "skipped"
            ]
          }
        },
        "required": [
          "outcome",
          "reason_code"
        ]
      }
    ],
    "properties": {
      "evidence_ref": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "outcome": {
        "enum": [
          "passed",
          "failed",
          "blocked",
          "skipped"
        ],
        "type": "string"
      },
      "reason_code": {
        "$ref": "#/$defs/non_empty_string"
      },
      "validator_id": {
        "$ref": "#/$defs/non_empty_ref"
      },
      "waiver_ref": {
        "$ref": "#/$defs/non_empty_ref"
      }
    },
    "required": [
      "validator_id",
      "outcome"
    ],
    "type": "object"
  }
}
```

This local-only construction removes the external-resolution dependency and preserves valid local non-root pointers; it does not claim broader compatibility with every pre-existing checker. In particular, the existing Goal membership/depth check recognizes the legacy aggregate payload path rather than these approved per-row paths. It may therefore fail or leave some oracles non-executable when run read-only after materialization. That check is outside this transaction and MUST NOT be edited here; no result beyond local payload resolution may be inferred from it.

##### 3.2 Common fields

These are the exact original Project event common fields; GRS-086 app siblings use their own closed scope-aware versions with null Project, not a relaxation of this codec. Every field not listed here or in the row payload is forbidden. All strings have `minLength:1`; all ref arrays use `uniqueItems:true`; arrays permit zero items unless the reusable type or row branch says `minItems:1`.

| Field | Exact type / constraint | Presence and branch |
| --- | --- | --- |
| `event_name` | string const equal to row event | required |
| `schema_version` | string const equal to row schema ID | required |
| `occurred_at_utc` | RFC 3339 `date-time` string | required |
| `project_id` | non-empty string | required; equals outer `project_id` |
| `thread_id` | non-empty string | optional; absent iff outer `thread_id=null`, otherwise equals outer |
| `goal_id` | non-empty string | required |
| `parent_goal_id` | non-empty string | optional; absent is distinct from null |
| `goal_revision` | integer, minimum 1 | required; `D-CAS-01` |
| `expected_goal_revision` | integer, minimum 1 | forbidden on `goal.created`; required on all other rows |
| `actor_ref` | non-empty ref | required; equals outer `actor_ref` |
| `execution_role` | `D-ROLE-01` enum | required |
| `requested_provider_ref`, `effective_provider_ref` | non-empty opaque refs | both required; equality is allowed and still records requested/effective split |
| `requested_model_ref`, `effective_model_ref` | non-empty opaque refs | both required; equality is allowed |
| `requested_account_ref`, `effective_account_ref` | non-empty opaque refs | both required; each equals its outer counterpart |
| `correlation_id` | non-empty string | required; equals outer `correlation_id` |
| `causation_event_ref` | non-empty ref | optional; if present equals outer `causation_event_id`; root event omits it and outer uses null |
| `idempotency_key` | non-empty string | optional; if present equals outer `idempotency_key`; producer still MUST supply the outer key from Section 7 |
| `evidence_refs`, `artifact_refs` | arrays of unique non-empty refs | required |
| `approval_refs`, `block_refs` | arrays of unique non-empty refs | optional; if present `minItems:1`; singular `approval_ref` / `block_ref` forbidden |
| `payload` | row `#/$defs/event_payload` | required and closed |

##### 3.3 Outer EventRecord join

For these original Project row editions, outer `schema_id="pm.event.v0"`, `schema_version="2.0.0"`, `scope_kind="project"`, `project_id` is non-empty, `event_type=payload.event_name`, `payload_schema_id=payload.schema_version=row schema ID`, and `payload_ref=null` when the payload is inline. `run_id=payload.payload.goal_run_id` for the six GoalRun rows and is null for the 15 Goal rows unless a separate Contracts-owned relation applies. `node_id` and `attempt_id` stay contract-owned nullable values; this matrix does not invent them. Outer `event_id` is app-root globally unique. Outer `idempotency_key` is always required by EventRecord even though the mirrored inner key is optional. Newly versioned app rows follow GRS-086 and match outer/inner application scope, null Project and real thread/Goal/run/Computer; historical Project identities are not rehashed.

Authority order for validation is:

1. EventRecord envelope (`Contracts_V0` and `event_record.schema.json`);
2. registered row schema ID and root;
3. Goal Runtime common and row payload rules in this matrix;
4. foreign referenced-record owner validation for refs actually dereferenced;
5. Storage append/dedupe/materialization with no semantic substitution.

A contradiction at steps 1-4 appends nothing. Storage may not pick a value to resolve it.

#### 4. Closed lifecycle/value states

##### 4.1 Goal state

`GoalStatus = created | scheduled | running | paused | replanning | verifying | repairing | degraded | blocked | stopped | budget_limited | usage_limited | failed | cancelled | completed`

- Terminal: `failed`, `cancelled`, `completed`.
- Mutation-fenced until explicit admission: `blocked`, `stopped`, `budget_limited`, `usage_limited`.
- `degraded` is not success and is not terminal; completion still requires a valid completion event and receipt.
- `replanning` is an atomic transient state used only while applying `goal.replanned`; its committed successor comes from the event's `next_action`.
- Unknown or case-variant values are invalid, not aliases.

##### 4.2 GoalRun state

`GoalRunStatus = ready | running | provisional_success | verifying | failed_verification | repairing | certified | failed | blocked | cancelled | stopped`

`certified`, `failed`, and `cancelled` are terminal. `blocked` and `stopped` are fenced, resumable only through a new revision and valid `goal_run.replanned` admission. Worker or WorkNode success produces `provisional_success`, never `certified`.

Amended 2026-11-14 (DL-080 option 1, PNC-019 lane rv8b): the valid `goal_run.replanned` admission is GRS-3100's v3 contract, written only by EP-3101's Replan writer on a genuine `all_writers.v8` birth. A run born under a profile without that writer keeps the fence: its blocked or stopped status leaves only by D06 cancellation (GRS-080, GRS-200, GRS-201). A stopped run whose stop recorded `resumable=false` is resumed only by a replan whose original sources prove changed admission conditions (D-R21).

##### 4.3 Activation state

`ActivationState = activation_pending | records_materialized | entrypoints_queued | start_event_pending | active | cancelled_before_mutation`

The only successful path is the listed order. `goal_run.started` commits `start_event_pending -> active` atomically with `GoalRunStatus ready -> running`. Any failed precondition before append commits `cancelled_before_mutation`, emits no `goal_run.started`, schedules no work, and charges no usage.

#### 5. Closed domains and reusable exact shapes

##### 5.1 Enums

| Domain | Exact values |
| --- | --- |
| `ExecutionRole` | `user`, `worker`, `planner`, `evaluator`, `reducer`, `verifier`, `adjudicator`, `runtime_controller` |
| `CertificationTier` | `lightweight`, `standard`, `strong` |
| `WriteMode` | `read_only`, `proposal_only`, `patch_only`, `isolated_worktree`, `leased_writer` |
| `VerificationDecision` | `passed`, `failed`, `blocked` |
| `FinalCertifierDecision` | `certified`, `certified_with_approved_exception`, `rejected`, `blocked` |
| `CurrentnessState` | `current`, `stale`, `superseded`, `unknown` |
| `RedactionProfile` | `no_secrets`, `redacted`, `secret_refs_only` |
| `Priority` | `low`, `normal`, `high`, `critical` |
| `SchedulerReason` | `created`, `resumed`, `replanned`, `repair_cycle`, `dependency_cleared`, `capacity_available` |
| `NextAction` | `dispatch`, `await_dependency`, `await_approval`, `continue_running`, `begin_verification`, `repair`, `replan`, `resume`, `remain_paused`, `remain_blocked`, `stop`, `cancel`, `complete` |
| `InterruptionClass` | `pause_resume`, `stop_cancel`, `constraint_update`, `scope_expansion`, `scope_reduction`, `goal_replacement`, `clarifying_instruction` |
| `CheckKind` | `permission`, `precondition`, `policy`, `tool_availability`, `input_integrity`, `postcondition` |
| `CheckResult` | `passed`, `failed`, `blocked`, `unknown` |
| `PolicyDecision` | `allow`, `deny`, `approval_required`, `not_applicable` |
| `EvidenceKind` | `canonical_evidence`, `source_evidence`, `process_evidence`, `governance_evidence`, `validator_output`, `artifact_snapshot`, `log_excerpt` |
| `ReceiptKind` | `goal_completion`, `goal_degraded`, `goal_stopped`, `goal_blocked`, `goal_run_certification`, `verification`, `worknode`, `child_goal` |
| `CancelReason` | `user_cancelled`, `superseded`, `parent_cancelled`, `scope_removed`, `authority_revoked`, `activation_aborted`, `unrecoverable_blocker` |
| `StopReasonCode` | `user_stopped`, `forbidden_action`, `missing_source_ledger`, `missing_plans_or_target`, `permission_or_filesystem_failure`, `unsafe_or_destructive_scope`, `contradictory_goal`, `infrastructure_blocker`, `budget_exhausted`, `verification_terminal_failure` |
| `BlockerClass` | `authority`, `dependency`, `input`, `integrity`, `permission`, `resource`, `recovery`, `verification`, `writer_conflict` |
| `BlockedReasonCode` | `approval_required`, `permission_denied`, `missing_source_ledger`, `missing_plans_or_target`, `permission_or_filesystem_failure`, `unsafe_or_destructive_scope`, `contradictory_goal`, `infrastructure_blocker`, `budget_exhausted`, `usage_exhausted`, `verification_terminal_failure`, `verifier_unavailable`, `storage_viewer`, `storage_blocked`, `storage_root_unavailable`, `storage_root_mismatch`, `storage_integrity_unknown`, `storage_recovery_in_progress`, `storage_recovery_unavailable`, `restore_refused`, `restore_failed`, `restore_recovery_required`, `dedupe_unavailable`, `idempotency_conflict`, `revision_conflict`, `authority_boundary`, `child_settlement_incomplete`, `external_dependency_unavailable` |
| `ActionId` | `retry_same_action`, `replan`, `narrow_scope`, `request_approval`, `change_model`, `change_account`, `retry_storage`, `restore_from_mandatory_backup`, `abandon_preserved_work`, `resolve_owner_conflict`, `cancel_goal`, `stop_goal`, `resume_after_revalidation` |
| `CriterionDisposition` | `satisfied`, `unsatisfied`, `not_applicable`, `deferred` |
| `ValidatorOutcome` | `passed`, `failed`, `blocked`, `skipped` |
| `SettlementState` | `not_started`, `preserved`, `committed`, `rolled_back`, `abandoned`, `failed` |
| `ChildDecisionValue` | `continue`, `pause`, `cancel`, `resteer` |
| `ReplanDisposition` | `cancelled`, `resteered` |

`VerificationCycle.status` may share `passed | failed | blocked`, but it never determines `goal.verification_decided.decision` without a valid Goal event. Foreign enums are not widened by this table.

##### 5.2 Shapes

The following objects are `additionalProperties:false`; required fields are all listed. Optional fields are explicitly marked `?` and may be absent but not null.

| Shape | Exact fields and constraints |
| --- | --- |
| `Scope` | `{scope_kind: repository|plan_corpus|project|external_read_only, include_refs: ref_array, exclude_refs: ref_array, write_allowed: boolean}`; `external_read_only` requires `write_allowed=false`. |
| `Budget` | `{max_turns: integer>=1, max_tokens: integer>=1|null, max_wall_time_seconds: integer>=1, max_parallel_agents: integer>=0}`. |
| `ModelPolicy` | `{worker_policy_ref: ref, planner_policy_ref?: ref, evaluator_policy_ref?: ref, verifier_policy_ref?: ref, adjudicator_policy_ref?: ref, inheritance: inherit_parent|override_within_ceiling}`. Refs are resolved by Models/Multi-Account owners. |
| `Constraint` | `{constraint_id: ref, kind: positive|negative|authority|compatibility|safety, statement: non-empty string}`. |
| `Delta` | `{op: set|clear|add|remove|replace, path: non-empty JSON Pointer, before_hash?: sha256, after_hash?: sha256}`; `clear|remove` requires `before_hash`; `set|add` requires `after_hash`; `replace` requires both. |
| `TaskDelta` | `{added_task_ids: ref_array, updated_task_ids: ref_array, completed_task_ids: ref_array, removed_task_ids: ref_array}`; union must be non-empty and members disjoint. |
| `ArtifactHash` | `{artifact_ref: ref, sha256: lowercase 64-hex}`. |
| `NoProgressMarker` | `{blocker_signature: non-empty string, unchanged_artifact_hashes: array<ArtifactHash>, continuation_count: integer>=2}`. |
| `SourceSpan` | `{source_ref: ref, locator_kind: line_range|json_pointer|artifact_fragment, start_line?: integer>=1, end_line?: integer>=1, json_pointer?: non-empty string, fragment?: non-empty string}`; exactly the locator fields for the selected kind are present and `end_line>=start_line`. |
| `ValidatorOutput` | `{validator_id: ref, outcome: ValidatorOutcome, evidence_ref?: ref, reason_code?: non-empty string, waiver_ref?: ref}`; `passed` requires `evidence_ref`; `failed|blocked` requires `reason_code`; `skipped` requires `reason_code`, and certified success additionally requires `waiver_ref`. |
| `CriterionDispositionRecord` | `{criterion_id: ref, disposition: CriterionDisposition, evidence_refs: ref_array, reason?: non-empty string}`; `satisfied` requires non-empty evidence; all other dispositions require `reason`. |
| `ChildDecision` | `{child_goal_id: ref, decision: ChildDecisionValue, reason: non-empty string, new_scope?: Scope}`; `new_scope` is required only for `resteer` and forbidden otherwise. |
| `SettlementRecord` | `{subject_ref: ref, settlement_state: SettlementState, receipt_ref?: ref}`; `committed|rolled_back|abandoned` requires `receipt_ref`. Fields named `*_settlement_refs` point to these owner records and do not embed them. |
| `AcceptanceCriteria` | array of `{criterion_id: ref, statement: non-empty string}`, `minItems:1`, unique by `criterion_id`. |

Hashes are SHA-256 over canonical bytes defined by the owning artifact contract. This matrix chooses only the lowercase 64-hex wire representation, not the foreign canonicalization algorithm.

#### 6. Machine-oriented 21-row materialization table

The original v2 materialization below remains authoritative for the retained resources under each row’s disposition. Active `goal.created` selects family `3.0.0`, root `pm.goal_runtime_event.goal_created.schema.v3`, CV-341’s content-free payload and SP-294’s complete original producer recipe. Current `goal.updated` and `goal.cancelled` use their separately specified v3 owners. The original v2 rows use family revision `2.0.0`, registry `scope_policy=project_only`, resource-relative payload root pointer `#`, and event payload pointer `#/$defs/event_payload`. Locate the whole retained resource at `#/$defs/legacy_v2_reader` in the `goal.created` and `goal.updated` schema files and at `#/legacy_v2_reader` in the `goal.cancelled` schema file. The original v2 rows use registry redaction `{mode:"reject_unhandled_secrets",transform_id:null,transform_version:null}`, and replay `dedupe_by_idempotency_key`. `identity` supplies the ordered event-semantic tuple appended after the common identity tuple in Section 7.

| Obligation | Event / alias | Family ID | Row schema ID | Row path | Ordered semantic identity |
| --- | --- | --- | --- | --- | --- |
| `EA-UND-0001-GOAL` | `goal.blocked` | `event-family-goal-blocked` | `pm.goal_runtime_event.goal_blocked.schema.v2` | `Plans/event_payloads/goal_runtime/goal_blocked.schema.json` | `blocker_class,blocked_reason_code,cause.cause_code,affected_scope.scope_kind` |
| `EA-UND-0002-GOAL` | `goal.cancelled` | `event-family-goal-cancelled` | `pm.goal_runtime_event.goal_cancelled.schema.v3` | `Plans/event_payloads/goal_runtime/goal_cancelled.schema.json` (v3 root; retained v2 resource at `#/legacy_v2_reader`) | GRS-073/CV-366 active-v3 exact fields; complete v2 remains retained only |
| `EA-UND-0003-GOAL` | `goal.child_status_changed` | `event-family-goal-child-status-changed` | `pm.goal_runtime_event.goal_child_status_changed.schema.v2` | `Plans/event_payloads/goal_runtime/goal_child_status_changed.schema.json` | `child_goal_id,previous_status,next_status` |
| `EA-UND-0004-GOAL` | `goal.completed` | `event-family-goal-completed` | `pm.goal_runtime_event.goal_completed.schema.v2` | `Plans/event_payloads/goal_runtime/goal_completed.schema.json` | `completion_receipt_ref,final_certifier_decision` |
| `EA-UND-0005-GOAL` | `goal.created` | `event-family-goal-created` | `pm.goal_runtime_event.goal_created.schema.v2` | `Plans/event_payloads/goal_runtime/goal_created.schema.json` | `goal_id,goal_revision,agent_control_envelope_hash` |
| `EA-UND-0006-GOAL` | `goal.degraded` | `event-family-goal-degraded` | `pm.goal_runtime_event.goal_degraded.schema.v2` | `Plans/event_payloads/goal_runtime/goal_degraded.schema.json` | `degraded_reason,affected_scope.scope_kind` |
| `EA-UND-0007-GOAL` | `goal.evidence_captured` | `event-family-goal-evidence-captured` | `pm.goal_runtime_event.goal_evidence_captured.schema.v2` | `Plans/event_payloads/goal_runtime/goal_evidence_captured.schema.json` | `evidence_ref,evidence_kind,content_hash` |
| `EA-UND-0008-GOAL` | `goal.progressed` | `event-family-goal-progressed` | `pm.goal_runtime_event.goal_progressed.schema.v2` | `Plans/event_payloads/goal_runtime/goal_progressed.schema.json` | `progress_fingerprint,status_before,status_after` |
| `EA-UND-0009-GOAL` | `goal.receipt_recorded` | `event-family-goal-receipt-recorded` | `pm.goal_runtime_event.goal_receipt_recorded.schema.v2` | `Plans/event_payloads/goal_runtime/goal_receipt_recorded.schema.json` | `receipt_id,receipt_kind,certifier_decision` |
| `EA-UND-0010-GOAL` | `goal.replanned` | `event-family-goal-replanned` | `pm.goal_runtime_event.goal_replanned.schema.v2` | `Plans/event_payloads/goal_runtime/goal_replanned.schema.json` | `interruption_class,new_revision,next_action` |
| `EA-UND-0011-GOAL` | `goal.scheduled` | `event-family-goal-scheduled` | `pm.goal_runtime_event.goal_scheduled.schema.v2` | `Plans/event_payloads/goal_runtime/goal_scheduled.schema.json` | `scheduler_reason,eligible_at_utc,queue_id-or-empty,next_action` |
| `EA-UND-0012-GOAL` | `goal.stopped` | `event-family-goal-stopped` | `pm.goal_runtime_event.goal_stopped.schema.v2` | `Plans/event_payloads/goal_runtime/goal_stopped.schema.json` | `stop_reason_code,interruption_boundary,resumable` |
| `EA-UND-0013-GOAL` | `goal.tool_check_recorded` | `event-family-goal-tool-check-recorded` | `pm.goal_runtime_event.goal_tool_check_recorded.schema.v2` | `Plans/event_payloads/goal_runtime/goal_tool_check_recorded.schema.json` | `tool_call_id,check_kind,check_result,policy_decision` |
| `EA-UND-0014-GOAL` | `goal.updated` | `event-family-goal-updated` | `pm.goal_runtime_event.goal_updated.schema.v3` | `Plans/event_payloads/goal_runtime/goal_updated.schema.json` | GRS-068/CV-342 active-v3 exact fields; complete v2 remains retained only |
| `EA-UND-0015-GOAL` | `goal.verification_decided` | `event-family-goal-verification-decided` | `pm.goal_runtime_event.goal_verification_decided.schema.v2` | `Plans/event_payloads/goal_runtime/goal_verification_decided.schema.json` | `verification_cycle_id-or-audit_cycle_id,decision,verifier_ref` |
| `EA-UND-0016-GOAL` | `goal_run.blocked` | `event-family-goal-run-blocked` | `pm.goal_runtime_event.goal_run_blocked.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_blocked.schema.json` | `goal_run_id,blocked_reason_code,block_receipt_ref` |
| `EA-UND-0017-GOAL` | `goal_run.cancelled` | `event-family-goal-run-cancelled` | `pm.goal_runtime_event.goal_run_cancelled.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_cancelled.schema.json` | `goal_run_id,cancel_reason,mutation_started` |
| `EA-UND-0018-GOAL` | `goal_run.certified` | `event-family-goal-run-certified` | `pm.goal_runtime_event.goal_run_certified.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_certified.schema.json` | `goal_run_id,certification_receipt_ref,final_certifier_decision` |
| `EA-UND-0019-GOAL` | `goal_run.replanned` | `event-family-goal-run-replanned` | `pm.goal_runtime_event.goal_run_replanned.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_replanned.schema.json` | `goal_run_id,replan_generation,new_workgraph_ref,next_action` |
| `EA-UND-0020-GOAL` | `goal_run.started`; legacy alias `GoalRunStarted` | `event-family-goal-run-started` | `pm.goal_runtime_event.goal_run_started.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_started.schema.json` | `goal_run_id,workgraph_ref,activation_receipt_ref` |
| `EA-UND-0021-GOAL` | `goal_run.stopped` | `event-family-goal-run-stopped` | `pm.goal_runtime_event.goal_run_stopped.schema.v2` | `Plans/event_payloads/goal_runtime/goal_run_stopped.schema.json` | `goal_run_id,stop_reason_code,resumable` |

`GoalRunStarted` normalizes only to `goal_run.started` before registry dispatch and retains original alias evidence. `BuildStarted` is not an alias and is rejected. No other aliases are admitted.

#### 7. Replay, idempotency, and redaction

##### 7.1 Exact idempotency construction

For each new write of a row that binds the retained v2 payload, the producer computes:

```text
idempotency_key =
  "pm.goal-runtime-event.v2:" +
  lower_hex(sha256(JCS([
    "pm.goal-runtime-event-idempotency.v2",
    scope_partition,
    event_name,
    project_id,
    goal_id,
    goal_revision,
    ...ordered_row_semantic_identity
  ])))
```

`JCS` means RFC 8785 JSON canonicalization. `scope_partition` is the reversible Storage-owned partition resolved from the exact `project_id`; this matrix does not create a second partition algorithm. Optional identity positions use the literal empty string when absent, never null. The inner `idempotency_key`, when present, must byte-equal the outer key. Each active v3 row uses its exact producer recipe. The GRS-079 goal_run.started, GRS-080 goal_run.cancelled and GRS-3100/EP-3101 goal_run.replanned recipes use the `pm.goal-runtime-event.v3:` prefix with `pm.goal-runtime-event-idempotency.v3` over the JCS recipe and the respective v3 identity positions. Goal creation, update and cancellation use the separate Storage-owned `goal.created.command.v1:{D}` (SP-294), `goal.updated.command.v1:{D}` (SP-421) and `goal.cancelled.command.v1:{D}` (SP-422) keys. A write uses one producer recipe.

The lifetime identity domain is `(scope_partition,event_type,idempotency_key)`:

- first valid append stores one EventRecord and applies one legal transition;
- same identity and same EventRecord application-data digest returns the original `event_id`, receipt, sequence, and transition result without a second append or side effect;
- same identity with a different digest returns `idempotency_conflict`, appends nothing, and applies no transition;
- stale or unavailable dedupe state must catch up through the verified log tail; if that cannot be proven, return `dedupe_unavailable`, append nothing, expose no intended state, schedule nothing, and certify nothing;
- a different idempotency key does not bypass CAS: stale `expected_goal_revision` returns `revision_conflict` and appends nothing.

Replay of a valid v2 event may rebuild only registered disposable projections. Replay never re-emits an event, repeats a provider/tool call, grants permission, schedules work, charges usage, changes a canonical receipt, or clears a recovery/permission block. Unknown schema ID, unknown enum, wrong const, illegal state edge, failed identity join, unresolved conditional, or unhandled secret is quarantined without checkpoint advance.

##### 7.2 Redaction

Raw passwords, tokens, credentials, API keys, OAuth values, local-machine secrets, or secret-bearing tool output are forbidden in every common or row field. Secret material is represented only by an owner-issued opaque ref. `redacted` requires the owning evidence/receipt record to preserve the redaction reason and provenance; `secret_refs_only` permits only opaque secret references and non-secret metadata. Registry transforms remain null because the writer must reject unhandled secrets before append rather than rely on a post-write transform.

#### 8. Per-row exact payload and transition matrix

Notation: `R{}` fields are required, `O{}` are optional-but-non-null, `F{}` are forbidden, `[]` is an array, `ref` is a non-empty opaque ref, `text` is a non-empty string, `u32` is an integer `>=0`, and `u32+` is an integer `>=1`. Every row inherits Section 3 and `D-CAS-01`. Every row payload is closed.

##### `EA-UND-0001-GOAL` — `goal.blocked` (`D-R01`)

- Fields: `R{blocker_class:BlockerClass, blocked_reason_code:BlockedReasonCode, cause:{cause_code:BlockedReasonCode,detail_ref?:ref}, affected_scope:Scope, autonomous_recovery_stop_reason:text, next_safe_action:ActionId, allowed_action_ids:ActionId[]}`; `O{last_recovery_attempt_ref:ref}`. `allowed_action_ids` is non-empty, unique, and contains `next_safe_action`.
- Branches: permission outcomes require `blocker_class=permission`, at least one `block_ref`, and preserve the permission-owned evidence ref; Storage/recovery outcomes require `blocker_class=integrity|recovery`, exact recovery evidence in `evidence_refs`, and may offer only actions valid for that owner. `retry_storage` is an admission probe, never repair or auto-resume. `try_anyway`, `force_open`, generic `salvage`, and generic `repair` are forbidden action values.
- Transition: any nonterminal Goal state except `replanning` -> `blocked`; `blocked -> blocked` is legal only for a new revision with changed blocker evidence, action set, or recovery attempt. No transition may promote unknown recovery truth to degraded or completed.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE`, `D-DOMAIN-01`, `D-R01`.

##### `EA-UND-0002-GOAL` — `goal.cancelled` (`D-R02`)

This exact D-R02 branch is whole historical v2 interpretation only. Current `goal.cancelled` follows GRS-073/CV-347; no current fifth state or Goal-owned child/tool settlement is admitted. D-R17's independent GoalRun use of the original D-R02 branch remains unchanged.

- Fields: `R{cancel_reason:CancelReason, mutation_started:boolean, cancellation_scope:Scope, settlement_refs:ref[]}`; `O{rollback_refs:ref[]}`.
- Branches: `mutation_started=false` requires empty `settlement_refs` and forbids `rollback_refs`; `mutation_started=true` requires non-empty `settlement_refs`, while `rollback_refs`, if present, is non-empty. Cancellation never asserts rollback success merely because refs exist; the referenced settlement records carry outcomes.
- Transition: any nonterminal Goal state, including `blocked` or `stopped`, -> `cancelled`; terminal source states are illegal. Append commits only after required child/tool/write settlements are durable.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE`, `D-DOMAIN-01`, `D-R02`.

##### `EA-UND-0003-GOAL` — `goal.child_status_changed` (`D-R03`)

Historical interpretation only under GRS-060: the following original fields and transitions preserve source semantics without admitting a current child Goal writer, topology or state transition. DL-039 schema authority is unchanged.

- Fields: `R{child_goal_id:ref, previous_status:GoalStatus, next_status:GoalStatus}`; `O{child_agent_lease_id:ref,result_ref:ref,receipt_ref:ref,parent_action_required:boolean}`.
- Branches: `previous_status != next_status`; `next_status=completed` requires `receipt_ref`; `next_status=failed|blocked|degraded` requires `result_ref` or `receipt_ref`; `parent_action_required` defaults by absence to false. The child cannot set the parent complete.
- Transition: parent state is preserved (`S -> S`) for any nonterminal parent state. A separate parent `goal.replanned`, `goal.blocked`, `goal.verification_decided`, or `goal.completed` event is required for parent-state change. A child transition must itself be legal under the Goal state table.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-016`), `D-STATE-01`, `D-R03`.

##### `EA-UND-0004-GOAL` — `goal.completed` (`D-R04`)

- Fields: `R{completion_receipt_ref:ref, acceptance_criteria_disposition:CriterionDispositionRecord[], changed_artifact_refs:ref[], validator_outputs:ValidatorOutput[], final_certifier_decision:FinalCertifierDecision}`.
- Branches: dispositions are non-empty and cover each goal criterion exactly once; only `satisfied|not_applicable` are admitted; `unsatisfied|deferred` are forbidden. Decision is `certified|certified_with_approved_exception`; `rejected|blocked` are forbidden. `certified` permits no failed/blocked validator and permits skipped only with `waiver_ref`; `certified_with_approved_exception` additionally requires non-empty `approval_refs` and exception evidence. The canonical completion receipt must already exist and validate; projections or worker claims cannot substitute.
- Transition: `verifying -> completed`; `degraded -> completed` only for `certified_with_approved_exception`; all other sources are illegal. Atomic projection may follow only receipt and event durability.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-012..014`, `GRS-042`), `D-R04`.

##### `EA-UND-0005-GOAL` — `goal.created` (`D-R05`)

The following fields, branches and pseudo-state are exact retained-v2 interpretation only. Active-v3 creation follows CV-341/GRS-066 and original SP-294 custody, with the four-state GoalRecordV2 lifecycle unchanged; the old structured fields, envelope and `created` state do not supply a current writer.

- Fields: `R{objective:text, acceptance_criteria:AcceptanceCriteria, non_goals:text[], allowed_scope:Scope, constraints:Constraint[], budget:Budget, attachment_refs:ref[], model_policy:ModelPolicy, agent_control_envelope_ref:ref, agent_control_envelope_hash:sha256}`; `F{expected_goal_revision}`.
- Branches: `goal_revision=1`; no prior Goal with `goal_id` may exist; `agent_control_envelope_hash` must verify the referenced immutable envelope; `allowed_scope.write_allowed=true` requires authority evidence in `approval_refs` or the referenced envelope. `non_goals`, `constraints`, and `attachment_refs` may be empty.
- Transition: pseudo-state `absent -> created`. Any extant Goal, tombstone, or unresolved canonical identity conflict rejects the append.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-001..005`, `GRS-035`), `D-CAS-01`, `D-R05`.

##### `EA-UND-0006-GOAL` — `goal.degraded` (`D-R06`)

Historical interpretation only under GRS-061: the following exact fields, branches and state edges preserve original semantics but admit no current Goal writer or transition. DL-039 schema authority is unchanged.

- Fields: `R{degraded_reason:verifier_unavailable|optional_check_unavailable|evidence_incomplete|canonical_gap|recovery_provenance|provider_fallback|partial_scope, affected_scope:Scope, residual_risk_refs:ref[], allowed_actions:ActionId[]}`; `O{exception_refs:ref[],approval_refs:ref[]}`.
- Branches: `residual_risk_refs` and `allowed_actions` are non-empty. Strong certification cannot degrade for unavailable verifier or a required check and must use `goal.blocked`. Standard may degrade only when no mutation or required check is affected. Any exception requires non-empty `exception_refs`; risk acceptance requires non-empty payload `approval_refs`, which must be a subset of common `approval_refs`.
- Transition: `created|scheduled|running|paused|verifying|repairing -> degraded`; `degraded -> degraded` requires changed risk/currentness evidence. `blocked`, `stopped`, limit, and terminal states cannot silently degrade.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-013..014`, `GRS-042`), `D-R06`.

##### `EA-UND-0007-GOAL` — `goal.evidence_captured` (`D-R07`)

Historical conditional interpretation only under GRS-205/SP-431/CV-424, applying DL-079 and Card 3 A. Every current app/Project append or retry refuses before dedupe; original fields/branches below do not grant a writer.

- Fields: `R{evidence_ref:ref,evidence_kind:EvidenceKind,source_spans:SourceSpan[],content_hash:sha256,currentness_state:CurrentnessState,redaction_profile:RedactionProfile}`; `O{snapshot_ref:ref,retention_policy_ref:ref}`.
- Branches: `source_spans` is non-empty except `evidence_kind=validator_output`, where a validator-owned evidence ref is sufficient; `artifact_snapshot` requires `snapshot_ref`; `redaction_profile` must equal the outer profile. `retention_policy_ref` is an opaque optional ref only: this matrix selects no retention ID, default, fallback, or branch.
- Transition: preserves any nonterminal Goal state. `currentness_state=unknown` may be recorded but cannot satisfy verification or completion. Evidence captured after a terminal state is rejected rather than mutating certified history.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-008..012`, Case L), `D-REDACT-01`, `D-R07`.

##### `EA-UND-0008-GOAL` — `goal.progressed` (`D-R08`)

Historical interpretation only under GRS-069/CV-343: preserve the complete following original fields, branches, state/revision/reference predicates and schema authority. This exact event admits no current writer or event-derived Goal state; SP-300 owns its bounded original historical inspection.

- Fields: `R{progress_fingerprint:sha256,task_delta:TaskDelta,status_before:GoalStatus,status_after:GoalStatus,artifact_hashes:ArtifactHash[]}`; `O{repeat_count:u32+,no_progress_marker:NoProgressMarker}`.
- Branches: allowed pairs are `scheduled->running`, `running->running`, `repairing->repairing`, and `repairing->verifying`. `status_before` must equal current state and `status_after` the committed successor. `repeat_count` absent means first observation; value `>=2` requires `no_progress_marker` with matching continuation count. Presence of `no_progress_marker` requires `repeat_count>=2`. A repeated fingerprint cannot hide unchanged artifacts.
- Transition: exactly the declared allowed pair. A blocked, stopped, failed, cancelled, or completed result requires its named event, not `goal.progressed`.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-006`, `GRS-015`), `D-R08`.

##### `EA-UND-0009-GOAL` — `goal.receipt_recorded` (`D-R09`)

Historical conditional interpretation only under GRS-206/SP-432/CV-425, applying DL-079 and Card 3 A. Every current app/Project append or retry refuses before dedupe; original fields/branches below do not grant a writer.

- Fields: `R{receipt_id:ref,receipt_kind:ReceiptKind,certification_tier:CertificationTier,validator_outputs:ValidatorOutput[],child_receipt_refs:ref[],worknode_receipt_refs:ref[],certifier_decision:FinalCertifierDecision}`.
- Branches: referenced receipt must exist and validate before append. `certifier_decision=certified` permits no failed/blocked output; `certified_with_approved_exception` requires approval and residual-risk evidence; `rejected|blocked` requires a reason/evidence ref and cannot be treated as completion. Child/worknode receipt refs may be empty but are complete for the receipt's declared dependency set.
- Transition: preserves `running|verifying|repairing|degraded|blocked`; terminal states and `created|scheduled|paused|stopped` reject the event. Recording a receipt changes the evidence index only; it does not certify the Goal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-012..014`, `GRS-026..027`, `GRS-042`), `D-R09`.

##### `EA-UND-0010-GOAL` — `goal.replanned` (`D-R10`)

Historical interpretation only under GRS-070/CV-344: preserve the complete following original fields, branches, state/revision/reference predicates and schema authority. This exact event admits no current writer or event-derived Goal state; SP-301 owns its bounded original historical inspection.

- Fields: `R{interruption_class:InterruptionClass,impact_summary:text,affected_child_goal_ids:ref[],affected_worknode_refs:ref[],child_decisions:ChildDecision[],remaining_evidence_refs:ref[],new_revision:u32+,next_action:NextAction}`.
- Branches: `new_revision=goal_revision`; each affected child appears exactly once in `child_decisions`, and no unlisted child decision is present. Remaining evidence must be revalidated current. Allowed `next_action` is `continue_running|remain_paused|remain_blocked|stop|cancel|begin_verification|repair`; other `NextAction` values are forbidden for this row.
- Transition: current `scheduled|running|paused|repairing|degraded|blocked|stopped -> replanning ->` committed successor: `continue_running=>running`, `remain_paused=>paused`, `remain_blocked=>blocked`, `stop=>stopped`, `cancel=>cancelled`, `begin_verification=>verifying`, `repair=>repairing`. Terminal and limit sources are illegal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-007`, `GRS-016`, `GRS-026`), `D-R10`.

##### `EA-UND-0011-GOAL` — `goal.scheduled` (`D-R11`)

Historical interpretation only under GRS-062: the exact following fields, branches and transition preserve original semantics without current writer, dispatch or scheduled Goal-state admission. Current run scheduling remains with its actual owners. DL-039 schema authority is unchanged.

- Fields: `R{scheduler_reason:SchedulerReason,eligible_at_utc:date-time,priority:Priority,budget_snapshot_ref:ref,next_action:NextAction}`; `O{queue_id:ref}`.
- Branches: allowed `next_action` is `dispatch|await_dependency|await_approval`; `dispatch` requires `eligible_at_utc<=append observed_at_utc`, `queue_id`, writer-capable storage, current permission evidence, resolved recovery truth, and remaining budget. Waiting actions may omit `queue_id` and do not dispatch.
- Transition: `created|paused|blocked|stopped -> scheduled`; blocked/stopped sources additionally require explicit owner-admitted recovery/revalidation evidence. Limit and terminal sources are illegal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-006`, `GRS-015`, `GRS-043`), `D-R11`.

##### `EA-UND-0012-GOAL` — `goal.stopped` (`D-R12`)

Historical interpretation only under GRS-071/CV-345: preserve the complete following original fields, branches, state/revision/reference predicates and schema authority. This exact event admits no current writer or event-derived Goal state; SP-302 owns its bounded original historical inspection.

- Fields: `R{stop_reason_code:StopReasonCode,interruption_boundary:before_mutation|at_safe_point|after_mutation_before_settlement|after_settlement,child_settlement_refs:ref[],tool_settlement_refs:ref[],resumable:boolean}`; `O{safe_point_ref:ref}`.
- Branches: `resumable=true` requires `safe_point_ref`, settled child/tool refs, and current recovery/authority evidence. `before_mutation` requires empty settlement arrays and forbids `safe_point_ref`. `after_mutation_before_settlement` requires `resumable=false` and non-empty settlement evidence describing the incomplete boundary. `at_safe_point|after_settlement` may be resumable only after owner validation.
- Transition: any nonterminal active or fenced state except `replanning` -> `stopped`; `stopped -> stopped` requires a materially new settlement/recovery boundary. Stop is not cancellation or completion.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-002`, `GRS-015`, `GRS-034`, `GRS-043`), `D-R12`.

##### `EA-UND-0013-GOAL` — `goal.tool_check_recorded` (`D-R13`)

Historical conditional interpretation only under GRS-207/SP-433/CV-426, applying DL-079 and Card 3 A. Every current app/Project append or retry refuses before dedupe; original fields/branches below do not grant a writer.

- Fields: `R{tool_call_id:ref,tool_name:text,check_kind:CheckKind,check_result:CheckResult,policy_decision:PolicyDecision}`; `O{output_ref:ref,log_ref:ref}`.
- Branches: `passed` with `allow|not_applicable` requires `output_ref` or `log_ref`; `failed|blocked|unknown` requires `log_ref`; `approval_required` requires a common approval/block ref and cannot have `check_result=passed`; `deny` cannot have `check_result=passed`. Tool output is always by ref, never embedded.
- Transition: preserves `scheduled|running|verifying|repairing|degraded|blocked`; a state-changing consequence requires a subsequent named event. Terminal states reject the append.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-009..011`, `GRS-020`), `D-REDACT-01`, `D-R13`.

##### `EA-UND-0014-GOAL` — `goal.updated` (`D-R14`)

The following D-R14 bullets retain whole-v2 historical validation only. Active writes use GRS-068/CV-342's exact v3 acceptance/body/event contract; no current delta, child, budget or retired lifecycle is admitted by these bullets.

- Fields: `R{previous_revision:u32+,new_revision:u32+,active_child_goal_ids:ref[],stale_child_goal_ids:ref[]}`; `O{objective_delta:Delta,scope_delta:Delta,constraint_delta:Delta,budget_delta:Delta}`.
- Branches: `previous_revision=expected_goal_revision`, `new_revision=goal_revision=previous_revision+1`; at least one delta is present; active and stale child sets are disjoint. A material scope/constraint/objective change requiring work invalidation must be followed by `goal.replanned`; this event alone does not steer child work.
- Transition: preserves `created|scheduled|running|paused|repairing|degraded|blocked|stopped`; `verifying`, limits, and terminal states reject updates. If stale children are non-empty, dependent dispatch stays fenced pending replan.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-006..007`, `GRS-016`), `D-R14`.

##### `EA-UND-0015-GOAL` — `goal.verification_decided` (`D-R15`)

Historical interpretation only under GRS-072/CV-346: preserve the complete following original fields, branches, state/revision/reference predicates and schema authority. This exact event admits no current writer or event-derived Goal state; SP-303 owns its bounded original historical inspection.

- Fields: `R{decision:VerificationDecision,verifier_ref:ref,finding_refs:ref[],closure_refs:ref[],unresolved_risk_refs:ref[]}`; `O{audit_cycle_id:ref,verification_cycle_id:ref,adjudicator_ref:ref}`.
- Branches: at least one cycle ID is present. `passed` requires empty findings and unresolved risks plus non-empty closure/evidence proof; `failed` requires non-empty findings; `blocked` requires non-empty unresolved risks and block refs. Strong-tier third repeated failure requires `adjudicator_ref`; a VerificationCycle status never creates this decision implicitly.
- Transition: `running|repairing -> verifying` on `passed`; `verifying|repairing -> repairing` on `failed`; `running|verifying|repairing -> blocked` on `blocked`. `passed` does not complete the Goal; `goal.completed` remains required.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-012..015`, `GRS-027`), `D-R15`.

##### `EA-UND-0016-GOAL` — `goal_run.blocked` (`D-R16`)

- Fields: `R{goal_run_id:ref,blocked_reason_code:BlockedReasonCode,blocked_scope:Scope,allowed_action_ids:ActionId[],preserved_work_refs:ref[],block_receipt_ref:ref}`.
- Branches: allowed actions are non-empty and owner-valid; permission/recovery branches carry the same restrictions as `D-R01`. `preserved_work_refs` may be empty only when no mutation began. Block receipt must exist before append.
- Transition: `ready|running|provisional_success|verifying|failed_verification|repairing -> blocked`; `blocked -> blocked` requires new evidence/action/recovery revision. Certified/failed/cancelled/stopped sources are illegal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026..027`, `GRS-043`), `D-R16`.

##### `EA-UND-0017-GOAL` — `goal_run.cancelled` (`D-R17`)

- Fields: `R{goal_run_id:ref,cancel_reason:CancelReason,mutation_started:boolean,settlement_refs:ref[]}`; `O{rollback_refs:ref[]}`.
- Branches: identical mutation/settlement branch to `D-R02`. `activation_aborted` requires `mutation_started=false` and ActivationState `cancelled_before_mutation`.
- Transition: any nonterminal GoalRun state, including `blocked|stopped`, -> `cancelled`; terminal sources are illegal. Settlement is durable before append.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026`, `GRS-031`, `GRS-034`), `D-R17`.

##### `EA-UND-0018-GOAL` — `goal_run.certified` (`D-R18`)

- Fields: `R{goal_run_id:ref,certification_receipt_ref:ref,validator_outputs:ValidatorOutput[],worknode_receipt_refs:ref[],unresolved_risk_refs:ref[],final_certifier_decision:FinalCertifierDecision}`.
- Branches: decision is only `certified|certified_with_approved_exception`. `certified` requires empty unresolved risks and no failed/blocked validators; skipped validators require waivers. Exception certification requires non-empty unresolved risks, approval refs, and receipt-recorded exception authority. All required WorkNode receipts must be present; worker success alone is insufficient.
- Transition: `provisional_success|verifying -> certified`; all other sources are illegal. Receipt durability precedes event append, and projection follows append.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026..027`, `GRS-030`, `GRS-042`), `D-R18`.

##### `EA-UND-0019-GOAL` — `goal_run.replanned` (`D-R19`)

- Fields: `R{goal_run_id:ref,previous_workgraph_ref:ref,new_workgraph_ref:ref,replan_generation:u32+,affected_worknode_refs:ref[],cancelled_or_resteered_refs:ref[],next_action:NextAction}`.
- Branches: workgraph refs differ; generation is previous generation + 1; each affected WorkNode has exactly one referenced `cancelled|resteered` disposition record. Allowed action is `continue_running|repair|remain_blocked|stop|cancel|begin_verification`.
- Transition: `running|provisional_success|verifying|failed_verification|repairing|blocked|stopped ->` successor by action: `continue_running=>running`, `repair=>repairing`, `remain_blocked=>blocked`, `stop=>stopped`, `cancel=>cancelled`, `begin_verification=>verifying`. `ready` and terminal sources are illegal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026..027`), `D-R19`.
- Current writes (amended 2026-11-14, DL-080 option 1): these fields and edges describe the v2 row. Current writes use GRS-3100's v3 payload (CV-3100) on `all_writers.v8` births, with the same six actions and successors; `cancel=>cancelled` is reached only through D06 and `goal_run.cancelled` v3, never published by a replan (adoption correction C7).

##### `EA-UND-0020-GOAL` — `goal_run.started` (`D-R20`)

- Fields: `R{goal_run_id:ref,workgraph_ref:ref,activation_receipt_ref:ref,active_worknode_request_refs:ref[],write_mode:WriteMode,certification_tier:CertificationTier}`.
- Branches: active requests are non-empty and exactly the required accepted request set; activation receipt proves records materialized, entrypoints queued, permission/write authority, provider/model/account resolution, budget, parallelism policy, and writer-capable storage. `read_only|proposal_only` cannot activate mutation WorkNodes. Alias handling is Section 6; `BuildStarted` is forbidden.
- Transition: ActivationState `start_event_pending -> active` and GoalRun `ready -> running` in one append/commit. Any failed guard goes to `cancelled_before_mutation` with no started event, work dispatch, provider call, or usage charge.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026`, `GRS-031`), `D-R20`.

##### `EA-UND-0021-GOAL` — `goal_run.stopped` (`D-R21`)

- Fields: `R{goal_run_id:ref,stop_reason_code:StopReasonCode,child_settlement_refs:ref[],resumable:boolean}`; `O{safe_point_ref:ref}`.
- Branches: `resumable=true` requires `safe_point_ref`, all child settlements, current storage/restore/permission evidence, and no unresolved mutation fence. `resumable=false` forbids future resume without a distinct replan that proves changed admission conditions.
- Transition: `ready|running|provisional_success|verifying|failed_verification|repairing|blocked -> stopped`; `stopped -> stopped` requires new settlement/recovery evidence. Certified/failed/cancelled sources are illegal.
- Basis: `C-GRS-MIN`, `C-GRS-LIFE` (`GRS-026`, `GRS-034`, `GRS-043`), `D-R21`.

#### Goal Runtime v2 event acceptance oracles

These 21 positive/negative pairs are normative oracle prose, not executable artifacts. For exactly EA-UND-0005-GOAL, this pair preserves the complete retained-v2 interpretation; active-v3 original creation has the separate CV-341/SP-294/SIR-048/GRS-066 contracts and validation report. The old created projection or structured fields are not current acceptance requirements. They are carried into this named non-generated owner subsection and mirrored as consumer expectations at the Goal Runtime event-contract anchor in `Plans/Automated_Testing_System.md`. The self-contained row schemas make their structural clauses machine-decidable, but this transaction does not produce executable inputs or modify any checker. Any transition, side-effect, replay, authority, or currentness clause not already covered by a pre-existing read-only check is honestly `NON_EXECUTABLE_UNDER_THIS_TRANSACTION`.

Each positive oracle describes validation of the outer EventRecord, exact row schema ID/root, common joins, row branch, current state/revision, idempotency behavior, and resulting projection. Each negative oracle requires: schema failure or named failure result, zero append, zero checkpoint advance, zero state transition, zero downstream side effect, and no receipt/certification promotion.

| Obligation | Positive oracle | Negative oracle |
| --- | --- | --- |
| `EA-UND-0001-GOAL` | Append a permission block with exact permission evidence, ordered action IDs containing `request_approval`, and matching CAS; projection becomes `blocked` and exposes the exact cause/safe action. | Reject unknown blocker/reason/action, missing cause/scope, action set not containing next action, generic `try_anyway`, or block from a terminal state. |
| `EA-UND-0002-GOAL` (historical v2 only; current GRS-073) | Cancel a running mutated Goal only after referenced settlements are durable; projection becomes terminal `cancelled`. | Reject `mutation_started=false` with rollback refs, true with empty settlement refs, missing cancellation scope, or cancellation of terminal Goal. |
| `EA-UND-0003-GOAL` | Historical conditional oracle only under GRS-060; no current writer: Record a child `running->completed` edge with receipt ref; parent revision advances while parent status remains unchanged. | Reject equal/unknown child states, completed child without receipt, illegal child edge, or any attempt to set parent completion in this payload. |
| `EA-UND-0004-GOAL` | From `verifying`, validate canonical completion receipt, exhaustive satisfied/not-applicable criteria, passing/waived validators, then commit `completed`. | Reject missing/corrupt receipt, unsatisfied/deferred criterion, failed/blocked/unwaived skipped validator, worker claim, projection substitute, or wrong source state. |
| `EA-UND-0005-GOAL` | Create previously absent Goal at revision 1 with verified control-envelope hash, non-empty criteria, exact scope/budget/model policy; projection is `created`. | Reject expected revision, revision other than 1, duplicate Goal ID, hash mismatch, null optional, unknown enum, or write scope without authority evidence. |
| `EA-UND-0006-GOAL` | Historical conditional oracle only under GRS-061; no current writer: Record a standard-tier no-mutation optional-check degradation with risks/actions and exception evidence; projection is `degraded`, not success. | Reject empty risks/actions, strong-tier required-check degradation, missing exception/approval proof, degradation from a fenced/terminal state, or any completion claim. |
| `EA-UND-0007-GOAL` | Historical conditional only under GRS-205/SP-431/CV-424; no current writer.  Capture current source evidence with valid span/hash and matching outer/inner redaction; evidence index advances while state is preserved. | Reject wrong hash syntax, invalid locator branch, artifact snapshot without snapshot ref, raw secret, redaction mismatch, unknown currentness used as proof, or any retention value invented by fallback. |
| `EA-UND-0008-GOAL` | Historical conditional oracle only under GRS-069; no current writer: Append `scheduled->running` with a non-empty task delta and artifact hashes; second identical fingerprint includes repeat count/marker and remains visible. | Reject disallowed state pair, empty task delta, repeat>=2 without marker, marker with repeat<2, stale status_before, or use of progressed to claim blocked/completed. |
| `EA-UND-0009-GOAL` | Historical conditional only under GRS-206/SP-432/CV-425; no current writer.  Record a validated verification or completion receipt with complete child/WorkNode refs and passing outputs; state remains unchanged. | Reject missing receipt, invalid certifier enum, certified decision with failed output, exception without approval, incomplete declared dependency receipts, or treating receipt-recorded as Goal completion. |
| `EA-UND-0010-GOAL` | Historical conditional oracle only under GRS-070; no current writer: Replan running Goal for scope reduction, decide every affected child, preserve only revalidated evidence, and commit `running` at the new revision. | Reject new revision mismatch, missing/extra child decision, unknown interruption/action, stale evidence, terminal/limit source, or child steering without referenced disposition. |
| `EA-UND-0011-GOAL` | Historical conditional oracle only under GRS-062; no current writer: Schedule a created Goal with `dispatch`, due eligibility, queue, budget snapshot, writer storage, current permission, and resolved recovery truth. | Reject dispatch without queue/due time/admission evidence, unknown priority/reason/action, stale CAS, viewer/blocked storage, unknown recovery, or scheduling a terminal Goal. |
| `EA-UND-0012-GOAL` | Historical conditional oracle only under GRS-071; no current writer: Stop a running Goal at a validated safe point after durable child/tool settlement, with `resumable=true`; projection is fenced `stopped`. | Reject resumable without safe point, before-mutation with settlements, unsettled after-mutation as resumable, unknown stop reason/boundary, or treating stop as cancellation/completion. |
| `EA-UND-0013-GOAL` | Historical conditional only under GRS-207/SP-433/CV-426; no current writer.  Record a permission check `blocked/approval_required` by output/log refs and block evidence; state is preserved pending named block event. | Reject embedded tool output/secret, failed/unknown without log, approval-required without evidence, deny+passed, unknown check enum, or direct state mutation. |
| `EA-UND-0014-GOAL` | Apply one exact scope delta with previous/new revision relation, mark affected child stale, and fence dispatch pending replan. | Reject zero deltas, revision mismatch, child in active and stale sets, malformed delta branch, update during verifying/terminal, or implicit child re-steer. |
| `EA-UND-0015-GOAL` | Historical conditional oracle only under GRS-072; no current writer: Record passed verification with cycle ID, verifier, closures, no findings/risks; projection is `verifying` and still awaits completion event. | Reject no cycle ID, passed with findings/risks, failed without finding, blocked without risk/block evidence, third repeated strong failure without adjudicator, or implicit completion. |
| `EA-UND-0016-GOAL` | Block a running GoalRun with validated block receipt, preserved work, exact scope and owner-valid action set; projection becomes `blocked`. | Reject missing receipt, empty actions, invalid recovery action, preserved mutation omitted, blocked update with no new evidence, or block from terminal/stopped run. |
| `EA-UND-0017-GOAL` | Cancel a running mutated GoalRun after durable settlement/rollback evidence; projection becomes terminal `cancelled`. | Reject activation-aborted with mutation, false mutation with refs, true mutation without settlement, terminal source, or settlement self-report without referenced record. |
| `EA-UND-0018-GOAL` | From `verifying`, validate certification receipt, complete WorkNode receipts, passing/waived validators, empty risks, and commit `certified`. | Reject worker/projection claim, missing receipt, incomplete WorkNode refs, certified with risks, exception without risk+approval, failed validator, or wrong source state. |
| `EA-UND-0019-GOAL` | Replan failed-verification run to a distinct WorkGraph, increment generation, disposition every affected node, and commit `repairing`. | Reject same graph refs, skipped generation, unpaired affected node, unknown disposition/action, ready/terminal source, or WorkNode dispatch from this event itself. |
| `EA-UND-0020-GOAL` | At `start_event_pending`, validate activation receipt and exact accepted active requests, append once, then atomically expose `active/running`. Alias `GoalRunStarted` normalizes with evidence. | Reject partial/mixed required set, mutation requests under read-only mode, missing authority/identity/budget/storage proof, `BuildStarted`, duplicate with different digest, or any pre-append dispatch/charge. |
| `EA-UND-0021-GOAL` | Stop a running GoalRun with settled children and validated safe point; projection becomes fenced resumable `stopped`. | Reject resumable without safe point/current admission evidence, unsettled child work, unknown reason, terminal source, or silent resume without new valid replan revision. |

##### 10. Common failure, degraded, unknown, and authority behavior

The following outcomes apply to every row and are acceptance requirements, not implementation suggestions. They are carried into the same named non-generated `Plans/Goal_Runtime_System.md` owner oracle subsection and `Plans/Automated_Testing_System.md` consumer anchor as Section 9. They remain `NON_EXECUTABLE_UNDER_THIS_TRANSACTION` except for clauses demonstrably exercised by an unchanged pre-existing check run read-only after materialization:

| Condition | Exact outcome |
| --- | --- |
| Wrong/missing row schema ID, wrong event const, extra property, null in non-null field, unknown enum, malformed conditional branch | Reject validation; append nothing. |
| Outer/inner project, account, actor, correlation, causation, event type, schema, run, or optional thread join conflict | Reject `identity_mismatch`; append nothing. |
| Missing foreign ref or referenced record fails its owner schema/currentness check | Reject `unresolved_reference`; append nothing. |
| Stale `expected_goal_revision` | Return `revision_conflict`; append and projection unchanged. |
| Duplicate same identity/digest | Return original durable result; no second append/transition/side effect. |
| Duplicate same identity/different digest | Return `idempotency_conflict`; append and projection unchanged. |
| Dedupe proof unavailable | Return `dedupe_unavailable`; append nothing, schedule nothing, certify nothing. |
| Unknown event/schema/version or unsupported EventRecord reader | Quarantine/refuse live projection without checkpoint advance; no best-effort history. |
| Raw or unhandled secret | Reject before append; no redaction transform is used to legitimize the write. |
| Illegal lifecycle edge or terminal-state mutation | Reject `illegal_transition`; append nothing. |
| Storage `viewer` | Frozen historical read only at one proven high-water mark; no producer, scheduler, projector writer, receipt writer, permission action, provider call, or durable/external mutation. |
| Storage/root/integrity/recovery truth unknown | Goal/GoalRun is blocked or remains unknown; no mutation/certification. A disposable survivor projection may be `degraded` only with explicit recovery provenance and never as receipt authority. |
| Permission denial/approval required | Named `goal.blocked`/`goal_run.blocked`, exact permission evidence and actions; never failed or complete; approval cannot widen a Storage/FileSafe block. |
| Verifier unavailable | Lightweight may degrade with receipt/evidence; standard only if no mutation/required check affected; strong blocks. Never silently certifies. |
| Unknown consequential choice outside `EA-DEV-K37-001` | Record `SAME_CLASS_BLOCKER` and stop before choosing. |

State replay must be deterministic: applying the same admitted event sequence from the same checkpoint yields byte-equivalent disposable Goal and GoalRun projections. A projector advances its checkpoint only after all events through that sequence validate and apply atomically. Quarantined or failed rows stop advancement at the preceding valid event.

##### Materialization nonclaims

This owner repair does not create or execute fixtures, oracle artifacts, checker changes, generators, shards, gates, runtime, or certification. Schema-decidable closure is static contract materialization only; no behavioral oracle is claimed passed. Retention assignment remains Storage-owned rather than Goal semantic ownership. Under owner-complete and materialized `EA-DEV-K37-002`, all 21 Goal and GoalRun registry rows carry exactly one approved closed structured `retention_policy_ref` with exactly `registry_schema_id`, `policy_id`, and `policy_version`, resolving to exactly one current Storage catalog record. A missing, unresolved, multiply resolved, stale-version, or unknown ref rejects; no event-name or prefix inference, default, or fallback supplies an assignment. Exact row-specific assignments remain authoritative in the live registry and Storage owner surfaces and are not duplicated or re-owned here.

## 4. Integration Surfaces

- Assistant Chat consumes Goal Runtime for visible activation, status, task tracker, pause/resume/stop/clear/update controls, evidence/activity display, and completion reports.
- Final GUI consumes ordinary model/Persona selection and GRS-055 Activity/Detail. Worker and verifier/adjudicator Goal model selectors remain retired by GRS-049; no Settings placement or app scope restores them.
- Planning Ledger and Plan Document systems provide source-lineage and PlanUnit contracts for ledger-to-Plans goals.
- Plan_To_Node_Compilation owns the accepted compiler boundary and prevents PlanUnit indexing from creating NodeSeed/WorkNode artifacts; the plan_graph_build Goal template is retired by DL-478.
- Permissions_System resolves global approval policy; Goal Runtime invokes approval for high-risk goal actions.
- Runtime_Artifacts_Panel and storage owners consume Goal Runtime evidence and receipt identities for browsing, retention, and redaction.
- Models_System and Multi-Account own concrete requested/effective model and account resolution for Goal runs under GRS-049; provider-specific docs may contribute existing provider capability/model discovery surfaces. Goal-owned roles and tier mappings are retired by DL-478.

## 5. Validation And Acceptance

Goal Runtime implementation is acceptable only when:

- all Goal Runtime PlanUnits include `gui_related: true|false`;
- invisible internal goals and visible Assistant Chat goals share one lifecycle/state model;
- every goal produces a completion, degraded, stopped, or blocked receipt;
- completion evidence follows GRS-050 and raw logs are capped/redacted;
- seal-phase governance validation uses the complete GRS-021 validator suite before accepting the sealed Goal Runtime packet;
- WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, and final node queues are absent from Goal Runtime plan/index/governance phases; runtime PlanCompile and Executor may materialize runtime artifacts only through their owning compiler and intake contracts.

## 6. Plan-To-Node Readiness

Current readiness from Plans/.plan_index remains index-only. Goal Runtime PlanUnits expose runtime contracts, risk, validation surfaces, dependencies, and `gui_related` metadata for compiler analysis. They do not create executable build tasks during documentation, index generation, or governance repair.

Node-readiness depends on `Plans/Plan_To_Node_Compilation.md` for compiler completeness and on Executor/Goal Runtime receipts for runtime certification. Index generation still reports that no NodeSeeds, WorkNodes, executable queues, final node manifests, production build tasks, or final node queues were created by the index phase.

## 7. Deferred, Retired, Compatibility, And Non-Goals

Deferred:

- exact legacy Chain Wizard compatibility flow after native Goal Mode exists;
- final visual styling, iconography, and exact layout for Goal chip/status/task drawer;
- no Goal-owned provider/default model-role tier mapping: those maps are retired by GRS-049; Models/Multi-Account own run selection and an explicitly configured Review remains workflow-owned.

Retired or non-goal:

- old prompt-packet/D2 workflow as product foundation;
- a bootstrapped PM Goal Mode implementation for current bootstrap work;
- treating Goal Mode as only a prompt loop or planning-doc transfer tool;
- creating WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks in this compile;
- updating Spec Lock, generated shards, evidence bundles, plan_graph, or auto_decisions during the pre-seal compile phase.

Compatibility:

- current Chain Wizard docs are incomplete legacy/source-lineage context for this feature;
- Codex and competitor references are source-lineage/research inputs only.

## 8. Source Lineage And Governance

Primary source lineage:

- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/records/design_atoms.jsonl`
- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/records/decisions.jsonl`
- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/records/questions.jsonl`
- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/records/corrections.jsonl`
- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/state/current.json`
- `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/state/open_items.json`

Owner adjudication:

- `Plans/Goal_Runtime_System.md` owns runtime/control-plane behavior and evidence/completion policy.
- `Plans/assistant-chat-design.md` owns chat-facing Goal UI and thread behavior.
- `Plans/FinalGUISpec.md` owns Settings GUI placement for model selectors.
- `Plans/Planning_Ledger_System.md`, `Plans/Plan_Document_System.md`, and `Plans/Plan_To_Node_Compilation.md` remain owners for ledger, PlanUnit, and node-readiness mechanics.

The pre-seal compile phase leaves live Plans and `Plans/.plan_index/**` changes at `pending_seal` until an explicit governance seal. This Goal Runtime ledger has since been sealed through that separate governance phase; future ordinary ledger writing, plan drafting, PlanUnit indexing, and pre-seal compile work still must not touch generated governance artifacts.

## Ledger Compile Addendum - pldg-20260616-002

### GRS-026 - Orchestrator GoalRun Runtime Envelope

```yaml
plan_unit_id: GRS-026
unit_type: requirement
status: retired
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  RETIRED BY DL-478 (Jared, 2026-11-12, "Sweep and retire all") -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The GoalRun build envelope and its child-work, verification, repair, and certification flow are retired. The old text below is retained for lineage only.
  Goal Runtime is the durable objective, authority, child-work, evidence, repair, and certification envelope for Orchestrator GoalRuns. It governs GoalRun phase, scope, write authority, child goals and SubagentWaves, evidence expectations, completion criteria, replan events, blockers, receipts, and final certification while Orchestrator owns user-visible projections and Executor owns scheduler truth. The lifecycle sequence preserves GoalRun → WorkGraph → WorkNode execution → VerificationCycle → repair loop → receipt → certification without changing Executor dispatch ownership. Replan records preserve affected WorkNodes, cancelled or re-steered child work, remaining valid evidence, new revision, and next action without replacing the existing Goal Replan Event owner policy. GoalRun write authority consumes write_mode values read_only, proposal_only, patch_only, isolated_worktree, leased_writer, and parent_writer through Permissions and Worktree owners rather than re-owning permission enforcement.
gui_related: false
gui_classification_reason: Runtime authority, state, receipts, and certification behavior are orchestration/control-plane behavior, not visual presentation.
depends_on: [GRS-002, GRS-005, GRS-012, GRS-016, GRS-017, OP-020, EP-097]
unblocks: [OP-022, OSI-428, EP-098, CV-288]
acceptance_criteria:
  - No product work or acceptance obligation is compiled from this retired unit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260616-002-orchestrator-goal-runtime-flow
risk_class: orchestrator_runtime_authority_drift
reasoning_tier: high
context_scope: orchestrator_goal_runtime
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Orchestrator_Page.md, Plans/Executor_Protocol.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md]
node_compile_hint: {mode: orchestrator_goal_runtime_envelope, create_worknodes: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0002
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0003
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0006
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0008
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0009
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0011
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0013
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0021
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0022
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0036
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0039
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0040
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0047
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0048
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0089
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0095
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0001
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0006
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0007
preserved_exact_tokens:
  - "Goal Runtime"
  - "Orchestrator"
  - "GoalRun"
  - "WorkGraph"
  - "WorkNode"
  - "SubagentWave"
  - "GoalCompletionReceipt"
  - "Completion requires receipt-backed certification"
  - "isolated_worktree"
  - "GoalRun → WorkGraph → WorkNode execution → VerificationCycle → repair loop → receipt → certification"
  - "affected WorkNodes"
  - "cancelled"
  - "re-steered"
  - "remaining valid evidence"
  - "new revision"
  - "next action"
negative_constraints:
  - Do not make Goal Runtime replace Orchestrator UI/projections or Executor scheduler truth.
  - Do not dispatch graph nodes directly from Goal Runtime when Executor scheduling truth exists.
  - Do not mark tasks or goals complete only because a worker reports success.
owner_hints: [Plans/Goal_Runtime_System.md, Plans/Orchestrator_Page.md, Plans/Executor_Protocol.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md]
```

### GRS-027 - Verification Repair Loop And Certification Policy

```yaml
plan_unit_id: GRS-027
unit_type: requirement
status: superseded
owner_doc: Plans/Goal_Runtime_System.md
superseded_by: GRS-053
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The Goal-owned verification and repair loop with a mandatory certifier role cast is retired from Goal Runtime; custody moves to the Orchestrator and Executor owners, which keep the VerificationCycle, receipt, and repair-strategy semantics under their own contracts. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by GRS-053.
  Orchestrator GoalRuns treat execution success as provisional. VerificationCycle failures create typed VerificationFinding records, findings, and DefectBundles, repair WorkNodes or repair subgoals run under bounded authority, and verification reruns against the affected target plus regression scope until zero findings remain or a true blocker or authority boundary is reached. Runtime policy consumes the contract-owned VerificationCycle example shape with verification_cycle_id, target_ref, attempt, status failed | passed | blocked, findings, defect_signatures, finding type, failing check, affected artifact/path/span, root_cause_key, repeated_signature_count, prior repair strategies, repair_strategy, and next_required_action without re-owning the schema. VerificationReceipt records verifier identity, findings, defect signatures, passed/failed/skipped validator outputs, repair-cycle refs, and regression checks. WorkNodeReceipt records executor identity, input refs, output refs, changed artifacts, validators run, evidence refs, and unresolved risks. GoalCompletionReceipt records child receipts, WorkNode receipts, changed artifacts, validator outcomes, authority checks, and final certifier decision. Repair strategy values include patch, replan, split_node, merge_node, widen_context, rollback, escalate_capability_lane, assign_specialist_subagents, manual_decision, and authority_blocked. Acceptance checks require acceptance criteria, live evidence, tests, diffs, validator outputs, canonical evidence, source evidence, process evidence, and governance evidence. Controller, planner, executor, reviewer, verifier, adjudicator, certifier, root_cause, and replan roles remain distinct when verifying or certifying repair loops. Validator failure, verifier unavailable, and repair budget exhaustion produce blocked or degraded outcomes rather than certified complete. Two consecutive failed verification cycles with the same defect signature force strategy adjustment, and the third failed cycle escalates to a high-end adjudicator or root_cause replan.
gui_related: false
gui_classification_reason: Verification, repair, receipts, and certification policy are runtime/governance behavior, not GUI implementation.
depends_on: [GRS-010, GRS-012, GRS-013, GRS-014, GRS-019]
unblocks: [OP-022, EP-098, CV-288, RAP-027]
acceptance_criteria:
  - A failed VerificationCycle cannot become a done-with-issues completion state.
  - Verification reruns after every repair before a WorkNode, child goal, or GoalRun is certified.
  - Runtime verification policy consumes the contract-owned VerificationCycle example shape, preserving attempt, failed | passed | blocked, typed VerificationFinding details, finding type, failing check, affected artifact/path/span, root_cause_key, repeated_signature_count, prior repair strategies, next_required_action, and defect_signatures without re-owning schema.
  - Repeated defect signatures trigger strategy adjustment after two consecutive failed verification cycles and high-end adjudication/root_cause replan on the third failed cycle.
  - VerificationReceipt, WorkNodeReceipt, and GoalCompletionReceipt preserve verifier/executor/certifier identity, changed artifacts, validator outcomes, evidence refs, unresolved risks, authority checks, and repair-cycle refs.
  - Repair strategy and evidence taxonomy values remain explicit rather than compressed into generic retry language.
  - Cost controls may reduce exploratory fanout but cannot disable required verification, receipts, independent review, or certification gates.
  - Validator failure, verifier unavailable, and repair budget exhaustion cannot be certified complete as normal success.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal Runtime verification-loop tests
risk_class: false_completion
reasoning_tier: high
context_scope: orchestrator_verification_repair
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Executor_Protocol.md, Plans/Runtime_Artifacts_Panel.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md]
node_compile_hint: {mode: verification_repair_loop_policy, create_worknodes: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0019
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0020
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0021
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0022
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0035
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0036
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0038
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0043
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0044
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0045
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0046
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0049
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0050
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0051
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0052
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0053
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0054
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0055
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0065
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0066
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0067
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0090
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0092
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0094
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0100
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0008
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0024
preserved_exact_tokens:
  - "verify again"
  - "keep doing that flow until it stops finding issues"
  - "zero findings remain"
  - "VerificationReceipt"
  - "WorkNodeReceipt"
  - "GoalCompletionReceipt"
  - "passed/failed/skipped"
  - "repair-cycle refs"
  - "regression checks"
  - "executor identity"
  - "input refs"
  - "output refs"
  - "changed artifacts"
  - "validators run"
  - "evidence refs"
  - "unresolved risks"
  - "validator outcomes"
  - "authority checks"
  - "final certifier decision"
  - "VerificationFinding"
  - "DefectBundle"
  - "RepairWorkNode"
  - "finding type"
  - "failing check"
  - "affected artifact/path/span"
  - "root_cause_key"
  - "prior repair strategies"
  - "defect signature"
  - "two consecutive failed verification cycles"
  - "two repeats"
  - "third failed cycle"
  - "high-end adjudicator"
  - "root_cause"
  - "patch"
  - "replan"
  - "split_node"
  - "merge_node"
  - "widen_context"
  - "rollback"
  - "escalate_capability_lane"
  - "assign_specialist_subagents"
  - "manual_decision"
  - "authority_blocked"
  - "attempt"
  - "failed | passed | blocked"
  - "defect_signatures"
  - "controller"
  - "planner"
  - "reviewer"
  - "validator failure"
  - "verifier unavailable"
  - "budget exhaustion"
  - "blocked"
  - "degraded"
  - "certified complete"
negative_constraints:
  - Do not allow a failed verification to become a done-with-issues state.
  - Do not reduce audit/verification strictness to save cost.
  - Do not keep applying the same low-end patch indefinitely.
owner_hints: [Plans/Goal_Runtime_System.md, Plans/Executor_Protocol.md, Plans/Runtime_Artifacts_Panel.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md, Plans/Progression_Gates.md]
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### GRS-028 - Planning Wizard Approval To PlanCompile Boundary

```yaml
plan_unit_id: GRS-028
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Future native Planning Wizard approval may emit a PlanApproved event that invisibly starts native PlanCompile, creates a PlanCompileRun, and projects progress in Orchestrator only after a later enablement PlanUnit accepts that runtime launch. Until then, current bootstrap and design_only v1 PlanCompile records remain design-only and disabled; this disabled boundary does not disable the finished-product native_runtime branch once runtime_enablement_ref and runtime_policy_snapshot_ref exist. Planning Wizard, Plan Compiler supervision, PRD Builder structured conversion, and ledger-to-Plans conversion use Overseer Model semantics, while Auditor Model owns the Auditor audit-to-repair verification loop that repeats audit, bounded repair, and re-audit until completion is certified or a critical block or authority boundary stops the loop.
  Future native launch remains invisible to the user only after explicit enablement, and new records, prompts, and plan updates must use Planning Wizard terminology. Do not introduce new references or meta-comments using retired Chain Wizard or Plan Wizard names as active terminology.
gui_related: false
gui_classification_reason: Trigger and model-role boundary are runtime behavior; Orchestrator owns visible projection.
depends_on: [GRS-002, PNC-010, MS-110]
unblocks: [OP-023, F3-396]
acceptance_criteria:
  - Current bootstrap and design_only v1 PlanCompile launch remains disabled until explicit enablement.
  - Planning Wizard approval is the future trigger source, not this compile's runtime action.
  - Overseer and Auditor model roles are consumed from Models_System.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future Goal Runtime PlanApproved integration review
risk_class: premature_runtime_launch
reasoning_tier: high
context_scope: planning_wizard_plancompile_trigger
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Plan_To_Node_Compilation.md, Plans/Models_System.md, Plans/Orchestrator_Page.md]
node_compile_hint: {mode: future_planning_wizard_plancompile_trigger, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0008
  - pldg-20260617-001-plans-to-code-handoff:atom-0009
  - pldg-20260617-001-plans-to-code-handoff:atom-0020
  - pldg-20260617-001-plans-to-code-handoff:atom-0022
  - pldg-20260617-001-plans-to-code-handoff:dec-0004
  - pldg-20260617-001-plans-to-code-handoff:dec-0008
  - pldg-20260617-001-plans-to-code-handoff:dec-0028
preserved_exact_tokens:
  - "Planning Wizard"
  - "Plan Wizard"
  - "PlanApproved event"
  - "PlanCompileRun"
  - "invisible to the user"
  - "Overseer Model"
  - "Auditor Model"
  - "Auditor audit-to-repair loop"
  - "critical block"
  - "Do not introduce new references or meta-comments using the old Chain Wizard name."
negative_constraints:
  - Do not enable this automatic launch yet.
  - Do not introduce new references using retired Chain Wizard or Plan Wizard names as active terminology.
  - Do not introduce new references or meta-comments using the old Chain Wizard name.
compatibility_only_notes:
  - Pre-rename Plan Wizard tokens may remain in source_lineage, preserved_exact_tokens, historical migration notes, and compatibility aliases only.
stale_retired_dispositions:
  - Plan Wizard is retired as active product/runtime/compile terminology; current prose, PlanUnits, commands, events, prompts, and index rows use Planning Wizard.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Orchestrator_Page.md
```

### GRS-029 - Hands-Off Autonomy And HITL Boundary

```yaml
plan_unit_id: GRS-029
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Plans-to-code execution defaults to hands-off autonomy. User escalation is last-resort for critical authority blockers: missing credentials or secrets, billing/payment/legal/license acceptance, unsafe destructive operation, irreversible external side effect, unrecoverable environment failure, true product decision with no inferable answer, or security-sensitive approval. HITL is an explicit setting or mode that can add configured package, seam, or critical checkpoints without becoming required for correctness. Default runtime repair routes ordinary uncertainty through Auditor, Overseer, graph/work/model/source-control/test-harness repair, and high-effort repair before asking the user.
  Configured checkpoints are HITL-only additions, while default escalation remains limited to credentials/secrets, billing/payment/legal/license acceptance, unsafe destructive operation, irreversible external side effect, and security-sensitive approval. Internal repair escalation uses Overseer review and High-Effort Worker routing before user escalation when evidence permits.
gui_related: false
gui_classification_reason: Autonomy, HITL, and escalation policy are runtime/permission behavior.
depends_on: [GRS-053, PS-116, HITL-036]
unblocks: [EP-102, GRS-030, OP-024]
acceptance_criteria:
  - Default mode is hands-off with critical-only user escalation.
  - HITL checkpoints are explicit opt-in behavior, not required correctness gates.
  - Ordinary row-level uncertainty is resolved internally when evidence allows.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future autonomy and HITL mode review
risk_class: unnecessary_user_escalation
reasoning_tier: high
context_scope: plans_to_code_autonomy
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Permissions_System.md, Plans/human-in-the-loop.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: autonomy_hitl_policy, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0044
  - pldg-20260617-001-plans-to-code-handoff:atom-0045
  - pldg-20260617-001-plans-to-code-handoff:atom-0046
  - pldg-20260617-001-plans-to-code-handoff:dec-0019
  - pldg-20260617-001-plans-to-code-handoff:dec-0020
  - pldg-20260617-001-plans-to-code-handoff:corr-0009
preserved_exact_tokens:
  - "HITL"
  - "hands-off"
  - "critical authority blockers"
  - "configured checkpoints"
  - "Overseer review"
  - "High-Effort Worker"
  - "credentials/secrets"
  - "billing/payment/legal/license"
  - "unsafe destructive operation"
  - "irreversible external side effect"
  - "security-sensitive approval"
negative_constraints:
  - Do not ask the user for ordinary row-level uncertainty in default mode.
  - Do not route default failures to user decision before Overseer/Auditor/internal repair paths are exhausted.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Permissions_System.md
  - Plans/Executor_Protocol.md
```

### GRS-030 - Plans-To-Code Goal Completion Certification

```yaml
plan_unit_id: GRS-030
unit_type: requirement
status: retired
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  RETIRED BY DL-478 (Jared, 2026-11-12, "Sweep and retire all") -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The Goal-owned plans-to-code certification receipt is retired with the GoalRun build flow. The old text below is retained for lineage only.
  Plans-to-code completion requires a GoalCompletionReceipt. Code complete means all WorkNodes are terminal with valid receipts, all required automated tests passed or are explicitly dispositioned, all source-control receipts are valid, rollback and safe-point requirements are satisfied, Auditor passed, no active blockers remain, no stale Plan/WorkGraph/currentness mismatch remains, final source state is clean or intentionally preserved, and final summary/evidence is written. GoalCompletionReceipt fields include rollback_requirements_satisfied, safe_point_requirements_satisfied, no_stale_plan_workgraph_currentness_mismatch, final_source_state, final_summary_ref, child_receipt_refs, worknode_receipt_refs, changed_artifact_refs, validator_outcomes, authority_check_refs, source_control_receipt_refs, test_receipt_refs, model_resolution_receipt_refs, unresolved_risks, and evidence_layers. Worker says done is insufficient; completion must preserve source evidence, canonical Plan evidence, process evidence, governance evidence, test evidence, source-control evidence, and completion receipts as separate truth layers.
  GoalCompletionReceipt certification requires the exact code-complete evidence that all WorkNodes terminal, all automated tests passed or were dispositioned, and no active blockers remain. Plans to code completion is an artifact-backed handoff where Auditor verifies before final certification.
gui_related: false
gui_classification_reason: Completion certification and evidence truth-layer policy are runtime/governance behavior.
depends_on: [GRS-027, GRS-029, EP-103, ATS-004]
unblocks: [RAP-029, CV-289, OP-024]
acceptance_criteria:
  - No product work or acceptance obligation is compiled from this retired unit.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: false_completion
reasoning_tier: high
context_scope: plans_to_code_completion
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Executor_Protocol.md, Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: goal_completion_certification, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0043
  - pldg-20260617-001-plans-to-code-handoff:atom-0055
  - pldg-20260617-001-plans-to-code-handoff:atom-0060
  - pldg-20260617-001-plans-to-code-handoff:dec-0018
  - pldg-20260617-001-plans-to-code-handoff:dec-0023
preserved_exact_tokens:
  - "GoalCompletionReceipt"
  - "code complete"
  - "all WorkNodes terminal"
  - "all automated tests passed"
  - "no active blockers"
  - "source evidence"
  - "canonical evidence"
  - "process evidence"
  - "governance evidence"
  - "test evidence"
  - "source-control evidence"
  - "Plans to code completion"
  - "artifact-backed handoff"
  - "Auditor verifies"
  - "final certification"
negative_constraints:
  - Do not accept worker says done as code completion.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Executor_Protocol.md
  - Plans/Project_Output_Artifacts.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Models_System.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Project_Output_Artifacts.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### GRS-031 - Approve And Build Launch, Parallel Enforcement, And Atomic Activation

```yaml
plan_unit_id: GRS-031
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Approve And Build first validates a compare-and-swap approval boundary over the PlanningRun revision, topic map version, immutable pack identity, pack version, pack hash, project-context snapshot hash, PlanUnit index hash, acceptance-unit index hash, testing policy hash, and final audit/closure hash shown in final review. It then atomically writes the immutable pack, approval_cas_receipt, user approval receipt, and PlanApproved transactional-outbox event so approval cannot be committed without a recoverable downstream trigger. PlanApproved uses a deterministic idempotency key derived from project_id, pack_id, pack version, pack hash, and approval CAS inputs; duplicate delivery returns the existing PlanCompileRun rather than creating another run. In the finished-product native runtime contract, ordinary Approve And Build flow immediately creates or resumes exactly one PlanCompileRun and returns its identity synchronously before projection reconciliation; optional HITL checkpoints are policy exceptions, not the default. During the current bootstrap ledger-to-Plans lane, this remains product-runtime canon and does not launch PlanCompile. For broad stages the controller computes a bounded worklist and mandatory minimum parallel assignments, launches read-only subagents, records assignment and completion receipts, and rejects certification when required parallel work is absent. A required broad stage may reduce scope or block with a typed runtime-capability
  error, but it may not silently substitute one broad agent for mandatory parallel analysis or review. Activation requires all required active-scope WorkNodeRequests to be accepted together; optional work must be explicitly excluded or deferred before activation, and a mixed result cannot silently start a partial build. Orchestrator may show launch and provisioning progress before activation, but it marks the build running and exposes runnable WorkNodes only after the atomic activation commit and durable start receipt. Activation persists activation_pending, records_materialized, entrypoints_queued, start_event_pending, active, and cancelled_before_mutation
  states; retries resume idempotently, duplicate commands return the existing PlanCompileRun, and cancellation routes according to whether mutation began. Planning Wizard workflow and Auditor own AuditCycle, AuditFinding, RepairAttempt, AuditClosure, and CertificationReceipt records rather than Goal Runtime (DL-472, DL-478). The final audit controller must launch multiple bounded read-only specialist agents in parallel for distinct defect families, persist assignments and results, reduce findings, run bounded repairs, and re-audit until all findings are durably closed or a true typed blocker remains. A small plan takes the one pass of Plans/Planning_Wizard.md#PWIZ-028 instead. Audit and repair subagents inspect, classify, compare, and propose; the Planning Run controller or assigned canonical artifact owner performs serialized writes, updates closures, and issues certification. Classify gaps as auto_resolvable, safe_default_with_assumption, defer_to_plan_compile, defer_to_worknode_system, requires_user_policy_decision,
  requires_user_risk_acceptance, requires_external_credential, or true infrastructure/runtime blocker.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- Approve And Build records an approval CAS receipt and fails closed when final-review currentness inputs drift.
- The PlanCompileRun identity is created or returned synchronously; projection identity reconciliation cannot be the source of run identity truth.
- "The final audit of a plan with eleven requirements launches its specialist agents in parallel. A plan with ten has the one pass of Plans/Planning_Wizard.md#PWIZ-028. Wrong: the approval of the small plan is refused, because no specialist reports exist."
- "`cmd.runtime.approve` consumes canonical approval/currentness inputs, records UICommandResponse and approval/dispatch receipt refs, and emits only canonical runtime events or explicit receipts, never `runtime.command_applied`."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Orchestrator_Page.md
- Plans/human-in-the-loop.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0104
- pldg-20260618-001-prd-planning-wizard:atom-0105
- pldg-20260618-001-prd-planning-wizard:atom-0106
- pldg-20260618-001-prd-planning-wizard:atom-0114
- pldg-20260618-001-prd-planning-wizard:atom-0115
- pldg-20260618-001-prd-planning-wizard:atom-0120
- pldg-20260618-001-prd-planning-wizard:atom-0125
- pldg-20260618-001-prd-planning-wizard:atom-0126
- pldg-20260618-001-prd-planning-wizard:atom-0127
- pldg-20260618-001-prd-planning-wizard:atom-0130
- pldg-20260618-001-prd-planning-wizard:atom-0133
- pldg-20260618-001-prd-planning-wizard:atom-0135
- pldg-20260618-001-prd-planning-wizard:atom-0143
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
source_atom_ids:
- atom-0104
- atom-0105
- atom-0106
- atom-0114
- atom-0115
- atom-0120
- atom-0125
- atom-0126
- atom-0127
- atom-0130
- atom-0133
- atom-0135
- atom-0143
decision_refs:
- dec-0021
- dec-0023
- dec-0025
- dec-0026
correction_refs:
- corr-0008
- corr-0009
preserved_exact_tokens:
- PlanApproved
- approval_cas_receipt
- idempotency_key
- project_id
- pack_hash
- PlanningRun revision
- topic map version
- project-context snapshot hash
- automatic_after_approval
- PlanCompileRun
- minimum_parallel_assignments
- assignment receipt
- completion receipt
- parallelism_required
- runtime-capability blocker
- all required active-scope
- mixed
- activation commit
- running
- activation_pending
- records_materialized
- entrypoints_queued
- cancelled_before_mutation
- AuditCycle
- AuditFinding
- RepairAttempt
- AuditClosure
- CertificationReceipt
- multiple bounded read-only specialist agents in parallel
- durably closed
- sole writer
- serialized writes
- auto_resolvable
- safe_default_with_assumption
- requires_user_risk_acceptance
negative_constraints:
- Do not require a redundant ordinary Start Build confirmation after Approve And Build.
- Do not approve stale final-review inputs or defer PlanCompileRun identity creation to projection reconciliation.
- Do not accept agent self-report as proof that required parallel subagents were used.
- Do not silently degrade a mandatory parallel stage to one agent.
- Do not start a partially accepted required WorkGraph.
- Do not make superseded experimental pipeline artifacts part of the product audit architecture.
- Do not certify a broad final audit performed by one agent when parallel specialist review is required.
- Do not allow parallel repair subagents to race canonical Plan writes.
owner_hints:
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Orchestrator_Page.md
- Plans/human-in-the-loop.md
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### GRS-033 - P1-AGENT-FOCUS-WATCHDOG

```yaml
plan_unit_id: GRS-033
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P1-AGENT-FOCUS-WATCHDOG (P1) is compiled as canonical Puppet Master intent for Agent focus/progress watchdog for
  GUI: Add AgentProgressHeartbeat event and Focus/Attention state for GoalRuns and terminal-bound agents. The
  preserved PM gap/delta is: Need GUI-visible per-agent watchdog: last action, last terminal snapshot, expected next
  check, stalled state, and user steering. The observed external-repo signal remains source-lineage evidence: Warp
  issue list includes agent loses focus/stops work; Codex goal docs recommend compact progress reports with current
  checkpoint/verified/remains/blocked; Cline has repeating tasks/stuck thinking reports.
  Amended 2026-10-09 (DL-181): the next-check countdown, the manual snapshot trigger and the stalled state show on the
  agent's chat or run surface, never as controls inside the terminal
  (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`); in the terminal tab the agent shows only its driving
  row and mark (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-182`, `Plans/FinalGUISpec.md#F3-646`). The last
  terminal snapshot is an agent read: rendered text with its read state, never raw bytes or images (SMPFS-182).
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
- DL-181
unblocks: []
acceptance_criteria:
- Long-running shell command exposes next-check countdown and manual snapshot trigger.
- Agent stalled/no-heartbeat surfaces as attention_required without losing terminal session.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
- "Amended 2026-10-09 (DL-181): the countdown, snapshot trigger and stalled state render outside the terminal surface; a terminal snapshot is an SMPFS-182 agent read with a read state."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Long-running shell command exposes next-check countdown and manual snapshot trigger.
- Agent stalled/no-heartbeat surfaces as attention_required without losing terminal session.
risk_class: p1_agent_control_subagents_hardening
reasoning_tier: standard
context_scope: agent_control_subagents
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
node_compile_hint:
  mode: p1_agent_focus_watchdog
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0021
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0021
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0017/P1-AGENT-FOCUS-WATCHDOG@line=17
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0017/P1-AGENT-FOCUS-WATCHDOG
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_external_repo_action_backlog_2026-07-03.jsonl:17
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:833-1329
source_atom_ids:
- atom-0021
external_atom_id: extrepo-20260703-0017
source_row_id: P1-AGENT-FOCUS-WATCHDOG
priority: P1
finding_family: Agent focus/progress watchdog for GUI
source_repos:
- warpdotdev/warp
- cline/cline
- openai/codex
target_docs:
- Plans/Goal_Runtime_System.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
preserved_exact_tokens:
- extrepo-20260703-0017
- P1-AGENT-FOCUS-WATCHDOG
- P1
- Agent focus/progress watchdog for GUI
- warpdotdev/warp
- cline/cline
- openai/codex
negative_constraints:
- "Do not put watchdog controls such as a countdown or a snapshot trigger inside the terminal surface (DL-181)."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-181): watchdog controls live on the agent's chat or run surface, and terminal snapshots are SMPFS-182 agent reads."
observed_signal: Warp issue list includes agent loses focus/stops work; Codex goal docs recommend compact progress reports with current checkpoint/verified/remains/blocked; Cline has repeating tasks/stuck thinking reports.
pm_current_coverage: PM has Goal Runtime and closure registry concepts, but terminal/dev-loop progress integration can be stronger.
pm_gap_or_delta: 'Need GUI-visible per-agent watchdog: last action, last terminal snapshot, expected next check, stalled state, and user steering.'
proposal_or_recommendation: Add AgentProgressHeartbeat event and Focus/Attention state for GoalRuns and terminal-bound agents.
compile_disposition: create_new_planunit
```

### GRS-034 - P1-INTERRUPT-CANCEL-SETTLEMENT

```yaml
plan_unit_id: GRS-034
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P1-INTERRUPT-CANCEL-SETTLEMENT (P1) is compiled as canonical Puppet Master intent for User
  stop/interrupt halts active agent and tools safely: Imported external-repo finding extrepo-20260703-0028
  / P1-INTERRUPT-CANCEL-SETTLEMENT (P1). The preserved PM gap/delta is: Define cancellation propagation
  and settlement: provider stream, subprocess, MCP call, browser/device, child run; no conversion to
  success/failure; history interruption boundary. The observed external-repo signal remains source-lineage
  evidence: Agent Zero issue requests stop/interrupt for active chat/tool calls without container restart
  and with history preserved; OpenCode v2 includes sessions.interrupt and Effect interruption. App
  cancellation binds the real thread/Computer and same tool/child/session settlement owners; Stop before
  conversion fences all old-scope follow-on dispatch, without converting interruption into completion.
gui_related: true
gui_classification_reason: Target docs include GUI/UI command or user-visible surfaces; mixed work is conservatively GUI-related.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Stop active MCP call leaves partial/cancelled result
- Stop provider stream does not replay unfinished assistant/tool turn
- UI returns idle with preserved history
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Stop active MCP call leaves partial/cancelled result
- Stop provider stream does not replay unfinished assistant/tool turn
- UI returns idle with preserved history
risk_class: p1_mcp_tools_and_tool_settlement_hardening
reasoning_tier: standard
context_scope: mcp_tools_and_tool_settlement
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: p1_interrupt_cancel_settlement
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "pldg-20260703-001-feature-intake:atom-0032"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0032"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0028/P1-INTERRUPT-CANCEL-SETTLEMENT@line=28"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0028/P1-INTERRUPT-CANCEL-SETTLEMENT"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json"
  - "Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_second_pass_delta_backlog_2026-07-03.jsonl:8"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids:
- atom-0032
external_atom_id: extrepo-20260703-0028
source_row_id: P1-INTERRUPT-CANCEL-SETTLEMENT
priority: P1
finding_family: User stop/interrupt halts active agent and tools safely
source_repos:
- agent0ai/agent-zero
- anomalyco/opencode
target_docs:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/assistant-chat-design.md
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/assistant-chat-design.md
preserved_exact_tokens:
- extrepo-20260703-0028
- P1-INTERRUPT-CANCEL-SETTLEMENT
- P1
- User stop/interrupt halts active agent and tools safely
- agent0ai/agent-zero
- anomalyco/opencode
negative_constraints: []
observed_signal: Agent Zero issue requests stop/interrupt for active chat/tool calls without container restart and with history preserved; OpenCode v2 includes sessions.interrupt and Effect interruption.
pm_current_coverage: Tools has cancelled normalized outcome and terminal/session actions exist.
pm_gap_or_delta: 'Define cancellation propagation and settlement: provider stream, subprocess, MCP call, browser/device, child run; no conversion to success/failure; history interruption boundary.'
compile_disposition: create_new_planunit
```

### GRS-035 - P0-AGENT-CONTROL-PLANE-ENVELOPE

```yaml
plan_unit_id: GRS-035
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P0-AGENT-CONTROL-PLANE-ENVELOPE (P0) is compiled as canonical Puppet Master intent for Agent control / autonomy /
  effort / resource envelope: Define AgentControlEnvelope with autonomy_mode, write_surface, provider/model/effort
  policy, tool/MCP permission ceiling, context/token budgets, loop budgets, wall-clock budgets,
  terminal/browser/device authority, child-spawn policy, cancellation/steering semantics, progress heartbeat, and
  receipt refs. The preserved PM gap/delta is: Controls are strong but scattered. PM needs one runtime envelope every
  main agent, subagent, delegated thread, background goal, terminal-bound task, browser/device session, and provider
  attempt must carry. The observed external-repo signal remains source-lineage evidence: Repeated failures cluster
  around agents/subagents inheriting wrong model or reasoning effort, running in circles, spending uncontrolled
  budget, or continuing after transport/tool failure. OpenCode and Codex show model/effort propagation confusion;
  Cline and Agent Zero show loop/spend/resource failures; Warp/Codex show UI/runtime stall modes.
  Amended 2026-10-09 (DL-181): terminal authority in the envelope covers whether the agent may open its own terminals
  (they open as background tabs), type into them, read terminals through SMPFS-182's agent reads, and ask a human for
  a write grant on a terminal the human opened. It never carries a standing right to type into a human's terminal:
  that grant is per terminal session, held in memory only and never stored
  (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-182`), and a child never receives more terminal authority than
  its parent. Exact field values are the envelope schema's; the write-grant and attribution fields are
  `Plans/Contracts_V0.md#CV-362`'s.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
- DL-181
unblocks: []
acceptance_criteria:
- Every child run persists AgentControlEnvelope before first provider/tool call.
- GUI can show requested/effective autonomy, model, effort, budgets, and authority.
- A child/subagent cannot exceed parent ceiling even if model/tool output requests it.
- Completion receipts include envelope hash and final budget state.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
- "Amended 2026-10-09 (DL-181): no envelope, child or stored configuration carries a write grant to a human-opened terminal; terminal authority is checked before an agent opens, types into or reads a terminal."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Every child run persists AgentControlEnvelope before first provider/tool call.
- GUI can show requested/effective autonomy, model, effort, budgets, and authority.
- A child/subagent cannot exceed parent ceiling even if model/tool output requests it.
- Completion receipts include envelope hash and final budget state.
risk_class: p0_agent_control_subagents_hardening
reasoning_tier: high
context_scope: agent_control_subagents
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Models_System.md
- Plans/Executor_Protocol.md
- Plans/Tools.md
- Plans/FinalGUISpec.md
- Plans/storage-plan.md
node_compile_hint:
  mode: p0_agent_control_plane_envelope
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0059
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0059
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0055/P0-AGENT-CONTROL-PLANE-ENVELOPE@line=55
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0055/P0-AGENT-CONTROL-PLANE-ENVELOPE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:1
source_atom_ids:
- atom-0059
external_atom_id: extrepo-20260703-0055
source_row_id: P0-AGENT-CONTROL-PLANE-ENVELOPE
priority: P0
finding_family: Agent control / autonomy / effort / resource envelope
source_repos:
- OpenCode
- Cline
- Agent Zero
- Pi
- Codex
- Warp
target_docs:
- Plans/Goal_Runtime_System.md
- Plans/Models_System.md
- Plans/Executor_Protocol.md
- Plans/Tools.md
- Plans/FinalGUISpec.md
- Plans/storage-plan.md
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Models_System.md
- Plans/Executor_Protocol.md
- Plans/Tools.md
- Plans/FinalGUISpec.md
- Plans/storage-plan.md
preserved_exact_tokens:
- extrepo-20260703-0055
- P0-AGENT-CONTROL-PLANE-ENVELOPE
- P0
- Agent control / autonomy / effort / resource envelope
- OpenCode
- Cline
- Agent Zero
- Pi
- Codex
- Warp
negative_constraints:
- "Do not store an agent's terminal write grant in an AgentControlEnvelope or let a child inherit one (DL-181)."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-181): terminal authority is defined against SMPFS-182 and never includes a stored write grant to a human's terminal."
observed_signal: Repeated failures cluster around agents/subagents inheriting wrong model or reasoning effort, running in circles, spending uncontrolled budget, or continuing after transport/tool failure. OpenCode and Codex show model/effort propagation confusion; Cline and Agent Zero show loop/spend/resource failures; Warp/Codex show UI/runtime stall modes.
pm_gap_or_delta: Controls are strong but scattered. PM needs one runtime envelope every main agent, subagent, delegated thread, background goal, terminal-bound task, browser/device session, and provider attempt must carry.
proposal_or_recommendation: Define AgentControlEnvelope with autonomy_mode, write_surface, provider/model/effort policy, tool/MCP permission ceiling, context/token budgets, loop budgets, wall-clock budgets, terminal/browser/device authority, child-spawn policy, cancellation/steering semantics, progress heartbeat, and receipt refs.
compile_disposition: create_new_planunit
```

### GRS-036 - P0-SUBAGENT-EXECUTION-CONTRACT

```yaml
plan_unit_id: GRS-036
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P0-SUBAGENT-EXECUTION-CONTRACT (P0) is compiled as canonical Puppet Master intent for Subagent lifecycle, model/effort config, and result authority: Define SubagentExecutionContract and SubagentResultEnvelope. Child result is advisory unless marked allowed_to_write=false/true under parent policy; parent remains the only canonical writer where required. Include per-child model/effort settlement, context slice hash, tool ceiling, timeout, wait_agent/cancel semantics, and orphan reaper. The preserved PM gap/delta is: PM needs a single child execution lifecycle independent of prompt packets: spawn, admitted context, first event, heartbeat, partial result, await, cancellation, orphan reap, result settlement, and parent completion gating. The observed external-repo signal remains source-lineage evidence: Codex and OpenCode expose custom/subagent model and reasoning config gaps; Cline temporarily disabled/stabilized subagents in the SDK migration and has loop reports; Agent Zero release notes
  show child chats/parallel tools and non-destructive await timeouts.
  Amended 2026-10-29 (D8/D9; PM7): Live processes survive idle unload; after restart owner reconciliation marks vanished process work Lost and notifies its owning agent once without restarting a user-stopped thread.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- A child can use a different allowed model/effort only if settlement proves it.
- Parent cannot certify complete until all required child results are settled or explicitly waived.
- Orphan helpers/processes are reaped on session close/crash/restart.
- Subagent loops trip per-child and aggregate budgets.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- A child can use a different allowed model/effort only if settlement proves it.
- Parent cannot certify complete until all required child results are settled or explicitly waived.
- Orphan helpers/processes are reaped on session close/crash/restart.
- Subagent loops trip per-child and aggregate budgets.
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: p0_subagent_execution_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0061
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0061
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0057/P0-SUBAGENT-EXECUTION-CONTRACT@line=57
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0057/P0-SUBAGENT-EXECUTION-CONTRACT
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:3
source_atom_ids:
- atom-0061
external_atom_id: extrepo-20260703-0057
source_row_id: P0-SUBAGENT-EXECUTION-CONTRACT
priority: P0
finding_family: Subagent lifecycle, model/effort config, and result authority
source_repos:
- Codex
- OpenCode
- Cline
- Agent Zero
target_docs:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
preserved_exact_tokens:
- extrepo-20260703-0057
- P0-SUBAGENT-EXECUTION-CONTRACT
- P0
- Subagent lifecycle, model/effort config, and result authority
- Codex
- OpenCode
- Cline
- Agent Zero
negative_constraints: []
observed_signal: Codex and OpenCode expose custom/subagent model and reasoning config gaps; Cline temporarily disabled/stabilized subagents in the SDK migration and has loop reports; Agent Zero release notes show child chats/parallel tools and non-destructive await timeouts.
pm_gap_or_delta: 'PM needs a single child execution lifecycle independent of prompt packets: spawn, admitted context, first event, heartbeat, partial result, await, cancellation, orphan reap, result settlement, and parent completion gating.'
proposal_or_recommendation: Define SubagentExecutionContract and SubagentResultEnvelope. Child result is advisory unless marked allowed_to_write=false/true under parent policy; parent remains the only canonical writer where required. Include per-child model/effort settlement, context slice hash, tool ceiling, timeout, wait_agent/cancel semantics, and orphan reaper.
compile_disposition: create_new_planunit
```

### GRS-037 - P0-LOOP-BREAKER-TAXONOMY

```yaml
plan_unit_id: GRS-037
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P0-LOOP-BREAKER-TAXONOMY (P0) is compiled as canonical Puppet Master intent for Looping / no-progress / spend control: Add LoopBreakerRegistry with typed families: identical_tool_failure, empty_assistant, no_tool_progress, repeated_edit_miss, compaction_no_gain, context_overflow_replay, MCP_resource_missing, first_event_timeout, transport_idle, reasoning_no_action, subagent_same_read, and spend_anomaly. Each family has fingerprint, max_count, required observation window, terminal action, and user-facing reason. The preserved PM gap/delta is: The same simple identical-failure triple will not catch compaction loops, empty assistant loops, tool-result loops, failed edit loops, prompt-cache churn, first-event hangs, no-progress reasoning, and repeated subagent file-read loops. The observed external-repo signal remains source-lineage evidence: OpenCode reports empty assistant loops, MCP resource-list spend loops, compaction loops, truncated tool-call repair loops, failed edit loops, and thinking-only
  loops. Cline reports truncated tool-call and no-match loops. Agent Zero reports monologue/tool loops. Pi reports hung tools/transport first-event hangs.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Fixtures for each loop family stop within bounded attempts.
- Spend/quota caps terminate even when model output appears syntactically successful.
- Compaction can run once or configured bounded times but cannot self-loop indefinitely.
- GUI shows stopped_for_loop with fingerprint and last safe point.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Fixtures for each loop family stop within bounded attempts.
- Spend/quota caps terminate even when model output appears syntactically successful.
- Compaction can run once or configured bounded times but cannot self-loop indefinitely.
- GUI shows stopped_for_loop with fingerprint and last safe point.
risk_class: p0_agent_control_subagents_hardening
reasoning_tier: high
context_scope: agent_control_subagents
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/Executor_Protocol.md
- Plans/Tools.md
- Plans/Provider_OpenCode.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: p0_loop_breaker_taxonomy
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0062
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0062
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0058/P0-LOOP-BREAKER-TAXONOMY@line=58
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0058/P0-LOOP-BREAKER-TAXONOMY
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:4
source_atom_ids:
- atom-0062
external_atom_id: extrepo-20260703-0058
source_row_id: P0-LOOP-BREAKER-TAXONOMY
priority: P0
finding_family: Looping / no-progress / spend control
source_repos:
- OpenCode
- Cline
- Agent Zero
- Pi
- Codex
target_docs:
- Plans/Executor_Protocol.md
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Provider_OpenCode.md
- Plans/FinalGUISpec.md
owner_hints:
- Plans/Executor_Protocol.md
- Plans/Goal_Runtime_System.md
- Plans/Tools.md
- Plans/Provider_OpenCode.md
- Plans/FinalGUISpec.md
preserved_exact_tokens:
- extrepo-20260703-0058
- P0-LOOP-BREAKER-TAXONOMY
- P0
- Looping / no-progress / spend control
- OpenCode
- Cline
- Agent Zero
- Pi
- Codex
negative_constraints: []
observed_signal: OpenCode reports empty assistant loops, MCP resource-list spend loops, compaction loops, truncated tool-call repair loops, failed edit loops, and thinking-only loops. Cline reports truncated tool-call and no-match loops. Agent Zero reports monologue/tool loops. Pi reports hung tools/transport first-event hangs.
pm_gap_or_delta: The same simple identical-failure triple will not catch compaction loops, empty assistant loops, tool-result loops, failed edit loops, prompt-cache churn, first-event hangs, no-progress reasoning, and repeated subagent file-read loops.
proposal_or_recommendation: 'Add LoopBreakerRegistry with typed families: identical_tool_failure, empty_assistant, no_tool_progress, repeated_edit_miss, compaction_no_gain, context_overflow_replay, MCP_resource_missing, first_event_timeout, transport_idle, reasoning_no_action, subagent_same_read, and spend_anomaly. Each family has fingerprint, max_count, required observation window, terminal action, and user-facing reason.'
compile_disposition: create_new_planunit
```

### GRS-038 - P0-GOAL-SCOPE-SUBAGENT-ISOLATION

```yaml
plan_unit_id: GRS-038
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P0-GOAL-SCOPE-SUBAGENT-ISOLATION (P0) is compiled as canonical Puppet Master intent for Goal/subagent identity leakage and rogue continuation: Imported external-repo finding extrepo-20260703-0075 / P0-GOAL-SCOPE-SUBAGENT-ISOLATION (P0). The preserved PM gap/delta is: AgentControlEnvelope covered authority, but not enough about inheritable goal identity, child-agent leases, or proving that a child cannot resume/advance the parent goal. The observed external-repo signal remains source-lineage evidence: Codex issue #25472 reports subagents reactivating a long-running goal and behaving like the main thread. | Codex changelog has multiple goal/subagent/session persistence and terminal-subagent error propagation fixes. | PM already has subagent hard gates, but needs runtime-level goal leases rather than prompt-only role instructions.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Every subagent working for a Goal receives a ChildAgentLease whose parent_goal_id names that initiating Goal (never another Goal; no parent/child Goal edge, GRS-052), with allowed_phase, read/write mode, max_depth, cannot_resume_parent_goal=true, and terminal return channel.
- A child/subagent cannot spawn further agents unless its lease explicitly grants delegation_depth > 0.
- Parent sees child terminal errors as typed failed outcomes, never empty successful completion.
- Subagent cache/context lineage is separate from parent stable-prefix/cache lineage unless explicitly linked by a receipt.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Every subagent working for a Goal receives a ChildAgentLease whose parent_goal_id names that initiating Goal (never another Goal; no parent/child Goal edge, GRS-052), with allowed_phase, read/write mode, max_depth, cannot_resume_parent_goal=true, and terminal return channel.
- A child/subagent cannot spawn further agents unless its lease explicitly grants delegation_depth > 0.
- Parent sees child terminal errors as typed failed outcomes, never empty successful completion.
- Subagent cache/context lineage is separate from parent stable-prefix/cache lineage unless explicitly linked by a receipt.
risk_class: p0_agent_control_subagents_hardening
reasoning_tier: high
context_scope: agent_control_subagents
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: p0_goal_scope_subagent_isolation
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0079
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0079
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0075/P0-GOAL-SCOPE-SUBAGENT-ISOLATION@line=75
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0075/P0-GOAL-SCOPE-SUBAGENT-ISOLATION
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_final_external_repo_closure_backlog_2026-07-03.jsonl:2
source_atom_ids:
- atom-0079
external_atom_id: extrepo-20260703-0075
source_row_id: P0-GOAL-SCOPE-SUBAGENT-ISOLATION
priority: P0
finding_family: Goal/subagent identity leakage and rogue continuation
target_docs:
- Goal_Runtime_System.md
- orchestrator-subagent-integration.md
- Orchestrator_Page.md
- Contracts_V0.md
- FinalGUISpec.md
owner_hints:
- Goal_Runtime_System.md
- orchestrator-subagent-integration.md
- Orchestrator_Page.md
- Contracts_V0.md
- FinalGUISpec.md
preserved_exact_tokens:
- extrepo-20260703-0075
- P0-GOAL-SCOPE-SUBAGENT-ISOLATION
- P0
- Goal/subagent identity leakage and rogue continuation
negative_constraints: []
observed_signal: 'Codex issue #25472 reports subagents reactivating a long-running goal and behaving like the main thread. | Codex changelog has multiple goal/subagent/session persistence and terminal-subagent error propagation fixes. | PM already has subagent hard gates, but needs runtime-level goal leases rather than prompt-only role instructions.'
pm_gap_or_delta: AgentControlEnvelope covered authority, but not enough about inheritable goal identity, child-agent leases, or proving that a child cannot resume/advance the parent goal.
relationship_to_prior_reports: Sharpens AgentControlEnvelope and SubagentExecutionContract into an isolation primitive.
compile_disposition: create_new_planunit
```

### GRS-039 - P1-EXTERNAL-AGENT-HANDOFF-IMPORT

```yaml
plan_unit_id: GRS-039
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  P1-EXTERNAL-AGENT-HANDOFF-IMPORT (P1) is compiled as canonical Puppet Master intent for Third-party agent import, continuation, and session provenance: Imported external-repo finding extrepo-20260703-0085 / P1-EXTERNAL-AGENT-HANDOFF-IMPORT (P1). The preserved PM gap/delta is: MCP/import config provenance was covered, but PM should also treat external agent sessions as imported runtimes with provenance and continuation contracts. The observed external-repo signal remains source-lineage evidence: Warp supports third-party CLI agents, custom routers, local continuation when a cloud run is interrupted, and structured CLI-agent notifications. | Codex changelog records external agent import results and Claude Code import support. | Cline/OpenCode configs and MCP ecosystems encourage cross-tool state/config reuse.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Imported external-agent session has source tool/version, authority surface, context lineage, credential handling, cwd/worktree, terminal/session transcript, and continuation mode.
- Cloud-to-local or local-to-cloud continuation changes authority/cache/tool/session epoch and must be displayed.
- External agent output/tool requests enter PM as untrusted until settled by PM receipts.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Imported external-agent session has source tool/version, authority surface, context lineage, credential handling, cwd/worktree, terminal/session transcript, and continuation mode.
- Cloud-to-local or local-to-cloud continuation changes authority/cache/tool/session epoch and must be displayed.
- External agent output/tool requests enter PM as untrusted until settled by PM receipts.
risk_class: p1_agent_control_subagents_hardening
reasoning_tier: standard
context_scope: agent_control_subagents
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: p1_external_agent_handoff_import
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0089
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0089
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0085/P1-EXTERNAL-AGENT-HANDOFF-IMPORT@line=85
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0085/P1-EXTERNAL-AGENT-HANDOFF-IMPORT
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_final_external_repo_closure_backlog_2026-07-03.jsonl:12
source_atom_ids:
- atom-0089
external_atom_id: extrepo-20260703-0085
source_row_id: P1-EXTERNAL-AGENT-HANDOFF-IMPORT
priority: P1
finding_family: Third-party agent import, continuation, and session provenance
target_docs:
- Goal_Runtime_System.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
- Provider_OpenCode.md
- MCP_Integration.md
- FinalGUISpec.md
owner_hints:
- Goal_Runtime_System.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
- Provider_OpenCode.md
- MCP_Integration.md
- FinalGUISpec.md
preserved_exact_tokens:
- extrepo-20260703-0085
- P1-EXTERNAL-AGENT-HANDOFF-IMPORT
- P1
- Third-party agent import, continuation, and session provenance
negative_constraints: []
observed_signal: Warp supports third-party CLI agents, custom routers, local continuation when a cloud run is interrupted, and structured CLI-agent notifications. | Codex changelog records external agent import results and Claude Code import support. | Cline/OpenCode configs and MCP ecosystems encourage cross-tool state/config reuse.
pm_gap_or_delta: MCP/import config provenance was covered, but PM should also treat external agent sessions as imported runtimes with provenance and continuation contracts.
relationship_to_prior_reports: Extends external config provenance into full session handoff.
compile_disposition: create_new_planunit
```

### GRS-040 - GRS-040

```yaml
plan_unit_id: GRS-040
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  External agent sessions, MCP config imports, and handoff packets enter PM as untrusted provenance/evidence until settled by PM receipts. Imported sessions do not become native PM authority or bypass Goal, Tool, or Permission ownership.
gui_related: false
gui_classification_reason: Backend/orchestration import guardrail; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- atom-0121 source details remain traceable through source_lineage and preserved source fields.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
- "An imported external agent session enters Puppet Master as untrusted provenance and evidence until a PM receipt settles it, not as native PM authority."
- "An imported session does not become native Puppet Master authority, whatever its source claimed."
- "An imported session does not bypass Goal, Tool or Permission ownership."
- "An MCP config import and a handoff packet follow the same gate as an external agent session: they arrive as untrusted provenance rather than as accepted configuration."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
risk_class: import_guardrail_compile
reasoning_tier: standard
context_scope: import_guardrail
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: atom_0121
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0121
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0121
- subagent:019f297e-fcd6-71f1-a6f2-e410e13a3c38
source_atom_ids:
- atom-0121
owner_hints:
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/parallel_agent_synthesis_20260703.json
preserved_exact_tokens:
- untrusted provenance/evidence
- Imported sessions do not become native PM authority
- External agent sessions enter as untrusted provenance
negative_constraints:
- Do not let imported external sessions bypass Goal/Tool/Permission ownership.
compile_disposition: create_new_planunit
```

### GRS-041 - FABLE Goal Runtime Event Payload Closure

```yaml
plan_unit_id: GRS-041
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime enumerates the shared envelope and event-specific payload minima for
  all canonical goal and goal_run events. LoopBreakerRegistry, AgentControlEnvelope,
  ChildAgentLease, and WorkNodeRequests retain their owning runtime contracts.
  CertificationReceipt, AuditCycle, AuditFinding, and AuditClosure belong to the
  owning workflow and Auditor (DL-472, DL-478), not Goal Runtime; their Event Authority
  field names remain unchanged. The closure consumes Contracts_V0 for cross-surface
  field names, storage-plan for persistence and replay, Executor for WorkNode scheduling
  and safe-point behavior, and Permissions/Models/Multi-Account owners for authority
  and requested/effective identity.

  For exactly goal.created, all remaining v2 common-field, branch, identity and oracle clauses retain whole-v2 historical interpretation. Active-v3 field and original creation authority follow CV-341/SP-294/SIR-048/GRS-066; no other row is migrated or granted current emission by this exception.
gui_related: false
gui_classification_reason: This unit defines backend Goal Runtime event payload and record semantics, not visual presentation.
depends_on: [GRS-048, GRS-035, GRS-036, GRS-037, GRS-038, CV-287, CV-288, CV-313, PNC-013]
unblocks: []
acceptance_criteria:
  - >-
    Exactly 21 authoritative v2 resources remain at the approved Section 6 paths
    and `$id` values. The whole v2 resources are at `#/$defs/legacy_v2_reader` for goal.created and goal.updated and at `#/legacy_v2_reader` for goal.cancelled. CV-341/GRS-066, CV-342/GRS-068 and CV-366/GRS-073 select the respective active-v3 contracts.
    Each complete v2 resource is a self-contained Draft 2020-12 root with only local
    `#/$defs/...` references, exact row const discriminators, closed root/common
    objects and event payload, and no external schema dependency.
  - >-
    Exactly one canonical common-definition source exists in this owner document,
    and the JCS value of every shared common `$defs` member equals its local copy in
    all 21 complete v2 resources, including the retained whole goal.created v2 resource.
  - >-
    Exactly 21 registry rows remain, and each row holds the family revision and payload schema ID its own owner contract assigns in `Plans/event_family_registry.json`; this creation exception migrates only goal.created to active v3 under CV-341/GRS-066, and a row another owner has moved to an active v3 binding holds it under that owner's contract. The original v2 bindings
    retain family revision `2.0.0`, payload root pointer `#` within each whole
    resource and event payload pointer `#/$defs/event_payload`, the approved semantic identities and replay/redaction
    settings, and the sole admitted legacy alias `GoalRunStarted` only for
    `goal_run.started`; `BuildStarted` and every other alias are rejected.
  - >-
    New v1 writes fail; valid `pm.goal_runtime_events.schema.v1` input remains
    reader-only, enters only the registered legacy normalizer and
    `projector_replay_only`, and cannot emit, mutate, schedule, approve, charge,
    write a receipt, or certify.
  - >-
    Every common and row field has its exact type, presence, absent-versus-null,
    extra-field, closed-enum, conditional-branch, identity-join, revision/CAS,
    lifecycle-state, transition, completion/certification authority, permission,
    recovery, viewer, and redaction rule encoded in the row schema where
    schema-decidable and named in owner/consumer oracle prose.
  - >-
    All 21 obligations `EA-UND-0001-GOAL..EA-UND-0021-GOAL` have one positive and
    one no-append negative oracle, for exactly 42 row oracles, covering every legal
    lifecycle edge and every forbidden source, branch, or edge.
  - >-
    The 15 common Section 10 outcomes and deterministic replay are carried as
    owner and consumer acceptance requirements, including duplicate-same,
    duplicate-conflict, stale revision, dedupe unavailable, replay-only, raw
    secret, outer/inner conflict, unknown schema or enum, unsupported reader,
    illegal transition, completion/certification authority, recovery/viewer,
    permission, verifier-unavailable, and same-class-blocker behavior.
  - >-
    Schema-decidable clauses may be checked read-only, but transition, side-effect,
    replay, authority, currentness, provider/tool, and persistence behavior remains
    `NON_EXECUTABLE_UNDER_THIS_TRANSACTION` unless an unchanged pre-existing check
    demonstrably covers it; no executable oracle artifact, runtime result,
    certification, gate, or buildability proof is claimed.
  - >-
    All 21 Goal and GoalRun registry rows carry the exact approved Storage-owned
    closed structured `retention_policy_ref` with exactly `registry_schema_id`,
    `policy_id`, and `policy_version`, resolving to exactly one current Storage
    catalog record. A missing, unresolved, multiply resolved, stale-version, or
    unknown ref rejects; no event-name or prefix inference, default, or fallback
    supplies an assignment. Exact row-specific assignments remain authoritative
    in the live registry and Storage owner surfaces and are not duplicated or
    re-owned by Goal Runtime.
  - >-
    Goal Runtime owner propagation and the named Contracts, registry, row-schema,
    Storage, and Automated Testing consumer propagation are complete before any
    generator or gate phase begins; existing checks may then run read-only and must
    report exact coverage and failures without widening mutation scope.
  - >-
    The exact 21 v2 row schemas listed for EA-UND-0001-GOAL through
    EA-UND-0021-GOAL carry authoritative payload-schema status under DL-039
    through this owner. Their validation structure and behavior/depth boundaries
    are unchanged; authority promotion does not admit events, certify depth,
    enable emission, or restore retired Goal constructs.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: fable_goal_runtime_event_payload_drift
reasoning_tier: high
context_scope: contract_runtime_core_repair
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
  - Plans/Executor_Protocol.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: goal_runtime_event_payload_closure
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-039
  - fablereport.md
  - Plans/.audits/fable-20260706/P0_P1_REPAIR_PLAN.md
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "`goal.created`"
  - "`goal.scheduled`"
  - "`goal.progressed`"
  - "`goal.tool_check_recorded`"
  - "`goal.updated`"
  - "`goal.replanned`"
  - "`goal.child_status_changed`"
  - "`goal.evidence_captured`"
  - "`goal.verification_decided`"
  - "`goal.receipt_recorded`"
  - "`goal.completed`"
  - "`goal.degraded`"
  - "`goal.stopped`"
  - "`goal.blocked`"
  - "`goal.cancelled`"
  - "`goal_run.started`"
  - "`goal_run.replanned`"
  - "`goal_run.blocked`"
  - "`goal_run.certified`"
  - "`goal_run.cancelled`"
  - "`goal_run.stopped`"
  - "`LoopBreakerRegistry`"
  - "`AgentControlEnvelope`"
  - "`CertificationReceipt`"
  - "`ChildAgentLease`"
  - "`WorkNodeRequests`"
  - "`AuditCycle`"
  - "`AuditFinding`"
  - "`AuditClosure`"
negative_constraints:
  - Do not treat event payload closure as runtime certification harness or implementation readiness proof.
  - Do not re-own Executor scheduling, storage replay, permission enforcement, or provider/model/account resolution.
owner_hints:
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
  - Plans/Executor_Protocol.md
```

## Case L Durable Goal Recovery Consumer Addendum - 2026-07-17

This addendum propagates approved Case L finding `L-003` and the settled cross-owner EventRecord, storage, exact-restore, retention, viewer/root, and permission consequences into Goal Runtime. Authority comes from `PuppetMaster-AssuranceLab/orchestration-2026-07-17/phase2-case-L/CASE_L_APPROVAL_2026-07-17.md`, which approves Bundles A-F without exception. Goal Runtime owns goal lifecycle, recovery posture, and completion truth; it consumes Contracts for EventRecord/restore enums, storage for persistence/recovery/access mode, FileSafe/SCM/Executor for exact-replace and attempt admission, and Permissions for authority. It does not create peer storage algorithms, keys, restore outcomes, permission rules, runtime implementation, WorkNodes, NodeSeeds, executable queues, generated governance artifacts, build tasks, or completeness evidence.

### Canonical goal receipt recovery and false-success prohibition

The materialized `goal_receipt.v1:{project_id}:{receipt_id}` family is canonical non-rebuildable redb authority and uses the approved `restore_from_mandatory_backup` recovery disposition. Append-only goal/goal-run events and disposable `goal_state`, blocked, child, evidence, and run projections remain replay sources for those projections; they are not an alternate completion receipt. Earlier wording that a goal receipt itself is a disposable projection or may be reconstructed from events is superseded for Case L.

Goal Runtime therefore distinguishes these aftermaths without inventing success:

- a validated receipt and continuous canonical event lineage may resume or display its exact recorded lifecycle after normal currentness and authority checks;
- while receipt/canonical-event recovery is in progress or its truth is not yet established, completion and resumability are unknown, no new mutation-capable scheduling begins, and no projection is promoted to receipt authority;
- a projection rebuilt to the current survivor set remains degraded in its completeness/health when canonical history has a proven or possible gap; its receipt/evidence views carry recovery provenance and residual risk. This is derived-view quality, not a fifth GoalRecordV2 state or authority to emit `goal.degraded`; GRS-061 preserves the exact event for historical interpretation only;
- missing, corrupt, quarantined, or unrecoverable canonical goal receipt data remains `goal.blocked` for completion and names the affected receipt/family, storage recovery state, last verified backup boundary, known loss window, last recovery attempt, and next safe action;
- canonical history loss that is unknown or may include mutation-authorizing, approval, safe-point, receipt, verification, or completion events blocks mutation and completion rather than using a degraded receipt as a success substitute.

Restoring a mandatory backup never synthesizes a newer completion. Goal Runtime reloads the restored receipt and event boundary, invalidates projections beyond that boundary, marks post-backup writes as the disclosed loss window, reconciles attempt/receipt refs, and reruns revision, authority, and GRS-050 completion-evidence checks before any resume. If the required backup is unavailable, Goal Runtime cannot reconstruct a canonical `goal_receipt` from worker claims, UI state, Runtime Artifacts, cached projections, or surviving ordinary goal events.

Goal receipt, completion, degraded, stopped, blocked, recovery, evidence, and certification records retain indefinitely under the storage-owned authority policy. Open blocked/recovery, preserved-run, audit, certification, evidence, legal-hold, and referenced safe-point/restore-transaction anchors compose by union. Goal completion, archive, process exit, model switch, permission refresh, or ordinary age never clears those anchors.

### EventRecord 2.0 scope, idempotency, and replay consumption

New canonical Goal events use the explicitly selected original Project or newly versioned live application contract (GRS-043/086). Project means nonempty actual `project_id`; application means `scope_kind=application`, `project_id=null` and real thread/Goal/run/Computer. No application sentinel, empty Project string or focus fallback is permitted. Preserve global event identity, reversible scope/lifetime idempotency, original semantic/hash/producer/custody editions and complete writer/read/backup joins. Root/lock/recovery events remain application-scoped under their own owners and are referenced as evidence, never republished as fake Project events. Historical-only goal.scheduled/goal.degraded/retired child events stay passive; real Project Workflow certification prerequisites remain intact.

Goal history inspection of an EventRecord `2.0.0` root requires a reader that validates `2.0.0`; an unsupported reader refuses the live Goal view with `unsupported_schema_version` rather than projecting partial or best-effort history. Goal event routing consumes the storage-owned key `event_record_index.v2:{scope_partition}:{sequence_id_20}:{event_id}` with the registered reversible project partition. Goal Runtime does not derive this key from the selected project, omit `event_id`, or treat the index as lifecycle/receipt authority.

Goal producers preserve app-root-global `event_id`, lifetime idempotency within `(scope_partition, event_type, idempotency_key)`, and the selected replay policy. A stale/absent dedupe accelerator catches up through the verified seglog tail or the goal append fails `dedupe_unavailable`. In that state Goal Runtime does not expose the intended transition, schedule dependent work, or certify a completion from in-memory state. A legacy value normalized as `projector_replay_only` may rebuild disposable goal projections and atomically advance their checkpoint only; it cannot schedule a turn, mint/update a goal receipt, approve/deny, dispatch a child/WorkNode, charge usage, emit another event, or create completion.

### Storage access, exact-restore, recovery hold, and permission admission

Goal Runtime consumes storage `storage_access_mode = writer | viewer | blocked`, `storage_mode_reason`, `storage_instance_id`, `root_generation`, and redacted continuity/fallback evidence. A compatible viewer may show frozen historical Goal state at one high-water mark, but starts no scheduler, goal continuation, child work, projector/checkpoint writer, receipt writer, provider call, approval action, or other durable/runtime/external mutation. Viewer promotion is never automatic; after storage full revalidation and writer admission, Goal Runtime still reloads canonical state, compares revisions, reconciles interrupted work, verifies receipts/anchors, and obtains current permission evidence before resume. Newer-store metadata diagnostics do not expose live Goal viewer mode. Root mismatch, root unavailable, fallback divergence, or untrustworthy snapshot produces a visible blocked/recovery posture, never an empty/new Goal history.

Goal recovery surfaces do not invent a generic verify, repair, salvage, force-open, or `try_anyway` command. `Retry storage` is only the storage-owned admission probe; it does not repair bytes, reconstruct a receipt, or auto-resume a blocked goal.

Safe-point restore and Chat-revert consequences are consumed exactly. `restored_clean` or `restore_skipped` may satisfy a baseline only with owner equality proof and a durable baseline receipt. `restore_refused` and `restore_failed` do not satisfy the target. `restore_recovery_required` retains the mutation fence and blocked episode. `restored_with_conflicts` is invalid for exact-replace admission. `recovery_unavailable` preserves local work and recovery anchors and permits only explicit abandon, replan, or owner-verified recovery. No goal retry, timer, model switch, viewer promotion, or child result may silently clear that state.

Permission denial and approval-required outcomes remain `goal.blocked`, not failed or complete, and preserve the permission-owned `blocked_family`, `blocked_reason_code`, `permission_snapshot_id?`, approval scope/target refs, ordered `allowed_action_ids[]`, and `executed: false`. A permission approval cannot widen a storage/FileSafe block. A recovered/resumed mutation-capable attempt receives a fresh permission snapshot when policy, project, target, account, runtime identity, storage mode, or prior snapshot currentness changed; historical snapshots remain immutable evidence.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md#Case-L-durable-state-owner-canon, ContractName:Plans/FileSafe.md#Case-L-Exact-Restore-Repair-Addendum, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Permissions_System.md

### GRS-042 - Case L Canonical Goal Receipt Recovery Truth

```yaml
plan_unit_id: GRS-042
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  goal_receipt is canonical non-rebuildable redb authority recovered from mandatory verified backup, while goal-state and goal-run projections remain disposable. Missing, corrupt, quarantined, continuity-uncertain, or unrecoverable receipt/event authority cannot be reconstructed into success: recovery-in-progress is unknown, survivor projections remain degraded with provenance, and completion or mutation-authorizing uncertainty remains blocked until verified recovery.

  Degraded survivor projection means derived-view quality/provenance, not GoalRecordV2.state or an active goal.degraded producer; GRS-061 governs the exact historical event. Existing canonical-loss mutation/completion fences remain unchanged.
gui_related: true
gui_classification_reason: Recovery availability, derived-view quality, provenance and safe-next-action disclosure are user-visible; degraded is not a fifth GoalRecordV2 state.
depends_on: [GRS-048, GRS-050, GRS-019, SP-235, SP-236, SP-237, SP-214]
unblocks: []
acceptance_criteria:
  - Per-family corruption/deletion fixtures never reconstruct a canonical goal_receipt from events, worker claims, artifacts, or projections.
  - Recovery from a verified backup invalidates post-boundary projections, discloses the loss window, and reruns currentness, authority, and GRS-050 completion-evidence checks.
  - Unknown receipt/event truth schedules no mutation and allows no completion.
  - A current survivor projection with a canonical gap retains degraded projection quality or owner-blocked recovery, with integrity/recovery provenance; this does not add a GoalRecordV2 state or emit goal.degraded.
  - Unavailable mandatory backup leaves completion blocked and names the exact affected family, recovery state, boundary, and next safe action.
  - Goal/receipt/recovery/evidence anchors survive ordinary completion, archive, exit, age, model switch, and permission refresh.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Case L per-family goal receipt corruption, backup restore, continuity, and false-success fixtures
risk_class: goal_runtime_false_success_after_canonical_loss
reasoning_tier: high
context_scope: case_l_goal_receipt_recovery
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/storage_value_registry.json
node_compile_hint:
  mode: case_l_goal_receipt_recovery_consumer
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Case-L:L-003
  - Case-L:PD-L-01
  - Case-L:PD-L-02
  - Case-L:PD-L-03
  - PuppetMaster-AssuranceLab/orchestration-2026-07-17/phase2-case-L/planning/CONSUMER_PROPAGATION_MAP.md
negative_constraints:
  - Do not treat a canonical goal receipt as a disposable projection.
  - Do not complete from surviving projections or ordinary events when receipt authority is missing or uncertain.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

### GRS-043 - Case L Goal Event And Recovery Admission

```yaml
plan_unit_id: GRS-043
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Runtime emits only explicitly admitted application-or-project Goal event editions. Application
  scope has null Project and real thread/Goal/run/Computer; exact original Project payload/wrapper/hash
  domains stay valid. Preserve global event identity, reversible scope partition, lifetime idempotency,
  dedupe_unavailable refusal and replay-only disposable projection effects. Admission still requires
  current storage writer/continuity, exact-restore/recovery-hold resolution, permission and Stop truth;
  viewer/root/integrity/recovery/permission blockers cannot become failure or completion. GRS-086 selects
  complete app writer/read/backup graphs and GRS-087 controls immutable conversion. goal.scheduled,
  goal.degraded and retired child-state writers remain historical-only; SP-280 passive reads cannot
  dispatch or mutate.
gui_related: true
gui_classification_reason: Goal blocked, historical viewer, recovery, permission, and resume states are visible control-plane behavior.
depends_on: [GRS-006, GRS-019, GRS-020, CV-317, CV-318, CV-320, SP-239, SP-240, SP-241, SP-242]
unblocks: []
acceptance_criteria:
  - "Each live adopted app family joins explicit outer/inner app scope/null Project and actual owner identity; original Project editions remain exact."
  - "Global event identity and scoped lifetime idempotency survive restart; dedupe_unavailable fences."
  - "No historical-only Goal writer, app sentinel, passive-read dispatch or blocker-as-completion is introduced."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future EventRecord goal scope/dedupe/replay and Goal Runtime storage/restore/permission admission fixtures
risk_class: goal_runtime_replay_or_recovery_admission_bypass
reasoning_tier: high
context_scope: case_l_goal_runtime_admission
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: case_l_goal_runtime_admission_consumer
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Case-L:L-006"
  - "Case-L:L-010"
  - "Case-L:L-013"
  - "Case-L:L-014"
  - "Case-L:L-018"
  - "Case-L:L-020"
  - "Case-L:EVT-01..EVT-07"
  - "Case-L:PD-RSP-01..PD-RSP-09"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
  - Do not use application sentinel project identity for goal events.
  - Do not let viewer promotion, retry, timer, model switch, or child completion clear storage, restore, recovery, or permission blockers.
  - Do not infer completion from UI or Runtime Artifacts projections.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

## Additive Correction v4 — Goal Replay Lineage, Completion Guards, And Bound Plan Runs (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` (`GREPLAY-001..012`, and the
Goal side of `PGOAL-003..015`) to this owner. It adds **no visible Goal field**. The Goal the
user sees stays simple text with no title, no phases, no Done-When list, no scope block, no
constraints block, and no attachment list, presented in Activity and never as a thread card.

### GREPLAY-001..003 — Hidden lineage, origin, and replay

A Goal carries durable replay lineage that is never rendered as Goal content:

```text
pm.goal.origin_lineage.v1
  goal_id, goal_revision
  origin_kind                 user_request | agent_created_at_user_request |
                              plan_build | internal_workflow
  source_message_refs[]       the messages the objective came from
  source_context_manifest_ref what context was admitted when it was accepted
  bound_plan_ref              set only for plan_build
  owning_workflow_ref         set only for internal_workflow
```

Origin is recorded, never inferred — a Goal has no title to infer from. Source context is
referenced, never pasted into `objective_text`.

Replay reloads the exact accepted objective revision and its admitted source references after a
crash, a context compaction, a model switch, or a host transfer through GRS-064/SP-287. It reads
durable accepted records under DL-047's bound-thread lifetime, not transient chat-window context.
Dereferencing the admitted source context additionally requires that source owner's current
authority and retained bytes; a ref cannot recreate purged source content. The saved objective
is never silently summarised, re-worded, or "improved" on the way back, and compaction alone
does not purge it. Thread deletion hides and purges it under DL-047 rather than making replay
a path to restore deleted text.

### GREPLAY-004..008 — The host owns `completed`

The host owns the `completed` transition. A model's claim of completion is a **proposal**
evaluated against owner predicates; a provider returning a final message completes nothing.

A Goal cannot complete while:

- a required current To-Do is `pending`, `in_progress`, or `blocked` — checked against the
  current list identity and revision, never against removed historical items;
- admitted work or a bound `PlanRun` is active, unresolved, or recovery-required, including
  background subagents and tools;
- an internal workflow Goal's own completion predicate is unmet. That predicate is consumed
  **by reference** with owner identity and currentness — research closure, ledger coverage,
  PlanUnit compilation, audit closure, WorkNode result — and the workflow's phases are never
  copied into Goal state.

A skipped To-Do counts as resolved only when an explicit accepted skip disposition exists. An
item that merely disappeared is not skipped and cannot satisfy completion.

### GREPLAY-009..010 — Epochs, and the authority of a manual stop

Pause, Cancel, objective revision, bound Plan revision, and run replacement each increment and
fence the relevant continuation epoch. Late schedule, quota, and provider callbacks arriving
against an old epoch are ignored. Timestamp order alone never admits a callback.

A manual Pause or Cancel stays authoritative across host restart, execution windows, Usage
resets, and provider reconnects. No automatic path resumes it without new user authorization,
and a service restart is never read as resume consent.

### GREPLAY-011 — History stays compact

Goal history retains creation, approved text revisions, pause, resume, blocked, completion, and
cancellation, each routeable to its evidence. Phases and runtime topology are never exposed as
Goal fields, and no transcript-style Goal card is created.

### GREPLAY-012 — One continuation authority

Provider-native Goal, plan, or task-loop state stays noncanonical and can never drive
continuation alongside the Puppet Master Goal loop. Where an adapter cannot suppress its native
loop, the adapter discloses the constrained state; two continuation authorities never run at
once. This extends `PROVIDER-001..012` in `Plans/CLI_Bridged_Providers.md`.

### PGOAL Goal-side — Goals bound to a Plan run

A Goal created by `Build as Goal` is an ordinary simple Goal with a `GoalPlanBinding`
(`pm.goal.plan_binding.v1`, owned jointly with `Plans/Assistant_Plan_Runtime.md`). The binding
references the existing thread To-Do list and the existing Deep Plan scoped PlanUnit bundle by
identity; neither is duplicated.

- `cmd.chat.goal.pause` pauses the bound `PlanRun` at a shared safe boundary and fences
  continuation, schedule, and quota callbacks. The Plan's Build control stays `Building…`.
- `cmd.chat.goal.resume` revalidates under the current epoch before resuming. It refuses after a
  manual cancel and refuses against a stale Goal revision.
- `cmd.chat.goal.cancel` cancels the Goal and the bound run, invalidates the schedules and quota
  consent associated with **that execution**, and sets the Plan control to `Canceled`. Unrelated
  scheduled messages in the thread are untouched.
- `cmd.chat.goal.update` keeps direct user editing and approved agent proposals, updates the
  simple objective only, and fences the old epoch. It never edits the bound approved Plan.

Goal-driven Plan execution creates no phases, no tranches, no child Goals, and no Goal-specific
budget, and never enters the Orchestrator. Completing the bound Plan completes the Goal exactly
once; replay of that effect is idempotent. A material Goal/Plan conflict stops new mutation
admission and returns the Plan to `Revise` after a safe stop rather than conforming either
object to the other.

## Working Notebook Authority Boundary Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Notebook content never writes Goal state: `objective_text`, revision, state, budgets, and completion are changed only by the two `change_source` owners already defined, and a note, capsule, or checkpoint reference cannot complete, cancel, pause, or edit a Goal. Notes MAY reference Goal revisions read-only. Fresh context-window continuation stays Goal continuation: a transition re-checks the current `user_stop_epoch` immediately before final dispatch (evaluate-time and dispatch-time comparison per the continuation contract), a Stop between admission and dispatch discards the stale continuation, and a fresh window never creates a new Goal, resets Goal state, or adds any phase, tranche, or child-Goal structure — the retired-fields list and the "no workflow state in the Goal" boundary are unchanged.

```yaml
plan_unit_id: GRS-057
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: "Working Notebook content cannot write objective_text, Goal state, budgets, or completion; notes may reference Goal revisions read-only. Fresh-window continuation is Goal continuation under the existing continuation contract: the current user_stop_epoch is captured at evaluation and re-checked at final dispatch, a Stop between admission and dispatch discards the stale continuation, and a fresh window never creates a new Goal, resets Goal state, or reintroduces retired phases/tranches/child Goals."
gui_related: false
gui_classification_reason: Goal authority semantics are runtime behavior, not GUI work.
depends_on: [GRS-051, PP-085]
unblocks: []
acceptance_criteria:
  - A stale continuation note never overrides current objective_text or state.
  - Stop between admission and dispatch wins over pending fresh-window continuation.
  - No new Goal fields or topology appear.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: authority_bypass
reasoning_tier: high
context_scope: goal_runtime
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/Prompt_Pipeline.md, Plans/Working_Notebook.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I03
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C09
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A32
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A42
preserved_exact_tokens: ["user_stop_epoch", "objective_text", "retired fields"]
negative_constraints:
  - Do not add Goal phases, tranches, child Goals, or a Goal-owned notebook.
  - Do not let note text edit an approved objective or completion state.
owner_hints: [Plans/Goal_Runtime_System.md, Plans/Prompt_Pipeline.md]
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Working_Notebook.md

## Cumulative v3 Goal Activity Detail and Plan Binding Specification (2026-09-07)

This section incorporates the cumulative Goal V2 Activity Detail presentation, concise information
hierarchy, and bound PlanRun synchronization in accordance with APR-059 and retained v2 contracts.

### 18. Goal Activity Detail Presentation and Bound Plan Synchronization (APR-059)

- **Concise Hierarchy and Objective Control:** Goal Activity Detail presents a focused, compact view:
  1. *Objective Headline:* Current approved goal objective with inline Edit affordance.
  2. *Inline Edit Controls:* Save and Cancel controls appearing only when editing the objective text.
  3. *Lifecycle Status and Action Row:* Clear primary status badge and quiet action buttons: Pause/Resume
     and Cancel Goal.
  4. *Revision History:* Chronological log of objective revisions and lifecycle state transitions.
  5. *Bound Plan Linking:* Direct clickable route link to the bound Plan; Plan Details links back to
     the Goal.
- **Surface Invariants:** No Goal thread card is rendered in the chat transcript. The objective text
  is never duplicated as a Plan card section. Goal and To-Dos reside strictly in the Activity panel,
  preserving hover and pinned detail controls.
- **Reference-Layout Supersession (USER-REFERENCE-LAYOUT-ROLLBACK-20260908):** Per user correction
  USER-REFERENCE-LAYOUT-ROLLBACK-20260908, Goal Activity Detail presentation restores native card and
  panel hierarchy rather than reference-derived forced flat-row CSS, strictly preserving Simple Goal
  objective editing, lifecycle actions (Pause/Resume and Cancel Goal), revision history, and bidirectional PlanRun links.

```yaml
plan_unit_id: GRS-058
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Goal Activity Detail projects a concise hierarchy featuring objective headline, inline Edit/Save/Cancel
  controls, lifecycle actions (Pause/Resume and Cancel Goal), revision history, and direct bidirectional links
  to the bound PlanRun. Goal state remains strictly in Activity without transcript cards or duplicated
  objective sections on Plan cards.
gui_related: true
gui_classification_reason: Governs Goal Activity Detail presentation, objective editing, and bound Plan navigation.
depends_on: [GRS-057]
unblocks: []
acceptance_criteria:
  - Goal Activity Detail shows objective, inline editing, lifecycle buttons, and revision history.
  - Bidirectional links connect Goal Activity Detail and the bound Plan.
  - No Goal transcript cards are created; objective is not duplicated on Plan cards.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: goal_surface_duplication_or_hierarchy_drift
reasoning_tier: standard
context_scope: goal_ui_projection
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/FinalGUISpec.md
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: goal_ui_specification
  create_worknodes: false
source_lineage:
  - APR-059
preserved_exact_tokens:
  - "Goal Activity Detail"
  - "inline edit"
  - "bidirectional links"
negative_constraints:
  - Do not render Goal state as a transcript card.
  - Do not duplicate Goal objective text inside the Plan card.
owner_hints:
  - Plans/Goal_Runtime_System.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Assistant_Plan_Runtime.md

### GRS-060 - Historical child-status event disposition

```yaml
plan_unit_id: GRS-060
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Current Goal Runtime admits no goal.child_status_changed producer because child Goals
  and child topology are retired. Existing authoritative schema and D-R03 rules validate genuine historical
  observations only; the exact Storage adapter cannot supply current GoalRecordV2 state, parent completion,
  child projection, continuation or work allocation.
  SP-271 explicitly adopts current SP-278 for storage.goal_child_status_history_read.v1@1.0.0 only. Its actual root/generation dataset, immutable row birth anchor, complete advancing frontier/source token and final post-helper original-admission/source/access fence precede this family's ephemeral historical answer. Family checkpoint remains none_required; this adoption changes no historical D-R03 payload, legacy format or original receipt predicate, grants no current writer/action and claims no historical positive instance or native proof.
gui_related: true
gui_classification_reason: 'Historical data and active Goal presentation must remain distinct: these rules
  constrain visible lifecycle states, child topology, recovery quality and actionable controls.'
split_recommended: false
depends_on:
- GRS-052
- DL-039
- DL-045
unblocks: []
acceptance_criteria:
- No command, host continuation, subagent callback, retry, migration upgrader or parent transition may
  append goal.child_status_changed, and no To-Do, workflow participant or separate Goal is translated
  into it.
- D-R03 historical original identities, legal transitions, evidence refs and absence-means-false parent_action_required
  semantics are preserved without modifying bytes or executing the old state machine.
- Only the exact read-only Storage adapter exposes one historical record and validity disposition; it
  creates no child tree/card/GUI and active Goal views cannot ingest it as lifecycle or completion authority.
- Reader withdrawal disables interpretation while preserving original registered source and retention;
  it admits no replacement writer and decides no sibling event disposition.
validation_surfaces:
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/goal_child_status_history_contract_fixtures.json
- Plans/event_payloads/goal_runtime/goal_child_status_changed.schema.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
risk_class: retired_goal_child_writer_reintroduction
reasoning_tier: high
context_scope: goal_child_status_historical_event
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: goal_child_status_history_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-052
preserved_exact_tokens:
- goal.child_status_changed
- pm.goal_runtime_event.goal_child_status_changed.schema.v2
- RP-AUTHORITY-INDEFINITE
- none_required
- projector_replay_only
negative_constraints:
- No event/schema/registry/physical/policy mutation, sibling disposition, new child topology, To-Do translation,
  runtime proof, WorkNode/readiness admission or governance seal.
- No current append success from historical dedupe, guessed source custody, unresolved generic checkpoint,
  read-triggered write or fabricated historical default.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Runtime_Artifacts_Panel.md
```

For exactly `goal.child_status_changed`, current Goal scope and the retirement of child Goals control emission. There is no active producer, command, host continuation, subagent callback, retry, migration upgrader or parent transition authorized to append this event. Registration and DL-039's authoritative v2 schema preserve validation and custody of genuine historical records; they do not restore child topology. No To-Do, Collaborative Workflow participant or separate Goal is translated into this event. The existing family membership, version, schema bytes and retention assignment remain unchanged.

D-R03 is historical interpretation only for this row. Preserve its original child identity, previous/next historical statuses, optional lease/result/receipt refs and the absence-means-false `parent_action_required` interpretation. Do not insert that optional default into stored bytes. Completed requires the original receipt ref; failed/blocked/degraded requires result or receipt ref. A child cannot complete its parent; historical parent state was preserved, and legal historical child transition/revision/reference predicates remain diagnostic validity requirements. Missing historical predecessor/receipt evidence is unresolved validation, never proof of current completion. These historical predicates neither instantiate a GoalRecordV2 nor execute an old state machine.

The sole family-specific consumer binding is the new Storage-owned read adapter `storage.goal_child_status_history_read.v1@1.0.0` in SP-271, used by the existing read-only EventRecord inspection path. It exposes one exact historical source record and validation disposition per lookup, without a tree, actionable child card or new GUI. Active Goal views never ingest the record as lifecycle state, completion, budget, work allocation or continuation evidence.

This exact-row qualification applies to the older event-log list, D-R03, v2 matrix and schema-authority prose wherever they could be read as current writer/projection admission. Other rows retain their own unresolved/adjudicated owner disposition. Withdrawal of this adapter disables interpretation only; it does not delete historical source or admit a replacement writer.

Amended 2026-11-04 (DL-045 depth): SP-271 adopts SP-420 for the original admission proof of `goal.child_status_changed` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_child_status_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_child_status_history_answer` and `Plans/goal_child_status_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#0-scope, ContractName:Plans/Decision_Log.md#DL-039, ContractName:Plans/storage-plan.md#SP-271, ContractName:Plans/Contracts_V0.md#CV-334

### GRS-061 - Historical Goal degradation and current projection quality

```yaml
unit_type: requirement
status: accepted
gui_related: true
gui_classification_reason: 'Historical data and active Goal presentation must remain distinct: these rules
  constrain visible lifecycle states, child topology, recovery quality and actionable controls.'
split_recommended: false
unblocks: []
reasoning_tier: high
context_scope: goal_degraded_exact_family_historical_contract
validation_surfaces:
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/goal_degraded_history_contract_fixtures.json
- Plans/event_payloads/goal_runtime/goal_degraded.schema.json
- Plans/goal_runtime_events.schema.json
- Plans/storage_value_registry.json
- python3 scripts/pm-plan-index.py validate
- Native exact-family retirement/read/recovery/action-spy oracles remain NOT_RUN.
node_compile_hint:
  mode: goal_degraded_historical_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Goal_Runtime_System.md#GRS-048
- Plans/Goal_Runtime_System.md#GRS-049
- Plans/Goal_Runtime_System.md#GRS-014
- EA-UND-0006-GOAL:D-R06
- Plans/Decision_Log.md#DL-045
source_atom_ids: []
negative_constraints:
- No blanket21 retirement, registry/schema/retention mutation, alias, new current producer, active Goal
  state, role/tier, phase/tranche/child/budget, To-Do or GoalRun translation.
- No native/runtime/readiness/gate/seal proof, canonical receipt reconstruction, automatic recovery/continuation,
  notification, Usage, approval or hold effect.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
plan_unit_id: GRS-061
owner_doc: Plans/Goal_Runtime_System.md
depends_on:
- GRS-048
- GRS-049
- GRS-050
- GRS-042
risk_class: retired_goal_degradation_reintroduced
implementation_surfaces:
- Plans/Goal_Runtime_System.md
canonical_text: 'The exact registered family `goal.degraded` is historical-only. This disposition follows
  GRS-048''s exclusive four-state GoalRecordV2 contract, D-R06''s explicit transition into the incompatible
  `degraded` Goal state, GRS-049''s retirement of Goal-owned certification tiers/role casts, and GRS-014''s
  explicit superseded status. It does not follow merely from absence in the eight-name Goal V2 list. DL-039
  preserves the existing authoritative `pm.goal_runtime_event.goal_degraded.schema.v2` validation root;
  schema promotion does not restore a retired lifecycle transition. The event stays registered with unchanged
  schema bytes, family revision, scope and retention. This ruling applies only to this exact event; it
  does not retire the other twenty roots.


  There is no current producer, Goal host callback, verifier callback, provider-fallback callback, storage-recovery
  callback, command, retry or upgrader authorized to append `goal.degraded`. No current Goal transitions
  into `degraded`, and no current record acquires a certification tier, structured scope, role cast, phase,
  tranche, child or budget to make this payload fit. Do not translate the event into a To-Do, Collaborative
  Workflow participant, GoalRun transition or substitute event. Current Goal state and continuation remain
  with GRS-048/050 and existing actual owner conditions.


  Historical D-R06 semantics remain intact for interpretation of genuine original bytes. Preserve exactly
  the seven degradation reasons, original affected_scope, residual_risk_refs, allowed_actions, exception
  refs, approval refs, revisions, actor and provider/model/account identities. Risks/actions were nonempty;
  exceptions and risk acceptance required their original evidence and approval-subset joins. The original
  state edge was created|scheduled|running|paused|verifying|repairing to degraded, with degraded-to-degraded
  requiring changed risk/currentness evidence; blocked/stopped/limit/terminal states could not silently
  degrade. The original strong/standard tier predicates remain historical diagnostics under their original
  contract, not requirements for a current Goal. A missing historical predecessor, tier, exception or
  approval proof is unresolved historical semantic validation, never a new Goal block on a missing verifier
  or an inferred completed receipt. Schema-valid historical bytes alone do not prove those referenced
  facts.


  Current GRS-042 recovery safeguards remain: canonical receipts are non-rebuildable, possible canonical
  gaps retain explicit provenance, and unresolved mutation/completion authority remains fenced until existing
  owner recovery. The word degraded in a survivor view describes the quality/completeness of that derived
  view, not a fifth GoalRecordV2 state and not authority to emit `goal.degraded`. Receipt/evidence views
  may retain their existing recovery provenance without running D-R06. Unknown authority cannot be laundered
  into completion. This qualification does not invent a new health field, enum, physical family or notification,
  and does not remove current integrity disclosure.


  The sole new family-specific read binding is `storage.goal_degraded_history_read.v1@1.0.0` in SP-277,
  over the existing read-only validated EventRecord inspection path. It returns one exact historical record
  with its validation/provenance disposition. Historical allowed_actions are displayed as original data
  only and never wired as live controls. The lookup cannot mutate GoalRecordV2, receipt, evidence/goal-state
  projection, continuation, approval, budget or recovery state. Withdrawal disables interpretation while
  preserving original source/receipt custody; it admits no replacement writer.


  SP-277 explicitly adopts current SP-278 for storage.goal_degraded_history_read.v1@1.0.0 only. Its actual root/generation dataset, immutable row birth anchor, complete advancing frontier/source token and final post-helper original-admission/source/access fence precede this family''s ephemeral historical answer. Family checkpoint remains none_required; this adoption changes no historical D-R06 payload, legacy format or original receipt predicate, grants no current writer/action and claims no historical positive instance or native proof.'
acceptance_criteria:
- Exact GRS048 plus D-R06 transition and explicit GRS014/049 retirement establish this one historical-only
  event; omission from the eight-name list is not the proof.
- No current Goal producer/command/callback can emit goal.degraded or add degraded as a fifth state, while
  the authoritative schema and family membership remain unchanged.
- Historical reasons, scope, risks, actions, exception/approval evidence and state/revision predicates
  remain interpretable as original data; unresolved history cannot impose retired current verifier/tier
  policy.
- GRS042 projection quality/provenance and canonical-loss mutation/completion fences remain intact without
  active event/state admission.
- Original allowed_actions never dispatch; no Goal/To-Do/GoalRun transformation or sibling retirement
  is inferred.
preserved_exact_tokens:
- goal.degraded
- pm.goal_runtime_event.goal_degraded.schema.v2
- active|paused|blocked|completed
- D-R06
- GRS-042
- RP-AUTHORITY-INDEFINITE
```

Amended 2026-11-04 (DL-045 depth): SP-277 adopts SP-420 for the original admission proof of `goal.degraded` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_degraded_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_degraded_history_answer` and `Plans/goal_degraded_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-061, ContractName:Plans/Contracts_V0.md#CV-335, ContractName:Plans/storage-plan.md#SP-277, ContractName:Plans/Decision_Log.md#DL-039

### GRS-062 - Exact historical Goal scheduling contract

```yaml
unit_type: requirement
status: accepted
gui_related: true
gui_classification_reason: 'Historical data and active Goal presentation must remain distinct: these rules
  constrain visible lifecycle states, child topology, recovery quality and actionable controls.'
split_recommended: false
unblocks: []
reasoning_tier: high
context_scope: goal_scheduled_exact_family_historical_contract
validation_surfaces:
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/goal_scheduled_history_contract_fixtures.json
- Plans/event_payloads/goal_runtime/goal_scheduled.schema.json
- Plans/goal_runtime_events.schema.json
- Plans/storage_value_registry.json
- python3 scripts/pm-plan-index.py validate
- Native exact-family historical-read and scheduling action-spy oracles remain NOT_RUN.
node_compile_hint:
  mode: goal_scheduled_historical_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-048
- Plans/Goal_Runtime_System.md#GRS-050
- Plans/Goal_Runtime_System.md#GRS-051
- Plans/Scheduling_and_Quota_Resume.md
- EA-UND-0011-GOAL:D-R11
source_atom_ids: []
negative_constraints:
- No sibling disposition, registry/schema/retention mutation, alias, current producer, scheduled Goal
  state, Goal budget, child/phase/role, or GoalRun/To-Do/Plan conversion.
- No native/readiness/seal proof, canonical receipt reconstruction, timer/queue/dispatch/Usage/approval/hold/epoch
  effect, or shared-checkpoint waiver.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
plan_unit_id: GRS-062
owner_doc: Plans/Goal_Runtime_System.md
depends_on:
- GRS-048
- GRS-050
- GRS-051
- GRS-042
- GRS-043
risk_class: retired_scheduled_goal_state_reintroduced
implementation_surfaces:
- Plans/Goal_Runtime_System.md
canonical_text: 'The exact existing `goal.scheduled` EventRecord has historical-only disposition and zero
  current writers. This follows the positive semantic conflict between D-R11''s required transition `created|paused|blocked|stopped
  -> scheduled` and GRS-048''s exclusive active GoalRecordV2 writer with exactly `active|paused|blocked|completed`.
  The destination scheduled is not an active Goal state. The row''s mandatory historical budget_snapshot_ref
  cannot authorize restoration of Goal-owned budgets. GRS-048/050/051 and Scheduling_and_Quota_Resume
  instead place eligibility, quota waiting, execution windows and resume with the actual run and Scheduling
  owner. Omission from the eight-name current event list is not sufficient evidence and is not the basis
  for this ruling. DL-039''s authoritative promotion of all twenty-one payload schemas remains intact;
  this exact registered row, version, original schema bytes and historical minima remain unchanged. No
  other event''s disposition is inferred.


  Current Goal hosts may still schedule eligible turns and consume the existing Scheduling service. That
  ordinary use of the word schedule does not mean entering the historical scheduled Goal state or appending
  goal.scheduled. An active Goal with its run waiting for quota remains active. A quota reset, window
  opening, dependency clearance, approval arrival or provider retry cannot override a manual Stop/Pause/Cancel;
  the existing user_stop_epoch and dispatch-time revalidation remain mandatory. GRS-050 evidence-gated
  continuation/completion and actual permission/recovery/owner blocks remain unchanged. This unit grants
  no admission to Scheduling''s separately named events or commands and invents no alias or translation
  to a scheduled message, ExecutionSchedule, GoalRun, To-Do, Plan or Collaborative Workflow object.


  No current producer, host callback, timer, recovery callback, command, retry or upgrader may append
  this exact event, even when its unchanged v2 schema validates, an old idempotency key matches, a run
  is eligible, or original next_action is dispatch. It cannot add scheduled, queue structure, Goal budget,
  phase, child or role fields to the active Goal. Current scheduling remains under its real owner conditions,
  not a backward conversion into the retired transition.


  Historical interpretation preserves all six scheduler_reason values (created, resumed, replanned, repair_cycle,
  dependency_cleared, capacity_available), four priority values (low, normal, high, critical), original
  eligible_at_utc, budget_snapshot_ref, optional queue_id and next_action. D-R11 allowed dispatch, await_dependency
  and await_approval only. Original dispatch required queue_id, eligibility at or before the original
  append observation, writer-capable storage, permission evidence, resolved recovery truth and remaining
  budget. Waiting did not dispatch and could omit queue_id. Historical blocked/stopped sources required
  explicit owner-admitted recovery/revalidation evidence; limit and terminal sources were illegal. Revision/CAS,
  actor/account/envelope and original idempotency identity joins remain historical diagnostics. Missing
  original prerequisite evidence is explicitly unresolved historical validation, not guessed validity,
  a newly issued schedule, or a requirement to manufacture a current Goal budget.


  Historical next_action and scheduler_reason are original data only. Inspecting dispatch cannot enqueue,
  create a timer, dispatch a turn, consume budget/quota, approve, resume, mutate an epoch, write a receipt,
  or change a Goal/GoalRun/To-Do state. The sole new exact-family read adapter is storage.goal_scheduled_history_read.v1@1.0.0
  under SP-280. It returns one provenance-validated original record, without projection or durable effect.
  Current canonical receipt non-rebuildability, degraded survivor-view quality/provenance and recovery/false-completion
  fences under GRS-042/043 remain in force; this disposition does not undo the separate child-status or
  degraded qualifications. Missing canonical authority stays fenced under the real owner. Withdrawal disables
  interpretation, preserves original custody, and grants no replacement producer.


  SP-280 explicitly adopts current SP-278 for storage.goal_scheduled_history_read.v1@1.0.0 only. Its actual root/generation dataset, immutable row birth anchor, complete advancing frontier/source token and final post-helper original-admission/source/access fence precede this family''s ephemeral historical answer. Family checkpoint remains none_required; this adoption changes no historical D-R11 payload, legacy format or original receipt predicate, grants no current writer/action and claims no historical positive instance or native proof.'
acceptance_criteria:
- Exact D-R11 destination conflicts with exclusive GRS048 current lifecycle; no omission or sibling inference
  establishes disposition.
- All21 authoritative schema roots and this existing registered family remain unchanged with zero current
  goal.scheduled writes.
- Current run scheduling, quota/window eligibility and stop-epoch precedence remain with their actual
  owners.
- Original six reasons, four priorities, three actions, eligibility/queue/budget/recovery/CAS predicates
  remain historical data and diagnostics, with unresolved original proof disclosed.
- Historical dispatch has no timer/queue/turn/approval/Usage/epoch/state effect and does not recreate
  Goal budget or remove recovery provenance.
preserved_exact_tokens:
- goal.scheduled
- pm.goal_runtime_event.goal_scheduled.schema.v2
- D-R11
- active|paused|blocked|completed
- user_stop_epoch
- RP-AUTHORITY-INDEFINITE
- RP-EVENT-INDEX-SOURCE
- none_required
- storage.goal_scheduled_history_read.v1
```

Amended 2026-11-04 (DL-045 depth): SP-280 adopts SP-420 for the original admission proof of `goal.scheduled` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_scheduled_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_scheduled_history_answer` and `Plans/goal_scheduled_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-062, ContractName:Plans/Contracts_V0.md#CV-336, ContractName:Plans/storage-plan.md#SP-280, ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Decision_Log.md#DL-045


## Goal body currentness and history

GRS-064 owns accepted Goal body/revision/origin semantics, their local canonical codec and hash recipes, and the shared native body mutation/read interfaces. SP-287 owns the five physical families, versioned storage envelopes, transaction/backup/deletion mechanics and physical admission. DL-047 governs content lifetime. This is the shared body prerequisite for already specified Goal behavior under DL-045; each Goal event and staged producer still needs its own complete original input, action, SIR, event and receipt contract. It does not close all twenty-one Goal events or confer Workflow certification/exception semantics.

### Exact semantic records and hidden custody

`Plans/goal_body_custody.schema.json#/$defs/body` preserves the exact eleven-field `GoalRecordV2` (`pm.goal.record.v2`); `#/$defs/revision` preserves the exact nine-field `GoalRevisionRecord` (`pm.goal.revision.v2`); `#/$defs/origin` preserves the seven existing hidden `pm.goal.origin_lineage.v1` fields. No schema/retention/guard property is inserted into those semantic records. The separate SP-287 physical envelopes carry storage version metadata outside `record` and do not become visible or semantic Goal fields.

The Goal remains text, not a title, phase, plan, child tree, budget, attachment manifest or role cast. Its lifecycle stays exactly `active | paused | blocked | completed`. Cancellation associates the original cancellation receipt and removes the active projection; it is never a fifth state. Existing registered command boundaries and actual completion predicates remain unchanged.

`origin_kind` is exactly `user_request | agent_created_at_user_request | plan_build | internal_workflow`. Record the actual accepted origin and source-message/context refs; never infer them from objective text. `plan_build` requires its genuine `bound_plan_ref`; `internal_workflow` requires its genuine `owning_workflow_ref`; non-applicable refs are null. This minimal accepted replay lineage does not revive the older route/child/agent graph and does not freeze or retain referenced bodies under a new policy.

`#/$defs/control` is hidden `pm.goal.body_control.v1`: it joins actual Storage instance, Project/thread/Goal, current body key and semantic byte hash, current ordinary revision/currentness, latest accepted objective revision/hash/origin key, monotonic `control_epoch`, optional original `cancellation_receipt_ref` and one optional pending reservation. It authenticates physical joins and serializes access; the body still supplies currentness. It is not a Goal field, workflow queue or second lifecycle.

`#/$defs/receipt` is `pm.goal.body_mutation_receipt.v1`, the content-free original body-transaction result. It records operation/intent identity, original owner/authority refs, original prior/current revision and currentness, accepted objective revision/hash when written, and original commit time. It proves only a body commit. It is not an `AppendReceipt`, SIR `CommandOutcomeRecord`, `UICommandResponse`, cancellation/completion/certification receipt or generic command replay substitute. Those independently owned contracts remain required where the actual caller requires them.

### Exact Goal codec and semantic hashes

The local qualification `pm.goal.canonical_json.v1` uses the existing registry encoding `json_canonical` without adding or redefining a global encoding enum. Encode UTF-8 JSON with ASCII property names in ascending order, compact `,` and `:` separators and no insignificant whitespace. Arrays preserve order. Strings preserve exact Unicode scalar values and whitespace without normalization, trimming, case folding or translation. Escape quote and backslash; use the JSON short escapes `\b`, `\f`, `\n`, `\r`, `\t` for those control characters and lowercase four-hex-digit `\u00xx` for the remaining U+0000–U+001F controls. Other scalar characters remain literal UTF-8. Booleans/null are lowercase JSON literals. Integer values use exact canonical decimal spelling, with no leading zeroes, plus sign, fractional part, exponent or negative zero. Schema constraints still apply to each integer field. Integers are mathematically exact with no binary64 rounding or additional fixed-width ceiling.

Amended 2026-10-31 (DL-270): `pm.goal.canonical_json.v1` is the hash-input and semantic-record codec only. Stored redb values of the Goal families registered as `json_canonical` move to MessagePack or typed fields, because no redb family may store JSON text (SP-339). Readers decode the stored value to the semantic record and re-encode it as canonical JSON for equality and hash checks. Hash recipes and values do not change, since they target semantic record bytes, not the stored wrapper. The registry encoding change is a `storage_value_registry.json` companion for the storage owner.

Reject duplicate keys, extra fields, malformed UTF-8, surrogate code points, non-integer numbers and noncanonical serialized alternatives. Decoding includes exact canonical re-encoding equality; syntactically valid but differently escaped/ordered/spaced bytes are not this codec. All property names in these closed records are ASCII. This restricted codec is not general JCS, MessagePack or an alternate EventRecord digest.

Use lowercase SHA-256 for the following NEW Goal semantic hashes. Domain suffix `\n` below denotes one actual LF byte, not the two literal characters backslash and n:

| Value | Exact hash input |
|---|---|
| `currentness_hash` | UTF-8 `pm.goal.currentness.v1` plus LF, then canonical JSON of the other ten semantic body fields, excluding only `currentness_hash`. |
| `revision_hash` | UTF-8 `pm.goal.objective_revision.v1` plus LF, then canonical JSON of the other eight semantic revision fields, excluding only `revision_hash`. |
| Control `body_sha256` | Complete canonical JSON semantic body bytes, including `currentness_hash`, without a domain prefix. |
| Pending `intent_sha256` | UTF-8 `pm.goal.body_intent.v1` plus LF, then canonical JSON of every pending field except `intent_sha256`, including full afterimage, actual origin/authority and captured owner/stop/CAS facts. |
| Start `intent_sha256` | UTF-8 `pm.goal.body_start.v1` plus LF, then canonical JSON of exactly `{body, revision, origin}` containing the original accepted semantic records. |

These recipes target semantic `record` bytes, never the enclosing physical storage wrapper. Physical wrapper bytes/schema/version/origin are separately verified by SP-287. Pending intent is immutable for one reservation; recovery cannot refresh its captured fields under the same digest. Existing EventRecord/producer/receipt digest recipes remain unchanged. Pre-existing currentness/revision strings need explicit codec migration/adoption; readers do not reinterpret them as the new hashes.

The objective writer limit is exactly 4,000 Unicode scalar values, implementing the existing approximately 4,000-character convention. Preserve every accepted scalar and whitespace; overflow uses existing `objective_too_long`, never truncation. Surrogates reject. An oversized source record quarantines for owner review during migration. The existing field type remains string; this contract adds no nonempty-text requirement.

Amended 2026-10-31 (DL-270): SP-337 and SP-340 cap one inline body and one redb value at 16 KiB. 4,000 scalars can reach 16,000 UTF-8 bytes before the other record fields, so a worst-case objective can overrun the cap. The registry must set a stored byte cap for `goal_body_record` and `goal_objective_revision` that the whole record fits. Objective text above it is rejected with `objective_too_long`, never truncated, or held in the payload store by content hash (SP-337). The owner picks one.

### One shared native mutation owner

`owner.goal.body.mutation@1.0.0` is the only native body mutation interface. Start, direct/approved objective update, metadata/lifecycle change, `active_run_ref`, cancellation custody, receipt association and any later GoalRun completion integration use the same exact Goal key, native Goal Runtime owner predicates and Storage transaction/lock. No public arbitrary write-JSON interface exists. A per-run expected revision, caller guard or process-local mutex cannot substitute for the shared body/control CAS. Every existing writer path must be explicitly adopted or remain disabled before activation.

Start authenticates existing explicit creation authority, exact original text/source origin, actual Project/thread ownership and visibility, current owner/registration/install/backup posture and ordinary writer authority. It atomically inserts semantic body revision 1, accepted objective revision 1, actual origin revision 1, hidden control and original narrow body receipt with absent-key CAS. Existing global Goal identity rules remain with the Goal owner; a foreign existing key is never overwritten. Start's narrow body commit does not alone establish success for a command requiring its separate creation receipt or event.

Update authenticates the current canonical body/control and complete accepted-history head/origin; exact expected ordinary revision/currentness; actual owner/permission/stop/deletion facts; no cancellation; and no conflicting reservation. Per-operation lifecycle or caller evidence predicates remain mandatory. The writer cannot change `goal_id`, `project_id`, `thread_id` or `created_at`; `updated_at` cannot precede creation or the prior update.

A direct Goal Activity Detail Save is the original accepted change, has `change_source = user_direct`, `source_message_id = null`, `approval_id = null`, and requires no second dialog. It is permitted in active, paused or blocked; completed rejects. An active Goal uses accepted replacement text only at its next continuation boundary, without mutating a turn already in flight. Initial creation may preserve its actual originating message and does not use the direct-edit null rule to erase genuine creation lineage.

An agent proposal requires the existing explicit user instruction to change the Goal and stays read-only until the approval host resolves a still-valid approval bound to this exact Goal, prior revision/currentness and exact proposed text. Request, denial, expiry or stale approval is not acceptance. Approved acceptance carries `agent_proposed_user_approved`, genuine nonnull `approval_id` and actual source-message evidence. Memory, compaction, model/Persona/provider changes, summaries and BSD advice have no body-writing authority.

### Accepted history and ordinary revision gaps

Every body mutation increments the single ordinary revision `n -> n+1`. An accepted objective write adds exactly one immutable objective revision at `n+1` and its exact corresponding admitted origin. Revision text equals the new body text; `change_source`, source-message/approval IDs and original accepted lineage come from actual source/Goal-owner evidence. A missing accepted lineage fences the write. Neither serializer nor body writer fabricates refs or copies old origin as a generic replacement template.

`prior_revision_hash` points to the latest accepted objective revision, even when metadata changes created ordinary revision gaps. Metadata-only updates preserve objective text, latest accepted objective revision/hash and all existing history/origin bytes, writing no fake objective revision or third change source. For example, ordinary body revision 4 can have latest accepted objective revision 2; the next accepted objective write is revision 5 pointing to revision 2's hash. Reading history never fills 3 or 4 with invented objective changes.

Initial accepted history is revision 1 with null predecessor. Later accepted members form a complete ordered chain with strictly increasing ordinary revisions, nondecreasing acceptance times and no duplicate/missing accepted member. Control identifies the current accepted head; current body objective equals that head's exact text. Each origin is bound to its actual accepted revision; no extra or foreign origin is adopted. Prior accepted records remain byte-identical.

### Durable reservation and final commit

For a separately staged producer, the same control carries one closed `#/$defs/pending`: `operation_id`, `owner_ref`, `owner_epoch`, `operation_kind`, `expected_revision`, `expected_currentness_hash`, `expected_stop_epoch`, `intent_sha256`, `after_record`, `accepted_revision`, `origin`, `original_change_authority_ref`, `external_authority_ref`. `operation_kind` is exactly `objective_update | metadata_update`. Objective update has both accepted revision and origin plus the actual original change-authority ref; metadata has neither and null change-authority ref. The producer's genuine external authority ref is separate; a direct atomic body write uses null. Proposed text/afterimage in a pending row is not current body or accepted history.

The separately staged producer must independently retain its complete original input/result/event authority before relying on this reservation. A reference's spelling does not prove that authority. Validate all before/after/approval/scope/identity predicates at admission. Reserve under native maintenance/shared Goal CAS, incrementing `control_epoch` while preserving the current body/history. A second owner/operation cannot overwrite it. Same operation plus identical intent resolves the same reservation or original receipt; changed intent conflicts.

Terminal commit captures the entire actual reserved control preimage, including nonnull pending and its `control_epoch`, then compares that whole preimage immediately before writing. It does not compare the older empty control or only `operation_id`. Recheck the complete original Goal-owner accepted-change/lineage predicate, still-valid approval where required, independently resolved external producer predicate, cancellation, owner/stop epochs, shared body/control CAS and all current Storage/access/deletion facts at the final write boundary. Atomically commit after-record, optional accepted revision/origin, updated control with reservation cleared and the original narrow body receipt.

Before reserve, a crash has no effect. After reserve, complete pending identity/afterimage and original accepted lineage survive. After commit, replay returns the original body receipt without reapplying. Unknown external effects stay pending/fenced until the exact producer resolves them; timeout or missing acknowledgement is not rollback authority. No partial body/history/control/receipt publication is allowed.

On restart, the original Goal owner may explicitly resolve captured original acceptance facts from genuinely admitted pending canonical control: exact original change-authority ref, revision/source metadata, origin, frozen afterimage and original CAS. This uses that pending row's authenticated native admission, not a recreated UI message or a new grant inferred from text. It does not itself accept history, emit an event or commit. Current approval, Goal state, owner/cancellation/stop, external effects, current access/Storage facts and whole pending preimage must still pass. Missing/foreign/unadmitted pending custody cannot use this recovery route. Late revocation/disappearance during an in-flight commit rejects; the writer does not silently invoke recovery inside that commit to replace lost authority.

### Stop, cancellation and external result boundaries

Manual Stop/Pause/Cancel retains priority. The genuine host stop epoch is independently durable and invalidates continuation dispatch immediately even while a reservation exists; body reservation cannot suppress Stop. A stale captured stop epoch is never refreshed into success. Resolving evidence association cannot itself resume or complete the Goal. A continuation/completion effect rechecks the latest stop epoch and its owning caller's completion evidence.

Pure body CAS requires neither a pre-existing first `AppendReceipt` nor SIR result: its narrow body receipt is part of the same atomic transaction. A producer whose own protocol requires an external receipt must independently prove it before terminal body commit. This shared reservation does not resolve that producer's unknown-effect protocol, return a UI success on its behalf or certify completion.

A reservation may clear through its owner only after proving no irreversible dependent effect needs reconciliation. Clearing is not event or receipt rollback. After authentic confirmed no-effect rollback, the producer's durable resolution terminates that original operation; retries resolve the original disposition and cannot reuse its identity for a fresh mutation. A new authorized operation after coherent restore/resolution has a new identity and revalidates current authority. Missing body receipt, empty slot or timestamp alone never proves rollback.

Cancellation uses the original Goal cancellation receipt under the shared fence and records its reference in control. The body keeps its four-state schema, accepted history remains readable while the thread is retained, and future continuation is prohibited. Cancellation is not thread deletion and creates no synthetic paused/cancelled state or fabricated cancellation receipt.

### Current body/history and independent receipt readers

The exact readers are `reader.goal.body@1.0.0`, `reader.goal.objective_history@1.0.0` and `reader.goal.body_mutation_receipt@1.0.0`. These are canonical native readers, not EventRecord projectors or checkpoints. They use SP-287 actual selected Storage/family/version/migration/backup origin and coherent physical snapshots, then validate these semantic record/hash/chain joins. Current body/history additionally require current Project/thread permissions and deletion/hold/owner/stop fences. At one final held disclosure/commit boundary, recheck semantic source currentness/bytes, selected physical row origin/bytes and every covered owner fact, or prove a native lease spanning all of them still valid. Separate earlier checks and a generic snapshot token are insufficient. The same joint final native boundary also covers physical synchronization/admission, backup capture/restore, tombstone filtering and physical purge under their actual owner predicates. Receipt-only audit covers its own current audit and receipt-custody facts without requiring ordinary body visibility.

Current read returns the old committed body while pending, with a separate pending/unavailable mutation disposition; it never publishes the afterimage as current. An ordinary viewer posture may permit reads, but a changed posture invalidates a captured lease and mutation always needs current writer admission. Later accepted-history reads do not reacquire original commands, old admission snapshots, source generations or original approval, and do not rerun an action. Current authorization to disclose differs from original acceptance. Native selected-store/origin authentication cannot be replaced by guessed/repaired matching hashes.

The independent receipt reader accepts exactly `#/$defs/receipt_read_request`: its reader binding plus Storage instance, Project, Goal, operation and intent identity. It resolves the admitted immutable canonical receipt at its exact physical key, validates original schema/codec/hash/origin and current app/Project/audit permission. It does not require a present body or ordinary thread visibility; thread deletion never waives those audit permissions. Before disclosure, recheck receipt identity/bytes and current receipt registration/install/migration/backup/access facts or their covering lease. A later body commit cannot re-seal a changed old receipt. After lawful body purge the receipt returns original body-commit facts only, no current availability claim or objective/history bytes, and creates no body hold.

Event traversal remains separately gated by that exact family's adopted SP-278 full source/currentness/checkpoint binding. These readers neither borrow another Goal/GoalRun checkpoint nor imply event traversal coverage. Workflow `accepted` never aliases `certified_with_approved_exception`; body transaction evidence supplies no certification exception.

## Current creation consumers and canonical Goal state

For exactly active `goal.created` v3, the current read-only Goal projection consumed by Activity is a view of already committed canonical Goal custody, not a second event-built Goal record. GRS-064's `reader.goal.body@1.0.0` supplies current state/objective/currentness and `reader.goal.objective_history@1.0.0` supplies accepted revision history through SP-287's actual selected physical families and final current visibility/origin guards. GRS-055 and Assistant Chat still own the Activity item, preview and detail placement. A view may refresh from those original readers after an admitted owner change, but a creation observation alone never creates a body, selects a thread, changes Goal state, reconstructs text or supplies action availability. The complete shared canonical body transaction precedes SP-294's event/result settlement and can remain true while the command is pending. A current-body view must preserve that distinction.

The five exact SP-287 body/history/origin/control/receipt families and SP-294's original command family are written by their actual original owners, not by a `goal.created` consumer. Body/history/current-control persistence and restart come from those canonical values and coherent mandatory backup. Current body/history use their existing Project/thread/Goal visibility and deletion/hold/owner/Stop predicates; receipt-only audit and original command-result audit keep their separate current audit permissions. Missing or lawfully deleted body content is unavailable, not rebuilt from an event, receipt, old `goal_state.v1` row or `goal_runtime_lineage_record`. The existing latter family and Workflow/GoalRun certification records keep their independent owners and schemas; no creation consumer writes them or obtains continuation/certification authority from them.

SP-298/GRS-067 remains the exact event-inspection route and retains its whole SP-278 source, resource, payload-version, original body/shared witness, cursor and final atomic-release checks. It can report an authentic creation while the original command is pending, with `action_authority=none`. Its independent explicit command-member route resolves original result/creation-receipt semantics without a reverse event lookup. Current mutation and first continuation still pass GRS-066's actual original successful creation settlement and all current owner/Stop/source checks. No Activity refresh or event cursor is a durable execution checkpoint.

For this active creation route, no additional event-derived Goal-state, child, certification or evidence projector is assigned: the original durable body/command publications already own the state, and the current semantic views use the existing canonical readers. Accordingly these particular view/inspection consumers have no family checkpoint or durable replay effect. This is an explicit owner mapping from GRS-064/SP-287/SP-294, not a family-wide inference from SP-298's passive exemption. The deferred `goal_projection_families` inventory and SP-214's older `goal_state.v1` / child / evidence / GoalRun projection list do not materialize an active-v3 creation projector or revive retired Goal fields. Whole-v2 stays exact historical interpretation; any separately adopted historical projector or another Goal/GoalRun event requires its own owner/version/currentness and effect/checkpoint contract. This mapping grants neither those routes nor current family-wide event-depth/native readiness.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-055, ContractName:Plans/Goal_Runtime_System.md#GRS-064, ContractName:Plans/Goal_Runtime_System.md#GRS-066, ContractName:Plans/Goal_Runtime_System.md#GRS-067, ContractName:Plans/storage-plan.md#SP-214, ContractName:Plans/storage-plan.md#SP-287, ContractName:Plans/storage-plan.md#SP-294, ContractName:Plans/storage-plan.md#SP-298

## Current update consumers and accepted Goal state

For exactly active `goal.updated` v3, GRS-064/GRS-068 explicitly adopt SP-299's update-only consumer composition. GRS-055's Activity item, preview, objective detail/editor and objective History consume the already admitted SP-287 canonical body/control and accepted revision/origin chain through `reader.goal.body@1.0.0` and `reader.goal.objective_history@1.0.0`. The actual update's accepted body can be visible while its factual event or command result is unresolved. Current state, ordinary revision/currentness, accepted history head and hidden pending/cancellation posture come from current canonical custody; the latest event is neither a body nor action authority. Control remains private to its existing readers/action owners; only their existing permitted pending/unavailable/control disposition is displayed. No pending afterimage becomes current text, no different thread's selection supplies identity, and no history row is reconstructed from an update's hashes or audit.

The entire existing eleven-field body, nine-field accepted revision and seven-field origin remain unchanged. Empty and unchanged accepted replacements still advance ordinary revision and append one accepted objective revision under GRS-068. Earlier metadata revisions do not imply a corresponding accepted objective revision. A history view discloses accepted text only from its admitted retained rows under current thread-content visibility, without rerunning old approval/command/source evidence. An update event's exact earlier before/after facts remain true after subsequent edits or lifecycle changes; it does not replace the current view with that older body.

The new `storage.goal_updated.inspect_current.v1@1.0.0` exposes one exact selected current-source, content-free v3 observation under complete SP-278, original SP-299 source/frozen input, SP-287 body receipt and SP-286 full-value/first-receipt predicates. The whole imported read token/frontier is current while original publication coordinates remain historical. Original event_issued progress is not mandatory when the genuine shared first receipt proves an append whose acknowledgement remains unknown; the reader writes no acknowledgement/progress/result. An issued event proves that original accepted change and publication only. It does not prove command terminal success, current body availability, current text, completion, permission to continue, or an active handler for any sibling lifecycle event. Whole-v2 interpretation stays separately preserved; this new active-only route rejects its payload version and never fabricates current receipts for it.

SP-299's exact audit and input readers remain distinct. Content-free source/progress/terminal/body-receipt audit can remain readable under current app/Project/audit authority after lawful body/input disposal. Input disclosure requires genuine surviving original input and current bound-thread content authority. SIR-049 replay resolves the original immutable terminal's exact original progress epoch/result/outcome/response even if later owner recovery advanced the head; it is not event inspection, acceptance, command re-dispatch or recovery. A missing selected old epoch is unavailable, not a reason to replay from the current head. Audit does not grant ordinary content access, and no returned ref creates a content hold.

Activity/control/history publication and every audit/input/event disclosure apply SP-299's independently derived full output and joint semantic/physical/current-owner checks after the last nested resolver/formatter/copy/codec. There is no helper or callback gap before the same-boundary release. Current owner/Stop/cancellation, Project/thread visibility and deletion/holds, actual selected source/root/installation/codec/migration/backup facts and their covering native leases remain owner-specific. Opening the editor is navigation. Save and lifecycle controls still dispatch only their existing registered available handlers and pass their independent original command/body/approval/Stop/CAS checks; a view/receipt/event is no action grant. A changed source or permission during formatting refuses the candidate rather than releasing a stale view.

These current views use original body/control/history and SP-299 durable source/progress/terminal publications; they assign no additional event-derived Goal state, child, evidence, certification or lineage projector, and no durable checkpoint. The disposition is justified for these actual consumers and does not borrow the creation/passive profile or close other Goal/GoalRun events. DL-047 thread-lifetime content rules, original indefinite content-free update audit/event custody, mandatory coherent backup and current tombstone filtering remain unchanged. Recovery reopens only genuinely admitted surviving original canonical values; no EventRecord, old `goal_state.v1`, lineage row, audit, response or digest reconstructs missing/deleted objective or input. Native installation and complete event-depth execution remain separate evidence obligations.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-055, ContractName:Plans/Goal_Runtime_System.md#GRS-064, ContractName:Plans/Goal_Runtime_System.md#GRS-068, ContractName:Plans/storage-plan.md#SP-287, ContractName:Plans/storage-plan.md#SP-299, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286, ContractName:Plans/Shared_Integration_Runtime.md#SIR-049, ContractName:Plans/Contracts_V0.md#CV-342, ContractName:Plans/goal_updated_consumer_contracts.schema.json


### Lifetime, recovery and activation

DL-047 retains current body, all accepted objective revisions, minimal origin and control/pending text while their exact bound thread remains retained, including archived threads. Compaction, restart and model changes do not purge them. Deleting the thread immediately hides body content and purges active and backup copies under SP-287's exact 24-hour/30-day limits and valid-hold exceptions. A hold delays physical purge without restoring ordinary visibility. Cancellation alone does not delete the thread. Source-message/context/attachment/Plan/To-Do/workflow refs retain their independent lifetimes and cannot reconstruct purged content.

Body/control/history/origin are canonical non-rebuildable custody with coherent mandatory backup. Missing/corrupt members, broken chain, lost pending custody or origin mismatch fences dependent mutation and discloses owner recovery failure. Authorized coherent restore preserves the actual original instance's surviving complete current/history/origin/pending unit, replays current deletion tombstones before visibility and rechecks owner/stop predicates before continuation. Neither transcript summaries, old runtime lineage, EventRecords nor content-free receipts can recreate a missing objective. Proved lawful thread purge means terminal content-unavailable, not permission to restore deleted text.

Activation requires all exact physical family/schema/codec graph edges, protected backup, migration exclusion, verify-before-stamp and terminal MigrationReceipt round trip. Existing labels or absent rows do not prove installation. Read pre-existing semantic V2 through its actual admitted original codec/owner and preserve it losslessly before installing new keys/hashes; retain old hashes as migration evidence instead of reinterpreting them. Unsupported formats stay fenced. Every writer route is adopted or disabled before use of the shared API.

V1 migration retains existing GRS-056 rules: objective unchanged, dropped structure accounted for, in-flight paused/manual-stop posture preserved, cancellation receipt distinct, invalid Project/thread edge quarantined. Only the already authorized single revision 1 may be synthesized where no history exists; no intermediate revisions, approvals or lineage may be invented. If historical acceptance/source lineage cannot be proved, preserve original evidence and disclose unresolved migration. Body migration adds no third change source and does not widen certification.

### GRS-064 - Shared Goal Body Currentness And Accepted History

```yaml
plan_unit_id: GRS-064
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Preserve the exact eleven-field GoalRecordV2, nine-field objective revision and seven-field accepted
  origin. The Goal body currentness and history contract defines the exact local canonical JSON semantic hashes,
  concrete scalar limit, single ordinary revision/history chain and owner.goal.body.mutation@1.0.0 shared body/control
  transaction. Original accepted source authority, current approval/owner/stop/access facts and whole reserved control
  gate terminal writes. Independent current body/history and content-free receipt readers use actual canonical origin;
  original receipt audit survives lawful body purge without recreating text. SP-287 supplies separate physical wrappers/custody
  and DL-047 lifetime. The explicitly adopted active updated-v3 Activity/body/control/history views use those current
  canonical readers; separate SP-299 event/audit/input and original SIR replay boundaries preserve accepted effects
  and original terminal meaning without event-built Goal state. GRS-073/SP-304 select the shared current BodyControlV2
  with independent cancellation_pending; every current mutation/read/backup route preserves genuine Stop and cancellation
  effects. No sibling Goal event or Workflow certification closure follows from this prerequisite. These exact Project
  semantic/physical editions remain immutable. GRS-086 requires separately versioned app body/origin/control/history/currentness
  and backup/source siblings as one adopted graph, using real thread/Computer authority. Ordinary updates still
  cannot change goal_id/project_id/thread_id/created_at, including a null binding; GRS-087 supplies conversion by
  linked birth or separate association-owner transaction. For goal.blocked explicitly adopt GRS-1120/SP-1120 and
  for goal.completed adopt GRS-1121/SP-1121; approved exception is separately GRS-1122/SP-1122. All use this one
  body/control metadata CAS, including atomic lifecycle pending and original body receipt; no parallel body writer
  is admitted.
gui_related: true
gui_classification_reason: Preserves exact accepted Goal text, direct Save/approval behavior and authorized history
  visibility through deletion and recovery.
depends_on:
- GRS-048
- GRS-050
- GRS-051
- GRS-054
- GRS-056
- DL-045
- DL-047
unblocks: []
acceptance_criteria:
- Semantic 11/9/7 records and four-state Goal remain exact; hidden control and physical wrappers add no Goal fields.
- Every body writer uses shared ordinary revision/currentness and whole-control CAS; metadata creates no fake objective
  revision.
- Direct Save has null message/approval IDs, completed rejects editing, and approved proposals require exact current
  owner/approval/lineage.
- Pending recovery preserves original accepted intent without raw-source reconstruction and never waives current
  approval/stop/external/access fences.
- Stop defeats continuation immediately despite reservation; pure body receipt grants no event, SIR or completion
  success.
- Current and audit readers authenticate canonical origin and final current facts; deleted text is never recreated
  from receipt/reference evidence.
- Active goal.created Activity/body/history consumption uses the existing canonical readers and original durable
  body/command custody, not a deferred event-built Goal projection or invented checkpoint; passive creation inspection
  retains its separate complete source checks.
- Active goal.updated Activity/control/history uses current SP-287 custody and SP-299 complete original event/audit/input
  composition; no event reconstructs content, supplies action authority or substitutes for a terminal-selected original
  SIR replay epoch.
validation_surfaces:
- Plans/goal_body_custody.schema.json
- Plans/goal_body_custody_fixtures.json
- Plans/goal_updated_consumer_contracts.schema.json
- Plans/goal_updated_consumer_resources.json
- reports/event-authority-20260911/step-08-goal-body-validation.md
- python3 scripts/pm_goal_own_b_oracles.py
risk_class: goal_body_currentness_accepted_history_or_receipt_authority_escape
reasoning_tier: high
context_scope: shared_goal_body_history_custody_only
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_body_custody.schema.json
- Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Goal_Runtime_System.md#GRS-048
- Plans/Goal_Runtime_System.md#GRS-054
- Plans/Goal_Runtime_System.md#GRS-056
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
negative_constraints:
- No Goal title/phase/child/budget/role fields, fifth state, inferred Goal, fabricated accepted lineage or certification
  exception.
- No automatic Goal event adoption/depth, native proof, WorkNode, NodeSeed, readiness or governance seal.
```

The exact schema/static transaction evidence and native obligations are recorded in `reports/event-authority-20260911/step-08-goal-body-validation.md`. Supplied model origin seals, owner/approval observations, rollback sets and transaction captures are test adapters, not new durable authority services. Actual global writer adoption, native canonical origin/authentication, shared CAS/stop priority, coherent restore/tombstone replay and 24-hour/30-day purge enforcement remain `NOT_RUN`; no runtime/depth/readiness/seal claim follows.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-064, ContractName:Plans/storage-plan.md#SP-287, ContractName:Plans/goal_body_custody.schema.json, ContractName:Plans/Decision_Log.md#DL-047, ContractName:Plans/Decision_Log.md#DL-045

## Original Standard certification receipt

GRS-065 defines the minimal original Standard certification prerequisite under DL-045. SP-289 owns its same-family physical custody and explicit role/version installation; CV-340 owns exact schemas and hash bytes. The original current Plans-to-Code `goal_completion_receipt` remains unchanged at `Plans/plans_to_code_handoff.schema.json#/$defs/goal_completion_receipt`. This is the selected Standard source route, not a new Workflow lifecycle or a claim that every certification/exception producer is installed.

### Original issuer and complete decision

The actual owning Workflow controller or assigned canonical artifact owner issues the original typed decision. The existing Planning Run/final audit controller allocation in Planning Wizard remains authoritative; workers, auditors and receipt panels cannot promote their own result to certification. Source identity is its actual resolved ref and schema, not a hardcoded fixture location or a caller permission boolean. The schema and owner/target authorization, current source/workgraph revision and original issuance time must be authenticated before receipt custody.

Resolve the original Workflow's complete required WorkNode, child, validator and acceptance-criterion sets independently from the original workgraph/owner records. **Current issuance applies GRS-052/GRS-075: the complete child-Goal/GoalRun requirement set and child-receipt arrays must be authentically empty.** Nonempty or unknown original requirements reject before certification/capture or current-writer replay; never drop a child edge or substitute an empty array. Require exact Project/Goal/GoalRun/receipt identity and scope, source ref, original certifier authority for that target, original tier and graph revision/hash. Each required WorkNode receipt validates against the original canonical `worknode_completion_receipt`, names the expected WorkNode and is complete without unresolved findings. The retained historical child-receipt grammar binds its original parent and child Goal/GoalRun and result only for original historical interpretation; it supplies no current parent-completion authority. Each validator's actual source record validates against `validator_outcome`, joins its expected source ref/ID, passed status and evidence; every required criterion has satisfied disposition and evidence. Missing/extra/duplicate/foreign/failed records reject.

The original Workflow's eight booleans (`all_worknodes_terminal`, `all_tests_passed_or_dispositioned`, `source_control_receipts_valid`, `no_active_blockers`, `rollback_requirements_satisfied`, `safe_point_requirements_satisfied`, `no_stale_plan_workgraph_currentness_mismatch`, `auditor_passed`) are actually true, with valid original referenced source/runtime/admission evidence; setting flags in a supplied object is insufficient. Its final source state is `clean` or `intentionally_preserved`, decision is `certified`, and unresolved risks are empty. Actual original authority checks bind the certifier and GoalRun, and original issuance/observation chronology is valid without rewriting timestamp spelling or precision.

The original typed receipt retains the exact source/graph/authority hashes and refs, acceptance dispositions, changed artifacts, validator outputs and their source bindings, complete child/WorkNode requirements, certifier identity, original time and decision. Independently project those complete fields from the actual original owner records before copy/serialization. Compare the issuer return and full pending Storage row against that projection, and include actual origin evidence as well as source values in the final complete owner guard. A correct detached receipt hash never substitutes for actual owner authorization or canonical origin.

### Standard scope and truthful exceptions

The newly bound route is exactly `certification_tier = standard`, `final_certifier_decision = certified`, truthful label `certified`, no unresolved risks or exception approvals, and passing validators. The existing D-R18 branch `certified_with_approved_exception`, approval/residual-risk evidence and truthful `completed_with_approved_verification_exception` remain semantically preserved in CV-340. They are excluded from this Standard writer. An approved testing restriction or incomplete-item disposition alone supplies neither an original final Workflow decision nor an automated pass. The selected Plans-to-Code Standard source has no exception decision. GRS-1122 and EP-1120 separately define the newly authored original exception/waiver source and result mapping under DL-081; actual installation remains required. This prerequisite does not widen the Standard source enum or revoke D-R18's distinction.

The broad generic v1 receipt grammar and all original kinds/tiers keep their own meaning. A string `accepted`, a receipt kind, worker success, a body mutation receipt, a projected state or an event observation is not the original Standard receipt. Actual original receipt durability precedes D-R18's eventual `provisional_success|verifying -> certified` GoalRun transition/event; projection follows append. This prerequisite performs neither transition nor event append.

### Body, event and retained disclosure boundaries

The four-state text-first Goal remains under GRS-064; Workflow GoalRun status is separate. Each future event producer must explicitly compose the actual body/control/history/origin, current access/deletion/cancellation/stop/owner state, source Workflow decision, original input, exact event and shared first-AppendReceipt authority. It must use the shared body CAS/reservation interface and complete final joint guard, not a parallel Goal mutation engine. D-R09 evidence association still requires a pre-existing receipt and changes evidence only. No Goal objective/state/revision/history is changed by this receipt-only prerequisite, and no current state is inferred from retired Goal states.

After genuine admission, SP-289's retained reader returns exact original content-free certification metadata from actual canonical custody without reacquiring disposed original Workflow controls or deleted Goal text. Current permission to disclose and native row origin remain required; original permission to issue is retained as evidence, not current action permission. Existing generic views may read the exact compatibility component without claiming Standard proof. Receipt loss cannot be repaired into success from raw events or generic accepted markers. DL-047 body/content lifetime and the existing receipt authority lifetime remain separate; refs create no new content hold.

The fixtures establish bounded original-source and retained-read relationships only. Supplied Workflow/graph/child/validator owner envelopes are test seams, not new durable source families, native authorization services or original-source retention requirements. The initial fixture's generic-shaped component does not prove native absence of its same-key destination. Native original issuance/authentication, actual Standard role installation, complete validator/runtime gates, durability, event producer and GoalRun/body publication remain NOT_RUN; see `reports/event-authority-20260911/step-08-certified-custody-validation.md`.

### GRS-065 - Original Standard Workflow Certification Decision

```yaml
plan_unit_id: GRS-065
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Original Standard certification comes from the actual owning Workflow controller or assigned canonical
  artifact owner and complete independently resolved source, target authority, workgraph, validator, WorkNode and
  acceptance evidence, with authentically empty current child-Goal requirements under GRS-052/GRS-075 and unchanged
  historical receipt grammar. The Original Standard certification receipt contract preserves its immutable decision
  and truthful labels through SP-289 custody, keeps existing generic receipts and exception semantics separate,
  and grants no Goal/body/event action. This exact historical/Project Workflow source edition remains Project-bound
  and unchanged in its schema, hashes and original predicates. Ordinary application Goal continuation is GRS-086
  and cannot synthesize this Workflow/WorkGraph/WorkNode/certification evidence. An app-needed source/event requires
  its own complete admitted sibling rather than casting a null Project into this contract; native proof remains
  separate. DL-081 exception materialization is separately GRS-1122/EP-1120/HITL-1120/PS-1120/SIR-1120/CV-1122/SP-1122.
  This Standard writer and its source enums stay clean-only.
gui_related: false
gui_classification_reason: Defines internal original certification metadata, custody and owner interfaces; no GUI
  presentation is specified.
depends_on:
- GRS-042
- GRS-064
- CV-288
- CV-340
- DL-045
unblocks: []
acceptance_criteria:
- The actual original source and certifier/target/scope/revision/time evidence independently establish every required
  dependency and Standard final decision.
- Original issuer/Storage outputs exactly match actual complete source projection and remain guarded through final
  current owner/origin checks.
- Generic accepted markers, worker success and body receipts never substitute for original Standard certification.
- Current original child-Goal requirements and both stored child-receipt arrays are authenticated empty; nonempty
  or unknown input refuses without rewriting it, while retained grammar stays exact.
- D-R18 exception/waiver semantics stay distinct and unavailable through this Standard route; no new policy or source
  enum is granted.
- Receipt disclosure preserves original metadata after lawful source/body disposal and grants no current action,
  event proof or Goal/GoalRun transition.
validation_surfaces:
- Plans/goal_certification_custody.schema.json
- Plans/goal_certification_custody_fixtures.json
- Plans/goal_receipt_version_routes.json
- reports/event-authority-20260911/step-08-certified-custody-validation.md
- python3 scripts/pm_goal_own_b_oracles.py
risk_class: false_certification_or_lost_original_decision_authority
reasoning_tier: high
context_scope: original_standard_workflow_certification
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/storage_value_registry.json
node_compile_hint:
  mode: original_standard_workflow_certification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- reports/event-authority-20260911/step-08-certified-custody-checks.json
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
negative_constraints:
- Do not infer certification from an accepted marker, worker success, body receipt, event or projection.
- Do not claim native installation, event/body publication, exception authority or complete event depth from this
  prerequisite.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
```

## Original Goal creation command settlement

The existing `cmd.chat.goal.start` operation uses CV-341's exact `GoalStartRequestV2` and `GoalStartResultV2`, SIR-048's original source and SP-294's joined body/command custody. Original user creation authority, accepted source surfaces and exact objective text retain their existing Goal owner rules. Neither normalized request shape, matching digest, public registration, acknowledged dispatch nor an isolated body receipt establishes the complete creation result.

The actual original Goal builder commits revision 1 and its original SP-287 receipt once. Pending publication continues that same accepted body, original source, original event and first receipt. The source/event/result chain is acyclic: original body transaction, original shared event/first receipt, then actual immutable SIR/result settlement. It creates no durable pre-body objective copy or Goal reservation and never asks an event to contain its own future first receipt.

A successful command result proves the accepted original body revision, original `goal.created` EventRecord/first AppendReceipt, and actual terminal command outcome/result. It proves creation, not objective completion or workflow certification. Original first continuation is eligible only after that successful creation result has actually settled and all existing current Goal state, thread/run, permission, availability and Stop rules also allow it. Stop wins at the final original dispatch boundary. No fifth Goal state, invented blocked reason, automatic Goal resume or inferred scheduler/host permission follows from pending or terminal unknown custody.

Rejection or proven no-effect before original body admission writes no body/revision. After a valid joined body commit, a later unresolved or refused event/result operation preserves the already accepted original revision and pending custody, emits no success-shaped receipt, and creates no additional revision. Genuine earlier effects are not rolled back. An immutable original terminal no-effect or unknown result cannot be retried into a successful creation under its original command identity.

The active `goal.created` v3 payload preserves content-free revision/currentness/body-receipt/source references; the exact prior whole-v2 decoder retains historical interpretation without reviving retired structured objectives, budgets or child Goals. This start prerequisite does not materialize current event traversal, a durable projector/checkpoint, `goal.updated`, other Goal commands/events, or product runtime eligibility. Existing command controls remain subject to their full central-registration/wiring/readiness requirements.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-064, ContractName:Plans/Contracts_V0.md#CV-341, ContractName:Plans/storage-plan.md#SP-294, ContractName:Plans/Shared_Integration_Runtime.md#SIR-048, ContractName:Plans/Decision_Log.md#DL-047

## GRS-066 - Original Goal creation command settlement

```yaml
plan_unit_id: GRS-066
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Original text-only Goal creation settles its accepted revision, original goal.created event/first
  receipt and immutable command result once. A body accepted before later refusal remains preserved;
  successful creation settlement plus all current Goal/run/thread/permission/Stop rules precedes first
  continuation without a new Goal state or objective-completion claim. The complete application sibling
  selects explicit null-Project scope and actual thread/Computer under GRS-086, retaining original
  acceptance/current source/control/Stop/partial-effect/replay predicates. GRS-087 conversion cannot
  mutate ordinary immutable body or association inputs; each live writer/read/backup edge adopts the
  selected app edition or stays disabled.
gui_related: false
gui_classification_reason: Defines original internal command/source/body/event/result and retained audit authority
  without a visual surface.
depends_on:
- GRS-064
- CV-341
- SP-294
- SIR-048
- DL-047
unblocks: []
acceptance_criteria:
- The sole existing start command/handler consumes exact central request/result definitions and genuine original
  creation authority.
- Revision 1 is admitted once, followed by original shared event/first receipt and then actual source/result settlement
  without a receipt bootstrap cycle.
- Creation success is distinct from objective completion and certification; pending or terminal unknown grants no
  first-continuation authority.
- Final dispatch observes actual settled creation and current Goal/run/thread/permission/Stop rules, with Stop taking
  precedence.
- Pre-admission no-effect writes no revision; later refusal preserves the accepted original revision/custody and
  emits no success-shaped receipt or extra revision.
- Active-v3 creation and whole-retained-v2 historical meaning stay separate; other events, commands, projectors
  and native runtime remain independently unclosed.
validation_surfaces:
- reports/event-authority-20260911/step-08-goal-start-validation.md
- Plans/goal_start_command_custody.schema.json
- Plans/goal_runtime_contracts.schema.json
- Plans/event_payloads/goal_runtime/goal_created.schema.json
- Plans/goal_start_command_contract_fixtures.json
risk_class: false_original_goal_creation_or_lost_command_custody
reasoning_tier: high
context_scope: original_goal_start_command_integration
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_start_command_custody.schema.json
- Plans/storage_value_registry.json
node_compile_hint:
  mode: original_goal_start_prerequisite_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "reports/event-authority-20260911/step-08-goal-start-validation.md"
  - "Plans/Decision_Log.md#DL-047"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
- Do not infer original authority from unchanged invalid values, selected helper results, hashes, schema registration
  or installed-role declarations.
- Do not reconstruct disposed objective/source values, roll back genuine earlier effects, restamp first receipts
  or retry an immutable terminal command.
- Do not claim native installation/dispatch/restore, current event traversal/checkpoint coverage, complete event
  depth, readiness or governance clearance.
```

<a id="passive-goal-creation-observation"></a>
## Passive original Goal creation observation

GRS-067 defines the semantic limit of SP-298's internal passive reader. Its eight-field observation identifies the exact original creation event, global sequence, payload version, Project/Goal/thread, occurrence and creation revision. Active-v3 requires revision 1 and independent original body-mutation receipt plus whole shared event/first-receipt custody. The reader discloses no objective, legacy payload, account/provider identity or dereferenced source content. Whole-v2 retains its complete historical schema and original meaning; it does not acquire v3 receipts or current retired Goal behavior.

An already issued original creation event can be observed while its command remains pending. That observation proves neither the command's terminal success nor first-continuation eligibility. GRS-066's original successful creation settlement and all current Goal/thread/run/permission/Stop requirements remain the separate dispatch prerequisite. Every page and member reply has `action_authority=none`.

The independent original command-member role accepts only the exact explicit SP-294 command key plus `#/owner_result` or `#/creation_receipt`. Its actual retained physical owner and audit route resolve the original result without reacquiring disposed Goal source inputs. Pending is `member_pending`; a creation receipt exists only for an original succeeded terminal. Terminal unknown or no-effect may retain their truthful owner result but cannot provide a success receipt. No reverse event lookup or command-key guess supplies command identity.

This bounded passive facet has no durable checkpoint, projector, cursor retention policy, GUI or Goal action. SP-278 remains mandatory for current event traversal; native implementation and complete Goal-family depth remain separate. It grants no current `goal.updated` consumer or other Goal event support.

### GRS-067 - Passive Creation Observation And Independent Command Result

```yaml
plan_unit_id: GRS-067
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Passive original creation observations expose only the exact eight content-free fields
  and no action authority; independently retained command members preserve pending, succeeded, terminal-unknown
  and no-effect meaning without granting Goal continuation or mutation.
gui_related: false
gui_classification_reason: Defines internal passive read formats and owner publication boundaries without
  visual presentation.
depends_on:
- GRS-066
- SP-298
unblocks: []
acceptance_criteria:
- Active-v3 creation revision 1 joins exact event/body/first-receipt custody; whole-v2 retains its complete
  historical meaning and independently required original witness.
- Objective text, legacy payload content, account/provider identity and dereferenced source content are
  absent from observations.
- An issued event may be observed before command settlement; it supplies no terminal success, continuation
  eligibility or Goal action.
- Explicit original command identity selects only owner_result or creation_receipt; pending and non-success
  receipt cases remain unavailable without execution or key inference.
- Original retained command audit remains independent of current generic source and disposed source inputs,
  with complete applicable final resource and audit checks.
- No durable projector/checkpoint, GUI, TTL, broader Goal reader or native readiness is established.
validation_surfaces:
- Plans/goal_created_reader_contracts.schema.json
- Plans/goal_created_reader_contracts/command-members.json
- reports/event-authority-20260911/step-08-goal-reader-validation.md
risk_class: event_observation_misrepresented_as_goal_action
reasoning_tier: high
context_scope: passive_goal_creation_observation
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_created_reader_contracts.schema.json
- Plans/goal_created_reader_contracts/command-members.json
node_compile_hint:
  mode: passive_reader_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/storage-plan.md#SP-278
- Plans/storage-plan.md#SP-286
- Plans/storage-plan.md#SP-294
- Plans/Goal_Runtime_System.md#GRS-066
negative_constraints:
- Do not grant Goal mutation, source issuance, event append, checkpoint publication or action authority
  from this passive facet.
- Do not infer native installation, complete event depth, runtime readiness or governance closure from
  resource bytes or bounded offline observations.
owner_hints:
- Plans/storage-plan.md
- Plans/Goal_Runtime_System.md
- Plans/Release_Supply_Chain.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-067, ContractName:Plans/Goal_Runtime_System.md#GRS-066, ContractName:Plans/storage-plan.md#SP-298, ContractName:Plans/storage-plan.md#SP-294

<a id="original-goal-objective-update-acceptance-and-settlement"></a>
## Original Goal objective update acceptance and settlement

GRS-068 adopts active `goal.updated` v3 for the existing complete objective replacement command. It supersedes current-write interpretation of D-R14, the old delta/child/budget minima and their common-v2 envelope assumptions only for this exact family. Whole-v2 remains an exact historical reader resource under `legacy_v2_reader`; historical validation confers no current retired field or state. Other Goal/GoalRun families require their own adjudication.

### Existing acceptance and independent authorities

GRS-064, SP-287 and DL-047 remain controlling. Update replaces the complete exact objective string, including empty text and original whitespace, with at most 4,000 Unicode scalars and no surrogate code points. Direct Save is actual original user acceptance (`user_direct`, null source_message_id and approval_id), without another confirmation. Agent mutation requires the actual explicit user instruction plus the existing approval host's still-valid resolution bound to this Goal, expected ordinary revision/currentness and whole replacement text; its source_message_id and approval_id are genuine nonnull originals. Mere route/source_surface strings, caller refs or a matching text digest are never authority. Active/paused/blocked permit edit; completed rejects. The accepted active replacement affects the next continuation boundary; it neither changes a running turn nor resumes a paused/blocked Goal or defeats host Stop.

The existing `owner.goal.body.mutation@1.0.0` remains the only body writer. SIR remains the original command identity/outcome owner. Goal Runtime authenticates original accepted-change/origin predicates. Storage authenticates original installed physical custody, CAS, retained origin, transaction and first publication evidence. No update-specific body issuer, cloned approval host, peer outcome producer or start source grant exists under this contract.

`cmd.chat.goal.propose_update` is separately read-only and uses HITL-1130/PS-1130/SIR-1130/SP-1130/CV-1130's newly authored exact U1-U7 provider and closed GoalUpdateProposalRequest / ApprovalRequest. The agent route stays handler_unavailable until that provider is genuinely installed and authenticated at its actual original boundaries. Direct Save remains independently accepted without another confirmation.


SP-299 defines the complete original source → reservation → body commit → frozen event input → shared first publication → SIR terminal sequence. Only the body owner accepts revision n+1 and one matching accepted objective revision/origin, preserving exact identity and created_at. The previous accepted objective hash can predate ordinary metadata revisions; do not substitute the immediately preceding ordinary revision. Empty and unchanged text remain full accepted updates under existing revision rules. A complete body transaction can succeed before event/result settlement becomes unknown; this preserves the accepted body rather than rolling it back or representing a partial body write.

The resulting `goal.updated` observation records only the actual original accepted change, before/after body facts, predecessor and original body/source evidence. It never grants continuation, edits a bound Plan, repairs approval, resumes a paused/blocked Goal or overrides Stop. Existing GoalPlanBinding epoch fencing and material-conflict safe-stop behavior remain independently required. A later current Goal edit cannot rewrite this operation's original event input. Final body admission rechecks actual current source/approval/owner/Stop/access/deletion/origin; later factual event/result settlement has no further body-write authority.

The actual approval owner adopts U1-U7's exact newly authored capture/resolution contract. Actual native installation and complete original source evidence remain required before agent-proposed mutation is available. Direct user Save keeps its existing acceptance without another confirmation.

The two update-only retained audit/input readers have SP-299's distinct precise selectors and final visibility predicates. GRS-064/SP-299 independently adopt the named current Activity/body/control/history consumers and selected active-v3 event inspection; audit/input declarations and Goal-created profiles do not supply that authority. These actual consumers have no additional event-derived Goal state or durable checkpoint. The remaining Goal families, actual agent approval provider and native dispatcher/source/transaction/read-release/runtime evidence remain independent obligations.

### GRS-068 - Original Objective Update Acceptance And Effect Settlement
```yaml
plan_unit_id: GRS-068
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  The existing complete Goal objective replacement accepts authentic direct Save or the existing original
  approved agent source, uses only the shared Goal body writer and preserves each original accepted effect
  through later event/result settlement without granting continuation or changing approved Plan behavior.
  Current updated-v3 consumer composition follows the separately adopted canonical body/control/history,
  selected-event/audit/input and immutable original replay owners without deriving state from an event.
  The complete application sibling selects explicit null-Project scope and actual thread/Computer under
  GRS-086, retaining original acceptance/current source/control/Stop/partial-effect/replay predicates.
  GRS-087 conversion cannot mutate ordinary immutable body or association inputs; each live
  writer/read/backup edge adopts the selected app edition or stays disabled.
gui_related: false
gui_classification_reason: Defines existing-command source, event, storage and result publication without
  a new visual surface.
depends_on:
- GRS-064
- GRS-066
- SP-299
- SIR-049
- CV-342
- DL-047
unblocks: []
acceptance_criteria:
- Direct Save is acceptance without reconfirmation; agent replacement requires actual explicit instruction
  and current original approval bound to exact Goal/revision/currentness/text.
- The complete exact objective including empty/unchanged text uses the existing 4000-scalar rule; no trim,
  partial patch, hidden rewrite or no-op shortcut is allowed.
- Active/paused/blocked permit existing edit semantics and completed rejects; next-continuation, Stop
  and bound-Plan conflict/epoch rules stay independently controlling.
- Original source and independent producer preparedness precede pending reservation; future body/event
  receipts cannot bootstrap source acceptance.
- The sole shared body transaction writes n+1 and one accepted revision/origin with the actual latest
  objective predecessor, preserving immutable identity and history.
- A genuine body commit survives later refusal or unknown publication; event/result recovery cannot create
  another revision, rerun acceptance or override immutable terminal history.
- Active-v3 interpretation replaces only this family's retired delta/child/budget write assumptions while
  preserving the entire historical v2 resource.
- Audit/input readers remain distinct from current canonical body/control/history, selected active-v3 event inspection
  and original immutable command replay; all use their own complete source and after-helper final release.
- Actual approval provider and native installation/implementation/evidence remain separate prerequisites; this composition
  creates no additional durable projector/checkpoint.
validation_surfaces:
- Plans/goal_current_writer_oracle_fixtures.json
- python3 scripts/pm_goal_current_writer_oracles.py
- Plans/goal_update_command_custody.schema.json
- Plans/goal_update_schema_resources.json
- reports/event-authority-20260911/step-08-goal-update-validation.md
- reports/event-authority-20260911/step-08-goal-update-checks.json
risk_class: false_original_update_or_lost_accepted_effect
reasoning_tier: high
context_scope: original_goal_objective_update_acceptance
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_update_command_custody.schema.json
node_compile_hint:
  mode: original_goal_update_prerequisite_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-039"
  - "Plans/Decision_Log.md#DL-045"
  - "Plans/Decision_Log.md#DL-047"
  - "Plans/Goal_Runtime_System.md#GRS-064"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
- Do not infer accepted source or native atomicity from a schema, copied owner map, result-shaped value
  or fixture.
- Do not reconstruct disposed input, change original terminal outcomes, borrow creation authority or claim
  current event-consumer depth.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Shared_Integration_Runtime.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly `goal.updated` adopts `GRS-1130`, `SP-1132` and `ATS-1116` with complete original `W1` boundaries in `Plans/goal_own_c_contracts/protocol.md`. This is newly authored contract work; the full inherited-root oracle corpus remains an explicit integration obligation, not native execution evidence.


Amended 2026-11-04 (DL-045 depth): the goal.updated v3 event ID and event idempotency key follow SP-421.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-068, ContractName:Plans/storage-plan.md#SP-299, ContractName:Plans/Shared_Integration_Runtime.md#SIR-049, ContractName:Plans/Contracts_V0.md#CV-342

### GRS-069 - Exact historical goal.progressed contract

```yaml
plan_unit_id: GRS-069
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: For exactly goal.progressed, Every D-R08 allowed state pair requires scheduled/running/repairing/verifying,
  absent from the exclusive current Goal lifecycle. Its mandatory TaskDelta is Goal-owned task progress, while the
  current Goal Activity owner explicitly assigns progress to To-Dos and transcript and forbids a Goal task tracker.
  This individual semantic conflict establishes this exact-family current-writer prohibition; omission from the
  required-name list is not the reason. The unchanged registered v2 resource is historical validation only, and
  every current writer is refused before dedupe/CAS/outbox/append. SP-300 owns the sole newly specified ephemeral
  historical reader with complete SP-278 source authority and independently preserved original semantics; no current
  Goal state or durable effect is derived.
gui_related: true
gui_classification_reason: This exact historical event cannot populate current Goal lifecycle or task/child controls.
split_recommended: false
depends_on:
- GRS-048
- GRS-055
- DL-039
unblocks: []
acceptance_criteria:
- Current schema-valid `goal.progressed` append is refused before dedupe/CAS/append with no state, receipt, provider,
  Usage, scheduling, Goal or workflow effect. A current blocked/active/paused Goal, a To-Do transition, an unchanged
  fingerprint, or a schema-valid old running pair cannot authorize a current append. Historical task IDs do not
  become active To-Dos, Goal children or percentages.
- Given an actually lawfully admitted original historical event, its complete source and original applicable owner
  proof, the exact historical reader returns that original value with verified historical provenance under a current
  full SP-278 token and permitted disclosure. This is a normative conditional oracle, not a claim that such an instance
  exists.
- Missing original required predecessor/receipt/source/decision proof reports unresolved historical validation;
  current data cannot invent it. Invalid envelope/payload/source rejects truthful inspection without this read writing
  quarantine or a checkpoint.
- A same-generation nonmatching append, changed root/anchor/frontier/source, access/deletion/hold/maintenance change
  or post-helper candidate alteration invalidates the read before disclosure. No helper runs after the final actual-owner
  guard.
- Repeated lookup changes no durable state; reader withdrawal returns unavailable while preserving exact original
  custody. Lawfully removed required source yields unavailable, not payload reconstruction.
validation_surfaces:
- Plans/goal_progressed_history_contract_fixtures.json
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/event_payloads/goal_runtime/goal_progressed.schema.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
- Plans/event_record_index_checkpoint.schema.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_progressed_historical_authority_confusion
reasoning_tier: high
context_scope: goal_progressed_historical_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: historical_source_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-052
- Plans/Goal_Runtime_System.md#goal-and-goalrun-payload-minima
preserved_exact_tokens:
- goal.progressed
- pm.goal_runtime_event.goal_progressed.schema.v2
- storage.goal_progressed_history_read.v1@1.0.0
- D-R08
- RP-AUTHORITY-INDEFINITE
- none_required
negative_constraints:
- No current writer, event-derived Goal state, retired topology/role/stage, new event admission, historical byte
  rewriting, or original-admission inference from schema/hash/timestamp.
- No durable reader effect, family checkpoint, read-triggered recovery/quarantine, native proof, WorkNode/readiness
  admission or governance seal.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
```

Every D-R08 allowed state pair requires scheduled/running/repairing/verifying, absent from the exclusive current Goal lifecycle. Its mandatory TaskDelta is Goal-owned task progress, while the current Goal Activity owner explicitly assigns progress to To-Dos and transcript and forbids a Goal task tracker. This individual semantic conflict establishes this exact-family current-writer prohibition; omission from the required-name list is not the reason.

For exactly `goal.progressed`, retain the registered `event-family-goal-progressed@2.0.0` and whole unchanged `Plans/event_payloads/goal_runtime/goal_progressed.schema.json#` (`pm.goal_runtime_event.goal_progressed.schema.v2`) for exact historical interpretation only. The current Goal owner admits no producer, command, host callback, retry, recovery callback, upgrader or timer that appends this exact event. Reject before dedupe success, CAS, outbox or append even when the historical schema validates, an original idempotency key matches or a current workflow has superficially similar behavior. A retained historical lookup is a separate read path and cannot become current-write replay.

Current work status remains with ToDoController and ordinary transcript; loop/no-progress taxonomy remains Run_Modes. No payload or alias is translated to todo.updated, todo.status_changed or any workflow event by this exact owner contract.

Preserve exact progress_fingerprint, disjoint nonempty TaskDelta union, status_before/status_after, complete artifact_hashes, optional repeat_count and no_progress_marker. Preserve the four old pairs; repeated count >=2 requires matching continuation count and unchanged-artifact evidence. A repeated fingerprint never disguises no progress. Original current-state and source/CAS proof may be unresolved; do not manufacture it.

This ruling does not widen the four-state Goal, reintroduce Goal title/task/phase/tranche/child/budget/role structure, add a workflow obligation, or alter any other exact event's disposition. It grants no current body/revision/receipt/GoalRun effect. Historical bytes are never rewritten, stripped, rehashed as a new payload, promoted to active state or used to infer new original admission. A future semantic successor requires a separate explicit owner contract and central admission; none is supplied here.

The exact reader is `storage.goal_progressed_history_read.v1@1.0.0` under SP-300. CV-343 applies this qualification to the schema roster and original minima. Existing original acceptance examples are historical conditional oracles only. No historical positive instance, native producer/reader or event-depth verdict is claimed.

Amended 2026-11-04 (DL-045 depth): SP-300 adopts SP-420 for the original admission proof of `goal.progressed` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_progressed_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_progressed_history_answer` and `Plans/goal_progressed_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/storage-plan.md#SP-300, ContractName:Plans/Contracts_V0.md#CV-343, ContractName:Plans/Decision_Log.md#DL-039

### GRS-070 - Exact historical goal.replanned contract

```yaml
plan_unit_id: GRS-070
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: For exactly goal.replanned, D-R10 requires affected_child_goal_ids and child_decisions and commits
  through replanning. Current Goal prohibits child topology and stages; its approved text replacement is the separate
  goal.updated owner path. Workflow workgraph/replanning stays with the workflow, not Goal. Each prohibition directly
  addresses this row rather than relying on another retired event. The unchanged registered v2 resource is historical
  validation only, and every current writer is refused before dedupe/CAS/outbox/append. SP-301 owns the sole newly
  specified ephemeral historical reader with complete SP-278 source authority and independently preserved original
  semantics; no current Goal state or durable effect is derived.
gui_related: true
gui_classification_reason: This exact historical event cannot populate current Goal lifecycle or task/child controls.
split_recommended: false
depends_on:
- GRS-048
- GRS-052
- GRS-068
- DL-039
unblocks: []
acceptance_criteria:
- Current schema-valid `goal.replanned` append is refused before dedupe/CAS/append with no state, receipt, provider,
  Usage, scheduling, Goal or workflow effect. Current material objective change or workflow replan cannot append
  this exact old Goal event, and missing original child/evidence/currentness facts cannot be backfilled with present
  workflow state.
- Given an actually lawfully admitted original historical event, its complete source and original applicable owner
  proof, the exact historical reader returns that original value with verified historical provenance under a current
  full SP-278 token and permitted disclosure. This is a normative conditional oracle, not a claim that such an instance
  exists.
- Missing original required predecessor/receipt/source/decision proof reports unresolved historical validation;
  current data cannot invent it. Invalid envelope/payload/source rejects truthful inspection without this read writing
  quarantine or a checkpoint.
- A same-generation nonmatching append, changed root/anchor/frontier/source, access/deletion/hold/maintenance change
  or post-helper candidate alteration invalidates the read before disclosure. No helper runs after the final actual-owner
  guard.
- Repeated lookup changes no durable state; reader withdrawal returns unavailable while preserving exact original
  custody. Lawfully removed required source yields unavailable, not payload reconstruction.
validation_surfaces:
- Plans/goal_replanned_history_contract_fixtures.json
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/event_payloads/goal_runtime/goal_replanned.schema.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
- Plans/event_record_index_checkpoint.schema.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_replanned_historical_authority_confusion
reasoning_tier: high
context_scope: goal_replanned_historical_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: historical_source_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-052
- Plans/Goal_Runtime_System.md#goal-and-goalrun-payload-minima
preserved_exact_tokens:
- goal.replanned
- pm.goal_runtime_event.goal_replanned.schema.v2
- storage.goal_replanned_history_read.v1@1.0.0
- D-R10
- RP-AUTHORITY-INDEFINITE
- none_required
negative_constraints:
- No current writer, event-derived Goal state, retired topology/role/stage, new event admission, historical byte
  rewriting, or original-admission inference from schema/hash/timestamp.
- No durable reader effect, family checkpoint, read-triggered recovery/quarantine, native proof, WorkNode/readiness
  admission or governance seal.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
```

D-R10 requires affected_child_goal_ids and child_decisions and commits through replanning. Current Goal prohibits child topology and stages; its approved text replacement is the separate goal.updated owner path. Workflow workgraph/replanning stays with the workflow, not Goal. Each prohibition directly addresses this row rather than relying on another retired event.

For exactly `goal.replanned`, retain the registered `event-family-goal-replanned@2.0.0` and whole unchanged `Plans/event_payloads/goal_runtime/goal_replanned.schema.json#` (`pm.goal_runtime_event.goal_replanned.schema.v2`) for exact historical interpretation only. The current Goal owner admits no producer, command, host callback, retry, recovery callback, upgrader or timer that appends this exact event. Reject before dedupe success, CAS, outbox or append even when the historical schema validates, an original idempotency key matches or a current workflow has superficially similar behavior. A retained historical lookup is a separate read path and cannot become current-write replay.

Current objective replacement remains GRS-068/CV-342/SP-299; workflow WorkGraph generation and affected WorkNode disposition remain with the actual workflow and separately governed goal_run.replanned. This exact owner contract creates no alias, conversion or requirement to emit that sibling.

Preserve all original interruption classes, impact_summary, exact affected-child/decision correspondence, affected_worknode_refs, remaining-evidence currentness, new_revision equality and seven admitted next_action branches. Original transient replanning and committed successor are historical interpretation only. Preserve historical child scope/decision objects without rebuilding topology or commandeering real WorkNodes.

This ruling does not widen the four-state Goal, reintroduce Goal title/task/phase/tranche/child/budget/role structure, add a workflow obligation, or alter any other exact event's disposition. It grants no current body/revision/receipt/GoalRun effect. Historical bytes are never rewritten, stripped, rehashed as a new payload, promoted to active state or used to infer new original admission. A future semantic successor requires a separate explicit owner contract and central admission; none is supplied here.

The exact reader is `storage.goal_replanned_history_read.v1@1.0.0` under SP-301. CV-344 applies this qualification to the schema roster and original minima. Existing original acceptance examples are historical conditional oracles only. No historical positive instance, native producer/reader or event-depth verdict is claimed.

Amended 2026-11-04 (DL-045 depth): SP-301 adopts SP-420 for the original admission proof of `goal.replanned` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_replanned_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_replanned_history_answer` and `Plans/goal_replanned_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/storage-plan.md#SP-301, ContractName:Plans/Contracts_V0.md#CV-344, ContractName:Plans/Decision_Log.md#DL-039

### GRS-071 - Exact historical goal.stopped contract

```yaml
plan_unit_id: GRS-071
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: For exactly goal.stopped, D-R12 necessarily commits stopped Goal state, and may carry child settlements.
  Current Goal state has no stopped; manual Stop/Pause latches the host stop epoch and pauses continuation while
  workflow-owned records retain their own owners. The state contradiction alone is sufficient even in the before_mutation
  branch with empty settlement arrays. The unchanged registered v2 resource is historical validation only, and every
  current writer is refused before dedupe/CAS/outbox/append. SP-302 owns the sole newly specified ephemeral historical
  reader with complete SP-278 source authority and independently preserved original semantics; no current Goal state
  or durable effect is derived.
gui_related: true
gui_classification_reason: This exact historical event cannot populate current Goal lifecycle or task/child controls.
split_recommended: false
depends_on:
- GRS-048
- GRS-051
- DL-039
unblocks: []
acceptance_criteria:
- Current schema-valid `goal.stopped` append is refused before dedupe/CAS/append with no state, receipt, provider,
  Usage, scheduling, Goal or workflow effect. A user Stop, cleared dependency, quota reset, execution window, recovery
  receipt or retained resumable=true never authorizes current stopped Goal state, resume/stop-epoch clearing or
  a new settlement/receipt.
- Given an actually lawfully admitted original historical event, its complete source and original applicable owner
  proof, the exact historical reader returns that original value with verified historical provenance under a current
  full SP-278 token and permitted disclosure. This is a normative conditional oracle, not a claim that such an instance
  exists.
- Missing original required predecessor/receipt/source/decision proof reports unresolved historical validation;
  current data cannot invent it. Invalid envelope/payload/source rejects truthful inspection without this read writing
  quarantine or a checkpoint.
- A same-generation nonmatching append, changed root/anchor/frontier/source, access/deletion/hold/maintenance change
  or post-helper candidate alteration invalidates the read before disclosure. No helper runs after the final actual-owner
  guard.
- Repeated lookup changes no durable state; reader withdrawal returns unavailable while preserving exact original
  custody. Lawfully removed required source yields unavailable, not payload reconstruction.
validation_surfaces:
- Plans/goal_stopped_history_contract_fixtures.json
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/event_payloads/goal_runtime/goal_stopped.schema.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
- Plans/event_record_index_checkpoint.schema.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_stopped_historical_authority_confusion
reasoning_tier: high
context_scope: goal_stopped_historical_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: historical_source_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-052
- Plans/Goal_Runtime_System.md#goal-and-goalrun-payload-minima
preserved_exact_tokens:
- goal.stopped
- pm.goal_runtime_event.goal_stopped.schema.v2
- storage.goal_stopped_history_read.v1@1.0.0
- D-R12
- RP-AUTHORITY-INDEFINITE
- none_required
negative_constraints:
- No current writer, event-derived Goal state, retired topology/role/stage, new event admission, historical byte
  rewriting, or original-admission inference from schema/hash/timestamp.
- No durable reader effect, family checkpoint, read-triggered recovery/quarantine, native proof, WorkNode/readiness
  admission or governance seal.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
```

D-R12 necessarily commits stopped Goal state, and may carry child settlements. Current Goal state has no stopped; manual Stop/Pause latches the host stop epoch and pauses continuation while workflow-owned records retain their own owners. The state contradiction alone is sufficient even in the before_mutation branch with empty settlement arrays.

For exactly `goal.stopped`, retain the registered `event-family-goal-stopped@2.0.0` and whole unchanged `Plans/event_payloads/goal_runtime/goal_stopped.schema.json#` (`pm.goal_runtime_event.goal_stopped.schema.v2`) for exact historical interpretation only. The current Goal owner admits no producer, command, host callback, retry, recovery callback, upgrader or timer that appends this exact event. Reject before dedupe success, CAS, outbox or append even when the historical schema validates, an original idempotency key matches or a current workflow has superficially similar behavior. A retained historical lookup is a separate read path and cannot become current-write replay.

Current Goal Stop/Pause follows GRS-051 and cmd.chat.goal.pause; required goal.paused remains under its own central registration/admission. Actual Workflow stopping, safe points, tool settlement and goal_run.stopped remain separately owned. No automatic alias from goal.stopped to goal.paused or goal.cancelled.

Preserve original stop_reason_code, four interruption_boundary values, child_settlement_refs, tool_settlement_refs, resumable and conditional safe_point_ref. before_mutation has empty settlement arrays and no safe point; after_mutation_before_settlement has nonempty incomplete-settlement evidence and resumable=false; true resume requires actual original safe-point/recovery/authority evidence. Preserve materially-new repeated-stop boundary.

This ruling does not widen the four-state Goal, reintroduce Goal title/task/phase/tranche/child/budget/role structure, add a workflow obligation, or alter any other exact event's disposition. It grants no current body/revision/receipt/GoalRun effect. Historical bytes are never rewritten, stripped, rehashed as a new payload, promoted to active state or used to infer new original admission. A future semantic successor requires a separate explicit owner contract and central admission; none is supplied here.

The exact reader is `storage.goal_stopped_history_read.v1@1.0.0` under SP-302. CV-345 applies this qualification to the schema roster and original minima. Existing original acceptance examples are historical conditional oracles only. No historical positive instance, native producer/reader or event-depth verdict is claimed.

Amended 2026-11-04 (DL-045 depth): SP-302 adopts SP-420 for the original admission proof of `goal.stopped` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_stopped_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_stopped_history_answer` and `Plans/goal_stopped_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/storage-plan.md#SP-302, ContractName:Plans/Contracts_V0.md#CV-345, ContractName:Plans/Decision_Log.md#DL-039

### GRS-072 - Exact historical goal.verification_decided contract

```yaml
plan_unit_id: GRS-072
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: For exactly goal.verification_decided, All D-R15 source edges require running/verifying/repairing
  Goal states and prescribe Goal verifier/cycle authority. Current Goal has none of those states or mandatory role
  cast; Review and workflow certification own their actual reviewer/evidence/decision. Even the blocked destination
  branch has an illegal current source, so no valid four-state v2 subset is available. The unchanged registered
  v2 resource is historical validation only, and every current writer is refused before dedupe/CAS/outbox/append.
  SP-303 owns the sole newly specified ephemeral historical reader with complete SP-278 source authority and independently
  preserved original semantics; no current Goal state or durable effect is derived.
gui_related: true
gui_classification_reason: This exact historical event cannot populate current Goal lifecycle or task/child controls.
split_recommended: false
depends_on:
- GRS-048
- GRS-049
- GRS-050
- DL-039
unblocks: []
acceptance_criteria:
- Current schema-valid `goal.verification_decided` append is refused before dedupe/CAS/append with no state, receipt,
  provider, Usage, scheduling, Goal or workflow effect. A current reviewer result, VerificationCycle.status, valid
  Workflow receipt, or old passed payload cannot append this Goal event, mutate Goal state, create a required Goal
  verifier/adjudicator role, or claim completion.
- Given an actually lawfully admitted original historical event, its complete source and original applicable owner
  proof, the exact historical reader returns that original value with verified historical provenance under a current
  full SP-278 token and permitted disclosure. This is a normative conditional oracle, not a claim that such an instance
  exists.
- Missing original required predecessor/receipt/source/decision proof reports unresolved historical validation;
  current data cannot invent it. Invalid envelope/payload/source rejects truthful inspection without this read writing
  quarantine or a checkpoint.
- A same-generation nonmatching append, changed root/anchor/frontier/source, access/deletion/hold/maintenance change
  or post-helper candidate alteration invalidates the read before disclosure. No helper runs after the final actual-owner
  guard.
- Repeated lookup changes no durable state; reader withdrawal returns unavailable while preserving exact original
  custody. Lawfully removed required source yields unavailable, not payload reconstruction.
validation_surfaces:
- Plans/goal_verification_decided_history_contract_fixtures.json
- Plans/goal_history_reader_outputs.schema.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- Plans/event_payloads/goal_runtime/goal_verification_decided.schema.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
- Plans/event_record_index_checkpoint.schema.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_verification_decided_historical_authority_confusion
reasoning_tier: high
context_scope: goal_verification_decided_historical_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: historical_source_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Goal_Runtime_System.md#GRS-052
- Plans/Goal_Runtime_System.md#goal-and-goalrun-payload-minima
preserved_exact_tokens:
- goal.verification_decided
- pm.goal_runtime_event.goal_verification_decided.schema.v2
- storage.goal_verification_decided_history_read.v1@1.0.0
- D-R15
- RP-AUTHORITY-INDEFINITE
- none_required
negative_constraints:
- No current writer, event-derived Goal state, retired topology/role/stage, new event admission, historical byte
  rewriting, or original-admission inference from schema/hash/timestamp.
- No durable reader effect, family checkpoint, read-triggered recovery/quarantine, native proof, WorkNode/readiness
  admission or governance seal.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
```

All D-R15 source edges require running/verifying/repairing Goal states and prescribe Goal verifier/cycle authority. Current Goal has none of those states or mandatory role cast; Review and workflow certification own their actual reviewer/evidence/decision. Even the blocked destination branch has an illegal current source, so no valid four-state v2 subset is available.

For exactly `goal.verification_decided`, retain the registered `event-family-goal-verification-decided@2.0.0` and whole unchanged `Plans/event_payloads/goal_runtime/goal_verification_decided.schema.json#` (`pm.goal_runtime_event.goal_verification_decided.schema.v2`) for exact historical interpretation only. The current Goal owner admits no producer, command, host callback, retry, recovery callback, upgrader or timer that appends this exact event. Reject before dedupe success, CAS, outbox or append even when the historical schema validates, an original idempotency key matches or a current workflow has superficially similar behavior. A retained historical lookup is a separate read path and cannot become current-write replay.

Reviews use their own frozen ReviewTargetPack/Review records; workflow VerificationCycle/certification keep their original owners. No conversion to a collaborative event, goal_run.certified or generic VerificationCycle status is granted.

Preserve decision, verifier_ref, finding_refs, closure_refs, unresolved_risk_refs and optional audit_cycle_id/verification_cycle_id/adjudicator_ref. At least one cycle ID remains required; passed requires empty findings/risks and closure/evidence proof, failed requires findings, blocked requires risk/block refs. Original Strong third-repeat adjudicator rule and original source edges remain historical diagnostics. Passed never establishes completion.

This ruling does not widen the four-state Goal, reintroduce Goal title/task/phase/tranche/child/budget/role structure, add a workflow obligation, or alter any other exact event's disposition. It grants no current body/revision/receipt/GoalRun effect. Historical bytes are never rewritten, stripped, rehashed as a new payload, promoted to active state or used to infer new original admission. A future semantic successor requires a separate explicit owner contract and central admission; none is supplied here.

The exact reader is `storage.goal_verification_decided_history_read.v1@1.0.0` under SP-303. CV-346 applies this qualification to the schema roster and original minima. Existing original acceptance examples are historical conditional oracles only. No historical positive instance, native producer/reader or event-depth verdict is claimed.

Amended 2026-11-04 (DL-045 depth): SP-303 adopts SP-420 for the original admission proof of `goal.verification_decided` records; SP-420 resolves no admitted writer for this family, so no lookup returns `verified_historical`. The operating consumers of `storage.goal_verification_decided_history_read.v1@1.0.0` are SP-339's `pm inspect` and the record inspector F3-666, which take this family's historical interpretation only from that reader; `pm tail` and `pm export` do not call it. Its closed answer and oracle cases are `Plans/goal_history_reader_outputs.schema.json#/$defs/goal_verification_decided_history_answer` and `Plans/goal_verification_decided_history_contract_fixtures.json`. This changes no current-writer refusal above.

ContractRef: ContractName:Plans/storage-plan.md#SP-303, ContractName:Plans/Contracts_V0.md#CV-346, ContractName:Plans/Decision_Log.md#DL-039

### GRS-073 - Current explicit Goal cancellation

```yaml
plan_unit_id: GRS-073
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  The original explicit Cancel operation preserves the exact four-state Goal body and revision, latches
  the actual host Stop before cancellation effects, publishes a content-free minimal receipt and current
  v3 fact, then changes only hidden control to remove active display. Whole v2 D-R02 remains historical
  only. All existing body writers and current readers use the shared v2 control; genuine partial effects
  and original SIR replay remain immutable. The complete application sibling selects explicit null-Project
  scope and actual thread/Computer under GRS-086, retaining original acceptance/current
  source/control/Stop/partial-effect/replay predicates. GRS-087 conversion cannot mutate ordinary
  immutable body or association inputs; each live writer/read/backup edge adopts the selected app edition
  or stays disabled.
gui_related: true
gui_classification_reason: Defines truthful current Goal Activity removal, pending visibility and retained
  history.
split_recommended: false
depends_on:
- GRS-064
- GRS-068
- DL-039
- DL-045
unblocks: []
acceptance_criteria:
- Cancel accepts only active/paused/blocked with actual original user/SIR acceptance; completed and previously
  cancelled refuse a new operation.
- Complete duplicate identity replays only the immutable original; altered request under that identity conflicts.
- Cancellation changes no Goal body, ordinary revision, objective history or Workflow-owned result; the control
  marker alone removes active display.
- All original body/control readers and writers use current v2 control, preserve old pending, and respect independent
  cancellation_pending/receipt and actual Stop.
- Historical D-R02 and its whole schema remain readable only with original historical evidence; no retrofit
  receipt or fifth current state.
validation_surfaces:
- Plans/goal_current_writer_oracle_fixtures.json
- python3 scripts/pm_goal_current_writer_oracles.py
- Plans/goal_cancel_command_custody.schema.json
- Plans/goal_execution_binding_custody.schema.json
- Plans/goal_cancel_schema_resources.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: grs-073_original_cancel_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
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

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly `goal.cancelled` adopts `GRS-1131`, `SP-1133` and `ATS-1117` with complete original `W2` boundaries in `Plans/goal_own_c_contracts/protocol.md`. This is newly authored contract work; the full inherited-root oracle corpus remains an explicit integration obligation, not native execution evidence.


##### Owner disposition and exact command

The current Goal owner is GRS-051/GRS-064 and the current opening four-state contract, not D-R02's cancelled-state transition. Current cancellation is original explicit user cancellation, its minimal receipt and goal.cancelled, followed by active-projection removal and permanent prohibition on that Goal's continuation. Preserve the entire GoalRecordV2 semantic body, ordinary revision/currentness, accepted objective revision chain/origin and independently owned Workflow records. There is no new state, synthetic paused body, objective revision, body-mutation receipt or Goal child settlement list. The operation mutates shared hidden cancellation control only, through the existing sole owner.goal.body.mutation@1.0.0. GRS-064's every-body-mutation revision rule remains unchanged because cancellation does not mutate body bytes.

The existing sole cmd.chat.goal.cancel / handlers::goal_runtime::goal_cancel gains exact GoalCancelRequestV2 and GoalCancelResultV2 definitions in the existing central goal_runtime_contracts.schema.json; do not create a peer handler or define generic GoalControlRequestV2 for pause/resume as a side effect. Preserve other commands. Request has the existing fourteen original header/identity/CAS/actor/permission/idempotency/surface/return-route fields and no objective, arbitrary reason, title or new approval flow. CancelReason is fixed user_cancelled for this original user route. Source_surface and user_cancelled are recorded facts, not grants. The actual SIR accepted dispatch and actual user-action acceptance must exist before any source capture. A caller-built request, command string, source ref, permission snapshot or valid identity envelope does not issue them. Active/paused/blocked are the current permitted body states; completed or already cancelled rejects a new operation. Duplicate identical original identity resolves its original operation without revalidating against a newer body to turn it into a new cancellation. Changed complete request or normalized identity under that original identity is conflict.

SIR independently holds its original request object, dispatch_id, CommandOutcomeRecord, full IdentityEnvelope, payload digest, idempotency, target generation, frame and operation identity. Goal independently holds the actual explicit accepted user Cancel, original target and expected revision/currentness, current user authority, complete body/control/history/origin and genuine execution binding. Request project/thread/Goal/command instance/actor/permission/return route and normalized source must agree with those originals. CommandOutcomeRecord identity equals the normalized identity; actual dispatch payload_sha256 is never replaced by the new local request/source hash. Exact request_ref and command_outcome_ref refer to those actual original SIR objects. No synthetic accepted command or generic source-shaped callback is an issuer.

Predispatch unregistered/unavailable/invalid/permission refusal stays the existing central CV-333 branch, no source carrier or Stop is claimed. Known unsupported native route is handler_unavailable; known missing exact required normative provider is separately listed in SP-305 remaining source integrations. Neither observation authorizes fallback execution.

##### Shared Stop and body-control placement

GRS-064 already requires an independently durable original host Stop epoch with priority over body reservation. SQ-001 and GREPLAY-009..010 require manual Cancel to increment/fence the actual epoch across restart and at final dispatch. They have no exact physical Goal-local epoch family in the selected source graph. This contract explicitly materializes that existing Goal host authority as goal_host_stop_control and immutable goal_cancel_stop_receipt, not a second shadow clock or a goal.cancelled body field. Goal dispatch, schedule/quota/window/provider callbacks that can continue this Goal, manual Goal Stop/Pause/Resume/Cancel and actual run-binding changes must read/update this same original host-selected row or remain disabled before this cancellation profile activates. A wrapper named StopControl cannot override an independently different actual host epoch.

The hidden SP-287 control has a NEW version-2 wrapper and BodyControlV2 semantic control. It preserves every original field and pending definition byte-semantically, adding one nullable cancellation_pending of the exact CancellationPending type. The separate slot is required because manual Stop must not be suppressed by an older objective/metadata reservation. Old exact v1 remains read-only through its original version route; no same-version widening or hand reinterpretation. The v2 selected writer/read/backup graph must admit every original body writer and reader. All body/history/origin semantic schemas and hashes remain byte-identical.

Before activation the actual StorageMigrationCoordinator and original Goal host must authenticate the complete existing per-Goal stop/continuation epoch and latch, body/control/current-history scope, pending-operation inventory and original lifecycle/cancellation custody, then atomically enroll the exact v2 control and host-stop row under the original root/namespace/maintenance/backup fence. Existing epochs are preserved, never reset to zero. A genuine fresh native Goal birth installs the actual original host-selected effective user_stop_epoch, continuation_epoch and latch only in the actual original absent-key SP-287 start transaction. Fresh Goal identity alone does not prove a virgin Stop domain: preserve every already applicable thread/run/manual Stop and its actual epoch. Zero is allowed only when the real host proves that original effective domain is virgin. Native code must prove original creator and all affecting Stop-owner participation; an unsupported broader host representation cannot be cloned into a shadow Goal clock. Missing any expected row, even body control plus host-stop both missing, is unavailable/loss rather than birth. A real original old cancellation receipt cannot be fabricated, reclassified into this profile or dropped during migration. Unsupported original epoch/cancellation history stays fenced. This exact original source-adoption contract is new technical work; it does not assert that current native host storage already implements it.

At original source capture, Goal holds the complete actual old body/control/history/origin and StopControl preimages independently before helpers. BodySelection records only content-free commitments and scope; it is not the held body, current authorization or a body reconstruction source. Its complete_history_origin_inventory_sha256 hashes the ordered list specified in SP-304 physical and digest contract, independently captured from every actual accepted member. ExecutionBinding comes from the actual current Goal/Plan/run owners; lack of a caller Plan ref does not prove no binding.



The complete original stage sequence, final boundaries and physical custody are owned by SP-304. GRS-074/SP-305 supply actual association and possible-assignment sources; unresolved Plan/Workflow effect variants remain unavailable before Stop. SIR-050 owns original terminal publication; CV-347 owns exact schema selection.

#### Current, audit, replay and event consumers

Current Activity is the existing canonical Goal/body-control view, not an event-built state. Before original control publication, it may show the unchanged current body with a separately truthful cancellation-pending/Stop disposition; no cancellation success or new cancelled/paused body card is invented. After authenticated control.cancellation_receipt_ref publication the active item is absent. Content/history remains directly readable under GRS-064/SP-287 current thread permissions and deletion/hold rules; no original command/source/event reauthorization is needed merely to read retained accepted history. After lawful content loss no event, audit receipt, control commitment or old goal_state.v1 reconstructs text. Ordinary action availability always comes from current Goal/Stop/control/permission/registration owners, never an event observation or successful cancel result.

The NEW reader.goal.cancel_command_audit@1.0.0 accepts exact original Storage/project/thread/Goal/operation and a closed member selector. It resolves only the actual source, Stop receipt, minimal receipt, immutable progress/head, control publication or terminal at the physical keys in SP-304 physical and digest contract. Explicit epoch is required only for progress_epoch; other selectors require null. Missing future member is member_pending when original progress proves pending, otherwise missing_original/unavailable; absence cannot fabricate no-effect. Receipt may exist before event/control; terminal success and minimal receipt are different members. Source audit is content-free. Terminal replay selects its original immutable epoch even if the head advanced. No current-body/thread visibility is required for audit-only disclosure, but current app/Project audit permission and original physical origin/install/codec/backup/retention guards remain mandatory; thread deletion does not waive them.

The actual original SIR replay owner returns the exact immutable original outcome/result/response from Terminal with CV-333's existing replay decoration only (original_dispatch_id, replayed). It does not call the cancellation handler, relatch Stop, issue another receipt/event/control mutation or change terminal unknown to success. Replaying cancellation success proves original cancellation, not current body visibility, an active session or completion of a Workflow. A different user action uses a new command identity but an already cancelled Goal stays permanently noncontinuable.

Amended 2026-11-04 (DL-045 depth): the goal.cancelled v3 event ID and event idempotency key follow SP-422; writer cutoff, reader withdrawal and rebuild fences follow SP-423.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-073, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/Contracts_V0.md#CV-347, ContractName:Plans/storage-plan.md#SP-305

### GRS-074 - Original execution association authority

```yaml
plan_unit_id: GRS-074
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Actual Goal, Plan and Workflow association owners share an exhaustively enrolled writer domain and
  canonical immutable binding origin/revision with current control. Genuine Goal birth and association
  custody publish together. Cancellation reads complete current original association and pending state;
  null active_run_ref, cache absence or retained metadata cannot establish no execution association. The
  complete application sibling selects explicit null-Project scope and actual thread/Computer under
  GRS-086, retaining original acceptance/current source/control/Stop/partial-effect/replay predicates.
  GRS-087 conversion cannot mutate ordinary immutable body or association inputs; each live
  writer/read/backup edge adopts the selected app edition or stays disabled.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- GRS-073
- GRS-064
- DL-045
unblocks: []
acceptance_criteria:
- The actual original creator commits Goal/body/Stop and zero-association origin/revision/control in the same
  genuine birth transaction.
- All seven affecting writer categories enroll and are fenced; a hidden enabled writer makes selection unavailable.
- Current read resolves complete original binding/Goal/Stop/control and pending state under one final current
  owner predicate; retained audit grants no current absence.
- Plan binding is the exact original seven-field value from the original PGOAL joint publication; no caller
  tuple creates it.
- Every changed association advances its original immutable revision and control consistently without regressing
  Stop or cancellation.
validation_surfaces:
- Plans/goal_cancel_command_custody.schema.json
- Plans/goal_execution_binding_custody.schema.json
- Plans/goal_cancel_schema_resources.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: grs-074_original_cancel_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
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

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts M1-M9, SP-1131 and GRS-1131 for prior association/Stop/pending mapping; fresh enrolled sources remain distinct. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


##### One original association authority

`goal_execution_binding_control` selects one immutable `goal_execution_binding_revision` plus its original `goal_execution_binding_origin` for each exact storage/Project/thread/Goal identity. This is the original Goal execution-association authority, not a projection, a cached reverse index, a caller list or a scan inferred from UI state. Every original Goal creator and every Plan/Workflow writer that can associate execution with a Goal must participate in this same authority. A different independent association store cannot coexist as an unaccounted source. The new `goal_plan_binding` value preserves all seven PGOAL-003..006 fields; its physical identity and original joint birth are explicit. It does not invent a PlanRun lifecycle or cancellation receipt.

The original Storage registration owner issues `WriterDomain` and its current head only while it holds actual complete native registration, dispatch, writer authorization and root/restore fences. Its seven operation categories are exactly goal_birth, plan_goal_birth_or_attach, workflow_attach, binding_owner_transfer, binding_migration, binding_restore and binding_content_delete. There is exactly one registration per category, in that order. Multiple actual implementations within one category must be included in the actual complete dispatch registration commitment; the category owner authenticates and fences every implementation. No additional writer, bypass API, legacy binding adapter, process or alternate root is admitted. A category is either participating through the stated actual method/owner generation or disabled at its original native dispatch. A serialized disabled flag does not disable an endpoint. The coordinator independently enumerates its actual installed dispatch/Storage writer graph, verifies exact equality with the registered domain and revokes/fences old capabilities before publication. Endpoint registration, owner transfer, backup restore and namespace changes cannot occur outside that same generation fence.

A later original writer-domain generation is a real coordinated registration change. The installer enumerates every actually retained binding control in its exact native Storage scope, preserves its full pending/current association selection, and joins the new domain reference plus control-epoch advance with the new domain/head publication under the same exclusion fence. Original immutable revision/origin birth-domain refs are retained and authenticated as original lineage; they are not restamped or required to equal a later current domain. A partial upgrade cannot grant current read/write authority. Lawfully deleted controls are not recreated. Every PlanRun creator targeting an existing Goal participates in the Plan/Workflow association operation; scheduling/quota callbacks targeting that Goal also retain the inherited actual host Stop recheck and cannot create execution or coupling through a different path.

This is a new required placement for actual native owners, not a declaration that the current runtime already has those methods. The authority must be installed before this profile creates or adopts any Goal. No cancellation reader installs it or converts a missing row to empty. The physical domain head and immutable domain record do not confer native writer capability: the actual live registration and original installation transaction must agree at every original entry and final boundary. A complete schema-shaped domain copied from another root cannot establish all-writer coverage.

##### Birth, association writes and current selection

`owner.goal.execution_binding.birth_none.v1` participates in the genuine absent-key SP-287 simple Goal birth, with the original host Stop enrollment and BodyControlV2. Under the common original writer-domain fence, the real Goal creator proves absent body/control and absent binding control/revision/origin/Plan-binding keys for this exact new Goal, plus no admitted pending association operation for it. It atomically writes the real Goal and its existing source/history/control records, the actual effective host Stop row, binding revision 0 with `active_run_ref=null` and no associations, its genuine origin, and binding control epoch 0. The original host owner/epoch is retained. No PlanRun exists in this simple birth transaction. PGOAL's scheduled future build creates no Goal until admission; it therefore cannot secretly pre-bind this absent Goal identity. These are exact native creation preconditions, not an inference from an empty fixture or a caller-chosen fresh ID. Any existing member or reservation prevents this birth path. The original effective host Stop domain still includes applicable prior thread/run Stop; this contract never permits zero bootstrapping it.

`owner.plan.goal_binding.commit.v1` is the sole participating PGOAL original Plan/Goal joint issuer. It must atomically create/bind the exact original Goal, original PlanRun, seven-field GoalPlanBinding and corresponding association revision/origin/control; all commit or none do. It reads actual Plan version/hash, To-Do identity, Deep/Regular Plan bundle disposition, permissions, repository/worktree and the absence of an active run for that Plan. A Regular Plan's null `planunit_bundle_ref` is accepted only when its actual owner establishes the already-canonical no-PlanUnits branch; it is not an invented empty bundle. No Plan bytes enter Goal objective lineage here. The full original PlanRun admission/effect source remains independently owned; this binding primitive does not claim that those separate exact source schemas are materialized by this contract.

`owner.workflow.goal_binding.commit.v1` similarly joins its actual original Workflow association to this authority and the shared Goal metadata mutation interface. Workflow association makes the narrow no-execution-association cancellation route unavailable; it is never a no-bound-Plan success merely because it lacks an AssistantPlan ID. PGOAL goal-driven execution does not become an Orchestrator run. The one active-run semantic is preserved: at most one current association exists, its actual run identity equals the current Goal `active_run_ref`, and its original scope, owner and lineage match. `active_run_ref` is a required consistency operand, never the absence authority.

Association mutation first reserves `BindingControl.pending` under a complete exact control CAS and original Goal/Stop/registration fence. Pending contains the original immutable complete candidate revision and all exact original beforeimage commitments. New association revision is prior + 1 and control changes advance its actual control epoch by one. The final original joint commit validates the actual owning source operation and independently permitted whole candidate, writes the new immutable revision/origin and any new original GoalPlanBinding, advances control and clears only this pending slot. The shared Goal metadata owner performs any real body change under unchanged GRS-064 revision/hash rules; the association service never writes Goal body bytes privately. Staging alone changes no current association and cannot return a completed Plan/Workflow binding. A pending binding does not suppress Stop priority. The bounded cancellation route may capture it only when actual original joint-transaction custody proves its whole candidate remains unpublished and no associated PlanRun/Goal/Workflow effect committed. C-stop holds that original binding fence with the Goal/Stop transaction, and the resulting latch prevents its later commit. Unknown or already effective binding follows its actual bound-owner route, never an invented absence.

`owner.goal.execution_binding.transfer_owner.v1` changes only actual owner/epoch after existing owner-transfer authority, safe boundary and original disposition are established. It preserves the complete association/Plan/version/run identities. It cannot clear an association into the no-bound route. No detach, retire, automatic empty reset or Plan-to-Workflow conversion is added. A future owner-authorized release needs a separately exact original release contract before cancellation can consume its absence; it cannot be guessed from terminal status. Existing bound Plan cancellation obligations thus remain visible.

For an existing native Goal, `owner.goal.execution_binding.adopt_existing.v1` may enroll only the exact actual original binding domain under original Storage migration and all-owner exclusion. It must prove the complete original source graph and import every original association/Plan binding and pending operation with exact identity and existing owner state. There is no empty-default migration. This contract admits the fresh enrolled birth route concretely; a legacy representation for which that complete original source mapping is not supplied remains a separately identified migration dependency. That does not make the new fresh authoritative source an unavailable-provider placeholder.

##### Complete cancellation source read

`owner.goal.execution_binding.read_current_for_cancel.v1` authenticates actual current native registration/WriterDomain head, exact original binding control, selected revision and origin, actual original Goal body/control/history/Stop and all pending operations in that ownership scope. It checks complete physical keys, wrappers, codecs, root identity, original issuer methods/owner epochs and original transaction membership, including unrelated preserved control fields. It rejects missing, duplicate, foreign, stale, deleted or unadmitted sources and any pending binding whose complete original no-effect state cannot be established. Reads of the actual original authority are complete; no maximum-revision scan or omitted source can substitute for its control selection. Absence is an authenticated original revision with zero associations, grounded in its actual original birth and unchanged all-writer custody. Empty storage is unavailable, never an empty association revision.

For the selected bounded route require: association count zero; actual revision `active_run_ref=null`; current Goal `active_run_ref=null`; no effective pending binding (an original wholly unpublished candidate may remain fenced as described above); no original Plan/Workflow association or owner-required execution coupling outside this authority; and complete actual writer-domain participation. Host-owned simple Goal continuation is still covered by the actual same-host Stop. Other Plan/run-specific obligations are not declared absent by this test unless their actual original creators are covered by the source authority. A bound Plan returns the typed bound disposition before C-stop. A Workflow association returns its separately unresolved disposition before C-stop. Neither becomes `none_required`.

The original C-source capture method performs the same complete native read privately under its actual source-owner lease, before any public selection exists. Its independently derived BindingSelection is staged and unissued until the original transaction commits; it is never returned as a source credential. C-source atomically commits one immutable `BindingSelection` with the original SourceAudit and progress epoch 0. The selection binds current control/revision/origin and domain/head physical hashes, actual original Goal body/control/Stop commitments and original SIR operation/command/dispatch identity. It is built before SourceAudit and contains no future SourceAudit hash. The unchanged ExecutionBinding projection is independently computed: `kind=no_bound_plan`, `active_run_ref=null`, the five Plan/binding fields null, and the actual host execution owner. `original_binding_source_ref` is exactly the selection physical key followed by `#sha256=` and lowercase SHA-256 of its complete physical wrapper. The projection is not accepted as a caller input or permission credential. For the separate bound branch the original Plan binding ref/hash selects the newly declared exact complete `goal_plan_binding` wrapper; no inferred digest codec remains.

Immediately before C-stop, the actual same reader and original joint Stop/Goal/Storage participants recheck the whole selected source and actual registration, absence, permission, Stop and control preimages. An uncaptured binding change or newly pending association refuses this cancellation before its Stop effect. A captured wholly unpublished pending candidate instead participates in the original joint fence so Stop can take priority. C-stop's inherited cancellation_pending and actual Stop latch then fence every association writer at its own final original commit. An old captured no-binding selection cannot admit a later attach after C-stop. No new association-specific Stop clock or cancellation flag is introduced.

`owner.goal.execution_binding.resolve_stopped_pending.v1` is the actual original pending binding owner's abort operation, not a cancellation-owned cleanup. After C-stop it proves its original candidate never published any associated record, preserves the current association revision and Goal body, clears only its pending slot by exact control CAS, and atomically issues immutable BindingPendingResolution. The receipt binds complete before/after control hashes, unchanged revision and original latched Stop. A genuine earlier binding effect or unknown partial state cannot use this no-effect abort; it remains with the original owner and cancellation cannot label it absent. No PlanRun cancellation or compensating rollback is claimed.

C-owners constructs `OwnerSettlement(kind=none_required)` only from that immutable original selection plus a current full native check that association custody remained unchanged under this cancellation's actual latch. Any originally captured binding pending must now have exactly that genuine original no-effect resolution; the selected revision/origin remain unchanged, and the complete current control must equal its original resolution afterimage. This explicit original transition is the only permitted difference from the captured binding-control bytes, not a refreshed absence claim. Its `original_scope_proof_ref` is the same selected physical key and `original_scope_proof_sha256` its complete wrapper hash. Its owner-settlement and schedule/quota invalidation fields remain null: they do not claim those effects occurred. This disposition only proves the absence of a required Plan/run coupling in this bounded original scope; it is not global tool or child settlement. The original Stop receipt and current actual Stop are independently mandatory.

The public `BindingReadRequest` has only `current_for_cancel` and `retained_selection_audit`. Both public read purposes require the exact already-durable operation/selection selector. Current reads use the complete current closure above and compare it to that actual original selection; they cannot create a first selection. Initial private source capture belongs only to the original C-source transaction described above. For post-Stop current reads, the original cancellation progress/Stop receipt and any original pending-resolution receipts justify only their exact permitted control successors; the reader neither requires an unchanged pre-Stop hash forever nor accepts a caller assertion that a later epoch is safe. Goal body/history and association revision remain exact, while actual current Stop/cancellation must preserve this operation. Retained audit returns exact original immutable selection/revision/origin and labels them historical; it does not reacquire disposed Goal content or claim current absence. Both read routes have zero durable effect and no projector/checkpoint. Only original C-source publishes a durable selection. An ordinary current read cannot mint that source. Each output is independently reconstructed from original stored authority before helper use and compared in full at final disclosure.



SP-305 owns physical keys, full byte/hash preimages, codec reservation and independent final effect/disclosure predicates. APR-016 joins the original Plan build transaction. These records carry no Goal title, task graph, provider response or objective text.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-073, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/Contracts_V0.md#CV-347, ContractName:Plans/storage-plan.md#SP-305


## Current Workflow activation and certification child scope

GRS-052 retires child Goals and parent completion authority, and GRS-053 gives internal callers the same Goal engine. Neither the older GRS-026/GRS-027 Workflow envelope nor GRS-065's retained complete receipt grammar supplies an exception. Their child-Goal wording is compatibility/source lineage in the current runtime. Workflow stages, WorkGraph dependencies, bounded To-Dos and collaborative participants remain with their existing owners; none is renamed to a child Goal.

Every current original activation, required-set publication, verification/completion decision, certification source issuer and Standard capture must independently read the complete original owner graph and requirements and prove that child Goal/GoalRun parent edges and required-child sets are empty. A supplied empty list, omitted field, absent index or missing source does not prove that fact. Nonempty or unknown original child requirements refuse before new publication, current-writer replay or dependent activation/completion; they are preserved for original history or owner correction, never silently dropped, coerced or converted to another work kind. Every directly callable participant repeats its complete source/owner/currentness predicate after all returning helpers and before its own release/commit; outer publication rechecks the complete joint result. Earlier genuine effects remain preserved on later refusal.

The current Standard writer selects CV-340's `current_standard_certification_custody_v2` refinement, requiring empty `original_certification.child_receipt_refs` and `legacy_goal_receipt.child_receipt_refs` in addition to the independently authenticated empty original requirement set. The stored v2 identity, complete original generic v1 and Standard v2 grammars, source hash recipe, immutable bytes, and retained read routes remain unchanged. Historical reads may return genuine original child refs under their original interpretation and current disclosure permission; they cannot authorize current Goal creation, activation, completion or a new receipt/event. A schema-valid historical row is not an exception to retirement. No new event or registry membership follows.

### GRS-075 - Current Workflow Child-Goal Retirement Admission

```yaml
plan_unit_id: GRS-075
unit_type: constraint
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Current Workflow activation, completion and certification apply GRS-052's retirement of child
  Goals and parent completion authority. Complete original child-Goal requirements and receipt
  arrays must authenticate as empty before new publication or current-writer replay; nonempty
  or unknown sources refuse without coercion. Exact generic and historical receipt grammars and
  original retained disclosure remain separate and confer no current action authority.
gui_related: false
gui_classification_reason: Defines internal current source admission and retained interpretation, with no new visual surface.
depends_on: [GRS-052, GRS-053, GRS-065, CV-340, SP-289]
unblocks: []
acceptance_criteria:
  - Complete original owner graph and required-child sets prove current emptiness; supplied empty arrays or missing sources do not.
  - Nonempty, unknown, omitted or incoherent current child requirements refuse before new publication or writer replay without modifying source history.
  - Each original issuer and final joint publisher repeats complete current source and candidate checks after returning helpers.
  - Current Standard schema and role routing require both child-receipt arrays empty while retained v1/v2 grammar and original bytes remain unchanged.
  - Workflow participants, To-Dos and WorkGraph dependencies are never relabeled child Goals.
validation_surfaces:
  - Plans/goal_certification_custody.schema.json
  - Plans/goal_receipt_version_routes.json
  - Plans/goal_certification_current_scope_fixtures.json
  - reports/event-authority-20260911/step-08-current-child-scope-validation.md
risk_class: retired_child_goal_authority_reintroduced
reasoning_tier: high
context_scope: current_workflow_activation_and_certification_child_scope
implementation_surfaces:
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Goal_Runtime_System.md#GRS-052
  - Plans/Goal_Runtime_System.md#GRS-053
  - reports/event-authority-20260911/step-08-current-child-scope-validation.md
negative_constraints:
  - No child Goal, parent-completion authority, new lifecycle, event, runtime instance, or historical conversion.
  - No native/depth/readiness claim, validator modification, frozen audit rewrite or governance seal.
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-052, ContractName:Plans/Goal_Runtime_System.md#GRS-053, ContractName:Plans/Goal_Runtime_System.md#GRS-065, ContractName:Plans/Contracts_V0.md#CV-340, ContractName:Plans/storage-plan.md#SP-289

### GRS-076 - Bound Plan source and original cancellation publication integration

GRS-076 explicitly adopts the original bound-positive cancellation profile supplied by APR-017/SQR-011, CV-348 and SP-306. The existing no_bound_plan arm, full Goal/host/shared-body control semantics, existing public commands and EventRecord/result/outcome/response types are unchanged. Workflow disposition remains independently owned and is not inferred from Plan absence. This source adoption does not prove an actually installed native route.

The closed transient entry contracts are `Plans/assistant_plan_cancel_bound_entry.schema.json`; their methods and oracles are `Plans/assistant_plan_cancel_contracts/bound-method-adoptions.json` and `Plans/assistant_plan_cancel_contracts/bound-semantic-obligations.json`. `BoundSourceCaptureEntry`, `BoundAssignmentEntry`, `BoundBeforeStopEntry` and `BoundOwnersEntry` are original-owner protocol inputs, not durable families, caller-issued grants or public commands.

#### Original source, acknowledgement, assignment and Plan preparation

1. The actual Goal, SIR, host and binding owners independently capture the complete original request, dispatch, acceptance, body/control/Stop, binding control/revision/origin and complete writer domain before helpers. BoundSourceCaptureEntry.original_binding_selection must genuinely report bound_plan_requires_owner_settlement, its authentic single association and active run. The actual original association resolves the same complete GoalPlanBinding, Plan/run/version/hash, execution owner and source origin as original_plan. Missing, stale, pending-partial, Workflow or multiple/mismatched association truth is not a no-bound source. OriginalGoalCaptureSources contains the complete original Goal/binding carriers without the not-yet-issued source audit; BeforeStopSources is consumed only later after C-source. Current Goal sources and actual registrations/permissions remain independent original predicates; selecting an entry shape is not authentication.
2. C-source issues unchanged SourceAudit with original_execution_binding.kind=bound_plan and every original identity field preserved. Its normalized operation_id is the cancellation_id. Its producer occurred_at bytes are already the receipt accepted_at and event cancelled_at_utc. All scope, request, operation, command-instance, dispatch/frame/target-generation and original acceptance joins must agree. The source may contain accepted; it must not invent acknowledgement.
3. The actual original SIR owner performs and durably reads back its original acknowledgement (or authentic executing successor preserving that acknowledgement) BEFORE the append owner acquires the cancellation reservation. AssignmentInput.original_acknowledged_outcome and its physical source are this complete actual outcome, preserving original acknowledgement receipt/offset, normalized identity, original dispatch and generations. No assumed zero or fabricated SIR record is allowed.
4. The original append owner acquires the real exclusive native fence and actual never-reused sequence/sink reservation. BoundAssignmentEntry consumes original source, binding selection and the unchanged complete AssignmentInput. It does not consume BeforeStopPrepared, its future effects, its assignment digest or its later current_cancel_assignment field. The full source and binding physical selections resolve the exact original outer values. Original owner-selected native roots/participants and full pending members remain independently captured, not inferred from the supplied input.
5. The original assignment owner issues the existing AssignmentAudit/AssignmentAdmission from the entire complete numeric/primitive domain under the actual original codecs. This is representational preparation only. The result's eventual Plan effect/reference/hash fields use their exact original schema languages for domain admission; they are not preissued effect values. No new field is inserted into AssignmentInput and no Plan preparation digest participates in either existing assignment commitment preimage.
6. The actual Plan/Scheduler owners then produce BeforeStopPrepared, with current_cancel_assignment exactly equal to that genuine current original AssignmentAdmission. Full identity, Goal, bound Plan/run and C-source joins are required. The preparation must independently cover every Plan/Scheduler target, future slot, integer/primitive domain, current original policy admission and actual source guard. Its complete current assignment commitment may depend on C's earlier admission; C's admission never depends on it. A returning Plan helper must not require an append through the already held cancellation fence. Any such requirement releases/abandons the reservation and restarts genuine preparation before C-stop; no deadlock or invented append is admitted.
7. BoundBeforeStopEntry joins complete source, binding, AssignmentInput, issued audit, admission and prepared Plan. Recompute both existing assignment commitments using the exact SP-305 domain prefixes, LF and exact local Goal JSON; audit.input commitment excludes only original issuer and commitment itself; domain commitment includes exact physical assignment selector, full path inventory, codecs and event tree. Before C-stop the actual owner independently rechecks the entire original state, live fence and source/Plan preparation guards after all returning helpers. Unavailable Plan preparation cannot enter C-stop by weakening the assignment. Earlier genuine acknowledgement/sequence allocation remains truthful prior work.

The canonical method adoption map binds these stages to the actual original operations. reserve_append_assignment retains AppendSourceRead and independently authenticates the bound SourceAudit, BindingSelection and genuine acknowledged/executing SIR outcome before reservation; it cannot require the not-yet-created AssignmentInput or Plan preparation. issue_assignment_audit and admit_codec_domain consume the completed BoundAssignmentEntry under their existing whole inputs and predicates. terminal and publish_cancel_terminal each select either the succeeded BoundTerminalEntry or original no_effect/unknown BoundUnsettledTerminalEntry. The existing original SIR passive reader independently selects BoundRetainedReplayEntry or BoundUnsettledReplayEntry; these entries add no command, dispatcher or publication effect.

#### Complete bound domains and original effect gates

All current root_branches and their nested integer paths remain present, including all terminal outcomes and responses, nested original publication first receipts and append results, control epochs, producer sequence nullable arm, and recovery progress 0..7. Each bound Plan-version occurrence is the exact original SourceAudit binding singleton, joined to actual GoalPlanBinding and original Plan/run identity. It has no new maximum and is never substituted with null, coerced through binary64 or sampled from a small example. The two branches preserve their existing schema types. The whole CV-333 GoalCancelResultV2, including nonnull bound OwnerSettlement, uses its original RFC8785 result contract. Unsupported exact JCS spelling/representation is unsupported_existing_codec_route before C-stop, not invalid Goal input. Native Goal JSON remains arbitrary precision. Producer semantic JCS and complete EventRecord MessagePack retain their original preimages/codecs. Original SIR outcome/response types and transport remain unchanged; retained cancellation carriers use exact Goal JSON without inventing an extra JCS projection.

Integer coverage is not whole-field coverage. Independently admit every complete field, key, recursive array/map and exact string/null/boolean language in producer, result, outcome and response branches. Preserve fixed source literals and key/schema/version/scope fields; maintain original ordering/escaping/hash preimages and original physical cap intervals. The event term tree contains only the existing three future terms: actual cancellation-receipt hash, actual Storage observed time and persisted time. No future Plan effect, plan_version, cancellation id or accepted time is an event slot. The Plan preparation's separately typed future slots are restricted to their declared target/path/primitive/owner/codec domains and independently checked on actual substitution; they cannot widen the C event tree or predict a successful settlement. All original whole-frame cap and checked uint64 interval rules remain exact.

After real C-stop and minimal receipt, BoundOwnersEntry requires genuine current-effect read, including actual current complete Plan/run/schedule/consent source values, safe-stop result and callback domain. Its actual SettledResult.owner_settlement must equal the unchanged bound OwnerSettlement delivered to C-owners: exact original binding, scope proof, original Plan effect selector/hash and run-specific schedule/quota effect selector/hash. Read and independently authenticate full original effect/result/origin wrappers. The Plan/Scheduler owner alone makes those effects and late-callback fences. Missing or not-settled leaves truthful pending; no none_required fallback exists. These entry values are not assertions that preparation already effected settlement.

C-freeze/append/control keep their original full source/phase/candidate checks and current owner obligations. Before append consumption the actual live native reservation is mandatory. After consumption, original genuine publication and first-receipt custody replace the unconsumed reservation condition; copied audit is neither live lock nor actual publication. The original real receipt/result must lie inside the prior admitted complete domain. Every final comparison occurs after all returning helpers and before effect or passive release with no helper gap, including unrelated preserved members; readback precedes dependent publication. No later refusal rolls back genuine Stop, receipt, Plan/Scheduler work, event or control.

The success-only BoundTerminalEntry preserves the original terminal input's complete original SIR outcome, chosen immutable progress snapshot/selector/hash and complete owner result. SucceededResult can only carry the original successful C-control publication and corresponding Plan settlement. Unknown stays immutable with original pending custody; retries do not invent progress increments. no_effect still requires the authentic original zero-effect epoch1 proof and preserves independent prior Stop/work.

BoundRetainedReplayEntry is only passive replay of the same original succeeded immutable terminal/result/outcome/response. It uses authentic original retained Plan effects through RetainedEffectReadSuccess and authentic original compact effect/result/origin custody, including the genuine original Run first-settlement SourceOrigin and immutable anchor, with all original scope/request/idempotency/operation/result/progress joins and current read permissions. This passive result read asserts neither current full-Run presence nor retirement. Current full-Run and retirement-disposition reads retain their separate SP-307 predicates. It cannot turn a historical effect into a new current settlement, advance C-owners/C-publish, reacquire a consumed reservation, emit another event or rewrite unknown to success. First C-publication continues to require actual current original settlement, even when historical effects remain auditable.

#### Terminal branch preservation

BoundTerminalEntry is solely the succeeded route after authentic assignment and current settlement; BoundRetainedReplayEntry is solely passive replay of a succeeded original terminal with authentic original retained Plan effects. They are not prerequisites for no_effect or unknown. BoundUnsettledTerminalEntry preserves the original TerminalInput NoEffectResult/RecoveryRequiredResult branches without requiring AssignmentAudit or any Plan effect. Authentic representational refusal before assignment issuance can still terminalize under the original zero-effect proof; truthful unknown preserves its original phase/effect evidence. BoundUnsettledReplayEntry preserves the original immutable no_effect/unknown terminal replay without requiring nonexistent Plan effects or a later successful settlement. All original source, snapshot, proof, SIR outcome/response custody and permissions remain mandatory. Existing unknown remains unknown even if genuine owner recovery later settles work. These entries never manufacture missing custody or weaken original no_effect predicates.

Every independently callable original participant captures complete authentic inputs, native participant/root/registration/operation/currentness/permission/deletion/hold sources, all beforeimages and the independently derived full permissible output before any returning helper. After all returning parsers, builders, codecs, resolvers, copies and comparators, it repeats one pure full-native and whole-candidate predicate with no helper, callback, logger or async gap to its own commit or passive disclosure. The outer publisher also checks the complete joined result. Original readback precedes dependent publication. Shape, detached hashes, matching names and serialized leases do not authenticate authority. Refusal preserves every genuine prior effect and unrelated original member.

This is a source-contract integration. Native installation, original issuer authentication, all-writer enrollment, safe-stop/callback exclusion, exact codec execution, redb atomicity/fsync/crash behavior, source/result replay, backup/restore and Janitor execution remain NOT_RUN. No new public command, event, Goal state, WorkNode, NodeSeed, readiness admission, event-depth pass or governance seal follows.

```yaml
plan_unit_id: GRS-076
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Bound Plan source and original cancellation publication integration. The bound source
  authenticates the exact original Goal/Plan/run/binding and preserves the genuine original normalized
  operation, cancellation identity and accepted time.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- GRS-074
- GRS-075
- APR-017
- SQR-011
unblocks: []
acceptance_criteria:
- The bound source authenticates the exact original Goal/Plan/run/binding and preserves the genuine original
  normalized operation, cancellation identity and accepted time.
- Original SIR acknowledgement/readback precedes append reservation; C assignment precedes Plan preparation
  without any reverse hash or source dependency.
- Exact nonnull bound Plan version and full owner-result/SIR domains use unchanged original codecs; no-bound
  null semantics remain.
- Only authentic current original Plan settlement feeds C-owners and first control publication; retained
  reads never grant current publication authority.
- Original no_effect and unknown terminal/replay routes do not require a nonexistent assignment or Plan
  settlement, and immutable unknown remains unchanged.
validation_surfaces:
- Plans/assistant_plan_cancel_bound_entry.schema.json
- Plans/assistant_plan_cancel_contracts/bound-method-adoptions.json
- Plans/goal_cancel_contracts/numeric-paths.json
- Plans/goal_cancel_contracts/methods.json
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: grs_076_bound_plan_custody
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
negative_constraints:
- No public command, event, Goal or Plan lifecycle expansion, peer owner or fabricated original effect.
- No native field redaction, numeric coercion, new retention policy, full runtime archive or automatic
  deployed migration.
- No model/native execution, WorkNode/NodeSeed/readiness admission or governance seal.
```

### GRS-077 - Original Workflow source, association and current activation custody

GRS-077 defines the original pre-start Workflow activation source route through CV-349, SP-308, PNC-025, EP-117 and MS-139. The complete A4 source records and original methods are canonical owner definitions selected by `Plans/workflow_activation_schema_resources.json`, even where their preserved literal resource identifiers contain `proposals`. Those identifiers are exact schema identity; neither that spelling nor a schema-valid object grants native capability. The current owner graph, genuine original operations and every lower/final boundary below remain mandatory.

The source sequence begins with the genuinely accepted native compiler source, accepted request/graph certification, original aggregate/per-request intake and provisioning, and actual `owner.executor.activation.decide.v1` disposition. `goal_runtime.executor.decide_activation_request_set.v1` issues the complete original nine-field WorkNodeRequests decision through SP-308. It binds the actual graph, request membership, accepted exclusions, intake and provisioning. Required/optional dispositions, readiness_snapshot, activation_transaction_ref, every reason and mixed_result_reason remain whole; a mixed required result refuses materialization. A genuinely blocked decision can retain its true original result without a WorkNode. Replay returns that original result and cannot re-decide its request set to make an earlier activation succeed.

`owner.workflow.compile.issue_native.v1`, `owner.workflow.compile.issue_request.v1` and `owner.workflow.compile.issue_graph.v1` issue their complete original physical values and separate original origins only after PNC-025’s actual source checks. `owner.executor.intake.issue.v1`, `owner.executor.provision.issue.v1` and `owner.executor.activation.decide.v1` likewise retain EP-117’s full upstream source and current admission obligations. NativeSourceControl selects the current immutable native compile/request revisions by exact logical key and whole original-owner CAS; the control is not a maximum-revision scan. A reserved run identity in the accepted native source is a genuine original identity reservation, not a born Workflow body, execution effect, fabricated Goal or Attempt.

Current issue, certification, materialization and current-writer replay must independently authenticate the entire original required-child owner graph as empty under GRS-075. Nonempty, unknown, omitted, stale or inconsistent original sources refuse even if a caller supplies empty arrays. WorkGraph edges, Workflow participants and To-Dos are not child Goals. `CurrentCompletionRequirementSource` and `CurrentRequiredSet` preserve whole A4 values with only their current empty-child refinements. Their full values are required at the actual lifecycle point when they have genuinely issued; an unissued RequiredSet is never a compiler-birth prerequisite. Genuine pre-Goal source work uses the full OriginalPreGoalGuard and actual original host Stop; after association materialization requires the full actual_bound_goal branch.

The current seven-role durable bindings preserve original capture provenance and actual complete durable source/origin/read, through the exact methods in `Plans/workflow_activation_contracts/methods.json`. The old original_live/native-live lease predicate is unchanged. Current durable source admission selects `original_durable_custody` explicitly, so a retained original capture neither grants a live lease nor substitutes for full input. SP-308 defines complete returns and current reads; EP-117 defines exact role collections and materialization joins.

#### Distinct original transactions and available values

A pre-existing original Goal is required by A4 `owner.workflow.activation.begin.v1`. Its genuine Goal/body/Stop/zero-association birth or explicit original migration has already occurred under GRS-074; this activation does not create a Goal from Plan Build, rerun birth_none for an existing Goal or manufacture a missing binding origin.

Call its accepted launch-time Goal body **B0**. This is the complete actual `storage_body` outer value read from its real native owner. The native compile source's `launch_identity_reservation.original_goal_body` selects B0's exact physical key/schema/version/full outer digest. The source was genuinely issued before the association. Original accepted graph/request/permission/currentness and GRS-075 complete original child-source checks must still pass. T1 receives the whole genuinely issued native compile, certified graph and accepted decision sources. It authenticates the actual underlying graph/requirement authority; it does not require a future CompletionRequirementSource or RequiredSet to have been issued before its genuine lifecycle point. The later T2 argument contains the whole actual CompletionRequirementSource and staged original RequiredSet through its existing full materialization input contract.

**T1** is the original Workflow birth plus association joint publication. The original methods are `owner.workflow.activation.begin.v1`, `owner.workflow.goal_binding.commit.v1` and `owner.goal.body.mutation@1.0.0`. They atomically commit the actual InitialGoalRunBody/control/origins and reserved start outbox/origin, the shared Goal metadata afterimage B1 and its original narrow body receipt/control, and actual Workflow binding revision/origin/control. Native capabilities and the whole common Storage/current-owner fence make this one transaction; the schema objects do not.

**T2** occurs later. The actual current Workflow body is still the initial W0 body at fresh materialization admission, and the actual shared Goal is the particular B1 metadata successor from T1. `owner.executor.activation.materialize.v1` and `owner.workflow.activation.commit_materialized.v1` commit the complete native WorkNode/control/result/origins, the one native run control/origin, A4 immutable born/materialization records, installed graph/required set, Workflow body/control afterimages/origins and original transition receipt/origin together. T2 does not mutate the shared Goal B1 or issue another binding revision. No Attempt exists merely because the WorkNode is born.

Fresh T2 is distinct from retry. A completed original T2 retries through actual original result/transition custody and current reads; it cannot rerun fresh absent-key birth after W0 has been overwritten. Later staging/preparation similarly starts with its actual current full body and its original predecessor commitments. No prior mutable body is required to be reread after replacement.

#### Exact Goal before/after fields and digests at T1

Let `n = B0.record.revision`, `c0 = B0.record.currentness_hash`, and let `r` be the actual already-reserved Workflow run identity from the original native launch source. B0 must still be current at the true T1 source boundary. A changed objective, changed source, foreign association or arbitrary newer Goal is not rebased into this original activation.

| Field | Exact T1 relation |
|---|---|
| B1.goal_id / project_id / thread_id | Equal the complete original B0 identities. |
| B1.objective_text | Exact B0 text, preserving all scalars and whitespace. |
| B1.revision | `n + 1`; metadata updates are ordinary body mutations under GRS-064. |
| B1.state / blocked_reason_ref | Exact B0 values; association adds no lifecycle transition. |
| B1.active_run_ref | Actual `r`, matching the single original Workflow association and A4 run identity. |
| B1.created_at | Exact B0 value. |
| B1.updated_at | Actual Goal-owner admitted update timestamp, not earlier than B0.updated_at or created_at; no invented equality to a different owner's timestamp. |
| B1.currentness_hash | Recomputed by the exact GRS-064 recipe over all other ten B1 fields. |
| Goal control body_key | Same actual body key. |
| Goal control current_revision / currentness_hash / body_sha256 | `n+1`, B1 currentness and SHA-256 of the complete semantic B1 body respectively. |
| Goal control latest_objective_revision / latest_revision_hash / origin_key | Exact prior accepted objective head/origin; the full original accepted revision and origin stay byte-identical. |
| Goal control pending / cancellation_pending / cancellation_receipt_ref | This bounded direct atomic route requires actual before pending, cancellation_pending and cancellation_receipt_ref all null, while the actual final binding-control preimage contains this operation’s genuine nonnull reserved workflow_attach pending. Only this owning binding pending clears; foreign pending, cancellation or Stop refuses. |
| Goal control control_epoch | Advances through the original owner's exact real transition from its actual terminal preimage; never reset or inferred from an earlier empty control. |

`pm.goal.canonical_json.v1` remains unchanged. `currentness_hash = SHA256(UTF8("pm.goal.currentness.v1") + LF + canonical JSON of the other ten semantic body fields)`. Goal control `body_sha256` hashes the entire semantic body including currentness, with no domain prefix. A4 `SourceSelector.physical_value_sha256`, Binding `PhysicalSelection.complete_value_sha256` and BindingOrigin Goal/control/Stop hash fields refer to complete actual outer values under their actual owner codecs, not those semantic-only digests. The Goal outer wrapper has its exact existing fields; a key is not inserted into a wrapper that does not contain one.

The original narrow Goal body receipt has `before_revision=n`, `before_currentness_hash=c0`, `after_revision=n+1`, and `after_currentness_hash=B1.record.currentness_hash`. Its `accepted_objective_revision` and `accepted_revision_hash` are both null for this metadata-only operation. They are not copied from the unchanged accepted-history head. `operation_id`, `intent_sha256`, `owner_ref`, `authority_ref` and commit time are the actual Goal owner's original values. It is a body mutation receipt, not a binding receipt, event receipt, first AppendReceipt or UI result.

The complete original metadata intent uses the existing closed `pending` grammar with `operation_kind=metadata_update`, expected ordinary revision/currentness/Stop from actual B0 admission, complete B1 after-record, and null accepted_revision/origin/original_change_authority_ref/external_authority_ref. This bounded owner contract selects the direct atomic owner route: the intent is the original owner's complete transient admission argument, not a previously persisted pending row. `FreshAssociationBefore` requires actual Goal pending/cancellation fields null, actual Goal/binding active_run_ref null, no existing binding associations, and the complete actual nonnull owning reserved BindingControl pending/current epoch. Empty binding pending is solely the earlier T0 pre-reservation condition. For this direct atomic Goal metadata route, the literal pending-grammar field `external_authority_ref` is null under GRS-064. The already genuine pre-T1 Workflow/activation admission remains independently authenticated native authorization of the joint operation; it is not a nonnull staged-producer field, future binding origin or returned receipt. The Goal body metadata route is direct atomic; the separate mandatory BindingControl reservation below is preserved. Other Goal-body staged reservation routes remain governed by their original contract outside this bounded argument.

##### Original authority and timestamp boundary

| Value | Original authority and publication boundary |
|---|---|
| Metadata intent `external_authority_ref` | Null for this direct atomic Goal body mutation. The whole genuinely accepted pre-T1 Workflow/activation admission and its original native owner authority are independently authenticated outside this field. No candidate BindingOrigin, body receipt, W0 origin or after-binding-control supplies prior authorization. |
| B1 `updated_at` | Actual Goal owner admitted update time under its existing monotonic constraints; fixed in B1 before hashing and final validation. |
| Narrow Goal body receipt `committed_at` | Actual Goal mutation owner's T1 commit attribution, fixed in its complete receipt candidate before dependent binding commitments. It is not an already issued receipt until T1 succeeds. |
| Binding origin `issuer.committed_at` | Actual binding issuer's original commit attribution for the same T1 publication, under its exact schema and timestamp rules. |
| Workflow origins `issued_at_utc` | Actual original Workflow issuers' literal issue times for co-published W0/control/outbox, under their exact original schema rules. |

These times retain their own literal canonical field names, types and authority. No universal equality between update, commit and issue timestamps is invented. Actual owners must reserve/admit any publication attribution needed for candidate hashing before the terminal pure predicate. They may not resample a hashed timestamp or reserialize a candidate after that predicate. If their native transaction cannot supply an authentic fixed attribution, this joint route refuses; callers cannot fabricate a timestamp or treat an unissued candidate as proof. All co-published records are issued only by successful T1. T2 uses its own authentic original owner attributions under the same fixed-candidate rule; it cannot backdate or reissue T1.

#### A4 launch selectors remain historical commitments

`NativeCompileSource.launch_identity_reservation.original_goal_body` and the new W0 `GoalRunBody.original_goal_body` both retain the exact original B0 selector. W0 `original_goal_lineage` is the genuine pre-existing accepted Goal lineage; association writes no new accepted objective revision/origin and never changes origin_kind to internal_workflow merely because a Workflow is now associated.

After T1, B0's mutable physical key contains B1. Therefore the B0 selector is not a current-read selector and must not be compared to B1 as if the hashes should remain equal. It is the immutable original launch commitment. The actual association's narrow body receipt and binding origin provide the explicit owner-authenticated B0-to-B1 bridge below. No source selector is rewritten to B1, and no missing B0 bytes are reconstructed from B1, hashes or history.

Fresh T2 admits only this specific original B1 metadata transition: actual current Goal ordinary revision, currentness, complete physical/body hashes and whole body/control must match T1's afterimage commitments, with the exact current matching Workflow binding and original body receipt. The original Goal accepted objective head/origin is unchanged. Generic valid history or a later objective/currentness update does not satisfy this join. A genuine intervening edit/association/source change refuses original activation unless an independently canonical owner rule explicitly admits it. Passive retained audit may observe a later changed current body, but grants no materialization, dispatch or source-currentness authority.

#### Existing binding records carry the original bridge

At T1 the original binding revision advances from its genuine prior revision to the next original association revision, preserving complete previous_revision, scope, host owner/epoch and actual writer-domain selection. The new associations array contains exactly one genuine WorkflowAssociation whose `active_run_ref=r`, `original_run_source` selects the complete prepared W0 physical body, execution owner/epoch match the actual Workflow owner, and original_binding_transaction_id is this actual T1. The new revision's active_run_ref equals both that association and B1's field. A prior active Plan or another Workflow is not overwritten to force this branch.

BindingOrigin's `before_control_sha256` is the full actual binding-control terminal preimage. `original_goal_body_sha256`, `original_goal_control_sha256` and `original_stop_control_sha256` commit the genuine B0/Goal-control/Stop outer preimages. `issued_revision_sha256` commits the complete newly assembled binding revision wrapper. Its issuer is the genuine original `owner.workflow.goal_binding.commit.v1` OriginalTransaction. Different participants retain their real operation IDs and owners; the native transaction establishes their actual same-transaction relationship. No string-equality shortcut turns the Goal receipt into the Workflow binding issuer.

For this bounded composition, the existing `BindingOrigin.original_source_members` also carries exact original physical selections for: B0; B1; after-Goal control; narrow Goal body receipt; W0 birth body/control and both original Workflow origins; reserved start outbox and its origin; original native compile source, certified graph and original accepted activation decision; original accepted Goal objective revision and origin. `BindingOriginalMemberRoles` makes those full role selections explicit in the transient native argument. The original publisher independently derives and verifies every selection from the full actual source or complete co-issued candidate. Additional genuine source members remain only if the actual original owner requires them and independently proves their complete provenance and acyclic dependency closure; no unknown member or source omission is accepted.

These members are original commitment metadata under the existing binding-origin contract, not an archive of old Goal/Workflow bodies. Before/after selectors at the same mutable key are deliberately distinct full commitments. On replay, their role comes from this original native contract and the retained original records, not a caller's tag. The B0 member equals the unchanged A4 launch selector after the explicit field mapping: native Storage instance comes from binding Scope, family/key/schema/version match, A4 physical_value_sha256 equals complete_value_sha256, and codec_id is the actual owner codec. No codec is guessed from a filename.

Binding control then selects the exact new revision/origin and authentic current writer domain with its original epoch/pending rules. The complete writer domain/head and all seven affecting writer categories are checked at entry and at the final predicate; a hidden writer or stale generation makes the association unavailable. Neither null active_run_ref nor an absent cache establishes the prior no-association precondition.

#### Mandatory original T0 binding reservation

GRS-074 requires association mutation to first reserve `BindingControl.pending`. T0 is that genuine original reservation by `owner.workflow.goal_binding.commit.v1`, not a new method, receipt or body mutation. `BindingReservationLowerArgument.before` is the whole actual pre-reservation Goal/history/control/Stop/binding/domain state, with empty binding pending and no associations. Its complete `prepared_revision` and `prepared_reserved_control` are independently derived by the original owner. The separate whole Workflow birth argument provides the fixed complete W0 candidate used by `WorkflowAssociation.original_run_source`; W0 is still unpublished. Preparing an exact admitted W0 candidate does not issue a birth receipt or grant authority.

The original owner reserves under exact whole BindingControl CAS and the actual Goal/Stop/registration fence. `pending.operation=workflow_attach`; operation ID, owner and epoch are the genuine original operation. `pending.candidate` equals the entire prepared new BindingRevision semantic record, including W0's exact full physical selector. `pending.expected_control_sha256` is the full pre-T0 binding-control outer digest; expected Goal body/control/Stop digests and writer-domain selection equal the full actual T0 originals. The reserved control preserves all other current revision/origin/domain/scope fields and advances control_epoch exactly once. T0 writes only this actual BindingControl reservation. B0 and Goal control remain current and unchanged; W0, B1, body receipt, binding revision/origin and outbox remain unissued.

At T1 the whole current reserved BindingControl is the terminal preimage in `FreshAssociationBefore`, never the older empty control. Its complete pending must be the same authentic original reservation, including immutable candidate and all original beforeimage commitments; the original owner retains and authenticates its reservation operation under the same native fences. A serialized pending-shaped object does not prove reservation. T1 does not reacquire a vanished pre-T0 mutable control: its original pending expected digest remains a commitment authenticated by the actual original reservation owner, not a replacement current read. Goal/control/Stop/domain commitments are checked against their actual current full values. A changed source, W0 candidate, owner, pending or control epoch refuses; there is no rebase or silent rewrite of the admitted candidate.

T1 publishes exactly the complete binding revision already present in its owning pending, clears only that pending and advances the actual reserved control epoch once again. `BindingOrigin.before_control_sha256` hashes this complete final reserved control, whereas `pending.expected_control_sha256` hashes the earlier pre-reservation control. They are intentionally different. All lower entries and the final pure joint predicate compare the actual reserved control and its complete immutable candidate after helpers. Interrupted reservation never becomes an absent-association success by clearing/relabeling pending; original pending disposition and fences remain required.

#### Acyclic complete T1 hash order

`Plans/workflow_activation_contracts/association-hash-dependencies.json` lists the exact dependency roles and is topologically checked. The following are complete prepared values, not previously issued receipts used as admission credentials:

1. Authenticate all actual prior Goal/history/control/Stop/binding/domain and accepted Workflow/compile/decision sources, including the complete actual T0 reserved binding control and immutable admitted revision/W0 candidate. Allocate only genuine original operation/run identities already owned by that admission. No future result identity is borrowed as a receipt.
2. Independently derive B1, its Goal currentness/semantic/outer hashes, complete original metadata intent, after-Goal control and narrow Goal body receipt. The intent has external_authority_ref=null; its independently authenticated native authorization contains no new BindingOrigin, after-binding-control or Workflow-origin hash. The narrow receipt is merely a candidate until T1 commits.
3. Independently derive complete W0 InitialGoalRunBody (`ready`, `activation_pending`, revision 1, no installed graph/required set/certification), its GoalRunControl, reserved start outbox, and their original A4 issuer origins. Their source bindings use already genuine upstream sources and previously assembled values. No W0/control/outbox origin, actual_permission_source, Stop/cancellation source or transitively referenced authority depends on the new BindingOrigin or after-binding-control. W0 retains B0's launch selector, not B1's future binding-origin hash.
4. Independently rederive the complete new BindingRevision from W0's complete physical selector, original prior revision/domain and actual association identity, and compare it exactly to T0’s complete immutable pending candidate. Build BindingOrigin from that complete revision wrapper plus the complete original preimages and the role members already assembled above. It may reference the prepared narrow Goal receipt and W0/control/outbox origins because none depends on BindingOrigin. This is co-issued candidate composition, not a claim that their future returned values already exist.
5. Build after-binding-control from the complete new revision and origin selections, advancing the actual reserved control epoch and clearing only the authentic owning pending. The actual lower Goal, Workflow and binding publishers independently compare the entire intended union after every returning helper and commit it together under one final pure native predicate, with no later helper/mutable gap. Independently authenticated whole readback precedes dependent release.

An original helper response is never the sole source of its own expected hash. Each participating owner independently derives its own complete candidate from its genuine originals before helpers and checks the entire candidate again after them. A source member that recursively references BindingOrigin or after-binding-control breaks the ordering and refuses; it is not omitted to make the graph acyclic. No new body's metadata contains a later source-origin hash to patch over the cycle.

##### Whole original global RunOperationResult participant

The original native method map includes `executor_run_operation_result` in `owner.executor.activation.materialize.v1`'s joint families. The complete `MaterializeCurrentCandidates.result` is per-WorkNode NativeOperationResult and does not supply that separate global result. `PreparedWorkflowMaterialization.native_run_result` therefore contains the entire unchanged native `StorageRunOperationResult`, and `native_run_result_origin` its entire unchanged `StoragePublicationOrigin`.

The actual original materialization owner independently derives this run-level result with operation=materialize, exact original run scope/operation and publication attribution, and after_control selecting the complete prepared native_run_control outer value. The RunExecutionControl.last_operation_id equals this actual operation. Fresh first materialization proves real absence of every selected native run-control/result/origin key under original Storage/activation exclusion; only that genuine birth permits before_revision=0 and before_control_physical_sha256=null. A restored missing row is unavailable, not this absence proof. The original graph-lock observation remains the actual original value, null only for genuine no-lock birth; no future observation is invented.

Compute the complete run-control wrapper before the full run result and then its original publication origin. The origin binds the actual result key, whole semantic result bytes, original materialization owner/operation/transaction and complete original source provenance under the unchanged native codec. T2's complete union includes this global result and origin with the full run control/origin, all per-WorkNode rows/controls/results/origins and A4 participants. Every lower and outer final predicate checks the complete values and authentic readback before dependent release; neither presence of an unused schema definition nor the per-WorkNode result replaces this participant. No run result is issued by a later repair after partial materialization.

#### T2 complete materialization union and exact preimages

Fresh T2 reads the actual complete W0 body/control/origins and reserved outbox currently stored after T1; it also reads `CurrentAssociatedGoalRead`, which contains full CURRENT B1/control/Stop/domain/binding values plus the original immutable association body receipt and member roles. It does not receive full B0. All original graph/request/intake/provisioning/requirements/seven durable inputs remain authenticated exactly as in EP-117 and the complete current materialization contract in Plans/workflow_activation_contracts/methods.json, including every actual preflight/test/Models collection member and GRS-075 underlying original graph/required-child emptiness.

For each native `MaterializeCurrentCandidates.inputs`, original_goal_run_body and original_goal_run_control equal the complete current Workflow preimages W0/control read at this actual materialization boundary. original_installed_graph and original_required_set are the complete staged original Workflow candidates for this same T2, not falsely described previously stored objects. Their genuine original publisher participates in the same final union. Whole native_worknode/control/result wrappers/origins and one native_run_control/origin are explicit in `PreparedWorkflowMaterialization`. Every member's corresponding semantic native candidate equals its full wrapper record, and every repeated run-control view equals the one actual global candidate. No native field is trimmed.

Born records and native WorkNodes begin queued with actual original accepted content; attempts/retries stay empty only under the genuine original absent-key birth predicate. Original materialization receipts bind their full born records. Installed graph and required set join all actual required members with exact source/graph/request/WorkNode bijections. New Workflow W1 preserves W0 identity, original B0 launch selector, original Goal lineage, execution owner and accepted decision, advances its own ordinary revision once, records the original records_materialized activation transition and installs the original graph/required-set bindings. GoalRunControl matches the complete W1 semantic hash/revision. GoalRun remains ready; certification remains absent. The shared Goal remains B1, and no new Goal body receipt or binding revision is issued in T2.

Build born member sources/origins and materialization receipts/origins, then installed graph/origin and required set/origin from complete genuine sources and earlier prepared values. Build full native WorkNode wrappers, controls selecting their complete outer hashes and native results selecting those complete wrappers; the global native run control uses the already assembled full installed_workgraph binding. Then derive all corresponding native origins. Build the original activation transition receipt/origin using actual prior W0/control, original causation and outbox, and the already assembled graph/required-set/member sources. Build W1 and its original issuer origin with source bindings to the actual previous body/origin and that transition/graph/required-set provenance. Finally build W1 control/origin, binding the complete W1 physical body/origin, previous control/origin and transition. No member/transition/graph/required-set origin depends on later W1/control origin. No transient candidate is treated as earlier issued evidence; the actual joint publisher commits the whole union or none.

If a genuine source or guard changes after helpers, original T2 publication refuses without changing B1/binding or overwriting earlier genuine T1 effects. Recovery does not erase a completed association merely because later materialization failed. Stop and original cancellation remain authoritative; neither T1 nor T2 releases a start event, first AppendReceipt, provider call or dispatch.

#### Current Workflow reads after mutable body replacement

`CurrentWorkflowLaunchChainRead` is the explicit successor current-read argument. The transient native inspection contains the complete CURRENT Workflow body/control/outbox and their original origins, original launch sources, retained birth body/control/outbox selectors with their actual immutable origins, and the complete retained activation transition/origin links. It deliberately has no field demanding full historical W0 or full old reserved-outbox bytes after those mutable rows advance. `RetainedWorkflowTransitionLink` contains full original compact transition receipt/origin plus original before/after physical selectors and after-body/control origins, not reconstructed old bodies.

Each original pre-start body transition must publish its after-body origin with exact actual prior body/origin and original transition receipt/origin bindings. The after-control origin must bind the exact prior control/origin, complete new body/origin and the same transition. Those metadata source bindings are part of the genuine original transaction, authored before publication from actual full available preimages. No new persistent source is introduced and no old origin is backfilled. For intermediate transitions, the next genuine origin's prior selector identifies the prior afterimage; the current full body/control verify the chain endpoint. The native reader derives and authenticates all link roles from the original stored origin/transition records and actual owner protocol. Caller-supplied link arrays are not proof.

The first birth commitment equals the original WorkflowAssociation.original_run_source and the birth members in the genuine T1 BindingOrigin. Link scope/keys/original issuer/causation/transition states and original activation revisions must be contiguous and match the actual registered key codec. Each after-body/control origin selects its actual emitted semantic record commitment and genuine prior bindings. The current full body/control matches the last complete physical selectors, semantic hash and owner/revision. Current GoalRun.original_goal_body remains the original B0 selector. Original accepted graph/decision/Goal lineage and exact preserved fields are checked under the actual original transition contract, without rereading disappeared previous body bytes.

This bounded chain covers the original A4 pre-start birth/materialize/stage/prepare transitions. Any subsequent start, cancellation, execution or certification writer requires its own already authorized complete original transition/source contract; this owner contract does not invent a generic transition or claim those separate event protocols are closed. An older current reader that requires full original activation_body must explicitly select this new current-read contract for the covered chain. Its old grammar stays exact for genuine retained historical availability; current body bytes are never returned mislabeled as the old initial body. Missing origin/transition custody, an unexplained intervening mutation or an unsupported later writer returns unavailable for dependent current action. It cannot be repaired by replaying the operation, creating a full-body archive or treating a receipt as the missing body's content.

Original passive receipt/origin audit may disclose surviving genuine metadata under current permission without reacquiring disposed B0/W0 content, and has action_authority=none. The current action path still needs the actual current full body/control and authentic exact transition chain; historical readability alone does not authorize source-currentness, materialization or dispatch.

The reserved-to-prepared start-outbox mutation obeys the same retained-source rule: its genuine new outbox origin binds the prior outbox selector/origin and its actual original staging/activation-receipt provenance. A current prepared outbox is read as prepared, with the original reserved selector retained only as a commitment. No current reader requires old reserved payload bytes or returns prepared bytes labeled reserved. Future event/first-receipt output remains absent under the unchanged pre-start outbox schema; its separate publication owner is not bypassed.


#### Explicit current reader and later lifecycle boundary

The original physical reader `owner.storage.activation_source.read_current.v1` explicitly composes `CurrentWorkflowLaunchChainRead` from `Plans/workflow_activation_contracts/schemas/workflow-birth-materialization-join.v4.schema.json` with `CurrentAssociatedGoalRead` from `Plans/workflow_activation_contracts/schemas/goal-association-join.v4.schema.json` when serving this admitted pre-start association source route. The native method map’s `association_current_join` selects these complete internal arguments in their separate current_materialization_source and current_goal_control realms. This is a real original entry requirement, not a stored unused schema. The native owner derives the internal inspection from actual current values and genuine retained original metadata; caller tags do not select a past body or authority.

The method’s physical return remains its exact complete current value plus genuine original origin, or its exact unavailable arm under the adopted A4 current-read contract. It does not add a Goal/Workflow inspection envelope, return current bytes labeled as old activation_body, expose a new public request discriminator, or write the inspection as a new durable family. Passive retained source/audit reads disclose only genuine surviving content permitted by its owner and carry no materialization or dispatch authority. Historical source grammar stays exact for historical interpretation; its requirement for full old B0/W0 content cannot silently be applied to the current successor.

This bounded transition chain covers original association, birth, materialization and the existing pre-start staging/preparation continuity only. `owner.workflow.activation.stage_entrypoints.v1` retains genuine required-entrypoint readiness and dispatch_released=false. `owner.workflow.activation.prepare_start.v1` prepares the actual ActivationReceipt and outbox with ready/start_event_pending; it does not issue a start EventRecord, first append receipt or dispatch. `owner.workflow.activation.cancel_before_mutation.v1` records only its original pre-start abort where that original no-mutation branch is admissible; it supplies no after-mutation settlement or new cancelled GoalRun event. Later start, execution, certification, cancellation settlement and their current readers require their separately explicit owner transition contracts; this pre-start join grants none of those writers.

Every independently callable original issuer, capture participant, head/artifact writer, Storage publisher, live/current/durable/retained reader, recovery reader and replay responder must enforce both native boundaries itself. Before its first returning helper it authenticates the complete actual operation, registered owner and epoch, native Storage/root/backend identity, whole original source values and beforeimages, current permissions, effective Stop/cancellation, writer/registration generations, deletion/tombstone/hold and coherent recovery state. It independently derives every complete permissible candidate and return from those sources. Caller-selected method, schema, family, codec, source mode, operation ID, owner string or serialized lease cannot establish that authority.

After all returning parsers, builders, codecs, copies, resolvers, validators, comparison helpers and currentness reads, the same original participant independently rechecks the whole authentic source/preimage set, actual native fences and entire candidate. A publisher checks its complete pending transaction union, including preserved/unrelated members; the outer joint publisher independently checks the complete joined union as well. One final pure predicate has no returning helper, asynchronous callback, logger or mutable gap before that participant’s commit or passive disclosure. A lower entry never inherits authority merely because its caller checked. Whole original readback with its own independent final predicate precedes dependent release. A later refusal preserves every genuine prior effect and never repairs a missing source by replaying its producer.

This unit establishes a canonical source contract and the required original-owner placements. Native installation and capability authentication, original source execution, all-writer exclusion, exact codec execution, redb atomicity/fsync/crash behavior, retained/current replay and coherent backup/restore remain NOT_RUN. Schema/source checks do not establish those properties. No WorkNode, NodeSeed, executable queue, runtime launch, PNC-019 enablement, readiness admission, event-depth pass, Step 9 campaign result, global D05 closure or governance seal follows from this adoption.

```yaml
plan_unit_id: GRS-077
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Original Workflow source, association and current activation custody. The actual T0 binding reservation,
  T1 original joint birth/metadata/association publication and later T2 materialization preserve exact
  whole sources and original owner identity. This exact historical/Project Workflow source edition remains
  Project-bound and unchanged in its schema, hashes and original predicates. Ordinary application Goal
  continuation is GRS-086 and cannot synthesize this Workflow/WorkGraph/WorkNode/certification evidence.
  An app-needed source/event requires its own complete admitted sibling rather than casting a null Project
  into this contract; native proof remains separate.
gui_related: false
gui_classification_reason: Defines original source, owner, storage and verification semantics without a visual surface.
split_recommended: false
depends_on:
- GRS-064
- GRS-074
- GRS-075
- CV-349
- SP-308
unblocks: []
acceptance_criteria:
- The actual T0 binding reservation, T1 original joint birth/metadata/association publication and later T2 materialization
  preserve exact whole sources and original owner identity.
- Goal metadata advances ordinary revision/currentness exactly once while preserving accepted objective lineage;
  the final binding commit consumes its genuine reserved pending/current epoch.
- Current reads join authentic surviving B1 and compact Workflow transition provenance without reacquiring overwritten
  B0/W0 bodies or substituting historical bytes.
- All seven whole durable original inputs and actual empty child-source authority precede materialization; unavailable
  or changed sources refuse.
validation_surfaces:
- Plans/workflow_activation_contracts/methods.json
- Plans/workflow_activation_contracts/schemas/goal-association-join.v4.schema.json
- Plans/workflow_activation_contracts/schemas/workflow-birth-materialization-join.v4.schema.json
- Plans/workflow_activation_contracts/association-hash-dependencies.json
- Plans/workflow_activation_schema_resources.json
risk_class: workflow_activation_original_source_or_lifetime_drift
reasoning_tier: high
context_scope: grs_077_activation_original_custody
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
  - "Plans/Decision_Log.md#DL-039"
  - "Plans/Decision_Log.md#DL-045"
  - "Plans/Decision_Log.md#DL-047"
  - "Plans/workflow_activation_contracts/methods.json"
  - "Plans/workflow_activation_contracts/physical-families.json"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids: []
negative_constraints:
- No public command, event or Goal lifecycle expansion and no fabricated original source or receipt.
- No full historical mutable-body archive, new retention policy, native field redaction, numeric coercion or automatic
  deployed migration.
- No WorkNode/NodeSeed/runtime/readiness/global event-depth or governance claim from source adoption.
```

ContractRef: ContractName:Plans/workflow_activation_contracts/methods.json, ContractName:Plans/workflow_activation_contracts/schemas/goal-association-join.v4.schema.json, ContractName:Plans/workflow_activation_contracts/schemas/workflow-birth-materialization-join.v4.schema.json, ContractName:Plans/workflow_activation_contracts/association-hash-dependencies.json, ContractName:Plans/workflow_activation_schema_resources.json


### GRS-078 - Original Workflow Goal cancellation with late event assignment

GRS-078 defines one original `cmd.chat.goal.cancel` profile, `goal_workflow_cancel_late_assignment.v1`, for the existing Workflow association. SP-304, SP-305, GRS-073..076 and SIR-050/051 source/currentness/final-release obligations remain, with the explicitly versioned Workflow settlement arm, original V3 result selection, physical carriers and late Storage assignment order below. The source prerequisites are EP-118/119 and SP-309. The original no-association and bound Plan V2 profiles remain active on their existing complete routes. `none_required` cannot represent this profile's actual nonnull Workflow association: the new disjoint arm is `workflow_settled`.

The complete central descriptor is `Plans/goal_runtime_workflow_cancel_contracts.schema.json#/$defs/GoalCancelResultV3`, schema ID `pm.goal.cancel.result.v3`. All six complete source schemas and their separately resolved Goal/native resource realms are selected by `Plans/goal_workflow_cancel_contracts/entry-boundaries.json` and `Plans/goal_workflow_cancel_schema_resources.json`. Schema registration defines a source contract; actual native installation and original admission remain independently required. SP-310 owns exact codecs, numeric commitments, physical profile composition, retention and Storage participation; SIR-052 owns original acceptance/terminal/replay; BRS-026 owns coherent backup and restore.

#### Whole installed profile and original admission

The public command and handler, actual owner.goal.cancel@1.0.0, owner.goal.host_stop@1.0.0, owner.goal.body.mutation@1.0.0 and owner.sir.goal_cancel@1.0.0 remain. Private method names in Plans/goal_workflow_cancel_contracts/methods.json identify new adapters of those actual native owners; a name, hash or schema does not install one. The complete schema/resource/codec/dispatch/read/write/backup graph is registered by the real original owners before a new operation can be admitted. The genuine original SIR acceptance selects `pm.goal.cancel.result.v3` and the complete new central GoalCancelResultV3 descriptor. The retained original V2 selection is never upgraded, reinterpreted or sent through this profile after acceptance. Ordinary no-association and bound Plan operations retain their original entire V2 schema, method, physical-key and SIR routes. The new complete schema preserves their arms for source accounting; the new live Workflow route admits only exact `workflow_requires_owner_disposition`, association_count=1 and actual nonnull Workflow owner/run association.

The Goal registry and native registry are separately resolved. Conflicting same-ID historic resources are not merged, silently substituted or fetched from network. Whole shared Goal arguments pass separately into the native boundary; each authentic owner reads the original corresponding complete values. A recursive schema-equivalence proof is type compatibility only, not common issuance or a permission transfer. The complete EP-119 D05 and EP-118 positive D06 profiles remain one-way prerequisites. They do not import this coordinator.

The entire native writer/reservation/dispatch graph must already have enrolled the original Workflow terminal publisher, original Goal terminal publisher and their actual registered scopes before actual Workflow run allocation/domain birth. Existing uncovered runs are unavailable; no post-Stop role enrollment, re-created birth, fabricated writer registration or empty-domain inference is permitted. This source adds no public writer role or work capability. The actual original cancellation control-plane participants are existing independently registered terminal services outside the work queues cut by Stop. Both original terminal publishers still execute their own actual first durable event barrier, source/currentness checks and original permissions after their required Stop. No user-effect queue is reopened, and no late callback or reclaimed work reservation may publish. A serialization claiming a registered role is not evidence of installation.

After C-source, BeforeStopEntry and CurrentStoppedGoalEntry carry the complete current StorageProgressHead and its complete selected immutable StorageProgress epoch as CurrentProgressPair. All inheriting owners/event/append/control entries re-fetch that pair under the actual original Storage owner for their own current phase. The exact versioned head key, epoch key, scope, operation, progress_epoch and whole outer snapshot hash must agree, and the actual phase must be the proper original predecessor for that method. A serialized pair does not establish native currentness. A later phase never reuses an earlier held head. Original selected terminal progress is a separate complete epoch wrapper supplied explicitly to terminal publication and both retained readers; authenticate its exact original selected key/codec/epoch/full outer hash against the immutable terminal or terminal staging input. It is never replaced by the current head or a later epoch. SourceCapture has only its original genuine creation/absence admission and does not require a future head.

At every private method entry, the actual original owners independently obtain the complete typed inputs, complete native current controls/origins, original source and output candidates applicable to that phase. All identity, source, operation, scope, owner epoch, permission, deletion, backup/root and codec participants agree. Each returning helper is followed by the full pure final predicate against those actual current participants. No helper or unguarded interleaving occurs between that predicate and a write or passive release. Native capabilities cannot be reconstructed from the arguments. BeforeStopNativeEntry's registrations are checked against the actual original exhaustive writer inventory and native boot/owner/domain/lineage sources; the exact original current-start admission must be covered by its proper pre-Stop phase. No future DomainCut or successful D05/D06 is required before Stop.

#### Exact ordered original effects

1. C-source uses full SourceCaptureEntry and the actual pre-Stop native admission. Original Goal body, accepted revision/history/origins, BodyControlV2, current host Stop and complete execution-binding domain/control/revision/origin/selection agree. Actual original accepted SIR identity/nonterminal outcome and producer identity/time are preserved. SourceAudit and new v2 progress/head source_admitted epoch 0 issue together. BindingSelection is genuinely coissued under the same original binding exclusion; it is not a prerequisite fabricated before the source transaction. Existing active/paused/blocked source statuses and complete existing Stop epochs retain their canonical meanings; no absent or old Stop is converted to zero.
2. The real original SIR acknowledgment barrier and authentic acknowledged outcome are read back. Preparation validates whole BeforeStopEntry and BeforeStopNativeEntry, actual installed codecs, complete accepted input graph, exact event template and complete numeric path inventory. It qualifies known values and all permitted genuinely runtime-derived domains without a future next-sequence value. Storage issues immutable BeforeStopReadiness. No exclusive append/rotation/selection fence or sequence reservation crosses C-stop, D05 drains or D06 publication. Readiness gives no first receipt, current source, settlement or success authority.
3. C-stop consumes StopPublicationEntry plus pre-Stop native source at the actual shared host/Goal/Storage fence. It performs exactly original durable StopControl succession, immutable StopReceipt, BodyControlV2 cancellation_pending and stop_reserved progress/head epoch 1. The progress field reservation_sha256 retains its original shared-body cancellation reservation meaning; it is not the late append reservation or readiness hash. Genuine existing ordinary body pending can settle once as the original owner permits before C-receipt, but cancellation does not rewrite the body or target a new revision. Readiness is authenticated original custody and cannot be regenerated after a refused source.
4. C-receipt requires current authentic stopped Goal/host/body custody, no uncleared ordinary pending, and the original control-plane admission. It issues the original minimal CancellationReceipt and receipt_committed epoch 2 atomically. cancellation_id remains the originally accepted operation_id, physical receipt key remains `goal_cancel_receipt:O`, and accepted_at remains the exact original producer occurred_at_utc. The receipt proves acceptance and Stop only.
5. The real D05 owners complete current safe-stop aggregation with the complete EP-118/119 current-start and separate current-Goal argument, closing all existing required work admission/drain/absence obligations. Actual original positive D06 then uses its unchanged methods/protocol and full successful D05 input. If Workflow was nonterminal, D06 performs its original cancelled run transition and its own original `goal_run.cancelled` event plus first receipt; if originally terminal, it preserves the authentic certified/failed/cancelled result without inventing that event. Both branches still require the full current D05/current-start proof stipulated by positive D06. This is not a boolean D05 success substitution.
6. C-owners receives full OriginalOwnersEntry and full OriginalOwnersNativeEntry, including complete current positive D06 SuccessfulReadback and original start/Goal/control-plane companions. Goal scope, original binding run and owner/epoch, original Goal Stop/receipt, D05 result/origin, D06 operation/result/origin/run branch and current full bodies agree under the actual joint native boundary. ScopeProof selects the complete actual D06 result wrapper and original origin and complete D05 result/origin with actual outer hashes. WorkflowOwnerSettlement has kind=workflow_settled; its owner result ref/hash is that exact D06 result wrapper, scope ref/hash is this actual ScopeProof wrapper, schedule/quota refs are null, and the exact original nonnull no_bound_plan execution association remains. ScopeProof and owners_settled progress epoch 3 publish atomically. Reusing none_required is forbidden.
7. C-event freezes the unchanged original producer input in event_ready progress epoch 4. The original accepted event ID, idempotency key, payload, producer sequence, owner/version and timestamp spelling remain. It is still one Goal cancellation event. Workflow settlement does not replace the Goal event or emit it from the Workflow event producer.
8. Only now does the real Storage append owner enter LatePrepareEntry with complete current append sink/manifest/sequence allocator and positive native/Goal companions. It obtains one genuine exclusive append/rotation/selection fence and actual next-sequence/segment/manifest/offset reservation for this original Goal event. Whole LateAssignmentEntry contains the actual complete typed Storage-assigned EventRecord, full original producer, exact current sources, actual reservation and all complete numeric domains/codecs. The local source is rechecked after every helper before the reservation/effect. No actual event or first receipt is required before this reservation. Its actual sequence is not borrowed from D06's earlier event or predicted before Stop.
9. Storage checks every actual late integer and complete actual encoded value against the exact original route codecs and bounds, then issues LateAssignmentAudit. Complete EventRecord equality and producer semantic digest checks use all fields. The audit is compact original assignment custody, not a stored EventRecord or an authorization. It is tied to the exact same still-held actual reservation and native boot/owner/fence/transaction. The original append method consumes that full input, audit and actual native current companions and performs the real SP-278/SP-286 append and first barrier. It releases its append reservation only after actual append completion or authenticated abandonment under the existing owner. No D05 or D06 append is nested inside this exclusive fence.
10. Authentic original append success yields full original EventRecord, source frame, current append sources, index checkpoint/generation/frontier/read-token/row, full-value result, original custody and first receipt. Every source frame byte/locator/index selection is authenticated by the real current source owner and joined to the exact original event and actual assigned sequence/reservation. The original index token is actual owner issued and held, not reconstructed from checkpoint fields; an optional index miss proves no absence. The full result alone proves no current event. event_issued progress advances from event_ready, or authentic event_unknown may precede event_issued under the canonical resolution rule.
11. C-publish uses full PostOwnersEntry, current native successful disposition and full OriginalGoalAppendReadback. Under the sole shared body owner, verify unchanged original body, revision, complete history and origin, exact cancellation_pending, no ordinary pending and current original permissions/root/Stop. An authentic complete monotonic still-latched Stop successor is allowed exactly as original SP-304; a changed target or resumed Goal is not. Atomically set the actual receipt marker, clear only cancellation_pending, increment control_epoch, and issue immutable v2 ControlPublication and control_published progress. Body text, revision, timestamps, history and current Stop are preserved.
12. Original SIR successful terminal publication receives SucceededTerminalEntry plus complete append and native current companions. The V3 result, original terminal CommandOutcome/CommandResponse and immutable v2 terminal join the exact actual original source and selected immutable progress snapshot. They publish together at the original SIR boundary. terminal_progress_selector names the original versioned epoch key/full outer hash; it is never rebound to a later head. No schema/hash is evidence of actual native terminal publication.

#### Failure, resolution and passive audit

A known refusal before any original Stop can yield no_effect only with the original complete no-effect proof. A post-Stop refusal, unsupported actual late numeric value, lost native reservation, unavailable current source or lost current permission preserves genuine Stop/receipt/D05/D06/append/control effects and classifies the actual original state under the existing unknown/recovery-required rules. It cannot manufacture no_effect, success, an earlier timestamp, rounded integer or refreshed command acceptance. The unsettled terminal adapter does not require a nonexistent D06 result, late assignment, receipt or successful publication; its full original TerminalInput phase/proof remains mandatory. An earlier final unknown is immutable even if original effects are subsequently resolved; replay returns that original unknown.

Late reservation release/loss does not grant reacquisition, rotation refresh or a second original assignment in this profile. If no authenticated append occurred and the one original reservation is no longer valid, the operation remains bounded pending/unavailable with genuine original effects preserved. If original effects actually occurred, their real original owners may classify/read them through their existing authenticated original custody. Same-owner in-place restart may dispatch only an already admitted original stage whose complete native source/fence prerequisites still hold; no new source IDs, role, producer, acceptance or reservation is invented. A live revoked source cannot silently switch into recovery within that call. This conservative source contract claims no eventual-success guarantee for lost reservations.

Retained succeeded replay consumes the complete original SourceAudit/terminal, compact original ScopeProof/Assignment and D06 retained result/origin through its exact retained reader. It reports original facts only and requires no fresh Goal body, Workflow runtime, current-start or current D05 success. Retained no_effect/unknown replay requires no nonexistent success metadata. Actual retained owner issuance, whole selected progress/terminal/result joins and current passive read permission/deletion/hold/backup rules still apply. Neither creates action authority. Current event inspection independently requires genuine current SP-278 full value/source/index evidence and the original first receipt/custody. For this original Workflow V3 profile, GRS-081/SIR-053/SP-313 select the complete private read_original_inspection_custody.v1 and inspect_current_event.v2 source graph; the original inspector v1 remains unchanged source lineage without implicit installation. Disposed original event bytes cannot be reconstructed from full-value hashes, receipts, terminal copies or a stored producer. Historical terminal replay does not assert current event availability.

#### Explicit unproved installation prerequisites

The source does not assert installed end-to-end cancellation. The separate canonical v3 goal_run.started/goal_run.cancelled event-family producer, consumer, schema registry, source query and backup adoption must be complete before this original profile is installed. All genuine native original owner/writer/codec/root/backup proofs must then qualify independently. Complete source schemas and this source-contract adoption do not discharge those installation predicates.

Inherited historical completion aliases in the native prerequisite map remain explicitly noncallable. Their inherited unresolved sites remain outside the fixed Plans/goal_workflow_cancel_contracts/entry-boundaries.json route boundary; no historical URI is rebound to a different current same-ID resource, even if selected definitions compare equal. Only exact method-map roots can enter this coordinator. The complete live roots must resolve in their own original realms and must not reach the unresolved historical target. A future required target needs a distinct reviewed full successor or separate historical realm.

```yaml
plan_unit_id: GRS-078
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Original Workflow Goal cancellation with late event assignment. Genuine original SIR V3 acceptance
  precedes source capture; old V2 profiles remain active and immutable.
gui_related: false
gui_classification_reason: Defines native owner, typed source, physical custody and verification semantics without
  a visual surface.
split_recommended: false
depends_on:
- GRS-076
- GRS-077
- EP-118
- EP-119
- SP-309
- SIR-051
unblocks: []
acceptance_criteria:
- Genuine original SIR V3 acceptance precedes source capture; old V2 profiles remain active and immutable.
- BeforeStopReadiness qualifies whole source and numeric domains without an exclusive append reservation; Stop,
  receipt and complete D05/D06 effects precede actual late Goal assignment.
- All fifteen explicit methods consume complete original typed source roots in their fixed isolated resource realms
  and repeat full entry and final predicates.
- Terminal and retained routes use the authentic original selected immutable progress epoch and distinguish actual
  current source from historical issuance.
- Lost reservation, unknown terminal, revoked source and earlier real effects remain truthful; installation and
  native proof remain required.
validation_surfaces:
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
- Plans/storage_value_registry.json
risk_class: original_goal_workflow_source_custody_or_native_admission_drift
reasoning_tier: high
context_scope: grs_078_original_source_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
source_atom_ids: []
negative_constraints:
- No public command, event-membership, Goal lifecycle or retention-policy expansion.
- No fabricated source, absence, original acceptance, native authority, receipt, reservation or retrospective
  enrollment.
- No numeric coercion, lossy codec, stored header relabelling, dropped diagnostic branch or rewritten immutable
  terminal.
- No WorkNode/NodeSeed/runtime/readiness/event-depth/global safe-stop or governance claim from source adoption.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts W2, GRS-1131 and SP-1133 for its actual original Workflow cancellation source and M2-M9 migration custody. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/goal_runtime_workflow_cancel_contracts.schema.json, ContractName:Plans/goal_workflow_cancel_schema_resources.json, ContractName:Plans/goal_workflow_cancel_contracts/entry-boundaries.json, ContractName:Plans/goal_workflow_cancel_contracts/methods.json, ContractName:Plans/goal_workflow_cancel_contracts/numeric-paths.json, ContractName:Plans/goal_workflow_cancel_contracts/physical-profiles.json, ContractName:Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json


### GRS-079 - Exact original Workflow started-v3 semantics and read roles

This unit adopts exactly the existing `event-family-goal-run-started` row at family revision 3.0.0. Registry membership remains 42; the other 41 complete rows, including goal_run.cancelled, are unchanged. The selected payload is the complete existing `Plans/executor_cancellation_contracts/schemas/goal-run-started.v3.schema.json` resource, schema ID `pm.goal_runtime_event.goal_run_started.schema.v3`, under outer EventRecord 2.0.0. The former v2 payload resource and all 22 original definitions remain byte-exact historical interpretation. The v2 EA-UND-0020-GOAL registration/expected-Goal-revision clauses remain applicable only to the original v2 profile; this exact active source route uses the split clocks below. No sibling Goal/GoalRun event, Executor attempt run.started, or old accepted profile is upgraded by name or alias.

The whole common v3 payload retains event name/version, exact occurred time, project/Goal identity, authentic unchanged Goal revision, actor/execution role, requested/effective provider/model/account, correlation and all required evidence/artifact and optional approved source fields. `expected_goal_revision` and retired `parent_goal_id` are absent from this route. `expected_goal_run_revision`, `goal_run_revision` and inner idempotency_key are required; the two Workflow revisions are the actual original before revision and before-plus-one. The six event-specific fields remain goal_run_id, workgraph_ref, activation_receipt_ref, active_worknode_request_refs, write_mode and certification_tier. Active request membership is the nonempty exact accepted required set, not one representative node. Outer run identity equals the original Workflow GoalRun; all optional thread, actor/provider/model/account and correlation/causation joins use the authentic original producer source. Focus, Settings and later reconstruction cannot supply them.

Original `owner.workflow.activation.commit_start.v2` with `owner.storage.workflow_start.commit_original.v2` retains the complete EP-118/SP-309 start coordinator and separate whole Goal argument. Original activation/readiness proves materialization, staged entrypoints, exact accepted requests, current permission/write authority, provider/model/account resolution, budget, parallelism, writer-capable Storage and no effective Stop. The actual coordinated publication commits ready-to-running and start_event_pending-to-active once, advances native body/activation revisions once, preserves Goal body/control, and publishes the one complete original Event/first receipt/custody plus full native/Start/D01 union. No actual pre-append dispatch, provider call or Usage charge follows from this event or a candidate. Original prestart abort requires genuine proof of no original append/effect and cannot reinterpret a committed start.

The idempotency key remains `pm.goal-runtime-event.v3:` plus lowercase SHA-256 of RFC8785 JCS of `["pm.goal-runtime-event-idempotency.v3", scope_partition, "goal_run.started", project_id, goal_id, goal_revision, expected_goal_run_revision, goal_run_revision, goal_run_id, workgraph_ref, activation_receipt_ref]`. Storage owns exact scope_partition and inner/outer keys byte-equal. Only GoalRunStarted normalizes to goal_run.started with original alias evidence. BuildStarted and other aliases are rejected. Original same-identity/same-digest custody admits no new append/CAS/effect; conflicting digest is idempotency_conflict, stale original Workflow revision is revision_conflict, and unprovable dedupe is dedupe_unavailable. A missing acknowledgement, expired event or newly generated key/timestamp cannot restart the original run. The full original PublicationResult exists only at the held original invocation; later source inspection never reconstructs historical native bodies or a complete original input argument.

SP-214 and D-R20 require the durable GoalRun projection role. This route materializes that role with exactly one versioned derived row per original Workflow run and its own complete generation checkpoint under SP-311. It does not replace the role with a native-body pointer or passive none_required. The five exact source methods are read_retained_native, inspect_original, project_prefix, read_historical and read_current under `owner.goal_run.started.<method>.v1`. The first two and the two final readers have no durable effects/cursor/checkpoint; that zero-effect disposition is specific to those passive methods. project_prefix alone owns its complete projection/checkpoint transaction and is never exempt.

Projection means running/active at the original authenticated started event. Every field derives from the full original typed Event and entire authentic retained Start/D01 causal custody. Known outside-run records are verified no-ops in the global prefix; this same run's replanned, blocked, certified, cancelled or stopped event is unsupported by this bounded reducer and stops before its row. Unknown/malformed rows likewise prevent claimed full coverage. A second original start or conflicting native causal record is refused. No terminal or later-running state is guessed from an event name or silence.

Historical read explicitly asserts original facts only and requires the full original retained Event and causal custody. Current read additionally requires full fresh D01/native Start and separate current Goal controls under the original native boundary, the whole processed global prefix at the actual generic frontier and equality of current native issuance commitment to the original projected running issuance. Native D06 advancement, pending/Stopped authority, changed controls, unprocessed relevant event or unavailable source makes this current view unavailable. `Unavailable` describes source quality, not a fifth Goal state or fabricated Workflow state. Actual later native state keeps its own owner and is never overwritten by the projection. Orchestrator, Goal Runtime views and certification readers consume these exact views; no projection or receipt becomes certification, dispatch, resume, cancellation, Goal mutation or provider/tool/Usage authority.

All actual original owners apply complete independent entry and final guards before write or passive release, including the lower Storage/native custody participants. Complete current/as-of-source behavior, generation/prefix algorithms, retention and loss rules are the full SP-311 contract; original native causal joins are EP-120 and coherent recovery/disclosure is BRS-027. Source admission does not itself prove installed v3 producer/consumer/codec/root/backup services, Event depth or native runtime execution. Those gates remain unavailable until independently qualified. Goal retains exactly its existing four states; no WorkNodes, executable task, checkpoint compiler success, global safe-stop result or governance seal is created.

```yaml
plan_unit_id: GRS-079
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Complete original started-v3 source and bounded consumer ownership; native execution remains unproved.
  This exact historical/Project Workflow source edition remains Project-bound and unchanged in its schema,
  hashes and original predicates. Ordinary application Goal continuation is GRS-086 and cannot synthesize
  this Workflow/WorkGraph/WorkNode/certification evidence. An app-needed source/event requires its own
  complete admitted sibling rather than casting a null Project into this contract; native proof remains
  separate.
gui_related: false
gui_classification_reason: Defines original runtime source, custody, replay and retention contracts without a visual surface.
split_recommended: false
depends_on:
- GRS-031
- SP-214
- EP-118
unblocks: []
acceptance_criteria:
- Exact original whole source and retained/current boundary is preserved.
- Only the existing started Event family changes; all other Event rows and all 278 Storage rows and 27 policies remain exact.
- The mandatory durable projection has complete atomic generation/checkpoint ownership.
- Source definitions do not claim installed native authority, Event depth or runtime execution.
validation_surfaces:
- Plans/goal_current_writer_oracle_fixtures.json
- python3 scripts/pm_goal_current_writer_oracles.py
- Plans/goal_run_started_consumer_contracts/consumer.schema.json
- Plans/goal_run_started_consumer_contracts/methods.json
- Plans/goal_run_started_consumer_contracts/physical-families.json
- Plans/goal_run_started_consumer_schema_resources.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
risk_class: original_started_source_or_projection_currentness_drift
reasoning_tier: high
context_scope: original_started_v3_consumer_adoption
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
  - "Plans/Executor_Protocol.md#EP-118"
  - "Plans/storage-plan.md#SP-309"
  - "Plans/Backup_Restore_System.md#BRS-025"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids: []
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly `goal_run.started` adopts `GRS-1132`, `SP-1134` and `ATS-1118` with complete original `W3` boundaries in `Plans/goal_own_c_contracts/protocol.md`. This is newly authored contract work; the full inherited-root oracle corpus remains an explicit integration obligation, not native execution evidence.



Amended 2026-11-04 (DL-045 depth): writer cutoff, reader withdrawal and rebuild fences for goal_run.started v3 follow SP-424.

### GRS-080 - Positive original cancelled-v3 semantics and bounded read roles

This source adoption changes only the existing event-family-goal-run-cancelled row to revision 3.0.0, selecting the entire already canonical Plans/executor_cancellation_contracts/schemas/goal-run-cancelled.v3.schema.json resource, schema ID pm.goal_runtime_event.goal_run_cancelled.schema.v3, under complete outer EventRecord 2.0.0. The 42-member Event inventory and other 41 complete rows, including started-v3, remain exact. The old full cancelled-v2 payload resource and its original interpretation remain unchanged. Native execution and Event-depth qualification do not follow from this row.

D-R17 and EP118 own positive native cancellation from a genuine legal nonterminal Workflow, including blocked or stopped. The native body status becomes cancelled and body revision advances exactly once; all other fields, including activation state/revision, remain unchanged. Goal body/control, objective/history/lifecycle, active_run_ref/association, original Stop latch, WorkNode/Attempt/prior results, schedules and quota remain under their existing owners and preservation rules. This is no fifth Goal state, resumed run, replan or newly cancelled already-terminal run. Already terminal native state is preserved byte-for-byte without a new cancelled Event and still needs genuine full D05 success to assert settlement.

The full common v3 runtime envelope preserves authentic project/Goal/run identity, actor/execution role, provider/model/account, exact original timestamps, correlation/causation and every required/optional evidence/artifact/source field. It contains unchanged original Goal context goal_revision and separate required expected_goal_run_revision/goal_run_revision. The latter are exactly the genuine original native before body revision and its successor, matching the complete coissued D01 commitments. An expected Goal revision from v2 is not silently reinterpreted as the Workflow clock. Inner and outer payload schemas/names/identity and keys match the entire genuine original EventCandidate and first original stored Event; current focus, settings or later reconstruction cannot supply missing original fields.

Only user_cancelled is admitted by this positive route. The event-specific payload has exact goal_run_id, cancel_reason, mutation_started, settlement_refs and optional rollback_refs. All effect branches come from genuine exhaustive original D-R17/D05/native FileSafe/process owners: false mutation requires empty settlements and absent rollback; true mutation requires the nonempty genuine durable settlement set, with rollback refs only for actual original rollback. Every required disposition became durable before append. Empty dispatch, a rollback selector, enum or copied result is not original effect proof. activation_aborted/cancelled_before_mutation belongs to its separate owner route and is not enabled here.

The exact idempotency key is pm.goal-runtime-event.v3: plus lowercase SHA-256 of RFC8785 JCS of ["pm.goal-runtime-event-idempotency.v3", scope_partition, "goal_run.cancelled", project_id, goal_id, goal_revision, expected_goal_run_revision, goal_run_revision, goal_run_id, "user_cancelled", mutation_started]. Storage owns reversible scope_partition. Inner and outer keys byte-equal. Producer semantic digest and full stored-value commitment remain separate exact codecs. Original same-key/same-digest custody returns the first original Event/receipt/transition; no second append, timestamp or revision. Changed digest maps to D06 immutable_conflict through original Storage idempotency_conflict; a different key never bypasses native/Goal/Stop/CAS fences. Tail catch-up and dedupe_unavailable retain original Storage authority.

SP214's mandatory per-Workflow-run projection is the separate v4 combined started/cancelled family and owned checkpoint in SP-312. It does not replace that role with a body pointer, metadata-only receipt or none_required. Only owner.goal_run.started_cancelled.project_prefix.v1 has durable effects, restricted to its complete derived row/checkpoint transaction. The two cancelled retained/original readers and combined historical/current readers are passive with no own durable progress. That passive disposition cannot exempt the projector.

The combined reducer supports exactly the already adopted original started-v3 and this positive cancelled-v3. It preserves every original started source/transition/current-read predicate through explicit versioned composition. Known outside-run events count as no-ops only after full generic original validation. Same-run replanned, blocked, certified, stopped, incompatible v2/v3 profile or any other unsupported GoalRun event halts before its row; unknown or malformed generic source also prevents coverage. The native D06's legal source-state breadth is not narrowed: a genuine cancellation after an unsupported event may be passively inspected while this bounded current projector cannot cross the earlier row. No status is inferred from event name, silence or an empty filtered scan.

The original cancelled reader independently requires the complete original Event and original D06/D05/D01/Start custody plus separate original Goal/FileSafe/process effect proof. Retained native audit can return complete genuine metadata without claiming full Event availability. Historical projection asserts original facts only and rederives its whole selected branch from still-retained sources. Current cancelled view additionally requires full freshly admitted positive CurrentRead and CurrentSuccessfulReadback, whole D05/current Start and separate current Goal Stop/current-controls arguments at the actual held native boundary, exact matching current native body/control and the complete current generic frontier. Current started view preserves the complete original current Start/native/separate Goal predicate. Changed or missing sources make the dependent view unavailable; no current state is guessed or mutated.

All six methods and each lower source/effect/Storage/disclosure helper independently obtain entire authentic applicable entry sources and complete candidate before returning helpers, then reevaluate the whole pure final predicate after each helper and immediately before their own effect/release without an intervening helper or unguarded gap. Caller-supplied values, prior checks, hashes and selectors provide no authority. Complete algorithms and source-coupled retention are SP-312, original causal ownership is EP-121 and recovery/disclosure is BRS-028. Goal retains its existing four states. This source route creates no native action, dispatch, certification, WorkNode, runtime qualification or governance result.

```yaml
plan_unit_id: GRS-080
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Complete positive original cancelled-v3 source consumer and bounded versioned projector ownership;
  native execution remains unproved. This exact historical/Project Workflow source edition remains
  Project-bound and unchanged in its schema, hashes and original predicates. Ordinary application Goal
  continuation is GRS-086 and cannot synthesize this Workflow/WorkGraph/WorkNode/certification evidence.
  An app-needed source/event requires its own complete admitted sibling rather than casting a null Project
  into this contract; native proof remains separate.
gui_related: false
gui_classification_reason: Original runtime custody and derived source currentness contract without visual presentation.
split_recommended: false
depends_on:
- GRS-031
- SP-214
- EP-118
- GRS-079
unblocks: []
acceptance_criteria:
- Whole original Event/native/Goal/effect sources and independent helper entry/final predicates are preserved.
- Only the cancelled Event row changes; two separate derived families preserve all 280 expected predecessor rows and all 27 policies.
- Existing started-v3 profiles and methods remain unchanged, with explicit fresh combined generation/cutover.
- Source adoption does not qualify installed native authority, Event depth, runtime or governance.
validation_surfaces:
- Plans/goal_current_writer_oracle_fixtures.json
- python3 scripts/pm_goal_current_writer_oracles.py
- Plans/goal_run_cancelled_consumer_contracts/consumer.schema.json
- Plans/goal_run_cancelled_consumer_contracts/cancelled-causal-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/goal-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/filesafe-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/methods.json
- Plans/goal_run_cancelled_consumer_contracts/physical-families.json
- Plans/goal_run_cancelled_consumer_schema_resources.json
- Plans/storage_value_registry.json
- Plans/event_family_registry.json
risk_class: original_cancelled_source_or_combined_projection_currentness_drift
reasoning_tier: high
context_scope: positive_cancelled_v3_consumer_adoption
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
  - "Plans/Executor_Protocol.md#EP-118"
  - "Plans/storage-plan.md#SP-309"
  - "Plans/Backup_Restore_System.md#BRS-025"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids: []
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly `goal_run.cancelled` adopts `GRS-1133`, `SP-1135` and `ATS-1118` with complete original `W4` boundaries in `Plans/goal_own_c_contracts/protocol.md`. This is newly authored contract work; the full inherited-root oracle corpus remains an explicit integration obligation, not native execution evidence.



Amended 2026-11-04 (DL-045 depth): writer cutoff, reader withdrawal and rebuild fences for goal_run.cancelled v3 follow SP-425.

### GRS-081 - Original Workflow Goal cancellation private current inspection

GRS-081 adopts exactly owner.goal.workflow_cancel.read_original_inspection_custody.v1 and owner.goal.workflow_cancel.inspect_current_event.v2 as complete private original-owner source contracts for already accepted goal_workflow_cancel_late_assignment.v1 / pm.goal.cancel.result.v3 Workflow operations. SIR-053 owns explicit native private descriptor selection and SP-313 contains the complete normative inspection protocol. This source adoption fills only the original audit/frozen-producer/progress-custody binding required by SP-304; it does not itself install or qualify a reader.

The selected whole original SourceAudit, Stop/minimal receipt wrappers, actual current progress head plus selected immutable epoch, exact selector and full frozen producer remain authentic original owner-held values. Current inspection additionally requires the complete actual current Event/source/index/frontier, original first/full-value custody and late assignment through their existing owners. Every independently callable source reader, inspector and lower helper authenticates its entire input and allowed candidate before helpers and repeats the pure complete predicate after its last helper under the real disclosure fence. A helper result, copied descriptor, commitment or equal Event cannot reconstruct original acceptance or source.

Preterminal event_ready and event_unknown may be observed with genuine append/custody/current-source evidence and complete frozen inputs; no terminal, fresh Goal body/Workflow state, current Start or D05/D06 success is added as a passive read prerequisite. Historical unknown remains its own immutable outcome. Contradictory genuine evidence or missing original source yields typed unavailable without mutation, automatic retry, missing-source recovery or partial authoritative disclosure. The private bundle grants no public audit API or action authority.

The original inspector v1 signature/resources remain complete source lineage without implicit widening or installation. Current Goal stays text with active, paused, blocked and completed; no fifth state or child/phase/budget revival occurs. Existing cmd.chat.goal.cancel, original V3 result acceptance, active original V2 no-association/bound Plan routes, all native writers, physical wrappers/keys/codecs/policies and retained replay are unchanged. The separate Workflow Event source/consumer/checkpoint contracts remain independent; this passive inspector owns no durable effect or checkpoint. BRS-026 and the source owners retain original lawful disclosure/backup/restore/hold/deletion and missing-source disposition. Native/source/codec/atomicity/crash/restore qualification, Event depth and runtime execution remain NOT_RUN or NOT_PROVED.

```yaml
plan_unit_id: GRS-081
unit_type: schema_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
gui_related: false
title: Original Workflow Goal cancellation private current inspection
canonical_text: GRS-081 adopts exactly owner.goal.workflow_cancel.read_original_inspection_custody.v1
  and owner.goal.workflow_cancel.inspect_current_event.v2 as complete private original-owner
  source contracts for already accepted goal_workflow_cancel_late_assignment.v1 /
  pm.goal.cancel.result.v3 Workflow operations. SIR-053 owns explicit native private
  descriptor selection and SP-313 contains the complete normative inspection protocol.
  This source adoption fills only the original audit/frozen-producer/progress-custody
  binding required by SP-304; it does not itself install or qualify a reader.
unblocks: []
acceptance_criteria:
- Complete original source graph and independently enforced entry/final passive boundaries
  are selected.
- All original accepted profiles, stored wrappers, keys, producer routes and source
  lifetimes remain unchanged.
- Native installation and execution, Event depth, readiness and governance remain
  independently unqualified.
depends_on:
- GRS-078
- SP-313
validation_surfaces:
- Plans/Goal_Runtime_System.md#GRS-078
- Plans/Shared_Integration_Runtime.md#SIR-052
- Plans/storage-plan.md#SP-304
- Plans/storage-plan.md#SP-310
- Plans/Backup_Restore_System.md#BRS-026
- Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json
- Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json
- Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json
risk_class: original_goal_inspection_source_or_disclosure_drift
reasoning_tier: high
context_scope: grs_081_source_contract
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Goal_Runtime_System.md#GRS-078
- Plans/Shared_Integration_Runtime.md#SIR-052
- Plans/storage-plan.md#SP-304
- Plans/storage-plan.md#SP-310
- Plans/Backup_Restore_System.md#BRS-026
- Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json
- Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json
- Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json
source_atom_ids: []
negative_constraints:
- No public command/result/Event/Goal-state or original accepted-profile change.
- No source reconstruction, new archive, lifetime extension, implicit recovery or
  original authority fabrication.
- No native writer/capability, projector/checkpoint, Event depth or runtime qualification
  from source adoption.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts W2, GRS-1131 and SP-1133 for its complete private current-inspection entry/helper/final boundaries. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-078, ContractName:Plans/Shared_Integration_Runtime.md#SIR-052, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/storage-plan.md#SP-310, ContractName:Plans/Backup_Restore_System.md#BRS-026, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json, ContractName:Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json


## GRS-082 — Fresh Standard Workflow certification original source (2026-09-20)

```yaml
plan_unit_id: GRS-082
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: The original owning Workflow controller or its assigned canonical artifact owner issues the full
  original final Workflow decision; a worker, Auditor input, projected state or body receipt never substitutes.
  The newly bound successful source requires every original eight Workflow completion checks actually true under
  complete owner/runtime/admission evidence, all genuinely required WorkNodes complete, original criteria satisfied
  with nonempty evidence, authenticated empty child-Goal requirements, and genuine current Goal/Workflow permissions
  without effective Stop or cancellation. Optional criterion dispositions remain truthful. The complete chain proceeds
  through Workflow provisional_success, original Standard final decision, Storage's durable original Standard v2
  receipt and its coissued capture origin, and native certified publication subject to the complete original Event
  joint-publication prerequisite. Both D-R18 source states provisional_success and verifying remain valid when an
  independently installed original writer genuinely supplies complete lineage; this source adds no direct verifying/replan/repair
  writer. GRS-065's unbound native source limitation is qualified only for these explicitly adopted complete source
  contracts; runtime proof remains NOT_RUN. GRS-077's pre-start join still grants no later lifecycle writer. The
  Goal retains GRS-052/053's four-state objective semantics and no child execution; GRS-075 original empty child
  requirements are independently authenticated. D-R18's certified_with_approved_exception meaning and CV-340's generic/Standard
  roles remain intact and excluded from this no-risk/no-exception successful writer. No Workflow state is projected
  into Goal body and no Event transition is admitted here. This is adoption of the complete bounded native source
  contract, not native implementation or qualification. The original four isolated native, Goal, Standard and Event-prerequisite
  schema realms remain separate. Every complete argument, candidate, native capability, whole original owner source
  and entry/final pure predicate in the protocol and full inherited method compositions is mandatory. String tags,
  headers, permission objects, prior checks, worker output and reference resolution never substitute for actual
  original authority. The fresh pm.executor.workflow_source.all_writers.v6 profile is installed before its original
  Workflow birth; existing births and earlier profiles cannot be enrolled, reinterpreted, stamped, rewritten or
  migrated into it. The adopted installation-composition digest binds its exact current resource map separately
  from the preserved frozen source digest. No certified Event coordinator, Event registry selection, append/first-receipt
  dispatch or certified consumer/checkpoint is supplied by this source adoption. Actual native, codec, durability,
  transaction interleaving, backup/restore and end-to-end proof remain NOT_RUN.
gui_related: false
gui_classification_reason: Original native source, custody and storage contracts; no new visual presentation.
depends_on:
- GRS-065
- GRS-075
- GRS-077
- EP-122
unblocks:
- CV-350
- SP-314
- ATS-055
acceptance_criteria:
- Complete original source, candidates and actual owner capability are independently checked at every entry and
  final publication; missing authority, stale currentness or a returning-helper gap refuses action.
- Fresh before-birth profile selection preserves every original old route; an old birth, unknown writer, incompatible
  schema/codec or unequal immutable same-key value is refused without recapture or reinterpretation.
- Current action requires complete current original sources; retained disclosure exposes only genuine surviving
  originals under current permission and grants no action capability.
- Source/meta/reference checks are reported as static only. Native behavioral, transaction, recovery and backup/restore
  evidence remains NOT_RUN until actually executed.
- The certified payload remains byte-identical and unselected by the Event registry; no certified coordinator, checkpoint
  or reducer admission follows from source adoption.
validation_surfaces:
- Plans/workflow_standard_source_contracts/installation-composition.json
- Plans/workflow_standard_source_contracts/literal-resource-realms.json
- Plans/workflow_standard_source_contracts/stored-profile-routes.json
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plans-verify.py run-gates
risk_class: original_authority_currentness_and_false_runtime_claim
reasoning_tier: high
context_scope: whole_successful_native_source_and_isolated_owner_realms
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/workflow_standard_source_contracts
- Plans/storage_value_registry.json
node_compile_hint:
  mode: native_source_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- external-source-manifest:sha256:664723cf1af8d3deee4a2e71c63d664aa22d4809c31f3f5246bd99e7c5a67c08
- independent-source-review:sha256:f05eb0ebf5560299f32e6962a1ce29391fb1e5d2eab44382b88c5841d1ce64aa
- placement-manifest:sha256:89befda6adfdc13a3b61f38acbc41976353ec1676b60fd2b97fa160e1fd1d17a
preserved_exact_tokens:
- pm.executor.workflow_source.all_writers.v6
- NOT_RUN
- CurrentGoalArgument
- certified_with_approved_exception
negative_constraints:
- No source/schema redesign, child execution, retry/repair/exception writer admission or old-profile enrollment.
- No Event coordinator/registry/consumer/checkpoint admission, Step 9, validator edit, WorkNode/NodeSeed or governance
  seal.
- No old resource rebinding, surrogate extracted schema, mutable-body archive or reconstructed original authority.
owner_hints:
- Plans/Executor_Protocol.md
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/workflow_standard_source_contracts/protocol.md, ContractName:Plans/workflow_standard_source_contracts/methods.json, ContractName:Plans/workflow_standard_source_contracts/fresh-profile-methods.json, ContractName:Plans/workflow_standard_source_contracts/literal-resource-realms.json, ContractName:Plans/workflow_standard_source_contracts/stored-profile-routes.json, ContractName:Plans/workflow_standard_source_contracts/installation-composition.json


## GRS-083 — Original certified producer composition and source-only authority (2026-09-21)

```yaml
plan_unit_id: GRS-083
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Adopt complete assignment/invocation/causal/reference/resolution/identity source composition and
  whole producer preparation as technical source contracts for the genuine controller or assigned artifact owner.
  Preserve original complete Standard final decision and durable receipt, separate current Goal and native candidates,
  unchanged Goal clock, complete Event candidate and exact original actor/occurrence/context. Identity v3 recipe
  and Event coordinator remain unbound; no worker/Auditor/Start inference or publication authority. The complete
  source contract is Plans/goal_certified_producer_source_contracts/protocol.md together with all fourteen whole
  methods, five complete schemas, original native participants, commitment domains and the five isolated resource
  banks. Every applicable original owner source, complete candidate, independent phase entry and final pure held
  predicate remains mandatory. This canonical source placement is uninstalled: fixed pm.executor.workflow_source.all_writers.v6
  is unchanged, old births cannot enroll, and live support requires a separately reviewed fresh native successor
  and complete producer binding. No certified-v3 identity recipe, Event/native/D01 coordinator, Event registry selection,
  certified consumer/checkpoint, new physical family or archive is supplied. Native execution, codec/transaction/durability/recovery
  and end-to-end qualification remain NOT_RUN.'
gui_related: false
source_lineage:
- external-producer-source:sha256:909076c30ddf146bc254dca904021009a9cb36f3aee0e60718a61275c16492d7
- independent-source-review:sha256:eb362a198cdcb566bc8ae61d2a85c53d99f6f557f5d56ecb376e803acc0c3366
- conditional-native-base:13e7dbc0f1c36c9883420dd3d0fabd6758e54a60
- owner-placement-manifest:sha256:4273d4aa14486c7e0c553a8de7b08819615befa95cac1f52c0a91f7af94c0a02
depends_on:
- GRS-082
- PDS-003
unblocks: []
acceptance_criteria:
- All accepted complete source methods/schemas/native participants and final predicates survive without replacement
  projections.
- Source v1 remains uninstalled on closed native v6; any fresh native successor receives its own whole schema/role/digest
  review.
- No original policy, owner choice, Event identity/registration/coordinator/consumer, native proof or governance
  gate is manufactured.
validation_surfaces:
- Plans/goal_certified_producer_source_contracts/installation-composition.json
- Plans/goal_certified_producer_source_contracts/resource-realms.json
- independent complete original-source/schema/role preservation audit
- Plans/goal_certified_producer_source_contracts/methods.json
- Plans/goal_certified_producer_source_contracts/resource-realms.json
- Plans/goal_certified_producer_source_contracts/native-participants.json
risk_class: original_source_authority_and_installation_scope
reasoning_tier: high
context_scope: grs-083_certified_producer_source
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_certified_producer_source_contracts
node_compile_hint:
  mode: source_contract_only
  create_worknodes: false
  create_nodeseeds: false
gui_classification_reason: Original source, authority, custody and installation contracts; no new visual presentation.
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-083, ContractName:Plans/Plan_Document_System.md#PDS-003, ContractName:Plans/goal_certified_producer_source_contracts/protocol.md, ContractName:Plans/goal_certified_producer_source_contracts/methods.json, ContractName:Plans/goal_certified_producer_source_contracts/installation-composition.json


## GRS-084 — Whole certified v3 Event identity, released custody, native/event/history distinction and passive current consumers (2026-09-21)

```yaml
plan_unit_id: GRS-084
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Certified admission selects the entire goal-run-certified.v3 payload schema and the complete coordinator
  identity EventRecord root; the original twenty-five-field payload, required-present null payload_ref,
  exact typed owner values and canonical identity preimage are mandatory. Actor/cause/time/Event identity,
  Unicode bytes and numeric representations are not normalized or reconstructed. The existing
  goal_run.certified Event family remains the same family with its existing scope, alias/redaction and
  authority retention semantics; only its explicit version/payload selection and corresponding source refs
  advance. Receipt/native retention, full Event inspection, historical graph disclosure and live-current
  consumer reads are separate whole methods. Retained native receipt disclosure requires surviving
  original custody and current permission, but does not imply surviving full Event content or grant action
  authority. Full Event inspection authenticates the whole original frame, payload, append group,
  operation, original origin, release and current visibility. Historical reads validate the whole
  immutable original graph without reacquiring mutable source history; current reads independently obtain
  the complete current native, separate Goal and Guard sources. All consumer methods are passive: no
  append, native mutation, source reissuance, missing-row repair, commit, release or inherited reader
  capability. This version-scoped complete family supplies the previously unbound certified-v3
  identity/coordinator/Event selection and passive consumer source roles only for a genuine fresh
  pm.executor.workflow_source.all_writers.v7 birth and pm.goal_run_certified.producer_source.v2 prepare.v2
  binding. Earlier native-v6 and producer-v1 source editions and old started/cancelled branches retain
  their original closed scope; no existing birth is enrolled or cast. The complete methods, protocols,
  schemas, phase and participant tuples, isolated resource banks and physical/lifetime contracts under
  Plans/goal_certified_event_coordinator_contracts/, Plans/workflow_standard_source_contracts/native-v7/,
  Plans/goal_certified_producer_source_contracts/ (including native-v7/) and
  Plans/goal_run_certified_consumer_contracts/ are normative together. Source acceptance and registry
  classification establish neither installed native authority nor execution, codec, transaction,
  durability, recovery, Event-depth or readiness proof. All such native evidence remains NOT_RUN. No
  WorkNode or NodeSeed is created. This exact historical/Project Workflow source edition remains
  Project-bound and unchanged in its schema, hashes and original predicates. Ordinary application Goal
  continuation is GRS-086 and cannot synthesize this Workflow/WorkGraph/WorkNode/certification evidence.
  An app-needed source/event requires its own complete admitted sibling rather than casting a null Project
  into this contract; native proof remains separate.
gui_related: false
source_lineage:
  - "certified-family-placement:sha256:41a4d703b475c2668b243b043934bf0e3a0f22f33c1e663b339aa1aa2395099c"
  - "root-placement-review:sha256:00981271bf2b645c3610804251ce240f83f3d121ab2c654b0fe98b3c5396909c"
  - "accepted-header-source:sha256:dd464f1bec2a1691a045aec1fcd816de1c83feb70f8065f1e37ef0c053b890fe"
  - "producer-repin-source:sha256:ad4c49b5e1fb43425a390c9cb666a95503483699779dfdb860ec770d2e06376a"
  - "consumer-repin-source:sha256:e6f9be4094e68b5d690e93db45ba3199ccff20a1c72fe93264aadf822ed1896d"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
depends_on:
- PDS-003
- GRS-083
unblocks: []
acceptance_criteria:
- Preserve the complete scoped source and every original entry/final/phase/type/lifetime predicate.
- Use complete canonical resources and exact isolated original retrieval scopes; prove full inverse metadata and
  actual final acyclic hash graph.
- Native installation, authentic original source capabilities, execution, codec/transaction/durability/recovery
  and end-to-end readiness remain NOT_RUN.
validation_surfaces:
- Plans/goal_certified_event_coordinator_contracts/protocol.md
- Plans/goal_certified_event_coordinator_contracts/phase-boundaries.json
- Plans/goal_certified_event_coordinator_contracts/participant-method-tuples.json
- Plans/goal_run_certified_consumer_contracts/protocol.md
- Plans/goal_certified_family_composition.json
risk_class: original_source_authority_native_transaction_and_lifetime
reasoning_tier: high
context_scope: grs-084_whole_certified_family
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_certified_event_coordinator_contracts
- Plans/goal_certified_producer_source_contracts
- Plans/workflow_standard_source_contracts/native-v7
- Plans/goal_run_certified_consumer_contracts
node_compile_hint:
  mode: source_contract_only
  create_worknodes: false
  create_nodeseeds: false
gui_classification_reason: Original source, native authority/custody, schema, storage or passive consumer contract;
  no new visual presentation.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly `goal_run.certified` adopts `GRS-1134`, `SP-1136` and `ATS-1118` with complete original `W5` boundaries in `Plans/goal_own_c_contracts/protocol.md`. This is newly authored contract work; the full inherited-root oracle corpus remains an explicit integration obligation, not native execution evidence.


ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-084, ContractName:Plans/Plan_Document_System.md#PDS-003, ContractName:Plans/goal_certified_event_coordinator_contracts/protocol.md, ContractName:Plans/goal_run_certified_consumer_contracts/protocol.md, ContractName:Plans/goal_certified_family_composition.json


## GRS-085 — Mandatory started/cancelled/certified prefix projection, scope validation, halt rules and source lifetime (2026-09-21)

```yaml
plan_unit_id: GRS-085
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: The mandatory started/cancelled/certified per-Workflow-run projection consumes the complete actual
  contiguous global Event prefix, including authenticated generic off-run frames as no-ops. It validates full EventRecord
  shape, source scope and original custody before interpreting a supported same-run started, positive-D06 cancelled
  or certified transition. Gaps, reordering, malformed off-run frames, unsupported same-run replanned/blocked/stopped
  profiles, conflicting lifecycle or mismatched scope halt before that row; they do not silently advance checkpoint.
  Preserve the whole original started/cancelled methods and schemas in their original isolated banks and complete
  structural companions, including nested GuardReadRequest/GuardReadResult and their own native/Goal/guard final
  held boundary. P0-P8 define complete source census, reducer, publication, current/historical admission, generation
  and lifetime behavior. Deterministic reduction grants no native success or action authority, and earlier started-only/started-cancelled
  routes retain their original boundaries. Current consumers independently verify the actual generic frontier and
  fresh complete owner graphs, not an old derived selector or payload alone. This version-scoped complete family
  supplies the previously unbound certified-v3 identity/coordinator/Event selection and passive consumer source
  roles only for a genuine fresh pm.executor.workflow_source.all_writers.v7 birth and pm.goal_run_certified.producer_source.v2
  prepare.v2 binding. Earlier native-v6 and producer-v1 source editions and old started/cancelled branches retain
  their original closed scope; no existing birth is enrolled or cast. The complete methods, protocols, schemas,
  phase and participant tuples, isolated resource banks and physical/lifetime contracts under Plans/goal_certified_event_coordinator_contracts/,
  Plans/workflow_standard_source_contracts/native-v7/, Plans/goal_certified_producer_source_contracts/ (including
  native-v7/) and Plans/goal_run_certified_consumer_contracts/ are normative together. Source acceptance and registry
  classification establish neither installed native authority nor execution, codec, transaction, durability, recovery,
  Event-depth or readiness proof. All such native evidence remains NOT_RUN. No WorkNode or NodeSeed is created.
gui_related: false
source_lineage:
- certified-family-placement:sha256:41a4d703b475c2668b243b043934bf0e3a0f22f33c1e663b339aa1aa2395099c
- root-placement-review:sha256:00981271bf2b645c3610804251ce240f83f3d121ab2c654b0fe98b3c5396909c
- accepted-header-source:sha256:dd464f1bec2a1691a045aec1fcd816de1c83feb70f8065f1e37ef0c053b890fe
- producer-repin-source:sha256:ad4c49b5e1fb43425a390c9cb666a95503483699779dfdb860ec770d2e06376a
- consumer-repin-source:sha256:e6f9be4094e68b5d690e93db45ba3199ccff20a1c72fe93264aadf822ed1896d
depends_on:
- PDS-003
- GRS-084
unblocks: []
acceptance_criteria:
- Preserve the complete scoped source and every original entry/final/phase/type/lifetime predicate.
- Use complete canonical resources and exact isolated original retrieval scopes; prove full inverse metadata and
  actual final acyclic hash graph.
- Native installation, authentic original source capabilities, execution, codec/transaction/durability/recovery
  and end-to-end readiness remain NOT_RUN.
validation_surfaces:
- Plans/goal_current_writer_oracle_fixtures.json
- python3 scripts/pm_goal_current_writer_oracles.py
- Plans/goal_certified_event_coordinator_contracts/protocol.md
- Plans/goal_certified_event_coordinator_contracts/phase-boundaries.json
- Plans/goal_certified_event_coordinator_contracts/participant-method-tuples.json
- Plans/goal_run_certified_consumer_contracts/protocol.md
- Plans/goal_certified_family_composition.json
risk_class: original_source_authority_native_transaction_and_lifetime
reasoning_tier: high
context_scope: grs-085_whole_certified_family
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_certified_event_coordinator_contracts
- Plans/goal_certified_producer_source_contracts
- Plans/workflow_standard_source_contracts/native-v7
- Plans/goal_run_certified_consumer_contracts
node_compile_hint:
  mode: source_contract_only
  create_worknodes: false
  create_nodeseeds: false
gui_classification_reason: Original source, native authority/custody, schema, storage or passive consumer contract;
  no new visual presentation.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal_run.started, goal_run.cancelled and goal_run.certified separately adopt W3, W4 and W5 with their own GRS-1132/1133/1134 and SP-1134/1135/1136. Existing unsupported same-run transition halts and old-birth source qualifications remain unchanged. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-085, ContractName:Plans/Plan_Document_System.md#PDS-003, ContractName:Plans/goal_certified_event_coordinator_contracts/protocol.md, ContractName:Plans/goal_run_certified_consumer_contracts/protocol.md, ContractName:Plans/goal_certified_family_composition.json


Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.

Amended 2026-11-04 (DL-080, DL-045 depth): GRS-202 extends this projection to same-run goal_run.blocked and goal_run.stopped v3 rows for births whose Workflow source edition lists EP-200's writers; every other birth keeps the halt above.

Amended 2026-11-14 (DL-080 option 1, PNC-019 lane rv8b): GRS-3101 adds the branch for genuine `all_writers.v8` births, which accept same-run `goal_run.replanned` v3 rows with started, certified and cancelled rows authenticated against the v8 source profiles; the branch is chosen by the authentic birth profile, and this unit's v7 branch is unchanged.

### GRS-200 - Current goal_run.stopped contract

```yaml
plan_unit_id: GRS-200
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  Newly authored owner contract under DL-045, written for DL-080 (2026-11-04), for exactly goal_run.stopped, Project edition. Producer: owner.executor.workflow_run.stop.v1 (EP-200), from cmd.orchestrator.pause and cmd.runtime.abort_run. Payload: pm.goal_runtime_event.goal_run_stopped.schema.v3 (CV-420) on the GoalRun envelope grammar that CV-288 keeps for Event Authority custody after DL-478, as the Workflow run's identity grammar; it carries no retired GoalRun build-flow obligation; the Goal revision is unchanged. Transitions adopt D-R21 over the native Workflow status set: ready|running|provisional_success|verifying|failed_verification|repairing|blocked -> stopped; stopped -> stopped only with new settlement or recovery evidence; certified, failed and cancelled sources are illegal. "All child settlements" now means the run's own in-flight effect settlements (settlement_refs), and child_settlement_refs is authenticated empty under GRS-075. A stopped run leaves stopped only by D06 cancellation (GRS-080) until a resume or replan writer is admitted; resumable=true records eligibility, not a resume. Prepared without admission: the registry row keeps v2 until its own admission landing.
gui_related: false
gui_classification_reason: Defines event, writer, persistence or projection contracts; no visual surface.
split_recommended: false
depends_on:
- GRS-075
- GRS-080
- GRS-085
- EP-200
- CV-420
- SP-426
- DL-080
- DL-045
unblocks: []
acceptance_criteria:
- Only EP-200's stop writer appends goal_run.stopped v3, after settlement and native status update and before terminal command publication.
- Every D-R21 edge is checked against the native Workflow status; certified, failed and cancelled sources refuse.
- child_settlement_refs is empty; settlement_refs carries the run's own durable settlement dispositions.
- No resume, replan or Goal-state change follows from the event; cancellation from stopped stays D06's.
- The app edition is out of scope: goal_run.stopped has no application payload version, and none is added here.
validation_surfaces:
- Plans/executor_cancellation_contracts/schemas/goal-run-stopped.v3.schema.json
- Plans/executor_cancellation_contracts/schemas/goal-run-blocked.v3.schema.json
- Plans/goal_run_stop_block_oracle_fixtures.json
- python3 scripts/pm_goal_run_stop_block_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_run_stopped_contract
reasoning_tier: high
context_scope: goal_run_stopped_current
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-080
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/D1a/REPORT.md (item 3)
preserved_exact_tokens:
- "goal_run.stopped"
- "pm.goal_runtime_event.goal_run_stopped.schema.v3"
- "D-R21"
negative_constraints:
- No Goal-state change, child Goal, resume or replan.
- No registry change before the admission landing.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Premise check of DL-080 (2026-11-04).** DL-080 asked for a current contract because Pause and Abort Run wiring expects this event, the resume rule depends on `goal_run.replanned`, the writer list names no writer and GRS-085 halts on the row. Today's text: both wiring rows still list `goal_run.stopped`; D-R21 still forbids silent resume without a new replan; EP-118 still refuses unlisted writers; GRS-085 still halts on same-run stopped rows. The premise holds. Two facts are newer or were not in the card: the Workflow writer set is closed by the `all_writers.v7` descriptor (EP-124), so the writer needs a fresh source edition (EP-200); and DL-300 gave `goal_run.blocked`, not this family, an application edition, so an application run has no stopped event. Neither is decided here.

**Reconciling settlements with GRS-075.** D-R21's "all child settlements" assumed child Goals; GRS-075 admits child arrays only authenticated empty. The v3 payload therefore keeps `child_settlement_refs` empty and adds `settlement_refs` for the run's own in-flight effects that the bounded safe-stop owner settled (SP-309). `resumable=true` needs a safe point and every applicable effect settled; `resumable=false` forbids any future resume without a distinct replan that proves changed admission conditions (D-R21).

**Consumers.** GRS-202 extends the mandatory run-history projection to this row for births whose source edition lists EP-200's writer; SP-426 owns persistence, identity, custody and withdrawal. The v2 payload stays a historical reader; the old v2 oracle pair EA-UND-0021-GOAL describes v2 and is superseded for current writes by ATS-212.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-200, ContractName:Plans/Contracts_V0.md#CV-420, ContractName:Plans/storage-plan.md#SP-426, ContractName:Plans/Goal_Runtime_System.md#GRS-202, ContractName:Plans/Decision_Log.md#DL-080


**DG-OWN-A adoption.** Original stop source adoption: EP-1110/EP-1111 and SP-1110 supply the complete fresh birth, original source/method/result, first/full-value receipt and terminal publication contract.

### GRS-201 - Current goal_run.blocked contract

```yaml
plan_unit_id: GRS-201
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  Newly authored owner contract under DL-045, written for DL-080 (2026-11-04), for exactly goal_run.blocked, Project edition. Producer: owner.executor.workflow_run.block.v1 (EP-200), from the Executor scheduler. Payload: pm.goal_runtime_event.goal_run_blocked.schema.v3 (CV-421) on the GoalRun envelope grammar that CV-288 keeps for Event Authority custody after DL-478, as the Workflow run's identity grammar; it carries no retired GoalRun build-flow obligation; the Goal revision is unchanged and the payload fields are those of v2. Transitions adopt D-R16 over the native Workflow status set: ready|running|provisional_success|verifying|failed_verification|repairing -> blocked; blocked -> blocked only with new evidence, action or recovery revision; certified, failed, cancelled and stopped sources are illegal. The block receipt exists before append. A blocked run leaves blocked by EP-200's stop writer or D06 cancellation; any other exit needs a writer not admitted here. The dormant application edition (DL-300, GRS-086) is unchanged. Prepared without admission: the registry row keeps v2 until its own admission landing.
gui_related: false
gui_classification_reason: Defines event, writer, persistence or projection contracts; no visual surface.
split_recommended: false
depends_on:
- GRS-080
- GRS-085
- GRS-086
- EP-200
- CV-421
- SP-427
- DL-080
- DL-300
- DL-045
unblocks: []
acceptance_criteria:
- Only EP-200's block writer appends goal_run.blocked v3 (Project), after the block receipt and native status update.
- Every D-R16 edge is checked against the native Workflow status; certified, failed, cancelled and stopped sources refuse.
- allowed_action_ids are recorded data; none of them is dispatched by the event or its readers.
- The application payload version keeps producer_admission requires_owner_adoption and is not changed.
validation_surfaces:
- Plans/executor_cancellation_contracts/schemas/goal-run-stopped.v3.schema.json
- Plans/executor_cancellation_contracts/schemas/goal-run-blocked.v3.schema.json
- Plans/goal_run_stop_block_oracle_fixtures.json
- python3 scripts/pm_goal_run_stop_block_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_run_blocked_contract
reasoning_tier: high
context_scope: goal_run_blocked_current
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-080
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/D1a/REPORT.md (item 3)
preserved_exact_tokens:
- "goal_run.blocked"
- "pm.goal_runtime_event.goal_run_blocked.schema.v3"
- "D-R16"
negative_constraints:
- No Goal-state change, resume, replan or action dispatch.
- No change to the application edition or the registry before admission.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Premise check of DL-080 (2026-11-04).** Today's text still has no writer for this family (EP-118), GRS-085 still halts on same-run blocked rows, and the native status set still includes `blocked`, which D06 may cancel (GRS-080). The premise holds. DL-300 later gave this family a dormant application edition; it is out of scope here and unchanged.

**Owner-valid actions.** `allowed_action_ids` lists what the owner of the block allows (D-R16); permission and recovery causes keep D-R01's restrictions. The event records them; it dispatches none. `preserved_work_refs` may be empty only when no mutation began.

**Consumers.** GRS-202 extends the mandatory run-history projection to this row for births whose source edition lists EP-200's writer; SP-427 owns persistence, identity, custody and withdrawal. The v2 payload stays a historical reader; EA-UND-0016-GOAL describes v2 and is superseded for current writes by ATS-212.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-200, ContractName:Plans/Contracts_V0.md#CV-421, ContractName:Plans/storage-plan.md#SP-427, ContractName:Plans/Goal_Runtime_System.md#GRS-202, ContractName:Plans/Decision_Log.md#DL-080


**DG-OWN-A adoption.** Original block source adoption: EP-1110/EP-1112 and SP-1111 supply the complete fresh birth, cause-owned original source/method/result, first/full-value receipt and scheduler publication contract.

### GRS-202 - Run-history projection extension for stopped and blocked rows

```yaml
plan_unit_id: GRS-202
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  Newly authored owner contract under DL-045, written for DL-080 (2026-11-04). It extends GRS-085's mandatory per-run projection, as DL-080 requires, to same-run goal_run.blocked v3 and goal_run.stopped v3 rows, only for a run whose birth used a fresh Workflow source edition that lists EP-200's writers. For such a run the reducer accepts started, then any of blocked and stopped by D-R16 and D-R21, blocked -> blocked and stopped -> stopped with a higher GoalRun revision, and positive D06 cancelled from blocked or stopped; certified from blocked or stopped is a conflicting lifecycle and halts. Revision relation (amended 2026-11-14 under DL-045, PNC-019 lane s3a, after Sol's DG-OWN-A review F1): a row's expected_goal_run_revision is the authentic native Workflow body revision immediately before its own stop or block mutation, read from the row's original native/D01 before-commitment, and its goal_run_revision is exactly one higher (EP-200's single native move). The expected revision may exceed the last projected revision only when the original D01/native chronology authenticates every intervening body revision as a supported non-emitting native step (original_execution_progress or provisional success under the native-v7 protocol); it never falls below the projected revision. An unauthenticated gap, a lower revision or an intervening actual same-run Event the reducer does not support halts before the row; the reducer never invents an Event for a non-emitting native step. On every other birth, and for any v2 row of either family, the row stays unsupported and halts before it, exactly as GRS-085 says today. SP-428 explicitly adopts the concrete SP-1112 profile, physical keys, whole checkpoint schema and atomic CAS/cutover contract; GRS-1110 fixes the fresh-birth map.
gui_related: false
gui_classification_reason: Defines event, writer, persistence or projection contracts; no visual surface.
split_recommended: false
depends_on:
- GRS-085
- GRS-200
- GRS-201
- EP-200
- SP-312
- SP-317
- SP-278
- DL-080
- DL-045
unblocks: []
acceptance_criteria:
- For a qualifying birth, a verified same-run blocked or stopped v3 row on a legal edge advances the projection and its checkpoint atomically.
- Each accepted row carries goal_run_revision exactly one above its own expected_goal_run_revision, and that expected revision equals the projected revision or exceeds it only across intervening native body revisions that the original D01/native chronology authenticates as supported non-emitting steps.
- An unauthenticated revision gap, a revision below the projected revision, or an intervening unsupported same-run Event halts before the row.
- Certified after blocked or stopped, started after either, and any v2 row of either family halt before the row.
- Non-qualifying births keep GRS-085's halt unchanged; no existing projection generation is reinterpreted.
validation_surfaces:
- Plans/executor_cancellation_contracts/schemas/goal-run-stopped.v3.schema.json
- Plans/executor_cancellation_contracts/schemas/goal-run-blocked.v3.schema.json
- Plans/goal_run_stop_block_oracle_fixtures.json
- python3 scripts/pm_goal_run_stop_block_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: run_history_projection_gap
reasoning_tier: high
context_scope: grs085_stop_block_extension
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-080
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/D1a/REPORT.md (item 3)
preserved_exact_tokens:
- "GRS-085"
- "goal_run.blocked"
- "goal_run.stopped"
negative_constraints:
- No action authority, resume or replan from a projected row.
- No change to earlier births or their generations.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Rule table** (same run, after a verified `goal_run.started`): `started -> blocked`, `started -> stopped`, `blocked -> blocked` (higher revision, new evidence), `blocked -> stopped`, `stopped -> stopped` (higher revision, new settlement or recovery evidence), `blocked -> cancelled` and `stopped -> cancelled` (positive D06), `started -> cancelled` and `started -> certified` as before. Halts: `blocked -> certified`, `stopped -> certified`, `stopped -> blocked`, anything after `cancelled` or `certified`, a `goal_run_revision` that is not exactly one above the row's own `expected_goal_run_revision`, an `expected_goal_run_revision` below the projected revision, an `expected_goal_run_revision` above it without an authenticated chronology of supported non-emitting native steps (`original_execution_progress`, provisional success) covering every intervening revision, a v2 row of either family, `goal_run.replanned` (still unsupported until its own contract). The projection never infers a Goal state, and a `stopped` row with `resumable=true` gives no resume authority.

**Why only qualifying births.** GRS-085 is bound to the `all_writers.v7` birth and the `prepare.v2` producer source. A v7 birth cannot produce these rows (EP-200), so extending its reducer would change nothing real and would risk accepting rows from an unlisted writer. The extension therefore applies only to the genuine EP-1110 fresh source edition under GRS-1110; its installed descriptor is independently authenticated and cannot be supplied as an admission flag.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-085, ContractName:Plans/storage-plan.md#SP-428, ContractName:Plans/Executor_Protocol.md#EP-200, ContractName:Plans/Decision_Log.md#DL-080

Amended 2026-11-14 (PNC-019 lane rv8b): `goal_run.replanned` now has its own contract (GRS-3100), and this branch still halts on it, because `all_writers.stop_block.v1` lists no Replan writer; replanned rows are read only by the v8 branch of GRS-3101.

### GRS-086 - Application Goal Birth Continuation And Versioned Custody

```yaml
plan_unit_id: GRS-086
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'An explicitly requested Goal may be born in an app thread with project_id=null and real thread/Computer/working-root
  identity. Its application record edition preserves the concise eleven Goal fields, exact objective_text/currentness,
  four states active|paused|blocked|completed, two text-change sources and existing Save/propose-update authority.
  Scope/Server metadata belongs to the canonical wrapper/execution envelope, not additional Goal body fields. Internal
  app Goal custody creates no user folder until a file save/command requires one. The existing Goal host reloads
  canonical state, checks owner/current permission/recovery/storage/Stop epochs and evidence and admits bounded
  ordinary continuations; no Assistant Plan, NamedPlan, repository, WorkGraph, WorkNode or Orchestrator run is required.
  It may not use Crew at all. Crews, plans, reviews and similar systems may start a separate Goal with no parent edge under GRS-052; the Goal uses the initiating chat Persona/model. Body/revisions/origin/control/pending, creation/update/cancel results,
  associations and every needed active event/read/backup edge adopt one explicit app-version map together or stay
  unavailable. Original pm.goal.record.v2 and owner.goal.body.mutation@1.0.0 Project codecs and hashes remain exact
  and readable; app siblings have distinct schema IDs and hash domains, never null coerced into a Project string.
  Active family registration must join outer/inner app scope, real thread/Goal/run, global event identity, reversible
  partition and lifetime idempotency. dedupe_unavailable fences effects; replay is projection-only and cannot rebuild
  a missing objective. goal.scheduled, goal.degraded and retired child-state/worker/verifier writers remain historical-only.
  Actual Project Workflow certification/source predicates remain intact and cannot certify absent WorkNodes for
  an app Goal. App families share counterpart caps/retention/holds and coherent mandatory Full Server Backup; Stop,
  cancellation and independently retained receipts keep their original semantics. Activity/History/Agents show actual
  scope/Computer, objective and canonical owner state without a new Goal card or lifecycle. CV-366 selects the new
  app goal_start, goal_update, goal_cancel and ordinary run source graphs in Plans/application_workflow_source_graph.json,
  with complete original sources in Plans/application_workflow_sources.schema.json and app values in Plans/application_workflow_contracts.schema.json.
  App objective mutation uses owner.goal.body.mutation.application@1.0.0; the original Project owner.goal.body.mutation@1.0.0
  resource stays exact. The complete CV-366 event-family table governs: goal.progressed, goal.replanned, goal.stopped
  and goal.verification_decided also remain historical-only with zero current writes, alongside the other retired
  families. SP-351 owns the app physical families and counterpart policy joins; absent durable materialization or
  native source/read/backup proof keeps the affected operation unavailable.'
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- ACD-508
- SIR-055
- PS-145
- DL-300
unblocks: []
acceptance_criteria:
- App Goal create/direct Save/approved proposal/pause/resume/Stop/cancel/history/restart/backup succeeds through
  genuine app custody with null Project.
- Original Project fixtures remain byte/hash exact; ordinary null-to-Project update and reconstructed canonical
  body refuse.
- No fifth state, child Goals, Goal budget/role fields, fake Plan, silent objective edit or fake Workflow certification
  appears.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#Q11-Goals-Crew; N24
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Those look good, except goals and crew should be allowed in no project.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c01
preserved_exact_tokens:
- project_id=null
- objective_text
- active|paused|blocked|completed
- pm.goal.record.v2
- owner.goal.body.mutation@1.0.0
- dedupe_unavailable
- goal.scheduled
- goal.degraded
negative_constraints:
- Do not infer native support from a schema or globally loosen Project-only exact event/producer/certification contracts.
- Never borrow another Project build grant, clear Stop, or derive canonical Goal content from events.
owner_hints:
- Plans/Goal_Runtime_System.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-086, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/storage-plan.md#SP-351

### GRS-087 - Immutable Goal Conversion And Linked Destination Birth

```yaml
plan_unit_id: GRS-087
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'N25 conversion of unfinished Goal work defaults to a new destination Goal linked to the immutable
  source Goal and exact accepted revision, with fresh destination permission/root/runtime and canonical body/control/association
  custody. Preview names source active continuation disposition: finish, Stop/cancel, or fence at its admitted safe
  boundary before cutover. No live Goal continues in both scopes. Completed/cancelled source work stays historical
  and creates no new active continuation or synthesized completion receipt. Ordinary owner.goal.body.mutation@1.0.0
  and app sibling objective updates never change goal_id, project_id, thread_id or created_at, including a null
  Project binding; historical bodies, origin, objective revisions, events, receipts, certification and accepted
  source bytes remain fixed. An explicit rebind requires a separately versioned Goal association-owner transaction
  with genuine source/target authority, currentness, exhaustive writer enrollment, hidden control/pending state,
  Stop/lease/topology epochs, safe-stop checks and atomic binding publication. Until that entire transaction/version
  is admitted, only linked new birth is available; no metadata update impersonates rebind. The converted thread''s
  stable identity does not itself change a Goal''s binding. Revalidate exact Goal/Plan/Crew/To-Do edges through
  the conversion map and quarantine invalid ones. Source history remains access-controlled canonical custody under
  its own lifetime and backup rules after chat Undo expires; ending Undo cannot erase completion/cancel truth or
  restart a stopped source. CV-367/SP-350 supply the exhaustive per-family source/destination map and retained cutover
  lineage. The linked new birth uses the selected CV-366 app or Project source edition; copied history or certification
  never enrolls that birth. Optional association rebind remains unavailable until the entire separately versioned
  owner protocol is admitted.'
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- GRS-086
- SIR-055
unblocks: []
acceptance_criteria:
- Ordinary updates reject null-to-real Project changes, even with unchanged objective text.
- Linked destination birth publishes once after source fence; late continuation/cancel/update races cannot create
  two live owners.
- Explicit rebind is typed unavailable until complete owner transaction/version and all graph edges are admitted.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N25; Q11-Goals-Crew
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Those look good, except goals and crew should be allowed in no project.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c02
preserved_exact_tokens:
- N25
- owner.goal.body.mutation@1.0.0
- goal_id
- project_id
- thread_id
- created_at
negative_constraints:
- Never mutate a Goal binding in place, transplant certification, synthesize completion or repeat settled effects.
- A transcript move, pointer, receipt or copied control state is not new association authority.
owner_hints:
- Plans/Goal_Runtime_System.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-087, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-367, ContractName:Plans/storage-plan.md#SP-350

## Command payload definitions (DL-333, 2026-11-05)

### GRS-218 - Goal Mode Command Payload Definitions

```yaml
plan_unit_id: GRS-218
unit_type: command_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Typed payload definitions for the Assistant Chat Goal Mode commands that UI_Command_Catalog UCC-096
  registers (DL-333): cmd.chat.goal.start and cmd.chat.goal.update, the Goal Runtime exact commands whose
  request and result contracts Goal_Runtime_System owns (Goal V2 exact commands table; CV-342 adds
  GoalUpdateRequestV2 and GoalUpdateResultV2). The definitions block below gives each active command its
  args, owner result and narrowed error and disabled-reason codes in pm.command_payload_definitions.v1.
  Each definition takes the owner-input edition of the thread's actual scope: the Project editions
  GoalStartRequestV2 and GoalUpdateRequestV2 for a Project thread, and the application editions that GRS-086
  admits and CV-366 selects for an app thread with project_id=null, for which no Project identity is built.
  The catalog keeps ids, labels, availability and aliases; the strict schema overlay keeps the common
  envelope and the closed code sets.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible Goal Mode activation and update commands.
depends_on: [UCC-230, UCC-096, GRS-066, GRS-068, GRS-086, CV-342, CV-366, SP-299, DL-333]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to GRS-218 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/Goal_Runtime_System.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.chat.goal.start, cmd.chat.goal.update]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token.
  - Do not restate the envelope fields dispatch_id, command_id, source_surface or actor_ref as args; the owner request carries them at its own layer.
  - Do not build a Project identity for an app-thread Goal, send an application edition for a Project thread, or rebind a null Project to a Project (GRS-086).
owner_boundary_notes:
  - "Registration of cmd.chat.goal.start, cmd.chat.goal.update: Plans/UI_Command_Catalog.md#UCC-096. This unit refers to that registration and makes no second one."
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Commands_System.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: GRS-218
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.chat.goal.start
      ucc_units: [UCC-096]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UI_Command_Catalog.md:1121 2.7.1 Goal Mode slash command row payload { thread_id, goal_prompt?, source }; UCC-230 envelope common optional thread_id restated required (the Goal is created for the active thread, Goal_Runtime_System.md:254)"
        goal_prompt:
          type: string
          required: false
          default: none
          constraints: {max_length: 4000, pattern: '^[^\ud800-\udfff]*$'}
          provenance: gap
          gap_note: >-
            The 2.7.1 row names goal_prompt? but no canon states a type or bounds for the UI argument.
            Chosen: a string reusing the objective_text bounds of Plans/goal_runtime_contracts.schema.json
            $defs/GoalStartRequestV2 (maxLength 4000, no surrogate code points). Whether goal_prompt maps
            one-to-one onto that owner-request objective_text is not stated.
        source:
          type: enum
          values: [slash, button, chip, icon, natural_language]
          required: true
          default: none
          provenance: canon
          source: "UI_Command_Catalog.md:1121 2.7.1 row payload source: slash|button|chip|icon|natural_language (the activation surface). This is the UI activation enum; the owner request's source_surface in GoalStartRequestV2 is the separate goal-surface namespace (agent_runtime, approved_agent_proposal, goal_activity, goal_activity_editor, goal_control, goal_hover, natural_language, slash, wand)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/GoalStartRequestScopeV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/GoalStartResultScopeV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unreachable, degraded, blocked_state_required]
      aliases: []
      judgments:
        - key: owner_request
          choice: Plans/application_workflow_contracts.schema.json#/$defs/GoalStartRequestScopeV2
          gap_note: "Canon gives the start one edition per scope and wires only one. The production wiring row (Wiring_Matrix.production.json entries.catalog.chat_goal_start request_schema_ref) and the Simplified Goal Runtime registration row (UI_Command_Catalog.md:15482, command_kind domain_action) name application_workflow_contracts GoalStartRequestScopeV2, which resolves to GoalCommandRequestApplicationV1, whose cmd.chat.goal.start branch is the retained GoalCommandRequestApplicationLegacyV1 (schema_id pm.goal.command_request.application.v1). That root is the application edition: GRS-086 lets an app thread with project_id=null start a Goal (Goal_Runtime_System.md:8213), CV-366 makes GRS-086 its owner (Plans/Contracts_V0.md:24202) and selects it for the app.goal_start.v1 graph, scope_kind application, through owner.goal.start.application@1.0.0 (Plans/Contracts_V0.md:24280; Plans/application_workflow_source_graph.json:1061-1062), and the application Goal record's project_id is const null (Plans/application_workflow_contracts.schema.json:2960-2961). This document's Goal V2 exact-commands passage (Goal_Runtime_System.md:262), the Original Goal creation command settlement passage before GRS-066 (Goal_Runtime_System.md:6337), Plans/Commands_System.md:6402 and Plans/Contracts_V0.md:22495 name goal_runtime_contracts GoalStartRequestV2 (CV-341), the Project edition, which stays unchanged (Goal_Runtime_System.md:264) and which CV-366's application siblings never relax in place (Plans/Contracts_V0.md:24114). The definition follows the wiring row for an app thread and, for a Project thread, has the handler build GoalStartRequestV2 with the thread's own Project, which no wiring or registration row names. The wiring and registration rows do not carry the Project edition; not settled here."
        - key: owner_result
          choice: Plans/application_workflow_contracts.schema.json#/$defs/GoalStartResultScopeV2
          gap_note: "Same split as the request: the wiring row's result_schema_ref is GoalStartResultScopeV2 (GoalCommandResultApplicationV1), the application edition's result (Plans/Contracts_V0.md:24280), while Goal_Runtime_System.md:262, the Original Goal creation command settlement passage before GRS-066 (Goal_Runtime_System.md:6337) and Plans/Commands_System.md:6402 name GoalStartResultV2, the Project edition's. Canon's result boundary (goal_id, revision 1, currentness_hash and a creation receipt, Goal_Runtime_System.md:254) is stated for the command, not for either schema; the definition follows the wiring row, and a Project thread's start returns GoalStartResultV2, which no wiring row names."
        - key: disabled_reason_codes
          choice: [not_configured, unreachable, degraded, blocked_state_required]
          gap_note: "No registration table states disabled reasons for this row; chosen from the closed set over the catalog preconditions assistant_chat_available && goal_runtime_available && no_active_goal_on_thread (UI_Command_Catalog.md:15482): runtime unavailable maps to not_configured, unreachable or degraded, and an active goal already on the thread to blocked_state_required. handler_unavailable stays the evidence boundary (Plans/Commands_System.md:6402) and is an error code, not a disabled code."
        - key: omitted:schema_id
          choice: "left out of args; the handler sets the selected edition's const: pm.goal.command_request.application.v1 for an app thread, pm.goal.start.request.v2 for a Project thread"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires schema_id (const pm.goal.command_request.application.v1, Plans/application_workflow_contracts.schema.json:16764) and GoalStartRequestV2 requires schema_id (const pm.goal.start.request.v2, Plans/goal_runtime_contracts.schema.json:7); canon does not say whether the UI or the handler supplies the request marker."
        - key: omitted:schema_version
          choice: "left out of args; the handler sets the selected edition's const: 1.0.0 for an app thread, 2.0.0 for a Project thread"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires schema_version (const 1.0.0, Plans/application_workflow_contracts.schema.json) and GoalStartRequestV2 requires schema_version (const 2.0.0, Plans/goal_runtime_contracts.schema.json); canon does not say whether the UI or the handler supplies it."
        - key: omitted:context
          choice: "left out of args; for an app thread the handler builds the WorkflowCommandContextV1 from the envelope and the active thread, with an application scope and null Project; the Project edition has no context"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires context, a WorkflowCommandContextV1 (Plans/shared_integration_runtime.schema.json: scope, storage_instance_id, thread_id, execution_host_id, execution_environment_id, roots, command_instance_id, idempotency_key, actor_ref, permission_evidence, writer_evidence, scope_stop_epoch, task_stop_epoch, expected_generation, return_context_ref), whose application scope fixes project_id as null (Plans/shared_integration_runtime.schema.json:2905). GoalStartRequestV2 has no context and carries project_id, thread_id, command_instance_id, permission_snapshot_ref, idempotency_key and return_route_ref itself. The 2.7.1 row gives the UI only thread_id, goal_prompt and source (UI_Command_Catalog.md:1121); canon does not say how the handler fills the rest. actor_ref and the envelope identity are UCC-230 required_not_restated."
        - key: omitted:project_id
          choice: "left out of args; on the Project edition the handler copies the Project thread's own project_id, and on the application edition the scope's project_id stays null; no Project is fabricated"
          gap_note: "GoalStartRequestV2 requires project_id (string 1..256, Plans/goal_runtime_contracts.schema.json:7), and every Goal request carries explicit app/Project scope with project_id null for app (Goal_Runtime_System.md:264). The 2.7.1 row gives the UI no project_id (UI_Command_Catalog.md:1121), and canon does not say that the handler reads it from the thread."
        - key: omitted:command_instance_id
          choice: "left out of args; the handler supplies it, at the top level of the Project edition and in context on the application edition"
          gap_note: "GoalStartRequestV2 requires command_instance_id (string 1..256) and WorkflowCommandContextV1 requires its own; the 2.7.1 row gives the UI none (UI_Command_Catalog.md:1121), and canon does not say who mints it."
        - key: omitted:permission_snapshot_ref
          choice: "left out of args; on the Project edition the handler supplies the permission snapshot"
          gap_note: "GoalStartRequestV2 requires permission_snapshot_ref (string 1..256); the application edition carries context.permission_evidence instead. The 2.7.1 row gives the UI no permission reference (UI_Command_Catalog.md:1121), and canon does not say who supplies it."
        - key: omitted:idempotency_key
          choice: "left out of args; the handler supplies it, at the top level of the Project edition and in context on the application edition"
          gap_note: "GoalStartRequestV2 requires idempotency_key (string 1..256) and WorkflowCommandContextV1 requires its own; the 2.7.1 row lists none (UI_Command_Catalog.md:1121), and canon does not say whether the UCC-230 envelope's common optional idempotency_key or the handler supplies it."
        - key: omitted:source_surface
          choice: "left out of args; on the Project edition the handler writes GoalStartRequestV2's goal-surface source_surface"
          gap_note: "GoalStartRequestV2 requires source_surface from the separate goal-surface namespace (agent_runtime, approved_agent_proposal, goal_activity, goal_activity_editor, goal_control, goal_hover, natural_language, slash, wand; its $comment: not the generic UI source_surface, Plans/goal_runtime_contracts.schema.json:7). UCC-230 forbids restating the envelope name as an arg; the activation enum shares slash and natural_language with that namespace but has button, chip and icon outside it, and canon does not say how the handler derives the Goal value. The application edition has no source_surface."
        - key: omitted:return_route_ref
          choice: "left out of args; on the Project edition the handler supplies the return route"
          gap_note: "GoalStartRequestV2 requires return_route_ref (string 1..256); the application edition carries context.return_context_ref instead. Canon does not say who supplies either."
        - key: omitted:goal_id
          choice: "left out of args; null at start"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires goal_id, string or null (Plans/application_workflow_contracts.schema.json). A start creates the Goal (Goal_Runtime_System.md:254) and GoalStartRequestV2 types goal_id as null (Plans/goal_runtime_contracts.schema.json); canon does not say who writes the null on the legacy request."
        - key: omitted:expected_revision
          choice: "left out of args; null at start"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires expected_revision, integer minimum 0 or null; GoalStartRequestV2 types it as null because no Goal exists yet. Canon does not say who writes it on the legacy request."
        - key: omitted:expected_currentness_hash
          choice: "left out of args; null at start"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires expected_currentness_hash, sha256 hex or null; GoalStartRequestV2 types it as null because no Goal exists yet. Canon does not say who writes it on the legacy request."
        - key: omitted:objective_text
          choice: "left out of args; the handler fills objective_text from goal_prompt"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires objective_text (string maxLength 4000 without surrogate code points, or null) and GoalStartRequestV2 requires it as a string with the same bounds; the 2.7.1 row's UI argument is goal_prompt? (UI_Command_Catalog.md:1121). Canon does not state that goal_prompt maps onto objective_text, nor what an absent goal_prompt becomes (Plans/Contracts_V0.md:22495 says empty objective text is valid)."
        - key: omitted:source_message_id
          choice: "left out of args; on the application edition the handler supplies it"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires source_message_id, string or null (Plans/application_workflow_contracts.schema.json); GoalStartRequestV2 has no such field, and canon does not say what a start writes there."
        - key: omitted:approval_id
          choice: "left out of args; on the application edition the handler supplies it"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires approval_id, string or null; GoalStartRequestV2 has no such field, and canon does not say what a start writes there."
        - key: omitted:original_operation_ref
          choice: "left out of args; on the application edition the handler supplies it"
          gap_note: "GoalCommandRequestApplicationLegacyV1 requires original_operation_ref, string or null; GoalStartRequestV2 has no such field, and canon does not say what a start writes there."
        - key: field:source
          choice: "kept in args as the UI activation enum; not forwarded into GoalCommandRequestApplicationLegacyV1, and not GoalStartRequestV2's source_surface"
          gap_note: "The 2.7.1 row requires source: slash|button|chip|icon|natural_language (UI_Command_Catalog.md:1121), but GoalCommandRequestApplicationLegacyV1 is additionalProperties false with no source field (Plans/application_workflow_contracts.schema.json), and its context, a WorkflowCommandContextV1, is additionalProperties false with none either (Plans/shared_integration_runtime.schema.json). GoalStartRequestV2 has no source field either; its source_surface is the goal-surface namespace, not this activation enum. Canon does not say whether the handler records the activation surface elsewhere."
    - command_id: cmd.chat.goal.update
      ucc_units: [UCC-096]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: false
          default: none
          required_when: {field: schema_id, in: [pm.goal.update.request.v2]}
          forbidden_when: {field: schema_id, in: [pm.goal.command_request.application.v2]}
          provenance: canon
          source: "Plans/goal_runtime_contracts.schema.json $defs/GoalUpdateRequestV2 requires project_id (string 1..256) on the Project edition. Every Goal request carries explicit app/Project scope with project_id null for app (Goal_Runtime_System.md:264); the application edition GoalCommandRequestApplicationV2 has no project_id field and carries its null Project as context.scope.project_id (Plans/application_workflow_contracts.schema.json:16884; Plans/shared_integration_runtime.schema.json:2905). UCC-230 envelope common optional project_id keeps its canonical type and is not nullable, so an application dispatch leaves it out"
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires thread_id (string 1..256); the application edition carries it as context.thread_id (WorkflowCommandContextV1, string 1..256), the app thread an application Goal is born in (Goal_Runtime_System.md:8213); UCC-230 envelope common optional thread_id restated required"
        goal_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires goal_id (string minLength 1) and GoalCommandRequestApplicationV2 requires goal_id (string 1..256); overlay row group UCC-096..UCC-100 optional identity goal_id; canon makes the goal mandatory for an update (Goal_Runtime_System.md:255)"
        expected_revision:
          type: integer
          required: true
          default: none
          constraints: {minimum: 1}
          provenance: canon
          source: "GoalUpdateRequestV2 expected_revision integer minimum 1; GoalCommandRequestApplicationV2 requires expected_revision (integer, minimum 0); Goal_Runtime_System.md:255 requires the expected revision"
        expected_currentness_hash:
          type: sha256
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 and GoalCommandRequestApplicationV2 both require expected_currentness_hash, pattern ^[0-9a-f]{64}$; Goal_Runtime_System.md:255 requires the currentness hash"
        permission_snapshot_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires permission_snapshot_ref (string 1..256); every Goal request carries a permission snapshot (Goal_Runtime_System.md:264), which the application edition carries as context.permission_evidence (WorkflowCommandContextV1)"
        idempotency_key:
          type: string
          required: true
          default: none
          constraints: {max_length: 256}
          provenance: canon
          source: "GoalUpdateRequestV2 requires idempotency_key (string 1..256) and the application edition requires context.idempotency_key (WorkflowCommandContextV1, string 1..256); UCC-230 envelope common optional idempotency_key (string max_length 256) restated required"
        return_route_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires return_route_ref (string 1..256); every Goal request carries a return route (Goal_Runtime_System.md:264), which the application edition carries as context.return_context_ref (WorkflowCommandContextV1)"
        objective_text:
          type: string
          required: true
          default: none
          constraints: {max_length: 4000, pattern: '^[^\ud800-\udfff]*$'}
          provenance: canon
          source: "GoalUpdateRequestV2 and GoalCommandRequestApplicationV2 both require objective_text (string maxLength 4000, pattern excludes surrogate code points)"
        change_source:
          type: enum
          values: [user_direct, agent_proposed_user_approved]
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 and GoalCommandRequestApplicationV2 share the change_source enum; a user-authored edit or a resolved approval (Goal_Runtime_System.md:255)"
        source_message_id:
          type: id
          required: true
          default: none
          nullable: true
          provenance: canon
          source: "GoalUpdateRequestV2 requires source_message_id, anyOf string minLength 1 or null, and GoalCommandRequestApplicationV2 the same with maxLength 256; on both editions allOf if/then makes it null when change_source is user_direct and a non-empty string when it is agent_proposed_user_approved (Plans/goal_runtime_contracts.schema.json; Plans/application_workflow_contracts.schema.json:16884)"
        approval_id:
          type: id
          required: true
          default: none
          nullable: true
          provenance: canon
          source: "GoalUpdateRequestV2 requires approval_id, anyOf string minLength 1 or null, and GoalCommandRequestApplicationV2 the same with maxLength 256; on both editions allOf if/then makes it null when change_source is user_direct and a non-empty resolved approval when it is agent_proposed_user_approved (Plans/goal_runtime_contracts.schema.json; Plans/application_workflow_contracts.schema.json:16884); precondition goal_present && expected_goal_revision_current && (user_authored_edit || approval_granted) (UI_Command_Catalog.md:15483)"
        schema_id:
          type: enum
          values: [pm.goal.update.request.v2, pm.goal.command_request.application.v2]
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires schema_id const pm.goal.update.request.v2 (Plans/goal_runtime_contracts.schema.json), the Project edition the 2.7.1 row gives as this command's payload (UI_Command_Catalog.md:1122); GoalCommandRequestApplicationV2, the cmd.chat.goal.update branch of the application input root GoalCommandRequestApplicationV1 (Plans/application_workflow_contracts.schema.json:9012), requires schema_id const pm.goal.command_request.application.v2 (Plans/application_workflow_contracts.schema.json:16884); app siblings have distinct schema IDs (Goal_Runtime_System.md:8222-8223)"
        schema_version:
          type: const
          value: "2.0.0"
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 and GoalCommandRequestApplicationV2 both require schema_version const 2.0.0 (Plans/goal_runtime_contracts.schema.json; Plans/application_workflow_contracts.schema.json:16884); payload per UI_Command_Catalog.md:1122"
        command_instance_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GoalUpdateRequestV2 requires command_instance_id (string 1..256, Plans/goal_runtime_contracts.schema.json) and the application edition requires context.command_instance_id (WorkflowCommandContextV1, string 1..256); payload per UI_Command_Catalog.md:1122. command_id and actor_ref of either edition come from the UICommand envelope (UCC-230 envelope required_not_restated)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unreachable, degraded, blocked_state_required, stale_projection]
      aliases: []
      judgments:
        - key: owner_request
          choice: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
          gap_note: "Canon layers two requests, and the owner input has one edition per scope. The production wiring row (Wiring_Matrix.production.json entries.catalog.chat_goal_update request_schema_ref) names application_workflow_contracts ChatOwnerCommandRequestV2, whose scope is a WorkflowScopeV2 of either scope kind. For a Project thread the owner input is goal_runtime_contracts GoalUpdateRequestV2 -> GoalUpdateResultV2, which the Simplified Goal Runtime registration row (UI_Command_Catalog.md:15483, command_kind domain_action), the 2.7.1 row (UI_Command_Catalog.md:1122), Goal_Runtime_System.md:262 and Plans/Commands_System.md:6403 name. For an app thread with project_id=null it is the application edition GRS-086 admits (Goal_Runtime_System.md:8213; its acceptance requires app direct Save and approved proposal with null Project, :8247-8248): CV-366 selects the app.goal_update.v1 graph, scope_kind application, with input root GoalCommandRequestApplicationV1 -> GoalCommandResultApplicationV1 through owner.goal.body.mutation.application@1.0.0 (Goal_Runtime_System.md:8230-8233; Plans/Contracts_V0.md:24281; Plans/application_workflow_source_graph.json:1197), and that root's cmd.chat.goal.update branch is GoalCommandRequestApplicationV2 (Plans/application_workflow_contracts.schema.json:16884). The registration row, the 2.7.1 row, Goal_Runtime_System.md:262 and Plans/Commands_System.md:6403 name only the Project edition, and no catalog or wiring row names the application one, so the catalog and wiring rows do not carry GRS-086 and CV-366's application update. The definition follows the wiring row for both scopes and takes each owner input from its owner; it does not settle the catalog rows. ChatOwnerCommandRequestV2's owner_input_schema_ref, owner_input_ref and owner_input_sha256 can name that body, though canon does not say so in words."
        - key: owner_result
          choice: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
          gap_note: "The wiring row's result_schema_ref is ChatOwnerCommandResultV2. For the Project edition the registration row and Plans/Commands_System.md:6403 name GoalUpdateResultV2, the body transaction that returns revision n+1 atomically under GRS-068 and SP-299 (Goal_Runtime_System.md:255); for the application edition CV-366's app.goal_update.v1 graph returns GoalCommandResultApplicationV1 (Plans/Contracts_V0.md:24281), which no catalog row names. The definition follows the wiring row; canon does not state that its owner_result_ref names the selected edition's body result."
        - key: disabled_reason_codes
          choice: [not_configured, unreachable, degraded, blocked_state_required, stale_projection]
          gap_note: "No registration table states disabled reasons for this row; chosen from the closed set over the catalog preconditions goal_present && expected_goal_revision_current && (user_authored_edit || approval_granted) (UI_Command_Catalog.md:15483): no goal or no approved change maps to blocked_state_required, a stale expected revision or currentness hash to stale_projection, and runtime availability to not_configured, unreachable or degraded."
        - key: field:schema_id
          choice: "both edition markers; the handler accepts only the one that matches the thread's and Goal's actual scope, so project_id is required with pm.goal.update.request.v2 and forbidden with pm.goal.command_request.application.v2"
          gap_note: "Canon gives the update one edition per scope: the Project edition GoalUpdateRequestV2 and its codecs and hashes stay exact, and GRS-086 adds the application edition for an app thread with project_id=null, with a distinct schema ID and hash domain, never null coerced into a Project string (Goal_Runtime_System.md:264, :8213, :8222-8223). Canon does not say how a UICommand dispatch names its edition; the definition uses each edition's own schema_id. A Project-edition dispatch for an app thread or Goal would rebind a null Project to a Project, which GRS-086 refuses (Goal_Runtime_System.md:8249-8250), and an application-edition dispatch for a Project thread would carry a Project Goal in the application graph, whose scope_kind is application (Plans/application_workflow_source_graph.json:1198) and whose Goal record's project_id is const null (Plans/application_workflow_contracts.schema.json:2960-2961). Canon names no closed code for either refusal; the definition uses invalid_args, and the handler builds no Project identity for an app Goal. The application edition stays unavailable until its durable materialization and native source/read/backup proof exist (Goal_Runtime_System.md:8236-8237); until then the handler refuses it with handler_unavailable."
        - key: field:expected_revision
          choice: "minimum 1 on both editions"
          gap_note: "GoalUpdateRequestV2 types expected_revision with minimum 1 and GoalCommandRequestApplicationV2 with minimum 0 (Plans/application_workflow_contracts.schema.json:16884). A start returns revision 1 (Goal_Runtime_System.md:254) and an application Goal record's revision has minimum 1 (Plans/application_workflow_contracts.schema.json:2971-2973), so the definition keeps minimum 1; canon does not say that an application update can never expect revision 0."
        - key: omitted:source_surface
          choice: "left out of args; on the Project edition the handler writes the owner request's source_surface"
          gap_note: "GoalUpdateRequestV2 requires its own source_surface (string minLength 1; its $comment calls it routing lineage only, Plans/goal_runtime_contracts.schema.json). It is the owner request's Goal field, not the UICommand envelope source_surface: on GoalStartRequestV2 the same field is the separate goal-surface namespace (agent_runtime, approved_agent_proposal, goal_activity, goal_activity_editor, goal_control, goal_hover, natural_language, slash, wand; its $comment: not the generic UI source_surface). UCC-230 forbids restating the envelope name as an arg, and canon does not say how the handler derives the Goal value from the dispatch. GoalCommandRequestApplicationV2 has no source_surface."
        - key: omitted:context
          choice: "left out of args; for the application edition the handler builds the WorkflowCommandContextV1 with an application scope and null Project, thread_id, command_instance_id and idempotency_key from the args, permission_evidence resolved from permission_snapshot_ref and return_context_ref derived from return_route_ref; the Project edition has no context"
          gap_note: "GoalCommandRequestApplicationV2 requires context, a WorkflowCommandContextV1 (Plans/shared_integration_runtime.schema.json: scope, storage_instance_id, thread_id, execution_host_id, execution_environment_id, roots, command_instance_id, idempotency_key, actor_ref, permission_evidence, writer_evidence, scope_stop_epoch, task_stop_epoch, expected_generation, return_context_ref), and GRS-086 keeps scope and Server metadata in the wrapper, not in Goal body fields (Goal_Runtime_System.md:8216). Canon does not say how the handler fills storage_instance_id, the execution host and environment, roots, writer_evidence, the stop epochs or expected_generation, nor that the arg values map onto the context fields. actor_ref is UCC-230 required_not_restated."
        - key: omitted:original_operation_ref
          choice: "left out of args; on the application edition the handler supplies it"
          gap_note: "GoalCommandRequestApplicationV2 requires original_operation_ref, string 1..256 or null (Plans/application_workflow_contracts.schema.json:16884); GoalUpdateRequestV2 has no such field, and canon does not say what an update writes there."
        - key: omitted:scope
          choice: "left out of args; the handler builds the WorkflowScopeV2 of the thread's actual scope, never a Project for an app thread"
          gap_note: "ChatOwnerCommandRequestV2 requires scope (WorkflowScopeV2, Plans/application_workflow_contracts.schema.json). WorkflowScopeV2 fixes an application scope's project_id, project_home_server_id and named_plan_id as null and its scope_partition as app, and gives a Project scope a project_id, a project_home_server_id and a project~ scope_partition (Plans/shared_integration_runtime.schema.json:2905). Canon does not say how the handler fills server_id, or for a Project thread project_home_server_id and scope_partition, from the dispatch."
        - key: omitted:initiating_client_id
          choice: "left out of args; the handler supplies the initiating client"
          gap_note: "ChatOwnerCommandRequestV2 requires initiating_client_id (string 1..256); canon does not say whether the UI or the handler supplies it."
        - key: omitted:owner_input_schema_ref
          choice: "left out of args; the handler names the selected edition: GoalUpdateRequestV2 for pm.goal.update.request.v2, GoalCommandRequestApplicationV1 for pm.goal.command_request.application.v2"
          gap_note: "ChatOwnerCommandRequestV2 requires owner_input_schema_ref (string 1..256); canon does not state its value, though the registration row names GoalUpdateRequestV2 (UI_Command_Catalog.md:15483) and the app.goal_update.v1 graph's input root is GoalCommandRequestApplicationV1 (Plans/Contracts_V0.md:24281)."
        - key: omitted:owner_input_ref
          choice: "left out of args; the handler stores the selected edition's owner input built from these args and refers to it"
          gap_note: "ChatOwnerCommandRequestV2 requires owner_input_ref (string 1..256); canon does not say who stores the owner input or mints the ref."
        - key: omitted:owner_input_sha256
          choice: "left out of args; the handler hashes the stored owner input in its own edition's hash domain"
          gap_note: "ChatOwnerCommandRequestV2 requires owner_input_sha256 (sha256 hex); canon does not say who computes it. The Project codecs and hashes stay exact and the application sibling keeps its own hash domain (Goal_Runtime_System.md:8222-8223)."
        - key: omitted:expected_owner_revision
          choice: "left out of args; the handler copies expected_revision"
          gap_note: "ChatOwnerCommandRequestV2 requires expected_owner_revision (integer minimum 0); canon does not state that it equals the Goal expected_revision arg."
        - key: omitted:permission_evidence
          choice: "left out of args; the handler resolves it from permission_snapshot_ref"
          gap_note: "ChatOwnerCommandRequestV2 requires permission_evidence (OwnerEvidenceRefV1, Plans/shared_integration_runtime.schema.json); canon does not say how it is derived from the permission_snapshot_ref arg."
        - key: omitted:scope_stop_epoch
          choice: "left out of args; the handler reads the current scope stop epoch"
          gap_note: "ChatOwnerCommandRequestV2 requires scope_stop_epoch (integer minimum 0); canon does not say who supplies it."
        - key: omitted:return_context_ref
          choice: "left out of args; the handler derives it from return_route_ref"
          gap_note: "ChatOwnerCommandRequestV2 requires return_context_ref (string 1..256); canon does not state its relation to the GoalUpdateRequestV2 return_route_ref arg."
```

### GRS-203 - Current Project goal.blocked successor

```yaml
plan_unit_id: GRS-203
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored Project goal.blocked v3 contract preserves GRS-048/050 and GREPLAY-004..010, uses
  only the shared body metadata CAS, and refuses unbound host-source and lifecycle edges. GRS-1120/CV-1120/SP-1120
  supply the newly authored original host source and result bank; installation and exact v3 registry selection remain
  separately required, with native execution NOT_RUN.
gui_related: false
gui_classification_reason: Internal event, custody and host predicates; no new visual surface.
split_recommended: false
depends_on:
- GRS-048
- GRS-050
- GRS-064
- DL-045
unblocks: []
acceptance_criteria:
- Exact original host, body/currentness/epoch and caller evidence precede the lifecycle metadata commit.
- Retained whole-v2 interpretation is unchanged; native activation waits for actual whole-bank source installation and exact v3 selector adoption.
- No event, model claim or helper witness can bypass Stop, cancellation or the complete shared body fence.
validation_surfaces:
- Plans/event_payloads/goal_runtime/goal_blocked.v3.schema.json
- Plans/goal_lifecycle_successor_fixtures.json
- python3 scripts/pm_goal_lifecycle_successor_oracles.py
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm_goal_own_b_oracles.py
risk_class: goal_event_authority
reasoning_tier: high
context_scope: grs-203_event_authority
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- event-authority-20261104/reviews/DG-sol/REVIEW.md
preserved_exact_tokens: []
negative_constraints:
- No registry or app edition change, native admission or runtime proof.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Newly authored owner contract under DL-045; prepared Project successor, no admission (2026-11-04).** This unit applies only to `goal.blocked` and `pm.goal_runtime_event.goal_blocked.schema.v3`. The existing whole `goal_blocked.schema.json` v2 resource, original envelope/identity, D-R01 predicates and legacy v1 reader retain their historical meaning. There is no v2-to-v3 cast and no app adoption; the unused app sibling remains governed by CV-366 until its separate owner adoption. Current Project selection (2026-11-19): Plans/event_family_registry.json selects pm.goal_runtime_event.goal_blocked.schema.v3 under Plans/Decision_Log.md#DL-2435. The former v2 selector is retained history, alongside the existing v1 reader; neither historical meaning is cast to v3. This Project revision does not adopt the dormant application sibling or certify native installation.

**Per-family current-source search.** At base `0c40a7809826bcf509bbb16483bbdd8f4c48760b`, searched every live top-level `Plans/*.md`, `Plans/*.json`, event payloads, Goal body/source schemas, all Goal named bindings and the admission-record directory for `goal.blocked`. Found the required Goal V2 name, its old D-R row and schema, GRS-048/050, GREPLAY-004..010, GRS-064/SP-287 sole body custody and dormant CV-366 app selector. Found no current V2-compatible family producer, original host-source edition, family observation binding or v3 identity. The old generic v2 recipe cannot supply current source authority. These technical bindings are authored here for this exact family; no sibling binding is inferred.

**Envelope and lifecycle custody.** Adopt `Plans/Contracts_V0.md#EventRecord` pm.event.v0@2.0.0 and CV-422, not a local envelope. Explicit Project/thread/Goal/Storage identity must match the actual canonical body and original host caller. Outer event_type is `goal.blocked`, payload_schema_id is `pm.goal_runtime_event.goal_blocked.schema.v3`, Project and thread equal payload values, run_id equals the owning continuation run, and actor/correlation/causation/account facts come from that original caller. No focus/main/null-Project fallback. The immutable event has no objective text, retired Goal topology or provider/tool output. Raw secrets reject before reservation/append. The body remains exactly GRS-048's four states active|paused|blocked|completed, with cancellation outside the enum.

**Sole writer, ordering and fences.** The host-only semantic producer `owner.goal.lifecycle.blocked.v1` uses only `owner.goal.body.mutation@1.0.0` under GRS-064/SP-287. It admits a metadata_update, never an objective write: increment the one ordinary revision by exactly one, preserve objective/accepted-head/history/origin bytes, identity, created_at and active_run_ref unless its separate association owner supplies an admitted mutation. Authenticate exact prior body/control/currentness/accepted head, native host owner and permissions, cancellation/Stop/continuation epochs, caller/run identity and current Storage writer/maintenance/deletion/hold state. Capture every original input independently before helpers. Reserve the complete original metadata intent and genuine external authority under the shared body/control CAS; before terminal commit compare the whole actual reserved preimage and all original/current owner predicates after the final helper, with no helper between the pure predicate and commit.

The family protocol orders original host decision and original caller evidence, original producer custody/reservation, narrow atomic body/control/receipt commit, frozen EventRecord input, SP-286 first AppendReceipt, then terminal producer publication. Before body commit, a proven no-effect outcome produces no event or success; after a body commit, event failure cannot undo or repeat it and must preserve the original pending producer operation until exact append/receipt resolution. Unknown is fenced, never converted to no-effect by timeout or absence. The standalone shared body receipt proves only its body effect. A terminal producer publication requires the exact retained body receipt and original event's first SP-286 receipt/full-value commitment; an event observation does not alone publish success or allow another continuation. **Prepared original source:** GRS-1120/CV-1120/SP-1120 now define this family's original source, methods, backup and result resolver. Native reserve/append stays refused until the whole bank is actually installed and this exact v3 selector separately admitted.

Continuation operation identity preserves GRS-050's tuple `(goal_id, goal_revision, owning_run_id, next_attempt_ref)`; completion has no new next dispatch. Capture its original nullable next_attempt_ref exactly. Rechecking an already accepted tuple resolves the immutable original effect/result, rather than creating a new lifecycle revision. Stop/Pause/Cancel, objective/bound-Plan revision and run replacement fence the appropriate epochs under GREPLAY-009..010; a stale epoch is never refreshed into success. An owner outage, missing source, unresolved receipt, required-work barrier or unknown recovery fact is unavailable/fenced, never completion or permission to resume.
**Exact blocked predicates and bounded edges.** GRS-048 defines blocked as an owner-supplied condition preventing safe progress and requires blocked_reason_ref. GRS-050's host continuation result must be blocked, its nonnull reason must resolve to that exact original caller's condition/currentness, and the same reason is committed into GoalRecordV2 and the payload. The ordinary active -> blocked edge is bound here. blocked -> blocked may commit only a new ordinary revision with changed original blocker evidence/reason; an equal continuation identity returns its original result, with no new revision. This event does not clear Stop or dispatch any allowed action. A completed source refuses. **Unbound individual edge:** paused -> blocked while a manual Stop latch is held lacks an owner contract reconciling that authoritative pause with a new continuation evaluation; it remains refused. Clearing a blocked condition, resume and any required named event retain their own independent admission; this event grants none. Old D-R01 action sets/recovery choices do not become new Goal fields. Their actual permission/recovery owners remain authoritative; unknown recovery truth never becomes completed.

### GRS-204 - Current Project goal.completed successor

```yaml
plan_unit_id: GRS-204
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored Project goal.completed v3 contract preserves GRS-048/050 and GREPLAY-004..010, uses
  only the shared body metadata CAS, and refuses unbound host-source and lifecycle edges. GRS-1121/CV-1121/SP-1121
  supply the ordinary source bank; GRS-1122/CV-1122/SP-1122 independently supply DL-081 exception completion. Native
  installation and exact v3 registry selection remain separately required.
gui_related: false
gui_classification_reason: Internal event, custody and host predicates; no new visual surface.
split_recommended: false
depends_on:
- GRS-048
- GRS-050
- GRS-064
- DL-045
unblocks: []
acceptance_criteria:
- Exact original host, body/currentness/epoch and caller evidence precede the lifecycle metadata commit.
- Retained whole-v2 interpretation is unchanged; native activation waits for actual whole-bank source installation and exact v3 selector adoption.
- No event, model claim or helper witness can bypass Stop, cancellation or the complete shared body fence.
validation_surfaces:
- Plans/event_payloads/goal_runtime/goal_completed.v3.schema.json
- Plans/goal_lifecycle_successor_fixtures.json
- python3 scripts/pm_goal_lifecycle_successor_oracles.py
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm_goal_own_b_oracles.py
risk_class: goal_event_authority
reasoning_tier: high
context_scope: grs-204_event_authority
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- event-authority-20261104/reviews/DG-sol/REVIEW.md
preserved_exact_tokens: []
negative_constraints:
- No registry or app edition change, native admission or runtime proof.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Newly authored owner contract under DL-045; prepared Project successor, no admission (2026-11-04).** This unit applies only to `goal.completed` and `pm.goal_runtime_event.goal_completed.schema.v3`. The existing whole `goal_completed.schema.json` v2 resource, original envelope/identity, D-R04 predicates and legacy v1 reader retain their historical meaning. There is no v2-to-v3 cast and no app adoption; the unused app sibling remains governed by CV-366 until its separate owner adoption. Current Project selection (2026-11-19): Plans/event_family_registry.json selects pm.goal_runtime_event.goal_completed.schema.v3 under Plans/Decision_Log.md#DL-2436. The former v2 selector is retained history, alongside the existing v1 reader; neither historical meaning is cast to v3. This Project revision does not adopt the dormant application sibling or certify native installation.

**Per-family current-source search.** At base `0c40a7809826bcf509bbb16483bbdd8f4c48760b`, searched every live top-level `Plans/*.md`, `Plans/*.json`, event payloads, Goal body/source schemas, all Goal named bindings and the admission-record directory for `goal.completed`. Found the required Goal V2 name, its old D-R row and schema, GRS-048/050, GREPLAY-004..010, GRS-064/SP-287 sole body custody and dormant CV-366 app selector. Found no current V2-compatible family producer, original host-source edition, family observation binding or v3 identity. The old generic v2 recipe cannot supply current source authority. These technical bindings are authored here for this exact family; no sibling binding is inferred.

**Envelope and lifecycle custody.** Adopt `Plans/Contracts_V0.md#EventRecord` pm.event.v0@2.0.0 and CV-423, not a local envelope. Explicit Project/thread/Goal/Storage identity must match the actual canonical body and original host caller. Outer event_type is `goal.completed`, payload_schema_id is `pm.goal_runtime_event.goal_completed.schema.v3`, Project and thread equal payload values, run_id equals the owning continuation run, and actor/correlation/causation/account facts come from that original caller. No focus/main/null-Project fallback. The immutable event has no objective text, retired Goal topology or provider/tool output. Raw secrets reject before reservation/append. The body remains exactly GRS-048's four states active|paused|blocked|completed, with cancellation outside the enum.

**Sole writer, ordering and fences.** The host-only semantic producer `owner.goal.lifecycle.completed.v1` uses only `owner.goal.body.mutation@1.0.0` under GRS-064/SP-287. It admits a metadata_update, never an objective write: increment the one ordinary revision by exactly one, preserve objective/accepted-head/history/origin bytes, identity, created_at and active_run_ref unless its separate association owner supplies an admitted mutation. Authenticate exact prior body/control/currentness/accepted head, native host owner and permissions, cancellation/Stop/continuation epochs, caller/run identity and current Storage writer/maintenance/deletion/hold state. Capture every original input independently before helpers. Reserve the complete original metadata intent and genuine external authority under the shared body/control CAS; before terminal commit compare the whole actual reserved preimage and all original/current owner predicates after the final helper, with no helper between the pure predicate and commit.

The family protocol orders original host decision and original caller evidence, original producer custody/reservation, narrow atomic body/control/receipt commit, frozen EventRecord input, SP-286 first AppendReceipt, then terminal producer publication. Before body commit, a proven no-effect outcome produces no event or success; after a body commit, event failure cannot undo or repeat it and must preserve the original pending producer operation until exact append/receipt resolution. Unknown is fenced, never converted to no-effect by timeout or absence. The standalone shared body receipt proves only its body effect. A terminal producer publication requires the exact retained body receipt and original event's first SP-286 receipt/full-value commitment; an event observation does not alone publish success or allow another continuation. **Prepared original source:** GRS-1121/CV-1121/SP-1121 now define this family's ordinary source, methods, backup and result resolver. Native reserve/append stays refused until the whole bank is actually installed and this exact v3 selector separately admitted.

Continuation operation identity preserves GRS-050's tuple `(goal_id, goal_revision, owning_run_id, next_attempt_ref)`; completion has no new next dispatch. Capture its original nullable next_attempt_ref exactly. Rechecking an already accepted tuple resolves the immutable original effect/result, rather than creating a new lifecycle revision. Stop/Pause/Cancel, objective/bound-Plan revision and run replacement fence the appropriate epochs under GREPLAY-009..010; a stale epoch is never refreshed into success. An owner outage, missing source, unresolved receipt, required-work barrier or unknown recovery fact is unavailable/fenced, never completion or permission to resume.
**Exact ordinary completion predicates and bounded edges.** The host alone decides complete from an original GRS-050 continuation evaluation with nonempty owning-caller completion_evidence_refs, not a model final message, provider final, body receipt, event or generic accepted marker. At the final body boundary, reload exact canonical Goal/currentness/Stop epoch and adopt GREPLAY-004..008 by name: (1) every required current To-Do in the exact current list identity/revision is resolved, with a skipped item requiring an explicit accepted skip disposition; a removed historical item cannot satisfy it; (2) no admitted tool/background subagent/work, bound PlanRun or recovery-required/unresolved work remains; (3) an internal workflow predicate is met by reference to that actual owner and current source identity, without copying phases or criteria into Goal state. The ordinary bound edge is active -> completed after all these predicates. The committed body clears blocked_reason_ref. Repeated original continuation identity returns the original effect/result. A completed source accepts no new transition. **Unbound individual edges:** completion directly from paused under a manual Stop, or from blocked without a separately admitted resolution/current continuation evaluation, is refused until its owner binding is explicit. Neither current evidence alone nor a late callback bypasses Stop, body CAS or those barriers.

**Separate DL-081 route.** GRS-1122/EP-1120/HITL-1120/PS-1120/SIR-1120/CV-1122/SP-1122 define the approved-exception route and original result mapping. Ordinary completion still cannot consume certified_with_approved_exception, completed_with_approved_verification_exception or an incomplete-item disposition as clean proof. Exception use requires its actual distinct source installation and separate event selector adoption; no new product decision or Standard-writer expansion follows.

### GRS-205 - Historical-only goal.evidence_captured in both scopes

```yaml
plan_unit_id: GRS-205
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: DL-079 and Card 3 A prohibit every current goal.evidence_captured writer in both scopes before dedupe;
  retain exact historical predicates and approved next-checkpoint app withdrawal.
gui_related: false
gui_classification_reason: Internal event, custody and host predicates; no new visual surface.
split_recommended: false
depends_on:
- GRS-048
- GRS-049
- GRS-064
- DL-079
unblocks: []
acceptance_criteria:
- Every new/equal retry is refused in both scopes before any owned effect.
- Exact originally lawful history remains readable without present action authority.
- Unused app edition withdrawal is approved for integration, never performed here.
validation_surfaces:
- Plans/goal_evidence_captured_history_contract_fixtures.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_event_authority
reasoning_tier: high
context_scope: grs-205_event_authority
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- event-authority-20261104/reviews/DG-sol/REVIEW.md
preserved_exact_tokens: []
negative_constraints:
- No registry or app edition change, native admission or runtime proof.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Per-family current-source search (2026-11-04).** Searched all live top-level Plans documents/JSON, exact-family v2 and app resources, Goal/Workflow/Permissions source graphs, production wiring and admission records for `goal.evidence_captured` at `0c40a7809826bcf509bbb16483bbdd8f4c48760b`. Found old D-R07/Known-37 schema-minima/identity listings and the unadopted CV-366 application selector; no current original producer, admitted source edition, family read/checkpoint binding or admission record names this exact event. GRS-048/049/052/064 and GRS-065 retain the ownership move in DL-079. E-CARDS-1 Card 3 A (DL-409 on unlanded origin/plans/ea-cards1-answers-20261104) confirms it for both scopes and approves withdrawal of this exact unused app edition at the next registry checkpoint. No new product or retention decision is taken.
**Newly authored exact-family owner contract under DL-045, applying DL-079 and Card 3 A.** `goal.evidence_captured` is historical-only in both application and Project scope. No host, worker, Workflow callback, command, timer, recovery, retry, migration or future app adopter may write it. Refuse before dedupe/CAS/outbox/append, including equal old keys, a valid old schema and projector_replay_only. This is the explicit current-writer cutoff. A retained lawful original may be read; a new forbidden append never acquires authority by surviving in seglog.

Goal evidence collection moved to the actual Workflow/run evidence owner; GoalRecordV2 carries no evidence ledger. Preserve original evidence_kind/source_spans/content_hash/currentness/redaction and optional snapshot/retention refs. Non-validator spans, artifact snapshots, outer/inner redaction equality, provenance/hash/span bounds, original source/permission and nonterminal-state preservation are required. Unknown currentness cannot satisfy verification or completion.

The unchanged whole Project v2 resource `pm.goal_runtime_event.goal_evidence_captured.schema.v2` at `Plans/event_payloads/goal_runtime/goal_evidence_captured.schema.json#` and original v1 compatibility route retain their exact historical bytes/semantics. Current four-state Goal/currentness and Workflow facts never fill historical gaps or resurrect old Goal structure. SP-431 owns the sole exact historical reader `storage.goal_evidence_captured_history_read.v1@1.0.0`, explicitly adopted by SP-339 pm inspect and F3-666 only for that EventRecord's original interpretation. Neither pm tail nor pm export invokes it; their generic raw read remains SP-339. No current Goal state, To-Do, notification, continuation, tool action, certification or replacement event is derived. Withdrawing this reader disables interpretation and preserves original custody. CV-424 qualifies every old current-write roster/matrix claim for this exact family. ATS-211 covers conditional original-lawful and refusal oracles; no historical instance or native reader is asserted.

**Approved checkpoint follow-up.** Withdraw only `goal.evidence_captured`'s unused application edition at the next registry checkpoint under Card 3 A; keep old Project records, v2 schema and retention unchanged. This branch records the approved instruction and edits neither registry nor app schema/source edition. It does not choose permanent frozen registration or future app writers.

### GRS-206 - Historical-only goal.receipt_recorded in both scopes

```yaml
plan_unit_id: GRS-206
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: DL-079 and Card 3 A prohibit every current goal.receipt_recorded writer in both scopes before dedupe;
  retain exact historical predicates and approved next-checkpoint app withdrawal.
gui_related: false
gui_classification_reason: Internal event, custody and host predicates; no new visual surface.
split_recommended: false
depends_on:
- GRS-048
- GRS-049
- GRS-064
- DL-079
unblocks: []
acceptance_criteria:
- Every new/equal retry is refused in both scopes before any owned effect.
- Exact originally lawful history remains readable without present action authority.
- Unused app edition withdrawal is approved for integration, never performed here.
validation_surfaces:
- Plans/goal_receipt_recorded_history_contract_fixtures.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_event_authority
reasoning_tier: high
context_scope: grs-206_event_authority
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- event-authority-20261104/reviews/DG-sol/REVIEW.md
preserved_exact_tokens: []
negative_constraints:
- No registry or app edition change, native admission or runtime proof.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Per-family current-source search (2026-11-04).** Searched all live top-level Plans documents/JSON, exact-family v2 and app resources, Goal/Workflow/Permissions source graphs, production wiring and admission records for `goal.receipt_recorded` at `0c40a7809826bcf509bbb16483bbdd8f4c48760b`. Found old D-R09/Known-37 schema-minima/identity listings and the unadopted CV-366 application selector; no current original producer, admitted source edition, family read/checkpoint binding or admission record names this exact event. GRS-048/049/052/064 and GRS-065 retain the ownership move in DL-079. E-CARDS-1 Card 3 A (DL-409 on unlanded origin/plans/ea-cards1-answers-20261104) confirms it for both scopes and approves withdrawal of this exact unused app edition at the next registry checkpoint. No new product or retention decision is taken.
**Newly authored exact-family owner contract under DL-045, applying DL-079 and Card 3 A.** `goal.receipt_recorded` is historical-only in both application and Project scope. No host, worker, Workflow callback, command, timer, recovery, retry, migration or future app adopter may write it. Refuse before dedupe/CAS/outbox/append, including equal old keys, a valid old schema and projector_replay_only. This is the explicit current-writer cutoff. A retained lawful original may be read; a new forbidden append never acquires authority by surviving in seglog.

The actual Workflow/run owns certification and receipts; Goal V2 has no certification tier, child receipt graph or receipt-driven state. Preserve original receipt/kind/tier/output/dependency refs and original certifier decision. Require pre-existing valid original receipt, exact dependency completeness, original exception approval/residual-risk evidence and rejection/block reason evidence. The original running|verifying|repairing|degraded|blocked state is preserved; terminal/created/scheduled/paused/stopped originals reject. Recording receipt history never completes a current Goal.

The unchanged whole Project v2 resource `pm.goal_runtime_event.goal_receipt_recorded.schema.v2` at `Plans/event_payloads/goal_runtime/goal_receipt_recorded.schema.json#` and original v1 compatibility route retain their exact historical bytes/semantics. Current four-state Goal/currentness and Workflow facts never fill historical gaps or resurrect old Goal structure. SP-432 owns the sole exact historical reader `storage.goal_receipt_recorded_history_read.v1@1.0.0`, explicitly adopted by SP-339 pm inspect and F3-666 only for that EventRecord's original interpretation. Neither pm tail nor pm export invokes it; their generic raw read remains SP-339. No current Goal state, To-Do, notification, continuation, tool action, certification or replacement event is derived. Withdrawing this reader disables interpretation and preserves original custody. CV-425 qualifies every old current-write roster/matrix claim for this exact family. ATS-211 covers conditional original-lawful and refusal oracles; no historical instance or native reader is asserted.

**Approved checkpoint follow-up.** Withdraw only `goal.receipt_recorded`'s unused application edition at the next registry checkpoint under Card 3 A; keep old Project records, v2 schema and retention unchanged. This branch records the approved instruction and edits neither registry nor app schema/source edition. It does not choose permanent frozen registration or future app writers.

### GRS-207 - Historical-only goal.tool_check_recorded in both scopes

```yaml
plan_unit_id: GRS-207
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: DL-079 and Card 3 A prohibit every current goal.tool_check_recorded writer in both scopes before
  dedupe; retain exact historical predicates and approved next-checkpoint app withdrawal.
gui_related: false
gui_classification_reason: Internal event, custody and host predicates; no new visual surface.
split_recommended: false
depends_on:
- GRS-048
- GRS-049
- GRS-064
- DL-079
unblocks: []
acceptance_criteria:
- Every new/equal retry is refused in both scopes before any owned effect.
- Exact originally lawful history remains readable without present action authority.
- Unused app edition withdrawal is approved for integration, never performed here.
validation_surfaces:
- Plans/goal_tool_check_recorded_history_contract_fixtures.json
- python3 scripts/pm_goal_history_reader_fixtures.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_event_authority
reasoning_tier: high
context_scope: grs-207_event_authority
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- event-authority-20261104/reviews/DG-sol/REVIEW.md
preserved_exact_tokens: []
negative_constraints:
- No registry or app edition change, native admission or runtime proof.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Per-family current-source search (2026-11-04).** Searched all live top-level Plans documents/JSON, exact-family v2 and app resources, Goal/Workflow/Permissions source graphs, production wiring and admission records for `goal.tool_check_recorded` at `0c40a7809826bcf509bbb16483bbdd8f4c48760b`. Found old D-R13/Known-37 schema-minima/identity listings and the unadopted CV-366 application selector; no current original producer, admitted source edition, family read/checkpoint binding or admission record names this exact event. GRS-048/049/052/064 and GRS-065 retain the ownership move in DL-079. E-CARDS-1 Card 3 A (DL-409 on unlanded origin/plans/ea-cards1-answers-20261104) confirms it for both scopes and approves withdrawal of this exact unused app edition at the next registry checkpoint. No new product or retention decision is taken.
**Newly authored exact-family owner contract under DL-045, applying DL-079 and Card 3 A.** `goal.tool_check_recorded` is historical-only in both application and Project scope. No host, worker, Workflow callback, command, timer, recovery, retry, migration or future app adopter may write it. Refuse before dedupe/CAS/outbox/append, including equal old keys, a valid old schema and projector_replay_only. This is the explicit current-writer cutoff. A retained lawful original may be read; a new forbidden append never acquires authority by surviving in seglog.

The executing Workflow/run owns tool checks and evidence; Permissions owns policy/approval resolution. Goal V2 has no tool-check loop or Goal-owned worker authority. Preserve tool_call_id/name/check_kind/result/policy_decision and original output/log refs. Passed+allow/not_applicable needs an original output/log; failed/blocked/unknown needs an original log; approval_required needs original common approval/block proof and cannot pass; deny cannot pass. All output stays by reference with original secret handling. Preserve scheduled|running|verifying|repairing|degraded|blocked; any state change was a separately named event.

The unchanged whole Project v2 resource `pm.goal_runtime_event.goal_tool_check_recorded.schema.v2` at `Plans/event_payloads/goal_runtime/goal_tool_check_recorded.schema.json#` and original v1 compatibility route retain their exact historical bytes/semantics. Current four-state Goal/currentness and Workflow facts never fill historical gaps or resurrect old Goal structure. SP-433 owns the sole exact historical reader `storage.goal_tool_check_recorded_history_read.v1@1.0.0`, explicitly adopted by SP-339 pm inspect and F3-666 only for that EventRecord's original interpretation. Neither pm tail nor pm export invokes it; their generic raw read remains SP-339. No current Goal state, To-Do, notification, continuation, tool action, certification or replacement event is derived. Withdrawing this reader disables interpretation and preserves original custody. CV-426 qualifies every old current-write roster/matrix claim for this exact family. ATS-211 covers conditional original-lawful and refusal oracles; no historical instance or native reader is asserted.

**Approved checkpoint follow-up.** Withdraw only `goal.tool_check_recorded`'s unused application edition at the next registry checkpoint under Card 3 A; keep old Project records, v2 schema and retention unchanged. This branch records the approved instruction and edits neither registry nor app schema/source edition. It does not choose permanent frozen registration or future app writers.

### GRS-1110 - Fresh-birth stop/block mapping and passive history

```yaml
plan_unit_id: GRS-1110
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored DL-045 owner contract. GRS-200 independently adopts EP-1111/SP-1110 for goal_run.stopped;
  GRS-201 independently adopts EP-1112/SP-1111 for goal_run.blocked. GRS-202 adopts EP-1110 qualifying fresh
  birth and the concrete SP-1112/SB5 consumer/checkpoint profile. For GRS-085 fresh-birth mapping only, the
  full original started/positive-D06-cancelled/clean-certified branch arguments and all original source predicates
  are explicitly rebound to the fresh source edition through resource-map.json, its seven consumer realms in
  consumer-resource-bank.json and the typed methods.json consumer methods (amended 2026-11-14, PNC-019 lane s3d,
  DG-OWN-A review F9); historical v7/native generations
  retain GRS-085 unchanged. Stop and block events preserve Goal objective/revision/four-state lifecycle and
  never grant a resume, Replan, action or certification. Every source transition uses actual D01/native revision,
  exact cause/settlement and first receipt; readers independently resolve original source and current disclosure
  fences before and after helpers. A row's expected revision follows GRS-202's revision relation over the
  D01-authenticated native chronology. The distinct application edition of goal_run.stopped that DL-448 approves
  is prepared and admitted at its own registry checkpoint; this unit authors none of it. Application goal_run.blocked
  remains dormant.
gui_related: false
gui_classification_reason: Defines original event/source/custody and passive projection contracts without a
  visual surface.
split_recommended: false
depends_on:
- GRS-085
- GRS-200
- GRS-201
- GRS-202
- EP-1110
- EP-1111
- EP-1112
- SP-1112
unblocks: []
acceptance_criteria:
- Fresh mapping never enrolls an old birth or upgrades an old generation.
- Each stop/block original source joins unchanged Goal context and advancing native revision field by field.
- Historical lawful originals survive current live-state/writer changes; current views require exact complete
  frontier and native/Goal graph.
validation_surfaces:
- Plans/goal_run_stop_block_contracts/protocol.md
- Plans/goal_run_stop_block_contracts/contracts.schema.json
- python3 scripts/pm_goal_own_a_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: original_stop_block_source_custody_and_publication
reasoning_tier: high
context_scope: event_authority_dg_own_a_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_run_stop_block_contracts/
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-080
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md#work-the-drafting-lead-can-assign-under-dl-045
negative_constraints:
- No application stopped edition, old-birth enrollment, registry/admission/Decision Log change or retention
  policy.
- No native installation/execution, runtime/readiness, WorkNode, NodeSeed or governance qualification.
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-085, ContractName:Plans/Goal_Runtime_System.md#GRS-200, ContractName:Plans/Goal_Runtime_System.md#GRS-201, ContractName:Plans/Goal_Runtime_System.md#GRS-202, ContractName:Plans/Executor_Protocol.md#EP-1110, ContractName:Plans/Executor_Protocol.md#EP-1111, ContractName:Plans/Executor_Protocol.md#EP-1112, ContractName:Plans/storage-plan.md#SP-1112

### GRS-1120 - Original blocked host decision and pending result

```yaml
plan_unit_id: GRS-1120
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Newly authored owner contract under DL-045 for exactly goal.blocked, Project scope, prepared without
  admission. GRS-203 adopts owner.goal.lifecycle.blocked.v1@1.0.0, source edition pm.goal.host.blocked_source.v1
  and method bank Plans/goal_lifecycle_host_contracts/methods.json#/goal.blocked. Its capture, reserve, commit_body,
  freeze_event, append, resolve, publish and inspect methods are individually closed; no method dispatches a continuation.
  This source is not a Workflow all-writers edition and installs nothing on an old birth.


  Search at cfb7e550746c08a989bb41583286d72acc47e68d covered all live top-level Plans Markdown/JSON, Goal payload/source/custody/resource
  banks and admission records for goal.blocked, host.goal.continuation and original lifecycle pending/result. GRS-048/050/064/203,
  GREPLAY-004..010, SP-287/429 and CV-422 define body and order, but no complete original host decision plus body-to-event
  result bank. Reuse the sole body writer and SP-286 rather than infer the completed sibling. The lane report records
  exact search captures and current-main premise comparisons.


  The native host authenticates the actual original owning caller, Project/thread/Goal/Storage, continuation_id,
  owning_run_id, next_attempt_ref, caller source ref/revision and origin, actor/account/correlation/causation, accepted
  head/history, whole body/control preimage and Stop/owner/continuation epochs. Independently resolve the caller''s
  blocked result and reason/evidence against that source and revision. Reason and evidence must refer to this exact
  caller''s condition. Bind permission, cancellation_pending/receipt, manual Stop, writer lease, maintenance/root
  generation, deletion/hold/secret fences. Store original source identities, versions, hashes and resolved decision;
  caller booleans are not authentication. Source and method resource selection is installed out of band, never chosen
  by a request''s admitted flag.


  Only active -> blocked or blocked -> blocked with changed original blocker evidence/reason is admitted. Equal
  continuation tuple returns the immutable original operation even after the live Goal advances. paused under Stop,
  completed, unknown recovery or an unresolved new evaluation refuses; it never clears Stop or authorizes resume.
  Capture a source decision and reservation, then use only owner.goal.body.mutation@1.0.0 metadata_update. The exact
  whole control CAS includes cancellation_pending and accepted head, increments the single ordinary revision by
  one, preserves objective bytes, origin, history, created_at and active_run_ref, and sets blocked_reason_ref. Original
  body intent hash uses the shared recipe, not an event-derived body. Revalidate all captured actual owners after
  the last helper immediately before the narrow body/control/receipt transaction, with no subsequent helper.


  Commit the lifecycle pending phase atomically with that body/control/receipt transaction in the same admitted
  Storage store; a lost acknowledgment is resolved by the retained operation receipt, never by another CAS. Freeze
  EventRecord pm.event.v0@2.0.0 and exactly CV-422''s v3 payload after that genuine body receipt. SP-429 supplies
  the unchanged identity. Resolve receipt bytes independently through the SP-287 operation key, compare all fields
  and their digest, then append through the actual exact selector. SP-286 first eleven-field receipt and full-value
  v2 commitment must independently resolve and match the entire frozen producer input before terminal publication.
  A plausible supplied hash, event or body receipt alone is insufficient.


  Phases are reserved, body_committed, event_pending, event_committed, published; terminal no_effect is allowed
  only with positive no-body-effect proof; terminal unknown is immutable and confers no completion. A transient
  unavailable resolve remains pending. Post-body/pre-event failure preserves revision and original intent, never
  rolls back, repeats body mutation or invents a no-effect result. Recovery reuses the exact frozen event; missing
  original receipt, incompatible source edition or unknown custody fences the operation. Later Stop or withdrawal
  prevents new work, while exact audit/reconciliation preserves already committed effects without granting any new
  dispatch. Final publication compares original decision, source edition, body receipt, first receipt/full event
  and terminal result after the final resolver helper. SP-1120 owns physical/read/restore custody; ATS-1113 owns
  separate entry/helper/final oracles. Native execution remains NOT_RUN.


  The native commit_body method holds the actual source owners'' read/currentness permits and the shared body/control
  writer fence through one serializable commit of body, control, receipt and the selected lifecycle pending phase.
  Validate the exact captured read set inside that admitted boundary, including caller, permission/Stop, ToDoController
  and its complete required-item selection, admitted work, bound Plan, recovery and internal owner where this route
  requires them. Every actual participant writer must obey that same owner fence/epoch protocol before this source
  edition is installed. An unlocked check followed by a write is forbidden; missing participant support is unavailable,
  not an all-true admission descriptor. The permits are native owner capabilities resolved by this method from the
  original source_ref, never caller-supplied permission booleans. This binding changes no To-Do writer, record or
  five-status enum.'
gui_related: false
gui_classification_reason: Original lifecycle source, receipt custody and protocol predicates.
depends_on:
- GRS-203
- GRS-064
- SP-287
- DL-045
unblocks: []
acceptance_criteria:
- Independently resolved original source, complete identity and receipt bytes gate every applicable boundary.
- No partial effect is repeated or promoted to success after an unknown outcome.
- Prepared without admission; existing historical resources and policies remain exact.
validation_surfaces:
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
- Plans/goal_lifecycle_host_contracts/methods.json
- python3 scripts/pm_goal_own_b_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_lifecycle_original_authority
reasoning_tier: high
context_scope: dg_own_b_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md
preserved_exact_tokens: []
negative_constraints:
- No registry/admission, new retention policy, native proof, WorkNode, readiness or governance seal.
```

### GRS-1121 - Original ordinary completion host decision and pending result

```yaml
plan_unit_id: GRS-1121
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Newly authored owner contract under DL-045 for exactly ordinary goal.completed, Project scope,
  prepared without admission. GRS-204 adopts owner.goal.lifecycle.completed.v1@1.0.0, pm.goal.host.completed_source.v1
  and Plans/goal_lifecycle_host_contracts/methods.json#/goal.completed. This family independently adopts the full
  SP-287 body transaction and SP-286 first receipt/full-value v2 resolution. It is not authorized by the blocked
  source or a Standard certification event.


  Search at cfb7e550746c08a989bb41583286d72acc47e68d across live Plans top-level prose/JSON, Goal schemas, source/method
  banks and admissions found GRS-048/050/064/204, GREPLAY-004..010, SP-287/430 and CV-423, but no complete original
  host source/pending/result resolver. Existing body, continuation and receipt owners are reused. Search evidence
  and current-main premise comparison are in DG-OWN-B''s report; these bindings are newly authored rather than discovered
  installations.


  Authenticate the actual host continuation and owning caller at its exact Project/thread/Goal/run/Storage/source
  revision, original nonempty completion_evidence_refs, complete body/control/currentness/accepted head/history
  and Stop/owner/continuation epochs. Evidence resolves under that caller, original revision and target. Capture
  actual independently enumerated current To-Do list identity/revision and every item, complete admitted tool/background/subagent
  work set, bound PlanRun and recovery owner, plus an internal Workflow''s own current completion predicate when
  applicable. A caller-supplied smaller set or an empty response from an unavailable owner never establishes completeness.
  ToDo_Runtime.md TDR-004/005 owns the exact pending|in_progress|completed|blocked|skipped statuses and ToDoController
  remains the sole status writer. The completion observation preserves todo_id and actual item/list revisions; required
  is an exact boolean derived from the actual owning caller''s independently enumerated complete required_todo_ids,
  never a new TodoItemV2 field or a caller-supplied exemption. Original source custody stores the exact list/required-set/admitted-work/bound-Plan/recovery/internal-owner
  observations as well as their original source refs so restart cannot refresh the same decision into success. A
  required item is completed, or skipped with a nonempty string accepted_skip_ref resolving to an authentic accepted
  disposition for that exact item/list/revision and actor. Wrong-type, denied, stale, foreign or unresolved disposition
  refuses. Optional items do not bypass the complete admitted-work, bound-Plan or recovery barriers.


  The ordinary host result complete admits only active -> completed, clears blocked_reason_ref, increments ordinary
  revision once through shared metadata_update and preserves objective/history/origin/identity/active_run_ref. All
  admitted work is settled; bound Plan is absent with actual absence proof or settled; recovery is clear; internal
  owner predicate is met at its exact current source. paused-under-Stop and unresolved blocked do not become new
  edges. Stop, cancellation_pending/receipt, permission, source currentness and actual Storage root/lease/maintenance/deletion/hold/secret
  guards run at capture, before every independently callable helper and after the final helper before body commit.
  A model final message, generic accepted marker or certification label supplies none of this authority.


  The original decision/reservation precedes the single atomic body/control/receipt plus lifecycle-pending commit.
  Independently resolve the full original body receipt by operation key; its exact source/owner/intent/predecessor/successor/currentness/accepted-head
  fields and digest must match. Freeze the full EventRecord caller input and CV-423 payload with SP-430''s identity,
  then append and independently resolve SP-286''s first receipt and v2 full-value commitment. Exact typed source/method/result
  schemas are CV-1121. New normal/equal-retry append refuses projector_replay_only before dedupe. Equal original
  tuple is reconciliation of the immutable operation, not a fresh body effect; changed semantic input conflicts,
  while Storage-assigned metadata is excluded from semantic retry comparison.


  Use reserved -> body_committed -> event_pending -> event_committed -> published, independently for this family.
  Pre-body proven no-effect produces no event. Post-body/pre-event unavailable stays pending/unknown and cannot
  repeat or undo the body effect. A terminal unknown remains unknown; replay never upgrades it. Lost event acknowledgment
  resolves the exact original first receipt, frozen event and full-value commitment. Final original publication
  runs its own post-last-helper joint guard, returns exactly the original ordinary result, and confers no next-turn
  dispatch. Retained inspection authenticates original custody and issue-time edition while applying current disclosure
  fences; a later live-state change is not an original-source defect. SP-1121 owns the physical/read/backup contract;
  ATS-1114 names the full boundary suite. GRS-1122 is a different approved-exception route; its result never passes
  as ordinary completion. Native execution remains NOT_RUN.


  The native commit_body method holds the actual source owners'' read/currentness permits and the shared body/control
  writer fence through one serializable commit of body, control, receipt and the selected lifecycle pending phase.
  Validate the exact captured read set inside that admitted boundary, including caller, permission/Stop, ToDoController
  and its complete required-item selection, admitted work, bound Plan, recovery and internal owner where this route
  requires them. Every actual participant writer must obey that same owner fence/epoch protocol before this source
  edition is installed. An unlocked check followed by a write is forbidden; missing participant support is unavailable,
  not an all-true admission descriptor. The permits are native owner capabilities resolved by this method from the
  original source_ref, never caller-supplied permission booleans. This binding changes no To-Do writer, record or
  five-status enum.'
gui_related: false
gui_classification_reason: Original lifecycle source, receipt custody and protocol predicates.
depends_on:
- GRS-204
- GRS-064
- GRS-050
- DL-045
unblocks: []
acceptance_criteria:
- Independently resolved original source, complete identity and receipt bytes gate every applicable boundary.
- No partial effect is repeated or promoted to success after an unknown outcome.
- Prepared without admission; existing historical resources and policies remain exact.
validation_surfaces:
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
- Plans/goal_lifecycle_host_contracts/methods.json
- python3 scripts/pm_goal_own_b_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_lifecycle_original_authority
reasoning_tier: high
context_scope: dg_own_b_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md
preserved_exact_tokens: []
negative_constraints:
- No registry/admission, new retention policy, native proof, WorkNode, readiness or governance seal.
```

### GRS-1122 - Approved verification exception original completion route

```yaml
plan_unit_id: GRS-1122
unit_type: owner_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'Newly authored DL-045 technical materialization of DL-081''s already approved Project verification-exception
  completion route, prepared without admission. GRS-065 and GRS-204 adopt owner.goal.lifecycle.approved_exception.v1@1.0.0,
  pm.goal.host.exception_source.v1, CV-1122, EP-1120, HITL-1120, PS-1120, SIR-1120 and SP-1122 explicitly. This
  does not expand the Standard certified source, its enum, native-v7 all-writers profile or goal_run.certified writer.


  The per-family goal.completed search at cfb7e550746c08a989bb41583286d72acc47e68d found DL-081, preserved D-R18/CV-340
  exception meanings and GRS-065/204''s specific unbound-route disclaimer, but no complete original exception request/approval/Workflow-result/Goal
  mapping. DL-081''s premise remains current: the Project-owning user approves each specific residual risk through
  existing HITL; the truthful label is completed_with_approved_verification_exception and original final decision
  certified_with_approved_exception. The newer application Goal edition does not adopt Project Workflow certification
  or override that approver.


  The actual Workflow controller independently enumerates the original graph/revision/hash, all WorkNodes, validators,
  criteria, unresolved verification findings and residual risks. Unknown/missing dependencies refuse. Current child-Goal
  requirements remain authentically empty under GRS-052/075. The request identifies exact Project/Goal/run, source/graph/accepted
  Goal currentness, every verification finding with original evidence/result and corresponding proposed waiver,
  residual risk and any incomplete-item disposition. Permissions and safety authority are not verification waivers:
  Stop, cancellation, missing mutation/source/SCM/safe-point/rollback custody, secrets, unknown effects or unauthorized
  target cannot be waived. Required execution dependencies must have actual terminal results. Every non-passing
  verification item needs the exact still-valid human-approved disposition; passing/waived does not relabel a failed
  test as passed.


  HITL resolves the existing exact request and immutable resolution, authenticates the Project-owning user and one-time
  exact-risk scope, and rejects denial/expiry/revocation/wrong person/wrong target/stale graph/new risk or unused
  blanket approval. No synthetic blocked_sequence is minted for a host-only request; an actual blocked Workflow
  episode retains its own existing anchor. PS-1120 independently confirms the approver still owns this Project and
  has current authority. Automation mode, worker, model, delegated reviewer and generic tool Always grants cannot
  approve this route. Re-read original approval and owner facts after each helper and at the final exception decision
  and Goal body boundary. Added risk requires a new exact approval; this contract asks no new policy question.


  EP-1120''s original exception decision retains the complete source projection, original failed/blocked/skipped
  results, exact approval/disposition/risk set, certifier and issue time. It issues a distinct exception receipt/result
  in SP-1122 before the Goal host consumes it. No standard certification source or existing goal_run.certified append
  is invoked. The Workflow''s final original outcome mapping records certified_with_approved_exception and truthful
  completed_with_approved_verification_exception; this is result evidence, not a new Workflow enum or rewritten
  clean receipt. It grants no run transition/event beyond the actual installed exception result mapping. If a native
  Workflow cannot install that distinct mapping, the route is unavailable rather than casting it to clean certification.


  The host then independently satisfies GRS-1121''s current To-Do/admitted-work/bound-Plan/recovery/Stop/body guards
  using original exception receipt as caller evidence and completion_route approved_verification_exception. A required
  skipped To-Do has its own accepted disposition, not a generic risk approval. Only active -> completed is bound.
  GoalRecordV2 keeps its four states and no new outcome field; the separate original lifecycle result carries the
  truthful exception label, approver and residual-risk refs. Exactly CV-423''s unchanged completed-v3 payload references
  that original evidence. It cannot pass the ordinary method or be presented as a clean pass. One shared body metadata
  effect precedes frozen event, SP-286 first receipt/full-value resolution and immutable original exception publication.
  All post-body unknown/recovery rules apply; final receipt/source/approval comparison follows the last helper.
  ATS-1115 tests this separate route. Content/approval/evidence retain their existing owner clocks, content-free
  effect/receipt authority is retained under the existing policy and refs create no hold. Native execution remains
  NOT_RUN.


  The native commit_body method holds the actual source owners'' read/currentness permits and the shared body/control
  writer fence through one serializable commit of body, control, receipt and the selected lifecycle pending phase.
  Validate the exact captured read set inside that admitted boundary, including caller, permission/Stop, ToDoController
  and its complete required-item selection, admitted work, bound Plan, recovery and internal owner where this route
  requires them. Every actual participant writer must obey that same owner fence/epoch protocol before this source
  edition is installed. An unlocked check followed by a write is forbidden; missing participant support is unavailable,
  not an all-true admission descriptor. The permits are native owner capabilities resolved by this method from the
  original source_ref, never caller-supplied permission booleans. This binding changes no To-Do writer, record or
  five-status enum.'
gui_related: true
gui_classification_reason: Preserves the approved truthful verification-exception label and human approval identity.
depends_on:
- GRS-065
- GRS-1121
- DL-081
- DL-045
unblocks: []
acceptance_criteria:
- Independently resolved original source, complete identity and receipt bytes gate every applicable boundary.
- No partial effect is repeated or promoted to success after an unknown outcome.
- Prepared without admission; existing historical resources and policies remain exact.
validation_surfaces:
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
- Plans/goal_lifecycle_host_contracts/methods.json
- python3 scripts/pm_goal_own_b_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_lifecycle_original_authority
reasoning_tier: high
context_scope: dg_own_b_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md
preserved_exact_tokens: []
negative_constraints:
- No registry/admission, new retention policy, native proof, WorkNode, readiness or governance seal.
```

## DG-OWN-C original source and boundary contracts (2026-11-05)

### GRS-1130 - goal.updated original complete boundary suite

```yaml
plan_unit_id: GRS-1130
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.updated, W1 independently adopts
  its original complete source/method/realm and producer, first-receipt, immutable result, retained/current
  disclosure and applicable projection boundary. Use U1-U7 actual approval provider and preserve no-extra-confirmation
  direct Save. Entire actual custody is independently resolved at every entry/helper/final fence. The new executable
  adapter is TEST_ONLY and covers its stated slice; complete inherited native-root fixture instantiation remains
  required before an oracle PASS.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- GRS-068
- SP-1132
- ATS-1116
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
- Plans/Goal_Runtime_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (goal.updated original complete boundary suite). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### GRS-1131 - goal.cancelled original complete boundary suite

```yaml
plan_unit_id: GRS-1131
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.cancelled, W2 independently adopts
  its original complete source/method/realm and producer, first-receipt, immutable result, retained/current
  disclosure and applicable projection boundary. Use all three original no-association, bound-Plan and Workflow
  routes, private current inspection and M1-M9 migration. Entire actual custody is independently resolved at
  every entry/helper/final fence. The new executable adapter is TEST_ONLY and covers its stated slice; complete
  inherited native-root fixture instantiation remains required before an oracle PASS.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- GRS-073
- SP-1133
- ATS-1117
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
- python3 scripts/pm_goal_dg_ca_oracles.py
- python3 scripts/pm_goal_dg_ca3_oracles.py
risk_class: forged_original_authority_or_lost_pending_effect
reasoning_tier: high
context_scope: dg_own_c_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (goal.cancelled original complete boundary suite). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### GRS-1132 - goal_run.started original complete boundary suite

```yaml
plan_unit_id: GRS-1132
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal_run.started, W3 independently
  adopts its original complete source/method/realm and producer, first-receipt, immutable result, retained/current
  disclosure and applicable projection boundary. Use original Start/native D01, exact source-profile split,
  activation and SP-311 projection. Entire actual custody is independently resolved at every entry/helper/final
  fence. Amended 2026-11-11 (DG-S, DL-045) the complete original-path oracle is `scripts/pm_goal_dg_s_oracles.py`
  on the shared TEST_ONLY owner adapters, in which independent test owners issue every whole original, the
  Start coordinator performs its modeled issuance and Storage assigns sequence, time and first custody for S1
  to S6 in both selected editions, with one-defect negatives and real child-process cuts. native evidence stays NOT_RUN and is a separate claim; a planning PASS must never read as native proof.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- GRS-079
- SP-1134
- ATS-1118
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
- Plans/Goal_Runtime_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (goal_run.started original complete boundary suite). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### GRS-1133 - goal_run.cancelled original complete boundary suite

```yaml
plan_unit_id: GRS-1133
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal_run.cancelled, W4 independently
  adopts its original complete source/method/realm and producer, first-receipt, immutable result, retained/current
  disclosure and applicable projection boundary. Use positive original D06/D05/Goal Stop/effect and SP-312
  combined projection. Entire actual custody is independently resolved at every entry/helper/final fence. The
  new executable adapter is TEST_ONLY and covers its stated slice; complete inherited native-root fixture instantiation
  remains required before an oracle PASS.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- GRS-080
- SP-1135
- ATS-1118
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
- Plans/Goal_Runtime_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (goal_run.cancelled original complete boundary suite). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### GRS-1134 - goal_run.certified original complete boundary suite

```yaml
plan_unit_id: GRS-1134
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal_run.certified, W5 independently
  adopts its original complete source/method/realm and producer, first-receipt, immutable result, retained/current
  disclosure and applicable projection boundary. Use exact v7/prepare.v2 coordinator identity/append/commit/release
  and CF-01..12/P4-P8. Entire actual custody is independently resolved at every entry/helper/final fence. The
  new executable adapter is TEST_ONLY and covers its stated slice; complete inherited native-root fixture instantiation
  remains required before an oracle PASS.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- GRS-084
- SP-1136
- ATS-1118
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
- Plans/Goal_Runtime_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (goal_run.certified original complete boundary suite). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### GRS-1136 - goal_run.started reference projection successor

```yaml
plan_unit_id: GRS-1136
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Newly authored owner contract under DL-045 and C3-W34 part-2 technical ruling. Exactly goal_run.started adopts its own explicitly selected reference.v1 derived projection and checkpoint successor. SP-311/SP-312 whole Event identity, original whole-value commitment and SP-337 payload references are joined to actual original custody. Every complete stored row, checkpoint and operation is measured at 16 KiB; oversized metadata and checkpoint contents use separately verified pack references. Original banks, schemas, URIs, hashes, Event selectors, producer editions and historical bytes remain unchanged. Rebuild into a fresh isolated successor generation with full original sources and atomic fenced row/checkpoint publication and cutover; never rewrite old rows in place. Pack durability, access and source lifetime are independently rechecked at every helper and final boundary. Native remains NOT_RUN. ATS-1120 requires complete original-path W3/W4 or an exact technical blocker, never closure from schema specimens. Amended 2026-11-11 (DG-S, DL-045): K is SP-311's unpadded base64url of exact UTF-8 identity bytes; the W3 original-path corpus `scripts/pm_goal_dg_s_oracles.py` drives authentic test-owner Starts through inline, event_reference and checkpoint-spill publication and reconstructs the authentic record through record_reference packs, which an authentic Start cannot reach under its own 16 KiB wrapper bound. native evidence stays NOT_RUN and is a separate claim; a planning PASS must never read as native proof.
gui_related: false
gui_classification_reason: Internal source custody and stored representation; no visual presentation.
split_recommended: false
depends_on: [SP-311]
unblocks: []
acceptance_criteria:
- Full original value reconstruction and original source predicates apply before every effect or disclosure.
- Old whole bytes remain unchanged and all new stored parts and operations respect 16 KiB.
- An incomplete original-root corpus remains explicitly blocked; native execution is NOT_RUN.
validation_surfaces:
- Plans/goal_run_projection_reference_contracts/started.md
- Plans/goal_run_projection_reference_contracts/started.v1.schema.json
- Plans/goal_run_projection_reference_contracts/started.physical.json
- Plans/goal_run_projection_reference_contracts/started.resources.json
- Plans/goal_run_projection_reference_contracts/started.methods.json
- scripts/pm_goal_own_c3_w34_reference_oracles.py
risk_class: projection_reference_or_original_source_substitution
reasoning_tier: high
context_scope: c3_w34_reference_successor
implementation_surfaces:
- Plans/goal_run_projection_reference_contracts/started.md
- Plans/goal_run_projection_reference_contracts/started.v1.schema.json
- Plans/goal_run_projection_reference_contracts/started.physical.json
- Plans/goal_run_projection_reference_contracts/started.resources.json
- Plans/goal_run_projection_reference_contracts/started.methods.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/storage-plan.md#SP-311
- Plans/storage-plan.md#SP-312
- Plans/storage-plan.md#SP-337
negative_constraints:
- No event registry change, admission, original-source hash restamping or new retention policy.
- No in-place rewrite, source-lifetime extension, action authority or native proof from a projection.
```

### GRS-1137 - goal_run.cancelled reference projection successor

```yaml
plan_unit_id: GRS-1137
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: >-
  Newly authored owner contract under DL-045 and C3-W34 part-2 technical ruling. Exactly goal_run.cancelled adopts its own explicitly selected reference.v1 derived projection and checkpoint successor. SP-311/SP-312 whole Event identity, original whole-value commitment and SP-337 payload references are joined to actual original custody. Every complete stored row, checkpoint and operation is measured at 16 KiB; oversized metadata and checkpoint contents use separately verified pack references. Original banks, schemas, URIs, hashes, Event selectors, producer editions and historical bytes remain unchanged. Rebuild into a fresh isolated successor generation with full original sources and atomic fenced row/checkpoint publication and cutover; never rewrite old rows in place. Pack durability, access and source lifetime are independently rechecked at every helper and final boundary. Native remains NOT_RUN. ATS-1120 requires complete original-path W3/W4 or an exact technical blocker, never closure from schema specimens.
gui_related: false
gui_classification_reason: Internal source custody and stored representation; no visual presentation.
split_recommended: false
depends_on: [SP-312]
unblocks: []
acceptance_criteria:
- Full original value reconstruction and original source predicates apply before every effect or disclosure.
- Old whole bytes remain unchanged and all new stored parts and operations respect 16 KiB.
- An incomplete original-root corpus remains explicitly blocked; native execution is NOT_RUN.
validation_surfaces:
- Plans/goal_run_projection_reference_contracts/cancelled.md
- Plans/goal_run_projection_reference_contracts/cancelled.v1.schema.json
- Plans/goal_run_projection_reference_contracts/cancelled.physical.json
- Plans/goal_run_projection_reference_contracts/cancelled.resources.json
- Plans/goal_run_projection_reference_contracts/cancelled.methods.json
- scripts/pm_goal_own_c3_w34_reference_oracles.py
risk_class: projection_reference_or_original_source_substitution
reasoning_tier: high
context_scope: c3_w34_reference_successor
implementation_surfaces:
- Plans/goal_run_projection_reference_contracts/cancelled.md
- Plans/goal_run_projection_reference_contracts/cancelled.v1.schema.json
- Plans/goal_run_projection_reference_contracts/cancelled.physical.json
- Plans/goal_run_projection_reference_contracts/cancelled.resources.json
- Plans/goal_run_projection_reference_contracts/cancelled.methods.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/storage-plan.md#SP-311
- Plans/storage-plan.md#SP-312
- Plans/storage-plan.md#SP-337
negative_constraints:
- No event registry change, admission, original-source hash restamping or new retention policy.
- No in-place rewrite, source-lifetime extension, action authority or native proof from a projection.
```


### GRS-1138 - Certified projection reference successor

```yaml
plan_unit_id: GRS-1138
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: Newly authored owner contract under DL-045 for exactly goal_run.certified. Explicitly select
  pm.goal_run_certified.projection.reference.v1 and Plans/goal_run_projection_reference_contracts/certified.md
  with its physical/resource/method/profile selections. Preserve the full SP-317 original logical combined
  projection and every original source/producer/custody/currentness predicate. The three inline, event_reference
  and record_reference forms preserve original Event identity and whole-value commitment, decode into the identical
  original record, and use the existing SP-337 pack route. New derived rows and checkpoint are rebuilt in an
  empty isolated generation and atomically cut over; predecessor bytes/selections and native v7 births remain
  unchanged. Complete CF-01..12/P4..P8 tuples remain required independently of representation components and
  native NOT_RUN.
gui_related: false
gui_classification_reason: Defines original source custody, derived physical representation and acceptance,
  without visual presentation.
depends_on:
- GRS-085
- SP-1139
- CV-1137
unblocks: []
acceptance_criteria:
- Preserve all complete original source, scope, custody, phase and lifetime predicates through explicit successor
  selection.
- Measure complete stored values and operations; rebuild and atomically cut over without rewriting predecessors.
- Report representation components separately from complete original semantic tuples and native NOT_RUN.
validation_surfaces:
- scripts/pm_goal_own_c3_w5_projection_oracles.py
- Plans/goal_run_projection_reference_contracts/certified.md
risk_class: original_source_custody_or_reference_representation_drift
reasoning_tier: high
context_scope: dg_own_c3_w5_part3_20261105
implementation_surfaces:
- Plans/Goal_Runtime_System.md
- Plans/goal_run_projection_reference_contracts/certified.v1.schema.json
- Plans/goal_run_projection_reference_contracts/certified.methods.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/lanes/DG-OWN-C3.md#part-3-for-c3-w34-split-and-c3-w5
negative_constraints:
- No Event registry admission, changed original bank/hash/header, retention/deletion policy, native installation
  or governance seal.
- No full oracle PASS from schema, size or source-shaped component controls.
```

ContractRef: ContractName:Plans/goal_run_projection_reference_contracts/certified.md

## GRS-1558 — `goal.continuation_evaluated`: newly authored owner contract

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: GRS-1558
unit_type: interface_contract
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: 'For exactly goal.continuation_evaluated@2.0.0, the adjacent twelve-criterion contract binds the
  already specified fact: One host evaluation at a continuation boundary records continue/complete/pause/blocked/cancelled,
  the exact Goal revision, owning run, next attempt and observed user_stop_epoch. Continue requires unfinished objective,
  eligible thread, runnable attempt and unchanged Stop epoch again at dispatch; complete requires genuine caller-owned
  completion evidence. This event neither schedules a second turn nor mutates Goal body. Use the existing idempotency
  tuple (goal_id, goal_revision, owning_run_id, next_attempt_ref), with canonical explicit null for no next attempt;
  a reevaluation is a distinct original decision only when a genuine owner-state change changes that existing tuple; the same tuple always resolves its one original under GRS-050, never a reminted effect ID. Newly authored
  technical bindings follow deck-1 4b A (DL-411) and the documented exact-family search. Registry membership was
  absent at preparation. Append/publication requires the exact registered source edition, required producer adoption, authorization and original custody. Native execution remains NOT_RUN. Criterion 12 was PARTIAL in phase 1. The W3H per-family inventory in ATS-1270 records the phase-2 static PASS.'
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- GRS-086
- SQR-001
- SQR-006
unblocks: []
acceptance_criteria:
- The exact family `goal.continuation_evaluated@2.0.0` retains the Application and Project scopes of DL-619 under Plans/Decision_Log.md#DL-2631 and retains each original owner boundary.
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
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- goal.continuation_evaluated
- prepared_without_admission
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/Goal_Runtime_System.md
```

1. **Membership/version.** DL-619 registered `goal.continuation_evaluated@1.0.0`, now a kept reader. Select the exact Application and Project row and source edition under DL-2631 per the acceptance criterion. Return `missing_event_registration` when that exact family or source edition is missing. Sibling registrations confer no authority. No native writer is installed.
2. **Owner.** This unit owns the semantic fact: One host evaluation at a continuation boundary records continue/complete/pause/blocked/cancelled, the exact Goal revision, owning run, next attempt and observed user_stop_epoch. Continue requires unfinished objective, eligible thread, runnable attempt and unchanged Stop epoch again at dispatch; complete requires genuine caller-owned completion evidence. This event neither schedules a second turn nor mutates Goal body. Use the existing idempotency tuple (goal_id, goal_revision, owning_run_id, next_attempt_ref), with canonical explicit null for no next attempt; a reevaluation is a distinct original decision only when a genuine owner-state change changes that existing tuple; the same tuple always resolves its one original under GRS-050, never a reminted effect ID. Reuse GRS-086, SQR-001, SQR-006; payload binding is CV-1558, persistence is SP-1558.
3. **Producer.** Sole producer `GoalHost::evaluate_continuation` calls `storage.w3h.goal_continuation_evaluated.append.v1@1.0.0`. Source is GoalContinuationRecord pm.goal.continuation.v2, canonical Goal revision and original host continuation decision (GRS-086 selects the exact application source edition). The source adapter methods `prepare_goal_continuation_evaluated`, `commit_goal_continuation_evaluated`, `resolve_goal_continuation_evaluated_original` are newly authored interfaces of that owner, not installed handlers. Verify actual before/after source identity, genuine original receipt/result and permissions before committing the existing owner effect plus its publication journal atomically; save the exact semantic envelope and payload once. Drain the pending event via ordinary Storage append, explicitly adopting SP-286/CV-339 first-AppendReceipt **full-value v2** custody and SP-336/347 durability classes; then CAS prepared→appended→settled using the exact prior whole journal value. Domain success acknowledgement waits for the original body result and first event receipt; dependent dispatch/terminal publication waits for required receipts. A crash after body commit preserves the body and pending publication, never rolls it back or repeats the domain effect. The missing-registration gate acts before new event preparation and confers no native authority on existing result-only paths.
4. **Payload.** `Plans/event_payloads/w3h/goal_continuation_evaluated.v2.schema.json#/$defs/payload` is this family’s closed 2.0.0 schema. A threadless application evaluation carries explicit null. The eligibility check for continuing still applies. Every source field is compared to the genuine original owner result, not a caller-supplied matching snapshot. Required source refs resolve to exact original typed records/results at one consistent snapshot; a ref, hash or all-true assertion alone proves no acceptance. Current numeric/format rules come from EventRecord/CV-317, original source owners and the reviewed shared number/time foundation at phase 2; no new numeric limit or timestamp grammar is authored here. No objective/message/To-Do/compose/env-file body or secret is copied.
5. **Scope/identity.** Scope is `application_or_project`. `project_id`, actual Server and thread match the original source and EventRecord; absent Project means explicit application only where an app source is selected, never dangling Project or current focus. For the app pause source thread remains null and no fake thread/Computer/roots request is required. The original owner allocates one lifetime-unique immutable effect ID from its genuine accepted operation, with the declared component `goal.continuation_evaluated` and exact `continuation_id` included before issuance. That frozen ID is `owner_operation_id`; batch/list operations allocate a separate component for each item. It survives retry and is never reminted from a timer or callback. Project key is `w3h@1:{hex(UTF8(owner_operation_id))}`. Application key, only for the explicitly selected app source, is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}`; no suffix is appended. Event ID is `w3h@1:{hex(UTF8(storage_instance_id))}:{hex(UTF8(owner_operation_id))}:{hex(UTF8(event_type))}`. Hex is lowercase byte-preserving encoding, not hashing or normalization. Storage’s partition is `app` or `project~{base64url_no_pad(UTF8(project_id))}`; the scoped dedupe tuple remains (scope_partition,event_type,idempotency_key). Fields already present in the envelope are adopted by reference to Contracts_V0.md#EventRecord, never replaced by a local envelope.
6. **Replay/idempotency.** Freeze `replay_policy=dedupe_by_idempotency_key` and Contracts’ exact producer-semantic digest over only its named caller fields. Current write/retry refuses `projector_replay_only` as `replay_only_not_appendable` before success. Same identity/same digest resolves the original complete event and first receipt via `storage.first_append_receipt.resolve.v2`, even after current source state advances; changed digest conflicts, unavailable authoritative dedupe returns `dedupe_unavailable` with no new effect. Do not compare Storage sequence/timestamps as caller semantics. Missing delivered work after confirmed older restore stays unavailable; a new event ID never reconstructs a missing original operation. Event replay cannot rerun commands, timers, Compose, turns, effects, Usage charges or notifications.
7. **Retention.** Bind this exact event to `RP-GOAL-THREAD-LIFETIME@1.0.0`, approved deck-1 Card 1 `G29` (DL-401). Reuse Storage’s existing Goal-thread policy without a count cap. Actual owning chat deletion/tombstone and backup/hold rules still apply. Referenced bodies retain their own policies and access; this content-free event grants no longer retention or access to them. The canonical publication journal adopts this same `RP-GOAL-THREAD-LIFETIME@1.0.0` assignment and all original pending/result/backup/hold dependencies under `SP-1558`; it is never a disposable index or independently expiring copy. SP-286 receipt custody keeps its own policy.
8. **Redaction/custody.** Use `secret_refs_only` for current events; verify all refs with the original owner’s access and no-secret rules. The sole native adapter must prove actual original issuance, full scope/key/source joins and complete before/after facts, not a copied source view. Storage owns canonical seglog, publication journal, first receipt/full-value proof and a coherent backup/restore closure with pending owner effect/result; restore fences unresolved origin or tombstone state. Reads recheck current permission/deletion while authenticating original admission/recipe/receipt. They may show a valid retained fact after its live object changes or is gone, with unavailable linked body disclosed; they never reconstruct the body or require current state to equal a historical state. Unavailable or invalid source custody returns typed refusal, never fabricated empty success.
9. **Transitions.** One host evaluation at a continuation boundary records continue/complete/pause/blocked/cancelled, the exact Goal revision, owning run, next attempt and observed user_stop_epoch. Continue requires unfinished objective, eligible thread, runnable attempt and unchanged Stop epoch again at dispatch; complete requires genuine caller-owned completion evidence. This event neither schedules a second turn nor mutates Goal body. Use the existing idempotency tuple (goal_id, goal_revision, owning_run_id, next_attempt_ref), with canonical explicit null for no next attempt; a reevaluation is a distinct original decision only when a genuine owner-state change changes that existing tuple; the same tuple always resolves its one original under GRS-050, never a reminted effect ID. Extra family-specific predicates: continuation_tuple: one original decision for the existing tuple; no retry turn; continue_evidence: continue requires unfinished objective, eligible thread and genuine runnable next attempt; complete_evidence: complete requires genuine nonempty caller completion evidence; dispatch_stop: decision and dispatch Stop epochs agree; goal_preserved: no objective/phase/child/budget mutation. False/no-op/rejected results emit no successful mutation fact. Compound owner changes preserve all required facts and canonical visibility atomically; no partly admitted subset claims to be complete. Cross-owner original records remain owned by their respective source owners.
10. **Consumers/checkpoints.** The exact read-only operating consumer is `storage.w3h.goal_continuation_evaluated.recovery_read.v1@1.0.0`, called by `GoalHost` for existing original-result/restart inspection; it never reconstructs or changes canonical domain state from events. It explicitly adopts SP-278 and `reader.storage.event_record_index@1.0.0`: resolve CURRENT, authentic root/generation/anchor/frontier/dataset and complete source selection in one live transaction, authenticate the complete captured range and every matching source/payload, then filter exact partition+`goal.continuation_evaluated`. Unsupported/corrupt/missing source is unavailable, never skipped as empty. SP-278 alone owns the generic checkpoint’s whole-value CAS, monotonic frontier and rebuild. This read-only family owns **no projector, projection or independent durable checkpoint** (`checkpoint_disposition=none_required`): zero durable reader effects. Any persisted SP-278 token remains its nine durable fields (DL-076); join the transaction’s live redb_snapshot_id only in memory and revalidate the complete live token after every helper immediately before disclosure. Empty verified range, zero matching events and missing coverage are distinct. Reader withdrawal fences interpretation. No current continuation/dispatch authority comes from this history read.
11. **Compatibility/withdrawal.** No alias, automatic legacy converter or historical emission is asserted for this newly prepared family. Preserve actual old admitted shapes and original recipes only when authenticated original issuance selects them; schema/version/recipe/source substitution or unknown selection refuses. Unsupported future versions never mutate. Writer withdrawal first cuts off this exact family/source edition under append lock, fences new prepares and append drains, and preserves pending accepted effects as unresolved custody. Exact retained-result lookup is read-only and needs authorized retained admission. Reader withdrawal stops interpretation and generic-index filtered reads for this family; it never deletes source or dedupe/receipt custody. Generic-index rebuilding excludes withdrawn interpretation and carries truthful coverage; re-enablement needs explicit reviewed version/source adoption, not a replay alias. Current live guards do not retroactively invalidate otherwise valid retained originals.
12. **Oracles.** `goal.continuation_evaluated` has its own positive, schema, source, identity, retry, receipt, retention/access, transition, token and withdrawal plan in `reports/event-authority-20261105/W3H-oracle-plan.json`. Every planned negative starts from a valid case and changes one input invariant, with all unrelated derived values recomputed. The phase-1 plan recorded criterion 12 **PARTIAL** before executable cases and guard-removal proof. The phase-2 static oracle in ATS-1270 uses the reviewed shared numeric/time and guard-isolation tools. Native execution remains **NOT_RUN**.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Contracts_V0.md#CV-1558, ContractName:Plans/storage-plan.md#SP-1558, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286

## Goal Workflow Replan v8 current contract (PNC-019 lane rv8b, 2026-11-14)

DL-080 option 1 made `goal_run.replanned` a current event, written after `goal_run.stopped` and `goal_run.blocked` and after the Workflow Replan source work. That source work is the frozen `pm.executor.workflow_source.all_writers.v8` package, accepted by an independent review on 2026-11-14 (ACCEPT_WITH_NOTES) and adopted by EP-3100. The two units below are the family's current Goal Runtime contract. They are newly authored owner contracts under DL-045 and choose no product behaviour: the six next actions, their successors and the resume fence are D-R19, D-R21 and Known-37 4.2 as written; the cancel reconciliation follows GRS-080's ownership of positive cancellation.

### GRS-3100 - Current goal_run.replanned contract

```yaml
plan_unit_id: GRS-3100
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  Newly authored owner contract under DL-045, written for DL-080 option 1 (PNC-019 lane rv8b, 2026-11-14), for exactly goal_run.replanned, Project edition. Producer: owner.executor.workflow_run.replan.v1 (EP-3101), installed only at a genuine fresh pm.executor.workflow_source.all_writers.v8 birth (EP-3100); every other birth refuses it. Payload: pm.goal_runtime_event.goal_run_replanned.schema.v3 (CV-3100) on the GoalRun envelope grammar CV-288 keeps for Event Authority custody after DL-478: the Goal revision is unchanged context, expected_goal_run_revision is the authentic native Workflow body revision immediately before the replan's native application and goal_run_revision is exactly one higher; neither is graph generation. Transitions adopt D-R19 over the native Workflow status set: running|provisional_success|verifying|failed_verification|repairing|blocked|stopped -> successor by action, continue_running=>running, repair=>repairing, remain_blocked=>blocked, stop=>stopped, begin_verification=>verifying; ready, certified, failed and cancelled sources are illegal. The cancel action is never published by a replan: the manager's cancel decision is carried out only by genuine D06 positive cancellation (GRS-080), whose goal_run.cancelled v3 row supplies the cancelled successor D-R19 names (adoption correction C7). replan_generation is the authentic prior generation plus one under the checked u32 rule; previous and new WorkGraph refs differ; every affected WorkNode has exactly one cancelled or resteered original disposition record (a total bijection); the payload carries the exact requested, validated and applied graph-patch history and the applied record equals the validated one except status. Resume: on a v8 birth, blocked and stopped are left only through a later valid goal_run.replanned row (Known-37 4.2) or D06 cancellation; a stopped run whose last stop said resumable=false needs a replan whose original sources prove changed admission conditions (D-R21). Births without the v8 Replan writer keep their fence: a stopped or blocked run there leaves only by D06 (GRS-200, GRS-201). The whole v2 payload stays the historical reader. Prepared without admission: the registry row keeps v2 until the S5b switch.
gui_related: false
gui_classification_reason: Defines event, writer, persistence or projection contracts; no visual surface.
split_recommended: false
depends_on:
- GRS-075
- GRS-079
- GRS-080
- EP-3101
- CV-3100
- SP-3100
- DL-080
- DL-045
unblocks: []
acceptance_criteria:
- Only EP-3101's Replan writer appends goal_run.replanned v3, after native application and producer finalization, on a v8 birth only.
- Every D-R19 edge is checked against the authentic native Workflow status before the replan's native application; ready and terminal sources refuse.
- A replan whose next_action is cancel is refused before any effect; the cancelled successor is reached only through D06 and goal_run.cancelled v3.
- replan_generation is the prior generation plus one, below 4294967295; the WorkGraph refs differ; affected WorkNodes and disposition records are a total bijection.
- goal_run_revision is expected_goal_run_revision plus one and the Goal revision is unchanged; a v2 expected_goal_revision is never read as a Workflow clock.
- A stopped run with resumable=false is resumed only by a replan whose original sources prove changed admission conditions.
- On a birth whose profile lists no Replan writer, a blocked or stopped run is not resumed by any replan.
validation_surfaces:
- Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json
- Plans/goal_run_replan_contracts/oracle-fixtures.json
- python3 scripts/pm_goal_run_replan_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_run_replanned_contract
reasoning_tier: high
context_scope: goal_run_replanned_current
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-080
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PM-Experiments/goal-replan-combined-source-20260921/v3/manifest.json (sha256 9ed8ba4f825939cc59b37941aafe1068be7ed2d6ada87c0e3b8eaa3b5225896e)
- /mnt/Cursor/PM-Experiments/goal-replan-combined-root-review-20260921/v3/REVIEW.md (ACCEPT_WITH_NOTES, adoption items 2 and 7)
preserved_exact_tokens:
- "goal_run.replanned"
- "pm.goal_runtime_event.goal_run_replanned.schema.v3"
- "owner.executor.workflow_run.replan.v1"
- "D-R19"
negative_constraints:
- No Goal-state change, child Goal, alias of goal.replanned or replan on a birth whose profile lists no Replan writer.
- No cancellation by replan and no registry change before the S5b switch.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Premise check of DL-080 (2026-11-14).** DL-080 asked for this contract because the resume fence depends on the event, the Workflow writer list names no Replan writer and GRS-085 halts on the row. Today's text: Known-37 4.2 still makes `blocked` and `stopped` resumable only through a new revision and valid `goal_run.replanned` admission; EP-118 still refuses unlisted writers; GRS-085 and GRS-202 still halt on same-run replanned rows; GRS-070 keeps WorkGraph regeneration with "the actual workflow and separately governed goal_run.replanned". The premise holds. Newer facts: the stopped and blocked writers (EP-200) are listed only by `all_writers.stop_block.v1`, a fresh edition distinct from v8, so neither edition composes the other's writers (GRS-3101 says what each birth accepts).

**Clocks.** The v2 payload advanced the Goal revision through `expected_goal_revision` (D-CAS-01). The accepted v8 source keeps the Goal revision fixed and adds the Workflow clock pair; CV-3100 places that on the GoalRun envelope by dropping the redundant `expected_goal_revision` and the retired `parent_goal_id` and requiring the inner `idempotency_key`. Graph generation is a third, independent clock (checked u32, advanced once per applied structural replan by the graph-lock owner).

**Who decides.** The bounded manager (Crosswalk scheduler plus bounded manager) chooses the replacement graph and one of the six actions; this contract and the v8 source choose none. B01's whole-Workflow blocked trigger stays pending and grants no authority. `cmd.runtime.replan` (EP-3101) requests a replan of a live blocked episode; it never names the action or the graph.

**Cancel and stop.** `cancel` stays in the closed next_action grammar so the v2 historical reader keeps its meaning, but no current writer publishes it (C7). `stop` and `remain_blocked` are published by the replan itself on a v8 birth, because that birth has no EP-200 writer; a later replan or D06 leaves them. The limited execution revocation of the v8 Stop protocol revokes capabilities only: it is never a stopped row, a cancelled row, SchedulerStop or D06 (`Plans/goal_run_replan_contracts/cancellation-dependencies.json`).

**Historical rows.** The v2 payload, the Known-37 v2 key and the EA-UND-0019-GOAL oracle pair describe v2 only; ATS-3100 supersedes that pair for current writes. Same-run v2 rows remain unsupported by every current reducer and are read only by the historical reader.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-3101, ContractName:Plans/Contracts_V0.md#CV-3100, ContractName:Plans/storage-plan.md#SP-3100, ContractName:Plans/Goal_Runtime_System.md#GRS-3101, ContractName:Plans/Decision_Log.md#DL-080

### GRS-3101 - Unified run-history projection branch for all_writers.v8 births

```yaml
plan_unit_id: GRS-3101
unit_type: requirement
status: accepted
owner_doc: Plans/Goal_Runtime_System.md
canonical_text: |-
  Newly authored owner contract under DL-045, written for DL-080 (PNC-019 lane rv8b, 2026-11-14). It extends GRS-085's mandatory per-run projection, as DL-080 requires, so that one reducer reads the whole same-run lifecycle of a run born under pm.executor.workflow_source.all_writers.v8. The reducer consumes the complete SP-278 global prefix and selects each run's accepted row set from the authentic installed profile of its original Workflow birth (the original WorkflowBirth and combined Enrollment custody), never from a row, a payload or a caller: all_writers.v7 keeps GRS-085 (started, cancelled, certified); all_writers.stop_block.v1 keeps GRS-202 (adds blocked and stopped); all_writers.v8 accepts started, replanned, certified and cancelled. A row of a family the birth profile does not list halts before the row. For v8 births: started-v3 rows authenticate against the v8 native start roots, cancelled-v3 rows against the v8 positive D06 roots, certified-v3 rows against the v8 coordinator and pm.goal_run_certified.producer_source.v3 custody, and replanned-v3 rows against the actual native application, completion and their origins, the observer origin, SP-286 first custody and the full Event (Plans/goal_run_replan_contracts/consumer-bindings.json); no v7 consumer, checkpoint or generation is cast. Rule table: started -> replanned; replanned -> replanned; started or replanned -> cancelled (positive D06 from any legal nonterminal status, including blocked or stopped); started or replanned -> certified when the event-implied status is running, repairing or verifying and the certified row's own sources authenticate provisional success or verifying; nothing after certified or cancelled. Each replanned row is accepted only when its source native status (read from the row's original native before-commitment) is a D-R19 source, its next_action is not cancel, its goal_run_revision is exactly one above its own expected_goal_run_revision, that expected revision equals the projected revision or exceeds it only across intervening body revisions the original D01/native chronology authenticates as supported non-emitting native steps, and its replan_generation is exactly the projected generation plus one. A gap, a lower revision, a skipped or repeated generation, an intervening unsupported same-run Event, a v2 row, a blocked or stopped row or an unknown profile halts before the row. SP-3102 owns the value and checkpoint.
gui_related: false
gui_classification_reason: Defines event, writer, persistence or projection contracts; no visual surface.
split_recommended: false
depends_on:
- GRS-085
- GRS-202
- GRS-3100
- SP-3102
- SP-278
- DL-080
- DL-045
unblocks: []
acceptance_criteria:
- One reducer processes the whole global prefix; the branch is chosen by the authentic birth profile, and no branch skips or casts a row another branch accepts.
- On a v8 birth a verified replanned v3 row on a legal edge advances the projection and its checkpoint atomically; started, certified and cancelled rows of that birth authenticate against the v8 source profiles named in consumer-bindings.json.
- A replanned row with next_action cancel, an illegal source status, a revision or generation that does not follow, or an unauthenticated revision gap halts before the row.
- Blocked or stopped rows on a v8 birth, replanned rows on a v7 or stop_block.v1 birth, v2 rows and unknown profiles halt before the row.
- No existing GRS-085 or GRS-202 generation is reinterpreted; a v8 run's projection is built only in a new generation from a full scan.
validation_surfaces:
- Plans/goal_run_replan_contracts/consumer-bindings.json
- Plans/goal_run_replan_contracts/projection.schema.json
- Plans/goal_run_replan_contracts/oracle-fixtures.json
- python3 scripts/pm_goal_run_replan_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: run_history_projection_gap
reasoning_tier: high
context_scope: grs085_v8_replan_extension
implementation_surfaces:
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-080
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PM-Experiments/goal-replan-combined-root-review-20260921/v3/REVIEW.md (adoption item 3)
preserved_exact_tokens:
- "GRS-085"
- "goal_run.replanned"
- "pm.executor.workflow_source.all_writers.v8"
negative_constraints:
- No action, resume, replan, cancellation or Goal authority from a projected row.
- No change to earlier births, their branches or their generations.
owner_hints:
- Plans/Goal_Runtime_System.md
```

**Why one reducer with branches.** The v8 source ships a Replan projector that knows started, cancelled and replanned but not certified, while the certified consumer knows started, cancelled and certified but not replanned. Installed side by side, each would halt at the other's row. The branch rule replaces both with one state machine per birth profile; the frozen projector stays source lineage (adoption correction C9).

**What a projected row says.** `lifecycle_status` is the last supported Event kind; `projected_run_status` is the status that Event implies (D-R19 successor for a replan, running after start, certified, cancelled). Non-emitting native steps (progress, provisional success, verification, failed verification) change native status without an Event, so the projection never claims the current native status; current readers consult the native owner, as GRS-079 says.

**Composition limit (open, technical).** No current fresh edition lists both the EP-200 stop and block writers and the v8 Replan writer. So Pause and Abort Run, which expect `goal_run.stopped`, have no installed writer on a v8 birth and return `handler_unavailable` there, and a stop_block.v1 birth cannot be replanned. Composing both writer sets needs a further fresh source edition with its own review; it is not a product choice and is recorded in the lane report.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-085, ContractName:Plans/Goal_Runtime_System.md#GRS-202, ContractName:Plans/storage-plan.md#SP-3102, ContractName:Plans/Decision_Log.md#DL-080
