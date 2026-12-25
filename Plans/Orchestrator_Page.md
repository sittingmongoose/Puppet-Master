# Orchestrator Page -- Single-Page Seven-Tab Specification


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

Owner-section marker list:
- Owner-first canonicalization order
- Shared governance/runtime record envelope
- Concern record family definition
- Concern lifecycle and resolution kinds
- Concern routing and object-first search behavior
- Concern action policy and authority model
- Concern linkage to adjacent families
- Promotion classes and gate evidence
- Focused run and historical routing contract
- Source Control and worktree handshake
- Projection trust and action gating
- Progress-only widget hostability
- Shared escalation ladder
- Action-surface policy
- Glossary and help governance
- Notification routing policy
- Project summary projection
- Project attention projection
- Account switch and pressure history
- Coverage blocker concern lifecycle owner section
- Concern owner vs creator vs resolver separation
- Concern source-event vs record vs projection split
- Dismissed vs resolved rationale enforcement
- Concern update heuristics
- Help entry template and related-concept clusters
- Blocked-owner eight-kind taxonomy and escalation ladder surfaces
- Artifact envelope routing preference
- Recommended minimum concern record shape
- Concern ownership / authority direction


## 1. Scope and canonical model

Orchestrator is the core scheduling, concern tracking, blocked-state handling, and runtime-identity management system. It is not the UI, CLI, or external provider.

The /page-shell is a seven-tab single-page surface with canonical tabs `Progress`, `Plan Compile`, `Seams`, `Node Graph`, `Evidence`, `History`, and `Ledger`. Node Graph Display remains a native Orchestrator view over `Plans/Orchestrator_Page.md`, `Plans/orchestrator-subagent-integration.md`, `/Orchestrator_Page.md`, and `/orchestrator-subagent-integration.md`; `Plan Compile` is a dedicated compile projection tab, and `Tiers` plus tier-era tab labels survive only as compatibility/search aliases while the canonical runtime model is node/package/seam/lane aware.

### GUI / PMConcept Plan Compile launch repair (2026-07-02)

Orchestrator Plan Compile consumes the Planning Wizard `Approve And Build` approval transaction; it does not create a second ordinary build launch. When `cmd.planning_wizard.approve_and_build` succeeds locally, Orchestrator opens `Plan Compile` with either the returned durable `plan_compile_run_id` or a pending-launch projection tied to the approval command and idempotency key. If `PlanApproved` publication or projection reconciliation lags, the tab displays pending-launch status and then binds to the durable `PlanCompileRun` without creating a duplicate.

The Orchestrator GUI must not expose `START`, `BUILD`, or `Approve & Continue` as ordinary launch controls for the same approval inputs. Retained controls use scoped commands: `Open Plan Compile` focuses the Plan Compile tab, `Open Build` is disabled until `BuildStarted` or a resulting build identity exists, and HITL continuation uses `cmd.runtime.approve` or another blocked-action command with approval scope, disabled reason, and receipt evidence. Stale `tiers` tab ids are compatibility/search aliases only; active route payloads use `tab_id = plan_compile`.

Blocked and HITL routing records preserve `/blocking/HITL`, `/model/effort/persona/account`, `/target`, `/display`, `/snapshot`, field-shape, resolution_thread, `/severity/blocking`, `/review/corroboration`, `/chat`, `/result`, `/package`, `/fallback`, safe-point, lane, review, attempt, and promotion fields so blocked decisions remain reconstructable from the displayed page state.

Runtime artifact schema references preserve schema-family, `Plans/Runtime_Artifacts_Panel.md`, `/Runtime_Artifacts_Panel.md`, and `/project` when Orchestrator points into artifact panels or project-scoped artifact records.

Stale widget compatibility is explicit: stale-spec, widget-card, widget.tier_tree, Orchestrator single-page with 6 tabs, tier/session, `Plans/feature-list.md`, `/feature-list.md`, tier_id, `/session`, `/orchestrator`, `/task/subtask`, widget.current_task, widget.progress_bars, and Tiers are legacy compatibility inputs rather than the current ownership model.

Attention routing classifies concern records with attention-card-worthy, seam.*, node.*, package.*, account.*, recovery.*, promotion.*, history-only, badge-worthy, graph_patch.*, corroboration.*, action-required, chat-thread-worthy, `/UI`, graph_patch, and user-facing flags.

Concern actions expose audit_fields and action metadata: resulting_status_or_lineage, confirmation_level, rationale_required, allowed_actor_kinds, and reversibility are mandatory fields for action audit and display.

Projection freshness can be actor-driven or user-driven. projection-freshness, `/account`, trust_tier, switch-history, and concrete-account details must remain visible when account state or projection trust affects Orchestrator behavior.

Worktree and branch context preserves base-branch, `Plans/WorktreeGitImprovement.md`, and `/WorktreeGitImprovement.md` whenever Orchestrator displays or routes worktree state.

Concern state rows preserve `/user`, `/governance`, active, resolved, dismissed, and acknowledged as canonical state and ownership context.

ownership-signaling supports noise-control and supersede behavior without collapsing resolution_kind values: merge, split, dismiss, resolve, and acknowledge remain separate action families.

Recovery patch decisions preserve `/recovery/patch`, compensating_action_only, strong, supersede, accepted_risk, none, light, merge, split, active, reopen, resolve, dismiss, reopened, and acknowledge outcomes.

Operational summaries use operational-summary, project_state:v1:{project_id}, project_id, project_state, project_summary, and projects:v1 records for project-level Orchestrator projection state.

Promotion-gate visibility is canonical Orchestrator data: lane_to_package, package_to_seam_available, seam_complete, package-level, package-overseer, `/review`, `/runtime`, `/remediation`, `/critical`, seam-consumable, and GUI readiness must be visible as separate gate facts rather than collapsed into a generic promotion state.

Live page field naming may expose live-status labels, but live-status remains bound to canonical `/storage` and runtime contracts instead of page-local authority.

Runtime and `/overseer` actors may propose actor-driven concern-state transitions, but accepted_risk, dismissed, and acknowledged outcomes retain explicit authority checks and audit lineage.

Prompt and defaulting references preserve `Plans/Prompt_Pipeline.md`, Prompt_Pipeline, tier_id, plan_or_tier_default, and `/package/node/lane` compatibility while the active Orchestrator authority model remains package, node, and lane scoped.

Orchestrator ownership is limited to page layout and controls, view-model/projections, and run control intents; canonical runtime enums, event semantics, and scheduler truth remain owned by runtime, storage, and scheduler contracts instead of page-local prose.

Worktree projection rows preserve `Plans/WorktreeGitImprovement.md`, `/WorktreeGitImprovement.md`, and `/lane-aware` vocabulary whenever Orchestrator displays worktree state or routes worktree decisions.

Approval identity and blocked-state keying preserve `Plans/human-in-the-loop.md`, `/human-in-the-loop.md`, request_id, blocked_sequence, and `/keying` so restart and concurrency behavior cannot conflate a request identity with a sequence identity.

Dense blocked-owner views preserve `Plans/Orchestrator_Page.md`, `/Orchestrator_Page.md`, `/aging`, blocked-owner, `/switch`, dense-tab, saved-view, sort-default, and historical-mode behavior as explicit display and filtering rules.

Blocking review policy is automation-first by default, with `/HITL/critical-decision`, `/seam/other`, multi-surface notification, HITL boundaries, chat-thread-based resolution, and `/review` evidence required when package, seam, or governance policy asks for human resolution.

Primary schemas may model node-level facts, but Orchestrator must disclose where GUI, package, feature seam, lane, promotion class, contamination state, resolution thread, or effective account identity are outside node-level schema coverage.

Promotion records preserve lane_to_package, package_to_seam, seam_completion, `/reopen`, `/corroboration`, blocking refs, concern refs, review refs, decision outcome, and revocation/reopen lineage as first-class decision fields.

Bulk concern actions include `/concerns`, `/remove`, History, Evidence, and Ledger targets; selected items must keep routeable object identity when acknowledging, archiving, removing, or opening retained views.

Noise and degraded-state handling preserves `/disclosure`, `/noise`, `/degraded`, attention_required, and blocked so Orchestrator can suppress low-value alerts without hiding degraded or blocking state.

Account switch display splits account_switch_reason into current-state and historical-state facts: pressure cause, switch outcome, and historical lineage are separate fields rather than one overloaded reason string.

Worktree/source-control authority is rewrite-native: `/source-control`, `/worktree`, under-owned emitters, blocked worktree reasons, lane/worktree binding, Source Control state, and Orchestrator receipt lineage must identify one canonical owner for current state while preserving historical lineage.

Executor compatibility references preserve `Plans/Executor_Protocol.md`, Executor_Protocol, `/seam`, `/lane`, top-level, and first-class package/seam governance vocabulary so legacy scheduler addenda do not keep singular-overseer semantics alive.

Storage projection audits track downstream-assumed families from `storage-plan.md`: project summary, attention items, concern records/projections, account pressure, switch history, projection freshness, `/health`, `/projections`, and storage-plan ownership.

Alert levels separate Info, Warning, Attention, and Action Required; Dashboard summarizes `/urgency`, Orchestrator provides operational alert context, and a chat thread is reserved for situations that need user `/decision` rather than general warnings.

Acknowledgement policy preserves acknowledged as distinct from resolved and dismissed; it is for advisory `/minor/non-blocking` concerns the user has explicitly seen or `/accepted`, and blockers that require action cannot be acknowledged in place of resolution.

Projection fallback prefers projection-backed current surfaces; when trust drops, the surface stays open with last-updated, degraded reason, refresh/recover action, and a fallback to `/record`, record-backed History, Ledger, and direct evidence inspectors.

Search results carry canonical route targets rather than highlight-only matches: focused_run_id, destination tab, selected object id, optional filter payload, optional inspector `/detail`, and detail target must be reconstructable from the result.

Search and command-palette routing remains `/object-first`: results preserve exact run identity, avoid collapsing similarly named seams, `/packages/nodes`, or work packages across unrelated runs, and use the shared record-envelope route payload rather than highlight-only matches.

Concern is a high-level first-class Orchestrator object. The lifecycle includes active, acknowledged, resolved, and dismissed; runtime, package overseer, seam overseer, corroboration outcome, and graph patch logic may create canonical concerns, while workers nominate concerns rather than minting canonical concern records directly.

Runtime account examples preserve their literal display shape: `Account policy: Auto switch (Project policy)`, `Effective account: gemini-oauth-2`, `Switch reason: rate_limit_pressure`, gemini-oauth-2, and rate_limit_pressure.

Interaction policy binds concern state to escalation, blocked-owner to message routing, and stale or `/degraded` trust to notification suppression or qualification so stale/degraded trust never emits unqualified action messages.

Blocked-owner summaries identify the primary blocked owner or attention owner instead of only saying blocked; canonical examples include Run, Concern, Source Control, GitHub, Auth, Usage pressure, Wizard, and Recovery.

Trust-qualified routing distinguishes strong canonical inputs from projection-derived warnings: canonical blocked episodes, approval waits, persisted thread states, and `/wizard` states may drive strong routing, while projection-derived rows must carry trust qualification.

Worktree legacy compatibility is explicit: `WorktreeGitImprovement.md`, `/tier`, `/node`, tier_id, `/storage`, `/package`, `/worktree`, get_tier_worktree, get_tier_worktree(tier_id), owner run/tier, tier-keyed, tier-based branch/worktree naming, and older `Progress, Tiers, History, and Node Graph` labels are retained as compatibility fields, not execution-canonical authority over lane/package/node attempts. The active shell remains `Progress`, `Plan Compile`, `Seams`, `Node Graph`, `Evidence`, `History`, and `Ledger`.

Runtime cross-cutting authority records preserve command namespace promotion, capability-state ownership, cleanup/remediation lineage, packaging lineage, container publish authority, actor-scope, `/rules`, and `/remediation` ownership rather than leaving these concerns under generic runtime policy.

The concern action-model keeps user-facing GUI actions narrow: open, focus, open evidence, open history, open ledger, acknowledge, dismiss where allowed, open resolution thread, and approve/reject only for true `/HITL` boundaries; runtime `/overseer` actions remain non-generic and cover request corroboration, route to remediation, request graph patch, severity `/owner` mutation, merge `/split`, and true resolution.

Stale projection fallback degrades from summary `/projection` surfaces to direct record-backed inspection; Ledger and direct record views are the trust anchor under degraded projection health, and only current `/generation-matched` direct records may support action.

Promotion state transitions are explicit runtime state, not implicit side effects: automation-first remains the default, optional HITL may pause an otherwise-valid promotion, and `/HITL/critical` promotion states must surface on Dashboard, Orchestrator, and a spawned chat thread.

Tier authority is compatibility state only: tiers may remain first-class in widgets, breadcrumbs, HITL boundaries, and state displays, but `/package/seam`, node, package, seam, and lane authority determine canonical execution input.

Every mutating action is classified by confirmation level and reversibility so the UI can separate low-risk navigation from irreversible or high-confirmation mutations.

Notification mapping sends everything chronologically to History; Progress and Dashboard show active warnings, attention, blocked states, `/severity` markers, and badges; `/thread`, chat, or `/input` surfaces are reserved for user decisions, while system notifications stay high-value and sparse.

Escalation examples preserve owner-specific routing: User may receive `/chat`, `/Progress` CtA, Dashboard CtA, or system notification; Package Overseer, Seam Overseer, and Corroboration use operational surfaces first; Runtime, Recovery, and Graph Patch often route to `/History/Node` and Progress/History/Node Graph; External Resource usually starts as `/banner` before system notification.

Concern notification alignment preserves acknowledged as reminder-noise reduction, active plus execution impact as escalation input, and dismissed as presentation suppression without clearing canonical blocked episodes that remain active.

Reconciliation risk is modeled as authority semantics as much as storage or `/schema` drift, so Orchestrator must preserve owner authority alongside schema-facing projection records.

Native surface ownership preserves `Widget_System.md`, Widget_System, `Orchestrator_Page.md`, Orchestrator_Page, widget-composed, widget-heavy, and Progress compatibility: only Progress remains widget-heavy, while Plan Compile, Node Graph, Seams, Evidence, History, and Ledger are native Orchestrator surfaces.

The canonical concern action matrix spans confirmation level, rationale requirements, who may perform the action, reversibility model, and lineage side effects for every action family.

Lane and worktree help is intentionally asymmetric across surfaces: Orchestrator explains lane as the operational object, while Source Control explains worktree as the concrete Git object.

Concern and trust ownership distinguishes remediation-linked finding_refs[] and finding_refs from non-remediation concern posture, projection freshness, and degraded-action gating; these must have a canonical owner rather than only node rendering.

Cross-doc account ownership remains open for `Multi-Account.md` references: design-open questions are not closed while requested concrete account, switch history, conversational actor fields, and trust behavior still cross-doc ownership boundaries.

Project summaries preserve project_summary, project_id, activity_state, attention_state, health_state, primary_owner_kind, primary_reason_code, primary_attention_item_id, primary_object_ref, active_run_count, background_run_count, blocked_run_count, attention_item_count, historical_run_count, projection_trust_state, summary_generated_at_utc, and last_activity_at_utc.

Usage and multi-account surface split is explicit: Projects shows coarse `/usage` and `/account` pressure, Dashboard shows cross-project pressure, Orchestrator shows execution-specific provider/account pressure, and the Usage page owns account-level breakdown, role usage view, switch history, and `/multi-account` redesign scope.

Concern lifecycle remains active, acknowledged, resolved, and dismissed; duplicate lifecycle references must preserve the same four states rather than introduce alternate terminal vocabulary.

Review records preserve review_id, review kind, package review, seam review, verifier/reviewer review, target scope refs, requested `/effective` `/reviewer` identity, review criteria `/profile`, findings summary, finding refs, concern refs, verdict, decision, linked artifacts `/evidence`, and timestamps.

Historical state rules distinguish blocked episodes, concern resolution, and annotation workflow: a blocked episode can become historical after resolution, concern can resolve through accepted_risk or superseded as well as fixed, and annotation resolved is workflow completion rather than proof that the runtime problem disappeared.

Repeated lifecycle evidence keeps active, acknowledged, resolved, and dismissed as the canonical concern lifecycle for both earlier and later references.

Provider pressure and account switches support both provider-wide and account-specific views so account pressure episodes and switch events can aggregate by provider while preserving concrete account lineage.

Governance/runtime records use a shared record-envelope plus a family payload block. Concern payloads carry severity, category, owner, lifecycle, and resolution_kind; promotion payloads carry promotion_class, source_scope, target_scope, canonical verdict, and revoked `/reopened` lineage; recovery payloads carry blocked episode refs, action ids, preconditions, results, and safe-point refs; review payloads carry review scope, findings counts, unresolved findings, verdict, and canonical findings summary refs. Corroboration, promotion, graph-patch, and projection-trust records consume the `CV-315` / `SP-233` contract-storage owner pair for payload fields, state transitions, durable keys, and revalidation gates. Family payloads remain structured records distinct from artifacts or rendered summaries.

Open owner-decision guardrails remain explicit rather than hidden: requested concrete account, operational identity / actor role, switch-history and pressure timeline, projection-freshness naming/ownership, and concern-transition authority splits retain design-open status until their owning docs close them. Usage and account projections stay project-scoped by default; multi-project Usage/accounting cost aggregation is a separate later accounting concern only, and per-project Orchestrator storage `/projection` remains the active direction. That accounting deferral never defers or retires the required All Active cross-Project Named Plan scope: OP-037 keeps compact cross-Project Plan aggregation mandatory on this page.

Authority presentation must not collapse back to one monolithic Puppet Master center. Seam/package overseer scopes, `/package` authority, blocked-owner attribution, and `/system/user` separation stay visible, and GitHub auth `/scope/rate-limit` failures raise concern-aware hooks without turning blocked-owner semantics into generic error banners.

Reconciliation readiness is classified instead of treated as one undifferentiated blocker: still-structural gaps, spec-integrity failures, and plain reconciliation cleanup are separate `/owner` buckets for retargeting owner docs, stale consumers, and mirror/checklist followers.

### Search, routing, and action policy

#### Concern routing and object-first search behavior
- Concern search results route as run-aware, object-first results with focused-run and target-tab context.
- Concern drill-down preserves the selected `concern_id` and related object context.

#### Concern action policy and authority model
- Concern actions define actor authority, confirmation, rationale, reversibility, and audit fields.
- `acknowledged`, `dismissed`, `resolved`, and structural lineage edits remain distinct actions.

#### Projection trust and action gating
- Orchestrator surfaces use the projection states `current`, `refreshing`, `stale`, `degraded`, and `unavailable`.
- Sensitive actions require `current` data or direct canonical revalidation; degraded mode falls back to record-backed views.
- `/weak-integration/freshness` is a concern-backed projection guard: `category = weak_integration` applies when an owner record, consumer projection, or corroborating source for a seam is missing, stale, degraded, or mutually inconsistent.
- Freshness is buildable state: mutation-capable projections carry `projection_state`, `last_observed_at`, `source_event_ref`, and `revalidation_route`; `stale`, `degraded`, and `unavailable` disable mutation unless the owner surface performs current direct revalidation first.

#### Temporal wait and stale-observation presentation
- Orchestrator renders wait and timeout semantics from canonical runtime/storage projections rather than guessing from elapsed wall-clock time.
- A scheduled workflow with no fresh observation displays a stale-observation or refresh-needed state, not `skipped/failed`, until the owner source reports a missed run or a configured overdue threshold is reached.
- Known future-timestamp waits, environment wait timers, approval waits, queue waits, and other long-governance-wait states do not produce stall banners and do not invoke auto-pause behavior meant for `deadlock/stall`.
- When a timer actually expires, the visible card shows the retained `timeout_class` (`hard execution timeout`, `inactivity timeout`, `polling timeout`, `reconnect timeout`, or `user-visible wait timer expiry`) and routes recovery through the stored blocked episode or receipt.
- Surfaces may show waiting-until or next-observation-due copy, but that copy remains presentation; it does not create a new blocked reason, failure class, or receipt identity.

#### Progress-only widget hostability
- Widget-composed Orchestrator content is restricted to `Progress`.
- `orchestrator:progress` persists separately from Dashboard and Usage layouts.

#### Action-surface policy
- Every affordance is classified by navigation vs mutation, palette visibility, shortcut eligibility, multi-target safety, and confirmation/reversibility.
- Bulk actions default to navigation and triage rather than live execution mutation.

#### Progress widget catalog and drill mappings
- Orchestrator consumes the same 13-widget Progress catalog from `Plans/Widget_System.md` (`Catalog source and drill linkage`, under its Orchestrator Progress widget scope):
  1. `progress.run-overview` → Execution unit tree scoped to `focused_run_id`
  2. `progress.current-task` → Node inspector for the active execution unit
  3. `progress.lane-health` → Lane row filtered to the selected lane/worktree
  4. `progress.node-throughput` → Dense node list filtered to slow or blocked nodes
  5. `progress.blocked-concerns` → Concern lane filtered to `blocked` or `attention_required`
  6. `progress.approval-queue` → Concern inspector showing pending approvals
  7. `progress.recovery-status` → Recovery timeline for the selected concern or blocked episode
  8. `progress.artifact-receipts` → Artifact browser filtered to receipt-linked runtime artifacts
  9. `progress.worktree-state` → Source Control worktree row with lane/package/run refs
  10. `progress.account-pressure` → Historical `account_pressure_episode` list
  11. `progress.account-switches` → Historical `account_switch_event` list
  12. `progress.escalation-stack` → Project attention view focused on the shared escalation ladder
  13. `progress.attention-summary` → `project_attention_item.primary_route_payload` list
- Progress labels/taxonomy transfer with the catalog: state labels `queued|running|attention_required|blocked|recovering|degraded|complete`; action labels `Inspect|Focus run|Open evidence|Request approval|Acknowledge|Dismiss|Resolve|Retry recovery`; alert taxonomy `advisory|attention_required|blocked|escalated|degraded_projection`; event taxonomy `run_started|node_started|node_completed|concern_opened|approval_requested|approval_decided|recovery_started|recovery_completed|artifact_published|account_switched`; condition-aging keeps advisory warnings quietable, resurfaces `attention_required`, and never auto-quiets `blocked` or `escalated`.
- Tiers-first compatibility must not govern Progress widgets: phase-grouped run-graph presets, single-current-task widgets, tier-shaped correlation, and active-tier terminal selection are compatibility views only. The base-struct and prose-table layers must catch up to node/package/seam/lane runtime identity, `/package/seam` authority, and record-backed summaries.

#### Artifact envelope routing preference
- Cost-bearing artifact routing prefers `usage_event_ref` instead of timestamp heuristics when linking to Usage and Ledger.
- Runtime artifacts that summarize external operations must carry receipt linkage.
- Orchestrator may self-initiate read-only web/search/fetch/extract/research/deep-research/crawl/map work only when orchestration needs current or external source verification, issue/PR/docs currentness, or visual/dynamic browser evidence. These calls route through the PM WebOperation/BrowserAction dispatcher, not through slash-help-only command discovery, and use `websearch`, `webfetch`, `webextract`, `webresearch`, `webcrawl`, `webmap`, or `BrowserAction/Site Reader` with `invocation_source = goal`, required `agent_reason`, permission/capability gates, visible operation cards, and `orchestrator_evidence_receipts`. Orchestrator web evidence does not create WorkNodes, NodeSeeds, runtime queues, implementation files, or build tasks; it records source/evidence receipts for the current build or blocked-state decision.

#### External runtime receipt and blocked-state pivots
- Orchestrator remains the page-level recovery owner for blocked flows, while Source Control, GitHub Actions, Docker Manager, and Docker Manager Kubernetes views mirror the same blocked episode, same `blocked_reason_code`, same ordered `allowed_action_ids[]`, same requested/effective state, and same explanation text.
- Run history and blocked cards expose publish-capable chains directly: build result, Docker publish result, `publish_result_id`, template repo status/id, follow-on event refs, deployment refs, and workload refs. Missing downstream links are shown as `missing-link` explanations with `not-attempted`, blocked, failed, stale, or unknown state rather than being omitted.
- `Open running container` resolves into Docker Manager `Containers` only when a real container exists. If container URL, port, health, logs, shell, or stats discovery is uncertain, the Orchestrator card opens the Docker Manager asset row with the same uncertainty and recommended validation action.
- External side-effect receipts distinguish local-vs-remote and vs-remote outcomes. `indeterminate_remote_outcome` records `requested`, `transport_lost`, and later `reconciled` state plus a `Refresh remote state` CTA. Capability-level degradation and the local-vs-remote degraded-mode split keep local work available where safe: local Git can continue during hosted-degraded GitHub state, Docker local runtime can continue during registry outage, and manifest editing can continue while cluster access is offline.
- Mutable targets owned by an active run carry `owned_by_run`; manual mutation of owned worktrees, preview containers, or rollout-associated workloads blocks, requires explicit override, or forks control explicitly. Receipts record the override source and resulting ownership.
- Terminal-state precedence rules for cancel/complete races are explicit; examples: cancel requested after a remote run already completed, container stop requested after the container already exited or restarted, and rollout cancel requested after a new revision already became ready. The receipt reconciles to an informational terminal state such as `completed_before_cancel`, `already_stopped`, or `already_replaced` instead of overwriting the completed outcome as failed.
- The seven-tab Orchestrator page remains central but is not the owner for every remediation surface. SCM/Actions/Docker/Kubernetes lineage receipts, blocked-state recovery pivots, and exact deep-link contracts route to Source Control, GitHub Actions, Docker Manager, and Kubernetes owner surfaces rather than duplicating panel-local remediation.
- Feature-complete blocked-state wiring uses domain payload schemas. SCM blocked payloads include `dirty_worktree` and `worktree_conflict`; Actions payloads include auth expired, missing scope, no GitHub remote, rate-limited, and environment waiting for review; Docker/Kubernetes payloads include runtime unavailable, repo missing, Buildx/Bake unavailable, compose invalid, cluster unreachable, and namespace/workload missing. Actions health/failures/readiness blockers have a Dashboard/Orchestrator widget contract that carries workflow/job/step correlation, code pivots, `/job/step`, `/failures/readiness`, and `Replay from last known good` context into GitHub Actions rather than leaving Orchestrator with panel-local summaries. Orchestrator must not dispatch an Actions-dependent step from a stale readiness snapshot; it revalidates or routes to GitHub Actions before the mutation.

#### Owner-surface command routing

Orchestrator UICommand exposure for recovery and navigation is delegated to `Plans/UI_Command_Catalog.md`. Orchestrator may surface `cmd.orchestrator.open_in_source_control`, `cmd.orchestrator.open_github_actions`, `cmd.orchestrator.open_docker_manager`, `cmd.orchestrator.open_kubernetes`, and `cmd.orchestrator.open_receipt` only as route-open pivots into owner surfaces with the same `run_id`, `node_id?`, `blocked_sequence?`, `receipt_ref?`, and target owner context carried by the blocked episode or artifact receipt. Runtime mutation recovery still maps through ordered `allowed_action_ids[]` to `cmd.runtime.*`; Orchestrator MUST NOT mint panel-local mutation semantics for Source Control, GitHub Actions, Docker Manager, Kubernetes, evidence, or artifact actions.

### Current vs historical run behavior

#### Focused run and historical routing contract
- Orchestrator uses `active_run_id` / `focused_run_id` together with `focus_mode = live | historical`.
- Cross-tab deep links and search pivots stay coherent on the focused run rather than jumping back to the active run implicitly.

#### Debug resume target revalidation
- Before Orchestrator resumes a Debug investigation, it revalidates the linked `dev_session_id`, `browser_session_id`, DAP session identity, and remote authority against the stored route and runtime identity. If any linked identity is stale but recoverable, the run stays in `attention_required` with `attention_required_reason_code = session_reconnect_required`; if the linked identity no longer exists and no deterministic rebinding target exists, it stays in `attention_required` with `attention_required_reason_code = target_selection_required`. Orchestrator must not silently mint or infer a different target identity to continue execution.

#### Account switch and pressure history
- Orchestrator stores append-only `account_pressure_episode` and `account_switch_event` families.
- Usage, History, Ledger, and Orchestrator all consume the same durable event family.

### Concern and notification model

#### Concern linkage to adjacent families
- Concerns expose `review_refs`, `corroboration_refs`, `graph_patch_refs`, `recovery_refs`, `blocked_episode_refs`, and `promotion_refs`.
- Blocked episodes may reference concerns without replacing concern identity.

#### Notification routing policy
- Notifications route by severity, execution impact, blocked owner, persistence, and projection trust.
- Quiet windows are allowed for advisory warnings, but never for canonical blocked episodes.

#### Dismissed vs resolved rationale enforcement
- Dismissal requires dismissal rationale and resolution requires resolution rationale.
- `accepted_risk` is a resolution path rather than a dismissal.

#### Concern update heuristics
- Repeated sightings use source/scope/category/lineage-aware heuristics to decide whether to update an existing concern or mint a new concern record.

### Project summary, attention, and escalation

#### Shared escalation ladder
- One escalation ladder is shared across Orchestrator, Dashboard, thread badges, and notifications.
- `attention_required` remains distinct from `blocked`, and persistent blockers resurface on meaningful change or persistence.

#### Orchestrator-wide scale contract
- Slice-based loading, virtualization, lazy expansion, and demand-loaded inspectors are mandatory across dense tabs.
- Scale is a cross-tab contract rather than a graph-tab-only concern.

#### Project summary projection
- `project_summary` contains `activity_state`, `attention_state`, `health_state`, `owner`, and projection-trust disclosure.
- Canonical blocked episodes override weaker derived warnings in summary rollups.

#### Project attention projection
- `project_attention_item` carries a primary route payload and projection-trust disclosure.
- The same attention row is consumable across Orchestrator, Dashboard, and notifications.

#### Help architecture and project status taxonomy
- Help uses a dedicated help-entry architecture with related-concept linking.
- Project taxonomy defines `activity_state`, `attention_state`, blocked-owner taxonomy, escalation ladder, and resurfacing/aging rules.

#### Blocked-owner eight-kind taxonomy and escalation ladder surfaces
- Blocked-owner kinds are exactly `Runtime`, `Package Overseer`, `Seam Overseer`, `Corroboration`, `Graph Patch`, `Recovery`, `User`, and `External Resource`.
- Escalation levels are `info`, `watch`, `attention_required`, `blocked`, and `escalated`, with surface mapping across Orchestrator banners, Dashboard summaries, thread badges, and notifications.

### Source Control boundary

Orchestrator remains the lane-pool operational truth, while Source Control is the concrete repo/worktree operator.

Source Control's unified worktree inventory includes assistant-owned worktrees alongside orch-owned worktrees. Rows preserve the owning thread, package, lane, run, and worktree refs available for each owner class, so this boundary is a shared ownership statement rather than exclusive orch ownership.

Rules:
- Worktree rows display owning package, lane, and run refs together with lifecycle state and blocked/recovery state.
- run detail can open review mode scoped to that run's commit range or worktree, preserving run, lane, package, and worktree identity in the route payload.
- blocked worktree cards should include affected file list and an `Open Conflict Assistant` action that routes to the `Source Control > Changes` conflict group through `cmd.source_control.open_conflict`.
- SCM lineage acceptance is explicit for Orchestrator surfaces: every mutation-capable attempt resolves to `repo/worktree/branch/head`; every `dirty_worktree` or `worktree_conflict` blocked episode shows the exact worktree, affected files summary, safe-point relation, and recovery target; and every run with SCM side effects shows at least partial receipts instead of opaque generic history rows.
- Cross-surface deep links from Orchestrator to Source Control, GitHub Actions, Docker Manager, or Kubernetes owner panels must reopen with stable context after restart. When lineage is incomplete, Orchestrator labels the view as partial lineage; it must never silently omit missing hops or invent repo, worktree, branch, head, receipt, or recovery targets.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md


#### Promotion classes and gate evidence
- Promotion classes are `lane_to_package`, `package_to_seam_available`, and `seam_complete`.
- Each promotion class carries exact gate and evidence expectations: promotion gate verdict, lineage refs, required verification evidence, and promotion receipt refs.

#### Source Control and worktree handshake
- Orchestrator remains the lane-pool operational truth, while Source Control is the concrete repo/worktree operator.
- Worktree rows display owning package, lane, and run refs together with lifecycle state and blocked/recovery state.

### glossary/help references

#### Glossary and help governance
- Orchestrator depends on Glossary coverage for rewrite-critical objects, states, and trust terms.
- Help is layered as inline help, context help, and canonical help-entry pages while canonical term names stay stable.

#### Help entry template and related-concept clusters
- Every help entry follows one template: canonical term, trigger conditions, operator meaning, primary routes, related concepts, and recovery guidance.
- Related-concept clusters provide the dedicated linking structure for concept-to-concept navigation.

### Owner-first canonicalization order
- Apply owner-doc corrections before consumer and mirror cleanup.
- Rerun fidelity audit only after owner and consumer corrections are in place.

### Shared governance/runtime record envelope
- One shared record envelope carries canonical lineage refs plus artifact and evidence refs.
- Record objects stay distinct from artifacts, receipts, and rendered summaries.

### Concern record family definition
- Concern is a first-class durable record distinct from review finding, annotation, blocked episode, and graph patch request.
- The owner contract defines `concern_id`, `project_id`, run refs, scope refs, evidence/source refs, lineage refs, severity, category, status, and governance metadata.
- `weak_integration` is the concern category for owner/consumer seams whose live owner record, consumer projection, or corroborating evidence is absent, stale, degraded, or inconsistent; it does not create a separate warning family outside the concern lifecycle.

### Concern lifecycle and resolution kinds
- Lifecycle states are exactly `active`, `acknowledged`, `resolved`, and `dismissed`.
- `resolution_kind` values are exactly `fixed`, `accepted_risk`, `superseded`, `merged`, `split`, `invalidated`, `obsoleted_by_patch`, and `obsoleted_by_recovery`.

### Concern lifecycle owner section
- This owner section defines explicit semantics for `active`, `acknowledged`, `resolved`, and `dismissed`.
- It carries `resolution_kind`, including `accepted_risk`, together with a concern-action confirmation matrix for acknowledge, dismiss, resolve, and lineage-edit operations.
- The concern lifecycle transition matrix is owner prose here: `active -> acknowledged` records operator awareness without changing truth, `active | acknowledged -> resolved` requires evidence that the underlying issue changed, `active | acknowledged -> dismissed` requires a rationale that the concern presentation is intentionally hidden or rejected as actionable framing, and `resolved | dismissed -> active` is the reopen path when new evidence invalidates the prior resolution or dismissal. Resolved and dismissed guard rules require current projection data or direct record revalidation before mutation, and every transition persists through `concern_record` plus `concern_projection` linkage rather than a page-local status flag.
- Weak-integration concern taxonomy uses the canonical enum `wiring | workflow | state | gui | design`. `wiring` covers missing command, route, event, or handler joins; `workflow` covers broken or under-specified multi-step execution paths; `state` covers stale, degraded, or contradictory owner/projection state; `gui` covers consumer-surface behavior that fails to expose the owner truth; and `design` covers unresolved owner/consumer responsibility gaps.
- Inspector and full-record behavior stay split. Summary/action inspectors show compact currentness, allowed actions, rationale, and links; dense full-record views open through canonical route/open contracts to the underlying concern, source event, projection, or governance record instead of expanding giant inline records inside the inspector.
- Legacy import and search aliases `/concern`, `/dismissed`, `/guard/persistence`, and `trust-state` resolve to this concern record/projection lifecycle owner; they are compatibility aliases only and do not create separate route, status, or storage families.
- Legacy import and search labels `Concern model — formal lifecycle section`, `Seam weak-integration concern taxonomy`, `Inspector / full-record behavior split`, and `Trust/concern projection handoffs` map to the lifecycle, taxonomy, inspector, and projection rules above; they are compatibility labels only and do not create separate owner sections.

### Concern owner vs creator vs resolver separation
- `owner_kind` / `owner_ref` are separate from `created_by_kind` / `created_by_ref`.
- Resolver authority is modeled separately from both owner and creator.
- Ownership may change without changing concern identity.

### Concern source-event vs record vs projection split
- `concern_source_event_ref`, `concern_record`, and `concern_projection` are separate structural layers.
- Source events describe raw sightings, records describe durable state, and projections describe rendered consumer views.

### Recommended minimum concern record shape
- Required fields: `concern_id`, `project_id`, `run_ref`, `scope_ref`, `source_event_ref`, `evidence_refs[]`, `artifact_refs[]`, `lineage_refs[]`, `severity`, `category`, `status`, `visibility_level`, `attention_level`, `chatworthy`, `blocking_effect?`.
- `blocking_effect` stays explicitly separate from `severity`.

### Concern ownership / authority direction
- Concern owner surfaces are exactly `Runtime`, `Package Overseer`, `Seam Overseer`, `Corroboration`, `Graph Patch`, `Recovery`, `User`, and `External Resource`.
- `concern resolver` is distinct from owner and source roles.
- Concern ownership can be reassigned without changing concern identity.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/Orchestrator_Page.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### OP-002 - Orchestrator Scope Page Shell And Owner Boundary

```yaml
plan_unit_id: OP-002
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator owns scheduling, concern tracking, blocked-state handling, runtime identity presentation, page layout and controls, view-model projections, and run-control intents for the Progress, Plan Compile, Seams, Node Graph, Evidence, History, and Ledger tab set, while runtime, storage, and scheduler contracts own canonical truth.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 mixes page shell, runtime ownership, compatibility, routing, and governance material; this unit covers the scope and owner-boundary subset.
depends_on: []
unblocks: []
acceptance_criteria:
  - Orchestrator remains distinct from the UI, CLI, and external providers.
  - The page shell is a seven-tab single-page surface over node/package/seam/lane-aware runtime state.
  - The live tab set is Progress, Plan Compile, Seams, Node Graph, Evidence, History, and Ledger.
  - Tier, widget, and legacy tab labels remain compatibility inputs rather than execution authority.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: orchestrator_scope_owner_boundary
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0001
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0002
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
  - Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/records/design_atoms.jsonl:7
  - Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/records/decisions.jsonl:7
  - Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/source_shards/section-a-conflicting-canon.md:10
preserved_exact_tokens:
  - "Orchestrator Page -- Single-Page 6-Tab Specification"
  - "/page-shell"
  - "six-tab single-page surface"
  - "seven-tab single-page surface"
  - "Tiers"
  - "Progress/Seams/Node Graph/Evidence/History/Ledger"
  - "Progress/Plan Compile/Seams/Node Graph/Evidence/History/Ledger"
  - "Progress"
  - "Plan Compile"
  - "Seams"
  - "Node Graph"
  - "History"
  - "Evidence"
  - "Ledger"
  - "package/lane aware"
negative_constraints:
  - "Orchestrator must not define page-local runtime authority for enums, event semantics, or scheduler truth."
  - "Tiers must not remain a primary tab/page authority."
owner_hints:
  - Plans/Orchestrator_Page.md
```

## Known-37 recovery-unavailable orchestrator actions - 2026-07-18

The Orchestrator projects the current recovery anchor, exact five-value owner reason, snapshot refs, preserved-local-work disclosure, pre/post-attempt identity, and ordered `allowed_action_ids[]`. It registers no local recovery family. `locate_and_verify_recovery` routes only to `cmd.runtime.locate_and_verify_recovery`; `abandon_recovery` routes only to `cmd.runtime.abandon_recovery`; their catalog labels, typed request/result contracts, one-handler wiring, and receipt effect are authoritative.

The page keeps inspect first and explicit abandonment last. `start_fresh_attempt` appears only when the existing isolated historical-commit/worktree-head predicate is currently owner-admitted. Ordinary restore/retry, abort, skip, approve, timer, archive, and cleanup cannot replace the current list. Every click revalidates the exact blocked sequence, anchor, reason, snapshot set, attempt branch, membership, permission/storage state, and idempotency identity.

Projection changes to released only from durable owner authority: committed locate/verify receipt gives `resolved`; committed replan gives `resolved`; a fully durable isolated successor gives `superseded_with_verified_successor`; committed explicit abandonment gives `abandoned_by_user`. Any refusal, recoverable failure, owner disagreement, stale projection, or receipt failure keeps `recovery_unavailable`, all refs/holds/local work, and `cleanup_performed = false`. The page displays the typed outcome and receipt identity; generic command acknowledgement is not success.

## Ledger Compile Addendum - pldg-20260630-001-feature-intake

This addendum compiles Orchestrator containerized-host projection obligations from bootstrap ledger `pldg-20260630-001-feature-intake`. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, production build tasks, generated governance artifacts, or a governance seal.

### OP-028 - Orchestrator Containerized Host Projection And Routes

```yaml
plan_unit_id: OP-028
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator surfaces containerized-host readiness, assignment, blocker, access, and receipt projections for runs and
  attempts that use host capability, while Docker Manager, Docker/Hosts, Executor, Run Modes, ATS, Permissions, FileSafe,
  Tools, and Runtime Artifacts retain their owner roles. Orchestrator may show host readiness chips, blocked-action
  payloads, active assignments, access URL pivots, receipt/evidence links, and Docker/Hosts routes from run details, but
  it does not own local Docker, Kubernetes, SSH, shell, file, or cleanup mutation semantics and does not create a new
  top-level Orchestrator tab for Hosts. Stale projections cannot authorize sensitive actions; all mutation or launch
  requests resolve through HostCapabilityCommand and owner receipts.
gui_related: true
gui_classification_reason: This PlanUnit defines visible Orchestrator projections, chips, pivots, and routes.
depends_on: [F3-410, UCC-105, GRS-032, EP-109, RAP-042]
unblocks: [RGV-015]
acceptance_criteria:
  - Orchestrator run details can display host readiness, active assignments, blocked_reason_code, access pivots, and receipt links.
  - Orchestrator routes to Docker/Hosts and Runtime Artifacts without owning Docker/Kubernetes mutation or cleanup policy.
  - No new top-level Orchestrator Hosts tab is created by this compile.
  - Stale or missing host projections degrade or block the visible affordance rather than authorizing sensitive actions.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Orchestrator host-projection fixture
risk_class: orchestrator_host_projection_authority_drift
reasoning_tier: standard
context_scope: orchestrator_containerized_host_projection
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - future Orchestrator run details and routes
node_compile_hint:
  mode: orchestrator_host_projection_routes
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0011
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0040
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0041
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0073
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0075
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0079
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0080
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0081
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/implementation_readiness_hardening_20260701.json#docker_hosts_gui_ia
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/implementation_readiness_hardening_20260701.json#control_plane_contract
source_atom_ids: [atom-0011, atom-0040, atom-0041, atom-0073, atom-0075, atom-0079, atom-0080, atom-0081]
preserved_exact_tokens:
  - "no new top-level Orchestrator tab"
  - "orchestrator/executor(or anything adjacent)"
  - "Orchestrator/Executor run details"
  - "Docker/Hosts"
  - "HostCapabilityCommand"
negative_constraints:
  - Do not make Orchestrator the owner of local Docker, Kubernetes, SSH, shell, file, or cleanup mutation semantics.
  - Do not create a new top-level Orchestrator Hosts tab.
  - Do not let stale projections authorize sensitive actions.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/UI_Command_Catalog.md
  - Plans/Runtime_Artifacts_Panel.md
```

### OP-003 - Governance Runtime Record Envelope

```yaml
plan_unit_id: OP-003
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Governance and runtime records use a shared record envelope with family-specific payload blocks so records remain distinct from artifacts, receipts, and rendered summaries.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0032 contains record-envelope examples interleaved with GUI and ownership material.
depends_on: []
unblocks: []
acceptance_criteria:
  - Shared lineage, artifact, and evidence refs stay in the record envelope.
  - Concern, promotion, recovery, and review payloads remain structured family payloads.
  - Rendered summaries do not replace durable records.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: record_envelope_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0004
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0067
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "/blocking/HITL"
  - "resolution_thread"
  - "safe-point"
  - "promotion_class"
  - "revoked"
  - "/reopened"
  - "rendered summaries"
negative_constraints:
  - "No additional negative constraints beyond the canonical text."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-004 - Concern Record Lifecycle And Authority Contract

```yaml
plan_unit_id: OP-004
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Concern is a first-class durable record with exact lifecycle states, resolution_kind values, owner/creator/resolver separation, source-event/record/projection layers, required minimum fields, and explicit authority direction.
  Preparation history before the 2026-11-18 registration: concern.created reused OP-002's five authorized creators and worker nomination-only boundary.
  Its independent technical contract is SP-666/CV-686; closed original record/operation/checkpoint schemas
  and oracles do not grant another creator or settle any other concern-action authority question.
  Current membership (2026-11-18) — concern.created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
  A weak_integration concern may name its group of the taxonomy in weak_integration_group of the durable record; concern_projection carries it over.

gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0070 includes both lifecycle/backend rules and inspector/UI behavior; this unit covers the lifecycle and authority side.
depends_on: []
unblocks: []
acceptance_criteria:
  - Concern lifecycle states remain exactly active, acknowledged, resolved, and dismissed.
  - resolution_kind values remain explicit and do not collapse distinct outcomes.
  - Concern identity survives owner reassignment and projection changes.
  - weak_integration_group holds one of wiring, workflow, state, gui and design, only on a weak_integration concern, and a projection never fills it in.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: concern_lifecycle_identity_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0005
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0006
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0009
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0022
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0023
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0024
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0026
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0030
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0031
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0049
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0052
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0068
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0069
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0070
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0071
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0072
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0073
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0074
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "active"
  - "acknowledged"
  - "resolved"
  - "dismissed"
  - "resolution_kind"
  - "weak_integration"
  - "wiring | workflow | state | gui | design"
  - "weak_integration_group"
  - "concern_source_event_ref"
  - "concern_record"
  - "concern_projection"
negative_constraints:
  - "No additional negative constraints beyond the canonical text."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-005 - Concern Actions Inspectors And Mutation Affordances

```yaml
plan_unit_id: OP-005
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Concern actions expose authority, confirmation level, rationale requirements, reversibility, audit fields, compact inspectors, route-open full records, and narrow user-facing affordances.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0070 mixes lifecycle rules with inspector/full-record presentation; this unit covers the GUI/action side.
depends_on: []
unblocks: []
acceptance_criteria:
  - Acknowledge, dismiss, resolve, and structural lineage edits remain distinct actions.
  - Full record inspection routes to canonical records instead of expanding giant inline records.
  - User-facing actions remain narrow and true HITL approvals stay separate from generic runtime actions.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: concern_action_authority_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0008
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0016
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0025
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0035
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0039
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0051
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0070
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "audit_fields"
  - "confirmation_level"
  - "allowed_actor_kinds"
  - "open evidence"
  - "open history"
  - "open ledger"
  - "open resolution thread"
  - "approve/reject"
  - "true `/HITL` boundaries"
negative_constraints:
  - "Inspectors must not expand giant inline full records inside compact UI."
  - "Runtime `/overseer` actions must not become generic user-facing actions."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-006 - Projection Trust Freshness And Wait Semantics

```yaml
plan_unit_id: OP-006
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Projection state, freshness, direct revalidation, degraded fallback, stale-observation waits, and timeout display are governed by canonical runtime and storage projections rather than elapsed-time guesses.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0032 contains trust/fallback rules mixed with page and concern material.
depends_on: []
unblocks: []
acceptance_criteria:
  - Mutation-capable projections carry projection_state, last_observed_at, source_event_ref, and revalidation_route.
  - Stale, degraded, and unavailable projections disable mutation unless the owner surface performs direct revalidation.
  - Wait and timeout cards show canonical retained timeout_class and route recovery through stored blocked episodes or receipts.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: projection_trust_staleness_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0013
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0036
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0037
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "current"
  - "refreshing"
  - "stale"
  - "degraded"
  - "unavailable"
  - "/weak-integration/freshness"
  - "projection_state"
  - "timeout_class"
  - "hard execution timeout"
  - "stale-observation"
negative_constraints:
  - "Do not infer skipped/failed from stale observation alone."
  - "Do not create new blocked reason, failure class, or receipt identity from wait-copy presentation."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-007 - Object First Routing And Focused Run Context

```yaml
plan_unit_id: OP-007
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Search, command-palette, drill-down, and cross-tab deep links route by stable object identity, focused run context, destination tab, selected object id, optional filters, and inspector detail targets.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 includes route identity examples alongside broader scope prose.
depends_on: []
unblocks: []
acceptance_criteria:
  - Concern search results are run-aware and object-first.
  - Deep links stay coherent on focused_run_id and focus_mode rather than jumping to active_run_id implicitly.
  - Search results preserve route targets rather than highlight-only matches.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: route_identity_loss
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0007
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0011
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0034
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0044
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0045
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "active_run_id"
  - "focused_run_id"
  - "focus_mode = live | historical"
  - "/object-first"
  - "destination tab"
  - "selected object id"
  - "concern_id"
negative_constraints:
  - "Do not collapse similarly named seams, packages, nodes, or work packages across unrelated runs."
  - "Do not route with highlight-only matches."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-008 - Notification Escalation And Blocked Owner Routing

```yaml
plan_unit_id: OP-008
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Notifications, attention rows, blocked-owner summaries, escalation levels, quieting behavior, and surface routing are determined by severity, execution impact, blocked owner, persistence, and projection trust.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 and S0058 combine escalation, help, and project taxonomy material.
depends_on: []
unblocks: []
acceptance_criteria:
  - History receives chronological notifications while Progress and Dashboard show active warnings, attention, blocked states, severity markers, and badges.
  - Thread, chat, or input surfaces are reserved for user decisions.
  - Blocked-owner summaries identify a primary blocked owner or attention owner.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: notification_escalation_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0015
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0018
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0020
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0028
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0050
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0054
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0057
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0058
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0059
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "Info"
  - "Warning"
  - "Attention"
  - "Action Required"
  - "Runtime"
  - "Package Overseer"
  - "Seam Overseer"
  - "External Resource"
  - "info"
  - "watch"
  - "attention_required"
  - "blocked"
  - "escalated"
negative_constraints:
  - "Quiet windows must never suppress canonical blocked episodes."
  - "Dismissed presentation must not clear canonical blocked episodes that remain active."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-009 - Project Summary Attention Account Pressure And Switch History

```yaml
plan_unit_id: OP-009
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Project summary, attention, account pressure and account-switch records preserve their real Project
  identity and current/history distinction. OP-038 shared Home/Agents/Usage projections add genuine app
  thread/Computer editions using the same owners, current permissions and scope-partitioned storage; this
  does not create an Orchestrator Named Plan/card or default cross-Project history merge.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0032 includes project, attention, and account examples mixed with broader scope material.
depends_on: []
unblocks: []
acceptance_criteria:
  - project_summary carries activity_state, attention_state, health_state, owner, and projection-trust disclosure.
  - project_attention_item carries a primary route payload and projection-trust disclosure consumable across surfaces.
  - account_switch_reason is split into pressure cause, switch outcome, and historical lineage.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: project_projection_account_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0019"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0020"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0021"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0047"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0056"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0057"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "project_state:v1:{project_id}"
  - "project_summary"
  - "project_attention_item"
  - "account_pressure_episode"
  - "account_switch_event"
  - "account_switch_reason"
  - "projection_trust_state"
negative_constraints:
  - "Do not overload account_switch_reason with current and historical facts in one field."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-010 - Promotion Review And Gate Evidence

```yaml
plan_unit_id: OP-010
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Promotion classes, review records, gate facts, evidence expectations, decision outcomes, and revocation or reopen lineage remain explicit package, seam, lane, and governance data.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0032 contains promotion gate and review references inside broad scope prose.
depends_on: []
unblocks: []
acceptance_criteria:
  - Promotion classes are lane_to_package, package_to_seam_available, and seam_complete.
  - Promotion gate facts remain separate from generic promotion state.
  - Review records preserve scope refs, effective reviewer identity, findings, verdict, decision, evidence links, and timestamps.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: promotion_gate_evidence_loss
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0010
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0061
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "lane_to_package"
  - "package_to_seam_available"
  - "seam_complete"
  - "GUI readiness"
  - "accepted_risk"
  - "superseded"
  - "review_id"
  - "verdict"
  - "decision"
negative_constraints:
  - "Do not collapse gate facts into a generic promotion state."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-011 - Progress Widget Hostability And Catalog

```yaml
plan_unit_id: OP-011
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Widget-composed Orchestrator content is restricted to Progress, and the 13-widget Progress catalog, drill mappings, labels, action labels, alert taxonomy, event taxonomy, and condition-aging behavior are preserved.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 includes stale widget compatibility while S0040 carries the catalog.
depends_on: []
unblocks: []
acceptance_criteria:
  - Only Progress remains widget-composed inside Orchestrator.
  - The progress catalog preserves all 13 widget IDs and drill destinations.
  - Progress state/action/alert/event taxonomies transfer with the catalog.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: progress_widget_catalog_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0014
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0038
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0040
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "orchestrator:progress"
  - "progress.run-overview"
  - "progress.current-task"
  - "progress.blocked-concerns"
  - "progress.account-switches"
  - "queued|running|attention_required|blocked|recovering|degraded|complete"
  - "FinalGUISpec Appendix C"
negative_constraints:
  - "Tiers-first compatibility must not govern Progress widgets."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-012 - Artifact Receipts And External Blocked State Pivots

```yaml
plan_unit_id: OP-012
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Artifact routing, external receipts, blocked cards, mutable target ownership, terminal-state precedence, and domain blocked payloads route to owner surfaces with retained lineage and explicit missing-link states.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 has artifact and authority fragments while S0041-S0042 carry detailed receipt rules.
depends_on: []
unblocks: []
acceptance_criteria:
  - Cost-bearing artifact routing uses usage_event_ref rather than timestamp heuristics.
  - Blocked cards expose publish-capable chains, missing-link explanations, and owner-surface pivots.
  - SCM, Actions, Docker, and Kubernetes blocked payloads carry domain-specific blocker fields.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: artifact_receipt_lineage_loss
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0029
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0041
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0042
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "usage_event_ref"
  - "publish_result_id"
  - "missing-link"
  - "indeterminate_remote_outcome"
  - "owned_by_run"
  - "dirty_worktree"
  - "worktree_conflict"
  - "Replay from last known good"
negative_constraints:
  - "Do not omit missing downstream links or invent lineage."
  - "Do not dispatch Actions-dependent steps from stale readiness snapshots."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-013 - Owner Surface Command Routing

```yaml
plan_unit_id: OP-013
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator command exposure for recovery and navigation is route-open only into owner surfaces, while runtime mutation recovery maps through ordered allowed_action_ids to cmd.runtime commands.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - Orchestrator may surface route-open commands into Source Control, Actions & Pipelines, Docker Manager, Kubernetes, and receipt views.
  - Route payloads carry run_id, node_id, blocked_sequence, receipt_ref, and target owner context where available.
  - Mutation recovery remains owned by runtime commands.
  - The routes use cmd.orchestrator.open_in_source_control, cmd.orchestrator.open_github_actions, cmd.orchestrator.open_docker_manager, cmd.orchestrator.open_kubernetes and cmd.orchestrator.open_receipt; an older pivot name is only a compatibility alias of the catalog.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_surface_command_overreach
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0043
preserved_exact_tokens:
  - "cmd.orchestrator.open_in_source_control"
  - "cmd.orchestrator.open_github_actions"
  - "cmd.orchestrator.open_docker_manager"
  - "cmd.orchestrator.open_kubernetes"
  - "cmd.orchestrator.open_receipt"
  - "allowed_action_ids[]"
  - "cmd.runtime.*"
negative_constraints:
  - "Orchestrator MUST NOT mint panel-local mutation semantics for Source Control, Actions & Pipelines, Docker Manager, Kubernetes, evidence, or artifact actions."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-014 - Debug Resume Target Revalidation

```yaml
plan_unit_id: OP-014
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Before resuming a Debug investigation, Orchestrator revalidates stored session identity and remote authority, then keeps the run attention_required when reconnection or target selection is required.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - dev_session_id, browser_session_id, DAP session identity, and remote authority are checked against stored route and runtime identity.
  - Recoverable stale identity yields session_reconnect_required.
  - Missing deterministic rebinding target yields target_selection_required.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: debug_resume_identity_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0046
preserved_exact_tokens:
  - "dev_session_id"
  - "browser_session_id"
  - "DAP session identity"
  - "attention_required_reason_code = session_reconnect_required"
  - "attention_required_reason_code = target_selection_required"
negative_constraints:
  - "Orchestrator must not silently mint or infer a different target identity to continue execution."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-015 - Source Control And Worktree Boundary

```yaml
plan_unit_id: OP-015
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator remains lane-pool operational truth while Source Control remains the concrete repo and worktree operator; rows, review routes, conflict actions, receipts, and cross-surface links preserve run, package, lane, worktree, repo, branch, head, receipt, and recovery lineage.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: true
split_recommendation_reason: >-
  S0032 carries worktree display compatibility while S0060-S0062 carry the owner boundary and handshake.
depends_on: []
unblocks: []
acceptance_criteria:
  - Worktree rows display owning package, lane, run refs, lifecycle state, and blocked/recovery state.
  - Conflict cards route to Source Control Changes through cmd.source_control.open_conflict.
  - Cross-surface links reopen with stable context after restart or label partial lineage when incomplete.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: source_control_boundary_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/WorktreeGitImprovement.md
  - Plans/UI_Command_Catalog.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0012
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0060
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0062
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "repo/worktree/branch/head"
  - "Open Conflict Assistant"
  - "cmd.source_control.open_conflict"
  - "partial lineage"
  - "lane-pool operational truth"
  - "concrete repo/worktree operator"
negative_constraints:
  - "Never silently omit missing hops or invent repo, worktree, branch, head, receipt, or recovery targets."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-016 - Owner First Canonicalization And Reconciliation Readiness

```yaml
plan_unit_id: OP-016
unit_type: validation_rule
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Owner-doc corrections precede consumer and mirror cleanup, open owner-decision guardrails remain explicit, and reconciliation readiness is classified into still-structural gaps, spec-integrity failures, and plain cleanup buckets.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: true
split_recommendation_reason: >-
  S0032 includes design-open and authority presentation guardrails in broad scope prose.
depends_on: []
unblocks: []
acceptance_criteria:
  - Owner corrections happen before consumer and mirror cleanup.
  - Fidelity audit reruns after owner and consumer corrections are in place.
  - Open owner decisions remain visible until their owning docs close them.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: canonicalization_false_closure
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: validation_rule
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0003
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0066
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "owner-doc corrections"
  - "fidelity audit"
  - "design-open"
  - "/owner"
  - "still-structural gaps"
  - "spec-integrity failures"
negative_constraints:
  - "Do not hide owner decisions or collapse authority presentation to one monolithic Puppet Master center."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-017 - Glossary And Help Governance

```yaml
plan_unit_id: OP-017
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Glossary and help coverage use stable canonical terms, layered help, the single help-entry template and the related-concept clusters of G-015, and asymmetric lane/worktree explanations across Orchestrator and Source Control.
gui_related: true
gui_classification_reason: Inline help, context help, help pages and their links are what a person reads on the page.
split_recommended: true
split_recommendation_reason: >-
  S0032 includes lane/worktree help asymmetry while S0063-S0065 carry the help structure.
depends_on: [G-015]
unblocks: []
acceptance_criteria:
  - Glossary covers rewrite-critical objects, states, and trust terms.
  - Help is layered as inline help, context help, and canonical help-entry pages.
  - Help entries preserve canonical term, trigger conditions, operator meaning, routes, related concepts, and recovery guidance.
  - "The related concepts of a help entry are its siblings in the clusters of G-015. Wrong: Orchestrator keeps a list of its own."
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: help_glossary_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0017
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0027
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0063
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0064
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0065
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0032
preserved_exact_tokens:
  - "inline help"
  - "context help"
  - "canonical term"
  - "trigger conditions"
  - "operator meaning"
  - "related concepts"
  - "lane"
  - "worktree"
negative_constraints:
  - "No additional negative constraints beyond the canonical text."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-018 - Orchestrator Wide Scale Contract

```yaml
plan_unit_id: OP-018
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Dense Orchestrator tabs require slice-based loading, virtualization, lazy expansion, and demand-loaded inspectors across tabs.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page behavior or controls.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - Slice-based loading is mandatory across dense tabs.
  - Virtualization and lazy expansion are cross-tab requirements.
  - Scale is not limited to the graph tab.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: dense_tab_scale_drift
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0055
preserved_exact_tokens:
  - "slice-based loading"
  - "virtualization"
  - "lazy expansion"
  - "demand-loaded inspectors"
  - "cross-tab contract"
negative_constraints:
  - "Scale must not be treated as a graph-tab-only concern."
owner_hints:
  - Plans/Orchestrator_Page.md
```

### OP-019 - Owner Consumer Map And Migration Boundary

```yaml
plan_unit_id: OP-019
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  This standardized Orchestrator Page document keeps stated owner and consumer boundaries, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.
gui_related: false
gui_classification_reason: This unit defines runtime, governance, or ownership contract behavior rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - Owner / Consumer Map remains reporting structure for owner and consumer boundaries.
  - Cross-doc ownership follows ContractRefs and boundary notes already present in source text.
  - Plan Document System and Bootstrap Planning Migration references are preserved.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_consumer_map_loss
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0075
preserved_exact_tokens:
  - "Owner / Consumer Map"
  - "source-preserving standardization"
  - "ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md"
negative_constraints:
  - "No additional negative constraints beyond the canonical text."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md"
owner_hints:
  - Plans/Orchestrator_Page.md
```
### OP-001 - Orchestrator Page Retired Source-Preserving Bridge

```yaml
plan_unit_id: OP-001
unit_type: compatibility_disposition
status: retired
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  OP-001 is a retired source-preserving bridge for generated PDS PlanUnit and Migration Coverage audit material. Product prose from Orchestrator_Page-S0001 through Orchestrator_Page-S0076 is covered by fine-grained OP-002 through OP-019; Orchestrator_Page-S0077 is retired bridge lineage and Orchestrator_Page-S0078 is Migration Coverage metadata. No residual source_preserving_planunit product coverage remains for Plans/Orchestrator_Page.md.
gui_related: false
gui_classification_reason: The live retired bridge is migration/audit metadata only; the historical bridge span preserved GUI-related tokens in span_map and coverage_map.
split_recommended: false
depends_on:
  - OP-002
  - OP-003
  - OP-004
  - OP-005
  - OP-006
  - OP-007
  - OP-008
  - OP-009
  - OP-010
  - OP-011
  - OP-012
  - OP-013
  - OP-014
  - OP-015
  - OP-016
  - OP-017
  - OP-018
  - OP-019
unblocks: []
acceptance_criteria:
  - OP-001 does not override OP-002 through OP-019 for Orchestrator_Page-S0001 through S0076.
  - Retired generated bridge and Migration Coverage spans remain available for exact-text audit.
  - Plans/Orchestrator_Page.md has no residual source_preserving_planunit product coverage after this bridge retirement.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this disposition.
validation_surfaces:
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
  - python3 scripts/pm-plan-index.py validate
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: orchestrator_page_residual_bridge
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: retired_source_preserving_bridge
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0077
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Orchestrator_Page-S0078
preserved_exact_tokens:
  - "OP-001"
  - "Orchestrator Page -- Single-Page 6-Tab Specification Source-Preserving PlanUnit"
  - "source_preserving_planunit"
  - "retired_source_preserving_bridge"
  - "source_preserving_bridge_retired"
  - "PlanUnits"
  - "Migration Coverage"
negative_constraints:
  - "OP-001 must not be used as implementation-ready product coverage for spans now mapped to OP-002 through OP-019."
owner_hints:
  - Plans/Orchestrator_Page.md
```

## Migration Coverage

Original hash: `a19c226e4d254af53de956bd11bffd37105c2305ccafa3144ebf2f1de92f4c6b`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

Original spans from `Orchestrator_Page-S0001` through `Orchestrator_Page-S0076` are preserved in place and covered by fine-grained PlanUnits `OP-002` through `OP-019` or explicit structural dispositions. `Orchestrator_Page-S0077` is retired bridge lineage for the former broad `OP-001` source-preserving bridge, and `Orchestrator_Page-S0078` is Migration Coverage metadata. No residual `source_preserving_planunit` product coverage remains for `Plans/Orchestrator_Page.md`. This phase did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## Ledger Compile Addendum - pldg-20260614-001

### OP-020 - Owner Section Hydration And Contracts Boundary Compile Addendum

```yaml
plan_unit_id: OP-020
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator_Page owns page layout, controls, view-model projections, routing presentation, focused run and historical routing,
  seven-tab behavior, notification display, concern inspectors, and user-visible action affordances. It consumes Contracts_V0 for durable
  concern ids, route/open primitives, blocked episode identity, approval scope, and approver identity. Its top owner-section headings must
  be hydrated from OP PlanUnits and local sections instead of remaining hollow headers.
gui_related: true
gui_classification_reason: Orchestrator_Page governs user-visible pages, tabs, controls, projections, and routing presentation.
depends_on: [OP-002, OP-003, OP-004, OP-005, OP-006, OP-007, OP-008, CV-279]
unblocks: []
acceptance_criteria:
  - The seven canonical tabs remain Progress, Plan Compile, Seams, Node Graph, Evidence, History, and Ledger.
  - Tiers remains compatibility/search vocabulary only, not the live Orchestrator tab model.
  - Contract primitives are consumed from Contracts_V0 instead of redefined locally.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual Orchestrator owner-section review
risk_class: orchestrator_owner_hollowing
reasoning_tier: standard
context_scope: orchestrator_page_owner_sections
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: orchestrator_owner_section_recovery, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0018
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0055
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0056
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0057
  - source_ref:Plans/Orchestrator_Page.md:4
  - source_ref:Plans/Orchestrator_Page.md:55
preserved_exact_tokens: ["Progress", "Plan Compile", "Seams", "Node Graph", "Evidence", "History", "Ledger", "Tiers", "six-tab behavior", "Progress-only widget hostability", "focused_run_id", "focus_mode = live | historical"]
negative_constraints:
  - Do not let Orchestrator_Page redefine durable contract primitives owned by Contracts_V0.
  - Do not make the dense Scope section the only readable owner body.
owner_hints: [Plans/Orchestrator_Page.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md, Plans/storage-plan.md]
```

### OP-021 - Priority Cleanup Scope Guard

```yaml
plan_unit_id: OP-021
unit_type: constraint
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Priority-1 cleanup references involving Contracts_V0, Orchestrator_Page, Executor_Protocol, human-in-the-loop, WorktreeGitImprovement,
  FinalGUISpec, UI_Command_Catalog, FileManager, Runtime_Artifacts_Panel, and storage-plan are routing evidence, not automatic scope expansion.
  Orchestrator compile work may add owner-section anchors and consumer pointers, but must return to the ledger if it discovers a true product
  decision outside the accepted Fable recovery atoms.
gui_related: true
gui_classification_reason: This guard governs user-visible Orchestrator cleanup scope and adjacent GUI consumers.
depends_on: [OP-020]
unblocks: []
acceptance_criteria:
  - Adjacent docs are not edited solely because they appear in a priority cleanup list.
  - Source-first owner routing remains explicit for every adjacent cleanup reference.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-001-part-2-cleanup-fable-audit
  - python3 scripts/pm-plan-index.py validate
risk_class: cleanup_scope_creep
reasoning_tier: standard
context_scope: cross_doc_cleanup_boundary
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: scope_guard, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0058
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0075
  - source_ref:chat:contracts-orchestrator-cluster
preserved_exact_tokens: ["Priority-1 cleanup", "cannot safely coexist with the new model", "consumer_reference_only", "source-first", "stop and return to the ledger"]
negative_constraints:
  - Do not broaden this compile into unrelated Priority-1 cleanup work.
  - Do not create WorkNodes, NodeSeeds, executable queues, or production tasks from this cleanup list.
owner_hints: [Plans/Orchestrator_Page.md, Plans/Contracts_V0.md]
```

## Ledger Compile Addendum - pldg-20260616-002

### OP-022 - GoalRun WorkGraph And Verification Projection

```yaml
plan_unit_id: OP-022
unit_type: requirement
status: retired
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  RETIRED BY DL-478 (Jared, 2026-11-12, "Sweep and retire all") -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The GoalRun verification and certification projection flow is retired; the old text is retained only for source lineage.
  The Orchestrator page projects each GoalRun through the existing seven-tab shell with GoalRun and WorkGraph overlays; the Plan Compile tab is used for plan-to-code compile projection and remains separate from Executor execution progress. The Goal header shows goal_id, objective, phase, scope, authority/write surface, budget/cost, and certification status. Progress, Plan Compile, Seams, Node Graph, Evidence, History, and Ledger each show only their scoped projections: Plan Compile shows compile projection and handoff readiness, while the execution tabs show WorkGraph dependencies, WorkNode state, SubagentWaves, concerns/blockers, VerificationCycles, DefectBundles, RepairWorkNodes, receipts, replans, source-lineage refs, and certification events without becoming scheduler truth. The projected flow mirrors GoalRun → WorkGraph → WorkNode execution → VerificationCycle → repair loop → receipt → certification as a projection over owner records, not scheduler truth. VerificationCycle projection rows expose attempt, status failed | passed | blocked, findings, and defect_signatures when contract/storage records provide them. Projected GoalRun and WorkNode statuses include ready, running, provisional_success, verifying, failed_verification, repairing, certified, failed, blocked, cancelled, and stopped, with contract, storage, permission, worktree, and model-owner records remaining authoritative for the underlying fields. Old fixed-hierarchy, six-tab, and tier-era Orchestrator labels may survive only as compatibility/search aliases for search or import; active projection prose uses GoalRun, WorkGraph, WorkNode, capability_lane, agent_role, SubagentWave, VerificationCycle, and Receipt, and stale tier labels are not active canonical runtime semantics.
gui_related: true
gui_classification_reason: This unit defines user-visible Orchestrator page header, tabs, projections, side-drawer content, and status surfaces.
depends_on: [OP-020, GRS-026, GRS-027, EP-098, OSI-428]
unblocks: [RGV-012, F3-394, RAP-027]
acceptance_criteria:
  - No product work or acceptance obligation is compiled from this retired unit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Orchestrator page surface review
risk_class: orchestrator_projection_drift
reasoning_tier: high
context_scope: orchestrator_page_goalrun_projection
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/FinalGUISpec.md, Plans/Run_Graph_View.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md, Plans/Models_System.md]
node_compile_hint: {mode: orchestrator_goalrun_projection, create_worknodes: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0012
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0015
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0016
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0021
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0022
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0023
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0024
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0026
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0033
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0036
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0039
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0056
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0057
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0058
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0059
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0060
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0061
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0062
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0068
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0074
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0077
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0088
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0091
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0094
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0095
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0026
preserved_exact_tokens:
  - "Goal header"
  - "goal_id"
  - "objective"
  - "phase"
  - "authority/write surface"
  - "Progress"
  - "Seams"
  - "Node Graph"
  - "Evidence"
  - "History"
  - "Ledger"
  - "ready"
  - "running"
  - "provisional_success"
  - "verifying"
  - "failed_verification"
  - "repairing"
  - "certified"
  - "failed"
  - "blocked"
  - "cancelled"
  - "stopped"
  - "GoalRun → WorkGraph → WorkNode execution → VerificationCycle → repair loop → receipt → certification"
  - "attempt"
  - "failed | passed | blocked"
  - "defect_signatures"
  - "compatibility/search aliases"
  - "capability_lane"
  - "agent_role"
  - "Receipt"
negative_constraints:
  - Do not treat the WorkGraph projection as the canonical dispatcher.
  - Do not allow stale projections to authorize sensitive mutations.
  - Do not keep stale tier labels as active canonical runtime semantics.
owner_hints: [Plans/Orchestrator_Page.md, Plans/Run_Graph_View.md, Plans/FinalGUISpec.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/Permissions_System.md, Plans/WorktreeGitImprovement.md, Plans/Models_System.md]
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### OP-023 - Plan Compile Tab Projection

```yaml
plan_unit_id: OP-023
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator has a dedicated Plan Compile tab for the long design-only and later-enabled process of converting approved Plans into non-executable NodeSeed candidate drafts, WorkGraph drafts, and WorkNode request drafts. The tab projects compile_id, current_stage, stage_timeline, current activity, PlanUnits processed, candidate drafts, WorkNode request drafts, dependency/seam graph, test capability requirements, model lane routing, GUI/high-effort counts, Auditor loop status, throughput, speed, ETA confidence, blockers, warnings, model lane status, test capability status, and handoff readiness. It consumes Plan_To_Node_Compilation, Models_System, Automated_Testing_System, Executor_Protocol, and Goal_Runtime_System records without becoming compiler or scheduler authority.
  The tab groups stage progress, speed, ETA confidence, blockers, warnings, model lane status, test capability status, and handoff readiness as progress/speed/ETA/status panels.
  The tab can label the compile as Plans to WorkNodes, but Plan Compile tab scope excludes Executor execution progress except summarized handoff readiness or final handoff status.
gui_related: true
gui_classification_reason: This unit defines a user-visible Orchestrator tab, status panels, progress projection, and activity details.
depends_on: [PNC-010, PNC-014, MS-110, ATS-001, GRS-028]
unblocks: [F3-397, RGV-013, RAP-029]
acceptance_criteria:
  - Plan Compile tab shows progress/speed/ETA/status panels for progress, speed, stage status, counts, blockers, warnings, ETA confidence, model lane status, test capability status, and handoff readiness.
  - The tab is scoped to Plans-to-node draft projection and does not display Executor code-generation progress except final handoff status.
  - Orchestrator consumes owner records and does not become PlanCompile or Executor authority.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future Orchestrator Plan Compile tab review
risk_class: gui_runtime_authority_drift
reasoning_tier: high
context_scope: orchestrator_plan_compile_tab
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/FinalGUISpec.md, Plans/Run_Graph_View.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: orchestrator_plan_compile_projection, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0007
  - pldg-20260617-001-plans-to-code-handoff:atom-0050
  - pldg-20260617-001-plans-to-code-handoff:atom-0052
  - pldg-20260617-001-plans-to-code-handoff:dec-0022
  - pldg-20260617-001-plans-to-code-handoff:corr-0007
preserved_exact_tokens:
  - "Plan Compile tab"
  - "stage timeline"
  - "throughput"
  - "speed"
  - "ETA confidence"
  - "progress/speed/ETA/status panels"
  - "NodeSeeds drafted"
  - "WorkNode requests drafted"
  - "Plan Compile tab scope"
  - "Executor execution progress"
negative_constraints:
  - Do not overload Plan Compile tab with WorkNode execution/code-generation details beyond handoff status.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
```

### OP-024 - Plans-To-Code Execution Observability Separation

```yaml
plan_unit_id: OP-024
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Existing Orchestrator execution views remain responsible for queued WorkNodes, active WorkNodes, blocked WorkNodes, completed WorkNodes, model lanes, worktrees, safe points, test runs, browser/device sessions, repair loops, Auditor status, GitHub PR/Actions when configured, and final certification progress. Progress, Node Graph, Evidence, History, Ledger, Runtime Artifacts, Source Control, and Worktrees consume execution receipts and runtime projections after Executor intake; they do not belong inside the Plan Compile tab except as summarized handoff readiness or final handoff status.
  Existing execution views, not Plan Compile, own Executor execution progress after handoff.
gui_related: true
gui_classification_reason: This unit maps visible execution progress to existing Orchestrator tabs and panels.
depends_on: [OP-023, EP-103, RAP-029, W-072]
unblocks: [RGV-013, F3-397]
acceptance_criteria:
  - Execution progress remains on existing execution views.
  - Source-control, testing, repair, GitHub, and completion receipts are visible through execution and evidence surfaces.
    - Plan Compile tab remains focused on node/request draft projection and handoff readiness.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future Orchestrator execution observability review
risk_class: plan_compile_execution_scope_blur
reasoning_tier: high
context_scope: orchestrator_execution_observability
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/Run_Graph_View.md, Plans/Runtime_Artifacts_Panel.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: orchestrator_execution_projection, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0053
  - pldg-20260617-001-plans-to-code-handoff:dec-0022
  - pldg-20260617-001-plans-to-code-handoff:corr-0007
preserved_exact_tokens:
  - "queued WorkNodes"
  - "active WorkNodes"
  - "worktrees"
  - "safe points"
  - "test runs"
  - "repair loops"
  - "final certification"
negative_constraints:
  - Do not make the Plan Compile tab the code-generation dashboard.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Runtime_Artifacts_Panel.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### OP-025 - Plan Compile Launch, Pending Shell, And Execution Separation

```yaml
plan_unit_id: OP-025
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: 'The default testing visibility policy is show_when_possible: when a meaningful headed or visual surface exists, expose the active test session rather than hiding all verification in background logs. For web work, open the built-in browser or headed browser view and visibly show navigation, clicks, form input, assertions, screenshots, console and network evidence, and pass/fail progression when supported. For Swift and other native work, show the appropriate live preview, hot-reload surface, simulator, emulator, device stream, application window, interaction trace, screenshots, and relevant logs when available and permitted. Users may collapse, detach, background, or leave a visible test session while automation continues; the system preserves session state and does not require the user to watch every action. When a live surface cannot be embedded, expose an Open or Watch action, snapshots, screenshot sequence, video
  or stream where supported, structured interaction timeline, logs, console and network traces, and evidence links. After Approve And Build succeeds locally, the application automatically switches to the Orchestrator page and opens the Plan Compile tab so the user sees launch reconciliation and compilation starting. If PlanApproved publication or PlanCompileRun identity has not yet reconciled, the Plan Compile tab shows a pending launch shell tied to the approval command and then binds to the durable compile identity without creating a duplicate. Orchestrator may show launch and provisioning progress before activation, but it marks the build running and exposes runnable WorkNodes only after the atomic activation commit and durable start receipt. Implementation readiness of the complete pipeline requires a clean-room fixture proving Approve And Build creates exactly one PlanCompileRun, executes mandatory parallel stages, prepares a complete WorkGraph
  and WorkNodeRequests, passes Executor intake/provisioning, atomically creates WorkNodes, queues an entrypoint, and appears in Orchestrator. Long-running topic conversion, audit, repair, final integration, and final audit display active stage, progress counts, assignment counts, findings fixed, current pass, and user-relevant status so the interface never appears stalled. Orchestrator Plan Compile tab shows immutable source pack, current stage, stage timeline, subagent assignments, PlanUnit coverage, NodeSeed candidates, WorkGraph status, WorkNodeRequest count, testing/model/source-control readiness, audit/repair cycles, blockers, receipts, and handoff status. Plan Compile tab owns compilation and handoff progress; after BuildStarted, Orchestrator execution views own WorkNode dispatch, code changes, live testing, repairs, safe points, and completion while Plan Compile remains a historical launch view with an Open Build action. Commands
  for topic navigation, reopen, defer, annotation revision, approve PRD, Approve And Build, pause, cancel, resume, retry, inspect blocker, inspect evidence, inspect assignment, request bounded recompile, and open resulting build define permission, enablement, disabled reason, idempotency, stale-projection behavior, receipt effect, and recovery. Approve And Build intentionally navigates to Orchestrator Plan Compile, but later transitions present strong Open Build and status actions rather than forcibly moving the user whenever state changes.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "After local Approve And Build succeeds, Orchestrator opens Plan Compile. If publication or projection reconciliation lags, the pending shell identifies the approval command and binds to its original durable PlanCompileRun when the projection catches up, without creating another run."
- "Before both the atomic activation commit and durable start receipt exist, Orchestrator may show provisioning progress but exposes neither a running build nor runnable WorkNodes."
- "After BuildStarted, Open Build leads out of historical Plan Compile progress to the execution views that own dispatch and live testing."
- "For topic navigation, reopen, defer, annotation revision, Approve PRD, Approve And Build, pause, cancel, resume, retry, inspect blocker, inspect evidence, inspect assignment, request bounded recompile and open resulting build, each command definition identifies who may use it, when it is enabled and why it is disabled. Each also specifies how a repeat or stale projection is handled, the receipt effect and the recovery route."
- "In the successful clean-room Approve And Build fixture, exactly one PlanCompileRun completes the mandatory parallel stages and delivers a complete WorkGraph and its WorkNodeRequests to Executor intake and provisioning. The fixture observes atomic WorkNode creation, a queued entrypoint and the build in Orchestrator."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: execution_boundary
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Orchestrator_Page.md
- Plans/Automated_Testing_System.md
- Plans/FinalGUISpec.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Run_Graph_View.md
- Plans/Commands_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0092
- pldg-20260618-001-prd-planning-wizard:atom-0093
- pldg-20260618-001-prd-planning-wizard:atom-0094
- pldg-20260618-001-prd-planning-wizard:atom-0095
- pldg-20260618-001-prd-planning-wizard:atom-0096
- pldg-20260618-001-prd-planning-wizard:atom-0107
- pldg-20260618-001-prd-planning-wizard:atom-0108
- pldg-20260618-001-prd-planning-wizard:atom-0126
- pldg-20260618-001-prd-planning-wizard:atom-0145
- pldg-20260618-001-prd-planning-wizard:atom-0150
- pldg-20260618-001-prd-planning-wizard:atom-0152
- pldg-20260618-001-prd-planning-wizard:atom-0153
- pldg-20260618-001-prd-planning-wizard:atom-0154
- pldg-20260618-001-prd-planning-wizard:atom-0155
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
source_atom_ids:
- atom-0092
- atom-0093
- atom-0094
- atom-0095
- atom-0096
- atom-0107
- atom-0108
- atom-0126
- atom-0145
- atom-0150
- atom-0152
- atom-0153
- atom-0154
- atom-0155
decision_refs:
- dec-0019
- dec-0020
- dec-0028
correction_refs:
- corr-0014
- corr-0012
preserved_exact_tokens:
- show_when_possible
- built-in browser
- clicks
- form input
- assertions
- Swift
- live preview
- simulator
- emulator
- device stream
- collapse
- detach
- automation continues
- Open
- Watch
- interaction timeline
- Orchestrator
- Plan Compile tab
- pending launch
- compile identity
- activation commit
- running
- clean-room fixture
- exactly one PlanCompileRun
- entrypoint queued
- progress counts
- audit pass
- stage timeline
- subagent assignments
- WorkNodeRequest count
- Open Build
- BuildStarted
- Approve And Build
- pause
- cancel
- resume
- inspect evidence
negative_constraints:
- Do not mix ongoing WorkNode execution into Plan Compile stage progress.
owner_hints:
- Plans/Automated_Testing_System.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Run_Graph_View.md
- Plans/Commands_System.md
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### OP-026 - Current Project History Documents Runs Surface

```yaml
plan_unit_id: OP-026
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator History is the current-project GUI home for historical wizard-created PRD/Plan documents
  and historical Orchestrator runs. It provides Documents and Runs subviews, dense table rows, structured
  filter chips plus text search, Approved only versus All history controls, an Include archived step
  inside All history, visible archived labels, empty and degraded states, and a read-only
  stale/out-of-sync projection mode with a visible warning. The default Documents view shows
  final/approved outputs; the user can expand to retained drafts, intermediate outputs, superseded rows,
  exports, and other retained wizard artifacts. This wizard/Orchestrator History remains a real Project
  feature. OP-038 app thread/Goal/Crew/Assistant Plan/schedule History consumes shared owner projections
  outside this Project-only document/run collection and never fabricates a wizard record or mixes Projects
  by default.
gui_related: true
gui_classification_reason: Defines the user-visible Orchestrator History tab, tables, filters, states, and rows.
depends_on:
- 0PI-062
unblocks:
- UCC-100
- ATS-012
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "The default Documents view shows only final or approved outputs, and retained drafts, intermediate outputs, superseded rows and exports appear only after the user expands."
- "Orchestrator History stays locked to the current project, so another project's documents and runs do not appear in it."
- "An archived row appears only after the Include archived step inside All history, and it carries a visible archived label."
- "When the projection is stale or out of sync, History runs in a read-only mode with a visible warning."
- "An empty History is not a blank table: the empty and degraded states say why no rows are visible."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: history_surface_drift
reasoning_tier: standard
context_scope: orchestrator_history_surface
implementation_surfaces:
- Plans/Orchestrator_Page.md
- future Orchestrator History tab
node_compile_hint:
  mode: orchestrator_history_gui
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "pldg-20260626-001-feature-name:atom-0010"
  - "pldg-20260626-001-feature-name:atom-0011"
  - "pldg-20260626-001-feature-name:atom-0015"
  - "pldg-20260626-001-feature-name:atom-0016"
  - "pldg-20260626-001-feature-name:atom-0019"
  - "pldg-20260626-001-feature-name:atom-0023"
  - "pldg-20260626-001-feature-name:atom-0024"
  - "pldg-20260626-001-feature-name:atom-0025"
  - "pldg-20260626-001-feature-name:atom-0032"
  - "pldg-20260626-001-feature-name:atom-0033"
  - "pldg-20260626-001-feature-name:atom-0044"
  - "pldg-20260626-001-feature-name:atom-0045"
  - "pldg-20260626-001-feature-name:atom-0053"
  - "pldg-20260626-001-feature-name:atom-0056"
  - "pldg-20260626-001-feature-name:atom-0061"
  - "pldg-20260626-001-feature-name:atom-0063"
  - "pldg-20260626-001-feature-name:atom-0064"
  - "pldg-20260626-001-feature-name:atom-0152"
  - "pldg-20260626-001-feature-name:atom-0154"
  - "chat:misc-history-scope"
  - "Plans/Orchestrator_Page.md"
  - "Plans/Runtime_Artifacts_Panel.md"
  - "chat:history-defaults-answers"
  - "chat:history-scope-retention-actions-answers"
  - "chat:history-columns-toggle-deep-compare-answers"
  - "chat:history-export-compare-archive-answers"
  - "chat:history-projection-lifecycle-answer"
  - "chat:history-degraded-mode-answer"
  - "chat:history-pressure-test-request"
  - "chat:history-pressure-test-defaults-answer"
  - "chat:pmconcept-gui-reference"
  - "Concepts/PMConcept.html#orch-tab-history"
  - "Concepts/PMConcept.html#orch-panel-history"
  - "Concepts/PMConcept.html"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids:
- atom-0010
- atom-0011
- atom-0015
- atom-0016
- atom-0019
- atom-0023
- atom-0024
- atom-0025
- atom-0032
- atom-0033
- atom-0044
- atom-0045
- atom-0053
- atom-0056
- atom-0061
- atom-0063
- atom-0064
- atom-0152
- atom-0154
decision_refs:
- dec-0002
- dec-0003
- dec-0004
- dec-0005
- dec-0007
- dec-0009
- dec-0010
- dec-0011
- dec-0012
- dec-0024
preserved_exact_tokens:
- You will need to figure out the GUI for it too
- see historical documents
- historical orchestrator runs
- It should probably be a tab in the Orchestrator page
- The /page-shell is a seven-tab single-page surface with canonical tabs `Progress`, `Plan Compile`, `Seams`, `Node
  Graph`, `Evidence`, `History`, and `Ledger`
- History
- that is fine
- By default it should show only final/approved outputs
- final/approved outputs
- it can be exapnded by the user to show everything
- show everything
- Orchestrator History
- Documents
- Runs
- It should be locked to the current project.
- retained forever by default
- 'yes'
- retention/archive rules
- dense table columns
- Name
- Type
- Status
- Version
- Created/Approved
- Source
- Last action
- Artifacts
- Approved only
- All history
- per-project toggle/chip
- only after include archived extra
- Include archived
- archived
- stale/out-of-sync state detected and surfaced
- sounds good
- read-only viewing with a warning
- stale/out-of-sync
- exact row schema fields
- search/filter syntax
- view/search/filter
- empty states
- Rebuild
- Orchestrator page
- tab
- Progress
- Plan Compile
- Node Graph
- Evidence
- Ledger
- PMConcept.html
- dense workbench
- activity rail
- page tabs
- resizable chat panel
- floating chat
- compact chips
- role badges
- runtime popovers
- activity cards
negative_constraints:
- Do not leave this as storage-only history with no first-class PM surface.
- Do not make users hunt through raw ledger files or generated artifact paths for normal history access.
- Do not add a new top-level Orchestrator tab without reconciling the existing canonical seven-tab shell.
- Do not bury historical documents under Ledger if the user needs normal browsing and preview rather than raw record
  inspection.
- Do not show every draft/intermediate artifact in the default Documents view.
- Do not hide final/approved artifacts inside raw ledger or export-only views.
- Do not make expanded history indistinguishable from approved/final history.
- Do not omit authority labels such as draft, approved, final, superseded, exported, or generated when showing everything.
- Do not create a separate top-level Orchestrator tab unless a later decision explicitly supersedes this placement.
- Do not merge Documents and Runs into one ambiguous list without clear type separation.
- Do not show global cross-project History by default.
- Do not mix unrelated project histories in the current project History surface.
- Do not apply ordinary draft/intermediate retention cleanup to final/approved outputs by default.
- Do not silently remove final/approved outputs from History.
- Do not promise draft/intermediate rows remain visible forever by default.
- Do not make archived/hidden all-history rows indistinguishable from deleted records.
- Do not default to card-only or sparse rows for this operational history surface.
- Do not omit enough identity/status metadata that similarly named documents or runs become ambiguous.
- Do not make All history a hidden advanced-only affordance.
- Do not persist the control globally across unrelated projects.
- Do not show archived records inline by default in All history.
- Do not make archived records appear without an explicit additional control.
- Do not make archived records appear identical to normal retained all-history records.
- Do not let stale projection state silently drive History, export, or compare behavior without detection.
- Do not hide projection corruption/out-of-sync status in logs only.
- Do not hide stale/out-of-sync status while still showing rows.
- Do not allow normal-looking mutable history actions when the projection is stale.
- Do not allow rows without canonical source refs or project scope.
- Do not make similarly named documents/runs ambiguous.
- Do not omit projection/currentness/authority state when it affects actions.
- Do not require users to learn an advanced query language for MVP.
- Do not hide projection state or actionability filters when they affect what actions are possible.
- Do not make Include archived implicit.
- Do not show a blank table when the user needs to know why no rows are visible.
- Do not make archived/permission/rebuild states indistinguishable from genuinely empty history.
- Do not hide rebuild failure from the user.
- Do not use PMConcept History table columns as the final complete schema when accepted ledger History atoms specify
  deeper document/run/package comparison.
- Do not let concept-only tab naming override future canonical owner placement.
- Do not freeze PMConcept colors, CSS, demo data, or HTML class names as canonical implementation details.
- Do not use PMConcept visual inspiration to skip responsive, accessibility, overflow, or actual Slint/Rust feasibility
  checks.
owner_hints:
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Permissions_System.md
- Plans/assistant-chat-design.md
```

### OP-027 - History Actions Deep Compare Export Rebuild

```yaml
plan_unit_id: OP-027
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: History rows expose authority-gated actions without mutating immutable history in place. Document
  rows support Open, Compare versions, Duplicate as draft, Reopen in Wizard, Export, and Send forward when currentness
  allows; run rows support viewing, filtering, artifact/evidence opening, resume/retry where valid, clone-as-new-run,
  export, and raw/ledger inspection. Compare versions is deep in MVP with rendered output, package/source-lineage
  metadata, source ledger atom lineage where applicable, and manifest identity. Export actions support selected
  rows, multi-select bundles, filtered views, zip/archive, JSON, rendered Markdown, rendered HTML, rendered PDF,
  and explicit evidence/redaction profiles. When projection state is stale, compare/export/reopen/send-forward remain
  blocked until Rebuild succeeds. The one exception is the compare of UCC-256 without a connection, which shows the
  two states that are on the device and says that there may be newer ones.
gui_related: true
gui_classification_reason: Defines user-visible row actions, compare/export controls, rebuild affordance, and blocked
  states.
depends_on:
- OP-026
- SP-219
- CV-295
- POA-051
unblocks:
- UCC-100
- ATS-012
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "When the projection state is stale, compare, export, reopen and send-forward stay blocked until Rebuild succeeds."
- "Compare versions is deep in MVP and shows the rendered output, package/source-lineage metadata and manifest identity, with source ledger-atom lineage where applicable."
- "Export covers selected rows, multi-select bundles, filtered views, zip archives, JSON and rendered Markdown, HTML and PDF, under an explicit evidence/redaction profile."
- "A history action is authority-gated and does not mutate an immutable historical record in place."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: history_action_authority_drift
reasoning_tier: high
context_scope: orchestrator_history_actions
implementation_surfaces:
- Plans/Orchestrator_Page.md
- future History row action menus
node_compile_hint:
  mode: history_action_surface
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0017
- pldg-20260626-001-feature-name:atom-0018
- pldg-20260626-001-feature-name:atom-0026
- pldg-20260626-001-feature-name:atom-0027
- pldg-20260626-001-feature-name:atom-0034
- pldg-20260626-001-feature-name:atom-0035
- pldg-20260626-001-feature-name:atom-0038
- pldg-20260626-001-feature-name:atom-0041
- pldg-20260626-001-feature-name:atom-0043
- pldg-20260626-001-feature-name:atom-0057
- pldg-20260626-001-feature-name:atom-0058
- pldg-20260626-001-feature-name:atom-0059
- pldg-20260626-001-feature-name:atom-0062
- chat:history-defaults-answers
- chat:history-scope-retention-actions-answers
- chat:history-columns-toggle-deep-compare-answers
- chat:history-export-granularity-answer
- chat:history-export-compare-archive-answers
- chat:history-degraded-mode-answer
- chat:history-pressure-test-request
- chat:history-pressure-test-defaults-answer
source_atom_ids:
- atom-0017
- atom-0018
- atom-0026
- atom-0027
- atom-0034
- atom-0035
- atom-0038
- atom-0041
- atom-0043
- atom-0057
- atom-0058
- atom-0059
- atom-0062
decision_refs:
- dec-0003
- dec-0004
- dec-0005
- dec-0006
- dec-0007
- dec-0010
- dec-0011
- dec-0012
preserved_exact_tokens:
- All of that.
- status/date/project search
- opening artifacts/evidence
- resuming/retrying
- cloning as a new run
- exporting
- viewing what happened
- historical orchestrator runs
- document-specific actions
- Duplicate as draft
- Reopen in Wizard
- Compare versions
- Export
- Send forward when currentness allows
- 'Yes'
- currentness allows
- deeper is mvp
- rendered document diff
- package/source-lineage metadata
- ledger-atom diff
- immutable historical records
- all of thodse
- selected-row export
- multi-select bundle export
- whole filtered-view export
- manifest
- yes, and yes.
- zip+manifest
- JSON
- rendered Markdown/HTML/PDF
- 'yes'
- side-by-side rendered diff
- metadata/source-lineage pane
- atom/manifest change table
- sounds good
- Rebuild
- immutable source records
- block compare/export/reopen/send-forward until rebuild succeeds
- until rebuild succeeds
- currentness
- authority
- permissions/redaction profile details
- raw records/evidence
- explicit evidence/redaction profile
negative_constraints:
- Do not reduce historical runs to read-only summaries when the user needs action routes.
- Do not omit evidence/artifact/Ledger pivots from historical run rows.
- Do not mutate immutable historical run/document identity in place.
- Do not resume or retry a stale historical run without currentness and authority checks.
- Do not treat clone-as-new-run as the same identity as the original historical run.
- Do not expose run-only actions such as retry or clone-as-new-run directly on document rows unless they route through
  a document-appropriate currentness/authority action.
- Do not send a historical document forward without currentness checks.
- Do not launch Plan Compile, Orchestrator execution, or mutable wizard state directly from stale historical documents
  without currentness checks.
- Do not mutate immutable approved packs or historical document records in place.
- Do not ship compare versions as rendered-text-only in MVP.
- Do not hide source-lineage or package identity changes when comparing historical wizard documents.
- Do not compare by path or title alone when canonical document/package IDs exist.
- Do not let comparison mutate or merge historical records.
- Do not limit MVP export to selected-row-only.
- Do not make whole filtered-view export omit the active filter context.
- Do not collapse export into only one opaque archive format.
- Do not omit the manifest from archive/zip exports.
- Do not make deep comparison a single raw JSON or text-only diff.
- Do not hide metadata/source-lineage or atom/manifest changes behind unrelated developer-only tooling.
- Do not make rebuild available only as hidden developer tooling.
- Do not rebuild by mutating immutable source records.
- Do not allow compare/export/reopen/send-forward from stale projection state.
- Do not bypass currentness/authority checks just because rebuild is requested.
- Do not treat successful rebuild as automatic permission to bypass currentness or authority checks.
- Do not mutate immutable historical records after rebuild.
- Do not silently include raw records or evidence in ordinary exports.
- Do not export secrets, unauthorized provider/account details, or evidence outside the user's permissions.
- Do not omit a manifest of redactions/omissions when evidence export is requested.
owner_hints:
- Plans/Orchestrator_Page.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/UI_Command_Catalog.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Permissions_System.md
- Plans/Planning_Wizard.md
- Plans/PRD_Builder.md
- Plans/FinalGUISpec.md
- Plans/Project_Output_Artifacts.md
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime Orchestrator page rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-4ac2b9911ffce6c6ae062b08`: safe-point retry UI shows action `cmd.orchestrator.safe_point_retry` with the canonical project/run/node/blocked/attempt/safe-point/repo/worktree fields, `baseline_target = safe_point`, and optional `permission_snapshot_id`. Admission validates optional permission evidence against current permission state, consumes it, and dispatches the exact canonical payload to `cmd.runtime.restore_safe_point_then_retry` / `handlers::runtime::restore_safe_point_then_retry`. Confirmation copy must name the safe point and affected node/run. Disabled reasons are `safe_point_missing`, `state_changed`, `permission_denied`, and `operation_in_progress`.
- Repairs `sfk-20d70c6eed1de1a86055e838`: Plan Compile launch waits for `PlanApproved` publication for `60000` ms by default. On expiry it enters `plan_compile_launch_expired` with actions `retry_wait`, `open_plan_approval`, and `cancel_launch`.
- Repairs `sfk-e9a741e787bc73207fc9b89a`: core DAG GUI commands are `cmd.run_graph.pan`, `cmd.run_graph.zoom`, `cmd.run_graph.drag_node`, `cmd.run_graph.open_minimap_target`, `cmd.run_graph.open_context_menu`, `cmd.run_graph.keyboard_navigate`, and `cmd.run_graph.set_selection`. Enabled state requires graph data loaded and no modal capture; drag additionally requires editable layout mode.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
## FABLE Remaining Action Plan Audit-Lineage Notes (2026-07-08)

These rows are preserved as audit-lineage notes only. They do not prove repair by themselves; repaired status requires concrete canonical prose/schema/enum/command/algorithm evidence in this owner doc or an explicit non-repair disposition in `Plans/.audits/fable-20260706/owner_note_closure_fidelity_after.jsonl`. This note creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

- `registry_line 365` (explicitly_deferred; source line 1227; `sfk-e9a741e787bc73207fc9b89a`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [CRITICAL] whole doc: core DAG interactions (pan, zoom, drag, minimap click, right-click, keyboard nav, multi-select) are narrative "should" statements only zero command IDs or enabled/disabled logic anywhere; confirms Orchestrator_Page.md does not close this gap either (chec

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_END -->

## Usage GUI Propagation Addendum - 2026-07-09

This addendum binds Orchestrator usage/cost rows and actions to UsageRecord identity. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### OP-029 - Orchestrator Usage Drill-Through Contract

```yaml
plan_unit_id: OP-029
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator usage, cost, ledger, evidence, history, and receipt rows are consumers of UsageRecord projection packets. They display source_class, source_confidence, source_authority, settlement_status, cost_status, quota_state, projection_freshness, projection_health, hidden/background contribution, and dedupe/parent-child refs when usage appears in a row or detail panel. `View in Usage`, `Show in Usage`, and `Show in Ledger` actions route through object_kind = usage_event and object_id from usage_event_ref whenever present, preserving usage_record_id, provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, raw_payload_ref, artifact_id, run_id, and thread_id as correlation/context fields.
gui_related: true
gui_classification_reason: Orchestrator usage rows and drill-through actions are user-visible GUI.
depends_on: [OP-026, OP-027, UF-087, UF-088, CV-316, RAP-044, RGV-016]
unblocks: []
acceptance_criteria:
  - Orchestrator usage/cost rows render unknown, estimated, disabled, not_exposed, hidden_byok, hidden_subscription, streaming_partial, adjusted, failed, stale, and provider-reported zero as distinct states.
  - Drill-through actions preserve UsageRecord refs and normalize to object_kind = usage_event when usage_event_ref is present.
  - Hidden/background usage contribution is attributed through parent_usage_record_id or child usage refs rather than silently folded into parent-only totals.
  - Orchestrator fixtures fail if Ledger/Usage pivots use timestamp/run/thread/tier as the primary key when usage_event_ref is available.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future Orchestrator Usage drill-through fixture suite
risk_class: orchestrator_usage_drillthrough_identity_drift
reasoning_tier: high
context_scope: orchestrator_usage_projection
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/usage-feature.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: orchestrator_usage_drillthrough_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Orchestrator_Page.md:231-247"
  - "Plans/Run_Graph_View.md:491-535"
  - "Plans/usage-feature.md:5412-5605"
  - "Plans/Runtime_Artifacts_Panel.md:281-316"
preserved_exact_tokens:
  - View in Usage
  - Show in Usage
  - Show in Ledger
  - usage_event_ref
  - provider_attempt_ref
  - hidden/background
  - parent_usage_record_id
negative_constraints:
  - Do not let Orchestrator mint usage, billing, quota, or pricing authority.
  - Do not route usage/cost actions by timestamp, run-only, thread-only, or tier-only keys when usage_event_ref exists.
  - Do not hide background or subagent usage contribution behind a parent total without drill-through refs.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/usage-feature.md
  - Plans/Runtime_Artifacts_Panel.md
```

## PMConcept6 Shell Sweep Addendum - 2026-07-16

This addendum promotes user-approved PMConcept6 orchestrator controls (problems-only filter, ledger export, plan compile replay, and the safe-point retry confirmation) into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### OP-030 - Problems-Only Graph Filter

```yaml
plan_unit_id: OP-030
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The Orchestrator graph toolbar exposes a Problems only toggle that filters the Node Graph view projection to problem-state elements: nodes and lanes whose state is attention_required, blocked, or degraded. The toggle is off by default, applies to the rendered view projection only, and resets rather than persisting across focused-run changes; it is never persisted globally across unrelated projects. Enabling the filter hides non-problem elements from the rendered view without mutating run state, node state, or the underlying projection data, and disabling it restores the unfiltered projection.
gui_related: true
gui_classification_reason: The Problems only toolbar toggle and the filtered graph view are user-visible GUI.
depends_on: []
unblocks: []
acceptance_criteria:
  - The graph toolbar shows a Problems only toggle that is off by default.
  - With the toggle enabled, the view shows only nodes and lanes whose state is attention_required, blocked, or degraded.
  - Disabling the toggle restores the unfiltered projection without any run, node, or projection mutation.
  - The toggle resets across focused-run changes and is not persisted globally across unrelated projects.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future Orchestrator problems-only graph filter fixture suite
risk_class: orchestrator_problem_filter_drift
reasoning_tier: standard
context_scope: orchestrator_graph_problem_filter
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
node_compile_hint:
  mode: orchestrator_problems_only_filter
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
  - "Concepts/pm6-build/parts/17-page-orchestrator.part.html"
  - "Plans/Orchestrator_Page.md:98"
  - "Plans/Orchestrator_Page.md:219"
  - "Plans/Orchestrator_Page.md:228"
preserved_exact_tokens:
  - Problems only
  - attention_required
  - blocked
  - degraded
negative_constraints:
  - Do not mutate run, node, or projection state from the filter; it is a view-only projection filter.
  - Do not persist the control globally across unrelated projects.
  - Do not treat the filtered view as evidence that hidden non-problem nodes ceased to exist.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
```

### OP-031 - Ledger Export JSON Action

```yaml
plan_unit_id: OP-031
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The Orchestrator Ledger tab exposes an Export JSON action that produces a download of the visible filtered ledger projection: the rows currently visible under the active filters and sort, serialized as JSON. Exported rows carry their usage_event_ref-style provenance fields, including usage_event_ref, usage_record_id, and related correlation refs, where the underlying rows have them, so exported data remains traceable to canonical records. The export is a projection export: it does not include raw records, evidence payloads, or secrets, and it confers no usage, billing, or ledger authority.
gui_related: true
gui_classification_reason: The Ledger tab Export JSON action and its download are user-visible GUI.
depends_on: []
unblocks: []
acceptance_criteria:
  - The Ledger tab shows an Export JSON action that downloads the visible filtered ledger projection as JSON.
  - Exported rows preserve usage_event_ref, usage_record_id, and related provenance/correlation fields where present on the source rows.
  - The export contains no raw records, evidence payloads, or secrets beyond the visible projection.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future Orchestrator Ledger export fixture suite
risk_class: orchestrator_ledger_export_drift
reasoning_tier: standard
context_scope: orchestrator_ledger_export
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/usage-feature.md
node_compile_hint:
  mode: orchestrator_ledger_export_action
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
  - "Concepts/pm6-build/parts/17-page-orchestrator.part.html"
  - "Concepts/pm6-build/parts/29x-pm6-js-orchestrator.part.html"
  - "Plans/Orchestrator_Page.md:2139-2156"
  - "Plans/Orchestrator_Page.md:2347"
preserved_exact_tokens:
  - Export JSON
  - Ledger
  - usage_event_ref
negative_constraints:
  - Do not silently include raw records or evidence in ordinary exports.
  - Do not export secrets, unauthorized provider/account details, or data outside the user's permissions.
  - Do not let the export confer usage, billing, or ledger authority; the Ledger tab remains a projection consumer.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/usage-feature.md
```

### OP-032 - Plan Compile Replay Projection

```yaml
plan_unit_id: OP-032
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The Plan Compile tab offers a read-only replay of compile waves as a projection: the user can step or play through the recorded compile-wave progression to review how the compile unfolded. Replay never re-executes compilation, never creates or rebinds a PlanCompileRun, and never mutates compile records or the compile projection; replay position and playback state are view-local and are discarded with the view. Replay frames are labeled as historical replay so they are never mistaken for live compile state.
gui_related: true
gui_classification_reason: Plan Compile replay controls and replayed wave frames are user-visible GUI.
depends_on: []
unblocks: []
acceptance_criteria:
  - Plan Compile replay steps or plays through recorded compile waves as a read-only projection.
  - Replay never re-executes compilation and never creates, rebinds, or mutates a PlanCompileRun or compile records.
  - Replay position and playback state are view-local and are not persisted as run or project state.
  - Replay frames are visibly labeled as historical replay, distinct from live compile status.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future Plan Compile replay projection fixture suite
risk_class: orchestrator_compile_replay_drift
reasoning_tier: standard
context_scope: orchestrator_plan_compile_replay
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: orchestrator_plan_compile_replay_projection
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
  - "Concepts/pm6-build/parts/17-page-orchestrator.part.html"
  - "Concepts/pm6-build/parts/29x-pm6-js-orchestrator.part.html"
  - "Plans/Orchestrator_Page.md:44"
  - "Plans/Orchestrator_Page.md:48-50"
  - "Plans/Orchestrator_Page.md:1571"
preserved_exact_tokens:
  - Plan Compile
  - Replay
negative_constraints:
  - Do not re-execute compilation or create, rebind, or duplicate PlanCompileRuns from replay controls.
  - Do not mutate compile records or the compile projection from replay.
  - Do not present replay frames as live compile state; label them as historical replay.
compatibility_only_notes:
  - "Slint compatibility: replay stepping animates via retained-scene updates and jumps discretely under reduced motion; no arbitrary-content backdrop blur, no SVG filters, color math precomputed."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Planning_Wizard.md
```

### OP-033 - Safe-Point Retry Confirmation Modal

```yaml
plan_unit_id: OP-033
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The confirmation modal for cmd.orchestrator.safe_point_retry names the safe point id, the affected node and
  run, and the follow-up action that will occur on confirm, before any retry is dispatched. The action's
  disabled reasons are exactly safe_point_missing, state_changed, permission_denied, and operation_in_progress,
  and the invoking control or modal surfaces the applicable reason instead of failing silently. Confirmation
  copy is specific per the safe-point retry repair row: it names the safe point and the affected node/run rather
  than showing generic retry text. The modal opens only after an explicit retry action, never on first page
  entry, scope selection or a return from All Active. Missing subject identity keeps it closed/disabled;
  placeholder copy cannot masquerade as a real retry request.
gui_related: true
gui_classification_reason: The safe-point retry confirmation modal, its copy, and its disabled states are user-visible GUI.
depends_on: []
unblocks: []
acceptance_criteria:
  - The confirmation modal names the safe point id, the affected node and run, and the follow-up action before dispatch.
  - Disabled reasons are exactly safe_point_missing, state_changed, permission_denied, and operation_in_progress, surfaced on the invoking control or modal.
  - No cmd.orchestrator.safe_point_retry dispatch occurs without explicit confirmation through the modal.
  - Wrapper input contains the exact canonical project/run/node/blocked/attempt/safe-point/repo/worktree fields and baseline_target safe_point plus optional permission_snapshot_id only.
  - Admission validates and consumes optional permission_snapshot_id, then dispatches the exact canonical payload to handlers::runtime::restore_safe_point_then_retry.
  - The compatibility alias applies the identical transform; both spellings share the runtime result, safe_point.restored producer, effects, idempotency, and admission.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future safe-point retry confirmation fixture suite
risk_class: orchestrator_safe_point_retry_confirmation_drift
reasoning_tier: standard
context_scope: orchestrator_safe_point_retry_confirmation
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: orchestrator_safe_point_retry_confirmation
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- Concepts/pm6-build/parts/17-page-orchestrator.part.html
- Concepts/pm6-build/parts/29x-pm6-js-orchestrator.part.html
- Plans/Orchestrator_Page.md:2322
- /mnt/Cursor/share/puppet-master/2026-10-13-wizard-orch-theme/NOTES.md, SHA-256 ca7f206e6b92440d26972e4eb4113348722fb45245ba8429dad46633b56b49b8
  (approved campaign source lineage; not native implementation evidence)
preserved_exact_tokens:
  - cmd.orchestrator.safe_point_retry
  - safe_point_missing
  - state_changed
  - permission_denied
  - operation_in_progress
negative_constraints:
  - Do not dispatch cmd.orchestrator.safe_point_retry without the named confirmation.
  - Do not extend, rename, or substitute the four disabled reasons without owner-doc revision.
  - Do not show generic confirmation copy that omits the safe point id, affected node, or run identity.
  - Do not create an Orchestrator restore handler, peer receipt-only/no-event execution path, or wrapper-specific retry dimension.
compatibility_only_notes:
  - "Slint compatibility: the modal overlay uses opaque or precomputed scrim styling; no arbitrary-content backdrop blur, no SVG filters, color math precomputed."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/UI_Command_Catalog.md
```

## PMConcept7 Concept Promotion Addendum - 2026-07-23

This addendum records ownership boundaries from the user-approved PMConcept7 concept pass (ChatGuiUpdates2 workstreams, revs 4-9.2) and promotes no new PlanUnits in this document. `Concepts/PMConcept7.html` and `Concepts/ChatGuiUpdates2.md` remain illustrative source-lineage only. The Orchestrator tab set is unchanged: the live tabs remain Progress, Plan Compile, Seams, Node Graph, Evidence, History, and Ledger. Tab-strip theme presentation skins and the content gap between the strip and the panes below it are owned by `Plans/FinalGUISpec.md` (F3-463), and the Orchestrator page-header layout is owned by `Plans/FinalGUISpec.md` (F3-462); this document keeps tab-set membership, projections, and page behavior canon. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

## Run & Debug Revival Addendum - 2026-07-27

This addendum resolves the `run_interrupted` CTA card's three action references (`Plans/FinalGUISpec.md` CTA Card Contracts, referenced) to the canonical `cmd.run.*` dispatch ids registered by `Plans/Commands_System.md` Run & Debug Revival Addendum §7.3 (referenced). Run lifecycle semantics remain owned by this document's existing sections and by `Plans/Run_Graph_View.md`; this addendum restates nothing beyond the resolution mapping and creates no WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks.

### OP-034 - Run-Control Command Trio Semantics

```yaml
plan_unit_id: OP-034
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The run_interrupted CTA card's three actions resolve to canonical commands: cmd.run.resume resumes an
  interrupted orchestrator run preserving its run identity and checkpoint lineage (consumed by reference
  from this document's "Current vs historical run behavior", including the focused-run/historical
  routing contract, and "Owner-surface command routing"); cmd.run.view_log reveals the run's log surface
  without mutating run state; cmd.run.stop requests run stop through the existing stop/lifecycle path
  (referenced) with confirmation class two_step per Commands_System §7.3 (referenced); these commands
  never create a new run identity.
gui_related: true
gui_classification_reason: The run_interrupted CTA card's primary and secondary actions are user-visible orchestrator controls.
depends_on: [OP-033]
unblocks: []
acceptance_criteria:
  - The run_interrupted CTA card primary and secondary action ids resolve to cmd.run.resume, cmd.run.view_log, and cmd.run.stop exactly.
  - cmd.run.resume preserves the interrupted run's identity and checkpoint lineage; no dispatch of the trio mints a new run identity.
  - cmd.run.stop carries confirmation class two_step per Commands_System §7.3; cmd.run.resume and cmd.run.view_log carry none.
  - Disabled reasons for the trio come only from the closed set stale_projection, permission_required, unreachable per Commands_System §7.3 (referenced).
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future run_interrupted CTA card dispatch fixtures
risk_class: run_control_command_drift
reasoning_tier: standard
context_scope: run_debug_revival
implementation_surfaces:
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: run_control_command_trio_semantics
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "user decision 2026-07-27"
  - "Plans/Orchestrator_Page.md:246"
  - "Plans/Orchestrator_Page.md:250"
  - Plans/Commands_System.md (Run & Debug Revival Addendum §7.3; referenced)
preserved_exact_tokens:
  - cmd.run.resume
  - cmd.run.view_log
  - cmd.run.stop
  - run_interrupted
negative_constraints:
  - Do not mint additional cmd.run.* ids here; registration is owned by Plans/Commands_System.md §7.3 and Plans/UI_Command_Catalog.md (referenced).
  - Do not restate run lifecycle semantics beyond the resolution mapping; "Current vs historical run behavior" and "Owner-surface command routing" remain the canon.
  - Do not allow any trio dispatch to create a new run identity or to bypass the cmd.run.stop two_step confirmation.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/Commands_System.md
```

## Worker Notebook Detail Access Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. The Orchestrator exposes notebook access for the selected run/worker through existing detail surfaces: the worker inspector rows gain a notebook entry point rendering the worker_lineage/coordinator_run notebook with author, epistemic kind, freshness, evidence refs, and included-context status, under OP-006 projection-trust freshness (stale/degraded/unavailable disables mutation). The Goal-bound SubagentWave projection and OP-022 patterns are retired by DL-478. No new rail or tab is added; a trivially empty worker notebook renders a positive empty state, and notebook data never becomes scheduling or completion truth (OSI-436).

```yaml
plan_unit_id: OP-035
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: Notebook access for the selected run/worker attaches to existing Orchestrator detail surfaces (worker inspector rows) under projection-trust freshness rules, rendering author, epistemic kind, freshness, evidence, and included-context status. No new rail or tab exists; empty states are positive; notebook data never becomes scheduling or completion truth.
gui_related: true
gui_classification_reason: This unit is Orchestrator Page detail-surface notebook behavior.
depends_on: [OP-034, OSI-437]
unblocks: []
acceptance_criteria:
  - Selected run/worker detail reaches its notebook without a new rail.
  - Stale/degraded projections disable notebook mutation like every mutating surface.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: untruthful_projection
reasoning_tier: standard
context_scope: orchestrator_page
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/orchestrator-subagent-integration.md]
node_compile_hint: {mode: gui_surface_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-X01
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I02
preserved_exact_tokens: ["projection_state", "existing detail surfaces", "positive empty state"]
negative_constraints:
  - Do not derive node status from notebook data.
owner_hints: [Plans/Orchestrator_Page.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Working_Notebook.md

## Run-start history consumer binding - 2026-09-11

**Versioned run-start reader adoption.** For `run.started`, the current reader is `orchestrator.history_run_start.v2@2.0.0` through `storage.run_started_index.v2@2.0.0` and the SP-265/SP-278 successor contract. The v1 identifiers in the following predecessor text are compatibility-only; its owner behavior and restrictions apply unchanged to v2. Current publication requires the actual admitted full rebuild and complete current index/source token. Substituting version strings or accepting an old stored digest does not upgrade a v1 reader.

Newly define `orchestrator.history_run_start.v1@1.0.0` under DL-045 as the existing focused-run History/Ledger read consumer of SP-265's `storage.run_started_index.v1@1.0.0` and shared `run_started_index_checkpoint`. Read through the selected project index range, resolve the exact source frame, its payload in the record's own edition (3.0.0, or the kept 2.0.0 and 1.0.0 readers, each by the form SP-265 names) and the immutable runtime snapshot, and match `payload.run_id` before showing a start fact. `event_type` is indexed; run identity requires validated payload lookup. One event/digest yields one historical fact and preserves the original event identity.

This binding has no independent durable cursor or writer. It does not add a tab, event, state machine, run action or notification. It retains current `active_run_id`/`focused_run_id` and `focus_mode = live | historical` routing, object-backed pivots and owner currentness checks. Historical start evidence cannot make a stopped/terminal run active, imply completion, or enable resume/retry. Missing source, stale generation, incomplete filtering or unsupported schema yields the existing degraded/unavailable presentation; an empty retained range is not a claim that no run ever existed. Normal thread visibility remains hidden after deletion; permitted content-free runtime history stays under its original retention/access rules and never restores deleted content or context.

ContractRef: ContractName:Plans/storage-plan.md#SP-265, ContractName:Plans/Executor_Protocol.md#EP-116, ContractName:Plans/Contracts_V0.md#EventRecord

### OP-036 - Run-start History and Ledger reader

```yaml
plan_unit_id: OP-036
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Orchestrator newly defines orchestrator.history_run_start.v2@2.0.0 as its existing focused-run
  History/Ledger reader of SP-265. It reads a run start in its own edition, 3.0.0 or the kept 2.0.0 and
  1.0.0, by the form SP-265 names. A verified source event and semantic digest produce one historical
  start fact after exact payload.run_id, snapshot, project, access, deletion and currentness checks. The
  reader shares the filtered checkpoint and preserves live/historical routing; it owns no separate writer
  or cursor and cannot activate a terminal run, imply completion, enable resume, add actions or recreate
  deleted thread content. The v1 reader is compatibility-only for this family; current v2 publication
  requires the explicitly admitted SP-265/SP-278 successor and complete current source/index token, with
  unchanged owner behavior. This exact Project reader/codec stays unchanged; an app thread run-start
  reader must select its explicitly versioned app source/index through SIR-055/EP-132 and preserve passive
  historical-only evidence. No null injection into the original Project source, current activation or
  completion inference is authorized.
gui_related: true
gui_classification_reason: Defines existing user-visible consumer presentation and source trust.
depends_on:
- SP-265
- SP-278
unblocks: []
acceptance_criteria:
- One exact source event/digest produces one historical start fact in the existing focused-run surface.
- Source lookup matches actual payload.run_id and preserves access/deletion/currentness checks.
- Replay does not make historical/terminal runs live, add tabs/actions, or create another cursor/writer.
validation_surfaces:
- Plans/run_started_consumer_contracts.schema.json
- Plans/run_started_consumer_contract_fixtures.json
- Native execution of the named replay, crash, source-lookup and custody pairs remains required.
- Plans/event_index_consumer_adoption.schema.json
- Plans/event_index_consumer_adoption_fixtures.json
risk_class: event_source_and_checkpoint_authority_drift
reasoning_tier: high
context_scope: run_started_single_family_depth
implementation_surfaces:
- Plans/Orchestrator_Page.md
node_compile_hint:
  mode: run_started_owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-045"
  - "reports/event-authority-20260911/step-08-run-started-depth.json"
  - "Plans/storage-plan.md#run-start-and-restore-created-versioned-index-adoption"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
source_atom_ids: []
negative_constraints:
- No event membership, retention-policy definition, frozen accounting, runtime-proof or governance change.
- No canonical source reconstruction from a checkpoint or UI projection.
owner_hints:
- Plans/storage-plan.md
- Plans/Executor_Protocol.md
```

## PERF-001 Named Plan scope repair (2026-09-27)

The header scope offers exactly three explicit scopes over the existing seven tabs
(`Progress`, `Plan Compile`, `Seams`, `Node Graph`, `Evidence`, `History`, `Ledger`):
`All Active`, `Current Project`, and `Selected Plan`. The selected scope filters the existing
tabs; no eighth Orchestrator tab or lifecycle is created. `All Active` shows compact
cross-Project Plan cards carrying human name, derived phase, bounded progress, attention,
priority, and Project plus short-ID disambiguation for duplicate names; each card routes under
explicit immutable `project_id` plus `named_plan_id`. `Current Project` shows the Plans of one
explicit Project; `Selected Plan` shows one explicit Named Plan.

Current versus historical run routing nests inside the Selected Plan scope rather than replacing
it: `active_run_id` / `focused_run_id` with `focus_mode = live | historical` continue to select
the run, and every run route additionally carries the explicit Project+NamedPlan identity the
run was resolved under. Cross-tab deep links and search pivots preserve that Plan identity
alongside the focused run; a scope change re-resolves routes instead of silently re-pointing
them. Focus, selected tab, visible thread, or active Goal never decides Plan identity: every
scoped request carries explicit identity and every child join resolves through the single
NPLAN-006 owner-join contract against the actual owner record and aggregate edges.

Remembered scope and per-Plan view state are convenience only, never authority: stale scope or
a stale join verdict disables scoped mutation under OP-006 projection-trust rules until the
owner surface revalidates. Historical-edge joins authorize read and history inspection only;
any Orchestrator mutation requires a current-edge accept with mutate intent, with owner views
minted by owner adapters rather than the page. This repair adds no commands, no lifecycle, no
storage keys, no events, and no native handlers; Plan switching uses the existing six
`cmd.named_plan.*` commands and background work continues under its owner.

ContractRef: ContractName:Plans/Named_Plan_System.md#NPLAN-006, ContractName:Plans/Orchestrator_Page.md#OP-006, ContractName:Plans/Orchestrator_Page.md#OP-007

### OP-037 - Explicit All Active, Current Project, Selected Plan Scopes

```yaml
plan_unit_id: OP-037
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The Orchestrator header exposes exactly three explicit scopes, All Active, Current Project, and Selected
  Plan, filtering the existing seven tabs without adding a tab or lifecycle. All Active shows compact
  cross-Project Plan cards with name, phase, progress, attention, priority, and Project plus short-ID
  disambiguation; every card and every scoped route carries explicit immutable project_id plus
  named_plan_id. Current versus historical run routing with active_run_id, focused_run_id, and focus_mode
  nests inside the Selected Plan scope, and every child join resolves through the single NPLAN-006
  owner-join contract. Remembered scope is convenience only; stale scope disables scoped mutation until
  revalidation. The 2026-10-14 theme-matching presentation is FinalGUISpec F3-655's. A current run never
  inherits a historical-run banner from a previous scope; the LIVE mark animates only for a running run.
  No-project chat/Goal/Crew/Assistant Plan/scheduled work appears in OP-038 shared
  Home/Agents/Processes/thread History, not in these Project/NPLAN-006 cards. These three Orchestrator
  scopes and required project_id + named_plan_id are unchanged.
gui_related: true
gui_classification_reason: Header scopes, Plan cards, and scoped tab filtering are user-visible Orchestrator behavior.
depends_on: [OP-002, OP-006, OP-007, NPLAN-006]
unblocks: []
acceptance_criteria:
  - The header offers All Active, Current Project, and Selected Plan and nothing else as Plan scope.
  - The seven-tab set is unchanged; the selected scope filters existing tabs and creates no eighth tab.
  - All Active renders compact cross-Project cards with Project plus short-ID disambiguation for duplicate names.
  - Every scoped route carries explicit project_id plus named_plan_id; focus never supplies identity.
  - Focused-run and historical routing stay coherent inside the Selected Plan scope across tabs, search, and deep links.
  - Stale scope or a rejected join verdict disables scoped mutation until owner revalidation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 -m unittest tests.test_named_plan_semantics
risk_class: orchestrator_plan_scope_drift
reasoning_tier: high
context_scope: orchestrator_named_plan_scope
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/Named_Plan_System.md
node_compile_hint:
  mode: orchestrator_named_plan_scope
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "packet:PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08#PERF-001"
  - "/mnt/Cursor/share/puppet-master/2026-10-13-wizard-orch-theme/NOTES.md, SHA-256 ca7f206e6b92440d26972e4eb4113348722fb45245ba8429dad46633b56b49b8 (approved campaign source lineage; not native implementation evidence)"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "All Active"
  - "Current Project"
  - "Selected Plan"
  - "active_run_id"
  - "focused_run_id"
  - "focus_mode = live | historical"
negative_constraints:
  - Do not add an eighth Orchestrator tab or a parallel Plan lifecycle.
  - Do not build the old run-scoped page without the three explicit scopes.
  - Do not infer Plan identity from focus, tab, thread, or active Goal.
  - Do not treat remembered scope as join authority.
  - Do not retire cross-Project Plan aggregation under the Usage accounting deferral.
  - Do not authorize mutation on a historical-edge join; mutation requires a current-edge accept.
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Named_Plan_System.md
```

### OP-038 - Application Work Projection Without Orchestrator Activation

```yaml
plan_unit_id: OP-038
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: 'The real Project build''s What the build did view consumes Permissions action receipts and shared
  History/ObservableWork, exact targets/outcomes and run-owned Stop/Undo, never a parallel action log. Shared Home,
  Agents, Processes, attention, Usage and thread History projections include app chat/Goal/Crew/Assistant Plan/scheduled
  work with No project, exact work Computer and explicit owner routes. App summaries/attention/pressure/account-switch
  and run-start lookups use admitted app indexes and current scope/visibility; they are not Orchestrator Plan cards
  or new event writers. OP-037 All Active/Current Project/Selected Plan and wizard-document/run History remain real
  Project features: their cards/routes require immutable project_id + named_plan_id and NPLAN-006 owner joins. No-project
  work does not manufacture a NamedPlan, phase, WorkNode, fake progress total or Orchestrator run. Existing historical
  Project readers stay exact; app thread readers use the admitted scope-aware sibling with the same passive evidence/currentness/deletion
  gates. Read-only shared visibility grants no Stop/restart or Project control. Owner attention sentences and counts
  come from the shared work projection, not a page-private list.'
gui_related: true
gui_classification_reason: Defines user-visible availability, controls, preview, scope or outcome.
depends_on:
- SIR-055
- GRS-086
- CWR-045
- APR-073
- SQR-019
unblocks: []
acceptance_criteria:
- App work is discoverable in Home/Agents/Processes/History without an All Active Plan card.
- No-project Orchestrator navigation gives the conversion/select-Project route; conversion alone starts no run.
- Historical app and Project run-start inspection remains passive and cannot reactivate terminal work.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Orchestrator_Page.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#Q11-Goals-Crew; N21-N22
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
preserved_exact_tokens:
- No project
- OP-037
- project_id + named_plan_id
- NPLAN-006
negative_constraints:
- Do not null OP-037 or Named Plan parent identities, merge History by default or duplicate work state.
- A shared read grants no service/Project mutation authority.
owner_hints:
- Plans/Orchestrator_Page.md
```

ContractRef: ContractName:Plans/Orchestrator_Page.md#OP-038, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

## Command payload definitions (DL-333, 2026-11-05)

### OP-049 - History Command Payload Definitions

```yaml
plan_unit_id: OP-049
unit_type: command_contract
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Typed payload definitions for the sixteen Orchestrator History commands that UI_Command_Catalog UCC-100 mints
  and UCC-230 routes from the UCC-096..UCC-100 row group to this doc (DL-333 coordinator resolution 9b). The
  definitions block below gives each command its args, owner result and narrowed error and disabled-reason codes
  in pm.command_payload_definitions.v1. Every command carries current-project scope (project_id required, UCC-100
  canonical_text "current-project scope"; OP-026 "It should be locked to the current project."); row-scoped
  commands carry the row's stable identity as target_identity_ref, made mandatory by their row precondition
  (history_row_selected and its variants), and filtered-view export carries its active filter context as
  history_query_ref. The catalog keeps ids, labels, preconditions, availability and aliases; the strict schema
  overlay keeps the common envelope and the closed code sets. Error codes follow the UCC-230 error-narrowing rule:
  every command carries the four always codes, navigation wrappers add invalid_route, and domain actions add
  stale_projection per the catalog 2.0B projection-freshness gating clause. Disabled codes are drawn from the
  overlay's closed set: compare, export, reopen and send-forward stay stale_projection-blocked until Rebuild
  succeeds (OP-027), authority-gated actions add permission_required, and mutating actions add degraded, since
  stale, degraded and unavailable projection state disables mutation. Amended 2026-11-07 (DL-341): view, navigation
  and Rebuild actions never use degraded, because canon keeps them open as the record-backed fallback and the
  recover action when trust drops; each disabled-code choice is recorded in its definition's judgments list.
  Commands offered without their row subject or off the History surface add unsupported, since the closed set has no
  code for an unmet selection or surface precondition. UCC-100's "currentness/authority state"
  (Plans/UI_Command_Catalog.md:7340-7342) is an owner-side precondition, not an arg: reopen in wizard, send forward
  and clone as new run gate on currentness_allows, the handler checks currentness and authority against the owner
  record before it acts, the projection shows stale_projection or permission_required while a check fails, and canon
  names no currentness or authority field. Immutable-history semantics stand: no definition mutates a historical
  record in place, and resume/retry of a historical run stay with the runtime recovery commands through
  allowed_action_ids (UCC-100 amendment). Commands_System requires each action to declare live-run only,
  historical-safe or record-only/export-only and forbids inferring historical safety from a label
  (Plans/Commands_System.md:86); neither the History rows nor OP-026/OP-027 assign a class, so the per-command
  assignment is this unit's own choice. Record-only/export-only: export_selected, export_bundle and
  export_filtered_view. Historical-safe: focus, switch_subview, set_include_archived, open_row, open_artifacts,
  open_evidence, compare_versions, inspect_records, rebuild_projection, duplicate_as_draft, reopen_in_wizard,
  send_forward and clone_as_new_run, since each reads historical records or derives new state from them without
  changing them. None is live-run only.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible Orchestrator History commands.
depends_on: [UCC-230, UCC-100, OP-026, OP-027, CV-333, DL-333, DL-341]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 assigns to OP-049 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/Orchestrator_Page.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "pm-mail 1105034552-f6f4 (pm7-build, 2026-11-05): DL-333 coordinator resolution 9b mints the History command ids"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
  - "Plans/Orchestrator_Page.md OP-026, OP-027 (History surface and actions canon)"
preserved_exact_tokens: [cmd.history.focus, cmd.history.switch_subview, cmd.history.set_include_archived, cmd.history.open_row, cmd.history.open_artifacts, cmd.history.open_evidence, cmd.history.compare_versions, cmd.history.duplicate_as_draft, cmd.history.reopen_in_wizard, cmd.history.send_forward, cmd.history.export_selected, cmd.history.export_bundle, cmd.history.export_filtered_view, cmd.history.clone_as_new_run, cmd.history.inspect_records, cmd.history.rebuild_projection]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token.
  - Do not make any History definition mutate an immutable historical record in place.
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Runtime_Artifacts_Panel.md, Plans/Planning_Wizard.md, Plans/Permissions_System.md, Plans/storage-plan.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: OP-049
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.history.focus
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; row precondition project_selected (UI_Command_Catalog.md:21736); UCC-230 envelope common optional project_id (type id)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [not_configured]
          gap_note: "The catalog states the precondition project_selected (UI_Command_Catalog.md:21736) but no disabled code; not_configured is chosen for no current project. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.switch_subview
      ucc_units: [UCC-100]
      command_kind: shell_view
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        subview:
          type: enum
          required: true
          default: none
          values: [Documents, Runs]
          provenance: gap
          gap_note: >-
            The values keep canon's spelling: OP-026 "It provides Documents and Runs subviews" and its
            preserved_exact_tokens Documents, Runs (Plans/Orchestrator_Page.md:1937-1938, :2056-2057); the row
            "Switches History between its Documents and Runs subviews as view state" (UI_Command_Catalog.md:21737).
            Canon names no arg; subview is named from the row text.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_visible (UI_Command_Catalog.md:21737) but no disabled code; unsupported is chosen for the control offered off the History surface. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.set_include_archived
      ucc_units: [UCC-100]
      command_kind: shell_view
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        include_archived:
          type: boolean
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row states the toggle semantics ("Shows or hides archived rows inside All history", UI_Command_Catalog.md:21738)
            but names no arg. Chosen: a required boolean carrying the target state, named from the label "Include archived"
            (OP-026 preserved token Include archived).
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_visible && all_history_selected (UI_Command_Catalog.md:21738) but no disabled code; unsupported is chosen for the control offered outside All history. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.open_row
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id); SSYS-080: from Settings, History it is the project of the entry, required for every entry of a project and left out for a Goal or run that belongs to none (SRV-017)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_row_selected, \"Opens the selected historical document or run by its stable identity\" (UI_Command_Catalog.md:21739)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_row_selected (UI_Command_Catalog.md:21739) but no disabled code; the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.open_artifacts
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_row_selected && row_artifacts_linked, \"Opens the artifacts linked to the selected row\" (UI_Command_Catalog.md:21740)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_row_selected && row_artifacts_linked (UI_Command_Catalog.md:21740) but no disabled code; the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.open_evidence
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_row_selected && row_evidence_linked, \"Opens the evidence linked to the selected row\" (UI_Command_Catalog.md:21741)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_row_selected && row_evidence_linked (UI_Command_Catalog.md:21741) but no disabled code; the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.compare_versions
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id); UCC-256: left out when the entries belong to the whole app or to no project, and required for every entry of a project"
        version_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 2, max_items: 2}
          provenance: gap
          gap_note: >-
            The row requires selected document versions (precondition history_document_versions_selected,
            UI_Command_Catalog.md:21742) and OP-027 forbids comparing "by path or title alone when canonical
            document/package IDs exist", but no field name or count is stated. Chosen: a list of exactly two refs
            naming the selected versions by canonical id. For the kinds of UCC-256 the two refs name the two
            entries of History, both of one subject.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection]
          gap_note: "The catalog states the precondition history_projection_current and \"blocked while the projection is stale\" (UI_Command_Catalog.md:21742) but no code list; stale_projection is that state. Compare is a view, not a mutation, so degraded is not added (Plans/Orchestrator_Page.md:196 disables mutation). The row's selection precondition history_document_versions_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject."
    - command_id: cmd.history.duplicate_as_draft
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_document_selected, \"Creates a new draft from the selected historical document\" (UI_Command_Catalog.md:21743)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryDuplicateAsDraftResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, degraded]
          gap_note: "The catalog states the precondition history_document_selected (UI_Command_Catalog.md:21743) but no disabled code. Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_document_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject."
    - command_id: cmd.history.reopen_in_wizard
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_document_selected, \"Reopens the selected historical document in the Planning Wizard\" (UI_Command_Catalog.md:21744)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryReopenInWizardResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, permission_required, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, permission_required, degraded]
          gap_note: "The catalog states history_projection_current && currentness_allows and \"after currentness and authority checks\" (UI_Command_Catalog.md:21744) but no disabled code; permission_required is the authority check. Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_document_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. UCC-100's \"currentness/authority state\" (UI_Command_Catalog.md:7340-7342) is carried by these owner-side preconditions, not by args: the handler checks currentness and authority against the owner record before it acts, the projection shows stale_projection or permission_required while a check fails, and canon names no currentness or authority field, so no expected-currentness token is added."
    - command_id: cmd.history.send_forward
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_document_selected, \"Sends the selected historical document forward when currentness allows\" (UI_Command_Catalog.md:21745)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistorySendForwardResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, degraded]
          gap_note: "The catalog states history_projection_current && currentness_allows (UI_Command_Catalog.md:21745) but no disabled code. Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_document_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. UCC-100's \"currentness/authority state\" (UI_Command_Catalog.md:7340-7342) is carried by the owner-side precondition currentness_allows, not by an arg: the handler checks currentness against the owner record before it acts, the projection shows stale_projection while the check fails, the row names no authority check for send forward, and canon names no currentness or authority field, so no expected-currentness token is added."
    - command_id: cmd.history.export_selected
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_row_selected, \"Exports the selected row\" (UI_Command_Catalog.md:21746)"
        export_format:
          type: enum
          required: true
          default: none
          values: [zip+manifest, JSON, rendered Markdown, rendered HTML, rendered PDF]
          provenance: gap
          gap_note: >-
            The format set is canon ("zip with manifest, JSON, or rendered Markdown, HTML or PDF", UI_Command_Catalog.md:21746)
            but canon names no arg. The values keep canon's spelling (DL-341): zip+manifest and JSON are OP-027
            preserved_exact_tokens, and rendered Markdown, rendered HTML and rendered PDF are OP-027 canonical_text
            ("zip/archive, JSON, rendered Markdown, rendered HTML, rendered PDF"). The arg is named export_format.
        evidence_redaction_profile:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row requires "an explicit evidence/redaction profile" (UI_Command_Catalog.md:21746) and OP-027 preserves
            "explicit evidence/redaction profile" and "permissions/redaction profile details", but names no field or shape.
            Chosen: a required ref to a named evidence/redaction profile record the Permissions owner holds.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryExportResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, permission_required, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, permission_required, degraded]
          gap_note: "The catalog states history_row_selected && history_projection_current and an explicit evidence/redaction profile (UI_Command_Catalog.md:21746) but no disabled code; permission_required covers the authority-gated profile (OP-027 \"authority-gated actions\"). Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_row_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject."
    - command_id: cmd.history.export_bundle
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 2, unique_items: true}
          provenance: gap
          gap_note: >-
            The row's subject is plural (precondition history_rows_multi_selected, "Exports the multi-selected rows as one
            bundle", UI_Command_Catalog.md:21747) but UCC-230's row group lists only the singular target_identity_ref.
            Chosen: a plural list<ref>, mirroring the envelope's receipt_refs plural.
        export_format:
          type: enum
          required: true
          default: none
          values: [zip+manifest, JSON, rendered Markdown, rendered HTML, rendered PDF]
          provenance: gap
          gap_note: >-
            OP-027 canonical_text gives the export family its formats ("zip/archive, JSON, rendered Markdown, rendered HTML,
            rendered PDF") but names no arg. Same export_format enum as export_selected, in canon's spelling. The row's
            "as one bundle with its manifest" (UI_Command_Catalog.md:21747) does not say the bundle format is fixed.
        evidence_redaction_profile:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            OP-027 requires "explicit evidence/redaction profiles" for the export actions but names no field or shape.
            Same required profile ref as export_selected.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryExportResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, permission_required, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, permission_required, degraded]
          gap_note: "The catalog states history_rows_multi_selected && history_projection_current (UI_Command_Catalog.md:21747) but no disabled code; permission_required covers the authority-gated profile (OP-027). Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_rows_multi_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject."
    - command_id: cmd.history.export_filtered_view
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        history_query_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity history_query_ref (identity_typing _ref => ref), made mandatory by the row: \"Exports the whole filtered view with its active filter context and manifest\" (UI_Command_Catalog.md:21748) and OP-027 negative constraint \"Do not make whole filtered-view export omit the active filter context\""
        export_format:
          type: enum
          required: true
          default: none
          values: [zip+manifest, JSON, rendered Markdown, rendered HTML, rendered PDF]
          provenance: gap
          gap_note: >-
            OP-027 canonical_text gives the export family its formats but names no arg. Same export_format enum as
            export_selected, in canon's spelling.
        evidence_redaction_profile:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            OP-027 requires "explicit evidence/redaction profiles" for the export actions but names no field or shape.
            Same required profile ref as export_selected.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryExportResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, permission_required, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, permission_required, degraded]
          gap_note: "The catalog states history_visible && history_projection_current (UI_Command_Catalog.md:21748) but no disabled code; permission_required covers the authority-gated profile (OP-027). Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's surface precondition history_visible has no closed code either: as for switch_subview and rebuild_projection, unsupported is chosen for the control offered off the History surface."
    - command_id: cmd.history.clone_as_new_run
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_run_selected, \"Starts a new run cloned from the selected historical run under a new identity\" (UI_Command_Catalog.md:21749)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryCloneAsNewRunResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported, stale_projection, permission_required, degraded]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported, stale_projection, permission_required, degraded]
          gap_note: "The catalog states history_run_selected && currentness_allows and \"after currentness and authority checks\" (UI_Command_Catalog.md:21749) but no disabled code; permission_required is the authority check. Canon disables mutation under stale, degraded and unavailable projection state unless the owner surface revalidates directly first (Plans/Orchestrator_Page.md:196), and compare/export/reopen/send-forward stay blocked while the projection is stale until Rebuild succeeds (OP-027). The row's selection precondition history_run_selected has no closed code either: as for open_row, the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. UCC-100's \"currentness/authority state\" (UI_Command_Catalog.md:7340-7342) is carried by these owner-side preconditions, not by args: the handler checks currentness and authority against the owner record before it acts, the projection shows stale_projection or permission_required while a check fails, and canon names no currentness or authority field, so no expected-currentness token is added."
    - command_id: cmd.history.inspect_records
      ucc_units: [UCC-100]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; UCC-230 envelope common optional project_id (type id)"
        target_identity_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "UCC-230 row-group UCC-096..UCC-100 optional identity target_identity_ref (identity_typing _ref => ref), made mandatory by the row subject: precondition history_row_selected, \"Opens the ledger and raw records behind the selected row\" (UI_Command_Catalog.md:21750)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, invalid_route, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_row_selected (UI_Command_Catalog.md:21750) but no disabled code; the closed set has no code for an unmet selection precondition, so unsupported is chosen for the control offered without its subject. Canon keeps History open and usable under degraded projection health: the surface stays open with a fallback to record-backed History, Ledger and direct evidence inspectors (Plans/Orchestrator_Page.md:112), Ledger and direct record views are the trust anchor under degraded projection health (:134), and degraded mode falls back to record-backed views (:194); so degraded does not disable it."
    - command_id: cmd.history.rebuild_projection
      ucc_units: [UCC-100]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-100 canonical_text \"current-project scope\"; OP-026 \"It should be locked to the current project.\"; row precondition history_visible (UI_Command_Catalog.md:21751); UCC-230 envelope common optional project_id (type id)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:HistoryRebuildProjectionResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [unsupported]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [unsupported]
          gap_note: "The catalog states the precondition history_visible (UI_Command_Catalog.md:21751) but no disabled code; unsupported is chosen for the control offered off the History surface. Rebuild is the refresh/recover action canon keeps available when trust drops (Plans/Orchestrator_Page.md:112), so neither degraded nor stale_projection disables it."
  results:
    HistoryDuplicateAsDraftResultV1:
      fields:
        draft_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the new draft's identity; the row names no result fields"}
        source_record_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the immutable historical record the draft came from; \"the historical record is not changed\""}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt; the wiring row requires a receipt effect (catalog.history_duplicate_as_draft)"}
    HistoryReopenInWizardResultV1:
      fields:
        planning_session_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the new mutable wizard state; name taken from UCC-230 row-group identity planning_session_id, no contract names it"}
        source_record_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the immutable record; \"the record stays immutable\""}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.history_reopen_in_wizard)"}
    HistorySendForwardResultV1:
      fields:
        forward_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "receipt of the forward hand-off; canon states no result fields for send forward"}
        source_record_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the historical document sent forward"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.history_send_forward)"}
    HistoryExportResultV1:
      fields:
        export_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the produced export artifact; canon names no result field"}
        manifest_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the export manifest; OP-027 \"Do not omit the manifest from archive/zip exports\" and \"Do not omit a manifest of redactions/omissions when evidence export is requested\""}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.history_export_selected / export_bundle / export_filtered_view)"}
    HistoryCloneAsNewRunResultV1:
      fields:
        run_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the new run's own identity; \"under a new identity\", run_id is the envelope's canonical run identity"}
        source_record_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the original historical run; never the same identity"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.history_clone_as_new_run)"}
    HistoryRebuildProjectionResultV1:
      fields:
        projection_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the rebuilt projection; compare, export, reopen and send forward stay blocked until it succeeds"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.history_rebuild_projection)"}
```

## Whole-plan gap addendum - 2026-12-22

### OP-050 - Weak Integration And States In The Seams Tab

```yaml
plan_unit_id: OP-050
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Each seam in the Seams tab shows a summary of weak integration without being opened. It belongs to the compact
  row that F3-092 loads first.
  The summary groups the weak_integration concerns of the seam that are active or acknowledged under the headings
  Wiring, Workflow, State, GUI and Design. Each heading shows how many there are and the highest severity among
  them as a word.
  The heading comes from weak_integration_group of the concern record, which holds a value of OP-004's taxonomy
  (wiring, workflow, state, gui, design). concern_projection carries it over unchanged and never works one out. A
  concern whose record holds no group is counted under Not sorted yet, so that none is hidden.
  Opening a heading lists its concerns: what is wrong, which packages, who owns it, its lifecycle state and a way
  to the full record.
  A seam without such a concern says that there is
  none when a seam review of it is on record (OP-010). A seam that nobody reviewed says not reviewed, and never that
  there is no weak integration.
  A problem inside one package is shown at the seam only when it crosses the border from package to seam, a user
  can notice it, or it changes whether the seam is complete. Otherwise it stays with its package.
  Beside the summary stands the state of the seam, and of each package when the seam is opened, in the words of
  DP-068. The promotions Lane to Package, Package to Seam and Seam Completion stand apart from it with their own
  state of CV-315, so that nobody takes one for the other.
  Package to Seam tells three cases apart in words: waiting for the Seam Overseer, refused by the Seam Overseer with the
  reason, and approved.
  A blocked, revoked or reopened row shows what DP-068 asks for: the reason, who has to act and the recovery context.
  A weak_integration concern that is a minor advisory of DP-067 stands in its group with the label Advisory Concern
  Recorded and changes no state of a package or seam.
  When the projection is stale, degraded or unavailable, the row says so before it shows anything as current.
gui_related: true
gui_classification_reason: Describes what a person sees in the Seams tab.
split_recommended: false
depends_on: [DL-020, DP-067, DP-068, CV-315, SP-666, OP-002, OP-004, F3-092, RGV-008, OP-010]
unblocks: []
acceptance_criteria:
  - "A seam with two wiring concerns and one design concern shows Wiring 2 and Design 1 before anybody opens it. Wrong: one badge Weak integration."
  - "One of the two wiring concerns is acknowledged: Wiring still shows 2. When it is resolved, Wiring shows 1. Wrong: acknowledged counts as done."
  - "A concern without weak_integration_group stands under Not sorted yet and is counted. Wrong: it is missing from the summary, or the projection guesses a group."
  - "No concern stands on a seam and no seam review of it is on record: not reviewed. After a seam review without a finding it says that there is none. Wrong: a seam nobody looked at reads as free of weak integration."
  - "A slow build step inside one package that touches nobody else is not in the seam's summary. Wrong: every package problem is listed at the seam."
  - "A package shows Locally Complete, and beside it Package to Seam shows that its promotion is paused_hitl. Wrong: one label for both."
  - "Three packages have passed their gate. For one the Seam Overseer has not answered, one was refused and one was approved: Package to Seam reads differently for each of the three, and the refused one shows the reason. Wrong: refused and not answered both read draft."
  - "A minor advisory does not change the state of the seam. Wrong: the seam reads blocked."
  - "The severity of a heading is a word that a screen reader reads. Wrong: only a colour tells it."
  - "The projection is stale: the row says stale. Wrong: old numbers look current."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: weak_integration_hidden_behind_a_badge
reasoning_tier: standard
context_scope: seams_tab_weak_integration
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: seams_tab_weak_integration
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-020
  - "Plans/Decision_Log.md DL-017: Seam visibility, weak integration, and reopen policy (entry text)"
preserved_exact_tokens:
  - "OP-050"
  - "weak_integration"
  - "weak_integration_group"
  - "concern_projection"
  - "not reviewed"
  - "Advisory Concern Recorded"
  - "Wiring"
  - "Workflow"
  - "State"
  - "GUI"
  - "Design"
  - "Lane to Package"
  - "Package to Seam"
  - "Seam Completion"
negative_constraints:
  - "Weak integration must not be only a badge without visible seam summary and readable buckets."
  - "Do not show a promotion as the state of a package or seam."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-020, ContractName:Plans/Decision_Policy.md#DP-067, ContractName:Plans/Decision_Policy.md#DP-068, ContractName:Plans/Orchestrator_Page.md#OP-004, ContractName:Plans/storage-plan.md#SP-666, ContractName:Plans/FinalGUISpec.md#F3-092

### OP-051 - What Came From This Run

```yaml
plan_unit_id: OP-051
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The detail of a run, each row in History, Runs and the run and node detail of the Run Graph show the run-to-repo
  lineage: which worktree, branch, commits, PR, Actions runs, publish artifacts, deploy outputs and operation
  receipts came from this run, and from which attempt. They read it from SP-3204 and keep no copy.
  SP-3204 has one record for each attempt. The detail shows the attempts of the run in their order and the chain of
  each attempt under it, from the worktree to the deployment. Each link names its own identity and its state. A row
  in History sums the attempts up in one line of words and numbers, such as 2 commits, PR 41, 1 image.
  The chain keeps run-to-workflow and workflow-to-diff together: an Actions run names the attempt that started it
  and the commit or diff it ran on. These are two facts. When an attempt starts an older workflow again, the detail
  names this attempt and the older commit, and a newer commit of the attempt does not read as tested. It also shows the publish, runtime and template links and the Kubernetes rollout
  in the order of the publish chain (CRAU-012).
  Each link has a button to the panel that owns it: Open in Source Control, Open in Actions & Pipelines, Open in
  Docker Manager, or the Kubernetes or receipt view of OP-013. The panel opens on exactly this item. The way back
  works too: an item that names a run and an attempt has a button that opens that run at that attempt.
  A link that is unresolved stays in its place with the reason that SP-3204 names, and the chain then reads partial
  lineage. A category this attempt never tried reads not attempted. That is no gap and makes no chain partial.
  Nothing is left out silently and nothing is guessed.
  After a restart or a cleanup the chain is still there. A removed worktree says Removed with the date, and its
  button opens the tombstone detail that storage keeps for it (SP-082). The button finds it by the worktree_id of
  the link and never by its path.
  Three settings of the project change this view (SSYS-079). As long as nobody changes them, every link is shown and
  kept.
  How much detail: with Every link the view is as above. With One line for each attempt, each attempt is one line of
  words and numbers like the row in History, and a press on it opens its links. An unresolved link keeps its own line
  with its reason, so nothing that went wrong hides in a number.
  Kinds shown: the links of a kind that is not chosen are not listed. They are still counted in their place, such as 3
  hidden by your setting, and one of them that is unresolved still makes the chain read partial lineage.
  Keep links after a clean-up: when it is off, a removed item has no link and no button here, unless its receipt is
  held (SP-3204), and the attempt says how many are left out, such as 2 cleaned up, not kept by your setting.
  Nothing here changes a repository, a pipeline or an image.
gui_related: true
gui_classification_reason: Describes what a person sees on a run and where the buttons lead.
split_recommended: false
depends_on: [FL-020, SP-3204, OP-012, OP-013, OP-015, OP-026, RGV-001, C-042, CRAU-012, RAP-024, SP-082, SSYS-079]
unblocks: []
acceptance_criteria:
  - "Attempt 1 made one commit and failed, attempt 2 made two commits and PR 41: the detail shows one commit under attempt 1, two commits and PR 41 under attempt 2, and the row in History says 3 commits, PR 41. Wrong: three commits without a word about the attempt."
  - "PR 41 opens in Source Control on PR 41. Wrong: the panel opens on its last view."
  - "PR 41 came from attempt 2: its button in Source Control opens this run at attempt 2. A PR that names no run has no such button. Wrong: the run opens at its last attempt, or there is no way back."
  - "An Actions run names the attempt that started it and the commit it ran on. Wrong: a workflow run without its diff."
  - "Attempt 2 makes a new commit and starts the workflow of attempt 1 again: the Actions run stands under attempt 2 and names the commit of attempt 1. Wrong: the new commit reads as tested."
  - "The run never tried to publish: publish reads not attempted and the chain is complete. Wrong: partial lineage."
  - "A push was tried and its result is not known: the link is unresolved with its reason and the chain reads partial lineage. Wrong: not attempted."
  - "The Run Graph shows the same chain for a node of this run, with the rollout in Kubernetes. Wrong: only History knows it."
  - "The receipt of a push names no run: no run claims that push. Wrong: the run with the nearest time gets it."
  - "The worktree was removed last week: the row still names it with Removed and the date, and its button opens the tombstone detail. Wrong: the whole chain is gone."
  - "Another worktree uses the path of the removed one today: the button still opens the tombstone detail of the removed one. Wrong: it opens the other checkout."
  - "Without permission for the repository the link says no permission, and with the forge out of reach it says not reachable. Wrong: it looks as if there were no commit."
  - "Nobody has changed the three settings: every link of every attempt is shown, and a removed worktree still says Removed with the date. Wrong: a default hides one."
  - "How much detail is One line for each attempt, and attempt 2 made two commits, PR 41 and a push whose result is not known: one line says 2 commits, PR 41, the push stands under it with its reason, and a press on the line shows all its links. Wrong: the unknown push is only a number."
  - "Kinds shown leaves out builds and published images, and the attempt made 2 of them: it reads 2 hidden by your setting. One of them failed: the chain still reads partial lineage. Wrong: the images are missing and nothing says so."
  - "Keep links after a clean-up is off, and the worktree and one image of an attempt were cleaned up: it reads 2 cleaned up, not kept by your setting, and commits and PR open as before. Wrong: they are gone without a word."
  - "The same clean-up, but the receipt of the image is held: the image keeps its link and its button, and it reads 1 cleaned up, not kept by your setting. Wrong: the setting hides a link whose proof is held."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: run_outputs_cannot_be_traced
reasoning_tier: standard
context_scope: run_to_repo_lineage_view
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
node_compile_hint:
  mode: run_to_repo_lineage_view
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 22: B, three settings now"
  - "Plans/feature-list.md#FL-020, section Orchestration and recovery"
preserved_exact_tokens:
  - "OP-051"
  - "run-to-repo lineage"
  - "Actions runs"
  - "operation receipts"
  - "run-to-workflow"
  - "workflow-to-diff"
  - "Open in Source Control"
  - "Open in Actions & Pipelines"
  - "Open in Docker Manager"
  - "unresolved"
  - "partial lineage"
  - "hidden by your setting"
  - "not kept by your setting"
  - "not attempted"
negative_constraints:
  - "Do not join an output to a run by time or by name."
  - "Do not mint a second receipt or navigation owner."
  - "Do not call a chain partial because a step was never attempted."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/feature-list.md#FL-020, ContractName:Plans/storage-plan.md#SP-3204, ContractName:Plans/Orchestrator_Page.md#OP-013, ContractName:Plans/Orchestrator_Page.md#OP-026, ContractName:Plans/Run_Graph_View.md#RGV-001, ContractName:Plans/Crosswalk.md#C-042, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-012
