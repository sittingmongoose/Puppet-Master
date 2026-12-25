# Collaborative Workflows

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.
> **Authority:** This document is the sole canonical owner of the shared collaborative workflow runtime that Crew, BrainStorm, Review, and Chat Room all use: `CollaborativeDefinition`, `ParticipantSpec`, `CollaborativeRun`, `CollaborationMessage`, the BrainStorm question bank/proposal/vote records, the Review target pack and finding records, the mandatory configuration modal contract, requested-versus-effective participant disclosure, workflow transcript cards, expanded card detail, full panels, per-thread Activity domains, composer destination targeting, pause/resume/cancel, collaborative recovery, and the four kind-specific protocols. It does not own Persona identity, Skill identity or materialization, model/provider/account catalogs, permission evaluation, MCP registration, tool dispatch, child-run orchestration or crew admission ceilings, Plan document identity, To-Do identity, Goal identity, artifact storage, Usage totals, Settings persistence, or the central command/event/wiring catalogs.

## 1. Product boundary and terminology

Puppet Master has exactly four user-invocable collaborative workflow kinds, closed as `crew | brainstorm | review | chat_room`. They are one runtime with four protocols, not four products. A `Collaboration` is the durable configuration identity; a `CollaborativeRun` is one execution of that configuration; a `Participant` is one configured slot inside a run; a `CollaborationMessage` is one durable transcript entry. Every kind reuses the same participant assignment, transcript, artifact, card, panel, Activity, Usage, recovery, and composer-target infrastructure. A kind-specific protocol may add fields and actions, but it may not fork core storage, core lifecycle, or core identity. Four independent agent or session stores are forbidden.

Collaborative Workflows owns:

- the `Collaboration` and `CollaborativeRun` identities, revisions, and lifecycle states;
- participant slot definition, role semantics, and the requested-versus-effective assignment disclosure surface;
- the mandatory per-invocation configuration modal contract and the rule that Settings defaults prefill it but never skip it;
- collaborative transcript message semantics, ordering, sender kinds, and reply/mention edges;
- the shared collaborative transcript card, expanded card detail, full panel shell, and per-thread Activity domain projection;
- collaborative composer destination targeting semantics and destination revalidation;
- pause, resume, cancel, restart recovery, and idempotent start behavior for collaborative runs;
- the Crew delegation protocol and Crew Auto admission gate;
- the Chat Room discussion protocol, turn policies, and explicit promotion actions;
- the Review protocol, `ReviewTargetPack` freezing, blind concurrent passes, finding normalization, corroboration, adjudication, and the Review artifact contract;
- the BrainStorm protocol, shared question bank arithmetic, blind proposals, debate, evidence rounds, voting, dissent preservation, and synthesis handoff;
- the participant-role semantics of the additive Wonderer and the run semantics of the Grill Me switch inside these four workflows.

It does not own:

- Persona definition, storage layout, schema, or selection rules (`Plans/Personas.md`);
- Skill identity, discovery, `SKILL.md` format, or bounded materialization (`Plans/Skills_System.md`);
- provider/model/account catalogs, capability snapshots, or the shared model resolver (`Plans/Models_System.md`, `Plans/Multi-Account.md`);
- permission rule evaluation, ceilings, escalation, or approval dialogs (`Plans/Permissions_System.md`);
- MCP server registration, naming, availability, or credential binding (`Plans/MCP_Integration.md`);
- tool registry or tool dispatch (`Plans/Tools.md`);
- child-run spawn, supervision, timeout propagation, cancellation, lineage, the crew message board schema, or `executionLimits` crew admission ceilings (`Plans/orchestrator-subagent-integration.md`);
- capability provisioning lifecycle, `ObservableWork`, or installation coalescing (`Plans/Shared_Integration_Runtime.md`);
- the `AssistantPlan` record, Plan document identity, Plan version/hash, or Build control states (`Plans/Assistant_Plan_Runtime.md`);
- To-Do identity, hierarchy, or status transitions (`Plans/ToDo_Runtime.md`);
- Goal objective, revision, or continuation (`Plans/Goal_Runtime_System.md`);
- artifact version, retention, or physical storage (`Plans/Runtime_Artifacts_Panel.md`, `Plans/Project_Output_Artifacts.md`, `Plans/storage-plan.md`);
- Usage totals, quota truth, or reset facts (`Plans/usage-feature.md`);
- Settings values, managers, or persistence (`Plans/Settings_System.md`);
- command, event, or wiring registration (`Plans/UI_Command_Catalog.md`, `Plans/Commands_System.md`, `Plans/UI_Wiring_Rules.md`).

ContractRef: ContractName:Plans/Personas.md, ContractName:Plans/Skills_System.md, ContractName:Plans/Models_System.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/MCP_Integration.md, ContractName:Plans/Tools.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Settings_System.md, ContractName:Plans/assistant-chat-design.md

The words `Crew`, `BrainStorm`, `Review`, and `Chat Room` are user-facing product names for the four kinds. `Subagents` remains a separate Activity domain and a separate concept: a subagent is a child run under `Plans/orchestrator-subagent-integration.md`, while a collaborative participant is a configured slot in a `CollaborativeRun` that may be realized by a child run. A collaborative participant is never displayed as a raw subagent row, and the Subagents domain never absorbs collaborative participant groups.

## 2. Shared collaborative foundation

### 2.1 One runtime, four protocols

Every collaborative invocation resolves to one `Collaboration` definition plus one `CollaborativeRun`. The definition carries `kind`, project and thread identity, name, purpose, revision, participant specs, coordinator spec, context/tool/permission policy refs, concurrency, and time/token/cost limits. The run carries `state`, participant run refs, coordinator run ref, transcript ref, artifact refs, usage group ref, the requested/effective snapshot ref, and optional links to an `assistant_plan_id`, `plan_version`, `goal_id`, or `parent_run_id`. Kind-specific records attach to the run by `collaboration_run_id`; they never create a second run identity, a second transcript identity, or a second participant identity.

The closed run states are `configuring | running | paused | waiting | blocked | completed | cancelled | failed`. `waiting` means the run is admitted and alive but is blocked on an owner-reported external condition such as a permission decision, a quota reset, or a scheduled window; `blocked` means the run itself cannot proceed and names the blocking reason. A collaborative run never displays a bare `Working` label when an owner reason exists. A run that reaches its time, cost or token limit settles `cancelled` with a `stop_reason` and is shown as `Stopped at your limit`, never as a failure; no run state is added (CWR-029, DL-131, 2026-09-27).

### 2.2 Participant slots and identity

A participant slot is defined by `ParticipantSpec` and identified by `participant_slot_id`. The slot records role, `requested_provider_id`, `requested_account_id`, `requested_model_id`, `requested_persona_id`, `requested_skill_ids`, `requested_tool_profile_id`, and `additive_role_kind` closed to `none | wonderer`. Grill Me is not a participant slot: it is the definition's `grill_me_enabled` switch (section 9.3, DL-218). The runtime assignment record stores requested and effective fields separately with a substitution or failure reason drawn from the model, account, and permission owners. The same requested model may be assigned to several slots — this is required for Multi-Pass Review — and each slot still receives a distinct participant identity, a distinct attempt identity, and a distinct isolated session. Two slots that resolve to the same model are never collapsed, deduplicated, or shown as one participant.

Requested and effective identity is disclosed wherever the participant appears: modal row, card participant row, panel participant list, participant transcript header, and Usage attribution. When a selected model, account, provider, or Persona is unavailable, the surface states the requested value, the effective value, and the reason. Silent substitution is forbidden. When failure policy forbids substitution, the slot fails with a typed reason and the run reports the degraded roster rather than quietly proceeding with a different roster. Before Start, a model the user chose that is unavailable blocks Start until the user picks a replacement, and no substitute is admitted for it (CWR-034, DL-121, 2026-09-27).

### 2.3 Transcript and message model

`CollaborationMessage` is the single durable transcript record for all four kinds. `sender_kind` is closed to `user | participant | coordinator | system`. `message_type` is closed to `message | request | response | warning | conflict | dependency | handoff | vote | finding | pass`. Messages carry `recipient_ids`, `reply_to`, `attachment_refs`, `created_at`, and a monotonic `sequence` per run. Mentions, replies, assignments, findings, and votes are message types plus typed side records; they are not four separate transcript stores.

A user message sent to a collaborative destination appears in both the main thread transcript and the collaboration transcript. It is written once and referenced twice; the duplicate presentation never creates two durable user messages, and participants receive it exactly once. Per-participant transcripts are filtered projections of the same message store plus that participant's private working slice; they are not independent logs.

A participant's or the coordinator's message is written once, when it is complete. While it is being written, its text streams in the writer's lane as a message in progress under the `collaboration_message_id` allocated for it; that text is presentation only, is never persisted or delivered, and is never a second record (CWR-040, EP-129..EP-131, DL-137, 2026-09-27).

### 2.4 Artifacts, Usage, and limits

Collaborative artifacts are ordinary Puppet Master artifacts created through the artifact owners and referenced by `artifact_refs`. This document owns which artifacts a protocol must produce and when; it does not own artifact version, retention, or export mechanics. Deleting a collaboration card or message cannot purge a shared referenced artifact.

Usage attribution is per participant and per run group through `usage_group_ref`. Participant rows, the panel, and the Usage surface show attributed cost and token consumption with requested/effective identity. Collaborative Workflows never fabricates totals, reset facts, or quota truth; it projects what the Usage owner reports and shows an explicit unknown state otherwise.

Configured `concurrency`, `time_limit_seconds`, `token_limit`, and `cost_limit` are workflow-level requests. They narrow admission; they never widen it, except that a run's own time and cost limits replace the general run limit for that run (CWR-032, DL-131, 2026-09-27). A hard budget or ceiling, including a Plan budget, caps the effective limit even when the run requests more; the requested and effective amounts are disclosed (DL-138). Child admission, crew concurrency, nesting depth, and total active agent ceilings resolve through the `executionLimits` contract owned by `Plans/orchestrator-subagent-integration.md`. This document must not restate, widen, or invent alternate ceiling numbers. A configured concurrency above the orchestrator ceiling is clamped, disclosed as requested-versus-effective, and never silently honored.

### 2.5 Permission ceiling

Every collaborative run inherits the parent thread/Computer, effective mode, actual working roots and any bound Plan permission ceiling. A participant cannot self-approve, cannot request its own escalation directly to the user outside the approval owner, and cannot acquire authority its parent does not hold. Permission requests raised inside a run route to `Plans/Permissions_System.md` with the run, participant slot, and requested capability attached, and the decision is recorded on the run. A coordinator has no additional authority over the permission layer; coordinating work is not authorizing work. CWR-045 supplies explicit app scope when no Project or Plan exists; coordinating creates no authority.

Mutation authority is inherited, never configured upward. Crew inherits the parent mode's mutation authority. BrainStorm and Review are read-only against the actual selected task files/documents/roots regardless of parent authority. Chat Room has no project mutation authority; it may only produce transcript, artifacts, and explicitly promoted records. These limits apply in app and Project scope; a conversation does not require a fabricated target Project.

### 2.6 Pause, resume, cancel, and recovery

Every kind supports pause, resume, and cancel where its state allows, and disabled controls state the owner reason. Pause reaches a safe boundary rather than tearing down in-flight participant work, preserves participant state and pending inbox, and does not discard composer-target text or attachments. Resume continues the same run and does not duplicate already-delivered participant work. Cancel stops new admissions, retains the card, transcript, participants, and artifacts with truthful cancelled state, and records a cancellation receipt.

Restart restores collaborative runs, participant states, transcripts, artifacts, the Activity domains, and the current composer destination. Every asynchronous start command is idempotent: a double invocation returns the original `collaboration_run_id` and receipt and creates no second run. Replayed results return original object and receipt IDs with no second side effect. No client-local timer is authoritative for collaborative run state; a closed window does not cancel a run and does not resume one.

## 3. Configuration modal contract

Crew, BrainStorm, Review, and Chat Room each open a configuration modal on every invocation. Settings defaults prefill the modal; they never skip it. There is no remembered "do not ask again" path, no silent reuse of the previous configuration, and no invocation route that starts a run without a committed configuration. Re-running an existing collaboration still opens the modal prefilled from the prior committed definition.

The shared modal shell and participant-row grammar are common to all four kinds. The shared fields are workflow name and purpose; participants and roles; provider, account, and model per participant; Persona per participant; the optional Wonderer participant and the Grill Me switch where the kind supports them; coordinator or synthesis model; context sharing and attachments; tool, MCP, and Skill policy; permission ceiling; concurrency; time, token, and cost limits; failure and substitution policy; transcript retention and detail; and output format.

Each participant row shows role, Persona picker, provider/account/model picker, tool and Skill summary, and remove/duplicate controls. Requested and effective identity is shown inline whenever a selected route is unavailable or degraded. Provider marks use the existing shared SVG marks; letter-only substitute marks are forbidden. Adding Wonderer from the `Add specialists` shelf creates a dedicated additive participant row with its own model and Persona (CWR-028); it never overwrites, repurposes, or consumes a core role row. Checking Grill Me in the same shelf adds no row: it turns on the run's Grill Me switch, which the coordinator or moderator applies (section 9.3, DL-218).

Committing the modal writes or bumps the `CollaborativeDefinition` revision and returns it with the run start request. The modal discloses any unavailable selection before start. Cancelling the modal starts nothing, creates no run, produces no card, and records no Usage.

The modal is presented as a configuration sheet: its close path, In your chat preview, read-back, estimate, team presets, single Advanced page and card title are specified by CWR-018, and the definition fields its rows write by CWR-032 (2026-09-27). The substitution row is a sentence and never a choice (CWR-034), and each kind's team presets are CWR-039.

## 4. Cards, panels, Activity, and composer targeting

### 4.1 Transcript card

All four kinds create a transcript card at start. The card uses the same dimensions, tokens, and existing spring motion for every kind. The collapsed card shows workflow identity, status, participant count, the current phase or the latest meaningful activity or the final result, and the actions `Expand`, `Open Panel`, `Message`, and `More`. A collapsed or narrow card may keep some of these behind `Expand` or in its hover card, and its motion follows the theme family, as CWR-035 specifies (2026-09-27).

The expanded inline card shows participant rows, one line per lane for at most three lanes plus a `+N more` row (the writer's message in progress, live, while it streams, and otherwise a quote of its last complete message, CWR-040, DL-137), assignments or discussion or findings as the kind requires, warnings and disagreement, the current artifact or output preview, and a meta line that carries the Usage summary. The expanded card is deliberately bounded: the full transcript belongs to the run view, never to the inline card. Expanded and collapsed state is local view state and is not domain truth. The card's densities and their mapping from run state are specified by CWR-019, and each lane's state, verb and quote by the participant activity projection of CWR-030 (2026-09-27).

### 4.2 Full panel

The full panel is the run view: one editor-pane document per run with a kind-specific overview tab and the shared Conversation, Team and Cost tabs. It shows the full transcript, the participant list with clickable transcripts, assignments and questions and research and tool activity, artifacts and findings and votes, Usage with requested/effective identity, and history, recovery, and output actions. Opening it focuses the run's existing document and never duplicates it, and it must never hide the main composer destination state. Its document identity, tabs, narrow-width behavior and the one-control-set rule are specified by CWR-020 (2026-09-27). Amended 2026-10-31 (DL-270): "full transcript" means the complete history reachable by paging, not one load. The Conversation tab opens on the newest 50-item page and loads older pages on demand, and opening it never replays the run's events (SP-338, ACD-242, placed in CWR-020).

### 4.3 Participant rows and participant transcripts

Every participant row in the modal, card, panel, and Activity Detail is clickable across its entire row. Clicking opens that participant's transcript together with its requested and effective identity, assignment, tool and Skill set, artifacts, Usage, and current state. Restricting the click target to a small glyph is forbidden. A participant with no output yet opens a truthful empty transcript with its current state, never a fabricated summary.

### 4.4 Activity domains

Crew, BrainStorm, Review, and Chat Room each contribute a dynamic per-thread Activity domain alongside Goal, To-Dos, Subagents, Changes, and Artifacts. A domain appears only when the thread has current or historical records for that kind and is omitted otherwise. Domains show active and completed run counts plus latest status, respect the existing responsive compaction tiers and hover-card dwell, and route clicks to the corresponding card, panel, or participant transcript through Activity Detail. Cards remain in the transcript because a collaborative run is a conversational workflow record; the Activity domain is a projection, not a replacement. The domain chip, its hover card and the compact Activity Detail body of the four kinds are specified by CWR-036 (2026-09-27).

### 4.5 Composer destination targeting

`Message` on any collaborative card or panel targets the ordinary composer. Puppet Master does not open a second input surface for collaborative messaging. The composer's destination is persisted with the composer buffer as `ComposerDestination` with `destination_kind` closed to `assistant | crew | brainstorm | review | chat_room | plan_revision`, plus `destination_id`, optional `participant_id`, `display_label`, and `state_generation`.

When a collaborative destination is active, the composer adds a narrow ribbon inside its top edge, changes the outer border and background tint, and illuminates the matching small destination glyph near the Attach and capability glyphs. The ribbon names the destination, for example `To: BrainStorm · Provider Architecture · 4 helpers`, and carries a close control. On screen the people in a run are helpers, and reviewers in Review, while `participant` stays the data term (CWR-036, DL-124, 2026-09-27). The treatment stays theme-aware and subtle rather than a broad colored stripe or left accent. Clicking the destination glyph opens the list of eligible destinations. At narrow widths the ribbon label ellipsizes before the close control is removed and the participant cluster may collapse to a workflow icon plus count; a hidden send destination is never acceptable.

Dispatch revalidates that the target and `state_generation` can still accept input. The stored label alone is never sufficient. Changing destinations never clears composer text or attachments; attachments follow the selected destination on send. A direct collaborative message does not consume one of the primary Agent follow-up queue's two slots.

### 4.6 Destination edge cases

When the targeted collaboration ends and the composer buffer is empty, the destination returns to Assistant automatically. When the targeted collaboration ends and the composer buffer is not empty, the destination does not silently redirect: the ribbon reports that the target has ended and the user must explicitly retarget or clear. Closing the ribbon returns to Assistant with text and attachments unchanged. A destination whose generation has advanced fails closed with an exact reason rather than delivering into a stale target.

## 5. Crew

### 5.1 Purpose and distinction

Crew divides bounded work among configured members and executes it under a coordinator. It is an execution workflow, not a discussion workflow. Crew is distinct from Chat Room, which discusses without delegated execution; from BrainStorm, which plans read-only and ends in one Plan document; and from Subagents, which is the raw child-run projection owned by `Plans/orchestrator-subagent-integration.md`. The older rule that Crew is merely an On/Off switch is retired. Crew is a configurable workflow with a coordinator, roles, models, Personas, tools, context, expected outputs, and dependencies. A Crew is started by the user, by the assistant itself when Crew Auto allows it (section 5.3), or by Build With Crew on a Plan (section 5.4). There is no separate per-chat switch that allows Crews: the one per-chat Crew control is the chat's `Crew Auto` check, which overrides the project's Crew Auto value for that chat (CWR-004, DL-120, 2026-09-27).

### 5.2 Configuration

The Crew modal configures the coordinator, which is the parent assistant, a selected participant, or a dedicated synthesis model, written as the typed `coordinator_spec`; member roles, models, Personas, Skills, tool subsets, and context visibility; assignment strategy closed to `manager_directed | explicit_static | adaptive`; parallelism; shared notes (`shared_notes_policy`, which replaces shared versus private scratch behavior); synthesis and disagreement policy; and cost and time limits. Each assignment's expected output and dependencies are authored by the coordinator when it splits the job, not set in the modal, and a coordinator that is also a participant has its own part checked by this chat's assistant (CWR-037, DL-128, DL-132, 2026-09-27). Mutation authority is inherited from the parent mode and Plan permissions and is not a Crew modal field that can raise it.

Each assignment carries a description, an explicit expected-output contract, its dependency set, its tool set, and its context slice. The coordinator cannot mark an assignment complete without a result that satisfies its expected-output contract; a tool-success signal is evidence input, not completion. Assignments whose dependencies are unsatisfied are pending, not blocked. Independent assignments may run in parallel up to the effective concurrency, which is the configured concurrency clamped by the orchestrator `executionLimits` ceilings.

A Crew with Wonderer waits for the Wonderer's first pass before the coordinator splits the job, and the coordinator records a disposition for every lead while it splits; the Wonderer receives no assignment of its own. A Crew with Grill Me on has the coordinator grill the user about the job first, and the split waits until the user confirms what was agreed (section 9, DL-218).

### 5.3 Crew Auto

Crew Auto is a checkable item in the Multi-Agent submenu:

```text
Crew…
Chat Room…
────────
✓ Crew Auto
Crew Auto settings…
Manage Defaults…
```

Crew Auto permits automatic Crew only through the saved configuration and pure evaluator (CWR-021/045). A Project uses its existing saved Project configuration and nullable chat override. A no-project chat gets a thread-bound revision-1 configuration initialized from Everywhere/Computer defaults, with the same criteria/team/currentness and nullable override; future default edits do not rewrite it. The check writes only that chat override; configure-and-enable is one typed owner transaction for the actual app-thread configuration or real Project. No uncommitted draft, source YOLO flag or roster length widens authority/caps. First automatic run uses that saved revision without a confirmation sheet and leaves the one settings link. App activation says Crew Auto is on for this chat; Project wording remains Project-specific. Settings remains the default-value writer and CWR the saved definition/run owner.

Crew Auto criteria may include independent subsystems, specialization fit, useful parallelism, a Plan recommendation, and a configurable complexity threshold. Crew Auto cannot widen authority beyond the parent ceiling, cannot raise the configured member cap, and cannot override an explicitly selected single-agent route. When criteria are not met, no Crew is created, no card appears, and no Usage is attributed; an unmet-criteria evaluation is not a failed run. Admission and the Crew Auto sheet's preview use one pure deterministic evaluator that makes no provider call, and every run records its `admission_source` and, when Crew Auto admitted it, its `crew_auto_revision` (CWR-021, 2026-09-27). The assistant decides when it wants a Crew; the evaluator decides whether it may start one. The assistant starts a Crew by itself only when Crew Auto is on for the chat and the evaluator admits that request, and a declined request stays with one assistant with nothing created (CWR-021, DL-120, 2026-09-27). Build With Crew on a Plan stays the user's choice: Crew Auto never starts it and is not required for it.

Crew Auto uses the general Crew parallelism, clamped by app execution limits. Its sheet shows Working at the same time as a read-only effective value and has no separate Crew Auto at-once setting (CWR-021, DL-138).

### 5.4 Build With Crew

`Build With Crew` on a Plan card binds a Crew run to the exact Plan version and hash and to the current To-Do set for that Plan. The binding is recorded on the run as `assistant_plan_id` and `plan_version`. Plan identity, Plan version, Build control states, and To-Do identity remain owned by `Plans/Assistant_Plan_Runtime.md` and `Plans/ToDo_Runtime.md`; Crew consumes them by reference and reports work outcomes back through the To-Do work-binding contract. A Plan revision after a Crew build has started requires stopping current execution under the Plan owner's rules; approved source cannot mutate beneath running Crew work. The sheet this opens is titled `Build this plan with a Crew`, refuses Start in place when the Plan changed while it was open, and admits the Crew run, the PlanRun and the To-Dos as one transaction (CWR-022, CWR-023, 2026-09-27).

### 5.5 Orchestrator boundary

Crew never duplicates orchestrator topology. Child spawn, supervision, timeout propagation, cancellation, lineage fields, retry identity, worktree allocation, and the crew message board schema, routing, priority, rate limiting, orchestrator visibility, and parent mediation remain owned by `Plans/orchestrator-subagent-integration.md`. Crew never introduces Goal phases, Goal tranches, child Goals, or a Goal-owned workflow budget; those models are retired. Crew never becomes a second scheduler, a second lane pool, or a second permission clamp. Provider-coupling rules that constrain a whole crew to one provider are orchestrator-owned; Crew discloses the resulting requested-versus-effective assignment but does not define the coupling rule.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Permissions_System.md

## 6. Chat Room

### 6.1 Purpose

Chat Room is a persistent multi-agent conversation used for debate, diagnosis, brainstorming discussion, question exploration, and multi-perspective analysis. It produces transcript, optional synthesis, and optional artifacts. It does not delegate execution, does not mutate the project, and does not automatically create To-Dos, Plans, or Goals.

### 6.2 Configuration

The Chat Room modal configures topic and room name; participants with model, account, and Persona per participant; moderator (its model and Persona write `coordinator_spec`, CWR-037); turn policy closed to `moderated | round_robin | free_discussion | ask_everyone_once`; mention and reply behavior; tool policy; shared context and attachments; maximum rounds or stop condition; whether the room pauses between rounds (`pause_between_rounds`, off by default, CWR-044); synthesis, vote, and unresolved-opinion output; and time and cost limits.

### 6.3 Turn policy and interaction

Turn policy is deterministic and replayable. `moderated` routes each turn through the configured moderator. `round_robin` cycles participants in configured order. `free_discussion` admits participants under the concurrency limit with recorded admission order. `ask_everyone_once` asks each participant exactly once and then stops.

A room runs its rounds by itself (CWR-044, DL-231). Starting the room starts round 1: the setup sheet's Start is the user's go, and there is no separate `Ask Everyone` step. A round ends when every participant has taken its turn under the active turn policy, and the room then starts the next round under the same policy, until its last configured round or until its stop condition (`stop_condition`) is met. With `Pause between rounds` off, completing a round creates no user pacing wait and needs no `Next Round` click. Existing permission, needs-you and Grill Me gates remain in force, including every later session's current Confirm; only dependent work waits, and eligible round progression continues automatically after the gate clears (CWR-031, CWR-042). A room between two automatic rounds reads as live when no existing user gate or manual pause requires attention (ACD-476). These round starts are the room's own progression and dispatch no command. `Pause between rounds` (`pause_between_rounds`, off by default) brings back the pacing wait: with it on, the room waits after every round before its last, shows `Round N done` as the user's move and offers `Next Round`, `Summarize Now` and `End discussion`. `Next Round` (`cmd.chat_room.next_round`) then starts exactly one round under the active policy and never silently changes the policy. The switch is set on the setup sheet and can be changed while the room runs, from its card and from its run view.

The user interacts through messages to the whole room, addressing selected participants, `@mention` of a participant, reply or thread where the policy supports it, adding or removing a participant through controlled reconfiguration, `Pause between rounds`, `Next Round` while the room pauses between rounds, `Pause`, `Resume`, `Cancel`, `Summarize Now`, and `End discussion`, which ends the room as `completed` through `cmd.chat_room.end`. `Pause` holds the room at the next safe turn boundary. `Resume` continues it: the round in progress carries on, and later rounds start by themselves unless `Pause between rounds` is on. `Summarize Now` writes a summary and never ends the room. User messages reach the room through the ordinary targeted composer and are delivered to the addressed participants exactly once. A message sent while a round is in progress is queued for the next round unless the user sends it now to steer the round without interrupting it; a message sent now is read first by the next participant to speak, and every later speaker in that round sees it (CWR-024, DL-112, 2026-09-27). A queued message is delivered when the next round starts, whether the room starts that round by itself or the user presses `Next Round`. Reconfiguration that adds or removes a participant bumps the definition revision and is recorded in the transcript as a `system` message; it never rewrites prior transcript attribution. After the last configured round the room enters `waiting` and shows `This room used all its rounds`; it remains available for `Add 2 more rounds`, `Summarize Now`, or `End discussion`, and does not finish by itself. Adding rounds is the same reconfiguration, and continuing without a member who never joined or failed is an explicit waiver through it (CWR-024, DL-138). `Add 2 more rounds` starts the next round at once, and the added rounds then run like the others. A room whose stop condition is met before its last round stops starting rounds and waits in the same way (DL-231).

A room never waits for the Wonderer: round 1 starts on time, and its first pass joins the room between turns whenever it is delivered. The Wonderer takes no turn under any turn policy. A room with Grill Me on still has the moderator grill the user about the topic before round 1, and round 1 waits until the user confirms what was agreed (section 9, DL-218); after that Confirm the room starts round 1 by itself. Grill Me turned on mid-run starts at the next round boundary while running work continues; every later session needs its own fresh Confirm before the round or step that uses its answers. Only that dependent work waits, and eligible rounds continue automatically once the gate clears (CWR-031, CWR-042).

### 6.4 Promotion

Room output becomes canon only through an explicit promotion action: promote a conclusion to a Plan, an action to a To-Do, an objective to a Goal, or an output to an artifact. Each promotion is a separate command, requires the ordinary owner's admission rules, and preserves source lineage back to the exact `collaboration_run_id`, `collaboration_message_id`, and participant identity that produced it. Promotion never bypasses the Plan, To-Do, or Goal owner; it produces a request that those owners admit or reject on their own terms. Discussion alone never changes the thread's To-Do list, never creates or edits a Plan, and never creates or edits a Goal.

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Goal_Runtime_System.md

## 7. Review

### 7.1 Mode and strategies

Review is a primary Assistant mode with the submenu `Single Agent | Multi-Pass Review`. Multi-Pass Review is not retired; the earlier retirement of Multi-Pass Review as a user-facing capability is reversed. Selecting either choice opens the Review configuration modal. Review always reviews a frozen target and is always read-only.

The historical fixed Pass 1 / Pass 2 / Pass 3 model from the Requirements Doc Builder review flow in `Plans/chain-wizard-flexibility.md` is compatibility lineage only. Its records are source lineage for the Review runtime and must not be reactivated as live settings, and the new Review runtime must not adopt its fixed pass labels or its document-production coupling.

### 7.2 Frozen target pack

`ReviewTargetPack` freezes exactly what is being reviewed before any reviewer starts. It records `target_kind` closed to `assistant_response | agent_run | plan | changes | artifacts | task_result`, the exact `target_refs` and `target_hashes`, `user_constraint_refs`, `acceptance_refs`, `test_build_evidence_refs`, and `frozen_at`. The pack may include the assistant response or result, the latest Agent run, a Plan version, changes and diff, artifacts, test and build evidence, To-Dos and completion records, user constraints, and the requested review focus.

Reviewer context is fresh. It excludes the producer's hidden reasoning and self-justification while retaining the actual source and evidence required to review. A reviewer never inherits the producing agent's conversation state.

If the target changes after freeze, the existing review becomes stale. The user may finish the stale review with an explicit staleness disclosure, restart against a new freeze, or create a new review. Reviews taken against different `target_hashes` can never be silently merged, and a single `ReviewFinding` can never aggregate reviewer votes drawn from differing target hashes. On screen the frozen pack is called the snapshot (CWR-025, DL-134, 2026-09-27).

### 7.3 Single Agent

Single Agent Review creates one fresh-context reviewer with the selected model, account, and Persona against the frozen target pack. The modal selects model, Persona, target, included evidence, and review focus, and discloses the fresh-context boundary; its target control, focus-to-role mapping and Advanced rows are specified by CWR-025 (2026-09-27). Single Agent produces the same Review artifact contract as Multi-Pass with a single reviewer identity and no corroboration round.

### 7.4 Multi-Pass Review

Multi-Pass Review supports 1 to 8 reviewers with a default of 3. The same model may be selected for more than one reviewer slot; each slot still receives a unique attempt identity and an independent isolated session, and two slots on the same model are never collapsed. The modal configures target selector, strategy, reviewer count, per-reviewer model and Persona, fresh-context disclosure, inclusion of Plan, diff, artifacts, tests, and constraints, focus areas, which become reviewer roles, and the coordinator or adjudicator (CWR-025).

With multiple reviewers, all initial passes are admitted concurrently and run blind against the same frozen pack. With one reviewer, run one fresh independent review and report a single-pass result under PART-007..010. A reviewer's initial prompt and context contain no other reviewer's findings, partial output, or identity. Sequential contamination, where a later pass sees an earlier pass, is a defect.

### 7.5 Normalization, corroboration, and adjudication

After the initial passes complete, findings are structured and normalized for likely duplicates. Normalization groups candidate findings under a `finding_key` without losing any originating reviewer identity or evidence reference; the origin set is preserved on `originating_reviewer_ids` and every original evidence ref is retained.

When the run has multiple reviewers, reviewers then receive the normalized candidate findings — not necessarily the full reports, which limits anchoring and context cost — and mark each with a disposition drawn from `confirmed | rejected | duplicate | uncertain`, together with evidence and confidence. Review severity, closed to `critical | major | minor | suggestion`, is a separate axis from disposition; a confirmed finding may be minor and a rejected finding may have been proposed as critical.

The coordinator or adjudicator produces the final disposition per finding and preserves unresolved material disagreement as recorded dissent. Manufacturing consensus by discarding a dissenting reviewer is forbidden. Vote counts inform adjudication; they do not replace reasoning, and a finding supported by evidence is not dismissed for being in the minority.

### 7.6 Output and follow-on actions

Review produces one versioned Review artifact rendered in Rich Text with a Markdown toggle, from the same version, containing target identity and hash, configuration and reviewer identities, executive result, confirmed findings, rejected and duplicate findings, uncertain findings, the agreement matrix and dissent when applicable, evidence, and suggested next actions. A single-pass result omits reviewer agreement and consensus sections. The artifact is read-only. A concise summary appears in the thread and links the artifact and the card.

Review never automatically repairs the target, never edits files, and never starts remediation on its own. Follow-on actions are explicit: `Send Findings To Agent`, `Create To-Dos`, `Run Another Review`, `Export`, and `Open Panel`. `Send Findings To Agent` fills the empty message box with a fix request and never sends it (CWR-031, DL-125, 2026-09-27). `Create To-Dos` converts selected confirmed findings into bounded To-Do items through the To-Do owner with lineage back to the finding; its default selection, the display-only re-run comparison and the partial and stale actions are specified by CWR-026 (2026-09-27). The `assistant.multi_agent.review.auto_repair` setting is locked off for this feature and is not a user-reachable escape hatch.

ContractRef: ContractName:Plans/chain-wizard-flexibility.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Runtime_Artifacts_Panel.md

## 8. BrainStorm

### 8.1 Position and output

BrainStorm is the third Deep Plan strategy, reached as `Deep Plan → BrainStorm`, and is a strict superset of Exhaustive. Everything Exhaustive does, BrainStorm does, plus multi-agent exploration, adversarial challenge, evidence rounds, voting, and adjudicated synthesis. BrainStorm is not a hidden routed overlay: the earlier model in which BrainStorm had no coherent configuration, card, or panel is retired. BrainStorm has its own configuration modal, its own transcript card, its own full panel, and its own Activity domain, exactly like the other three kinds.

BrainStorm always ends in exactly one synthesized Deep Plan document. The Plan document identity, version, hash, Rich Text and Markdown rendering, Build control, and the Deep Plan ledger and scoped PlanUnits are owned by `Plans/Assistant_Plan_Runtime.md`; BrainStorm owns the protocol that produces the content and hands it off. BrainStorm never creates a second Plan identity, never produces two competing Plans, and never bypasses the Plan owner's one-current-Plan-per-thread rule.

BrainStorm coverage is deliberately maximal: strongest external research, adversarial alternatives, cross-system effects, migrations, compatibility, security, performance, operations, rollback, and explicit uncertainty closure. A BrainStorm synthesis that omits a covered dimension states that it was considered and why it was not material rather than silently dropping it.

### 8.2 Authority and research provisioning

The target project is read-only for the entire BrainStorm run. No planning participant writes to the target project, and no participant mutates the host outside the approved provisioning service. Participants may use read, search, LSP, diff, browser, web, and artifact tools under the parent permission ceiling.

A participant request to install an MCP server, a media utility such as `ffmpeg`, or another research capability becomes a `ResearchCapabilityProvisioningOperation`. The operation resolves an existing capability first, prefers a temporary isolated run-scoped installation, and records source and version, license state, cost disclosure, credential requirement, elevation requirement, permission request ref, installation work ref, and cleanup requirement and receipt. Its state is closed to `resolving | approval_required | installing | ready | failed | cleaning | cleaned`, and the default effective scope is the run sandbox where feasible. A persistent project, host, or global installation requires ordinary explicit approval through the permission owner and is never implied by the BrainStorm run's own admission.

The provisioning record family is owned by `Plans/Shared_Integration_Runtime.md` together with `Plans/MCP_Integration.md` for MCP identity and `Plans/Permissions_System.md` for approval. BrainStorm owns only when a run may request provisioning and what the run must disclose; it does not own the installation lifecycle, coalescing, or `ObservableWork`.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/MCP_Integration.md, ContractName:Plans/Permissions_System.md

### 8.3 Roster

The default roster is four core roles: Architecture, Product, Implementation, and Adversarial Review, each with its own model and Persona. Core count supports 2 to 8. The modal configures the effective question maximum, research strength, external browser and tool provisioning posture, blind proposals, debate rounds, voting mode, dissent preservation, core roles, additive roles, and time, token, cost, and concurrency limits.

The additive Wonderer may push the total roster above the active concurrency; Grill Me is a switch and adds no participant (section 9.3, DL-218). The Wonderer's first pass starts during Intake, before blind proposals take the concurrency. A later pass queues behind core work when no slot is free, and its lane reads `queued`. Core participants run in waves when needed, with no configured participant silently dropped or replaced; the panel shows participants queued for a later wave.

### 8.4 Shared question bank

`QuestionBank` is one registry for the entire BrainStorm run, and for a Crew or Chat Room with Grill Me on. It is keyed by `collaboration_run_id` and records the run's `kind`, `baseline_limit`, `grill_extension`, `effective_limit`, and the asked, resolved, duplicate, and research-routed question ID sets. The legacy `brainstorm_run_id` key remains compatible for BrainStorm and normalizes to that same run identity; when both keys are present they agree. The coordinator or moderator records the bank for all question requesters; the Wonderer never asks the user or reads or writes the counter. A Crew or Chat Room has `baseline_limit` 0, so its extension is its whole maximum. Its bank opens when Grill Me is first turned on; earlier ordinary needs-you prompts are not charged to it, and their answers are still reused to avoid duplicates.

The BrainStorm base maximum of user-decision questions is 20. Grill Me raises the maximum by a configurable extension whose default is 25, so the default Grill Me effective maximum is 45. The modal states the arithmetic explicitly, showing `Maximum questions: 20` without Grill Me and `Maximum questions: 45 (20 + Grill Me 25)` with it; when Settings configure a different base or extension, the displayed arithmetic uses the configured values rather than the literals. The other five planning strategies carry their own bases -- Plan Quick 3, Standard 6, Thorough 8, Deep Thorough 10, Deep Exhaustive 15 -- and the same one extension, giving effective maxima of 28, 31, 33, 35, and 40. `Plans/Assistant_Plan_Runtime.md` owns the Plan and Deep Plan strategy table (`QMAX-001..004`), the shared charge point (`QMAX-005..007`) and typed exhaustion (`QMAX-014..015`). Crew and Chat Room apply charging and exhaustion directly to their QuestionBank; the Plan-only QMAX-008 identity and QMAX-016 projection do not apply to them.

With Grill Me on, the effective maximum is a safety net: the coordinator or moderator asks in grilling rounds until no decision is ready, no fact research is pending and no branch is unsettled, or the user presses Wrap up; the maximum stops a session that has not ended by then (section 9.3, DL-218). A decision left open, and every decision that depends on it, is listed as open in What we agreed and does not count as an unsettled branch. Questions already charged to the bank count toward the effective maximum; earlier ordinary needs-you prompts in a Crew or Chat Room are not charged. Enabling Grill Me mid-flow raises the ceiling and never resets the count. The allowance is a workflow-level shared budget, not a per-participant budget, so adding participants does not inflate the number of questions the user is asked.

Answered questions from the current thread are imported and are not asked again. Semantic duplicates across participants are merged into one registry entry with all requesting participants recorded. Factual questions that an agent can answer are routed to research rather than asked of the user, and the routed set is recorded on the bank. Remaining user-decision questions are batched through the existing questionnaire choreography rather than delivered as a stream of single prompts. The charge point is the first durable presentation of a new QuestionItem under QMAX-005..007; routed facts are recorded without a charge. QMAX-014..015 owns typed `question_budget_exhausted`. For a Crew or Chat Room, QMAX-005..007 and QMAX-014..015 apply to its QuestionBank directly. QMAX-001..004's strategy table, QMAX-008 and the QMAX-016 projection remain Plan and Deep Plan only. When only research blocks the remaining frontier the interview waits and says it is looking things up, then recomputes when research returns. Reaching the maximum is a ceiling, not a target.

### 8.5 Protocol

BrainStorm runs seven ordered phases on one `CollaborativeRun`; their plain display labels are mapped one to one in CWR-027 (2026-09-27):

1. **Intake and frontier.** Establish constraints, gather research facts, and ask the unresolved user decisions that the shared question bank admits. With Grill Me on, the Coordinator runs this phase as a grilling session (section 9.3), and blind proposals start only after the user confirms what was agreed. The Wonderer's first pass starts here, in its own fresh context (section 9.2).
2. **Blind proposals.** Each core participant produces an independent proposal in a fresh context. No participant sees another participant's proposal, partial output, or identity before submitting its own. Proposal cross-contamination is a defect. The Wonderer's leads are withheld from every core participant until every blind proposal is in, and the Wonderer never sees a proposal before its first pass is delivered.
3. **Normalize.** Each proposal is normalized into approach, assumptions, benefits, costs, risks, migrations, cross-system effects, validation, and rollback, with evidence refs and the proposal round. The Wonderer's first pass is released here to the core participants and the Coordinator; Debate starts once it is delivered, or once the Wonderer has a recorded failed, timed-out or unavailable outcome.
4. **Debate.** Participants challenge assumptions, expose conflicts and dependencies, propose hybrids, and request targeted research. Debate rounds default to two and are configurable. Participants weigh the Wonderer's leads, and the Coordinator records one disposition per lead with its reason; the Wonderer takes no debate turn.
5. **Evidence round.** Factual disagreements are resolved with bounded research rather than assertion. Research assignments are distinct per participant and cite sources. Every Wonderer lead disposed `explore`, and every lead the user sends with Check it, is researched here.
6. **Vote.** Each participant records `position` closed to `support | oppose | abstain`, plus confidence, reason, evidence refs, and any hard-constraint conflicts it has identified.
7. **Synthesis.** The coordinator selects the best option or a justified hybrid, preserves material dissent, explains rejected alternatives, and produces the standardized Deep Plan content and ledger input. Synthesis starts only when no pass is in flight, every Wonderer lead has a disposition and every lead sent to research has a result, and the Plan lists every lead with its disposition and reason (section 9.2).

### 8.6 Voting and hard constraints

A hard user-constraint violation disqualifies an option regardless of vote count. A disqualified option is recorded with the exact constraint it violates and remains visible in the rejected-alternatives section; it is never silently dropped and never revived by a majority. Voting informs synthesis and is not a simplistic majority replacement for reasoning: the synthesis states why the selected approach won, including cases where a minority position carried better evidence. Hard constraints are the definition's `hard_constraints[]`, frozen at Start; the voting labels, the synthesis-model and provisioning rows and the tie action `tie_resolution: coordinator` are specified by CWR-027 (2026-09-27).

Dissent that remains unresolved after the evidence round is preserved verbatim in the synthesis, with the dissenting participant identity, its position, its confidence, and its evidence. A synthesis that reports unanimity where dissent was recorded is a defect.

### 8.7 Plan handoff and card linkage

When synthesis completes, BrainStorm requests Plan creation through `cmd.brainstorm.synthesize_plan`, which returns the Plan owner's create result. The Plan card is created immediately after, or closely linked to, the BrainStorm card, and `Open Plan` routes to it. The BrainStorm process card remains in the transcript after the Plan exists, retains its full transcript, participants, proposals, votes, and dissent, and continues to open its panel. Replacing the BrainStorm card with the Plan card is a defect.

BrainStorm never claims child-Goal authority. Older BrainStorm canon that modeled the run as a child-Goal topology is retired; BrainStorm state is `CollaborativeRun` state, and a Goal may drive a BrainStorm by reference without absorbing its records.

## 9. Wonderer and Grill Me

### 9.1 Boundary

Wonderer is a built-in Persona plus a reusable built-in methodology Skill, run as an additive participant. Grill Me is a reusable methodology Skill and nothing more: never a Persona (DL-133) and never a participant (DL-218). It is a switch on the run that loads the Skill into the participant that already talks to the user. Persona identity, storage, schema, and selection are owned by `Plans/Personas.md`; Skill identity, discovery, `SKILL.md` format, bounded materialization and the two methods themselves (SS-037, SS-038) are owned by `Plans/Skills_System.md`. This document owns only the participant-role semantics of Wonderer and the run semantics of the Grill Me switch inside Crew, BrainStorm, and Chat Room, and it references the Persona and Skill owners for everything else.

Both are adapted from outside sources, not imported: Wonderer from the Hermes `wonderer` profile and Grill Me from the `grilling` skill, both named by DL-218. Neither is implemented as an external profile subsystem. There is no profile home, no profile configuration file, and no parallel profile registry. `additive_role_kind` on `ParticipantSpec`, closed to `none | wonderer`, is the only workflow-side participant marker, and the definition's `grill_me_enabled` is the only Grill Me marker.

### 9.2 Wonderer in Crew, BrainStorm and Chat Room

Wonderer runs alongside a Crew, a BrainStorm or a Chat Room and feeds what it finds back to the run's agents, who decide what is worth exploring (CWR-041, DL-218). It is an additive participant with its own model, the Wonderer Persona and the Wonderer methodology Skill. Its seed is the run's topic (the Crew's job, the BrainStorm topic with its must-haves, or the room's topic) with the context every participant shares. It explores in a fresh context of its own and never reads another participant's private working slice or a blind proposal. It uses read-only search and read tools under the parent permission ceiling; it never writes to the target project, never requests research provisioning, and never starts execution.

**Passes.** A pass is one exploration of the seed. The first starts with the run; in a BrainStorm it starts during Intake, before blind proposals take the concurrency (section 8.3). A further pass runs only when a core participant, coordinator, moderator or user asks for one in an addressed message, and a run takes at most two further delivered passes. A failed, timed-out or unavailable further attempt is recorded under PART-001..006 and consumes neither repeat; a retry of that further pass uses a new attempt identity and retains its further-pass number, 2 or 3. A failed first pass is never retried by itself. A pass requested after a failed first pass is a further pass, numbered 2, and counts toward the two further passes when delivered. A further pass stays anchored to the topic and widens around the requested point. When no slot is free it queues behind core work, with its lane reading `queued`. Each pass works three or four method angles, aims for three to five leads and delivers at most five; the method's stop signals may end it earlier with fewer leads or none. An empty pass is still delivered and recorded with outcome `no_new_leads`; a pass with leads has outcome `leads`. A request beyond the delivered-pass limit starts nothing and states the reason. A further-pass request refused after synthesis starts begins nothing and states `lead_admission_closed` in `CollaborationMessageResult`: the addressed request is not delivered, its `collaboration_message_id` is null and no pass starts. Each lead names its angle, states in one sentence how it connects to the seed (its tether), and cites a search result URL or the transcript message it grew from. A lead without a tether is drift and is dropped; a lead without a source is not delivered.

**Delivery.** Every delivered pass, including an empty one, is one Puppet Master artifact with progressive disclosure (`Plans/Runtime_Artifacts_Panel.md` WONV-008) and one transcript message from the Wonderer that references it. Every core participant and the coordinator or moderator receive the summary in context; angles and lead dossiers are read on demand through ordinary artifact identity. Every BrainStorm pass is withheld until every blind proposal is in, then released at Normalize or on delivery if it arrives later. The Wonderer takes no debate or room turn, never argues for or against a proposal and never votes. It speaks only to deliver a pass or answer a question addressed to it about one of its leads.

**Dispositions.** Every lead is a hypothesis until explored. The agents decide each lead with exactly one disposition, closed as `explore | use | set_aside`: research it, carry it into the work as a hypothesis, or leave it. The coordinator records dispositions from the Debate for BrainStorm leads delivered by then and while splitting for a Crew; a lead delivered later is decided and recorded on delivery. In a Chat Room the moderator records each disposition on delivery between turns. Every disposition carries a one-line reason containing non-whitespace text and the recorder's identity; a disposition without a reason is refused. Its reason appears wherever the lead appears. An explored lead ends `substantiated`, with evidence and a null `set_aside_reason`, or `set_aside`, with a reason containing non-whitespace text for why research did not support it. The Wonderer never disposes, explores or sends its own leads to research. A lead never becomes an accepted fact, Plan decision or acceptance criterion without evidence or an explicit user decision, and a lead the agents `use` stays labeled a hypothesis wherever it appears (WONV-005).

**Check it.** The user may send any lead to research with Check it, `cmd.collaboration.research_lead`, in any of the three kinds and whatever its disposition. It is the user's override and never waits for the agents. If that lead's research is already in flight, Check it returns the existing research operation and starts no second attempt. Both the canonical command and its one-to-one BrainStorm alias return a committed success only with at least one receipt, non-null resulting revision and currentness hash, and either a terminal research outcome (substantiated with evidence, or set aside with a reason) or a non-null `observable_work_ref` for research still running.

**What waits.** In a BrainStorm, `cmd.brainstorm.synthesize_plan` is unavailable with a stated reason while a pass is in flight, any lead is undecided or research on a lead is in flight. The coordinator records each disposition when it is due rather than leaving it until synthesis. A Crew's final synthesis waits on the same three conditions. Starting synthesis atomically closes further-pass and Check it admission with typed `lead_admission_closed`; the synthesis is bound to the lead and research revision it started from, and its publication revalidates that snapshot. No late callback or new request may change the result's lead set or evidence revision. The Plan or Crew result lists every lead with its disposition and reason. In a Chat Room nothing waits on a pass or lead: `Summarize Now` and `End discussion` are never blocked by them, and the summary lists every delivered lead with its disposition and reason, or `not taken up` if undecided.

| Kind | First pass reaches the agents | Who records each disposition | An `explore` lead |
|---|---|---|---|
| BrainStorm | At Normalize after every blind proposal is in, or on delivery if later (section 8.5) | The coordinator, from the Debate for leads delivered by then and on delivery for later leads | Is researched in the Evidence round, or on delivery if later |
| Crew | Before the coordinator splits the job (section 5.2) | The coordinator, while splitting for leads delivered by then and on delivery for later leads | Becomes a read-only exploration assignment with its own expected output |
| Chat Room | Between turns whenever delivered; round 1 starts on time (section 6.3) | The moderator, on delivery | Is researched by a participant under the room's tool policy without holding a room turn |

A Wonderer that fails, times out or is unavailable is recorded with that outcome (PART-001..006), and the run continues without its pass rather than waiting for it. In a BrainStorm an active Wonderer never votes: it is shown `Abstained` and is excluded from the support and oppose denominators (PART-011..015), and no disposition changes a vote count.

### 9.3 Grill Me

Grill Me is the definition's `grill_me_enabled` switch, not a participant (CWR-042, DL-218). When it is on, the participant that already talks to the user runs the grilling Skill: the coordinator in a Crew, moderator in a Chat Room, coordinator during BrainStorm intake, or assistant in Plan and Deep Plan under `Plans/Assistant_Plan_Runtime.md`. Grill Me has no model, Persona, roster row, wave slot or vote of its own.

Grilling interviews the user and never other agents: decisions are the user's, and no agent answers one on the user's behalf. It maps decisions as a design tree and works the frontier, decisions whose prerequisites are settled, in rounds. Each round asks the whole current frontier at once, numbers each question, gives a recommended answer for each, words each so that yes accepts the recommendation, and waits for the user's answers before recomputing. Puppet Master offers no one-question-at-a-time setting; every round asks the whole frontier. A question dependent on another still open belongs to a later round. "I don't know" is valid: that decision leaves the frontier and is listed as open in What we agreed, without being asked again unless the user reopens it.

Facts are the workflow's job: a question needing a fact is routed to research and recorded in the bank's routed set without charging the user-question counter. Only dependent questions wait; the rest of the ready frontier is asked now. If every remaining question waits on research, the interview waits, says it is looking things up and recomputes when research returns. A prior answer from the thread or imported context is reused. BrainStorm, and a Crew or Chat Room with Grill Me on, each have one QuestionBank keyed by `collaboration_run_id`. Its charge point and typed exhaustion are QMAX-005..007 and QMAX-014..015; BrainStorm uses base plus extension, and Crew and Chat Room use baseline 0 plus extension as the whole maximum. A Crew or Chat Room QuestionBank opens when Grill Me is first turned on, and earlier ordinary needs-you prompts are not charged to it. After the bank opens, later decision rounds preserve that same counter and its routed set.

The session ends by itself only when no decision is ready, no fact research is pending and no branch is unsettled. A decision left open, and every decision that depends on it, is listed as open in What we agreed and does not count as an unsettled branch. Wrap up and the question maximum can also end it, with open items listed; the maximum is a safety net (section 8.4, QMAX-001..004). Each session ends in its own What we agreed card listing every answer and every open decision, with Confirm and Keep going. Only the step that would use those new answers waits for Confirm of that current agreement revision. Keep going returns to the interview within the maximum; Confirm records the user's decisions for the active owner. Running work continues and never loses an earlier valid confirmation. Grill Me cannot mutate the target project, start execution or approve anything.

| Kind | Who grills the user | When initially enabled | What waits for that session's Confirm |
|---|---|---|---|
| BrainStorm | The coordinator | Intake, over the shared bank; a core participant's user question joins this frontier | Blind proposals |
| Crew | The coordinator | Before splitting the job | The split |
| Chat Room | The moderator | Before round 1 | Round 1 |

Turning Grill Me on mid-run starts its session at the next round, assignment or phase boundary. Work already running continues; only the step needing the new answers waits for that session's Confirm. A later decision round likewise ends in its own What we agreed and requires a fresh Confirm for the step that needs it, using the same question counter. With Grill Me off, a decision only the user can answer uses the ordinary needs-you prompt, with no allowance setting of its own (DL-138).

### 9.4 Placement

Wonderer and Grill Me appear as checkboxes in the `Add specialists` shelf of the BrainStorm, Crew, and Chat Room configuration sheets. Checking Wonderer adds a dedicated participant row with its own model and Persona that never overwrites or repurposes a core row. Checking Grill Me adds no row: it sets `grill_me_enabled`, and the shelf names who will grill the user. Both are refused in Crew Auto teams and in scheduled-build Crews (CWR-028, 2026-09-27). The Deep Plan submenu footer carries a persistent `Grill Me` check option that applies to the next Deep Plan invocation and visually matches the existing auxiliary-row pattern without being confused with model effort.

PRD Builder and Planning Wizard start flows offer BSD, Wonderer, and Grill Me, with a shared global question history preventing repetition across topics. When each runs there, and in what order, is owned by `Plans/PRD_Builder.md` and `Plans/Planning_Wizard.md` and is named here only to fix the shared-registry boundary; the earlier rule that Grill Me runs near the end is no longer stated here, and DL-218 hands when Grill Me runs in those flows to those owners. How Wonderer behaves in those flows is theirs as well: the run model of section 9.2 applies only to Crew, BrainStorm and Chat Room (DL-218). Wonderer is not admitted to hidden PlanUnit, WorkNode, audit, execution or certification stages; it may be explicitly invoked as an ordinary participant for a relevant visible planning task. Grill Me may be explicitly enabled as a Skill on the assistant conducting such a visible task, and never becomes an agent; Back Seat Driver may cover those stages under `Plans/Back_Seat_Driver.md`.

ContractRef: ContractName:Plans/Personas.md, ContractName:Plans/Skills_System.md, ContractName:Plans/PRD_Builder.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Back_Seat_Driver.md

## 10. Exact commands and required result boundaries

The exact collaborative command IDs owned by this document are listed below. They are canonical owner requests: a row the central command catalog carries is registered, and a row it does not carry stays unregistered. A registered row starts `handler_unavailable`, so GUI controls bound to it read that exact disabled reason until a source-hashed native dispatcher and handler exist; an unregistered row is disabled with `command_not_registered`; no page-local handler, alias, or fixture may simulate success. Existing IDs must be censused before new rows are added, and a legacy ID becomes a compatibility alias only where one-to-one semantics are provable.

| Command ID | Kind | Request / Result | Required result boundary |
|---|---|---|---|
| `cmd.collaboration.configure` | shell_view | `CollaborationConfigureRequest` / `CollaborationConfigureResult` | Opens the configuration modal prefilled from Settings defaults and any prior committed definition. Creates no run, no card, and no Usage; committing returns the definition revision only. |
| `cmd.collaboration.start` | domain_action | `CollaborationStartRequest` / `CollaborationStartResult` | Requires a committed definition revision. Idempotent: a repeated key returns the original `collaboration_run_id` and receipt. Returns run identity, state, participant slot identities, and the requested/effective snapshot ref. |
| `cmd.collaboration.pause` | domain_action | `CollaborationPauseRequest` / `CollaborationPauseResult` | Reaches a safe boundary, preserves participant state, inbox, transcript, artifacts, and composer-target text. Returns exact run state; never discards work. |
| `cmd.collaboration.resume` | domain_action | `CollaborationResumeRequest` / `CollaborationResumeResult` | Continues the same run. Creates no duplicate participant work and no second run identity. Fails closed when an owner condition still blocks resumption, naming the reason. |
| `cmd.collaboration.cancel` | domain_action | `CollaborationCancelRequest` / `CollaborationCancelResult` | Stops new admissions, retains card, transcript, participants, and artifacts with truthful `cancelled` state, and returns a cancellation receipt. Never deletes transcript or artifacts. |
| `cmd.collaboration.message` | domain_action | `CollaborationMessageRequest` / `CollaborationMessageResult` | Delivers one user message to the run or to addressed participants exactly once, writes one durable message referenced by both the thread and the collaboration transcript, and revalidates destination `state_generation` before dispatch. Unavailable on a `completed`, `cancelled` or `failed` run, with the printed reason. |
| `cmd.collaboration.open` | navigation_wrapper | `CollaborationOpenRequest` / `CollaborationOpenResult` | Navigation only. `target` is `card \| run_view \| activity_detail` with an optional `focus` (tab, `participant_id` or `finding_id`); `run_view` is the run's editor document (CWR-020). Cannot start, pause, resume, or mutate a run, and route success is not run success. |
| `cmd.collaboration.participant.open` | navigation_wrapper | `CollaborationParticipantOpenRequest` / `CollaborationParticipantOpenResult` | Navigation only. Opens the exact participant transcript with requested/effective identity, assignment, tools, artifacts, Usage, and state. An empty participant returns a truthful empty transcript. |
| `cmd.collaboration.export` | domain_action | `CollaborationExportRequest` / `CollaborationExportResult` | `content_kind` is `transcript \| result_artifact \| report`, beside the format. Exports the referenced transcript or artifact version and hash through the artifact and file owners. Never re-renders or re-generates content as part of export. |
| `cmd.collaboration.reconfigure` | domain_action | `CollaborationReconfigureRequest` / `CollaborationReconfigureResult` | Bumps the definition revision under an expected-revision check, records a `system` transcript entry, and never rewrites prior transcript attribution or widens the permission ceiling. Available only while the run is `waiting`, `running`, `blocked` or `paused`; a completed run is run again through configure and a new start. `accept_stale_target: true` finishes a stale Review on its old pack with a staleness disclosure and requires `target_pack_stale`. A Chat Room's `set_pause_between_rounds` change turns `pause_between_rounds` on or off, takes effect at the next round boundary and never cancels a turn (CWR-044). |
| `cmd.brainstorm.next_round` | domain_action | `BrainstormRoundRequest` / `BrainstormRoundResult` | Advances exactly one protocol round under the configured debate policy. Cannot skip the blind-proposal phase and cannot exceed configured debate rounds. |
| `cmd.brainstorm.synthesize_plan` | domain_action | `BrainstormSynthesisRequest` / `AssistantPlanCreateResult` | Requests Plan creation from the Plan owner and returns that owner's create result. Creates exactly one Plan, preserves dissent and rejected alternatives in the synthesis, and leaves the BrainStorm card in place. Accepts `tie_resolution: coordinator` on a tied vote. Unavailable while a pass, undecided lead or lead research remains; starting it closes lead admission and binds the lead/research revision (section 9.2). |
| `cmd.collaboration.research_lead` | domain_action | `CollaborationLeadResearchRequest` / `CollaborationLeadResearchResult` | Check it: asks a running or waiting Crew, BrainStorm or Chat Room run to research one Wonderer lead, whatever its disposition (section 9.2, DL-218). A committed result has receipts, resulting revision and currentness, and either terminal evidence or a set-aside reason, or observable_work_ref for research still running. In-flight research returns the same operation; after synthesis starts, refuse lead_admission_closed (section 9.2). Never accepts a lead as fact without evidence. |
| `cmd.brainstorm.research_lead` | domain_action | `BrainstormLeadResearchRequest` / `BrainstormLeadResearchResult` | Compatibility alias of `cmd.collaboration.research_lead` for a BrainStorm run, with one-to-one semantics (DL-218). Asks a running or waiting BrainStorm run to research one Wonderer lead. A committed result has receipts, resulting revision and currentness, and either terminal evidence or a set-aside reason, or observable_work_ref for research still running. In-flight research returns the same operation; after synthesis starts, refuse lead_admission_closed (section 9.2). Never accepts a lead as fact without evidence. |
| `cmd.review.create_todos` | domain_action | `ReviewCreateTodosRequest` / `ReviewCreateTodosResult` | Converts explicitly selected confirmed findings into bounded To-Do items through the To-Do owner with lineage back to each `finding_id`. Never converts rejected, duplicate, or uncertain findings implicitly. |
| `cmd.review.send_findings_to_agent` | domain_action | `ReviewSendFindingsRequest` / `ComposerBufferResult` | Its tagged `review_findings` source writes a fix request from selected findings; its `taught_rule_check` source writes a fix request from failed taught-rule checks on a finished reply (AMS-053). Both fill only the source thread's empty composer, return `ComposerBufferResult`, refuse `composer_not_empty`, retain source lineage in message metadata, and never send or run the draft (DL-138). |
| `cmd.review.run_again` | domain_action | `ReviewRunAgainRequest` / `CollaborationStartResult` | Starts a new review run against a newly frozen target pack. Never merges results into the prior run and never reuses a stale `ReviewTargetPack`. |
| `cmd.chat_room.next_round` | domain_action | `ChatRoomRoundRequest` / `ChatRoomRoundResult` | The user's start of the next round while the room waits between rounds because `pause_between_rounds` is on (CWR-044, DL-231). Starts exactly one round under the active turn policy without changing that policy, and returns the deterministic participant order used. The room starts round 1 itself when it starts, and every later round itself while the switch is off; those starts dispatch no command. Refused with `run_state_invalid` while a round is running, before round 1 and after the last configured round, where `Add 2 more rounds` applies. |
| `cmd.chat_room.summarize` | domain_action | `ChatRoomSummarizeRequest` / `ArtifactResult` | Produces a synthesis artifact through the artifact owner. Creates no To-Do, Plan, or Goal and does not end the room. |
| `cmd.chat_room.promote_to_plan` | domain_action | `ChatRoomPromotePlanRequest` / `ChatRoomPromotePlanResult` | Explicit promotion only. Routes to the Plan owner with source lineage to run, message, and participant. The Plan owner admits or rejects; promotion never bypasses its rules. |
| `cmd.chat_room.promote_to_todo` | domain_action | `ChatRoomPromoteTodoRequest` / `ChatRoomPromoteTodoResult` | Explicit promotion only. Routes to the To-Do owner with source lineage. Never mutates the thread To-Do list directly. |
| `cmd.chat_room.promote_to_goal` | domain_action | `ChatRoomPromoteGoalRequest` / `ChatRoomPromoteGoalResult` | Explicit promotion only. Routes to the Goal owner with source lineage and its approval rules. Never edits Goal text directly. |
| `cmd.chat_room.end` | domain_action | `ChatRoomEndRequest` / `ChatRoomEndResult` | Ends a running, waiting, or paused room: no further rounds or messages, and the run settles `completed`, never `cancelled`. Promotion of existing messages stays allowed. Distinct from `cmd.collaboration.cancel`. |
| `cmd.chat.crew_auto.set` | domain_action | `CrewAutoSetRequest` / `CrewAutoSetResult` app sibling | Exact variant distinguishes a Project configuration commit, an app-thread configuration commit, and a nullable thread-override check. Configuration commits rules/team/activation in one owner transaction; a check changes only override. No Project guess, partial save, uncommitted configuration or authority widening; missing saved configuration returns configuration_required. |
| `cmd.chat.crew_auto.open_config` | shell_view | `CrewAutoConfigRoute` / `RouteResult` | Opens the Crew Auto configuration modal. Route success is not enablement; the check state changes only through `cmd.chat.crew_auto.set`. |

Source surfaces for the ten original `cmd.collaboration.*` rows are `workflow_modal`, `workflow_card`, `workflow_panel`, `activity`, and `composer`; `cmd.collaboration.reconfigure` additionally has `brainstorm_panel` for turning Grill Me on mid-run (DL-218), and `chat_room_card` and `chat_room_panel` for switching a Chat Room's `Pause between rounds` while it runs (CWR-044, DL-231); `cmd.collaboration.research_lead` is raised from `workflow_card`, `workflow_panel` and `wonderer_workspace` (DL-218). `cmd.brainstorm.*` surfaces are `brainstorm_card` and `brainstorm_panel`, and `cmd.brainstorm.research_lead` also `wonderer_workspace`, the Wonderer workspace surface the central catalog registers (CWR-031; Plans/UI_Command_Catalog.md UCC-169, UCC-171); `cmd.review.*` surfaces are `review_card` and `review_panel`, with the catalog-owned `message_chrome` origin additionally allowed only for the `taught_rule_check` variant of `cmd.review.send_findings_to_agent` (UCC-172); its `review_findings` variant keeps the Review-only origins; `cmd.chat_room.*` surfaces are `chat_room_card` and `chat_room_panel`; `cmd.chat.crew_auto.set` surfaces are `multi_agent_menu` and `crew_auto_modal`; `cmd.chat.crew_auto.open_config` surfaces are `multi_agent_menu`, `workflow_modal` and `crew_auto_receipt` (CWR-038).

`cmd.chat.plan.build_with_crew`, owned by `Plans/Assistant_Plan_Runtime.md`, is produced by the Crew sheet in Build With Crew mode and never decomposes into `cmd.collaboration.start`. The revisions to `open`, `reconfigure`, `message`, `export`, `synthesize_plan` and `send_findings_to_agent` above, and the rows `cmd.chat_room.end` and `cmd.brainstorm.research_lead`, are specified by CWR-031 (2026-09-27); `cmd.collaboration.research_lead`, and the alias status of `cmd.brainstorm.research_lead`, by CWR-041 (DL-218); the narrowed `cmd.chat_room.next_round` row and reconfigure's `set_pause_between_rounds` change, by CWR-044 (DL-231).

## 11. Typed requests, results, errors, and availability

Every collaborative mutation request reuses the central command and runtime envelopes and carries, as applicable, `schema_id`, `schema_version`, `command_id`, `command_instance_id`, explicit scope, `project_id` (present null for app), actual Server/Computer, `thread_id`, `object_id`, `expected_revision`, `expected_currentness_hash`, `actor_identity`, `permission_snapshot_id`, `idempotency_key`, `source_surface`, `correlation_id`, `causation_id`, and `created_at`. App/Project record editions are deliberately versioned; a null app Project is not project_not_found, while a dangling real Project still refuses.

Every collaborative mutation result carries `status`, `committed`, the revision and currentness after the mutation, receipt refs, an `observable_work` ref when the work is asynchronous, an error or reason enum when not committed, and `replay_of` when the result is an idempotent replay. A UI acknowledgement is never domain success, and a rendered card is never proof that a run was admitted.

The typed error enumeration for this owner is `invalid_request`, `project_not_found`, `thread_not_found`, `collaboration_not_found`, `collaboration_run_not_found`, `participant_not_found`, `stale_definition_revision`, `stale_currentness`, `configuration_required`, `configuration_not_committed`, `duplicate_id_conflict`, `command_not_registered`, `permission_denied`, `permission_ceiling_exceeded`, `model_unavailable`, `persona_unavailable`, `account_unavailable`, `substitution_not_permitted`, `concurrency_ceiling_exceeded`, `target_pack_stale`, `target_hash_mismatch`, `question_limit_reached`, `provisioning_approval_required`, `read_only_violation`, `destination_generation_stale`, `destination_target_ended`, `run_state_invalid`, `lead_admission_closed`, `owner_unavailable`, or `cancelled`. A failure remains a failure: it never advances run state, never emits a success-shaped receipt, and never produces a card that implies work occurred.

Availability payloads name the exact missing prerequisite — central catalog registration, Event Authority registration, native handler, storage binding, provider or model availability, permission decision, or production wiring row — rather than reporting a generic disabled state. `target_hash_mismatch` and `target_pack_stale` are always distinguishable so the Review surface can offer finish-stale, restart, or new-review without guessing.

## 12. Records, schemas, and data shapes

This document is the semantic owner of the following record families. Physical key encoding, seglog and index behavior, encryption, retention, and transaction implementation remain owned by `Plans/storage-plan.md` and the shared contracts.

| Schema ID | Record | Ownership note |
|---|---|---|
| `pm.collaboration.definition.v1` | `CollaborativeDefinition` | Owned here. Carries `collaboration_id`, `kind`, `project_id`, `thread_id`, `name`, `purpose`, `revision`, `participant_specs`, `coordinator_spec` (typed, CWR-037), `context_policy_ref`, `tool_policy_ref`, `permission_ceiling_ref`, `concurrency`, `time_limit_seconds`, `token_limit`, `cost_limit`, `transcript_policy`, `output_policy`, `stuck_policy`, `shared_notes_policy` (Crew), `evidence_citation_rule` (Review), `moderator_style`, `mention_policy`, `stop_condition`, `summary_style` and `pause_between_rounds` (Chat Room; the last is CWR-044), `hard_constraints` and `provisioning_posture` (BrainStorm), and `grill_me_enabled` (Crew, BrainStorm and Chat Room, CWR-042); see CWR-032. |
| `pm.collaboration.participant_spec.v1` | `ParticipantSpec` | Owned here. Carries `participant_slot_id`, `role`, `requested_provider_id`, `requested_account_id`, `requested_model_id`, `requested_persona_id`, `requested_skill_ids`, `requested_tool_profile_id`, `additive_role_kind`. A Wonderer is a spec with `additive_role_kind` `wonderer` and its own requested model and Persona (CWR-028); Grill Me is never a spec (DL-218). Effective values live in the runtime assignment record with a substitution or failure reason. |
| `pm.collaboration.run.v1` | `CollaborativeRun` | Owned here. Carries `collaboration_run_id`, `collaboration_id`, `definition_revision`, `kind`, `parent_run_id`, `assistant_plan_id`, `plan_version`, `goal_id`, `state`, `participant_run_refs`, `coordinator_run_ref`, `transcript_ref`, `artifact_refs`, `usage_group_ref`, `requested_effective_snapshot_ref`, `admission_source`, `crew_auto_revision`, `stop_reason` (on a `cancelled` run only, CWR-029), `created_at`, `completed_at`. |
| `pm.collaboration.message.v1` | `CollaborationMessage` | Owned here. Carries `collaboration_message_id`, `collaboration_run_id`, `sender_kind`, `sender_id`, `recipient_ids`, `message_type`, `body_ref`, `reply_to`, `attachment_refs`, `created_at`, `sequence`. The `collaboration_message_id` of a participant's or coordinator's message is allocated when the message starts streaming, and the record is written once, when the message is complete, with its `sequence` assigned at that write (EP-129, EP-130). |
| `pm.brainstorm.question_bank.v1` | `QuestionBank` | Owned here for BrainStorm, and for Crew or Chat Room with Grill Me on. Carries `collaboration_run_id`, `kind`, `baseline_limit` (0 for Crew and Chat Room), `grill_extension`, `effective_limit`, `asked_question_ids`, `resolved_question_ids`, `duplicate_question_ids`, `research_routed_question_ids`. Legacy `brainstorm_run_id` remains compatible for BrainStorm and denotes the same bank; both keys must agree if present. QMAX-005..007 and QMAX-014..015 own charging and typed exhaustion. |
| `pm.collaboration.wonderer_pass.v1` | `WondererPass` | Owned here (CWR-041). Carries `wonderer_pass_id`, `collaboration_run_id`, `participant_slot_id`, `pass_number` (1 to 3), `requested_by` (null for the first pass, else the requesting participant or user), `seed_ref`, `artifact_ref`, `outcome` (`leads \| no_new_leads`), `lead_ids` (0 to 5), `delivered_at`. An empty delivered pass has `no_new_leads`; failures are attempt outcomes, not delivered passes. |
| `pm.collaboration.wonderer_lead.v1` | `WondererLead` | Owned here (CWR-041). Carries `lead_id`, `wonderer_pass_id`, `collaboration_run_id`, `angle`, `claim`, `tether`, `source_refs` (at least one search result URL or transcript message ref), `disposition` (`explore \| use \| set_aside`, or null while undecided), `disposition_reason`, `disposed_by`, `lead_status` (`hypothesis \| substantiated \| set_aside`), `evidence_refs`, `set_aside_reason`. |
| `pm.brainstorm.proposal.v1` | `BrainstormProposal` | Owned here. Carries `proposal_id`, `participant_id`, `approach`, `assumptions`, `benefits`, `costs`, `risks`, `migrations`, `cross_system_effects`, `validation`, `rollback`, `evidence_refs`, `proposal_round`. |
| `pm.brainstorm.vote.v1` | `BrainstormVote` | Owned here. Carries `vote_id`, `proposal_id`, `participant_id`, `position`, `confidence`, `reason`, `evidence_refs`, `hard_constraint_conflicts`. |
| `pm.review.target_pack.v1` | `ReviewTargetPack` | Owned here. Carries `review_run_id`, `target_kind`, `target_refs`, `target_hashes`, `user_constraint_refs`, `acceptance_refs`, `test_build_evidence_refs`, `frozen_at`. |
| `pm.review.finding.v1` | `ReviewFinding` | Owned here. Carries `finding_id`, `review_run_id`, `finding_key`, `category`, `severity`, `claim`, `affected_object_refs`, `evidence_refs`, `originating_reviewer_ids`, `reviewer_votes`, `disposition`, `confidence`, `dissent`, `proposed_remediation`. A finding never aggregates votes drawn from differing target hashes. |
| `pm.chat.composer_destination.v1` | `ComposerDestination` | Consumed, not owned. The Chat and storage owners own the buffer and destination record; this document owns the collaborative `destination_kind` values, the revalidation rule, and the destination edge cases. |
| `pm.research.capability_provisioning.v1` | `ResearchCapabilityProvisioningOperation` | Consumed, not owned. `Plans/Shared_Integration_Runtime.md` owns the provisioning lifecycle; this document owns when a BrainStorm run may request it and what the run must disclose. |

The closed enumerations owned here are `kind` (`crew | brainstorm | review | chat_room`), run `state` (`configuring | running | paused | waiting | blocked | completed | cancelled | failed`), `sender_kind` (`user | participant | coordinator | system`), `message_type` (`message | request | response | warning | conflict | dependency | handoff | vote | finding | pass`), `additive_role_kind` (`none | wonderer`, DL-218), Wonderer lead `disposition` (`explore | use | set_aside`) and `lead_status` (`hypothesis | substantiated | set_aside`) (CWR-041), Crew `assignment_strategy` (`manager_directed | explicit_static | adaptive`), Chat Room `turn_policy` (`moderated | round_robin | free_discussion | ask_everyone_once`), Review `target_kind` (`assistant_response | agent_run | plan | changes | artifacts | task_result`), Review `disposition` (`confirmed | rejected | duplicate | uncertain`), Review `severity` (`critical | major | minor | suggestion`), BrainStorm vote `position` (`support | oppose | abstain`), run `admission_source` (`user | crew_auto | build_with_crew | scheduled_build`), Crew `shared_notes_policy` (`shared_space | private_per_participant`), BrainStorm `provisioning_posture` (`ask_first | never_install`), definition `coordinator_spec` kind (`parent_assistant | participant_slot | dedicated_model`, CWR-037), and run `stop_reason` (`user_cancel | limit_time | limit_cost | limit_tokens`). The closed value sets of command payloads, projections and presentation are closed in the units that define them, not in this list: `CollaborationOpenRequest` `target` and `CollaborationExportRequest` `content_kind` (section 10, CWR-031), `CrewAutoSetRequest` scope (CWR-038), the completion projection's `attention_reason` (CWR-029), the participant activity projection's `state` (CWR-030) and the card densities (CWR-019).

Schema and fixture closure for these records requires a dedicated contracts schema and fixture pair registered through the central contracts process. That pair is `Plans/collaborative_workflows_contracts.schema.json` with `Plans/collaborative_workflows_contract_fixtures.json`, registered in the closed `CONTRACT_PAIRS` manifest of `scripts/pm-new-contracts-verify.py` (ATS-062, 2026-09-27). It also holds the participant disposition, the completion and participant activity projections (CWR-029, CWR-030, with `live_message_id`), the presentation-only binding of a helper message in progress that Plans/Executor_Protocol.md EP-129 defines (DL-137), which the pair names `CollaborationMessageInProgress`, the team preset (CWR-039) and the request and result of every command in section 10. It proves shape only and admits no writer, storage key, EventRecord or handler, so no writer may persist these records and no surface may claim persistence proof until the storage and Event Authority registrations close.

## 13. Events

The required semantic event names owned by this document are:

```text
collaboration.created
collaboration.started
collaboration.paused
collaboration.resumed
collaboration.cancelled
collaboration.completed
collaboration.failed
collaboration.participant_started
collaboration.participant_completed
collaboration.message_added
collaboration.artifact_added
collaboration.configuration_changed
brainstorm.proposal_added
brainstorm.vote_added
brainstorm.plan_synthesized
review.finding_added
review.finding_dispositioned
review.artifact_finalized
```

These names required central EventRecord registration and payload schema adjudication before any emission, and that registration closed for all 18 in admission merge 2 of PNC-019 (DL-2255..DL-2266, DL-2152..DL-2154, DL-2371..DL-2373). Registry membership supplies no producer adoption or native-installation proof, so emission stays disabled until each edition's producer is adopted: the application editions keep `requires_owner_adoption`, native execution stays NOT_RUN, and no surface may treat a rendered state change as an emitted event. Event envelopes carry project, thread, collaboration, run, and participant identity where applicable, definition revision, actor, correlation and causation IDs, idempotency key, currentness, and redacted source refs. A failed or replayed command emits no duplicate event.

`collaboration.failed` is the recorded ending of a run that fails, with its reason, beside `collaboration.completed` and `collaboration.cancelled` (DL-091, 2026-09-25); `failed` is already a closed run state (section 2.1). DL-090 and DL-091 select all 18 names above for registration, each through its own Storage admission landing, one family per landing, and DL-092, superseded in part by DL-292, keeps their recorded history as long as the run's chat exists, in an application chat as in a Project chat. Each name's contract is in the Collaborative Event Authority Addendum at the end of this document: CWR-105 for the shared rules and CWR-106 to CWR-123, one per name, with their closed payloads (`Plans/Contracts_V0.md` CV-460 to CV-478), persistence (`Plans/storage-plan.md` SP-460 to SP-478) and oracles (`Plans/Automated_Testing_System.md` ATS-230 to ATS-248). They are registered at family revision 1.0.0 in `Plans/event_family_registry.json` (admission merge 2 of PNC-019, DL-2255..DL-2266, DL-2152..DL-2154, DL-2371..DL-2373); registry membership supplies no producer adoption or native-installation proof, and the rule above stays in force for each name until its producer is adopted.

The participant activity projection (CWR-030) is derived on read from these events, the run and attempt records, `tool.execution_*` events and the assistant-turn presentation stream of EP-128; it adds no event name and is never emitted (2026-09-27). A message in progress (CWR-040, EP-129) adds no event name either: `collaboration.message_added` is emitted once for a participant's or coordinator's message, when it is written, and never for a streamed frame or for a message in progress that is never written (EP-130, EP-131, DL-137).

## 14. Settings boundary

Settings stores ordinary defaults at their exact inventory-admitted Everywhere/Computer/Project levels and renders the manager; app reads omit Project. This owner stores committed definitions/runs/frozen rosters. Settings never stores transcripts, assignments, findings, votes or question banks; this owner is never a second default-value writer.

Settings provides a **Multi-Agent Workflows** manager with `Crew`, `BrainStorm`, `Review`, and `Chat Room` tabs. The default keys it owns are `assistant.multi_agent.crew.participant_count` (3), `assistant.multi_agent.crew.coordinator` (`parent_assistant`, for a crew without a saved list; a saved crew says itself who leads, or that nobody does, CWR-037), `assistant.multi_agent.crew.assignment_strategy` (`manager_directed`), `assistant.multi_agent.crew.parallelism` (3), `assistant.multi_agent.crew.auto_enabled` (true), `assistant.multi_agent.crew.auto_complexity` (`high`), `assistant.multi_agent.crew.auto_max_members` (4), `assistant.multi_agent.brainstorm.core_participants` (4), `assistant.multi_agent.brainstorm.question_limit` (20), `assistant.multi_agent.grill_me.question_extension` (25), `assistant.multi_agent.brainstorm.external_research` (`maximum`), `assistant.multi_agent.brainstorm.independent_proposals` (true), `assistant.multi_agent.brainstorm.debate_rounds` (2), `assistant.multi_agent.brainstorm.voting` (`evidence_weighted`), `assistant.multi_agent.brainstorm.preserve_dissent` (true), `assistant.multi_agent.review.strategy` (`multi_pass`), `assistant.multi_agent.review.reviewer_count` (3), `assistant.multi_agent.review.blind_initial_pass` (true), `assistant.multi_agent.review.peer_corroboration` (true), `assistant.multi_agent.review.preserve_dissent` (true), `assistant.multi_agent.review.auto_repair` (false, locked off for this feature), `assistant.multi_agent.chat_room.participant_count` (4), `assistant.multi_agent.chat_room.turn_policy` (`moderated`), `assistant.multi_agent.chat_room.max_rounds` (5), and `assistant.multi_agent.chat_room.pause_between_rounds` (false). The Chat Room sheet's `Pause between rounds` check opens from that last default, and `Save as default` keeps it beside the room's turn policy and rounds (CWR-044, DL-231). The Deep Plan Grill Me toggle uses `assistant.chat.deep_plan.grill_me_default` (false). The Grill Me extension is also the whole question maximum of a Crew or a Chat Room with Grill Me on (section 9.3, DL-218). A chat's `crew_auto_override` belongs to chat thread metadata, not the project Settings value (DL-138).

These keys require Settings inventory census and registration through `Plans/Settings_System.md` and `Plans/settings_inventory.json`; they are named here to fix the ownership boundary, not to claim registration. A default read at modal-open time is a snapshot: changing a Settings default afterward never retroactively alters a committed definition or a running run. The effective roster frozen at start is the run's truth, and the panel shows it even after Settings change.

ContractRef: ContractName:Plans/Settings_System.md

## 15. Recovery, restart, and negative paths

A collaborative run is durable. Closing the client, switching threads, switching projects, reloading, or crashing does not cancel a run, does not lose participant transcripts, and does not silently restart a protocol round.

On restart the runtime rehydrates the `CollaborativeRun`, its frozen effective roster, every `CollaborationMessage`, and any produced artifacts from durable records rather than from conversation context. A participant whose attempt was in flight when the process stopped is reported by its executing owner; the runtime then records exactly one terminal result for that attempt. Replay of an already-recorded participant completion is idempotent on the attempt identity.

Negative paths that must behave exactly as stated:

- **A participant fails.** The run continues where the protocol permits it and records the failure against that participant. A failed participant never silently disappears from the roster and never has its output fabricated. Where a protocol requires that participant (a Review pass whose reviewer never produced findings, a BrainStorm proposal round with one proposer), the run reports a degraded result naming the missing participant rather than presenting a complete-looking consensus.
- **Requested identity is unavailable.** The requested model, account, or Persona is recorded, the effective one is recorded, and the difference is visible on the participant row and in the panel. There is no silent substitution. Where no acceptable substitute exists the participant is disabled with its reason rather than being run on an arbitrary model. Before Start, a chosen model that is unavailable blocks Start until the user replaces it (CWR-034, DL-121, 2026-09-27).
- **A permission is denied mid-run.** The affected participant stops, the denial reason is surfaced, and the rest of the run continues if the protocol allows. A participant never self-approves and never escalates its own ceiling.
- **The user Stops.** Manual Stop, Pause, and Cancel outrank every automatic continuation, Crew Auto included, under the precedence in `Plans/Scheduling_and_Quota_Resume.md` §1. A stopped run does not resume on a quota reset or a window opening.
- **Quota is exhausted mid-run.** The run enters the shared quota wait owned by `Plans/Scheduling_and_Quota_Resume.md`. Transcripts and the frozen roster are preserved; the run is not restarted from the beginning when it resumes.
- **The composer destination target disappears.** A destination pointing at a cancelled run or a removed participant is cleared with a visible reason, and the composer returns to the ordinary thread destination rather than sending into nothing.
- **A Review target changes.** Mixed target versions cannot form one consensus. A pass run against a different frozen target pack is excluded from corroboration and reported as such.

ContractRef: ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

## 16. Provider boundary and control

Puppet Master owns the canonical collaborative state across direct, SDK, CLI, and server providers. A provider adapter may translate a Puppet Master participant request into a provider request and a provider event into a normalized Puppet Master event. Translation never transfers authority.

Provider-native multi-agent, sub-session, or team constructs are not the canonical run. Where a provider exposes one, it is disabled, redirected into the canonical run, or marked noncanonical, and its state is never read back as Puppet Master truth. Participant tools, MCP servers, skills, permissions, and artifacts remain owned by `Plans/Tools.md`, `Plans/MCP_Integration.md`, `Plans/Skills_System.md`, `Plans/Permissions_System.md`, and the artifact owners respectively.

Where an adapter genuinely cannot express a required capability — no per-participant model selection, no isolated context, no tool restriction — the constraint is **disclosed** on the participant row and in the configuration modal. It is never hidden and never described as full control. A workflow kind that cannot run faithfully on a given adapter is unavailable there with its reason, rather than degraded silently.

Temporary research capability provisioning — isolated MCP servers, packages, or tools granted for a BrainStorm or research participant — is requested through `Plans/MCP_Integration.md` and `Plans/Tools.md`, is permission-gated, is scoped to the run, and is torn down when the run ends. There is no workflow-local MCP or tool registry.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/MCP_Integration.md, ContractName:Plans/Tools.md

## 17. Migration and supersession

These prior models are superseded and require migration.

**BrainStorm as a hidden routed overlay.** Prior BrainStorm behavior had no coherent configuration, card, or panel. Migration converts any retained BrainStorm state into a `CollaborativeRun` of kind `brainstorm` with a synthesized definition, records the participants that can be recovered, and marks the remainder as unrecoverable in the migration receipt. It never fabricates a proposal, a vote, or a dissent record that was not stored.

**Retirement of Multi-Pass Review.** That retirement is reversed. Multi-Pass Review is restored as a user-facing capability with 1–8 reviewers and a default of 3. Legacy fixed "Pass 1 / Pass 2 / Pass 3" structures migrate to a `review` run with three reviewer participants and a recorded note that the pass identities were positional rather than configured. The old fixed three-pass system is not preserved as an alternate code path.

**Crew as an On/Off switch.** That model is retired. A legacy Crew boolean migrates to a `crew` definition with the default participant count, coordinator, assignment strategy, and parallelism drawn from Settings at migration time, and `auto_enabled` set to the legacy boolean's value. Enabling Crew Auto still requires a committed configuration before a run may start. The redesign concept's per-chat "Allow Crews in this chat" switch is not adopted: the only per-chat Crew control is the chat's Crew Auto check, an override of the project value (section 5.3, CWR-004, DL-120, 2026-09-27).

**Grill Me as a participant.** Grill Me is no longer a participant slot (DL-218). MIG-021 converts stored definitions for future runs and terminal runs (`completed`, `cancelled` or `failed`) whose specs carry `additive_role_kind` `grill_me` to `grill_me_enabled` true, removing that spec from the converted roster. A run still in progress finishes under its recorded roster or quarantines; migration never swaps its active voters, quorum or confirmation gate. Messages that participant wrote retain their attribution, its Usage stays attributed, prior answers are not asked again, and ordinary historical votes stay as recorded. The legacy reader is confined to that retained history or in-progress run; it never admits a new Grill Me participant.

Migration receipts record converted runs, unrecoverable state, synthesized defaults, and residual risk. A run whose thread or Project edge cannot validate quarantines rather than being attached to a guess.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## 18. Verification

Structural tests validate every record schema and fixture, the closed four-value kind enum, the participant requested-versus-effective fields, the frozen-roster invariant, and the absence of four parallel stores — one shared code path and one shared contract must be provably reused by all four kinds.

Behavioral tests must prove that each kind opens its configuration modal populated from Settings defaults; that a changed Settings default does not retroactively alter a committed definition or a running run; that per-participant model and Persona selection applies and that repeated model choices are permitted; that clicking a participant opens that participant's own transcript; that a card expands inline and opens the same run in its run view, the document docked in the editor pane (CWR-020); that `Message` targets the ordinary composer with visibly changed chrome naming the destination; and that the target ribbon and participant transcripts survive a restart.

Protocol tests must prove that Crew Auto cannot start without a committed configuration and cannot widen authority; that ordinary Chat Room discussion creates no To-Do, Plan, or Goal without an explicit promotion; that a Chat Room's rounds advance with no click unless `Pause between rounds` is on, and that it then waits after every round (CWR-044); that Review initial passes are concurrent, blind, and run against one frozen target pack, that mixed target versions cannot form one consensus, and that Review never auto-repairs; that BrainStorm runs independent proposals before debate, is read-only against the target project, preserves dissent, and outputs exactly one Deep Plan document; and that Grill Me raises the effective question maximum from the base of 20 by the configured extension of 25 to 45 without per-agent duplicate inflation. They must also prove that Grill Me adds no participant, puts its questions only to the user and lets nothing act before Confirm; and that a Wonderer pass is withheld until every blind proposal is in, every lead carries a tether and a source, the Wonderer never votes, and synthesis never starts with an undecided lead (DL-218).

Negative tests must prove that a failed participant produces a degraded, named result rather than a fabricated one; that an unavailable requested identity is disclosed rather than substituted; that a participant cannot self-approve; that a manual Stop defeats every automatic continuation; and that a provider-native multi-agent construct is never read back as canonical state.

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Progression_Gates.md

## 19. Plan Units

### CWR-001 - One Collaborative Runtime With Four Protocols

```yaml
plan_unit_id: CWR-001
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Puppet Master has exactly four user-invocable collaborative workflow kinds, closed as crew, brainstorm,
  review, and chat_room. They are one runtime with four protocols, not four products. Every kind reuses
  the same participant assignment, transcript, artifact, card, panel, Activity, Usage, recovery, and
  composer-target infrastructure. A kind-specific protocol may add fields and actions but may not fork
  core storage, core lifecycle, or core identity, and four independent agent or session stores are
  forbidden. Collaboration is the durable configuration identity, CollaborativeRun is one execution of it,
  Participant is one configured slot, and CollaborationMessage is one durable transcript entry. All four
  existing kinds admit real app thread/Computer scope under CWR-045 while preserving their protocols and
  actual source/target requirements; no new kind or separate app runtime is added.
gui_related: true
gui_classification_reason: The shared card, panel, participant row, and Activity domain are rendered identically for all four kinds.
depends_on: []
unblocks: [CWR-002, CWR-003]
acceptance_criteria:
  - One shared code path and contract is provably reused by all four kinds.
  - No kind maintains its own agent, session, transcript, or artifact store.
  - The kind enum is closed at four values.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: four_duplicate_collaborative_runtimes
reasoning_tier: high
context_scope: collaborative_shared_runtime
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/collaboration.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:COLLAB-001"
  - "pm-assistant-implementation-2026-09-02-recovered:07_DRY_OWNERSHIP_MAP.md#5"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "crew | brainstorm | review | chat_room"
  - "CollaborativeRun"
negative_constraints:
  - Do not fork core storage or lifecycle per kind.
  - Do not add a fifth workflow kind without owner adjudication.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-002 - Configuration Modal, Settings Defaults, And Frozen Effective Roster

```yaml
plan_unit_id: CWR-002
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Every invocation opens its kind-specific configuration modal populated from Settings defaults, and each
  participant slot supports selectable model and Persona with repeated choices allowed. The default read
  at modal-open time is a snapshot: changing a Settings default afterwards never retroactively alters a
  committed definition or a running run. Starting a run freezes the effective roster, which becomes the
  run's truth and remains visible in the panel even after Settings change. Requested and effective model,
  account, and Persona are both recorded and the difference is disclosed on the participant row; there is
  no silent substitution, and where no acceptable substitute exists the participant is disabled with its
  reason. No-project model defaults use the Everywhere list; other defaults use their declared Settings
  resolver and retain frozen participant/account/Persona snapshots; a library choice is not destination-
  host installation or authentication. New Review rows start on Checking finished work, Crew rows on
  Everyday building, and other rows on Everyday model, resolving the current named row and its depth
  through Models §2. A Persona never supplies a model. The default Crew stores its Personas in order and which
  of them is the lead, if any (MS-097);
  per-invocation sheet choices may override model/depth without creating persistent helper settings. An
  agent-spawned helper may use any parent-selected allowed/runnable model and effort within existing
  ceilings, otherwise the normal defaults.
gui_related: true
gui_classification_reason: This unit defines the modal, its participant rows, and the requested-versus-effective disclosure.
depends_on: [CWR-001]
unblocks: [CWR-004, CWR-005, CWR-006, CWR-007]
acceptance_criteria:
  - Each kind opens its modal populated from Settings defaults.
  - A later Settings change does not alter a committed definition or a running run.
  - Requested versus effective identity is visible wherever it differs.
  - Repeated model choices across participants are permitted.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: silent_model_substitution_or_retroactive_default
reasoning_tier: high
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Settings_System.md
  - Plans/Models_System.md
  - Plans/Personas.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:COLLAB-002"
  - "pm-assistant-implementation-2026-09-02-recovered:04_GUI_IMPACTS.md#11"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "requested"
  - "effective"
  - "frozen effective roster"
negative_constraints:
  - Do not substitute a model, account, or Persona silently.
  - Do not let a Settings change mutate a running run.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-003 - Cards, Panels, Participant Transcripts, And Visibly Targeted Composer

```yaml
plan_unit_id: CWR-003
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Each run renders one transcript card that expands inline for recent transcript and details and pops out
  to a full panel showing the same run. Every participant is clickable and opens that participant's own
  transcript. Activity gains per-thread BrainStorm, Review, and Chat Room domains alongside Goal, Todo,
  Subagents, Crew, Changes, and Artifacts, preserving compact-before-clip behavior. Message targets the
  ordinary composer rather than a separate input: composer chrome visibly changes and names the
  destination, and a destination pointing at a cancelled run or removed participant is cleared with a
  visible reason and returns the composer to the ordinary thread destination. The target ribbon and
  participant transcripts survive a restart. App run/participant/composer routes bind the actual thread
  and scope independently from selected Project focus and retain the same tab, Activity and
  no-duplicate-control rules.
gui_related: true
gui_classification_reason: This is the complete rendering and targeting contract for collaborative surfaces.
depends_on: [CWR-001]
unblocks: []
acceptance_criteria:
  - A card expands inline and pops out to a panel showing the same run.
  - Clicking a participant opens that participant's transcript.
  - The composer visibly names its destination and clears it when the target disappears.
  - Ribbon and participant transcripts survive a restart.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
  - >-
    provenance: gap; gap_note: no verifier tests restart survival of the target ribbon and participant
    transcripts (this unit's fourth criterion), or the per-thread Activity domains it states.
risk_class: separate_workflow_input_or_invisible_destination
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/collaboration.js (5.6 Pro prototype; behaviour reference only)"
  - "pm-assistant-implementation-2026-09-02-recovered:COLLAB-003"
  - "pm-assistant-implementation-2026-09-02-recovered:04_GUI_IMPACTS.md#12"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Message"
  - "Open Activity"
negative_constraints:
  - Do not add a second composer for workflow messages.
  - Do not leave a destination pointing at a removed target.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-004 - Crew Configuration And Crew Auto Admission

```yaml
plan_unit_id: CWR-004
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Crew stays a configurable collaboration kind, distinct from Subagents and Orchestrator. Child Goals are retired (DL-478).
  Coordinator-authored assignments use expected outputs/dependencies and frozen model/Persona/tool/context
  ceilings. Project Crew Auto retains its saved Project configuration and thread override; app Crew Auto
  uses CWR-045's saved thread-bound revision-1 configuration initialized once from Everywhere/Computer
  defaults. The existing pure evaluator and nullable override gate admission in both contexts, never
  uncommitted draft or YOLO alone. First automatic run needs no configuration confirmation sheet and
  leaves its one owner note/link. Build With Crew binds an exact Assistant Plan revision and configured
  roster in app or Project scope; schedules freeze this target rather than creating a second Crew
  configuration engine.
gui_related: true
gui_classification_reason: This defines the Crew modal, the checkable Crew Auto menu item, and the Build With Crew action.
depends_on: [CWR-002]
unblocks: []
acceptance_criteria:
  - "Project and app Crew Auto use one committed revision-1 configuration and the same deterministic evaluator."
  - "Project config stays Project-bound; app config stays thread/Computer-bound and initializes from Everywhere/Computer defaults."
  - "No uncommitted draft, roster-length cap change, implicit authority widening or first-run confirmation sheet."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: crew_auto_starts_unconfigured_or_widens_authority
reasoning_tier: high
context_scope: crew_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
  - Plans/orchestrator-subagent-integration.md
node_compile_hint:
  mode: crew_protocol_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "pm-assistant-implementation-2026-09-02-recovered:CREW-001"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#8"
  - "Plans/Decision_Log.md DL-128 (card p10, E-14; 2026-09-27 amendment)"
  - "Plans/Decision_Log.md DL-120 (card p02, E-02; 2026-09-27 amendment, per the design lead's ruling)"
  - "Design lead ruling of 2026-09-27 on the owner's behalf, relayed in the G1 follow-up task (not verifiable from inside this repository)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "revision 1"
  - "Crew Auto"
  - "Build With Crew"
negative_constraints:
  - Do not model Crew as an On/Off switch.
  - Do not add a per-chat Crew switch beside the chat's Crew Auto check.
  - Do not let Crew Auto start from an uncommitted sheet draft or from anything but the stored Crew Auto configuration.
  - Do not model Crew as child-goal orchestration.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-005 - Chat Room Interaction And Explicit Promotion Only

```yaml
plan_unit_id: CWR-005
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Chat Room supports room and moderator configuration, turn policy, maximum rounds, mentions, replies, user intervention through the ordinary composer, tool and context assignment, stop, and synthesis. Ordinary room discussion creates no To-Do, no Plan, and no Goal. State leaves the room only through an explicit promotion command -- promote to Plan, promote to To-Do, or promote to Goal -- each of which routes through the owning runtime under that owner's ordinary authority rules rather than writing directly.
gui_related: true
gui_classification_reason: This defines the Chat Room modal, the room surface, and its explicit promotion actions.
depends_on: [CWR-002]
unblocks: []
acceptance_criteria:
  - Ordinary discussion creates no To-Do, Plan, or Goal.
  - Each promotion is an explicit user action routed through the owning runtime.
  - User messages reach the room through the ordinary composer.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: implicit_promotion_from_room_discussion
reasoning_tier: standard
context_scope: chat_room_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/ToDo_Runtime.md
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: chat_room_protocol_contract
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:ROOM-001
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#9
preserved_exact_tokens:
  - "Chat Room"
  - "promotion"
negative_constraints:
  - Do not create a To-Do, Plan, or Goal from ordinary room discussion.
  - Do not let a promotion bypass the owning runtime's authority rules.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-006 - Review Restored With Fresh Context And Blind Concurrent Passes

```yaml
plan_unit_id: CWR-006
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Review is a primary mode with Single Agent and Multi-Pass strategies; the retirement of Multi-Pass Review is reversed and it is restored as a user-facing capability. Single Agent creates a fresh-context reviewer subagent with the selected model and Persona. Multi-Pass supports one to eight reviewers with a default of three, and repeated model choices are allowed. With multiple reviewers, initial reviews run concurrently and blind against the same frozen target pack. Findings are normalized and exchanged for corroboration and disagreement. With one reviewer, run one fresh independent review, skip corroboration, and report a single-pass result (PART-007..010). Mixed target versions cannot form one consensus, and a pass run against a different frozen pack is excluded from corroboration and reported as such. The final result is a Rich Text and Markdown review artifact plus a concise thread summary. Review is read-only and never automatically repairs; follow-on actions such as creating To-Dos or sending findings to the agent are explicit.
gui_related: true
gui_classification_reason: This defines the Review submenu, both modals, the reviewer count control, and the review artifact surface.
depends_on: [CWR-002]
unblocks: []
acceptance_criteria:
  - Multi-Pass Review is available with 1-8 reviewers defaulting to 3 and repeated models allowed.
  - With multiple reviewers, initial passes are concurrent, blind, and share one frozen target pack. With one reviewer, perform one fresh independent review with no peer corroboration.
  - Mixed target versions cannot form one consensus.
  - Review performs no automatic repair.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: cross_version_review_consensus_or_auto_repair
reasoning_tier: high
context_scope: review_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Run_Modes.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: review_protocol_contract
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:REVIEW-001
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#11
preserved_exact_tokens:
  - "Single Agent"
  - "Multi-Pass Review"
  - "frozen target pack"
negative_constraints:
  - Do not merge findings across different target versions.
  - Do not let Review mutate the project.
  - Do not restore the old fixed Pass 1/2/3 system as an alternate path.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-007 - BrainStorm As Exhaustive-Plus With Coherent Configuration And One Plan Output

```yaml
plan_unit_id: CWR-007
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  BrainStorm is the third Deep Plan choice and a strict superset of Exhaustive. It is no longer a hidden
  routed overlay: it has a coherent configuration modal, transcript card, and full panel. Its base maximum
  user question count is 20, raised by the configurable Grill Me extension whose default is plus
  twenty-five, for an effective maximum of 45. It applies the strongest external research together with
  adversarial alternatives, cross-system effects, migrations, compatibility, security, performance,
  operations, rollback, and uncertainty closure. It is read-only against the target project but may use
  research tools and permission-gated temporary isolated MCP, tool, and package provisioning scoped to the
  run and torn down at its end. The protocol runs independent proposals first, then evidence-driven
  debate, targeted research, voting, dissent preservation, and synthesis, and its final output is exactly
  one Deep Plan document whose identity is owned by the Assistant Plan Runtime. For app Deep Plan the
  read-only target is the actual admitted task/source set and Computer roots, not a fictional target
  Project. BrainStorm uses the same app Assistant Plan and scoped ledger/bundle under APR-073/074.
gui_related: true
gui_classification_reason: This defines the BrainStorm modal, the effective question maximum display, the card, and the panel.
depends_on: [CWR-002]
unblocks: [CWR-008]
acceptance_criteria:
  - BrainStorm exposes a configuration modal, card, and panel.
  - The effective question maximum shows the baseline plus any Grill extension.
  - The run is read-only against the target project.
  - Independent proposals precede debate and dissent is preserved.
  - The run outputs exactly one Deep Plan document.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; no repository-level collaboration verifier exists yet)
risk_class: hidden_brainstorm_overlay_or_target_mutation
reasoning_tier: high
context_scope: brainstorm_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: brainstorm_protocol_contract
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:BS-001"
  - "pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#10"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "BrainStorm"
  - "Exhaustive"
  - "15"
negative_constraints:
  - Do not route BrainStorm as a hidden overlay without configuration, card, or panel.
  - Do not mutate the target project from a BrainStorm run.
  - Do not emit more than one Deep Plan document per run.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-008 - Wonderer Participant And Grill Me Switch

```yaml
plan_unit_id: CWR-008
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Wonderer is a built-in Persona plus a reusable methodology Skill, explicitly not a Hermes profile subsystem; its Persona identity is owned by Personas and its Skill materialization by Skills System, while this document owns its participant-role semantics. Wonderer explores adjacent domains and overlooked possibilities and its leads remain hypotheses until researched. In a Crew, BrainStorm or Chat Room it runs alongside the run and feeds its leads to the agents, who decide each one; it never votes, argues or sends its own leads to research (CWR-041; amended 2026-10-16, DL-218). Grill Me is additive, uses a shared question frontier that avoids duplicates, researches answerable facts rather than asking the user for them, and raises the workflow question allowance without per-agent duplicate inflation. It is a switch on the run and never a participant: the participant that already talks to the user grills the user, and nothing acts on the answers until the user confirms (CWR-042; amended 2026-10-16, DL-218). Both are additive options in BrainStorm, Crew, and Chat Room; the Deep Plan submenu carries a persistent Grill Me check option; and PRD Builder and Planning Wizard start flows offer BSD, Wonderer, and Grill Me, with when and in what order each runs owned by those two documents (amended 2026-10-16, DL-218).
gui_related: true
gui_classification_reason: Wonderer adds a row; Grill Me is a switch in the workflow sheets and a persistent Deep Plan check.
depends_on: [CWR-007]
unblocks: []
acceptance_criteria:
  - Wonderer exists as both a Persona and a reusable Skill and is not a profile subsystem.
  - In a Crew, BrainStorm or Chat Room the agents record a disposition for every Wonderer lead, and the Wonderer never votes or argues.
  - Grill Me adds no participant and grills only the user.
  - Grill Me raises the effective question maximum without duplicate-per-agent inflation.
  - Both appear as additive options in BrainStorm, Crew, and Chat Room.
  - PRD Builder and Planning Wizard start flows offer BSD, Wonderer, and Grill Me.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/wonderer-grill-verify.mjs" (5.6 Pro concept behaviour check; the Wonderer participant role, its never-voting rule and the Grill Me switch)
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; the BrainStorm 20 + Grill Me 25 = 45 maximum and the one run-wide question bank, so no per-agent inflation)
  - >-
    provenance: gap; gap_note: no verifier tests the Wonderer Persona and Skill identity and its non-profile-subsystem
    boundary, or the PRD Builder and Planning Wizard start flows naming BSD, Wonderer and Grill Me; the additive option
    rows in the three sheets are tested by wonderer-grill-verify.mjs --browser (B1 to B1d).
risk_class: duplicate_question_inflation_or_persona_skill_conflation
reasoning_tier: standard
context_scope: wonderer_and_grill_me_roles
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Personas.md
  - Plans/Skills_System.md
  - Plans/PRD_Builder.md
  - Plans/Planning_Wizard.md
node_compile_hint:
  mode: additive_workflow_options
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:WGM-001
  - pm-assistant-implementation-2026-09-02-recovered:01_IMPLEMENTATION_SPEC.md#12
  - "Plans/Decision_Log.md DL-218 (/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md)"
preserved_exact_tokens:
  - "Wonderer"
  - "Grill Me"
negative_constraints:
  - Do not implement Wonderer as a Hermes profile subsystem.
  - Do not let Grill Me inflate the question count per agent.
  - Do not let the Wonderer vote, argue or send its own leads to research.
  - Do not make Grill Me a participant or put the user's decisions to other agents.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-009 - Collaborative Recovery And Honest Degraded Results

```yaml
plan_unit_id: CWR-009
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  A collaborative run is durable: closing the client, switching threads or projects, reloading, or
  crashing neither cancels the run nor loses participant transcripts nor silently restarts a protocol
  round. On restart the runtime rehydrates the run, its frozen roster, every message, and produced
  artifacts from durable records rather than conversation context, records exactly one terminal result for
  an in-flight attempt, and treats replay as idempotent on attempt identity. A failed participant is
  recorded, never silently dropped and never given fabricated output; where a protocol requires that
  participant the run reports a degraded result naming what is missing rather than presenting a
  complete-looking consensus. A denied permission stops only the affected participant, which can never
  self-approve or escalate its own ceiling. A quota-exhausted run enters the shared quota wait with
  transcripts and roster preserved and is not restarted from the beginning. The app Server owns
  persistence and recovery; owner outage is not migration or completion. Scope/permission/root/Stop
  revalidation precedes any restarted participant, and conversion uses CWR-045 safe fencing.
gui_related: true
gui_classification_reason: Degraded results and failed participants must be visible in the card, panel, and Activity rather than hidden.
depends_on: [CWR-001]
unblocks: []
acceptance_criteria:
  - A restart rehydrates the run, roster, transcripts, and artifacts from durable records.
  - A failed participant produces a named degraded result, never a fabricated one.
  - A denied permission stops only that participant and no participant self-approves.
  - A quota wait preserves transcripts and does not restart the run.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; a helper that fails mid-stream stops streaming and its lane says it did not finish)
  - >-
    provenance: gap; gap_note: no verifier tests restart rehydration of the run, roster, transcripts and artifacts from
    durable records, a denied permission stopping only the affected participant, or the quota wait that preserves
    transcripts without restarting the run.
risk_class: fabricated_participant_output_or_lost_transcript
reasoning_tier: high
context_scope: collaborative_recovery
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/storage-plan.md
  - Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: collaborative_recovery_contract
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:COLLAB-004"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#13"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "degraded"
  - "frozen effective roster"
negative_constraints:
  - Do not fabricate output for a failed participant.
  - Do not restart a quota-paused run from the beginning.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-010 - Provider Boundary And Disclosed Adapter Constraints

```yaml
plan_unit_id: CWR-010
unit_type: constraint
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Puppet Master owns canonical collaborative state across direct, SDK, CLI, and server providers. An
  adapter may translate a participant request into a provider request and a provider event into a
  normalized Puppet Master event; translation never transfers authority. Provider-native multi-agent,
  sub-session, or team constructs are not the canonical run: they are disabled, redirected into the
  canonical run, or marked noncanonical, and their state is never read back as Puppet Master truth. Where
  an adapter genuinely cannot express a required capability the constraint is disclosed on the participant
  row and in the configuration modal and is never described as full control; a kind that cannot run
  faithfully on an adapter is unavailable there with its reason rather than silently degraded. Temporary
  research capability provisioning is requested through MCP Integration and Tools, is permission-gated, is
  scoped to the run, and is torn down at its end; there is no workflow-local MCP or tool registry. App
  participants bind their actual Computer and nullable Project context; capability refusal stays truthful,
  with no provider-native state move or hidden substitute runtime.
gui_related: true
gui_classification_reason: Adapter constraints must be visible in the modal and on participant rows.
depends_on: [CWR-002]
unblocks: []
acceptance_criteria:
  - Provider-native multi-agent state is never read back as canonical.
  - A constrained adapter is disclosed as constrained on the participant row and in the modal.
  - Temporary provisioning is permission-gated, run-scoped, and torn down.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - >-
    provenance: gap; gap_note: no verifier tests provider-native state never being read back as canonical, a constrained
    adapter disclosed on the participant row and in the configuration modal, or temporary research provisioning being
    permission-gated, run-scoped and torn down at the run's end.
risk_class: provider_native_collaborative_authority_or_hidden_constraint
reasoning_tier: high
context_scope: collaborative_provider_boundary
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/CLI_Bridged_Providers.md
  - Plans/Provider_OpenCode.md
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: collaborative_provider_boundary
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:PROV-001"
  - "pm-assistant-implementation-2026-09-02-recovered:09_PROVIDER_CONTROL_AND_CAPABILITY_MATRIX.md"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "noncanonical"
  - "disclosed"
negative_constraints:
  - Do not read provider-native multi-agent state back as canonical truth.
  - Do not claim full control for a constrained adapter.
  - Do not create a workflow-local MCP or tool registry.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-011 - Collaborative Migration And Retired Model Supersession

```yaml
plan_unit_id: CWR-011
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Three prior models are superseded. BrainStorm as a hidden routed overlay migrates into a brainstorm
  CollaborativeRun with a synthesized definition and recoverable participants, marking the remainder
  unrecoverable in the receipt and fabricating no proposal, vote, or dissent. The retirement of Multi-Pass
  Review is reversed: legacy fixed Pass 1/2/3 structures migrate to a review run with three reviewer
  participants and a recorded note that the pass identities were positional rather than configured, and
  the old fixed three-pass system is not preserved as an alternate code path. Crew as an On/Off switch is
  retired: a legacy boolean migrates to a crew definition with Settings-derived defaults and auto_enabled
  set to the boolean's value, and enabling Crew Auto still requires a committed configuration. Receipts
  record converted runs, unrecoverable state, synthesized defaults, and residual risk, and a run whose
  thread or Project edge cannot validate quarantines rather than being attached to a guess. App-scope
  migration/creation validates a genuine app thread/Computer edge instead of demanding a Project, and
  invalid edges quarantine. N25 creates explicit linked destination definitions/runs or a complete new
  owner rebind; no frozen run scope/roster is edited in place.
gui_related: false
gui_classification_reason: Migration is a storage and custody operation with no surface of its own.
depends_on: [CWR-001]
unblocks: []
acceptance_criteria:
  - No proposal, vote, or dissent is fabricated during migration.
  - Legacy three-pass reviews migrate to a configured review run without preserving the old code path.
  - A legacy Crew boolean becomes a definition that still requires committed configuration before Auto runs.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py
  - python3 scripts/pm-plan-index.py validate
risk_class: fabricated_collaborative_history_on_migration
reasoning_tier: standard
context_scope: collaborative_migration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: collaborative_migration
  create_worknodes: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:COLLAB-005"
  - "pm-assistant-implementation-2026-09-02-recovered:02_RUNTIME_AND_STORAGE_CONTRACTS.md#12.4"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Multi-Pass Review"
  - "auto_enabled"
negative_constraints:
  - Do not fabricate migrated collaborative history.
  - Do not keep the fixed three-pass review system as an alternate path.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

## Additive Correction v4 — Modal Transaction Boundary, Participant Outcomes, And Quorum (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` (`MODAL-001..018`,
`PART-001..024`, `WONV-003..007`) to this owner. It is additive to the v2 collaborative design:
Crew, Crew Auto, Chat Room, Single and Multi-Pass Review, BrainStorm, participant transcripts,
cards, panels, Activity entries, and the visibly targeted composer all stay as specified above.

### MODAL-001..002 — Opening a modal is not starting a run

Opening or editing any Crew, Crew Auto, BrainStorm, Review, Chat Room, BSD-workflow, or
Build-With-Crew modal creates exactly one thing: a local `WorkflowLaunchDraft`.

```text
pm.collaboration.launch_draft.v1     (composer/local UI state unless an owner already persists it)
  draft_id, kind, source_ref, configuration, target_ref, currentness, dirty
```

Before a confirmed Start or Apply there is **no** provider request, participant session, Usage
record, durable start event, workflow artifact, project mutation, permission grant, installed
package, settings write, card, or Activity entry. Instrumentation must be able to prove zero
side effects across open → configure → cancel. Showing which capabilities are available is a
preview, never an execution.

### MODAL-003..005 — Configure previews, Start commits

`cmd.collaboration.configure` validates and previews configuration only. `cmd.collaboration.start`
performs the idempotent run admission. One handler owns each semantic effect, and configure
never starts a run.

Cancel or close discards the draft and emits no domain event. It is a local view action, so no
domain cancel command is minted for a run that does not exist; unsent source text and
configuration remain available where applicable.

A **failed** Start keeps the modal values, shows the typed failure, and creates no card and no
partial participant records. Retry reuses the draft after a currentness refresh. Dispatch
failure never clears the user's configuration.

### MODAL-006..008 — Defaults and the Crew Auto checkmark

Settings defaults change only through an explicit `Save as Default` action routed through the
generic Settings transaction owner. Starting a workflow never rewrites defaults as a side
effect, and not every modal change is persisted.

Crew and Chat Room menu actions open their modal immediately, but a card or Activity entry
appears only after one run is durably admitted. Cancel leaves no transcript trace, and no
`Running` card is shown during configuration.

`Crew Auto` becomes checked only after configuration confirmation **and** a successful project
Settings commit. The menu check reflects effective stored state; cancel preserves the prior
enabled state; optimistic enabling before commit is prohibited. Since 2026-09-27 Crew Auto is on by
default for a project and a chat's check overrides it for that chat only (CWR-004, CWR-038, DL-120):
the sentence "`Crew Auto` becomes checked only after configuration confirmation **and** a successful
project Settings commit" applies to turning Crew Auto on for the project from the Crew Auto sheet, the
check shows the stored value in force for the chat, and no optimistic change is allowed for either
the project value or a chat's override.

### MODAL-009..010 — Review targets freeze at Start

Review target identity and hash freeze at Start, not when the modal opened, and currentness is
checked immediately before admission.

If the target changed while the modal was open, the user must refresh to current or explicitly
choose the identified old immutable target. There is no silent swap, and two target hashes never
form one review.

### MODAL-011..012 — Held BrainStorm requests

Selecting Deep Plan BrainStorm before submission stores the validated configuration and
destination in `ComposerBuffer`; the workflow starts only when the request is actually sent. A
thread switch or a crash restores the configuration together with the text.

A natural-language BrainStorm invocation **holds** the submitted request before provider
dispatch, opens configuration, and — on cancel — restores the request text and attachments
intact to `ComposerBuffer`. Cancel never runs the workflow with defaults.

### MODAL-013..014 — Build With Crew stays atomic

`cmd.chat.plan.build_with_crew` keeps its specialised atomic contract: `PlanRun` and `CrewRun`
commit together or neither commits. It is not replaced by a generic collaboration start followed
by a separate Plan build, and no race between two commands is introduced.

It freezes Plan version and hash at Start and refuses a Plan that changed while the modal was
open; the user reopens the modal against the new version. The sheet's title, read-only job and
in-place `stale_plan_version` refusal are specified by CWR-022, and the one-transaction admission
by CWR-023 (2026-09-27).

### MODAL-015..018 — BSD, provisioning, idempotency, and view state

Selecting BSD for PRD Builder or Planning Wizard creates no assignment and no stage binding
until the owning workflow's Start is committed. Cancel leaves no BSD Usage and no assignment, and
a configuration checkbox alone never starts an advisor call.

Temporary MCP, tool, or package provisioning requested by BrainStorm is admitted only after
workflow Start and normal permission and provisioning approval. The modal may show capability
availability; preflight never mutates host or project.

Repeated Start with the same command idempotency binding returns the original run; the same key
with changed configuration is rejected. Exactly one workflow card and run appear. Deduplication
by modal instance ID alone is insufficient.

Modal local selection, expand/collapse, hover, tab, and close use shared view-state primitives.
The command census marks them local or shared view-state reuse; no command ID is minted for a
visual toggle. The collaboration view-state census is CWR-033 (2026-09-27).

### PART-001..006 — Every slot reaches a stated outcome

Each participant slot reaches exactly one explicit terminal outcome: `completed`, `failed`,
`timed_out`, `unavailable`, `canceled`, or `explicitly_waived`. A missing callback is not
`completed`, and no card or panel implies a participant silently disappeared.

```text
pm.collaboration.participant_disposition.v1
  run_id, slot_id, required, attempt_id, outcome,
  requested_identity, effective_identity, waiver, currentness
```

Slots are declared `required` or `optional` by the workflow definition. A required slot prevents
clean completion until it is completed or explicitly waived, and a waiver identifies actor,
reason, and currentness. Optionality is a definition property, never inferred from whether a
model happened to be available.

No unavailable or failed participant is silently replaced. Replacement requires explicit
reconfiguration with requested-versus-effective disclosure, the original attempt stays in
history, and the old label is never kept while another model runs.

Retries create new attempt identities for the same slot; replacement creates a new assignment
revision. Epoch and currentness fencing rejects superseded attempts, and failed-attempt evidence
is never overwritten.

`cmd.collaboration.reconfigure` is reused or extended for retry, replacement, and explicit
waiver where the branch-current census permits. No per-workflow retry command is created unless
its semantics genuinely differ, and no duplicate retry or waive engine is built.

Usage and transcript projections retain the requested slot, every effective attempt, failures,
substitutions, waivers, and the final contribution status. Cost is never attributed to a slot
that did not run, and failed attempts are never hidden from totals or details.

### PART-007..010 — Review truth: one reviewer, partial passes, and quorum

A Multi-Pass Review configured with **one** reviewer performs one fresh independent review and
says so. It does not claim peer corroboration, agreement, quorum, or consensus, and the artifact
labels itself a single-pass result. No multi-agent agreement section is fabricated.

When fewer passes complete than were requested, the result discloses requested, completed, and
failed counts and stays attention-required until retry, reconfiguration, or an explicit
acceptance of partial review. The final artifact identifies partial coverage; it never finalises
silently as a full Multi-Pass.

Only admitted, current, completed attempts corroborate or vote. Failed, timed-out, unavailable,
canceled, stale, and waived attempts do not, so agreement counts are reproducible. Provider text
from a superseded attempt is never counted.

Finding disposition preserves unresolved disagreement. A lack of quorum is never rendered as
consensus, uncertain and disputed findings stay explicit, and the coordinator cannot manufacture
unanimity.

### PART-011..015, WONV-003..006 — BrainStorm quorum, abstention, ties

Core BrainStorm participant slots must complete or be explicitly waived before clean synthesis.
The Wonderer has a separately visible additive outcome, so core coverage and specialist coverage
stay distinguishable and the additive Wonderer never silently replaces a core role. Grill Me is a
switch, not a participant, and has no outcome of its own (DL-218).

An active **Wonderer never votes**: it abstains and is excluded from the support/oppose quorum
denominator while its passes still reach the agents. The UI shows `Abstained` without depressing
the support percentage, and abstention is never counted as opposition. The Wonderer takes no
debate turn and never argues for or against a proposal; it delivers passes and answers questions
put to it about its leads, and its passes remain part of synthesis evidence (section 9.2, DL-218).

If the user reconfigures a slot from Wonderer to an ordinary voting role, only the new role's
current attempt may vote. The earlier Wonderer attempt remains abstaining history and is never
retroactively converted into a vote.

**Grill Me** is a switch on the run, not a participant, so it has no vote; the number of questions
the user was asked never implies voting weight (section 9.3, DL-218).

A tie or weak consensus is resolved by hard constraints, evidence quality, feasibility, risk, and
explicit synthesis reasoning, and the synthesis records why an approach or hybrid won. Ties are
never broken by first response, provider order, or model prestige.

A material choice left unresolved is recorded in the Plan as a disagreement. Build is disabled
only when that choice is an explicit build blocker; non-blocking dissent stays visible.

### PART-016..020 — Crew, Chat Room, completion, and cancellation

Crew clean completion requires every required expected output to exist or be explicitly waived
with a reason, and coordinator synthesis references the delivered outputs. Participant status
alone never marks a Crew complete.

Crew coordinator failure requires explicit replacement, retry, or cancellation. Another
participant never silently becomes coordinator; the card shows `Needs attention` with the allowed
actions and coordinator identity never mutates invisibly. The allowed actions and the attention
reason come from the completion projection below, which CWR-029 extends (2026-09-27).

Chat Room may continue with available members under its policy, but a failed member produces no
fabricated messages, moderator replacement is explicit, the roster and status stay truthful, and
synthesis is never attributed to a participant that failed.

A collaborative run completes only when its kind-specific completion predicate, required
participant dispositions, output and artifact finalisation, and any pending user decision are all
resolved. A provider turn completing is insufficient, and the last message is not lifecycle
truth.

```text
pm.collaboration.completion_projection.v1
  run_id, kind, required_slots, completed_slots, failed_slots, waived_slots,
  output_status, quorum_status, attention_reason, clean_completion, allowed_actions
```

Cancel fences every participant attempt and synthesis callback. Later results may be retained as
rejected or stale evidence but cannot alter the current run; no card or status mutates after
cancel, however useful a late result appears.

### PART-021..024 — Availability, independence, and constrained providers

A model unavailable **before** Start blocks Start until the user picks a replacement in the modal;
no stand-in is offered (CWR-034, 2026-09-27).
Configuration alone never creates a failed runtime participant, and no provider attempt is
claimed to have occurred.

Review slots that repeat the same model still use independent fresh sessions and distinct attempt
IDs and are never collapsed into one participant. Independence evidence is retained, or a
constrained disclosure is shown; hidden shared context is never reused while claiming blind
passes.

Cards, Activity, and full panels expose partial, failed, and waived participant counts and
currentness with details reachable from participant rows, without flooding the main transcript.
A generic `Running` label never hides partial state.

A provider adapter that cannot guarantee fresh sessions, parallelism, or participant isolation
discloses constrained execution **before** Start and again in the final artifact, showing the
requested and effective control tier. Independent review is never certified without evidence.

### WONV-007 — Wonderer stays additive everywhere

Wonderer remains additive in BrainStorm, Crew, Chat Room, PRD Builder, and Planning Wizard and
never replaces a required core participant. Where concurrency is lower than the logical roster,
the roster runs in waves; a core role is never dropped to fit a participant cap.

## Working Notebook Collaboration Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. One notebook capability serves collaborative workflows through the existing identities and ceilings: each participant slot already owns a distinct participant identity and private working slice; the notebook `participant` scope is that private slice made durable, and `shared_slice` scope is an explicitly shared set of exact note revisions to an explicit roster/phase policy. Personal working slices and shared findings are projections over the existing `CollaborativeRun`/slot records — no new parallel agent, session, or transcript store exists, and there is no implicit all-participant visibility.

Blind-phase protection is absolute across every notebook route: during Review initial passes (7.4) and BrainStorm blind proposals (phase 2), independent reviewer notes and proposals remain inaccessible to other participants through direct read, search, exact-ID read, import, resume capsule, checkpoint selection, or shared notes; no existence metadata, counts, titles, or snippets leak. Recovery, fresh-window continuation, and shared search cannot bypass the phase boundary; coordinator access follows the protocol (normalized findings at the release point), never role-name assumption.

```yaml
plan_unit_id: CWR-012
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: Collaborative notebooks use participant and shared_slice scopes over existing CollaborativeRun and participant_slot identities. Each participant retains a distinct current identity and private working slice; sharing selects exact revisions and explicit recipients; there is no implicit all-participant visibility and no new parallel transcript/agent/session store.
gui_related: false
gui_classification_reason: Scope semantics are runtime behavior, not GUI work.
depends_on: [CWR-011, WN-005]
unblocks: [CWR-013]
acceptance_criteria:
  - Each participant and coordinator retains a distinct current identity.
  - Sharing exposes exactly the selected revisions to exactly the permitted roster/phase.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: ambient_visibility
reasoning_tier: standard
context_scope: collaborative_workflows
implementation_surfaces: [Plans/Collaborative_Workflows.md, Plans/Working_Notebook.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I06
preserved_exact_tokens: ["participant", "shared_slice", "private working slice"]
negative_constraints:
  - Do not create implicit all-participant notebook visibility.
owner_hints: [Plans/Collaborative_Workflows.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Working_Notebook.md

```yaml
plan_unit_id: CWR-013
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: "Blind-phase notebook protection is absolute: independent reviewer notes and blind BrainStorm proposals stay inaccessible to other participants until the workflow owner releases them. Recovery, fresh-window continuation, shared search, exact-ID reads, imports, resume capsules, checkpoint selection, and shared notes all enforce the phase boundary at read time; no content or existence metadata leaks, and coordinator access follows the protocol release point rather than role-name assumption."
gui_related: false
gui_classification_reason: Phase protection is runtime/permission behavior, not GUI work.
depends_on: [CWR-012, PS-140]
unblocks: []
acceptance_criteria:
  - Every route (direct read, search, import, capsule, shared notes) is checked against blind access.
  - No forbidden content or existence metadata leaks during blind phases.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - Plans/working_notebook_contract_fixtures.json
risk_class: blind_phase_breach
reasoning_tier: high
context_scope: collaborative_workflows
implementation_surfaces: [Plans/Collaborative_Workflows.md, Plans/Permissions_System.md, Plans/Working_Notebook.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I07
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A09
preserved_exact_tokens: ["blind", "release point", "existence metadata"]
negative_constraints:
  - Do not let recovery or shared search bypass the blind-phase boundary.
owner_hints: [Plans/Collaborative_Workflows.md, Plans/Permissions_System.md]
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Working_Notebook.md

## Cumulative v3 Collaboration Configuration and Semantics Specification (2026-09-07)

This section incorporates the cumulative collaboration configuration, selector primitives, and
operational invariants across Crew, Crew Auto, Chat Room, BrainStorm, and Review in accordance with
APR-021, APR-022, APR-029, APR-030, APR-051, APR-052, APR-053, APR-054, and APR-067.

### 8. Shared Collaborator Selectors and Destination Scoping (APR-029, APR-030)

- **Shared Selector Primitives:** All collaboration workflow modals (Crew, Crew Auto, Chat Room,
  BrainStorm, and Review) share the identical Model and Persona selection controls backed by the
  canonical catalogs in `Plans/Models_System.md` and `Plans/Personas.md`. Ad-hoc or diverging picker
  primitives are prohibited.
- **Explicit Destination Isolation:** Every model or persona picker activation explicitly binds to
  a precise target destination: the primary Assistant session, a specific draft participant slot
  within a collaborative roster, or an exact Settings-owned default template row at an admitted Everywhere/Computer/Project level. The picker binds that level/context explicitly and app work skips Project; a saved run roster is not a live default link.
- **Cancellation Isolation:** Closing or canceling a picker leaves all other configuration fields,
  unrelated participant assignments, and draft states completely untouched. A cancelled picker
  never triggers global state resets or silent fallback rebindings.

### 9. Choice Controls, Plain-Language Labels, and Popup Spacing (APR-051, APR-052, APR-053)

- **Shared Choice Controls (APR-051):** Remaining collaboration configuration controls (including
  strategy selectors, consensus thresholds, and execution modes) use anchored dropdown popups with
  standardized option row geometry, clear keyboard focus rings, and search filtering.
- **Plain-Language Descriptions (APR-052):** Choice controls present clear, plain-language option
  labels accompanied by concise descriptions explaining the operational trade-offs (e.g., speed,
  depth of analysis, reviewer independence, token expenditure) without exposing raw internal enum
  names or developer jargon.
- **Consistent Inset Footers (APR-053):** Configuration modal footers enforce 16 px inset padding,
  distinct upper border separation, and a standardized button hierarchy featuring a primary action
  (Start / Save) on the right and secondary actions (Cancel) adjacent with clear visual distinction.

### 10. Single Agent Review Invariant and Dynamic Roster Sizing (APR-054)

- **One-Agent Roster Invariant:** When the user selects the "Single Agent" strategy in the Review
  configuration modal, the draft reviewer roster immediately and reactively collapses to exactly one
  reviewer. Single Agent Review strategy enforces exactly one reviewer at initial draft, during row
  edits, confirmation, serialization, and runtime admission.
- **State Preservation on Toggle:** If the user toggles back from Single Agent to Multi-Pass Review,
  the previous multi-reviewer roster configuration is restored intact without requiring re-entry of
  reviewer parameters and without resurrecting deleted rows.
- **Reviewer Count and Pass Behavior:** Multi-Pass Review (§7.4) supports 1 to 8 reviewers.
  A run with one reviewer performs one fresh independent review and reports a single-pass result
  without corroboration or consensus under PART-007..010. Single Agent Review strategy
  execution renders as a single-reviewer result omitting consensus or agreement sections in transcript
  cards and Activity Detail.

### 11. Mode Entry Completeness and Read-Only Demographics (APR-021, APR-022, APR-067)

- **Authentic Mode Entry Paths:** Review must enter through the primary mode menu and its sidecars.
  BrainStorm must enter through Deep Plan sidecars. Neither mode may be bypassed or launched via
  disconnected demo hooks. Retained v2 and Additive Correction v4 contracts are fully preserved.
Read-only inspection presents findings, static analysis and code review without interactive mutation controls or misleading execution states.

```yaml
plan_unit_id: CWR-014
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Crew, Crew Auto, Chat Room, BrainStorm, and Review use shared Model and Persona selection controls
  backed by the canonical shared catalogs in Plans/Models_System.md and Plans/Personas.md. Picker
  destinations are explicitly scoped to the primary Assistant, a specific draft participant slot, or
  a default template row. Canceling a picker leaves all other configuration state and participant
  assignments intact without global mutations.
gui_related: true
gui_classification_reason: Governs collaborator selector controls and destination scoping in collaboration configuration popups.
depends_on: [CWR-011]
unblocks: [CWR-015]
acceptance_criteria:
  - All five collaboration workflows use identical Model and Persona pickers backed by shared catalogs.
  - Picker destination is explicitly bound to the intended slot or template.
  - Canceling a picker preserves all draft state without unintended rebindings.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: selector_divergence_or_unintended_rebinding
reasoning_tier: standard
context_scope: collaboration_selectors
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Models_System.md
  - Plans/Personas.md
node_compile_hint:
  mode: collaboration_selector_specification
  create_worknodes: false
source_lineage:
  - APR-029
  - APR-030
preserved_exact_tokens:
  - "shared catalogs"
  - "participant slot"
  - "destination"
negative_constraints:
  - Do not introduce diverging picker primitives across collaborative workflows.
  - Do not mutate global assistant state when canceling a participant picker.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Models_System.md, ContractName:Plans/Personas.md

```yaml
plan_unit_id: CWR-015
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Collaboration configuration popups enforce shared anchored dropdown choice controls with plain-language
  labels and option descriptions explaining trade-offs. Modal footers feature consistent 16 px inset
  padding, subtle top divider separation, and a clear button hierarchy between primary Start/Save and
  secondary Cancel actions.
gui_related: true
gui_classification_reason: Governs choice control presentation, plain-language option copy, and popup footer geometry.
depends_on: [CWR-014]
unblocks: [CWR-016]
acceptance_criteria:
  - Dropdown controls share anchored geometry, standard option rows, and keyboard navigation.
  - Option descriptions explain operational trade-offs in plain language.
  - Popups feature 16 px inset footers with distinct primary and secondary action styling.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: popup_layout_or_choice_control_inconsistency
reasoning_tier: standard
context_scope: collaboration_choice_controls
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaboration_ui_specification
  create_worknodes: false
source_lineage:
  - APR-051
  - APR-052
  - APR-053
preserved_exact_tokens:
  - "plain-language"
  - "inset footers"
  - "option descriptions"
negative_constraints:
  - Do not display raw enum identifiers as user-facing option labels.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/FinalGUISpec.md

```yaml
plan_unit_id: CWR-016
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Selecting the Single Agent strategy in the Review configuration modal immediately and reactively
  reduces the active draft reviewer roster to exactly one reviewer. Switching back to Multi-Pass restores
  the prior multi-reviewer roster without loss of choices and without resurrecting deleted rows. Single
  Agent Review strategy execution renders as a single-reviewer result omitting consensus sections,
  whereas Multi-Pass Review supports 1 to 8 reviewers. With one reviewer, it performs one fresh independent review, skips peer corroboration, and reports a single-pass result without agreement or consensus sections (PART-007..010).
gui_related: true
gui_classification_reason: Governs the reactive reviewer roster count and single-pass rendering invariant in Review configuration.
depends_on: [CWR-015]
unblocks: []
acceptance_criteria:
  - Single Agent Review immediately sets active draft reviewer roster to exactly 1.
  - Toggling back to Multi-Pass restores the multi-reviewer roster without resurrecting deleted rows.
  - Multi-Pass Review supports 1 to 8 reviewers. With one reviewer, it performs one fresh independent review and labels it a single-pass result, with no peer corroboration, agreement, or consensus.
  - Single Agent Review execution renders as a single-reviewer result omitting agreement and consensus sections.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: review_roster_count_inconsistency
reasoning_tier: high
context_scope: review_roster_invariants
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: review_roster_specification
  create_worknodes: false
source_lineage:
  - APR-054
preserved_exact_tokens:
  - "Single Agent"
  - "Multi-Pass"
  - "single-pass result"
negative_constraints:
  - Do not permit more than one active reviewer when Single Agent is selected.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/FinalGUISpec.md

```yaml
plan_unit_id: CWR-017
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Review and BrainStorm enter through their designated product mode menu and sidecar paths, preserving
  retained v2 and correction-v4 semantics without bypasses. These mode entry paths preserve read-only inspection
  of findings, static analysis and code review without interactive mutation controls or misleading execution states.
gui_related: true
gui_classification_reason: Governs mode entry and read-only inspection semantics.
depends_on: [CWR-014]
unblocks: []
acceptance_criteria:
  - Review enters via primary mode menu; BrainStorm enters via Deep Plan sidecar.
  - Retained v2 and correction-v4 semantics remain fully intact.
  - Read-only inspection presents findings without mutation controls.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: mode_entry_bypass_or_read_only_mutation_leak
reasoning_tier: standard
context_scope: collaborative_mode_entry
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_mode_entry_specification
  create_worknodes: false
source_lineage:
  - APR-021
  - APR-022
  - APR-067
preserved_exact_tokens:
  - "mode entry"
  - "read-only inspection"
negative_constraints:
  - Do not expose mutation controls on read-only inspection surfaces.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/FinalGUISpec.md

## Wand Modules Redesign Addendum (2026-09-27)

This addendum compiles the wand-modules redesign of the collaboration configuration sheets, run cards and run view (ledger `pldg-20260927-001-wand-collab-workflows`). It carries the contract, not the concept: no class names, storage keys or harness hooks. It references the Chat WOW transcript canon (the family map of ACD-469 and the stream vocabulary of EP-128) and never redefines it. Items that waited on a product-owner decision card are compiled once the owner's answer is recorded in Plans/Decision_Log.md, and cite that DL entry: CWR-034..CWR-039 and the dated additions to CWR-004, CWR-018, CWR-024, CWR-025, CWR-027, CWR-028, CWR-031 and CWR-032. Where an answer left a part to the design lead, the lead's ruling of 2026-09-27 is compiled and cited beside the DL entry: the dated additions to CWR-004, CWR-021, CWR-024, CWR-029, CWR-038 and CWR-039. The closure wave compiles the owner's last answers the same way: live helper text (DL-137) as CWR-040 and a dated addition to CWR-030, with the helper message in progress owned by Plans/Executor_Protocol.md as EP-129..EP-131, and the ELI5 disclosure (DL-126) as a dated addition to CWR-033. Items still waiting, or answered with a question, are held in the ledger and are not stated here. Where this addendum and older text in sections 2 to 18, MODAL-006..018 or PART-016..020 disagree, the pointer in that section names the unit that wins.

### CWR-018 - Collaboration Configuration Sheet Contract

```yaml
plan_unit_id: CWR-018
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The configuration modal of Crew, Crew Auto, Chat Room, BrainStorm and Review is presented as a
  configuration sheet over its own scrim. Scrim click, the close control, Cancel and Escape run one close
  path, which discards the local draft and emits no domain event (MODAL-003..005); a click outside an
  open dropdown closes only that dropdown, and a click on the dropdown's own trigger closes it
  (FinalGUISpec F3-568, DL-145). The sheet shows an In your chat preview of the card's first frame. The
  preview is local view state and becomes a transcript card only after a committed Start is admitted,
  never on open, configure or cancel. A read-back sentence restates the draft and is always true for the
  values on screen. An estimate line states likely time and cost; it is computed locally from the draft,
  makes no provider request, never claims precision and says "an estimate, not a promise", and when there
  is no basis it reads "Time and cost depend on the work". Where a sheet offers Start from a team (each
  kind's sheet, CWR-039), choosing a preset only prefills the draft: it writes no definition, no Settings
  value and no run. Each sheet has exactly one Advanced page whose shared rows map, in this order, to the
  section 3 fields that the sheet itself does not already show: time and cost limit, token limit, context
  sharing and attachments, tool, MCP and Skill policy, failure policy when a participant is stuck,
  substitution policy, transcript retention, output format, and the permission ceiling. The other section
  3 fields (name and purpose, participants and roles, provider, account, model and Persona per
  participant, the Wonderer and Grill Me additions, and the coordinator or synthesis model) are on the
  sheet itself, and concurrency is set on the Crew sheet's own Working at the same time control, never on
  the Advanced page. The Crew Auto sheet shows that same effective value read-only, clamped by app
  execution limits, with no separate at-once setting. The substitution row and the permission ceiling are
  sentences and never settings: an unavailable chosen model blocks Start until the user replaces it
  (CWR-034, DL-121), and the ceiling is never configured upward. Kind rows follow the shared rows, and no
  row repeats a control already visible on the sheet. The card title is the definition name: it is
  derived from the job text as its first sentence, at most 48 characters and cut at a word boundary,
  until the user edits it; the draft records that the name was edited and never derives it again. Model
  and effort are chosen together in each participant row using the shared chat picker overlay; new rows
  use CWR-002 defaults, with no Persona model preselection or separate helper-depth setting.
gui_related: true
gui_classification_reason: This unit defines the configuration sheet, its close path, preview, read-back, estimate, presets, Advanced page and card title.
depends_on: [CWR-002]
unblocks: [CWR-032]
acceptance_criteria:
  - The Crew Auto sheet shows the effective general Crew parallelism read-only; it saves no separate at-once value.
  - Scrim click, close control, Cancel and Escape share one close path that creates no run, card, event or Usage.
  - The In your chat preview never becomes a card before a committed Start is admitted.
  - Computing the estimate makes no provider request, and an estimate without a basis reads "Time and cost depend on the work".
  - Choosing a Start from a team preset writes nothing but the draft.
  - The Advanced page's shared rows map one to one to the section 3 fields the sheet does not already show, with the substitution row and the permission ceiling as sentences, and concurrency is never an Advanced row.
  - An edited card title is never re-derived from the job text.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: sheet_side_effect_before_start_or_false_estimate
reasoning_tier: standard
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 6.1, 6.4, 8.0 (G-29), 8.1 (Working at the same time), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-01"
  - "Plans/Decision_Log.md DL-121 (card p03, E-03), DL-117 (card n08, E-37); 2026-09-27 WAIT-wave amendment"
preserved_exact_tokens:
  - "read-only"
  - "configuration sheet"
  - "In your chat"
  - "an estimate, not a promise"
  - "Start from a team"
  - "Advanced page"
negative_constraints:
  - Do not let opening, previewing, estimating or cancelling a sheet make a provider request or create a run, card or Usage.
  - Do not let a preset write a definition or a Settings value.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-019 - Run Card Densities And State Mapping

```yaml
plan_unit_id: CWR-019
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  A collaborative run has one transcript card, and its presentation takes exactly one density at a
  time, closed as `starting | waiting | live | collapsed | attention | result | failed | receipt`.
  Density is presentation derived from the run state, the completion projection (CWR-029), the
  participant activity projection (CWR-030) and view state. It is never domain truth, and a density
  change never creates a second card. starting: Start was admitted and no participant event has
  arrived yet. waiting: the run state is waiting and no participant attempt has started; the card
  shows the owner's reported reason. A run that waits after an attempt started stays live and
  carries the owner's reason in its status sentence, and a pending permission decision for any
  participant shows attention. live: the newest running run in the thread. collapsed: an older
  running run, or one the user closed; a pending decision survives the collapse. result: the run
  completed cleanly in this session (clean_completion is true), until the user's next message; a card
  never becomes result because the last message arrived or a stream stopped. failed: the run ended
  without a clean completion. Its face follows how the run ended: a run in the failed state shows
  its failure sentence with the danger mark and word; a cancelled run shows the cancelled face,
  which says everything so far is kept, and a run cancelled at its own limit reads Stopped at your
  limit in the warm tone, not the danger tone (CWR-029). A cancelled run, whatever its stop_reason,
  is never presented as a failure. receipt: a finished run after the chat moved on, and every finished run
  restored at startup. After cancel the card's face never changes again, whatever arrives late. The
  expanded card's transcript slice is one quoted line per lane for at most three lanes, chosen by
  priority (needs you, working, using tools, waiting, done), plus a "+N more" row when more
  participants exist; the full transcript belongs to the run view. The expanded card's Usage summary
  is its meta line: cost so far against the limit, effective concurrency and any
  requested-versus-effective disclosure, exactly as the Usage and model owners report them. The card
  head shows the roster as a cluster of the participants' puppets, each drawing its live state
  (FinalGUISpec F3-594, DL-149), never as initials; this is the People-family roster whose internals
  ACD-469 leaves to this owner.
  Amended 2026-10-29 (PC1–PC5; PM7): Crew cast/rows use F3-594’s single Pip, including role props/seat colours and optional sheet reactions; no new participant, step or command.
gui_related: true
gui_classification_reason: This unit maps run state to the card's density and bounds the card's transcript slice and meta line.
depends_on: [CWR-003, CWR-029, CWR-030]
unblocks: []
acceptance_criteria:
  - Every run maps to exactly one of the eight densities, derived without a second card.
  - A run that waits after any attempt started presents as live with the owner's reason, never as waiting.
  - A card shows result only when clean_completion is true.
  - The expanded card shows at most three lanes plus a "+N more" row and never the full transcript.
  - A cancelled run, including one stopped at its own limit, never shows the failure sentence or the danger mark; a limit stop reads Stopped at your limit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: card_state_disagrees_with_run_state
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.1 (IMPACT A1-20, G-30), 7.2, 7.8"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-03 (NOW part)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 7.6 (the Cancelled row and amendment G-31), the design lead's ruling of 2026-09-27 after blind review cycle 1"
preserved_exact_tokens:
  - "starting | waiting | live | collapsed | attention | result | failed | receipt"
  - "clean_completion"
  - "+N more"
  - "meta line"
  - "Stopped at your limit"
negative_constraints:
  - Do not present a run that waits after it started as not started.
  - Do not present a cancelled run, or a run stopped at its own limit, as a failure.
  - Do not move a card to result on the last message or a stopped stream.
  - Do not put the full transcript in the card.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-020 - Run View As An Editor Document

```yaml
plan_unit_id: CWR-020
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Open Panel on a collaborative card or receipt opens the run view: one editor-pane document per
  run, identified by a stable document id made of the kind prefix and the collaboration_run_id
  (crew-work:, review:, brainstorm:, room:, and collab-run: for a run that no kind protocol owns).
  Opening focuses the existing document when it is already open and never creates a duplicate, and
  the id is stable for routing and session restore. The run view has the kind's overview tab
  (Summary for Crew, Report for Review, How they decided for BrainStorm, Discussion for Chat Room)
  and the common Conversation, Team and Cost tabs, which render identically for every kind. The
  chat, the composer and the composer destination ribbon stay visible beside it, and at narrow
  widths it follows the rules of the Plan document tab. A control that changes a run is rendered in
  exactly one place at a time: while the run view is the active editor tab, the card's follow-on
  controls and finding selections are replaced by one line saying the choice is made in the run
  view, and they return when it closes or another tab becomes active. Decisions owned by the approval
  owner stay in the card; the run view shows the same decision as a sentence with
  "Answer in the chat card". Amended 2026-10-31 (DL-270): the Conversation tab and the participant
  transcripts never load a whole transcript. They open on the newest 50-item render page and load
  older 50-item pages on demand, with load-older mandatory (SP-338, ACD-242). Opening a run view
  never replays the run's events.
gui_related: true
gui_classification_reason: This unit replaces the full panel with an editor-pane document and fixes where run controls render.
depends_on: [CWR-003]
unblocks: [CWR-031]
acceptance_criteria:
  - Opening a run view twice focuses one document and never duplicates it.
  - The run view document id survives restart and routes to the same run.
  - The composer destination stays visible while the run view is open.
  - A run-changing control is never actionable in the card and the run view at once.
  - Approval decisions are taken only in the card.
  - The Conversation tab opens on the newest 50-item page and loads older pages on demand without replaying events.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: duplicate_run_controls_or_hidden_destination
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.9 (G-14), 7.12 (G-13), 8.0"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-04"
preserved_exact_tokens:
  - "run view"
  - "crew-work:"
  - "collab-run:"
  - "Answer in the chat card"
negative_constraints:
  - Do not open a second document for a run that already has one.
  - Do not let the run view hide the composer destination.
  - Do not render a run-changing control in two places at once.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-021 - Crew Auto Deterministic Evaluator And Admission Source

```yaml
plan_unit_id: CWR-021
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  One pure evaluate(criteria, request_features) produces Crew Auto preview and live admission, with no
  provider call. It reads the committed saved configuration/revision: Project-owned for Project work,
  thread-bound initialized from Everywhere/Computer defaults for app work (CWR-045). The assistant must
  request Crew, Crew Auto must be effective on for that chat, and the evaluator must admit; a declined
  request creates no run/card/Usage. admission_source stays
  user|crew_auto|build_with_crew|scheduled_build, with crew_auto_revision for automatic runs. Frozen
  roster/concurrency/permission and hard budget ceilings still cap the run; oversized teams refuse, never
  overwrite the cap. No uncommitted draft/default change or YOLO bypasses admission. Build With Crew
  remains the user's exact-Plan choice, outside this evaluator.
gui_related: true
gui_classification_reason: The sheet's sample-request preview and the admitted card's origin line read this evaluator and these run fields.
depends_on: [CWR-004]
unblocks: []
acceptance_criteria:
  - Crew Auto uses general Crew parallelism after the app limit clamp and adds no separate parallelism setting.
  - The preview and admission call the same evaluator on the same criteria and agree for every request.
  - Evaluation makes no provider call.
  - A declined evaluation creates no run, card or Usage.
  - Every run records admission_source; a Crew Auto run also records crew_auto_revision.
  - A Crew Auto team above the member cap is refused and the cap is unchanged.
  - The assistant starts a Crew by itself only when Crew Auto is on for the chat and the evaluator admits the request.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: crew_auto_preview_disagrees_with_admission
reasoning_tier: high
context_scope: crew_auto_admission
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/orchestrator-subagent-integration.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.2 (IMPACT A1-32)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-08 (NOW part)"
  - "Plans/Decision_Log.md DL-120 (card p02, E-02), per the design lead's ruling"
  - "Design lead ruling of 2026-09-27 on the owner's behalf, relayed in the G1 follow-up task (not verifiable from inside this repository)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "general Crew parallelism"
  - "evaluate(criteria, request_features)"
  - "admission_source"
  - "user | crew_auto | build_with_crew | scheduled_build"
  - "crew_auto_revision"
negative_constraints:
  - Do not call a provider to decide or preview Crew Auto admission.
  - Do not create a card, run or Usage for a declined evaluation.
  - Do not overwrite the member cap from the team size.
  - Do not let the assistant start a Crew that the evaluator did not admit.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-022 - Build With Crew Sheet Title And Plan-Changed Refusal

```yaml
plan_unit_id: CWR-022
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Build With Crew on a Plan card opens the Crew configuration sheet in Build With Crew mode. The sheet's
  visible title is "Build this plan with a Crew"; the canon name Build With Crew stays on the Plan card
  action and in the sheet head's hover card. The job field is prefilled from the Plan's objective and is
  read-only, the sheet names the exact Plan title and version, and the Plan identity, version and hash
  appear in its technical details. The primary keeps the Start Crew prefix and dispatches
  cmd.chat.plan.build_with_crew, never cmd.collaboration.start. If the Plan gained a new version while the
  sheet was open, Start is refused in place with the Plan owner's stale_plan_version reason, stating that
  the plan changed while the sheet was open and offering to reopen it against the current version; the
  sheet keeps the user's configuration and nothing is created. The same exact-version transaction admits
  app Plans with null Project and real Computer/roots/permission state. A scheduled configuration starts
  no run; dispatch uses its frozen team, and ordinary conversion cannot transfer an approved execution as
  authority.
gui_related: true
gui_classification_reason: This unit fixes the Build With Crew sheet's title, read-only job and in-place refusal.
depends_on: [CWR-004, CWR-018]
unblocks: [CWR-023]
acceptance_criteria:
  - The Build With Crew sheet's title reads "Build this plan with a Crew" and the Plan card keeps "Build With Crew".
  - The primary dispatches cmd.chat.plan.build_with_crew only.
  - A Plan version change while the sheet is open refuses Start in place with stale_plan_version and creates nothing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: build_with_crew_against_changed_plan
reasoning_tier: standard
context_scope: build_with_crew
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.1 (G-28), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-09"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Build this plan with a Crew"
  - "Build With Crew"
  - "cmd.chat.plan.build_with_crew"
  - "stale_plan_version"
negative_constraints:
  - Do not rename the Plan card action.
  - Do not start a Crew against a Plan version that changed while the sheet was open.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
```

### CWR-023 - Build With Crew One-Transaction Admission

```yaml
plan_unit_id: CWR-023
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Start in Build With Crew mode is one transaction: the CollaborativeRun, the PlanRun with
  execution_topology crew and the Plan's To-Do set are committed together or none of them is. A partial
  creation is rolled back and reported as a typed failure, never shown as a card. The transaction binds
  assistant_plan_id, plan_version and plan_hash, and the run records admission_source build_with_crew. A
  Plan version that changed between opening the sheet and Start refuses the whole transaction (CWR-022).
  This restates the atomicity that the Plan owner already requires under Build With Crew and Build At in
  Plans/Assistant_Plan_Runtime.md and adds no new contract. The same exact-version transaction admits app
  Plans with null Project and real Computer/roots/permission state. A scheduled configuration starts no
  run; dispatch uses its frozen team, and ordinary conversion cannot transfer an approved execution as
  authority.
gui_related: false
gui_classification_reason: Transaction atomicity is runtime behavior; the sheet's refusal is carried by CWR-022.
depends_on: [CWR-022]
unblocks: []
acceptance_criteria:
  - CollaborativeRun, PlanRun and To-Dos are all created or none is.
  - A partial creation rolls back and produces no card.
  - The run records admission_source build_with_crew and the bound Plan version and hash.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: partial_build_with_crew_admission
reasoning_tier: high
context_scope: build_with_crew
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.15 (IMPACT A3-08)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-28"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "CollaborativeRun"
  - "PlanRun"
  - "execution_topology"
  - "build_with_crew"
negative_constraints:
  - Do not create any of CollaborativeRun, PlanRun or To-Dos without the others.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Assistant_Plan_Runtime.md
```

### CWR-024 - Chat Room Round Extension, Waiver And Kind Rows

```yaml
plan_unit_id: CWR-024
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  When a Chat Room has used all its configured rounds, "Add 2 more rounds" is
  cmd.collaboration.reconfigure raising the definition's maximum rounds by two under the
  expected-revision check: it bumps the definition revision, records a system transcript entry and
  leaves prior attribution unchanged. When a member never joined or failed, "Continue without" is an
  explicit waiver of that participant slot through cmd.collaboration.reconfigure that identifies
  actor, reason and currentness (PART-001..006); the room then continues with the available members
  under its turn policy and never fabricates the waived member's messages. Replacing that member is a
  replacement through the same command, with requested-versus-effective disclosure. The Chat Room
  Advanced page adds four kind rows after the shared rows, each a CollaborativeDefinition field:
  moderator style (moderator_style), mentions and replies (mention_policy), when to stop
  (stop_condition) and summary style (summary_style, whose default groups the summary into what was
  agreed, what is still debated and open questions). The shared tools row of a Chat Room offers
  read-only tools only.
  A user message sent to a Chat Room while a round is in progress is queued by default and reaches
  its addressees when the next round starts; the user may instead use Send now, which delivers it
  into the round in progress as steering without interrupting it: no turn is cancelled, the
  participant speaking when it arrives finishes its turn, the next participant to speak reads it
  before taking its turn, every later speaker in that round sees it, and the round is not
  restarted.
  This is the chat's busy-send rule (DL-108) applied to a room (DL-112), and the message is still
  written once and delivered exactly once (section 2.3). End discussion ends a room through
  cmd.chat_room.end (CWR-031, DL-130): no further rounds or messages are taken, the run settles
  completed rather than cancelled, and promotion of the room's existing messages stays available.
  After the last configured round the room enters waiting and shows This room used all its rounds. It stays waiting until the user adds rounds, chooses Summarize Now or ends the discussion; it never finishes automatically at that boundary (DL-138). Add 2 more rounds starts the next round at once, and the added rounds then run like the others: by themselves, or with a wait after each one while Pause between rounds is on (CWR-044, DL-231). The Moderator row writes the room's coordinator_spec (CWR-037).
gui_related: true
gui_classification_reason: This unit maps Chat Room card actions and Advanced rows to commands and definition fields.
depends_on: [CWR-005, CWR-018]
unblocks: []
acceptance_criteria:
  - The room waits after its last configured round so Add 2 more rounds remains valid.
  - Adding two rounds bumps the definition revision and writes one system transcript entry.
  - Add 2 more rounds starts the next round at once, with no Next Round.
  - Continuing without a member records an explicit waiver with actor, reason and currentness.
  - The four Chat Room kind rows persist as definition fields.
  - A message sent mid-round is queued for the next round unless the user sends it now, and sending it now cancels no turn.
  - A message sent now is read first by the next speaker and is seen by every later speaker in that round.
  - End discussion settles the room completed, never cancelled, and keeps promotion available.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: chat_room_silent_roster_change
reasoning_tier: standard
context_scope: chat_room
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.6, 8.3 (G-29), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-10 (NOW part)"
  - "Plans/Decision_Log.md DL-112 (card n03, E-18), DL-130 (card p15, E-32), DL-132 (card p17, E-34)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f n03, p15, p17"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-10 (WAIT part)"
  - "Design lead ruling of 2026-09-27 on DL-112's follow-up (who receives a steer), relayed in the G1 follow-up task"
  - "Plans/Decision_Log.md DL-231 (rounds run by themselves, with Pause between rounds, 2026-10-21)"
preserved_exact_tokens:
  - "This room used all its rounds"
  - "Add 2 more rounds"
  - "Continue without"
  - "cmd.collaboration.reconfigure"
  - "moderator_style"
  - "mention_policy"
  - "stop_condition"
  - "summary_style"
  - "cmd.chat_room.end"
  - "End discussion"
  - "coordinator_spec"
  - "Send now"
negative_constraints:
  - Do not waive or replace a room member without an explicit user action.
  - Do not fabricate messages for a waived member.
  - Do not cancel or restart a round because the user sent a message during it.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-025 - Review Sheet Target Preview, Focus Roles And Evidence Rule

```yaml
plan_unit_id: CWR-025
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The Review sheet's target control lists the target kinds of the ReviewTargetPack (the last answer,
  the last agent run, a Plan version, file changes, artifacts, a task result), each with a size line
  such as files and changed lines. The size lines and the change indicator come from a read-only
  target preview query that returns each candidate's sizes and a pre-freeze digest; it freezes
  nothing and makes no provider call. When the digest differs from the one read when the sheet
  opened, the target shows "Changed since you opened this" and the user chooses between the current
  version and the version the sheet opened with; Start freezes the chosen side (MODAL-009..010).
  Focus areas become reviewer roles: each selected focus is written into a reviewer slot's role, and
  by default no two reviewer slots share a focus. The "Also give them" choices add to the pack: test
  results to test_build_evidence_refs, the Plan and the changes to its target and evidence refs, and
  the user's taught rules to user_constraint_refs. The Review Advanced page adds, after the shared
  rows, who compares the notes (the coordinator or adjudicator), the evidence each finding must cite
  (the definition field evidence_citation_rule, default file and line for every finding), the report
  format, and whether dissent is kept.
  On screen the frozen target pack is called the snapshot, for example in the line that names the
  exact version every reviewer read and when the snapshot was taken; ReviewTargetPack and
  frozen target pack stay the terms in records, commands and this document (DL-134).
gui_related: true
gui_classification_reason: This unit defines the Review sheet's target control, focus mapping and Advanced rows.
depends_on: [CWR-006, CWR-018]
unblocks: []
acceptance_criteria:
  - The target preview query freezes nothing and makes no provider call.
  - A target that changed while the sheet was open shows "Changed since you opened this" and Start freezes the side the user chose.
  - Each selected focus lands in a reviewer slot's role.
  - Taught rules reach the pack as user_constraint_refs.
  - evidence_citation_rule is recorded on the definition.
  - Screens say snapshot while records and commands keep ReviewTargetPack.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_target_swapped_silently
reasoning_tier: standard
context_scope: review
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.5 (G-30 MOD-15)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-11 (NOW part)"
  - "Plans/Decision_Log.md DL-134 (card p19, E-38)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p19"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-11 (WAIT part)"
preserved_exact_tokens:
  - "target preview query"
  - "Changed since you opened this"
  - "user_constraint_refs"
  - "evidence_citation_rule"
  - "snapshot"
  - "ReviewTargetPack"
negative_constraints:
  - Do not freeze a target or call a provider to preview it.
  - Do not swap the reviewed version without the user's choice.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-026 - Review Follow-On Selection, Re-Run Comparison, And Partial Or Stale Actions

```yaml
plan_unit_id: CWR-026
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Create To-Dos opens with a default selection of exactly the confirmed findings with evidence whose
  severity is critical, major or minor. Suggestions and findings whose disposition is uncertain are
  never preselected, and a finding that is not confirmed cannot be selected. The user may change the
  selection before the command runs, and cmd.review.create_todos converts only the final explicit
  selection. A re-run of a Review may show a display-only comparison with the earlier run that counts
  fixed, still open and new findings by comparing the finding_key sets of the two runs. The comparison
  crosses target hashes on purpose, is never persisted as a finding, never merges findings or votes
  across runs and never forms one consensus from two packs. A partial Review offers accept_partial, an
  explicit waiver of the unfinished reviewer slots through cmd.collaboration.reconfigure whose
  artifact identifies partial coverage. A stale Review offers restart_on_current, which is
  cmd.review.run_again against a newly frozen pack, and finish_stale, which is
  cmd.collaboration.reconfigure with accept_stale_target and finishes on the old pack with an
  explicit staleness disclosure. These three are allowed_actions ids of the completion projection
  (CWR-029).
gui_related: true
gui_classification_reason: This unit fixes the Review follow-on selection, the re-run comparison line and the partial and stale decision actions.
depends_on: [CWR-006, CWR-029]
unblocks: []
acceptance_criteria:
  - Only confirmed findings with evidence and severity critical, major or minor are preselected.
  - The re-run comparison is derived from finding_key sets and is never stored or merged.
  - accept_partial, restart_on_current and finish_stale each map to exactly one existing command.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_results_merged_across_targets
reasoning_tier: standard
context_scope: review
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/ToDo_Runtime.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.8, 8.5, 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-12 (NOW part)"
preserved_exact_tokens:
  - "cmd.review.create_todos"
  - "finding_key"
  - "fixed, still open and new"
  - "accept_partial"
  - "restart_on_current"
  - "finish_stale"
negative_constraints:
  - Do not preselect uncertain findings or suggestions.
  - Do not persist or merge the re-run comparison.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-027 - BrainStorm Voting Labels, Must-Haves, Synthesis Model, Provisioning And Phase Labels

```yaml
plan_unit_id: CWR-027
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  BrainStorm voting options are shown with plain labels that state the canon rule: under the default
  evidence_weighted voting, evidence decides, votes inform it, and a hard constraint always wins; no
  option label describes a simple majority. Must-haves are the definition's hard_constraints[], each
  {id, text, source}, entered one rule per line on the sheet, frozen with the definition at Start and
  never edited during the run. An option that violates one is disqualified, and each participant's
  conflicts are recorded in BrainstormVote.hard_constraint_conflicts by constraint id. The sheet's
  choice of who writes the plan sets the definition's coordinator or synthesis model, and its
  research-tool installation choice sets provisioning_posture, closed as `ask_first | never_install`,
  which governs when the run may request a ResearchCapabilityProvisioningOperation (section 8.2). The
  card and the run view show plain phase labels mapped one to one onto the seven phases of section
  8.5: Understand the ask (Intake and frontier), Draft ideas alone (Blind proposals), Line up the
  options (Normalize), Debate, Check the facts (Evidence round), Vote, and Write the plan (Synthesis), and
  each label keeps its canonical phase name reachable. A tie is resolved through
  cmd.brainstorm.synthesize_plan with tie_resolution coordinator: the coordinator adjudicates by hard
  constraints and evidence, never by response order, and dissent is preserved (PART-011..015).
  The action that asks for the plan is labelled Write the plan on screen, replacing the earlier
  Synthesize label; the command stays cmd.brainstorm.synthesize_plan (DL-134).
gui_related: true
gui_classification_reason: This unit fixes BrainStorm's voting labels, must-have field, synthesis and provisioning rows, phase labels and tie action.
depends_on: [CWR-007, CWR-018]
unblocks: []
acceptance_criteria:
  - No voting label describes a simple majority.
  - hard_constraints[] is frozen at Start and violations are recorded per vote by constraint id.
  - provisioning_posture never_install prevents any provisioning request.
  - Each plain phase label maps to exactly one section 8.5 phase.
  - A tie is synthesized with tie_resolution coordinator and dissent is preserved.
  - The synthesis action and phase read Write the plan, and the command id is unchanged.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: brainstorm_majority_or_constraint_bypass
reasoning_tier: standard
context_scope: brainstorm
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.4 (IMPACT A1-01, A1-25, G-29), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-13 (NOW part)"
  - "Plans/Decision_Log.md DL-134 (card p19, E-38)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p19"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-13 (WAIT part)"
preserved_exact_tokens:
  - "evidence_weighted"
  - "hard_constraints[]"
  - "BrainstormVote.hard_constraint_conflicts"
  - "provisioning_posture"
  - "ask_first | never_install"
  - "tie_resolution"
  - "Understand the ask"
  - "Write the plan"
  - "cmd.brainstorm.synthesize_plan"
negative_constraints:
  - Do not describe BrainStorm voting as a majority rule.
  - Do not let a vote revive an option that breaks a hard constraint.
  - Do not break a tie by response order or provider order.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-028 - Specialists In The Add Specialists Shelf

```yaml
plan_unit_id: CWR-028
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Wonderer and Grill Me are checked in the Add specialists shelf of the Crew, Chat Room and
  BrainStorm sheets, never inside the core roster. Wonderer becomes its own participant row with its
  own model picker and Persona picker: a ParticipantSpec with additive_role_kind wonderer and its own
  requested_model_id and requested_persona_id; the canonical data shape is unchanged, and it never
  consumes, overwrites or repurposes a core slot. Grill Me is a methodology Skill and never a Persona
  (DL-133) or a participant (amended 2026-10-16, DL-218): checking it adds no row and sets the
  definition's grill_me_enabled, no ParticipantSpec carries additive_role_kind grill_me, and the
  shelf names who will grill the user, the coordinator or the moderator. Specialists are refused in
  Crew Auto teams and in Crews used for a scheduled build: the shelf shows them disabled with the
  reason, and a request that carries one is refused as invalid_request. Review has no specialists.
  In BrainStorm, Grill Me uses the shared question bank and its question allowance. In a Crew or Chat Room with Grill Me on, the coordinator or moderator grills the user, never the other helpers, and the maximum is the Grill Me extension (CWR-042, DL-218). With Grill Me off, only a decision the user alone can answer reaches the user, through the ordinary needs-you prompt, with no new allowance setting (DL-138).
  Amended 2026-10-29 (PC1–PC5; PM7): Collaboration plates and previews consume the same Pip primitive and typed status mappings; Grill Me remains a switch with the speaking Coordinator/Moderator at the grill, not a participant.
gui_related: true
gui_classification_reason: This unit fixes where specialists are added, what their rows carry and where they are refused.
depends_on: [CWR-008]
unblocks: []
acceptance_criteria:
  - With Grill Me off, a Crew or Chat Room adds no user-question allowance and reaches the user only through the ordinary needs-you prompt.
  - With Grill Me on, a Crew or Chat Room puts its questions to the user, never to the other helpers.
  - A Wonderer row carries its own model and Persona and never occupies a core slot.
  - Checking Grill Me adds no row and no ParticipantSpec.
  - Wonderer maps to ParticipantSpec additive_role_kind wonderer with no new record shape.
  - Crew Auto teams and scheduled-build Crews refuse specialists with a stated reason.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: specialist_replaces_core_role
reasoning_tier: standard
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.0, 8.1, 8.2, 12 (D-13)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-14"
  - "Plans/Decision_Log.md DL-133 (card p18, E-35)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p18"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-14 (WAIT part)"
  - "Plans/Decision_Log.md DL-218 (/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md)"
preserved_exact_tokens:
  - "needs-you prompt"
  - "Add specialists"
  - "additive_role_kind"
  - "requested_model_id"
  - "grill_me"
  - "methodology Skill"
negative_constraints:
  - Do not put a specialist in a core roster row.
  - Do not admit a specialist into a Crew Auto team or a scheduled-build Crew.
  - Do not give Grill Me a participant row, model or Persona.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-029 - Completion Projection Drives Clean Results And Decision Rows

```yaml
plan_unit_id: CWR-029
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The completion projection of PART-016..020, pm.collaboration.completion_projection.v1, is the only
  input to a card's clean result and to its decision row. Beside its existing fields it carries
  clean_completion, true only when the kind's completion predicate, the required participant
  dispositions, output and artifact finalisation and every pending user decision are all resolved,
  and allowed_actions, the recovery and follow-on action ids valid for the run now, each mapped to
  one existing command. attention_reason is closed as
  `coordinator_failed | required_participants_unresolved | missing_outputs | member_never_joined | tie | partial_review`.
  A decision row, a failed face and an attention face read only this projection; they never infer
  state from the last message, a finished stream or participant status alone. A coordinator failure
  sets attention_reason coordinator_failed, and the card shows Needs attention with its allowed
  actions (retry the coordinator, replace it through explicit reconfiguration, or cancel); another
  participant never silently becomes coordinator.
  A run that reaches its own time, cost or token limit (DL-131; the limits of CWR-032, which apply
  to every kind because the sheets share one limit row) ends as stopped, with a reason and without
  a new run state: it settles in the existing terminal state cancelled, never failed, and records
  stop_reason, closed as `user_cancel | limit_time | limit_cost | limit_tokens`. stop_reason is set
  on every cancelled run and on no other. The card's face reads Stopped at your limit and names the
  limit reached, everything the run produced so far is kept, and its allowed_actions offer running
  it again with changes (configure plus a new start, CWR-031) and opening the run view. Reaching a
  limit is a stop reason, not an attention reason, so attention_reason keeps its six values.
  A hard budget such as a Plan budget caps the effective limit before admission (CWR-032, DL-138);
  reaching that cap uses the same cancelled limit stop_reason and Stopped at your limit face.
gui_related: true
gui_classification_reason: The card's result face and decision rows are driven only by this projection.
depends_on: [CWR-009]
unblocks: [CWR-019, CWR-026]
acceptance_criteria:
  - A card shows a clean result only when clean_completion is true.
  - Every decision-row action comes from allowed_actions.
  - attention_reason takes only the six listed values.
  - A coordinator failure shows Needs attention and never promotes another participant silently.
  - A run that reaches its limit settles cancelled with a limit stop_reason, never failed, and its card reads Stopped at your limit.
  - A hard budget cap ends the run at that cap through the same limit stop_reason.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: completion_inferred_from_last_message
reasoning_tier: high
context_scope: collaborative_recovery
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138, question 12)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.1 (G-30), 7.4, 7.6 (IMPACT A1-28)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-19 (NOW part), B-CW-27 (NOW part)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-19 (WAIT part), B-CW-20"
  - "Plans/Decision_Log.md DL-131 (card p16, E-33), with the design lead's ruling of 2026-09-27 on how a run at its limit ends"
preserved_exact_tokens:
  - "pm.collaboration.completion_projection.v1"
  - "clean_completion"
  - "allowed_actions"
  - "coordinator_failed"
  - "Needs attention"
  - "stop_reason"
  - "user_cancel | limit_time | limit_cost | limit_tokens"
  - "Stopped at your limit"
negative_constraints:
  - Do not mint a second completion record; extend the existing projection.
  - Do not show a run stopped at its limit as failed, and do not add a run state for it.
  - Do not render a decision action that allowed_actions does not list.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-030 - Participant Activity Projection

```yaml
plan_unit_id: CWR-030
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The participant activity projection gives each participant of a live run one presentation state.
  It is derived on read from records that already exist and is never persisted, never emitted as an
  event and never replayed. Its shape is {participant_id, state, verb, detail_text?,
  quote_source_id?, live_message_id?, since}, with state closed as
  `working | using_tools | waiting_on | needs_you | being_checked | retrying | done | failed`, and
  needs_you carries a decision_ref. Its sources are the participant's run and attempt records, the
  normalized provider stream of Plans/Contracts_V0.md section 2, the tool.execution_started and
  tool.execution_completed events, and the assistant-turn presentation vocabulary of EP-128, which
  it references and never redefines: using_tools corresponds to a tool subject in its running
  status, and a subject waiting on an approval bound to its tool_use_id makes the participant
  needs_you. Verbs change only at state boundaries and tool events, at most about once every 1.2
  seconds per participant, never per token. A lane quote comes only from the participant's own
  complete, durable message text, referenced by quote_source_id; raw tool output is never quoted as
  speech and becomes a verb with detail_text. Whether only one participant is waiting while the
  others keep working is computed from the projection, never written by hand.
  The same projection has one coordinator activity row, even when the coordinator is the parent
  assistant or a dedicated model rather than a participant (DL-138). That row identifies
  sender_kind coordinator and its coordinator_run_ref, takes state and verb from the coordinator
  run and attempt records and the same EP-128 stream, and uses the same state values. It has no
  participant_id unless the coordinator is also a participant; its live_message_id binds the
  coordinator message of EP-129. The coordinator lane reads this row, never an invented participant
  status.
  Live helper text (DL-137, 2026-09-27): while the participant is writing a message, the projection
  carries live_message_id, the collaboration_message_id allocated to that message in progress
  (EP-129), and the lane shows the streamed text as CWR-040 specifies. The projection never holds
  that text, and live_message_id is absent once the message is written or discarded (EP-130,
  EP-131). Live text is not a quote: a lane quote still comes only from a complete, durable message
  through quote_source_id, and streamed words never change the verb.
gui_related: true
gui_classification_reason: The card's lanes, decision sentence and run view team rows read this projection.
depends_on: [CWR-003, EP-128, EP-129]
unblocks: [CWR-019, CWR-040]
acceptance_criteria:
  - A nonparticipant coordinator has a derived activity row with its own state, verb and live_message_id.
  - The projection is recomputable from existing records and is never stored or emitted.
  - state takes only the eight listed values.
  - Tool subject statuses are consumed from EP-128 without redefinition.
  - Lane quotes reference complete participant messages and never raw tool output.
  - live_message_id is present only while the participant's message is in progress, and the projection never holds streamed text.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: invented_or_persisted_live_activity
reasoning_tier: high
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Executor_Protocol.md
  - Plans/Contracts_V0.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.3, 7.4"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-21"
  - "Plans/Decision_Log.md DL-137 (card p14, E-31)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS-20260927-final.json sha256:33d13386f28fc5f667fd1df85ba9cb70eefff7eb43c92723e14cefa08237aaf5 p14"
preserved_exact_tokens:
  - "coordinator_run_ref"
  - "participant activity projection"
  - "working | using_tools | waiting_on | needs_you | being_checked | retrying | done | failed"
  - "quote_source_id"
  - "decision_ref"
  - "tool.execution_started"
  - "live_message_id"
negative_constraints:
  - Do not persist or emit the activity projection.
  - Do not redefine the EP-128 subject statuses.
  - Do not quote raw tool output as a participant's words.
  - Do not quote a message in progress, and do not store streamed text in the projection.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-031 - Collaborative Command Revisions And Payloads

```yaml
plan_unit_id: CWR-031
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  cmd.collaboration.open takes target, closed as `card | run_view | activity_detail`, and an
  optional focus naming a tab, a participant_id or a finding_id; run_view is the editor document of
  CWR-020, and route success is still not run success. cmd.collaboration.reconfigure is available
  only while the run is waiting, running, blocked or paused, and it carries participant retry,
  replacement and explicit waiver, coordinator or moderator replacement, added rounds, turning
  Grill Me on mid-run, and switching a Chat Room's pause_between_rounds on or off with
  set_pause_between_rounds (CWR-044, DL-231). Enabling Grill Me schedules the coordinator or moderator to grill at the next
  round, assignment or phase boundary; running work continues and only the step using the new
  answers waits for that session's current What we agreed Confirm. A completed run is never
  reconfigured: running it again is configure plus a new start with a definition seeded from the
  prior one, or cmd.review.run_again for Review. With accept_stale_target true, reconfigure finishes
  a Review whose target changed on the old frozen pack as an explicit waiver with a staleness
  disclosure, and it is accepted only while the run reports target_pack_stale.
  cmd.collaboration.message, and setting a collaborative composer destination, are unavailable on a
  completed, cancelled or failed run, with the printed reason that the run has finished and cannot
  take messages. cmd.collaboration.export takes content_kind, closed as `transcript |
  result_artifact | report`, beside its format, so one command exports the transcript, a Crew result
  or a Review report. cmd.brainstorm.synthesize_plan accepts tie_resolution coordinator when the
  vote is tied, with no new command. cmd.chat.plan.build_with_crew, owned by
  Plans/Assistant_Plan_Runtime.md, is produced by the Crew sheet in Build With Crew mode and never
  decomposes into cmd.collaboration.start followed by a separate build.
  cmd.review.send_findings_to_agent has tagged source_kind review_findings or taught_rule_check
  (DL-138). The review_findings variant keeps the selected findings, collaboration_run_id and
  currentness check of DL-125. The taught_rule_check variant names the finished reply_message_id and
  nonempty missed_teaching_refs, each with memory_id and normalized_fact_sha256 as the included rule
  version, whose stored check outcome on that reply is failed (AMS-053); it carries no invented
  review run or finding ids. Both variants write an editable fix request into the source thread's
  empty composer buffer, return ComposerBufferResult, refuse composer_not_empty when that buffer
  holds text, and put source lineage in message metadata, never in the text. They never send the
  draft, start a run or repair the reply; only the user's later Send submits it. Two commands are
  added (DL-130). cmd.chat_room.end ends a Chat Room that is running, waiting or paused, with
  ChatRoomEndRequest and ChatRoomEndResult: the room takes no further rounds or messages, the run
  settles completed, and promotion of existing messages stays allowed; it is distinct from
  cmd.collaboration.cancel, which settles cancelled. cmd.brainstorm.research_lead is the one-to-one
  compatibility alias of cmd.collaboration.research_lead for BrainStorm, using the same handler and
  normalized semantics with its retained request/result names; it asks a BrainStorm run that is
  running or waiting to research one Wonderer lead, with BrainstormLeadResearchRequest and
  BrainstormLeadResearchResult; the lead stays a hypothesis until the research returns evidence, and
  the result records that evidence or the reason the lead was set aside (section 9.2). Its source
  surfaces are brainstorm_panel and wonderer_workspace, the Wonderer workspace document that the
  central catalog registers as a surface (Plans/UI_Command_Catalog.md UCC-169, UCC-171); this
  document adds no surface of its own for it.
gui_related: true
gui_classification_reason: Card, run view and sheet controls dispatch these revised commands and payloads.
depends_on: [CWR-020, CWR-022]
unblocks: []
acceptance_criteria:
  - "The taught_rule_check source variant names a finished reply and failed included-rule checks, requires no review run or finding ids, and only fills an empty composer."
  - "cmd.collaboration.open accepts only the three targets and an optional focus."
  - "Reconfigure is refused on a completed, cancelled or failed run."
  - "accept_stale_target is accepted only while target_pack_stale holds."
  - "Message is unavailable on a terminal run with a printed reason."
  - "Export takes one of the three content kinds."
  - "Build With Crew never dispatches cmd.collaboration.start."
  - "Send Findings To Agent fills an empty composer and never sends; a composer that holds text refuses with composer_not_empty."
  - "cmd.chat_room.end settles the room completed, never cancelled."
  - "cmd.brainstorm.research_lead never makes a lead a fact without evidence."
  - "Turning Grill Me on mid-run gates only the step needing the newly confirmed answers."
  - "set_pause_between_rounds switches a Chat Room's pause_between_rounds both ways and takes effect at the next round boundary."
  - "The BrainStorm research-lead ID normalizes to the canonical shared command without changing its semantics."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: command_precondition_drift
reasoning_tier: standard
context_scope: collaborative_commands
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: collaborative_command_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "Plans/Decision_Log.md DL-231 (Pause between rounds switched mid-run)"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138, question 18)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.9 (G-30 DEST-03), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-23 (NOW part: REV-1..REV-4), B-CW-24 (NOW part: N-9, N-10, REV-12)"
  - "Plans/Decision_Log.md DL-125 (card p07, E-07), DL-130 (card p15, E-32)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p07, p15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-12 and B-CW-23 (REV-5), B-CW-24 (N-1, N-8)"
  - "Plans/UI_Command_Catalog.md UCC-169 (the wonderer_workspace surface) and UCC-171 (the source surfaces of cmd.brainstorm.research_lead)"
preserved_exact_tokens:
  - "source_kind"
  - "review_findings"
  - "taught_rule_check"
  - "reply_message_id"
  - "missed_teaching_refs"
  - "cmd.collaboration.open"
  - "card | run_view | activity_detail"
  - "cmd.collaboration.reconfigure"
  - "accept_stale_target"
  - "target_pack_stale"
  - "content_kind"
  - "transcript | result_artifact | report"
  - "tie_resolution"
  - "cmd.chat.plan.build_with_crew"
  - "cmd.review.send_findings_to_agent"
  - "ComposerBufferResult"
  - "composer_not_empty"
  - "cmd.chat_room.end"
  - "cmd.brainstorm.research_lead"
  - "wonderer_workspace"
negative_constraints:
  - Do not reconfigure a completed run.
  - Do not add a separate tie command or a separate export command per artifact.
  - Do not send findings to the agent before the user presses Send.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/UI_Command_Catalog.md
```

### CWR-032 - Configuration Fields The Sheets Expose

```yaml
plan_unit_id: CWR-032
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  CollaborativeDefinition carries every policy the sheets expose, so a committed sheet is fully described
  by its definition revision: context_policy_ref (what participants can see: the request and the files it
  mentions, and prior chat history only when chosen), tool_policy_ref (tools, MCP and Skills, never beyond
  the parent), stuck_policy (what happens when a participant is stuck; default ask_user, and under every
  value no participant is swapped, skipped or waived without an explicit user action), transcript_policy
  (retention and detail of the full record), output_policy (how the run finishes), and, for Crew,
  shared_notes_policy, closed as `shared_space | private_per_participant` and realized through the
  notebook shared_slice and participant scopes (CWR-012). Review adds evidence_citation_rule (CWR-025).
  Chat Room adds moderator_style, mention_policy, stop_condition and summary_style (CWR-024), and
  pause_between_rounds, a boolean that is false by default (CWR-044). BrainStorm adds hard_constraints[]
  and provisioning_posture (CWR-027), and its synthesis model is the definition's coordinator or synthesis
  model of section 3. The permission ceiling is shown and never configured upward. These fields are
  written into the definition at commit, and a later Settings change never alters them. The time and cost
  limits a definition sets (time_limit_seconds and cost_limit) are that run's own limits and override the
  general run limit for it, whether wider or narrower (DL-131): the run-envelope wall-clock default of
  Plans/Run_Modes.md does not end such a run early. A hard budget or ceiling, including a Plan budget,
  always caps the effective run limit: a request for $6 with $3 left on the Plan stops at $3, and the
  sheet states "you asked for $6, this Plan allows $3" (DL-138). token_limit, concurrency, the
  executionLimits ceilings and the permission ceiling keep the narrowing rule of section 2.4, and the
  card's meta line shows the effective cap beside the requested run limit. The definition stores no
  substitution policy that could let a stand-in start (CWR-034). Defaults and configured preferences use
  Settings' admitted level/thing resolver; app definitions have no Project rung. Effective runtime
  safety/permission and physical Computer ceilings remain narrowing constraints even where a run's
  requested time/cost limit differs. No setting default creates execution authority.
gui_related: true
gui_classification_reason: The committed record drives the sheet's requested and effective limit disclosure, as well as the underlying run limits.
depends_on: [CWR-018]
unblocks: []
acceptance_criteria:
  - A run limit may replace the general run limit but cannot exceed a hard budget; disclose requested and effective amounts.
  - Every sheet choice is recoverable from the committed definition revision.
  - stuck_policy never swaps, skips or waives a participant without a user action.
  - shared_notes_policy uses the notebook scopes and no parallel store.
  - A run's own time and cost limits replace the general run limit for that run.
  - token_limit and the concurrency ceilings still only narrow.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: sheet_choice_not_in_definition
reasoning_tier: standard
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.0 (G-29), 8.1 (G-29), 8.3 (G-29), 8.4 (G-29), 8.5"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-15 (NOW part)"
  - "Plans/Decision_Log.md DL-131 (card p16, E-33), DL-121 (card p03, E-03)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p16, p03"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-15 (WAIT part)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "you asked for $6, this Plan allows $3"
  - "stuck_policy"
  - "shared_notes_policy"
  - "shared_space | private_per_participant"
  - "context_policy_ref"
  - "output_policy"
  - "time_limit_seconds"
  - "cost_limit"
negative_constraints:
  - Do not keep a sheet choice outside the definition.
  - Do not create a second notes store for Crew shared notes.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-033 - Collaboration View-State Census

```yaml
plan_unit_id: CWR-033
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Existing modal/card/participant/Advanced/ELI5 disclosures remain typed local view or draft state,
  minting no domain command. ACD-484 ELI5 reads one Settings resolution: chat override, applicable
  Project, Computer, Everywhere, factory; app chat omits Project. Opening the trace writes nothing.
  Changing This chat uses cmd.chat.eli5.set; changing the applicable broader value uses the existing
  Settings transaction at that explicit level. q-035's app-default writer question is resolved by
  SSYS-002/059; the old disabled All chats/no-app-write/bundled-only fallback is superseded, not a second
  writer. Frozen run snapshots remain unchanged by new defaults.
gui_related: true
gui_classification_reason: This unit classifies card, sheet and run view interactions as view or draft state for the command census.
depends_on: [CWR-020]
unblocks: []
acceptance_criteria:
  - "Local modal/disclosure/card state emits no domain command."
  - "ELI5 reads the one Settings resolver, skips Project in app scope and uses the existing command/transaction for actual writes."
  - "q-035 is resolved in current canon; no old All-chats disabled/no-write rule remains active."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: command_minted_for_view_toggle
reasoning_tier: standard
context_scope: collaborative_commands
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Commands_System.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: collaborative_command_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138, question 25)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.1 (G-19), 8.0 (G-12), 8.2 (G-27), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-25 (NOW part)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-25 (WAIT part: the ELI5 disclosure)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.13"
  - "Plans/Decision_Log.md DL-126 (card p08, E-11; owner resolution confirmed in chat on 2026-09-27)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS-20260927-final.json sha256:33d13386f28fc5f667fd1df85ba9cb70eefff7eb43c92723e14cefa08237aaf5 p08"
  - "Plans/Settings_System.md general.interaction.chat-eli5 (the existing per-conversation ELI5 override) and general.interaction.eli5-default"
  - "Plans/assistant-chat-design.md ACD-484 (the ELI5 resolution order and the ELI5 popup)"
  - "Plans/UI_Command_Catalog.md UCC-175 (cmd.chat.eli5.set with on, off or inherit, and the eli5_sheet surface)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "view state"
  - "auto, open, closed"
  - "revert-view"
  - "ELI5 disclosure"
  - "cmd.chat.eli5.set"
  - "general.interaction.chat-eli5"
  - "general.interaction.eli5-default"
negative_constraints:
  - Do not mint a command for a visual toggle, a tab, a disclosure or a draft edit.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-034 - An Unavailable Chosen Model Blocks Start Until Replaced

```yaml
plan_unit_id: CWR-034
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  A model set on a participant, coordinator or moderator row of a sheet, including one prefilled
  from a default, is the model the user chose for that row. If it, or the account or provider it
  runs on, is unavailable when Start is pressed, Start is blocked until the user picks a replacement
  for that row (DL-121). No other model stands in automatically, not even another model of the same
  provider, and no definition field, Advanced row or preset can allow a stand-in: the sheet's
  substitution row is a sentence stating this rule and offers no choice (CWR-018). The blocked sheet
  names the row, the chosen model and the owner's typed reason (model_unavailable or
  account_unavailable) and keeps every other choice. The refusal creates no run, card, participant
  disposition or Usage and claims no provider attempt (PART-021..024). A replacement the user picks
  becomes that row's chosen model, so Start never admits a participant that runs a different model
  from the one chosen for it. After Start, a participant whose model becomes unavailable is never
  replaced silently: it follows its stuck_policy and the explicit retry, replacement or waiver of
  cmd.collaboration.reconfigure (PART-001..006). This settles the substitution rule of sections 2.2
  and 15 for chosen participants in favour of blocking.
gui_related: true
gui_classification_reason: This unit fixes what the sheet shows and refuses when a chosen model is unavailable at Start.
depends_on: [CWR-018, CWR-032]
unblocks: []
acceptance_criteria:
  - Start with an unavailable chosen model is refused until the user replaces that row, and nothing is created.
  - No stand-in model is ever admitted for a chosen row, including a same-provider model.
  - The substitution row offers no choice.
  - A replacement becomes the row's chosen model before Start is admitted.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: silent_stand_in_for_chosen_model
reasoning_tier: standard
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Models_System.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-121 (owner answer to card p03, E-03, 2026-09-27)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p03"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.0, 12 (E-03)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-02, B-CW-15 (substitution part)"
preserved_exact_tokens:
  - "model_unavailable"
  - "account_unavailable"
  - "stuck_policy"
  - "cmd.collaboration.reconfigure"
negative_constraints:
  - Do not let any model stand in for a chosen model at Start, whatever the provider.
  - Do not offer a substitution choice on the sheet or store one on the definition.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-035 - Compact Card Faces And Theme-Family Motion

```yaml
plan_unit_id: CWR-035
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The facts and actions that section 4.1 lists are required of the card as a whole, not of every
  density (DL-123). A collapsed card and a receipt may keep Open Panel, Message and More behind
  Expand, and when the card is narrower than 520 px the participant count may move from the card
  head into the card's hover card. Expand is present at every density, so every listed fact and
  action stays one activation away. On every face of a run that has ended, completed, cancelled
  (including stopped at its own limit) or failed, that is the result, failed and receipt faces,
  Message sits in More as a disabled item with its printed reason, that the run has finished and cannot take messages
  (CWR-031). The card moves the same way for every kind but not for every theme: each theme family
  has its own motion personality for popups and chat cards (DL-113). The family rules themselves
  (durations, easing and entry scale) belong to the theme and motion owner, Plans/FinalGUISpec.md,
  and are not stated here, and this unit does not change the spring motion that section 4.1
  names. Under Reduce Motion every arrival, fold and density change of the card is instant in every
  family (DL-115). A density change never re-creates the card (CWR-019).
gui_related: true
gui_classification_reason: This unit fixes which card facts may move behind Expand or into the hover card, and how the card's motion varies by theme family.
depends_on: [CWR-019]
unblocks: []
acceptance_criteria:
  - A collapsed card or receipt reaches Open Panel, Message and More through Expand.
  - The participant count moves into the hover card only below 520 px of card width.
  - A completed, cancelled or failed run's Message is disabled in More with its printed reason on every face.
  - Under Reduce Motion the card's changes are instant in every theme family.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: card_hides_action_without_route
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-123 (card p05, E-05), DL-113 (card n04, E-22), DL-115 (card n06, E-25)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p05, n04, n06"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 5.7, 7.1, 7.2, 7.9"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-03 (WAIT part)"
preserved_exact_tokens:
  - "Expand"
  - "520 px"
  - "motion personality"
  - "Reduce Motion"
negative_constraints:
  - Do not drop a card fact or action that is not reachable through Expand or the hover card.
  - Do not invent per-family motion values in this owner.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-036 - Activity Team List And Helper Wording

```yaml
plan_unit_id: CWR-036
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Clicking the Activity domain chip of Crew, Chat Room, BrainStorm or Review reveals the newest card
  of that kind in the thread. The chip's hover card lists at most four runs, each with its kind mark,
  its card title, its one status sentence and its clock, plus a row that shows the rest in Activity;
  clicking a hover row keeps the existing route, which pins Activity and selects that run in
  Activity Detail. For these four kinds Activity Detail shows a compact body (DL-122): the run's
  title and status sentence, its current step, a short team list with one row per participant (its
  mark, its name and one state word, plus a requested-versus-effective line only when they differ),
  and Open Panel and Message. The body never repeats the whole card or the kind's board; the full
  card-and-grid content is one activation away in the run view (CWR-020). This is a scoped exception
  to the 2026-09-08 rollback to native cards and grids (APR-060) for these four kinds only. Team rows
  stay clickable across the whole row (section 4.3). On screen the people in a run are called
  helpers, and reviewers in Review; participant stays the term in records, commands, events and this
  document (DL-124). The composer ribbon therefore reads, for example,
  `To: BrainStorm · Provider Architecture · 4 helpers`, and a user message sent to a Chat Room carries
  a meta line such as `Sent to the room · 3 replies`; no read marker is shown, because this owner
  defines none.
gui_related: true
gui_classification_reason: This unit fixes the Activity chip route, hover card, compact Activity Detail body and the on-screen word for participants.
depends_on: [CWR-020]
unblocks: []
acceptance_criteria:
  - The chip reveals the newest card of its kind, and hover rows still route to Activity Detail.
  - Activity Detail for the four kinds shows the short team list and never the whole card.
  - Screens say helpers (reviewers in Review) while records keep participant.
  - No read marker appears on a collaborative message.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: activity_detail_duplicates_run_view
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-122 (card p04, E-04), DL-124 (card p06, E-06)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p04, p06"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.9 (IMPACT A1-40), 7.13 (G-24), 9.1"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-05, B-CW-06"
preserved_exact_tokens:
  - "Activity Detail"
  - "helpers"
  - "participant"
  - "4 helpers"
  - "3 replies"
negative_constraints:
  - Do not repeat the run view's full content in Activity Detail.
  - Do not rename participant in records, commands or events.
  - Do not show a read marker.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-037 - Coordinator Specification, Coordinator-Authored Parts And The Lead's Own Work

```yaml
plan_unit_id: CWR-037
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  coordinator_spec on CollaborativeDefinition is typed as {kind, participant_slot_id?,
  requested_provider_id?, requested_account_id?, requested_model_id?, requested_persona_id?}, with
  kind closed as `parent_assistant | participant_slot | dedicated_model`. parent_assistant is this
  chat's assistant; participant_slot names one of the run's participant slots, which then leads and
  also does a part; dedicated_model adds one lead with its own requested identity and cost. The Crew
  sheet's Coordinator choice writes it, and a Chat Room's Moderator row, with its model and Persona,
  writes the same field for the room. In a Crew the coordinator authors each assignment's expected
  output and its dependencies when it splits the job (DL-128); the sheet does not ask for them. They
  are stored on the assignment records, shown in the run view, and open to the user's question; a
  correction to one is recorded with its evidence and never silently replaces the earlier text.
  The Crew's former "shared versus private scratch" choice is the shared notes row
  (shared_notes_policy, CWR-032). No participant approves its own work: when coordinator_spec kind is
  participant_slot, the lead's own part is checked by this chat's assistant and never by the lead
  itself (DL-132). The participant_slot choice is offered only where the runtime enforces that
  check; elsewhere the sheet shows it disabled with its reason.
  The lead of a saved crew (Plans/Models_System.md#MS-097) is this coordinator: the Crew sheet opens with kind
  participant_slot and the slot of the lead. Where participant_slot is not offered, it opens with parent_assistant and says that
  the lead cannot lead here and why. A saved crew with Nobody as lead opens with parent_assistant and without that
  sentence, whatever the setting says. The setting assistant.multi_agent.crew.coordinator is the start value for a crew
  without a saved list.
gui_related: true
gui_classification_reason: The Crew sheet's Coordinator choice, the Chat Room Moderator row and the run view's parts read this contract.
depends_on: [CWR-004, CWR-032]
unblocks: []
acceptance_criteria:
  - coordinator_spec takes only the three kinds and carries the slot or requested identity each needs.
  - The Crew sheet asks for no expected outputs or dependencies; the coordinator's are visible in the run view.
  - A corrected expected output keeps its earlier text and the correction's evidence.
  - A lead that also does a part never checks its own part; this chat's assistant does.
  - "A saved crew has Tester as lead: the sheet opens with Tester as Coordinator, and coordinator_spec names Tester's slot. Wrong: it opens with this chat's assistant because the setting for new crews says so."
  - "A saved crew has Nobody as lead: the sheet opens with this chat's assistant as Coordinator, and coordinator_spec has kind parent_assistant. Wrong: it names the slot of the first member."
  - "No crew list is saved: the sheet opens with the coordinator of the setting. Wrong: a lead is shown that nobody chose."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: coordinator_self_approval
reasoning_tier: high
context_scope: crew_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/orchestrator-subagent-integration.md
node_compile_hint:
  mode: crew_protocol_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-128 (card p10, E-14), DL-132 (card p17, E-34)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p10, p17"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.1, 8.3, 12 (D-17)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-07, B-CW-10 (Moderator part)"
preserved_exact_tokens:
  - "coordinator_spec"
  - "parent_assistant | participant_slot | dedicated_model"
  - "participant_slot_id"
  - "shared_notes_policy"
negative_constraints:
  - Do not let a lead check its own part.
  - Do not ask for expected outputs or dependencies on the Crew sheet.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-038 - Crew Auto Settings Row, One-Command Commit And Kind Entry Points

```yaml
plan_unit_id: CWR-038
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  The Multi-Agent submenu of section 5.3 gains a Crew Auto settings… row directly under the Crew Auto
  check, and Manage Defaults… keeps its name and its route to the Settings manager (DL-119). Crew Auto
  settings… dispatches cmd.chat.crew_auto.open_config, whose surfaces are the multi-agent menu and the
  Crew sheet's own link to the Crew Auto sheet (workflow_modal); route success is still not enablement.
  The Crew Auto sheet's primary is one click and one command: it dispatches cmd.chat.crew_auto.set once,
  and CrewAutoSetRequest carries the Crew Auto rules (the criteria of section 5.3 and CWR-021) together
  with the Crew Auto team, which the command commits through the project Settings transaction that
  MODAL-006..008 requires. No second dispatch commits part of them, and where the values are stored stays
  the Settings owner's. Review and BrainStorm keep their entry points, Review through the primary mode
  menu and its sidecars and BrainStorm through Deep Plan (CWR-017): canon adds no wand row for either.
  CrewAutoSetRequest names its scope, closed as `project | thread` (DL-120, 2026-09-27): the Crew Auto
  sheet's primary sends project, which commits the rules and the team and turns Crew Auto on for the
  project; a chat's Crew Auto check sends thread, which writes only that chat thread's crew_auto_override,
  true or false, while null or absence inherits the project value. Turning Crew Auto on for the project
  leaves one line only in the chat where the user turned it on, worded for the project (DL-135, DL-138):
  Crew Auto is on for this project. A change in project Settings adds no line to a chat, and a chat whose
  override is off adds no line. The note is owned by this document. It records the setting change and is
  not a run, a card, an Activity entry or Usage; its Change control opens the Crew Auto sheet through
  cmd.chat.crew_auto.open_config from the crew_auto_receipt surface. Saving rules while Crew Auto is
  already on for the project, and changing one chat's check, add no note. When untouched on-by-default
  Crew Auto first starts a Crew for the project, that run leaves one line with a link to Crew Auto
  settings…; it does not require a confirmation sheet before Start (DL-138). This first-run line reports
  the automatic run and is distinct from the line that reports the user turning the project setting on in
  a chat. CWR-045 adds the explicit app-thread configuration commit variant to the same command family,
  carrying rules/team plus activation for that real thread and one saved revision. Existing thread check
  still changes only the nullable override; a Project-scoped save remains a Project transaction. App
  configure/enable note says Crew Auto is on for this chat. No client picks Project scope by default when
  project_id is null or adds a second command dispatch.
gui_related: true
gui_classification_reason: This unit fixes the Multi-Agent menu rows, the Crew Auto commit and the entry points of Review and BrainStorm.
depends_on: [CWR-004, CWR-021]
unblocks: []
acceptance_criteria:
  - "A Settings change and an overridden-off chat add no Crew Auto is on for this project line."
  - "The Multi-Agent submenu shows Crew Auto settings… under the Crew Auto check and keeps Manage Defaults…."
  - "Crew Auto settings… dispatches cmd.chat.crew_auto.open_config and never changes the check state."
  - "One activation of the Crew Auto primary dispatches exactly one cmd.chat.crew_auto.set carrying the rules and the team."
  - "Review and BrainStorm have no wand rows in canon."
  - "Turning Crew Auto on for the project leaves exactly one Crew Auto is on for this project line in that chat and creates no run or card."
  - "A chat's check sends scope thread and never changes the project value."
  - "The first automatic Crew under the factory-on default leaves one settings link after Start and requires no confirmation sheet."
  - "App-thread configure-and-enable is one discriminated same-owner transaction distinct from the override-only check; one app note uses Crew Auto is on for this chat."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: crew_auto_split_commit
reasoning_tier: standard
context_scope: crew_protocol
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: crew_protocol_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "Plans/Decision_Log.md DL-119 (card p01, E-01)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p01"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.2 (D-3, G-27), 8.15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-08 (E-01 part), B-CW-17, B-CW-24 (REV-10 and REV-11 parts)"
  - "Plans/Decision_Log.md DL-120 (card p02, E-02), per the design lead's ruling of 2026-09-27"
  - "Plans/Decision_Log.md DL-135 (card p11, E-15), option A, Keep the note, worded for the project"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS-20260927-final.json sha256:33d13386f28fc5f667fd1df85ba9cb70eefff7eb43c92723e14cefa08237aaf5 p11 (answered 2026-09-27T21:37:48Z)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-08 (E-15 part), B-CW-18, B-CW-24 (REV-10 crew_auto_receipt)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "crew_auto_override"
  - "Crew Auto settings…"
  - "Manage Defaults…"
  - "cmd.chat.crew_auto.open_config"
  - "CrewAutoSetRequest"
  - "workflow_modal"
  - "project | thread"
  - "Crew Auto is on for this project"
  - "crew_auto_receipt"
negative_constraints:
  - Do not rename Manage Defaults….
  - Do not let a chat's check change the project value.
  - Do not post a Crew Auto note as a run, a card or Usage.
  - Do not commit the Crew Auto rules and team through two dispatches.
  - Do not add wand rows for Review or BrainStorm.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-039 - Team Presets Per Kind

```yaml
plan_unit_id: CWR-039
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Start from a team offers a built-in catalog of team presets for each kind: Crew, Chat Room, BrainStorm
  and Review (DL-117). A preset is {id, label, helper, rows, config_overrides}: rows have the shape of
  participant specs (role, requested model, requested Persona, additive role and, for Review, the
  reviewer's focus), and config_overrides are definition fields the sheet exposes. Choosing a preset only
  prefills the draft (CWR-018); it never writes a definition, a Settings value or a run, never adds a
  specialist where specialists are refused (CWR-028), and never raises a cap or a limit beyond what the
  sheet itself allows. The built-in presets are, for Crew, Build and check, Split a big change and Try it
  two ways; for Chat Room, Quick opinions, Debate and Deep dive; for BrainStorm, Balanced four, Quick
  call and Wide search; for Review (DL-117, as the design lead named them on 2026-09-27), Careful review
  · Security, Bugs and Tests (3 reviewers), Quick check · one reviewer, and Deep audit · 5 reviewers, one
  of them a Critical Advisor. Careful review is Review's default preset: its three reviewers take the
  Security, Bugs and Tests focus roles (CWR-025), and it is the preset a Review sheet shows as applied
  when it opens without a saved default roster. Preset rows use the Personas registered for team use in
  Plans/Personas.md: Product Manager, Architect, Implementer, Reviewer, Critical Advisor and Wonderer
  (DL-133). Grill Me is a methodology Skill and never a Persona, so a preset turns it on only through the
  Grill Me switch and never as a row (CWR-028; amended 2026-10-16, DL-218). A saved default roster is the
  Settings owner's and is not part of this catalog. When a preset row leaves its requested model unset,
  initialize it using CWR-002: Review from Checking finished work, Crew from Everyday building, other
  rows from Everyday model. Persona identity never sets a model. Explicit preset/sheet requests and
  frozen rosters remain invocation-owned, not Persona or global helper defaults.
gui_related: true
gui_classification_reason: This unit defines the Start from a team catalog each sheet offers.
depends_on: [CWR-018, CWR-028]
unblocks: []
acceptance_criteria:
  - Every kind, Review included, offers Start from a team.
  - A preset changes only the draft.
  - Preset rows use only Personas registered for team use, and a preset turns Grill Me on only through its switch, never as a row.
  - Review offers Careful review, Quick check and Deep audit, and Careful review is its default preset.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: preset_writes_state_or_uses_unregistered_persona
reasoning_tier: standard
context_scope: collaborative_configuration
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Personas.md
node_compile_hint:
  mode: collaborative_configuration_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-133 (card p18, E-35), DL-117 (card n08, E-37)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f p18, n08"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.0, 8.1, 8.3, 8.4, 8.5"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-26"
  - "Design lead ruling of 2026-09-27 naming the Review presets DL-117 asked for, relayed in the G1 follow-up task"
preserved_exact_tokens:
  - "Start from a team"
  - "config_overrides"
  - "Critical Advisor"
  - "Grill Me"
  - "Careful review"
  - "Quick check"
  - "Deep audit"
negative_constraints:
  - Do not let a preset write a definition, a Settings value or a run.
  - Do not use a Persona that is not registered for team use.
  - Do not treat Grill Me as a Persona.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-040 - Live Helper Text In The Lanes

```yaml
plan_unit_id: CWR-040
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  While a participant or the coordinator is writing a message, its lane shows that message in
  progress, live, word by word (DL-137): in the card's lane line for each of the at most three lanes
  the card shows, and in the run view's Conversation tab and the writer's own transcript. It reuses
  the assistant reply streaming instead of defining a second streaming model: the text is the helper
  message in progress of Plans/Executor_Protocol.md EP-129..EP-131, presented over the stream
  vocabulary of EP-128, and its words are released with the reply pacing of ACD-470, which never
  delays, reorders or drops text. Lanes folded into the +N more row stream nothing on the card, and
  several lanes may stream at once. The streamed text is presentation of a message in progress,
  never a second record. The finished message lands once, whole (EP-130), and from then on the lane
  quotes it through quote_source_id (CWR-030); the settled lane shows the same text as the last
  streamed frame. A message in progress that does not finish, because its attempt is cancelled,
  fails, times out or is replaced, leaves the lane and is never quoted; the lane then shows the
  participant's outcome and its last complete quote, if it has one (EP-131). The lane's state and
  verb come from the activity projection's participant or coordinator row (CWR-030); streamed
  words never change the verb,
  and raw tool output is never shown as the helper's words. A provider tier that reports no
  streaming events shows the helper's message whole when it lands and never pseudo-streams it.
gui_related: true
gui_classification_reason: This unit defines the live text a person sees in a collaboration card's lanes and in the run view while helpers write.
depends_on: [CWR-030, EP-129, EP-130, EP-131, ACD-470]
unblocks: []
acceptance_criteria:
  - The coordinator lane reads the coordinator activity row, including when the coordinator is not a participant.
  - A lane of a participant that is writing shows its message in progress, and its text only grows until the message lands or is discarded.
  - The landed message is written once and its text equals the last streamed frame.
  - A message in progress that does not finish leaves the lane and is never quoted.
  - Streamed words never change the lane's verb.
  - A provider tier without streaming events shows the message whole and never pseudo-streams it.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: live_helper_text_persisted_or_quoted
reasoning_tier: high
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Executor_Protocol.md
  - Plans/assistant-chat-design.md
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c (DL-138)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 7.3, 7.4"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 B-CW-22, B-CW-21"
  - "Plans/Decision_Log.md DL-137 (card p14, E-31)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS-20260927-final.json sha256:33d13386f28fc5f667fd1df85ba9cb70eefff7eb43c92723e14cefa08237aaf5 p14"
preserved_exact_tokens:
  - "coordinator row"
  - "message in progress"
  - "word by word"
  - "never a second record"
  - "quote_source_id"
  - "+N more"
negative_constraints:
  - Do not define a second streaming model for helpers.
  - Do not persist, deliver or quote a message in progress.
  - Do not pseudo-stream a message whose provider reported no streaming events.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Executor_Protocol.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Working_Notebook.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Personas.md, ContractName:Plans/Decision_Log.md

## Wonderer And Grill Me Addendum (2026-10-16)

On 2026-10-16 Jared settled how Wonderer and Grill Me work inside Crew, BrainStorm and Chat Room (DL-218). Wonderer is adapted from the Hermes `wonderer` profile, but here it runs alongside the run and feeds its leads to the agents, who decide what is worth exploring. Grill Me is the `grilling` skill: a switch that makes the participant already talking to the user interview the user, never a participant of its own. Section 9 carries the prose; these units fix it. The decision record and pinned copies of both sources are in `/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/`.

### CWR-041 - Wonderer Runs Alongside And The Agents Decide Its Leads

```yaml
plan_unit_id: CWR-041
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  In a Crew, BrainStorm or Chat Room the Wonderer runs alongside the agents, who decide which leads
  to explore (DL-218). It explores the topic in fresh context with read-only search and read tools,
  never reads a private working slice or blind proposal, never writes, requests provisioning or
  starts execution. The first pass starts with the run; in BrainStorm it runs during Intake before
  blind proposals take the concurrency. Further passes require an addressed request from a core
  participant, coordinator, moderator or user, with at most two further delivered passes; a failed,
  timed-out or unavailable further attempt consumes neither repeat, and retrying it keeps its
  further-pass number, 2 or 3, with a new attempt identity. A failed first pass is never retried by
  itself; a pass requested after it is a further pass numbered 2 and counts toward the two when
  delivered. A further-pass request after synthesis starts begins nothing and returns
  CollaborationMessageResult with lead_admission_closed and a null collaboration_message_id, without
  delivering the addressed request. A later pass queues behind core work when no slot is free. Each
  pass works three or four SS-037 angles, aims for three to five leads and delivers at most five,
  stopping earlier with fewer or none when the method's stop signals come first. A pass with six or
  more leads fails WondererPass's five-lead limit, is refused with invalid_request and is not
  delivered. Every delivered
  pass is a WondererPass with outcome leads or no_new_leads, one progressive-disclosure artifact
  (WONV-008) and one Wonderer transcript message. Every lead is a WondererLead with an angle, a
  one-sentence tether to the seed and at least one source; untethered drift and unsourced leads are
  dropped. All core participants and the coordinator or moderator receive the summary and read
  angles and dossiers on demand. Every lead is a hypothesis until explored. The agents decide
  explore, use or set_aside with a non-whitespace reason and recorder: the coordinator records
  BrainStorm leads from the Debate if delivered by then, Crew leads while splitting, and later leads
  on delivery; the room moderator records leads on delivery between turns. An explored lead ends
  substantiated with evidence and a null set_aside_reason, or set_aside with a non-whitespace
  reason; use stays labeled a hypothesis. The Wonderer takes no debate or room turn, never argues,
  votes, disposes or sends its own leads to research. Check it, cmd.collaboration.research_lead,
  sends any lead to research in all three kinds whatever its disposition;
  cmd.brainstorm.research_lead remains its one-to-one BrainStorm compatibility alias. Checking a
  lead already in research returns the same operation and starts no second attempt. In BrainStorm
  every pass is withheld until every blind proposal is in and released at Normalize or later
  delivery; Debate starts after first-pass delivery or its recorded failed, timed-out or unavailable
  outcome. Explored leads are researched in Evidence or on later delivery. BrainStorm synthesis and
  a Crew's final synthesis are unavailable with a stated reason while a pass is in flight, any lead
  is undecided or lead research is in flight; a synthesis request dispatched while any of the three
  holds is refused with run_state_invalid, commits nothing and leaves lead admission open. Starting either closes further-pass and Check it
  admission with lead_admission_closed and binds synthesis and publication to the starting lead and
  research revision. Their result lists every lead with its disposition and reason. A Crew receives
  the first pass before splitting, explored leads become read-only exploration assignments, and
  Wonderer gets no assignment. A Chat Room never waits for a pass: round 1 starts on time, the first
  pass joins between turns whenever delivered, and its summary lists every delivered lead with
  disposition and reason or not taken up.
gui_related: false
gui_classification_reason: Runtime protocol, records and gates; CWR-043 owns how they are shown.
depends_on: [CWR-008, CWR-028, CWR-031]
unblocks: [CWR-043]
acceptance_criteria:
  - "Every delivered lead has an angle, tether and source; dispositions and set-aside reasons contain non-whitespace text."
  - "Thin and empty delivered passes are valid, six leads are refused, and only delivered further passes consume the two repeats."
  - "The first BrainStorm pass runs in Intake; later passes queue behind core work, and every pass remains blind until all proposals are in."
  - "Dispositions are recorded from Debate, while splitting or on later delivery as specified, with no wait until synthesis."
  - "BrainStorm and Crew synthesis wait for passes, dispositions and research, then atomically close admission and bind the starting revision."
  - "Check it coalesces in-flight research and returns lead_admission_closed after synthesis starts."
  - "A room starts round 1 on time, admits a delivered pass between turns and never waits for Wonderer."
  - "Wonderer never votes or self-dispatches research; the BrainStorm command remains a one-to-one alias."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/wonderer-grill-verify.mjs" (5.6 Pro concept behaviour check; the Wonderer engine rules this unit states).
risk_class: wonderer_converges_or_contaminates_blind_phase
reasoning_tier: high
context_scope: wonderer_and_grill_me_roles
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Skills_System.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/UI_Command_Catalog.md
  - Plans/collaborative_workflows_contracts.schema.json
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/sources/hermes-profiles-wonderer-AGENTS.md sha256:b2699abdbf7b7952e1895012accecd8d468940f4d3ca9c1d1201fecd44a36477 (Hermes wonderer profile at 867a555e13; source lineage, adapted)"
preserved_exact_tokens:
  - "WondererPass"
  - "WondererLead"
  - "explore"
  - "use"
  - "set_aside"
  - "substantiated"
  - "cmd.collaboration.research_lead"
  - "cmd.brainstorm.research_lead"
  - "not taken up"
negative_constraints:
  - Do not let a core participant read a Wonderer pass during blind proposals.
  - Do not let the Wonderer vote, argue, take a turn, or send its own leads to research.
  - Do not start synthesis with an undecided lead.
  - Do not block a Chat Room on a lead.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

### CWR-042 - Grill Me Is A Switch That Grills The User

```yaml
plan_unit_id: CWR-042
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Grill Me is the definition's grill_me_enabled switch, never a participant, model, Persona, roster
  row, wave slot or vote (DL-218). The participant already talking to the user loads SS-038: the
  Crew coordinator initially before the split, room moderator initially before round 1, and
  BrainStorm coordinator during Intake before blind proposals. When enabled mid-run it starts at the
  next round, assignment or phase boundary; work already running continues. Only the step using new
  answers waits for that session's current agreement Confirm. It interviews only the user, and no
  agent answers a user decision. Each round asks the whole design-tree frontier of decisions whose
  prerequisites are settled, numbered and each with a recommended answer that yes accepts, then
  waits for the answers and recomputes. Puppet Master offers no one-question-at-a-time setting;
  every round asks the whole frontier. Dependent decisions belong to later rounds. I don't know
  removes that decision from the frontier and lists it as open in What we agreed until the user
  reopens it. Facts go to research, never to the user; only dependent questions wait and the routed
  set is recorded in the run's single QuestionBank. If all remaining questions wait on research, the
  interview says it is looking things up, waits and recomputes when research returns. Prior answers
  are reused. A Crew or Chat Room QuestionBank opens when Grill Me is first turned on; earlier
  needs-you prompts are not charged to it. BrainStorm uses base plus extension; Crew and Chat Room
  use baseline 0 with extension as the whole maximum, keyed by collaboration_run_id, with
  QMAX-005..007 charging and QMAX-014..015 typed exhaustion. The session ends by itself only when no
  decision is ready, no fact research is pending and no branch is unsettled. A decision left open,
  and every decision that depends on it, is listed as open in What we agreed and does not count as
  an unsettled branch. Wrap up and the maximum also end it with open items listed. Each session,
  including a later decision round, ends in its own What we agreed with every answer and open item,
  Confirm and Keep going. Confirm gates only the step needing that session's answers; a later
  session needs a fresh Confirm. Keep going preserves answers and the same counter within the
  maximum. With Grill Me off, a decision only the user can answer reaches the user through the
  ordinary needs-you prompt (DL-138). Grill Me cannot mutate the project, start execution or approve
  anything.
gui_related: false
gui_classification_reason: Runtime interview protocol; CWR-043 owns how it is shown.
depends_on: [CWR-008, CWR-028]
unblocks: [CWR-043]
acceptance_criteria:
  - "Grill Me adds no participant or Persona and asks only the user, with no one-question-at-a-time setting."
  - "Only questions with settled prerequisites share a round; research blocks only dependent questions."
  - "An empty ready frontier with pending fact research remains waiting and recomputes on return."
  - "I do not know leaves the decision open without repeating it; automatic completion also requires no unsettled branch. A decision left open, and every decision that depends on it, is listed as open in What we agreed and does not count as an unsettled branch."
  - "Initial proposals, split or round 1 wait for the initial Confirm; mid-run activation waits at the next boundary and gates only the consuming step."
  - "Each later decision session has its own agreement and fresh Confirm, preserving one counter and running work."
  - "Wrap up and typed exhaustion show all open items without confirming them."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/wonderer-grill-verify.mjs" (5.6 Pro concept behaviour check; the Grill Me frontier, What we agreed, Confirm, Keep going and Wrap up rules).
risk_class: grill_me_answers_for_the_user
reasoning_tier: high
context_scope: wonderer_and_grill_me_roles
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Skills_System.md
  - Plans/Assistant_Plan_Runtime.md
  - Plans/collaborative_workflows_contracts.schema.json
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/sources/mattpocock-skills-productivity-grilling-SKILL.md sha256:befdff1e27a1dfe2a294d5871169ac1afe16d983911daa4f32627514a48c1e15 (grilling skill at 49dd158d10; source lineage)"
preserved_exact_tokens:
  - "grill_me_enabled"
  - "Wrap up"
  - "Confirm"
  - "Keep going"
  - "needs-you prompt"
negative_constraints:
  - Do not give Grill Me a participant, model, Persona or vote.
  - Do not put a user decision to another agent or let an agent answer it.
  - Do not act on grilling answers before Confirm.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Skills_System.md
```

### CWR-043 - How Wonderer And Grill Me Show In Cards, Run Views And Sheets

```yaml
plan_unit_id: CWR-043
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Each Wonderer pass, including an empty pass, appears once as a Wonderer transcript message opening
  its artifact and listing its leads (DL-218). Each lead row shows its angle, tether as how it
  connects to the topic, source, reason and recorder. Its disposition maps to waiting for the team
  when undecided, exploring for explore, using for use and set aside for set_aside; a research
  result overrides the displayed status with supported for substantiated or not supported for
  research set_aside, while preserving the disposition and its reason. Check it appears while the
  run admits requests. Participant messages that take up a lead link to it. The Wonderer lane reads
  exploring during an admitted pass, queued when a later pass is queued behind core work, and the
  lead count after delivery, never waits its turn. The card counts explored, used, set-aside and
  undecided leads. The run view and BrainStorm Wonderer workspace list every pass, reason and
  research result. Every withheld BrainStorm pass says its ideas are held until all proposals are
  in. Write the plan states why it is unavailable while a pass is in flight, a lead is undecided or
  research is in flight; once synthesis starts, further-pass and Check it controls report
  lead_admission_closed. A Chat Room's first pass joins between turns without holding round 1.
  Wonderer stays in the specialists wing. Grill Me has no seat, lane or row: its coordinator or
  moderator carries the Grill Me mark and a grilling lane with round number, or says it is looking
  things up while the remaining frontier waits on research. The shelf names who will interview the
  user. The ordinary questionnaire shows numbered questions with preselected recommended answers,
  one action to accept the whole round, and Wrap up. Each session ends in one What we agreed card
  listing answers and open items, Confirm and Keep going. Mid-run or later sessions gate only the
  step needing their freshly confirmed answers, while running work continues.
gui_related: true
gui_classification_reason: This unit fixes what the transcript, run cards, run views and sheets show for Wonderer and Grill Me.
depends_on: [CWR-019, CWR-020, CWR-041, CWR-042]
unblocks: []
acceptance_criteria:
  - "Every pass and lead has one transcript presentation, including truthful empty deliveries and visible reasons."
  - "The Wonderer lane uses queued for capacity waits and never waits its turn."
  - "Disposition set_aside shows set aside, while research set_aside shows not supported without losing disposition lineage."
  - "Write the plan states each blocking reason and synthesis closes further lead admission."
  - "No Wonderer delivery blocks room round 1; research waiting has truthful questionnaire feedback."
  - "Every grilling session shows whole-frontier recommendations, accept-the-round, Wrap up and its own What we agreed with Confirm and Keep going."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: wonderer_or_grill_me_misrepresented
reasoning_tier: standard
context_scope: collaborative_surfaces
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: collaborative_surface_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DEFAULTS-APPROVED.md sha256:f199f188e3e4b1ecd5474a1bc2f87c2d5156863909eb9de9cc3ee9fcb7bfd5be"
preserved_exact_tokens:
  - "Check it"
  - "Wrap up"
  - "What we agreed"
  - "waits its turn"
negative_constraints:
  - Do not draw Grill Me as a seat, lane or row.
  - Do not show a Wonderer lead as a fact before it is supported.
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Skills_System.md, ContractName:Plans/Personas.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Decision_Log.md

## Chat Room Rounds Addendum (2026-10-21)

On 2026-10-21 Jared decided that a Chat Room runs its rounds by itself, and that a Pause between rounds option brings back the wait after every round for anyone who wants it (DL-231). Section 6.3 carries the prose; this unit fixes it.

### CWR-044 - Chat Room Rounds Run By Themselves, With Pause Between Rounds

```yaml
plan_unit_id: CWR-044
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  A Chat Room runs its rounds by itself (DL-231). Starting the room starts round 1: the setup
  sheet's Start is the user's go, and there is no separate Ask Everyone step. With Grill Me on, the
  moderator grills the user first and round 1 starts by itself once the user confirms What we agreed
  (CWR-042); a room never waits for the Wonderer (CWR-041). A round ends when every participant has
  taken its turn under the active turn policy, and the room then starts the next round under the
  same policy, until its last configured round or until its stop condition (stop_condition) is met.
  Automatic pacing removes no existing permission, needs-you or Grill Me gate, including every
  later session's current What we agreed Confirm; only dependent work waits, and eligible round
  progression continues automatically after the gate clears (CWR-031, CWR-042).
  These round starts are the room's own progression and dispatch no command, just as a scheduled
  message's dispatch is not a user command; each round still uses the turn policy's deterministic,
  recorded participant order. With Pause between rounds off, completing a round creates no user
  pacing wait and needs no Next Round click. A room between two automatic rounds reads as live when
  no existing user gate or manual pause requires attention. ask_everyone_once still asks each
  participant exactly once and then stops.
  Pause between rounds is the definition's pause_between_rounds, a boolean that is false by default;
  its Settings default is assistant.multi_agent.chat_room.pause_between_rounds. It is set on the
  Chat Room setup sheet and can be switched while the room runs from the room's card
  (chat_room_card) and its run view (chat_room_panel) through cmd.collaboration.reconfigure with the
  change set_pause_between_rounds, the way Grill Me is turned on mid-run: the change bumps the
  definition revision under the expected-revision check and writes one system transcript entry. It
  takes effect at the next round boundary and never cancels a turn. Turned on during a round, that
  round finishes and the room then waits; turned off while the room waits between rounds, the next
  round starts at once subject to existing gates. Like every control that changes a run, it is
  actionable in only one place at a time (CWR-020). With it on, the room enters waiting after every round but its last, shows
  Round N done as the user's move, and offers Next Round, Summarize Now and End discussion. Next
  Round is cmd.chat_room.next_round, the user's command, and it starts exactly one round.
  After the last configured round, or when the stop condition is met first, the room waits as
  CWR-024 says and never finishes by itself (DL-138); Add 2 more rounds starts the next round at
  once. At any time during the rounds the user can message the room (queued for the next round by
  default, or Send now into the round in progress; CWR-024, DL-112), Pause, Resume, Summarize Now,
  End discussion or Cancel. Pause holds the room at the next safe turn boundary. Resume continues
  the round in progress, and later rounds start by themselves unless Pause between rounds is on.
  Summarize Now writes the summary and does not end the room. A queued message is delivered when the
  next round starts, however that round starts.
  A Chat Room's wait between rounds while Pause between rounds is on, its wait after its last round
  or at its stop condition, its manual pause, and any Grill Me session waiting for its current
  Confirm of What we agreed have the yourmove dock tone (ACD-476). This includes the initial
  Confirm before round 1 and a session turned on mid-run before the round that needs its answers.
  Questions, approvals and failures keep the needs tone. An automatic round boundary alone creates
  no user attention; a room between two automatic rounds reads as live when no existing user gate
  or manual pause requires attention.
gui_related: true
gui_classification_reason: This unit fixes when a Chat Room starts its rounds, when it waits for the user, and what its sheet, card, run view and dock item offer for it.
depends_on: [CWR-020, CWR-024, CWR-031, CWR-042]
unblocks: []
acceptance_criteria:
  - "Starting a room starts round 1 with no further click; with Grill Me on, round 1 starts by itself after Confirm."
  - "With Pause between rounds off, every eligible later round starts by itself under the same turn policy, with no pacing click, until the last configured round or the stop condition; existing user gates remain in force."
  - "With Pause between rounds on, the room waits after every round but its last and shows Round N done, and one Next Round starts exactly one round."
  - "With Pause between rounds off, completing a round creates no user pacing wait. Existing permission, needs-you and Grill Me gates remain in force, including every later session's current Confirm; only dependent work waits, and eligible round progression continues automatically after the gate clears. The room still waits at exhaustion or its stop condition and never finishes automatically."
  - "Enabling Grill Me during round 2 starts its session at the next boundary while running work continues; only the round or step consuming its answers waits for its current What we agreed Confirm. Every later session needs a fresh Confirm; a prior session's Confirm cannot release it, and eligible round progression resumes automatically after the current Confirm."
  - "With Grill Me off, an ordinary needs-you question or permission request still waits for the user's answer or approval; only dependent work waits, and eligible round progression continues automatically once that gate clears."
  - "Pause holds the room at the next safe turn boundary, and Resume continues the round in progress and the automatic rounds after it."
  - "A message queued during a round is delivered when the next round starts, whether the room starts it by itself or the user presses Next Round."
  - "pause_between_rounds persists as a definition field, false by default, and the sheet's check opens from its Settings default."
  - "Switching Pause between rounds while the room runs bumps the definition revision once, writes one system transcript entry, takes effect at the next round boundary and cancels no turn; turned off while the room waits between rounds, the next round starts at once subject to existing gates."
  - "No automatic round start dispatches cmd.chat_room.next_round or any other command."
  - "ask_everyone_once asks each participant exactly once and then stops, whatever Pause between rounds says."
  - "A room between two automatic rounds publishes a live dock item when no existing user gate or manual pause requires attention. Every Grill Me session waiting for its current Confirm is yourmove; questions, approvals and failures remain needs."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/collaboration-verify.mjs" (5.6 Pro concept behaviour check; one Next Round advances exactly one round and promotes nothing)
  - node "Concepts/chat-assistant-concepts/5.6 Pro/tests/wonderer-grill-verify.mjs" --browser (5.6 Pro concept behaviour check, browser pass; automatic rounds, AR1 to AR6; Pause between rounds on the sheet and switched mid-run on the card and the panel, PB1 to PB6; the live dock between two automatic rounds, AR2)
  - >-
    provenance: gap; gap_note: no verifier tests ask_everyone_once, the definition revision bump when Pause between
    rounds is switched, or that an automatic round start dispatches no command.
risk_class: chat_room_waits_without_cause
reasoning_tier: standard
context_scope: chat_room
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/assistant-chat-design.md
  - Plans/UI_Command_Catalog.md
  - Plans/Settings_System.md
  - Plans/collaborative_workflows_contracts.schema.json
node_compile_hint:
  mode: collaborative_runtime_contract
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-231 (Jared's decision of 2026-10-21 and its refinement the same day, relayed by the Plans lead)"
  - "Plans/Decision_Log.md DL-112, DL-138, DL-218"
preserved_exact_tokens:
  - "pause_between_rounds"
  - "Pause between rounds"
  - "set_pause_between_rounds"
  - "cmd.chat_room.next_round"
  - "Round N done"
  - "assistant.multi_agent.chat_room.pause_between_rounds"
  - "yourmove"
negative_constraints:
  - Do not make a Chat Room wait for Next Round between rounds while Pause between rounds is off.
  - Do not dispatch a command for an automatic round start.
  - Do not cancel or restart a turn when Pause between rounds is switched.
  - Do not make automatic round completion alone the user's move or override an existing user gate's attention tone.
  - Do not let a room finish by itself after its last round.
owner_hints:
  - Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-231, ContractName:Plans/assistant-chat-design.md#ACD-476, ContractName:Plans/Settings_System.md

### CWR-045 - Application Collaboration And Immutable Crew Conversion

```yaml
plan_unit_id: CWR-045
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: The existing four collaboration kinds crew, brainstorm, review and chat_room accept application
  scope with project_id=null, real parent thread/Computer/run and permitted task/source/target roots. Definitions,
  immutable admitted runs, participant snapshots, transcripts, messages, artifacts, question banks and recovery
  use the one collaboration runtime. App Crew requires no Plan or Project; Deep Plan BrainStorm and Plan-bound Build
  With Crew/Build At use APR-073/074. Read-only review/blind proposals/quorum and each protocol's actual target
  checks remain. Model/account/Persona/tools and concurrency/budget limits resolve through current parent ceilings,
  freeze at admission and disclose unavailable participants rather than substituting them silently. Crew Auto for
  an app chat uses a saved thread-bound configuration initialized once from Everywhere/Computer defaults with revision
  1, the existing nullable chat override and the same pure evaluator; an uncommitted sheet or YOLO mode cannot replace
  that admission. Configure-and-enable commits rules/team/activation atomically and says Crew Auto is on for this
  chat. Changes to shared defaults do not mutate admitted rosters. Shared notebook space is this Crew's scoped scratch
  and grants no other-thread notebook access. Internal board messages keep crew/run lineage, never become a cross-project
  request bus. N25 previews finish/pause/Stop/fence of participants and creates a linked destination definition/run
  or an explicitly owner-versioned rebind with fresh authority; it never edits an admitted frozen run's scope or
  team in place. Terminal source Crew runs remain historical and are never restarted by conversion. Existing participant/Stop/restart/result
  and N24 custody/caps/retention/backup rules apply without a second board or database. CV-366/SP-351 select app
  Crew/configuration/run/AgentMessage sources and physical keys; app coordination uses app.coordination_append.v1
  and storage.coordination_append.application@1.0.0 through the same coordinator. Original Project definitions,
  keys, accepted sources and checkpoint/hash domains remain exact. Optional association rebind remains unavailable
  until its complete separate owner protocol is admitted; linked destination records are the available conversion
  design.
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- ACD-508
- SIR-055
- PS-145
unblocks: []
acceptance_criteria:
- All four existing kinds operate in explicit app context with real targets and their unchanged protocols.
- Crew Auto reads one committed revision and parent ceiling; app Build With Crew publishes PlanRun/Crew/To-Dos together.
- Conversion fences participants and board claims; invalid links quarantine and old teams/transcripts remain immutable.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#Q11-Goals-Crew; N21-N22; N24-N25
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c01
preserved_exact_tokens:
- crew
- brainstorm
- review
- chat_room
- project_id=null
- Crew Auto is on for this chat
- N25
negative_constraints:
- Do not add collaboration kinds, child Goals, app-specific runtime stores, private-memory sharing or direct cross-Project
  write authority.
- No automatically widened participant ceiling, invented model substitution or changed frozen team.
owner_hints:
- Plans/Collaborative_Workflows.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-045, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/Contracts_V0.md#CV-367, ContractName:Plans/storage-plan.md#SP-351

<a id="collaborative-event-authority-dl-090-2026-11-04"></a>
## Collaborative Event Authority Addendum (DL-090, DL-091, 2026-11-04)

This addendum is a **newly authored owner contract under DL-090** (and DL-091 for `collaboration.failed`) for exactly the 18 names of section 13: `collaboration.created`, `collaboration.started`, `collaboration.paused`, `collaboration.resumed`, `collaboration.cancelled`, `collaboration.completed`, `collaboration.failed`, `collaboration.participant_started`, `collaboration.participant_completed`, `collaboration.message_added`, `collaboration.artifact_added`, `collaboration.configuration_changed`, `brainstorm.proposal_added`, `brainstorm.vote_added`, `brainstorm.plan_synthesized`, `review.finding_added`, `review.finding_dispositioned`, `review.artifact_finalized`. DL-090 grants the Collaborative Workflows, Contracts and Storage owners a bounded technical-binding permission for these names on DL-045's terms: technical consumer, projector, checkpoint, identity, scope, replay, recovery and withdrawal bindings for behavior this document already specifies, each after a documented per-family search. That search is `reports/event-authority-20261104/DC-binding-search.md`: for each family it names the scope searched, the partial contracts found and the negative evidence for every binding defined here. Nothing here chooses a feature, a user-visible behavior, a retention or deletion policy, or which owner wins a conflict.

Nothing here admitted a family when this addendum was authored. Admission merge 2 of PNC-019 has since registered all 18: each holds exactly one row in `Plans/event_family_registry.json` at family revision 1.0.0 (DL-2255..DL-2266, DL-2152..DL-2154, DL-2371..DL-2373), one family per landing, after its own blind form-driven review (DL-090), and the ledger this addendum authored, `Plans/collaboration_event_admission.json`, records each of the 18 at `admission_status` `admitted_static_contract`. That status admits the static contract only: registry membership supplies no producer adoption or native-installation proof, native execution stays NOT_RUN, and every application edition keeps `requires_owner_adoption`, so a registered family here is a closed contract, not a running producer.

Each family has its own contract in each owner: its semantics and producer here (CWR-106 to CWR-123), its closed payload in `Plans/Contracts_V0.md` (CV-461 to CV-478), its persistence, identity, transitions, consumers, custody and withdrawal in `Plans/storage-plan.md` (SP-461 to SP-478) and its oracles in `Plans/Automated_Testing_System.md` (ATS-231 to ATS-248). The shared rules below (CWR-105, with CV-460, SP-460 and ATS-230) are mechanisms each family adopts by name in its own units; no family's binding is inferred from a sibling.

### Premise checks of the 2026-09-25 answers

The answers were re-read against today's text before they were applied:
- **DL-090.** Its 17 names are the 17 names section 13 lists today, unchanged since `1e5d9b097b`: no rename, addition or removal. The four kinds, their shared run, transcript, participants and artifacts are still one runtime (section 2.1, CWR-001). CWR-045 and DL-292 since added application scope (`project_id` null) to all four kinds; that extends where the families occur, not which names exist, and DL-300 admitted none of them. The premise holds.
- **DL-091.** `failed` is still one of the closed run states (section 2.1, section 12), and a limit stop is still `cancelled`, never `failed` (CWR-029). No event exists for a failed run, and `collaboration.failed` is added to section 13 below. The premise holds.
- **DL-092.** "Every collaborative run belongs to a chat" still holds: the definition carries the thread (section 2.1, section 12, CWR-032), in an application chat as in a Project chat (CWR-045). DL-292 supersedes DL-092 in part: collaboration history also belongs to admitted application chats, and "the chat-lifetime/deletion/hold policy is unchanged and conversion cannot erase independently retained custody". No chat auto-archives (DL-287). The lifetime therefore applies as decided. DL-092 names `RP-GOAL-THREAD-LIFETIME` subject to the Storage owner's reuse check. That landed check materializes the Chat content class as `RP-CHAT-THREAD-LIFETIME@1.0.0` in `Plans/storage_value_registry.json`; each of the 18 prepared family contracts names that object. Landed DL-404 supplies chat lifetime for run, participant, transcript, proposal and finding records in both scopes. Event admission remains separate.

### CWR-105 - Shared rules of the collaborative workflow event families

- **Producer.** `CollaborationRuntime`, newly named here, is the collaborative runtime of section 2.1 and the only producer of the 18 families. Each family's unit names its entry point. Tools (Plans/Tools.md section 15.9), provider adapters (section 16), the orchestrator's child-run lifecycle, whose `subagent.*` history DL-084 keeps, and the crew message board (DL-085) never emit them.
- **One fact, after its owner commit.** An event records exactly one owner fact that has already been committed: a definition revision, a run transition, an attempt or slot outcome, a written message, an attached artifact, or a BrainStorm or Review record. The order is the owner commit, then the append through Storage's collaboration append admission (SP-460), then the first AppendReceipt (SP-286/CV-339 `storage.first_append_receipt.resolve.v2`), then the typed result or the next protocol step. This adopts by name CV-366's ordered roles `owner_commit`, `event_append_if_admitted`, `first_receipt_custody` and `immutable_terminal_result` for both scopes. No result is reported committed, no card or Activity entry appears and no participant work is dispatched for that fact before its first receipt.
- **Prepared event.** The owner commit persists, in the same owner transaction as its record, the prepared event: its `event_id`, `idempotency_key`, `recovery_epoch`, family timestamp, `currentness_hash` and producer semantic digest (SP-460). Recovery appends exactly that prepared identity and never mints a new one. SP-460 now registers the immutable typed source holder and its family-specific schemas, without altering existing owner codecs. The source and prepared semantic request commit atomically; the source digest, required-slot snapshot, original Storage instance/epoch and recovery joins must validate before an admitted append. Native producer/install/transaction proof remains NOT_RUN.
- **Original owner joins.** Prepared admission and recovery recompute SP-460's field-level joins to original state, full roster/requiredness, nested application instance/Server/thread, original attempt, vote constraints, Plan-create output and Review vote targets/counts. Independently captured remaining owner facts cannot be replaced by caller facts or updated digests. Application source commits use SP-460's explicit V2 wrapper/reference successors while retaining the original logical record codecs and historical V1 wrapper readers.
- **Fences.** An uncertain append fences its run: no later event of that run is appended until Storage resolves the original identity. A definition event fences its `collaboration_id` the same way.
- **Scope.** Every family has two closed payload editions: project scope (`scope_kind` `project`, a real `project_id`) and application scope (`scope_kind` `application`, `project_id` null, the actual `server_id`) for the application chats of CWR-045 and DL-292. The scope is fixed when the run is admitted. This owner now explicitly adopts CV-366's application source graph for all 18 named families: the actual CollaborationRuntime commits the unchanged SP-351 typed owner and SP-460 prepared holder in one canonical transaction, appends only an admitted edition, resolves the original receipt and publishes the immutable result. Exact read/checkpoint/backup/restore/retention roles are SP-460, SP-278, SP-286 and BRS-033; application roots and Server joins are never inferred from Project context. Application payload versions keep the conservative `requires_owner_adoption` marker past their registration, which adopted no producer, while the project editions carry `existing_project_policy`; no event append is enabled here. Conversion (CWR-045's N25, CV-367) never re-scopes, moves or rewrites an event: a linked destination run records its own events, and the source run's events stay with the source chat.
- **No text in events.** No event carries user or participant text: no definition name or purpose, message body, proposal, vote, finding, dissent, waiver reason, Plan text, provider error text or tool output. Events carry identities, closed codes, counts, hashes and references (section 13's "redacted source refs"). The text stays in the record that the event's reference names, under that record's own owner and lifetime.
- **Envelope.** Section 13's envelope list maps as follows: project and thread to the EventRecord's `project_id` and `thread_id`; collaboration, run and participant identity, definition revision and currentness to the payload; the run also to the envelope's `run_id`, and a participant attempt to `attempt_id`; the actor to `actor_ref`, which names the command's actor for an event a command caused and `component:collaboration_runtime` otherwise; correlation and causation to `correlation_id` and `causation_event_id`; and the idempotency key to both (CV-460).
- **Record lifetime answer.** Run, participant, transcript, proposal and finding records in both scopes, including vote and disposition custody attached to those owners, live as long as their chat exists (Jared, E-CARDS-1 item 1c option A, recorded in landed DL-404). This replaces SP-351's app one-year rule. Chat deletion hides them immediately through the tombstone, purges unheld active bytes within 24 hours and backup bytes within 30 days; chat/legal holds postpone physical purge without restoring visibility. Shared artifacts and original receipts retain independent custody; deleting a card/message never deletes a shared artifact. The historical DL-092 quotation remains historical.
- **Retention.** Each family's records are kept as long as the run's chat exists (DL-092, with DL-292): the chat is the payload's `thread_id`, and deleting it removes the family's history under the chat deletion rule. The structured reference is `RP-CHAT-THREAD-LIFETIME@1.0.0`, materialized by the landed Storage retention contract (SP-460).
- **Compatibility.** No family has an alias. The six Crew lifecycle families retired by DL-087 are never aliased, mapped or back-filled into these families. Migration (section 17, MIG-021) appends no event for converted, synthesized or unrecoverable state, and a run that ran before its families were admitted has no recorded history; none is synthesized afterwards.
- **Precedence.** For the 18 names, CWR-106 to CWR-123 govern over earlier general text that names them (section 13's envelope sentence and the candidate inventory of Plans/Commands_System.md). They add no command, run state, run kind, setting or presentation.

```yaml
plan_unit_id: CWR-105
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for the 18 collaborative workflow event families of section 13,
  prepared before admission; all 18 are registered at family revision 1.0.0 in admission merge 2 of PNC-019
  (DL-2255..DL-2266, DL-2152..DL-2154, DL-2371..DL-2373) with no producer adopted. CollaborationRuntime is their only producer; Tools, provider adapters, the
  child-run lifecycle and the crew board never emit them. Each event records one owner fact after its owner
  commit: owner commit with the prepared event, append through storage.collaboration_append.v1, first
  AppendReceipt through storage.first_append_receipt.resolve.v2, then the typed result, adopting CV-366's
  ordered roles. Recovery appends only the prepared identity. An uncertain append fences its run. Each family
  has a project edition and an application edition; the application source graph is
  adopted explicitly here under CV-366 with SP-460 source custody; conversion never moves or rewrites events. Events
  carry no user or participant text. Records are kept as long as the run's chat exists under DL-092 and
  DL-292, with RP-CHAT-THREAD-LIFETIME@1.0.0 materialized in the Storage registry. No alias, no back-fill of the
  retired crew families and no event for migrated state. Original source facts join field by field under
  SP-460, including nested application instance/Server/thread, roster/requiredness, attempts and owner
  outputs. Explicit V2 physical wrappers preserve the logical codecs and closed V1 historical readers.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [DL-090, DL-091, DL-092, DL-292, CWR-001, CWR-045, CV-366]
unblocks: []
acceptance_criteria:
  - "Only CollaborationRuntime appends the 18 families, and only after the owner commit of the fact each records."
  - "No typed result, card, Activity entry or dispatched work precedes the first receipt of the event that records its fact."
  - "Recovery appends only a prepared identity persisted with the owner record and never mints a new one."
  - "No application payload is appended before the owner adopts the CV-366 application source graph, and conversion never re-scopes or rewrites an event."
  - "No event carries user or participant text, and no retired crew family is aliased or back-filled."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: collaborative_event_producer_or_scope_drift
reasoning_tier: high
context_scope: collaborative_event_authority_shared_rules
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
  - "Plans/Collaborative_Workflows.md#13-events"
preserved_exact_tokens:
  - "CollaborationRuntime"
  - "storage.collaboration_append.v1"
  - "storage.first_append_receipt.resolve.v2"
  - "requires_owner_adoption"
  - "RP-CHAT-THREAD-LIFETIME"
negative_constraints:
  - "Do not admit, register or emit any family through this unit."
  - "Do not carry user or participant text in an event."
  - "Do not mint a new event identity in recovery, re-scope an event in conversion, or alias a retired crew family."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-090, ContractName:Plans/Decision_Log.md#DL-091, ContractName:Plans/Decision_Log.md#DL-092, ContractName:Plans/Decision_Log.md#DL-292, ContractName:Plans/Contracts_V0.md#CV-460, ContractName:Plans/storage-plan.md#SP-460, ContractName:Plans/Automated_Testing_System.md#ATS-230, ContractName:Plans/Contracts_V0.md#CV-366

<a id="collaboration-event-collaboration-created"></a>
**Settled record custody:** Run, participant, transcript, proposal and finding records in both scopes, including vote and disposition custody attached to those owners, live as long as their chat exists (Jared, E-CARDS-1 item 1c option A, recorded in landed DL-404). This replaces SP-351's app one-year rule. Chat deletion hides them immediately through the tombstone, purges unheld active bytes within 24 hours and backup bytes within 30 days; chat/legal holds postpone physical purge without restoring visibility. Shared artifacts and original receipts retain independent custody; deleting a card/message never deletes a shared artifact. The historical DL-092 quotation remains historical.

### CWR-106 - The collaboration.created event contract

**Records.** `collaboration.created` records the first committed revision of a `Collaboration` definition, `pm.collaboration.definition.v1` (or its application edition `pm.collaboration.definition.application.v1`), at revision 1. Authority: DL-090; semantic sources: section 1 (Collaboration is the durable configuration identity); section 3 (committing writes or bumps the definition revision); MODAL-001..002, MODAL-003..005 (opening, configuring and cancelling write nothing; Start commits); CWR-018 (the close path emits no domain event); CWR-021, CWR-023, CWR-045 (admission sources and app scope).

**Emitted when.** A Start admission commits revision 1 of a new `collaboration_id`. That happens only in a Start admission: `cmd.collaboration.start`, `cmd.review.run_again`, a Crew Auto admission that the CWR-021 evaluator admits, the Crew part of `cmd.chat.plan.build_with_crew`'s one transaction (CWR-023), or a scheduled-build dispatch with its frozen team (CWR-022). Opening, editing, configuring, previewing, cancelling or closing a configuration sheet commits no definition and emits nothing (MODAL-001..005, CWR-018); a failed Start emits nothing.

**Never emitted.** Never for a configuration preview, a draft (`pm.collaboration.launch_draft.v1`), a team preset choice (CWR-039), a Settings default or `Save as Default` (MODAL-006..008), a Crew Auto rule save (CWR-038), or a Start that reuses or bumps an existing `collaboration_id` (that bump is `collaboration.configuration_changed`).

**Producer and order.** The entry point is `CollaborationRuntime.admit_run(StartAdmission)`, newly named here under DL-090. In the Start admission the owner commits the definition record at revision 1 and the run record together, with the prepared events of both, then appends `collaboration.created` and, after its first receipt, `collaboration.started`. The Start command's result is returned committed only after `collaboration.started` has its first receipt. In Build With Crew the Plan owner's one transaction commits first; the runtime appends both events after that commit and never inside it. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-461.

**Text and custody.** The definition's `name` and `purpose` are user text and stay in the definition record; the event carries the identity, the admission source, the slot IDs and the coordinator kind only.

**Withdrawal.** New Start admissions that would create a definition are refused while it is withdrawn; runs of existing definitions are unaffected. SP-461 states the fences.

**Bindings.** Payload CV-461: `pm.collaboration_event.collaboration_created.v1` and `pm.collaboration_event.collaboration_created.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-461. Oracles ATS-231. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-created` at revision 1.0.0 (DL-2259); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.created`.

```yaml
plan_unit_id: CWR-106
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.created, prepared before admission and registered as family event-family-collaboration-created at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2259). It records
  the first committed revision of a Collaboration definition, pm.collaboration.definition.v1 (or its
  application edition pm.collaboration.definition.application.v1), at revision 1. It is emitted when a Start
  admission commits revision 1 of a new collaboration_id. That happens only in a Start admission:
  cmd.collaboration.start, cmd.review.run_again, a Crew Auto admission that the CWR-021 evaluator admits, the
  Crew part of cmd.chat.plan.build_with_crew's one transaction (CWR-023), or a scheduled-build dispatch with
  its frozen team (CWR-022). Opening, editing, configuring, previewing, cancelling or closing a configuration
  sheet commits no definition and emits nothing (MODAL-001..005, CWR-018); a failed Start emits nothing. Never
  for a configuration preview, a draft (pm.collaboration.launch_draft.v1), a team preset choice (CWR-039), a
  Settings default or Save as Default (MODAL-006..008), a Crew Auto rule save (CWR-038), or a Start that
  reuses or bumps an existing collaboration_id (that bump is collaboration.configuration_changed). The
  producer is CollaborationRuntime through CollaborationRuntime.admit_run(StartAdmission). In the Start
  admission the owner commits the definition record at revision 1 and the run record together, with the
  prepared events of both, then appends collaboration.created and, after its first receipt,
  collaboration.started. The Start command's result is returned committed only after collaboration.started has
  its first receipt. In Build With Crew the Plan owner's one transaction commits first; the runtime appends
  both events after that commit and never inside it. The definition's name and purpose are user text and stay
  in the definition record; the event carries the identity, the admission source, the slot IDs and the
  coordinator kind only. Payload CV-461, persistence SP-461, oracles ATS-231; kept as long as the run's chat
  exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-018, CWR-021, CWR-023]
unblocks: []
acceptance_criteria:
  - "collaboration.created is appended only by CollaborationRuntime through CollaborationRuntime.admit_run(StartAdmission), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-461, its persistence SP-461 and its oracles ATS-231, and it is registered as family event-family-collaboration-created at revision 1.0.0 (DL-2259); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-231"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_created
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.created"
  - "CollaborationRuntime.admit_run"
  - "pm.collaboration_event.collaboration_created.v1"
  - "pm.collaboration_event.collaboration_created.application.v1"
negative_constraints:
  - "Do not emit collaboration.created from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.created from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-461, ContractName:Plans/storage-plan.md#SP-461, ContractName:Plans/Automated_Testing_System.md#ATS-231, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-started"></a>
### CWR-107 - The collaboration.started event contract

**Records.** `collaboration.started` records the admission of one `CollaborativeRun` (`pm.collaboration.run.v1` or `pm.collaboration.run.application.v1`) with its frozen roster. Authority: DL-090; semantic sources: section 2.1 (closed run states); section 2.6 (every asynchronous start is idempotent); section 10 `cmd.collaboration.start` and `cmd.review.run_again`; MODAL-013..014, MODAL-015..018 (Build With Crew atomicity, repeated Start returns the original run); CWR-021, CWR-022, CWR-023 (admission_source, crew_auto_revision, Plan binding); section 7.2 and MODAL-009..010 (Review freezes its target pack at Start).

**Emitted when.** The Start admission has committed the run record: the run leaves admission in `running`, `waiting` or `blocked`, with its effective roster frozen (CWR-002). It is the first event of every run (`lifecycle_seq` 1).

**Never emitted.** Never for a Crew Auto evaluation that declines (CWR-021: nothing is created), a Start refused for an unavailable chosen model (CWR-034), a refused Build With Crew transaction (CWR-022, CWR-023), or a repeated Start with the same command idempotency binding, which returns the original run and its original receipt (section 2.6, MODAL-015..018).

**Producer and order.** The entry point is `CollaborationRuntime.admit_run(StartAdmission)`, newly named here under DL-090. The owner commits the run record with its prepared event, appends `collaboration.started` (after `collaboration.created` or `collaboration.configuration_changed` when the same admission committed a definition revision), and returns `CollaborationStartResult` committed only after the first receipt. A run is never reported started, carded or shown in Activity before that receipt returns (MODAL-006..008: a card appears only after one run is durably admitted). It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-462.

**Text and custody.** The run's job text, topic and purpose are user text and stay in the definition and run records; the event carries identities, enums, refs and hashes only.

**Withdrawal.** While it is withdrawn no run of any kind can be admitted, because every other run family needs a started run; existing runs keep their recorded history and continue only through the families still admitted. SP-462 states the fences.

**Bindings.** Payload CV-462: `pm.collaboration_event.collaboration_started.v1` and `pm.collaboration_event.collaboration_started.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-462. Oracles ATS-232. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-started` at revision 1.0.0 (DL-2266); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.started`.

```yaml
plan_unit_id: CWR-107
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.started, prepared before admission and registered as family event-family-collaboration-started at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2266). It records
  the admission of one CollaborativeRun (pm.collaboration.run.v1 or pm.collaboration.run.application.v1) with
  its frozen roster. It is emitted when the Start admission has committed the run record: the run leaves
  admission in running, waiting or blocked, with its effective roster frozen (CWR-002). It is the first event
  of every run (lifecycle_seq 1). Never for a Crew Auto evaluation that declines (CWR-021: nothing is
  created), a Start refused for an unavailable chosen model (CWR-034), a refused Build With Crew transaction
  (CWR-022, CWR-023), or a repeated Start with the same command idempotency binding, which returns the
  original run and its original receipt (section 2.6, MODAL-015..018). The producer is CollaborationRuntime
  through CollaborationRuntime.admit_run(StartAdmission). The owner commits the run record with its prepared
  event, appends collaboration.started (after collaboration.created or collaboration.configuration_changed
  when the same admission committed a definition revision), and returns CollaborationStartResult committed
  only after the first receipt. A run is never reported started, carded or shown in Activity before that
  receipt returns (MODAL-006..008: a card appears only after one run is durably admitted). The run's job text,
  topic and purpose are user text and stay in the definition and run records; the event carries identities,
  enums, refs and hashes only. Payload CV-462, persistence SP-462, oracles ATS-232; kept as long as the run's
  chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-002, CWR-021, CWR-023]
unblocks: []
acceptance_criteria:
  - "collaboration.started is appended only by CollaborationRuntime through CollaborationRuntime.admit_run(StartAdmission), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-462, its persistence SP-462 and its oracles ATS-232, and it is registered as family event-family-collaboration-started at revision 1.0.0 (DL-2266); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-232"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_started
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.started"
  - "CollaborationRuntime.admit_run"
  - "pm.collaboration_event.collaboration_started.v1"
  - "pm.collaboration_event.collaboration_started.application.v1"
negative_constraints:
  - "Do not emit collaboration.started from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.started from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-462, ContractName:Plans/storage-plan.md#SP-462, ContractName:Plans/Automated_Testing_System.md#ATS-232, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-paused"></a>
### CWR-108 - The collaboration.paused event contract

**Records.** `collaboration.paused` records the run reaching the `paused` state at a safe boundary after a user's `cmd.collaboration.pause`. Authority: DL-090; semantic sources: section 2.6 (Pause reaches a safe boundary); section 10 `cmd.collaboration.pause`; section 6.3 and CWR-044 (Chat Room Pause holds the room at the next safe turn boundary; `pause_between_rounds` waits are `waiting`, not paused); section 15 (manual Stop, Pause and Cancel outrank automatic continuation).

**Emitted when.** The pause has reached its safe boundary and the owner has committed the run record in state `paused`, with participant state, the pending inbox, transcript, artifacts and composer-target text preserved. The request alone records nothing; the event is appended when the state is reached.

**Never emitted.** Never for a `waiting` state (a quota wait, a permission decision, a scheduled window, a Chat Room between rounds with `pause_between_rounds` on, or a room that used all its rounds), for `blocked`, for application automation Pause (DL-292: operational state with its own epoch) or for a pause request that has not reached its boundary. DL-091 adds no event for waiting or blocked.

**Producer and order.** The entry point is `CollaborationRuntime.record_paused(PauseReached)`, newly named here under DL-090. `cmd.collaboration.pause` is accepted, the runtime reaches the safe boundary, the owner commits the run record in `paused` with the prepared event, the event is appended, and `CollaborationPauseResult` reports the exact paused state only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-463.

**Text and custody.** The event carries no message, inbox or composer text; what the pause preserves stays in its own records.

**Withdrawal.** While it is withdrawn the runtime cannot record a pause, so `cmd.collaboration.pause` is unavailable with `owner_unavailable`; runs keep running. SP-463 states the fences.

**Bindings.** Payload CV-463: `pm.collaboration_event.collaboration_paused.v1` and `pm.collaboration_event.collaboration_paused.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-463. Oracles ATS-233. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-paused` at revision 1.0.0 (DL-2264); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.paused`.

```yaml
plan_unit_id: CWR-108
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.paused, prepared before admission and registered as family event-family-collaboration-paused at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2264). It records
  the run reaching the paused state at a safe boundary after a user's cmd.collaboration.pause. It is emitted
  when the pause has reached its safe boundary and the owner has committed the run record in state paused,
  with participant state, the pending inbox, transcript, artifacts and composer-target text preserved. The
  request alone records nothing; the event is appended when the state is reached. Never for a waiting state (a
  quota wait, a permission decision, a scheduled window, a Chat Room between rounds with pause_between_rounds
  on, or a room that used all its rounds), for blocked, for application automation Pause (DL-292: operational
  state with its own epoch) or for a pause request that has not reached its boundary. DL-091 adds no event for
  waiting or blocked. The producer is CollaborationRuntime through
  CollaborationRuntime.record_paused(PauseReached). cmd.collaboration.pause is accepted, the runtime reaches
  the safe boundary, the owner commits the run record in paused with the prepared event, the event is
  appended, and CollaborationPauseResult reports the exact paused state only after the first receipt. The
  event carries no message, inbox or composer text; what the pause preserves stays in its own records. Payload
  CV-463, persistence SP-463, oracles ATS-233; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-044]
unblocks: []
acceptance_criteria:
  - "collaboration.paused is appended only by CollaborationRuntime through CollaborationRuntime.record_paused(PauseReached), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-463, its persistence SP-463 and its oracles ATS-233, and it is registered as family event-family-collaboration-paused at revision 1.0.0 (DL-2264); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-233"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_paused
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.paused"
  - "CollaborationRuntime.record_paused"
  - "pm.collaboration_event.collaboration_paused.v1"
  - "pm.collaboration_event.collaboration_paused.application.v1"
negative_constraints:
  - "Do not emit collaboration.paused from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.paused from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-463, ContractName:Plans/storage-plan.md#SP-463, ContractName:Plans/Automated_Testing_System.md#ATS-233, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-resumed"></a>
### CWR-109 - The collaboration.resumed event contract

**Records.** `collaboration.resumed` records a paused run continuing as the same run after a user's `cmd.collaboration.resume`. Authority: DL-090; semantic sources: section 2.6 (Resume continues the same run and never duplicates delivered work); section 10 `cmd.collaboration.resume` (fails closed while an owner condition still blocks); section 15 (a stopped run does not resume on a quota reset or a window opening); CWR-044 (Resume continues the round in progress).

**Emitted when.** The owner has committed the run record out of `paused` into `running`, `waiting` or `blocked`. A resume that fails closed because an owner condition still blocks records nothing.

**Never emitted.** Never for a quota reset, a scheduling window opening or any automatic continuation (section 15: manual Pause outranks them), for a Chat Room starting its next round by itself (CWR-044: the room's own progression dispatches no command and changes no lifecycle state), or for `cmd.chat_room.next_round`.

**Producer and order.** The entry point is `CollaborationRuntime.record_resumed(ResumeAdmitted)`, newly named here under DL-090. `cmd.collaboration.resume` passes the owner checks, the owner commits the run record out of `paused` with the prepared event, the event is appended, and `CollaborationResumeResult` is committed only after the first receipt. No participant work is redelivered. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-464.

**Text and custody.** Identities, enums and refs only.

**Withdrawal.** While it is withdrawn a paused run cannot be resumed (`cmd.collaboration.resume` unavailable with `owner_unavailable`); it can still be cancelled. SP-464 states the fences.

**Bindings.** Payload CV-464: `pm.collaboration_event.collaboration_resumed.v1` and `pm.collaboration_event.collaboration_resumed.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-464. Oracles ATS-234. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-resumed` at revision 1.0.0 (DL-2265); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.resumed`.

```yaml
plan_unit_id: CWR-109
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.resumed, prepared before admission and registered as family event-family-collaboration-resumed at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2265). It records
  a paused run continuing as the same run after a user's cmd.collaboration.resume. It is emitted when the
  owner has committed the run record out of paused into running, waiting or blocked. A resume that fails
  closed because an owner condition still blocks records nothing. Never for a quota reset, a scheduling window
  opening or any automatic continuation (section 15: manual Pause outranks them), for a Chat Room starting its
  next round by itself (CWR-044: the room's own progression dispatches no command and changes no lifecycle
  state), or for cmd.chat_room.next_round. The producer is CollaborationRuntime through
  CollaborationRuntime.record_resumed(ResumeAdmitted). cmd.collaboration.resume passes the owner checks, the
  owner commits the run record out of paused with the prepared event, the event is appended, and
  CollaborationResumeResult is committed only after the first receipt. No participant work is redelivered.
  Identities, enums and refs only. Payload CV-464, persistence SP-464, oracles ATS-234; kept as long as the
  run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-044]
unblocks: []
acceptance_criteria:
  - "collaboration.resumed is appended only by CollaborationRuntime through CollaborationRuntime.record_resumed(ResumeAdmitted), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-464, its persistence SP-464 and its oracles ATS-234, and it is registered as family event-family-collaboration-resumed at revision 1.0.0 (DL-2265); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-234"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_resumed
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.resumed"
  - "CollaborationRuntime.record_resumed"
  - "pm.collaboration_event.collaboration_resumed.v1"
  - "pm.collaboration_event.collaboration_resumed.application.v1"
negative_constraints:
  - "Do not emit collaboration.resumed from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.resumed from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-464, ContractName:Plans/storage-plan.md#SP-464, ContractName:Plans/Automated_Testing_System.md#ATS-234, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-cancelled"></a>
### CWR-110 - The collaboration.cancelled event contract

**Records.** `collaboration.cancelled` records a run ending `cancelled`: by the user's `cmd.collaboration.cancel` (`stop_reason` `user_cancel`) or by reaching its own time, cost or token limit (`limit_time`, `limit_cost`, `limit_tokens`, CWR-029, DL-131). Authority: DL-090; semantic sources: section 2.1 and CWR-029 (a run stopped at its own limit settles cancelled with stop_reason); section 2.6 (Cancel stops new admissions and records a cancellation receipt); section 10 `cmd.collaboration.cancel`; PART-016..020 (Cancel fences every attempt and synthesis callback); CWR-019 (after cancel the card's face never changes again).

**Emitted when.** The owner has fenced every participant attempt and synthesis callback, recorded each fenced open attempt's terminal outcome `canceled` with `collaboration.participant_completed`, and committed the run record `cancelled` with its `stop_reason` and cancellation receipt.

**Never emitted.** Never for a failure (that is `collaboration.failed`), for `cmd.chat_room.end` (that settles `completed`), for closing the client, switching threads or projects (section 15: these do not cancel), or for cancelling a configuration sheet (no run exists).

**Producer and order.** The entry point is `CollaborationRuntime.record_cancelled(CancelSettled)`, newly named here under DL-090. Fence, then one `collaboration.participant_completed` (`canceled`) per fenced open attempt in slot order, then the run record commit and `collaboration.cancelled`; `CollaborationCancelResult` and its cancellation receipt are returned only after the first receipt. Late results after the fence are retained by their owners as rejected or stale evidence and append nothing. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-465.

**Text and custody.** Identities, enums, counts and refs only; the card, transcript, participants and artifacts are kept by their owners.

**Withdrawal.** While it is withdrawn no run can be cancelled through the runtime, so new run admissions are refused (a run must be able to reach every ending); runs already active continue and can still complete or fail. SP-465 states the fences.

**Bindings.** Payload CV-465: `pm.collaboration_event.collaboration_cancelled.v1` and `pm.collaboration_event.collaboration_cancelled.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-465. Oracles ATS-235. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-cancelled` at revision 1.0.0 (DL-2256); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.cancelled`.

```yaml
plan_unit_id: CWR-110
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.cancelled, prepared before admission and registered as family event-family-collaboration-cancelled at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2256). It
  records a run ending cancelled: by the user's cmd.collaboration.cancel (stop_reason user_cancel) or by
  reaching its own time, cost or token limit (limit_time, limit_cost, limit_tokens, CWR-029, DL-131). It is
  emitted when the owner has fenced every participant attempt and synthesis callback, recorded each fenced
  open attempt's terminal outcome canceled with collaboration.participant_completed, and committed the run
  record cancelled with its stop_reason and cancellation receipt. Never for a failure (that is
  collaboration.failed), for cmd.chat_room.end (that settles completed), for closing the client, switching
  threads or projects (section 15: these do not cancel), or for cancelling a configuration sheet (no run
  exists). The producer is CollaborationRuntime through CollaborationRuntime.record_cancelled(CancelSettled).
  Fence, then one collaboration.participant_completed (canceled) per fenced open attempt in slot order, then
  the run record commit and collaboration.cancelled; CollaborationCancelResult and its cancellation receipt
  are returned only after the first receipt. Late results after the fence are retained by their owners as
  rejected or stale evidence and append nothing. Identities, enums, counts and refs only; the card,
  transcript, participants and artifacts are kept by their owners. Payload CV-465, persistence SP-465, oracles
  ATS-235; kept as long as the run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-029]
unblocks: []
acceptance_criteria:
  - "collaboration.cancelled is appended only by CollaborationRuntime through CollaborationRuntime.record_cancelled(CancelSettled), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-465, its persistence SP-465 and its oracles ATS-235, and it is registered as family event-family-collaboration-cancelled at revision 1.0.0 (DL-2256); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-235"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_cancelled
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.cancelled"
  - "CollaborationRuntime.record_cancelled"
  - "pm.collaboration_event.collaboration_cancelled.v1"
  - "pm.collaboration_event.collaboration_cancelled.application.v1"
negative_constraints:
  - "Do not emit collaboration.cancelled from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.cancelled from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-465, ContractName:Plans/storage-plan.md#SP-465, ContractName:Plans/Automated_Testing_System.md#ATS-235, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-completed"></a>
### CWR-111 - The collaboration.completed event contract

**Records.** `collaboration.completed` records a run ending `completed`. Authority: DL-090; semantic sources: PART-016..020 (a run completes only when its predicate, required dispositions, output and artifact finalisation and pending decisions are resolved); CWR-029 (clean_completion); section 10 `cmd.chat_room.end` and CWR-024 (End discussion settles completed); section 8.7 and 7.6 (BrainStorm ends in one Plan; Review in one artifact); Plans/Contracts_V0.md effect dispositions (never the normal completed event while required slots or outputs are unresolved).

**Emitted when.** The owner has settled the run record `completed`: the kind's completion predicate, the required participant dispositions, output and artifact finalisation and every pending user decision are resolved, or, for a Chat Room only, the user ended the discussion with `cmd.chat_room.end`.

**Never emitted.** Never because a provider turn finished or the last message arrived (PART-016..020: the last message is not lifecycle truth), never for ordinary clean completion while a required slot is unresolved or an output is missing (CWR-031's explicit Chat Room End is its stated exception), and never for a partial Review that was not accepted (PART-007..010).

**Producer and order.** The entry point is `CollaborationRuntime.record_completed(CompletionSettled)`, newly named here under DL-090. Every attempt is closed with its outcome first; then the owner commits the run record `completed` with the prepared event, the event is appended, and the completion result (or `ChatRoomEndResult`) is returned only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-466.

**Text and custody.** Identities, enums and refs only; result text stays in its artifact or Plan.

**Withdrawal.** While it is withdrawn no run can complete through the runtime, so new run admissions are refused; active runs can still be cancelled or fail, and none is ever inferred complete. SP-466 states the fences.

**Bindings.** Payload CV-466: `pm.collaboration_event.collaboration_completed.v1` and `pm.collaboration_event.collaboration_completed.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-466. Oracles ATS-236. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-completed` at revision 1.0.0 (DL-2257); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.completed`.

```yaml
plan_unit_id: CWR-111
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.completed, prepared before admission and registered as family event-family-collaboration-completed at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2257). It
  records a run ending completed. It is emitted when the owner has settled the run record completed: the
  kind's completion predicate, the required participant dispositions, output and artifact finalisation and
  every pending user decision are resolved, or, for a Chat Room only, the user ended the discussion with
  cmd.chat_room.end. Never because a provider turn finished or the last message arrived (PART-016..020: the
  last message is not lifecycle truth), never for ordinary clean completion while a required slot is unresolved or an output is missing (CWR-031's explicit Chat Room End is its stated exception), and
  never for a partial Review that was not accepted (PART-007..010). The producer is CollaborationRuntime
  through CollaborationRuntime.record_completed(CompletionSettled). Every attempt is closed with its outcome
  first; then the owner commits the run record completed with the prepared event, the event is appended, and
  the completion result (or ChatRoomEndResult) is returned only after the first receipt. Identities, enums and
  refs only; result text stays in its artifact or Plan. Payload CV-466, persistence SP-466, oracles ATS-236;
  kept as long as the run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-024, CWR-029]
unblocks: []
acceptance_criteria:
  - "collaboration.completed is appended only by CollaborationRuntime through CollaborationRuntime.record_completed(CompletionSettled), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-466, its persistence SP-466 and its oracles ATS-236, and it is registered as family event-family-collaboration-completed at revision 1.0.0 (DL-2257); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-236"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_completed
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.completed"
  - "CollaborationRuntime.record_completed"
  - "pm.collaboration_event.collaboration_completed.v1"
  - "pm.collaboration_event.collaboration_completed.application.v1"
negative_constraints:
  - "Do not emit collaboration.completed from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.completed from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-466, ContractName:Plans/storage-plan.md#SP-466, ContractName:Plans/Automated_Testing_System.md#ATS-236, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-failed"></a>
The required-slot set is retained from the definition/source snapshot committed by created/configuration_changed and frozen at Start; completion's exact set must match (`required_slot_set_mismatch`), and `waived_slot_ids` must equal actual current dispositions (`waived_slot_set_mismatch`). A shortened list never bypasses a failed required slot. Ordinary kind-specific outputs still apply; CWR-031's explicit Chat Room End settles without an invented waiver interaction.

### CWR-112 - The collaboration.failed event contract

**Records.** `collaboration.failed` records a run ending in the closed run state `failed`, with its reason (DL-091). Authority: DL-091 (with DL-090's permission); semantic sources: DL-091 (the recorded ending of a run that fails, with its reason); section 2.1 (`failed` is a closed run state); section 11 (the closed typed error enumeration of this owner); CWR-019 (a run in the failed state shows its failure sentence); CWR-029 (a limit stop is cancelled, never failed).

**Emitted when.** The owner has settled the run record in state `failed`. Its `failure_reason` is the section 11 typed error that ended the run, which the run record names.

**Never emitted.** Never for a participant failure (that is `collaboration.participant_completed` with its outcome, DL-091), a coordinator failure that leaves the run in attention (PART-016..020, CWR-029: `coordinator_failed` is an attention reason, not a run state), a waiting or blocked state (DL-091 adds no event for them), a limit stop (CWR-029: cancelled, never failed) or a cancel.

**Producer and order.** The entry point is `CollaborationRuntime.record_failed(FailureSettled)`, newly named here under DL-090. Every attempt is closed with its outcome by its executing owner first; then the owner commits the run record `failed` with its reason and the prepared event, and the event is appended. Nothing reports the run failed before the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-467.

**Text and custody.** The reason is a closed code; no provider error text, prompt or output is carried. Any failure sentence is presentation of the code.

**Withdrawal.** While it is withdrawn no run can be recorded failed, so new run admissions are refused; an active run that cannot reach an admitted ending stays non-terminal in the projection and is never inferred failed. SP-467 states the fences.

**Bindings.** Payload CV-467: `pm.collaboration_event.collaboration_failed.v1` and `pm.collaboration_event.collaboration_failed.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-467. Oracles ATS-237. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-failed` at revision 1.0.0 (DL-2260); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.failed`.

```yaml
plan_unit_id: CWR-112
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-091 and DL-090 for collaboration.failed, prepared before admission and registered as family event-family-collaboration-failed at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2260).
  It records a run ending in the closed run state failed, with its reason (DL-091). It is emitted when the
  owner has settled the run record in state failed. Its failure_reason is the section 11 typed error that
  ended the run, which the run record names. Never for a participant failure (that is
  collaboration.participant_completed with its outcome, DL-091), a coordinator failure that leaves the run in
  attention (PART-016..020, CWR-029: coordinator_failed is an attention reason, not a run state), a waiting or
  blocked state (DL-091 adds no event for them), a limit stop (CWR-029: cancelled, never failed) or a cancel.
  The producer is CollaborationRuntime through CollaborationRuntime.record_failed(FailureSettled). Every
  attempt is closed with its outcome by its executing owner first; then the owner commits the run record
  failed with its reason and the prepared event, and the event is appended. Nothing reports the run failed
  before the first receipt. The reason is a closed code; no provider error text, prompt or output is carried.
  Any failure sentence is presentation of the code. Payload CV-467, persistence SP-467, oracles ATS-237; kept
  as long as the run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-091, DL-090, DL-092, DL-292, CWR-019, CWR-029]
unblocks: []
acceptance_criteria:
  - "collaboration.failed is appended only by CollaborationRuntime through CollaborationRuntime.record_failed(FailureSettled), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-467, its persistence SP-467 and its oracles ATS-237, and it is registered as family event-family-collaboration-failed at revision 1.0.0 (DL-2260); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-237"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_failed
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.failed"
  - "CollaborationRuntime.record_failed"
  - "pm.collaboration_event.collaboration_failed.v1"
  - "pm.collaboration_event.collaboration_failed.application.v1"
negative_constraints:
  - "Do not emit collaboration.failed from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.failed from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-467, ContractName:Plans/storage-plan.md#SP-467, ContractName:Plans/Automated_Testing_System.md#ATS-237, ContractName:Plans/Decision_Log.md#DL-091

<a id="collaboration-event-collaboration-participant-started"></a>
### CWR-113 - The collaboration.participant_started event contract

**Records.** `collaboration.participant_started` records the admission of one participant attempt for one slot of a started run. Authority: DL-090; semantic sources: section 2.2 (each slot gets a distinct participant identity, attempt identity and isolated session; requested and effective are stored apart); PART-001..006 (retries create new attempt identities; replacement creates a new assignment revision); PART-021..024 (configuration alone never creates a runtime participant); Plans/Tools.md section 15.9 (Tools must not emit collaboration semantic events).

**Emitted when.** The runtime has admitted an attempt for a roster slot under its current assignment revision and committed the attempt's assignment record (requested and effective identity). A participant realized by a child run is admitted after the orchestrator's child-run admission returns; the child run keeps its own history (DL-084).

**Never emitted.** Never by Tools or a tool receipt (Tools section 15.9), by a provider adapter's own session (section 16: provider-native constructs are never the canonical run), for the coordinator when it is not a participant slot (CWR-030), for Grill Me (never a participant, DL-218), or for a configuration row before Start (PART-021..024).

**Producer and order.** The entry point is `CollaborationRuntime.admit_attempt(AttemptAdmission)`, newly named here under DL-090. The owner commits the attempt's assignment record with the prepared event, appends the event, and dispatches the participant's work only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-468.

**Text and custody.** Identities and refs only; the attempt's prompt, context slice and private working slice are never carried.

**Withdrawal.** While it is withdrawn no attempt can be admitted, so new run admissions are refused; open attempts can still close. SP-468 states the fences.

**Bindings.** Payload CV-468: `pm.collaboration_event.collaboration_participant_started.v1` and `pm.collaboration_event.collaboration_participant_started.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-468. Oracles ATS-238. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-participant-started` at revision 1.0.0 (DL-2263); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.participant_started`.

```yaml
plan_unit_id: CWR-113
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.participant_started, prepared before
  admission and registered as family event-family-collaboration-participant-started at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2263). It records the admission of one participant attempt for one slot of a started run. It is emitted
  when the runtime has admitted an attempt for a roster slot under its current assignment revision and
  committed the attempt's assignment record (requested and effective identity). A participant realized by a
  child run is admitted after the orchestrator's child-run admission returns; the child run keeps its own
  history (DL-084). Never by Tools or a tool receipt (Tools section 15.9), by a provider adapter's own session
  (section 16: provider-native constructs are never the canonical run), for the coordinator when it is not a
  participant slot (CWR-030), for Grill Me (never a participant, DL-218), or for a configuration row before
  Start (PART-021..024). The producer is CollaborationRuntime through
  CollaborationRuntime.admit_attempt(AttemptAdmission). The owner commits the attempt's assignment record with
  the prepared event, appends the event, and dispatches the participant's work only after the first receipt.
  Identities and refs only; the attempt's prompt, context slice and private working slice are never carried.
  Payload CV-468, persistence SP-468, oracles ATS-238; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-009, CWR-034]
unblocks: []
acceptance_criteria:
  - "collaboration.participant_started is appended only by CollaborationRuntime through CollaborationRuntime.admit_attempt(AttemptAdmission), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-468, its persistence SP-468 and its oracles ATS-238, and it is registered as family event-family-collaboration-participant-started at revision 1.0.0 (DL-2263); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-238"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_participant_started
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.participant_started"
  - "CollaborationRuntime.admit_attempt"
  - "pm.collaboration_event.collaboration_participant_started.v1"
  - "pm.collaboration_event.collaboration_participant_started.application.v1"
negative_constraints:
  - "Do not emit collaboration.participant_started from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.participant_started from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-468, ContractName:Plans/storage-plan.md#SP-468, ContractName:Plans/Automated_Testing_System.md#ATS-238, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-participant-completed"></a>
### CWR-114 - The collaboration.participant_completed event contract

**Records.** `collaboration.participant_completed` records one terminal outcome: of one attempt (`completed`, `failed`, `timed_out`, `canceled`, or `explicitly_waived` of a started attempt), or of a slot with no attempt under its assignment revision (`unavailable`, or `explicitly_waived` before any attempt). Authority: DL-090; semantic sources: PART-001..006 (exactly one explicit terminal outcome; a missing callback is not completed; waivers identify actor, reason and currentness); section 15 (the executing owner reports an in-flight attempt; exactly one terminal result per attempt; replay idempotent on attempt identity); DL-091 (a participant that fails is recorded by its participant-completed event); PART-016..020 (Cancel fences every attempt); CWR-024, CWR-026 (Continue without and accept_partial are explicit waivers).

**Emitted when.** The executing owner has reported the attempt's terminal result (or the cancel fence closed it as `canceled`, or a recorded waiver or unavailability settled the slot) and the runtime has committed the participant disposition record, `pm.collaboration.participant_disposition.v1`.

**Never emitted.** Never for a missing callback (it is not `completed`), a provider turn alone, a late result after a cancel fence or from a superseded attempt (retained as rejected or stale evidence), or by Tools (Tools section 15.9). A participant failure never also emits a run event (DL-091).

**Producer and order.** The entry point is `CollaborationRuntime.record_outcome(ParticipantOutcome)`, newly named here under DL-090. The owner commits the disposition record with the prepared event and appends the event; the completion projection reads the outcome only after the first receipt. In a cancel these events precede `collaboration.cancelled`. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-469.

**Text and custody.** A waiver's reason is user text and stays in the disposition record; the event carries the waiver's actor and currentness only. No output, error text or transcript is carried.

**Withdrawal.** While it is withdrawn no outcome can be recorded, so new attempts and new runs are refused; an open attempt stays open in the projection and is never inferred finished. SP-469 states the fences.

**Bindings.** Payload CV-469: `pm.collaboration_event.collaboration_participant_completed.v1` and `pm.collaboration_event.collaboration_participant_completed.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-469. Oracles ATS-239. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-participant-completed` at revision 1.0.0 (DL-2262); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.participant_completed`.

```yaml
plan_unit_id: CWR-114
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.participant_completed, prepared before
  admission and registered as family event-family-collaboration-participant-completed at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2262). It records one terminal outcome: of one attempt (completed, failed, timed_out, canceled, or
  explicitly_waived of a started attempt), or of a slot with no attempt under its assignment revision
  (unavailable, or explicitly_waived before any attempt). It is emitted when the executing owner has reported
  the attempt's terminal result (or the cancel fence closed it as canceled, or a recorded waiver or
  unavailability settled the slot) and the runtime has committed the participant disposition record,
  pm.collaboration.participant_disposition.v1. Never for a missing callback (it is not completed), a provider
  turn alone, a late result after a cancel fence or from a superseded attempt (retained as rejected or stale
  evidence), or by Tools (Tools section 15.9). A participant failure never also emits a run event (DL-091).
  The producer is CollaborationRuntime through CollaborationRuntime.record_outcome(ParticipantOutcome). The
  owner commits the disposition record with the prepared event and appends the event; the completion
  projection reads the outcome only after the first receipt. In a cancel these events precede
  collaboration.cancelled. A waiver's reason is user text and stays in the disposition record; the event
  carries the waiver's actor and currentness only. No output, error text or transcript is carried. Payload
  CV-469, persistence SP-469, oracles ATS-239; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-009, CWR-024, CWR-026]
unblocks: []
acceptance_criteria:
  - "collaboration.participant_completed is appended only by CollaborationRuntime through CollaborationRuntime.record_outcome(ParticipantOutcome), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; a waiver's reason stays in the disposition record."
  - "Its payload is CV-469, its persistence SP-469 and its oracles ATS-239, and it is registered as family event-family-collaboration-participant-completed at revision 1.0.0 (DL-2262); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-239"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_participant_completed
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.participant_completed"
  - "CollaborationRuntime.record_outcome"
  - "pm.collaboration_event.collaboration_participant_completed.v1"
  - "pm.collaboration_event.collaboration_participant_completed.application.v1"
negative_constraints:
  - "Do not emit collaboration.participant_completed from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.participant_completed from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-469, ContractName:Plans/storage-plan.md#SP-469, ContractName:Plans/Automated_Testing_System.md#ATS-239, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-message-added"></a>
### CWR-115 - The collaboration.message_added event contract

**Records.** `collaboration.message_added` records one `CollaborationMessage` written to a run's transcript, with its `sequence`. Authority: DL-090; semantic sources: section 2.3 (one durable transcript record; a user message is written once and referenced twice); section 13 (emitted once per written message, never for a streamed frame); EP-129, EP-130, EP-131 (a helper message becomes durable exactly once; sequence assigned at that write; idempotent on the allocated id; an unwritten id leaves no gap); section 10 `cmd.collaboration.message` and `cmd.collaboration.reconfigure` (a system transcript entry); CWR-013 (blind-phase protection at read time).

**Emitted when.** The message record is written once: a participant's or coordinator's complete turn under its allocated `collaboration_message_id` (EP-130), a user message delivered by `cmd.collaboration.message`, a Wonderer pass message (section 9.2), or a `system` entry that a reconfiguration records.

**Never emitted.** Never for a streamed frame, a `partial_delta` or a message in progress that is never written (EP-131), a duplicate presentation of a user message in the main thread (written once, referenced twice), a refused `cmd.collaboration.message` (for example `lead_admission_closed`, whose `collaboration_message_id` is null), or the crew message board (Plans/orchestrator-subagent-integration.md owns it, DL-085).

**Producer and order.** The entry point is `CollaborationRuntime.write_message(MessageWrite)`, newly named here under DL-090. The owner writes the message record with its `sequence` and the prepared event, appends the event, and delivers the message to its recipients and returns `CollaborationMessageResult` only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-470.

**Text and custody.** The message text is never in the event: it stays in the message record's body, which `body_ref` names. Readers apply the blind-phase rules of CWR-013 at read time, so the event's existence is never disclosed to a participant the protocol has not released it to.

**Withdrawal.** While it is withdrawn no message can be written through the runtime, so `cmd.collaboration.message` is unavailable and new runs are refused. SP-470 states the fences.

**Bindings.** Payload CV-470: `pm.collaboration_event.collaboration_message_added.v1` and `pm.collaboration_event.collaboration_message_added.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-470. Oracles ATS-240. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-message-added` at revision 1.0.0 (DL-2261); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.message_added`.

```yaml
plan_unit_id: CWR-115
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.message_added, prepared before admission and registered as family event-family-collaboration-message-added at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2261). It
  records one CollaborationMessage written to a run's transcript, with its sequence. It is emitted when the
  message record is written once: a participant's or coordinator's complete turn under its allocated
  collaboration_message_id (EP-130), a user message delivered by cmd.collaboration.message, a Wonderer pass
  message (section 9.2), or a system entry that a reconfiguration records. Never for a streamed frame, a
  partial_delta or a message in progress that is never written (EP-131), a duplicate presentation of a user
  message in the main thread (written once, referenced twice), a refused cmd.collaboration.message (for
  example lead_admission_closed, whose collaboration_message_id is null), or the crew message board
  (Plans/orchestrator-subagent-integration.md owns it, DL-085). The producer is CollaborationRuntime through
  CollaborationRuntime.write_message(MessageWrite). The owner writes the message record with its sequence and
  the prepared event, appends the event, and delivers the message to its recipients and returns
  CollaborationMessageResult only after the first receipt. The message text is never in the event: it stays in
  the message record's body, which body_ref names. Readers apply the blind-phase rules of CWR-013 at read
  time, so the event's existence is never disclosed to a participant the protocol has not released it to.
  Payload CV-470, persistence SP-470, oracles ATS-240; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-013, CWR-040, EP-129, EP-130, EP-131]
unblocks: []
acceptance_criteria:
  - "collaboration.message_added is appended only by CollaborationRuntime through CollaborationRuntime.write_message(MessageWrite), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; the message body stays in the message record that body_ref names."
  - "Its payload is CV-470, its persistence SP-470 and its oracles ATS-240, and it is registered as family event-family-collaboration-message-added at revision 1.0.0 (DL-2261); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-240"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_message_added
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.message_added"
  - "CollaborationRuntime.write_message"
  - "pm.collaboration_event.collaboration_message_added.v1"
  - "pm.collaboration_event.collaboration_message_added.application.v1"
negative_constraints:
  - "Do not emit collaboration.message_added from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.message_added from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-470, ContractName:Plans/storage-plan.md#SP-470, ContractName:Plans/Automated_Testing_System.md#ATS-240, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-artifact-added"></a>
### CWR-116 - The collaboration.artifact_added event contract

**Records.** `collaboration.artifact_added` records a run's `artifact_refs` gaining one version of an ordinary Puppet Master artifact that the artifact owner created. Authority: DL-090; semantic sources: section 2.4 (collaborative artifacts are ordinary artifacts created through the artifact owners; deleting a card or message cannot purge a shared artifact); section 7.6 (the Review artifact); section 9.2 (a Wonderer pass is one artifact); section 10 `cmd.chat_room.summarize` (a synthesis artifact through the artifact owner); section 6.4 (promotion of an output to an artifact).

**Emitted when.** The artifact owner has returned the created artifact version and the runtime has committed the run's reference to it.

**Never emitted.** Never for an export (`cmd.collaboration.export` exports an existing version and creates no run artifact), a draft or local preview, or an artifact the artifact owner has not created.

**Producer and order.** The entry point is `CollaborationRuntime.attach_artifact(ArtifactAttached)`, newly named here under DL-090. The artifact owner creates the version first; the runtime commits the reference with the prepared event and appends the event. The referencing message or result is returned after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-471.

**Text and custody.** The artifact's bytes, versions and retention stay with the artifact owner; the event holds references only, so deleting the chat removes the event and never purges a shared artifact (section 2.4).

**Withdrawal.** While it is withdrawn no artifact can be attached, so new Review runs are refused (they must finalize an artifact) and other kinds continue without attaching. SP-471 states the fences.

**Bindings.** Payload CV-471: `pm.collaboration_event.collaboration_artifact_added.v1` and `pm.collaboration_event.collaboration_artifact_added.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-471. Oracles ATS-241. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-artifact-added` at revision 1.0.0 (DL-2255); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.artifact_added`.

```yaml
plan_unit_id: CWR-116
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.artifact_added, prepared before admission and registered as family event-family-collaboration-artifact-added at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2255). It
  records a run's artifact_refs gaining one version of an ordinary Puppet Master artifact that the artifact
  owner created. It is emitted when the artifact owner has returned the created artifact version and the
  runtime has committed the run's reference to it. Never for an export (cmd.collaboration.export exports an
  existing version and creates no run artifact), a draft or local preview, or an artifact the artifact owner
  has not created. The producer is CollaborationRuntime through
  CollaborationRuntime.attach_artifact(ArtifactAttached). The artifact owner creates the version first; the
  runtime commits the reference with the prepared event and appends the event. The referencing message or
  result is returned after the first receipt. The artifact's bytes, versions and retention stay with the
  artifact owner; the event holds references only, so deleting the chat removes the event and never purges a
  shared artifact (section 2.4). Payload CV-471, persistence SP-471, oracles ATS-241; kept as long as the
  run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-041]
unblocks: []
acceptance_criteria:
  - "collaboration.artifact_added is appended only by CollaborationRuntime through CollaborationRuntime.attach_artifact(ArtifactAttached), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-471, its persistence SP-471 and its oracles ATS-241, and it is registered as family event-family-collaboration-artifact-added at revision 1.0.0 (DL-2255); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-241"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_artifact_added
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.artifact_added"
  - "CollaborationRuntime.attach_artifact"
  - "pm.collaboration_event.collaboration_artifact_added.v1"
  - "pm.collaboration_event.collaboration_artifact_added.application.v1"
negative_constraints:
  - "Do not emit collaboration.artifact_added from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.artifact_added from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-471, ContractName:Plans/storage-plan.md#SP-471, ContractName:Plans/Automated_Testing_System.md#ATS-241, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-collaboration-configuration-changed"></a>
### CWR-117 - The collaboration.configuration_changed event contract

**Records.** `collaboration.configuration_changed` records a committed definition revision after the first: a mid-run `cmd.collaboration.reconfigure` (`change_source` `reconfigure`) or a Start that commits a bumped revision of an existing `collaboration_id` (`start_commit`). Authority: DL-090; semantic sources: section 3 (committing writes or bumps the definition revision); section 10 `cmd.collaboration.reconfigure` (bumps the revision under an expected-revision check, records a system transcript entry, never rewrites attribution or widens the ceiling); CWR-031 (the change kinds, accept_stale_target, available only while waiting, running, blocked or paused); PART-001..006 (retry, replacement and waiver go through reconfigure); CWR-044 (set_pause_between_rounds bumps the revision).

**Emitted when.** The owner has committed the new definition revision under the expected-revision check. A reconfigure also writes its `system` transcript entry, recorded by `collaboration.message_added` right after this event.

**Never emitted.** Never for a Settings default change (it never alters a committed definition, section 14), a team preset or draft edit, a preview, a Start that reuses an unchanged committed revision, a refused reconfigure (for example a terminal run, CWR-031) or a stale expected revision.

**Producer and order.** The entry point is `CollaborationRuntime.commit_revision(RevisionCommit)`, newly named here under DL-090. The owner commits the definition revision with the prepared event and appends the event; for a reconfigure the system message and its `collaboration.message_added` follow, and `CollaborationReconfigureResult` is returned only after both first receipts. For `start_commit` the run's `collaboration.started` follows in the same admission. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-472.

**Text and custody.** A waiver's reason, a replacement's Persona text and any job text stay in the definition record; the event carries change kinds, slot IDs and refs only.

**Withdrawal.** While it is withdrawn no revision after the first can be committed, so `cmd.collaboration.reconfigure` is unavailable (retry, replacement, waiver, added rounds and Grill Me mid-run with it) and re-running an existing collaboration is refused; new collaborations can still start. SP-472 states the fences.

**Bindings.** Payload CV-472: `pm.collaboration_event.collaboration_configuration_changed.v1` and `pm.collaboration_event.collaboration_configuration_changed.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-472. Oracles ATS-242. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-collaboration-configuration-changed` at revision 1.0.0 (DL-2258); prepared row: `Plans/collaboration_event_admission.json`, row for `collaboration.configuration_changed`.

```yaml
plan_unit_id: CWR-117
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for collaboration.configuration_changed, prepared before
  admission and registered as family event-family-collaboration-configuration-changed at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2258). It records a committed definition revision after the first: a mid-run
  cmd.collaboration.reconfigure (change_source reconfigure) or a Start that commits a bumped revision of an
  existing collaboration_id (start_commit). It is emitted when the owner has committed the new definition
  revision under the expected-revision check. A reconfigure also writes its system transcript entry, recorded
  by collaboration.message_added right after this event. Never for a Settings default change (it never alters
  a committed definition, section 14), a team preset or draft edit, a preview, a Start that reuses an
  unchanged committed revision, a refused reconfigure (for example a terminal run, CWR-031) or a stale
  expected revision. The producer is CollaborationRuntime through
  CollaborationRuntime.commit_revision(RevisionCommit). The owner commits the definition revision with the
  prepared event and appends the event; for a reconfigure the system message and its
  collaboration.message_added follow, and CollaborationReconfigureResult is returned only after both first
  receipts. For start_commit the run's collaboration.started follows in the same admission. A waiver's reason,
  a replacement's Persona text and any job text stay in the definition record; the event carries change kinds,
  slot IDs and refs only. Payload CV-472, persistence SP-472, oracles ATS-242; kept as long as the run's chat
  exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-024, CWR-031, CWR-044]
unblocks: []
acceptance_criteria:
  - "collaboration.configuration_changed is appended only by CollaborationRuntime through CollaborationRuntime.commit_revision(RevisionCommit), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-472, its persistence SP-472 and its oracles ATS-242, and it is registered as family event-family-collaboration-configuration-changed at revision 1.0.0 (DL-2258); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-242"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_collaboration_configuration_changed
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "collaboration.configuration_changed"
  - "CollaborationRuntime.commit_revision"
  - "pm.collaboration_event.collaboration_configuration_changed.v1"
  - "pm.collaboration_event.collaboration_configuration_changed.application.v1"
negative_constraints:
  - "Do not emit collaboration.configuration_changed from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer collaboration.configuration_changed from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-472, ContractName:Plans/storage-plan.md#SP-472, ContractName:Plans/Automated_Testing_System.md#ATS-242, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-brainstorm-proposal-added"></a>
### CWR-118 - The brainstorm.proposal_added event contract

**Records.** `brainstorm.proposal_added` records one normalized `BrainstormProposal` record committed in a BrainStorm run. Authority: DL-090; semantic sources: section 8.5 phases 2 and 3 (blind proposals in fresh contexts; normalization into the proposal record); section 12 `pm.brainstorm.proposal.v1`; CWR-013 (blind-phase protection: no content or existence metadata leaks); section 9.2 (the Wonderer never proposes); DL-090 (proposals carry their own text; their contracts say how it is protected and deleted).

**Emitted when.** The Normalize phase has committed the normalized proposal record. A blind-round proposal is committed only after every blind proposal of that round is in or its slot has an outcome, so the event is never appended while the blind phase is open. A later-round proposal (a hybrid in Debate) is added when its normalized record is committed.

**Never emitted.** Never for a submission still inside the blind phase, a Wonderer pass or lead (those are messages and artifacts), a vote, or migration of the retired hidden overlay (section 17: it never fabricates a proposal).

**Producer and order.** The entry point is `CollaborationRuntime.release_proposal(ProposalNormalized)`, newly named here under DL-090. The owner commits the normalized proposal record with the prepared event and appends the event; the proposal reaches other participants and the coordinator only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-473.

**Text and custody.** Text protection (DL-090). The event carries no proposal text: no approach, assumptions, benefits, costs, risks, migrations, cross-system effects, validation, rollback or evidence. That text stays in the proposal record, which `proposal_record_ref` names. Deleting the chat deletes the event under the chat-lifetime policy; the record and its text follow the same chat lifetime, holds and deletion deadlines under E-CARDS-1 1c A; independently retained artifacts and receipts remain independent. Readers disclose a proposal row only after the protocol releases it (CWR-013).

**Withdrawal.** While it is withdrawn new BrainStorm runs are refused; an active BrainStorm cannot normalize proposals and waits, never inferring a proposal. SP-473 states the fences.

**Bindings.** Payload CV-473: `pm.collaboration_event.brainstorm_proposal_added.v1` and `pm.collaboration_event.brainstorm_proposal_added.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-473. Oracles ATS-243. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-brainstorm-proposal-added` at revision 1.0.0 (DL-2153); prepared row: `Plans/collaboration_event_admission.json`, row for `brainstorm.proposal_added`.

```yaml
plan_unit_id: CWR-118
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for brainstorm.proposal_added, prepared before admission and registered as family event-family-brainstorm-proposal-added at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2153). It
  records one normalized BrainstormProposal record committed in a BrainStorm run. It is emitted when the
  Normalize phase has committed the normalized proposal record. A blind-round proposal is committed only after
  every blind proposal of that round is in or its slot has an outcome, so the event is never appended while
  the blind phase is open. A later-round proposal (a hybrid in Debate) is added when its normalized record is
  committed. Never for a submission still inside the blind phase, a Wonderer pass or lead (those are messages
  and artifacts), a vote, or migration of the retired hidden overlay (section 17: it never fabricates a
  proposal). The producer is CollaborationRuntime through
  CollaborationRuntime.release_proposal(ProposalNormalized). The owner commits the normalized proposal record
  with the prepared event and appends the event; the proposal reaches other participants and the coordinator
  only after the first receipt. Text protection (DL-090). The event carries no proposal text: no approach,
  assumptions, benefits, costs, risks, migrations, cross-system effects, validation, rollback or evidence.
  That text stays in the proposal record, which proposal_record_ref names. Deleting the chat deletes the event
  under the chat-lifetime policy; the record and its text follow the same chat lifetime, holds and deletion deadlines under E-CARDS-1 1c A,
  and the event neither holds nor extends it. Readers disclose a proposal row only after the protocol releases
  it (CWR-013). Payload CV-473, persistence SP-473, oracles ATS-243; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-007, CWR-013]
unblocks: []
acceptance_criteria:
  - "brainstorm.proposal_added is appended only by CollaborationRuntime through CollaborationRuntime.release_proposal(ProposalNormalized), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; proposal text stays in the proposal record and the event neither holds nor extends it."
  - "Its payload is CV-473, its persistence SP-473 and its oracles ATS-243, and it is registered as family event-family-brainstorm-proposal-added at revision 1.0.0 (DL-2153); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-243"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_brainstorm_proposal_added
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "brainstorm.proposal_added"
  - "CollaborationRuntime.release_proposal"
  - "pm.collaboration_event.brainstorm_proposal_added.v1"
  - "pm.collaboration_event.brainstorm_proposal_added.application.v1"
negative_constraints:
  - "Do not emit brainstorm.proposal_added from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer brainstorm.proposal_added from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-473, ContractName:Plans/storage-plan.md#SP-473, ContractName:Plans/Automated_Testing_System.md#ATS-243, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-brainstorm-vote-added"></a>
### CWR-119 - The brainstorm.vote_added event contract

**Records.** `brainstorm.vote_added` records one `BrainstormVote` record committed in the Vote phase. Authority: DL-090; semantic sources: section 8.5 phase 6 (each participant records position, confidence, reason, evidence and hard-constraint conflicts); section 8.6 and CWR-027 (hard constraints by id; voting informs synthesis); PART-011..015, WONV-003..006 (an active Wonderer never votes; only a reconfigured role's current attempt may vote); section 12 `pm.brainstorm.vote.v1`.

**Emitted when.** A core participant's vote record is committed in the Vote phase.

**Never emitted.** Never for the Wonderer (it abstains and is excluded from the denominators without a vote record), Grill Me (a switch with no vote), a superseded attempt, a Review reviewer vote (Review votes live in the finding record) or a display of `Abstained`.

**Producer and order.** The entry point is `CollaborationRuntime.record_vote(VoteCast)`, newly named here under DL-090. The owner commits the vote record with the prepared event and appends the event; tallies count it only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-474.

**Text and custody.** The vote's reason and evidence are text and stay in the vote record; the event carries the position, confidence and constraint IDs only.

**Withdrawal.** While it is withdrawn new BrainStorm runs are refused; an active BrainStorm cannot record votes and never infers one. SP-474 states the fences.

**Bindings.** Payload CV-474: `pm.collaboration_event.brainstorm_vote_added.v1` and `pm.collaboration_event.brainstorm_vote_added.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-474. Oracles ATS-244. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-brainstorm-vote-added` at revision 1.0.0 (DL-2154); prepared row: `Plans/collaboration_event_admission.json`, row for `brainstorm.vote_added`.

```yaml
plan_unit_id: CWR-119
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for brainstorm.vote_added, prepared before admission and registered as family event-family-brainstorm-vote-added at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2154). It records
  one BrainstormVote record committed in the Vote phase. It is emitted when a core participant's vote record
  is committed in the Vote phase. Never for the Wonderer (it abstains and is excluded from the denominators
  without a vote record), Grill Me (a switch with no vote), a superseded attempt, a Review reviewer vote
  (Review votes live in the finding record) or a display of Abstained. The producer is CollaborationRuntime
  through CollaborationRuntime.record_vote(VoteCast). The owner commits the vote record with the prepared
  event and appends the event; tallies count it only after the first receipt. The vote's reason and evidence
  are text and stay in the vote record; the event carries the position, confidence and constraint IDs only.
  Payload CV-474, persistence SP-474, oracles ATS-244; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-007, CWR-027]
unblocks: []
acceptance_criteria:
  - "brainstorm.vote_added is appended only by CollaborationRuntime through CollaborationRuntime.record_vote(VoteCast), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; the vote's reason and evidence stay in the vote record."
  - "Its payload is CV-474, its persistence SP-474 and its oracles ATS-244, and it is registered as family event-family-brainstorm-vote-added at revision 1.0.0 (DL-2154); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-244"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_brainstorm_vote_added
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "brainstorm.vote_added"
  - "CollaborationRuntime.record_vote"
  - "pm.collaboration_event.brainstorm_vote_added.v1"
  - "pm.collaboration_event.brainstorm_vote_added.application.v1"
negative_constraints:
  - "Do not emit brainstorm.vote_added from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer brainstorm.vote_added from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-474, ContractName:Plans/storage-plan.md#SP-474, ContractName:Plans/Automated_Testing_System.md#ATS-244, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-brainstorm-plan-synthesized"></a>
### CWR-120 - The brainstorm.plan_synthesized event contract

**Records.** `brainstorm.plan_synthesized` records the one Deep Plan a BrainStorm run produced, as the Plan owner created it. Authority: DL-090; semantic sources: section 8.1 (BrainStorm always ends in exactly one Deep Plan document); section 8.7 (synthesis requests Plan creation through `cmd.brainstorm.synthesize_plan`, which returns the Plan owner's create result); section 9.2 and CWR-041 (synthesis waits for passes, dispositions and lead research, and closes lead admission); PART-011..015 and CWR-027 (ties resolved by the coordinator; dissent preserved).

**Emitted when.** `cmd.brainstorm.synthesize_plan` has returned the Plan owner's committed `AssistantPlanCreateResult`, and the runtime has committed the run's synthesis binding to that Plan identity and version.

**Never emitted.** Never for a synthesis request the Plan owner refused, a request unavailable while a pass, undecided lead or lead research remains, a second Plan for the same run, or a Chat Room promotion to a Plan (`cmd.chat_room.promote_to_plan` is a Chat Room promotion, not a BrainStorm synthesis).

**Producer and order.** The entry point is `CollaborationRuntime.record_synthesis(PlanCreated)`, newly named here under DL-090. The Plan owner commits the Plan; the runtime then commits its synthesis binding with the prepared event and appends the event. The BrainStorm card keeps its place (section 8.7). It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-475.

**Text and custody.** The Plan's text belongs to the Plan owner; dissent and alternatives are counted, never quoted.

**Withdrawal.** While it is withdrawn new BrainStorm runs are refused; an active BrainStorm cannot record its Plan and cannot complete. SP-475 states the fences.

**Bindings.** Payload CV-475: `pm.collaboration_event.brainstorm_plan_synthesized.v1` and `pm.collaboration_event.brainstorm_plan_synthesized.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-475. Oracles ATS-245. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-brainstorm-plan-synthesized` at revision 1.0.0 (DL-2152); prepared row: `Plans/collaboration_event_admission.json`, row for `brainstorm.plan_synthesized`.

```yaml
plan_unit_id: CWR-120
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for brainstorm.plan_synthesized, prepared before admission and registered as family event-family-brainstorm-plan-synthesized at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2152). It
  records the one Deep Plan a BrainStorm run produced, as the Plan owner created it. It is emitted when
  cmd.brainstorm.synthesize_plan has returned the Plan owner's committed AssistantPlanCreateResult, and the
  runtime has committed the run's synthesis binding to that Plan identity and version. Never for a synthesis
  request the Plan owner refused, a request unavailable while a pass, undecided lead or lead research remains,
  a second Plan for the same run, or a Chat Room promotion to a Plan (cmd.chat_room.promote_to_plan is a Chat
  Room promotion, not a BrainStorm synthesis). The producer is CollaborationRuntime through
  CollaborationRuntime.record_synthesis(PlanCreated). The Plan owner commits the Plan; the runtime then
  commits its synthesis binding with the prepared event and appends the event. The BrainStorm card keeps its
  place (section 8.7). The Plan's text belongs to the Plan owner; dissent and alternatives are counted, never
  quoted. Payload CV-475, persistence SP-475, oracles ATS-245; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-007, CWR-027, CWR-041]
unblocks: []
acceptance_criteria:
  - "brainstorm.plan_synthesized is appended only by CollaborationRuntime through CollaborationRuntime.record_synthesis(PlanCreated), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-475, its persistence SP-475 and its oracles ATS-245, and it is registered as family event-family-brainstorm-plan-synthesized at revision 1.0.0 (DL-2152); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-245"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_brainstorm_plan_synthesized
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "brainstorm.plan_synthesized"
  - "CollaborationRuntime.record_synthesis"
  - "pm.collaboration_event.brainstorm_plan_synthesized.v1"
  - "pm.collaboration_event.brainstorm_plan_synthesized.application.v1"
negative_constraints:
  - "Do not emit brainstorm.plan_synthesized from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer brainstorm.plan_synthesized from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-475, ContractName:Plans/storage-plan.md#SP-475, ContractName:Plans/Automated_Testing_System.md#ATS-245, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-review-finding-added"></a>
### CWR-121 - The review.finding_added event contract

**Records.** `review.finding_added` records one normalized `ReviewFinding` record committed in a Review run. Authority: DL-090; semantic sources: section 7.4 (initial passes run blind and concurrently); section 7.5 (normalization under finding_key keeps every originating reviewer and evidence ref); section 7.2 and 15 (findings from differing target hashes never merge); section 12 `pm.review.finding.v1`; CWR-013 (independent reviewer notes stay inaccessible until released); DL-090 (findings carry their own text).

**Emitted when.** After the initial passes complete, normalization commits a finding record under its `finding_key` with every originating reviewer. Nothing is added while an initial pass is still blind.

**Never emitted.** Never for a reviewer's raw pass output, a candidate before normalization, a pass run against a different frozen pack (excluded from corroboration, section 15), a re-run comparison (CWR-026: display-only, never persisted as a finding) or a taught-rule check (AMS-053).

**Producer and order.** The entry point is `CollaborationRuntime.release_finding(FindingNormalized)`, newly named here under DL-090. The owner commits the normalized finding record with the prepared event and appends the event; reviewers receive the normalized candidates for corroboration only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-476.

**Text and custody.** Text protection (DL-090). The event carries no finding text: no claim, category, evidence, dissent or proposed remediation. That text stays in the finding record, which `finding_record_ref` names. Deleting the chat deletes the event under the chat-lifetime policy; the record and its text follow the same chat lifetime, holds and deletion deadlines under E-CARDS-1 1c A. Readers disclose a finding only after normalization releases it (CWR-013).

**Withdrawal.** While it is withdrawn new Review runs are refused; an active Review cannot normalize findings and cannot finalize. SP-476 states the fences.

**Bindings.** Payload CV-476: `pm.collaboration_event.review_finding_added.v1` and `pm.collaboration_event.review_finding_added.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-476. Oracles ATS-246. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-review-finding-added` at revision 1.0.0 (DL-2372); prepared row: `Plans/collaboration_event_admission.json`, row for `review.finding_added`.

```yaml
plan_unit_id: CWR-121
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for review.finding_added, prepared before admission and registered as family event-family-review-finding-added at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2372). It records
  one normalized ReviewFinding record committed in a Review run. It is emitted when after the initial passes
  complete, normalization commits a finding record under its finding_key with every originating reviewer.
  Nothing is added while an initial pass is still blind. Never for a reviewer's raw pass output, a candidate
  before normalization, a pass run against a different frozen pack (excluded from corroboration, section 15),
  a re-run comparison (CWR-026: display-only, never persisted as a finding) or a taught-rule check (AMS-053).
  The producer is CollaborationRuntime through CollaborationRuntime.release_finding(FindingNormalized). The
  owner commits the normalized finding record with the prepared event and appends the event; reviewers receive
  the normalized candidates for corroboration only after the first receipt. Text protection (DL-090). The
  event carries no finding text: no claim, category, evidence, dissent or proposed remediation. That text
  stays in the finding record, which finding_record_ref names. Deleting the chat deletes the event under the
  chat-lifetime policy; the record and its text follow the same chat lifetime, holds and deletion deadlines under E-CARDS-1 1c A. Readers
  disclose a finding only after normalization releases it (CWR-013). Payload CV-476, persistence SP-476,
  oracles ATS-246; kept as long as the run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-006, CWR-013]
unblocks: []
acceptance_criteria:
  - "review.finding_added is appended only by CollaborationRuntime through CollaborationRuntime.release_finding(FindingNormalized), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; finding text stays in the finding record and the event neither holds nor extends it."
  - "Its payload is CV-476, its persistence SP-476 and its oracles ATS-246, and it is registered as family event-family-review-finding-added at revision 1.0.0 (DL-2372); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-246"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_review_finding_added
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "review.finding_added"
  - "CollaborationRuntime.release_finding"
  - "pm.collaboration_event.review_finding_added.v1"
  - "pm.collaboration_event.review_finding_added.application.v1"
negative_constraints:
  - "Do not emit review.finding_added from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer review.finding_added from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-476, ContractName:Plans/storage-plan.md#SP-476, ContractName:Plans/Automated_Testing_System.md#ATS-246, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-review-finding-dispositioned"></a>
### CWR-122 - The review.finding_dispositioned event contract

**Records.** `review.finding_dispositioned` records the coordinator's or adjudicator's final disposition of one finding. Authority: DL-090; semantic sources: section 7.5 (the coordinator or adjudicator produces the final disposition per finding and preserves dissent; severity is a separate axis); PART-007..010 (only admitted, current, completed attempts corroborate; lack of quorum never renders as consensus); CWR-026 (follow-on selection reads confirmed findings).

**Emitted when.** The adjudication has committed the finding record's final `disposition` with its confidence and preserved dissent.

**Never emitted.** Never for a reviewer's corroboration vote (votes live in the finding record's `reviewer_votes`), for a vote from a failed, timed-out, unavailable, canceled, stale or waived attempt, or for a disposition the adjudicator has not finalized.

**Producer and order.** The entry point is `CollaborationRuntime.record_adjudication(FindingAdjudicated)`, newly named here under DL-090. The owner commits the final disposition with the prepared event and appends the event; follow-on actions read it only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-477.

**Text and custody.** Text protection (DL-090). Dissent and the adjudication's reasoning are text and stay in the finding record; the event carries counts, the closed disposition and refs only. Its deletion follows the chat, and the record and its text follow the chat lifetime, holds and deletion deadlines under E-CARDS-1 1c A.

**Withdrawal.** While it is withdrawn new Review runs are refused; an active Review cannot record dispositions and cannot finalize. SP-477 states the fences.

**Bindings.** Payload CV-477: `pm.collaboration_event.review_finding_dispositioned.v1` and `pm.collaboration_event.review_finding_dispositioned.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-477. Oracles ATS-247. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-review-finding-dispositioned` at revision 1.0.0 (DL-2373); prepared row: `Plans/collaboration_event_admission.json`, row for `review.finding_dispositioned`.

```yaml
plan_unit_id: CWR-122
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for review.finding_dispositioned, prepared before admission and registered as family event-family-review-finding-dispositioned at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2373). It
  records the coordinator's or adjudicator's final disposition of one finding. It is emitted when the
  adjudication has committed the finding record's final disposition with its confidence and preserved dissent.
  Never for a reviewer's corroboration vote (votes live in the finding record's reviewer_votes), for a vote
  from a failed, timed-out, unavailable, canceled, stale or waived attempt, or for a disposition the
  adjudicator has not finalized. The producer is CollaborationRuntime through
  CollaborationRuntime.record_adjudication(FindingAdjudicated). The owner commits the final disposition with
  the prepared event and appends the event; follow-on actions read it only after the first receipt. Text
  protection (DL-090). Dissent and the adjudication's reasoning are text and stay in the finding record; the
  event carries counts, the closed disposition and refs only. Its deletion follows the chat, and the record's
  text follows the chat lifetime, holds and deadlines under E-CARDS-1 1c A. Payload CV-477, persistence SP-477, oracles ATS-247; kept as long as
  the run's chat exists, RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-006, CWR-026]
unblocks: []
acceptance_criteria:
  - "review.finding_dispositioned is appended only by CollaborationRuntime through CollaborationRuntime.record_adjudication(FindingAdjudicated), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; dissent and reasoning stay in the finding record."
  - "Its payload is CV-477, its persistence SP-477 and its oracles ATS-247, and it is registered as family event-family-review-finding-dispositioned at revision 1.0.0 (DL-2373); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-247"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_review_finding_dispositioned
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "review.finding_dispositioned"
  - "CollaborationRuntime.record_adjudication"
  - "pm.collaboration_event.review_finding_dispositioned.v1"
  - "pm.collaboration_event.review_finding_dispositioned.application.v1"
negative_constraints:
  - "Do not emit review.finding_dispositioned from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer review.finding_dispositioned from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-477, ContractName:Plans/storage-plan.md#SP-477, ContractName:Plans/Automated_Testing_System.md#ATS-247, ContractName:Plans/Decision_Log.md#DL-090

<a id="collaboration-event-review-artifact-finalized"></a>
### CWR-123 - The review.artifact_finalized event contract

**Records.** `review.artifact_finalized` records the publication of a Review run's one versioned, read-only Review artifact. Authority: DL-090; semantic sources: section 7.6 (one versioned, read-only Review artifact with target identity and hash, reviewers, findings by disposition and dissent); PART-007..010 (one reviewer is a single-pass result; partial coverage stays attention-required until accepted; the artifact identifies partial coverage); section 7.2, CWR-026, CWR-031 (finish_stale with accept_stale_target and an explicit staleness disclosure).

**Emitted when.** Every finding has its final disposition and the artifact owner has created the Review artifact version, which `collaboration.artifact_added` has recorded for the run; the runtime commits the finalization.

**Never emitted.** Never for a partial review that was not accepted, a stale target that was not explicitly accepted, a second artifact for the same run (Run Another Review is a new run), an export, or a re-run comparison.

**Producer and order.** The entry point is `CollaborationRuntime.finalize_review(ReviewArtifactFinalized)`, newly named here under DL-090. The artifact owner creates the version, `collaboration.artifact_added` records it, the runtime commits the finalization with the prepared event and appends this event; the thread summary links the artifact only after the first receipt. It follows CWR-105's order and prepared-event rule; its admission checks and transitions are SP-478.

**Text and custody.** The artifact's text stays with the artifact owner; the event carries refs, hashes, counts and flags only.

**Withdrawal.** While it is withdrawn new Review runs are refused; an active Review cannot finalize and cannot complete. SP-478 states the fences.

**Bindings.** Payload CV-478: `pm.collaboration_event.review_artifact_finalized.v1` and `pm.collaboration_event.review_artifact_finalized.application.v1` in `Plans/collaboration_event_payloads.schema.json`. Persistence SP-478. Oracles ATS-248. Retention: kept as long as the run's chat exists (DL-092, DL-292), `RP-CHAT-THREAD-LIFETIME@1.0.0` materialized in the Storage registry. Registry row: `Plans/event_family_registry.json`, `event-family-review-artifact-finalized` at revision 1.0.0 (DL-2371); prepared row: `Plans/collaboration_event_admission.json`, row for `review.artifact_finalized`.

```yaml
plan_unit_id: CWR-123
unit_type: requirement
status: accepted
owner_doc: Plans/Collaborative_Workflows.md
canonical_text: >-
  Newly authored owner contract under DL-090 for review.artifact_finalized, prepared before admission and registered as family event-family-review-artifact-finalized at revision 1.0.0 in admission merge 2 of PNC-019 (DL-2371). It
  records the publication of a Review run's one versioned, read-only Review artifact. It is emitted when every
  finding has its final disposition and the artifact owner has created the Review artifact version, which
  collaboration.artifact_added has recorded for the run; the runtime commits the finalization. Never for a
  partial review that was not accepted, a stale target that was not explicitly accepted, a second artifact for
  the same run (Run Another Review is a new run), an export, or a re-run comparison. The producer is
  CollaborationRuntime through CollaborationRuntime.finalize_review(ReviewArtifactFinalized). The artifact
  owner creates the version, collaboration.artifact_added records it, the runtime commits the finalization
  with the prepared event and appends this event; the thread summary links the artifact only after the first
  receipt. The artifact's text stays with the artifact owner; the event carries refs, hashes, counts and flags
  only. Payload CV-478, persistence SP-478, oracles ATS-248; kept as long as the run's chat exists,
  RP-CHAT-THREAD-LIFETIME@1.0.0 materialized.
gui_related: false
gui_classification_reason: "Defines persisted event contracts, identity, custody and checks, not presentation."
split_recommended: false
depends_on: [CWR-105, DL-090, DL-092, DL-292, CWR-006, CWR-026]
unblocks: []
acceptance_criteria:
  - "review.artifact_finalized is appended only by CollaborationRuntime through CollaborationRuntime.finalize_review(ReviewArtifactFinalized), after the owner commit of the fact it records."
  - "It is never emitted in the cases this unit lists under Never emitted."
  - "Its typed result or next protocol step follows its first receipt, and recovery appends only its prepared identity."
  - "It carries no user or participant text; only identities, closed codes, counts, hashes and references."
  - "Its payload is CV-478, its persistence SP-478 and its oracles ATS-248, and it is registered as family event-family-review-artifact-finalized at revision 1.0.0 (DL-2371); registry membership supplies no producer adoption or native-installation proof."
validation_surfaces:
  - "python3 scripts/pm_collaboration_events.py"
  - "Plans/collaboration_event_contract_fixtures.json"
  - "Plans/collaboration_event_payloads.schema.json"
  - "Plans/collaboration_projection_contracts.schema.json"
  - "Plans/collaboration_event_admission.json"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "python3 scripts/pm-plan-index.py validate"
  - "Plans/Automated_Testing_System.md#ATS-248"
risk_class: collaborative_event_semantic_drift
reasoning_tier: high
context_scope: collaborative_event_review_artifact_finalized
implementation_surfaces:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-090"
  - "Plans/Decision_Log.md#DL-091"
  - "Plans/Decision_Log.md#DL-092"
  - "Plans/Decision_Log.md#DL-292"
  - "reports/event-authority-20261104/DC-binding-search.md"
  - "/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/L8/REPORT.md"
preserved_exact_tokens:
  - "review.artifact_finalized"
  - "CollaborationRuntime.finalize_review"
  - "pm.collaboration_event.review_artifact_finalized.v1"
  - "pm.collaboration_event.review_artifact_finalized.application.v1"
negative_constraints:
  - "Do not emit review.artifact_finalized from any producer other than CollaborationRuntime, or read its registry row as producer adoption or native-installation proof."
  - "Do not infer review.artifact_finalized from a sibling family, a rendered card or a provider signal."
  - "Do not carry user or participant text in its payload."
owner_hints:
  - Plans/Collaborative_Workflows.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Collaborative_Workflows.md#CWR-105, ContractName:Plans/Contracts_V0.md#CV-478, ContractName:Plans/storage-plan.md#SP-478, ContractName:Plans/Automated_Testing_System.md#ATS-248, ContractName:Plans/Decision_Log.md#DL-090

