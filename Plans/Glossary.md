# Glossary (Canonical)


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Glossary and help governance


### Help entry template and related-concept clusters


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


<!--
PUPPET MASTER -- CANONICAL TERMINOLOGY

ABSOLUTE NAMING RULE:
- Platform name is "Puppet Master" only.
- If older naming exists, refer to it only as "legacy naming" (do not quote it).
-->

## 0. Scope
This glossary defines canonical terms used across plan documents.
It exists to prevent drift and synonym creep.

ContractRef: Primitive:Glossary

---

## 1. Canonical platform name
- **Puppet Master** -- the only correct platform name.
- **legacy naming** -- the only allowed way to refer to older platform naming.

ContractRef: Invariant:INV-010

---

## 2. Core terms

### Orchestrator rewrite terms


- **Execution Unit Context** -- the canonical runtime-facing object that names `execution_unit_id`, `execution_unit_type`, parent lineage, and the `execution_role` that owns execution.
- **Concern Record** -- the durable record for a concern lineage, including `concern_id`, `blocked_episode_id`, `blocked_sequence`, escalation frames, and recovery posture.
- **Trust State** -- the runtime trust decision for whether a route, provider, or mutation surface is readable, writable, degraded, or blocked.
- **Degraded State** -- a temporary runtime condition where read-only inspection may continue but write mutations or resumptions remain gated until recovery clears the degraded posture.
- **Inline Help** -- lightweight help rendered directly beside the active control, row, or blocked state without changing the canonical term name.
- **Context Help** -- a resolved help payload scoped to the active concern, execution context, route target, or inspector surface.
- **Canonical Help Entry** -- the durable help record keyed by canonical concern and state terms; inline help and context help both point back to this entry instead of minting new synonyms.
- **Worktree owner node (`owner_node_id`)** -- the orchestration-node lineage field used when a worktree is owned by a run/node rather than by an Assistant thread or manual workspace. Older tier-rooted ownership field names are migration/source-lineage aliases only.

Use these canonical names verbatim in rewrite docs so execution objects, states, trust semantics, and help layers stay stable across Orchestrator, inspectors, and recovery surfaces.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/FinalGUISpec.md

### Runtime and routing terms

Runtime and routing help entries use `help-entry` records with `canonical_name`, `short_definition`, `why_it_matters`, `what_it_is_not`, `common_related_states`, `related_concepts`, and `surface_examples`; avoid two-column `Term | Definition` tables for durable glossary ownership. The wave-one `gap-006` and `gap-007` repairs keep `/chat/routing`, `/receipt/usage`, `Plans/Orchestrator_Page.md#11. Source Control boundary`, `Plans/storage-plan.md`, `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, `Plans/GitHub_Integration.md`, `Plans/WorktreeGitImprovement.md`, and `Plans/Glossary.md` routed through the live owner docs and their `/storage-plan.md`, `/FinalGUISpec.md`, `/Orchestrator_Page.md`, `/GitHub_Integration.md`, `/WorktreeGitImprovement.md`, and `/Glossary.md` aliases rather than stale broken anchors.

Glossary gap governance records `exact_items` for `gap-001`, `gap-002`, `gap-003`, `gap-004`, `gap-005`, `gap-006`, `gap-007`, and `gap-008`, including missing `5.1B`, `/help/blocked/storage`, `Plans/Glossary.md#Orchestrator rewrite terms`, `Plans/Orchestrator_Page.md#11. Source Control boundary`, `result_id`, `execution_unit_context`, `orchestrator.project_state`, `orchestrator.project_state.{project_id}`, `project_id`, usage-side account history, `/receipt`, `/orchestrator`, and broken-anchor cleanup evidence.

Canonical runtime and provider wording:
- **Requested/effective identity fields** -- runtime identity uses the shared requested/effective vocabulary from the owner contracts. Persona fields are `requested_persona` and `effective_persona`; legacy `_id` substitutes such as `requested_persona_id` and `effective_persona_id` are migration/source-lineage aliases only.
- **Protected core Persona** -- a PM-owned built-in Persona ID from `Plans/Personas.md#RESERVED-PERSONAS`, including `assistant`, `general-purpose`, `overseer`, `bash`, `teacher`, `collaborator`, `researcher`, `deep-researcher`, and `explorer`. Protected core Personas are user-immutable and not deletable; eligibility for chat or child/subagent use is defined by `Plans/Personas.md`. `Document Writer` is legacy/source-lineage wording, not a protected core Persona unless a later owner decision explicitly reopens it.
- **Runtime vocabulary** -- use platform, model, auth, account policy, and effective account for requested/effective runtime state. Do not create duplicate top-level nouns such as `chat_model`; use the owner-owned field, for example `effective_model`.
- **Runtime identity consumers** -- `Plans/storage-plan.md` (`/storage-plan.md`) persists runtime identity fields and `Plans/FinalGUISpec.md` (`/FinalGUISpec.md`) displays `/displayed` runtime identity after the core contracts are updated; assistant/chat surfaces consume this owner boundary rather than redefining runtime identity semantics.
- **Provider Layer (`provider-layer`)** -- the web execution layer made of the provider capability registry and adapters. Provider-layer terms describe capability, routing, fallback, and adapter behavior; they must not be conflated with runtime identity terms.
- **Bare command (`bare-command`)** -- a slash-command invocation without a required subcommand or argument. Bare `/web` opens help/autocomplete and performs no default web operation.
- **provider_unavailable** -- a provider-routing state where the selected provider cannot execute the requested operation. The runtime falls back to the next eligible provider in priority order; if no fallback is available, the UI surfaces provider health, auth, and recovery guidance.
- **Raw finding (`raw-finding`)** -- an audit input, not a runtime state. Raw-finding clusters from `Plans/assistant-memory-subsystem.md` (`/assistant-memory-subsystem.md`) may identify delegated-run identity or persistence gaps, but the canonical fix must land in the owner contracts before delegated-run behavior is treated as wired end to end.
- **Browser automation handoff** -- the Debug workflow pause when PM needs user help with auth, CAPTCHA, one-off repro, or a blocked modal flow. PM pauses the live `automation_session`, focuses the exact browser tab and `/step`, moves the investigation to `attention_required`, and resumes only from the paused step pointer or an explicit retry of the current repro step after the user finishes the requested action.
- **Package/lane/worktree attribution** -- canonical attribution treats `/package/lane/worktree` lineage as first-class across `/usage` and `/storage`; `tier_id`, `/grouping`, and canonical-ish runtime-data labels are migration/source-lineage hints until mapped to package, seam, lane, worktree, and execution identity owners.
- **Derived decomposition context (`decomposition_context`)** -- optional derived context may carry human-readable `/titles`, language `/domain/framework`, former tier grouping for help or migration, `subtask-focus` heuristics, and `parent-summary` or `/dependency` prompt conveniences, but it must not override canonical node, package, seam, lane, worktree, or attempt identity.
- **Storage route identity** -- `Plans/storage-plan.md` / `/storage-plan.md` owns `usage_event_ref`, projection freshness, receipt pivots, bridge semantics, and explicitly application- or Project-scoped UI state naming for runtime/routing help entries; identity is never the focused Project.
- **Runtime artifact help** -- `Plans/Runtime_Artifacts_Panel.md` / `/Runtime_Artifacts_Panel.md` consumes `/Ledger`, `/link`, `task_id`, `cost_usage`, and cross-surface receipt linkage; artifact-panel and task-granularity wording are legacy/source-lineage aliases unless a current owner doc keeps them.
- **Orchestrator page help** -- `Plans/Orchestrator_Page.md` / `/Orchestrator_Page.md` owns historical mode, worktree partitioning, precise usage behavior, `/deep-link`, and `/acceptance` help entries consumed by runtime/routing glossary terms.
- **Final GUI route copy** -- `Plans/FinalGUISpec.md` / `/FinalGUISpec.md` consumes `route_target` semantics; `resume_url` is not a stronger ad hoc primitive. Stale `Tiers` primary-surface wording is a source-lineage alias for the rewrite Orchestrator tab model, and widget-composition means only `Progress` is widget-composed inside Orchestrator.
- **Assistant chat runtime controls** -- `Plans/assistant-chat-design.md` / `/assistant-chat-design.md` maps resume and `/retry` controls to canonical runtime actions and must not invent thread-local resume paths.
- **Provider/persona orchestration wording** -- prompt, model, provider, and `/persona` docs retire `/task/subtask/iteration` ownership language in favor of runtime records with `node_id`, `attempt_id`, package, seam, lane, and execution identity.
- **Runtime account attempt context** -- `/account/attempt` binds account/runtime disclosure to attempt identity, so usage, worker identity, and per-node wording must resolve to account plus attempt context rather than lagging as worker-only or per-node shorthand.
- **Runtime-era gate and tombstone checks** -- runtime-era `/gate` schemas are machine-verifiable only when preconditions, freshness, mutation risk, deprecation `/tombstone` status, reverse coverage, and dispatcher obligations are explicit.
- **Tier-shaped compatibility** -- `tier` and tier-shaped glossary terms are migration/source-lineage aliases; live owner docs must map them to package, seam, lane, worktree, or Orchestrator tab concepts before consumer docs reconstruct tier-shaped surfaces or payloads.
- **Legacy Orchestrator surface vocabulary** -- consumer docs must not revive stale `tier-era` execution terms, `widget-era` non-`Progress` Orchestrator assumptions, `standalone-surface` page models, non-canonical persona fields, or `tier_type` as a core node UI field. `Plans/FinalGUISpec.md` / `/FinalGUISpec.md` keeps `Tiers` only as source-lineage/page-level compatibility wording for the tab-first Orchestrator rewrite, while `/phase` and tier/phase labels remain derived or `compatibility-only` view context.
- **Widget hostability terms** -- `widget-hostability` and `widget-layout` are compatibility-only vocabulary for non-`Progress` Orchestrator surfaces; `/native` specialized tabs are not widget pages and must not be rebuilt as widget-hosted layouts.
- **Projection-era event vocabulary** -- rewrite migration replaces `TierChanged`, `IterationStart`, and `TierTree` terms with current run summary, current activity projection, attention `/blocker` projection, seam health projection, package activity projection, promotion queue projection, lane `/worktree` projection, `/usage` account-pressure projection, and recent major events projection.
- **Projects page runtime status** -- Projects renders `project_summary` and the exact owning status/attention facts: display name, full path, history, online copy and backup state. Health and work are owner projections, not fields in the Project registry. Stale or missing data is disclosed, never shown as healthy, zero or none. Open, Details and More use PJCT-012; `/running/paused` remains source-lineage shorthand, not a new state axis.
- **Provider/account runtime machinery** -- `/account/model/runtime` is shared provider/account/model/runtime machinery; object families keep different lifecycle semantics and UI surfaces while consuming common `/account`, `/builder`, `/effective`, auth-account visibility, and requested/effective runtime identity.
- **Plan/runtime projection split** -- GPT audit notes provide historical transfer context for the rule that plan structure and mutable runtime state stay separate; runtime truth lives in registered events, canonical durable owner records and their derived projections rather than plan-shard prose; DL-270 forbids live JSON mirrors.
- **Post-rewrite Glossary anchor** -- `Glossary.md` is not a `pre-rewrite` platform-name stub; it anchors `/runtime` and cross-doc meaning for Orchestrator, Source Control, search, history, ledger, and help.
- **Route payload vocabulary** -- route payloads use canonical surface, `/tab/object`, and object terms; generic `page: string` payloads are retired or constrained when they hide non-canonical tab naming.
- **Evidence wrapper alias terms** -- `/wrapper/alias` evidence records route, wrapper, and alias verification failures in a structured machine-readable form so a generic evidence model does not hide whether a wrapper command normalized to the canonical target.
- **Glossary/Crosswalk rewrite routing** -- `Glossary.md` owns short term definitions and `/Crosswalk` owns primitive routing; both must absorb rewrite-era terms before downstream specs continue as append-only, contradictory consumer notes.
- **Crosswalk Orchestrator primitive drift** -- `Crosswalk.md` entries such as `OrchestratorPage` must not keep stale six-tab text that omits `Plan Compile` or stale `Tiers` primitive text; `Tiers` is compatibility wording and must not conflict with the seven-tab rewrite model.
- **Blocked sequence runtime identity** -- runtime/blocking state uses node, attempt, `/attempt/blocked-sequence`, and `/blocking` identity; storage `tier_id` fields are compatibility aliases until mapped to node/attempt identity.
- **Attempt attribution migration** -- replace `tier-first` aggregation and event anchoring in `/storage/UI`, usage, and storage docs with `/node/lane/package/seam-aware` attempt/node/lane/package/seam-aware attribution; tier terms remain compatibility aliases.
- **Projects registry scope** -- `projects:v1` is project registry only: path, display metadata, detection metadata, `last-opened`, and stable config references. Free-form `health status` wording is sharply narrowed or removed from that registry scope.
- **Assistant chat compatibility drift** -- `assistant-chat-design` / `assistant-chat-design.md` is not broadly stale; remaining drift is local and `compatibility-oriented`.


**Route Target**: A destination for output or side-effects (file://, github://, workspace://, share://, etc.). Resolved through a cascading resolver and permission checks.

**OpenSubject**: A resource or concern being opened/inspected (file, concern, help_entry, project_state, run, artifact_storage). Normalized into a shared routing model so all surfaces handle them uniformly.

**Runtime Identity**: The execution context including requested_account_id, effective_account_id, execution_role, and account_switch_lineage. Persistent across retries and restarts.

**Account Switch Lineage**: The ordered list of account IDs that the execution has switched through, with metadata (switch_reason, switch_time_utc). Used for recovery and auditing.

**Artifact**: An output or byproduct of execution (log, diff, output, input, trace). Indexed by (concern_id, route_target, artifact_type, timestamp) and tied to the execution unit that produced it.

### Shell and workspace terms

**Source Control**: The Git-first repo/worktree surface for local SCM state: changes, history, graph, worktrees, branches/stash, review/compare, conflicts, and worktree-native recovery. Hosted workflow/admin behavior stays under GitHub Actions.

**GitHub Actions**: The GitHub-hosted workflow/admin/runtime surface for workflow runs, logs, dispatch, workflow files, repository Actions settings, secrets, variables, environments, and readiness. It is separate from Source Control.

**Docker Manager**: The container/runtime operations surface for Docker, Unraid, and Kubernetes state, including unhealthy containers, restart loops, rollout health, and runtime attention items before Dashboard or Orchestrator mirrors.

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/FinalGUISpec.md

### Terminal runtime terms

Amended 2026-10-09 (DL-181): the terminal is one session per tab in the universal panels (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`), so Terminal Section and Terminal Pane are retired words and Terminal Tab is a panel tab of kind `terminal` (G-030). Terminal Session and Dev Session are unchanged.

**Terminal Section** (retired 2026-10-09, DL-181): formerly a docked or detached terminal component that owned section-level presentation continuity, visibility, and the tab strip it contained. Its records are read-only migration inputs (`Plans/storage-plan.md#SP-332`); a terminal now sits in any panel as a tab.

**Terminal Tab**: A panel tab of kind `terminal` (G-030), with tab id `terminal:<session>`, that holds exactly one terminal session for its whole life. It owns title, order, pin state, and panel membership, but it is not the same thing as a runtime PTY session: moving, collapsing, maximizing, or hiding the tab never touches the session.

**Terminal Pane** (retired 2026-10-09, DL-181): formerly a split-tree slot inside a terminal tab. A terminal tab has no splits inside it; Split makes a new panel, and four terminals side by side are four panels (the Terminals 2x2 named layout).

**Terminal Session**: The runtime PTY continuity object identified by `terminal_session_id`; it owns shell process continuity, transcript identity, and live-versus-historical state.

**Dev Session**: A higher-level development workflow identity identified by `dev_session_id`. It may link terminal, output, problems, debug-console, and ports surfaces, but it must not replace `terminal_session_id` when exact shell reuse matters.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180, ContractName:Plans/storage-plan.md#SP-332, ContractName:Plans/Glossary.md#G-030

### Panel and tab terms

The words for the home centre's panels and tabs (DL-180, DL-181), and the words they retire, are defined once in G-030 below.

ContractRef: ContractName:Plans/Glossary.md#G-030, ContractName:Plans/Decision_Log.md#DL-180

### Provider and account terms

**Provider Entry ID (`provider_entry_id`)**: The concrete provider-registry identifier for a runtime surface. In provider-registry and scheduler internals, `provider_entry_id` replaces ambiguous generic `platform` fields when the record must identify the actual selectable runtime entry rather than a vendor family or UI label.

**Projection Policy Fields**: Internal provider-registry or scheduler fields that describe how PM projects provider-facing configuration. `conflict_policy`, `drift_detection`, `overlay_policy`, `share_classes[]`, `deny_classes[]`, `projection_mode`, `selectable_unit`, and `root_path` stay internal/provider-registry/scheduler-only by default unless an owner doc proves a specific field must be audit-visible; provider-entry `/family/transport` mapping remains additive compatibility metadata over canonical runtime fields.

**Per-account `CODEX_HOME` sandbox**: An isolated account-scoped Codex home used for limit probing and account separation. Per-account `CODEX_HOME` sandboxes keep probe residue out of other accounts and reinforce that health state, usage-pressure state, and resolution outcome are separate concepts.

**Usage-pressure state**: The account/provider pressure signal derived from quota, cooldown, rate-limit, or usage-window evidence. It is distinct from general health state and from the final resolution outcome of a run or switch attempt.

### Projection freshness and health terms

- **Remote-state vocabulary** -- shared surface vocabulary for File Manager, Search, Source Control, Terminal, Problems, and LSP remote-backed projections. Freshness is `current | refreshing | stale` (`current`, `refreshing`, or `stale`); health is `healthy | degraded | unavailable` (`healthy`, `degraded`, or `unavailable`); write availability is `writable`, `pending_write`, `blocked`, or `read_only`. Do not flatten these axes into one generic `offline` badge.
- **Projection-trust clusters** -- current ledger projection-trust clusters are shared by `Plans/storage-plan.md`, `Plans/Contracts_V0.md`, `Plans/Glossary.md`, `/storage-plan.md`, `/Contracts_V0.md`, and `/Glossary.md`.
- **ProjectionHealth** -- the shared user-facing `/trust` record that spans Usage, Orchestrator, Source Control, widgets, `storage-plan`, and `storage-plan.md`; it records freshness, health, stale-data mitigation, and whether an action may read, route, or mutate.
- **Degraded-trust fallback** -- cross-doc projection consumers such as `Widget_System`, `Widget_System.md`, `Run_Graph_View`, `Run_Graph_View.md`, `Orchestrator_Page`, and `Orchestrator_Page.md` use event-driven `/freshness`, degraded-trust, `/direct-record` Ledger fallback, and shared trust records rather than surface-local freshness rules.
- **Runtime-trust command layer** -- `UI_Command_Catalog.md` / `UI_Command_Catalog` command surfaces attach runtime-trust, direct-record, degraded-trust, projection-freshness, `/open`, `/surface`, `/recovery`, and `/provenance` context to cross-surface routing and mutation commands; any under-specified command must block mutation until these fields are known.
- **Blocked-state presentation** -- blocked-state and `dismissed` remain separate: `dismissed` is presentation state, not semantic resolution, and active blockers must not be dismissed into fake health.
- **Progress trust copy** -- `Progress` is summary-heavy and vulnerable to stale `/degraded` projection confusion, so it shows visible freshness state and routes users to native exact-record tabs for inspection when projection trust drops.
- **Concern trust contract** -- degraded-trust and `/concern` escalation across provider/runtime/UI must share one reusable trust/concern contract that carries auth/account health, switch pressure, provider confidence, projection freshness, the `/runtime/UI` boundary, under-owned ownership drift, and requested/effective auth-account visibility between assistant chat and interview/builder docs.


- **Projection Freshness (`projection_freshness`)** -- the recency of a projection relative to its owner-defined canonical source. The closed states are `current | refreshing | stale`. `fresh`, `warm`, and `expired` are retired projection-freshness aliases and MUST NOT be emitted as canonical values.
- **Projection Health (`projection_health`)** -- the integrity and availability of a projection relative to the canonical source and deterministic survivor set. The closed states are `healthy | degraded | unavailable`. `blocked` is write/admission posture, not projection health; `unknown` is unresolved evidence, not a successful health state. When health cannot be established, owner policy routes to `unavailable` or the stricter blocked posture instead of guessing.
- Action gating evaluates freshness, health, and write availability separately. A projection can be `current` but `degraded`, or `stale` but `healthy`; either can require canonical revalidation or block mutation. After canonical-history loss, a rebuilt projection may become `current` relative to the surviving set while remaining `degraded` with gap provenance.
- `trust_tier` is reserved for preview/browser semantics such as DOM confidence, scraper provenance, or visual inspection confidence.
- Retire `trust_tier` from action-gating terminology; route/open admissibility and mutations key from `projection_freshness` plus `projection_health` instead.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

### Durable state, EventRecord, and recovery terms

- **Application scope** -- an EventRecord scope for app-data-root-wide facts. It requires `scope_kind = application`, `project_id = null`, and storage `scope_partition = app`. A fake/default project ID is forbidden.
- **Project scope** -- an EventRecord scope for facts owned by one project. It requires `scope_kind = project`, a non-empty `project_id`, and the reversible storage partition `project~{base64url_no_pad(UTF8(project_id))}`.
- **EventRecord** -- the canonical persisted `pm.event.v0` envelope. New writers emit `schema_version = 2.0.0`; Contracts owns the envelope and identity/replay rules, while storage owns append, ordering, dedupe acceleration, migration, retention, and payload registration.
- **Event identity** -- `event_id` is globally unique for the lifetime of the app data root. The idempotency identity is `(scope_partition, event_type, idempotency_key)` for that same lifetime. Matching identity and semantic digest returns the original result; a different digest is `idempotency_conflict`.
- **`projector_replay_only`** -- a compatibility-replay policy constructed from retained legacy bytes. It may update only owned rebuildable projections/checkpoints/indexes/mirrors atomically. It is rejected by normal append and never dispatches work, commands, tools, providers, or network effects; charges usage; notifies; publishes an outbox; mutates safe points or canonical values; or creates another canonical event.
- **`dedupe_unavailable`** -- the fail-closed append result when the rebuildable dedupe accelerator cannot be synchronously caught up to the verified seglog tail under the writer lock. It means no append, buffering, or deferred in-memory acceptance occurred.
- **Canonical non-rebuildable state** -- a registry-declared durable value whose authority remains in its canonical store. Case L redb families with `canonical_non_rebuildable` recover through mandatory verified backup and MUST NOT be described as generic projections.
- **Derived rebuildable state** -- a registry-declared index, checkpoint, mirror, or projection that may rebuild only from its materialized, retained, registered source. Rebuild success does not recreate missing canonical authority.
- **Safe point** -- a runtime recovery anchor for exact worktree state, keyed canonically by `sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}`. FileSafe exact-restores its manifest-owned state; it is not a user-facing Assistant Chat restore point.
- **Restore point** -- an immutable Assistant Chat conversation-boundary record. The exact historical Project key is `rp:{project_id}:{restore_point_id}`; an app record uses the separately versioned, tagged app/Server binding owned by storage. Applying one creates a new conversation thread from its frozen boundary, preserving the source and restoring no files or Project worktree. It is separate from moving a chat into a Project. An optional safe-point ref remains lineage only.
- **Storage backup** -- a verified shared-boundary copy of the canonical stores used for recovery and supported downgrade-by-restore. It is selected from startup recovery and applied with canonical stores offline; JSON/JSONL exports are not MVP backups.
- **Migration journal** -- the storage-owned, crash-decidable state record for schema transition, verification, stamp ordering, rollback, and terminal receipt. It is not a safe point, restore point, or ordinary backup record.
- **Exact-replace restore** -- FileSafe replacement of the complete manifest-owned state, never merge. Its atomicity is a durable journaled logical transaction with verified pre-restore rollback, per-path durable replacement, post-restore equality, and restart reconciliation; it does not claim a portable whole-worktree rename.
- **Durable atomic replace** -- temp content staged in the target directory, content fsync, same-directory rename/replace, and affected-parent-directory fsync before durable success.
- **Snapshot custody** -- content-addressed snapshot manifests/blobs under the resolved storage root outside the worktree; remote-project custody remains on the authorized remote. Persisted events/values carry refs and hashes, never captured file bodies.
- **Recovery anchor** -- the durable reference set that keeps a blocked episode, safe point, snapshot/blob refs, restore transaction, worktree, or preserved run cleanup-ineligible while recovery remains legally required. It releases only for `resolved`, `superseded_with_verified_successor`, or explicit `abandoned_by_user` after no live successor/restorable ref remains.
- **Legal hold** -- a storage-owned explicit hold requiring `storage.legal_hold.manage`, actor, reason, and durable set/clear receipt. Holds compose by union and never clear automatically.
- **`restore_failed`** -- apply failed, verified rollback completed, and the final manifest equals the recorded pre-restore manifest. It does not mean target restoration succeeded.
- **`restore_recovery_required`** -- neither target equality nor original-state equality can be proven; the mutation fence, worktree ownership, transaction, safe point, and recovery holds remain active.
- **`recovery_unavailable`** -- required snapshot material is missing or corrupt. Restore is disabled, local work and ownership remain preserved, and the episode remains blocked and anchored until explicit abandon, replan, or verified recovery.
- **`baseline_target = safe_point`** -- exact-replaces the named worktree through FileSafe, then permits a new attempt only after owner equality and durable receipt.
- **`baseline_target = historical_commit`** -- leaves the source worktree unchanged and creates a distinct clean isolated worktree at an exact immutable commit OID; a moving ref or abbreviated OID is not equivalent.
- **`baseline_target = worktree_head`** -- performs no restore or SCM mutation and binds only to the exact validated live `HEAD` plus FileSafe state digest; dirty state remains attributed and requires the owner-prescribed confirmation.
- **Unknown aftermath** -- unresolved evidence is not a permissive state or synonym for health. Unknown retention policy preserves instead of deleting; unknown storage-I/O class fails closed as device unavailable; unknown canonical-loss extent blocks mutation; and unknown scope/payload mapping quarantines rather than defaults.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/event_record.schema.json, ContractName:Plans/storage-plan.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md

### Working Notebook terms

- **Working Notebook** -- a lightweight PM-owned working-state record for the Assistant, workers, coordinators, and explicitly scoped collaboration participants. It preserves authored observations, hypotheses, rejected approaches with conditions, evidence locations, and continuation suggestions; it is not Assistant memory, a ledger, a Plan, a To-Do, a Goal, or an execution receipt, and its text can never approve, verify, complete, or authorize anything.
- **Notebook scope kinds** -- the closed set `thread | worker_lineage | coordinator_run | participant | shared_slice`, each bound to an existing runtime identity. There is no ambient all-project notebook and no default cross-thread injection.
- **Epistemic kind** -- the closed entry vocabulary `hypothesis | observation | rejected_approach | reference | continuation | user_note`. There is no verified kind; certainty upgrades happen only through destination-owner gates.
- **Resume Capsule** -- a bounded navigation aid (at most 512 estimated tokens and 2 KiB UTF-8 before admission) holding current position, unresolved issues, suggested next inspection, and selected exact references. It is not where required authoritative constraints live.
- **Notebook Checkpoint** -- the durable record of the exact note revisions and references required before a context-window transition may commit. It commits only through the storage commit barrier and is never a substitute for tool receipts.
- **Fresh Context Window Transition** -- a host-admitted operation that checkpoints required state and continues the same logical work in a new model context window inside the same run/attempt lineage. It is not run rotation, never emits `done.rotated`, and never resets usage, quota, or Goal state.

ContractRef: ContractName:Plans/Working_Notebook.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md

### External research terms

- **External research** -- the process that turns a user's idea or incomplete plans into well-researched coherent plans by studying a subject against the product's own frozen plans and a product brief. It is a capability, never an authority: no research output can approve, verify, complete, schedule or land anything, and a finding reaches canon only as a correction under the standing repair authorization or as a capability or product choice the user has answered. Owner: `Plans/External_Research.md`.
- **Research stage** -- one of the closed set `discovery | implementation | history | reconcile | compare`, run in that order and followed by adjudication, independent review and ledger landing. A stage that was not reached is unknown, never a finding of absence.
- **Admitted input class** -- the closed set `frozen_plans_snapshot | product_brief | arm_artifact | declared_other_arm_artifact`. A recorded decision, answered packet or decision sheet has no admissible value, which is what keeps an answer the product already holds from returning as a finding; the frozen snapshot and another arm's declared artifacts are admitted no earlier than `reconcile`, and a `declared_other_arm_artifact` input names the arm it came from in `declared_source_arm_id`.
- **Finding class** -- the closed set `correction | capability | product_choice | unsupported_or_covered`. `correction` is a contradiction inside a promise the product already makes; `capability` is something the product does not yet do; `product_choice` is a decision only the user can make; `unsupported_or_covered` is a class of the union, not a false-positive rate.
- **Union** -- the adjudicated set of findings for a topic. A finding is credited to an arm only when a delivered assertion states the same proposition and cites the passage supporting it; a partial match is recorded as partial, never as a credit.
- **Candidate** -- a proposition outside the union, recorded with its evidence, its classification and an explicit check against the expansions the union already rejected. Admitting a candidate to the union is the union owner's act, never the adjudicator's.
- **Standing repair authorization** -- the existing authority under which a `correction` lands without a new user decision, after a currentness re-check against live canon, an independent review by an agent that ran and scored no arm of the topic, and a registered ledger. It never covers a capability or a product choice.
- **Captured usage and unresolved usage** -- captured usage is the upper-bound estimate reconciled at job end from a runtime's own native records, never a billed amount or a certified liability; unresolved usage is the allowance a terminal job retains when it produced no complete native accounting, which counts against the arm's lifetime cap indefinitely and stays visible in every report.
- **In-flight allowance** -- the bounded amount admission adds to captured usage before every model request: a fixed cold allowance until two same-arm same-stage jobs have fully reconciled, then that arm and stage's observed per-job average.
- **Turn budget** -- the per-job model-response ceiling for a review stage, sized so every job reaches a designed stop. A job stopped by the ceiling instead is **turn-capped**, and a turn-capped arm's recall is a ceiling artefact that is never quoted as a model result.
- **Admissions** -- the count of leads a stage admitted. Admissions, not money or wall time, are the reported bound on recall, and a recall figure is reported with the admitted-lead count that bounded it.
- **Protocol fingerprint** -- the digest of the protocol file hashes a run validated against, so two runs sharing a fingerprint provably ran identical code. **Runtime identity** is the binary path, self-reported version and binary hash read from the installed binary at capability time, never declared.

ContractRef: ContractName:Plans/External_Research.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/Automated_Testing_System.md

### Help architecture and project status terms

- **History/Ledger help links** -- `History` and `Ledger` keep exact records first while exposing concept help links for unfamiliar states and `/actions`.
- **Three-depth help contract** -- the three-depth help contract keeps inline help, context help, and canonical help entry as distinct layers: `inline help` is short tooltip, badge, or field helper text; `context help` is richer surface-local or popover guidance with examples and related concepts; `canonical help entry` is the durable cross-surface `/help` article for stable concepts.
- **Help-system ownership** -- `help-system` routing keeps `Glossary.md` as the owner for short canonical definitions, while richer help entries own examples and `related-concept` links; contextual help may simplify wording, but it must not mutate the underlying semantics.
- **Glossary concept inventory** -- `Glossary.md` and `/glossary` are the canonical concept inventory backbone for runtime, help, and `/provider` vocabulary even when richer help entries live in another surface.
- **Widget help entry ownership** -- `Plans/Widget_System.md` / `/Widget_System.md` may consume future Orchestrator help-entry copy, but the canonical `help-entry` term inventory remains owned here.
- **Deep-object help-linking** -- `help-linking` for deep objects decides whether clicking or hovering a term, `/badge/state`, badge, field, or state shows inline tooltip, context help, or routes to a dedicated canonical help entry.
- **Gap inventory supersession** -- `supersedes_prior` marks current gap artifacts when `canon_inventory.json` keeps only surviving canon clusters and `open_gaps.json` keeps unresolved blocker families plus exact missing items; the legacy `canon_inventory` and `open_gaps` names are source-lineage aliases unless a live owner requires them.
- **Stability sweep vocabulary** -- local stability sweeps across `/usage`, `/help/blocked/storage`, help, blocked, and storage clusters only transfer when they produce exact fields, headings, affected targets, or blocker families; otherwise they serve as no-new-gap evidence.
- **High-risk canonical word pairs** -- high-risk word pairs require explicit distinction guidance, and `FinalGUISpec.md` plus related UX docs must avoid informal synonyms when canonical terms are required.
- **Orchestrator contextual help** -- `Orchestrator` help remains concept-heavy; core concepts in `Seams`, `Progress`, and inspectors need clickable help affordances that route to canonical help entries when surface-local explanation is insufficient.
- **Tooltip and copy depth** -- help `/copy` may be `tooltip-oriented` for short labels and field helpers, but `tooltip-only` help is insufficient for dense rewrite concepts that need context help, examples, related concepts, or a canonical help entry.
- **Expert/ELI5 and chat-style copy** -- app-level Expert and `/ELI5` display is independent from `chat-style` simplification; simple help can change reading level, but it must not rename runtime truth or alter contract semantics.
- **First-class object help** -- as concepts become first-class `/objects`, stable `related-concept` links become part of the canonical help record rather than loose prose references.


- **Help Entry Architecture** -- the dedicated help-entry architecture with related-concept linking. Each help entry is keyed by canonical concern/state terms and can expose related concepts without renaming the underlying canon.
- **Project `activity_state`** -- the project-wide activity summary (`planning`, `running`, `waiting`, `blocked`, `cooling_down`, `ready`, `archived`) that answers what the project is doing now; `ready` is an open project with nothing running and nothing waiting on anyone.
- **Project `attention_state`** -- the project-wide urgency summary (`quiet`, `watch`, `needs_attention`, `urgent`) that answers how strongly the project should surface alerts, badges, and resurfacing reminders.
- **Blocked-owner taxonomy** -- the exactly eight kinds of owner that can have to act next, as `Plans/Orchestrator_Page.md` sets them: `Runtime`, `Package Overseer`, `Seam Overseer`, `Corroboration`, `Graph Patch`, `Recovery`, `User` and `External Resource`.
- **Escalation ladder** -- the deterministic progression from inline help to context help to canonical help entry to owner-targeted remediation to explicit human escalation.
- **Resurfacing / aging rules** -- the thresholds that age unresolved blockers, raise `attention_state`, and resurface the same help entry until the blocker is resolved, dismissed, or reassigned.

This section defines project `activity_state`, project `attention_state`, blocked-owner taxonomy, escalation ladder, and resurfacing/aging rules so the same vocabulary can be reused across Orchestrator, project inspectors, and help surfaces.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md

### Help-entry template and related-concept clusters


A dedicated help-entry template and related-concept linking cluster uses this canonical shape:

```text
Title
Canonical definition
When this appears
Affected execution context or surface
Recovery steps
Escalation path
Related concepts
Evidence / inspector links
```

Related-concept clusters group help entries by canonical concern/state families such as `auth`, `approval`, `route/open`, `runtime recovery`, and `projection health`. Each cluster keeps durable links between sibling help entries so inline help, context help, and full help views can pivot without inventing new terminology.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md

### Runtime operation vocabulary and copy boundaries

The `/glossary` owns reserved runtime and operation wording for the blind-spot family where terminology discipline, provenance, `/legal` hold, and bulk `/undo/cost` semantics can otherwise blur together across user-facing surfaces.

- `Review` must be qualified by surface and required action: Source Control `Review Mode`, Docker/Unraid `needs_review`, GitHub Actions environment reviewer approval, and Orchestrator human review or `/final` approval are not interchangeable labels.
- Requested-vs-effective `/copy` uses the exact labels `Requested`, `Effective`, and `Why different?` for the vs-effective explanation model. Surfaces must not use `Actual`, `Resolved`, `Current`, `Available`, or `Fallback` as synonyms for the same requested/effective concept.
- `Health` means system or `/runtime/connectivity` condition. `Capability` means what provider, runtime, permission, auth, and `/runtime/policy` allow. `Readiness` means whether the requested action can proceed now. `Validation` means the act of checking schema, prerequisites, evidence, or proof.
- `Retry`, `Resume`, `Recover`, and `Restore` are distinct recovery verbs. `Retry` repeats the resolved operation; `Resume` continues a blocked or paused episode after a prerequisite or approval clears; `Recover` follows a canonical remediation flow; `Restore` uses an explicit restore point or preserved state.
- `wake reason` is the user/help label for the canonical `wake_reason` scheduler field. `queue analysis` names the scheduler or queue-state interpretation that led to a wake, and `remediation lineage` names the durable chain of blocked outcome, allowed action, retry/resume, and evidence refs.
- Provenance, `/legal` hold, receipt retention, and bulk `/undo/cost` disclosure remain separate blockers or explanations and must not be collapsed into generic Health, Capability, Readiness, or Validation copy.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

## 4. Evidence
- **Evidence bundle** -- a structured record of commands/checks/artifacts that demonstrates a requirement is met.
- **Wrapper and alias evidence** -- `evidence.schema.json` stores `/fail` checks plus wrapper-normalization and alias-resolution evidence when command wrappers or compatibility aliases prove a canonical action mapping.
- **Spec-integrity evidence** -- `spec-integrity` failures are separate from runtime health: ghost command IDs, missing catalog rows, missing `runtime-artifact` schema family or storage registration, duplicated executor canon, missing advertised sections, and dead glossary references block reconciliation until core owners are mechanically consistent.
- **Interview artifact evidence** -- `Project_Output_Artifacts` / `Project_Output_Artifacts.md` aligns interview-emitted `glossary` artifacts with `evidence/<node_id>.json` and `node_id` evidence records instead of treating those artifact types as generic output.

ContractRef: SchemaID:evidence.schema.json

---

## 5. Secret handling


- **Secret** -- any credential/token or material that could authenticate/authorize.
- **Credential store** -- OS-backed keychain/credential manager; the only allowed persistence for secrets apart from the separately opted-in whole-server backup envelope (BRS-003, DL-2609).

ContractRef: Invariant:INV-002

---

## 6. Primitives

### DRYRules
The reuse-first methodology and tagging system (`DRY:WIDGET`, `DRY:DATA`, `DRY:FN`, `DRY:HELPER`) used to prevent code duplication. Canonical definition in `Plans/DRY_Rules.md`.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md

### PatchPipeline
The Git + PR workflow pipeline covering worktrees, branches, commits, push, and hosting operations. Local git operations are owned by `Plans/WorktreeGitImprovement.md`; hosting operations are owned by `Plans/GitHub_API_Auth_and_Flows.md`.

ContractRef: Primitive:PatchPipeline, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md

### SessionStore
The persistent storage boundary for sessions, runs, events, and artifacts. Implementation uses seglog (append-only event ledger), redb (durable KV state/projections), and Tantivy (full-text search). Secrets are forbidden.

`seglog` is the canonical event ledger. redb is not one authority class: registry-declared `canonical_non_rebuildable` families are canonical product state recovered from mandatory verified backup, `canonical_dual_homed` families reconcile through their registered peer, and only `derived_rebuildable` redb/index/checkpoint families are disposable projections. `/Tantivy` and search indexes remain derived, as do the Parquet analytics archive written at segment seal and the on-demand, read-only DuckDB views over it (SP-341). There is no always-on JSONL mirror (SP-339); JSONL is only a `pm export` format. redb is two files, canonical and derived families kept apart (SP-340). Amended 2026-10-31 (DL-270): SP-339 retires the JSONL mirror. Replay and `/rebuild` target a deterministic survivor/checkpoint boundary and may rebuild only from a materialized retained registered source; projection freshness notifications derive from committed state instead of ad-hoc polling.

Runtime persistence records distinguish `attempt_record`, `tier_runtime_record`, `blocked_projection`, and `usage_record`; storage-plan and storage-plan.md own the durable overlay shape while glossary terms name the records consistently.

Runtime state is not stored in plan-node shards or project-local JSON sidecars; mutable runtime truth routes to the registry-declared canonical or derived storage family rather than treating every redb value as `/redb/projections`.

ContractRef: Primitive:SessionStore, ContractName:Plans/storage-plan.md, PolicyRule:no_secrets_in_storage

### InstantGrep
The promoted feature name for transparent regex-grep acceleration. Instant Grep is not a second tool name and not a separate index family; it is the user-facing name for the sparse-n-gram SparseNgramIndex plus its `grep` and Search-panel integration.

ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/FinalGUISpec.md

### SparseNgramIndex
The per-project sparse-n-gram regex index that transparently accelerates `grep` and Search-panel regex queries. Build time extracts all sparse n-grams from normalized content; query time extracts only a minimal-covering set. Posting lists are Roaring Bitmaps keyed by xxh3 hashes; snapshots live in generation-numbered directories and publish via ArcSwap. The index narrows candidate files only; ripgrep verifies final correctness.

ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md

### DirtyLayer
The generation-aware in-memory map of dirty paths used by the SparseNgramIndex freshness model. PM-mediated writes update DirtyLayer synchronously before returning success. External file changes arrive via the file watcher. Dirty entries are always considered during verification, and generation-stamped clearing prevents long-running rebuilds from dropping new changes.

ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md

### SearchDomainSplit
SearchDomainSplit is the search-domain boundary for `grep-vs-keyword`: `grep` owns raw regex matching over file content, accelerated by SparseNgramIndex when possible. `codesearch` owns Tantivy and LSP-backed keyword, snippet, and symbol retrieval. File Manager search remains a local tree filter, and LSP symbol/reference surfaces keep their own semantics.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/FileManager.md, ContractName:Plans/LSPSupport.md

## References
- `Plans/Architecture_Invariants.md`
- `Plans/Contracts_V0.md`
- `Plans/Spec_Lock.json`

## Owner / Consumer Map

`Plans/Glossary.md` remains the owner doc for short canonical terminology, runtime/routing vocabulary, help-entry vocabulary, projection trust vocabulary, recovery/copy boundaries, evidence vocabulary, secret terminology, and primitive glossary definitions. It does not own EventRecord fields, storage mechanics, FileSafe restore algorithms, Worktree baseline effects, or Executor admission. Those remain owned respectively by `Plans/Contracts_V0.md` plus `Plans/event_record.schema.json`, `Plans/storage-plan.md`, `Plans/FileSafe.md`, `Plans/WorktreeGitImprovement.md`, and `Plans/Executor_Protocol.md`. Richer examples or workflow-specific copy may live in consumer docs, but consumers must preserve the canonical terms and negative constraints defined here.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### G-002 - Canonical Owner-Section Requirement

```yaml
plan_unit_id: G-002
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Glossary owner-section requirements preserve the product, runtime, storage, UI, and governance details required for this owner document in canonical live specification form.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: canonical_owner_section_requirement
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0002
preserved_exact_tokens:
- Canonical owner-section requirements
- product, runtime, storage, UI, and governance details
- owner document
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Glossary.md owns short canonical terminology and vocabulary for downstream plan documents.
owner_hints:
- Plans/Glossary.md
```

### G-003 - Glossary Authority Scope And Platform Naming

```yaml
plan_unit_id: G-003
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Glossary.md defines canonical terms to prevent drift and synonym creep, requires Puppet Master as the only correct platform name, allows legacy naming only as the unquoted older-name reference, and preserves help-entry/template governance setup.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: glossary_authority_scope_platform_naming
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0004
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0005
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0006
preserved_exact_tokens:
- PUPPET MASTER -- CANONICAL TERMINOLOGY
- Puppet Master
- legacy naming
- prevent drift and synonym creep
- Primitive:Glossary
- Invariant:INV-010
negative_constraints:
- Older platform naming may be referred to only as legacy naming and must not be quoted.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:Glossary'
- 'ContractRef: Invariant:INV-010'
```

### G-004 - Orchestrator Rewrite Terms

```yaml
plan_unit_id: G-004
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Orchestrator rewrite terminology defines execution unit context, concern records, trust/degraded states, inline/context/canonical help layers, and owner_node_id lineage with tier-rooted owner fields retained only as source-lineage aliases.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: orchestrator_rewrite_terms
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0008
preserved_exact_tokens:
- Execution Unit Context
- Concern Record
- Trust State
- Degraded State
- Inline Help
- Context Help
- Canonical Help Entry
- owner_node_id
negative_constraints:
- Older tier-rooted ownership field names are migration/source-lineage aliases only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/FinalGUISpec.md'
```

### G-005 - Runtime Help-entry Routing And Gap Governance

```yaml
plan_unit_id: G-005
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Runtime and routing help entries use help-entry records with canonical fields and route gap governance through live owner docs, aliases, exact gap items, and broken-anchor cleanup evidence rather than durable two-column glossary tables.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: runtime_help_entry_routing_gap_governance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0009
preserved_exact_tokens:
- help-entry
- canonical_name
- short_definition
- why_it_matters
- what_it_is_not
- common_related_states
- related_concepts
- surface_examples
- gap-001
- gap-008
- broken-anchor cleanup
negative_constraints:
- Avoid two-column Term | Definition tables for durable glossary ownership.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
split_recommendation_reason: Glossary-S0009 contains many runtime/routing term families split across G-005 through G-008.
```

### G-006 - Requested Effective Identity Persona And Provider Vocabulary

```yaml
plan_unit_id: G-006
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Runtime vocabulary uses requested/effective identity, protected core Persona, provider-layer, provider_unavailable, and raw-finding terms without creating duplicate runtime nouns, conflating provider-layer with runtime identity, or treating Document Writer as a protected Persona.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: requested_effective_identity_persona_provider_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0009
preserved_exact_tokens:
- requested_persona
- effective_persona
- Protected core Persona
- assistant
- general-purpose
- overseer
- provider-layer
- provider_unavailable
- raw-finding
- effective_model
- Document Writer
negative_constraints:
- Do not create duplicate top-level nouns such as chat_model; use owner-owned fields such as effective_model.
- Provider-layer terms must not be conflated with runtime identity terms.
- Document Writer is legacy/source-lineage wording, not a protected core Persona unless a later owner decision reopens it.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
```

### G-007 - Route Artifact Decomposition And Account-attempt Boundaries

```yaml
plan_unit_id: G-007
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Route, artifact, decomposition, storage, runtime artifact help, Orchestrator page help, final GUI route copy, assistant chat controls, and account-attempt terms preserve canonical identity, usage, ledger, receipt, retry/resume, and route_target boundaries.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: route_artifact_decomposition_account_attempt_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0009
preserved_exact_tokens:
- decomposition_context
- usage_event_ref
- /Ledger
- cost_usage
- route_target
- resume_url
- /retry
- /account/attempt
- task_id
- attempt_id
negative_constraints:
- decomposition_context must not override canonical node, package, seam, lane, worktree, or attempt identity.
- resume_url is not a stronger ad hoc primitive than route_target.
- Assistant chat surfaces must not invent thread-local resume paths.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
```

### G-008 - Tier Compatibility Widget Hostability And Projection-era Migration

```yaml
plan_unit_id: G-008
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Tier-shaped, widget-hostability, projection-era event, route payload, evidence wrapper alias, Crosswalk drift, blocked sequence, attempt attribution, Projects registry, and assistant-chat compatibility terms are migration/source-lineage vocabulary that must not revive stale tier-era, widget-era, standalone, page:string, or six-tab models that omit Plan Compile.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: tier_compatibility_widget_hostability_projection_migration
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0009
preserved_exact_tokens:
- Tier-shaped compatibility
- widget-hostability
- widget-layout
- TierChanged
- IterationStart
- TierTree
- route payload vocabulary
- /wrapper/alias
- Crosswalk Orchestrator primitive drift
- Blocked sequence runtime identity
- Attempt attribution migration
- projects:v1
negative_constraints:
- Do not revive stale tier-era execution terms, widget-era non-Progress Orchestrator assumptions, standalone-surface page models, non-canonical persona fields, or tier_type as a core node UI field.
- widget-hostability and widget-layout are compatibility-only vocabulary for non-Progress Orchestrator surfaces.
- Crosswalk Orchestrator primitive text must not keep stale six-tab or Tiers wording that conflicts with the seven-tab rewrite model.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
```

### G-009 - Shell And Workspace Surface Vocabulary

```yaml
plan_unit_id: G-009
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Shell and workspace terms define Source Control as Git-first repo/worktree state, GitHub Actions as hosted workflow/admin/runtime state, and Docker Manager as container/runtime operations attention state.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: shell_workspace_surface_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0010
preserved_exact_tokens:
- Source Control
- GitHub Actions
- Docker Manager
- local SCM state
- workflow runs
- repository Actions settings
- unhealthy containers
negative_constraints:
- GitHub Actions is separate from Source Control.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/FinalGUISpec.md'
```

### G-010 - Terminal Runtime Vocabulary

```yaml
plan_unit_id: G-010
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Terminal runtime terms distinguish Terminal Tab, a panel tab of kind terminal that holds exactly one terminal session for its whole life (G-030, SMPFS-180), from Terminal Session, terminal_session_id, Dev Session, and dev_session_id, so the visible tab and runtime PTY continuity stay separate. Terminal Section and Terminal Pane are retired words (DL-181), kept only for lineage and for the records that are read-only migration inputs.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: [DL-181]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- Terminal Section and Terminal Pane appear only as retired words; a Terminal Tab holds one session and has no splits inside it.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: terminal_runtime_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0011
preserved_exact_tokens:
- Terminal Section
- Terminal Tab
- Terminal Pane
- Terminal Session
- terminal_session_id
- Dev Session
- dev_session_id
negative_constraints:
- Dev Session must not replace terminal_session_id when exact shell reuse matters.
- Do not use Terminal Section or Terminal Pane for current product behaviour.
compatibility_only_notes:
- Terminal Section and Terminal Pane remain readable in the old terminal records, which are read-only migration inputs (SP-332).
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-181): Terminal Tab is now a panel tab of kind terminal holding one session; Terminal Section and Terminal Pane are retired words.'
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
```

### G-011 - Provider Entry Projection Policy And Usage Pressure Vocabulary

```yaml
plan_unit_id: G-011
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Provider and account terms distinguish provider_entry_id, internal projection policy fields, per-account CODEX_HOME sandboxing, and usage-pressure state from generic platform fields, health state, and final resolution outcome.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A projection policy field stays internal to the provider registry and scheduler by default and is shown only where an owner doc proves audit visibility."
- "A usage-pressure state is shown distinctly from general health state and from the final resolution outcome."
- "Provider and account terms keep provider_entry_id, the projection policy fields, per-account CODEX_HOME sandboxing and usage-pressure apart from generic platform fields."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: provider_entry_projection_policy_usage_pressure_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0012
preserved_exact_tokens:
- provider_entry_id
- conflict_policy
- drift_detection
- overlay_policy
- share_classes[]
- deny_classes[]
- projection_mode
- selectable_unit
- root_path
- per-account CODEX_HOME
- Usage-pressure state
negative_constraints:
- Projection policy fields stay internal/provider-registry/scheduler-only by default unless an owner doc proves audit visibility.
- Usage-pressure state is distinct from general health state and final resolution outcome.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
```

### G-012 - Projection Freshness Health And Trust Axes

```yaml
plan_unit_id: G-012
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Projection freshness is closed to current, refreshing, and stale; projection health is closed to healthy, degraded, and unavailable; blocked remains write/admission posture and unknown remains unresolved evidence, while action gating keeps freshness, health, write availability, dismissal, and mutation authority distinct.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- Fresh, warm, and expired are not emitted as projection_freshness values; blocked and unknown are not emitted as projection_health values.
- A survivor-current projection may remain degraded after canonical loss, and owner policy blocks rather than guessing when health or loss extent is unknown.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: projection_freshness_health_trust_axes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0013
preserved_exact_tokens:
- current | refreshing | stale
- healthy | degraded | unavailable
- writable
- pending_write
- blocked
- read_only
- ProjectionHealth
- projection_freshness
- projection_health
- trust_tier
- dismissed
negative_constraints:
- Do not flatten freshness, health, and write availability into one generic offline badge.
- dismissed is presentation state, not semantic resolution.
- Retire trust_tier from action-gating terminology.
compatibility_only_notes:
- fresh, warm, and expired are retired freshness aliases; blocked and unknown are retired competing health aliases.
stale_retired_dispositions:
- The duplicate fresh, warm, stale, expired and healthy, degraded, blocked, unknown vocabulary is retired in favor of the storage-owned closed axes.
owner_boundary_notes:
- Plans/storage-plan.md owns projection_freshness and projection_health state semantics; Glossary owns their short canonical definitions.
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md'
```

### G-013 - Help Architecture Linking And Copy-depth Vocabulary

```yaml
plan_unit_id: G-013
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Help architecture terms define exact-record links, three-depth help, help-system ownership, concept inventory, widget help ownership, deep-object help-linking, gap supersession, stability sweeps, high-risk word pairs, Orchestrator contextual help, tooltip depth, Expert/ELI5 copy, and first-class object related-concept records without changing underlying semantics.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: help_architecture_linking_copy_depth_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0014
preserved_exact_tokens:
- History/Ledger help links
- Three-depth help contract
- inline help
- context help
- canonical help entry
- help-system
- help-linking
- supersedes_prior
- tooltip-oriented
- Expert
- /ELI5
- related-concept
negative_constraints:
- Contextual help may simplify wording, but it must not mutate underlying semantics.
- Simple help can change reading level, but it must not rename runtime truth or alter contract semantics.
- tooltip-only help is insufficient for dense rewrite concepts.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md'
split_recommendation_reason: Glossary-S0014 contains help architecture and project-status term families split across G-013 and G-014.
```

### G-014 - Project Status Blocked Owner Escalation And Resurfacing Vocabulary

```yaml
plan_unit_id: G-014
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Project status terms define activity_state, attention_state, blocked-owner taxonomy, escalation ladder, and resurfacing/aging rules so Orchestrator, project inspectors, and help surfaces share blocker and project-state vocabulary.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Project status terms define activity_state, attention_state, a blocked-owner taxonomy, an escalation ladder and resurfacing/aging rules for project blockers."
- "Orchestrator, a project inspector and a help surface show the same project state and blocker names rather than a different vocabulary per surface."
- "For an open Project with nothing running and nothing waiting on anyone, the shared activity vocabulary reports ready. Its separate attention state expresses urgency."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: project_status_blocked_owner_escalation_resurfacing_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0014
preserved_exact_tokens:
- activity_state
- planning
- running
- waiting
- blocked
- cooling_down
- ready
- archived
- attention_state
- quiet
- watch
- needs_attention
- urgent
- Blocked-owner taxonomy
- Runtime
- Package Overseer
- Seam Overseer
- Corroboration
- Graph Patch
- Recovery
- User
- External Resource
- Escalation ladder
- Resurfacing / aging rules
negative_constraints: []
compatibility_only_notes:
- "The five owner classes this section named before, runtime_owner, approval_owner, account_owner, route_owner and policy_owner, are retired since 2026-12-22: the Orchestrator page, the GUI specification and the Usage specification say exactly eight kinds."
- "The project summary words idle, active, background_active, historical_only, none, advisory and attention_required, and blocked used as an urgency word, are retired since 2026-12-01 (CEN3, DL-2610); project activity and urgency use the doing-words this section defines, and the retired token lists in F3-123, SP-045 and DPP-015 need their owners' migration notes."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md'
```

### G-015 - Help-entry Template And Related Concept Clusters

```yaml
plan_unit_id: G-015
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: >-
  Help-entry template and related-concept cluster terms preserve canonical help shape, recovery/escalation/evidence fields, and concern/state cluster families such as auth, approval, route/open, runtime recovery, and projection health.
  Six more clusters come from DL-025: Feature Seam, Work Package, Weak Integration and Seam Complete; Promotion,
  Revoked and Reopened; Corroboration, Concern and Review; Graph Patch, Generation Updated and Historical Path;
  Lane, Worktree, Cleanup Eligible and Archived/Removed; Requested, Effective and Skipped/Clamped.
  A cluster is joined when every entry can be reached from every other one by the links inside the cluster. A chain
  is enough. Archived/Removed and Skipped/Clamped are one entry each. Such an entry explains both words and makes no single state of them (M-077).
  /Removed and /Clamped are aliases only where an entry says so.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: [DL-025]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- "Feature Seam, Work Package, Weak Integration and Seam Complete link to and fro as a chain: from each of them a person reaches the other three. Wrong: Seam Complete links to none of them, so nobody gets back from it."
- "Archived/Removed is one entry in the cluster of Lane and says what each word means. Wrong: two entries, or Removed as another word for Archived."
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: help_entry_template_related_concept_clusters
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0015
preserved_exact_tokens:
- Title
- Canonical definition
- When this appears
- Affected execution context or surface
- Recovery steps
- Escalation path
- Related concepts
- Evidence / inspector links
- auth
- approval
- route/open
- runtime recovery
- projection health
- Feature Seam
- Weak Integration
- Historical Path
- Cleanup Eligible
- Archived/Removed
- Skipped/Clamped
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md'
```

### G-016 - Runtime Operation Vocabulary And Copy Boundaries

```yaml
plan_unit_id: G-016
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Runtime operation vocabulary reserves copy for Review, Requested, Effective, Why different?, Health, Capability, Readiness, Validation, Retry, Resume, Recover, Restore, wake reason, queue analysis, and remediation lineage while keeping provenance, legal hold, receipt retention, and bulk undo/cost disclosure separate.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: runtime_operation_vocabulary_copy_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0016
preserved_exact_tokens:
- Review
- Requested
- Effective
- Why different?
- Health
- Capability
- Readiness
- Validation
- Retry
- Resume
- Recover
- Restore
- wake_reason
- queue analysis
- remediation lineage
- /legal
- /undo/cost
negative_constraints:
- Surfaces must not use Actual, Resolved, Current, Available, or Fallback as synonyms for Requested/Effective concepts.
- Provenance, legal hold, receipt retention, and bulk undo/cost disclosure must not collapse into generic Health, Capability, Readiness, or Validation copy.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md'
```

### G-017 - Evidence And Spec-integrity Vocabulary

```yaml
plan_unit_id: G-017
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Evidence vocabulary distinguishes evidence bundles, wrapper/alias evidence, spec-integrity evidence, and interview artifact evidence so command proof, alias normalization, ghost IDs, missing schema/sections, dead references, and node evidence stay machine-consistent.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: evidence_spec_integrity_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0017
preserved_exact_tokens:
- Evidence bundle
- Wrapper and alias evidence
- evidence.schema.json
- /fail
- wrapper-normalization
- alias-resolution
- spec-integrity
- Interview artifact evidence
- Project_Output_Artifacts
- node_id
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json'
```

### G-018 - Secret Handling Vocabulary

```yaml
plan_unit_id: G-018
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Secret handling vocabulary defines Secret and Credential store and keeps OS-backed credential storage as the only allowed persistence for secrets, apart from the separately opted-in whole-server backup envelope BRS-003 defines.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "After a GitHub credential is used, seglog, redb, Tantivy and logs hold no raw token or device code. A persisted credential_ref points to the entry that authorizes the account."
- "Replacing a connection’s container preserves the refreshable state of its owning Server or Environment profile. Two refresh writes for that same profile are serialized."
- "An ordinary whole-server backup omits secret bytes. A separately authorized portable-secret backup can carry a selected portable secret in the separate encrypted and authenticated envelope."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: secret_handling_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0018
preserved_exact_tokens:
- Secret
- Credential store
- OS-backed keychain/credential manager
- only allowed persistence for secrets
negative_constraints:
- OS-backed credential store is the only allowed persistence for secrets, apart from the separately opted-in whole-server backup envelope BRS-003 defines.
compatibility_only_notes:
- "The token only allowed persistence for secrets is retired lineage since 2026-12-01 (CEN2, DL-2609); the credential store remains the only ordinary persistence and the one exception is BRS-003. The token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Invariant:INV-002'
```

### G-019 - DRYRules Primitive

```yaml
plan_unit_id: G-019
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: DRYRules primitive vocabulary defines reuse-first methodology and DRY tags for widget, data, function, and helper reuse under DRY_Rules ownership.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: dryrules_primitive
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0020
preserved_exact_tokens:
- DRYRules
- DRY:WIDGET
- DRY:DATA
- DRY:FN
- DRY:HELPER
- Plans/DRY_Rules.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
```

### G-020 - PatchPipeline Primitive

```yaml
plan_unit_id: G-020
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: PatchPipeline primitive vocabulary defines the Git and PR workflow pipeline and preserves local git ownership under WorktreeGitImprovement and hosting ownership under GitHub_API_Auth_and_Flows.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: patchpipeline_primitive
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0021
preserved_exact_tokens:
- PatchPipeline
- Git + PR workflow pipeline
- worktrees
- branches
- commits
- push
- hosting operations
- local git operations
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- WorktreeGitImprovement owns local git operations; GitHub_API_Auth_and_Flows owns hosting operations.
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:PatchPipeline, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md'
```

### G-021 - SessionStore Primitive And Runtime Persistence Boundary

```yaml
plan_unit_id: G-021
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: SessionStore vocabulary distinguishes the canonical seglog event ledger, canonical_non_rebuildable and canonical_dual_homed redb state, derived_rebuildable redb/index/checkpoint families, and derived Tantivy/Parquet/search state (SP-341; no always-on JSONL mirror, SP-339); replay rebuilds only declared derived families from materialized retained sources and never reconstructs missing canonical state as success.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- Every redb family is interpreted through its machine-readable recovery authority rather than assumed to be a projection.
- A rebuild may recover only derived state with a materialized retained registered source and cannot recreate missing canonical receipts or product state.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: sessionstore_runtime_persistence_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0022
preserved_exact_tokens:
- SessionStore
- seglog
- redb
- Tantivy
- canonical_non_rebuildable
- canonical_dual_homed
- derived_rebuildable
- target_seq
- freshness notifications
- attempt_record
- tier_runtime_record
- blocked_projection
- usage_record
- /redb/projections
negative_constraints:
- Secrets are forbidden in persistent storage.
- Runtime state is not stored in plan-node shards or project-local JSON sidecars.
- Do not describe all redb state as disposable or rebuildable.
- Do not infer successful canonical recovery from a rebuilt projection.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:SessionStore, ContractName:Plans/storage-plan.md, PolicyRule:no_secrets_in_storage'
```

### G-022 - InstantGrep User-facing Name

```yaml
plan_unit_id: G-022
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: InstantGrep primitive vocabulary defines the promoted user-facing name for transparent regex-grep acceleration over SparseNgramIndex plus grep and Search-panel integration.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: instantgrep_user_facing_name
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0023
preserved_exact_tokens:
- InstantGrep
- Instant Grep
- SparseNgramIndex
- grep
- Search-panel integration
negative_constraints:
- Instant Grep is not a second tool name and not a separate index family.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/FinalGUISpec.md'
```

### G-023 - SparseNgramIndex Query And Storage Semantics

```yaml
plan_unit_id: G-023
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: SparseNgramIndex vocabulary defines sparse n-gram regex acceleration, build/query extraction, Roaring Bitmap postings keyed by xxh3, generation-numbered snapshots, ArcSwap publish, and ripgrep final verification.
gui_related: true
gui_classification_reason: This unit defines user-visible terminology, copy, help, surface, or UI routing vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "SparseNgramIndex publishes its snapshots as generation-numbered snapshots through ArcSwap."
- "The index postings are Roaring Bitmaps keyed by xxh3."
- "The index narrows candidate files only; ripgrep verifies the final correctness of a result."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: sparse_ngram_index_query_storage_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0024
preserved_exact_tokens:
- SparseNgramIndex
- sparse n-grams
- Roaring Bitmaps
- xxh3
- generation-numbered directories
- ArcSwap
- ripgrep
negative_constraints:
- The index narrows candidate files only; ripgrep verifies final correctness.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md'
```

### G-024 - DirtyLayer Freshness Model

```yaml
plan_unit_id: G-024
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: DirtyLayer vocabulary defines generation-aware dirty path tracking, synchronous PM-mediated write updates, external file watcher updates, verification inclusion, and generation-stamped clearing for SparseNgramIndex freshness.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A dirty path is recorded both when a PM-mediated write updates a file synchronously and when the external file watcher reports a change."
- "Dirty path clearing carries a generation stamp, so a cleared path is attributed to the generation that cleared it."
- "Dirty path tracking is generation-aware, and the tracked dirty paths are included in verification."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: dirtylayer_freshness_model
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0025
preserved_exact_tokens:
- DirtyLayer
- generation-aware
- dirty paths
- PM-mediated writes
- file watcher
- generation-stamped clearing
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: Primitive:SparseNgramIndex, ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md'
```

### G-025 - SearchDomainSplit Boundary

```yaml
plan_unit_id: G-025
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: SearchDomainSplit vocabulary defines grep-vs-keyword ownership where grep owns raw regex over file content, codesearch owns Tantivy/LSP keyword/snippet/symbol retrieval, File Manager search remains tree filtering, and LSP symbol/reference surfaces keep their own semantics.
gui_related: false
gui_classification_reason: This unit defines canonical terminology, runtime/storage/search/evidence/security semantics, or owner boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad G-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: glossary_drift
reasoning_tier: standard
context_scope: glossary_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: search_domain_split_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0026
preserved_exact_tokens:
- SearchDomainSplit
- grep-vs-keyword
- grep
- codesearch
- Tantivy
- LSP-backed keyword
- File Manager search
- LSP symbol/reference
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Glossary.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/FileManager.md, ContractName:Plans/LSPSupport.md'
```

### G-001 - Glossary Retired Source-Preserving Bridge

```yaml
plan_unit_id: G-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: G-001 is retained only as migration-lineage compatibility disposition for the retired Glossary source-preserving bridge. Product coverage has been atomized into G-002 through G-025 or structurally dispositioned, and G-001 must not re-own Glossary product spans or use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: This retired bridge records migration lineage only; the old bridge span mentions GUI/help tokens, but product GUI coverage is owned by fine-grained Glossary PlanUnits.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- G-001 no longer uses source_preserving_planunit compile mode.
- G-002 through G-025 own product coverage for atomized Glossary spans.
- Glossary-S0001, S0003, S0007, S0019, S0027, S0028, S0029, and S0031 are explicit structural dispositions.
- G-001 maps only to retired bridge lineage Glossary-S0030.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Glossary-S0030
preserved_exact_tokens:
- G-001
- Glossary-S0030
- source_preserving_planunit
- source_preserving_bridge_retired
- Glossary (Canonical)
- g-001-glossary-canonical-source-preserving-planunit
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
negative_constraints:
- G-001 must not re-own Glossary-S0001 through Glossary-S0029 product coverage.
- G-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this retired bridge.
compatibility_only_notes:
- G-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former G-001 residual source-preserving bridge is retired by Phase 2B batch 079.
owner_boundary_notes:
- G-002 through G-025 own atomized Glossary body coverage.
- Glossary-S0030 is migration-lineage coverage only after bridge retirement.
owner_hints:
- Plans/Glossary.md
```

## Migration Coverage

Original hash: `9c5a6506e244d091954f576977d8078604cedcd5402dd92a0a17f107acb49bd3`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batch 078 atomized `Glossary-S0002`, `Glossary-S0004` through `Glossary-S0018`, and `Glossary-S0020` through `Glossary-S0026` into `G-002` through `G-025`, with dense runtime/routing and help spans split where safe. `Glossary-S0001`, `Glossary-S0003`, `Glossary-S0007`, `Glossary-S0019`, `Glossary-S0027`, `Glossary-S0028`, and `Glossary-S0029` are structural or reference dispositions. Phase 2B batch 079 retired `G-001` as migration-lineage compatibility coverage for `Glossary-S0030` and structurally dispositioned `Glossary-S0031`; `Glossary.md` has no residual source-preserving product coverage. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### G-026 - Teach Help Glossary Content Pack

```yaml
plan_unit_id: G-026
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: Teach-specific Help/Glossary content includes canonical entries for Teach, Teacher, taught memory,
  memory scope, user-locked record, Sources used / PM context, guided GUI step, safe guided action, mutation confirmation,
  Teach model default/setting, Teacher handoff, missing PM coverage, Help icon, and summon phrases. Teach uses inline,
  context, and canonical help depths; Teacher resolves Help/Glossary content through current surface context, canonical
  owner entries, related-concept clusters, source confidence/currentness, and missing-coverage disclosure. Entries
  preserve owner refs, approved microcopy examples, context-help surface coverage, and auditable coverage matrix.
gui_related: true
gui_classification_reason: Help and Glossary entries are user-visible help content and context-help surfaces.
depends_on:
- PP-056
unblocks:
- ATS-014
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "The Teach Help pack covers Teach, Teacher, taught memory, memory scope, user-locked record, Sources used / PM context, guided GUI step, safe guided action, mutation confirmation, Teach model default/setting, Teacher handoff, missing PM coverage, Help icon and summon phrases."
- "When Teacher lacks a current help entry for the surface, it discloses the missing coverage. Ordinary task evidence may be cited, while saved-note inclusion produces no memory-use citation or receipt."
- "Teach does not store a captured standing instruction before confirmation. A later Teach run leaves a retained user-locked correction intact without explicit user action."
- "In a Teach interaction with no approval for an external or cross-Project read, Teacher does not read that source."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: teach_help_content_gap
reasoning_tier: high
context_scope: teach_help_glossary
implementation_surfaces:
- Plans/Glossary.md
- future Help surfaces
- future context help
node_compile_hint:
  mode: teach_help_glossary_content
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0111
- pldg-20260626-001-feature-name:atom-0112
- pldg-20260626-001-feature-name:atom-0113
- pldg-20260626-001-feature-name:atom-0114
- pldg-20260626-001-feature-name:atom-0115
- pldg-20260626-001-feature-name:atom-0116
- pldg-20260626-001-feature-name:atom-0117
- pldg-20260626-001-feature-name:atom-0118
- pldg-20260626-001-feature-name:atom-0119
- pldg-20260626-001-feature-name:atom-0120
- pldg-20260626-001-feature-name:atom-0121
- pldg-20260626-001-feature-name:atom-0122
- pldg-20260626-001-feature-name:atom-0123
- pldg-20260626-001-feature-name:atom-0124
- pldg-20260626-001-feature-name:atom-0125
- pldg-20260626-001-feature-name:atom-0126
- pldg-20260626-001-feature-name:atom-0127
- pldg-20260626-001-feature-name:atom-0128
- pldg-20260626-001-feature-name:atom-0129
- pldg-20260626-001-feature-name:atom-0130
- pldg-20260626-001-feature-name:atom-0131
- pldg-20260626-001-feature-name:atom-0132
- pldg-20260626-001-feature-name:atom-0133
- chat:teach-help-glossary-rest-request
- Plans/Glossary.md
- Plans/FinalGUISpec.md
- Plans/Glossary.md#Help-entry-template-and-related-concept-clusters
- Plans/assistant-chat-design.md#6-Teach
- Plans/assistant-chat-design.md
- chat:teach-gap-fill-correction
- q-0027
- dec-0022
- q-0028
- chat:teach-bundle-accepted-pmconcept-reference
- "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
source_atom_ids:
- atom-0111
- atom-0112
- atom-0113
- atom-0114
- atom-0115
- atom-0116
- atom-0117
- atom-0118
- atom-0119
- atom-0120
- atom-0121
- atom-0122
- atom-0123
- atom-0124
- atom-0125
- atom-0126
- atom-0127
- atom-0128
- atom-0129
- atom-0130
- atom-0131
- atom-0132
- atom-0133
decision_refs:
- dec-0022
- dec-0023
- dec-0024
correction_refs:
- corr-0003
preserved_exact_tokens:
- Help/Glossary
- Inline Help
- Context Help
- Canonical Help Entry
- Three-depth help contract
- help-entry
- Glossary.md
- Title
- Canonical definition
- Related concepts
- Teach
- Teacher
- taught memory
- memory scope
- user-locked
- Sources used
- guided GUI step
- mutation confirmation
- missing PM coverage
- canonical_name
- short_definition
- when_this_appears
- affected_surface_or_context
- teacher_explanation
- steps_teacher_can_show
- safe_actions
- mutation_requires_confirmation
- related_concepts
- source_owner_refs
- inline help
- context help
- canonical help entry
- tooltip
- popover
- card
- full durable help page
- current surface/control route
- Teach-specific help entry
- Glossary canonical definition
- owner Plans/PlanUnits
- command/settings/capability records
- scoped taught memory
- missing-help coverage callout
- auditable
- every Teach entrypoint
- guided action family
- model setting
- source disclosure state
- missing-coverage state
- no-help-needed disposition
- authored from canonical owner sources
- not hand-copied into UI strings
- owner docs
- PlanUnits
- GUI labels/tooltips
- canonical terms
- related-concept links
- acceptance tests
- Teach help entries exist
- related-concept links resolve
- inline/context/full help
- Teacher cites
- missing-help callouts
- source-owner refs
- does not rename canonical terms
- I accept it
- i dont think we finished speccing it out right?
- You just recorded the gap.
- We need to fill it right?
- recorded the gap
- fill it
- Assistant Chat
- /teach
- help icon
- not ordinary chat
- not silent automation
- not automatic memory persistence
- Persona
- low-end/fast default model
- effective model
- PM sources
- current context
- highlight
- open
- route UI surfaces
- durable
- user-approved
- current thread
- current project
- feature area
- scope selector
- edit/delete
- one-off Teacher instruction
- user-locked record
- must not silently overwrite
- rejects an update
- resolves a conflict
- pins a correction
- unlock/edit flow
- conflict display
- PM context
- current surface/control
- current thread/project
- help/glossary entry
- Plans/PlanUnits
- provider/model/account state
- runtime artifact
- stale
- missing
- disabled
- permission-required
- focus or open
- anchored caption
- Back
- Next
- Stop
- Let me try
- Do it
- do not cover the target
- return to the chat transcript
- safe guided action
- opening a route
- focusing a panel
- scrolling
- highlighting
- previewing
- explicit confirmation
- action name
- affected object
- risk
- rollback/undo
- Cancel
- low-end model
- low-end/fast model
- Auto/fast default
- selected override
- requested model
- provider availability
- fallback reason
- Reset to Auto
- Teacher persona details
- Teacher handoff
- non-teaching assistance
- implementation work
- high-capability reasoning
- external search
- another persona/tool path
- required help entry
- owner source
- capability record
- route/control record
- permission
- teach me
- show me how
- help me understand this
- new Assistant Chat thread
- Teacher mode
- current surface/control context
- Teacher badge
- context chip
- model chip
- continue with Teacher
- Assistant Chat thread header
- Teacher activity cards
- PM context panel
- guided overlay captions
- Teach memory capture prompts
- Settings > model row
- command palette `/teach` result
- Help/Glossary pages
- current-context example
- 'Teach: learn PM with sourced, step-by-step help'
- Teacher is using PM context from this screen
- Saved only if you approve
- 'Missing PM coverage: Teacher cannot verify this yet'
- 'Safe guided action: highlight or open only'
- Mutation requires confirmation
- owner sources
- Assistant Chat design
- Personas
- Models
- Final GUI Spec
- UI Command Catalog
- Permissions
- Prompt Pipeline
- Tools
- Runtime Artifacts
- Glossary
- coverage matrix
- one row per Teach entry
- canonical help page
- Teacher citation
- owner source refs
- related concepts
- GUI surface(s)
- missing-state behavior
- no-help-needed
negative_constraints:
  - "Do not assume the generic Help/Glossary architecture already contains Teach-specific content."
  - "Do not let Teacher rely on glossary architecture without checking whether a concrete help entry exists."
  - "Do not leave Teach-specific help entries implicit in Persona prose only."
  - "Do not make every Teacher answer invent local definitions instead of resolving canonical help entries."
  - "Do not use a two-column term table as the durable Teach help-entry format."
  - "Do not store Teach help examples without source owner refs or related-concept links."
  - "Do not make tooltip-only help sufficient for Teach concepts that require examples or related concepts."
  - "Do not let Teacher simplify wording by renaming runtime truth or canonical terms."
  - "Do not let Teacher silently skip missing help entries."
  - "Do not search/read external or cross-project sources unless the user explicitly approves that route."
  - "Do not use taught memory outside its scope."
  - "Do not let Teach ship with untracked missing help entries."
  - "Do not treat generic Glossary architecture as coverage for concrete Teach user flows."
  - "Do not fork Teach help copy into disconnected UI strings."
  - "Do not let short-copy variants drift from canonical terms or related concepts."
  - "Do not mark Help/Glossary support complete without concrete Teach help-entry coverage tests."
  - "Do not allow Teacher to cite missing or broken help-entry links as valid sources."
  - "Do not treat q-0027 acceptance as complete filled Teach help content."
  - "Do not call Teach Help/Glossary implementation-ready without concrete entries, surfaces, examples, and tests."
  - "Do not describe Teach as a standalone automation runner."
  - "Do not imply every Teacher interaction becomes durable taught memory."
  - "Do not hide the distinction between learning/help and mutating PM state."
  - "Do not present Teacher as a separate feature detached from Teach."
  - "Teacher must not invent PM authority or task evidence. Ordinary non-memory task citations and missing-coverage disclosure remain; saved-note sources and per-run context inclusion stay internal without a source inspector or memory-use receipt."
  - "Do not allow Teacher to perform unsafe mutations as teaching gestures."
  - "Do not persist Teach conversation content as memory without confirmation."
  - "Do not use taught memory outside its approved scope."
  - "Do not bury edit/delete controls away from the memory explanation."
  - "Do not let later Teach runs overwrite locked corrections without explicit user action."
  - "Do not cite a locked record without showing its scope/source when relevant."
  - "Do not let Teacher present PM facts as unsourced hidden prompt lore."
  - "Do not collapse stale, missing, disabled, and permission-required states into generic uncertainty."
  - "Do not cite unavailable PlanUnits before a future compile creates them."
  - "Do not use raw cursor/click automation as the teaching UI."
  - "Do not let the caption obscure the control being taught."
  - "Do not make the overlay the only accessible explanation path."
  - "Do not let `Do it` execute mutations without a confirmation step."
  - "Do not make confirmation copy vague about the affected object."
  - "Do not default a destructive confirmation to proceed."
  - "Do not hide fallback from requested model to effective model."
  - "Do not make Teach model configuration raw-file only."
  - "Do not reuse a broad automation model setting when a scoped Teach/Teacher setting is intended."
  - "Do not let Teacher guess through missing PM coverage."
  - "Do not silently change persona/model/tool path without disclosure."
  - "Do not treat handoff as failure when it is the correct safer route."
  - "Do not silently switch an existing assistant conversation into Teacher mode."
  - "Do not launch Teacher without preserving current surface/control context when available."
  - "Do not require users to know slash commands before discovering Teach."
  - "Do not fork labels between surfaces."
  - "Do not make context help available only from the full Help page."
  - "Do not include generic examples when current surface context is available."
  - "Do not let microcopy examples become disconnected product truth."
  - "Do not use cheerful copy to soften missing coverage, unsafe mutation, or persistence warnings."
  - "Do not rename canonical terms in short-copy variants."
  - "Do not author Teach help as disconnected prose without owner refs."
  - "Do not cite future PlanUnits before compile creates them."
  - "Do not duplicate conflicting definitions across owners."
  - "Do not rely on a freeform list with no coverage matrix."
  - "Do not mark MVP complete with missing required Teach help rows."
  - "Do not accept no-help-needed dispositions without owner evidence."
owner_hints:
- Plans/Glossary.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Personas.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Prompt_Pipeline.md
- Plans/Tools.md
- Plans/UI_Command_Catalog.md
- Plans/Automated_Testing_System.md
- Plans/Plan_Document_System.md
- Plans/Models_System.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Permissions_System.md
- Plans/Commands_System.md
```

### G-027 - Case L Durable State Event And Recovery Vocabulary

```yaml
plan_unit_id: G-027
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  Canonical Case L vocabulary distinguishes application and project EventRecord scope, global event and scoped idempotency identity, projector_replay_only and dedupe_unavailable, canonical non-rebuildable versus derived rebuildable state, safe points, Assistant Chat restore points, storage backups, migration journals, exact-replace restore, durable atomic replace, snapshot custody, recovery and legal holds, exact Worktree baseline targets, truthful restore aftermath, and the closed projection freshness and health axes.

  Application Goal, Crew, Assistant Plan/schedule and chat recovery use their deliberately selected scope-aware record/source/hash editions; original Project bytes remain exact. App restore points share the counterpart Server-wide 2,048 limit and the same retention/hold rules. Moving a chat preserves immutable source scope and uses explicit linked destination records or a separately admitted owner rebind; a conversation branch is not conversion or file restoration.
gui_related: true
gui_classification_reason: This unit standardizes user-visible and implementer-facing recovery, trust, scope, and storage terms consumed by GUI and non-GUI surfaces.
split_recommended: false
depends_on: [SP-235, SP-241, SP-242, CV-317, F2-200, EP-072, W-063, G-012, G-021]
unblocks: []
acceptance_criteria:
- Application scope requires null project_id and app partition; project scope requires a non-empty project_id and reversible project partition.
- Event and idempotency identity lifetimes, replay-only side-effect limits, and dedupe_unavailable no-append behavior match the Contracts and storage owners.
- Canonical non-rebuildable state is never called a disposable projection, and derived rebuildable state requires a retained registered source.
- Safe points, restore points, storage backups, and migration journals retain different scope, custody, and mutation semantics.
- Exact-replace, durable atomic replace, snapshot custody, recovery anchors, legal holds, and Worktree baseline targets resolve to their owner contracts without local algorithm invention.
- projection_freshness uses current, refreshing, and stale; projection_health uses healthy, degraded, and unavailable; blocked and unknown retain their separate owner meanings.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, runtime implementation, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- targeted Case L terminology and ContractRef checks
risk_class: case_l_durable_state_vocabulary_drift
reasoning_tier: high
context_scope: case_l_durable_state_glossary
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: case_l_durable_state_event_recovery_vocabulary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Case-L:L-003
- Case-L:L-004
- Case-L:L-010
- Case-L:L-027
- Case-L:L-029
- Case-L:EVT-01..EVT-07
- Case-L:PD-RSP-01..PD-RSP-09
preserved_exact_tokens:
- application
- project
- scope_kind
- scope_partition
- EventRecord
- event_id
- idempotency_key
- projector_replay_only
- dedupe_unavailable
- canonical_non_rebuildable
- derived_rebuildable
- safe point
- restore point
- exact-replace
- durable atomic replace
- snapshot custody
- recovery anchor
- legal hold
- restore_recovery_required
- recovery_unavailable
- historical_commit
- worktree_head
- current | refreshing | stale
- healthy | degraded | unavailable
negative_constraints:
- Do not invent a fake project identity or treat application and project scope as interchangeable.
- Do not call every redb value a projection or treat a rebuilt projection as recovered canonical authority.
- Do not collapse safe points, restore points, storage backups, and migration journals into one restore term.
- Do not use fresh, warm, expired, blocked, or unknown as values in the storage-owned projection freshness or health enums.
- Do not turn missing/corrupt recovery material, unknown loss, or a failed rollback into success-shaped copy.
- Do not claim runtime execution, whole-Case-L closure, buildability, or completeness from glossary propagation.
compatibility_only_notes:
- EventRecord 1.0 and EventEnvelopeV1 are compatibility-reader inputs only; projector_replay_only normalization does not append or rewrite them.
- restored_with_conflicts is compatibility-only for a future explicitly merge-capable owner and is invalid for safe-point restore and Chat revert.
stale_retired_dispositions:
- fresh, warm, and expired are retired projection_freshness aliases.
- blocked and unknown are retired competing projection_health aliases.
- Generic all-redb-is-rebuildable and universal-CRC-skip wording is retired.
owner_boundary_notes:
- Glossary owns short definitions; Contracts and event_record.schema own EventRecord fields and outcomes.
- Storage owns persistence, replay mechanics, recovery dispositions, retention, holds, and maintenance.
- FileSafe owns exact-replace mechanics and snapshot equality/custody behavior.
- WorktreeGitImprovement owns baseline effects; Executor_Protocol owns admission, lineage, and dispatch gating.
owner_hints:
- Plans/Glossary.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/FileSafe.md
- Plans/Executor_Protocol.md
- Plans/WorktreeGitImprovement.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/event_record.schema.json, ContractName:Plans/storage-plan.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md'
```

## DL-180 to DL-185 — Panels, Tabs And The Words Around Them (2026-10-09)

Jared's home redesign of 2026-10-09 (DL-180, DL-181) makes the middle of the window one universal panel system and the terminal one session per tab. Several of its words were already taken: the left rail calls its views panels, a workspace tab is a project tab, and the terminal had sections, workgroups, sub-tabs and panes. G-030 fixes one meaning for each word and lists the words that retire. It amends G-010 and the Terminal runtime terms above, which keep Terminal Session and Dev Session unchanged.

Amended 2026-10-10 (DL-186, DL-187): Jared's answers add words for dashboards that people make and the presets they save, and bring back sub-tab for one current use, the Debug Console's session sub-tabs. G-030 now defines board, built-in dashboard, custom dashboard, Start from, preset (saved preset) beside a widget's size preset, and session sub-tab.

### G-030 - Panels, Tabs And The Words Around Them

```yaml
plan_unit_id: G-030
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  The words for the home centre's panels and tabs have one meaning each (DL-180, DL-181). A panel is a tab group in the home centre: a leaf of the centre's split tree that can hold tabs of any kind (FinalGUISpec F3-630). A side panel is one of the left rail's panels, such as Files, Search or Source Control (F3-481, F3-618); where a home panel could be meant, say side panel, and the rail and the chat keep the cmd.panel.* vocabulary (UCC-138, UCC-203). A tab, or panel tab where it could be confused, is one tab in a panel's strip, with an opaque, stable id whose prefix names its kind; it is separate from the domain object it shows and lives in exactly one panel (F3-635). A tab kind is one of the fifteen kinds of F3-635: editor, terminal, browser, dashboard, plan, document, artifact, run, transcript, context, record, output (one tab; its channel switches inside it), problems, ports and debug_console. A tool kind is one of output, problems, ports and debug_console, the runtime views that used to sit in the bottom zone; a tools panel is a panel that holds only tool kinds and terminals, where those kinds land beside the terminals (F3-634). A workspace tab selects an explicit Project or No project application workspace (workspace_tab_id, F3-038, DL-287); its application variant carries project_id=null plus actual Computer/thread context and remains distinct from a panel tab; where older text says editor/workspace tab for the place a browser opens, it means a panel tab. A page is still a primary page reached from the activity bar, such as Home or Usage; Home is the page that holds the panels, and the pages inside a browser tab are web pages. The Orchestrator page's tabs and other in-page tabs are that page's own views, not panel tabs. A split is a row or a column of panels, each with its own share of the space (F3-630). A named layout is a saved arrangement of the home centre: the four that ship (Home, Build, Terminals 2x2, Focus) and any the user saves (F3-630). A preview tab is a panel's one tab with an italic label that the next single-clicked file replaces, until a double click, an edit or a drag keeps it (F3-634). A pinned tab is an icon-only tab at the left of its strip that never hides (F3-631). A dashboard tab is a tab of kind dashboard showing one widget board; there may be several (F3-638, WS-030). A terminal tab is a tab of kind terminal that holds exactly one terminal session (F3-640, SMPFS-180, G-010). The "+" menu is the menu the "+" after a panel's last tab opens, whose rows open a kind as a new tab or as a new panel; an empty panel shows the same rows as its launcher (F3-632). The "+N" list is the searchable list of a panel's tabs that do not fit, opened from the plain "+N" at the end of its strip (F3-633). The chat column is neither a panel nor a tab (F3-637). Retired words, kept only in lineage and migration text: terminal section, workgroup, sub-tab, quadrant, terminal pane, the four fixed editor panels, the singleton Dashboard surface, and the bottom panel or bottom zone as a place; the default Home layout's bottom row is an ordinary panel row. Amended 2026-10-10 (DL-186, DL-187): a board is one widget board of the one board engine, the Usage page's or a dashboard tab's; a dashboard tab shows exactly one board (WS-030). A built-in dashboard is Home, Metrics, Monitoring or Agents, which can be reset but never renamed as a board or deleted; a custom dashboard is one a person made with New dashboard, which they can rename and delete (D35). Start from is the Board menu's choice that replaces a board's widgets with a set: the board's own default, a Usage room's set, the dashboard starter or a saved preset. A preset, or saved preset where a size preset could be meant, is a board's arrangement that a person saved and can rename or delete; it belongs to the person across projects and is applied through Start from. A widget's size preset (WS-017) is always called a size preset where the two could be confused. A session sub-tab is the Debug Console's switch between debug sessions inside its one tab (D33): it is view state, never a panel tab, and it does not revive the retired terminal sub-tab. Amended 2026-10-17 (DL-228, DL-230, Jared): a Usage widget is a card everywhere, on the Usage page, on its boards and on a dashboard tab inside a Home panel: Hide card, Cards in <Room>, "N cards", Move card. The concept's Usage copy is the reference wording with its "panel" read as "card", so a Usage card never reads as a Home panel or the Home panel's Move panel.
gui_related: true
gui_classification_reason: This unit defines the user-visible words for panels, tabs and the home centre and the words they retire.
split_recommended: false
depends_on: [DL-180, DL-181, DL-186, DL-187, F3-630, F3-635]
unblocks: []
acceptance_criteria:
- Each word defined here has one meaning, and an owner document that uses it in another sense qualifies it (panel tab, side panel, workspace tab, web page).
- No active unit uses terminal section, workgroup, sub-tab, quadrant, terminal pane or the bottom panel as a place for current product behaviour; they appear only in lineage, migration or retirement text.
- "Amended 2026-10-10 (DL-187): the retired sub-tab is a terminal's sub-tab; the Debug Console's session sub-tab (D33) is a current word and names view state inside one tab."
- "Amended 2026-10-10 (DL-186): board, built-in dashboard, custom dashboard, Start from, preset and session sub-tab each have one meaning, and a widget's size preset is called a size preset wherever a saved preset could be meant."
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Output in the tab-kind and tool-kind lists means one tab with its channel switched inside it; split-off channel identity follows F3-635."
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: gui_promotion_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-2.md, SHA-256 1eecc96b03a1a774f52d06420c913553d5f5d1917e1bd5705e2f6e0bbc11fad6 (D31)"
- Plans/Decision_Log.md#DL-180
- Plans/Decision_Log.md#DL-181
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64 (D1, D2, D5-D11)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md, SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8, section 7.3 gap C17 (worklist)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-terminal-audit.md, SHA-256 12f95fa6f79b1c0a1f9f34b1eee004cac9edacfd8e0a7f4e6495fe1af23aabe3, Appendix 5 C.3 and Appendix 8 F.3 (worklist)
- Plans/Decision_Log.md#DL-186
- Plans/Decision_Log.md#DL-187
- "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-3.md, SHA-256 ecd18c2f2d8ac8f714f9578170d321584fb871e3d19601a68061898ffd6759a9 (D33, D35)"
preserved_exact_tokens:
- panel
- side panel
- panel tab
- tab kind
- tool kind
- tools panel
- workspace tab
- page
- split
- named layout
- preview tab
- pinned tab
- dashboard tab
- terminal tab
- '"+" menu'
- '"+N" list'
- terminal section
- workgroup
- sub-tab
- quadrant
- bottom panel
- board
- built-in dashboard
- custom dashboard
- Start from
- saved preset
- size preset
- session sub-tab
negative_constraints:
- Do not call a left rail panel a panel where a home panel could be meant; call it a side panel.
- Do not use workspace tab for a panel tab.
- Do not revive a retired word as a current product term.
- Do not call a widget's size preset a preset where a person's saved board preset could be meant, or a debug session's sub-tab a panel tab.
compatibility_only_notes:
- Terminal section, workgroup, sub-tab, quadrant and terminal pane stay readable in superseded units and in the old records that are read-only migration inputs (SP-330, SP-332).
stale_retired_dispositions:
- "Amended 2026-10-10 (D31, DL-180): Output uses one tab with its channel as view state; only an explicit channel split-off uses output:<channel>."
- "Amended 2026-10-10 (DL-186, DL-187): adds board, built-in dashboard, custom dashboard, Start from, preset (saved preset) beside size preset, and the Debug Console's session sub-tab; the retired sub-tab is the terminal's."
- 'Retired 2026-10-09 (DL-180, DL-181): terminal section, workgroup, sub-tab, quadrant, terminal pane, the four fixed editor panels, the singleton Dashboard surface, and the bottom panel or bottom zone as a place.'
owner_boundary_notes:
- Glossary owns the words; the panel model is FinalGUISpec F3-630 to F3-639, the terminal tab F3-640 and SMPFS-180, the dashboard boards WS-030, and the layout record SP-330.
- The boards, Start from and presets are WS-030's; the size presets WS-017's; the Debug Console's sub-tabs F3-635's and F3-490's.
owner_hints:
- Plans/Glossary.md
- Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/Decision_Log.md#DL-181, ContractName:Plans/FinalGUISpec.md#F3-630, ContractName:Plans/FinalGUISpec.md#F3-635, ContractName:Plans/FinalGUISpec.md#F3-618, ContractName:Plans/FinalGUISpec.md#F3-038, ContractName:Plans/Widget_System.md#WS-030, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180

### G-031 - PM7 Pip Project And Work Help Entries

```yaml
plan_unit_id: G-031
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  W1–W9 terms (A5/B1/D1–D14/G4, 2026-10-29). Pip: Puppet Master’s mascot/brand and single agent puppet primitive. Pip is not the unrelated tour word pip-done. Project box: The title bar’s option A Tab secondary Project switcher. It does not replace the primary Projects view. Processes: Thread domain and platform item/tab for owner-started processes, scripts, watchers, servers, browser sessions and scheduled work. Processes are not To-Dos or a list of subagents. Question: An agent needs-you item counted once in Agents and its source group. A process prompt is Needs input, not another question count. Needs input: A current detected process prompt requiring a person’s answer. It does not imply a new agent question or authorize protected input. Completion delivery: Per-work agent/user/quiet completion routing, independent of holds_reply. It is not reply blocking or permission to wake a stopped thread. Lost (work): A process absent after owner reconciliation, shown with warning. It is not an invented clean exit. ObservableWork: The shared owner record of work status, scope, lineage and progress; ProcessFacts is subordinate. It is not a view-private process list. Operational Awareness: The owner-derived cross-surface projection of work, agents, ports and freshness. It owns no second runtime or competing list/count. Backgrounded: An ObservableWork runtime state. Task names a To-Do, not background processes. Resources: Third platform work-panel tab for explicit server/environment CPU, memory and ports, sampled only while open. There is no CPU/RAM status-bar item or implicit single-server reading.

  The Project box has a fixed No project row. Processes and Resources can show admitted application work on its named Computer while retaining exact scope and read-only shared-service boundaries. What the build did is an existing ObservableWork/History view of build action receipts and targets, not another action log. Computer, Device and Execution Environment have the distinct meanings in G-032; no invisible current Project supplies a work identity.
gui_related: true
gui_classification_reason: Names user-facing PM7 characters, controls and work states.
split_recommended: false
depends_on:
- F3-660
- F3-661
- F3-664
- SIR-054
unblocks: []
acceptance_criteria:
- Pip and Project box each have one canonical help entry and do not rename tour pips or primary Projects navigation.
- Questions and Needs input remain distinct counts over one projection; Processes never means To-Dos/subagents.
- Work/Resources terms point to SIR-054/F3-664 and introduce no runtime state or CPU/RAM status item.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-shard-plans.py --check
risk_class: terminology_drift
reasoning_tier: high
context_scope: pm7_build_20261029
implementation_surfaces:
- Plans/Glossary.md
node_compile_hint:
  mode: owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Concepts/Icon-Concepts/Opus5.5icon/README.md
- Concepts/background-activity/opus-5.5/README.md
preserved_exact_tokens:
- Pip
- Project box
- Processes
- Question
- Needs input
- Completion delivery
- Lost (work)
- ObservableWork
- Operational Awareness
- Backgrounded
- Resources
negative_constraints:
- Do not use two-column definition tables or invent runtime/storage authority in help.
owner_hints:
- Plans/Glossary.md
```

```yaml
record_type: help-entry
canonical_name: Pip
short_definition: Puppet Master’s mascot/brand and single agent puppet primitive.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: Pip is not the unrelated tour word pip-done.
common_related_states: []
related_concepts:
- Project box
- Processes
surface_examples:
- Title-bar mark; onboarding guide; chat agent.
owner_ref: Plans/FinalGUISpec.md#F3-660
```

```yaml
record_type: help-entry
canonical_name: Project box
short_definition: The title bar’s option A Tab secondary Project switcher.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It does not replace the primary Projects view.
common_related_states: []
related_concepts:
- Pip
surface_examples:
- Title bar; menu rows; Ctrl+Shift+P.
owner_ref: Plans/FinalGUISpec.md#F3-661
```

```yaml
record_type: help-entry
canonical_name: Processes
short_definition: Thread domain and platform item/tab for owner-started processes, scripts, watchers, servers,
  browser sessions and scheduled work.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: Processes are not To-Dos or a list of subagents.
common_related_states: []
related_concepts:
- ObservableWork
- Operational Awareness
surface_examples:
- Thread Activity; platform status panel.
owner_ref: Plans/FinalGUISpec.md#F3-664
```

```yaml
record_type: help-entry
canonical_name: Question
short_definition: An agent needs-you item counted once in Agents and its source group.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: A process prompt is Needs input, not another question count.
common_related_states: []
related_concepts:
- Needs input
surface_examples:
- Agents tab Questions group.
owner_ref: Plans/FinalGUISpec.md#F3-664
```

```yaml
record_type: help-entry
canonical_name: Needs input
short_definition: A current detected process prompt requiring a person’s answer.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It does not imply a new agent question or authorize protected input.
common_related_states: []
related_concepts:
- Question
surface_examples:
- Processes tab and composer attention.
owner_ref: Plans/FinalGUISpec.md#F3-664
```

```yaml
record_type: help-entry
canonical_name: Completion delivery
short_definition: Per-work agent/user/quiet completion routing, independent of holds_reply.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It is not reply blocking or permission to wake a stopped thread.
common_related_states: []
related_concepts:
- ObservableWork
surface_examples:
- When it ends control.
owner_ref: Plans/Shared_Integration_Runtime.md#SIR-054
```

```yaml
record_type: help-entry
canonical_name: Lost (work)
short_definition: A process absent after owner reconciliation, shown with warning.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It is not an invented clean exit.
common_related_states: []
related_concepts:
- Processes
surface_examples:
- After restart or stale-feed recovery.
owner_ref: Plans/Shared_Integration_Runtime.md#SIR-054
```

```yaml
record_type: help-entry
canonical_name: ObservableWork
short_definition: The shared owner record of work status, scope, lineage and progress; ProcessFacts is subordinate.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It is not a view-private process list.
common_related_states:
- current
- stale
related_concepts:
- Operational Awareness
surface_examples:
- Thread Processes; platform work panel.
owner_ref: Plans/Shared_Integration_Runtime.md#SIR-054
```

```yaml
record_type: help-entry
canonical_name: Operational Awareness
short_definition: The owner-derived cross-surface projection of work, agents, ports and freshness.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: It owns no second runtime or competing list/count.
common_related_states:
- current
- stale
related_concepts:
- ObservableWork
surface_examples:
- Status items, tray, rail and composer attention.
owner_ref: Plans/Shared_Integration_Runtime.md#SIR-054
```

```yaml
record_type: help-entry
canonical_name: Backgrounded
short_definition: An ObservableWork runtime state.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: Task names a To-Do, not background processes.
common_related_states: []
related_concepts:
- Processes
surface_examples:
- Work lifecycle labels.
owner_ref: Plans/Shared_Integration_Runtime.md#SIR-054
```

```yaml
record_type: help-entry
canonical_name: Resources
short_definition: Third platform work-panel tab for explicit server/environment CPU, memory and ports, sampled
  only while open.
why_it_matters: Use the same owner term on every named consumer.
what_it_is_not: There is no CPU/RAM status-bar item or implicit single-server reading.
common_related_states:
- current
- stale
related_concepts:
- Processes
surface_examples:
- Resources tab and inspector.
owner_ref: Plans/FinalGUISpec.md#F3-664
```

### G-032 - Settings Levels Computer Device And Owner Things

```yaml
plan_unit_id: G-032
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  Everywhere is the person's ordinary shared Settings level, not a grant to every account or Project. Computer is the named place doing the work: its PM Server and the Host where a path/program/hardware matters. Its key is tagged Server or execution_host, never an ambiguous raw ID. This computer is the current one. Device is the Client/display/input/speaker context in front of the person. Execution Environment means WSL/container or another existing resource environment under its Host; it is never a new settings level. One native Client/local Server may share a display name through ClientRecord.local_server_id without merging identities.

  Own value means explicitly set at a declared level; Same as everywhere removes that own value. Changed means effective versus factory difference; Varies means other contexts differ; origin names the contributing level, and Details explains it. Keeps your settings names the chosen settings home, whose followers are read-only. A thing is an owner-held record with home, reach, Project switches and whole versions, separate from an ordinary row. Saved setups are detached configuration; Starters / My starters are Project-owned files. Notifications & limits is the copy label. Live counts and canonical row IDs come from the inventory owner, not this vocabulary.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-084
- DR-085
- DR-089
unblocks: []
acceptance_criteria:
- Help uses each term consistently and points to its semantic owner.
- Vocabulary adds no new runtime level, engine, authority or native claim.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-settings-layering-check.py
risk_class: terminology_or_scope_conflation
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Glossary.md
- Plans/Settings_System.md
- Plans/Server_System.md
- Plans/Project_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#G-032
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- Everywhere
- Computer
- Device
- Execution Environment
- Changed
- Varies
- Details
negative_constraints:
- Do not use Computer for Device or Execution Environment, Full for YOLO, or source lineage as execution authority.
owner_hints:
- Plans/Settings_System.md#SSYS-059
- Plans/Settings_System.md#SSYS-061
- Plans/Settings_System.md#SSYS-063
- Plans/Server_System.md#SRV-016
- Plans/Project_System.md#PJCT-011
```

ContractRef: ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/Settings_System.md#SSYS-061, ContractName:Plans/Settings_System.md#SSYS-063, ContractName:Plans/Server_System.md#SRV-016, ContractName:Plans/Project_System.md#PJCT-011


### G-033 - No Project Coverage Conversion And App Workflows

```yaml
plan_unit_id: G-033
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  No project is a real application chat/workspace with project_id=null, a named work Computer and actual owner/thread/root context, not a hidden Project. Its chat folder is the visible lazy folder for saved files and commands; internal conversation/Plan records do not require one. A workspace tab can select this application workspace or a real Project; a panel tab still belongs to a Home panel.

  Coverage is the quiet, mandatory account of requested sources, looked-in sources, omissions/reasons and partial ranges. A request to another chat uses existing request/spawn/await owners and the receiver's authority; a read grant is not mutation authority. Make a project from this chat and Move this chat into a project are distinct equal conversion choices. A linked successor is a new destination Goal/Plan/Crew record with source lineage, preserving immutable source binding. Rebind means a separately admitted owner association transaction, never ordinary metadata update. Undo lasts until first new work or seven days and cannot erase independent canonical/audit custody.

  App Goals, Crew and the existing admitted collaboration kinds, Plan/Deep Plan, scheduled messages/tasks and app Pause are supported owner variants. Pause is Server-owned operational state, not a preference. Only Planning Wizard, PRD Builder and Orchestrator have no-project workflow gates. Actual Project-target/capability/permission requirements remain separate; Help never calls a moved transcript approval or a nullable field native availability.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-087
- DR-088
- DR-091
- DR-092
unblocks: []
acceptance_criteria:
- Help uses each term consistently and points to its semantic owner.
- Vocabulary adds no new runtime level, engine, authority or native claim.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
risk_class: terminology_or_scope_conflation
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Glossary.md
- Plans/assistant-chat-design.md
- Plans/Goal_Runtime_System.md
- Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#G-033
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- No project
- project_id=null
- Coverage
- Undo
- Rebind
negative_constraints:
- Do not use Computer for Device or Execution Environment, Full for YOLO, or source lineage as execution authority.
owner_hints:
- Plans/assistant-chat-design.md#ACD-508
- Plans/assistant-chat-design.md#ACD-510
- Plans/Goal_Runtime_System.md#GRS-087
- Plans/Scheduling_and_Quota_Resume.md#SQR-020
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-508, ContractName:Plans/assistant-chat-design.md#ACD-510, ContractName:Plans/Goal_Runtime_System.md#GRS-087, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-020


### G-034 - YOLO Full Build Grants And Verified Created Resources

```yaml
plan_unit_id: G-034
unit_type: requirement
status: accepted
owner_doc: Plans/Glossary.md
canonical_text: |-
  YOLO is the runtime yolo automation mode, subject to DAE, FileSafe, trust, secrets, exact task/targets and parent/receiver ceilings. Full is a permission profile, not another word for YOLO. Mode authority is policy authority for admitted work, not a fabricated human approval or durable Always choice.

  A build grant is the person's approval of one exact Project Plan/build's enumerated operations and resources. It does not travel to an app Goal, child with a wider ceiling or another Project through a message. A created-resource manifest records verified stable identity/generation and the grant's create receipt. Merely naming a pre-existing resource, a matching name/prefix or a namespace does not prove created ownership or authorize every child. Grant cleanup differs from ordinary YOLO's retained destructive-action asks, and never permits protected/main force-push. What the build did is the shared work/History view of real action targets/authority/outcomes. Stop uses the existing run owner; Undo means an eligible owner inverse, compensation is labeled as such, and No safe Undo states that no safe inverse exists.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-090
unblocks: []
acceptance_criteria:
- Help uses each term consistently and points to its semantic owner.
- Vocabulary adds no new runtime level, engine, authority or native claim.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
risk_class: terminology_or_scope_conflation
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Glossary.md
- Plans/Permissions_System.md
- Plans/Run_Modes.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#G-034
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- YOLO
- Full
- build grant
- What the build did
- No safe Undo
negative_constraints:
- Do not use Computer for Device or Execution Environment, Full for YOLO, or source lineage as execution authority.
owner_hints:
- Plans/Permissions_System.md#PS-146
- Plans/Permissions_System.md#PS-147
- Plans/Permissions_System.md#PS-148
- Plans/Run_Modes.md#RM-053
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-146, ContractName:Plans/Permissions_System.md#PS-147, ContractName:Plans/Permissions_System.md#PS-148, ContractName:Plans/Run_Modes.md#RM-053
